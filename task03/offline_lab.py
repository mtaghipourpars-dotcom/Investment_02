"""Isolated local research transport. Same financial facade, no accounts or storage."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit
from http.server import ThreadingHTTPServer
import zoneinfo

ROOT=Path(__file__).resolve().parent
if (ROOT/"tzdata/Asia/Tehran").is_file():
    zoneinfo.reset_tzpath([str(ROOT/"tzdata")])

from web_server import Handler, STATIC
from backend.release_gate import load_gate, enforce_profile, GateBlocked

PATHS={"/experience","/web/customer.mjs","/web/customer.css","/web/copy.fa.json",
       "/web/fonts/NotoSansArabic-Regular.woff2","/web/fonts/NotoSansArabic-Bold.woff2"}
MAX_BODY=65536

def _pairs(items):
    d=dict(items)
    if len(d)!=len(items):raise ValueError("duplicate key")
    return d

class LabHandler(Handler):
    def _gate(self):
        try:
            g=load_gate(mirror_only=self.server.mirror_only)
            if g!=self.server.gate:raise GateBlocked("restart after config change")
            return g
        except GateBlocked:return None
    def do_GET(self):
        if not self._host():return self._json(403,{"error":"FORBIDDEN"})
        path=urlsplit(self.path).path
        gate=self._gate()
        if gate is None:return self._json(503,{"error":"EXPERIENCE_GATE_BLOCKED"})
        if path=="/favicon.ico":return self._respond(204,b"")
        if path=="/api/backend/health":return self._json(200,{"mode":"SYNTHETIC_OFFLINE_LAB","live_data":False,"real_storage":False})
        if path=="/api/backend/experience/catalogue":
            from backend.customer_experience import catalogue
            return self._json(200,{"mode":"SYNTHETIC_FIXTURES_ONLY","instruments":catalogue(),"gates":gate,"offline_lab":True})
        if path=="/":path="/experience"
        if path not in PATHS:return self._json(404,{"error":"NOT_FOUND"})
        f,ctype=STATIC[path]
        return self._respond(200,(ROOT/f).read_bytes(),ctype)
    def do_POST(self):
        if not self._host() or self.headers.get("Origin")!=f"http://127.0.0.1:{self.server.server_port}":
            return self._json(403,{"error":"FORBIDDEN"})
        if self.path!="/api/backend/experience/preview":return self._json(404,{"error":"NOT_FOUND"})
        gate=self._gate()
        if gate is None:return self._json(503,{"error":"EXPERIENCE_GATE_BLOCKED"})
        if self.headers.get_content_type()!="application/json":return self._json(415,{"error":"JSON_REQUIRED"})
        try:
            if self.headers.get("Transfer-Encoding") is not None:raise ValueError("encoding")
            n=int(self.headers.get("Content-Length","0"))
            if not 0<n<=MAX_BODY:return self._json(413,{"error":"INVALID_SIZE"})
            data=json.loads(self.rfile.read(n),object_pairs_hook=_pairs,
                            parse_constant=lambda _: (_ for _ in ()).throw(ValueError("constant")))
            if type(data) is not dict:raise ValueError("input")
            enforce_profile(data,gate)
            from backend.customer_experience import preview
            return self._json(200,preview(data))
        except GateBlocked:return self._json(403,{"error":"EXPERIENCE_GATE_BLOCKED"})
        except (ValueError,TypeError,KeyError,OverflowError,ArithmeticError,RecursionError):return self._json(400,{"error":"EXPERIENCE_INPUT_REJECTED"})

def make_lab(port=8765,*,mirror_only=False):
    gate=load_gate(mirror_only=mirror_only)
    # Import and validate before listening, catch missing runtime assets during preflight.
    from backend.customer_experience import preview
    preview({"preset":"bank","commands":[],"profile":{"tolerance":"","fomo":"","capacity":""},"synthetic_consent":True})
    for path in PATHS:
        if not (ROOT/STATIC[path][0]).is_file():raise RuntimeError("offline asset missing")
    server=ThreadingHTTPServer(("127.0.0.1",port),LabHandler)
    server.mirror_only=mirror_only
    server.gate=gate
    return server

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--port",type=int,default=8765)
    p.add_argument("--mirror-only",action="store_true",help="Disable compass in fictional research only")
    a=p.parse_args()
    with make_lab(a.port,mirror_only=a.mirror_only) as server:
        print(f"OFFLINE SYNTHETIC STUDY ONLY: http://127.0.0.1:{server.server_port}/experience?study=1",flush=True)
        server.serve_forever()
