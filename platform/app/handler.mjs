// Executable web-standard HTTP slice. auth(request, tenantId, permission) must return verified server context.
import {randomUUID} from 'node:crypto';
import {HttpError,parseProfile,UUID} from './profile.mjs';
const json=(status,body,id)=>new Response(JSON.stringify(body),{status,headers:{'Content-Type':'application/json; charset=utf-8','Cache-Control':'private, no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','X-Request-Id':id}});
async function readJson(r){
 if(r.headers.get('content-type')?.split(';')[0].trim().toLowerCase()!=='application/json')throw new HttpError(415,'INVALID_CONTENT_TYPE');
 if(Number(r.headers.get('content-length')||0)>8192)throw new HttpError(413,'BODY_TOO_LARGE');
 const reader=r.body?.getReader();if(!reader)throw new HttpError(400,'INVALID_JSON');
 let chunks=[],n=0;try{for(;;){const {done,value}=await reader.read();if(done)break;n+=value.length;if(n>8192){await reader.cancel();throw new HttpError(413,'BODY_TOO_LARGE')}chunks.push(value)}}finally{reader.releaseLock()}
 try{return JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(Buffer.concat(chunks)))}catch{throw new HttpError(400,'INVALID_JSON')}
}
const routes=new Map([['GET /v1/me','profile:read'],['GET /v1/profile','profile:read'],['POST /v1/profile','profile:write'],['GET /v1/profile/history','profile:read'],['GET /v1/consent/history','consent:read'],['GET /v1/audit/history','audit:read'],['GET /v1/decision/history','decision:read'],['POST /v1/decision','decision:write']]);
function queryPage(url){
 for(const k of url.searchParams.keys())if(!['before','limit'].includes(k)||url.searchParams.getAll(k).length!==1)throw new HttpError(400,'INVALID_PAGE');
 const b=url.searchParams.get('before'), l=url.searchParams.get('limit')??'20';
 if(!/^[1-9][0-9]*$/.test(l)||Number(l)>50||b!==null&&(!/^[1-9][0-9]*$/.test(b)||!Number.isSafeInteger(Number(b))))throw new HttpError(400,'INVALID_PAGE');
 return {before:b===null?null:Number(b),limit:Number(l)};
}
// Timestamp has exactly six fractional digits; preserve PostgreSQL precision across pagination.
function historyPage(url){
 for(const k of url.searchParams.keys())if(!['before','limit'].includes(k)||url.searchParams.getAll(k).length!==1)throw new HttpError(400,'INVALID_PAGE');
 const l=url.searchParams.get('limit')??'20',b=url.searchParams.get('before');
 if(!/^[1-9][0-9]*$/.test(l)||Number(l)>50)throw new HttpError(400,'INVALID_PAGE');
 let before=null;if(b!==null){const x=b.split('|');if(x.length!==2||!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{6}Z$/.test(x[0])||!Number.isFinite(Date.parse(x[0]))||x[0].startsWith('0000')||new Date(Date.parse(x[0])).toISOString().slice(0,19)!==x[0].slice(0,19)||!UUID.test(x[1]))throw new HttpError(400,'INVALID_PAGE');before={at:x[0],id:x[1].toLowerCase()}}
 return {before,limit:Number(l)};
}
function decisionBody(v){
 const keys=['id','profileVersion','sourceVersion','evidence'];const e=v?.evidence;
 if(!v||typeof v!=='object'||Array.isArray(v)||Object.keys(v).length!==4||!keys.every(k=>Object.hasOwn(v,k))||typeof v.id!=='string'||!UUID.test(v.id)||!Number.isSafeInteger(v.profileVersion)||v.profileVersion<1||typeof v.sourceVersion!=='string'||!/^[A-Za-z0-9._:-]{1,80}$/.test(v.sourceVersion)||!e||typeof e!=='object'||Array.isArray(e)||Object.keys(e).length!==2||!Object.hasOwn(e,'choice')||!Object.hasOwn(e,'exposureBp')||!['record','watch','skip'].includes(e.choice)||!Number.isSafeInteger(e.exposureBp)||e.exposureBp<0||e.exposureBp>10000)throw new HttpError(400,'INVALID_DECISION');
 return {id:v.id.toLowerCase(),profileVersion:v.profileVersion,sourceVersion:v.sourceVersion,evidence:{choice:e.choice,exposureBp:e.exposureBp}};
}
export function createHandler({authorize,store}){
 if(typeof authorize!=='function'||!store)throw Error('DEPENDENCIES_REQUIRED');
 return async function handle(request){
  const cid=randomUUID();
  try{
   const url=new URL(request.url),route=request.method+' '+url.pathname,permission=routes.get(route);
   if(!permission)throw new HttpError(404,'NOT_FOUND');
   // The tenant selection is untrusted until authorize + DB membership validation. Spoofed user headers ignored.
   const tenant=request.headers.get('x-tenant-id');
   if(typeof tenant!=='string'||!UUID.test(tenant))throw new HttpError(400,'INVALID_TENANT');
   const ctx=await authorize(request,tenant.toLowerCase(),permission);
   if(!ctx||ctx.tenantId!==tenant.toLowerCase()||!UUID.test(ctx.principalId)||typeof ctx.sessionId!=='string'||ctx.sessionId.length<1||!Number.isSafeInteger(ctx.issuedAt))throw new HttpError(403,'ACCESS_DENIED');
   // No cookie auth supported; bearer access tokens only. Cross-origin browser requests not allowed by this API.
   if(request.headers.has('origin')&&request.headers.get('origin')!==url.origin)throw new HttpError(403,'ORIGIN_DENIED');
   if(route==='GET /v1/me')return json(200,{ok:true,principalId:ctx.principalId,tenantId:ctx.tenantId,role:ctx.role},cid);
   if(route==='GET /v1/profile')return json(200,{ok:true,profile:await store.getProfile(ctx)},cid);
   if(route==='GET /v1/profile/history')return json(200,{ok:true,...await store.listProfiles(ctx,queryPage(url))},cid);
   if(route==='GET /v1/consent/history')return json(200,{ok:true,...await store.listConsents(ctx,historyPage(url))},cid);
   if(route==='GET /v1/audit/history')return json(200,{ok:true,...await store.listAudit(ctx,historyPage(url))},cid);
   if(route==='GET /v1/decision/history')return json(200,{ok:true,...await store.listDecisions(ctx,historyPage(url))},cid);
   if(route==='POST /v1/decision')return json(200,{ok:true,decision:await store.appendDecision(ctx,decisionBody(await readJson(request)),cid)},cid);
   return json(200,{ok:true,profile:await store.appendProfile(ctx,parseProfile(await readJson(request)),cid)},cid);
  }catch(e){
   // Do not leak driver error details, SQL, tokens, PII, or stack.
   const isPublic=Number.isInteger(e?.status)&&[400,401,403,404,409,413,415,429,503].includes(e.status)&&typeof e.code==='string'&&/^[A-Z_]{1,60}$/.test(e.code);
   const status=isPublic?e.status:503;
   const code=status===401?'UNAUTHENTICATED':status===403?'ACCESS_DENIED':isPublic?e.code:'SERVICE_UNAVAILABLE';
   return json(status,{ok:false,code},cid);
  }
 };
}
