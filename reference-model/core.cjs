'use strict';
// Technology-neutral behavioral experiment using the existing Node QA runtime.
// No production identity, persistence, API, market connector, or trading capabilities.

function requireRule(ok, code) { if (!ok) { const e = new Error(code); e.code = code; throw e; } }
function integer(v, code = 'INVALID_INTEGER') {
  requireRule(typeof v === 'bigint' || typeof v === 'string' && /^-?\d+$/.test(v) || typeof v === 'number' && Number.isSafeInteger(v), code);
  return BigInt(v);
}
function positive(v, code = 'NON_POSITIVE') { v = integer(v); requireRule(v > 0n, code); return v; }
function nonnegative(v, code = 'NEGATIVE') { v = integer(v); requireRule(v >= 0n, code); return v; }
function time(s) {
  requireRule(typeof s === 'string' && /(?:Z|[+-]\d\d:\d\d)$/.test(s) && Number.isFinite(Date.parse(s)), 'INVALID_TIME');
  return new Date(s).toISOString();
}
function canonical(v) {
  if (typeof v === 'bigint') return v.toString();
  if (Array.isArray(v)) return v.map(canonical);
  if (v !== null && typeof v === 'object') return Object.fromEntries(Object.keys(v).sort().map(k => [k, canonical(v[k])]));
  return v;
}
const clone = v => JSON.parse(JSON.stringify(canonical(v)));
const fingerprint = v => JSON.stringify(canonical(v));
function gcd(a,b){ a=a<0n?-a:a;b=b<0n?-b:b;while(b){[a,b]=[b,a%b]}return a||1n; }
class Rational {
  constructor(n,d=1n){n=integer(n);d=integer(d);requireRule(d!==0n,'ZERO_DENOMINATOR');if(d<0n){n=-n;d=-d}const g=gcd(n,d);this.n=n/g;this.d=d/g;}
  add(b){return new Rational(this.n*b.d+b.n*this.d,this.d*b.d)}
  sub(b){return this.add(new Rational(-b.n,b.d))}
  mul(b){return new Rational(this.n*b.n,this.d*b.d)}
  div(b){return new Rational(this.n*b.d,this.d*b.n)}
  text(){return this.d===1n?String(this.n):this.n+'/'+this.d}
  number(){const out=Number(this.n*1000000000n/this.d)/1e9;requireRule(Number.isFinite(out),'DISPLAY_RANGE_UNSUPPORTED');return out} // display-only, 9 decimals; no monetary storage.
}
const R = (n,d=1n)=>new Rational(n,d);
const pct = (n,d)=>R(n,d).mul(R(100));
function decimal(v) {
  requireRule(typeof v==='number' && Number.isFinite(v) || typeof v==='string' && /^-?\d+(?:\.\d+)?$/.test(v),'INVALID_WEIGHT');
  const s=String(v);requireRule(/^-?\d+(?:\.\d+)?$/.test(s),'INVALID_WEIGHT');
  const [whole,frac='']=s.replace(/^-/,'').split('.');requireRule(frac.length<=6,'WEIGHT_PRECISION_UNSUPPORTED');
  return R((s.startsWith('-')?-1n:1n)*BigInt(whole+frac),10n**BigInt(frac.length));
}
const percent = v=>{const x=decimal(v);requireRule(x.n>=0n&&x.n<=100n*x.d,'INVALID_WEIGHT');return x};
function sumR(xs){return xs.reduce((a,b)=>a.add(b),R(0))}
function money(value,unit) {
  const x=integer(value,'INVALID_MONEY');
  requireRule(unit==='IRR'||unit==='TOMAN','UNSUPPORTED_CURRENCY');
  return (unit==='TOMAN'?x*10n:x).toString();
}
function guestAnalysis(weights,mode){
  requireRule(mode==='whole'||mode==='relative','INVALID_MODE');
  requireRule(Array.isArray(weights)&&weights.length>0,'EMPTY_WEIGHTS');
  const ids=new Set();
  const ws=weights.map(w=>{requireRule(typeof w.instrumentId==='string'&&w.instrumentId&&!ids.has(w.instrumentId),'DUPLICATE_OR_INVALID_INSTRUMENT');ids.add(w.instrumentId);const x=decimal(w.weight);requireRule(x.n>=0n,'NEGATIVE_WEIGHT');return x});
  const total=sumR(ws);requireRule(total.n>0n,'ZERO_WEIGHT');
  if(mode==='whole')requireRule(total.n<=100n*total.d,'WHOLE_OVER_100');
  return {mode,coveragePct:mode==='whole'?total.number():null,unknownPct:mode==='whole'?R(100).sub(total).number():null,relative:weights.map((w,i)=>({instrumentId:w.instrumentId,weightPct:ws[i].div(total).mul(R(100)).number()})),hypothetical:true,persisted:false};
}
function twr(segments) {
  requireRule(Array.isArray(segments)&&segments.length>0,'MISSING_SEGMENTS');
  let growth=R(1);
  for(const [a,b] of segments){const start=positive(a,'NON_POSITIVE_BASE');const end=nonnegative(b);growth=growth.mul(R(end,start))}
  return growth.sub(R(1)).mul(R(100)).number();
}
function premium(price,nav){
  if(!price||!nav)return {status:'unavailable',reason:'MISSING_PRICE_OR_NAV',premiumPct:null};
  if(price.quality!=='valid'||nav.quality!=='valid')return {status:'unavailable',reason:'QUALITY',premiumPct:null};
  if(price.instrumentId!==nav.instrumentId||price.shareClass!==nav.shareClass||price.unit!==nav.unit||price.effectiveAt!==nav.effectiveAt)return {status:'unavailable',reason:'NOT_COMPARABLE',premiumPct:null};
  const p=integer(price.value),n=integer(nav.value);if(n<=0n||p<0n)return {status:'unavailable',reason:'INVALID_PRICE_OR_NAV',premiumPct:null};
  return {status:'valid',premiumPct:R(p-n,n).mul(R(100)).number()};
}

class ReferenceModel {
  #accounts; #instruments; #events; #observations; #decisions;
  // Diagnostics expose counts only, not unscoped private records.
  get eventCount(){return this.#events.length}
  get observationCount(){return this.#observations.length}
  get decisionCount(){return this.#decisions.length}
  constructor({accounts,instruments}){
    requireRule(accounts.length===new Set(accounts.map(a=>a.id)).size,'DUPLICATE_ACCOUNT');
    requireRule(instruments.length===new Set(instruments.map(a=>a.id)).size,'DUPLICATE_INSTRUMENT');
    this.#accounts=new Map(accounts.map(a=>[a.id,clone(a)]));this.#instruments=new Map(instruments.map(i=>[i.id,clone(i)]));
    this.#events=[];this.#observations=[];this.#decisions=[];
  }
  instrument(id){const i=this.#instruments.get(id);requireRule(i,'UNKNOWN_INSTRUMENT');return clone(i)}
  checkAccount(actor,id,write=false){
    const a=this.#accounts.get(id);requireRule(actor&&a&&a.tenant===actor.tenant&&Array.isArray(actor.accountIds)&&actor.accountIds.includes(id)&&(!write||actor.canWrite===true),'ACCESS_DENIED');
    return a;
  }
  scope(actor,ids){
    requireRule(Array.isArray(ids)&&ids.length>0,'EMPTY_SCOPE');
    const unique=[...new Set(ids)].sort();for(const id of unique)this.checkAccount(actor,id);
    return {tenant:actor.tenant,accountIds:unique,scopeId:JSON.stringify([actor.tenant,unique])};
  }
  checkScope(actor,s){requireRule(actor&&s&&s.tenant===actor.tenant,'ACCESS_DENIED');const v=this.scope(actor,s.accountIds);requireRule(v.scopeId===s.scopeId,'INVALID_SCOPE');return v}
  normalize(actor,x){
    requireRule(x&&typeof x.id==='string'&&x.id,'INVALID_EVENT_ID');
    requireRule(typeof x.externalRef==='string'&&x.externalRef,'MISSING_EXTERNAL_REF');
    this.checkAccount(actor,x.accountId,true);
    const e={id:x.id,tenant:actor.tenant,accountId:x.accountId,externalRef:x.externalRef,type:x.type,effectiveAt:time(x.effectiveAt),recordedAt:time(x.recordedAt),sequence:x.sequence??0};
    requireRule(e.recordedAt>=e.effectiveAt&&Number.isSafeInteger(e.sequence)&&e.sequence>=0,'INVALID_EVENT_TIMELINE');
    if(['deposit','withdraw','dividend','fee','transfer'].includes(e.type)){
      e.amount=positive(money(x.amount,x.unit),'INVALID_AMOUNT').toString();
      if(e.type==='transfer'){this.checkAccount(actor,x.toAccountId,true);requireRule(x.toAccountId!==x.accountId,'SELF_TRANSFER');e.toAccountId=x.toAccountId}
    }else if(['buy','sell'].includes(e.type)){
      this.instrument(x.instrumentId);e.instrumentId=x.instrumentId;e.qty=positive(x.qty,'INVALID_WHOLE_QUANTITY').toString();
      e.price=positive(money(x.price,x.unit),'INVALID_PRICE').toString();e.fee=nonnegative(money(x.fee??0,x.unit),'INVALID_FEE').toString();
    }else requireRule(false,'UNSUPPORTED_EVENT_TYPE');
    return e;
  }
  eventKey(e){return JSON.stringify([e.tenant,e.accountId,e.externalRef])}
  semantic(e){const {id,recordedAt,...rest}=e;return fingerprint(rest)}
  preview(actor,rows){
    requireRule(actor&&typeof actor.tenant==='string'&&actor.canWrite===true,'ACCESS_DENIED');
    requireRule(Array.isArray(rows)&&rows.length>0,'EMPTY_BATCH');
    const candidates=[],items=[],seen=new Map(this.#events.filter(e=>e.tenant===actor.tenant).map(e=>[this.eventKey(e),e])),ids=new Map(this.#events.filter(e=>e.tenant===actor.tenant).map(e=>[e.id,e]));
    for(let idx=0;idx<rows.length;idx++){
      try{
        const e=this.normalize(actor,rows[idx]);const prior=seen.get(this.eventKey(e));const byId=ids.get(e.id);
        if(prior||byId){
          if(prior&&this.semantic(prior)===this.semantic(e)&&(!byId||this.eventKey(byId)===this.eventKey(e)))items.push({row:idx+1,status:'duplicate'});
          else items.push({row:idx+1,status:'conflict',reason:'EVENT_ID_OR_EXTERNAL_REFERENCE_CONFLICT'});
        }else{candidates.push(e);seen.set(this.eventKey(e),e);ids.set(e.id,e);items.push({row:idx+1,status:'valid'})}
      }catch(err){items.push({row:idx+1,status:'error',reason:err.code??'INVALID_ROW'})}
    }
    const blocked=items.some(i=>i.status==='error'||i.status==='conflict');
    if(!blocked){try{this.rebuild([...this.#events.filter(e=>e.tenant===actor.tenant),...candidates])}catch(err){return {items,blocked:true,reason:err.code??'RECONCILIATION_FAILED',candidates:[]}}}
    return {items,blocked,candidates:blocked?[]:candidates};
  }
  commitBatch(actor,rows,{confirm=false}={}){
    if(!actor||actor.canWrite!==true)return {status:'rejected',items:[],reason:'ACCESS_DENIED',committed:0};
    const p=this.preview(actor,rows);
    if(!confirm)return {status:'preview',items:p.items,blocked:p.blocked,reason:p.reason??null,committed:0};
    if(p.blocked)return {status:'rejected',items:p.items,reason:p.reason??'ROW_VALIDATION_FAILED',committed:0};
    this.#events.push(...p.candidates.map(clone));
    return {status:'committed',items:p.items,committed:p.candidates.length};
  }
  rebuild(events){
    const states=new Map();
    const st=id=>{if(!states.has(id))states.set(id,{cash:0n,lots:new Map(),realized:R(0),income:0n,fees:0n});return states.get(id)};
    const sorted=[...events].sort((a,b)=>a.effectiveAt.localeCompare(b.effectiveAt)||a.sequence-b.sequence||a.id.localeCompare(b.id));
    for(const e of sorted){
      const s=st(e.accountId);
      switch(e.type){
        case 'deposit':s.cash+=integer(e.amount);break;
        case 'withdraw':s.cash-=integer(e.amount);break;
        case 'dividend':s.cash+=integer(e.amount);s.income+=integer(e.amount);break;
        case 'fee':s.cash-=integer(e.amount);s.fees+=integer(e.amount);break;
        case 'transfer':s.cash-=integer(e.amount);st(e.toAccountId).cash+=integer(e.amount);break;
        case 'buy':{
          const q=integer(e.qty),price=integer(e.price),fee=integer(e.fee),cost=q*price+fee;
          s.cash-=cost;s.fees+=fee;
          if(!s.lots.has(e.instrumentId))s.lots.set(e.instrumentId,[]);
          s.lots.get(e.instrumentId).push({qty:q,unitBasis:R(cost,q)});break;
        }
        case 'sell':{
          let q=integer(e.qty);const proceeds=q*integer(e.price)-integer(e.fee);let basis=R(0);
          const lots=s.lots.get(e.instrumentId)||[];
          for(const lot of lots){const take=q<lot.qty?q:lot.qty;basis=basis.add(lot.unitBasis.mul(R(take)));lot.qty-=take;q-=take;if(q===0n)break}
          requireRule(q===0n,'INSUFFICIENT_POSITION');
          s.cash+=proceeds;s.fees+=integer(e.fee);s.realized=s.realized.add(R(proceeds).sub(basis));break;
        }
        default:requireRule(false,'UNSUPPORTED_EVENT_TYPE');
      }
      requireRule(s.cash>=0n,'NEGATIVE_CASH_UNSUPPORTED');
    }
    return states;
  }
  ledger(actor,scope,{effectiveAt,knownAt=effectiveAt}){
    scope=this.checkScope(actor,scope);const asOf=time(effectiveAt),cutoff=time(knownAt);
    const events=this.#events.filter(e=>e.tenant===actor.tenant&&e.effectiveAt<=asOf&&e.recordedAt<=cutoff);
    const states=this.rebuild(events);
    let cash=0n,realized=R(0),income=0n,fees=0n;const positions=new Map(),accountBalances=[];
    for(const id of scope.accountIds){
      const s=states.get(id);if(!s){accountBalances.push({accountId:id,cash:'0'});continue}
      cash+=s.cash;realized=realized.add(s.realized);income+=s.income;fees+=s.fees;
      accountBalances.push({accountId:id,cash:String(s.cash)});
      for(const [iid,lots] of s.lots){const qty=lots.reduce((a,l)=>a+l.qty,0n);if(qty===0n)continue;const basis=sumR(lots.map(l=>l.unitBasis.mul(R(l.qty))));const old=positions.get(iid)||{qty:0n,basis:R(0)};positions.set(iid,{qty:old.qty+qty,basis:old.basis.add(basis)})}
    }
    return {scopeId:scope.scopeId,asOf,knownAt:cutoff,cash:String(cash),accountBalances,positions:[...positions].sort(([a],[b])=>a.localeCompare(b)).map(([instrumentId,x])=>({instrumentId,quantity:String(x.qty),basisIRR:x.basis.text()})),realizedIRR:realized.text(),incomeIRR:String(income),feesIRR:String(fees),method:'FIFO_CANDIDATE_WHOLE_QUANTITY'};
  }
  observe(row){
    requireRule(row&&typeof row.id==='string'&&row.id&&typeof row.sourceId==='string'&&row.sourceId,'MISSING_SOURCE_OR_ID');
    requireRule(row.rights==='synthetic-fixture'&&row.classification==='synthetic','SYNTHETIC_ONLY');
    this.instrument(row.instrumentId);
    requireRule(['price','nav','holdings'].includes(row.kind),'UNSUPPORTED_OBSERVATION');
    const o={id:row.id,sourceId:row.sourceId,rights:row.rights,classification:row.classification,instrumentId:row.instrumentId,shareClass:row.shareClass??null,kind:row.kind,effectiveAt:time(row.effectiveAt),publishedAt:time(row.publishedAt),retrievedAt:time(row.retrievedAt),quality:row.quality??'valid',correctionOf:row.correctionOf??null};
    requireRule(o.publishedAt<=o.retrievedAt,'INVALID_SOURCE_TIMELINE');requireRule(['valid','stale','invalid','conflict'].includes(o.quality),'INVALID_QUALITY');
    if(o.kind==='holdings'){
      requireRule(Array.isArray(row.holdings),'MISSING_HOLDINGS');
      const ids=new Set();let total=R(0);o.holdings=row.holdings.map(h=>{this.instrument(h.instrumentId);requireRule(!ids.has(h.instrumentId),'DUPLICATE_HOLDING');ids.add(h.instrumentId);const w=percent(h.weight);total=total.add(w);return {instrumentId:h.instrumentId,weight:String(h.weight)}});
      requireRule(total.n<=100n*total.d,'UNSUPPORTED_LEVERAGED_HOLDINGS');
    }else{o.unit='IRR';o.value=nonnegative(money(row.value,row.unit),'INVALID_OBSERVATION_VALUE').toString();if(o.kind==='price')requireRule(integer(o.value)>0n,'INVALID_PRICE')}
    const prev=this.#observations.find(x=>x.id===o.id);
    if(prev){requireRule(fingerprint(prev)===fingerprint(o),'VERSION_ID_CONFLICT');return {status:'duplicate',id:o.id}}
    const key=x=>JSON.stringify([x.sourceId,x.instrumentId,x.shareClass,x.kind,x.effectiveAt]);
    const same=this.#observations.filter(x=>key(x)===key(o));
    if(o.correctionOf){const previous=same.find(x=>x.id===o.correctionOf);requireRule(previous&&previous.retrievedAt<=o.retrievedAt&&previous.publishedAt<=o.publishedAt,'INVALID_CORRECTION_CHAIN');requireRule(!same.some(x=>x.correctionOf===previous.id),'CORRECTION_BRANCH_CONFLICT')}
    else requireRule(same.length===0,'CORRECTION_LINK_REQUIRED');
    this.#observations.push(clone(o));return {status:'recorded',id:o.id};
  }
  observation(instrumentId,kind,{asOf,knownAt=asOf,maxAgeMs=null,shareClass=undefined}){
    this.instrument(instrumentId);const effective=time(asOf),cutoff=time(knownAt);
    requireRule(maxAgeMs===null||Number.isSafeInteger(maxAgeMs)&&maxAgeMs>=0,'INVALID_FRESHNESS_POLICY');
    const eligible=this.#observations.filter(o=>o.instrumentId===instrumentId&&o.kind===kind&&(shareClass===undefined||o.shareClass===shareClass)&&o.effectiveAt<=effective&&o.publishedAt<=cutoff&&o.retrievedAt<=cutoff);
    if(!eligible.length)return {status:'missing',observation:null};
    const latest=eligible.sort((a,b)=>b.effectiveAt.localeCompare(a.effectiveAt)||b.retrievedAt.localeCompare(a.retrievedAt)||b.publishedAt.localeCompare(a.publishedAt));
    // Resolve correction chains by depth if the source timestamps tie.
    const depth=o=>{let n=0,x=o;while(x.correctionOf){n++;x=this.#observations.find(y=>y.id===x.correctionOf);if(!x)break}return n};
    latest.sort((a,b)=>b.effectiveAt.localeCompare(a.effectiveAt)||b.retrievedAt.localeCompare(a.retrievedAt)||b.publishedAt.localeCompare(a.publishedAt)||depth(b)-depth(a)||a.id.localeCompare(b.id));
    const o=latest[0];
    const peers=latest.filter(x=>x.effectiveAt===o.effectiveAt&&(x.sourceId!==o.sourceId||x.shareClass!==o.shareClass));
    if(peers.length)return {status:'conflict',observation:null};
    const status=o.quality!=='valid'?o.quality:maxAgeMs!==null&&Date.parse(effective)-Date.parse(o.effectiveAt)>maxAgeMs?'stale':'valid';
    return {status,observation:{...clone(o),quality:status}};
  }
  valuation(actor,scope,{effectiveAt,knownAt=effectiveAt,maxAgeMs=null}){
    const l=this.ledger(actor,scope,{effectiveAt,knownAt});
    let known=integer(l.cash);const positions=[],unknown=[];
    for(const p of l.positions){const q=this.observation(p.instrumentId,'price',{asOf:effectiveAt,knownAt,maxAgeMs});if(q.status!=='valid'){unknown.push({instrumentId:p.instrumentId,quantity:p.quantity,reason:q.status,sourceId:q.observation?.id??null});continue}
      const value=integer(p.quantity)*integer(q.observation.value);known+=value;positions.push({...p,valueIRR:String(value),sourceVersion:q.observation.id})}
    const complete=unknown.length===0,denom=known>0n?known:null;
    return {scopeId:l.scopeId,asOf:l.asOf,knownAt:l.knownAt,cashIRR:l.cash,knownValueIRR:String(known),totalValueIRR:complete?String(known):null,complete,weightDenominator:complete?'whole-scope':'known-value-only',positions:positions.map(p=>({...p,weightPct:denom===null?null:pct(integer(p.valueIRR),denom).number()})),cashWeightPct:denom===null?null:pct(integer(l.cash),denom).number(),unknown};
  }
  netExternalFlow(actor,scope,{start,end,knownAt=end}){
    scope=this.checkScope(actor,scope);const a=time(start),b=time(end),c=time(knownAt);requireRule(a<b,'INVALID_INTERVAL');const ids=new Set(scope.accountIds);let flow=0n;
    for(const e of this.#events.filter(e=>e.tenant===actor.tenant&&e.effectiveAt>a&&e.effectiveAt<=b&&e.recordedAt<=c)){
      if(e.type==='deposit'&&ids.has(e.accountId))flow+=integer(e.amount);
      if(e.type==='withdraw'&&ids.has(e.accountId))flow-=integer(e.amount);
      if(e.type==='transfer'){if(ids.has(e.accountId)&&!ids.has(e.toAccountId))flow-=integer(e.amount);if(!ids.has(e.accountId)&&ids.has(e.toAccountId))flow+=integer(e.amount)}
    }return String(flow);
  }
  performance(actor,scope,{start,end,knownAt=end,maxAgeMs=null}){
    requireRule(time(start)<time(end),'INVALID_INTERVAL');
    const a=this.valuation(actor,scope,{effectiveAt:start,knownAt,maxAgeMs}),b=this.valuation(actor,scope,{effectiveAt:end,knownAt,maxAgeMs}),flow=this.netExternalFlow(actor,scope,{start,end,knownAt});
    if(!a.complete||!b.complete)return {status:'unavailable',reason:'INCOMPLETE_VALUATION',profitIRR:null,externalFlowIRR:flow};
    return {status:'valid',scopeId:a.scopeId,startValueIRR:a.totalValueIRR,endValueIRR:b.totalValueIRR,externalFlowIRR:flow,profitIRR:String(integer(b.totalValueIRR)-integer(a.totalValueIRR)-integer(flow)),method:'VALUE_CHANGE_MINUS_EXTERNAL_FLOW'};
  }
  exposure(weights,target,{asOf,knownAt=asOf,maxAgeMs=null}){
    this.instrument(target);const seen=new Set(),ws=weights.map(w=>{this.instrument(w.instrumentId);requireRule(!seen.has(w.instrumentId),'DUPLICATE_INSTRUMENT');seen.add(w.instrumentId);return {id:w.instrumentId,w:percent(w.weight)}});
    return this.#computeExposure(ws,target,{asOf,knownAt,maxAgeMs,knownOtherPct:R(0)});
  }
  exposureFromScope(actor,scope,target,{effectiveAt,knownAt=effectiveAt,maxAgeMs=null}){
    this.instrument(target);const v=this.valuation(actor,scope,{effectiveAt,knownAt,maxAgeMs});
    if(!v.complete||integer(v.totalValueIRR)<=0n)return {scopeId:v.scopeId,status:'unavailable',reason:'INCOMPLETE_OR_ZERO_VALUATION',knownExposurePct:null,valuation:v};
    const denom=integer(v.totalValueIRR),ws=v.positions.map(p=>({id:p.instrumentId,w:pct(integer(p.valueIRR),denom)}));
    return {scopeId:v.scopeId,status:'valid',hypothetical:false,valuationSourceVersions:v.positions.map(p=>p.sourceVersion),...this.#computeExposure(ws,target,{asOf:effectiveAt,knownAt,maxAgeMs,knownOtherPct:pct(integer(v.cashIRR),denom)})};
  }
  #computeExposure(ws,target,{asOf,knownAt,maxAgeMs,knownOtherPct}){
    const total=sumR(ws.map(x=>x.w)).add(knownOtherPct);requireRule(total.n>0n&&total.n<=100n*total.d,'INVALID_WHOLE_WEIGHTS');
    let direct=R(0),indirect=R(0),unknown=R(100).sub(total);const paths=[],unknownPaths=[];
    const visit=(id,w,parents,versions)=>{
      if(w.n===0n)return;
      if(parents.includes(id)){unknown=unknown.add(w);unknownPaths.push({path:[...parents,id],weightPct:w.number(),reason:'CYCLE'});return}
      if(id===target){if(parents.length)indirect=indirect.add(w);else direct=direct.add(w);paths.push({path:[...parents,id],sourceVersions:versions,weightPct:w.number()});return}
      const inst=this.instrument(id);if(inst.kind!=='fund')return;
      const snap=this.observation(id,'holdings',{asOf,knownAt,maxAgeMs});
      if(snap.status!=='valid'){unknown=unknown.add(w);unknownPaths.push({path:[...parents,id],weightPct:w.number(),reason:snap.status});return}
      const holdings=snap.observation.holdings.map(h=>({id:h.instrumentId,w:percent(h.weight)}));
      const coverage=sumR(holdings.map(h=>h.w)),remaining=R(100).sub(coverage);
      if(remaining.n>0n){const u=w.mul(remaining).div(R(100));unknown=unknown.add(u);unknownPaths.push({path:[...parents,id],weightPct:u.number(),reason:'PARTIAL_DISCLOSURE'})}
      for(const h of holdings)visit(h.id,w.mul(h.w).div(R(100)),[...parents,id],[...versions,snap.observation.id]);
    };
    for(const w of ws)visit(w.id,w.w,[],[]);
    if(total.n<100n*total.d)unknownPaths.push({path:[],weightPct:R(100).sub(total).number(),reason:'UNSPECIFIED_PORTFOLIO_WEIGHT'});
    return {target,asOf:time(asOf),knownAt:time(knownAt),directPct:direct.number(),indirectPct:indirect.number(),knownExposurePct:direct.add(indirect).number(),unknownWeightPct:unknown.number(),complete:unknown.n===0n,paths,unknownPaths,method:'UNLEVERED_DIRECT_MULTIPLICATIVE'};
  }
  recordDecision(actor,scope,{id,choice,evidence,at,profileVersion}){
    scope=this.checkScope(actor,scope);requireRule(actor.canWrite===true,'ACCESS_DENIED');requireRule(typeof id==='string'&&id&&!this.#decisions.some(d=>d.tenant===actor.tenant&&d.id===id),'DUPLICATE_DECISION');
    requireRule(['review','no-action'].includes(choice)&&evidence&&typeof profileVersion==='string','INVALID_DECISION');
    // This first slice stores an immutable copy of synthetic evidence; it does not authenticate source IDs.
    requireRule(!evidence.scopeId||evidence.scopeId===scope.scopeId,'EVIDENCE_SCOPE_MISMATCH');
    const d={tenant:actor.tenant,id,scopeId:scope.scopeId,accountIds:scope.accountIds,choice,at:time(at),profileVersion,evidence:clone(evidence),hypothetical:evidence.hypothetical!==false};
    this.#decisions.push(clone(d));return clone(d);
  }
  readDecision(actor,id){
    requireRule(actor&&typeof actor.tenant==='string','ACCESS_DENIED');const d=this.#decisions.find(x=>x.tenant===actor.tenant&&x.id===id);requireRule(d,'ACCESS_DENIED');for(const a of d.accountIds)this.checkAccount(actor,a);return clone(d);
  }
}
module.exports={ReferenceModel,money,guestAnalysis,twr,premium};
