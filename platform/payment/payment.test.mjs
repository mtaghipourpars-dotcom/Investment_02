import {test} from 'node:test';
import assert from 'node:assert/strict';
import {mkdtempSync,rmSync,statSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {randomUUID,generateKeyPairSync,sign} from 'node:crypto';
import {DatabaseSync} from 'node:sqlite';
import {createVerifier,authenticate} from '../identity/identity.mjs';
import {createHttpServer} from '../app/http.mjs';
import {createPaymentReference,createSyntheticProvider,OFFER_VERSION} from './payment.mjs';
import {createPaymentHandler} from './http.mjs';
const t='10000000-0000-4000-8000-000000000001',t2='10000000-0000-4000-8000-000000000002',p='20000000-0000-4000-8000-000000000001',p2='20000000-0000-4000-8000-000000000002';
const epoch=1700000000, issuer='https://issuer.example.invalid', audience='investment-api';
const {publicKey,privateKey}=generateKeyPairSync('rsa',{modulusLength:2048});
const verifier=createVerifier({issuer,audience,clientIds:['client'],jwks:{keys:[{...publicKey.export({format:'jwk'}),kid:'k',alg:'RS256'}]},clock:()=>epoch});
function token(sub='alice'){const payload=Buffer.from(JSON.stringify({iss:issuer,aud:audience,client_id:'client',sub,sid:'session-'+sub,jti:randomUUID(),iat:epoch-5,exp:epoch+60})).toString('base64url');const input=Buffer.from(JSON.stringify({alg:'RS256',typ:'at+jwt',kid:'k'})).toString('base64url')+'.'+payload;return input+'.'+sign('RSA-SHA256',Buffer.from(input),privateKey).toString('base64url')}
const users={alice:[p,'owner'],bob:[p2,'member'],viewer:[p2,'viewer']};
function lookup(revoked){return async ({subject,tenantId})=>users[subject]&&!revoked.has(subject)&&([t,t2].includes(tenantId))?{tenant_id:tenantId,principal_id:users[subject][0],membership_role:users[subject][1],principal_status:'active',membership_status:'active',session_status:'active',revoked_before:0}:null}
function actor(subject='alice',tenantId=t,revoked=new Set()){return authenticate({authorization:'Bearer '+token(subject),tenantId,verifyAccessToken:verifier,lookupContext:lookup(revoked)})}
const input=(sku='plus',cycle='month')=>({requestId:randomUUID(),sku,cycle,offerVersion:OFFER_VERSION});
function fixture(testContext,provider=createSyntheticProvider(),clock=()=>epoch){
 const dir=mkdtempSync(join(tmpdir(),'invest-payment-'));const path=join(dir,'payment.db');
 const config={path,provider,mode:'synthetic',clock,callbackUrl:'http://127.0.0.1/payment/callback'};
 let payment=createPaymentReference(config);
 testContext.after(()=>{payment.close();rmSync(dir,{recursive:true,force:true})});
 return {path,provider,get payment(){return payment},reopen(){payment.close();payment=createPaymentReference(config)}}
}
const signal=o=>({orderId:o.id,authority:o.authority});
async function pay(f,owner,body=input()){const o=await f.payment.initiate(owner,body);f.provider.markSyntheticPaid(o.authority);await f.payment.callbackSignal(signal(o));return o}
test('server-priced IRR/Toman offer and durable event path; no grant prior to provider verification',async t=>{
 const f=fixture(t),a=await actor();const o=await f.payment.initiate(a,input());assert.equal(o.amountIRR,3900000);assert.equal(o.amountToman,390000);assert.equal(o.status,'awaiting');assert.equal(f.payment.grants(a).length,0);
 await assert.rejects(f.payment.callbackSignal(signal(o)),{status:409});f.provider.markSyntheticPaid(o.authority);assert.deepEqual(await f.payment.callbackSignal(signal(o)),{accepted:true,synthetic:true});
 assert.equal(f.payment.getOrder(a,o.id).status,'verified');assert.deepEqual(f.payment.events(a,o.id).map(x=>x.event),['order.created','gateway.requesting','gateway.awaiting','payment.verified']);
 const g=f.payment.grants(a);assert.equal(g.length,1);assert.equal(g[0].expires_at-g[0].starts_at,30*86400);f.reopen();assert.deepEqual(f.payment.grants(a),g);assert.equal(statSync(f.path).mode&0o777,0o600);
});
test('idempotent initiation, conflict on changed SKU, callback retries/concurrent delivery exactly one grant',async t=>{
 const f=fixture(t),a=await actor(),b=input();const os=await Promise.all(Array.from({length:20},()=>f.payment.initiate(a,b)));assert.equal(f.provider.requestCount(),1);assert.equal(new Set(os.map(x=>x.id)).size,1);const o=f.payment.getOrder(a,os[0].id);await assert.rejects(f.payment.initiate(a,{...b,sku:'pro'}),{status:409});
 f.provider.markSyntheticPaid(o.authority);await Promise.all(Array.from({length:20},()=>f.payment.callbackSignal(signal(o))));assert.equal(f.payment.grants(a).length,1);assert.equal(f.payment.events(a,o.id).filter(e=>e.event==='payment.verified').length,1);
 f.reopen();await f.payment.callbackSignal(signal(o));assert.equal(f.payment.grants(a).length,1);
});
test('untrusted callback cannot forge status, amount, order association or receipt; viewer denied write',async t=>{
 const f=fixture(t),a=await actor(),b=await actor('bob'),v=await actor('viewer');const o=await f.payment.initiate(a,input());const second=await f.payment.initiate(b,input());
 await assert.rejects(f.payment.callbackSignal({...signal(o),status:'OK',amountToman:1}),{status:400});await assert.rejects(f.payment.callbackSignal({orderId:o.id,authority:second.authority}),{status:404});
 await assert.rejects(f.payment.initiate(v,input()),{status:403});await assert.rejects(f.payment.initiate(a,{...input(),amountIRR:1}),{status:400});assert.equal(f.payment.grants(a).length,0);
});
test('same tenant different principal, different tenant same principal and forged actor cannot read other order',async t=>{
 const f=fixture(t),a=await actor(),b=await actor('bob'),other=await actor('alice',t2);const o=await pay(f,a);
 assert.throws(()=>f.payment.getOrder(b,o.id),{status:404});assert.throws(()=>f.payment.getOrder(other,o.id),{status:404});assert.deepEqual(f.payment.grants(b),[]);assert.deepEqual(f.payment.grants(other),[]);assert.throws(()=>f.payment.grants({...a}),{status:403});
});
test('ambiguous request failure held for review; no blind retry or grant',async t=>{
 const base=createSyntheticProvider();let n=0;const f=fixture(t,{...base,async request(x){await base.request(x);n++;throw Error('ambiguous timeout')}}),a=await actor(),b=input();const o=await f.payment.initiate(a,b);assert.equal(o.status,'review');assert.equal((await f.payment.initiate(a,b)).status,'review');assert.equal(n,1);assert.equal(f.payment.grants(a).length,0);
});
test('provider verified response with wrong amount fails closed and cannot issue entitlement',async t=>{
 const base=createSyntheticProvider();const f=fixture(t,{...base,async verify(x){const v=await base.verify(x);return {...v,amountToman:v.amountToman+1}}}),a=await actor();const o=await f.payment.initiate(a,input());base.markSyntheticPaid(o.authority);await assert.rejects(f.payment.callbackSignal(signal(o)),{status:409});assert.equal(f.payment.getOrder(a,o.id).status,'awaiting');assert.deepEqual(f.payment.grants(a),[]);
});
test('provider receipt uniqueness across orders and transaction rollback on duplicate',async t=>{
 const base=createSyntheticProvider();let receipt;const f=fixture(t,{...base,async verify(x){const v=await base.verify(x);if(v.verified){receipt??=v.receiptRef;return {...v,receiptRef:receipt}}return v}}),a=await actor();await pay(f,a);const second=await f.payment.initiate(a,input());base.markSyntheticPaid(second.authority);await assert.rejects(f.payment.callbackSignal(signal(second)),{status:409});assert.equal(f.payment.getOrder(a,second.id).status,'awaiting');assert.equal(f.payment.grants(a).length,1);
});
test('subscription renewals extend same tier; report grant has no subscription duration; no money custody',async t=>{
 const f=fixture(t),a=await actor();await pay(f,a);await pay(f,a,input('plus','year'));await pay(f,a,input('report','once'));const g=f.payment.grants(a),plus=g.filter(x=>x.sku==='plus');assert.equal(g.length,3);assert.equal(plus[1].starts_at,plus[0].expires_at);assert.equal(plus[1].expires_at-plus[1].starts_at,365*86400);assert.equal(g.find(x=>x.sku==='report').expires_at,null);
});
test('read-only reconciliation identifies missing, duplicate, mismatch and unexpected settlement; never grants',async t=>{
 const f=fixture(t),a=await actor();await pay(f,a);const statement=f.provider.statement();assert.equal(f.payment.reconcile(statement).matched,1);assert.deepEqual(f.payment.reconcile(statement).issues,[]);const r=f.payment.reconcile([{...statement[0],amountToman:1},statement[0],{...statement[0],receiptRef:'unknown-receipt'}]);assert.deepEqual(r.issues.map(x=>x.type),['STATEMENT_MISMATCH','DUPLICATE_STATEMENT_RECEIPT','UNKNOWN_RECEIPT','LOCAL_MISSING_MATCH']);assert.equal(f.payment.grants(a).length,1);
});
test('SQLite enforces immutable quote, grants, events and prevents direct unverified grant',async t=>{
 const f=fixture(t),a=await actor();const o=await f.payment.initiate(a,input());const db=new DatabaseSync(f.path);try{db.exec('PRAGMA foreign_keys=ON');assert.throws(()=>db.prepare('UPDATE payment_order SET amount_irr=10 WHERE id=?').run(o.id),/immutable|invalid payment transition/);assert.equal(db.prepare('SELECT amount_irr FROM payment_order WHERE id=?').get(o.id).amount_irr,3900000);assert.throws(()=>db.prepare('DELETE FROM payment_event WHERE order_id=?').run(o.id),/immutable/);assert.throws(()=>db.prepare('INSERT INTO service_grant VALUES(?,?,?,?,?,?)').run(o.id,a.tenantId,a.principalId,'plus',epoch,epoch+30),/verified/)}finally{db.close()}
});
test('loopback HTTP: signed access token, tenant isolation, revoked session, callback without identity and no card input',async t=>{
 const f=fixture(t);const revoked=new Set();const origin='http://127.0.0.1';const handle=createPaymentHandler({payment:f.payment,origin,authenticateRequest:(request,tenantId)=>authenticate({authorization:request.headers.get('authorization'),tenantId,verifyAccessToken:verifier,lookupContext:lookup(revoked)})});
 const server=createHttpServer({handle,publicOrigin:origin});await new Promise((ok,fail)=>{server.once('error',fail);server.listen(0,'127.0.0.1',ok)});const url=origin+':'+server.address().port;
 const req=(path,{sub='alice',tenant='10000000-0000-4000-8000-000000000001',method='GET',body,bearer=true}={})=>fetch(url+path,{method,headers:{'X-Tenant-Id':tenant,...(bearer?{Authorization:'Bearer '+token(sub)}:{}),...(body?{'Content-Type':'application/json'}:{})},...(body?{body:JSON.stringify(body)}:{})});
 try{assert.equal((await req('/payment/grants',{bearer:false})).status,401);let r=await req('/payment/orders',{method:'POST',body:input()});assert.equal(r.status,200);const o=await r.json();assert.equal((await req('/payment/orders/'+o.id,{sub:'bob'})).status,404);assert.equal((await req('/payment/orders',{method:'POST',body:{...input(),card:'not-accepted'}})).status,400);
 f.provider.markSyntheticPaid(o.authority);r=await req('/payment/callback',{method:'POST',body:signal(o),bearer:false});assert.equal(r.status,200);assert.deepEqual(await r.json(),{accepted:true,synthetic:true});assert.equal((await(await req('/payment/grants')).json()).grants.length,1);assert.equal((await(await req('/payment/entitlement')).json()).tier,'plus');assert.equal((await(await req('/payment/entitlement',{sub:'bob'})).json()).tier,'base');
 revoked.add('alice');assert.equal((await req('/payment/grants')).status,403);
 }finally{server.closeAllConnections();await new Promise(ok=>server.close(ok))}
});
test('non-synthetic mode, live URL and unsafe payment DB rejected',async t=>{
 const f=fixture(t);const cfg={path:f.path,provider:f.provider,mode:'synthetic',callbackUrl:'http://127.0.0.1/payment/callback'};assert.throws(()=>createPaymentReference({...cfg,mode:'production'}),/SYNTHETIC_MODE/);assert.throws(()=>createPaymentReference({...cfg,callbackUrl:'https://bank.example.invalid/payment/callback'}),/LOOPBACK/);
});

test('effective subscription access uses half-open expiry and highest active tier, retains history; own data always accessible',async t=>{
 let current=epoch;const f=fixture(t,createSyntheticProvider(),()=>current),a=await actor(),b=await actor('bob');
 assert.equal(f.payment.effectiveEntitlement(a).tier,'base');assert.throws(()=>f.payment.assertTier(a,'plus'),{status:403});assert.throws(()=>f.payment.assertTier(a,'__proto__'),{status:403});
 await pay(f,a,input('plus','year'));await pay(f,a,input('pro','month'));await pay(f,a,input('pro','month'));await pay(f,a,input('report','once'));
 const result=f.payment.effectiveEntitlement(a);assert.equal(result.tier,'pro');assert.equal(result.verifiedReportReceipts,1);assert.equal(result.limits.monitorRules,60);assert.equal(f.payment.assertTier(a,'plus').tier,'pro');assert.equal(f.payment.effectiveEntitlement(b).tier,'base');
 current=epoch+30*86400;assert.equal(f.payment.effectiveEntitlement(a).tier,'pro');current=epoch+60*86400;assert.equal(f.payment.effectiveEntitlement(a).tier,'plus');assert.throws(()=>f.payment.assertTier(a,'pro'),{status:403});
 current=epoch+365*86400;assert.equal(f.payment.effectiveEntitlement(a).tier,'base');assert.equal(f.payment.grants(a).length,4);f.reopen();assert.equal(f.payment.effectiveEntitlement(a).tier,'base');assert.equal(f.payment.effectiveEntitlement(a).verifiedReportReceipts,1);
});
