// Loopback-only synthetic HTTP handler. No network PSP requests or browser card fields.
import {randomUUID} from 'node:crypto';
import {UUID,HttpError} from '../app/profile.mjs';
const json=(status,data)=>new Response(JSON.stringify(data),{status,headers:{'Content-Type':'application/json; charset=utf-8','Cache-Control':'private, no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','X-Request-Id':randomUUID()}});
const fail=(s,c)=>{throw new HttpError(s,c)};
async function body(r){
 if(r.headers.get('content-type')?.split(';')[0].trim().toLowerCase()!=='application/json')fail(415,'INVALID_CONTENT_TYPE');
 if(Number(r.headers.get('content-length')||0)>4096)fail(413,'BODY_TOO_LARGE');
 if(!r.body)fail(400,'INVALID_JSON');const reader=r.body.getReader();let n=0,parts=[];
 try{for(;;){const {done,value}=await reader.read();if(done)break;n+=value.length;if(n>4096){await reader.cancel();fail(413,'BODY_TOO_LARGE')}parts.push(value)}}finally{reader.releaseLock()}
 try{return JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(Buffer.concat(parts)))}catch{fail(400,'INVALID_JSON')}
}
export function createPaymentHandler({payment,authenticateRequest,origin}){
 const configured=new URL(origin);if(configured.origin!==origin||configured.protocol!=='http:'||configured.hostname!=='127.0.0.1'||typeof authenticateRequest!=='function'||!payment)throw Error('LOOPBACK_ONLY');
 return async function handle(request){
  try{
   const u=new URL(request.url);if(u.origin!==origin||u.search)fail(400,'INVALID_TARGET');
   if(request.headers.has('origin')&&request.headers.get('origin')!==origin)fail(403,'ACCESS_DENIED');
   const route=request.method+' '+u.pathname;
   if(route==='POST /payment/callback')return json(200,await payment.callbackSignal(await body(request)));
   const match=route.match(/^GET \/payment\/orders\/([0-9a-f-]{36})$/i);
   if(!match&&!['POST /payment/orders','GET /payment/grants','GET /payment/entitlement'].includes(route))fail(404,'NOT_FOUND');
   const t=request.headers.get('x-tenant-id');if(typeof t!=='string'||!UUID.test(t))fail(400,'INVALID_TENANT');
   const actor=await authenticateRequest(request,t.toLowerCase());
   if(actor?.tenantId!==t.toLowerCase())fail(403,'ACCESS_DENIED');
   if(match)return json(200,await payment.getOrder(actor,match[1].toLowerCase()));
   if(route==='GET /payment/grants')return json(200,{synthetic:true,grants:await payment.grants(actor)});
   if(route==='GET /payment/entitlement')return json(200,payment.effectiveEntitlement(actor));
   return json(200,await payment.initiate(actor,await body(request)));
  }catch(e){const status=[400,401,403,404,409,413,415,503].includes(e?.status)&&typeof e.code==='string'&&/^[A-Z_]{1,60}$/.test(e.code)?e.status:503;return json(status,{code:status===401?'UNAUTHENTICATED':status===403?'ACCESS_DENIED':status===503?'SERVICE_UNAVAILABLE':e.code})}
 };
}
