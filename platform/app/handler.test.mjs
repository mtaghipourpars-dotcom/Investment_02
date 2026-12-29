import test from 'node:test';
import assert from 'node:assert/strict';
import {createHandler} from './handler.mjs';
import {createPostgresStore} from './postgres.mjs';
import {DEFAULT_PROFILE,HttpError} from './profile.mjs';
const a='11111111-1111-4111-8111-111111111111',b='22222222-2222-4222-8222-222222222222',p='33333333-3333-4333-8333-333333333333',req='44444444-4444-4444-8444-444444444444';
const ctx={tenantId:a,principalId:p,sessionId:'fixture',issuedAt:1700000000,role:'member'};
const calls=[];
const store={
 async getProfile(c){calls.push(['get',c]);return {version:0,values:DEFAULT_PROFILE}},
 async listProfiles(c,page){calls.push(['history',page]);return {items:[],nextBefore:null}},
 async appendProfile(c,body,cid){calls.push(['append',c,body,cid]);return {version:1,values:body.values}}
};
const authorize=async(r,tenant,permission)=>{if(r.headers.get('authorization')!=='Bearer synthetic')throw new HttpError(401,'UNAUTHENTICATED');if(tenant!==a)throw new HttpError(403,'ACCESS_DENIED');calls.push(['auth',permission]);return ctx};
const handle=createHandler({authorize,store});
function request(path,{method='GET',tenant=a,token='synthetic',origin,body,headers={}}={}){
 return new Request('https://api.example.test'+path,{method,headers:{'X-Tenant-Id':tenant,...(token?{Authorization:'Bearer '+token}:{}),...(origin?{Origin:origin}:{}),...(body?{'Content-Type':'application/json'}:{}),...headers},...(body?{body:typeof body==='string'?body:JSON.stringify(body)}:{})});
}
const payload={expectedVersion:0,requestId:req,values:{...DEFAULT_PROFILE}};
test('missing bearer denied before store access',async()=>{const r=await handle(request('/v1/profile',{token:''}));assert.equal(r.status,401);assert.equal(calls.length,0)});
test('tenant spoof denied before data call',async()=>{let n=calls.length;assert.equal((await handle(request('/v1/profile',{tenant:b}))).status,403);assert.equal(calls.length,n)});
test('identity header is ignored, trusted actor only',async()=>{const r=await handle(request('/v1/me',{headers:{'x-user-id':b}}));assert.equal(r.status,200);assert.equal((await r.json()).principalId,p)});
test('profile read with ownership scope',async()=>{const r=await handle(request('/v1/profile'));assert.equal(r.status,200);assert.equal(calls.at(-1)[1].principalId,p);assert.equal(r.headers.get('cache-control'),'private, no-store')});
test('unknown profile key rejected',async()=>{let n=calls.filter(x=>x[0]==='append').length;const r=await handle(request('/v1/profile',{method:'POST',body:{...payload,values:{...DEFAULT_PROFILE,card:'not allowed'}}}));assert.equal(r.status,400);assert.equal(calls.filter(x=>x[0]==='append').length,n)});
test('write accepts complete schema; server-generated audit correlation',async()=>{const r=await handle(request('/v1/profile',{method:'POST',body:payload}));assert.equal(r.status,200);assert.equal(calls.at(-1)[0],'append');assert.match(calls.at(-1)[3],/^[0-9a-f-]{36}$/);assert.equal((await r.json()).profile.version,1)});
test('cross-origin denied',async()=>{assert.equal((await handle(request('/v1/profile',{method:'POST',body:payload,origin:'https://elsewhere.test'}))).status,403)});
test('incorrect content type denied',async()=>{assert.equal((await handle(request('/v1/profile',{method:'POST',body:payload,headers:{'Content-Type':'text/plain'}}))).status,415)});
test('oversized body denied',async()=>{assert.equal((await handle(request('/v1/profile',{method:'POST',body:' '.repeat(9000)}))).status,413)});
test('malformed JSON denied',async()=>{assert.equal((await handle(request('/v1/profile',{method:'POST',body:'{'}))).status,400)});
test('bounded cursor pagination',async()=>{const r=await handle(request('/v1/profile/history?before=4&limit=2'));assert.equal(r.status,200);assert.deepEqual(calls.at(-1)[1],{before:4,limit:2});assert.equal((await handle(request('/v1/profile/history?limit=999'))).status,400);assert.equal((await handle(request('/v1/profile/history?limit=1&limit=2'))).status,400)});
test('unknown or brokerage path cannot execute',async()=>{assert.equal((await handle(request('/v1/trade',{method:'POST',body:payload}))).status,404)});
test('dependency failures sanitized',async()=>{const f=createHandler({authorize,store:{getProfile:async()=>{throw Error('private SQL connection string')}}});const r=await f(request('/v1/profile'));assert.equal(r.status,503);assert.equal((await r.json()).code,'SERVICE_UNAVAILABLE')});
test('separate pools required',()=>{const pool={};assert.throws(()=>createPostgresStore({authPool:pool,apiPool:pool}))});
function dbFixture(failure=false){
 const trace=[];const authPool={query:async(sql,params)=>{trace.push([sql,params]);return {rows:[{principal_id:p}]}}};
 const client={async query(sql,params){trace.push([sql,params]);if(sql.includes('append_profile')&&failure){const e=Error('duplicate');e.code=typeof failure==='string'?failure:'40001';throw e}if(sql.includes('append_profile'))return {rows:[{version:'1',schema_version:1,payload:DEFAULT_PROFILE,created_at:'2026-12-29T00:00:00Z'}]};if(sql.includes('request_context'))return {rows:[{tenant_id:a,principal_id:p,membership_role:'member'}]};return {rows:[]}},release(destroy){trace.push(['release',destroy])}};
 return {trace,store:createPostgresStore({authPool,apiPool:{connect:async()=>client}})};
}
test('adapter uses parameterized identity lookup, transaction-local context, commit and release (mock driver)',async()=>{let {store,trace}=dbFixture();await store.resolveIdentity({issuer:'https://issuer.test',subject:'u',tenantId:a,sessionId:'s',issuedAt:123});assert.deepEqual(trace[0][1],['https://issuer.test','u',a,'s',123]);await store.appendProfile(ctx,payload,req);assert.ok(trace.some(([q,v])=>q.includes('set_config')&&v[0]===a&&v[1]===p));assert.ok(trace.some(([q])=>q==='COMMIT'));assert.equal(trace.at(-1)[0],'release')});
test('adapter rolls back conflict, never commits (mock driver)',async()=>{let {store,trace}=dbFixture(true);await assert.rejects(store.appendProfile(ctx,payload,req),{status:409});assert.ok(trace.some(([q])=>q==='ROLLBACK'));assert.ok(!trace.some(([q])=>q==='COMMIT'));assert.equal(trace.at(-1)[0],'release')});

test('changed idempotent replay maps SQLSTATE 22023 to conflict, not a transient service error',async()=>{let {store,trace}=dbFixture('22023');await assert.rejects(store.appendProfile(ctx,payload,req),{status:409});assert.ok(trace.some(([q])=>q==='ROLLBACK'))});
