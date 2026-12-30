// Interface only; no real user data, no plaintext persistence, no network/analytics.
export const VaultErrors=Object.freeze(["Locked","InvalidPassphrase","CorruptedPayload","AuthenticationFailed","MigrationRequired","UnsupportedFutureVersion","QuotaExceeded","StorageUnavailable","StorageEvicted","Conflict","InvalidInput"]);
export function error(code) {
  if(!VaultErrors.includes(code))throw new Error("unrecognized failure");
  return Object.freeze({ok:false,code});
}
export function ok(value=null) {return {ok:true,value};}
export class VaultStoragePort {
  // All methods async: result = {ok:true,value} or {ok:false,code}, no raw exceptions or payload logs.
  async status(){throw new Error("abstract")}
  async unlock(_passphrase){throw new Error("abstract")}
  async lock(){throw new Error("abstract")}
  async read(){throw new Error("abstract")}
  async write(_snapshot,_expectedRevision){throw new Error("abstract")}
  async exportEncrypted(){throw new Error("abstract")}
  async restoreEncrypted(_bytes,_passphrase,_expectedRevision){throw new Error("abstract")}
  async requestPersistence(){throw new Error("abstract")}
  async remove(_expectedRevision){throw new Error("abstract")}
}
// Fixture implementation in memory only, no password verification/crypto claim.
// Never use with real data; export/restore explicitly not supported.
export class FixtureVaultStorage extends VaultStoragePort {
  #locked=true;#revision=0;#data=null;
  async status(){return ok({mode:"SYNTHETIC_VOLATILE",locked:this.#locked,revision:this.#revision})}
  async unlock(passphrase){if(passphrase!=="SYNTHETIC_FIXTURE_ONLY")return error("InvalidPassphrase");this.#locked=false;return ok()}
  async lock(){this.#locked=true;return ok()}
  async read(){return this.#locked?error("Locked"):ok({revision:this.#revision,snapshot:structuredClone(this.#data)})}
  async write(snapshot,expectedRevision){
    if(this.#locked)return error("Locked");
    if(expectedRevision!==this.#revision)return error("Conflict");
    if(!snapshot||snapshot.mode!=="SYNTHETIC"||Object.keys(snapshot).some(k=>!["mode","fixtureId"].includes(k))||typeof snapshot.fixtureId!=="string"||!/^fixture-[a-z0-9-]{1,48}$/.test(snapshot.fixtureId))return error("InvalidInput");
    this.#data=structuredClone(snapshot);this.#revision++;return ok(this.#revision)
  }
  async exportEncrypted(){return error(this.#locked?"Locked":"StorageUnavailable")}
  async restoreEncrypted(){return error(this.#locked?"Locked":"StorageUnavailable")}
  async requestPersistence(){return error("StorageUnavailable")}
  async remove(expectedRevision){if(this.#locked)return error("Locked");if(expectedRevision!==this.#revision)return error("Conflict");this.#data=null;this.#revision++;return ok(this.#revision)}
}
