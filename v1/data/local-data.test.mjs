import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtempSync,rmSync,statSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {randomUUID} from 'node:crypto';
import {DatabaseSync} from 'node:sqlite';
import {createLocalData} from './local-data.mjs';
import {DEFAULT_PROFILE} from '../../platform/app/profile.mjs';
const arg=(subject,tenantId,sessionId,n,role='member',tenantKind='organization')=>({issuer:'https://synthetic.invalid',subject,tenantId,sessionId,issuedAt:n,expiresAt:n+600,role,tenantKind});
const profile=(expectedVersion,changes={},requestId=randomUUID())=>({expectedVersion,requestId,values:{...DEFAULT_PROFILE,...changes}});
const cid=()=>randomUUID();
const check=(status,code)=>e=>e.status===status&&(code===undefined||e.code===code);
test('real durable SQLite store: identity, immutable records, rollback, scoped billing, restart',async t=>{
 const dir=mkdtempSync(join(tmpdir(),'investment-v1-data-')),path=join(dir,'local.sqlite');
 let n=Math.floor(Date.now()/1000),d=createLocalData(path,{clock:()=>n});
 let raw;
 try {
  const org=randomUUID(),other=randomUUID(),viewOrg=randomUUID();
  const aa=arg('alice',org,'session-alice-org',n,'owner'),bb=arg('bob',org,'session-bob-org',n),oo=arg('alice',other,'session-alice-other',n,'owner','individual'),vv=arg('viewer',viewOrg,'session-viewer',n,'viewer');
  const a={...d.provisionSession(aa),issuedAt:n},b={...d.provisionSession(bb),issuedAt:n},o={...d.provisionSession(oo),issuedAt:n},v={...d.provisionSession(vv),issuedAt:n};
  await t.test('identity resolver, persistent fixture role, cross-tenant session binding',()=>{
   assert.equal(d.resolveIdentity(aa).principal_id,a.principalId);assert.equal(d.resolveIdentity({...aa,tenantId:other}),null);
   assert.equal(d.resolveIdentity({...aa,subject:'bob'}),null);assert.equal(d.resolveIdentity({...aa,issuedAt:n+31}),null);
   assert.equal(d.resolveIdentity({...aa,issuedAt:n-1}),null);
   assert.deepEqual(d.provisionSession(aa),{principalId:a.principalId,tenantId:org,sessionId:aa.sessionId,role:'owner'});
   assert.throws(()=>d.provisionSession({...aa,role:'member'}),check(403));
   assert.throws(()=>d.provisionSession(arg('new-person',other,'session-extra',n,'member','individual')),check(403));
   assert.equal(d.resolveIdentity(arg('new-person',other,'session-extra',n,'member','individual')),null);
  });
  await t.test('missing, spoofed, stale context denied; viewer cannot write',()=>{
   assert.throws(()=>d.getProfile(null),check(403));
   assert.throws(()=>d.getProfile({...a,principalId:b.principalId}),check(403));
   assert.throws(()=>d.getProfile({...a,role:'member'}),check(403));
   assert.throws(()=>d.appendProfile(v,profile(0),cid()),check(403));
  });
  let first=profile(0,{researchConsent:true,activityConsent:true});
  await t.test('profile append, retry, conflict, exact schema, consent initialization',()=>{
   assert.equal(d.getProfile(a).version,0);
   assert.equal(d.appendProfile(a,first,cid()).version,1);assert.equal(d.appendProfile(a,first,cid()).version,1);
   assert.throws(()=>d.appendProfile(a,profile(0,{risk:'low'},first.requestId),cid()),check(409));
   assert.throws(()=>d.appendProfile(a,profile(0),cid()),check(409));
   assert.throws(()=>d.appendProfile(a,profile(1,{bad:'extra'}),cid()),check(400));
   assert.equal(d.listAudit(a).items.length,3);assert.equal(d.listConsent(a).items.length,2);
  });
  await t.test('organization owner cannot see other member or another tenant data',()=>{
   assert.equal(d.getProfile(b).version,0);assert.equal(d.getProfile(o).version,0);
   d.appendProfile(b,profile(0,{risk:'low'}),cid());d.appendProfile(o,profile(0,{risk:'high'}),cid());
   assert.equal(d.getProfile(a).values.risk,'unspecified');
   assert.equal(d.getProfile(b).values.risk,'low');assert.equal(d.getProfile(o).values.risk,'high');
   assert.equal(d.listAudit(a).items.length,3);
  });
  let decision;
  await t.test('profile version is snapshotted to immutable decision; source exposure server-derived',()=>{
   const requestId=randomUUID();decision=d.appendDecision(a,{requestId,choice:'review',sourceVersion:'initial'},cid());
   assert.equal(decision.exposure_bp,1800);assert.equal(decision.profile_version,1);
   assert.throws(()=>d.appendDecision(a,{requestId,choice:'review',sourceVersion:'corrected'},cid()),check(409));
   assert.throws(()=>d.appendDecision(a,{requestId:randomUUID(),choice:'review',sourceVersion:'initial',exposureBp:9999},cid()),check(400));
   assert.deepEqual(d.appendDecision(a,{requestId,choice:'review',sourceVersion:'initial'},cid()),decision);
   assert.equal(d.listDecisions(b).items.length,0);
  });
  await t.test('consent governs activity and append-only persisted revocation',()=>{
   const id=randomUUID();assert.deepEqual(d.recordActivity(a,{requestId:id,page:'home'},cid()),{recorded:true});
   const len=d.listAudit(a).items.length;
   assert.deepEqual(d.recordActivity(a,{requestId:id,page:'home'},cid()),{recorded:true});assert.equal(d.listAudit(a).items.length,len);
   assert.throws(()=>d.recordActivity(a,{requestId:id,page:'portfolio'},cid()),check(409));
   assert.equal(d.appendProfile(a,profile(1,{researchConsent:true,activityConsent:false}),cid()).version,2);
   assert.deepEqual(d.recordActivity(a,{requestId:randomUUID(),page:'profile'},cid()),{recorded:false});
   assert.equal(d.listConsent(a).items.length,3);assert.equal(d.listConsent(a).items[0].granted,false);
   assert.equal(d.listDecisions(a).items[0].profile_version,1);
  });
  await t.test('bounded local-owner keyset pagination',()=>{
   const p=d.listProfiles(a,{limit:1});assert.equal(p.items[0].version,2);assert.equal(p.nextBefore,2);
   const p2=d.listProfiles(a,{before:p.nextBefore,limit:1});assert.equal(p2.items[0].version,1);assert.equal(p2.nextBefore,null);
   assert.throws(()=>d.listProfiles(a,{limit:51}),check(400));assert.throws(()=>d.listAudit(a,{before:0}),check(400));
  });
  let order,verified,mismatched,cancelled;
  await t.test('fixed price and owner scoping; verified/review/failed terminal transitions and replay',()=>{
   const requestId=randomUUID();
   order=d.createMockOrder(a,{requestId,sku:'plus',cycle:'month'},cid());
   assert.equal(order.amountIRR,3900000);assert.equal(order.amountToman,390000);assert.equal(order.status,'pending');
   assert.deepEqual(d.createMockOrder(a,{requestId,sku:'plus',cycle:'month'},cid()),order);
   assert.throws(()=>d.createMockOrder(a,{requestId,sku:'pro',cycle:'month'},cid()),check(409));
   assert.throws(()=>d.createMockOrder(a,{requestId:randomUUID(),sku:'plus',cycle:'month',amountIRR:1},cid()),check(400));
   assert.throws(()=>d.verifyMockOrder(b,{orderId:order.id,scenario:'success'},cid()),check(404));
   verified=d.verifyMockOrder(a,{orderId:order.id,scenario:'success'},cid());assert.equal(verified.status,'verified');
   assert.deepEqual(d.verifyMockOrder(a,{orderId:order.id,scenario:'cancel'},cid()),verified);
   const m=d.createMockOrder(a,{requestId:randomUUID(),sku:'report',cycle:'once'},cid());
   mismatched=d.verifyMockOrder(a,{orderId:m.id,scenario:'mismatch'},cid());assert.equal(mismatched.status,'review');assert.equal(mismatched.receiptRef,null);
   const x=d.createMockOrder(a,{requestId:randomUUID(),sku:'pro',cycle:'year'},cid());
   cancelled=d.verifyMockOrder(a,{orderId:x.id,scenario:'cancel'},cid());assert.equal(cancelled.status,'failed');assert.equal(cancelled.receiptRef,null);
   assert.equal(d.listMockOrders(b).items.length,0);
  });
  raw=new DatabaseSync(path);
  await t.test('DB-level immutability and referential/price constraints under actual on-disk database',()=>{
   raw.exec('PRAGMA foreign_keys=ON;PRAGMA recursive_triggers=ON;');
   assert.equal(raw.prepare('PRAGMA journal_mode').get().journal_mode,'wal');
   for(const table of ['profile_version','decision_snapshot','audit_event','consent_event','billing_event','mock_order']){
    assert.throws(()=>raw.exec('DELETE FROM '+table),/immutable/);
   }
   assert.throws(()=>raw.exec("UPDATE mock_order SET amount_irr=1 WHERE status='verified'"),/invalid order transition/);
   assert.throws(()=>raw.exec("UPDATE profile_version SET payload='{}'"),/immutable/);
   assert.equal(raw.prepare('PRAGMA foreign_key_check').all().length,0);
   assert.equal(raw.prepare('PRAGMA integrity_check').get().integrity_check,'ok');
   assert.equal(raw.prepare('SELECT count(*) n FROM billing_event').get().n,6);
   assert.equal(raw.prepare("SELECT count(*) n FROM audit_event WHERE action='payment.verify'").get().n,3);
  });
  await t.test('injected consent failure rolls back profile and audit atomically',()=>{
   const before=d.listAudit(a).items.length;
   raw.exec("CREATE TRIGGER test_fail_consent BEFORE INSERT ON consent_event BEGIN SELECT RAISE(ABORT,'test rollback'); END");
   assert.throws(()=>d.appendProfile(a,profile(2,{activityConsent:true}),cid()),/test rollback/);
   assert.equal(d.getProfile(a).version,2);assert.equal(d.listAudit(a).items.length,before);
   raw.exec('DROP TRIGGER test_fail_consent');
  });
  await t.test('second store connection sees writes and stale version rejection',()=>{
   const d2=createLocalData(path,{clock:()=>n});
   try{
    assert.equal(d2.getProfile(a).version,2);
    assert.equal(d2.appendProfile(a,profile(2),cid()).version,3);
    assert.throws(()=>d.appendProfile(a,profile(2),cid()),check(409));
    assert.equal(d.getProfile(a).version,3);
   }finally{d2.close()}
  });
  await t.test('session revoke live and durable; old context cannot be reused',()=>{
   assert.equal(d.revokeSession({...bb,revokedAt:n}),true);assert.equal(d.resolveIdentity(bb),null);
   assert.throws(()=>d.getProfile(b),check(403));assert.throws(()=>d.provisionSession(bb),check(403));
   assert.equal(d.revokeSession({...bb,revokedAt:n}),true);
  });
  await t.test('close and reopen durable DB, persistent profile, decisions, orders, audit and revocation',()=>{
   raw.close();raw=null;d.close();assert.ok(statSync(path).size>0);
   d=createLocalData(path,{clock:()=>n});
   assert.equal(d.getProfile(a).version,3);
   assert.deepEqual(d.listDecisions(a).items[0],decision);
   assert.deepEqual(d.listMockOrders(a).items.find(x=>x.id===verified.id),verified);
   assert.ok(d.listAudit(a).items.length>=15);assert.equal(d.resolveIdentity(bb),null);
  });
  await t.test('session expiration uses trusted current time',()=>{
   n+=601;assert.equal(d.resolveIdentity(aa),null);assert.throws(()=>d.getProfile(a),check(403));
  });
 }finally{if(raw)raw.close();d.close();rmSync(dir,{recursive:true,force:true})}
});
