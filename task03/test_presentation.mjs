import assert from "node:assert/strict";
import {tomanText,persianDateParts} from "./contracts/presentation.mjs";
const tests=[
 ["exact toman and remainder",()=>{assert.equal(tomanText(252291025),"25229102.5");assert.equal(tomanText(1),"0.1");assert.equal(tomanText(10),"1")}],
 ["max safe integer roundtrip",()=>{const v=JSON.parse('{"value":9007199254740991}').value;assert.equal(tomanText(v),"900719925474099.1");assert.throws(()=>tomanText(9007199254740992));assert.throws(()=>tomanText(1.2))}],
 ["Tehran Nowruz boundary",()=>{assert.deepEqual(persianDateParts("2026-03-20T20:29:59Z"),{year:"1404",month:"12",day:"29"});assert.deepEqual(persianDateParts("2026-03-20T20:30:00Z"),{year:"1405",month:"01",day:"01"})}],
 ["UTC only and invalid calendar",()=>{assert.throws(()=>persianDateParts("2026-03-21T00:00:00+03:30"));assert.throws(()=>persianDateParts("2026-02-31T00:00:00Z"))}]
];
for(const [name,run] of tests){run();console.log("PASS",name)}
console.log(tests.length+" presentation tests passed. Reference only, not UI acceptance.");
