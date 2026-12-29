import test from 'node:test';
import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
import {buildDecision,decisionMarket,parseDecisionRequest} from './decision.mjs';
import {summarizeLedger,parseLedgerEvent} from '../data/portfolio-domain.mjs';
import {DEFAULT_PROFILE} from '../../platform/app/profile.mjs';
const profile={version:2,values:{...DEFAULT_PROFILE,goal:'preserve',horizon:'lt1',risk:'low'}};
const row=(expectedVersion,kind,account,fields)=>parseLedgerEvent({expectedVersion,kind,account,requestId:randomUUID(),...fields});
const events=[row(0,'deposit','A',{amountIRR:1000000}),row(1,'buy','A',{symbol:'EQ-DEMO',quantity:50,unitPriceIRR:10000,feeIRR:0}),row(2,'transfer','A',{targetAccount:'B',amountIRR:200000}),row(3,'buy','B',{symbol:'GOLD-DEMO',quantity:5,unitPriceIRR:25000,feeIRR:0})];
const lookup=(request={})=>buildDecision({ledger:summarizeLedger(events,request.sourceVersion??'initial'),profile,request});
test('one engine consumes actual ledger, scopes accounts and reconciles exact portfolio and stress values',()=>{
 const r=lookup();assert.equal(r.classification,'SYNTHETIC');assert.equal(r.portfolio.navIRR,1125000);assert.equal(r.portfolio.cashIRR,375000);assert.equal(r.portfolio.profitIRR,125000);assert.equal(r.portfolio.reconciled,true);
 // Equity 600k at -15%, gold 150k at +3%, cash 375k unchanged.
 assert.equal(r.stress.actualImpactIRR,-85500);assert.equal(r.stress.actualReturnBP,-760);
 assert.equal(r.stress.weights.reduce((a,w)=>a+w.weightBP,0),10000);
 assert.equal(r.exposure.knownBP,5333);
 assert.equal(r.exposure.unallocatedBP,0);
 assert.equal(r.profile.version,2);assert.equal(r.decision.ledgerVersion,4);assert.equal(r.decision.execution,false);
 assert.equal(r.workflows.length,8);assert.ok(r.alerts.some(a=>a.kind==='concentration'));
 const a=lookup({accountIds:['A']});assert.equal(a.portfolio.navIRR,900000);assert.equal(a.portfolio.profitIRR,100000);
 const b=lookup({accountIds:['B']});assert.equal(b.portfolio.navIRR,225000);assert.equal(b.portfolio.profitIRR,25000);
 assert.equal(a.portfolio.navIRR+b.portfolio.navIRR,r.portfolio.navIRR);
});
test('NAV premium, breadth and explicit unknown state are deterministic',()=>{
 const m=decisionMarket();assert.equal(m.rows.find(x=>x.id==='F-A').premiumBP,500);
 assert.equal(m.rows.find(x=>x.id==='F-B').returnBP,null);
 assert.equal(m.rows.find(x=>x.id==='EQ-DEMO').premiumBP,null);
 assert.equal(m.advancing,4);assert.equal(m.declining,1);assert.equal(m.unknown,1);assert.equal(m.coverageBP,8333);assert.equal(m.breadthBP,6000);
 const r=lookup({minReturnBP:600,maxDrawdownBP:1000,maxPremiumBP:500});
 assert.equal(r.opportunities.rows.find(x=>x.id==='F-A').state,'MATCH');
 assert.equal(r.opportunities.rows.find(x=>x.id==='F-B').state,'UNKNOWN');
 assert.equal(r.opportunities.rows.find(x=>x.id==='LEV-DEMO').state,'NO_MATCH');
 assert.ok(r.opportunities.rows.find(x=>x.id==='LEV-DEMO').reasons.some(c=>c.state==='FAIL'));
});
test('hypothetical look-through preserves unknown and unallocated denominators and immutable original versions',()=>{
 const hypotheticalWeights=[{id:'F-A',weightBP:3000},{id:'F-B',weightBP:2000}];
 const a=lookup({hypotheticalWeights}),b=lookup({hypotheticalWeights,sourceVersion:'corrected'}),aAgain=lookup({hypotheticalWeights});
 assert.equal(a.exposure.knownBP,600);assert.equal(b.exposure.knownBP,450);
 assert.equal(a.exposure.unknownBP,2000);assert.equal(a.exposure.unallocatedBP,5000);assert.equal(a.exposure.coverageBP,3000);
 assert.equal(a.stress.scenarioReturnBP,null);assert.equal(a.stress.unknownBP,5000);assert.equal(a.stress.scenarioImpactIRR,null);
 assert.deepEqual(a,aAgain);assert.equal(a.portfolio.navIRR,1125000);assert.equal(a.exposure.scope,'hypothetical');
 assert.equal(b.source.status,'fixture-corrected');assert.ok(b.alerts.some(a=>a.kind==='correction'));
});
test('complete scenario shows numeric effect independently of actual holdings, no event or order',()=>{
 const r=lookup({hypotheticalWeights:[{id:'F-A',weightBP:5000},{id:'GOLD-DEMO',weightBP:5000}]});
 assert.equal(r.stress.scenarioReturnBP,-600);assert.equal(r.stress.scenarioImpactIRR,-67500);assert.equal(r.stress.actualImpactIRR,-85500);
 assert.equal(r.exposure.knownBP,1000);assert.equal(r.exposure.unknownBP,0);assert.equal(r.exposure.unallocatedBP,0);
 assert.equal(r.portfolio.ledgerVersion,events.length);assert.equal(r.decision.execution,false);
});
test('stale data abstains from valuation, screening, stress and opportunity; cash is retained',()=>{
 const r=lookup({sourceVersion:'stale'});
 assert.equal(r.portfolio.navIRR,null);assert.equal(r.portfolio.cashIRR,375000);
 assert.equal(r.market.breadthBP,null);assert.equal(r.stress.actualImpactIRR,null);assert.equal(r.exposure.knownBP,null);
 assert.equal(r.opportunities.matched,0);assert.ok(r.opportunities.rows.every(x=>x.state==='UNKNOWN'));
 assert.equal(r.decision.status,'INSUFFICIENT_DATA');assert.ok(r.alerts.some(a=>a.kind==='stale'));
 assert.deepEqual(r.alerts,lookup({sourceVersion:'stale'}).alerts);
});
test('schema rejects unknown fields, duplicate accounts, duplicates/overweight symbols and wrong version',()=>{
 for(const bad of [{tenantId:'other'},{accountIds:['A','A']},{accountIds:['C']},{hypotheticalWeights:[{id:'F-A',weightBP:5000},{id:'F-A',weightBP:5000}]},{hypotheticalWeights:[{id:'F-A',weightBP:10001}]},{targetId:'__proto__'},{sourceVersion:'constructor'},{minReturnBP:'100'},{shock:'other'}])
  assert.throws(()=>parseDecisionRequest(bad),e=>e.status===400);
 assert.throws(()=>buildDecision({ledger:summarizeLedger(events),profile,request:{sourceVersion:'corrected'}}),e=>e.status===400&&e.code==='LEDGER_CONTEXT_MISMATCH');
});
test('blank portfolio is an honest empty state; no fabricated holdings or price fallback',()=>{
 const r=buildDecision({ledger:summarizeLedger([]),profile,request:{}});
 assert.equal(r.portfolio.navIRR,0);assert.equal(r.portfolio.positions.length,0);assert.equal(r.decision.status,'NEEDS_PORTFOLIO');assert.equal(r.stress.actualImpactIRR,null);
});
test('same-period benchmark adjustment, conservative liquidity and corrected disclosures remain traceable',()=>{
 const a=lookup(),b=lookup({sourceVersion:'corrected'}),stale=lookup({sourceVersion:'stale'});
 assert.equal(a.analytics.benchmark.periodDays,90);
 assert.equal(a.analytics.relativeReturns.find(x=>x.id==='F-A').realBP,0);
 assert.equal(b.analytics.relativeReturns.find(x=>x.id==='F-A').realBP,-93);
 assert.equal(a.analytics.relativeReturns.find(x=>x.id==='F-B').realBP,null);
 assert.equal(a.analytics.liquidity[0].status,'ILLUSTRATIVE_NOT_GUARANTEED');
 assert.equal(a.analytics.issuerReport.selected.version,1);assert.equal(a.analytics.issuerReport.original,undefined);
 assert.equal(b.analytics.issuerReport.delta.revenue,-5);assert.equal(b.analytics.issuerReport.selected.version,2);
 assert.equal(a.analytics.leveragedJournal.rows[0].newQuantity,null);
 const eq=b.analytics.leveragedJournal.rows.find(x=>x.id==='EQ-DEMO');
 assert.equal(eq.quantityDelta,0);assert.notEqual(eq.weightDeltaBP,0);assert.equal(eq.interpretation,'WEIGHT_CHANGE_NOT_QUANTITY_CHANGE');
 assert.equal(stale.analytics.liquidity[0].modeledDays,null);
 assert.equal(stale.analytics.issuerReport.status,'UNKNOWN_STALE');
});
