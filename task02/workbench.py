"""Loopback-only, fabricated dossiers. No actual user accounts or financial data."""
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from html import escape
from http.cookies import SimpleCookie
from http.server import HTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs
import secrets, time
from core import AlertRule, AlertState, evaluate_alert, sample_fixture, fixture_quote, valuation, select_quote
from demo import build, render
from prototype_server import Handler as Base, DEFAULTS, FIELDS, normalize_number
from store import DossierStore, Conflict, Denied

PREF={"horizon":("افق زمانی",{"short":"کوتاه","medium":"متوسط","long":"بلند","unknown":"نمی‌دانم"}),
      "liquidity":("نیاز به پول نقد",{"low":"کم","medium":"متوسط","high":"زیاد","unknown":"نمی‌دانم"}),
      "volatility":("تحمل تغییر ارزش",{"low":"کم","medium":"متوسط","high":"زیاد","unknown":"نمی‌دانم"}),
      "display_unit":("واحد ترجیحی",{"TOMAN":"تومان","IRR":"ریال"})}
PROFILE={"mode":"SYNTHETIC","horizon":"unknown","liquidity":"unknown","volatility":"unknown","display_unit":"TOMAN","consent_alerts":False}
def e(s): return escape(str(s),quote=True)
def latest(rows, default):
    return (rows[-1]["version"],rows[-1]["value"]) if rows else (0,default)
def form(action, csrf, version):
    return (f'<form method="post" action="/"><input type="hidden" name="action" value="{e(action)}">'
            f'<input type="hidden" name="csrf" value="{e(csrf)}"><input type="hidden" name="version" value="{version}">'
            f'<input type="hidden" name="key" value="{secrets.token_urlsafe(24)}">')
def page(store,token,csrf,message=""):
    histories={k:store.history(token,k) for k in ("holdings","profile","alerts")}
    hv,h=latest(histories["holdings"],{"entries":DEFAULTS}); pv,p=latest(histories["profile"],PROFILE)
    av,a=latest(histories["alerts"],{"rules":[]})
    r=build(**h["entries"]); html=render(r)
    # Replace scripted display with actual persisted synthetic versions.
    import re
    html=re.sub(r"<small>تاریخچه پروفایل نمونه:.*?</small>","",html)
    html=re.sub(r"<h3>هشدار نمونه</h3><p>.*?</p>","",html)
    if p["display_unit"]=="IRR":
        value=Decimal(r["benchmarks"]["known_toman"])*10
        html=re.sub(r'<p class="big">.*?</p>',f'<p class="big">{value:,.0f} ریال</p>',html,count=1)
    f='<section><h2>ثبت سریع</h2>'+form("holdings",csrf,hv)
    for k,label in FIELDS.items():
        f+=f'<p><label>{label} <input name="{k}" value="{e(h["entries"][k])}" inputmode="decimal" maxlength="24" required></label></p>'
    f+='<button>ثبت و محاسبه</button></form></section>'
    profile='<section id="profile"><h2>تنظیمات من</h2>'+form("profile",csrf,pv)
    for k,(label,options) in PREF.items():
        profile+=f'<p><label>{label} <select name="{k}">'+''.join(f'<option value="{e(v)}" {"selected" if p[k]==v else ""}>{e(l)}</option>' for v,l in options.items())+'</select></label></p>'
    profile+=f'<p><label><input type="checkbox" name="consent" value="yes" {"checked" if p["consent_alerts"] else ""}> فعال‌سازی اختیاری هشدارهای نمونه</label></p><button>ثبت تنظیمات</button></form></section>'
    alert='<section id="alerts"><h2>هشدار قیمت دلار نمونه</h2><p>آستانه دلخواه شما؛ هیچ پیام واقعی ارسال نمی‌شود.</p>'
    if not p["consent_alerts"]: alert+='<p>برای فعال کردن ابتدا رضایت اختیاری در تنظیمات ثبت شود.</p>'
    elif a["rules"]:
        rule=a["rules"][0]; alert+=f'<p>آستانه فعال: {e(rule["threshold_toman"])} تومان ({ "بالاتر" if rule["direction"]=="ABOVE" else "پایین‌تر"})</p>'
        alert+=form("simulate",csrf,av)+'<button>آزمایش عبور فرضی</button></form>'
        if rule.get("simulated"):alert+='<p>عبور فرضی ثبت شد؛ هیچ پیامی ارسال نشد.</p>'
        alert+=form("cancel",csrf,av)+'<button>لغو هشدار</button></form>'
    else:
        alert+=form("alert",csrf,av)+'<p><label>آستانه تومان برای هر دلار <input name="threshold" required inputmode="decimal"></label></p><label>جهت <select name="direction"><option value="ABOVE">بالاتر</option><option value="BELOW">پایین‌تر</option></select></label> <button>ثبت هشدار</button></form>'
    alert+='</section>'
    history='<section id="history"><h2>پرونده سرمایه‌گذاری نمونه</h2><p>نسخه‌ها فقط برای همین نشست؛ همه مبالغ فرضی‌اند.</p>'
    labels={"holdings":"دارایی‌ها","profile":"تنظیمات","alerts":"هشدارها"}
    for kind,rows in histories.items():
        history+=f'<h3>{labels[kind]}</h3>'
        for row in reversed(rows):
            val=row["value"]
            if kind=="holdings": desc=" · ".join(f"{FIELDS[k]}: {v}" for k,v in val["entries"].items())
            elif kind=="profile": desc=" · ".join(f"{PREF[k][0]}: {PREF[k][1][v]}" for k,v in val.items() if k in PREF)+(" · هشدار فعال" if val["consent_alerts"] else " · بدون رضایت هشدار")
            else: desc=("آستانه "+val["rules"][0]["threshold_toman"]+" تومان"+(" · عبور فرضی" if val["rules"][0].get("simulated") else "")) if val["rules"] else "لغو"
            history+=f'<p>نسخه {row["version"]} · <time>{e(row["created"])}</time><br>{e(desc)}</p>'
    history+=f'<p>{len(store.audit_history(token))} رخداد ثبت‌شده</p>'+form("logout",csrf,0)+'<button>پایان نشست نمونه</button></form></section>'
    fixture=sample_fixture();at=fixture["snapshot"].as_of
    stale=fixture_quote("gold18g","5000000",at-timedelta(days=2))
    q=[stale,fixture["quotes"][2]]
    gold=select_quote(q,"gold18g",at,mode="SYNTHETIC",max_age=fixture["max_age"])
    coin=select_quote(q,"emami_coin",at,mode="SYNTHETIC",max_age=fixture["max_age"])
    summary=valuation(fixture["snapshot"],q,max_age=fixture["max_age"])
    quality='<section><details><summary>آزمایش فهم کیفیت داده</summary><p>نمونه جداگانه؛ اعداد فرضی</p>'
    quality+=f'<p>طلا: {"قدیمی — در جمع لحاظ نشده" if "STALE" in gold.rejected else e(gold.status)}</p><p>سکه: {"ناموجود — صفر نیست" if coin.status=="MISSING" else e(coin.status)}</p><p>سپرده: تخمین دستی</p>'
    quality+=f'<p>جمع فقط مقادیر معلوم: {summary.known_value_irr/Decimal(10):,.0f} تومان</p></details></section>'
    nav='<a href="#profile">تنظیمات</a><a href="#alerts">هشدار</a><a href="#history">پرونده من</a>'
    return html.replace("</nav>",nav+"</nav>").replace('<section id="assets">',(f'<p role="status">{e(message)}</p>' if message else "")+f+'<section id="assets">',1).replace("</main>",quality+profile+alert+history+"</main>")

class Handler(Base):
    def session(self):
        cookies=SimpleCookie()
        try: cookies.load(self.headers.get("Cookie",""))
        except Exception: return None
        m=cookies.get("fixture")
        if not m:return None
        s=self.server.sessions.get(m.value)
        if not s:return None
        if time.monotonic()>=s[1]:
            self.server.store.revoke(m.value);self.server.sessions.pop(m.value,None);return None
        return m.value,s[0]
    def respond(self,status,html,cookie=None):
        raw=html.encode();self.send_response(status)
        for k,v in {"Content-Type":"text/html; charset=utf-8","Content-Length":str(len(raw)),"Cache-Control":"no-store","X-Content-Type-Options":"nosniff","Referrer-Policy":"no-referrer","Content-Security-Policy":"default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'"}.items():self.send_header(k,v)
        if cookie:self.send_header("Set-Cookie",cookie)
        self.end_headers();self.wfile.write(raw)
    def do_GET(self):
        if not self.allowed():self.respond(404,"Not found");return
        session=self.session();cookie=None
        if session is None:
            if len(self.server.sessions)>=100:
                self.respond(503,"Fixture session limit");return
            token=self.server.store.create_fixture_principal();csrf=secrets.token_urlsafe(32)
            self.server.sessions[token]=(csrf,time.monotonic()+3600);session=(token,csrf)
            cookie=f"fixture={token}; HttpOnly; SameSite=Strict; Path=/"
        self.respond(200,page(self.server.store,*session),cookie)
    def do_POST(self):
        if not self.allowed():self.respond(404,"Not found");return
        session=self.session()
        if not session:self.respond(403,"Forbidden");return
        token,csrf=session;store=self.server.store
        try:
            origin=self.headers.get("Origin")
            if origin and origin!=f"http://127.0.0.1:{self.server.server_port}":self.respond(403,"Forbidden");return
            if self.headers.get("Content-Type","").split(";")[0]!="application/x-www-form-urlencoded":raise ValueError()
            size=int(self.headers.get("Content-Length","0"))
            if not 0<size<=4096:raise ValueError()
            q=parse_qs(self.rfile.read(size).decode(),strict_parsing=True)
            if any(len(v)!=1 for v in q.values()):raise ValueError()
            p={k:v[0] for k,v in q.items()}
            if not secrets.compare_digest(p.pop("csrf",""),csrf):self.respond(403,"Forbidden");return
            action=p.pop("action");v=int(p.pop("version"));key=p.pop("key")
            _,profile=latest(store.history(token,"profile"),PROFILE)
            av,alerts=latest(store.history(token,"alerts"),{"rules":[]})
            if action=="holdings" and set(p)==set(FIELDS):
                vals={k:normalize_number(x) for k,x in p.items()};build(**vals)
                store.save(token,"holdings",{"mode":"SYNTHETIC","entries":vals},v,key)
            elif action=="profile" and set(p) in (set(PREF),set(PREF)|{"consent"}):
                if any(p[k] not in choices for k,(_,choices) in PREF.items()) or p.get("consent","yes")!="yes":raise ValueError()
                store.save(token,"profile",{"mode":"SYNTHETIC",**{k:p[k] for k in PREF},"consent_alerts":"consent" in p},v,key)
            elif action=="alert" and set(p)=={"threshold","direction"} and profile["consent_alerts"]:
                threshold=normalize_number(p["threshold"])
                AlertRule("fixture","usd",1,"usd_free_price_irr",Decimal(threshold)*10,p["direction"],timedelta(0))
                store.save(token,"alerts",{"mode":"SYNTHETIC","rules":[{"threshold_toman":threshold,"direction":p["direction"],"simulated":False}]},v,key)
            elif action=="cancel" and not p:
                store.save(token,"alerts",{"mode":"SYNTHETIC","rules":[]},v,key)
            elif action=="simulate" and not p and profile["consent_alerts"] and alerts["rules"]:
                rule=alerts["rules"][0]
                if rule["simulated"]:
                    self.respond(200,page(store,token,csrf,"این آزمایش قبلاً ثبت شده است."));return
                t=Decimal(rule["threshold_toman"])*10
                ar=AlertRule("fixture","usd",1,"usd_free_price_irr",t,rule["direction"],timedelta(0))
                a,b=(t/2,t*2) if ar.direction=="ABOVE" else (t*2,t/2)
                now=datetime.now(timezone.utc);state=AlertState("usd",1,"fixture")
                state,_=evaluate_alert(ar,state,value=a,observation_id="one",at=now,qualified=True,consent=True)
                _,event=evaluate_alert(ar,state,value=b,observation_id="two",at=now+timedelta(seconds=1),qualified=True,consent=True)
                if event is None:raise ValueError()
                store.save(token,"alerts",{"mode":"SYNTHETIC","rules":[{**rule,"simulated":True}]},v,key)
            elif action=="logout" and not p:
                store.revoke(token);self.server.sessions.pop(token,None)
                self.respond(200,"نشست پایان یافت. برای نمونه تازه صفحه را باز کنید.","fixture=; Max-Age=0; Path=/; HttpOnly; SameSite=Strict");return
            else:raise ValueError()
            self.respond(200,page(store,token,csrf,"تغییر ثبت شد."))
        except Conflict:self.respond(409,page(store,token,csrf,"نسخه تغییر کرده؛ دوباره بررسی کنید."))
        except (ValueError, KeyError, ArithmeticError, UnicodeError, Denied):
            self.respond(400,page(store,token,csrf,"ورودی یا عملیات نامعتبر است."))

def make_server(port=8766):
    s=HTTPServer(("127.0.0.1",port),Handler);s.tmp=TemporaryDirectory()
    s.store=DossierStore(Path(s.tmp.name)/"dossier.sqlite");s.sessions={}
    return s
if __name__=="__main__":
    s=make_server();print("Synthetic local workbench http://127.0.0.1:8766 — no actual private data")
    try:s.serve_forever()
    except KeyboardInterrupt:pass
    finally:s.server_close();s.tmp.cleanup()
