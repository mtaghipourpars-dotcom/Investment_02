import copy, hashlib, json, subprocess, sys, tempfile, threading, unittest, zipfile
from pathlib import Path
from urllib.request import build_opener, ProxyHandler, Request
from urllib.error import HTTPError
from .release_gate import ROOT, GateBlocked, load_gate, validate_lock, enforce_profile
from .check_copy_drift import check_transition
from .customer_experience import preview
from offline_lab import make_lab
from pack_offline_lab import pack

PROFILE={"tolerance":"","fomo":"","capacity":""}
PAYLOAD={"preset":"bank","commands":[],"profile":PROFILE,"synthetic_consent":True}

class ReleaseControls(unittest.TestCase):
    def config(self,d):
        root=Path(d);(root/"web").mkdir()
        for p in ("gates.json","web/copy-lock.json","web/copy.fa.json"):
            (root/p).write_bytes((ROOT/p).read_bytes())
        return root
    def test_release_all_denied(self):
        g=load_gate()
        self.assertFalse(any(g["release"].values()))
        self.assertFalse(g["live_market"])
        self.assertFalse(g["real_storage"])
        self.assertTrue(g["study_compass"])
        self.assertFalse(load_gate(mirror_only=True)["study_compass"])
    def test_cannot_flip_any_release_flag(self):
        for flag in load_gate()["release"]:
            with self.subTest(flag=flag),tempfile.TemporaryDirectory() as d:
                r=self.config(d);p=r/"gates.json";cfg=json.loads(p.read_bytes());cfg["release"][flag]=True;p.write_text(json.dumps(cfg))
                with self.assertRaises(GateBlocked):load_gate(r)
    def test_copy_tamper_and_missing_config(self):
        with tempfile.TemporaryDirectory() as d:
            r=self.config(d);p=r/"web/copy.fa.json";p.write_bytes(p.read_bytes()+b" ")
            with self.assertRaises(GateBlocked):load_gate(r)
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(GateBlocked):load_gate(d)
    def test_duplicate_and_invalid_config(self):
        with tempfile.TemporaryDirectory() as d:
            r=self.config(d);p=r/"gates.json";p.write_text('{"runtime":"SYNTHETIC_ONLY","runtime":"LIVE"}')
            with self.assertRaises(GateBlocked):load_gate(r)
    def test_approval_shape_and_drift(self):
        digest="a"*64;old={"status":"APPROVED_G08","sha256":digest,"review_gate":"G08","approved_by":"TEST ONLY","review_id":"TEST1"}
        validate_lock(old,digest)
        updated=old|{"sha256":"b"*64}
        validate_lock(updated,"b"*64)
        with self.assertRaises(GateBlocked):check_transition(old,updated)
        with self.assertRaises(GateBlocked):check_transition(old,updated|{"status":"DRAFT","review_id":None,"approved_by":None})
        check_transition(old,updated|{"review_id":"TEST2"})
        with self.assertRaises(GateBlocked):validate_lock(old|{"review_id":None},digest)
        check_transition(old,old)
    def test_mirror_rejects_nonblank_profile(self):
        gate=load_gate(mirror_only=True);enforce_profile(PAYLOAD,gate)
        with self.assertRaises(GateBlocked):enforce_profile(PAYLOAD|{"profile":PROFILE|{"fomo":"worried"}},gate)

class OfflineLab(unittest.TestCase):
    def setUp(self):
        self.server=make_lab(0,mirror_only=True)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
        self.base=f"http://127.0.0.1:{self.server.server_port}";self.opener=build_opener(ProxyHandler({}))
    def tearDown(self):
        self.server.shutdown();self.server.server_close();self.thread.join()
    def request(self,path,payload=None,headers=None):
        data=None if payload is None else json.dumps(payload).encode()
        h={"Origin":self.base,"Content-Type":"application/json"}|(headers or {})
        try:
            with self.opener.open(Request(self.base+path,data=data,headers=h),timeout=5) as r:return r.status,r.read()
        except HTTPError as e:return e.code,e.read()
    def test_same_financial_projection_and_consent(self):
        status,body=self.request("/api/backend/experience/preview",PAYLOAD)
        self.assertEqual(status,200);self.assertEqual(json.loads(body),preview(PAYLOAD))
        self.assertEqual(self.request("/api/backend/experience/preview",PAYLOAD|{"synthetic_consent":False})[0],400)
    def test_no_sensitive_or_account_paths_and_boundary(self):
        for path in ("/api/backend/ledger","/api/backend/register","/api/backend/dossier","/api/backend/market/FRESH","/web/index.html","/gates.json","/../gates.json"):
            self.assertEqual(self.request(path)[0],404)
        self.assertEqual(self.request("/api/backend/register",{"alias":"fake"})[0],404)
        self.assertEqual(self.request("/api/backend/experience/preview",PAYLOAD,{"Origin":"https://other.invalid"})[0],403)
        self.assertEqual(self.request("/api/backend/experience/catalogue",headers={"Host":"other.invalid"})[0],403)
    def test_mirror_only_control(self):
        d=json.loads(self.request("/api/backend/experience/catalogue")[1])
        self.assertTrue(d["offline_lab"]);self.assertFalse(d["gates"]["study_compass"])
        self.assertEqual(self.request("/api/backend/experience/preview",PAYLOAD|{"profile":PROFILE|{"fomo":"worried"}})[0],403)
    def test_pack_isolated_runtime_and_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);z=p/"lab.zip";pack(z,"test")
            with zipfile.ZipFile(z) as f:f.extractall(p/"unpacked")
            dest=p/"unpacked";manifest=json.loads((dest/"manifest.json").read_bytes())
            self.assertEqual(manifest["mode"],"SYNTHETIC_OFFLINE_LAB")
            for name,digest in manifest["sha256"].items():
                self.assertEqual(hashlib.sha256((dest/name).read_bytes()).hexdigest(),digest)
            result=subprocess.run([sys.executable,"-I","-S","-X","utf8","-c","import sys; sys.path.insert(0,'.'); from offline_lab import make_lab; s=make_lab(0); s.server_close()"],cwd=dest,capture_output=True,text=True,timeout=20)
            self.assertEqual(result.returncode,0,result.stderr)
