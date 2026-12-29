// Local synthetic workflow store. Does not place orders, deliver external alerts, or accept real market records.
// A trusted active-session authorization callback is required on every read/write. Journal evidence is computed by the server.
import {DatabaseSync} from 'node:sqlite';
import {chmodSync} from 'node:fs';
import {HttpError, UUID} from '../../platform/app/profile.mjs';
export const WORKFLOW_SYMBOLS=Object.freeze(['EQ-DEMO','GOLD-DEMO','FIXED-DEMO','LEV-DEMO','F-A','F-B']);
const metrics=Object.freeze(['returnBps','drawdownBps','navPremiumBps']);
const versions=Object.freeze(['initial','corrected','stale']);
const appId=0x49573231;
const MAX_EVENTS=600,MAX_WATCH=30,MAX_ALERTS=30,MAX_JOURNAL=100;
const invalid=code=>{throw new HttpError(400,code)};
const conflict=()=>{throw new HttpError(409,'VERSION_OR_REQUEST_CONFLICT')};
const deny=()=>{throw new HttpError(403,'ACCESS_DENIED')};
const missing=()=>{throw new HttpError(404,'WORKFLOW_ITEM_NOT_FOUND')};
const check=(ok,code='INVALID_WORKFLOW')=>{if(!ok)invalid(code)};
const uid=v=>typeof v==='string'&&UUID.test(v);
const obj=v=>v!==null&&typeof v==='object'&&!Array.isArray(v);
const exact=(v,keys)=>obj(v)&&Object.keys(v).length===keys.length&&keys.every(k=>Object.hasOwn(v,k));
const bounded=(v,min,max)=>Number.isSafeInteger(v)&&v>=min&&v<=max;
const clean=(v,max)=>typeof v==='string'&&v.trim().length>0&&v.trim().length<=max&&!/[\x00-\x1f\x7f]/.test(v);
const has=(arr,value)=>arr.includes(value);
const schema=`CREATE TABLE workflow_event(
 tenant_id TEXT NOT NULL,principal_id TEXT NOT NULL,seq INTEGER NOT NULL CHECK(seq BETWEEN 1 AND ${MAX_EVENTS}),
 request_id TEXT NOT NULL CHECK(length(request_id)=36),payload TEXT NOT NULL CHECK(json_valid(payload) AND json_type(payload)='object' AND length(payload)<=4096),
 evidence TEXT CHECK(evidence IS NULL OR (json_valid(evidence) AND json_type(evidence)='object' AND length(evidence)<=2048)),created_at TEXT NOT NULL,
 PRIMARY KEY(tenant_id,principal_id,seq),UNIQUE(tenant_id,principal_id,request_id)
) STRICT;
CREATE TRIGGER workflow_event_update BEFORE UPDATE ON workflow_event BEGIN SELECT RAISE(ABORT,'immutable workflow_event'); END;
CREATE TRIGGER workflow_event_delete BEFORE DELETE ON workflow_event BEGIN SELECT RAISE(ABORT,'immutable workflow_event'); END;`;
function parse(body){
 check(obj(body)&&uid(body.requestId)&&bounded(body.expectedVersion,0,MAX_EVENTS)&&typeof body.type==='string');
 const common=['requestId','expectedVersion','type'];
 const keys={
  'watch-add':['symbol'],'watch-remove':['symbol'],
  'alert-add':['symbol','metric','operator','thresholdBps'],'alert-remove':['id'],
  'journal-add':['symbol','thesis','action','sourceVersion'],'journal-review':['id','outcome','note','sourceVersion']
 };
 check(Object.hasOwn(keys,body.type)&&exact(body,[...common,...keys[body.type]]));
 const out={requestId:body.requestId.toLowerCase(),expectedVersion:body.expectedVersion,type:body.type};
 if(Object.hasOwn(body,'symbol')){check(has(WORKFLOW_SYMBOLS,body.symbol),'UNKNOWN_SYNTHETIC_SYMBOL');out.symbol=body.symbol;}
 if(Object.hasOwn(body,'id')){check(uid(body.id));out.id=body.id.toLowerCase();}
 if(body.type==='alert-add'){
  check(has(metrics,body.metric)&&['gte','lte'].includes(body.operator)&&bounded(body.thresholdBps,-10000,100000),'INVALID_ALERT');
  if(body.metric==='drawdownBps')check(bounded(body.thresholdBps,0,10000),'INVALID_ALERT');
  Object.assign(out,{metric:body.metric,operator:body.operator,thresholdBps:body.thresholdBps});
 }
 if(body.type==='journal-add'){
  check(clean(body.thesis,600)&&['review','no-action','monitor'].includes(body.action)&&has(versions,body.sourceVersion),'INVALID_JOURNAL');
  Object.assign(out,{thesis:body.thesis.trim(),action:body.action,sourceVersion:body.sourceVersion});
 }
 if(body.type==='journal-review'){
  check(clean(body.note,400)&&['confirmed','invalidated','undetermined'].includes(body.outcome)&&has(versions,body.sourceVersion),'INVALID_REVIEW');
  Object.assign(out,{outcome:body.outcome,note:body.note.trim(),sourceVersion:body.sourceVersion});
 }
 return out;
}
function snapshotEvidence(raw,sourceVersion,symbol){
 // No submitted metrics are accepted. The trusted callback yields a narrow, bounded, labelled projection.
 if(!obj(raw)||raw.classification!=='SYNTHETIC'||raw.symbol!==symbol||raw.sourceVersion!==sourceVersion||
  typeof raw.asOf!=='string'||raw.asOf.length>35||!Number.isFinite(Date.parse(raw.asOf))||
  typeof raw.status!=='string'||!/^[A-Za-z][A-Za-z_-]{0,59}$/.test(raw.status))throw Error('INVALID_SERVER_EVIDENCE');
 const out={classification:'SYNTHETIC',symbol,sourceVersion,asOf:raw.asOf,status:raw.status};
 for(const field of ['priceIRR',...metrics]){
  const value=raw[field];
  const ok=value===null||sourceVersion!=='stale'&&(field==='priceIRR'?bounded(value,1,1e12):field==='drawdownBps'?bounded(value,0,10000):bounded(value,-10000,1000000));
  if(!ok)throw Error('INVALID_SERVER_EVIDENCE');out[field]=value;
 }
 return out;
}
function delta(from,to){const out={};for(const k of ['priceIRR',...metrics])out[k]=from[k]===null||to[k]===null?null:to[k]-from[k];return out;}
function stateFrom(rows){
 const state={classification:'SYNTHETIC',version:0,watchlist:[],alerts:[],journal:[]};
 for(const row of rows){
  const x=JSON.parse(row.payload),evidence=row.evidence===null?null:JSON.parse(row.evidence);
  applyEvent(state,x,evidence,row.created_at);state.version=row.seq;
 }
 return state;
}
function validateEvent(state,x){
  if(x.type==='watch-add'){
   if(state.watchlist.some(w=>w.symbol===x.symbol))conflict();
   if(state.watchlist.length>=MAX_WATCH)throw new HttpError(409,'WATCHLIST_LIMIT');
  }else if(x.type==='watch-remove'){if(!state.watchlist.some(w=>w.symbol===x.symbol))missing()}
  else if(x.type==='alert-add'){
   if(state.alerts.some(a=>a.symbol===x.symbol&&a.metric===x.metric&&a.operator===x.operator&&a.thresholdBps===x.thresholdBps))conflict();
   if(state.alerts.length>=MAX_ALERTS)throw new HttpError(409,'ALERT_LIMIT');
  }else if(x.type==='alert-remove'){if(!state.alerts.some(a=>a.id===x.id))missing()}
  else if(x.type==='journal-add'){if(state.journal.length>=MAX_JOURNAL)throw new HttpError(409,'JOURNAL_LIMIT')}
  else if(x.type==='journal-review'){
    const record=state.journal.find(j=>j.id===x.id);if(!record)missing();if(record.review!==null)conflict();
  }
}
function applyEvent(state,x,evidence,at){
  switch(x.type){
   case 'watch-add':state.watchlist.push({symbol:x.symbol,addedAt:at});break;
   case 'watch-remove':state.watchlist=state.watchlist.filter(w=>w.symbol!==x.symbol);break;
   case 'alert-add':state.alerts.push({id:x.requestId,symbol:x.symbol,metric:x.metric,operator:x.operator,thresholdBps:x.thresholdBps,createdAt:at});break;
   case 'alert-remove':state.alerts=state.alerts.filter(a=>a.id!==x.id);break;
   case 'journal-add':state.journal.push({id:x.requestId,symbol:x.symbol,thesis:x.thesis,action:x.action,sourceVersion:x.sourceVersion,createdAt:at,evidence,review:null});break;
   case 'journal-review':{const record=state.journal.find(j=>j.id===x.id);if(!record)throw Error('CORRUPT_WORKFLOW');record.review={outcome:x.outcome,note:x.note,sourceVersion:x.sourceVersion,reviewedAt:at,evidence,delta:delta(record.evidence,evidence)};break;}
   default:throw Error('CORRUPT_WORKFLOW');
  }
}
export function createWorkflowStore(path,{authorize,snapshot,clock=()=>new Date()}={}){
 if(typeof path!=='string'||!path||path===':memory:'||path.startsWith('file:')||typeof authorize!=='function'||typeof snapshot!=='function')throw Error('WORKFLOW_CONFIG_REQUIRED');
 const db=new DatabaseSync(path);let closed=false;
 try{
  db.exec('PRAGMA busy_timeout=3000;PRAGMA trusted_schema=OFF;');
  const version=db.prepare('PRAGMA user_version').get().user_version,id=db.prepare('PRAGMA application_id').get().application_id;
  if(!((version===1&&id===appId)||(version===0&&id===0&&db.prepare("SELECT count(*) n FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%'").get().n===0)))throw Error('WORKFLOW_DATABASE_UNSUPPORTED');
  chmodSync(path,0o600);
  if(db.prepare('PRAGMA journal_mode=WAL').get().journal_mode!=='wal')throw Error('WORKFLOW_WAL_REQUIRED');db.exec('PRAGMA synchronous=FULL;BEGIN IMMEDIATE;');
  try{
   const v=db.prepare('PRAGMA user_version').get().user_version,a=db.prepare('PRAGMA application_id').get().application_id;
   if(v===0&&a===0){if(db.prepare("SELECT count(*) n FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%'").get().n!==0)throw Error('WORKFLOW_DATABASE_UNSUPPORTED');db.exec(schema);db.exec(`PRAGMA application_id=${appId};PRAGMA user_version=1;`)}
   else if(v!==1||a!==appId)throw Error('WORKFLOW_DATABASE_UNSUPPORTED');
   db.exec('COMMIT;');
  }catch(e){db.exec('ROLLBACK;');throw e}
 }catch(e){db.close();throw e;}
 const list=db.prepare('SELECT seq,payload,evidence,created_at FROM workflow_event WHERE tenant_id=? AND principal_id=? ORDER BY seq');
 const replay=db.prepare('SELECT payload FROM workflow_event WHERE tenant_id=? AND principal_id=? AND request_id=?');
 const insert=db.prepare('INSERT INTO workflow_event(tenant_id,principal_id,seq,request_id,payload,evidence,created_at) VALUES(?,?,?,?,?,?,?)');
 function scope(ctx,write){
  if(closed)throw Error('WORKFLOW_CLOSED');if(!ctx||!uid(ctx.tenantId)||!uid(ctx.principalId)||!['owner','member','viewer'].includes(ctx.role)||write&&ctx.role==='viewer')deny();
  const result=authorize(ctx,write);if(result===false||result&&typeof result.then==='function')deny();
  return [ctx.tenantId.toLowerCase(),ctx.principalId.toLowerCase()];
 }
 function get(ctx){const [t,p]=scope(ctx,false);return stateFrom(list.all(t,p))}
 function apply(ctx,body){
  const [t,p]=scope(ctx,true),x=parse(body),payload=JSON.stringify(x);
  db.exec('BEGIN IMMEDIATE;');
  try{
   const state=stateFrom(list.all(t,p)),old=replay.get(t,p,x.requestId);
   if(old){if(old.payload!==payload)conflict();db.exec('COMMIT;');return state;}
   if(state.version!==x.expectedVersion)conflict();if(state.version>=MAX_EVENTS)throw new HttpError(409,'WORKFLOW_EVENT_LIMIT');
   validateEvent(state,x);let evidence=null;
   if(x.type==='journal-add'||x.type==='journal-review'){
    const symbol=x.type==='journal-add'?x.symbol:state.journal.find(j=>j.id===x.id).symbol;
    evidence=snapshotEvidence(snapshot(ctx,x.sourceVersion,symbol),x.sourceVersion,symbol);
   }
   const now=clock();if(!(now instanceof Date)||!Number.isFinite(now.getTime()))throw Error('INVALID_WORKFLOW_CLOCK');const at=now.toISOString();
   insert.run(t,p,state.version+1,x.requestId,payload,evidence===null?null:JSON.stringify(evidence),at);
   applyEvent(state,x,evidence,at);state.version++;
   db.exec('COMMIT;');return state;
  }catch(e){db.exec('ROLLBACK;');throw e}
 }
 function history(ctx,{before=null,limit=20}={}){
  const [t,p]=scope(ctx,false);check((before===null||bounded(before,1,MAX_EVENTS+1))&&bounded(limit,1,50),'INVALID_PAGE');
  const rows=list.all(t,p).filter(r=>before===null||r.seq<before).reverse().slice(0,limit+1),items=rows.slice(0,limit).map(r=>({sequence:r.seq,at:r.created_at,kind:JSON.parse(r.payload).type,data:JSON.parse(r.payload),evidence:r.evidence===null?null:JSON.parse(r.evidence)}));
  return {kind:'workflows',items,nextBefore:rows.length>limit?items.at(-1).sequence:null};
 }
 return Object.freeze({get,apply,history,close(){if(!closed){closed=true;db.close()}}});
}
// Evaluate only on demand from a trusted current snapshot. UNKNOWN is never treated as NO_MATCH.
export function evaluateWorkflowAlerts(state,rows,sourceVersion){
 check(state&&Array.isArray(state.alerts)&&Array.isArray(rows)&&has(versions,sourceVersion));
 return state.alerts.map(a=>{
  const row=rows.find(r=>r.id===a.symbol),field={returnBps:'returnBP',drawdownBps:'drawdownBP',navPremiumBps:'premiumBP'}[a.metric];
  const value=sourceVersion==='stale'||!row||!Number.isSafeInteger(row[field])?null:row[field];
  return {id:a.id,symbol:a.symbol,metric:a.metric,operator:a.operator,thresholdBps:a.thresholdBps,valueBps:value,state:value===null?'UNKNOWN':(a.operator==='gte'?value>=a.thresholdBps:value<=a.thresholdBps)?'MATCH':'NO_MATCH',sourceVersion,classification:'SYNTHETIC',notificationDelivered:false};
 });
}
