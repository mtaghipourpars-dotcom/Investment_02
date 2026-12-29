import {test} from 'node:test';
import assert from 'node:assert/strict';
import {mkdtempSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {randomUUID} from 'node:crypto';
import {DatabaseSync} from 'node:sqlite';
import {createWorkflowStore,evaluateWorkflowAlerts} from './workflows.mjs';
const actor={tenantId:randomUUID(),principalId:randomUUID(),role:'member'},other={...actor,principalId:randomUUID()},otherTenant={...actor,tenantId:randomUUID()};
const snapshot=(_ctx,sourceVersion,symbol)=>({classification:'SYNTHETIC',symbol,sourceVersion,asOf:'2026-12-01T08:00:00Z',status:sourceVersion==='stale'?'UNAVAILABLE':'AVAILABLE',priceIRR:sourceVersion==='stale'?null:sourceVersion==='initial'?10000:11000,returnBps:sourceVersion==='stale'?null:sourceVersion==='initial'?800:900,drawdownBps:sourceVersion==='stale'?null:600,navPremiumBps:sourceVersion==='stale'?null:sourceVersion==='initial'?500:250});
const cmd=(type,expectedVersion,fields)=>({type,expectedVersion,requestId:randomUUID(),...fields});
function fixture(t,overrides={}){const dir=mkdtempSync(join(tmpdir(),'invest-workflows-')),path=join(dir,'work.sqlite');const options={authorize:()=>true,snapshot,clock:()=>new Date('2026-12-29T12:00:00Z'),...overrides};let store=createWorkflowStore(path,options);t.after(()=>{store.close();rmSync(dir,{recursive:true,force:true})});return {get store(){return store},path,reopen(){store.close();store=createWorkflowStore(path,options);return store;}}}
const bad=(status,code)=>e=>e.status===status&&(!code||e.code===code);
test('watchlist durable, scope by both tenant and principal, exact request replay',t=>{
 const f=fixture(t),s=f.store;const x=cmd('watch-add',0,{symbol:'EQ-DEMO'});const state=s.apply(actor,x);assert.equal(state.version,1);assert.deepEqual(state.watchlist,[{symbol:'EQ-DEMO',addedAt:'2026-12-29T12:00:00.000Z'}]);assert.equal(s.get(other).version,0);assert.equal(s.get(otherTenant).version,0);assert.deepEqual(s.apply(actor,x),state);
 assert.throws(()=>s.apply(actor,{...x,symbol:'F-A'}),bad(409));assert.throws(()=>s.apply(actor,cmd('watch-add',0,{symbol:'F-A'})),bad(409));assert.throws(()=>s.apply(actor,cmd('watch-add',1,{symbol:'EQ-DEMO'})),bad(409));
 assert.equal(f.reopen().get(actor).version,1);assert.deepEqual(f.store.apply(actor,cmd('watch-remove',1,{symbol:'EQ-DEMO'})).watchlist,[]);assert.throws(()=>f.store.apply(actor,cmd('watch-remove',2,{symbol:'EQ-DEMO'})),bad(404));
});
test('persistent alerts, inclusive thresholds, unknown missing or stale, exact owner removal',t=>{
 const s=fixture(t).store;const a=s.apply(actor,cmd('alert-add',0,{symbol:'F-A',metric:'returnBps',operator:'gte',thresholdBps:800}));const id=a.alerts[0].id;
 assert.equal(evaluateWorkflowAlerts(a,[{id:'F-A',returnBP:800}],'initial')[0].state,'MATCH');assert.equal(evaluateWorkflowAlerts(a,[{id:'F-A',returnBP:799}],'initial')[0].state,'NO_MATCH');assert.equal(evaluateWorkflowAlerts(a,[],'initial')[0].state,'UNKNOWN');assert.equal(evaluateWorkflowAlerts(a,[{id:'F-A',returnBP:800}],'stale')[0].state,'UNKNOWN');assert.equal(evaluateWorkflowAlerts(a,[{id:'F-A',returnBP:800}],'initial')[0].notificationDelivered,false);
 assert.throws(()=>s.apply(other,cmd('alert-remove',0,{id})),bad(404));assert.throws(()=>s.apply(actor,cmd('alert-add',1,{symbol:'F-A',metric:'returnBps',operator:'gte',thresholdBps:800})),bad(409));
 assert.equal(s.apply(actor,cmd('alert-remove',1,{id})).alerts.length,0);
});
test('journal evidence from server, correction review computes deltas without overwriting original, one immutable review',t=>{
 let count=0;const f=fixture(t,{snapshot:(...args)=>{count++;return snapshot(...args)}});const s=f.store;
 const add=cmd('journal-add',0,{symbol:'F-A',thesis:'ارزیابی داده نمونه',action:'monitor',sourceVersion:'initial'});const a=s.apply(actor,add);assert.equal(count,1);assert.equal(a.journal[0].evidence.priceIRR,10000);assert.equal(a.journal[0].review,null);assert.throws(()=>s.apply(actor,{...add,evidence:{priceIRR:1}}),bad(400));assert.deepEqual(s.apply(actor,add),a);assert.equal(count,1);
 const id=a.journal[0].id;assert.throws(()=>s.apply(other,cmd('journal-review',0,{id,outcome:'confirmed',note:'x',sourceVersion:'corrected'})),bad(404));
 const review=cmd('journal-review',1,{id,outcome:'undetermined',note:'اصلاح داده نمونه',sourceVersion:'corrected'});const b=s.apply(actor,review);assert.equal(count,2);assert.equal(b.journal[0].evidence.priceIRR,10000);assert.equal(b.journal[0].review.evidence.priceIRR,11000);assert.deepEqual(b.journal[0].review.delta,{priceIRR:1000,returnBps:100,drawdownBps:0,navPremiumBps:-250});assert.equal(b.journal[0].review.outcome,'undetermined');assert.throws(()=>s.apply(actor,cmd('journal-review',2,{id,outcome:'confirmed',note:'x',sourceVersion:'initial'})),bad(409));assert.deepEqual(f.reopen().get(actor),b);
});
test('stale evidence does not make fabricated return or inferred outcome',t=>{
 const s=fixture(t).store;const state=s.apply(actor,cmd('journal-add',0,{symbol:'F-B',thesis:'بازبینی',action:'no-action',sourceVersion:'initial'}));const r=s.apply(actor,cmd('journal-review',1,{id:state.journal[0].id,outcome:'undetermined',note:'عدم دسترسی به داده',sourceVersion:'stale'}));assert.deepEqual(r.journal[0].review.delta,{priceIRR:null,returnBps:null,drawdownBps:null,navPremiumBps:null});assert.equal(r.journal[0].review.evidence.status,'UNAVAILABLE');
});
test('invalid inputs/role and revoked session callback rejected before write or read',t=>{
 let permit=true;const s=fixture(t,{authorize:()=>permit}).store;
 for(const body of [cmd('watch-add',0,{symbol:'REAL'}),cmd('watch-add',0,{symbol:'F-A',tenantId:actor.tenantId}),cmd('alert-add',0,{symbol:'F-A',metric:'drawdownBps',operator:'gte',thresholdBps:-1}),cmd('journal-add',0,{symbol:'F-A',thesis:'',action:'monitor',sourceVersion:'initial'}),cmd('journal-add',0,{symbol:'F-A',thesis:'x',action:'buy',sourceVersion:'initial'})])assert.throws(()=>s.apply(actor,body),bad(400));
 const viewer={...actor,role:'viewer'};assert.equal(s.get(viewer).version,0);assert.throws(()=>s.apply(viewer,cmd('watch-add',0,{symbol:'F-A'})),bad(403));permit=false;assert.throws(()=>s.get(actor),bad(403));assert.throws(()=>s.apply(actor,cmd('watch-add',0,{symbol:'F-A'})),bad(403));permit=true;assert.equal(s.get(actor).version,0);
});
test('corrupt/unavailable server snapshot fails closed and leaves event count unchanged',t=>{
 const s=fixture(t,{snapshot:(...args)=>({...snapshot(...args),classification:'REAL'})}).store;assert.throws(()=>s.apply(actor,cmd('journal-add',0,{symbol:'F-A',thesis:'x',action:'monitor',sourceVersion:'initial'})),/INVALID_SERVER_EVIDENCE/);assert.equal(s.get(actor).version,0);
});
test('database refuses mutation of event history and unrelated preexisting database',t=>{
 const f=fixture(t);f.store.apply(actor,cmd('watch-add',0,{symbol:'F-A'}));const db=new DatabaseSync(f.path);try{assert.throws(()=>db.exec("UPDATE workflow_event SET payload='{}'"),/immutable/);assert.throws(()=>db.exec('DELETE FROM workflow_event'),/immutable/)}finally{db.close()}
 const unrelated=join(f.path,'..','other.sqlite');const otherDb=new DatabaseSync(unrelated);otherDb.exec('CREATE TABLE unrelated(a INTEGER)');otherDb.close();assert.throws(()=>createWorkflowStore(unrelated,{authorize:()=>true,snapshot}),/WORKFLOW_DATABASE_UNSUPPORTED/);
});
