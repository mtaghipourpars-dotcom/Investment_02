// Independent customer-journey acceptance over actual HTTP, not direct engine imports.
import test from 'node:test';
import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
import {mkdtemp,rm} from 'node:fs/promises';
import {join} from 'node:path';
import {tmpdir} from 'node:os';
import vm from 'node:vm';
import {startV1} from '../server.mjs';
import {call,login,ok,denied,profile,write} from './http-helpers.mjs';
const decision='/api/ops/product/decision',workflow='/api/ops/product/workflows',ledger='/api/ops/portfolio/ledger';
const event=(expectedVersion,kind,fields)=>({requestId:randomUUID(),expectedVersion,kind,account:'A',...fields});
const cmd=(expectedVersion,type,fields)=>({requestId:randomUUID(),expectedVersion,type,...fields});

test('Product studio: independent end-to-end synthetic customer journey and isolation',async t=>{
 const dir=await mkdtemp(join(tmpdir(),'invest-product-independent-')),dbPath=join(dir,'fixture.sqlite');
 let service,origin,a,b,oa,ob,journal,finalState;
 t.after(async()=>{if(service)await service.close();await rm(dir,{recursive:true,force:true})});
 service=await startV1({dbPath});origin=service.origin;
 const get=(cookie,path)=>call(origin,path,{cookie});
 const post=(cookie,path,body,opts={})=>call(origin,path,{cookie,body,...opts});
 await t.test('new Persian studio URL, legacy compatibility, anonymous and cross-origin guard',async()=>{
  const page=await get(undefined,'/');assert.equal(page.status,200);assert.match(page.data,/lang="fa"/);assert.match(page.data,/dir="rtl"/);assert.match(page.data,/studio\.js/);
  assert.equal((await get(undefined,'/studio.js')).status,200);assert.equal((await get(undefined,'/studio.css')).status,200);assert.equal((await get(undefined,'/legacy')).status,200);assert.notEqual((await get(undefined,'/legacy')).data,page.data);
  for(const path of [decision,workflow]){denied(await get(undefined,path),[401]);denied(await post(undefined,path,{}),[401]);}
  a=await login(origin,'alice');b=await login(origin,'bob');oa=await login(origin,'org-alice');ob=await login(origin,'org-bob');
  denied(await post(a,decision,{}, {originHeader:'https://outside.invalid'}),[403]);
  denied(await post(a,workflow,{}, {originHeader:null}),[403]);
  assert.match((await get(a,decision)).headers.get('cache-control'),/no-store/);
 });
 await t.test('profile context and independent exact consolidated portfolio calculation',async()=>{
  const prefs=profile({goal:'learn',risk:'low',liquidity:'high',unit:'TOMAN'});
  assert.equal(ok(await post(a,'/v1/profile',write(0,prefs))).profile.version,1);
  ok(await post(a,ledger,event(0,'deposit',{amountIRR:200000})));
  ok(await post(a,ledger,event(1,'buy',{symbol:'EQ-DEMO',quantity:3,unitPriceIRR:10000,feeIRR:10})));
  ok(await post(a,ledger,event(2,'transfer',{targetAccount:'B',amountIRR:25000})));
  const d=ok(await get(a,decision));assert.equal(d.classification,'SYNTHETIC');assert.equal(d.source.notLive,true);
  assert.equal(d.profile.version,1);assert.deepEqual(d.profile.values,prefs);assert.equal(d.decision.objective,'learn');assert.equal(d.decision.profileVersion,1);
  assert.equal(d.portfolio.ledgerVersion,3);assert.equal(d.portfolio.cashIRR,169990);assert.equal(d.portfolio.navIRR,205990);assert.equal(d.portfolio.netExternalIRR,200000);assert.equal(d.portfolio.profitIRR,5990);assert.equal(d.portfolio.reconciled,true);
  const currentLedger=ok(await get(a,ledger));assert.equal(d.portfolio.navIRR,currentLedger.total.navIRR);
  const single=ok(await post(a,decision,{accountIds:['B']}));assert.equal(single.portfolio.navIRR,25000);assert.equal(single.portfolio.positions.length,0);assert.equal(single.portfolio.profitIRR,0);
  assert.equal(d.decision.execution,false);assert.equal(ok(await get(b,decision)).portfolio.navIRR,0);assert.equal(ok(await get(b,decision)).profile.version,0);
  ok(await post(oa,ledger,event(0,'deposit',{amountIRR:100})));assert.equal(ok(await get(oa,decision)).portfolio.cashIRR,100);assert.equal(ok(await get(ob,decision)).portfolio.cashIRR,0);
 });
 await t.test('screen → hidden exposure → revised evidence → hypothetical stress; no ledger mutation',async()=>{
  const before=ok(await get(a,ledger));const request={targetId:'EQ-DEMO',shock:'equity-crash',minReturnBP:500,maxDrawdownBP:1000,maxPremiumBP:700,hypotheticalWeights:[{id:'F-A',weightBP:3000},{id:'F-B',weightBP:2000}]};
  const first=ok(await post(a,decision,request));assert.equal(first.source.version,'initial');assert.equal(first.exposure.knownBP,600);assert.equal(first.exposure.unknownBP,2000);assert.equal(first.exposure.unallocatedBP,5000);assert.equal(first.exposure.coverageBP,3000);
  assert.equal(first.opportunities.rows.find(x=>x.id==='F-B').state,'UNKNOWN');assert.equal(first.opportunities.rows.find(x=>x.id==='F-A').state,'MATCH');assert.equal(first.market.rows.find(x=>x.id==='F-A').premiumBP,500);
  assert.equal(first.analytics.relativeReturns.find(x=>x.id==='F-A').realBP,0);assert.equal(first.analytics.issuerReport.selected.revenue,120);assert.equal(first.analytics.liquidity.find(x=>x.id==='EQ-DEMO').modeledDays,1);assert.equal(first.analytics.comparison.find(x=>x.id==='F-B').comparableWith.length,0);
  assert.equal(first.stress.actualImpactIRR,-5400);assert.equal(first.stress.scenarioReturnBP,null);assert.equal(first.decision.execution,false);
  const next=ok(await post(a,decision,{...request,sourceVersion:'corrected'}));assert.equal(next.exposure.knownBP,450);assert.equal(next.exposure.unknownBP,2000);assert.equal(next.portfolio.navIRR,207490);assert.notEqual(next.source.knownAt,first.source.knownAt);assert.equal(next.analytics.issuerReport.delta.revenue,-5);assert.equal(next.analytics.leveragedJournal.rows.find(x=>x.id==='EQ-DEMO').quantityDelta,0);assert.notEqual(next.analytics.leveragedJournal.rows.find(x=>x.id==='EQ-DEMO').weightDeltaBP,0);
  const stale=ok(await post(a,decision,{...request,sourceVersion:'stale'}));assert.equal(stale.portfolio.navIRR,null);assert.equal(stale.portfolio.cashIRR,169990);assert.equal(stale.stress.actualImpactIRR,null);assert.equal(stale.market.rows.find(x=>x.id==='F-A').premiumBP,null);assert.equal(stale.decision.status,'INSUFFICIENT_DATA');assert.equal(stale.decision.execution,false);assert.equal(stale.analytics.issuerReport.status,'UNKNOWN_STALE');assert.equal(stale.analytics.relativeReturns.find(x=>x.id==='F-A').realBP,null);
  for(const invalid of [{...request,accountIds:['A','A']},{...request,hypotheticalWeights:[{id:'F-A',weightBP:10001}]},{...request,sourceVersion:'live'},{...request,execution:true}])denied(await post(a,decision,invalid),[400]);
  assert.deepEqual(ok(await get(a,ledger)),before);
 });
 await t.test('watch and alert rule → no-action thesis → revision review preserves initial evidence',async()=>{
  assert.equal(ok(await get(a,workflow)).version,0);
  const watch=cmd(0,'watch-add',{symbol:'F-A'});let s=ok(await post(a,workflow,watch));assert.equal(s.version,1);assert.equal(s.watchlist[0].symbol,'F-A');assert.deepEqual(ok(await post(a,workflow,watch)),s);
  denied(await post(a,workflow,{...watch,symbol:'F-B'}),[409]);denied(await post(a,workflow,cmd(0,'watch-add',{symbol:'F-B'})),[409]);
  s=ok(await post(a,workflow,cmd(1,'alert-add',{symbol:'F-A',metric:'returnBps',operator:'gte',thresholdBps:750})));assert.equal(s.version,2);assert.equal(s.alerts[0].thresholdBps,750);
  for(const [sourceVersion,state,valueBps] of [['initial','MATCH',800],['corrected','NO_MATCH',700],['stale','UNKNOWN',null]]){const result=ok(await post(a,decision,{sourceVersion}));assert.equal(result.alertEvaluations.length,1);assert.equal(result.alertEvaluations[0].state,state);assert.equal(result.alertEvaluations[0].valueBps,valueBps);assert.equal(result.alertEvaluations[0].notificationDelivered,false)}
  assert.equal(ok(await get(b,decision)).alertEvaluations.length,0);
  const add=cmd(2,'journal-add',{symbol:'F-A',action:'no-action',thesis:'بازنگری پس از اصلاح داده نمونه',sourceVersion:'initial'});
  denied(await post(a,workflow,{...add,evidence:{returnBps:99999}}),[400]);
  s=ok(await post(a,workflow,add));assert.equal(s.version,3);journal=s.journal[0];assert.equal(journal.action,'no-action');assert.equal(journal.evidence.classification,'SYNTHETIC');assert.equal(journal.evidence.returnBps,800);assert.equal(journal.review,null);
  denied(await post(b,workflow,cmd(0,'journal-review',{id:journal.id,outcome:'confirmed',note:'access denied',sourceVersion:'corrected'})),[404]);
  const review=cmd(3,'journal-review',{id:journal.id,outcome:'invalidated',note:'بازده نمونه تغییر کرد',sourceVersion:'corrected'});
  finalState=ok(await post(a,workflow,review));assert.equal(finalState.version,4);assert.deepEqual(finalState.journal[0].evidence,journal.evidence);assert.equal(finalState.journal[0].review.delta.returnBps,-100);assert.equal(finalState.journal[0].review.evidence.returnBps,700);
  denied(await post(a,workflow,cmd(4,'journal-review',{...review,requestId:randomUUID(),expectedVersion:4,outcome:'confirmed'})),[409]);
  assert.equal(ok(await get(b,workflow)).version,0);assert.equal(ok(await get(ob,workflow)).version,0);
  assert.deepEqual(ok(await get(a,workflow)),finalState);
 });
 await t.test('actual served studio JavaScript renders all twelve sections against real authenticated HTTP payloads (minimal DOM shim, not browser)',async()=>{
  const nodes=new Map();const element=()=>({hidden:false,innerHTML:'',textContent:'',classList:{add(){},remove(){},toggle(){}},addEventListener(){},replaceChildren(){this.innerHTML=''},querySelectorAll(){return []}});
  const document={getElementById(id){if(!nodes.has(id))nodes.set(id,element());return nodes.get(id)},querySelector(){return element()},addEventListener(){}};
  const context=vm.createContext({document,Intl,Date,JSON,console,URL,crypto:{randomUUID},setTimeout,clearTimeout,localStorage:{setItem(){}},location:{reload(){}},fetch:(path,opt={})=>fetch(origin+path,{...opt,headers:{...opt.headers,Cookie:a,...(opt.method==='POST'?{Origin:origin}:{})}})});
  context.window=context;context.addEventListener=()=>{};context.scrollTo=()=>{};
  vm.runInContext((await get(a,'/catalog.js')).data,context);
  await vm.runInContext((await get(a,'/studio.js')).data,context);
  assert.equal(document.getElementById('gate').hidden,true);assert.equal(document.getElementById('workspace').hidden,false);
  const sections=[['evidence','مرکز داده معتبر'],['dossier','پرونده سرمایه‌گذاری من'],['home','از شواهد بازار تا تصمیم شخصی'],['portfolio','پرتفوی و دفتر دارایی'],['market','نبض بازار'],['research','آزمایشگاه فرصت'],['risk','ریسک و سناریو'],['monitor','دیده‌بان و پایش'],['journal','دفتر تصمیم'],['profile','پروفایل سرمایه‌گذار'],['commercial','اشتراک و خدمات'],['proof','پوشش محصول']];
  for(const [section,title] of sections){vm.runInContext(`go(${JSON.stringify(section)})`,context);assert.ok(document.getElementById('content').innerHTML.includes(title),`failed render: ${section}`);}
  assert.equal((document.getElementById('content').innerHTML.match(/<tr>/g)||[]).length,34,'capability catalog displays all 33 IDs + header');
 });
 await t.test('restart restores original journal, review, watch, rule; decision still scoped',async()=>{
  await service.close();service=await startV1({dbPath});origin=service.origin;a=await login(origin,'alice');b=await login(origin,'bob');
  assert.deepEqual(ok(await get(a,workflow)),finalState);assert.equal(ok(await get(b,workflow)).version,0);assert.equal(ok(await get(a,decision)).portfolio.navIRR,205990);
 });
});
