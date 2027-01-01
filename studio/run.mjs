import { spawn, spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { readFileSync, readdirSync, mkdtempSync, rmSync, existsSync } from 'node:fs';
import { homedir, tmpdir } from 'node:os';
import { join, resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { once } from 'node:events';
import assert from 'node:assert/strict';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const task = join(root, 'task03');
const python = process.env.SARANG_PYTHON || (process.platform === 'win32' ? 'python' : 'python3');
const port = 8765;
const base = 'http://127.0.0.1:8765';
const command = process.argv[2] || 'check';
const env = { ...process.env, PYTHONDONTWRITEBYTECODE: '1' };
function fail(code, message) { throw new Error(code + ': ' + message); }
function run(program, args, cwd=root) {
  const r = spawnSync(program, args, {cwd, env, stdio:'inherit', shell:false});
  if (r.error || r.status !== 0) fail('COMMAND_FAILED', program + ' ' + args[0]);
}
function check() {
  if (Number(process.versions.node.split('.')[0]) !== 24) fail('NODE_VERSION', 'Node.js 24.x required');
  const lock=JSON.parse(readFileSync(join(root,'studio/baseline-lock.json'),'utf8'));
  for (const [path, expected] of Object.entries(lock.files)) {
    if (!existsSync(join(root,path))) fail('BASELINE_MISSING',path);
    const bytes=readFileSync(join(root,path));
    const hash=createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex');
    if (hash!==expected) fail('BASELINE_DRIFT',path);
  }
  const probe = spawnSync(python, ['-c', [
    'import sys, importlib.metadata as m, pathlib',
    'assert sys.version_info[:2] == (3,12), "Python 3.12 required"',
    'from zoneinfo import ZoneInfo',
    'ZoneInfo("Asia/Tehran")',
    'for line in pathlib.Path("backend/requirements.txt").read_text().splitlines():',
    ' name, version = line.split("==")',
    ' assert m.version(name) == version, name + " version mismatch"',
    'from backend.api import create_app',
    'from backend.release_gate import load_gate',
    'assert not any(load_gate()["release"].values())',
    'print("Python dependencies, module import and closed gates verified")',
  ].join('\n')], {cwd:task,env,encoding:'utf8',timeout:20000,shell:false});
  if (probe.error || probe.status!==0) fail('PYTHON_RUNTIME_BLOCKED', (probe.stderr||probe.error?.message||'Python 3.12/dependencies unavailable').trim());
  console.log(probe.stdout.trim());
  console.log('BASELINE PASS: '+Object.keys(lock.files).length+' pinned files; local synthetic mode only.');
}
function launch(dataDir) {
  // Do not widen listener, rewrite Host/Origin or weaken CSP to make an embedded preview work.
  if (process.env.PORT && process.env.PORT!==String(port)) fail('PORT_UNSUPPORTED','Fixed localhost origin 127.0.0.1:8765; preview proxy is not approved.');
  return spawn(python,['-m','backend.api','--port',String(port),'--data-dir',dataDir],{cwd:task,env,stdio:'inherit',shell:false});
}
async function request(path, options={}) {
  return fetch(base+path,{...options,signal:AbortSignal.timeout(3000)});
}
async function smoke() {
  // Never connect to a preexisting server or touch its private store.
  try { const r=await request('/api/backend/health'); if(r) fail('PORT_IN_USE','Stop existing server before smoke test'); }
  catch(e) { if(e.message.startsWith('PORT_IN_USE')) throw e; if(e.cause?.code!=='ECONNREFUSED') throw e; }
  const dir=mkdtempSync(join(tmpdir(),'sarang-studio-'));
  let p;
  try {
    p=launch(dir);
    let ok=false;
    for(let i=0;i<60;i++){
      if(p.exitCode!==null) fail('BACKEND_EXIT','Reference server failed');
      try{const r=await request('/api/backend/health');if(r.ok){ok=true;break}}catch{}
      await new Promise(r=>setTimeout(r,200));
    }
    assert.ok(ok,'Backend did not start');
    const health=await (await request('/api/backend/health')).json();
    assert.equal(health.mode,'SYNTHETIC_FIXTURES_ONLY');assert.equal(health.live_data,false);assert.equal(health.real_payment,false);assert.equal(health.personal_allocation,'BLOCKED_BY_GATE');
    const home=await request('/');assert.equal(home.status,200);assert.match(await home.text(),/سارنگ/);assert.match(home.headers.get('content-security-policy'),/frame-ancestors 'none'/);
    assert.equal((await request('/experience')).status,200);
    const cat=await (await request('/api/backend/experience/catalogue')).json();
    assert.equal(cat.gates.live_market,false);assert.equal(cat.gates.real_storage,false);
    const headers={'Content-Type':'application/json','Origin':base};
    const payload={preset:'bank',commands:[],profile:{tolerance:'',fomo:'',capacity:''},synthetic_consent:true};
    const response=await request('/api/backend/experience/preview',{method:'POST',headers,body:JSON.stringify(payload)});
    assert.equal(response.status,200);const view=await response.json();
    assert.equal(view.schema_version,'1.0.0');assert.equal(view.trace_tokens.known_free_irr.value,500000000);
    assert.deepEqual(view.groups.map(x=>x.kind),['OBLIGATION','EMERGENCY_RESERVE','GOAL','FREE']);
    assert.equal((await request('/api/backend/ledger/experience')).status,401);
    assert.equal((await request('/api/backend/experience/preview',{method:'POST',headers:{...headers,Origin:'https://invalid.example'},body:JSON.stringify(payload)})).status,403);
    console.log('STUDIO SMOKE PASS (actual reference HTTP; no Chrome or human acceptance claim)');
  }finally{
    if(p&&p.exitCode===null){p.kill();await once(p,'exit');}
    rmSync(dir,{recursive:true,force:true});
  }
}
async function main(){
  check();
  if(command==='check')return;
  if(command==='smoke')return smoke();
  if(command==='candidate-test'){run(python,['studio-ui/test_candidate.py']);return;}
  if(command==='candidate-http'){const r=spawnSync(python,['studio-ui/test_candidate.py'],{cwd:root,env:{...env,SARANG_CANDIDATE_HTTP_ONLY:'1'},stdio:'inherit'});if(r.status!==0)fail('CANDIDATE_HTTP_FAILED','See output');return;}
  if(command==='oracle'){run(python,['studio/oracle.py','--verify']);return;}
  if(command==='test'){
    const modules=JSON.parse(readFileSync(join(root,'studio/test-plan.json'),'utf8')).task03;
    run(python,['-m','unittest',...modules],task);
    run(python,['-m','unittest','discover'],join(root,'task02'));
    run(process.execPath,['--test',...readdirSync(task).filter(n=>/^test.*\.mjs$/.test(n)).sort().map(n=>join(task,n))]);
    return;
  }
  if(!['start','candidate'].includes(command))fail('INVALID_COMMAND',command);
  if(process.env.PORT && process.env.PORT!==String(port))fail('PORT_UNSUPPORTED','Fixed localhost origin 127.0.0.1:8765; preview proxy is not approved.');
  const p=command==='candidate'?spawn(python,['studio-ui/serve.py'],{cwd:root,env,stdio:'inherit',shell:false}):launch(join(homedir(),'.sarang-studio-synthetic'));
  console.log('Synthetic only. '+base+' and '+base+'/experience; no real financial information.');
  const forward=()=>{if(p.exitCode===null)p.kill();};
  process.once('SIGINT',forward);process.once('SIGTERM',forward);
  const [code,signal]=await once(p,'exit');if(code!==0&&!signal)process.exitCode=code||1;
}
main().catch(e=>{console.error(e.message);process.exitCode=1;});
