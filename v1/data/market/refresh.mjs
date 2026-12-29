// Operator CLI, fixed source allowlist, no customer information is transmitted.
import {createEvidenceStore,seedEvidence,fetchWorldBank,SERIES} from './evidence.mjs';
import {resolve,dirname} from 'node:path';import {mkdirSync} from 'node:fs';import {fileURLToPath} from 'node:url';
const path=(process.env.INVESTMENT_V1_DB||resolve(dirname(fileURLToPath(import.meta.url)),'../../.local/investment-v1.sqlite'))+'.market.sqlite';
mkdirSync(dirname(path),{recursive:true,mode:0o700});
const db=createEvidenceStore(path);let failures=0;
try {seedEvidence(db);for(const id of Object.keys(SERIES)){try{const raw=await fetchWorldBank(id);const r=db.ingest(id,raw,new Date().toISOString().slice(0,10));console.log(id,JSON.stringify(r))}catch(e){failures++;console.error(id,'FETCH_OR_VALIDATION_FAILED',e.name)}}}finally{db.close()}
if(failures)process.exitCode=1;
