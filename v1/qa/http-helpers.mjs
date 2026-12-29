import {randomUUID} from 'node:crypto';
import assert from 'node:assert/strict';
import {DEFAULT_PROFILE} from '../../platform/app/profile.mjs';

export const profile=(overrides={})=>({...DEFAULT_PROFILE,...overrides});
export const write=(expectedVersion,values,requestId=randomUUID())=>({expectedVersion,requestId,values});
export async function call(origin, path, {cookie,body,method=body===undefined?'GET':'POST',originHeader=method==='POST'?origin:null,headers={},timeout=15000}={}){
 const response=await fetch(origin+path,{method,headers:{...(cookie?{Cookie:cookie}:{}),...(originHeader?{Origin:originHeader}:{}),...(body===undefined?{}:{'Content-Type':'application/json'}),...headers},...(body===undefined?{}:{body:JSON.stringify(body)}),signal:AbortSignal.timeout(timeout),redirect:'manual'});
 const ct=response.headers.get('content-type')||'';
 const data=ct.includes('application/json')?await response.json():await response.text();
 return {status:response.status,data,headers:response.headers};
}
export function ok(r,expected=[200,201]){
 assert.ok(expected.includes(r.status),'unexpected response status '+r.status);assert.equal(r.data.ok,true);return r.data;
}
export function denied(r,codes=[400,401,403,404]){
 assert.ok(codes.includes(r.status),'expected denial, got '+r.status);assert.notEqual(r.data?.ok,true);return r;
}
export async function login(origin,fixtureId){
 const r=await call(origin,'/v1/session/login',{body:{fixtureId}});ok(r);
 const raw=r.headers.get('set-cookie');assert.ok(raw,'missing session cookie');
 assert.ok(/;\s*HttpOnly\b/i.test(raw),'cookie lacks HttpOnly');
 assert.ok(/;\s*SameSite=/i.test(raw),'cookie lacks SameSite');
 const cookie=raw.split(';')[0];assert.match(cookie,/^[A-Za-z0-9_]+=[A-Za-z0-9_-]{43}$/,'opaque 32-byte handle without JWT separators');
 return cookie;
}
