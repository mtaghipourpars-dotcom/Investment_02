const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const crypto=require('node:crypto');
const root=path.resolve(__dirname,'../..');
const read=f=>fs.readFileSync(path.join(root,f),'utf8');
const readJSON=f=>JSON.parse(read(f));
const manifest=readJSON('qa/acceptance/capability-cases-v1.json');
const golden=readJSON('qa/acceptance/golden-v1.json');
const result=[];
const run=(id,fn)=>{try{fn();result.push({id,status:'PASS'})}catch(error){result.push({id,status:'FAIL',error:String(error)})}};
const caps=manifest.capabilities, tests=caps.flatMap(c=>c.tests), ids=new Set(caps.map(c=>c.id)), testIds=new Set(tests.map(t=>t.id));
const sha=f=>crypto.createHash('sha256').update(read(f)).digest('hex');
run('META-01-catalogue-trace',()=>{
 const source=[...read('docs/features-and-functions.md').matchAll(/^\|([A-K]\d+)\|([012])\|/gm)].map(m=>[m[1],+m[2]]);
 assert.equal(source.length,33);assert.equal(ids.size,33);
 assert.deepEqual(caps.map(c=>[c.id,c.priority]),source);
 assert.deepEqual([0,1,2].map(p=>caps.filter(c=>c.priority===p).length),[16,13,4]);
 assert.equal(new Set(caps.map(c=>c.module)).size,11);
});
run('META-02-acceptance-coverage',()=>{
 assert.equal(tests.length,113);assert.equal(testIds.size,113);
 for(const c of caps){assert.ok(c.tests.length>=3);assert.ok(c.dependencies.every(x=>ids.has(x)&&x!==c.id));assert.equal(new Set(c.dependencies).size,c.dependencies.length);
  const doc=read(c.spec.split('#')[0]);const heading='## '+c.id+'\n';
  const fragment=doc.split(heading)[1]?.split('\n---\n')[0];assert.ok(fragment,c.id);
  for(const s of ['WHAT','HOW','PROOF','NOT RUN'])assert.ok(fragment.includes(s),c.id+' '+s);
  for(const t of c.tests){assert.ok(t.id.startsWith(c.id+'-'));assert.ok(t.input.trim()&&t.expected.trim());assert.equal(t.status,'NOT_RUN');const escaped=s=>s.replace(/\|/g,'\\|').replace(/\n/g,' ');assert.ok(fragment.includes('| '+t.id+' | '+escaped(t.input)+' | '+escaped(t.expected)+' |'),t.id+' spec/manifest drift');}
 }
});
run('META-03-journeys-and-fixture-links',()=>{
 assert.equal(manifest.journeys.length,8);assert.equal(new Set(manifest.journeys.map(j=>j.id)).size,8);
 for(const j of manifest.journeys){assert.ok(j.capabilityIds.length>=2&&j.capabilityIds.every(id=>ids.has(id)));assert.ok(j.input&&j.expected);assert.equal(j.status,'NOT_RUN');}
 assert.equal(golden.cases.length,24);assert.equal(new Set(golden.cases.map(c=>c.id)).size,24);
 for(const c of golden.cases)assert.ok(c.links.length&&c.links.every(id=>testIds.has(id)),c.id);
 assert.equal(golden.classification,'SYNTHETIC_GOLDEN_ONLY');
});
function close(a,b,loc='value'){
 if(typeof b==='number'){assert.equal(typeof a,'number',loc);assert.ok(Math.abs(a-b)<1e-8,loc+' actual='+a+' expected='+b);return}
 if(b===null||typeof b!=='object'){assert.equal(a,b,loc);return}
 assert.ok(a&&typeof a==='object',loc);assert.deepEqual(Object.keys(a).sort(),Object.keys(b).sort(),loc);
 for(const k of Object.keys(b))close(a[k],b[k],loc+'.'+k);
}
const sum=xs=>xs.reduce((a,b)=>a+b,0);
const weights=(xs,whole)=>{const s=sum(xs);if(xs.some(x=>!Number.isFinite(x)||x<0)||s<=0||(whole&&s>100))return null;return {coverage:whole?s:null,unknown:whole?100-s:null,relative:xs.map(x=>100*x/s)}};
const oracle={
 uniqueSum:i=>sum([...new Set(i.portfolios.flat())].map(id=>i.values[id])),
 wholeWeights:i=>weights(i.weights,true),
 relativeWeights:i=>weights(i.weights,false),
 transfer:i=>({a:i.a-i.transfer,b:i.b+i.transfer,total:i.a+i.b,externalFlow:0}),
 tomanToRial:i=>i.amount*10,
 pnlPair:i=>i.examples.map(x=>x.end-x.start-x.external),
 fifoFixture:i=>{let q=i.sellQty,basis=0,remaining=0;for(const lot of i.lots){const n=Math.min(q,lot.qty);basis+=n*lot.cost;remaining+=(lot.qty-n)*lot.cost;q-=n}assert.equal(q,0);return {soldBasis:basis,gain:i.sellQty*i.sellPrice-basis,remainingBasis:remaining}},
 twr:i=>({returnPct:(i.segments.reduce((p,[a,b])=>p*b/a,1)-1)*100,pnl:i.end-i.start-i.external}),
 oneYearNoFlow:i=>(i.end/i.start-1)*100,
 exposure:i=>{const calc=xs=>i.direct+sum(xs.map(([w,s])=>w*s/100));return {single:calc(i.holdings.slice(0,1)),original:calc(i.holdings),revised:calc(i.revised),delta:calc(i.revised)-calc(i.holdings)}},
 realReturn:i=>i.references.map(r=>((100+i.nominal)/(100+r)-1)*100),
 liquidity:i=>({spread:100*(i.ask-i.bid)/((i.ask+i.bid)/2),visibleCoverage:Math.min(i.depth,i.request),uncovered:Math.max(0,i.request-i.depth)}),
 putPnl:i=>({unhedged:i.spots.map(s=>s-i.cost),hedged:i.spots.map(s=>s-i.cost+Math.max(i.strike-s,0)-i.premium),uncovered:Math.max(0,i.qty-i.multiplier*i.contracts)}),
 scenario:i=>{const f=w=>i.constantExposure+w*i.holding/100;return {base:f(i.baseWeight),proposed:f(i.proposedWeight),delta:f(i.proposedWeight)-f(i.baseWeight)}},
 premium:i=>({premium:(i.price/i.nav-1)*100,invalid:i.zeroNav<=0?null:(i.price/i.zeroNav-1)*100}),
 flow:i=>({net:i.buy-i.sell,buyPer:i.buyers?i.buy/i.buyers:null,sellPer:i.sellers?i.sell/i.sellers:null}),
 chart:i=>({indexed:i.prices.map(p=>100*p/i.prices[0]),adjusted:[i.splitRaw[0]/i.splitFactor,i.splitRaw[1]]}),
 drawdownOverlap:i=>{let peak=i.prices[0],max=0;for(const p of i.prices){peak=Math.max(peak,p);max=Math.max(max,100*(peak-p)/peak)}return {maxDrawdown:max,knownOverlap:sum(i.weightsA.map((a,j)=>Math.min(a,i.weightsB[j])))}},
 outcomes:i=>({total:i.success+i.fail+i.unknown,eligible:i.success+i.fail,successPct:100*i.success/(i.success+i.fail),unknown:i.unknown}),
 asOf:i=>i.cutoffs.map(t=>i.versions.filter(v=>v.published<=t&&v.retrieved<=t).sort((a,b)=>b.published-a.published)[0]?.id??null),
 screen:i=>({matches:i.funds.filter(([,a,b])=>a!==null&&b!==null&&a>=i.minReturn&&b<=i.maxDrop).map(([id])=>id),unknown:i.funds.filter(([,a,b])=>a!==null&&a>=i.minReturn&&b===null||a===null&&b!==null&&b<=i.maxDrop||a===null&&b===null).map(([id])=>id)}),
 crossing:i=>i.observations.slice(1).filter((x,j)=>i.observations[j]<i.threshold&&x>=i.threshold).length,
 dedupSources:i=>new Set(i.roots).size
};
for(const c of golden.cases)run(c.id,()=>{assert.equal(typeof oracle[c.op],'function');close(oracle[c.op](c.input),c.expected)});
const summary={metadataCount:3,referenceFixtureCount:golden.cases.length,total:result.length,pass:result.filter(x=>x.status==='PASS').length,fail:result.filter(x=>x.status==='FAIL').length,plannedProductCases:tests.length,plannedIntegrationJourneys:manifest.journeys.length,productAcceptanceExecuted:0};
console.log(JSON.stringify({version:manifest.version,baselineCommit:manifest.baselineCommit,node:process.version,mode:'Metadata/traceability + synthetic reference oracle only; no product acceptance, browser, security, live market or performance execution',inputHashes:{catalogue:sha('docs/features-and-functions.md'),caseManifest:sha('qa/acceptance/capability-cases-v1.json'),golden:sha('qa/acceptance/golden-v1.json')},summary,results:result},null,2));
process.exitCode=summary.fail?1:0;
