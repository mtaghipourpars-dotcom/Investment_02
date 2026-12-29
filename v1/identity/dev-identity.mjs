/**
 * V1 synthetic, loopback-only browser identity. Never import into production.
 * No external IdP, password, contact information or JWT in the browser.
 */
import {createHash,generateKeyPairSync,randomBytes,randomUUID,sign} from 'node:crypto';
import {createVerifier,authenticate,authorize,IdentityError} from '../../platform/identity/identity.mjs';

export const DEV_ISSUER='https://investment-v1-local.invalid';
export const DEV_AUDIENCE='investment-v1-local-api';
export const DEV_CLIENT='investment-v1-local-browser';
export const SESSION_COOKIE='investment_v1_dev_session';
const TENANT=(n)=>'10000000-0000-4000-8000-'+String(n).padStart(12,'0');
export const DEMO_FIXTURES=Object.freeze({
  alice:Object.freeze({subject:'alice',tenantId:TENANT(1),role:'owner',tenantKind:'individual'}),
  bob:Object.freeze({subject:'bob',tenantId:TENANT(2),role:'owner',tenantKind:'individual'}),
  'org-alice':Object.freeze({subject:'alice',tenantId:TENANT(3),role:'owner',tenantKind:'organization'}),
  'org-bob':Object.freeze({subject:'bob',tenantId:TENANT(3),role:'member',tenantKind:'organization'}),
});
const SESSION_SECONDS=1800;
const ACCESS_SECONDS=120;
const MAX_SESSIONS=2048;
const MAX_LOGINS_IN_FLIGHT=1024;
const COOKIE_PATTERN=/^[A-Za-z0-9_-]{43}$/;
const nowUTC=()=>Math.floor(Date.now()/1000);
const own=(o,k)=>Object.hasOwn(o,k);
const b64=obj=>Buffer.from(JSON.stringify(obj)).toString('base64url');
const digest=handle=>createHash('sha256').update(handle).digest('hex');
const newHandle=()=>randomBytes(32).toString('base64url');
const fail=(status,code)=>{throw new IdentityError(status,code);};
function requireLocalOrigin(origin) {
  let parsed;try{parsed=new URL(origin);}catch{}
  if(typeof origin!=='string'||parsed?.protocol!=='http:'||parsed.hostname!=='127.0.0.1'||!parsed.port||
     parsed.username||parsed.password||parsed.origin!==origin)throw TypeError('DEV_IDENTITY_REQUIRES_EXPLICIT_LOOPBACK_ORIGIN');
  return parsed.origin;
}
function readCookie(request) {
  const value=request.headers.get('cookie');
  if(value===null)return null;
  if(value.length>4096)fail(400,'INVALID_COOKIE');
  const matches=value.split(';').map(s=>s.trim()).filter(s=>s.startsWith(SESSION_COOKIE+'='));
  if(matches.length>1)fail(400,'INVALID_COOKIE');
  if(matches.length===0)return null;
  const handle=matches[0].slice(SESSION_COOKIE.length+1);
  if(!COOKIE_PATTERN.test(handle))fail(401,'AUTHENTICATION_REQUIRED');
  return digest(handle);
}
const cookie=(handle,age)=>SESSION_COOKIE+'='+handle+'; Path=/; HttpOnly; SameSite=Strict; Max-Age='+Math.max(0,age);
const clearedCookie=cookie('',0);
function json(status,body,setCookie=null) {
  const headers={'content-type':'application/json; charset=utf-8','cache-control':'private, no-store','x-content-type-options':'nosniff','referrer-policy':'no-referrer'};
  if(setCookie!==null)headers['set-cookie']=setCookie;
  return new Response(JSON.stringify(body),{status,headers});
}
function safeError(e,clear=false) {
  const code=e instanceof IdentityError?e.status:503;
  const statuses=[400,401,403,405,413,415,429,503];
  const status=statuses.includes(code)?code:503;
  const message={400:'INVALID_REQUEST',401:'AUTHENTICATION_REQUIRED',403:'ACCESS_DENIED',405:'METHOD_NOT_ALLOWED',
    413:'BODY_TOO_LARGE',415:'INVALID_CONTENT_TYPE',429:'LOCAL_CAPACITY_LIMIT',503:'IDENTITY_UNAVAILABLE'}[status];
  return json(status,{ok:false,code:message},clear?clearedCookie:null);
}
function makeFixture(id,enableLoadFixtures) {
  if(typeof id!=='string')return null;
  if(own(DEMO_FIXTURES,id))return DEMO_FIXTURES[id];
  if(enableLoadFixtures&&/^load-[0-9]{4}$/.test(id)){
    const index=Number(id.slice(5));
    if(index>=1000)return null;
    return Object.freeze({subject:id,tenantId:TENANT(10000+index),role:'owner',tenantKind:'individual'});
  }
  return null;
}
async function readLogin(request) {
  if(request.headers.get('content-type')?.split(';')[0].trim().toLowerCase()!=='application/json')fail(415,'INVALID_CONTENT_TYPE');
  const cap=256;
  if(Number(request.headers.get('content-length')||0)>cap)fail(413,'BODY_TOO_LARGE');
  const reader=request.body?.getReader();
  if(!reader)fail(400,'INVALID_REQUEST');
  let n=0,parts=[];
  try {
    for(;;){
      const {done,value}=await reader.read();if(done)break;
      n+=value.length;
      if(n>cap){await reader.cancel();fail(413,'BODY_TOO_LARGE');}
      parts.push(value);
    }
  } finally {reader.releaseLock();}
  let body;try{body=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(Buffer.concat(parts)));}catch{fail(400,'INVALID_REQUEST');}
  if(!body||typeof body!=='object'||Array.isArray(body)||Object.keys(body).length!==1||!own(body,'fixtureId')||typeof body.fixtureId!=='string')fail(400,'INVALID_REQUEST');
  return body.fixtureId;
}

/**
 * Synthetic browser sessions. data must be the local synthetic fixture DB adapter.
 * publicOrigin must be exact literal loopback origin with a port.
 * The HTTP listener MUST independently bind exclusively to 127.0.0.1.
 * Clock returns Unix seconds; fixture IDs (not principals) fixed by server.
 */
export function createDevIdentity({data,publicOrigin,enableLoadFixtures=false,clock=nowUTC}={}) {
  if(process.env.NODE_ENV==='production')throw TypeError('DEV_IDENTITY_DISABLED_IN_PRODUCTION');
  const origin=requireLocalOrigin(publicOrigin);
  if(!data||typeof data.provisionSession!=='function'||typeof data.resolveIdentity!=='function'||typeof data.revokeSession!=='function'||
      typeof enableLoadFixtures!=='boolean'||typeof clock!=='function')throw TypeError('DEV_IDENTITY_DEPENDENCIES_REQUIRED');
  const {publicKey,privateKey}=generateKeyPairSync('rsa',{modulusLength:2048});
  const kid=randomUUID();
  const verifyAccessToken=createVerifier({issuer:DEV_ISSUER,audience:DEV_AUDIENCE,clientIds:[DEV_CLIENT],
    jwks:{keys:[{...publicKey.export({format:'jwk'}),kid,alg:'RS256',use:'sig',key_ops:['verify']}]},
    clock,clockSkewSeconds:0,maxTokenAgeSeconds:ACCESS_SECONDS});
  const sessions=new Map();
  let loginsInFlight=0;
  let closed=false;
  const timestamp=()=>{
    const t=Math.floor(clock());
    if(!Number.isSafeInteger(t)||t<1||t>253402299000)fail(503,'IDENTITY_UNAVAILABLE');
    return t;
  };
  const current=()=>{if(closed)fail(503,'IDENTITY_UNAVAILABLE');return timestamp();};
  function assertOrigin(request,{post=false}={}) {
    if(new URL(request.url).origin!==origin)fail(403,'ACCESS_DENIED');
    // Host checking also needs to occur in the actual loopback listener.
    const host=request.headers.get('host');
    if(host!==null&&host!==new URL(origin).host)fail(403,'ACCESS_DENIED');
    const method=request.method.toUpperCase();
    if(post&&method!=='POST')fail(405,'METHOD_NOT_ALLOWED');
    const originHeader=request.headers.get('origin');
    if((post||!['GET','HEAD'].includes(method))?originHeader!==origin:originHeader!==null&&originHeader!==origin)fail(403,'ACCESS_DENIED');
    const fetchSite=request.headers.get('sec-fetch-site');
    if(fetchSite!==null&&fetchSite!=='same-origin'&&!(fetchSite==='none'&&method==='GET'&&!post))fail(403,'ACCESS_DENIED');
    if(request.headers.has('authorization'))fail(403,'ACCESS_DENIED'); // no alternate credentials
  }
  function ensureLive(key,rec) {
    if(!key||!rec||sessions.get(key)!==rec||rec.expiresAt<=current()){
      if(key&&rec&&sessions.get(key)===rec)sessions.delete(key);
      fail(401,'AUTHENTICATION_REQUIRED');
    }
    return rec;
  }
  function prune() {
    const t=current();
    for(const [key,record] of sessions)if(record.expiresAt<=t)sessions.delete(key);
  }
  function issue(record,t) {
    const expiresAt=Math.min(t+ACCESS_SECONDS,record.expiresAt);
    if(expiresAt<=t)fail(401,'AUTHENTICATION_REQUIRED');
    const part=b64({alg:'RS256',typ:'at+jwt',kid})+'.'+b64({
      iss:DEV_ISSUER,aud:DEV_AUDIENCE,sub:record.fixture.subject,sid:record.sessionId,jti:randomUUID(),
      client_id:DEV_CLIENT,iat:t,exp:expiresAt,nbf:t,
    });
    record.token=part+'.'+sign('RSA-SHA256',Buffer.from(part,'ascii'),privateKey).toString('base64url');
    record.issuedAt=t;
    record.tokenExpiresAt=expiresAt;
  }
  async function revokeRecord(rec) {
    try {const result=await data.revokeSession({issuer:DEV_ISSUER,subject:rec.fixture.subject,
      tenantId:rec.fixture.tenantId,sessionId:rec.sessionId,revokedAt:timestamp()});
      if(result!==true)fail(503,'IDENTITY_UNAVAILABLE');
      return result;
    } catch {fail(503,'IDENTITY_UNAVAILABLE');}
  }
  async function verifyRecord(rec) {
    return authenticate({authorization:'Bearer '+rec.token,tenantId:rec.fixture.tenantId,verifyAccessToken,
      lookupContext:params=>data.resolveIdentity(params)});
  }
  async function refreshRecord(key,rec) {
    ensureLive(key,rec);
    // Check previous issue time against revocation boundary before creating a fresh signed JWT.
    // Prevent new issue time from resurrecting an administratively revoked token/session.
    let row;
    try{row=await data.resolveIdentity({issuer:DEV_ISSUER,subject:rec.fixture.subject,
        tenantId:rec.fixture.tenantId,sessionId:rec.sessionId,issuedAt:rec.issuedAt});}
    catch{fail(503,'IDENTITY_UNAVAILABLE');}
    ensureLive(key,rec);
    if(!row||row.principal_status!=='active'||row.membership_status!=='active'||row.session_status!=='active'||
       row.tenant_id!==rec.fixture.tenantId||row.principal_id!==rec.principalId||
       row.revoked_before===undefined||row.revoked_before!==null&&(!Number.isSafeInteger(Number(row.revoked_before))||rec.issuedAt<=Number(row.revoked_before)))fail(403,'ACCESS_DENIED');
    issue(rec,current());
    const actor=await verifyRecord(rec);
    ensureLive(key,rec);
    return actor;
  }
  function publicState(actor,rec) {
    return {ok:true,principalId:actor.principalId,tenantId:actor.tenantId,role:actor.role,fixtureId:rec.fixtureId,
      expiresAt:rec.expiresAt,synthetic:true};
  }
  async function login(request) {
    let reserved=false,staged=null,stageRevoked=false,shouldClear=false;
    try {
      assertOrigin(request,{post:true});
      const fixtureId=await readLogin(request);
      const fixture=makeFixture(fixtureId,enableLoadFixtures);
      if(!fixture)fail(400,'INVALID_REQUEST');
      const oldKey=readCookie(request),old=oldKey?sessions.get(oldKey):null;
      if(old){sessions.delete(oldKey);shouldClear=true;await revokeRecord(old);}
      prune();
      if(sessions.size+loginsInFlight>=MAX_SESSIONS||loginsInFlight>=MAX_LOGINS_IN_FLIGHT)fail(429,'LOCAL_CAPACITY_LIMIT');
      loginsInFlight++;reserved=true;
      const t=current(),sessionId=randomUUID();
      staged={fixture,fixtureId,sessionId,expiresAt:t+SESSION_SECONDS};
      let provisioned;
      try{provisioned=await data.provisionSession({issuer:DEV_ISSUER,...fixture,sessionId,issuedAt:t,expiresAt:staged.expiresAt});}
      catch{fail(503,'IDENTITY_UNAVAILABLE');}
      current(); // close() may have happened during provisioning
      if(!provisioned||provisioned.tenantId!==fixture.tenantId||provisioned.role!==fixture.role||
         typeof provisioned.principalId!=='string'||provisioned.sessionId!==sessionId)fail(503,'IDENTITY_UNAVAILABLE');
      staged.principalId=provisioned.principalId;
      issue(staged,t);
      const actor=await verifyRecord(staged);
      current();
      if(actor.principalId!==staged.principalId||actor.role!==fixture.role)fail(403,'ACCESS_DENIED');
      const handle=newHandle();
      sessions.set(digest(handle),staged);
      const res=json(200,publicState(actor,staged),cookie(handle,staged.expiresAt-current()));
      staged=null;
      return res;
    }catch(e){
      // Best-effort revoke DB session if provision succeeded before subsequent validation failed.
      if(staged){try{await revokeRecord(staged);stageRevoked=true;}catch{}}
      if(staged&&!stageRevoked)return safeError(new IdentityError(503,'IDENTITY_UNAVAILABLE'),shouldClear);
      return safeError(e,shouldClear);
    }finally{if(reserved)loginsInFlight--;}
  }
  async function authenticateRequest(request,{action}={}) {
    assertOrigin(request);
    const key=readCookie(request),rec=ensureLive(key,key?sessions.get(key):null);
    if(request.headers.has('x-tenant-id')&&request.headers.get('x-tenant-id')!==rec.fixture.tenantId)fail(403,'ACCESS_DENIED');
    // Short internal access token can renew without returning it to the browser or extending session.
    const actor=rec.tokenExpiresAt<=current()?await refreshRecord(key,rec):await verifyRecord(rec);
    ensureLive(key,rec);
    if(actor.principalId!==rec.principalId)fail(403,'ACCESS_DENIED');
    return authorize(actor,action,{tenantId:actor.tenantId,principalId:actor.principalId},{clock});
  }
  async function refresh(request) {
    try {
      assertOrigin(request,{post:true});
      const key=readCookie(request),rec=ensureLive(key,key?sessions.get(key):null);
      const actor=await refreshRecord(key,rec);
      ensureLive(key,rec);
      const handle=newHandle();
      sessions.delete(key);
      sessions.set(digest(handle),rec);
      return json(200,publicState(actor,rec),cookie(handle,rec.expiresAt-current()));
    } catch(e){return safeError(e);}
  }
  async function logout(request) {
    let invalidated=false;
    try {
      assertOrigin(request,{post:true});
      const key=readCookie(request),record=key?sessions.get(key):null;
      if(record){sessions.delete(key);invalidated=true;await revokeRecord(record);}
      return json(200,{ok:true,synthetic:true},clearedCookie);
    }catch(e){return safeError(e,invalidated);}
  }
  async function close() {
    if(closed)return;
    const records=[...sessions.values()];sessions.clear();
    // Mark closed after capturing the clock value, prevent new sessions during shutdown.
    const revokedAt=current();closed=true;
    const results=await Promise.allSettled(records.map(rec=>data.revokeSession({issuer:DEV_ISSUER,subject:rec.fixture.subject,
      tenantId:rec.fixture.tenantId,sessionId:rec.sessionId,revokedAt})));
    if(results.some(result=>result.status==='rejected'||result.value!==true))fail(503,'IDENTITY_UNAVAILABLE');
  }
  return Object.freeze({login,logout,refresh,authenticateRequest,close});
}
