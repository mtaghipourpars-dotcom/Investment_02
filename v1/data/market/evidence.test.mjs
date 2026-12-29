import test from 'node:test';import assert from 'node:assert/strict';import {mkdtemp,readFile,rm} from 'node:fs/promises';import {join} from 'node:path';import {tmpdir} from 'node:os';import {DatabaseSync} from 'node:sqlite';
import {createEvidenceStore,decodeWorldBank,seedEvidence,fetchWorldBank,apiURL} from './evidence.mjs';
const id='FP.CPI.TOTL.ZG';
const fixture=()=>readFile(new URL('./raw/'+id+'.json',import.meta.url),'utf8');
test('real API archive: verified source, 44 observations, 2 explicit missing, annual inflation and non-live',async()=>{
 const folder=await mkdtemp(join(tmpdir(),'market-evidence-'));const path=join(folder,'data.sqlite');const db=createEvidenceStore(path);
 try{seedEvidence(db);const v=db.overview();assert.equal(v.marketQuotes,'UNAVAILABLE');assert.equal(v.series.flatMap(s=>s.snapshot.rows).length,44);
 assert.equal(v.series.flatMap(s=>s.snapshot.rows).filter(x=>x.value===null).length,2);
 assert.equal(db.latest(id).rows.at(-1).value,42.1712244965444);
 assert.equal(db.latest('NY.GDP.MKTP.KD.ZG').rows.at(-1).value,-0.982472688133171);
 assert.equal(db.latest('PA.NUS.FCRF').rows.at(-1).value,null);
 assert.equal(db.latest(id,'2026-12-28'),null);assert.equal(db.latest(id).isLive,false);
 const answer=db.purchasingPower({year:2025,nominalReturnBP:5000});assert.equal(answer.realReturnBP,551);assert.equal(answer.notPortfolioPerformance,true);
 assert.throws(()=>db.purchasingPower({year:2026,nominalReturnBP:5000}),e=>e.status===400);
 assert.throws(()=>db.purchasingPower({year:2025,nominalReturnBP:-10000}),e=>e.status===400);
 seedEvidence(db);assert.equal(db.overview().series.every(s=>s.versions.length===1),true);
 }finally{db.close();await rm(folder,{recursive:true,force:true})}
});
test('reject foreign country, malformed rows, invalid source, explicit missing preserved',async()=>{
 const raw=await fixture();for(const mutate of [x=>x[1][0].countryiso3code='USA',x=>x[1][0].value='42',x=>x[1][0].value=-101,x=>x[1][0].date='2024',x=>x[0].sourceid='3',x=>x[1].pop()]){
  const x=JSON.parse(raw);mutate(x);assert.throws(()=>decodeWorldBank(id,JSON.stringify(x)),e=>e.status===400);
 }
 assert.throws(()=>decodeWorldBank('__proto__',raw),e=>e.status===400);
 assert.throws(()=>apiURL('https://invalid.example'));
});
test('revision retained, as-of cutoff, idempotency, append-only enforcement, restart',async()=>{
 const folder=await mkdtemp(join(tmpdir(),'market-revision-'));const path=join(folder,'data.sqlite');let db=createEvidenceStore(path);
 try{seedEvidence(db);const initial=db.latest(id),raw=JSON.parse(await fixture());raw[0].lastupdated='2026-12-30';raw[1][0].value=43;
 db.ingest(id,JSON.stringify(raw),'2026-12-31');
 assert.equal(db.latest(id).rows.at(-1).value,43);assert.equal(db.latest(id,'2026-12-29').sha256,initial.sha256);
 assert.equal(db.ingest(id,JSON.stringify(raw),'2027-01-01').duplicate,true);assert.equal(db.overview().series.find(s=>s.id===id).versions.length,2);
 const sql=new DatabaseSync(path);try{assert.throws(()=>sql.exec('DELETE FROM market_batch'),/immutable market batch/);assert.throws(()=>sql.exec("UPDATE market_batch SET raw='x'"),/immutable market batch/)}finally{sql.close()}
 db.close();db=createEvidenceStore(path);seedEvidence(db);assert.equal(db.latest(id).rows.at(-1).value,43);
 }finally{db.close();await rm(folder,{recursive:true,force:true})}
});
test('fixed source HTTP reader accepts validated payload, denies HTTP error, invalid content and size',async()=>{
 const raw=await fixture();const fetcher=async(url,opts)=>{assert.equal(url,apiURL(id));assert.equal(opts.redirect,'error');return new Response(raw,{headers:{'content-type':'application/json'}})};
 assert.equal(await fetchWorldBank(id,{fetcher}),raw);
 await assert.rejects(fetchWorldBank(id,{fetcher:async()=>new Response('no',{status:503})}));
 await assert.rejects(fetchWorldBank(id,{fetcher:async()=>new Response(raw,{headers:{'content-type':'text/html'}})}));
 await assert.rejects(fetchWorldBank(id,{fetcher:async()=>new Response('x'.repeat(250001),{headers:{'content-type':'application/json'}})}));
});
test('market schema v1 migration rebuilds normalized observations from immutable archived raw',async()=>{
 const folder=await mkdtemp(join(tmpdir(),'market-migration-'));const path=join(folder,'data.sqlite');let db=createEvidenceStore(path);
 try{seedEvidence(db);db.close();const sql=new DatabaseSync(path);try{sql.exec('DROP TABLE market_observation; PRAGMA user_version=1;')}finally{sql.close()}
 db=createEvidenceStore(path);assert.equal(db.overview().series.flatMap(s=>s.snapshot.rows).length,44);
 const raw=new DatabaseSync(path);try{assert.equal(raw.prepare('SELECT count(*) n FROM market_observation').get().n,44);assert.throws(()=>raw.exec('DELETE FROM market_observation'),/immutable market observation/)}finally{raw.close()}
 }finally{db.close();await rm(folder,{recursive:true,force:true})}
});
