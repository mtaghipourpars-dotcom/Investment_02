// Synthetic operational reference only. Trusted identity injected by Sites dispatch.
// Local test adapter supplies identity after independent opaque-token authentication.
const OFFER='IR-2026-12-28-candidate-01';
const PLANS={plus:{month:3900000,year:39000000},pro:{month:8900000,year:89000000},report:{once:1490000}};
export const OPTIONS={
 goal:['preserve','growth','income','learn','unspecified'],
 horizon:['lt1','1to3','gt3','unspecified'],
 liquidity:['low','mid','high','unspecified'],
 experience:['beginner','intermediate','advanced','unspecified'],
 risk:['low','mid','high','unspecified'],
 market:['mixed','funds','equity','gold','fixed','unspecified'],
 unit:['IRR','TOMAN'],language:['fa','en'],timezone:['Asia/Tehran','UTC'],
 notification:['internal','none'],quietHours:['none','22-07','20-08'],
 researchConsent:[true,false],activityConsent:[true,false],
};
export const DEFAULT_PROFILE=Object.fromEntries(Object.entries(OPTIONS).map(([k,a])=>[k,a.includes('unspecified')?'unspecified':k==='unit'?'TOMAN':k==='researchConsent'||k==='activityConsent'?false:a[0]]));
const REQID=/^[a-zA-Z0-9_-]{8,80}$/;
const uuid=()=>crypto.randomUUID();
const iso=()=>new Date().toISOString();
const response=(n,obj)=>new Response(JSON.stringify(obj),{status:n,headers:{'Content-Type':'application/json; charset=utf-8','Cache-Control':'private, no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','X-Frame-Options':'DENY'}});
const error=(n,code)=>response(n,{ok:false,code});
const q=(db,sql,...params)=>db.prepare(sql).bind(...params);
const one=(db,sql,...params)=>q(db,sql,...params).first();
const many=async(db,sql,...params)=>(await q(db,sql,...params).all()).results;
const audit=(db,user,action,outcome,target,cid,id=uuid())=>q(db,'INSERT OR IGNORE INTO ops_audit(user_key,id,action,outcome,target,ts,correlation) VALUES(?,?,?,?,?,?,?)',user,id,action,outcome,target,iso(),cid);
const addUser=(db,u)=>q(db,'INSERT OR IGNORE INTO ops_user(user_key,created_at) VALUES(?,?)',u,iso());
const current=(db,u)=>one(db,'SELECT version,payload,created_at FROM ops_profile_version WHERE user_key=? ORDER BY version DESC LIMIT 1',u);
const readProfile=p=>p?{version:p.version,values:JSON.parse(p.payload),createdAt:p.created_at}:{version:0,values:DEFAULT_PROFILE,createdAt:null};
const orderFor=(db,u,id)=>one(db,'SELECT id,sku,cycle,offer_version,amount_irr,provider,status,receipt_ref,created_at,updated_at,authority FROM ops_order WHERE user_key=? AND id=?',u,id);
const orderPublic=o=>o?{id:o.id,sku:o.sku,cycle:o.cycle,amountIRR:o.amount_irr,amountToman:o.amount_irr/10,provider:o.provider,status:o.status,receiptRef:o.receipt_ref,createdAt:o.created_at,updatedAt:o.updated_at,offerVersion:o.offer_version}:null;
async function keyFor(id){const hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode('investment02-ops-v1:'+id));return Array.from(new Uint8Array(hash),x=>x.toString(16).padStart(2,'0')).join('')}
function validProfile(p){return p&&typeof p==='object'&&!Array.isArray(p)&&Object.keys(p).length===Object.keys(OPTIONS).length&&Object.entries(OPTIONS).every(([k,vals])=>Object.hasOwn(p,k)&&vals.includes(p[k]))}
function exact(obj,keys){return obj&&typeof obj==='object'&&!Array.isArray(obj)&&Object.keys(obj).length===keys.length&&keys.every(k=>Object.hasOwn(obj,k))}
async function limitedJson(r){
 if(!r.headers.get('content-type')?.toLowerCase().startsWith('application/json'))throw Object.assign(Error(),{status:415});
 const length=Number(r.headers.get('content-length')||0);if(length>8192)throw Object.assign(Error(),{status:413});
 const reader=r.body?.getReader();if(!reader)throw Object.assign(Error(),{status:400});let bytes=0,parts=[];try{for(;;){const x=await reader.read();if(x.done)break;bytes+=x.value.length;if(bytes>8192){await reader.cancel();throw Object.assign(Error(),{status:413})}parts.push(x.value)}}finally{reader.releaseLock()}
 const joined=new Uint8Array(bytes);let pos=0;for(const p of parts){joined.set(p,pos);pos+=p.length}try{return JSON.parse(new TextDecoder().decode(joined))}catch{throw Object.assign(Error(),{status:400})}
}
const ACTIONS=new Set(['home','portfolio','market','research','risk','alerts','journal','profile','commercial','catalog','proof','operations']);
export async function api(request,env){
 const url=new URL(request.url),path=url.pathname,method=request.method,cid=uuid();
 if(!path.startsWith('/api/ops/'))return null;
 const id=request.headers.get('oai-authenticated-user-id');if(!id||id.length>256)return error(401,'AUTH_REQUIRED');
 if(!env.DB)return error(503,'PERSISTENCE_UNAVAILABLE');
 if(!['GET','POST'].includes(method))return error(405,'METHOD_NOT_ALLOWED');
 if(method==='POST'&&(request.headers.get('origin')!==url.origin||request.headers.get('sec-fetch-site')==='cross-site'))return error(403,'ORIGIN_DENIED');
 const db=env.DB,u=await keyFor(id);
 try{
  // Atomic per-owner fixed-window limit; platform edge WAF/global ingress limit still a production gate.
  const minute=Math.floor(Date.now()/60000);
  const a=await one(db,'INSERT INTO ops_rate(user_key,minute,n) VALUES(?,?,1) ON CONFLICT(user_key) DO UPDATE SET minute=excluded.minute,n=CASE WHEN ops_rate.minute=excluded.minute THEN ops_rate.n+1 ELSE 1 END WHERE ops_rate.minute<>excluded.minute OR ops_rate.n<120 RETURNING n',u,minute);
  if(!a)return error(429,'RATE_LIMIT');
  const account=await one(db,'SELECT status FROM ops_user WHERE user_key=?',u);if(account&&account.status!=='active')return error(403,'ACCOUNT_CLOSED');
  if(path==='/api/ops/me'&&method==='GET'){
   const p=await current(db,u);
   return response(200,{ok:true,mode:'SYNTHETIC_DURABLE',identity:'authenticated',profile:readProfile(p),options:OPTIONS});
  }
  if(path==='/api/ops/portfolio'&&method==='GET'){
   return response(200,{ok:true,classification:'SYNTHETIC',scope:'own-demo',valueIRR:12500000000,accounts:[{id:'A',valueIRR:7500000000},{id:'B',valueIRR:5000000000}]});
  }
  if(path==='/api/ops/history'&&method==='GET'){
   let offset=Number(url.searchParams.get('offset')||0);if(!Number.isInteger(offset)||offset<0||offset>1000)return error(400,'INVALID_PAGE');
   const [profiles,decisions,orders,events]=await Promise.all([
    many(db,'SELECT version,payload,created_at FROM ops_profile_version WHERE user_key=? ORDER BY version DESC LIMIT 20 OFFSET ?',u,offset),
    many(db,'SELECT id,profile_version,choice,source_version,exposure_bp,created_at FROM ops_decision WHERE user_key=? ORDER BY created_at DESC,id DESC LIMIT 20 OFFSET ?',u,offset),
    many(db,'SELECT * FROM ops_order WHERE user_key=? ORDER BY created_at DESC,id DESC LIMIT 20 OFFSET ?',u,offset),
    many(db,'SELECT action,outcome,target,ts,correlation FROM ops_audit WHERE user_key=? ORDER BY ts DESC,id DESC LIMIT 20 OFFSET ?',u,offset)
   ]);
   return response(200,{ok:true,profiles:profiles.map(readProfile),decisions,orders:orders.map(orderPublic),events,offset,limit:20});
  }
  if(path==='/api/ops/profile'&&method==='POST'){
   const b=await limitedJson(request);
   if(!exact(b,['values','expectedVersion','requestId'])||!validProfile(b.values)||!Number.isInteger(b.expectedVersion)||b.expectedVersion<0||!REQID.test(b.requestId))return error(400,'INVALID_PROFILE');
   const existing=await one(db,'SELECT version,payload,created_at FROM ops_profile_version WHERE user_key=? AND request_id=?',u,b.requestId);
   if(existing){if(JSON.stringify(JSON.parse(existing.payload))!==JSON.stringify(b.values))return error(409,'IDEMPOTENCY_CONFLICT');return response(200,{ok:true,profile:readProfile(existing),replay:true})}
   const old=await current(db,u);if((old?.version||0)!==b.expectedVersion)return error(409,'VERSION_CONFLICT');
   const version=b.expectedVersion+1,ts=iso(),payload=JSON.stringify(b.values);
   try{await db.batch([addUser(db,u),q(db,'INSERT INTO ops_profile_version(user_key,version,payload,created_at,request_id) VALUES(?,?,?,?,?)',u,version,payload,ts,b.requestId),audit(db,u,'profile.version.create','ok','profile:'+version,cid,'profile:'+b.requestId)])}
   catch{const found=await one(db,'SELECT version,payload,created_at FROM ops_profile_version WHERE user_key=? AND request_id=?',u,b.requestId);if(found&&found.payload===payload)return response(200,{ok:true,profile:readProfile(found),replay:true});return error(409,'VERSION_CONFLICT')}
   return response(201,{ok:true,profile:{version,values:b.values,createdAt:ts}});
  }
  if(path==='/api/ops/decision'&&method==='POST'){
   const b=await limitedJson(request);if(!exact(b,['choice','sourceVersion','requestId'])||!['review','no-action'].includes(b.choice)||!['initial','corrected'].includes(b.sourceVersion)||!REQID.test(b.requestId))return error(400,'INVALID_DECISION');
   const p=await current(db,u);if(!p)return error(409,'PROFILE_REQUIRED');
   const existing=await one(db,'SELECT profile_version,choice,source_version,exposure_bp FROM ops_decision WHERE user_key=? AND id=?',u,b.requestId);
   if(existing){if(existing.choice!==b.choice||existing.source_version!==b.sourceVersion)return error(409,'IDEMPOTENCY_CONFLICT');return response(200,{ok:true,replay:true,decision:existing})}
   const bp=b.sourceVersion==='initial'?1800:1650;
   try{await db.batch([q(db,'INSERT INTO ops_decision(user_key,id,profile_version,choice,source_version,exposure_bp,created_at) VALUES(?,?,?,?,?,?,?)',u,b.requestId,p.version,b.choice,b.sourceVersion,bp,iso()),audit(db,u,'decision.create','ok','decision',cid,'decision:'+b.requestId)])}catch{return error(409,'DECISION_CONFLICT')}
   return response(201,{ok:true,profileVersion:p.version,exposureBp:bp});
  }
  if(path==='/api/ops/activity'&&method==='POST'){
   const b=await limitedJson(request);if(!exact(b,['page','requestId'])||!ACTIONS.has(b.page)||!REQID.test(b.requestId))return error(400,'INVALID_ACTIVITY');
   const p=await current(db,u);if(!p||!JSON.parse(p.payload).activityConsent)return response(200,{ok:true,recorded:false});
   await audit(db,u,'view','ok',b.page,cid,'view:'+b.requestId).run();return response(200,{ok:true,recorded:true});
  }
  if(path==='/api/ops/order'&&method==='POST'){
   const b=await limitedJson(request);if(!exact(b,['sku','cycle','requestId'])||!REQID.test(b.requestId)||!Object.hasOwn(PLANS,b.sku)||!Object.hasOwn(PLANS[b.sku],b.cycle))return error(400,'INVALID_OFFER');
   const prior=await one(db,'SELECT * FROM ops_order WHERE user_key=? AND request_id=?',u,b.requestId);
   if(prior){if(prior.sku!==b.sku||prior.cycle!==b.cycle)return error(409,'IDEMPOTENCY_CONFLICT');return response(200,{ok:true,order:orderPublic(prior),replay:true})}
   const oid=uuid(),authority='mock-'+uuid(),ts=iso(),amount=PLANS[b.sku][b.cycle];
   try{await db.batch([addUser(db,u),q(db,'INSERT INTO ops_order(user_key,id,request_id,sku,cycle,offer_version,amount_irr,provider,authority,status,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',u,oid,b.requestId,b.sku,b.cycle,OFFER,amount,'MOCK_ONLY',authority,'pending',ts,ts),audit(db,u,'payment.order.create','pending','order:'+oid,cid,'order:'+b.requestId)])}
   catch{const old=await one(db,'SELECT * FROM ops_order WHERE user_key=? AND request_id=?',u,b.requestId);if(old&&old.sku===b.sku&&old.cycle===b.cycle)return response(200,{ok:true,order:orderPublic(old),replay:true});return error(409,'ORDER_CONFLICT')}
   return response(201,{ok:true,order:orderPublic(await orderFor(db,u,oid))});
  }
  const verifyMatch=path.match(/^\/api\/ops\/order\/([a-z0-9-]{36})\/verify$/);
  if(verifyMatch&&method==='POST'){
   const b=await limitedJson(request);if(!exact(b,['scenario'])||!['success','mismatch','cancel'].includes(b.scenario))return error(400,'INVALID_SCENARIO');
   const oid=verifyMatch[1],order=await orderFor(db,u,oid);
   if(!order){await audit(db,u,'payment.verify','denied','unknown-order',cid).run();return error(404,'ORDER_NOT_FOUND')}
   if(order.status!=='pending')return response(200,{ok:true,order:orderPublic(order),replay:true});
   // Server controlled fake provider, not a real gateway. Never accepts amount or status from browser.
   const proof={authority:order.authority,amount:b.scenario==='mismatch'?order.amount_irr+10:order.amount_irr,result:b.scenario==='cancel'?'failed':'success',reference:'mock-ref-'+oid};
   const status=proof.result!=='success'?'failed':proof.amount!==order.amount_irr||proof.authority!==order.authority?'review':'verified';
   const receipt=status==='verified'?proof.reference:null,ts=iso();
   await db.batch([q(db,'UPDATE ops_order SET status=?,receipt_ref=?,updated_at=? WHERE user_key=? AND id=? AND status=\'pending\'',status,receipt,ts,u,oid),
   q(db,'INSERT OR IGNORE INTO ops_audit(user_key,id,action,outcome,target,ts,correlation) SELECT user_key,?,\'payment.verify\',status,?,?,? FROM ops_order WHERE user_key=? AND id=? AND status<>\'pending\'','verify:'+oid,'order:'+oid,ts,cid,u,oid)]);
   return response(200,{ok:true,order:orderPublic(await orderFor(db,u,oid))});
  }
  return error(404,'NOT_FOUND');
 }catch(e){if(e?.status)return error(e.status,'INVALID_REQUEST');return error(503,'SERVICE_UNAVAILABLE')}
}
