// Independent full local HTTP probes. Uses real local server + SQLite file, synthetic sign-in only.
import test from 'node:test';
import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
import vm from 'node:vm';
import http from 'node:http';
import {DatabaseSync} from 'node:sqlite';
import {mkdtemp,rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {startV1} from '../server.mjs';
import {call,login,ok,denied,profile,write} from './http-helpers.mjs';

test('local V1 HTTP end-to-end / persistence / negative boundaries',async t=>{
 const dir=await mkdtemp(join(tmpdir(),'investment-v1-qa-')),dbPath=join(dir,'fixture.sqlite');
 let service;
 t.after(async()=>{if(service)await service.close();await rm(dir,{recursive:true,force:true})});
 service=await startV1({dbPath});let origin=service.origin;
 let alice,bob,orgAlice,orgBob,aliceId,aliceTenant,paidOrder;
 await t.test('private loopback static shell and 33 unique catalogue capabilities; host rebinding denied',async()=>{
   const page=await call(origin,'/');assert.equal(page.status,200);assert.ok(page.headers.get('content-security-policy').includes("frame-ancestors 'none'"));assert.ok(page.data.includes('studio.js'));assert.ok((await call(origin,'/legacy')).data.includes('session.js'));
   const script=await call(origin,'/catalog.js');assert.equal(script.status,200);const ctx=vm.createContext({window:{}});vm.runInContext(script.data,ctx);assert.equal(ctx.window.CAPABILITIES.length,33);assert.equal(new Set(ctx.window.CAPABILITIES.map(x=>x.id)).size,33);assert.equal(ctx.window.CAPABILITIES.reduce((n,x)=>n+x.deps.length,0),125);
   for(const path of ['/app.js','/ops.js','/session.js','/commercial.js','/style.css'])assert.equal((await call(origin,path)).status,200);
   const rebinding=await new Promise((resolve,reject)=>{const r=http.get(origin+'/v1/me',{headers:{Host:'rebinding.example.invalid'}},res=>{res.resume();res.on('end',()=>resolve(res.statusCode))});r.on('error',reject)});
   assert.equal(rebinding,403);
   assert.equal((await call(origin,'/unknown-static-route')).status,404);
 });
 await t.test('protected data denies anonymous caller; load fixtures off by default',async()=>{
   denied(await call(origin,'/v1/me'));denied(await call(origin,'/v1/profile'));denied(await call(origin,'/api/ops/history'));
   denied(await call(origin,'/v1/session/login',{body:{fixtureId:'load-0000'}}));
 });
 await t.test('fixture sign-in returns opaque protected cookie, invalid fixture and hostile Origin denied',async()=>{
   denied(await call(origin,'/v1/session/login',{body:{fixtureId:'not-a-fixture'}}));
   denied(await call(origin,'/v1/session/login',{body:{fixtureId:'alice'},originHeader:'https://wrong.example.invalid'}));
   alice=await login(origin,'alice');bob=await login(origin,'bob');orgAlice=await login(origin,'org-alice');orgBob=await login(origin,'org-bob');
   const a=ok(await call(origin,'/v1/me',{cookie:alice})),b=ok(await call(origin,'/v1/me',{cookie:bob}));
   aliceId=a.principalId;aliceTenant=a.tenantId;assert.ok(aliceId&&aliceTenant);assert.notEqual(a.principalId,b.principalId);assert.notEqual(a.tenantId,b.tenantId);
   const eq=alice.indexOf('=')+1;const tampered=alice.slice(0,eq)+(alice[eq]==='x'?'y':'x')+alice.slice(eq+1);denied(await call(origin,'/v1/me',{cookie:tampered}));
 });
 await t.test('profile writes, exact replay, stale and altered replay rejection, consent/history',async()=>{
   assert.equal(ok(await call(origin,'/v1/profile',{cookie:alice})).profile.version,0);
   const req=write(0,profile({goal:'growth',researchConsent:true}));
   let p=ok(await call(origin,'/v1/profile',{cookie:alice,body:req})).profile;assert.equal(p.version,1);assert.equal(p.values.goal,'growth');
   p=ok(await call(origin,'/v1/profile',{cookie:alice,body:req})).profile;assert.equal(p.version,1);
   denied(await call(origin,'/v1/profile',{cookie:alice,body:{...req,values:profile({goal:'income'})}}),[400,409]);
   denied(await call(origin,'/v1/profile',{cookie:alice,body:write(0,profile())}),[409]);
   const history=ok(await call(origin,'/v1/profile/history?limit=1',{cookie:alice}));assert.equal(history.items.length,1);assert.equal(history.items[0].version,1);assert.equal(history.items[0].values.goal,'growth');
   denied(await call(origin,'/v1/profile/history?limit=1000',{cookie:alice}),[400]);
 });
 await t.test('same version concurrent writes serialize: exactly one success',async()=>{
   const settled=await Promise.all([call(origin,'/v1/profile',{cookie:alice,body:write(1,profile({goal:'preserve'}))}),call(origin,'/v1/profile',{cookie:alice,body:write(1,profile({goal:'learn'}))})]);
   assert.equal(settled.filter(x=>[200,201].includes(x.status)).length,1);assert.equal(settled.filter(x=>x.status===409).length,1);
   assert.equal(ok(await call(origin,'/v1/profile',{cookie:alice})).profile.version,2);
 });
 await t.test('hostile/missing Origin and invalid profile reject without side effects',async()=>{
   for (const originHeader of [null,'https://evil.example.invalid'])denied(await call(origin,'/v1/profile',{cookie:alice,body:write(2,profile()),originHeader}),[400,403]);
   denied(await call(origin,'/v1/profile',{cookie:alice,body:write(2,profile({card:'never'}))}),[400]);
   denied(await call(origin,'/v1/profile',{cookie:alice,body:write(2,profile()),headers:{'Sec-Fetch-Site':'cross-site'}}),[403]);
   assert.equal(ok(await call(origin,'/v1/profile',{cookie:alice})).profile.version,2);
 });
 await t.test('consent-gated activity, append-only decision snapshot and bounded keyset history',async()=>{
   const first=await call(origin,'/api/ops/activity',{cookie:alice,body:{requestId:randomUUID(),page:'market'}});assert.equal(ok(first).recorded,false);
   const p=ok(await call(origin,'/v1/profile',{cookie:alice,body:write(2,profile({activityConsent:true}))})).profile;assert.equal(p.version,3);
   const event={requestId:randomUUID(),page:'market'};
   assert.equal(ok(await call(origin,'/api/ops/activity',{cookie:alice,body:event})).recorded,true);
   assert.equal(ok(await call(origin,'/api/ops/activity',{cookie:alice,body:event})).recorded,true);
   const d=ok(await call(origin,'/api/ops/decision',{cookie:alice,body:{requestId:randomUUID(),choice:'review',sourceVersion:'initial'}})).decision;
   assert.equal(d.profile_version??d.profileVersion,3);
   assert.equal(ok(await call(origin,'/v1/profile',{cookie:alice,body:write(3,profile({activityConsent:false}))})).profile.version,4);
   assert.equal(ok(await call(origin,'/api/ops/activity',{cookie:alice,body:{requestId:randomUUID(),page:'portfolio'}})).recorded,false);
   const hist=ok(await call(origin,'/api/ops/history',{cookie:alice}));assert.equal(hist.events.filter(e=>e.action==='view').length,1);assert.equal(hist.decisions[0].profile_version??hist.decisions[0].profileVersion,3);assert.equal(hist.consents.filter(e=>e.purpose==='activity').length,3);
   const firstPage=ok(await call(origin,'/v1/profile/history?limit=1',{cookie:alice}));assert.equal(firstPage.items[0].version,4);assert.ok(firstPage.nextBefore);
   const next=ok(await call(origin,'/v1/profile/history?limit=1&before='+firstPage.nextBefore,{cookie:alice}));assert.equal(next.items[0].version,3);
   denied(await call(origin,'/v1/profile/history?limit=1&limit=2',{cookie:alice}),[400]);
 });
 await t.test('separate users/tenants and same-organization owner/member isolation; spoof headers do not elevate',async()=>{
   const b=ok(await call(origin,'/v1/profile',{cookie:bob}));assert.equal(b.profile.version,0);
   const spoof=await call(origin,'/v1/me',{cookie:bob,headers:{'X-Tenant-Id':aliceTenant,'X-User-Id':aliceId,'X-Role':'owner'}});
   if(spoof.status===200)assert.notEqual(spoof.data.principalId,aliceId);else denied(spoof,[400,403]);
   const oa=ok(await call(origin,'/v1/me',{cookie:orgAlice})),ob=ok(await call(origin,'/v1/me',{cookie:orgBob}));assert.equal(oa.tenantId,ob.tenantId);assert.notEqual(oa.principalId,ob.principalId);
   ok(await call(origin,'/v1/profile',{cookie:orgBob,body:write(0,profile({goal:'income'}))}));
   assert.equal(ok(await call(origin,'/v1/profile',{cookie:orgAlice})).profile.version,0);
   assert.equal(ok(await call(origin,'/v1/profile',{cookie:orgBob})).profile.values.goal,'income');
 });
 await t.test('stale tab expected-actor guard rejects changed cookie scope before writes',async()=>{
   const b=ok(await call(origin,'/v1/me',{cookie:bob}));
   const current={'X-Expected-Principal':b.principalId,'X-Expected-Tenant':b.tenantId};
   const stale={'X-Expected-Principal':aliceId,'X-Expected-Tenant':aliceTenant};
   assert.equal(ok(await call(origin,'/v1/profile',{cookie:bob,headers:current})).profile.version,0);
   for(const path of ['/v1/profile','/api/ops/profile']){
    const r=await call(origin,path,{cookie:bob,headers:stale,body:write(0,profile({goal:'growth'}))});
    assert.equal(r.status,409);assert.equal(r.data.code,'SESSION_CHANGED');
   }
   const order=await call(origin,'/api/ops/order',{cookie:bob,headers:stale,body:{requestId:randomUUID(),sku:'plus',cycle:'month'}});
   assert.equal(order.status,409);assert.equal(order.data.code,'SESSION_CHANGED');
   assert.equal(ok(await call(origin,'/v1/profile',{cookie:bob,headers:current})).profile.version,0);
   assert.equal(ok(await call(origin,'/api/ops/history',{cookie:bob,headers:current})).orders.length,0);
   const partly=await call(origin,'/v1/profile',{cookie:bob,headers:{'X-Expected-Principal':b.principalId}});
   assert.equal(partly.status,409);
 });
 await t.test('mock payment server price, replay, mismatch, no cross-user verification',async()=>{
   const req={requestId:randomUUID(),sku:'plus',cycle:'month'};
   denied(await call(origin,'/api/ops/order',{cookie:alice,body:{...req,amountIRR:1}}),[400]);
   const order=ok(await call(origin,'/api/ops/order',{cookie:alice,body:req})).order;
   assert.equal(order.amountIRR,3900000);assert.equal(order.status,'pending');assert.ok(!order.receiptRef);
   const replay=ok(await call(origin,'/api/ops/order',{cookie:alice,body:req})).order;assert.equal(replay.id,order.id);
   denied(await call(origin,'/api/ops/order',{cookie:alice,body:{...req,sku:'pro'}}),[400,409]);
   denied(await call(origin,`/api/ops/order/${order.id}/verify`,{cookie:bob,body:{scenario:'success'}}),[403,404]);
   const mismatch=ok(await call(origin,`/api/ops/order/${order.id}/verify`,{cookie:alice,body:{scenario:'mismatch'}})).order;
   assert.equal(mismatch.status,'review');assert.ok(!mismatch.receiptRef);
   const terminalReplay=ok(await call(origin,`/api/ops/order/${order.id}/verify`,{cookie:alice,body:{scenario:'success'}})).order;
   assert.equal(terminalReplay.status,'review');
   const other=ok(await call(origin,'/api/ops/order',{cookie:alice,body:{...req,requestId:randomUUID()}})).order;
   paidOrder=ok(await call(origin,`/api/ops/order/${other.id}/verify`,{cookie:alice,body:{scenario:'success'}})).order;
   assert.equal(paidOrder.status,'verified');assert.ok(paidOrder.receiptRef);assert.equal(paidOrder.amountIRR,3900000);
   const again=ok(await call(origin,`/api/ops/order/${other.id}/verify`,{cookie:alice,body:{scenario:'success'}})).order;
   assert.equal(again.receiptRef,paidOrder.receiptRef);
 });
 await t.test('no live trade/brokerage/custody or gateway route',async()=>{
   for(const path of ['/v1/trade','/api/trade','/v1/brokerage/order','/api/ops/live-payment'])denied(await call(origin,path,{cookie:alice,body:{requestId:randomUUID()}}),[404,405]);
 });
 await t.test('logout revokes old cookie; refresh invalidates old cookie if rotation is supported',async()=>{
   const rotated=await call(origin,'/v1/session/refresh',{cookie:bob,body:{}});ok(rotated);
   const newCookie=rotated.headers.get('set-cookie')?.split(';')[0];assert.ok(newCookie);assert.notEqual(newCookie,bob);
   denied(await call(origin,'/v1/me',{cookie:bob}));assert.equal(ok(await call(origin,'/v1/me',{cookie:newCookie})).tenantId!==aliceTenant,true);
   ok(await call(origin,'/v1/session/logout',{cookie:newCookie,body:{}}));denied(await call(origin,'/v1/me',{cookie:newCookie}));
 });
 await t.test('restart file persistence and isolation (new sign-in)',async()=>{
   const before=ok(await call(origin,'/v1/profile',{cookie:alice})).profile;
   await service.close();service=await startV1({dbPath});origin=service.origin;
   alice=await login(origin,'alice');bob=await login(origin,'bob');
   const after=ok(await call(origin,'/v1/profile',{cookie:alice})).profile;
   assert.equal(after.version,before.version);assert.deepEqual(after.values,before.values);
   assert.equal(ok(await call(origin,'/v1/profile',{cookie:bob})).profile.version,0);
   const h=ok(await call(origin,'/api/ops/history',{cookie:alice}));assert.ok(h.orders.some(o=>o.id===paidOrder.id&&o.receiptRef===paidOrder.receiptRef&&o.status==='verified'));
   const other=ok(await call(origin,'/api/ops/history',{cookie:bob}));assert.equal(other.orders.length,0);
 });
 await t.test('on-disk immutable triggers and FK integrity after shutdown',async()=>{
   await service.close();service=null;const db=new DatabaseSync(dbPath);
   try {
    assert.equal(db.prepare('PRAGMA integrity_check').get().integrity_check,'ok');
    assert.equal(db.prepare('PRAGMA foreign_key_check').all().length,0);
    for(const stmt of ['UPDATE profile_version SET version=version','DELETE FROM consent_event','DELETE FROM decision_snapshot','DELETE FROM audit_event','DELETE FROM billing_event','DELETE FROM mock_order']){
     assert.throws(()=>db.exec(stmt),/immutable/i);
    }
    assert.equal(db.prepare("SELECT count(*) AS n FROM mock_order WHERE status='verified'").get().n,1);
   }finally{db.close()}
 });
});
