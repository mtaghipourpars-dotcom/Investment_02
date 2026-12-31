// T03.05-A initial synthetic fixture implementation. Browser Web Crypto APIs,
// exercised under Node Web Crypto; no IndexedDB, deployment or real data.
import {VaultStoragePort,error,ok} from "../qa/vault-port.mjs";
const enc=new TextEncoder(),dec=new TextDecoder("utf-8",{fatal:true});
const VERSION="1.0.0",ITER=600000,MAX=1_000_000;
const KEYS=["schema_version","kind","cipher","kdf","kdf_iterations","salt_b64","nonce_b64","ciphertext_b64","created_at"];
const canonical=x=>JSON.stringify(Object.fromEntries(Object.keys(x).sort().map(k=>[k,x[k]])));
const to64=x=>btoa(String.fromCharCode(...x));
function from64(s,min,max){
  if(typeof s!=="string"||s.length>4*Math.ceil(max/3))throw new Error("invalid");
  const b=Uint8Array.from(atob(s),x=>x.charCodeAt(0));
  if(b.length<min||b.length>max||to64Chunks(b)!==s)throw new Error("invalid");
  return b;
}
function to64Chunks(b){let s="";for(let i=0;i<b.length;i+=32768)s+=String.fromCharCode(...b.subarray(i,i+32768));return btoa(s)}
const random=n=>crypto.getRandomValues(new Uint8Array(n));
async function keyFor(pass,salt,iterations){
  if(typeof pass!=="string"||pass.length<12||pass.length>256)throw new Error("passphrase");
  const src=await crypto.subtle.importKey("raw",enc.encode(pass),"PBKDF2",false,["deriveKey"]);
  return crypto.subtle.deriveKey({name:"PBKDF2",hash:"SHA-256",salt,iterations},src,{name:"AES-GCM",length:256},false,["encrypt","decrypt"]);
}
function validateFixture(p){
  if(!p||typeof p!=="object"||Object.keys(p).sort().join(",")!=="fixtureId,mode,revision"||p.mode!=="SYNTHETIC"||typeof p.fixtureId!=="string"||!/^fixture-[a-z0-9-]{1,48}$/.test(p.fixtureId)||!Number.isSafeInteger(p.revision)||p.revision<1)throw new Error("fixture");
}
function header(e){return Object.fromEntries(KEYS.filter(k=>k!=="ciphertext_b64").map(k=>[k,e[k]]))}
function parse(bytes,kind="INVESTMENT02_ENCRYPTED_VAULT"){
  if(!(bytes instanceof Uint8Array)||!bytes.length||bytes.length>MAX)throw new Error("size");
  const text=dec.decode(bytes),e=JSON.parse(text);
  if(!e||typeof e!=="object"||typeof e.schema_version!=="string")throw new Error("version");
  if(e.schema_version!==VERSION){
    if(!/^\d{1,6}\.\d{1,6}\.\d{1,6}$/.test(e.schema_version))throw new Error("version");
    const a=e.schema_version.split(".").map(Number);
    const future=a[0]>1||(a[0]===1&&(a[1]>0||a[2]>0));
    return {code:future?"UnsupportedFutureVersion":"MigrationRequired"};
  }
  if(Object.keys(e).sort().join(",")!==[...KEYS].sort().join(",")||canonical(e)!==text)throw new Error("structure");
  if(e.kind!==kind||e.cipher!=="AES-256-GCM"||e.kdf!=="PBKDF2-SHA256"||!Number.isSafeInteger(e.kdf_iterations)||e.kdf_iterations<ITER||e.kdf_iterations>5000000||typeof e.created_at!=="string"||!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d{1,6})?Z$/.test(e.created_at)||!Number.isFinite(Date.parse(e.created_at)))throw new Error("header");
  const salt=from64(e.salt_b64,16,64),nonce=from64(e.nonce_b64,12,12),ciphertext=from64(e.ciphertext_b64,16,MAX);
  return {e,salt,nonce,ciphertext};
}
async function sealWithKey(p,key,salt,iterations,validate=validateFixture,kind="INVESTMENT02_ENCRYPTED_VAULT"){
  validate(p);
  const nonce=random(12);
  const h={schema_version:VERSION,kind,cipher:"AES-256-GCM",kdf:"PBKDF2-SHA256",kdf_iterations:iterations,salt_b64:to64(salt),nonce_b64:to64(nonce),created_at:new Date().toISOString()};
  const sealed=await crypto.subtle.encrypt({name:"AES-GCM",iv:nonce,additionalData:enc.encode(canonical(h))},key,enc.encode(canonical(p)));
  const bytes=enc.encode(canonical({...h,ciphertext_b64:to64Chunks(new Uint8Array(sealed))}));
  if(bytes.length>MAX)throw new Error("size");return bytes;
}
async function unseal(bytes,pass,validate=validateFixture,kind="INVESTMENT02_ENCRYPTED_VAULT"){
  let r;
  try{r=parse(bytes,kind);if(r.code)return error(r.code)}catch{return error("CorruptedPayload")}
  try{
    const key=await keyFor(pass,r.salt,r.e.kdf_iterations);
    const raw=await crypto.subtle.decrypt({name:"AES-GCM",iv:r.nonce,additionalData:enc.encode(canonical(header(r.e)))},key,r.ciphertext);
    const p=JSON.parse(dec.decode(raw));validate(p);
    return ok({p,key,salt:r.salt,iterations:r.e.kdf_iterations})
  }catch{return error("AuthenticationFailed")} // AEAD cannot distinguish bad passphrase from tampered ciphertext safely
}
export class EncryptedMemoryVault extends VaultStoragePort{
  #bytes=null;#key=null;#salt=null;#iterations=ITER;#revision=0;#data=null;#busy=false;
  async status(){return ok({mode:"SYNTHETIC_ENCRYPTED_MEMORY",locked:!this.#key,revision:this.#revision})}
  async unlock(pass){
    if(this.#key||this.#busy)return error("Conflict");
    this.#busy=true;try{
    if(this.#bytes){
      const res=await unseal(this.#bytes,pass);if(!res.ok)return res;
      this.#key=res.value.key;this.#salt=res.value.salt;this.#iterations=res.value.iterations;this.#data=res.value.p;
      return ok()
    }
    try{const salt=random(16),key=await keyFor(pass,salt,ITER);this.#salt=salt;this.#key=key;return ok()}catch{return error("InvalidPassphrase")}
    }finally{this.#busy=false}
  }
  async lock(){if(this.#busy)return error("Conflict");this.#key=null;this.#salt=null;this.#data=null;return ok()}
  async read(){return this.#key?ok({revision:this.#revision,snapshot:structuredClone(this.#data)}):error("Locked")}
  async write(snapshot,expected){
    if(!this.#key)return error("Locked");
    if(expected!==this.#revision||this.#busy)return error("Conflict");
    let p;
    try{if(!snapshot||Object.keys(snapshot).sort().join(",")!=="fixtureId,mode")return error("InvalidInput");p={...snapshot,revision:this.#revision+1};validateFixture(p)}catch{return error("InvalidInput")}
    this.#busy=true;try{const bytes=await sealWithKey(p,this.#key,this.#salt,this.#iterations);this.#bytes=bytes;this.#data=p;this.#revision++;return ok(this.#revision)}catch{return error("StorageUnavailable")}finally{this.#busy=false}
  }
  async exportEncrypted(){return !this.#key?error("Locked"):this.#bytes?ok(this.#bytes.slice()):error("StorageUnavailable")}
  async restoreEncrypted(bytes,pass,expected){
    if(!this.#key)return error("Locked");
    if(expected!==this.#revision||this.#busy)return error("Conflict");
    this.#busy=true;try{const result=await unseal(bytes,pass);if(!result.ok)return result;
    // Authenticate before replacement; re-seal with target monotonic revision and a fresh nonce.
    try{
      const p={...result.value.p,revision:this.#revision+1};
      const next=await sealWithKey(p,result.value.key,result.value.salt,result.value.iterations);
      this.#bytes=next;this.#key=result.value.key;this.#salt=result.value.salt;this.#iterations=result.value.iterations;this.#data=p;this.#revision++;return ok(this.#revision)
    }catch{return error("StorageUnavailable")}
    }finally{this.#busy=false}
  }
  async requestPersistence(){return error("StorageUnavailable")} // Not an IndexedDB/browser implementation.
  async remove(expected){if(!this.#key)return error("Locked");if(expected!==this.#revision||this.#busy)return error("Conflict");this.#bytes=null;this.#data=null;this.#revision++;await this.lock();return ok(this.#revision)}
}

// Browser adapter reuses the frozen fixture envelope and derivation rules.
// Helpers are for storage adapter use only; no session password persisted.
async function openWithKey(bytes,key,salt,iterations,validate=validateFixture,kind="INVESTMENT02_ENCRYPTED_VAULT"){
  let r;
  try{r=parse(bytes,kind);if(r.code)return error(r.code)}catch{return error("CorruptedPayload")}
  try{
    if(r.e.kdf_iterations!==iterations || r.salt.length!==salt.length || r.salt.some((x,i)=>x!==salt[i]))return error("AuthenticationFailed");
    const plain=await crypto.subtle.decrypt({name:"AES-GCM",iv:r.nonce,additionalData:enc.encode(canonical(header(r.e)))},key,r.ciphertext);
    const p=JSON.parse(dec.decode(plain));validate(p);
    return ok(p);
  }catch{return error("AuthenticationFailed")}
}
export const fixtureEnvelope=Object.freeze({iterations:ITER,random,keyFor,validateFixture,sealWithKey,unseal,openWithKey});

// Separate authenticated envelope kind and strict domain validator; old fixture codec unchanged.
export function makeDossierEnvelope(validate){
  const kind="INVESTMENT02_SYNTHETIC_DOSSIER";
  return Object.freeze({iterations:ITER,random,keyFor,validateFixture:validate,
    sealWithKey:(p,key,salt,i)=>sealWithKey(p,key,salt,i,validate,kind),
    unseal:(bytes,pass)=>unseal(bytes,pass,validate,kind),
    openWithKey:(bytes,key,salt,i)=>openWithKey(bytes,key,salt,i,validate,kind)});
}
