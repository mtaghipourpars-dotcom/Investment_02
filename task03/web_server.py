"""Loopback-only synthetic browser slice. No accounts, real data or server persistence."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import argparse,json
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parent
LIMIT=32768
STATIC={"/web/ledger-ui.mjs":("web/ledger-ui.mjs","text/javascript"),"/web/backend-ui.mjs":("web/backend-ui.mjs","text/javascript"),"/":("web/index.html","text/html"),"/web/index.html":("web/index.html","text/html"),
"/web/fonts/NotoSansArabic-Regular.woff2":("web/fonts/NotoSansArabic-Regular.woff2","font/woff2"),"/web/fonts/NotoSansArabic-Bold.woff2":("web/fonts/NotoSansArabic-Bold.woff2","font/woff2"),"/web/assessment-model.mjs":("web/assessment-model.mjs","text/javascript"),"/web/fit-model.mjs":("web/fit-model.mjs","text/javascript"),"/web/fit-ui.mjs":("web/fit-ui.mjs","text/javascript"),"/web/experience.css":("web/experience.css","text/css"),"/web/experience.mjs":("web/experience.mjs","text/javascript"),"/web/styles.css":("web/styles.css","text/css"),"/web/app.mjs":("web/app.mjs","text/javascript"),
"/web/theme.mjs":("web/theme.mjs","text/javascript"),"/web/dossier-ui.mjs":("web/dossier-ui.mjs","text/javascript"),"/vault/dossier.mjs":("vault/dossier.mjs","text/javascript"),"/vault/dossier-fixtures.mjs":("vault/dossier-fixtures.mjs","text/javascript"),
"/vault/browser-vault.mjs":("vault/browser-vault.mjs","text/javascript"),
"/vault/crypto.mjs":("vault/crypto.mjs","text/javascript"),"/qa/vault-port.mjs":("qa/vault-port.mjs","text/javascript")}
STATIC.update({"/web/copy-unlock.mjs":("web/copy-unlock.mjs","text/javascript"),"/experience":("web/customer.html","text/html"),"/web/customer.mjs":("web/customer.mjs","text/javascript"),"/web/customer.css":("web/customer.css","text/css"),"/web/copy.fa.json":("web/copy.fa.json","application/json")})
CSP="default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:; font-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'; worker-src 'none'"
STATES={"FRESH","STALE","CLOSED","ANOMALY","MISSING","MANUAL"}
class Handler(BaseHTTPRequestHandler):
    server_version="Investment02-Sandbox";sys_version=""
    def log_message(self,*_): pass
    def _respond(self,code,body,ctype="application/json"):
        self.send_response(code)
        for k,v in {"Content-Type":ctype+"; charset=utf-8","Content-Length":str(len(body)),
                    "Content-Security-Policy":CSP,"Cache-Control":"no-store","X-Content-Type-Options":"nosniff",
                    "X-Frame-Options":"DENY","Referrer-Policy":"no-referrer",
                    "Permissions-Policy":"camera=(), microphone=(), geolocation=(), payment=()",
                    "Cross-Origin-Resource-Policy":"same-origin"}.items():self.send_header(k,v)
        self.end_headers()
        if self.command!="HEAD":self.wfile.write(body)
    def _json(self,code,v):return self._respond(code,json.dumps(v,ensure_ascii=False,allow_nan=False).encode())
    def _host(self):return self.headers.get("Host")==f"127.0.0.1:{self.server.server_port}"
    def do_GET(self):
        if not self._host():return self._json(403,{"error":"forbidden"})
        path=urlsplit(self.path).path
        if path=="/api/backend/health":return self._json(200,{"mode":"LOCAL_BROWSER_ONLY"})
        if path=="/api/sample":
            from facade import sample_entries,expanded_entries
            return self._json(200,{"entries":sample_entries(),"expanded_entries":expanded_entries(),"mode":"SYNTHETIC_FIXTURES_ONLY"})
        spec=STATIC.get(path)
        if not spec:return self._json(404,{"error":"not found"})
        p,ctype=spec
        try:return self._respond(200,(ROOT/p).read_bytes(),ctype)
        except OSError:return self._json(404,{"error":"not found"})
    def do_HEAD(self):self.do_GET()
    def do_POST(self):
        origin=f"http://127.0.0.1:{self.server.server_port}"
        if not self._host() or self.headers.get("Origin")!=origin:return self._json(403,{"error":"forbidden"})
        if self.path!="/api/summary":return self._json(404,{"error":"not found"})
        if self.headers.get_content_type()!="application/json":return self._json(415,{"error":"JSON required"})
        try:
            if self.headers.get("Transfer-Encoding") is not None:raise ValueError()
            size=int(self.headers.get("Content-Length","0"))
            if size<=0 or size>LIMIT:return self._json(413,{"error":"invalid size"})
            data=json.loads(self.rfile.read(size))
            if type(data) is not dict or set(data)-{"entries","state"} or data.get("state","FRESH") not in STATES:raise ValueError()
            entries=data.get("entries")
            if entries is not None and (type(entries) is not list or len(entries)>30):raise ValueError()
            from facade import evaluate
            return self._json(200,evaluate(entries,data.get("state","FRESH")))
        except (ValueError,TypeError,KeyError,OverflowError,ArithmeticError):return self._json(400,{"error":"اطلاعات نمونه معتبر نیست."})
        except Exception:return self._json(500,{"error":"خطای محاسبه نمونه؛ داده ذخیره نشده است."})
def make_server(port=8765):return ThreadingHTTPServer(("127.0.0.1",port),Handler)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--port",default=8765,type=int);a=p.parse_args()
    with make_server(a.port) as s:
        print(f"Sandbox only: http://127.0.0.1:{s.server_port}",flush=True);s.serve_forever()
