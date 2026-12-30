"""Loopback-only experimental quick entry view. Hypothetical inputs only, not a real account app."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs
from html import escape
import secrets, re
from demo import build,render

FIELDS={"bank_toman":"سپرده فرضی (تومان)","gold":"طلای فرضی (گرم)","coin":"سکه فرضی (عدد)","usd":"دلار فرضی (واحد)"}
DEFAULTS={"bank_toman":"10000000","gold":"3","coin":"1","usd":"100"}
def normalize_number(value):
    value=value.translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٫٬","01234567890123456789.,"))
    if len(value)>24 or not re.fullmatch(r"(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)(?:\.[0-9]+)?",value):raise ValueError("invalid number")
    return value.replace(",","")
def page(values,token,error=None):
    form='<section><h2>ثبت سریع نمونه</h2><p>فقط اعداد ساختگی؛ اطلاعات مالی واقعی وارد نکنید.</p><form method="post" action="/"><input type="hidden" name="token" value="'+escape(token,quote=True)+'">'
    for key,label in FIELDS.items():
        form+=f'<p><label>{label} <input name="{key}" value="{escape(values[key],quote=True)}" inputmode="decimal" maxlength="24" required></label></p>'
    form+='<button type="submit">محاسبه نمونه</button></form></section>'
    if error:form+='<p role="alert">ورودی نامعتبر است؛ مقدار غیرمنفی و عددی وارد کنید.</p>'
    r=build(**(DEFAULTS if error else values))
    return render(r).replace('<section id="assets">',form+'<section id="assets">',1)
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def respond(self,status,html):
        raw=html.encode("utf-8");self.send_response(status)
        self.send_header("Content-Type","text/html; charset=utf-8");self.send_header("Content-Length",str(len(raw)))
        self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Content-Security-Policy","default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'")
        self.end_headers();self.wfile.write(raw)
    def allowed(self):return self.path=="/" and self.headers.get("Host")==f"127.0.0.1:{self.server.server_port}"
    def do_GET(self):
        if not self.allowed():self.respond(404,"Not found");return
        self.respond(200,page(DEFAULTS,self.server.fixture_token))
    def do_POST(self):
        if not self.allowed():self.respond(404,"Not found");return
        try:
            if self.headers.get("Content-Type","").split(";")[0]!="application/x-www-form-urlencoded":raise ValueError()
            size=int(self.headers.get("Content-Length","0"))
            if not 0<size<=2048:raise ValueError()
            p=parse_qs(self.rfile.read(size).decode("utf-8"),strict_parsing=True)
            if set(p)!=set(FIELDS)|{"token"} or any(len(v)!=1 for v in p.values()) or not secrets.compare_digest(p["token"][0],self.server.fixture_token):
                self.respond(403,"Forbidden");return
            vals={k:normalize_number(p[k][0]) for k in FIELDS}
            self.respond(200,page(vals,self.server.fixture_token))
        except (ValueError,ArithmeticError,UnicodeError):
            self.respond(400,page(DEFAULTS,self.server.fixture_token,error=True))
def make_server(port=8765):
    s=HTTPServer(("127.0.0.1",port),Handler);s.fixture_token=secrets.token_urlsafe(32);return s
if __name__=="__main__":
    s=make_server();print("Synthetic local preview: http://127.0.0.1:8765 (do not enter real data)")
    try:s.serve_forever()
    except KeyboardInterrupt:pass
    finally:s.server_close()
