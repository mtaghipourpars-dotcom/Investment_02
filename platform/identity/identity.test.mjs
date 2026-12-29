import test from 'node:test';
import assert from 'node:assert/strict';
import {generateKeyPairSync,sign} from 'node:crypto';
import {createVerifier,authenticate,authorize,makeContextLookup,IdentityError} from './identity.mjs';

const NOW=1800000000;
const A='11111111-1111-4111-8111-111111111111';
const B='22222222-2222-4222-8222-222222222222';
const TA='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa';
const TB='bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb';
const SI='https://identity.example.invalid/realm/investment';
const AUD='investment-api';
const CLIENT='investment-web';
const ACR='urn:investment:test:webauthn';
const keys=generateKeyPairSync('rsa',{modulusLength:2048});
const attacker=generateKeyPairSync('rsa',{modulusLength:2048});
const publicJwk={...keys.publicKey.export({format:'jwk'}),kid:'k1',alg:'RS256',use:'sig',key_ops:['verify']};
const config={issuer:SI,audience:AUD,clientIds:[CLIENT],jwks:{keys:[publicJwk]},clock:()=>NOW,clockSkewSeconds:0,stepUpAcrValues:[ACR]};
const verifyAccessToken=createVerifier(config);
const baseHeader={alg:'RS256',typ:'at+jwt',kid:'k1'};
const baseClaims={iss:SI,aud:AUD,sub:'synthetic-user-a',sid:'synthetic-session-a',jti:'synthetic-token-a',client_id:CLIENT,iat:NOW-10,exp:NOW+60};
const b64=x=>Buffer.from(x).toString('base64url');
function signedRaw(headerText,claimsText,key=keys.privateKey) {
  const part=b64(headerText)+'.'+b64(claimsText);
  return part+'.'+sign('RSA-SHA256',Buffer.from(part),key).toString('base64url');
}
const jwt=(claims={},header={},key=keys.privateKey)=>signedRaw(JSON.stringify({...baseHeader,...header}),JSON.stringify({...baseClaims,...claims}),key);
const row=()=>({principal_id:A,tenant_id:TA,membership_role:'owner',principal_status:'active',membership_status:'active',session_status:'active',revoked_before:'0'});
const accept=async({token=jwt(),tenantId=TA,lookupContext=async()=>row()}={})=>authenticate({authorization:'Bearer '+token,tenantId,verifyAccessToken,lookupContext});
const status=n=>e=>e instanceof IdentityError && e.status===n;

test('valid JWT signature, pinned identity and normalized claims',()=>{
  const token=verifyAccessToken(jwt({role:'superadmin',tenant_id:TB,principal_id:B,aud:[AUD]}));
  assert.equal(token.subject,baseClaims.sub);
  assert.equal(token.sessionId,baseClaims.sid);
  assert.equal(token.issuer,SI);assert.equal(token.expiresAt,NOW+60);
  assert.equal(token.stepUpAuthenticated,false);
  assert.equal('role' in token,false); assert.equal('tenant_id' in token,false);
  assert.equal(Object.isFrozen(token),true);
});
test('alternate signature key cannot pass',()=>assert.throws(()=>verifyAccessToken(jwt({}, {}, attacker.privateKey)),status(401)));
test('signature tamper and malformed token reject',()=>{
  const p=jwt().split('.');p[1]=b64(JSON.stringify({...baseClaims,sub:'attacker'}));
  for (const token of [p.join('.'),'','','abc.def.ghi',jwt()+'.extra','A'.repeat(17000),jwt().replace(/\./,'.=')]) assert.throws(()=>verifyAccessToken(token),status(401));
});
test('algorithm, typ, key id, and header injection reject',()=>{
  for (const h of [{alg:'none'},{alg:'HS256'},{alg:'PS256'},{typ:'JWT'},{kid:'unknown'},{jku:'https://example.invalid'},{jwk:publicJwk},{crit:['x']},{x5u:'https://example.invalid'}]) {
    assert.throws(()=>verifyAccessToken(jwt({},h)),status(401));
  }
});
test('duplicate top-level JWT fields, including escaped keys, denied',()=>{
 const h='{"alg":"RS256","typ":"at+jwt","kid":"k1","alg":"RS256"}';
 const p=JSON.stringify(baseClaims);
 assert.throws(()=>verifyAccessToken(signedRaw(h,p)),status(401));
 assert.throws(()=>verifyAccessToken(signedRaw(JSON.stringify(baseHeader),p.slice(0,-1)+',"su\\u0062":"duplicate"}')),status(401));
});
test('wrong issuer/audience/client/missing identity denied',()=>{
 for (const c of [{iss:'https://bad.example.invalid'},{aud:'another-api'},{aud:[AUD,'extra']},{client_id:'bad'},{sub:''},{sid:null},{jti:null},{sub:'white space'},{sub:9},{sid:'x'.repeat(256)}]) assert.throws(()=>verifyAccessToken(jwt(c)),status(401));
});
test('invalid temporal claims, expiry and future tokens denied',()=>{
 for (const c of [{exp:NOW},{exp:NOW-1},{exp:NOW+901},{exp:NOW+60.5},{iat:NOW+1},{iat:NOW-1000},{iat:null},{nbf:NOW+1},{nbf:NOW+60},{nbf:'1800000000'},{auth_time:NOW},{auth_time:null},{acr:42}]) assert.throws(()=>verifyAccessToken(jwt(c)),status(401));
});
test('mfa evidence derives only from configured signed ACR and auth_time',()=>{
 assert.equal(verifyAccessToken(jwt({acr:ACR,auth_time:NOW-60})).stepUpAuthenticated,true);
 assert.equal(verifyAccessToken(jwt({acr:ACR})).stepUpAuthenticated,false);
 assert.equal(verifyAccessToken(jwt({acr:'untrusted',auth_time:NOW-60,amr:['mfa']})).stepUpAuthenticated,false);
});
test('crypto config pins HTTPS issuer and RSA public keys',()=>{
 for (const c of [{issuer:'http://example.invalid'},{issuer:'https://user:pass@example.invalid'},{clientIds:[]},{maxTokenAgeSeconds:3600},{clockSkewSeconds:90},{jwks:{keys:[publicJwk,publicJwk]}},{jwks:{keys:[{...publicJwk,alg:'HS256'}]}},{jwks:{keys:[{...publicJwk,d:'forbidden'}]}},{jwks:{keys:[{...publicJwk,key_ops:['sign']}]}},{jwks:{keys:[{...publicJwk,kty:'oct'}]}}]) assert.throws(()=>createVerifier({...config,...c}),TypeError);
});
test('token claims ignored for tenant and role, DB-owned result used',async()=>{
 const expected={issuer:SI,subject:baseClaims.sub,tenantId:TA,sessionId:baseClaims.sid,issuedAt:baseClaims.iat};
 const actor=await accept({token:jwt({role:'admin',tenant_id:TB}),lookupContext:async request=>{assert.deepEqual(request,expected);return {...row(),membership_role:'viewer'};}});
 assert.equal(actor.role,'viewer'); assert.equal(actor.principalId,A);assert.equal(actor.tenantId,TA);
});
test('malformed authorization rejected before lookup',async()=>{
 let called=0;
 for (const authorization of [undefined,'',jwt(),'Bearer  '+jwt(),'Basic abc','Bearer '+jwt()+' extra',jwt()+', Bearer abc']) {
   await assert.rejects(authenticate({authorization,tenantId:TA,verifyAccessToken,lookupContext:async()=>{called++;return row();}}),status(401));
 }
 assert.equal(called,0);
});
test('forged verifier claims cannot be used',async()=>{
 await assert.rejects(authenticate({authorization:'Bearer forged',tenantId:TA,verifyAccessToken:()=>({...baseClaims}),lookupContext:async()=>row()}),status(401));
});
test('unknown/inactive principal and membership, wrong tenant, unrecognized role deny',async()=>{
 for (const result of [null,{...row(),principal_status:'suspended'},{...row(),membership_status:'revoked'},{...row(),session_status:'revoked'},{...row(),tenant_id:TB},{...row(),principal_id:'not-uuid'},{...row(),membership_role:'admin'},{...row(),revoked_before:NOW-10}]) {
   await assert.rejects(accept({lookupContext:async()=>result}),status(403));
 }
 await assert.rejects(accept({tenantId:'not-a-uuid'}),status(403));
});
test('revocation store failure is fail-closed (no positive cache)',async()=>{
 let valid=true;
 const lookup=async()=>valid?row():null;
 assert.ok(await accept({lookupContext:lookup}));
 valid=false;
 await assert.rejects(accept({lookupContext:lookup}),status(403));
 await assert.rejects(accept({lookupContext:async()=>{throw Error('db down');}}),status(503));
 await assert.rejects(accept({lookupContext:async()=>({...row(),revoked_before:'now'})}),status(503));
 const incomplete=row();delete incomplete.revoked_before;
 await assert.rejects(accept({lookupContext:async()=>incomplete}),status(503));
});
test('context query uses bound SQL arguments and guards malformed repository responses',async()=>{
 let calls=0;
 const lookupContext=makeContextLookup(async (sql,args)=>{
   calls++;assert.match(sql,/resolve_identity\(\$1,\$2,\$3::uuid,\$4,\$5::bigint\)/);
   assert.deepEqual(args,[SI,baseClaims.sub,TA,baseClaims.sid,baseClaims.iat]);
   return {rows:[row()]};
 });
 await accept({lookupContext});assert.equal(calls,1);
 await assert.rejects(accept({lookupContext:makeContextLookup(async()=>({rows:[row(),row()]}))}),status(503));
 await assert.rejects(accept({lookupContext:makeContextLookup(async()=>({rows:[]}))}),status(403));
});
test('RBAC: owner/member own writes; viewer read only; unknown actions deny',async()=>{
 const resource={tenantId:TA,principalId:A};
 for (const role of ['owner','member','viewer']) {
   const actor=await accept({lookupContext:async()=>({...row(),membership_role:role})});
   assert.equal(authorize(actor,'profile:read',resource),actor);
   if(role==='viewer') assert.throws(()=>authorize(actor,'profile:write',resource),status(403));
   else assert.equal(authorize(actor,'profile:write',resource),actor);
   assert.throws(()=>authorize(actor,'membership:promote',resource),status(403));
 }
});
test('ABAC: deny cross-tenant, cross-person in same organization, missing or forged actor',async()=>{
 const actor=await accept();
 for (const resource of [{tenantId:TB,principalId:A},{tenantId:TA,principalId:B},null,{}, {tenantId:TA,principalId:'bad'}]) assert.throws(()=>authorize(actor,'profile:read',resource),status(403));
 assert.throws(()=>authorize({...actor},'profile:read',{tenantId:TA,principalId:A}),status(403));
});
test('sensitive actions require configured fresh step-up, including owner',async()=>{
 const resource={tenantId:TA,principalId:A}, clock=()=>NOW;
 const plain=await accept(), fresh=await accept({token:jwt({acr:ACR,auth_time:NOW-30})}),
       stale=await accept({token:jwt({acr:ACR,auth_time:NOW-301})});
 for (const action of ['account:export','session:revoke']) {
   assert.throws(()=>authorize(plain,action,resource,{clock}),status(403));
   assert.throws(()=>authorize(stale,action,resource,{clock}),status(403));
   assert.equal(authorize(fresh,action,resource,{clock}),fresh);
 }
});
