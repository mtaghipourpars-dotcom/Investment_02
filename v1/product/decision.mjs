// Integrated decision intelligence: deterministic, explicitly synthetic observations.
// No network, real-market estimates, recommendations, execution or order capability.
import {createHash} from 'node:crypto';
import {HttpError,OPTIONS,DEFAULT_PROFILE} from '../../platform/app/profile.mjs';
import {SYMBOLS} from '../data/portfolio-domain.mjs';

export const DECISION_RULE_VERSION='decision-engine-1';
const VERSION={initial:{asOf:'2026-12-28T09:00:00Z',knownAt:'2026-12-28T09:04:00Z',status:'fixture-valid'},corrected:{asOf:'2026-12-28T09:00:00Z',knownAt:'2026-12-29T09:05:00Z',status:'fixture-corrected'},stale:{asOf:'2026-12-28T09:00:00Z',knownAt:'2026-12-29T09:05:00Z',status:'fixture-stale'}};
const rows=[
 {id:'EQ-DEMO',name:'سهم نمونه',group:'equity',price:[SYMBOLS['EQ-DEMO'].initial,SYMBOLS['EQ-DEMO'].corrected],nav:null,ret:[810,850],dd:1200,day:[250,250],liq:'normal',comp:null,trend:[100,102,99,104,101,108,108.1]},
 {id:'GOLD-DEMO',name:'صندوق طلای نمونه',group:'gold',price:[SYMBOLS['GOLD-DEMO'].initial,SYMBOLS['GOLD-DEMO'].corrected],nav:[29000,29500],ret:[1200,1180],dd:650,day:[180,180],liq:'normal',comp:{'GOLD-BULLION':97,'CASH':3},trend:[100,101,103,105,110,109,112]},
 {id:'FIXED-DEMO',name:'صندوق درآمد ثابت نمونه',group:'fixed-income',price:[SYMBOLS['FIXED-DEMO'].initial,SYMBOLS['FIXED-DEMO'].corrected],nav:[10000,10100],ret:[590,600],dd:30,day:[8,8],liq:'normal',comp:{'FIXED-DEMO':98,'CASH':2},trend:[100,101,102,103,104,105,105.9]},
 {id:'LEV-DEMO',name:'صندوق اهرمی نمونه',group:'leveraged',price:[13200,13200],nav:[12000,12100],ret:[1700,1600],dd:2800,day:[-420,-420],liq:'limited',comp:null,trend:[100,95,108,101,113,128,117]},
 {id:'F-A',name:'صندوق سهامی نمونه الف',group:'equity',price:[10500,10500],nav:[10000,10100],ret:[800,700],dd:900,day:[160,160],liq:'normal',comp:{'EQ-DEMO':20,'OTHER_EQUITY':75,'CASH':5},correctedComp:{'EQ-DEMO':15,'OTHER_EQUITY':80,'CASH':5},trend:[100,102,101,104,106,108,108]},
 {id:'F-B',name:'صندوق سهامی نمونه ب',group:'equity',price:[9800,9800],nav:[10000,10000],ret:[null,null],dd:600,day:[null,null],liq:'unknown',comp:null,trend:[]}
];
const knownIds=new Set(rows.map(r=>r.id));
const SHOCKS={
 inflation:{label:'شوک تورمی',changes:{equity:600,gold:1200,'fixed-income':-150,leveraged:1000,cash:0}},
 'equity-crash':{label:'افت بازار سهام',changes:{equity:-1500,gold:300,'fixed-income':0,leveraged:-3000,cash:0}},
 'fx-calming':{label:'کاهش فشار ارزی',changes:{equity:400,gold:-1200,'fixed-income':100,leveraged:500,cash:0}}
};
const valid=(ok,code='INVALID_DECISION_REQUEST')=>{if(!ok)throw new HttpError(400,code)};
const object=x=>x!==null&&typeof x==='object'&&!Array.isArray(x);
const exact=(x,keys)=>object(x)&&Object.keys(x).length===keys.length&&keys.every(k=>Object.hasOwn(x,k));
const isInt=(x,min,max)=>Number.isSafeInteger(x)&&x>=min&&x<=max;
const safe=x=>{const n=Number(x);if(!Number.isSafeInteger(n))throw new HttpError(400,'UNSAFE_DECISION_VALUE');return n};
const sum=(list,fn)=>safe(list.reduce((acc,r)=>acc+BigInt(fn(r)),0n));
const bp=(value,total)=>total>0?safe(BigInt(value)*10000n/BigInt(total)):null;
const copy=x=>JSON.parse(JSON.stringify(x));
const unique=arr=>new Set(arr).size===arr.length;
const sign=x=>x===null?'unknown':x>0?'advancing':x<0?'declining':'unchanged';

export function parseDecisionRequest(request={}){
 const allowed=['sourceVersion','targetId','minReturnBP','maxDrawdownBP','maxPremiumBP','shock','hypotheticalWeights','accountIds','exitFractionBP'];
 valid(object(request)&&Object.keys(request).every(k=>allowed.includes(k)));
 const r={sourceVersion:'initial',targetId:'EQ-DEMO',minReturnBP:0,maxDrawdownBP:2500,maxPremiumBP:1000,shock:'equity-crash',exitFractionBP:2500,hypotheticalWeights:null,accountIds:['A','B'],...request};
 valid(Object.hasOwn(VERSION,r.sourceVersion)&&knownIds.has(r.targetId)&&Object.hasOwn(SHOCKS,r.shock));
 valid(isInt(r.minReturnBP,-10000,50000)&&isInt(r.maxDrawdownBP,0,10000)&&isInt(r.maxPremiumBP,-10000,50000)&&isInt(r.exitFractionBP,0,10000));
 valid(Array.isArray(r.accountIds)&&r.accountIds.length>0&&r.accountIds.length<=2&&unique(r.accountIds)&&r.accountIds.every(x=>['A','B'].includes(x)));
 if(r.hypotheticalWeights!==null){
  valid(Array.isArray(r.hypotheticalWeights)&&r.hypotheticalWeights.length>0&&r.hypotheticalWeights.length<=rows.length+1&&r.hypotheticalWeights.every(w=>exact(w,['id','weightBP'])&&(knownIds.has(w.id)||w.id==='CASH')&&isInt(w.weightBP,0,10000))&&unique(r.hypotheticalWeights.map(w=>w.id))&&sum(r.hypotheticalWeights,w=>w.weightBP)<=10000);
 }
 return copy(r);
}

export function decisionMarket(sourceVersion='initial'){
 valid(Object.hasOwn(VERSION,sourceVersion));
 const stale=sourceVersion==='stale', i=sourceVersion==='corrected'?1:0;
 const source={...VERSION[sourceVersion],version:sourceVersion,id:'IR-SYNTHETIC-DECISION-MARKET',classification:'SYNTHETIC',label:'داده ساختگی ایران — غیرزنده',notLive:true,ruleVersion:DECISION_RULE_VERSION};
 const list=rows.map(r=>{
  const priceIRR=stale?null:r.price[i],navIRR=stale||r.nav===null?null:r.nav[i];
  const comp=stale?null:(i&&r.correctedComp?r.correctedComp:r.comp);
  const day=stale?null:r.day[i];
  return {id:r.id,name:r.name,group:r.group,priceIRR,navIRR,premiumBP:priceIRR===null||navIRR===null||navIRR===0?null:Math.round((priceIRR-navIRR)/navIRR*10000),dayReturnBP:day,returnBP:stale?null:r.ret[i],drawdownBP:stale?null:r.dd,periodDays:90,liquidity:stale?'unknown':r.liq,trend:stale?[]:[...r.trend],composition:comp?{...comp}:null,compositionAsOf:comp?source.asOf:null,version:sourceVersion,sourceId:source.id,priceAsOf:priceIRR===null?null:source.asOf,navigationStatus:stale?'STALE':r.nav===null?'NOT_APPLICABLE':navIRR===0?'INVALID_NAV':'COMPARABLE_SYNTHETIC',movement:sign(day)};
 });
 const counts=Object.fromEntries(['advancing','declining','unchanged','unknown'].map(s=>[s,list.filter(x=>x.movement===s).length]));
 const covered=list.length-counts.unknown;
 return {source,rows:list,...counts,breadthBP:covered?Math.round((counts.advancing-counts.declining)*10000/covered):null,coverageBP:bp(covered,list.length),universeSize:list.length,denominator:covered,periodDays:90};
}

function scopeLedger(ledger,accountIds,sourceVersion){
 valid(object(ledger)&&ledger.classification==='SYNTHETIC'&&ledger.source?.version===sourceVersion&&Array.isArray(ledger.accounts)&&isInt(ledger.version,0,10000),'LEDGER_CONTEXT_MISMATCH');
 const accounts=accountIds.map(id=>ledger.accounts.find(a=>a.id===id));valid(accounts.every(Boolean),'ACCOUNT_NOT_FOUND');
 const marketAvailable=sourceVersion!=='stale';
 for(const a of accounts){
  valid(isInt(a.cashIRR,0,Number.MAX_SAFE_INTEGER)&&isInt(a.netExternalIRR,-Number.MAX_SAFE_INTEGER,Number.MAX_SAFE_INTEGER)&&isInt(a.realizedIRR,-Number.MAX_SAFE_INTEGER,Number.MAX_SAFE_INTEGER)&&Array.isArray(a.positions),'UNSAFE_LEDGER');
  valid(a.positions.every(p=>object(p)&&typeof p.symbol==='string'&&typeof p.name==='string'&&typeof p.assetClass==='string'&&isInt(p.quantity,1,Number.MAX_SAFE_INTEGER)&&isInt(p.costIRR,0,Number.MAX_SAFE_INTEGER)&&(p.valueIRR===null||isInt(p.valueIRR,0,Number.MAX_SAFE_INTEGER))) ,'UNSAFE_LEDGER');
 }
 const merged=new Map();
 for(const a of accounts)for(const p of a.positions){
  const m=merged.get(p.symbol)||{symbol:p.symbol,name:p.name,assetClass:p.assetClass,quantity:0,costIRR:0,quoteIRR:p.quoteIRR,valueIRR:0,unrealizedIRR:0};
  m.quantity=safe(BigInt(m.quantity)+BigInt(p.quantity));
  m.costIRR=safe(BigInt(m.costIRR)+BigInt(p.costIRR));
  m.valueIRR=m.valueIRR===null||p.valueIRR===null?null:safe(BigInt(m.valueIRR)+BigInt(p.valueIRR));
  m.unrealizedIRR=m.valueIRR===null?null:m.valueIRR-m.costIRR;
  merged.set(p.symbol,m);
 }
 const cashIRR=sum(accounts,a=>a.cashIRR),netExternalIRR=sum(accounts,a=>a.netExternalIRR),realizedIRR=sum(accounts,a=>a.realizedIRR),netTransfersIRR=sum(accounts,a=>a.netTransfersIRR||0);
 const pricesKnown=marketAvailable&&[...merged.values()].every(p=>p.valueIRR!==null);
 const navIRR=pricesKnown?safe(BigInt(cashIRR)+BigInt(sum([...merged.values()],p=>p.valueIRR))):null;
 const positions=[...merged.values()].map(p=>({...p,weightBP:navIRR===null?null:bp(p.valueIRR,navIRR)}));
 const allocations=new Map([['cash',cashIRR]]);
 for(const p of positions){const old=allocations.get(p.assetClass)??0;allocations.set(p.assetClass,old===null||p.valueIRR===null?null:safe(BigInt(old)+BigInt(p.valueIRR)))}
 const allocation=[...allocations].map(([group,valueIRR])=>({group,valueIRR,weightBP:navIRR===null||valueIRR===null?null:bp(valueIRR,navIRR)}));
 const profitIRR=navIRR===null?null:safe(BigInt(navIRR)-BigInt(netExternalIRR)-BigInt(netTransfersIRR));
 const unrealizedIRR=pricesKnown?sum(positions,p=>p.unrealizedIRR):null;
 const knownCount=positions.filter(p=>p.valueIRR!==null).length;
 return {scope:[...accountIds],ledgerVersion:ledger.version,navIRR,cashIRR,netExternalIRR,realizedIRR,unrealizedIRR,profitIRR,netTransfersIRR,positions,allocation,largestPositionBP:navIRR>0?Math.max(0,...positions.map(p=>p.weightBP)):null,cashWeightBP:navIRR===null?null:bp(cashIRR,navIRR),coverageBP:positions.length?bp(knownCount,positions.length):marketAvailable?10000:0,coverageDenominator:'position-count-not-economic-value',reconciled:profitIRR===null?null:profitIRR===safe(BigInt(realizedIRR)+BigInt(unrealizedIRR))};
}

function opportunities(market,r){
 const criteria={minReturnBP:r.minReturnBP,maxDrawdownBP:r.maxDrawdownBP,maxPremiumBP:r.maxPremiumBP};
 const list=market.rows.map(m=>{
  const tests=[['return',m.returnBP,r.minReturnBP,'>='],['drawdown',m.drawdownBP,r.maxDrawdownBP,'<='],['premium',m.premiumBP,r.maxPremiumBP,'<=']].filter(([key])=>!(key==='premium'&&m.navigationStatus==='NOT_APPLICABLE'));
  const reasons=tests.map(([metric,actual,threshold,op])=>({metric,actual,threshold,op,state:actual===null?'UNKNOWN':(op==='>='?actual>=threshold:actual<=threshold)?'PASS':'FAIL'}));
  const state=reasons.some(x=>x.state==='FAIL')?'NO_MATCH':reasons.some(x=>x.state==='UNKNOWN')?'UNKNOWN':'MATCH';
  return {id:m.id,name:m.name,group:m.group,state,reasons,returnBP:m.returnBP,drawdownBP:m.drawdownBP,premiumBP:m.premiumBP};
 });
 return {criteria,rows:list,matched:list.filter(x=>x.state==='MATCH').length,unavailable:list.filter(x=>x.state==='UNKNOWN').length,method:'transparent-thresholds-no-ranking-or-trade',periodDays:90};
}
function weightsFromPortfolio(portfolio){
 if(portfolio.navIRR===null||portfolio.navIRR<=0)return null;
 // Largest-remainder allocation reconciles basis-point display rounding to exactly 10,000.
 const values=[{id:'CASH',valueIRR:portfolio.cashIRR},...portfolio.positions.map(p=>({id:p.symbol,valueIRR:p.valueIRR}))];
 const total=BigInt(portfolio.navIRR);
 const portions=values.map((p,index)=>{const numerator=BigInt(p.valueIRR)*10000n;return {id:p.id,index,weightBP:safe(numerator/total),remainder:numerator%total}});
 const remaining=10000-sum(portions,p=>p.weightBP);
 [...portions].sort((a,b)=>a.remainder===b.remainder?a.index-b.index:a.remainder>b.remainder?-1:1).slice(0,remaining).forEach(p=>p.weightBP++);
 return portions.map(({id,weightBP})=>({id,weightBP}));
}
function exposure(weights,market,targetId,scope){
 if(weights===null)return {targetId,knownBP:null,unknownBP:null,paths:[],coverageBP:null,unallocatedBP:null,scope,method:'unavailable'};
 const allocated=sum(weights,w=>w.weightBP);
 const paths=weights.filter(w=>w.weightBP>0).map(w=>{
  if(w.id===targetId)return {id:w.id,weightBP:w.weightBP,knownBP:w.weightBP,unknownBP:0,via:'direct'};
  if(w.id==='CASH')return {id:w.id,weightBP:w.weightBP,knownBP:0,unknownBP:0,via:'cash'};
  const m=market.rows.find(x=>x.id===w.id);
  if(!m)return {id:w.id,weightBP:w.weightBP,knownBP:0,unknownBP:w.weightBP,via:'unmapped'};
  if(m.id==='EQ-DEMO')return {id:w.id,weightBP:w.weightBP,knownBP:0,unknownBP:0,via:'direct-other'};
  if(m.composition===null)return {id:w.id,weightBP:w.weightBP,knownBP:0,unknownBP:w.weightBP,via:'unknown-composition'};
  const comp=m.composition[targetId]??0;
  return {id:w.id,weightBP:w.weightBP,knownBP:Math.floor(w.weightBP*comp/100),unknownBP:0,via:'fund-composition',sourceVersion:m.version,compositionAsOf:m.compositionAsOf};
 });
 const unknownBP=sum(paths,p=>p.unknownBP),unallocatedBP=10000-allocated;
 return {targetId,knownBP:sum(paths,p=>p.knownBP),unknownBP,paths,coverageBP:10000-unknownBP-unallocatedBP,unallocatedBP,scope,method:'direct-plus-disclosed-lookthrough-lower-bound'};
}
function scenarioRows(weights,market,shock){
 if(weights===null)return {returnBP:null,unknownBP:null,rows:[],unallocatedBP:null};
 const allocated=sum(weights,w=>w.weightBP);
 let sumBps=0n,unknownBP=10000-allocated;
 const details=weights.filter(w=>w.weightBP>0).map(w=>{
  const group=w.id==='CASH'?'cash':market.rows.find(r=>r.id===w.id)?.group;
  let shockBP=group?SHOCKS[shock].changes[group]:undefined;
  if(shockBP===undefined||market.source.status==='fixture-stale'&&w.id!=='CASH'){unknownBP+=w.weightBP;shockBP=null}
  else sumBps+=BigInt(w.weightBP)*BigInt(shockBP);
  return {...w,group:group??'unknown',shockBP,contributionBP:shockBP===null?null:safe(BigInt(w.weightBP)*BigInt(shockBP)/10000n)};
 });
 return {returnBP:unknownBP?null:safe(sumBps/10000n),knownContributionBP:safe(sumBps/10000n),unknownBP,unallocatedBP:10000-allocated,rows:details};
}
function stress(portfolio,weights,market,r){
 // Actual stress uses exact integer position values, not rounded display weights.
 const selected=SHOCKS[r.shock],base=portfolio.navIRR;
 let actualImpactIRR=null,actualReturnBP=null,actualKnownContributionIRR=null,actualUnknownBP=null;
 if(base!==null&&base>0){
  let numerator=0n,missingValue=0n;
  for(const p of portfolio.positions){const shock=selected.changes[p.assetClass];if(shock===undefined||p.valueIRR===null)missingValue+=BigInt(p.valueIRR??0);else numerator+=BigInt(p.valueIRR)*BigInt(shock)}
  actualKnownContributionIRR=safe(numerator/10000n);actualUnknownBP=safe((missingValue*10000n+BigInt(base)-1n)/BigInt(base));
  if(missingValue===0n){actualImpactIRR=actualKnownContributionIRR;actualReturnBP=safe(numerator/BigInt(base))}
 }
 const scenario=scenarioRows(r.hypotheticalWeights,market,r.shock);
 const actual=scenarioRows(weights,market,r.shock);
 return {shock:r.shock,label:selected.label,actualReturnBP,actualImpactIRR,actualKnownContributionIRR,scenarioReturnBP:scenario.returnBP,scenarioImpactIRR:scenario.returnBP===null||base===null?null:safe(BigInt(scenario.returnBP)*BigInt(base)/10000n),scenarioKnownContributionBP:scenario.knownContributionBP??null,unknownBP:r.hypotheticalWeights===null?actualUnknownBP:scenario.unknownBP,actualUnknownBP,weights:r.hypotheticalWeights??weights??[],unallocatedBP:scenario.unallocatedBP,rows:r.hypotheticalWeights===null?actual.rows:scenario.rows,isHypothetical:true,classification:'SYNTHETIC_SCENARIO_NO_PROBABILITY'};
}
function analytics(portfolio,market,r){
 // Benchmarks are synthetic and share the same 90-day period as research returns.
 const stale=market.source.version==='stale',corrected=market.source.version==='corrected';
 const benchmark={inflationBP:stale?null:800,fxBP:stale?null:900,goldBP:stale?null:market.rows.find(x=>x.id==='GOLD-DEMO').returnBP,periodDays:90,source:'IR-SYNTHETIC-90DAY-BENCHMARK'};
 const relative=(rp,b)=>rp===null||b===null||b<=-10000?null:Math.round((rp-b)*10000/(10000+b));
 const relativeReturns=market.rows.map(f=>({id:f.id,nominalBP:f.returnBP,realBP:relative(f.returnBP,benchmark.inflationBP),fxRelativeBP:relative(f.returnBP,benchmark.fxBP),goldRelativeBP:relative(f.returnBP,benchmark.goldBP),periodDays:f.periodDays}));
 // The only liquidity model here is an illustrative 10% participation in synthetic average turnover.
 const turnover={'EQ-DEMO':100000000,'GOLD-DEMO':250000000,'FIXED-DEMO':150000000,'F-A':75000000};
 const liquidity=portfolio.positions.map(p=>{
  const m=market.rows.find(f=>f.id===p.symbol),exitIRR=p.valueIRR===null?null:safe(BigInt(p.valueIRR)*BigInt(r.exitFractionBP)/10000n);
  const averageTurnoverIRR=stale?null:turnover[p.symbol]??null;
  const capacityIRR=averageTurnoverIRR===null?null:Math.floor(averageTurnoverIRR*0.1);
  const modeledDays=exitIRR===null||capacityIRR===null||!capacityIRR||m?.liquidity!=='normal'?null:Math.ceil(exitIRR/capacityIRR);
  return {id:p.symbol,exitFractionBP:r.exitFractionBP,exitIRR,averageTurnoverIRR,participationBP:1000,modeledDays,liquidity:m?.liquidity??'unknown',status:modeledDays===null?'UNKNOWN':'ILLUSTRATIVE_NOT_GUARANTEED'};
 });
 const comparison=market.rows.map(f=>({id:f.id,comparableWith:market.rows.filter(g=>g.id!==f.id&&g.group===f.group&&g.periodDays===f.periodDays&&f.returnBP!==null&&g.returnBP!==null&&f.drawdownBP!==null&&g.drawdownBP!==null).map(g=>g.id),periodDays:f.periodDays,group:f.group,returnBP:f.returnBP,drawdownBP:f.drawdownBP,liquidity:f.liquidity}));
 // Two intentionally small sample reports: no issuer statement or disclosure is claimed real.
 const disclosure={id:'SYNTH-DISC-EQ-2026-Q3',instrumentId:'EQ-DEMO',period:'2026-Q3',unit:'million IRR',original:{version:1,revenue:120,cost:75,knownAt:'2026-12-28T09:04:00Z'},correction:{version:2,revenue:115,cost:75,knownAt:'2026-12-29T09:05:00Z'}};
 const issuerReport=stale?{id:disclosure.id,status:'UNKNOWN_STALE'}:{id:disclosure.id,instrumentId:disclosure.instrumentId,period:disclosure.period,unit:disclosure.unit,selected:copy(corrected?disclosure.correction:disclosure.original),status:'SYNTHETIC_UNAUDITED',...(corrected?{original:copy(disclosure.original),delta:{revenue:-5,cost:0}}:{})};
 const holdingsOriginal=[{id:'EQ-DEMO',quantity:1000,priceIRR:12000},{id:'OTHER_EQUITY',quantity:2000,priceIRR:18000}];
 const holdingsNext=[{id:'EQ-DEMO',quantity:1000,priceIRR:12500},{id:'OTHER_EQUITY',quantity:1900,priceIRR:17000}];
 const disclosureWeights=rs=>{const total=sum(rs,x=>x.quantity*x.priceIRR);return rs.map(x=>({...x,weightBP:bp(x.quantity*x.priceIRR,total)}))};
 const a=disclosureWeights(holdingsOriginal),b=disclosureWeights(holdingsNext);
 const leveragedJournal=stale?{status:'UNKNOWN_STALE',rows:[]}:{id:'LEV-DEMO-SYNTHETIC-DISCLOSURE',status:corrected?'TWO_DISCLOSURES':'ONE_DISCLOSURE',firstDate:'2026-12-28',secondDate:corrected?'2026-12-29':null,rows:a.map((x,i)=>({id:x.id,oldQuantity:x.quantity,newQuantity:corrected?b[i].quantity:null,oldWeightBP:x.weightBP,newWeightBP:corrected?b[i].weightBP:null,quantityDelta:corrected?b[i].quantity-x.quantity:null,weightDeltaBP:corrected?b[i].weightBP-x.weightBP:null,interpretation:!corrected?'ONE_OBSERVATION':b[i].quantity===x.quantity?'WEIGHT_CHANGE_NOT_QUANTITY_CHANGE':'DISCLOSED_QUANTITY_CHANGED_NOT_TRADE_PROOF'}))};
 return {benchmark,relativeReturns,liquidity,comparison,issuerReport,leveragedJournal,limitations:['مقایسه‌ها هم‌دوره و ساختگی هستند؛ بازده زمان‌وزن سبد محاسبه نشده است.','مدل نقدشوندگی فقط یک فرض آموزشی است؛ صف، اجرای قطعی یا زمان خروج واقعی را اثبات نمی‌کند.','اطلاعیه‌ها و ترکیب صندوق اهرمی نمونه آزمایشی‌اند؛ تغییر تعداد دلیل قطعی معامله نیست.']};
}
function alert(source,id,severity,title,description,capabilityId){
 const hash=createHash('sha256').update([DECISION_RULE_VERSION,source.version,id,description].join('|')).digest('hex').slice(0,20);
 return {id:hash,kind:id,severity,title,description,capabilityId,sourceVersion:source.version};
}

export function buildDecision({ledger,profile,request={}}={}){
 const r=parseDecisionRequest(request);
 valid(object(profile)&&isInt(profile.version,0,Number.MAX_SAFE_INTEGER)&&object(profile.values),'INVALID_PROFILE_CONTEXT');
 const profileView={version:profile.version,values:Object.fromEntries(Object.entries(DEFAULT_PROFILE).map(([k,v])=>[k,OPTIONS[k].includes(profile.values[k])?profile.values[k]:v]))};
 const market=decisionMarket(r.sourceVersion),source=market.source,portfolio=scopeLedger(ledger,r.accountIds,r.sourceVersion);
 const weights=weightsFromPortfolio(portfolio),opp=opportunities(market,r),exp=exposure(r.hypotheticalWeights??weights,market,r.targetId,r.hypotheticalWeights?'hypothetical':'ledger');
 const risk=stress(portfolio,weights,market,r),detail=analytics(portfolio,market,r),alerts=[];
 if(source.status==='fixture-stale')alerts.push(alert(source,'stale','high','قیمت‌ها کهنه‌اند','مقادیر وابسته به قیمت محاسبه نمی‌شوند.','E1'));
 if(portfolio.largestPositionBP!==null&&portfolio.largestPositionBP>=5000)alerts.push(alert(source,'concentration','high','تمرکز بالای یک موقعیت','حداقل ۵۰٪ ارزش سبد در یک موقعیت ثبت شده است. این یک شرط توصیفی است.','D1'));
 if(exp.unknownBP>0)alerts.push(alert(source,'composition','medium','ترکیب بخشی از سبد نامعلوم است','مواجهه نمایش داده شده حد پایین شناخته‌شده است؛ بخش نامعلوم صفر فرض نشده است.','D3'));
 if(exp.unallocatedBP>0&&r.hypotheticalWeights)alerts.push(alert(source,'unallocated','info','وزن تخصیص نیافته','وزن تخصیص نیافته جدا از ترکیب نامعلوم گزارش شده است.','A3'));
 if(risk.actualReturnBP!==null&&risk.actualReturnBP<=-1000)alerts.push(alert(source,'stress','high','حساسیت بالا به سناریوی انتخابی','زیان فرضی بیش از ۱۰٪ ارزش سبد است؛ این برآورد آینده نیست.','D7'));
 if(source.status==='fixture-corrected')alerts.push(alert(source,'correction','info','نسخه اصلاحی داده','ترکیب صندوق الف و برخی قیمت‌های ساختگی اصلاح شده‌اند؛ نسخه اولیه نگهداری شده است.','E7'));
 if(portfolio.navIRR===0)alerts.push(alert(source,'empty','info','سبد بدون ارزش ثبت شده','برای مشاهده تحلیل واقعی دفتر محلی، رویدادهای نمونه ثبت کنید.','C3'));
 if(opp.unavailable>0)alerts.push(alert(source,'metrics','info','بعضی معیارهای غربال نامعلوم است','گزینه‌های نامعلوم به‌عنوان تطابق کامل محسوب نمی‌شوند.','F2'));
 const forEvidence=[],againstEvidence=[];
 if(portfolio.reconciled===true)forEvidence.push({id:'reconciled',text:'ارزش و سود دفتر محلی از رویدادها بازسازی و تطبیق شده است.',source:'ledger:'+portfolio.ledgerVersion});
 if(opp.matched>0)forEvidence.push({id:'matches',text:opp.matched+' مورد با شروط قابل بازسازی غربال مطابقت دارند، نه توصیه سرمایه‌گذاری.',source:source.id+':'+source.version});
 if(exp.knownBP!==null)forEvidence.push({id:'exposure',text:'مواجهه شناخته‌شده قابل بازسازی از سهم مستقیم و ترکیب منتشرشده نمونه است.',source:source.id+':'+source.version});
 againstEvidence.push(...alerts.filter(a=>a.severity!=='info').map(a=>({id:a.kind,text:a.description,source:a.capabilityId+':'+source.version})));
 againstEvidence.push({id:'synthetic',text:'همه داده‌های بازار ساختگی‌اند و به بازار واقعی یا سفارش متصل نیستند.',source:source.id});
 const decision={status:source.status==='fixture-stale'?'INSUFFICIENT_DATA':portfolio.navIRR===0?'NEEDS_PORTFOLIO':'REVIEW_ONLY',summary:'بررسی قابل بازسازی برای تصمیم مستقل کاربر؛ هیچ اقدام معاملاتی پیشنهاد یا ثبت نمی‌شود.',evidenceFor:forEvidence,evidenceAgainst:againstEvidence,reviewQuestions:['چه شواهدی برای رد فرضیه لازم است؟','آیا نیاز نقدی یا افق شما تغییر کرده است؟','آیا داده کافی برای مقایسه هم‌دوره در دسترس است؟'],objective:profileView.values.goal,profileVersion:profile.version,sourceVersion:source.version,ledgerVersion:portfolio.ledgerVersion,allowedActions:['review','no-action'],execution:false};
 const workflows=[
 {id:'market',title:'هوش بازار',capabilities:['A2','E1','E2','E4','E5','E7'],state:source.status==='fixture-stale'?'unknown':'synthetic'},
 {id:'opportunity',title:'کشف فرصت',capabilities:['A3','F1','F2'],state:opp.matched?'review':'unknown'},
 {id:'portfolio',title:'هوش پرتفوی',capabilities:['A1','C3','C4','D1','D2','D3'],state:portfolio.navIRR>0?'synthetic':'empty-or-unknown'},
 {id:'risk',title:'هوش ریسک',capabilities:['D3','D5','D7'],state:risk.actualReturnBP===null?'unknown':'synthetic'},
 {id:'decision',title:'هوش تصمیم',capabilities:['H1','I1','K1'],state:decision.status},
 {id:'investor',title:'هوش سرمایه‌گذار',capabilities:['B1'],state:'profile-context'},
 {id:'monitor',title:'پایش هوشمند',capabilities:['G1','G2'],state:'diagnostic-preview'},
 {id:'memory',title:'حافظه سرمایه‌گذاری',capabilities:['H1','H2'],state:'inputs-for-review-not-persisted'}
 ];
 return {classification:'SYNTHETIC',ruleVersion:DECISION_RULE_VERSION,source,profile:profileView,portfolio,market,opportunities:opp,exposure:exp,stress:risk,analytics:detail,alerts,decision,workflows,formulas:{breadth:'(advance-decline)/known count',premium:'(price-NAV)/NAV',exposure:'direct + weighted disclosed share; unknown separate',stress:'sum(value × chosen shock); no probability',portfolio:'cash plus current position value; FIFO via ledger'}};
}
