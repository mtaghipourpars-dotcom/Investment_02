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
const routes=new Map([['GET /v1/me','profile:read'],['GET /v1/profile','profile:read'],['POST /v1/profile','profile:write'],['GET /v1/profile/history','profile:read']]);
function queryPage(url){
 for(const k of url.searchParams.keys())if(!['before','limit'].includes(k)||url.searchParams.getAll(k).length!==1)throw new HttpError(400,'INVALID_PAGE');
 const b=url.searchParams.get('before'), l=url.searchParams.get('limit')??'20';
 if(!/^[1-9][0-9]*$/.test(l)||Number(l)>50||b!==null&&(!/^[1-9][0-9]*$/.test(b)||!Number.isSafeInteger(Number(b))))throw new HttpError(400,'INVALID_PAGE');
 return {before:b===null?null:Number(b),limit:Number(l)};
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
