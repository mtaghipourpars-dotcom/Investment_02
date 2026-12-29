// A standalone, synthetic, durable payment reference. Not a live PSP connector.
// A provider adapter is server-owned; only a verified response can release a service grant.
import {DatabaseSync} from 'node:sqlite';
import {readFileSync,chmodSync} from 'node:fs';
import {randomUUID} from 'node:crypto';
import {authorize} from '../identity/identity.mjs';
import {HttpError,UUID} from '../app/profile.mjs';
const schema=readFileSync(new URL('./schema.sql',import.meta.url),'utf8');
const APP_ID=0x49325041;
export const OFFER_VERSION='IR-2026-12-28-candidate-01';
export const OFFER=Object.freeze({plus:Object.freeze({month:3900000,year:39000000}),pro:Object.freeze({month:8900000,year:89000000}),report:Object.freeze({once:1490000})});
export const PLAN_LIMITS=Object.freeze({base:Object.freeze({portfolios:1,monitorRules:3,researchCredits:0}),plus:Object.freeze({portfolios:3,monitorRules:15,researchCredits:10}),pro:Object.freeze({portfolios:10,monitorRules:60,researchCredits:40})});
const PLAN_RANK=Object.freeze({base:0,plus:1,pro:2});
const exact=(v,ks)=>v&&typeof v==='object'&&!Array.isArray(v)&&Object.keys(v).length===ks.length&&ks.every(k=>Object.hasOwn(v,k));
const atom=v=>typeof v==='string'&&/^[A-Za-z0-9_-]{8,128}$/.test(v);
const uuid=v=>typeof v==='string'&&UUID.test(v);
const fail=(s,c)=>{throw new HttpError(s,c)};
function quote(sku,cycle){if(typeof sku!=='string'||typeof cycle!=='string'||!Object.hasOwn(OFFER,sku)||!Object.hasOwn(OFFER[sku],cycle))fail(400,'INVALID_OFFER');return OFFER[sku][cycle]}
function actorScope(actor,action){authorize(actor,action,{tenantId:actor?.tenantId,principalId:actor?.principalId});return [actor.tenantId,actor.principalId]}
const publicOrder=o=>({id:o.id,sku:o.sku,cycle:o.cycle,offerVersion:o.offer_version,amountIRR:o.amount_irr,amountToman:o.amount_irr/10,status:o.status,receiptRef:o.receipt_ref,createdAt:o.created_at,updatedAt:o.updated_at,synthetic:true});
function openDatabase(path){
 if(typeof path!=='string'||!path||path===':memory:'||path.startsWith('file:'))throw Error('DURABLE_FILE_REQUIRED');
 const db=new DatabaseSync(path);
 try{
  db.exec('PRAGMA busy_timeout=3000; PRAGMA trusted_schema=OFF; PRAGMA foreign_keys=ON; PRAGMA recursive_triggers=ON;');
  const identify=()=>{const id=db.prepare('PRAGMA application_id').get().application_id;const v=db.prepare('PRAGMA user_version').get().user_version;return [id,v]};
  const check=()=>{const [id,v]=identify();if(id===APP_ID&&v===1)return false;if(id===0&&v===0&&db.prepare("SELECT count(*) n FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%'").get().n===0)return true;throw Error('INVALID_PAYMENT_DATABASE')};
  check();chmodSync(path,0o600);
  if(db.prepare('PRAGMA journal_mode=WAL').get().journal_mode!=='wal')throw Error('WAL_REQUIRED');
  db.exec('PRAGMA synchronous=FULL; BEGIN IMMEDIATE;');
  try{if(check())db.exec(schema+'\nPRAGMA application_id='+APP_ID+'; PRAGMA user_version=1;');db.exec('COMMIT')}catch(e){db.exec('ROLLBACK');throw e}
  return db;
 }catch(e){db.close();throw e}
}
export function createPaymentReference({path,provider,clock=()=>Math.floor(Date.now()/1000),mode,callbackUrl}){
 if(mode!=='synthetic'||provider?.mode!=='synthetic'||typeof provider.request!=='function'||typeof provider.verify!=='function')throw Error('SYNTHETIC_MODE_REQUIRED');
 // This reference cannot be configured to redirect to a real bank or send merchant credentials.
 let callback;try{callback=new URL(callbackUrl)}catch{throw Error('INVALID_CALLBACK')}
 if(callback.protocol!=='http:'||callback.hostname!=='127.0.0.1'||callback.username||callback.password||callback.search||callback.hash||callback.pathname!=='/payment/callback')throw Error('LOOPBACK_CALLBACK_REQUIRED');
 const db=openDatabase(path);
 const one=(s,...a)=>db.prepare(s).get(...a),all=(s,...a)=>db.prepare(s).all(...a),run=(s,...a)=>db.prepare(s).run(...a);
 const now=()=>{const n=clock();if(!Number.isSafeInteger(n)||n<1||n>4e9)throw Error('INVALID_CLOCK');return n};
 function tx(f){db.exec('BEGIN IMMEDIATE');try{const r=f();db.exec('COMMIT');return r}catch(e){db.exec('ROLLBACK');throw e}}
 const get=id=>one('SELECT * FROM payment_order WHERE id=?',id);
 const event=(id,type,at)=>run('INSERT INTO payment_event(order_id,event,at) VALUES(?,?,?)',id,type,at);
 function findOwned(actor,id,action){const [t,p]=actorScope(actor,action);if(!uuid(id))fail(400,'INVALID_ORDER');const o=one('SELECT * FROM payment_order WHERE id=? AND tenant_id=? AND principal_id=?',id,t,p);if(!o)fail(404,'NOT_FOUND');return o}
 async function initiate(actor,input){
  const [t,p]=actorScope(actor,'billing:write');
  if(!exact(input,['requestId','sku','cycle','offerVersion'])||!uuid(input.requestId)||input.offerVersion!==OFFER_VERSION)fail(400,'INVALID_OFFER_REQUEST');
  const amount=quote(input.sku,input.cycle);
  let o=tx(()=>{const old=one('SELECT * FROM payment_order WHERE tenant_id=? AND principal_id=? AND request_id=?',t,p,input.requestId.toLowerCase());
   if(old){if(old.sku!==input.sku||old.cycle!==input.cycle||old.offer_version!==input.offerVersion)fail(409,'REQUEST_CONFLICT');return old}
   const id=randomUUID(),at=now();run('INSERT INTO payment_order(id,tenant_id,principal_id,request_id,sku,cycle,offer_version,amount_irr,status,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)',id,t,p,input.requestId.toLowerCase(),input.sku,input.cycle,input.offerVersion,amount,'created',at,at);event(id,'order.created',at);return get(id)
  });
  // Exactly one caller claims creation before performing I/O. If the gateway outcome is ambiguous,
  // never create another authority blindly. Staff must reconcile the original order externally.
  const claimed=tx(()=>{const at=now();const r=run("UPDATE payment_order SET status='requesting',updated_at=? WHERE id=? AND status='created'",at,o.id);if(r.changes)event(o.id,'gateway.requesting',at);return r.changes===1});
  if(claimed){try{
    const result=await provider.request({orderId:o.id,amountToman:amount/10,callbackUrl:callback.href});
    if(!exact(result,['authority'])||!atom(result.authority))throw Error('INVALID_PROVIDER_RESPONSE');
    tx(()=>{const at=now();run("UPDATE payment_order SET status='awaiting',authority=?,updated_at=? WHERE id=? AND status='requesting'",result.authority,at,o.id);event(o.id,'gateway.awaiting',at)});
   }catch{tx(()=>{const at=now();const r=run("UPDATE payment_order SET status='review',updated_at=? WHERE id=? AND status='requesting'",at,o.id);if(r.changes)event(o.id,'gateway.review',at)});}
  }
  o=get(o.id);return {...publicOrder(o),authority:o.status==='awaiting'?o.authority:null};
 }
 async function callbackSignal(input){
  // Browser return is an untrusted signal. No amount/status/receipt accepted from browser.
  if(!exact(input,['orderId','authority'])||!uuid(input.orderId)||!atom(input.authority))fail(400,'INVALID_CALLBACK');
  let o=one('SELECT * FROM payment_order WHERE id=? AND authority=?',input.orderId,input.authority);
  if(!o)fail(404,'NOT_FOUND');
  if(o.status==='verified')return {accepted:true,synthetic:true};
  if(o.status!=='awaiting')fail(409,'ORDER_NOT_READY');
  let result;try{result=await provider.verify({orderId:o.id,authority:o.authority,amountToman:o.amount_irr/10})}catch{fail(503,'VERIFY_UNAVAILABLE')}
  if(!exact(result,['verified','orderId','authority','amountToman','receiptRef'])||result.verified!==true||result.orderId!==o.id||result.authority!==o.authority||result.amountToman!==o.amount_irr/10||!atom(result.receiptRef))fail(409,'NOT_VERIFIED');
  tx(()=>{
   o=get(o.id);if(o.status==='verified'){if(o.receipt_ref!==result.receiptRef)fail(409,'RECEIPT_CONFLICT');return}
   if(o.status!=='awaiting'||o.authority!==result.authority)fail(409,'ORDER_NOT_READY');
   if(one('SELECT id FROM payment_order WHERE receipt_ref=?',result.receiptRef))fail(409,'RECEIPT_CONFLICT');
   const checked=now();run("UPDATE payment_order SET status='verified',receipt_ref=?,updated_at=? WHERE id=?",result.receiptRef,checked,o.id);
   event(o.id,'payment.verified',checked);
   const starts=o.sku==='report'?checked:Math.max(checked,one('SELECT coalesce(max(expires_at),0) last FROM service_grant WHERE tenant_id=? AND principal_id=? AND sku=?',o.tenant_id,o.principal_id,o.sku).last);
   const expires=o.sku==='report'?null:starts+(o.cycle==='year'?365:30)*86400;
   run('INSERT INTO service_grant(order_id,tenant_id,principal_id,sku,starts_at,expires_at) VALUES(?,?,?,?,?,?)',o.id,o.tenant_id,o.principal_id,o.sku,starts,expires);
  });
  // No identity, order facts or receipt leaked to unauthenticated callback caller.
  return {accepted:true,synthetic:true};
 }
 function reconcile(rows){
  // Internal operator action only; provider-sourced statement is a read-only input, never a proof of payment for fulfillment.
  if(!Array.isArray(rows)||rows.length>10000)fail(400,'INVALID_STATEMENT');
  const local=all("SELECT id,authority,receipt_ref,amount_irr FROM payment_order WHERE status='verified'");
  const byRef=new Map(local.map(o=>[o.receipt_ref,o]));const seen=new Set(),matched=new Set(),issues=[];
  for(const [index,r] of rows.entries()){
   if(!exact(r,['orderId','authority','receiptRef','amountToman'])||!uuid(r.orderId)||!atom(r.authority)||!atom(r.receiptRef)||!Number.isSafeInteger(r.amountToman)||r.amountToman<=0){issues.push({index,type:'INVALID_ROW'});continue}
   if(seen.has(r.receiptRef)){issues.push({index,type:'DUPLICATE_STATEMENT_RECEIPT'});continue}seen.add(r.receiptRef);
   const o=byRef.get(r.receiptRef);if(!o){issues.push({index,type:'UNKNOWN_RECEIPT'});continue}
   if(r.orderId!==o.id||r.authority!==o.authority||r.amountToman!==o.amount_irr/10){issues.push({index,type:'STATEMENT_MISMATCH'});continue}
   matched.add(r.receiptRef);
  }
  for(const o of local)if(!matched.has(o.receipt_ref))issues.push({orderId:o.id,type:'LOCAL_MISSING_MATCH'});
  return {synthetic:true,verifiedOrders:local.length,matched:matched.size,issues};
 }
 // Effective access evaluated on every call against the server clock. Historical grants
 // are never deleted and the limits here are policy metadata, not usage counters.
 function effectiveEntitlement(actor){
  const [t,p]=actorScope(actor,'billing:read'),asOf=now();
  const rows=all("SELECT sku,max(expires_at) AS expires_at FROM service_grant WHERE tenant_id=? AND principal_id=? AND sku IN('plus','pro') AND starts_at<=? AND expires_at>? GROUP BY sku",t,p,asOf,asOf);
  const active=rows.find(x=>x.sku==='pro')??rows.find(x=>x.sku==='plus');const tier=active?.sku??'base';
  const receipts=one("SELECT count(*) n FROM service_grant WHERE tenant_id=? AND principal_id=? AND sku='report'",t,p).n;
  return {synthetic:true,asOf,tier,activeGrantExpiresAt:active?.expires_at??null,limits:PLAN_LIMITS[tier],verifiedReportReceipts:receipts};
 }
 function assertTier(actor,minimum){
  if(typeof minimum!=='string'||!Object.hasOwn(PLAN_RANK,minimum))fail(403,'ACCESS_DENIED');
  const effective=effectiveEntitlement(actor);if(PLAN_RANK[effective.tier]<PLAN_RANK[minimum])fail(403,'ACCESS_DENIED');return effective;
 }
 return Object.freeze({initiate,callbackSignal,reconcile,effectiveEntitlement,assertTier,
  getOrder(actor,id){const o=findOwned(actor,id,'billing:read');return {...publicOrder(o),authority:o.status==='awaiting'?o.authority:null}},
  grants(actor){const [t,p]=actorScope(actor,'billing:read');return all('SELECT order_id,sku,starts_at,expires_at FROM service_grant WHERE tenant_id=? AND principal_id=? ORDER BY starts_at,order_id',t,p)},
  events(actor,id){const o=findOwned(actor,id,'billing:read');return all('SELECT event,at FROM payment_event WHERE order_id=? ORDER BY seq',o.id)},
  close(){db.close()}
 });
}
// Controlled in-process synthetic PSP. The customer return cannot mark payment successful.
export function createSyntheticProvider(){
 const rows=new Map();let requests=0,verifications=0;
 return Object.freeze({mode:'synthetic',requestCount:()=>requests,verifyCount:()=>verifications,
  async request({orderId,amountToman}){requests++;const authority='synthetic-'+randomUUID();rows.set(authority,{orderId,amountToman,authority,receiptRef:null});return {authority}},
  async verify({orderId,amountToman,authority}){verifications++;const r=rows.get(authority);return {verified:!!r?.receiptRef&&r.orderId===orderId&&r.amountToman===amountToman,orderId,amountToman:r?.amountToman??null,authority,receiptRef:r?.receiptRef??null}},
  markSyntheticPaid(authority){const r=rows.get(authority);if(!r)throw Error('UNKNOWN_AUTHORITY');r.receiptRef??='receipt-'+randomUUID()},
  statement(){return [...rows.values()].filter(r=>r.receiptRef).map(r=>({...r}))}
 });
}
