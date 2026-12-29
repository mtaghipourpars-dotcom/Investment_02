// Investment_02 V1 local synthetic acceptance runtime. NEVER expose this server to the Internet.
// Immutable loopback binding, known-host checks, explicit fixture login, no real data or money.
import http from 'node:http';
import {readFile,mkdir} from 'node:fs/promises';
import {dirname,resolve} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {Readable} from 'node:stream';
import {randomUUID} from 'node:crypto';
import {buildDecision,parseDecisionRequest} from './product/decision.mjs';
import {createWorkflowStore,evaluateWorkflowAlerts} from './product/workflows.mjs';
import {researchRequest} from './research/http.mjs';
import {createEvidenceStore,seedEvidence} from './data/market/evidence.mjs';
import {createLocalData} from './data/local-data.mjs';
import {createDevIdentity} from './identity/dev-identity.mjs';
import {createHandler} from '../platform/app/handler.mjs';
import {OPTIONS,UUID,parseProfile,HttpError} from '../platform/app/profile.mjs';

const root=dirname(fileURLToPath(import.meta.url));
const assets=new Map([['/','studio.html'],['/studio.html','studio.html'],['/studio.js','studio.js'],['/studio.css','studio.css'],['/legacy','index.html'],['/index.html','index.html'],['/app.js','app.js'],['/catalog.js','catalog.js'],['/commercial.js','commercial.js'],['/ops.js','ops.js'],['/research-panel.js','research-panel.js'],['/session.js','session.js'],['/style.css','style.css']]);
const secureHeaders={'Cache-Control':'private, no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','X-Frame-Options':'DENY','Permissions-Policy':'camera=(), microphone=(), geolocation=()','Content-Security-Policy':"default-src 'self'; script-src 'self'; script-src-attr 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'; form-action 'self'"};
function response(status,body,cid=randomUUID()) {return new Response(JSON.stringify(body),{status,headers:{...secureHeaders,'Content-Type':'application/json; charset=utf-8','X-Request-Id':cid}})}
function errorResponse(e,cid){
 const status=Number.isInteger(e?.status)&&[400,401,403,404,409,413,415,429,503].includes(e.status)?e.status:503;
 const code=status===401?'UNAUTHENTICATED':status===403?'ACCESS_DENIED':status===503?'SERVICE_UNAVAILABLE':typeof e.code==='string'&&/^[A-Z_]{1,60}$/.test(e.code)?e.code:'REQUEST_FAILED';
 return response(status,{ok:false,code},cid);
}
async function bodyJson(r){
 if(r.headers.get('content-type')?.split(';')[0].trim().toLowerCase()!=='application/json')throw new HttpError(415,'INVALID_CONTENT_TYPE');
 if(Number(r.headers.get('content-length')||0)>8192)throw new HttpError(413,'BODY_TOO_LARGE');
 const reader=r.body?.getReader();if(!reader)throw new HttpError(400,'INVALID_JSON');
 let chunks=[],n=0;try{for(;;){const {done,value}=await reader.read();if(done)break;n+=value.length;if(n>8192){await reader.cancel();throw new HttpError(413,'BODY_TOO_LARGE')}chunks.push(value)}}finally{reader.releaseLock()}
 try{return JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(Buffer.concat(chunks)))}catch{throw new HttpError(400,'INVALID_JSON')}
}
const exact=(b,k)=>b&&typeof b==='object'&&!Array.isArray(b)&&Object.keys(b).length===k.length&&k.every(x=>Object.hasOwn(b,x));
const ensure=(condition,code='INVALID_REQUEST')=>{if(!condition)throw new HttpError(400,code)};
const rid=id=>typeof id==='string'&&UUID.test(id);
const pages=['home','portfolio','market','research','risk','alerts','journal','profile','commercial','catalog','proof','operations','dossier','evidence'];
// Client expectation is an accidental cross-tab write guard, never authority.
function checkExpectedActor(request,actor){const p=request.headers.get('x-expected-principal'),t=request.headers.get('x-expected-tenant');if(p!==null||t!==null){if(p!==actor.principalId||t!==actor.tenantId)throw new HttpError(409,'SESSION_CHANGED')}}
const groups=[['profiles','listProfiles'],['decisions','listDecisions'],['orders','listMockOrders'],['events','listAudit'],['consents','listConsent']];
function historyQuery(url){
 const query={};for(const k of url.searchParams.keys()){
  ensure(groups.some(([name])=>name===k)&&url.searchParams.getAll(k).length===1,'INVALID_PAGE');
  const v=url.searchParams.get(k);ensure(v==='end'||/^[1-9][0-9]*$/.test(v)&&Number.isSafeInteger(Number(v)),'INVALID_PAGE');query[k]=v==='end'?'end':Number(v);
 }return query;
}
async function history(data,actor,url){
 const cursor=historyQuery(url),out={next:{}};
 for(const [name,fn] of groups){
  if(cursor[name]==='end'){out[name]=[];out.next[name]=null;continue}
  const rows=await data[fn](actor,{before:cursor[name]??null,limit:20});out[name]=rows.items;out.next[name]=rows.nextBefore;
 }
 return out;
}
export async function startV1({dbPath,port=0,enableLoadFixtures=false,maxInFlight=1500}={}){
 if(typeof dbPath!=='string'||dbPath===':memory:'||!Number.isInteger(port)||port<0||port>65535||!Number.isInteger(maxInFlight)||maxInFlight<1||maxInFlight>2000)throw Error('INVALID_LOCAL_CONFIG');
 const dbFile=resolve(dbPath);await mkdir(dirname(dbFile),{recursive:true,mode:0o700});
 const data=createLocalData(dbFile);
 let market;try{market=createEvidenceStore(dbFile+'.market.sqlite');seedEvidence(market)}catch(e){market?.close();data.close();throw e}
 function productDecision(actor,request={}){
  request=parseDecisionRequest(request);
  const ledger=data.getLedger(actor,{sourceVersion:request.sourceVersion});
  return buildDecision({ledger,profile:data.getProfile(actor),request});
 }
 const workflow=createWorkflowStore(dbFile+'.workflows.sqlite',{authorize:(actor,write)=>{data.getProfile(actor);if(write&&actor.role==='viewer')throw new HttpError(403,'ACCESS_DENIED')},snapshot:(actor,sourceVersion,symbol)=>{
  const d=productDecision(actor,{sourceVersion,targetId:symbol});const row=d.market.rows.find(r=>r.id===symbol);if(!row)throw new HttpError(400,'INVALID_SYMBOL');
  return {classification:'SYNTHETIC',symbol,sourceVersion,asOf:d.source.asOf,status:d.source.status,returnBps:row.returnBP??null,drawdownBps:row.drawdownBP??null,navPremiumBps:row.premiumBP??null,priceIRR:row.priceIRR??null};
 }});
 function decisionWithAlerts(actor,request={}){const d=productDecision(actor,request);return {...d,publicEvidence:{route:'/api/ops/market/evidence',classification:'ANNUAL_CONTEXT_ONLY',liveMarketQuotes:'UNAVAILABLE',notUsedInSyntheticCalculations:true},alertEvaluations:evaluateWorkflowAlerts(workflow.get(actor),d.market.rows,d.source.version)}}
 let origin,identity,inflight=0;
 const files=new Map();for(const [url,name] of assets) files.set(url,await readFile(resolve(root,'ui',name)));
 async function handle(request){
  const cid=randomUUID();try{
   const url=new URL(request.url),path=url.pathname,method=request.method;
   if(method==='POST'&&(request.headers.get('origin')!==origin||request.headers.get('sec-fetch-site')==='cross-site'))throw new HttpError(403,'ORIGIN_DENIED');
   if(path==='/v1/session/login'&&method==='POST')return await identity.login(request);
   if(path==='/v1/session/logout'&&method==='POST')return await identity.logout(request);
   if(path==='/v1/session/refresh'&&method==='POST')return await identity.refresh(request);
   if(method==='GET'&&files.has(path)){
    const name=assets.get(path),type=name.endsWith('.html')?'text/html':name.endsWith('.js')?'text/javascript':'text/css';
    return new Response(files.get(path),{headers:{...secureHeaders,'Content-Type':type+'; charset=utf-8'}});
   }
   const canonical=new Map([['GET /v1/me','profile:read'],['GET /v1/profile','profile:read'],['POST /v1/profile','profile:write'],['GET /v1/profile/history','profile:read']]);
   const action=canonical.get(method+' '+path);
   if(action){
    const actor=await identity.authenticateRequest(request,{action});checkExpectedActor(request,actor);
    const hdr=new Headers(request.headers);hdr.set('x-tenant-id',actor.tenantId);
    const adapt=new Request(request,{headers:hdr});
    const h=createHandler({store:data,authorize:async(_req,tenant,permission)=>{if(tenant!==actor.tenantId||permission!==action)throw new HttpError(403,'ACCESS_DENIED');return actor}});
    return h(adapt);
   }
   if(!path.startsWith('/api/ops/'))return response(404,{ok:false,code:'NOT_FOUND'},cid);
   const p=path.slice('/api/ops/'.length),write=method==='POST';if(!['GET','POST'].includes(method))return response(404,{ok:false,code:'NOT_FOUND'},cid);
   const verify=/^order\/([0-9a-f-]{36})\/verify$/i.exec(p);
   const allowed=write?{profile:'profile:write',decision:'decision:write',activity:'profile:read',order:'billing:write','portfolio/ledger':'portfolio:write','research/scenario':'portfolio:read','product/decision':'portfolio:read','product/workflows':'portfolio:write','dossier/plan':'profile:write','market/real-return':'portfolio:read'}:{me:'profile:read',history:'profile:read',portfolio:'portfolio:read','portfolio/ledger':'portfolio:read','research/funds':'portfolio:read','product/decision':'portfolio:read','product/workflows':'portfolio:read','dossier':'profile:read','dossier/history':'profile:read','market/evidence':'portfolio:read'};
   const permission=write&&verify?'billing:write':Object.hasOwn(allowed,p)?allowed[p]:null;if(!permission)return response(404,{ok:false,code:'NOT_FOUND'},cid);
   const actor=await identity.authenticateRequest(request,{action:permission});checkExpectedActor(request,actor);
   if(!write){
    if(p==='me')return response(200,{ok:true,mode:'LOCAL_SYNTHETIC_DURABLE',identity:'local-fixture',profile:await data.getProfile(actor),options:OPTIONS},cid);
    if(p==='history')return response(200,{ok:true,...await history(data,actor,url)},cid);
    if(p==='dossier'){ensure(!url.search);const d=data.dossierSummary(actor);return response(200,{ok:true,...d,counts:{...d.counts,workflows:workflow.get(actor).version},snapshotConsistency:'local synchronous read across separate stores'},cid)}
    if(p==='dossier/history'){
     const q=url.searchParams;ensure([...q.keys()].every(k=>['kind','before','limit'].includes(k)&&q.getAll(k).length===1),'INVALID_PAGE');
     const kind=q.get('kind');ensure(kind,'INVALID_DOSSIER_KIND');
     const number=(key,defaultValue)=>{if(!q.has(key))return defaultValue;const x=q.get(key);ensure(/^[1-9][0-9]*$/.test(x)&&Number.isSafeInteger(Number(x)),'INVALID_PAGE');return Number(x)};
     const opts={before:number('before',null),limit:number('limit',20)};
     return response(200,{ok:true,...(kind==='workflows'?workflow.history(actor,opts):data.dossierPage(actor,kind,opts))},cid)
    }
    if(p==='market/evidence'){const q=url.searchParams;ensure([...q.keys()].every(k=>k==='asOf'&&q.getAll(k).length===1),'INVALID_PAGE');return response(200,{ok:true,...market.overview(q.get('asOf')??undefined)},cid)}
    if(p==='product/decision'){ensure(!url.search);return response(200,{ok:true,...decisionWithAlerts(actor)},cid)}
    if(p==='product/workflows'){ensure(!url.search);return response(200,{ok:true,...workflow.get(actor)},cid)}
    if(p==='research/funds')return response(200,{ok:true,...researchRequest('GET',url)},cid);
    if(p==='portfolio/ledger'){
     const query={};for(const k of url.searchParams.keys()){
      ensure(['sourceVersion','before','limit'].includes(k)&&url.searchParams.getAll(k).length===1,'INVALID_PAGE');
      const v=url.searchParams.get(k);if(k==='sourceVersion')query[k]=v;else{ensure(/^[1-9][0-9]*$/.test(v)&&Number.isSafeInteger(Number(v)),'INVALID_PAGE');query[k]=Number(v)}
     }
     return response(200,{ok:true,...await data.getLedger(actor,query)},cid);
    }
    if(p==='portfolio')return response(200,{ok:true,classification:'SYNTHETIC',scope:'own-demo',valueIRR:12500000000,accounts:[{id:'A',valueIRR:7500000000},{id:'B',valueIRR:5000000000}]},cid);
   }
   const b=await bodyJson(request);
   if(p==='dossier/plan'){ensure(!url.search);return response(200,{ok:true,plan:data.appendInvestmentPlan(actor,b,cid)},cid)}
   if(p==='market/real-return'){ensure(!url.search&&exact(b,['year','nominalReturnBP']));return response(200,{ok:true,...market.purchasingPower(b)},cid)}
   if(p==='product/decision'){ensure(!url.search);return response(200,{ok:true,...decisionWithAlerts(actor,b)},cid)}
   if(p==='product/workflows'){ensure(!url.search);return response(200,{ok:true,...workflow.apply(actor,b)},cid)}
   if(p==='research/scenario')return response(200,{ok:true,...researchRequest('POST',url,b)},cid);
   if(p==='portfolio/ledger'){ensure(!url.search,'INVALID_REQUEST');return response(200,{ok:true,event:await data.appendLedger(actor,b,cid)},cid)}
   if(p==='profile'){return response(200,{ok:true,profile:await data.appendProfile(actor,parseProfile(b),cid)},cid)}
   if(p==='decision'){ensure(exact(b,['requestId','choice','sourceVersion'])&&rid(b.requestId)&&['review','no-action'].includes(b.choice)&&['initial','corrected'].includes(b.sourceVersion),'INVALID_DECISION');return response(200,{ok:true,decision:await data.appendDecision(actor,b,cid)},cid)}
   if(p==='activity'){ensure(exact(b,['requestId','page'])&&rid(b.requestId)&&pages.includes(b.page),'INVALID_ACTIVITY');return response(200,{ok:true,...await data.recordActivity(actor,b,cid)},cid)}
   if(p==='order'){ensure(exact(b,['requestId','sku','cycle'])&&rid(b.requestId)&&typeof b.sku==='string'&&typeof b.cycle==='string','INVALID_OFFER');return response(200,{ok:true,order:await data.createMockOrder(actor,b,cid)},cid)}
   if(verify){ensure(exact(b,['scenario'])&&rid(verify[1])&&['success','mismatch','cancel'].includes(b.scenario),'INVALID_SCENARIO');return response(200,{ok:true,order:await data.verifyMockOrder(actor,{orderId:verify[1],scenario:b.scenario},cid)},cid)}
   return response(404,{ok:false,code:'NOT_FOUND'},cid);
  }catch(e){return errorResponse(e,cid)}
 }
 const reject=(res,status,code)=>{res.writeHead(status,{...secureHeaders,'Content-Type':'application/json','Connection':'close'});res.end(JSON.stringify({ok:false,code}))};
 const server=http.createServer({maxHeaderSize:24*1024,requestTimeout:10000,headersTimeout:8000,keepAliveTimeout:30000},async(req,res)=>{
  // No proxy/Host-derived origin and no access through DNS-rebound names.
  if(!origin||req.headers.host!==new URL(origin).host||req.socket.remoteAddress!=='127.0.0.1'){reject(res,403,'LOCAL_ONLY');return}
  if(inflight>=maxInFlight){reject(res,503,'OVERLOADED');return}
  inflight++;
  try{
   if(typeof req.url!=='string'||!req.url.startsWith('/')||req.url.startsWith('//')||req.url.includes('\\')||req.url.includes('#')||req.url.length>2048){reject(res,400,'INVALID_TARGET');return}
   const target=new URL(req.url,origin);if(target.origin!==origin){reject(res,400,'INVALID_TARGET');return}
   if(!['GET','POST'].includes(req.method)){reject(res,405,'METHOD_NOT_ALLOWED');return}
   if(req.method==='POST'&&Number(req.headers['content-length']||0)>8192){reject(res,413,'BODY_TOO_LARGE');return}
   const headers=new Headers();for(const [k,v] of Object.entries(req.headers))if(v!==undefined&&!['host','forwarded','x-forwarded-host','x-forwarded-proto','x-forwarded-for'].includes(k)){if(Array.isArray(v))for(const item of v)headers.append(k,item);else headers.set(k,v)}
   const request=new Request(target,{method:req.method,headers,...(req.method==='POST'?{body:Readable.toWeb(req),duplex:'half'}:{})});
   const result=await handle(request);
   const outgoing={...secureHeaders,...Object.fromEntries(result.headers)};
   const cookies=result.headers.getSetCookie();if(cookies.length)outgoing['set-cookie']=cookies;
   res.writeHead(result.status,outgoing);res.end(Buffer.from(await result.arrayBuffer()));
  }catch{if(!res.headersSent)reject(res,503,'SERVICE_UNAVAILABLE');else res.destroy()}
  finally{inflight--}
 });
 try{await new Promise((ok,fail)=>{server.once('error',fail);server.listen({port,host:'127.0.0.1',backlog:2048},ok)});origin='http://127.0.0.1:'+server.address().port;identity=createDevIdentity({data,publicOrigin:origin,enableLoadFixtures})}
 catch(e){server.closeAllConnections();server.close();workflow.close();market.close();data.close();throw e}
 let closed=false;
 return {origin,async close(){if(closed)return;closed=true;server.closeAllConnections();await new Promise(ok=>server.close(ok));try{await identity.close()}finally{workflow.close();market.close();data.close()}}};
}
if(process.argv[1]&&pathToFileURL(resolve(process.argv[1])).href===import.meta.url){
 const port=Number(process.env.INVESTMENT_V1_PORT||8787),dbPath=process.env.INVESTMENT_V1_DB||resolve(root,'.local','investment-v1.sqlite');
 const s=await startV1({port,dbPath});
 console.log('Investment_02 V1 local synthetic workspace: '+s.origin+' (never expose publicly)');
 for(const signal of ['SIGINT','SIGTERM'])process.once(signal,async()=>{await s.close();process.exit(0)});
}
