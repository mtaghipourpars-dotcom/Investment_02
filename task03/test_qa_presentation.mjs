import assert from "node:assert/strict";
import {persianDateParts} from "./contracts/presentation.mjs";
import {FixtureVaultStorage,VaultErrors} from "./qa/vault-port.mjs";
const dates=[
 ["historical summer boundary", "2021-07-01T19:29:59Z","2021-07-01T19:30:00Z", {year:"1400",month:"04",day:"10"},{year:"1400",month:"04",day:"11"}],
 ["leap Esfand", "2025-03-19T20:30:00Z","2025-03-20T20:30:00Z",{year:"1403",month:"12",day:"30"},{year:"1404",month:"01",day:"01"}],
 ["late UTC rollover","2026-03-21T20:29:59Z","2026-03-21T21:30:00Z",{year:"1405",month:"01",day:"01"},{year:"1405",month:"01",day:"02"}]
];
for(const [name,a,b,x,y] of dates){assert.deepEqual(persianDateParts(a),x);assert.deepEqual(persianDateParts(b),y);console.log("PASS",name)}
const v=new FixtureVaultStorage();
assert.equal((await v.read()).code,"Locked");
assert.equal((await v.unlock("bad")).code,"InvalidPassphrase");
assert.equal((await v.unlock("SYNTHETIC_FIXTURE_ONLY")).ok,true);
assert.equal((await v.write({mode:"REAL",fixtureId:"fixture-1"},0)).code,"InvalidInput");
assert.equal((await v.write({mode:"SYNTHETIC",fixtureId:"fixture-1"},0)).ok,true);
assert.equal((await v.write({mode:"SYNTHETIC",fixtureId:"fixture-2"},0)).code,"Conflict");
assert.equal((await v.read()).value.snapshot.fixtureId,"fixture-1");
assert.equal((await v.exportEncrypted()).code,"StorageUnavailable");
assert.equal((await v.requestPersistence()).code,"StorageUnavailable");
assert.equal((await v.remove(1)).ok,true);
await v.lock();assert.equal((await v.read()).code,"Locked");
assert.ok(["CorruptedPayload","MigrationRequired","UnsupportedFutureVersion","QuotaExceeded","StorageEvicted"].every(e=>VaultErrors.includes(e)));
console.log("PASS vault port lifecycle and failure vocabulary (fixture only)");
console.log("4 QA presentation/port checks passed.");
