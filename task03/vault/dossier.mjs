// M06/M07: synthetic-only local journal. No PII, arbitrary holdings, or external alerts.
import {snapshots} from './dossier-fixtures.mjs';
import {BrowserVault} from './browser-vault.mjs';
import {makeDossierEnvelope} from './crypto.mjs';
import {validateAssessment} from '../web/assessment-model.mjs';
const fail=()=>{throw new Error('Invalid dossier')};
const keys=(o,k)=>{if(!o||typeof o!=='object'||Object.keys(o).sort().join(',')!==k.split(',').sort().join(','))fail()};
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const assets={usd:1200000,gold:180000000,coin:1800000000};
const states=['FRESH','STALE','CLOSED','ANOMALY','MISSING','MANUAL'];
const profileFields={horizon:['short','medium','long'],knowledge:['beginner','intermediate'],liquidity:['low','medium','high']};
const validTime=t=>typeof t==='string'&&Number.isFinite(Date.parse(t))&&new Date(t).toISOString()===t;
const clone=structuredClone;
export function replay(p){
  keys(p,'mode,schema_version,dossierId,revision,events');
  if(p.mode!=='SYNTHETIC_DOSSIER'||!['1.0.0','1.1.0'].includes(p.schema_version)||!/^demo-[0-9a-f]{32}$/.test(p.dossierId)||!Number.isSafeInteger(p.revision)||p.revision<1||!Array.isArray(p.events)||!p.events.length||p.events.length>100)fail();
  let profile=null,portfolio=null,assessment=null,rule=null,side=null,lastAlert=-Infinity,priorTime='',alerts=[],history=[];
  p.events.forEach((e,i)=>{
    keys(e,'seq,time,type,data');
    if(e.seq!==i+1||!validTime(e.time)||e.time<priorTime||(i===0)!==(e.type==='CREATE'))fail();
    priorTime=e.time;const d=e.data;
    switch(e.type){
      case 'CREATE':case 'RESTORE':keys(d,'');break;
      case 'PROFILE_SET':
        keys(d,'horizon,knowledge,liquidity');
        for(const [k,v] of Object.entries(profileFields))if(!v.includes(d[k]))fail();
        history.push({seq:e.seq,time:e.time,before:profile,after:clone(d)});profile=clone(d);break;
      case 'ASSESSMENT_SET':
        if(p.schema_version!=='1.1.0')fail();validateAssessment(d);assessment=clone(d);break;
      case 'ASSESSMENT_CLEAR':
        if(p.schema_version!=='1.1.0'||!assessment)fail();keys(d,'');assessment=null;break;
      case 'PORTFOLIO_SET':
        keys(d,'scenario,snapshot');
        if(!Object.hasOwn(snapshots,d.scenario)||!eq(d.snapshot,snapshots[d.scenario]))fail();
        portfolio=clone(d);break;
      case 'RULE_SET':
        keys(d,'asset,direction');
        if(!Object.hasOwn(assets,d.asset)||!['ABOVE','BELOW'].includes(d.direction))fail();
        rule={...d,threshold:assets[d.asset]};side=null;lastAlert=-Infinity;break;
      case 'RULE_REMOVE':keys(d,'');if(!rule)fail();rule=null;side=null;break;
      case 'OBSERVE':{
        keys(d,'asset,state,scenario');
        if(!rule||rule.asset!==d.asset||!states.includes(d.state)||!['below','above'].includes(d.scenario))fail();
        if(d.state!=='FRESH'){side=null;break}
        const current=d.scenario==='above',cross=side!==null&&current!==side&&(current===(rule.direction==='ABOVE'));
        if(cross&&Date.parse(e.time)-lastAlert>=60000){
          lastAlert=Date.parse(e.time);alerts.push({seq:e.seq,time:e.time,asset:d.asset,direction:rule.direction,value:assets[d.asset]+(current?10:-10)});
        }
        side=current;break;
      }
      default:fail()
    }
  });
  return {profile,portfolio,assessment,rule,alerts,history,events:clone(p.events)};
}
export function command(type,data={}){return {type,data}}
function append(p,type,data,revision,time=new Date().toISOString()){
  const next={...p,schema_version:type==='ASSESSMENT_SET'?'1.1.0':p.schema_version,revision,events:[...p.events,{seq:p.events.length+1,time,type,data:clone(data)}]};replay(next);return next;
}
export function applyCommand(cmd,old,revision,time=new Date().toISOString()){
  keys(cmd,'type,data');
  if(!old){
    if(cmd.type!=='CREATE')fail();
    const id=Array.from(crypto.getRandomValues(new Uint8Array(16)),n=>n.toString(16).padStart(2,'0')).join('');
    return append({mode:'SYNTHETIC_DOSSIER',schema_version:'1.0.0',dossierId:'demo-'+id,events:[]},cmd.type,cmd.data,revision,time);
  }
  replay(old);if(['CREATE','RESTORE'].includes(cmd.type))fail();
  let data=cmd.data;
  if(cmd.type==='PORTFOLIO_SET'){keys(data,'scenario');if(!Object.hasOwn(snapshots,data.scenario))fail();data={scenario:data.scenario,snapshot:clone(snapshots[data.scenario])}}
  return append(old,cmd.type,data,revision,time);
}
export function restoreDossier(p,revision){replay(p);return append(p,'RESTORE',{},revision)}
export function createDossierVault(){
  return new BrowserVault({codec:makeDossierEnvelope(replay),dbName:'investment-02-synthetic-dossier-v1',prepareWrite:applyCommand,prepareRestore:restoreDossier});
}
