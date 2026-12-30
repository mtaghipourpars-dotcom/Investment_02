"""Actual Chromium integration tests for synthetic fixture-only browser vault."""
import json
import os
import shutil
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
try:
    from playwright.sync_api import sync_playwright, Error as PlaywrightError
except ImportError:
    sync_playwright = None
ROOT = Path(__file__).resolve().parent
PASS = "synthetic-passphrase-041"
OTHER = "synthetic-passphrase-042"
CSP = "default-src 'none'; script-src 'self'; connect-src 'none'; base-uri 'none'; object-src 'none'; form-action 'none'; frame-ancestors 'none'; worker-src 'none'"
ALLOW = {"/vault/browser-test.html", "/vault/browser-test.mjs", "/vault/browser-vault.mjs", "/vault/crypto.mjs", "/qa/vault-port.mjs"}
RAW = """async ()=>{const db=await new Promise((ok,no)=>{const q=indexedDB.open('investment-02-synthetic-browser-v1',1);q.onsuccess=()=>ok(q.result);q.onerror=()=>no(q.error)});try{return await new Promise((ok,no)=>{const q=db.transaction('encrypted-fixtures','readonly').objectStore('encrypted-fixtures').get('vault');q.onsuccess=()=>ok(q.result?{revision:q.result.revision,epoch:q.result.epoch,bytes:q.result.bytes===null?null:new TextDecoder().decode(q.result.bytes)}:null);q.onerror=()=>no(q.error)})}finally{db.close()}}"""
class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_): pass
    def do_GET(self):
        if self.path not in ALLOW:
            self.send_error(404); return
        body = (ROOT / self.path[1:]).read_bytes()
        self.send_response(200)
        for k,v in [("Content-Security-Policy",CSP),("X-Content-Type-Options","nosniff"),("Referrer-Policy","no-referrer"),("Cache-Control","no-store"),("Content-Type","text/html; charset=utf-8" if self.path.endswith(".html") else "text/javascript; charset=utf-8"),("Content-Length",str(len(body)))]: self.send_header(k,v)
        self.end_headers(); self.wfile.write(body)
class BrowserVaultTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if sync_playwright is None:
            raise unittest.SkipTest("Playwright unavailable; 10 real-browser cases not executed")
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}/vault/browser-test.html"
        cls.pw = sync_playwright().start()
        installed=Path(cls.pw.chromium.executable_path).is_file()
        cls.chromium = os.getenv("CHROMIUM_PATH") or (None if installed else (shutil.which("chromium") or shutil.which("google-chrome")))
        cls.launch = {"headless": True, "args": ["--no-sandbox"], **({"executable_path": cls.chromium} if cls.chromium else {})}
        try:
            cls.browser = cls.pw.chromium.launch(**cls.launch)
        except PlaywrightError as exc:
            cls.pw.stop(); cls.server.shutdown(); cls.server.server_close()
            raise unittest.SkipTest(f"Chromium launch failed; 10 real-browser cases NOT EXECUTED: {str(exc).splitlines()[0]}") from exc
    @classmethod
    def tearDownClass(cls):
        cls.browser.close(); cls.pw.stop(); cls.server.shutdown(); cls.server.server_close()
    def setUp(self):
        self.ctx = self.browser.new_context()
        self.page = self.open(self.ctx)
    def tearDown(self): self.ctx.close()
    def open(self, context):
        page = context.new_page(); response = page.goto(self.url)
        self.assertEqual(response.status, 200)
        page.wait_for_function("window.vaultReady === true")
        self.assertTrue(page.evaluate("isSecureContext"))
        return page
    def unlock(self, page=None, passphrase=PASS): return (page or self.page).evaluate("p=>vault.unlock(p)", passphrase)
    def write(self, fixture="fixture-alpha", rev=0, page=None): return (page or self.page).evaluate("([f,r])=>vault.write({mode:'SYNTHETIC',fixtureId:f},r)", [fixture, rev])
    def read(self, page=None): return (page or self.page).evaluate("()=>vault.read()")
    def exported(self, page=None): return (page or self.page).evaluate("async()=>{const r=await vault.exportEncrypted();return r.ok?{ok:true,bytes:Array.from(r.value)}:r}")
    def restore(self, page, raw, expected, passphrase=PASS): return page.evaluate("([b,p,r])=>vault.restoreEncrypted(Uint8Array.from(b),p,r)", [raw, passphrase, expected])
    def seed(self):
        self.assertTrue(self.unlock()["ok"])
        self.assertEqual(self.write(), {"ok": True, "value": 1})
    def test_persistent_real_browser_profile_relaunch(self):
        with tempfile.TemporaryDirectory() as profile:
            persistent = self.pw.chromium.launch_persistent_context(profile, **self.launch)
            try:
                first = self.open(persistent)
                timing=first.evaluate("async p=>{const t=performance.now();const r=await vault.unlock(p);return {r,ms:performance.now()-t}}",PASS)
                self.assertTrue(timing["r"]["ok"])
                self.assertEqual(self.write(page=first)["value"],1)
                print(f"Chromium desktop initial PBKDF2 observed {timing['ms']:.1f} ms (not mobile benchmark)")
            finally: persistent.close()
            persistent = self.pw.chromium.launch_persistent_context(profile, **self.launch)
            try:
                second = self.open(persistent)
                self.assertEqual(self.read(second)["code"],"Locked")
                self.assertEqual(self.unlock(second, OTHER)["code"],"AuthenticationFailed")
                self.assertTrue(self.unlock(second)["ok"])
                self.assertEqual(self.read(second)["value"]["snapshot"]["fixtureId"],"fixture-alpha")
            finally: persistent.close()
    def test_two_tabs_concurrent_conflict_and_no_lost_write(self):
        self.seed(); second = self.open(self.ctx)
        self.assertTrue(self.unlock(second)["ok"])
        for p,fixture in [(self.page,"fixture-tab-a"),(second,"fixture-tab-b")]:
            p.evaluate("""f=>{window.pendingWrite=new Promise(resolve=>{
                const ch=new BroadcastChannel('test-race');
                ch.onmessage=e=>{if(e.data==='go'){ch.close();resolve(vault.write({mode:'SYNTHETIC',fixtureId:f},1))}}
            });return true}""",fixture)
        self.page.evaluate("()=>{const ch=new BroadcastChannel('test-race');ch.postMessage('go');ch.close()}")
        results=[p.evaluate("()=>window.pendingWrite") for p in (self.page,second)]
        self.assertEqual(sum(r["ok"] for r in results),1,results)
        self.assertEqual({r.get("code") for r in results if not r["ok"]},{"Conflict"})
        actual=self.read(self.page)
        self.assertTrue(actual["ok"]); self.assertEqual(actual["value"]["revision"],2)
        winner="fixture-tab-a" if results[0]["ok"] else "fixture-tab-b"
        self.assertEqual(actual["value"]["snapshot"]["fixtureId"],winner)
        self.assertEqual(self.read(second)["value"]["snapshot"]["fixtureId"],winner)
        self.assertEqual(self.write("fixture-blind",1,page=second)["code"],"Conflict")
    def test_fresh_nonce_on_every_write_and_new_export_no_cleartext(self):
        self.seed(); raw1=self.page.evaluate(RAW); ex1=self.exported(); ex2=self.exported()
        self.assertTrue(ex1["ok"] and ex2["ok"])
        self.assertEqual(self.write("fixture-beta",1)["value"],2)
        raw2=self.page.evaluate(RAW)
        envs=[json.loads(raw1["bytes"]),json.loads(bytes(ex1["bytes"])),json.loads(bytes(ex2["bytes"])),json.loads(raw2["bytes"])]
        self.assertEqual(len({e["nonce_b64"] for e in envs}),4)
        self.assertTrue(all(e["salt_b64"]==envs[0]["salt_b64"] for e in envs))
        self.assertTrue(all(e["cipher"]=="AES-256-GCM" for e in envs))
        self.assertNotIn("fixture-alpha",raw1["bytes"]); self.assertNotIn("fixture-beta",raw2["bytes"]); self.assertNotIn(PASS,raw1["bytes"])
        self.assertEqual(self.page.evaluate("()=>[localStorage.length,sessionStorage.length]"),[0,0])
        self.assertEqual(self.page.evaluate("async()=>await caches.keys()"),[])
        self.assertEqual(self.page.evaluate("async()=> (await navigator.serviceWorker.getRegistrations()).length"),0)
        self.assertEqual(self.page.evaluate("()=>vault.write({mode:'REAL',fixtureId:'fixture-x'},2)")["code"],"InvalidInput")
        self.assertEqual(self.page.evaluate("()=>vault.write({mode:'SYNTHETIC',fixtureId:'fixture-x',amount:12345},2)")["code"],"InvalidInput")
    def test_backup_restore_in_clean_isolated_browser_context(self):
        self.seed(); self.assertEqual(self.write("fixture-recovery",1)["value"],2); backup=self.exported()["bytes"]
        original_nonce=json.loads(bytes(backup))["nonce_b64"]
        isolated=self.browser.new_context()
        try:
            new=self.open(isolated); s=new.evaluate("()=>vault.status()")
            self.assertTrue(s["ok"]); self.assertEqual(s["value"]["revision"],0); self.assertFalse(s["value"]["hasData"])
            self.assertTrue(self.unlock(new,OTHER)["ok"])
            self.assertEqual(self.restore(new,backup,0),{"ok":True,"value":1})
            self.assertEqual(self.read(new)["value"]["snapshot"]["fixtureId"],"fixture-recovery")
            self.assertNotEqual(json.loads(new.evaluate(RAW)["bytes"])["nonce_b64"],original_nonce)
            self.assertTrue(new.evaluate("()=>vault.lock()")["ok"])
            self.assertEqual(self.unlock(new,OTHER)["code"],"AuthenticationFailed")
            self.assertTrue(self.unlock(new)["ok"])
            self.assertEqual(self.read(new)["value"]["snapshot"]["fixtureId"],"fixture-recovery")
        finally: isolated.close()
    def test_invalid_backup_and_future_schema_do_not_replace_record(self):
        self.seed(); original=self.page.evaluate(RAW); raw=self.exported()["bytes"]
        self.assertEqual(self.restore(self.page,raw,1,OTHER)["code"],"AuthenticationFailed")
        envelope=json.loads(bytes(raw)); tampered=dict(envelope); c=tampered["ciphertext_b64"]
        tampered["ciphertext_b64"]=("A" if c[0]!="A" else "B")+c[1:]
        t=list(json.dumps(tampered,sort_keys=True,separators=(",",":")).encode())
        self.assertEqual(self.restore(self.page,t,1)["code"],"AuthenticationFailed")
        self.assertEqual(self.restore(self.page,raw[:20],1)["code"],"CorruptedPayload")
        future=dict(envelope,schema_version="1.1.0"); t=list(json.dumps(future,sort_keys=True,separators=(",",":")).encode())
        self.assertEqual(self.restore(self.page,t,1)["code"],"UnsupportedFutureVersion")
        self.assertEqual(self.page.evaluate(RAW),original)
    def test_eviction_detection_and_persistence_request(self):
        self.seed(); r=self.page.evaluate("()=>vault.requestPersistence()")
        self.assertTrue(r["ok"],r); self.assertIsInstance(r["value"]["granted"],bool); self.assertIsInstance(r["value"]["persisted"],bool)
        print(f"Chromium desktop persistence request: granted={r['value']['granted']}, persisted={r['value']['persisted']} (not guaranteed retention)")
        self.page.evaluate("()=>new Promise((ok,no)=>{const d=indexedDB.deleteDatabase('investment-02-synthetic-browser-v1');d.onsuccess=()=>ok(true);d.onerror=()=>no(d.error)})")
        self.assertEqual(self.read()["code"],"StorageEvicted"); self.assertEqual(self.read()["code"],"Locked")
    def test_cross_tab_removal_tombstone_and_conflict(self):
        self.seed(); second=self.open(self.ctx); self.assertTrue(self.unlock(second)["ok"])
        self.assertEqual(self.page.evaluate("()=>vault.remove(1)"),{"ok":True,"value":2})
        self.assertEqual(self.read(second)["code"],"Conflict")
        self.assertEqual(self.write("fixture-stale",1,second)["code"],"Locked")
        self.assertTrue(self.unlock(second,OTHER)["ok"]); self.assertIsNone(self.read(second)["value"]["snapshot"])
        self.assertEqual(self.write("fixture-new",2,second)["value"],3)
    def test_ephemeral_context_close_discards_fixture(self):
        ephemeral=self.browser.new_context()
        try:
            first=self.open(ephemeral)
            self.assertTrue(self.unlock(first)["ok"])
            self.assertEqual(self.write(page=first)["value"],1)
        finally: ephemeral.close()
        fresh=self.browser.new_context()
        try:
            p=self.open(fresh)
            status=p.evaluate("()=>vault.status()")
            self.assertTrue(status["ok"])
            self.assertFalse(status["value"]["hasData"])
            self.assertEqual(status["value"]["revision"],0)
        finally: fresh.close()

    def test_isolated_contexts_same_passphrase_distinct_salts(self):
        self.seed()
        first=json.loads(bytes(self.exported()["bytes"]))
        other=self.browser.new_context()
        try:
            p=self.open(other)
            self.assertTrue(self.unlock(p)["ok"])
            self.assertEqual(self.write("fixture-isolated",page=p)["value"],1)
            second=json.loads(bytes(self.exported(p)["bytes"]))
            self.assertNotEqual(first["salt_b64"],second["salt_b64"])
            self.assertNotEqual(first["nonce_b64"],second["nonce_b64"])
            self.assertEqual(self.read()["value"]["snapshot"]["fixtureId"],"fixture-alpha")
            self.assertEqual(self.read(p)["value"]["snapshot"]["fixtureId"],"fixture-isolated")
        finally: other.close()

    def test_csp_blocks_inline_script_and_no_external_network(self):
        self.page.evaluate("""()=>{window.cspViolation=false;document.addEventListener('securitypolicyviolation',()=>window.cspViolation=true,{once:true});const s=document.createElement('script');s.text='window.injected=true';document.body.appendChild(s)}""")
        self.page.wait_for_function("window.cspViolation"); self.assertFalse(self.page.evaluate("()=>!!window.injected"))
        external=[]; self.page.on("request", lambda r:external.append(r.url) if not r.url.startswith(self.url.split("/vault/")[0]+"/") else None)
        self.seed(); self.exported(); self.assertEqual(external,[])
if __name__=="__main__": unittest.main(verbosity=2)
