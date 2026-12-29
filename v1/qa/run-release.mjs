// Portable, no-network local regression runner. Does not pass production gate.
import {spawnSync} from 'node:child_process';
import {dirname,resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
const root=resolve(dirname(fileURLToPath(import.meta.url)),'../..');
const suites=['platform/identity/identity.test.mjs','platform/app/handler.test.mjs','platform/app/platform.test.mjs','platform/qa/identity-http.test.mjs','v1/data/local-data.test.mjs','v1/identity/dev-identity.test.mjs','v1/qa/http-integration.test.mjs','platform/app/recovery.test.mjs','platform/payment/payment.test.mjs','v1/data/portfolio.test.mjs','v1/research/research.test.mjs','v1/ui/recovery-ui.test.mjs','v1/qa/recovery-independent.test.mjs','v1/product/decision.test.mjs','v1/product/workflows.test.mjs','v1/qa/product-experience-independent.test.mjs','v1/data/market/evidence.test.mjs','v1/qa/dossier-evidence.test.mjs'];
for(const args of [['--test',...suites],['v1/ui/smoke.cjs'],['v1/ui/commercial-smoke.cjs']]){
 const result=spawnSync(process.execPath,args,{cwd:root,stdio:'inherit'});if(result.status!==0)process.exit(result.status??1)
}
console.log('LOCAL_FUNCTIONAL_DEVELOPMENT_REGRESSION_PASS');
console.log('PRODUCTION_ACCEPTANCE=BLOCKED; postgres, actual IdP/MFA, real provider, sustained load, browser runtime, independent pentest and recovery gates separate.');
