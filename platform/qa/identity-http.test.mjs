// Independent identity-to-HTTP contract integration. All auth/data adapters are synthetic fixtures.
// No actual PostgreSQL, IdP network, traffic or production security claim.
import test from 'node:test';
import assert from 'node:assert/strict';
import {generateKeyPairSync,sign,randomUUID} from 'node:crypto';
import {createVerifier,authenticate,authorize,IdentityError} from '../identity/identity.mjs';
import {createHandler} from '../app/handler.mjs';
import {DEFAULT_PROFILE} from '../app/profile.mjs';

const tenantA='10000000-0000-4000-8000-000000000001';
const tenantOrg='10000000-0000-4000-8000-000000000002';
const principalA='20000000-0000-4000-8000-000000000001';
const principalB='20000000-0000-4000-8000-000000000002';
const issuer='https://issuer.example.invalid', audience='investment-api';
const now=1700000000;
const {publicKey, privateKey}=generateKeyPairSync('rsa',{modulusLength:2048});
const publicJwk={...publicKey.export({format:'jwk'}),kid:'qa-one',alg:'RS256',use:'sig'};
const verifyAccessToken=createVerifier({issuer,audience,clientIds:['qa-client'],jwks:{keys:[publicJwk]},clock:()=>now,stepUpAcrValues:['qa-mfa']});
const b64=x=>Buffer.from(JSON.stringify(x)).toString('base64url');
function token(subject, overrides={}) {
 const header=b64({alg:'RS256',typ:'at+jwt',kid:'qa-one'});
 const claims=b64({iss:issuer,aud:audience,client_id:'qa-client',sub:subject,sid:'session-'+subject,jti:randomUUID(),iat:now-5,exp:now+60,...overrides});
 return header+'.'+claims+'.'+sign('RSA-SHA256',Buffer.from(header+'.'+claims),privateKey).toString('base64url');
}
function fixture() {
 const members=new Map([
  [tenantA+':alice',[principalA,'owner']],
  [tenantOrg+':alice',[principalA,'owner']],
  [tenantOrg+':bob',[principalB,'member']],
 ]);
 const history=new Map(), revoked=new Set();let dataCalls=0, lookups=0, down=false;
 const lookupContext=async ({issuer:iss,subject,tenantId,sessionId})=>{
  lookups++;if(down)throw Error('private database connection detail');
  const m=members.get(tenantId+':'+subject);
  if(!m||iss!==issuer||sessionId!=='session-'+subject||revoked.has(subject))return null;
  return {principal_id:m[0],tenant_id:tenantId,membership_role:m[1],principal_status:'active',membership_status:'active',session_status:'active',revoked_before:'0'};
 };
 const scoped=ctx=>ctx.tenantId+':'+ctx.principalId;
 const store={
  async getProfile(ctx){dataCalls++;return history.get(scoped(ctx))?.at(-1)??{version:0,values:DEFAULT_PROFILE}},
  async listProfiles(ctx){dataCalls++;return {items:(history.get(scoped(ctx))??[]).slice().reverse(),nextBefore:null}},
  async appendProfile(ctx,body){dataCalls++;const rows=history.get(scoped(ctx))??[];const rec={version:rows.length+1,values:body.values};rows.push(rec);history.set(scoped(ctx),rows);return rec},
 };
 const handle=createHandler({store,authorize:async(r,tenant,permission)=>{
   const actor=await authenticate({authorization:r.headers.get('authorization'),tenantId:tenant,verifyAccessToken,lookupContext});
   return authorize(actor,permission,{tenantId:tenant,principalId:actor.principalId},{clock:()=>now});
 }});
 const call=(path,{tenant=tenantOrg,bearer=token('alice'),body,headers={}}={})=>handle(new Request('https://api.example.invalid'+path,{method:body?'POST':'GET',headers:{Authorization:'Bearer '+bearer,'X-Tenant-Id':tenant,...(body?{'Content-Type':'application/json'}:{}),...headers},...(body?{body:JSON.stringify(body)}:{})}));
 return {call,revoked,lookups:()=>lookups,dataCalls:()=>dataCalls,down:()=>{down=true;},viewer:()=>members.set(tenantOrg+':bob',[principalB,'viewer'])};
}

test('actual signed token + handler: Alice cannot choose unaffiliated tenant',async()=>{
 const f=fixture();let r=await f.call('/v1/me',{tenant:tenantA,bearer:token('bob')});assert.equal(r.status,403);assert.equal(f.dataCalls(),0);assert.equal(f.lookups(),1);
});
test('actual signed tokens and same-org owner/member fixture have separate own histories',async()=>{
 const f=fixture();let a=await f.call('/v1/profile',{body:{requestId:randomUUID(),expectedVersion:0,values:{...DEFAULT_PROFILE,goal:'growth'}}});assert.equal(a.status,200);
 let b=await f.call('/v1/profile',{bearer:token('bob'),body:{requestId:randomUUID(),expectedVersion:0,values:{...DEFAULT_PROFILE,goal:'income'}}});assert.equal(b.status,200);
 a=await f.call('/v1/profile/history');b=await f.call('/v1/profile/history',{bearer:token('bob')});
 assert.equal((await a.json()).items[0].values.goal,'growth');assert.equal((await b.json()).items[0].values.goal,'income');
 const isolated=await f.call('/v1/profile',{tenant:tenantA});assert.equal((await isolated.json()).profile.version,0);
});
test('signed tenant/role claims and spoofed headers do not elevate a viewer',async()=>{
 const f=fixture();f.viewer();const bearer=token('bob',{role:'owner',tenant_id:tenantA,principal_id:principalA});
 const r=await f.call('/v1/profile',{bearer,headers:{'X-User-Id':principalA,'X-Role':'owner'},body:{requestId:randomUUID(),expectedVersion:0,values:DEFAULT_PROFILE}});
 assert.equal(r.status,403);assert.equal(f.dataCalls(),0);
 const m=await f.call('/v1/me',{bearer});assert.equal(m.status,200);assert.deepEqual(await m.json(),{ok:true,principalId:principalB,tenantId:tenantOrg,role:'viewer'});
});
test('revocation after first request denies next request before data use',async()=>{
 const f=fixture();const bearer=token('alice');assert.equal((await f.call('/v1/profile',{bearer})).status,200);f.revoked.add('alice');
 const r=await f.call('/v1/profile',{bearer});assert.equal(r.status,403);assert.equal(f.lookups(),2);assert.equal(f.dataCalls(),1);
});
test('lookup outage fails closed and never leaks infrastructure error',async()=>{
 const f=fixture();f.down();const r=await f.call('/v1/profile');assert.equal(r.status,503);assert.equal(f.dataCalls(),0);const body=await r.text();assert.ok(!body.includes('private database'));assert.ok(!body.includes('eyJ'));
});
test('wrong-audience authentic signature and tampered signature denied before lookup',async()=>{
 const f=fixture();assert.equal((await f.call('/v1/profile',{bearer:token('alice',{aud:'other-api'})})).status,401);
 const valid=token('alice'),parts=valid.split('.');parts[2]=(parts[2][0]==='A'?'B':'A')+parts[2].slice(1);
 assert.equal((await f.call('/v1/profile',{bearer:parts.join('.')})).status,401);assert.equal(f.lookups(),0);assert.equal(f.dataCalls(),0);
});
test('forged unbranded actor and cross-principal resource denied',async()=>{
 const f=fixture();assert.ok(f);
 assert.throws(()=>authorize({tenantId:tenantOrg,principalId:principalA,role:'owner'},'profile:read',{tenantId:tenantOrg,principalId:principalA}),e=>e instanceof IdentityError&&e.status===403);
 const actor=await authenticate({authorization:'Bearer '+token('alice'),tenantId:tenantOrg,verifyAccessToken,lookupContext:async()=>({principal_id:principalA,tenant_id:tenantOrg,membership_role:'owner',principal_status:'active',membership_status:'active',session_status:'active',revoked_before:0})});
 assert.throws(()=>authorize(actor,'profile:read',{tenantId:tenantOrg,principalId:principalB}),e=>e instanceof IdentityError&&e.status===403);
});
