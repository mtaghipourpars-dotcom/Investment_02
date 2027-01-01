// IFRM profile + audit contract: versioned self-reported fictional inputs only.
import {MODE,POLICY,evaluateFit,halfEven} from './fit-model.mjs';
const fail=()=>{throw Error('invalid assessment')};
const exact=(o,ks)=>{if(!o||Object.getPrototypeOf(o)!==Object.prototype||Object.keys(o).sort().join('|')!==ks.split('|').sort().join('|'))fail()};
const int=(x,max=Number.MAX_SAFE_INTEGER)=>Number.isSafeInteger(x)&&x>=0&&x<=max;
const nullable=(x,p)=>x===null||p(x);
const one=(x,v)=>v.includes(x);
const states=['FRESH','STALE','CLOSED','ANOMALY','MISSING','MANUAL'];
const types=['cash','deposit','deposit_short','deposit_long','gold','coin','coin_half','coin_quarter','coin_bahar','usd','eur','usdt','property','vehicle','equity_sample','etf_fixed','etf_gold','etf_equity','etf_leveraged','fund_fixed','fund_mixed'];
const iso=x=>typeof x==='string'&&/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d{1,3})?Z$/.test(x)&&Number.isFinite(Date.parse(x));
const allowed={horizon:['','short','medium','long'],access:['','دارم','ندارم'],goalUnit:['','toman','usd','gold'],tolerance:['','نگران می‌شوم و نیاز به بررسی دارم','می‌توانم صبر کنم','به شرایط و دلیل افت بستگی دارد'],knowledge:['','تازه شروع کرده‌ام','مفاهیم پایه را می‌دانم','تجربه بررسی گزارش‌ها دارم'],behavior:['','روزانه','هفتگی یا ماهانه','در صورت نیاز'],income:['','درآمد یا ذخیره نامطمئن','تا حدی پایدار','پایدار با ذخیره اضطراری']};
export const ASSESSMENT_VERSION='1.0.0';
export const emptyProfile=()=>({horizon:'',obligations:null,access:'',goalUnit:'',goalAmount:null,debt:null,capacity:null,tolerance:'',knowledge:'',behavior:'',income:'',goalDueDate:null,emergencyReserve:null});
export function validateProfile(p){
 exact(p,'horizon|obligations|access|goalUnit|goalAmount|debt|capacity|tolerance|knowledge|behavior|income'+(Object.hasOwn(p,'goalDueDate')?'|goalDueDate':'')+(Object.hasOwn(p,'emergencyReserve')?'|emergencyReserve':''));
 if(p.goalDueDate!=null&&(typeof p.goalDueDate!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(p.goalDueDate)||!Number.isFinite(Date.parse(p.goalDueDate))||new Date(p.goalDueDate).toISOString().slice(0,10)!==p.goalDueDate))fail();
 if(p.emergencyReserve!=null){const r=p.emergencyReserve;exact(r,'months|monthlyEssentialExpenseIrr');if(!int(r.months,24)||!r.months||!int(r.monthlyEssentialExpenseIrr)||!r.monthlyEssentialExpenseIrr||!int(r.months*r.monthlyEssentialExpenseIrr))fail()}
 for(const [k,v] of Object.entries(allowed))if(!one(p[k],v))fail();
 if(!nullable(p.debt,x=>int(x)&&x%10===0)||!nullable(p.capacity,x=>int(x,100))||!nullable(p.goalAmount,x=>int(x)&&x>0)||(p.goalUnit==='')!==(p.goalAmount===null))fail();
 if(p.obligations!==null){if(!Array.isArray(p.obligations)||p.obligations.length>12)fail();for(const o of p.obligations){exact(o,'amount|month');if(!int(o.amount)||o.amount===0||o.amount%10!==0||!int(o.month,120))fail()}}
 return p;
}
export function profileDimensions(p){
 validateProfile(p);
 return {capacity:p.capacity===null?'UNKNOWN':String(p.capacity),tolerance:p.tolerance||'UNKNOWN',knowledge:p.knowledge||'UNKNOWN',behavior:p.behavior||'UNKNOWN',access:p.access||'UNKNOWN',horizon:p.horizon||'UNKNOWN',obligations:p.obligations===null?'UNKNOWN':p.obligations.length?'DECLARED':'NONE',goal:p.goalUnit||'UNKNOWN',income:p.income||'UNKNOWN'};
}
export function personalLimit(h,m){
 if(m.ownership!=='owned'||!int(h.value_irr))return null;
 const bp=m.shareBp??10000;if(!int(bp,10000)||!bp)return null;
 return Number(halfEven(BigInt(h.value_irr)*BigInt(bp),10000n));
}
function metaRow(h,m={}){
 const r={ownership:m.ownership??'',purpose:m.purpose??'',restriction:m.restriction??'',shareBp:m.shareBp??10000,availableMonth:m.availableMonth??null,proceeds:m.proceeds??null};
 validateMeta(h,r);return r;
}
function validateMeta(h,m){
 exact(m,'ownership|purpose|restriction|shareBp|availableMonth|proceeds');
 if(!one(m.ownership,['','owned','fiduciary'])||!one(m.purpose,['','investable','consumptive','restricted'])||!one(m.restriction,['','free','restricted'])||!int(m.shareBp,10000)||!m.shareBp||m.ownership!=='owned'&&m.shareBp!==10000||!nullable(m.availableMonth,x=>int(x,120))||!nullable(m.proceeds,int)||(m.availableMonth===null)!==(m.proceeds===null))fail();
 if(m.proceeds!==null&&(personalLimit(h,m)===null||m.proceeds>personalLimit(h,m)))fail();
}
// Freeze only the minimum fields needed to reproduce the descriptive fit. No raw
// provider receipt, free-text PII, passphrase or browser storage ID goes here.
export function captureAssessment(summary,metadata,profile){
 if(!summary||summary.mode!==MODE)fail();
 const holdings=summary.portfolio.holdings.map(h=>({holding_id:h.holding_id,asset_type:h.asset_type,quantity:h.quantity??null,value_irr:h.value_irr,coverage:h.coverage,status:h.status,as_of:h.as_of??null,
 ...(h.financial_truth?{financial_truth:{details:{ownership:h.financial_truth.details.ownership,share_bps:h.financial_truth.details.share_bps,purpose:h.financial_truth.details.purpose,encumbrance:h.financial_truth.details.encumbrance},envelope:{free_irr:h.financial_truth.envelope.free_irr,allocations:h.financial_truth.envelope.allocations.map(()=>true)}}}:{})}));
 const items=(summary.market.items??[]).filter(i=>['usd','gold'].includes(i.asset_type)).map(i=>({asset_type:i.asset_type,rate_irr:i.rate_irr,status:i.status,as_of:i.as_of??null}));
 const a={version:ASSESSMENT_VERSION,policy:POLICY,consent:'SYNTHETIC_LOCAL_HISTORY',profile:structuredClone(profile),metadata:holdings.map(h=>({id:h.holding_id,...metaRow(h,metadata[h.holding_id])})),summary:{mode:MODE,state:summary.state,portfolio:{as_of:summary.portfolio.as_of,holdings},market:{items}}};
 validateAssessment(a);return a;
}
export function validateAssessment(a){
 exact(a,'version|policy|consent|profile|metadata|summary');if(a.version!==ASSESSMENT_VERSION||a.policy!==POLICY||a.consent!=='SYNTHETIC_LOCAL_HISTORY')fail();validateProfile(a.profile);
 const s=a.summary;exact(s,'mode|state|portfolio|market');if(s.mode!==MODE||!one(s.state,states))fail();exact(s.portfolio,'as_of|holdings');exact(s.market,'items');
 const hs=s.portfolio.holdings;if(!iso(s.portfolio.as_of)||!Array.isArray(hs)||hs.length>100||!Array.isArray(a.metadata)||a.metadata.length!==hs.length||!Array.isArray(s.market.items)||s.market.items.length!==2)fail();const seen=new Set();let total=0n;
 for(const [i,h] of hs.entries()){
  exact(h,'holding_id|asset_type|quantity|value_irr|coverage|status|as_of'+(Object.hasOwn(h,'financial_truth')?'|financial_truth':''));
  if(h.financial_truth){
   const f=h.financial_truth;exact(f,'details|envelope');const d=f.details,e=f.envelope;
   exact(d,'ownership|share_bps|purpose|encumbrance');exact(e,'free_irr|allocations');
   if(!one(d.ownership,['PERSONAL','SHARED','FIDUCIARY','UNKNOWN'])||!nullable(d.share_bps,x=>int(x,10000))||!one(d.purpose,['INVESTABLE','CONSUMPTIVE','UNKNOWN'])||!one(d.encumbrance,['FREE','LOCKED','UNKNOWN'])||!nullable(e.free_irr,int)||!Array.isArray(e.allocations)||e.allocations.length>500||!e.allocations.every(x=>x===true))fail();
   if(e.free_irr!==null&&(!int(h.value_irr)||!int(d.share_bps,10000)||!['PERSONAL','SHARED'].includes(d.ownership)||d.encumbrance!=='FREE'||d.purpose!=='INVESTABLE'||BigInt(e.free_irr)*10000n>BigInt(h.value_irr)*BigInt(d.share_bps)))fail();
  }
  if(typeof h.holding_id!=='string'||! /^(?:dep|gold|usd|entry-[1-9][0-9]{0,8}(?::[A-Za-z0-9][A-Za-z0-9._:-]{0,79})?|demo-[a-z_]{1,30})$/.test(h.holding_id)||seen.has(h.holding_id)||!one(h.asset_type,types)||!nullable(h.quantity,x=>typeof x==='string'&&/^(0|[1-9][0-9]{0,17})(\.[0-9]{1,12})?$/.test(x))||!nullable(h.value_irr,int)||!one(h.coverage,['KNOWN','RECORDED','ESTIMATE','STALE_ESTIMATE','UNKNOWN'])||!one(h.status,[...states,'RECORDED'])||!nullable(h.as_of,iso)||(h.value_irr===null)!==(h.coverage==='UNKNOWN')||(h.value_irr!==null&&h.as_of===null)||(h.as_of&&Date.parse(h.as_of)>Date.parse(s.portfolio.as_of)))fail();
  const compatibility={FRESH:['KNOWN'],CLOSED:['KNOWN'],STALE:['STALE_ESTIMATE','UNKNOWN'],ANOMALY:['STALE_ESTIMATE','UNKNOWN'],MISSING:['UNKNOWN'],MANUAL:['ESTIMATE','UNKNOWN'],RECORDED:['RECORDED']};
  const manual=['cash','deposit','deposit_short','deposit_long','property','vehicle'].includes(h.asset_type);
  if(h.status==='FRESH'&&Date.parse(s.portfolio.as_of)-Date.parse(h.as_of)>259200000)fail();
  if(!compatibility[h.status].includes(h.coverage)||(manual!==(h.quantity===null)))fail();
  seen.add(h.holding_id);total+=BigInt(h.value_irr??0);const m=a.metadata[i];if(!m||m.id!==h.holding_id)fail();const {id,...rest}=m;validateMeta(h,rest);
 }if(total>BigInt(Number.MAX_SAFE_INTEGER))fail();
 const mseen=new Set();for(const m of s.market.items){exact(m,'asset_type|rate_irr|status|as_of');if(!one(m.asset_type,['usd','gold'])||mseen.has(m.asset_type)||!one(m.status,states)||!nullable(m.rate_irr,x=>int(x)&&x>0)||!nullable(m.as_of,iso)||(m.rate_irr===null)!==(m.as_of===null)||(m.rate_irr!==null&&!one(m.status,['FRESH','CLOSED','STALE']))||(m.as_of&&Date.parse(m.as_of)>Date.parse(s.portfolio.as_of)))fail();if(m.status==='FRESH'&&(m.rate_irr===null||Date.parse(s.portfolio.as_of)-Date.parse(m.as_of)>259200000))fail();mseen.add(m.asset_type)}
 return a;
}
export function replayAssessment(a){validateAssessment(a);return evaluateFit(a.summary,Object.fromEntries(a.metadata.map(({id,...m})=>[id,m])),a.profile)}
