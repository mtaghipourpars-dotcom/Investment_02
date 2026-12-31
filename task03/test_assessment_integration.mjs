import {test} from 'node:test';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {captureAssessment,replayAssessment,emptyProfile} from './web/assessment-model.mjs';
import {fixtureMetadata,evaluateFit} from './web/fit-model.mjs';
const cmd="from facade import evaluate,expanded_entries;import json;print(json.dumps([evaluate(entries,state) for entries in [None,expanded_entries(),[]] for state in ['FRESH','CLOSED','STALE','ANOMALY','MISSING','MANUAL']]))";
const inputs=JSON.parse(execFileSync(process.env.PYTHON_FOR_IMP||'python3',['-c',cmd],{cwd:fileURLToPath(new URL('.',import.meta.url)),encoding:'utf8'}));
if(inputs.length!==18)throw Error('missing integration vectors');
for(const s of inputs)test(`actual facade → assessment → replay: ${s.portfolio.holdings.length} assets / ${s.state}`,()=>{
 const m=fixtureMetadata(s.portfolio.holdings),p=emptyProfile();const a=captureAssessment(s,m,p);const r=replayAssessment(a);
 assert.deepEqual(r,evaluateFit(s,m,p));assert.equal(r.knownCount,s.portfolio.holding_coverage.valued);assert.equal(r.target.state,'BLOCKED_BY_GATE');assert.equal(r.totalCount,s.portfolio.holding_coverage.total);
});
