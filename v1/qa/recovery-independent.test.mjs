// Independent, synthetic real HTTP and durable DB probes; never contact a live market or bank.
import test from 'node:test';
import assert from 'node:assert/strict';
import {randomUUID,generateKeyPairSync,sign} from 'node:crypto';
import {mkdtemp,rm} from 'node:fs/promises';
import {join} from 'node:path';
import {tmpdir} from 'node:os';
import {DatabaseSync} from 'node:sqlite';
import {startV1} from '../server.mjs';
import {call,login,ok,denied,profile,write} from './http-helpers.mjs';
import {createVerifier,authenticate} from '../../platform/identity/identity.mjs';
import {createHttpServer} from '../../platform/app/http.mjs';
import {createPaymentReference,createSyntheticProvider,OFFER_VERSION} from '../../platform/payment/payment.mjs';
import {createPaymentHandler} from '../../platform/payment/http.mjs';
const ledger='/api/ops/portfolio/ledger',funds='/api/ops/research/funds',scenarios='/api/ops/research/scenario';
const scenario={asOf:'2026-12-01T08:00:00Z',knownAt:'2026-12-02T10:00:00Z',weights:[{id:'F-A',weightBps:3000},{id:'F-B',weightBps:2000}],minReturnBps:500,maxDrawdownBps:1000};
const record=(version,kind,fields)=>({requestId:randomUUID(),expectedVersion:version,kind,account:'A',...fields});

test('Recovery independent integrated local HTTP financial/authorization acceptance (scoped synthetic)',async t=>{
 const dir=await mkdtemp(join(tmpdir(),'invest-recovery-independent-')),dbPath=join(dir,'fixture.sqlite');let service;
 t.after(async()=>{if(service)await service.close();await rm(dir,{recursive:true,force:true})});
 service=await startV1({dbPath});let origin=service.origin;let a,b,oa,ob,aIdentity,initial,decision;
 const get=(cookie,path=ledger,headers)=>call(origin,path,{cookie,headers});
 const post=(cookie,body,path=ledger,opts={})=>call(origin,path,{cookie,body,...opts});
 await t.test('new routes authenticated and same-origin; portal asset available',async()=>{
  for(const path of [ledger,funds])denied(await get(undefined,path),[401]);
  denied(await post(undefined,scenario,scenarios),[401]);
  a=await login(origin,'alice');b=await login(origin,'bob');oa=await login(origin,'org-alice');ob=await login(origin,'org-bob');
  aIdentity=ok(await get(a,'/v1/me'));
  assert.equal((await get(a,'/research-panel.js')).status,200);
  assert.ok((await get(a,ledger)).headers.get('cache-control').split(/,\s*/).includes('no-store'));
  denied(await post(a,record(0,'deposit',{amountIRR:1}),ledger,{originHeader:'https://outside.invalid'}),[403]);
  denied(await post(a,scenario,scenarios,{originHeader:null}),[403]);
  assert.equal(ok(await get(a)).version,0);
 });
 await t.test('independent exact-rial accounting, FIFO partial disposal, transfer invariance, no market execution',async()=>{
  const deposit=record(0,'deposit',{amountIRR:200000});
  const event=ok(await post(a,deposit)).event;assert.deepEqual(ok(await post(a,deposit)).event,event);
  denied(await post(a,{...deposit,amountIRR:200001}),[409]);
  denied(await post(a,record(0,'deposit',{amountIRR:5})),[409]);
  ok(await post(a,record(1,'buy',{symbol:'EQ-DEMO',quantity:3,unitPriceIRR:10000,feeIRR:10})));
  assert.equal(ok(await get(a)).total.navIRR,205990);
  ok(await post(a,record(2,'transfer',{targetAccount:'B',amountIRR:25000})));
  const transferred=ok(await get(a));assert.equal(transferred.total.navIRR,205990);assert.equal(transferred.accounts[1].cashIRR,25000);assert.equal(transferred.accounts[0].netTransfersIRR,-25000);
  ok(await post(a,record(3,'sell',{symbol:'EQ-DEMO',quantity:1,unitPriceIRR:11000,feeIRR:7})));
  initial=ok(await get(a));const s=initial.total;assert.equal(initial.version,4);assert.equal(s.cashIRR,180983);assert.equal(s.positions[0].quantity,2);assert.equal(s.positions[0].costIRR,20007);assert.equal(s.realizedIRR,990);assert.equal(s.unrealizedIRR,3993);assert.equal(s.navIRR,204983);assert.equal(s.profitIRR,4983);assert.equal(s.netExternalIRR,200000);
  assert.equal(initial.source.notLive,true);assert.equal(initial.classification,'SYNTHETIC');
  const corrected=ok(await get(a,ledger+'?sourceVersion=corrected'));assert.equal(corrected.total.navIRR,205983);assert.equal(corrected.total.profitIRR,5983);assert.equal(corrected.version,4);
  const stale=ok(await get(a,ledger+'?sourceVersion=stale'));assert.equal(stale.total.navIRR,null);assert.equal(stale.total.unrealizedIRR,null);assert.equal(stale.total.cashIRR,180983);assert.equal(stale.total.positions[0].valueIRR,null);
 });
 await t.test('malformed, oversell, insufficient cash, tampered owner and pagination do not alter holdings',async()=>{
  const blocked=[record(4,'withdraw',{amountIRR:-1}),record(4,'deposit',{amountIRR:1.5}),record(4,'deposit',{amountIRR:1,principalId:aIdentity.principalId}),record(4,'transfer',{targetAccount:'A',amountIRR:1}),record(4,'buy',{symbol:'REAL',quantity:1,unitPriceIRR:1,feeIRR:0}),record(4,'sell',{symbol:'EQ-DEMO',quantity:3,unitPriceIRR:11000,feeIRR:0}),record(4,'withdraw',{amountIRR:999999999})];
  for(const body of blocked)denied(await post(a,body),[400,409]);
  for(const query of ['sourceVersion=real','sourceVersion=stale&sourceVersion=initial','limit=999','before=0','principalId='+aIdentity.principalId])denied(await get(a,ledger+'?'+query),[400]);
  const page=ok(await get(a,ledger+'?limit=1'));assert.equal(page.events.length,1);assert.equal(page.events[0].seq,4);const next=ok(await get(a,ledger+'?limit=1&before='+page.nextBefore));assert.equal(next.events[0].seq,3);assert.equal(next.total.navIRR,initial.total.navIRR);
  assert.deepEqual(ok(await get(a)),initial);
 });
 await t.test('other tenant and same-tenant member isolation; stale actor and forged identity rejected',async()=>{
  assert.equal(ok(await get(b)).version,0);const spoof=await get(b,ledger,{'X-Tenant-Id':aIdentity.tenantId,'X-User-Id':aIdentity.principalId,'X-Role':'owner'});if(spoof.status===200)assert.equal(ok(spoof).version,0);else denied(spoof,[400,403]);
  denied(await post(b,record(0,'deposit',{amountIRR:7}),ledger,{headers:{'X-Expected-Principal':aIdentity.principalId,'X-Expected-Tenant':aIdentity.tenantId}}),[409]);
  assert.equal(ok(await get(b)).version,0);
  ok(await post(oa,record(0,'deposit',{amountIRR:1})));assert.equal(ok(await get(ob)).version,0);
  ok(await post(ob,record(0,'deposit',{amountIRR:2})));assert.equal(ok(await get(oa)).total.cashIRR,1);assert.equal(ok(await get(ob)).total.cashIRR,2);
 });
 await t.test('concurrent stale expected version serializes exactly one ledger event',async()=>{
  const outcomes=await Promise.all([post(b,record(0,'deposit',{amountIRR:60})),post(b,record(0,'deposit',{amountIRR:70}))]);assert.equal(outcomes.filter(r=>r.status===200).length,1);assert.equal(outcomes.filter(r=>r.status===409).length,1);assert.equal(ok(await get(b)).version,1);
 });
 await t.test('point-in-time fund revision, missingness and non-persistent hypothetical scope',async()=>{
  const old=ok(await get(a,funds));assert.equal(old.funds.find(f=>f.id==='F-A').version,1);assert.equal(old.funds.find(f=>f.id==='F-A').premiumPct,5);assert.equal(old.funds.find(f=>f.id==='F-C').premiumPct,null);
  const newer=ok(await get(a,funds+'?knownAt=2026-12-03T09%3A03%3A00Z'));assert.equal(newer.funds.find(f=>f.id==='F-A').version,2);assert.equal(newer.funds.find(f=>f.id==='F-A').premiumPct,3.96);
  const delayed=ok(await get(a,funds+'?knownAt=2026-12-03T09%3A01%3A00Z'));assert.equal(delayed.funds.find(f=>f.id==='F-A').version,1);
  assert.deepEqual(ok(await get(a,funds)),old);
  const result=ok(await post(a,scenario,scenarios));assert.equal(result.hypothetical,true);assert.equal(result.persisted,false);assert.equal(result.coverage.allocatedBps,5000);assert.equal(result.coverage.unallocatedBps,5000);assert.equal(result.coverage.unknownCompositionBps,2000);assert.equal(result.coverage.knownTargetExposureBps,600);assert.equal(result.screening.find(f=>f.id==='F-B').state,'UNKNOWN');assert.equal(result.comparison.status,'INCOMPLETE_OR_DIFFERENT_GROUP');
  for(const body of [{...scenario,weights:[{id:'F-A',weightBps:5001},{id:'F-A',weightBps:5001}]},{...scenario,weights:[{id:'F-A',weightBps:9999},{id:'F-B',weightBps:2}]},{...scenario,knownAt:'2026-11-30T00:00:00Z'},{...scenario,weights:[{id:'REAL',weightBps:100}]},{...scenario,persisted:true}])denied(await post(a,body,scenarios),[400]);
  for(const q of ['knownAt=2026-02-31T12:00:00Z','asOf=2026-12-01T08:00:00Z&asOf=2026-12-01T08:00:00Z','owner='+aIdentity.principalId])denied(await get(a,funds+'?'+q),[400]);
  assert.deepEqual(ok(await get(a)),initial);
  denied(await post(a,{requestId:randomUUID(),choice:'review',sourceVersion:'initial'},'/api/ops/decision'),[409]);
  ok(await post(a,write(0,profile({goal:'learn'})),'/v1/profile'));
  decision=ok(await post(a,{requestId:randomUUID(),choice:'review',sourceVersion:'initial'},'/api/ops/decision')).decision;
  const later=ok(await post(a,{...scenario,knownAt:'2026-12-04T10:00:00Z'},scenarios));assert.equal(later.coverage.knownTargetExposureBps,450);
  assert.deepEqual(ok(await get(a,'/api/ops/history')).decisions[0],decision);
 });
 await t.test('restart durable immutable journal; independent direct DB verification',async()=>{
  await service.close();service=await startV1({dbPath});origin=service.origin;a=await login(origin,'alice');b=await login(origin,'bob');assert.deepEqual(ok(await get(a)),initial);assert.equal(ok(await get(b)).version,1);
  await service.close();service=null;const db=new DatabaseSync(dbPath);
  try{assert.equal(db.prepare('PRAGMA integrity_check').get().integrity_check,'ok');assert.equal(db.prepare('PRAGMA foreign_key_check').all().length,0);assert.equal(db.prepare('SELECT count(*) n FROM portfolio_event').get().n,7);assert.throws(()=>db.exec('UPDATE portfolio_event SET seq=seq'),/immutable/i);assert.throws(()=>db.exec('DELETE FROM portfolio_event'),/immutable/i)}finally{db.close()}
 });
});

test('Independent payment HTTP: forged browser callback has no grant; expiry and owner scope',async t=>{
 const dir=await mkdtemp(join(tmpdir(),'invest-payment-independent-')),dbPath=join(dir,'payment.db'),provider=createSyntheticProvider();let time=1700000000;
 const p='10000000-0000-4000-8000-000000000001',p2='10000000-0000-4000-8000-000000000002',tenant='20000000-0000-4000-8000-000000000001',other='20000000-0000-4000-8000-000000000002';
 const origin='http://127.0.0.1',issuer='https://test-issuer.invalid',audience='investment-api',keys=generateKeyPairSync('rsa',{modulusLength:2048});
 const verifier=createVerifier({issuer,audience,clientIds:['client'],jwks:{keys:[{...keys.publicKey.export({format:'jwk'}),kid:'k',alg:'RS256'}]},clock:()=>time});
 function token(subject){const claims={iss:issuer,aud:audience,client_id:'client',sub:subject,sid:'session-'+subject,jti:randomUUID(),iat:time-2,exp:time+60};const input=Buffer.from(JSON.stringify({alg:'RS256',typ:'at+jwt',kid:'k'})).toString('base64url')+'.'+Buffer.from(JSON.stringify(claims)).toString('base64url');return input+'.'+sign('RSA-SHA256',Buffer.from(input),keys.privateKey).toString('base64url')}
 const lookupContext=async({subject,tenantId})=>['a','b'].includes(subject)&&[tenant,other].includes(tenantId)?{tenant_id:tenantId,principal_id:subject==='a'?p:p2,membership_role:'member',principal_status:'active',membership_status:'active',session_status:'active',revoked_before:0}:null;
 const payment=createPaymentReference({path:dbPath,provider,mode:'synthetic',clock:()=>time,callbackUrl:origin+'/payment/callback'});
 const handler=createPaymentHandler({payment,origin,authenticateRequest:(request,tenantId)=>authenticate({authorization:request.headers.get('authorization'),tenantId,verifyAccessToken:verifier,lookupContext})});
 const server=createHttpServer({handle:handler,publicOrigin:origin});await new Promise((ok,fail)=>{server.once('error',fail);server.listen(0,'127.0.0.1',ok)});const url=origin+':'+server.address().port;
 t.after(async()=>{server.closeAllConnections();await new Promise(ok=>server.close(ok));payment.close();await rm(dir,{recursive:true,force:true})});
 async function request(path,{body,subject='a',scope=tenant,auth=true,originHeader}={}){const r=await fetch(url+path,{method:body?'POST':'GET',headers:{'X-Tenant-Id':scope,...(auth?{Authorization:'Bearer '+token(subject)}:{}),...(body?{'Content-Type':'application/json'}:{}),...(originHeader?{Origin:originHeader}:{})},...(body?{body:JSON.stringify(body)}:{})});return {status:r.status,data:await r.json()}}
 const read=opts=>request('/payment/entitlement',opts);
 const offer={sku:'plus',cycle:'month',requestId:randomUUID(),offerVersion:OFFER_VERSION};
 assert.equal((await read({auth:false})).status,401);assert.equal((await read()).data.tier,'base');
 assert.equal((await request('/payment/orders',{body:{...offer,amountIRR:1}})).status,400);
 const created=await request('/payment/orders',{body:offer});assert.equal(created.status,200);assert.equal(created.data.amountIRR,3900000);
 const {id,authority}=created.data;const signal={orderId:id,authority};
 assert.equal((await request('/payment/callback',{body:{...signal,status:'success'},auth:false})).status,400);
 assert.equal((await request('/payment/callback',{body:signal,auth:false})).status,409);
 assert.equal((await request('/payment/callback',{body:signal,auth:false,originHeader:'https://outside.invalid'})).status,403);
 assert.equal((await read()).data.tier,'base');
 assert.equal((await request('/payment/orders/'+id,{subject:'b'})).status,404);assert.equal((await request('/payment/orders/'+id,{scope:other})).status,404);
 provider.markSyntheticPaid(authority);
 const callbacks=await Promise.all(Array.from({length:5},()=>request('/payment/callback',{body:signal,auth:false})));assert.ok(callbacks.every(r=>r.status===200));assert.ok(callbacks.every(r=>Object.keys(r.data).sort().join(',')==='accepted,synthetic'));
 const paid=await read();assert.equal(paid.data.tier,'plus');assert.equal(paid.data.activeGrantExpiresAt,time+30*86400);assert.equal((await read({subject:'b'})).data.tier,'base');assert.equal((await read({scope:other})).data.tier,'base');
 assert.equal((await request('/payment/grants')).data.grants.length,1);
 time+=30*86400;assert.equal((await read()).data.tier,'base');assert.equal((await request('/payment/grants')).data.grants.length,1);
 assert.equal((await request('/payment/callback',{body:signal,auth:false})).status,200);assert.equal((await read()).data.tier,'base');
});
