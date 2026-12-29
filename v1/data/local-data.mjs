// LOCAL SYNTHETIC ONLY. No credentials or real bank or market data. SQLite single-host reference.
import { DatabaseSync } from 'node:sqlite';
import { readFileSync, chmodSync } from 'node:fs';
import { randomUUID } from 'node:crypto';
import { HttpError, UUID, parseProfile, toProfile, DEFAULT_PROFILE } from '../../platform/app/profile.mjs';
import {parseLedgerEvent,summarizeLedger,MAX_EVENTS} from './portfolio-domain.mjs';
const portfolioSchema=readFileSync(new URL('./portfolio-schema.sql',import.meta.url),'utf8');
const dossierSchema=readFileSync(new URL('./dossier-schema.sql',import.meta.url),'utf8');
const schema = readFileSync(new URL('./schema.sql',import.meta.url),'utf8');
const OFFER='IR-2026-12-28-candidate-01';
const APPLICATION_ID=0x4956324c; // Investment_02 V1 local reference, not a production database
const PLANS=Object.freeze({plus:Object.freeze({month:3900000,year:39000000}),pro:Object.freeze({month:8900000,year:89000000}),report:Object.freeze({once:1490000})});
const PAGES=new Set(['home','portfolio','market','research','risk','alerts','journal','profile','commercial','catalog','proof','operations','dossier','evidence']);
const roles=new Set(['owner','member','viewer']);
const exact=(obj,keys)=>obj&&typeof obj==='object'&&!Array.isArray(obj)&&Object.keys(obj).length===keys.length&&keys.every(k=>Object.hasOwn(obj,k));
const uuid=v=>typeof v==='string'&&UUID.test(v);
const time=v=>Number.isSafeInteger(v)&&v>0;
const atom=(v,max=255)=>typeof v==='string'&&v.length>0&&v.length<=max&&!/[\x00-\x20\x7f]/.test(v);
const req=v=>typeof v==='string'&&/^[a-zA-Z0-9_-]{8,80}$/.test(v);
const deny=()=>{throw new HttpError(403,'ACCESS_DENIED')};
const invalid=code=>{throw new HttpError(400,code)};
const conflict=()=>{throw new HttpError(409,'VERSION_OR_REQUEST_CONFLICT')};
const validateCorrelation=cid=>{if(!uuid(cid))invalid('INVALID_CORRELATION')};
const safePage=({before=null,limit=20}={})=>{
 if(before!==null&&(!Number.isSafeInteger(before)||before<1)||!Number.isSafeInteger(limit)||limit<1||limit>50)invalid('INVALID_PAGE');
 return {before,limit};
};
export function createLocalData(path,{clock=()=>Math.floor(Date.now()/1000)}={}){
 if(typeof path!=='string'||path.length===0||path===':memory:'||path.startsWith('file:'))throw Error('DURABLE_FILE_REQUIRED');
 const db=new DatabaseSync(path);
 try {
  db.exec('PRAGMA busy_timeout=3000;PRAGMA trusted_schema=OFF;');
  // Preflight before changing file mode or journal settings; recheck while holding migration lock.
  const preVersion=db.prepare('PRAGMA user_version').get().user_version;
  const preAppId=db.prepare('PRAGMA application_id').get().application_id;
  if(preVersion===0&&preAppId===0){
   if(db.prepare("SELECT count(*) n FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%'").get().n!==0)throw Error('NONEMPTY_DATABASE_UNSUPPORTED');
  }else if(![1,2,3].includes(preVersion)||preAppId!==APPLICATION_ID)throw Error('SCHEMA_VERSION_UNSUPPORTED');
  chmodSync(path,0o600); // local host owner only. Not a substitute for disk encryption.
  db.exec('PRAGMA foreign_keys=ON;PRAGMA recursive_triggers=ON;');
  const mode=db.prepare('PRAGMA journal_mode=WAL').get();
  if(mode.journal_mode!=='wal')throw Error('WAL_REQUIRED');
  db.exec('PRAGMA synchronous=FULL;');
  db.exec('BEGIN IMMEDIATE;');
  try{
   const version=db.prepare('PRAGMA user_version').get().user_version;
   const appId=db.prepare('PRAGMA application_id').get().application_id;
   if(version===0&&appId===0){
    if(db.prepare("SELECT count(*) n FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%'").get().n!==0)throw Error('NONEMPTY_DATABASE_UNSUPPORTED');
    db.exec(schema); db.exec('PRAGMA application_id='+APPLICATION_ID+'; PRAGMA user_version=1;');
   }else if(![1,2,3].includes(version)||appId!==APPLICATION_ID)throw Error('SCHEMA_VERSION_UNSUPPORTED');
   if(version<2){db.exec(portfolioSchema);db.exec('PRAGMA user_version=2;')}
   if(version<3){db.exec(dossierSchema);db.exec('PRAGMA user_version=3;')}
   db.exec('COMMIT;');
  }catch(e){db.exec('ROLLBACK;');throw e}
 }catch(e){db.close();throw e}
 let closed=false;
 const stmts=new Map();
 function stmt(sql){if(closed)throw Error('STORE_CLOSED');if(!stmts.has(sql))stmts.set(sql,db.prepare(sql));return stmts.get(sql)}
 const one=(sql,...args)=>stmt(sql).get(...args);
 const all=(sql,...args)=>stmt(sql).all(...args);
 const run=(sql,...args)=>stmt(sql).run(...args);
 const now=()=>{const v=clock();if(!time(v))throw Error('INVALID_CLOCK');return v};
 const iso=()=>new Date(now()*1000).toISOString();
 function tx(write,op){
  db.exec(write?'BEGIN IMMEDIATE':'BEGIN');
  try{const r=op();db.exec('COMMIT');return r}
  catch(e){db.exec('ROLLBACK');throw e}
 }
 function resolveIdentity({issuer,subject,tenantId,sessionId,issuedAt}={}){
  if(!atom(issuer,2048)||!atom(subject)||!uuid(tenantId)||!atom(sessionId)||!time(issuedAt))return null;
  const n=now();
  return one(`SELECT p.id principal_id,t.id tenant_id,m.role membership_role,p.status principal_status,
   m.status membership_status,s.status session_status,max(p.revoked_before,s.revoked_before) revoked_before
   FROM principal p JOIN membership m ON p.id=m.principal_id JOIN tenant t ON m.tenant_id=t.id
   JOIN identity_session s ON s.tenant_id=m.tenant_id AND s.principal_id=m.principal_id
   WHERE p.issuer=? AND p.subject=? AND t.id=? AND s.session_id=?
   AND p.status='active' AND m.status='active' AND t.status='active' AND s.status='active' AND s.expires_at>?
   AND ?>max(p.revoked_before,s.revoked_before) AND ?>=s.issued_at AND ?<=?`,issuer,subject,tenantId.toLowerCase(),sessionId,n,issuedAt,issuedAt,issuedAt,n+30)??null;
 }
 function active(ctx,write){
  if(!ctx||!uuid(ctx.tenantId)||!uuid(ctx.principalId)||!atom(ctx.sessionId)||!time(ctx.issuedAt)||!roles.has(ctx.role))deny();
  const t=ctx.tenantId.toLowerCase(),p=ctx.principalId.toLowerCase(),n=now();
  const row=one(`SELECT m.role FROM membership m JOIN principal p ON m.principal_id=p.id
   JOIN tenant t ON t.id=m.tenant_id JOIN identity_session s ON s.tenant_id=m.tenant_id AND s.principal_id=m.principal_id
   WHERE m.tenant_id=? AND m.principal_id=? AND s.session_id=?
   AND p.status='active' AND m.status='active' AND t.status='active' AND s.status='active' AND s.expires_at>?
   AND ?>max(p.revoked_before,s.revoked_before) AND ?>=s.issued_at AND ?<=?`,t,p,ctx.sessionId,n,ctx.issuedAt,ctx.issuedAt,ctx.issuedAt,n+30);
  if(!row||row.role!==ctx.role||write&&ctx.role==='viewer')deny();
  return [t,p];
 }
 const current=(t,p)=>one('SELECT version,payload,schema_version,created_at FROM profile_version WHERE tenant_id=? AND principal_id=? ORDER BY version DESC LIMIT 1',t,p);
 const profile=r=>toProfile(r?{...r,payload:JSON.parse(r.payload)}:null);
 const orderPublic=o=>({id:o.id,sku:o.sku,cycle:o.cycle,amountIRR:o.amount_irr,amountToman:o.amount_irr/10,provider:o.provider,status:o.status,receiptRef:o.receipt_ref,createdAt:o.created_at,updatedAt:o.updated_at,offerVersion:o.offer_version});
 const decisionPublic=r=>({id:r.id,profile_version:r.profile_version,choice:r.choice,source_version:r.source_version,exposure_bp:r.exposure_bp,created_at:r.created_at});
 // Local keyset monotonic counter by owner. Fixed table identifiers only.
 const sequenceTables=new Set(['consent_event','decision_snapshot','audit_event','mock_order','billing_event']);
 function next(table,t,p){if(!sequenceTables.has(table))throw Error('INVALID_TABLE');return one('SELECT coalesce(max(seq),0)+1 n FROM '+table+' WHERE tenant_id=? AND principal_id=?',t,p).n}
 function audit(t,p,id,action,outcome,target,cid,ts=iso()){
  run('INSERT INTO audit_event(tenant_id,principal_id,seq,id,action,outcome,target,ts,correlation) VALUES(?,?,?,?,?,?,?,?,?)',t,p,next('audit_event',t,p),id,action,outcome,target,ts,cid);
 }
 function billing(t,p,orderId,event,ts){
  run('INSERT INTO billing_event(tenant_id,principal_id,seq,order_id,event_type,created_at) VALUES(?,?,?,?,?,?)',t,p,next('billing_event',t,p),orderId,event,ts);
 }
 function scoped(ctx,write,op){return tx(write,()=>op(...active(ctx,write)))}
 function page(ctx,options,table,key,projection){
  const {before,limit}=safePage(options);
  return scoped(ctx,false,(t,p)=>{
   if(table!=='profile_version'&&!sequenceTables.has(table)||!['seq','version'].includes(key))throw Error('INVALID_TABLE');
   const cols=all('SELECT * FROM '+table+' WHERE tenant_id=? AND principal_id=? AND (? IS NULL OR '+key+'<?) ORDER BY '+key+' DESC LIMIT ?',t,p,before,before,limit+1);
   const v=cols.slice(0,limit);return {items:v.map(projection),nextBefore:cols.length>limit?v.at(-1)[key]:null};
  });
 }
 // Trusted fixture only. Never map this directly to a user-facing endpoint.
 function provisionSyntheticSession({issuer,subject,tenantId,sessionId,issuedAt,expiresAt,role='member',tenantKind='individual'}={}){
  if(!atom(issuer,2048)||!atom(subject)||!uuid(tenantId)||!atom(sessionId)||!time(issuedAt)||!time(expiresAt)||expiresAt<=issuedAt||expiresAt<=now()||issuedAt>now()+30||!roles.has(role)||!['individual','organization'].includes(tenantKind))invalid('INVALID_FIXTURE');
  const t=tenantId.toLowerCase();
  return tx(true,()=>{
   let tenant=one('SELECT * FROM tenant WHERE id=?',t);
   if(!tenant){run('INSERT INTO tenant(id,kind) VALUES(?,?)',t,tenantKind);tenant={kind:tenantKind,status:'active'}}
   if(tenant.kind!==tenantKind||tenant.status!=='active')deny();
   let principal=one('SELECT id,status,revoked_before FROM principal WHERE issuer=? AND subject=?',issuer,subject);
   if(!principal){principal={id:randomUUID(),status:'active',revoked_before:0};run('INSERT INTO principal(id,issuer,subject) VALUES(?,?,?)',principal.id,issuer,subject)}
   if(principal.status!=='active'||issuedAt<=principal.revoked_before)deny();
   const p=principal.id,member=one('SELECT role,status FROM membership WHERE tenant_id=? AND principal_id=?',t,p);
   if(!member){
    if(tenantKind==='individual'&&one('SELECT principal_id FROM membership WHERE tenant_id=? LIMIT 1',t))deny();
    run('INSERT INTO membership(tenant_id,principal_id,role) VALUES(?,?,?)',t,p,role);
   }else if(member.role!==role||member.status!=='active')deny();
   const old=one('SELECT * FROM identity_session WHERE session_id=?',sessionId);
   if(old){if(old.tenant_id!==t||old.principal_id!==p||old.status!=='active'||old.issued_at!==issuedAt||old.expires_at!==expiresAt)deny()}
   else run('INSERT INTO identity_session(tenant_id,principal_id,session_id,issued_at,expires_at) VALUES(?,?,?,?,?)',t,p,sessionId,issuedAt,expiresAt);
   return {principalId:p,tenantId:t,role,sessionId};
  });
 }
 function revokeSyntheticSession({issuer,subject,tenantId,sessionId,revokedAt=now()}={}){
  if(!atom(issuer,2048)||!atom(subject)||!atom(sessionId)||(tenantId!==undefined&&!uuid(tenantId))||!time(revokedAt)||revokedAt>now()+30)invalid('INVALID_FIXTURE');
  return tx(true,()=>{
   const p=one('SELECT id FROM principal WHERE issuer=? AND subject=?',issuer,subject);
   if(!p)return false;
   const args=[p.id,sessionId,tenantId===undefined?null:tenantId.toLowerCase(),tenantId===undefined?null:tenantId.toLowerCase()];
   const row=one('SELECT status FROM identity_session WHERE principal_id=? AND session_id=? AND (? IS NULL OR tenant_id=?)',...args);
   if(!row)return false;
   if(row.status!=='revoked')run("UPDATE identity_session SET status='revoked',revoked_before=max(revoked_before,?) WHERE principal_id=? AND session_id=? AND (? IS NULL OR tenant_id=?)",revokedAt,...args);
   return true;
  });
 }
 const planFields=['targetIRR','monthlyContributionIRR','reserveIRR','maxDrawdownBP','horizonMonths'];
 const emptyPlan=()=>({version:0,profileVersion:0,values:Object.fromEntries(planFields.map(k=>[k,null])),createdAt:null});
 const planView=r=>r?{version:r.version,profileVersion:r.profile_version,values:JSON.parse(r.payload),createdAt:r.created_at,correlation:r.correlation}:emptyPlan();
 const planCurrent=(t,p)=>one('SELECT * FROM investment_plan_version WHERE tenant_id=? AND principal_id=? ORDER BY version DESC LIMIT 1',t,p);
 const changeSet=(prior,current)=>Object.keys(current).filter(k=>current[k]!==prior[k]).map(k=>({field:k,before:prior[k]??null,after:current[k]}));
 const dossierTables={profiles:['profile_version','version'],plans:['investment_plan_version','version'],ledger:['portfolio_event','seq'],consents:['consent_event','seq'],decisions:['decision_snapshot','seq'],audit:['audit_event','seq'],billing:['billing_event','seq'],orders:['mock_order','seq'],sessions:['identity_session','rowid'],sessionEvents:['identity_lifecycle_event','seq']};
 function dossierProjection(kind,r,t,p){
  const at=r.created_at??r.ts??null;
  if(kind==='profiles'){const data=profile(r),prior=one('SELECT * FROM profile_version WHERE tenant_id=? AND principal_id=? AND version=?',t,p,r.version-1);return {sequence:r.version,at,kind:'profile.version',data,changes:changeSet(prior?profile(prior).values:DEFAULT_PROFILE,data.values)}}
  if(kind==='plans'){const data=planView(r),prior=one('SELECT * FROM investment_plan_version WHERE tenant_id=? AND principal_id=? AND version=?',t,p,r.version-1);return {sequence:r.version,at,kind:'investment.plan.version',data,changes:changeSet(planView(prior).values,data.values)}}
  if(kind==='ledger')return {sequence:r.seq,at,kind:'ledger.event',data:JSON.parse(r.payload),correlation:r.correlation};
  if(kind==='consents')return {sequence:r.seq,at,kind:'consent.event',data:{profileVersion:r.profile_version,purpose:r.purpose,granted:!!r.granted,noticeVersion:r.notice_version}};
  if(kind==='decisions')return {sequence:r.seq,at,kind:'legacy.synthetic.decision',data:decisionPublic(r)};
  if(kind==='audit')return {sequence:r.seq,at,kind:r.action,data:{outcome:r.outcome,target:r.target},correlation:r.correlation};
  if(kind==='orders')return {sequence:r.seq,at,kind:'mock.order',data:orderPublic(r)};
  if(kind==='billing')return {sequence:r.seq,at,kind:'mock.billing',data:{orderId:r.order_id,event:r.event_type}};
  if(kind==='sessionEvents')return {sequence:r.seq,at:new Date(r.occurred_epoch*1000).toISOString(),kind:'session.'+r.event_type,data:{origin:r.origin,expiresAt:new Date(r.expires_epoch*1000).toISOString()}};
  if(kind==='sessions')return {sequence:r.rowid,at:new Date(r.issued_at*1000).toISOString(),kind:'session.lifecycle',data:{issuedAt:new Date(r.issued_at*1000).toISOString(),expiresAt:new Date(r.expires_at*1000).toISOString(),status:r.status,revokedAt:r.revoked_before?new Date(r.revoked_before*1000).toISOString():null}};
  throw Error('INVALID_DOSSIER');
 }
 return Object.freeze({
  resolveIdentity,provisionSyntheticSession,revokeSyntheticSession,provisionSession:provisionSyntheticSession,revokeSession:revokeSyntheticSession,
  getInvestmentPlan(ctx){return scoped(ctx,false,(t,p)=>planView(planCurrent(t,p)))},
  appendInvestmentPlan(ctx,body,cid){
   validateCorrelation(cid);
   if(!exact(body,['expectedVersion','requestId','values'])||!Number.isSafeInteger(body.expectedVersion)||body.expectedVersion<0||!uuid(body.requestId)||!exact(body.values,planFields))invalid('INVALID_INVESTMENT_PLAN');
   const values=Object.fromEntries(planFields.map(k=>[k,body.values[k]]));
   for(const [k,v] of Object.entries(values)){const max=k==='maxDrawdownBP'?10000:k==='horizonMonths'?600:1e15;if(v!==null&&(!Number.isSafeInteger(v)||v<0||v>max))invalid('INVALID_INVESTMENT_PLAN')}
   const payload=JSON.stringify(values),requestId=body.requestId.toLowerCase();
   return scoped(ctx,true,(t,p)=>{
    const prior=one('SELECT * FROM investment_plan_version WHERE tenant_id=? AND principal_id=? AND request_id=?',t,p,requestId);
    if(prior){if(prior.version!==body.expectedVersion+1||prior.payload!==payload)conflict();return planView(prior)}
    const version=(planCurrent(t,p)?.version??0)+1;if(version!==body.expectedVersion+1)conflict();
    const pv=current(t,p)?.version??0;run('INSERT INTO investment_plan_version VALUES(?,?,?,?,?,?,?,?)',t,p,version,requestId,pv,payload,iso(),cid);return planView(planCurrent(t,p));
   });
  },
  dossierSummary(ctx){return scoped(ctx,false,(t,p)=>({classification:'LOCAL_SYNTHETIC_PERSONAL',profile:profile(current(t,p)),plan:planView(planCurrent(t,p)),counts:Object.fromEntries(Object.entries(dossierTables).map(([k,[table]])=>[k,one('SELECT count(*) n FROM '+table+' WHERE tenant_id=? AND principal_id=?',t,p).n]))}))},
  dossierPage(ctx,kind,opts){
   if(!Object.hasOwn(dossierTables,kind))invalid('INVALID_DOSSIER_KIND');
   const {before,limit}=safePage(opts),[table,key]=dossierTables[kind];
   return scoped(ctx,false,(t,p)=>{const rows=kind==='sessions'?all('WITH owned AS (SELECT row_number() OVER (ORDER BY rowid) rowid,* FROM identity_session WHERE tenant_id=? AND principal_id=?) SELECT * FROM owned WHERE (? IS NULL OR rowid<?) ORDER BY rowid DESC LIMIT ?',t,p,before,before,limit+1):all('SELECT * FROM '+table+' WHERE tenant_id=? AND principal_id=? AND (? IS NULL OR '+key+'<?) ORDER BY '+key+' DESC LIMIT ?',t,p,before,before,limit+1);const items=rows.slice(0,limit);return {kind,items:items.map(r=>dossierProjection(kind,r,t,p)),nextBefore:rows.length>limit?items.at(-1)[key]:null}})
  },
  getLedger(ctx,{sourceVersion='initial',before=null,limit=20}={}){
   safePage({before,limit});
   return scoped(ctx,false,(t,p)=>{
    const rows=all('SELECT * FROM portfolio_event WHERE tenant_id=? AND principal_id=? ORDER BY seq',t,p);
    const summary=summarizeLedger(rows.map(r=>parseLedgerEvent(JSON.parse(r.payload))),sourceVersion);
    const pageRows=rows.filter(r=>before===null||r.seq<before).reverse().slice(0,limit+1);
    const publicRows=pageRows.slice(0,limit).map(r=>({seq:r.seq,...JSON.parse(r.payload),createdAt:r.created_at,correlation:r.correlation}));
    return {...summary,events:publicRows,nextBefore:pageRows.length>limit?publicRows.at(-1).seq:null};
   });
  },
  appendLedger(ctx,body,cid){
   validateCorrelation(cid);body=parseLedgerEvent(body);
   return scoped(ctx,true,(t,p)=>{
    const payload=JSON.stringify(body),rows=all('SELECT * FROM portfolio_event WHERE tenant_id=? AND principal_id=? ORDER BY seq',t,p);
    const prior=rows.find(r=>r.request_id===body.requestId);
    if(prior){
     if(prior.payload!==payload)conflict();
     return {seq:prior.seq,...JSON.parse(prior.payload),createdAt:prior.created_at,correlation:prior.correlation};
    }
    if(body.expectedVersion!==rows.length)conflict();
    if(rows.length>=MAX_EVENTS)throw new HttpError(409,'LEDGER_CAPACITY');
    // Replay the whole capped owner journal and validate before inserting. No mutable cached holdings.
    summarizeLedger([...rows.map(r=>parseLedgerEvent(JSON.parse(r.payload))),body]);
    const ts=iso(),seq=rows.length+1;
    run('INSERT INTO portfolio_event(tenant_id,principal_id,seq,request_id,payload,created_at,correlation) VALUES(?,?,?,?,?,?,?)',t,p,seq,body.requestId,payload,ts,cid);
    return {seq,...body,createdAt:ts,correlation:cid};
   });
  },
  getProfile(ctx){return scoped(ctx,false,(t,p)=>profile(current(t,p)))},
  listProfiles(ctx,opts){return page(ctx,opts,'profile_version','version',profile)},
  appendProfile(ctx,body,cid){
   validateCorrelation(cid);body=parseProfile(body);body.requestId=body.requestId.toLowerCase();
   return scoped(ctx,true,(t,p)=>{
    const payload=JSON.stringify(body.values);
    const prev=one('SELECT * FROM profile_version WHERE tenant_id=? AND principal_id=? AND request_id=?',t,p,body.requestId);
    if(prev){if(prev.version!==body.expectedVersion+1||prev.payload!==payload)conflict();return profile(prev)}
    const old=current(t,p),version=(old?.version??0)+1;
    if(body.expectedVersion!==version-1)conflict();
    const ts=iso();
    run('INSERT INTO profile_version(tenant_id,principal_id,version,request_id,payload,schema_version,created_at) VALUES(?,?,?,?,?,1,?)',t,p,version,body.requestId,payload,ts);
    audit(t,p,'profile:'+body.requestId,'profile.version.create','ok','profile:'+version,cid,ts);
    const oldValues=old?JSON.parse(old.payload):{};
    for(const [key,purpose] of [['researchConsent','research'],['activityConsent','activity']]){
     if(!old||oldValues[key]!==body.values[key]){
      run('INSERT INTO consent_event(tenant_id,principal_id,seq,profile_version,purpose,granted,notice_version,created_at) VALUES(?,?,?,?,?,?,?,?)',t,p,next('consent_event',t,p),version,purpose,Number(body.values[key]),'profile-v1-local-candidate',ts);
      audit(t,p,'consent:'+body.requestId+':'+purpose,'consent.recorded','ok','consent:'+version+':'+purpose,cid,ts);
     }
    }
    return profile(current(t,p));
   });
  },
  listConsent(ctx,opts){return page(ctx,opts,'consent_event','seq',r=>({profileVersion:r.profile_version,purpose:r.purpose,granted:!!r.granted,noticeVersion:r.notice_version,createdAt:r.created_at}))},
  listAudit(ctx,opts){return page(ctx,opts,'audit_event','seq',r=>({action:r.action,outcome:r.outcome,target:r.target,ts:r.ts,correlation:r.correlation}))},
  appendDecision(ctx,body,cid){
   validateCorrelation(cid);
   if(!exact(body,['requestId','choice','sourceVersion'])||!req(body.requestId)||!['review','no-action'].includes(body.choice)||!['initial','corrected'].includes(body.sourceVersion))invalid('INVALID_DECISION');
   return scoped(ctx,true,(t,p)=>{
    const prior=one('SELECT * FROM decision_snapshot WHERE tenant_id=? AND principal_id=? AND id=?',t,p,body.requestId);
    if(prior){if(prior.choice!==body.choice||prior.source_version!==body.sourceVersion)conflict();return decisionPublic(prior)}
    const v=current(t,p);if(!v)throw new HttpError(409,'PROFILE_REQUIRED');
    const ts=iso();run('INSERT INTO decision_snapshot(tenant_id,principal_id,seq,id,profile_version,choice,source_version,exposure_bp,created_at) VALUES(?,?,?,?,?,?,?,?,?)',t,p,next('decision_snapshot',t,p),body.requestId,v.version,body.choice,body.sourceVersion,body.sourceVersion==='initial'?1800:1650,ts);
    audit(t,p,'decision:'+body.requestId,'decision.create','ok','decision',cid,ts);
    return decisionPublic(one('SELECT * FROM decision_snapshot WHERE tenant_id=? AND principal_id=? AND id=?',t,p,body.requestId));
   });
  },
  listDecisions(ctx,opts){return page(ctx,opts,'decision_snapshot','seq',decisionPublic)},
  recordActivity(ctx,body,cid){
   validateCorrelation(cid);
   if(!exact(body,['requestId','page'])||!req(body.requestId)||!PAGES.has(body.page))invalid('INVALID_ACTIVITY');
   // Viewing activity can be recorded by any currently active role, after explicit consent.
   return tx(true,()=>{
    const [t,p]=active(ctx,false),v=current(t,p);if(!v||!JSON.parse(v.payload).activityConsent)return {recorded:false};
    const old=one('SELECT target FROM audit_event WHERE tenant_id=? AND principal_id=? AND id=?',t,p,'view:'+body.requestId);
    if(old){if(old.target!==body.page)conflict();return {recorded:true}}
    audit(t,p,'view:'+body.requestId,'view','ok',body.page,cid);return {recorded:true};
   });
  },
  createMockOrder(ctx,body,cid){
   validateCorrelation(cid);
   if(!exact(body,['requestId','sku','cycle'])||!req(body.requestId)||!Object.hasOwn(PLANS,body.sku)||!Object.hasOwn(PLANS[body.sku],body.cycle))invalid('INVALID_OFFER');
   return scoped(ctx,true,(t,p)=>{
    const prior=one('SELECT * FROM mock_order WHERE tenant_id=? AND principal_id=? AND request_id=?',t,p,body.requestId);
    if(prior){if(prior.sku!==body.sku||prior.cycle!==body.cycle)conflict();return orderPublic(prior)}
    const id=randomUUID(),ts=iso(),authority='mock-'+randomUUID(),amount=PLANS[body.sku][body.cycle];
    run('INSERT INTO mock_order(tenant_id,principal_id,seq,id,request_id,sku,cycle,offer_version,amount_irr,provider,authority,status,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',t,p,next('mock_order',t,p),id,body.requestId,body.sku,body.cycle,OFFER,amount,'MOCK_ONLY',authority,'pending',ts,ts);
    billing(t,p,id,'created',ts);audit(t,p,'order:'+body.requestId,'payment.order.create','pending','order:'+id,cid,ts);
    return orderPublic(one('SELECT * FROM mock_order WHERE tenant_id=? AND principal_id=? AND id=?',t,p,id));
   });
  },
  verifyMockOrder(ctx,body,cid){
   validateCorrelation(cid);
   if(!exact(body,['orderId','scenario'])||!uuid(body.orderId)||!['success','mismatch','cancel'].includes(body.scenario))invalid('INVALID_SCENARIO');
   return scoped(ctx,true,(t,p)=>{
    const row=one('SELECT * FROM mock_order WHERE tenant_id=? AND principal_id=? AND id=?',t,p,body.orderId.toLowerCase());
    if(!row)throw new HttpError(404,'ORDER_NOT_FOUND');
    if(row.status!=='pending')return orderPublic(row);
    const proof={authority:row.authority,amount:body.scenario==='mismatch'?row.amount_irr+10:row.amount_irr,result:body.scenario==='cancel'?'failed':'success',reference:'mock-ref-'+row.id};
    const status=proof.result!=='success'?'failed':proof.amount!==row.amount_irr||proof.authority!==row.authority?'review':'verified';
    const receipt=status==='verified'?proof.reference:null,ts=iso();
    const updated=run("UPDATE mock_order SET status=?,receipt_ref=?,updated_at=? WHERE tenant_id=? AND principal_id=? AND id=? AND status='pending'",status,receipt,ts,t,p,row.id);
    if(updated.changes!==1)conflict();
    billing(t,p,row.id,status,ts);audit(t,p,'verify:'+row.id,'payment.verify',status,'order:'+row.id,cid,ts);
    return orderPublic(one('SELECT * FROM mock_order WHERE tenant_id=? AND principal_id=? AND id=?',t,p,row.id));
   });
  },
  listMockOrders(ctx,opts){return page(ctx,opts,'mock_order','seq',orderPublic)},
  close(){if(!closed){db.close();closed=true;stmts.clear()}}
 });
}
