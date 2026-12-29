// Synthetic loopback load only. Creates and disposes a private temporary SQLite file.
// Usage from repository root: node v1/qa/recovery-load.mjs [users=1000] [evidencePath] [cold|warm|paced]
// Never target any external host or use actual customer tokens, money, or credentials.
import {randomUUID} from 'node:crypto';
import {mkdtemp,rm,writeFile,mkdir} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join,dirname,resolve} from 'node:path';
import {performance} from 'node:perf_hooks';
import {DatabaseSync} from 'node:sqlite';
import {startV1} from '../server.mjs';
import {call,login,ok,profile,write} from './http-helpers.mjs';
const number=Number(process.argv[2]??1000);
if(!Number.isInteger(number)||number<1||number>1000)throw Error('users must be 1..1000');
const out=process.argv[3]?resolve(process.argv[3]):null;
const mode=process.argv[4]??'cold';if(!['cold','warm','paced'].includes(mode))throw Error('mode must be cold, warm or paced');
const temp=await mkdtemp(join(tmpdir(),'investment-recovery-load-')),dbPath=join(temp,'local.sqlite');
const percentile=(a,p)=>{if(!a.length)return null;const sorted=a.slice().sort((x,y)=>x-y);return Math.round(sorted[Math.ceil(sorted.length*p)-1]*100)/100};
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const randomRange=(index,step,min,max)=>{let x=(Math.imul(index+1,0x9e3779b1)^Math.imul(step+1,0x85ebca6b))>>>0;x^=x>>>16;x=Math.imul(x,0x7feb352d);x^=x>>>15;x=Math.imul(x,0x846ca68b);x^=x>>>16;return min+((x>>>0)%(max-min+1))};
const routes=new Map(),all=[],statusCounts={};let inFlight=0,peakInFlight=0,active=0,peakActive=0,peakRss=0,httpErrors=0,journeyErrors=0,completed=0;
const observedPrincipal=new Set(),observedTenant=new Set(),ownerExpected=new Map(),failureKinds={};
const results={scope:'RECOVERY_LOCAL_SYNTHETIC_HTTP_SQLITE_ONLY',revision:'recovery-expanded-journey-v1',requestedUsers:number,utc:new Date().toISOString(),node:process.version,mode:mode==='paced'?'staggered login, all virtual journeys started together, deterministic pseudorandom initial delay 0–10s and 1–3s accelerated fixture think time between HTTP steps; same-process client/server; not sustained deployment capacity':'staggered login '+(mode==='warm'?'and all-user GET prewarm then':'then')+' synchronized active user journey burst; same-process client/server; no think time; not deployment capacity',login:{},workload:{},metrics:{},integrity:{},productionAcceptance:'BLOCKED'};
let service;
function errorKind(k){failureKinds[k]=(failureKinds[k]??0)+1;}
function sample(){peakRss=Math.max(peakRss,process.memoryUsage().rss)}
async function measure(route,path,cookie,body){
 const start=performance.now();let status='NETWORK_ERROR';inFlight++;peakInFlight=Math.max(peakInFlight,inFlight);sample();
 try{const res=await call(service.origin,path,{cookie,body,timeout:30000});status=String(res.status);if(![200,201].includes(res.status)||res.data?.ok!==true){httpErrors++;errorKind(route+':'+status);throw Error('HTTP_FAILURE')};return res.data}
 catch(e){if(status==='NETWORK_ERROR'){httpErrors++;errorKind(route+':NETWORK_ERROR')}throw e}
 finally{const ms=performance.now()-start;all.push(ms);if(!routes.has(route))routes.set(route,[]);routes.get(route).push(ms);statusCounts[status]=(statusCounts[status]??0)+1;inFlight--;sample()}
}
function assertInvariant(x){if(!x)throw Error('INTEGRITY_MISMATCH')}
let timer;
try{
 service=await startV1({dbPath,enableLoadFixtures:true,maxInFlight:1500});
 const cookies=[];const loginStart=performance.now();let loginFailures=0;
 for(let i=0;i<number;i+=20){
  const indices=Array.from({length:Math.min(20,number-i)},(_,j)=>i+j);
  await Promise.all(indices.map(async index=>{try{cookies[index]=await login(service.origin,'load-'+String(index).padStart(4,'0'))}catch{loginFailures++;errorKind('login:failure')}}));
 }
 results.login={attempted:number,succeeded:cookies.filter(Boolean).length,failed:loginFailures,ms:Math.round((performance.now()-loginStart)*100)/100};
 // Ensure there are no reused cookies: each authenticated session is distinct.
 assertInvariant(new Set(cookies.filter(Boolean)).size===cookies.filter(Boolean).length);
 if(mode==='warm'){
  const warmupStarted=performance.now(),timings=[];let failures=0;
  await Promise.all(cookies.map(async cookie=>{
   const begin=performance.now();try{const me=await call(service.origin,'/v1/me',{cookie,timeout:30000});ok(me)}catch{failures++;errorKind('warmup:failure')}finally{timings.push(performance.now()-begin)}
  }));
  results.warmup={calls:timings.length,failures,elapsedMs:Math.round((performance.now()-warmupStarted)*100)/100,p95Ms:percentile(timings,.95),p99Ms:percentile(timings,.99),includedInMeasuredJourney:false};
  assertInvariant(failures===0&&timings.length===number);
 }
 timer=setInterval(sample,50).unref();sample();
 const started=performance.now();
 await Promise.all(Array.from({length:number},(_,index)=>(async()=>{
  const cookie=cookies[index];if(!cookie){journeyErrors++;return;}
  active++;peakActive=Math.max(peakActive,active);
  try{
   let step=0;const pause=async(initial=false)=>{if(mode==='paced')await wait(randomRange(index,step++,initial?0:1000,initial?10000:3000))};
   await pause(true);
   const me=await measure('GET /v1/me','/v1/me',cookie);
   assertInvariant(typeof me.principalId==='string'&&typeof me.tenantId==='string'&&!observedPrincipal.has(me.principalId)&&!observedTenant.has(me.tenantId));
   observedPrincipal.add(me.principalId);observedTenant.add(me.tenantId);
   const deposit=100000+index;ownerExpected.set(me.principalId,{tenantId:me.tenantId,deposit});
   await pause();const p=await measure('GET /v1/profile','/v1/profile',cookie);assertInvariant(p.profile.version===0);
   const values=profile({goal:['growth','income','learn','preserve','unspecified'][index%5],researchConsent:index%2===0,activityConsent:index%2===0});
   await pause();const saved=await measure('POST /v1/profile','/v1/profile',cookie,write(0,values));assertInvariant(saved.profile.version===1&&saved.profile.values.goal===values.goal);
   await pause();const decision=await measure('POST /api/ops/decision','/api/ops/decision',cookie,{requestId:randomUUID(),choice:'review',sourceVersion:'initial'});assertInvariant(!!decision.decision);
   await pause();const portfolio=await measure('GET /api/ops/portfolio','/api/ops/portfolio',cookie);assertInvariant(portfolio.classification==='SYNTHETIC');
   await pause();const ledger1=await measure('POST /api/ops/portfolio/ledger deposit','/api/ops/portfolio/ledger',cookie,{requestId:randomUUID(),expectedVersion:0,kind:'deposit',account:'A',amountIRR:deposit});assertInvariant(ledger1.event.seq===1&&ledger1.event.amountIRR===deposit);
   await pause();const ledger2=await measure('POST /api/ops/portfolio/ledger buy','/api/ops/portfolio/ledger',cookie,{requestId:randomUUID(),expectedVersion:1,kind:'buy',account:'A',symbol:'EQ-DEMO',quantity:1,unitPriceIRR:10000,feeIRR:10});assertInvariant(ledger2.event.seq===2&&ledger2.event.symbol==='EQ-DEMO');
   await pause();const ledger=await measure('GET /api/ops/portfolio/ledger','/api/ops/portfolio/ledger',cookie);assertInvariant(ledger.version===2&&ledger.total.netExternalIRR===deposit&&ledger.total.cashIRR===deposit-10010&&ledger.total.navIRR===deposit+1990&&ledger.total.profitIRR===1990&&ledger.events.length===2);
   await pause();const funds=await measure('GET /api/ops/research/funds','/api/ops/research/funds',cookie);assertInvariant(funds.classification==='SYNTHETIC'&&funds.funds.find(f=>f.id==='F-A').version===1&&funds.funds.find(f=>f.id==='F-A').premiumPct===5);
   await pause();const scenario=await measure('POST /api/ops/research/scenario','/api/ops/research/scenario',cookie,{asOf:'2026-12-01T08:00:00Z',knownAt:'2026-12-02T10:00:00Z',weights:[{id:'F-A',weightBps:3000},{id:'F-B',weightBps:2000}],minReturnBps:500,maxDrawdownBps:1000});assertInvariant(scenario.persisted===false&&scenario.coverage.unallocatedBps===5000&&scenario.coverage.unknownCompositionBps===2000&&scenario.coverage.knownTargetExposureBps===600&&scenario.screening.find(f=>f.id==='F-B').state==='UNKNOWN');
   await pause();const history=await measure('GET /v1/profile/history','/v1/profile/history?limit=1',cookie);assertInvariant(history.items.length===1&&history.items[0].version===1&&history.items[0].values.goal===values.goal);
   if(index%10===0){
    await pause();const bill=await measure('POST /api/ops/order','/api/ops/order',cookie,{requestId:randomUUID(),sku:'plus',cycle:'month'});assertInvariant(bill.order.status==='pending'&&bill.order.amountIRR===3900000&&!bill.order.receiptRef);
    await pause();const verified=await measure('POST /api/ops/order/:id/verify','/api/ops/order/'+bill.order.id+'/verify',cookie,{scenario:'success'});assertInvariant(verified.order.status==='verified'&&!!verified.order.receiptRef&&verified.order.amountIRR===3900000);
   }
   completed++;
  }catch(e){journeyErrors++;errorKind(e?.message==='INTEGRITY_MISMATCH'?'integrity':'journey:failure')}
  finally{active--}
 })()));
 clearInterval(timer);const elapsed=performance.now()-started;sample();
 results.workload={authenticatedUniquePrincipals:observedPrincipal.size,uniqueTenants:observedTenant.size,peakActiveJourneys:peakActive,peakOutstandingHTTP:peakInFlight,completed,journeyErrors,expectedCalls:number*11+Math.ceil(number/10)*2,measuredCalls:all.length,durationMs:Math.round(elapsed*100)/100,requestsPerSec:Math.round(all.length/(elapsed/1000)*100)/100,statusCounts,httpErrors,failureKinds};
 results.metrics={p50Ms:percentile(all,.50),p95Ms:percentile(all,.95),p99Ms:percentile(all,.99),maxMs:all.length?Math.round(Math.max(...all)*100)/100:null,peakCombinedProcessRssBytes:peakRss,perRoute:Object.fromEntries([...routes].map(([route,a])=>[route,{count:a.length,p95Ms:percentile(a,.95),p99Ms:percentile(a,.99)}]))};
 await service.close();service=null;
 const db=new DatabaseSync(dbPath,{readOnly:true});
 try {
  const count=table=>Number(db.prepare('SELECT count(*) AS n FROM '+table).get().n);
  const ledgers=db.prepare('SELECT tenant_id,principal_id,seq,payload FROM portfolio_event ORDER BY principal_id,seq').all();
  const ledgerOwners=new Map();for(const r of ledgers){const arr=ledgerOwners.get(r.principal_id)??[];arr.push(r);ledgerOwners.set(r.principal_id,arr);}
  const ownerMatches=[...ownerExpected].filter(([p,exp])=>{const r=ledgerOwners.get(p)??[];if(r.length!==2||r.some(x=>x.tenant_id!==exp.tenantId))return false;const a=JSON.parse(r[0].payload),b=JSON.parse(r[1].payload);return r[0].seq===1&&r[1].seq===2&&a.kind==='deposit'&&a.amountIRR===exp.deposit&&b.kind==='buy'&&b.symbol==='EQ-DEMO'&&b.quantity===1&&b.unitPriceIRR===10000&&b.feeIRR===10;}).length;
  const values={ledgerEvents:ledgers.length,ledgerOwners:ledgerOwners.size,ledgerOwnerMatches:ownerMatches,profiles:count('profile_version'),consents:count('consent_event'),decisions:count('decision_snapshot'),audit:count('audit_event'),orders:count('mock_order'),billingEvents:count('billing_event'),verifiedOrders:Number(db.prepare("SELECT count(*) AS n FROM mock_order WHERE status='verified'").get().n),distinctProfileOwners:Number(db.prepare('SELECT count(DISTINCT principal_id) AS n FROM profile_version').get().n),foreignKeyViolations:db.prepare('PRAGMA foreign_key_check').all().length,sqliteIntegrity:db.prepare('PRAGMA integrity_check').get().integrity_check};
  const expect={ledgerEvents:number*2,ledgerOwners:number,ledgerOwnerMatches:number,profiles:number,consents:number*2,decisions:number,audit:number*4+Math.ceil(number/10)*2,orders:Math.ceil(number/10),billingEvents:Math.ceil(number/10)*2,verifiedOrders:Math.ceil(number/10),distinctProfileOwners:number,foreignKeyViolations:0,sqliteIntegrity:'ok'};
  results.integrity={actual:values,expected:expect,pass:Object.entries(expect).every(([k,v])=>values[k]===v)};
 }finally{db.close()}
 const gate=number===1000&&results.workload.authenticatedUniquePrincipals===number&&completed===number&&peakActive===number&&httpErrors===0&&results.integrity.pass&&results.metrics.p95Ms<=500&&results.metrics.p99Ms<=1500;
 results.localProvisionalGate=gate?(mode==='paced'?'PASS_SCOPED_ACCELERATED_PACED_ONLY':'PASS_SCOPED_BURST_ONLY'):'FAIL_OR_REDUCED_SCOPE';
 results.limitations=['No external IdP, WAN, TLS edge, production PostgreSQL, distributed topology, sustained think-time/soak, market ingestion, background agents, recovery or production resource-headroom evidence.','Peak RSS includes both generator and server; not separate infrastructure headroom.','Integrity reconciles durable synthetic counts and per-journey readbacks; no real charge or financial transaction. Standalone platform/payment reference is not part of this V1 load; only legacy mock orders included.'];
 if(!results.integrity.pass||journeyErrors||number===1000&&!gate)process.exitCode=1;
}catch(e){results.error='RUN_FAILED';results.failureKind=e?.message==='INTEGRITY_MISMATCH'?'integrity':'runtime';process.exitCode=1}
finally{
 clearInterval(timer);if(service)await service.close();
 const json=JSON.stringify(results,null,2)+'\n';if(out){await mkdir(dirname(out),{recursive:true});await writeFile(out,json)};console.log(json);
 await rm(temp,{recursive:true,force:true});
}
