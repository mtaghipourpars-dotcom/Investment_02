import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtemp,rm,readFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {randomUUID} from 'node:crypto';
import {DatabaseSync} from 'node:sqlite';
import {createLocalData} from './local-data.mjs';
import {summarizeLedger,parseLedgerEvent} from './portfolio-domain.mjs';
import {startV1} from '../server.mjs';
import {call,login,ok,denied} from '../qa/http-helpers.mjs';
const request=(expectedVersion,kind,account,fields)=>({requestId:randomUUID(),expectedVersion,kind,account,...fields});
const trade=(symbol,quantity,unitPriceIRR,feeIRR)=>({symbol,quantity,unitPriceIRR,feeIRR});
const check=(status,code)=>e=>e.status===status&&(code===undefined||e.code===code);

test('reference FIFO arithmetic: two lots, partial sale, realized/unrealized and stale abstention',()=>{
 const rows=[
  request(0,'deposit','A',{amountIRR:1_000_000}),request(1,'buy','A',trade('EQ-DEMO',10,10000,1001)),
  request(2,'buy','A',trade('EQ-DEMO',10,11000,1000)),request(3,'transfer','A',{amountIRR:200000,targetAccount:'B'}),
  request(4,'buy','B',trade('FIXED-DEMO',10,10000,0)),request(5,'sell','A',trade('EQ-DEMO',15,13000,1000)),
 ].map(parseLedgerEvent);
 const initial=summarizeLedger(rows),a=initial.accounts[0],b=initial.accounts[1];
 // Cost of sale 101001 + 55500=156501; proceeds 194000; realized 37499.
 assert.equal(a.realizedIRR,37499);
 assert.equal(a.positions[0].costIRR,55500);
 assert.equal(a.positions[0].unrealizedIRR,4500);
 assert.equal(a.cashIRR,781999);assert.equal(b.cashIRR,100000);
 assert.equal(initial.total.netExternalIRR,1000000);
 assert.equal(initial.total.navIRR,1041999);
 assert.equal(initial.total.profitIRR,41999);
 assert.equal(initial.total.realizedIRR+initial.total.unrealizedIRR,initial.total.profitIRR);
 assert.equal(initial.accounts.reduce((v,r)=>v+r.netTransfersIRR,0),0);
 assert.equal(initial.total.largestPositionBP,959);
 const corrected=summarizeLedger(rows,'corrected');
 assert.equal(corrected.total.navIRR-initial.total.navIRR,3500);
 assert.equal(corrected.total.realizedIRR,37499);
 const stale=summarizeLedger(rows,'stale');assert.equal(stale.total.navIRR,null);assert.equal(stale.total.profitIRR,null);assert.equal(stale.total.largestPositionBP,null);assert.equal(stale.total.cashIRR,881999);
 const liquid=summarizeLedger([...rows,request(6,'sell','A',trade('EQ-DEMO',5,12000,500))]);
 assert.equal(liquid.accounts[0].positions.length,0);assert.equal(liquid.total.realizedIRR,41499);
});
test('partial allocation preserves every rial and invalid data denied',()=>{
 const rows=[request(0,'deposit','A',{amountIRR:10000}),request(1,'buy','A',trade('EQ-DEMO',3,100,1)),request(2,'sell','A',trade('EQ-DEMO',1,100,0)),request(3,'sell','A',trade('EQ-DEMO',1,100,0)),request(4,'sell','A',trade('EQ-DEMO',1,100,0))];
 const s=summarizeLedger(rows);assert.equal(s.total.realizedIRR,-1);assert.equal(s.total.profitIRR,-1);assert.equal(s.total.positions.length,0);
 assert.throws(()=>parseLedgerEvent(request(0,'deposit','A',{amountIRR:0.1})),check(400));
 assert.throws(()=>parseLedgerEvent(request(0,'deposit','A',{amountIRR:1,tenantId:randomUUID()})),check(400));
 assert.throws(()=>parseLedgerEvent(request(0,'buy','A',trade(['EQ-DEMO'],1,100,0))),check(400));
 assert.throws(()=>parseLedgerEvent(request(0,'sell','A',trade('EQ-DEMO',1,100,101))),check(400));
 assert.throws(()=>parseLedgerEvent(request(0,'transfer','A',{amountIRR:1,targetAccount:'A'})),check(400));
 assert.throws(()=>summarizeLedger([request(0,'buy','A',trade('EQ-DEMO',1,100,0))]),check(409,'INSUFFICIENT_CASH'));
 assert.throws(()=>summarizeLedger([request(0,'sell','A',trade('EQ-DEMO',1,100,0))]),check(409,'INSUFFICIENT_QUANTITY'));
});
test('schema v1 migration preserves old profile and scope, journal survives restart and is append-only',async()=>{
 const folder=await mkdtemp(join(tmpdir(),'invest-ledger-')),dbPath=join(folder,'legacy.db');let db,d;
 try{
  db=new DatabaseSync(dbPath);db.exec(await readFile(new URL('./schema.sql',import.meta.url),'utf8')+'\nPRAGMA user_version=1;');
  db.exec('PRAGMA application_id='+0x4956324c+';');
  const t=randomUUID(),p=randomUUID(),issuedAt=Math.floor(Date.now()/1000),legacySession='session-legacy';
  db.prepare("INSERT INTO tenant(id,kind) VALUES(?,'individual')").run(t);
  db.prepare("INSERT INTO principal(id,issuer,subject) VALUES(?,'https://synthetic.invalid','legacy')").run(p);
  db.prepare("INSERT INTO membership(tenant_id,principal_id,role) VALUES(?,?,'owner')").run(t,p);
  db.prepare("INSERT INTO identity_session(tenant_id,principal_id,session_id,issued_at,expires_at) VALUES(?,?,?,?,?)").run(t,p,legacySession,issuedAt,issuedAt+600);
  db.close();db=null;d=createLocalData(dbPath);
  const a={tenantId:t,principalId:p,role:'owner',sessionId:legacySession,issuedAt};
  assert.equal(d.getProfile(a).version,0);
  const event=request(0,'deposit','A',{amountIRR:100000});
  const first=d.appendLedger(a,event,randomUUID());assert.deepEqual(d.appendLedger(a,event,randomUUID()),first);
  assert.throws(()=>d.appendLedger(a,{...event,amountIRR:999},randomUUID()),check(409));
  assert.throws(()=>d.appendLedger(a,request(0,'deposit','A',{amountIRR:100}),randomUUID()),check(409));
  assert.throws(()=>d.appendLedger(a,request(1,'withdraw','A',{amountIRR:100001}),randomUUID()),check(409));
  assert.throws(()=>d.getLedger({...a,principalId:randomUUID()}),check(403));
  const viewer=d.provisionSession({issuer:'https://synthetic.invalid',subject:'viewer',tenantId:randomUUID(),sessionId:'session-viewer',issuedAt,expiresAt:issuedAt+600,role:'viewer'});
  assert.equal(d.getLedger({...viewer,issuedAt}).version,0);
  assert.throws(()=>d.appendLedger({...viewer,issuedAt},request(0,'deposit','A',{amountIRR:100}),randomUUID()),check(403));
  d.close();d=null;db=new DatabaseSync(dbPath);
  assert.equal(db.prepare('PRAGMA user_version').get().user_version,3);
  assert.equal(db.prepare('SELECT count(*) n FROM portfolio_event').get().n,1);
  assert.throws(()=>db.exec('DELETE FROM portfolio_event'),/immutable portfolio_event/);
  assert.throws(()=>db.exec("UPDATE portfolio_event SET payload='{}'"),/immutable portfolio_event/);
  assert.equal(db.prepare('PRAGMA integrity_check').get().integrity_check,'ok');
  db.close();db=null;d=createLocalData(dbPath);
  assert.equal(d.getLedger(a).total.cashIRR,100000);assert.equal(d.getLedger(a).events[0].correlation,first.correlation);
 }finally{d?.close();db?.close();await rm(folder,{recursive:true,force:true})}
});
test('HTTP journey: identity, durable ledger, FIFO valuation, replay, stale data and pagination',async t=>{
 const folder=await mkdtemp(join(tmpdir(),'invest-ledger-http-')),path=join(folder,'data.db');let s;
 t.after(async()=>{if(s)await s.close();await rm(folder,{recursive:true,force:true})});
 s=await startV1({dbPath:path});
 const route='/api/ops/portfolio/ledger',origin=s.origin;
 denied(await call(origin,route));
 const cookie=await login(origin,'alice'),bob=await login(origin,'bob'),oa=await login(origin,'org-alice'),ob=await login(origin,'org-bob');
 const post=body=>call(origin,route,{cookie,body});
 const dep=request(0,'deposit','A',{amountIRR:100000});
 const first=ok(await post(dep)).event;assert.deepEqual(ok(await post(dep)).event,first);denied(await post({...dep,amountIRR:200000}),[409]);
 denied(await call(origin,route,{cookie,body:request(1,'withdraw','A',{amountIRR:1}),originHeader:'https://wrong.invalid'}),[403]);
 const simultaneous=await Promise.all([post(request(1,'buy','A',trade('EQ-DEMO',1,10000,100))),post(request(1,'buy','A',trade('EQ-DEMO',1,10000,100)))]);
 assert.deepEqual(simultaneous.map(x=>x.status).sort(),[200,409]);
 ok(await post(request(2,'transfer','A',{amountIRR:10000,targetAccount:'B'})));
 ok(await post(request(3,'sell','A',trade('EQ-DEMO',1,12000,100))));
 const summary=ok(await call(origin,route,{cookie}));assert.equal(summary.version,4);assert.equal(summary.total.cashIRR,101800);assert.equal(summary.total.profitIRR,1800);
 assert.equal(ok(await call(origin,route,{cookie:bob})).version,0);
 ok(await call(origin,route,{cookie:ob,body:request(0,'deposit','A',{amountIRR:500})}));
 assert.equal(ok(await call(origin,route,{cookie:oa})).version,0);
 assert.equal(ok(await call(origin,route+'?sourceVersion=stale',{cookie})).total.navIRR,null);
 denied(await call(origin,route+'?sourceVersion=live',{cookie}),[400]);
 denied(await call(origin,route+'?limit=999',{cookie}),[400]);
 const page=ok(await call(origin,route+'?limit=2',{cookie}));assert.deepEqual(page.events.map(e=>e.seq),[4,3]);
 assert.deepEqual(ok(await call(origin,route+'?limit=2&before='+page.nextBefore,{cookie})).events.map(e=>e.seq),[2,1]);
 await s.close();s=await startV1({dbPath:path});const resumed=await login(s.origin,'alice');
 assert.equal(ok(await call(s.origin,route,{cookie:resumed})).total.cashIRR,101800);
});
