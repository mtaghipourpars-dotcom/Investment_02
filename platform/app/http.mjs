import http from 'node:http';
import {Readable} from 'node:stream';
import {randomUUID} from 'node:crypto';
// Staging HTTP transport. TLS termination and restricted proxy/network boundary must be provided separately.
export function createHttpServer({handle,publicOrigin,maxInFlight=100}){
 const base=new URL(publicOrigin);
 if(base.origin!==publicOrigin||!(base.protocol==='https:'||base.protocol==='http:'&&['127.0.0.1','localhost','[::1]'].includes(base.hostname))||!Number.isInteger(maxInFlight)||maxInFlight<1||maxInFlight>1000)throw Error('INVALID_TRANSPORT_CONFIG');
 let inFlight=0;
 const reject=(res,status,code)=>{res.writeHead(status,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store','Connection':'close','X-Request-Id':randomUUID()});res.end(JSON.stringify({ok:false,code}))};
 return http.createServer({maxHeaderSize:24*1024,requestTimeout:10000,headersTimeout:8000,keepAliveTimeout:5000},async(req,res)=>{
  if(inFlight>=maxInFlight){reject(res,503,'OVERLOADED');return}
  inFlight++;
  try{
   if(typeof req.url!=='string'||!req.url.startsWith('/')||req.url.startsWith('//')||req.url.includes('\\')||req.url.includes('#')||req.url.length>2048){reject(res,400,'INVALID_TARGET');return}
   const target=new URL(req.url,base);if(target.origin!==base.origin){reject(res,400,'INVALID_TARGET');return}
   // Never trust Host or forwarded headers for origin construction.
   const headers=new Headers();
   for(const [k,v] of Object.entries(req.headers))if(v!==undefined&&!['host','forwarded','x-forwarded-host','x-forwarded-proto','x-forwarded-for'].includes(k)){if(Array.isArray(v))for(const item of v)headers.append(k,item);else headers.set(k,v)}
   if(req.method!=='GET'&&req.method!=='HEAD'&&Number(headers.get('content-length')||0)>8192){reject(res,413,'BODY_TOO_LARGE');return}
   const request=new Request(target,{method:req.method,headers,...(!['GET','HEAD'].includes(req.method)?{body:Readable.toWeb(req),duplex:'half'}:{})});
   const result=await handle(request);
   res.writeHead(result.status,Object.fromEntries(result.headers));
   res.end(Buffer.from(await result.arrayBuffer()));
  }catch{if(!res.headersSent)reject(res,503,'SERVICE_UNAVAILABLE');else res.destroy()}
  finally{inFlight--}
 });
}
