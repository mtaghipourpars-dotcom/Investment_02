import {test} from 'node:test';
import assert from 'node:assert/strict';
import {emptyProfile,validateProfile,profileDimensions,captureAssessment,validateAssessment,replayAssessment,personalLimit} from './web/assessment-model.mjs';
import {evaluateFit,fixtureMetadata} from './web/fit-model.mjs';
import {applyCommand,command,replay,restoreDossier} from './vault/dossier.mjs';
const time='2026-01-05T07:30:00Z';
const summary={mode:'SYNTHETIC_FIXTURES_ONLY',state:'FRESH',portfolio:{as_of:time,holdings:[{holding_id:'dep',asset_type:'deposit',quantity:null,value_irr:2000,coverage:'RECORDED',status:'RECORDED',as_of:time},{holding_id:'gold',asset_type:'gold',quantity:'1',value_irr:6000,coverage:'KNOWN',status:'FRESH',as_of:time}]},market:{items:[{asset_type:'usd',rate_irr:100,status:'FRESH',as_of:time},{asset_type:'gold',rate_irr:6000,status:'FRESH',as_of:time}]}};
const profile={...emptyProfile(),capacity:0,debt:0,goalUnit:'toman',goalAmount:1000,obligations:[{month:1,amount:1500}],tolerance:'می‌توانم صبر کنم'};
const mk=()=>captureAssessment(summary,fixtureMetadata(summary.portfolio.holdings),profile);
const base=()=>applyCommand(command('CREATE'),null,1,'2026-01-01T00:00:00.000Z');
const write=(p,t,d={})=>applyCommand(command(t,d),p,p.revision+1,new Date(Date.UTC(2026,0,1,0,0,p.events.length)).toISOString());
test('no score, capacity zero distinct from unknown',()=>{assert.equal(profileDimensions(profile).capacity,'0');assert.equal(profileDimensions(emptyProfile()).capacity,'UNKNOWN');assert.equal('score' in profileDimensions(profile),false)});
test('unknown goal unit and mismatched target invalid',()=>{for(const p of [{...profile,goalUnit:''},{...profile,goalAmount:0},{...profile,goalUnit:'basket'}])assert.throws(()=>validateProfile(p))});
test('arbitrary or personal profile fields rejected',()=>{assert.throws(()=>validateProfile({...profile,name:'sample'}));assert.throws(()=>validateProfile({...profile,capacity:101}));assert.throws(()=>validateProfile({...profile,knowledge:'x'}))});
test('obligations and debt strict exact integer toman conversions',()=>{for(const p of [{...profile,debt:1},{...profile,obligations:[{amount:1,month:1}]},{...profile,obligations:[{amount:100,month:121}]}])assert.throws(()=>validateProfile(p))});
test('shared ownership exact personal share separates other owner',()=>{const m=fixtureMetadata(summary.portfolio.holdings);m.gold.shareBp=2500;const r=evaluateFit(summary,m,profile);assert.equal(r.ownedKnown,3500n);assert.equal(r.buckets.excluded,4500n);assert.equal(r.netWorth,3500n);assert.equal(personalLimit(summary.portfolio.holdings[1],m.gold),1500)});
test('invalid share does not assume full ownership',()=>{const m=fixtureMetadata(summary.portfolio.holdings);m.gold.shareBp=10001;const r=evaluateFit(summary,m,profile);assert.equal(r.netWorth,null);assert.equal(r.unknownInvestable,true)});
test('cash proceeds cannot exceed investor share',()=>{const m=fixtureMetadata(summary.portfolio.holdings);m.dep.shareBp=5000;assert.throws(()=>captureAssessment(summary,m,profile));m.dep.proceeds=1000;assert.equal(replayAssessment(captureAssessment(summary,m,profile)).liquid.steps[0].gap,500n)});
test('capture reproduces fit and excludes raw names, no recommendation',()=>{const a=mk(),r=replayAssessment(a);assert.deepEqual(r,evaluateFit(summary,fixtureMetadata(summary.portfolio.holdings),profile));assert.equal(r.target.state,'BLOCKED_BY_GATE');assert.equal('weights' in r.target,false);assert.equal('label' in a.summary.portfolio.holdings[0],false)});
test('invalid mode, duplicate ID and future data denied',()=>{for(const mutate of [a=>a.summary.mode='LIVE',a=>a.summary.portfolio.holdings[1].holding_id='dep',a=>a.summary.portfolio.holdings[1].as_of='2026-01-06T07:30:00Z']){const a=mk();mutate(a);assert.throws(()=>validateAssessment(a))}});
test('bad or manual benchmark not admitted',()=>{const a=mk();a.summary.market.items[0].status='MANUAL';assert.throws(()=>validateAssessment(a))});
test('unknown retained in snapshot, not converted to zero',()=>{const s=structuredClone(summary);Object.assign(s.portfolio.holdings[1],{value_irr:null,as_of:null,coverage:'UNKNOWN',status:'MISSING'});const r=replayAssessment(captureAssessment(s,fixtureMetadata(s.portfolio.holdings),profile));assert.equal(r.knownCount,1);assert.equal(r.netWorth,null)});
test('v1 dossier migrates on explicit save, prior events identical',()=>{const p=base();assert.equal(p.schema_version,'1.0.0');const q=write(p,'ASSESSMENT_SET',mk());assert.equal(q.schema_version,'1.1.0');assert.deepEqual(q.events.slice(0,1),p.events);assert.deepEqual(replay(q).assessment,mk());assert.equal(replay(p).assessment,null)});
test('assessment repeat, clear, history and restore',()=>{let p=write(base(),'ASSESSMENT_SET',mk());const a=mk();a.profile.capacity=20;p=write(p,'ASSESSMENT_SET',a);assert.equal(replay(p).assessment.profile.capacity,20);p=write(p,'ASSESSMENT_CLEAR');assert.equal(replay(p).assessment,null);assert.equal(p.events[1].data.profile.capacity,0);assert.equal(replay(restoreDossier(p,1)).assessment,null)});
test('invalid assessment does not change dossier and downgrade rejected',()=>{const p=base(),a=mk();a.consent='REAL';assert.throws(()=>write(p,'ASSESSMENT_SET',a));assert.equal(p.events.length,1);const q=write(p,'ASSESSMENT_SET',mk());assert.throws(()=>replay({...q,schema_version:'1.0.0'}));assert.throws(()=>replay({...q,schema_version:'2.0.0'}))});

test('readiness never authorizes allocator even with complete inputs',()=>{let p={...profile,access:'دارم',horizon:'long',knowledge:'مفاهیم پایه را می‌دانم',behavior:'در صورت نیاز',income:'پایدار با ذخیره اضطراری'};const r=evaluateFit(summary,fixtureMetadata(summary.portfolio.holdings),p);assert.equal(r.readiness.state,'DESCRIPTIVE_INPUTS_PRESENT');assert.equal(r.readiness.productionGate,'BLOCKED_BY_GATE');assert.equal(r.target.state,'BLOCKED_BY_GATE');assert.ok(evaluateFit(summary,{},{}).readiness.gaps.includes('OWNERSHIP_OR_SCOPE'))});

test('goal date and reserve declaration are separately validated',()=>{
 const p={...emptyProfile(),goalDueDate:'2028-01-01',emergencyReserve:{months:3,monthlyEssentialExpenseIrr:1000000}};
 assert.doesNotThrow(()=>validateProfile(p));
 assert.throws(()=>validateProfile({...p,goalDueDate:'2028-02-30'}));
 assert.throws(()=>validateProfile({...p,emergencyReserve:{months:0,monthlyEssentialExpenseIrr:1000000}}));
});
