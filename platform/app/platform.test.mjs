// End-to-end HANDLER composition with real RSA JWT validation and simulated PostgreSQL driver.
// This is not a PostgreSQL or live OIDC integration test.
import {generateKeyPairSync,sign} from 'node:crypto';
import test from 'node:test';
import assert from 'node:assert/strict';
import {createPlatform} from './index.mjs';
import {DEFAULT_PROFILE} from './profile.mjs';
const a='11111111-1111-4111-8111-111111111111',b='22222222-2222-4222-8222-222222222222',p='33333333-3333-4333-8333-333333333333',req='44444444-4444-4444-8444-444444444444';
const now=1700000000;
const {privateKey,publicKey}=generateKeyPairSync('rsa',{modulusLength:2048});
const issuer='https://id.example.test',audience='investment02-api';
const config={issuer,audience,clientIds:['web'],jwks:{keys:[{...publicKey.export({format:'jwk'}),kid:'k1',alg:'RS256',use:'sig'}]},clock:()=>now};
const b64=x=>Buffer.from(JSON.stringify(x)).toString('base64url');
function jwt(change={}){const data=b64({alg:'RS256',typ:'at+jwt',kid:'k1'})+'.'+b64({iss:issuer,aud:audience,client_id:'web',sub:'synthetic-subject',sid:'synthetic-session',jti:'j1',iat:now-10,exp:now+120,...change});return data+'.'+sign('RSA-SHA256',Buffer.from(data),privateKey).toString('base64url')}
function fixture({role='member',revoked=false,stale=false}={}){
 const trace=[];const authPool={async query(sql,v){trace.push('identity');if(v[2]!==a||v[1]!=='synthetic-subject'||revoked)return {rows:[]};return {rows:[{principal_id:p,tenant_id:a,membership_role:role,principal_status:'active',membership_status:'active',session_status:'active',revoked_before:'0'}]}}};
 const apiPool={async connect(){trace.push('connect');return {async query(sql,v){trace.push(sql);if(sql.includes('request_context'))return {rows:stale?[]:[{tenant_id:a,principal_id:p,membership_role:role}]};if(sql.includes('append_profile'))return {rows:[{version:'1',schema_version:1,payload:JSON.parse(v[3]),created_at:'2026-12-29T00:00:00Z'}]};return {rows:[]}},release(){trace.push('release')}}}};
 return {trace,handle:createPlatform({identityConfig:config,authPool,apiPool})};
}
function request(path,token=jwt(),tenant=a,body){return new Request('https://api.example.test'+path,{method:body?'POST':'GET',headers:{Authorization:'Bearer '+token,'X-Tenant-Id':tenant,...(body?{'Content-Type':'application/json'}:{})},...(body?{body:JSON.stringify(body)}:{})})}
const payload={requestId:req,expectedVersion:0,values:{...DEFAULT_PROFILE}};
test('signed bearer passes identity, membership and transaction-scoped profile read',async()=>{const {handle,trace}=fixture();const r=await handle(request('/v1/profile'));assert.equal(r.status,200);assert.equal((await r.json()).profile.version,0);assert.ok(trace.includes('COMMIT'));assert.equal(trace.at(-1),'release')});
test('signed writer passes strict schema and scoped DB function',async()=>{const {handle,trace}=fixture();const r=await handle(request('/v1/profile',jwt(),a,payload));assert.equal(r.status,200);assert.equal((await r.json()).profile.version,1);assert.ok(trace.some(x=>x.includes('append_profile')))});
test('incorrect audience cannot reach identity DB',async()=>{const {handle,trace}=fixture();assert.equal((await handle(request('/v1/profile',jwt({aud:'wrong'})))).status,401);assert.equal(trace.length,0)});
test('correct signature but wrong tenant cannot reach API pool',async()=>{const {handle,trace}=fixture();assert.equal((await handle(request('/v1/profile',jwt(),b))).status,403);assert.deepEqual(trace,['identity'])});
test('viewer cannot write even with signed token containing forged owner role',async()=>{const {handle,trace}=fixture({role:'viewer'});assert.equal((await handle(request('/v1/profile',jwt({role:'owner'}),a,payload))).status,403);assert.deepEqual(trace,['identity'])});
test('revoked session denied before application data',async()=>{const {handle,trace}=fixture({revoked:true});assert.equal((await handle(request('/v1/profile'))).status,403);assert.deepEqual(trace,['identity'])});
test('revocation between auth and transaction triggers rollback and no data read',async()=>{const {handle,trace}=fixture({stale:true});assert.equal((await handle(request('/v1/profile'))).status,403);assert.ok(trace.includes('ROLLBACK'));assert.ok(!trace.some(x=>x.includes('FROM investment.profile_version')))});
test('real loopback HTTP request exercises composed platform, synthetic DB and RSA token',async()=>{
 const {createHttpServer}=await import('./http.mjs');const {handle}=fixture();
 const server=createHttpServer({handle,publicOrigin:'http://127.0.0.1',maxInFlight:10});
 await new Promise((ok,fail)=>{server.once('error',fail);server.listen(0,'127.0.0.1',ok)});
 try{const address=server.address();const r=await fetch('http://127.0.0.1:'+address.port+'/v1/profile',{headers:{Authorization:'Bearer '+jwt(),'X-Tenant-Id':a}});assert.equal(r.status,200);assert.equal((await r.json()).profile.version,0)}
 finally{server.closeAllConnections();await new Promise(ok=>server.close(ok))}
});
