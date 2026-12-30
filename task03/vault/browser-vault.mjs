// T03.05-A: persistent SYNTHETIC fixture adapter for actual secure-context browsers.
// The vault never receives actual personal holdings or profiles; G09 remains open.
import {VaultStoragePort,error,ok} from "../qa/vault-port.mjs";
import {fixtureEnvelope as crypt} from "./crypto.mjs";
const DB="investment-02-synthetic-browser-v1", STORE="encrypted-fixtures", SLOT="vault", LIMIT=1_000_000;
const empty=()=>({revision:0,epoch:null,bytes:null});
function tagged(code){return Object.assign(new Error(code),{vaultCode:code})}
function mapError(e){return error(e?.vaultCode||(e?.name==="QuotaExceededError"?"QuotaExceeded":"StorageUnavailable"))}
function epoch(){return Array.from(crypt.random(16),x=>x.toString(16).padStart(2,"0")).join("")}
function validateRecord(row){
  if(row===undefined)return empty();
  if(!row||Object.keys(row).sort().join(",")!=="bytes,epoch,revision"||!Number.isSafeInteger(row.revision)||row.revision<1||typeof row.epoch!=="string"||! /^[0-9a-f]{32}$/.test(row.epoch)||!(row.bytes===null||(row.bytes instanceof Uint8Array&&row.bytes.length>0&&row.bytes.length<=LIMIT)))throw tagged("CorruptedPayload");
  return row;
}
function same(a,b){
  return a.revision===b.revision&&a.epoch===b.epoch&&(a.bytes===null? b.bytes===null:b.bytes!==null&&a.bytes.length===b.bytes.length&&a.bytes.every((x,i)=>x===b.bytes[i]));
}
function openDb(){
  if(!globalThis.isSecureContext||!globalThis.indexedDB||!globalThis.crypto?.subtle)return Promise.reject(tagged("StorageUnavailable"));
  return new Promise((resolve,reject)=>{
    const req=indexedDB.open(DB,1);
    let expired=false;
    const timer=setTimeout(()=>{expired=true;reject(tagged("StorageUnavailable"))},3000);
    req.onupgradeneeded=()=>{if(!req.result.objectStoreNames.contains(STORE))req.result.createObjectStore(STORE)};
    req.onblocked=()=>{clearTimeout(timer);expired=true;reject(tagged("StorageUnavailable"))};
    req.onerror=()=>{clearTimeout(timer);reject(req.error)};
    req.onsuccess=()=>{clearTimeout(timer);const db=req.result;if(expired){db.close();return}db.onversionchange=()=>db.close();resolve(db)};
  });
}
async function readSlot(){
  const db=await openDb();
  try{return await new Promise((resolve,reject)=>{
    const tx=db.transaction(STORE,"readonly"),req=tx.objectStore(STORE).get(SLOT);
    let row;
    req.onsuccess=()=>{row=req.result};
    tx.oncomplete=()=>{try{resolve(validateRecord(row))}catch(e){reject(e)}};
    tx.onabort=()=>reject(tx.error||req.error||tagged("StorageUnavailable"));
  })}finally{db.close()}
}
// One READWRITE transaction across the entire read/compare/put sequence. IndexedDB
// serializes transactions from every tab touching this store. No crypto await inside tx.
async function compareAndSwap(oldRow,nextRow){
  const db=await openDb();
  try{return await new Promise((resolve,reject)=>{
    const tx=db.transaction(STORE,"readwrite",{durability:"strict"}),store=tx.objectStore(STORE),req=store.get(SLOT);
    let failure=null;
    req.onsuccess=()=>{
      try{
        const actual=validateRecord(req.result);
        if(!same(actual,oldRow)){failure=tagged("Conflict");tx.abort();return}
        store.put(nextRow,SLOT);
      }catch(e){failure=e;try{tx.abort()}catch{}}
    };
    tx.oncomplete=()=>resolve();
    tx.onabort=()=>reject(failure||tx.error||req.error||tagged("StorageUnavailable"));
  })}finally{db.close()}
}
export class BrowserVault extends VaultStoragePort{
  #key=null;#salt=null;#iterations=crypt.iterations;#epoch=null;#revision=0;#hasData=false;#busy=false;
  async #run(fn){
    if(this.#busy)return error("Conflict");
    this.#busy=true;try{return await fn()}catch(e){return mapError(e)}finally{this.#busy=false}
  }
  #clear(){this.#key=null;this.#salt=null;this.#epoch=null;this.#revision=0;this.#hasData=false;this.#iterations=crypt.iterations}
  #set(key,salt,iterations,row){this.#key=key;this.#salt=salt;this.#iterations=iterations;this.#epoch=row.epoch;this.#revision=row.revision;this.#hasData=row.bytes!==null}
  #context(row){
    if(this.#epoch!==row.epoch){return error(this.#epoch===null?"Conflict":"StorageEvicted")}
    if(this.#revision>row.revision)return error("StorageEvicted");
    return ok();
  }
  async #authenticated(){
    if(!this.#key)return error("Locked");
    let row;try{row=await readSlot()}catch(e){this.#clear();throw e}
    const context=this.#context(row);
    if(!context.ok){this.#clear();return context}
    if(row.bytes===null){
      if(row.revision!==this.#revision){this.#clear();return error("Conflict")}
      if(this.#hasData){this.#clear();return error("CorruptedPayload")}
      return ok({row,p:null});
    }
    const decrypted=await crypt.openWithKey(row.bytes,this.#key,this.#salt,this.#iterations);
    if(!decrypted.ok){this.#clear();return decrypted}
    if(decrypted.value.revision!==row.revision){this.#clear();return error("CorruptedPayload")}
    this.#revision=row.revision;this.#hasData=true;return ok({row,p:decrypted.value});
  }
  async status(){
    return this.#run(async()=>{
      const row=await readSlot();
      if(this.#key){const context=this.#context(row);if(!context.ok){this.#clear();return context}}
      let persisted=null;
      try{persisted=await globalThis.navigator?.storage?.persisted?.()??null}catch{}
      return ok({mode:"SYNTHETIC_ENCRYPTED_INDEXEDDB",locked:!this.#key,revision:row.revision,hasData:row.bytes!==null,persisted});
    })
  }
  async unlock(pass){
    return this.#run(async()=>{
      if(this.#key)return error("Conflict");
      const row=await readSlot();
      if(typeof pass!=="string"||pass.length<12||pass.length>256)return error("InvalidPassphrase");
      if(row.bytes!==null){
        const result=await crypt.unseal(row.bytes,pass);
        if(!result.ok)return result;
        if(result.value.p.revision!==row.revision)return error("CorruptedPayload");
        this.#set(result.value.key,result.value.salt,result.value.iterations,row);return ok();
      }
      const salt=crypt.random(16),key=await crypt.keyFor(pass,salt,crypt.iterations);
      this.#set(key,salt,crypt.iterations,row);return ok();
    })
  }
  async lock(){if(this.#busy)return error("Conflict");this.#clear();return ok()}
  async read(){return this.#run(async()=>{
    const r=await this.#authenticated();return r.ok?ok({revision:r.value.row.revision,snapshot:r.value.p}):r
  })}
  async write(snapshot,expected){
    return this.#run(async()=>{
      const r=await this.#authenticated();if(!r.ok)return r;
      const {row}=r.value;
      if(expected!==row.revision)return error("Conflict");
      let p;
      try{
        if(!snapshot||Object.keys(snapshot).sort().join(",")!=="fixtureId,mode")return error("InvalidInput");
        p={...snapshot,revision:row.revision+1};crypt.validateFixture(p)
      }catch{return error("InvalidInput")}
      const bytes=await crypt.sealWithKey(p,this.#key,this.#salt,this.#iterations);
      const next={revision:p.revision,epoch:row.epoch||epoch(),bytes};
      await compareAndSwap(row,next);this.#epoch=next.epoch;this.#revision=next.revision;this.#hasData=true;return ok(next.revision);
    })
  }
  async exportEncrypted(){
    return this.#run(async()=>{
      const r=await this.#authenticated();if(!r.ok)return r;if(r.value.p===null)return error("StorageUnavailable");
      // A new encryption operation, not a byte-for-byte copy of stored envelope.
      return ok(await crypt.sealWithKey(r.value.p,this.#key,this.#salt,this.#iterations));
    })
  }
  async restoreEncrypted(bytes,pass,expected){
    return this.#run(async()=>{
      const r=await this.#authenticated();if(!r.ok)return r;
      const {row}=r.value;if(expected!==row.revision)return error("Conflict");
      const restored=await crypt.unseal(bytes,pass);if(!restored.ok)return restored;
      const {key,salt,iterations}=restored.value,p={...restored.value.p,revision:row.revision+1};
      crypt.validateFixture(p);
      const fresh=await crypt.sealWithKey(p,key,salt,iterations);
      const next={revision:p.revision,epoch:row.epoch||epoch(),bytes:fresh};
      await compareAndSwap(row,next);this.#set(key,salt,iterations,next);return ok(next.revision);
    })
  }
  async requestPersistence(){
    return this.#run(async()=>{
      if(!globalThis.isSecureContext||typeof navigator.storage?.persist!=="function")return error("StorageUnavailable");
      const granted=await navigator.storage.persist(),persisted=await navigator.storage.persisted();
      return ok({granted,persisted});
    })
  }
  async remove(expected){
    return this.#run(async()=>{
      const r=await this.#authenticated();if(!r.ok)return r;
      const {row}=r.value;if(expected!==row.revision)return error("Conflict");
      if(!Number.isSafeInteger(row.revision+1))return error("InvalidInput");
      const next={revision:row.revision+1,epoch:row.epoch||epoch(),bytes:null};
      await compareAndSwap(row,next);this.#clear();return ok(next.revision);
    })
  }
}
