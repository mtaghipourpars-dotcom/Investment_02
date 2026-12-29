/**
 * Identity boundary for Investment_02. Candidate executable reference, not a live OIDC provider.
 * Supports one explicit JWT access-token profile. Provider configuration is out-of-band and trusted.
 * Never consume token-controlled key URLs, roles, membership or tenant claims.
 */
import { createPublicKey, verify as verifySignature } from 'node:crypto';

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const B64URL = /^[A-Za-z0-9_-]+$/;
const MAX_TOKEN = 16_384;
const supportedRoles = new Set(['owner', 'member', 'viewer']);
const actors = new WeakSet();
const claimed = new WeakSet();
const decoder = new TextDecoder('utf-8', { fatal: true });
const earliest = 1;
const latest = 253402300799;
const validTime = n => Number.isSafeInteger(n) && n >= earliest && n <= latest;
const validAtom = (s,max=255) => typeof s === 'string' && s.length > 0 && s.length <= max && !/[\x00-\x20\x7f]/.test(s);
const own = (o,k) => Object.hasOwn(o,k);
const plain = x => x !== null && typeof x === 'object' && !Array.isArray(x) && Object.getPrototypeOf(x) === Object.prototype;
const defaultClock = () => Math.floor(Date.now()/1000);
const validUuid = s => typeof s === 'string' && UUID.test(s);
const normalizedUuid = s => s.toLowerCase();
export class IdentityError extends Error {
  constructor(status, code) {
    super(code); this.name = 'IdentityError'; this.status = status; this.code = code;
  }
}
function reject(code = 'INVALID_TOKEN') { throw new IdentityError(401, code); }
function deny(code = 'ACCESS_DENIED') { throw new IdentityError(403, code); }
function unavailable() { throw new IdentityError(503, 'IDENTITY_UNAVAILABLE'); }
function requireConfig(condition, key) { if (!condition) throw new TypeError('Invalid identity configuration: ' + key); }
function timeFrom(clock) { const result = Math.floor(clock()); if (!validTime(result)) unavailable(); return result; }
function parseBase64(part) {
  if (!B64URL.test(part)) reject();
  const bytes = Buffer.from(part, 'base64url');
  if (bytes.length === 0 || bytes.toString('base64url') !== part) reject();
  return bytes;
}
// JSON.parse alone silently accepts duplicate object member names. Reject duplicated top-level
// fields used for cryptographic and authorization decisions, including escaped duplicate names.
function parseObject(part) {
  let json, object;
  try { json = decoder.decode(parseBase64(part)); object = JSON.parse(json); }
  catch { reject(); }
  if (!plain(object)) reject();
  let depth = 0;
  let keys = new Set();
  for (let i=0; i<json.length; i++) {
    const ch = json[i];
    if (ch === '{' || ch === '[') depth++;
    else if (ch === '}' || ch === ']') depth--;
    else if (ch === '"') {
      const start=i;
      for (++i;i<json.length;i++) {
        if (json[i] === '\\') { i++; continue; }
        if (json[i] === '"') break;
      }
      if (depth !== 1) continue;
      let j=i+1;
      while (/\s/.test(json[j] ?? '') && j<json.length) j++;
      if (json[j] === ':') {
        const name = JSON.parse(json.slice(start,i+1));
        if (keys.has(name)) reject();
        keys.add(name);
      }
    }
  }
  return object;
}
function buildKeys(jwks) {
  requireConfig(plain(jwks) && Array.isArray(jwks.keys) && jwks.keys.length > 0 && jwks.keys.length <= 32, 'jwks');
  const keys = new Map();
  for (const jwk of jwks.keys) {
    requireConfig(plain(jwk) && validAtom(jwk.kid,128) && !keys.has(jwk.kid), 'jwks.kid');
    requireConfig(jwk.kty === 'RSA' && jwk.alg === 'RS256' && validAtom(jwk.n,2048) && validAtom(jwk.e,16), 'jwks.alg/key');
    requireConfig(!['d','p','q','dp','dq','qi','oth','k','jku','x5u'].some(k=>own(jwk,k)), 'jwks.publicComponentsOnly');
    requireConfig(jwk.use === undefined || jwk.use === 'sig', 'jwks.use');
    requireConfig(jwk.key_ops === undefined || (Array.isArray(jwk.key_ops) && jwk.key_ops.length===1 && jwk.key_ops[0]==='verify'), 'jwks.key_ops');
    let key;
    try { key = createPublicKey({key: {kty:'RSA',n:jwk.n,e:jwk.e},format:'jwk'}); }
    catch { throw new TypeError('Invalid identity configuration: jwks.publicKey'); }
    requireConfig(key.asymmetricKeyType==='rsa' && key.asymmetricKeyDetails.modulusLength>=2048 && key.asymmetricKeyDetails.modulusLength<=4096, 'jwks.modulusLength');
    keys.set(jwk.kid,key);
  }
  return keys;
}
function exactAudience(aud, expected) {
  return typeof aud==='string' ? aud===expected : Array.isArray(aud) && aud.length===1 && aud[0]===expected;
}

/** Config clock uses UTC Unix seconds. JWKS snapshot provided through a trusted channel, not JWT headers. */
export function createVerifier({
  issuer, audience, clientIds, jwks, clock = defaultClock,
  clockSkewSeconds = 5, maxTokenAgeSeconds = 600, stepUpAcrValues = []
}={}) {
  let issuerURL;
  try {issuerURL = new URL(issuer);} catch {}
  requireConfig(typeof issuer==='string' && issuerURL?.protocol==='https:' && !issuerURL.username && !issuerURL.password && !issuerURL.search && !issuerURL.hash, 'issuer HTTPS URL');
  requireConfig(validAtom(audience), 'audience');
  requireConfig(Array.isArray(clientIds) && clientIds.length>0 && clientIds.length<=16 && clientIds.every(x=>validAtom(x)), 'clientIds');
  requireConfig(typeof clock==='function', 'clock');
  requireConfig(Number.isSafeInteger(clockSkewSeconds) && clockSkewSeconds>=0 && clockSkewSeconds<=60, 'clockSkewSeconds');
  requireConfig(Number.isSafeInteger(maxTokenAgeSeconds) && maxTokenAgeSeconds>=60 && maxTokenAgeSeconds<=900, 'maxTokenAgeSeconds');
  requireConfig(Array.isArray(stepUpAcrValues) && stepUpAcrValues.length<=16 && stepUpAcrValues.every(x=>validAtom(x)), 'stepUpAcrValues');
  const keyMap = buildKeys(jwks);
  const clients = new Set(clientIds), stepUp = new Set(stepUpAcrValues);
  return function verifyAccessToken(token) {
    if (typeof token!=='string' || token.length>MAX_TOKEN) reject();
    const parts = token.split('.');
    if (parts.length!==3) reject();
    const [head, body, signature] = parts;
    const h = parseObject(head);
    if (Object.keys(h).length!==3 || !own(h,'alg') || !own(h,'typ') || !own(h,'kid') ||
        h.alg!=='RS256' || !['at+jwt','application/at+jwt'].includes(h.typ) || !validAtom(h.kid,128)) reject();
    const key = keyMap.get(h.kid);
    if (!key) reject('UNRECOGNIZED_KEY');
    const sig = parseBase64(signature);
    let valid=false;
    try { valid=verifySignature('RSA-SHA256',Buffer.from(head+'.'+body,'ascii'),key,sig); } catch { reject(); }
    if (!valid) reject();
    const c = parseObject(body); // no claims trusted before signature
    const now = timeFrom(clock);
    if (c.iss!==issuer || !exactAudience(c.aud,audience) || !validAtom(c.sub) || !validAtom(c.sid) ||
        !validAtom(c.jti) || !clients.has(c.client_id)) reject();
    if (!validTime(c.iat) || !validTime(c.exp) || c.exp<=c.iat ||
        c.exp-c.iat>maxTokenAgeSeconds || c.iat>now+clockSkewSeconds ||
        c.iat<now-maxTokenAgeSeconds-clockSkewSeconds || c.exp<=now-clockSkewSeconds) reject('TOKEN_TIME_INVALID');
    if (own(c,'nbf') && (!validTime(c.nbf) || c.nbf>=c.exp || c.nbf>now+clockSkewSeconds)) reject('TOKEN_TIME_INVALID');
    if (own(c,'auth_time') && (!validTime(c.auth_time) || c.auth_time>c.iat || c.auth_time>now+clockSkewSeconds)) reject('TOKEN_TIME_INVALID');
    if (own(c,'acr') && !validAtom(c.acr)) reject();
    const result = Object.freeze({issuer, subject:c.sub, sessionId:c.sid, issuedAt:c.iat,
      expiresAt:c.exp, authTime:c.auth_time ?? null, acr:c.acr ?? null,
      stepUpAuthenticated:stepUp.has(c.acr)&&own(c,'auth_time')});
    claimed.add(result);
    return result;
  };
}

/** Trusted repository adapter. A zero-row or multiple-row result cannot authenticate a user. */
export function makeContextLookup(query) {
  if(typeof query!=='function') throw new TypeError('query is required');
  return async ({issuer,subject,tenantId,sessionId,issuedAt}) => {
    const result=await query(
      'SELECT principal_id, tenant_id, membership_role, principal_status, membership_status, session_status, revoked_before FROM investment.resolve_identity($1,$2,$3::uuid,$4,$5::bigint)',
      [issuer,subject,tenantId,sessionId,issuedAt]);
    if (!result || !Array.isArray(result.rows) || result.rows.length>1) unavailable();
    return result.rows[0]??null;
  };
}

/**
 * tenantId is a request selection, never an authorization claim. Verify independently with the DB.
 * lookupContext must be server-owned, not a browser-supplied result. Every request revalidates the
 * principal, membership and session; no cached positive authorization decision.
 */
export async function authenticate({authorization,tenantId,verifyAccessToken,lookupContext}={}) {
  if(typeof authorization!=='string'||authorization.length>MAX_TOKEN+7) reject('MISSING_OR_INVALID_AUTHORIZATION');
  const m=/^Bearer ([A-Za-z0-9_.-]+)$/i.exec(authorization);
  if(!m) reject('MISSING_OR_INVALID_AUTHORIZATION');
  if(typeof verifyAccessToken!=='function'||typeof lookupContext!=='function') unavailable();
  const token=verifyAccessToken(m[1]);
  if(!claimed.has(token)) reject();
  if(!validUuid(tenantId)) deny('ACCESS_DENIED');
  tenantId=normalizedUuid(tenantId);
  let row;
  try { row=await lookupContext({issuer:token.issuer,subject:token.subject,tenantId,sessionId:token.sessionId,issuedAt:token.issuedAt}); }
  catch {unavailable();}
  if(!row || !validUuid(row.principal_id) || !validUuid(row.tenant_id) ||
      normalizedUuid(row.tenant_id)!==tenantId || !supportedRoles.has(row.membership_role) ||
      row.principal_status!=='active' || row.membership_status!=='active' || row.session_status!=='active') deny();
  // DB returns epoch seconds as bigint (often a string via node-postgres). NULL represents no revocation.
  const raw=row.revoked_before;
  if(raw===undefined) unavailable();
  if(raw!==null) {
    if((typeof raw!=='number' && typeof raw!=='bigint' && !(typeof raw==='string' && /^\d+$/.test(raw))) ||
        !Number.isSafeInteger(Number(raw)) || Number(raw)<0) unavailable();
    if(token.issuedAt<=Number(raw)) deny('SESSION_REVOKED');
  }
  const actor=Object.freeze({...token, tenantId, principalId:normalizedUuid(row.principal_id), role:row.membership_role});
  actors.add(actor);
  return actor;
}

const reads=new Set(['profile:read','consent:read','decision:read','portfolio:read','billing:read','audit:read']);
const writes=new Set(['profile:write','consent:write','decision:write','portfolio:write','billing:write']);
const sensitive=new Set(['account:export','session:revoke']);
/**
 * Resource IDs must be loaded from a tenant-scoped DB record (or explicit actor-owned create/collection
 * route), not merely copied from untrusted input. Default deny unknown or absent actions/resources.
 * Org ownership never conveys access to another person's private data. Privileged staff are not in slice.
 */
export function authorize(actor, action, resource, { clock=defaultClock } = {}) {
  if(!actors.has(actor)) deny();
  if(!resource || !validUuid(resource.tenantId) || !validUuid(resource.principalId) ||
      normalizedUuid(resource.tenantId)!==actor.tenantId||normalizedUuid(resource.principalId)!==actor.principalId) deny();
  if(reads.has(action)) return actor;
  if(writes.has(action) && ['owner','member'].includes(actor.role)) return actor;
  if(sensitive.has(action) && actor.stepUpAuthenticated) {
    const now=timeFrom(clock);
    if(actor.authTime!==null && actor.authTime<=now && now-actor.authTime<=300) return actor;
    deny('STEP_UP_REQUIRED');
  }
  if(sensitive.has(action)) deny('STEP_UP_REQUIRED');
  deny();
}
