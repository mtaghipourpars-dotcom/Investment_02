// Contract logic verification using deliberately minimal transaction model.
// NOT a browser, NOT IndexedDB conformance evidence.
import {test} from "node:test";
import assert from "node:assert/strict";
import {BrowserVault} from "./vault/browser-vault.mjs";
import {applyCommand,command,replay,createDossierVault} from "./vault/dossier.mjs";
import {snapshots} from "./vault/dossier-fixtures.mjs";
const rows=new Map();let failNextWrite=false;
let queue=Promise.resolve();
globalThis.isSecureContext=true;
Object.defineProperty(navigator,"storage",{configurable:true,value:{persist:async()=>false,persisted:async()=>false}});
class TransactionModel{
  #release;#done=false;#getReq;#write;
  constructor(name){this.name=name;
    const wait=queue;
    queue=new Promise(resolve=>{this.#release=resolve});
    wait.then(()=>setImmediate(()=>this.#read()));
  }
  objectStore(){return {
    get:()=>{this.#getReq={};return this.#getReq},
    put:value=>{
      if(failNextWrite){failNextWrite=false;this.error=new DOMException("fixture quota","QuotaExceededError");this.abort();return}
      this.#write=structuredClone(value);
    }
  }}
  #read(){
    if(this.#done)return;
    const q=this.#getReq;q.result=structuredClone(rows.get(this.name));q.onsuccess?.();
    setImmediate(()=>{if(this.#done)return;if(this.#write!==undefined)rows.set(this.name,this.#write);this.#done=true;this.oncomplete?.();this.#release()})
  }
  abort(){if(this.#done)throw new Error("already completed");this.#done=true;setImmediate(()=>{this.onabort?.();this.#release()})}
}
globalThis.indexedDB={open:(name)=>{
  const req={};
  setImmediate(()=>{req.result={transaction:()=>new TransactionModel(name),close(){}};req.onsuccess?.()});
  return req
}};
const pass='synthetic-dossier-passphrase';
const t=(n=0)=>new Date(Date.UTC(2026,0,1,0,0,n)).toISOString();
const base=()=>applyCommand(command('CREATE'),null,1,t());
const add=(p,type,data={},seconds=p.events.length)=>applyCommand(command(type,data),p,p.revision+1,t(seconds));
const profile={horizon:'short',knowledge:'beginner',liquidity:'high'};
test('profile revisions are replayable and prior entries immutable',()=>{
 let p=base();p=add(p,'PROFILE_SET',profile);const earlier=structuredClone(p);p=add(p,'PROFILE_SET',{...profile,horizon:'long'});
 assert.deepEqual(earlier.events,p.events.slice(0,-1));assert.equal(replay(p).history[1].before.horizon,'short');assert.equal(replay(p).profile.horizon,'long');
});
test('all 12 fixed portfolio snapshots, known sum and unknown not zero',()=>{
 for(const [scenario,snapshot] of Object.entries(snapshots)){
  const p=add(base(),'PORTFOLIO_SET',{scenario});assert.deepEqual(replay(p).portfolio.snapshot,snapshot);
  assert.equal(snapshot.holdings.reduce((n,h)=>n+BigInt(h.value_irr??0),0n),BigInt(snapshot.total));
  assert.equal(snapshot.holdings.length,scenario.startsWith('basic')?3:21);
 }
 assert.ok(snapshots['basic:MISSING'].holdings.some(h=>h.value_irr===null));
});
test('reject personal fields, invalid scenario, event changes and future schema',()=>{
 const p=base();assert.throws(()=>add(p,'PROFILE_SET',{...profile,email:'sample'}));assert.throws(()=>add(p,'PORTFOLIO_SET',{scenario:'real'}));assert.throws(()=>add(p,'RESTORE'));assert.throws(()=>replay({...p,schema_version:'2.0.0'}));
 const q=add(p,'PORTFOLIO_SET',{scenario:'basic:FRESH'});q.events[1].data.snapshot.holdings[0].amount='999';assert.throws(()=>replay(q));
});
test('alert direction, duplicate, stale gap, cooldown and rule replacement',()=>{
 let p=add(base(),'RULE_SET',{asset:'usd',direction:'ABOVE'});
 const obs=(scenario,state='FRESH',seconds=p.events.length)=>{p=add(p,'OBSERVE',{asset:'usd',state,scenario},seconds)};
 obs('below');obs('above');obs('above');assert.equal(replay(p).alerts.length,1);
 obs('below');obs('above');assert.equal(replay(p).alerts.length,1);
 for(const state of ['STALE','CLOSED','ANOMALY','MISSING','MANUAL']){obs('below',state);obs('above');assert.equal(replay(p).alerts.length,1)}
 obs('below','FRESH',80);obs('above','FRESH',81);assert.equal(replay(p).alerts.length,2);
 p=add(p,'RULE_SET',{asset:'usd',direction:'BELOW'},82);obs('above','FRESH',83);obs('below','FRESH',84);assert.equal(replay(p).alerts.length,3);
});
test('encrypted storage, separate fixture namespace, CAS and clean recovery',async()=>{
 rows.clear();const v=createDossierVault(),other=createDossierVault(),legacy=new BrowserVault();
 assert.ok((await v.unlock(pass)).ok);assert.equal((await v.write(command('CREATE'),0)).value,1);
 assert.ok((await legacy.unlock(pass)).ok);assert.equal((await legacy.read()).value.snapshot,null);
 assert.ok((await other.unlock(pass)).ok);
 const results=await Promise.all([v.write(command('PROFILE_SET',profile),1),other.write(command('PORTFOLIO_SET',{scenario:'basic:FRESH'}),1)]);
 assert.equal(results.filter(x=>x.ok).length,1);assert.equal(results.find(x=>!x.ok).code,'Conflict');
 const r=(await v.read()).value,backup=(await v.exportEncrypted()).value;
 assert.equal(new TextDecoder().decode(backup).includes('dossierId'),false);
 assert.equal((await v.restoreEncrypted(backup,pass,r.revision)).code,'Conflict');
 const stored=rows.get('investment-02-synthetic-dossier-v1').bytes;
 assert.notEqual(JSON.parse(new TextDecoder().decode(stored)).nonce_b64,JSON.parse(new TextDecoder().decode(backup)).nonce_b64);
 rows.clear();const clean=createDossierVault();assert.ok((await clean.unlock(pass)).ok);
 const bad=backup.slice();bad[bad.length-5]^=1;assert.equal((await clean.restoreEncrypted(bad,pass,0)).ok,false);
 assert.equal((await clean.restoreEncrypted(backup,'wrong-passphrase-123',0)).ok,false);
 assert.equal((await clean.restoreEncrypted(backup,pass,0)).value,1);
 const q=(await clean.read()).value.snapshot;assert.equal(q.dossierId,r.snapshot.dossierId);assert.deepEqual(q.events.slice(0,-1),r.snapshot.events);assert.equal(q.events.at(-1).type,'RESTORE');
 assert.ok((await clean.lock()).ok);assert.equal((await clean.read()).code,'Locked');
});
