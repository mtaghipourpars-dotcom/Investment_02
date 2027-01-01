// IFRM v1.0 research projection. Does not value holdings or produce target weights.
// Monetary calculations consume the canonical facade's integer IRR results.
export const MODE='SYNTHETIC_FIXTURES_ONLY';
export const POLICY='IFRM-FIT-RESEARCH-1';
const safe=v=>Number.isSafeInteger(v)&&v>=0;
const big=v=>{if(!safe(v))throw Error('invalid IRR');return BigInt(v)};
const add=xs=>xs.reduce((a,b)=>a+b,0n);
const div=(a,b)=>b>0n?Number(a*10000n/b)/100:null;
export function integerInput(raw,max=Number.MAX_SAFE_INTEGER){
 const s=String(raw).trim().replace(/[۰-۹]/g,c=>String('۰۱۲۳۴۵۶۷۸۹'.indexOf(c))).replace(/[٠-٩]/g,c=>String('٠١٢٣٤٥٦٧٨٩'.indexOf(c)));
 if(s==='')return null;if(!/^\d+$/.test(s)||!safe(Number(s))||Number(s)>max)throw Error('invalid input');return Number(s);
}
export function tomanInput(raw){const v=integerInput(raw,Math.floor(Number.MAX_SAFE_INTEGER/10));return v===null?null:v*10}
export function halfEven(n,d){if(n<0n)return -halfEven(-n,d);if(d<=0n)throw Error('denominator');const q=n/d,r=n%d;return q+(r*2n>d||(r*2n===d&&q%2n===1n)?1n:0n)}
const cashTypes=new Set(['cash','deposit','deposit_short','deposit_long']);
const goldTypes=new Set(['gold','coin','coin_half','coin_quarter','coin_bahar','etf_gold']);
const fxTypes=new Set(['usd','eur','usdt']);
const equityTypes=new Set(['equity_sample','etf_equity']);
export function group(t){return cashTypes.has(t)||['etf_fixed','fund_fixed'].includes(t)?'fixed':goldTypes.has(t)?'gold':fxTypes.has(t)?'fx':equityTypes.has(t)||t==='etf_leveraged'?'equity':'other'}
export const referencePatterns=Object.freeze([[70,15,15,0],[50,25,15,10],[30,30,15,25],[15,30,15,40],[5,25,10,60]].map(x=>Object.freeze(x)));
export function fixtureMetadata(holdings){
 // This is explicitly selected fictional ownership, not an inference from a real asset.
 return Object.assign(Object.create(null),Object.fromEntries(holdings.map(h=>[h.holding_id,{ownership:'owned',purpose:['property','vehicle'].includes(h.asset_type)?'consumptive':'investable',restriction:'free',availableMonth:h.asset_type==='cash'||h.asset_type==='deposit'?0:null,proceeds:h.asset_type==='cash'||h.asset_type==='deposit'?h.value_irr:null}])));
}
export function waterfall(obligations,resources,complete){
 if(obligations===null)return {state:'UNKNOWN',steps:[]};
 if(!Array.isArray(obligations)||!Array.isArray(resources))throw Error('invalid schedule');
 const ins=resources.map(r=>({month:r.month,amount:big(r.amount)}));
 if([...ins,...obligations].some(r=>!Number.isInteger(r.month)||r.month<0||r.month>120))throw Error('invalid month');
 const outs=obligations.map(r=>({month:r.month,amount:big(r.amount)})).sort((a,b)=>a.month-b.month);
 let need=0n,first=null;
 const steps=[...new Set(outs.map(o=>o.month))].map(month=>{need+=add(outs.filter(o=>o.month===month).map(o=>o.amount));const available=add(ins.filter(i=>i.month<=month).map(i=>i.amount)),gap=need>available?need-available:0n;if(gap>0n&&first===null)first=month;return {month,need,available,gap,coverage:need===0n?null:Math.min(100,div(available,need))}});
 return {state:need===0n?'NOT_APPLICABLE':first!==null?(complete?'GAP':'OBSERVED_GAP'):complete?'COVERED':'PARTIAL',steps,first};
}
export function evaluateFit(summary,metadata,profile){
 const blocked={state:'BLOCKED_BY_GATE',reason:'G08/G09 and qualified data remain open'};
 if(!summary||summary.mode!==MODE||!Array.isArray(summary.portfolio?.holdings))return {state:'NO_RESULT_MISSING_DATA',target:blocked};
 const rows=summary.portfolio.holdings.map(h=>{
   const f=h.financial_truth;
   if(!f)return {h,m:Object.hasOwn(metadata,h.holding_id)?metadata[h.holding_id]:{}};
   const d=f.details,e=f.envelope;
   return {h,m:{ownership:d.ownership==='PERSONAL'||d.ownership==='SHARED'?'owned':d.ownership==='FIDUCIARY'?'fiduciary':'unknown',
     shareBp:d.share_bps??0,purpose:d.purpose.toLowerCase(),restriction:d.encumbrance==='LOCKED'?'restricted':d.encumbrance==='FREE'?'free':'unknown',
     availableMonth:null,proceeds:null,authoritativeEnvelope:e}};
 });
 const known=rows.filter(({h})=>safe(h.value_irr));
 const values=known.map(({h})=>big(h.value_irr));const knownTotal=add(values);
 const uncertain=known.filter(({h})=>['ESTIMATE','STALE_ESTIMATE'].includes(h.coverage));
 const buckets={investable:0n,consumptive:0n,restricted:0n,unclassified:0n,excluded:0n};
 let unknownOwned=false,unknownInvestable=false,ownedKnown=0n,ownedEquity=0n;const eligible=[];
 for(const {h,m} of rows){
   let v=safe(h.value_irr)?big(h.value_irr):null;
   if(m.ownership==='fiduciary'){if(v!==null)buckets.excluded+=v;continue}
   if(m.ownership!=='owned'){unknownOwned=true;unknownInvestable=true;if(v!==null)buckets.unclassified+=v;continue}
   const share=m.shareBp??10000;
   if(!Number.isInteger(share)||share<1||share>10000){unknownOwned=true;unknownInvestable=true;if(v!==null)buckets.unclassified+=v;continue}
   if(v!==null){const personal=halfEven(v*BigInt(share),10000n);buckets.excluded+=v-personal;v=personal;ownedKnown+=v;if(group(h.asset_type)==='equity')ownedEquity+=v}
   if(v===null){unknownOwned=true;if(m.purpose!=='consumptive'&&m.restriction!=='restricted')unknownInvestable=true;continue}
   if(m.purpose==='consumptive')buckets.consumptive+=v;
   else if(m.restriction==='restricted'||m.purpose==='restricted')buckets.restricted+=v;
   else if(m.purpose==='investable'&&m.restriction==='free'){buckets.investable+=v;eligible.push({h,m,v})}
   else {buckets.unclassified+=v;unknownInvestable=true}
 }

 const netWorth=unknownOwned||!safe(profile.debt)?null:ownedKnown-big(profile.debt);
 const qualityOK=['FRESH','CLOSED'].includes(summary.state);
 const usable=({h})=>['KNOWN','RECORDED'].includes(h.coverage);
 const resources=eligible.filter(x=>usable(x)&&safe(x.m.proceeds)&&Number.isInteger(x.m.availableMonth)&&x.m.availableMonth>=0&&x.m.availableMonth<=120&&big(x.m.proceeds)<=x.v).map(x=>({amount:x.m.proceeds,month:x.m.availableMonth}));
 const liquid=waterfall(profile.obligations??null,resources,qualityOK&&!unknownInvestable&&resources.length===eligible.length);
 const exposure={fixed:0n,gold:0n,fx:0n,equity:0n,other:0n};
 const hasReservations=eligible.some(x=>x.m.authoritativeEnvelope?.allocations?.length);
 // No target identity mapping between legacy profile obligations and ledger
 // reservations. Report incomplete, not a second allocation of the same money.
 const availableForGoal=eligible.reduce((t,x)=>t+(x.m.authoritativeEnvelope?(safe(x.m.authoritativeEnvelope.free_irr)?big(x.m.authoritativeEnvelope.free_irr):0n):x.v),0n);
 const declaredObligations=Array.isArray(profile.obligations)?add(profile.obligations.map(o=>big(o.amount))):0n;
 const goalFree=availableForGoal>declaredObligations?availableForGoal-declaredObligations:0n;
 const goalFreeKnown=!profile.emergencyReserve&&!(hasReservations&&declaredObligations>0n)&&eligible.every(x=>!x.m.authoritativeEnvelope||safe(x.m.authoritativeEnvelope.free_irr));
 for(const x of eligible)exposure[group(x.h.asset_type)]+=x.v;
 const shocks={gold:-20,fx:-15,equity:-18};
 // Bank balances only: fixed-income securities and funds may have non-linear/unknown payoff.
 const stressComplete=qualityOK&&!unknownInvestable&&eligible.length>0&&eligible.every(x=>usable(x)&&(cashTypes.has(x.h.asset_type)||goldTypes.has(x.h.asset_type)&&x.h.asset_type!=='etf_gold'||fxTypes.has(x.h.asset_type)||x.h.asset_type==='equity_sample'));
 let stress={state:'UNKNOWN',reason:'مواجهه یا نرخ کافی برای جمع سناریو موجود نیست.'};
 if(stressComplete&&buckets.investable>0n){
   const delta=halfEven(add(eligible.map(x=>x.v*BigInt(shocks[group(x.h.asset_type)]??0))),100n),loss=delta<0n?-delta:0n;
   const budget=safe(profile.capacity)&&profile.capacity<=100?halfEven(buckets.investable*BigInt(profile.capacity),100n):null;
   const rialLag=halfEven(add(eligible.filter(x=>cashTypes.has(x.h.asset_type)).map(x=>x.v))*30n,130n);
   stress={state:budget===null?'BUDGET_UNKNOWN':loss>budget?'GAP':'WITHIN_SCENARIO',delta,loss,budget,lossPct:div(loss,buckets.investable),rialLag,reason:'سناریوی ناخالص فرضی؛ بدون هزینه، نه پیش‌بینی یا ارزیابی قطعی ریسک.'}
 }
 let goal=null;
 if(qualityOK&&eligible.length>0&&!unknownInvestable&&goalFreeKnown&&eligible.every(usable)&&safe(profile.goalAmount)&&profile.goalAmount>0){
   const rate=profile.goalUnit==='toman'?10:summary.market?.items?.find(i=>i.asset_type===profile.goalUnit&&['FRESH','CLOSED'].includes(i.status))?.rate_irr;
   if(safe(rate)&&rate>0){const denominator=big(profile.goalAmount)*big(rate);goal={unit:profile.goalUnit,basis:profile.obligations==null?'GROSS_BEFORE_UNDECLARED_OBLIGATIONS':'AFTER_DECLARED_OBLIGATIONS_AND_KNOWN_RESERVATIONS',percent:div(goalFree,denominator),equivalent:Number(halfEven(goalFree*100n,big(rate)))/100,target:profile.goalAmount};}
 }
 const gaps=[];
 if(unknownInvestable||eligible.length===0)gaps.push('OWNERSHIP_OR_SCOPE');
 if(!qualityOK||eligible.some(x=>!usable(x)))gaps.push('MARKET_QUALITY');
 if(!safe(profile.capacity)||profile.capacity>100)gaps.push('CAPACITY');
 if(!safe(profile.debt))gaps.push('DEBT');
 if(profile.obligations==null)gaps.push('OBLIGATIONS');
 if(!goal)gaps.push('GOAL');
 if(!profile.horizon)gaps.push('HORIZON');
 if(!profile.access||profile.access==='ندارم')gaps.push('ACCESS');
 if(!profile.tolerance)gaps.push('TOLERANCE');
 if(!profile.knowledge||profile.knowledge==='تازه شروع کرده‌ام'&&rows.some(x=>x.h.asset_type==='etf_leveraged'))gaps.push('KNOWLEDGE');
 if(!profile.behavior)gaps.push('BEHAVIOR');
 if(!profile.income||profile.income==='درآمد یا ذخیره نامطمئن')gaps.push('INCOME_CAPACITY_UNCERTAIN');
 if(hasReservations)gaps.push('RESERVATION_TARGET_RECONCILIATION');
 if(stress.state==='UNKNOWN')gaps.push('STRESS_UNMODELED');
 const readiness={state:gaps.length?'INPUTS_INCOMPLETE':'DESCRIPTIVE_INPUTS_PRESENT',gaps,productionGate:'BLOCKED_BY_GATE'};
 return {state:'DESCRIPTIVE_RESEARCH',emergencyReserve:profile.emergencyReserve?{state:'LEDGER_ALLOCATION_REQUIRED',requiredIrr:big(profile.emergencyReserve.months)*big(profile.emergencyReserve.monthlyEssentialExpenseIrr)}:null,goalDueDate:profile.goalDueDate??null,target:blocked,readiness,buckets,ownedKnown,netWorth,unknownOwned,unknownInvestable,knownCount:known.length,totalCount:rows.length,knownTotal,uncertainShare:div(add(uncertain.map(({h})=>big(h.value_irr))),knownTotal),exposure,liquid,stress,goal,qualityOK,allOwnedRisk:summary.risk?.dual_ring??{knownOwned:ownedKnown,equityExposure:div(ownedEquity,ownedKnown),unknownOwned,restricted:buckets.restricted,lossProbability:null}};
}
export function outlook({initial,monthly,years,rates,weights,inflation}){
 if(!safe(initial)||!safe(monthly)||!Number.isInteger(years)||years<1||years>10||!Array.isArray(rates)||rates.length!==4||rates.some(x=>!Number.isFinite(x)||x< -50||x>100)||!referencePatterns.includes(weights)||!Number.isFinite(inflation)||inflation<0||inflation>100)throw Error('invalid scenario');
 const annual=rates.reduce((s,r,i)=>s+r*weights[i]/100,0);
 const paths=[Math.max(-50,annual-10),annual,Math.min(100,annual+10)].map(a=>{
   let v=initial;const monthlyRate=(1+a/100)**(1/12)-1,points=[{nominal:v,real:v}];
   for(let m=1;m<=years*12;m++){v=v*(1+monthlyRate)+monthly;if(m%12===0)points.push({nominal:v,real:v/(1+inflation/100)**(m/12)})}
   return {annual:a,points};
 });return {paths,contributed:initial+monthly*12*years};
}
