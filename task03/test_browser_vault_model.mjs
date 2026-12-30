// Contract logic verification using deliberately minimal transaction model.
// NOT a browser, NOT IndexedDB conformance evidence.
import {test} from "node:test";
import assert from "node:assert/strict";
import {BrowserVault} from "./vault/browser-vault.mjs";
let row,failNextWrite=false;
let queue=Promise.resolve();
globalThis.isSecureContext=true;
Object.defineProperty(navigator,"storage",{configurable:true,value:{persist:async()=>false,persisted:async()=>false}});
class TransactionModel{
  #release;#done=false;#getReq;#write;
  constructor(){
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
    const q=this.#getReq;q.result=structuredClone(row);q.onsuccess?.();
    setImmediate(()=>{if(this.#done)return;if(this.#write!==undefined)row=this.#write;this.#done=true;this.oncomplete?.();this.#release()})
  }
  abort(){if(this.#done)throw new Error("already completed");this.#done=true;setImmediate(()=>{this.onabort?.();this.#release()})}
}
globalThis.indexedDB={open:()=>{
  const req={};
  setImmediate(()=>{req.result={transaction:()=>new TransactionModel(),close(){}};req.onsuccess?.()});
  return req
}};
const fixture=id=>({mode:"SYNTHETIC",fixtureId:id});
const pass="synthetic-model-passphrase";
const seed=async()=>{row=undefined;const v=new BrowserVault();assert.equal((await v.unlock(pass)).ok,true);assert.equal((await v.write(fixture("fixture-one"),0)).value,1);return v};
const encrypted=bytes=>JSON.parse(new TextDecoder().decode(bytes));
test("transaction-model: ciphertext-only write and read from independent instance",async()=>{
  const v=await seed();
  assert.equal(new TextDecoder().decode(row.bytes).includes("fixture-one"),false);
  assert.equal((await v.lock()).ok,true);
  const reopened=new BrowserVault();
  assert.equal((await reopened.unlock(pass)).ok,true);
  assert.equal((await reopened.read()).value.snapshot.fixtureId,"fixture-one");
});
test("transaction-model: one CAS winner, stale revision rejected",async()=>{
  const v=await seed(),second=new BrowserVault();
  assert.equal((await second.unlock(pass)).ok,true);
  const outcomes=await Promise.all([v.write(fixture("fixture-a"),1),second.write(fixture("fixture-b"),1)]);
  assert.equal(outcomes.filter(r=>r.ok).length,1);assert.equal(outcomes.find(r=>!r.ok).code,"Conflict");
  assert.equal((await v.read()).value.snapshot.fixtureId,outcomes[0].ok?"fixture-a":"fixture-b");
  assert.equal((await second.write(fixture("fixture-stale"),1)).code,"Conflict");
});
test("transaction-model: fresh nonce for writes and exports, authenticated recovery",async()=>{
  const v=await seed(),stored=encrypted(row.bytes);
  const export1=(await v.exportEncrypted()).value,export2=(await v.exportEncrypted()).value;
  assert.equal((await v.write(fixture("fixture-two"),1)).ok,true);
  assert.equal(new Set([stored,encrypted(export1),encrypted(export2),encrypted(row.bytes)].map(e=>e.nonce_b64)).size,4);
  row=undefined;const clean=new BrowserVault();await clean.unlock("different-synthetic-pass");
  assert.equal((await clean.restoreEncrypted(export1,pass,0)).ok,true);
  assert.equal((await clean.read()).value.snapshot.fixtureId,"fixture-one");
});
test("transaction-model: errors fail closed, quota leaves committed bytes unchanged",async()=>{
  const v=await seed(),old=structuredClone(row);
  failNextWrite=true;assert.equal((await v.write(fixture("fixture-two"),1)).code,"QuotaExceeded");assert.deepEqual(row,old);
  assert.equal((await v.write({...fixture("fixture-two"),amount:123},1)).code,"InvalidInput");
  const backup=(await v.exportEncrypted()).value;
  assert.equal((await v.restoreEncrypted(backup,"wrong synthetic pass",1)).code,"AuthenticationFailed");
  assert.deepEqual(row,old);
  assert.equal((await v.requestPersistence()).value.granted,false);
  row=undefined;assert.equal((await v.read()).code,"StorageEvicted");assert.equal((await v.read()).code,"Locked");
});
test("transaction-model: delete tombstone invalidates another unlocked instance",async()=>{
  const v=await seed(),second=new BrowserVault();await second.unlock(pass);
  assert.equal((await v.remove(1)).value,2);assert.equal(row.bytes,null);
  assert.equal((await second.read()).code,"Conflict");
  assert.equal((await second.unlock(pass)).ok,true);
  assert.equal((await second.read()).value.snapshot,null);
  assert.equal((await second.write(fixture("fixture-new"),2)).value,3);
});
