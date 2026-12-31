import {evaluateFit,fixtureMetadata} from './web/fit-model.mjs';
import {emptyProfile} from './web/assessment-model.mjs';
const types=['cash','deposit','deposit_short','deposit_long','gold','coin','coin_half','coin_quarter','coin_bahar','usd','eur','usdt','property','vehicle','equity_sample','etf_fixed','etf_gold','etf_equity','etf_leveraged','fund_fixed','fund_mixed'];
const states=['FRESH','CLOSED','STALE','ANOMALY','MISSING','MANUAL'];
const coverage={FRESH:'KNOWN',CLOSED:'KNOWN',STALE:'STALE_ESTIMATE',ANOMALY:'UNKNOWN',MISSING:'UNKNOWN',MANUAL:'ESTIMATE'};
let total=0,passed=0,failed=[],noPersonalTarget=0,unknownNotZero=0,nonFreshBlocked=0,zeroCapacityChecked=0;
const caps=[null,0,40], tol=['','نگران می‌شوم و نیاز به بررسی دارم','می‌توانم صبر کنم'], knowledge=['','تازه شروع کرده‌ام','تجربه بررسی گزارش‌ها دارم'],access=['','ندارم','دارم'];
for(const t of types)for(const state of states)for(const capacity of caps)for(const tolerance of tol)for(const k of knowledge)for(const a of access){
 const known=coverage[state]!=='UNKNOWN';
 const h={holding_id:'a',asset_type:t,value_irr:known?1000000:null,coverage:coverage[state]};
 const summary={mode:'SYNTHETIC_FIXTURES_ONLY',state,portfolio:{holdings:[h]},market:{items:[]}};
 const p={...emptyProfile(),capacity,tolerance,knowledge:k,access:a,debt:0,obligations:[],horizon:'short'};
 total++;
 const r=evaluateFit(summary,fixtureMetadata([h]),p);
 const bad=[];
 if(r.target.state==='BLOCKED_BY_GATE'&&!('weights' in r.target))noPersonalTarget++;else bad.push('target');
 if(!known){if(r.netWorth===null&&r.knownCount===0&&r.stress.state==='UNKNOWN')unknownNotZero++;else bad.push('unknown');}
 if(!['FRESH','CLOSED'].includes(state)){if(r.stress.state==='UNKNOWN'&&r.goal===null)nonFreshBlocked++;else bad.push('quality');}
 if(capacity===0&&r.stress.loss!==undefined&&r.stress.loss>0n){if(r.stress.state==='GAP'&&r.stress.budget===0n)zeroCapacityChecked++;else bad.push('risk');}
 if(bad.length)failed.push({t,state,capacity,tolerance,k,a,bad}); else passed++;
}
console.log(JSON.stringify({type:'model-only synthetic finite Cartesian challenge',dimensions:{types:types.length,states:states.length,capacity:caps.length,tolerance:tol.length,knowledge:knowledge.length,access:access.length},total,passed,failed,noPersonalTarget,unknownNotZero,nonFreshBlocked,zeroCapacityChecked,limits:'Not 10206 distinct human journeys, not market integration; fixture-level global state only, no policy engine or behavioral validation.'},null,2));
if(failed.length)process.exitCode=1;
