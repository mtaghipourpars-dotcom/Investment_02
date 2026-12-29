import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtempSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {createDevIdentity,DEV_ISSUER,SESSION_COOKIE} from './dev-identity.mjs';
import {createLocalData} from '../data/local-data.mjs';

const origin='http://127.0.0.1:8787';
const status=n=>error=>error.status===n;
function setup(t,{load=false}={}){
 const dir=mkdtempSync(join(tmpdir(),'iv1-iam-'));
 let now=1800000000;
 const clock=()=>now;
 const data=createLocalData(join(dir,'identity.sqlite'),{clock});
 const identity=createDevIdentity({data,publicOrigin:origin,enableLoadFixtures:load,clock});
 t.after(async()=>{try{await identity.close();}finally{data.close();rmSync(dir,{recursive:true,force:true});}});
 const req=(path='/v1/me',{method='GET',headers={},body,sendOrigin=method==='POST'}={})=>
  new Request(origin+path,{method,headers:{...(sendOrigin?{Origin:origin}:{}),...(body===undefined?{}:{'Content-Type':'application/json'}),...headers},...(body===undefined?{}:{body:JSON.stringify(body)})});
 const login=async(fixtureId,headers)=>identity.login(req('/v1/session/login',{method:'POST',body:{fixtureId},headers}));
 const auth=(cookie,action='profile:read',extra={})=>identity.authenticateRequest(req('/v1/me',{headers:{cookie,...extra}}),{action});
 return {data,identity,req,login,auth,advance:seconds=>{now+=seconds;},clock};
}
function cookieOf(res){return res.headers.get('set-cookie')?.split(';')[0];}

test('loopback origin must be literal and exact',()=>{
 const data={provisionSession(){},resolveIdentity(){},revokeSession(){}};
 for(const publicOrigin of ['http://localhost:8787','http://0.0.0.0:8787','https://127.0.0.1:8787','http://127.0.0.1:8787/','http://127.0.0.1:8787/path','http://127.0.0.1:8787?x=1'])assert.throws(()=>createDevIdentity({data,publicOrigin}),TypeError);
});
test('synthetic identity login, random opaque host-only protected cookie and no JWT in response',async t=>{
 const f=setup(t),res=await f.login('alice');assert.equal(res.status,200);
 const sc=res.headers.get('set-cookie');
 assert.match(sc,new RegExp('^'+SESSION_COOKIE+'=[A-Za-z0-9_-]{43}; Path=/; HttpOnly; SameSite=Strict; Max-Age=1800$'));
 const body=await res.json();assert.equal(body.synthetic,true);assert.equal(body.fixtureId,'alice');
 assert.deepEqual(Object.keys(body).sort(),['expiresAt','fixtureId','ok','principalId','role','synthetic','tenantId']);
 const actor=await f.auth(cookieOf(res));assert.equal(actor.principalId,body.principalId);assert.equal(actor.tenantId,body.tenantId);
 assert.equal(actor.issuer,DEV_ISSUER);assert.equal(actor.stepUpAuthenticated,false);
});
test('no account supplied or arbitrary role/fixture impersonation',async t=>{
 const f=setup(t);
 assert.equal((await f.login('unknown')).status,400);
 assert.equal((await f.login('load-0000')).status,400);
 assert.equal((await f.identity.login(f.req('/v1/session/login',{method:'POST',body:{fixtureId:'alice',role:'owner'}}))).status,400);
});
test('1000 load fixture IDs opt-in only, range bounded, distinct tenant/subject',async t=>{
 const f=setup(t,{load:true}),first=await f.login('load-0000'),last=await f.login('load-0999');
 assert.equal(first.status,200);assert.equal(last.status,200);
 const a=await f.auth(cookieOf(first)),b=await f.auth(cookieOf(last));
 assert.notEqual(a.tenantId,b.tenantId);assert.notEqual(a.principalId,b.principalId);
 assert.equal((await f.login('load-1000')).status,400);
});
test('strict same-origin CSRF and host/alternate credential checks',async t=>{
 const f=setup(t),c=cookieOf(await f.login('alice'));
 for(const headers of [{Origin:'http://evil.example'},{Origin:'null'},{'sec-fetch-site':'same-site'},{Host:'attacker.example'},{Authorization:'Bearer forged'}]){
   assert.equal((await f.login('alice',headers)).status,403);
 }
 assert.equal((await f.identity.login(f.req('/v1/session/login',{method:'POST',body:{fixtureId:'alice'},sendOrigin:false}))).status,403);
 await assert.rejects(f.identity.authenticateRequest(f.req('/v1/profile',{method:'POST',headers:{cookie:c},body:{},sendOrigin:false}),{action:'profile:write'}),status(403));
 await assert.rejects(f.auth(c,'profile:read',{'x-tenant-id':'10000000-0000-4000-8000-000000000002'}),status(403));
 await assert.rejects(f.identity.authenticateRequest(new Request('http://127.0.0.1:9999/v1/me',{headers:{cookie:c}}),{action:'profile:read'}),status(403));
});
test('no or malformed opaque cookie, duplicate session cookie and fabricated cookie denied',async t=>{
 const f=setup(t);
 await assert.rejects(f.identity.authenticateRequest(f.req(),{action:'profile:read'}),status(401));
 for(const cookie of [SESSION_COOKIE+'=forged',SESSION_COOKIE+'='+'x'.repeat(43)]){
  await assert.rejects(f.auth(cookie),status(401));
 }
 const c=cookieOf(await f.login('alice'));
 await assert.rejects(f.auth(c+'; '+c),status(400));
});
test('org owner/member separate records and sensitive actions require real step-up',async t=>{
 const f=setup(t),a=await f.auth(cookieOf(await f.login('org-alice'))),b=await f.auth(cookieOf(await f.login('org-bob')));
 assert.equal(a.tenantId,b.tenantId);assert.notEqual(a.principalId,b.principalId);
 assert.equal(a.role,'owner');assert.equal(b.role,'member');
 const c=cookieOf(await f.login('alice'));
 await assert.rejects(f.auth(c,'account:export'),status(403));
});
test('refresh rotates cookie, does not extend absolute expiry, old handle invalid',async t=>{
 const f=setup(t),res=await f.login('alice'),old=cookieOf(res),original=await res.json();f.advance(130);
 const updated=await f.identity.refresh(f.req('/v1/session/refresh',{method:'POST',headers:{cookie:old}}));
 assert.equal(updated.status,200);const fresh=cookieOf(updated);
 assert.notEqual(old,fresh);assert.equal((await updated.json()).expiresAt,original.expiresAt);
 assert.match(updated.headers.get('set-cookie'),/Max-Age=1670$/);
 await assert.rejects(f.auth(old),status(401));
 const actor=await f.auth(fresh);assert.equal(actor.principalId,original.principalId);
 f.advance(1670);await assert.rejects(f.auth(fresh),status(401));
});
test('automatic server-side token renewal preserves fixture and absolute expiry',async t=>{
 const f=setup(t),res=await f.login('alice'),c=cookieOf(res),first=await f.auth(c);
 f.advance(121);const next=await f.auth(c);
 assert.equal(next.principalId,first.principalId);assert.equal(next.sessionId,first.sessionId);assert.ok(next.issuedAt>first.issuedAt);
 f.advance(1679);await assert.rejects(f.auth(c),status(401));
});
test('logout clears cookie, invalidates handle and revokes actual DB session',async t=>{
 const f=setup(t),c=cookieOf(await f.login('alice')),actor=await f.auth(c);
 const logout=await f.identity.logout(f.req('/v1/session/logout',{method:'POST',headers:{cookie:c}}));
 assert.equal(logout.status,200);assert.match(logout.headers.get('set-cookie'),/Max-Age=0$/);
 await assert.rejects(f.auth(c),status(401));
 assert.equal(f.data.resolveIdentity({issuer:actor.issuer,subject:actor.subject,tenantId:actor.tenantId,sessionId:actor.sessionId,issuedAt:actor.issuedAt}),null);
});
test('account switch invalidates old cookie and persistent session first',async t=>{
 const f=setup(t),old=cookieOf(await f.login('alice')),actor=await f.auth(old);
 const next=await f.login('bob',{cookie:old});assert.equal(next.status,200);
 await assert.rejects(f.auth(old),status(401));
 assert.equal(f.data.resolveIdentity({issuer:actor.issuer,subject:actor.subject,tenantId:actor.tenantId,sessionId:actor.sessionId,issuedAt:actor.issuedAt}),null);
 assert.notEqual((await f.auth(cookieOf(next))).principalId,actor.principalId);
});
test('DB revocation cannot be resurrected by token refresh, including after token expiry',async t=>{
 const f=setup(t),old=cookieOf(await f.login('alice')),actor=await f.auth(old);
 f.data.revokeSession({issuer:actor.issuer,subject:actor.subject,tenantId:actor.tenantId,sessionId:actor.sessionId,revokedAt:f.clock()});
 await assert.rejects(f.auth(old),status(403));
 f.advance(130);
 await assert.rejects(f.auth(old),status(403));
 assert.equal((await f.identity.refresh(f.req('/v1/session/refresh',{method:'POST',headers:{cookie:old}}))).status,403);
});
test('identity lookup outage fails closed and never leaks details',async t=>{
 const f=setup(t);let unavailable=false;
 const proxy={provisionSession:args=>f.data.provisionSession(args),revokeSession:args=>f.data.revokeSession(args),
  resolveIdentity:args=>{if(unavailable)throw Error('private data connection secret');return f.data.resolveIdentity(args)}};
 const identity=createDevIdentity({data:proxy,publicOrigin:origin,clock:f.clock});t.after(()=>identity.close().catch(()=>{}));
 const result=await identity.login(f.req('/v1/session/login',{method:'POST',body:{fixtureId:'alice'}}));
 assert.equal(result.status,200);const c=cookieOf(result);
 unavailable=true;
 await assert.rejects(identity.authenticateRequest(f.req('/v1/me',{headers:{cookie:c}}),{action:'profile:read'}),status(503));
 const refreshed=await identity.refresh(f.req('/v1/session/refresh',{method:'POST',headers:{cookie:c}}));
 assert.equal(refreshed.status,503);assert.doesNotMatch(await refreshed.text(),/private data connection secret/);
 unavailable=false;await identity.close();
});
