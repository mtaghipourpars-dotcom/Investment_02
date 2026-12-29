import test from 'node:test';
import assert from 'node:assert/strict';
import {createHandler} from './handler.mjs';
import {createPostgresStore} from './postgres.mjs';
import {HttpError} from './profile.mjs';
const tenant='11111111-1111-4111-8111-111111111111',person='22222222-2222-4222-8222-222222222222',id='33333333-3333-4333-8333-333333333333';
const ctx={tenantId:tenant,principalId:person,sessionId:'fixture',issuedAt:1700000000,role:'member'};
const cursor='2026-12-29T13:22:01.123456Z|'+id;
const valid={id,profileVersion:1,sourceVersion:'synthetic-1',evidence:{choice:'watch',exposureBp:1000}};
function handler(role='member'){
 const calls=[];const store={
  listConsents:async(c,p)=>{calls.push(['consent',c,p]);return {items:[],nextBefore:null}},
  listAudit:async(c,p)=>{calls.push(['audit',c,p]);return {items:[],nextBefore:null}},
  listDecisions:async(c,p)=>{calls.push(['decision',c,p]);return {items:[],nextBefore:null}},
  appendDecision:async(c,b,cid)=>{calls.push(['append',c,b,cid]);return {id:b.id}}
 };
 return {calls,handle:createHandler({store,authorize:async(r,t,action)=>{
  if(r.headers.get('authorization')!=='Bearer synthetic')throw new HttpError(401,'UNAUTHENTICATED');
  if(t!==tenant||role==='viewer'&&action.endsWith(':write'))throw new HttpError(403,'ACCESS_DENIED');calls.push(['permission',action]);return {...ctx,role};
 }})};
}
function req(path,body,options={}){return new Request('https://api.example.invalid'+path,{method:body?'POST':'GET',headers:{Authorization:'Bearer synthetic','X-Tenant-Id':tenant,...(body?{'Content-Type':'application/json'}:{}),...options},...(body?{body:JSON.stringify(body)}:{})})}
test('consent/audit/decision history are individually permissioned and exact microsecond cursor preserved',async()=>{
 const f=handler();for(const kind of ['consent','audit','decision']){const r=await f.handle(req('/v1/'+kind+'/history?before='+encodeURIComponent(cursor)+'&limit=2'));assert.equal(r.status,200);assert.deepEqual(f.calls.at(-2),['permission',kind+':read']);assert.deepEqual(f.calls.at(-1),[kind,ctx,{before:{at:cursor.split('|')[0],id},limit:2}]);assert.equal(r.headers.get('cache-control'),'private, no-store')}
});
test('history denies duplicate fields, malformed or impossible calendar timestamp, forbidden query keys and oversized page',async()=>{
 const f=handler();for(const q of ['limit=51','limit=2&limit=2','tenantId='+tenant,'before=bad','before='+encodeURIComponent('2026-02-31T12:00:00.123456Z|'+id),'before='+encodeURIComponent('2026-12-29T13:22:01.123Z|'+id)])assert.equal((await f.handle(req('/v1/audit/history?'+q))).status,400);
 assert.equal(f.calls.filter(c=>c[0]!=='permission').length,0);
});
test('decision strict schema and caller cannot override permission, scope or correlation',async()=>{
 const f=handler();assert.equal((await f.handle(req('/v1/decision',valid))).status,200);assert.deepEqual(f.calls.at(-2),['permission','decision:write']);assert.deepEqual(f.calls.at(-1).slice(0,3),['append',ctx,valid]);assert.match(f.calls.at(-1)[3],/^[0-9a-f-]{36}$/);
 for(const body of [{...valid,principalId:person},{...valid,profileVersion:0},{...valid,evidence:{choice:'buy',exposureBp:1000}},{...valid,evidence:{choice:'watch',exposureBp:1.5}},{...valid,evidence:{choice:'record',exposureBp:10001}},{...valid,sourceVersion:'a b'},{...valid,evidence:{choice:'record',exposureBp:1,notes:'private'}}])assert.equal((await f.handle(req('/v1/decision',body))).status,400);
 assert.equal(f.calls.filter(c=>c[0]==='append').length,1);const v=handler('viewer');assert.equal((await v.handle(req('/v1/decision',valid))).status,403);assert.equal(v.calls.length,0);
});
function adapters(failure){
 const trace=[];const secondId='44444444-4444-4444-8444-444444444444';
 const client={async query(sql,v){trace.push([sql,v]);if(sql.includes('request_context'))return {rows:[{tenant_id:tenant,principal_id:person,membership_role:'member'}]};if(sql.includes('append_decision')){if(failure){const e=Error('private db detail');e.code=failure;throw e}return {rows:[{id,profile_version:'1',source_version:valid.sourceVersion,evidence:valid.evidence}]}}if(sql.includes('to_char'))return {rows:[{id,at:'2026-12-29T13:22:01.123456Z'},{id:secondId,at:'2026-12-28T13:22:01.123455Z'}]};return {rows:[]}},release(){trace.push(['release'])}};
 return {trace,store:createPostgresStore({authPool:{query:async()=>({rows:[]})},apiPool:{connect:async()=>client}})};
}
test('PG adapter uses transaction-local revalidation, explicit owner predicate, fixed table and bound tuple cursor',async()=>{
 const {trace,store}=adapters();for(const [method,table] of [['listConsents','consent_event'],['listAudit','audit_event'],['listDecisions','decision_snapshot']]){const r=await store[method](ctx,{before:{at:cursor.split('|')[0],id},limit:1});assert.equal(r.nextBefore,cursor);assert.equal(r.items.length,1);const [sql,v]=trace.filter(([q])=>q.includes('to_char')).at(-1);assert.ok(sql.includes('FROM investment.'+table));assert.ok(sql.includes('tenant_id=$1 AND principal_id=$2'));assert.ok(sql.includes(',$4::uuid)'));assert.deepEqual(v,[tenant,person,cursor.split('|')[0],id,2]);assert.equal(trace.at(-2)[0],'COMMIT');assert.equal(trace.at(-1)[0],'release')}
});
test('PG decision uses database transaction, binds payload and maps foreign key conflict without leaking detail',async()=>{
 const good=adapters();const r=await good.store.appendDecision(ctx,valid,id);assert.equal(r.id,id);const entry=good.trace.find(([q])=>q.includes('append_decision'));assert.deepEqual(entry[1],[id,1,valid.sourceVersion,JSON.stringify(valid.evidence),id]);assert.ok(good.trace.some(([q])=>q==='COMMIT'));
 const bad=adapters('23503');await assert.rejects(bad.store.appendDecision(ctx,valid,id),{status:409,code:'VERSION_OR_REQUEST_CONFLICT'});assert.ok(bad.trace.some(([q])=>q==='ROLLBACK'));assert.ok(!bad.trace.some(([q])=>q==='COMMIT'));
});
