// Local synthetic accounting reference. No funds move, no trade execution, no real quotes.
import {HttpError, UUID} from '../../platform/app/profile.mjs';
export const MAX_EVENTS=500;
const MAX_AMOUNT=1_000_000_000_000, MAX_QTY=1_000_000, MAX_UNIT=100_000_000;
const ACCOUNTS=['A','B'];
export const SYMBOLS=Object.freeze({
 'EQ-DEMO':Object.freeze({name:'سهم نمونه',assetClass:'equity',initial:12000,corrected:12500}),
 'GOLD-DEMO':Object.freeze({name:'صندوق طلای نمونه',assetClass:'gold',initial:30000,corrected:29500}),
 'FIXED-DEMO':Object.freeze({name:'صندوق درآمد ثابت نمونه',assetClass:'fixed-income',initial:10000,corrected:10100}),
});
const fail=(code,status=400)=>{throw new HttpError(status,code)};
const int=(x,min,max)=>Number.isSafeInteger(x)&&x>=min&&x<=max;
const exact=(x,keys)=>x&&typeof x==='object'&&!Array.isArray(x)&&Object.keys(x).length===keys.length&&keys.every(k=>Object.hasOwn(x,k));
export function parseLedgerEvent(input){
 const common=['requestId','expectedVersion','kind','account'];
 const extra=({deposit:['amountIRR'],withdraw:['amountIRR'],transfer:['amountIRR','targetAccount'],buy:['symbol','quantity','unitPriceIRR','feeIRR'],sell:['symbol','quantity','unitPriceIRR','feeIRR']})[input?.kind];
 if(!Array.isArray(extra)||!exact(input,[...common,...extra])||typeof input.requestId!=='string'||!UUID.test(input.requestId)||!int(input.expectedVersion,0,MAX_EVENTS)||!ACCOUNTS.includes(input.account))fail('INVALID_LEDGER_EVENT');
 if(['deposit','withdraw','transfer'].includes(input.kind)&&!int(input.amountIRR,1,MAX_AMOUNT))fail('INVALID_LEDGER_AMOUNT');
 if(input.kind==='transfer'&&(!ACCOUNTS.includes(input.targetAccount)||input.targetAccount===input.account))fail('INVALID_LEDGER_TRANSFER');
 if(['buy','sell'].includes(input.kind)&&(typeof input.symbol!=='string'||!Object.hasOwn(SYMBOLS,input.symbol)||!int(input.quantity,1,MAX_QTY)||!int(input.unitPriceIRR,1,MAX_UNIT)||!int(input.feeIRR,0,MAX_AMOUNT)||input.quantity*input.unitPriceIRR>MAX_AMOUNT||input.quantity*input.unitPriceIRR+input.feeIRR>MAX_AMOUNT||input.kind==='sell'&&input.feeIRR>input.quantity*input.unitPriceIRR))fail('INVALID_LEDGER_TRADE');
 const canonical={};for(const k of [...common,...extra])canonical[k]=k==='requestId'?input[k].toLowerCase():input[k];
 return canonical;
}
const zero=()=>({cash:0n,external:0n,transfers:0n,realized:0n,lots:Object.create(null)});
function debit(a,n){if(a.cash<n)fail('INSUFFICIENT_CASH',409);a.cash-=n}
function state(events){
 const accounts=Object.fromEntries(ACCOUNTS.map(a=>[a,zero()]));
 for(const e of events){
  const a=accounts[e.account];
  if(e.kind==='deposit'){a.cash+=BigInt(e.amountIRR);a.external+=BigInt(e.amountIRR)}
  if(e.kind==='withdraw'){debit(a,BigInt(e.amountIRR));a.external-=BigInt(e.amountIRR)}
  if(e.kind==='transfer'){const amount=BigInt(e.amountIRR),b=accounts[e.targetAccount];debit(a,amount);a.transfers-=amount;b.cash+=amount;b.transfers+=amount}
  if(e.kind==='buy'||e.kind==='sell'){
   const q=BigInt(e.quantity),gross=q*BigInt(e.unitPriceIRR),fee=BigInt(e.feeIRR),lots=a.lots[e.symbol]??=([]);
   if(e.kind==='buy'){debit(a,gross+fee);lots.push({qty:q,cost:gross+fee})}
   else {
    if(lots.reduce((n,l)=>n+l.qty,0n)<q)fail('INSUFFICIENT_QUANTITY',409);
    let remaining=q,cost=0n;while(remaining>0n){
     const lot=lots[0],take=remaining<lot.qty?remaining:lot.qty;
     // Floor partial basis; allocate the exact remaining basis on final liquidation.
     const allocated=lot.cost*take/lot.qty;lot.cost-=allocated;lot.qty-=take;remaining-=take;cost+=allocated;if(lot.qty===0n)lots.shift();
    }
    a.cash+=gross-fee;a.realized+=gross-fee-cost;
   }
  }
 }
 return accounts;
}
const n=v=>{const x=Number(v);if(!Number.isSafeInteger(x))throw Error('UNSAFE_LEDGER_RESULT');return x};
export function summarizeLedger(events,sourceVersion='initial'){
 if(!['initial','corrected','stale'].includes(sourceVersion))fail('INVALID_QUOTE_VERSION');
 const accounts=state(events),available=sourceVersion!=='stale';
 const accountViews=Object.entries(accounts).map(([id,a])=>{
  const positions=Object.entries(a.lots).filter(([,l])=>l.length).map(([symbol,lots])=>{
   const quantity=lots.reduce((v,l)=>v+l.qty,0n),cost=lots.reduce((v,l)=>v+l.cost,0n),quote=available?BigInt(SYMBOLS[symbol][sourceVersion]):null;
   const val=quote===null?null:quantity*quote;
   return {symbol,name:SYMBOLS[symbol].name,assetClass:SYMBOLS[symbol].assetClass,quantity:n(quantity),costIRR:n(cost),quoteIRR:quote===null?null:n(quote),valueIRR:val===null?null:n(val),unrealizedIRR:val===null?null:n(val-cost)};
  });
  const securitiesValue=available?positions.reduce((v,p)=>v+BigInt(p.valueIRR),0n):null;
  const nav=available?a.cash+securitiesValue:null;
  return {id,cashIRR:n(a.cash),netExternalIRR:n(a.external),netTransfersIRR:n(a.transfers),realizedIRR:n(a.realized),positions,
   securitiesValueIRR:available?n(securitiesValue):null,navIRR:available?n(nav):null,
   unrealizedIRR:available?n(positions.reduce((v,p)=>v+BigInt(p.unrealizedIRR),0n)):null,
   profitIRR:available?n(nav-a.external-a.transfers):null};
 });
 const sum=key=>n(accountViews.reduce((v,a)=>v+BigInt(a[key]),0n));
 const merged=new Map();for(const a of accountViews)for(const p of a.positions){
  const v=merged.get(p.symbol)??{symbol:p.symbol,name:p.name,assetClass:p.assetClass,quantity:0,costIRR:0,valueIRR:available?0:null,unrealizedIRR:available?0:null,quoteIRR:p.quoteIRR};
  v.quantity+=p.quantity;v.costIRR+=p.costIRR;if(available){v.valueIRR+=p.valueIRR;v.unrealizedIRR+=p.unrealizedIRR}merged.set(p.symbol,v);
 }
 const nav=available?sum('navIRR'):null;
 const positions=[...merged.values()].map(p=>({...p,weightBP:available&&nav>0?Number(BigInt(p.valueIRR)*10000n/BigInt(nav)):null}));
 const total={cashIRR:sum('cashIRR'),netExternalIRR:sum('netExternalIRR'),realizedIRR:sum('realizedIRR'),navIRR:nav,
  securitiesValueIRR:available?sum('securitiesValueIRR'):null,unrealizedIRR:available?sum('unrealizedIRR'):null,profitIRR:available?sum('profitIRR'):null,positions,
  cashWeightBP:available&&nav>0?Number(BigInt(sum('cashIRR'))*10000n/BigInt(nav)):null,
  largestPositionBP:available&&nav>0?Math.max(0,...positions.map(p=>p.weightBP)):null};
 if(available&&total.profitIRR!==total.realizedIRR+total.unrealizedIRR)throw Error('LEDGER_RECONCILIATION_FAILED');
 return {version:events.length,classification:'SYNTHETIC',currency:'IRR',source:{id:'local-synthetic-portfolio-quotes',version:sourceVersion,asOf:'2026-12-28T09:00:00Z',quality:available?'fixture-valid':'fixture-stale',notLive:true},accounts:accountViews,total};
}
