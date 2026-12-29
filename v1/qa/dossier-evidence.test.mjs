import test from 'node:test';import assert from 'node:assert/strict';import {randomUUID} from 'node:crypto';import {mkdtemp,rm} from 'node:fs/promises';import {join} from 'node:path';import {tmpdir} from 'node:os';import {DatabaseSync} from 'node:sqlite';
import {startV1} from '../server.mjs';import {call,login,ok,denied,profile,write} from './http-helpers.mjs';
test('Dossier and published market context: independent HTTP journey, isolation and persistence',async t=>{
 const dir=await mkdtemp(join(tmpdir(),'invest-dossier-'));const path=join(dir,'fixture.sqlite');
 let server=await startV1({dbPath:path}),origin=server.origin,a,b;const get=(cookie,path)=>call(origin,path,{cookie});const post=(cookie,path,body)=>call(origin,path,{cookie,body});
 const ds='/api/ops/dossier',history=(kind,before,limit=20)=>ds+'/history?kind='+kind+'&limit='+limit+(before?'&before='+before:'');
 t.after(async()=>{await server.close();await rm(dir,{recursive:true,force:true})});
 const values={targetIRR:500000000,monthlyContributionIRR:8000000,reserveIRR:10000000,maxDrawdownBP:1000,horizonMonths:36};
 await t.test('authentication and public annual source separated from sample decision engine',async()=>{
  for(const path of [ds,history('profiles'),'/api/ops/market/evidence'])denied(await get(undefined,path),[401]);
  a=await login(origin,'alice');b=await login(origin,'bob');
  const data=ok(await get(a,'/api/ops/market/evidence'));assert.equal(data.classification,'PUBLISHED_ANNUAL_ONLY');assert.equal(data.marketQuotes,'UNAVAILABLE');
  assert.equal(data.series.flatMap(s=>s.snapshot.rows).length,44);
  assert.equal(ok(await get(a,'/api/ops/market/evidence?asOf=2026-12-28')).series.every(s=>s.snapshot===null),true);
  denied(await get(a,'/api/ops/market/evidence?asOf=wrong'),[400]);
  const d=ok(await get(a,'/api/ops/product/decision'));assert.equal(d.classification,'SYNTHETIC');assert.equal(d.publicEvidence.notUsedInSyntheticCalculations,true);
  const r=ok(await post(a,'/api/ops/market/real-return',{year:2025,nominalReturnBP:5000}));assert.equal(r.realReturnBP,551);assert.equal(r.source.id,'FP.CPI.TOTL.ZG');
  denied(await post(a,'/api/ops/market/real-return',{year:2025,nominalReturnBP:5000,inflationPercent:0}),[400]);
 });
 await t.test('profile and plan versions, field deltas, optimistic concurrency and replay',async()=>{
  const p1=profile({goal:'preserve',activityConsent:true}),p2=profile({goal:'growth',activityConsent:true});
  ok(await post(a,'/v1/profile',write(0,p1)));ok(await post(a,'/v1/profile',write(1,p2)));
  const body={requestId:randomUUID(),expectedVersion:0,values};
  const v1=ok(await post(a,ds+'/plan',body)).plan;assert.equal(v1.version,1);assert.equal(v1.profileVersion,2);
  assert.deepEqual(ok(await post(a,ds+'/plan',body)).plan,v1);
  denied(await post(a,ds+'/plan',{...body,values:{...values,targetIRR:1}}),[409]);
  denied(await post(a,ds+'/plan',{requestId:randomUUID(),expectedVersion:0,values}),[409]);
  const v2=ok(await post(a,ds+'/plan',{requestId:randomUUID(),expectedVersion:1,values:{...values,targetIRR:600000000}})).plan;
  assert.equal(v2.version,2);denied(await post(a,ds+'/plan',{requestId:randomUUID(),expectedVersion:2,values:{...values,reserveIRR:-1}}),[400]);
  const p=ok(await get(a,history('profiles',null,1)));assert.equal(p.items[0].data.version,2);assert.deepEqual(p.items[0].changes,[{field:'goal',before:'preserve',after:'growth'}]);
  assert.equal(ok(await get(a,history('profiles',p.nextBefore,1))).items[0].data.version,1);
  const plans=ok(await get(a,history('plans')));assert.deepEqual(plans.items[0].changes,[{field:'targetIRR',before:500000000,after:600000000}]);
  assert.equal(plans.items[1].data.values.targetIRR,500000000);
  const orgA=await login(origin,'org-alice'),orgB=await login(origin,'org-bob');
  assert.equal(ok(await get(orgA,ds)).counts.plans,0);
  ok(await post(orgB,ds+'/plan',{requestId:randomUUID(),expectedVersion:0,values:{...values,targetIRR:99}}));
  assert.equal(ok(await get(orgA,ds)).counts.plans,0);assert.equal(ok(await get(orgB,ds)).plan.values.targetIRR,99);
  assert.equal(ok(await get(b,ds)).counts.plans,0);assert.deepEqual(ok(await get(b,history('plans'))).items,[]);
  denied(await get(a,history('profiles')+'&principalId=other'),[400]);denied(await get(a,history('INVALID')),[400]);
 });
 await t.test('ledger, removed watch items, journal evidence, billing transitions, optional activity and sessions',async()=>{
  const l='/api/ops/portfolio/ledger',w='/api/ops/product/workflows';
  ok(await post(a,l,{requestId:randomUUID(),expectedVersion:0,kind:'deposit',account:'A',amountIRR:1000000}));
  ok(await post(a,w,{requestId:randomUUID(),expectedVersion:0,type:'watch-add',symbol:'F-A'}));
  ok(await post(a,w,{requestId:randomUUID(),expectedVersion:1,type:'watch-remove',symbol:'F-A'}));
  ok(await post(a,w,{requestId:randomUUID(),expectedVersion:2,type:'journal-add',symbol:'F-A',sourceVersion:'initial',thesis:'test thesis',action:'no-action'}));
  const order=ok(await post(a,'/api/ops/order',{requestId:randomUUID(),sku:'plus',cycle:'month'})).order;
  ok(await post(a,'/api/ops/order/'+order.id+'/verify',{scenario:'success'}));
  ok(await post(a,'/api/ops/activity',{requestId:randomUUID(),page:'dossier'}));
  assert.equal(ok(await get(a,history('ledger'))).items[0].data.amountIRR,1000000);
  const h=ok(await get(a,history('workflows'))).items;assert.deepEqual(h.map(x=>x.kind),['journal-add','watch-remove','watch-add']);assert.equal(h[0].evidence.returnBps,800);
  assert.equal(ok(await get(a,history('billing'))).items.length,2);
  assert.equal(ok(await get(a,history('audit'))).items.some(x=>x.kind==='view'),true);
  const se=ok(await get(a,history('sessionEvents'))).items;assert.equal(se.some(x=>x.kind==='session.created'),true);assert.equal(JSON.stringify(se).includes('session_id'),false);
  assert.equal(ok(await get(b,history('workflows'))).items.length,0);assert.equal(ok(await get(b,history('billing'))).items.length,0);
  ok(await post(a,'/v1/session/logout',{}));a=await login(origin,'alice');assert.equal(ok(await get(a,history('sessionEvents'))).items.some(x=>x.kind==='session.revoked'),true);
  const db=new DatabaseSync(path);try{assert.throws(()=>db.exec('DELETE FROM investment_plan_version'),/immutable investment plan/);assert.throws(()=>db.exec('DELETE FROM identity_lifecycle_event'),/immutable identity lifecycle/)}finally{db.close()}
 });
 await t.test('restart returns persisted version, prior plan and removed rule history',async()=>{
  await server.close();server=await startV1({dbPath:path});origin=server.origin;a=await login(origin,'alice');
  const d=ok(await get(a,ds));assert.equal(d.plan.version,2);assert.equal(d.counts.ledger,1);assert.equal(d.counts.workflows,3);
  assert.equal(ok(await get(a,history('plans'))).items[1].data.values.targetIRR,500000000);
  assert.equal(ok(await get(a,'/api/ops/market/evidence')).series.every(s=>s.versions.length===1),true);
 });
});
