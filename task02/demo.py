"""Generate a local, synthetic-only report from the actual functional core. No network or personal data."""
import argparse, html, json, tempfile
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal
from pathlib import Path
from core import *
from store import DossierStore
from market_cache import MarketCache, SourceContract, Observation

def build(bank_toman="10000000",gold="3",coin="1",usd="100"):
    f=sample_fixture();snap=f["snapshot"];t=snap.as_of;age=f["max_age"];owner=snap.owner
    holdings=(replace(snap.holdings[0],manual_value_irr=to_irr(bank_toman,"TOMAN")),
              replace(snap.holdings[1],quantity=dec(gold)),replace(snap.holdings[2],quantity=dec(coin)),replace(snap.holdings[3],quantity=dec(usd)))
    snap=replace(snap,holdings=holdings)
    # Pass three synthetic inputs through the cache and reconstruct core typed observations.
    cache=MarketCache([SourceContract("SYNTHETIC_FIXTURE","SYNTHETIC",True,"fixture")])
    for q in f["quotes"]:
        cache.add(Observation(q.source,q.instrument,q.unit,q.rate_type,"IRR",q.price_irr,q.effective_at,q.known_at,q.version,q.mode))
    quotes=[]
    for q in f["quotes"]:
        sel=cache.select(q.instrument,q.unit,q.rate_type,t,age,["SYNTHETIC_FIXTURE"])
        if sel.status=="FRESH":quotes.append(replace(q,price_irr=sel.price_irr))
    v=valuation(snap,quotes,max_age=age);prior=valuation(f["prior_snapshot"],f["prior_quotes"],max_age=age)
    b=benchmarks(v,quotes,max_age=age)
    comparison=benchmark_change(prior,v,f["prior_quotes"],quotes,confirmed_no_external_flows=False,max_age=age)
    daily=market_snapshot(quotes,[fixture_quote(q.instrument,q.price_irr*Decimal(".99"),t-timedelta(days=1)) for q in quotes],t,t-timedelta(days=1),mode="SYNTHETIC",max_age=age)
    temp=coin_temperature(f["current_gap"],f["gap_history"],t,mode="SYNTHETIC",min_samples=60,min_coverage=Decimal(".60"))
    risk=risk_summary(v,concentration_threshold=Decimal(50))
    profile=ProfileVersion(owner,1,"medium","medium","low","TOMAN",True,t)
    dossier=Dossier(owner,mode="SYNTHETIC");dossier.add_profile(owner,profile);dossier.add_snapshot(owner,replace(snap,version=1))
    # Local scoped persistent fixture history; never persist any real account.
    with tempfile.TemporaryDirectory() as td:
        s=DossierStore(Path(td)/"test.sqlite");token=s.create_fixture_principal()
        s.save(token,"profile",{"mode":"SYNTHETIC","horizon":profile.horizon,"liquidity":profile.liquidity_need,"volatility":profile.volatility_tolerance,"display_unit":profile.unit_preference,"consent_alerts":profile.alert_consent},0,"profile1")
        s.save(token,"holdings",{"mode":"SYNTHETIC","entries":jsonable(holdings)},0,"snapshot1")
        s.save(token,"profile",{"mode":"SYNTHETIC","horizon":"long","liquidity":profile.liquidity_need,"volatility":profile.volatility_tolerance,"display_unit":"TOMAN","consent_alerts":False},1,"profile2")
        history=s.history(token,"profile");audit=s.audit_history(token)
    rule=AlertRule(owner,"usd-example",1,"usd_free_price_irr",Decimal("105000"),"ABOVE",timedelta(0));state=AlertState(rule.rule_id,1,owner)
    state,_=evaluate_alert(rule,state,value=Decimal("100000"),observation_id="fixture-1",at=t,qualified=True,consent=True)
    state,event=evaluate_alert(rule,state,value=Decimal("106000"),observation_id="fixture-2",at=t+timedelta(minutes=1),qualified=True,consent=True)
    state,cancelled=evaluate_alert(rule,state,value=Decimal("107000"),observation_id="fixture-3",at=t+timedelta(minutes=2),qualified=True,consent=False)
    return jsonable({"mode":"SYNTHETIC","as_of":t,"holdings":v,"benchmarks":b,"comparison":comparison,"market":daily,"temperature":temp,"risk":risk,"profile_history":history,"audit":audit,"alert":{"example":event,"after_cancel":cancelled},"notice":"Fixture only; no actual market rates or investment advice."})

def render(report):
    e=lambda x:html.escape(str(x),quote=True)
    def number(x,scale=1):
        if x is None:return "ناموجود"
        return f"{Decimal(str(x))/scale:,.2f}".rstrip("0").rstrip(".")
    b=report["benchmarks"];r=report["risk"];temp=report["temperature"]
    names={"bank":"سپرده بانکی","gold18g":"طلای ۱۸ عیار","emami_coin":"سکه امامی","usd_free":"دلار",
           "gold":"طلا و سکه","fx":"ارز","cash":"نقد و سپرده","conditional":"مشروط","unknown":"نامشخص","fast":"سریع","slow":"کند"}
    holdings="".join(f'<tr><td>{e(names.get(x["asset"],x["asset"]))}</td><td>{number(x["value_irr"],10)} تومان</td><td>{"ثبت دستی" if x["status"]=="MANUAL_ESTIMATE" else "نرخ فرضی"}</td></tr>' for x in report["holdings"]["entries"])
    market="".join(f'<tr><td>{e(names.get(x["instrument"],x["instrument"]))}</td><td>{number(x["current"]["price_irr"],10) if x["current"] else "ناموجود"}</td><td>{number(x["change_pct"])}٪</td></tr>' for x in report["market"]["rows"])
    bars="".join(f'<div class="barrow"><span>{e(names.get(k,k))}</span><b>{number(v)}٪</b><div class="track"><div style="width:{max(0,min(100,float(v))):.2f}%"></div></div></div>' for k,v in r["group_share_pct_of_known"].items())
    return f'''<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>سارنگ | مدل آزمایشی</title><style>
body{{font:16px Tahoma,Arial,sans-serif;background:#f4f6f7;color:#1c3440;margin:0}}main{{max-width:880px;margin:auto;padding:20px}}.notice{{background:#fff3dc;border:1px solid #d6aa59;padding:12px;border-radius:8px}}nav{{display:flex;gap:12px;flex-wrap:wrap;margin:20px 0}}a{{color:#17665e}}section{{background:#fff;border:1px solid #dce5e8;border-radius:12px;padding:20px;margin:12px 0}}.big{{font-size:clamp(24px,5vw,36px);font-weight:bold}}table{{border-collapse:collapse;width:100%;margin-top:12px}}td,th{{text-align:right;padding:10px;border-bottom:1px solid #e3eaed}}.barrow{{display:grid;grid-template-columns:1fr auto;gap:6px;margin:12px 0}}.track{{grid-column:span 2;background:#e6edef;height:10px;border-radius:5px}}.track div{{background:#559b93;height:10px;border-radius:5px}}small{{color:#48616b}}h1,h2{{margin:8px 0 16px}}</style>
<main><h1>سارنگ — تصویر سرمایه</h1><p class="notice">نمونه آزمایشی؛ تمام اعداد فرضی‌اند. نرخ واقعی بازار نیست. اطلاعات واقعی خود را وارد نکنید.</p><nav><a href="#assets">دارایی‌های من</a><a href="#market">بازار نمونه</a><a href="#risk">ریسک و نقدشوندگی</a></nav>
<section id="assets"><h2>دارایی‌های من</h2><small>مجموع ارزش دارایی‌های ثبت‌شده، نه ثروت خالص</small><p class="big">{number(b["known_toman"])} تومان</p><p>معادل {number(b["usd"])} دلار فرضی · {number(b["gold18_grams"])} گرم طلای ۱۸ عیار فرضی</p><table><tr><th>دارایی</th><th>ارزش</th><th>منبع</th></tr>{holdings}</table><p>جریان ورود و خروج وجه تأیید نشده است؛ بازده سرمایه‌گذاری نمایش داده نمی‌شود.</p><small>تاریخچه پروفایل نمونه: {len(report["profile_history"])} نسخه؛ {len(report["audit"])} رخداد ثبت.</small></section>
<section id="market"><h2>بازار نمونه</h2><small>داده فرضی · زمان مرجع {e(report["as_of"])} · تومان در واحد</small><table><tr><th>دارایی</th><th>قیمت فرضی</th><th>تغییر روز نمونه</th></tr>{market}</table><h3>دماسنج فرضی سکه</h3><p>{"بالاتر از بیشتر مقادیر دوره مرجع" if temp.get("category")=="HIGH_RELATIVE" else e(temp.get("category"))} · {temp.get("samples",0)} مشاهده فرضی</p><p>این مقایسه تاریخی، پیش‌بینی یا توصیه معامله نیست.</p></section>
<section id="risk"><h2>تمرکز و نقدشوندگی</h2>{bars}<p>نقدشوندگی: بر اساس اطلاعات ثبت‌شده یا نامشخص؛ زمان فروش تضمین نمی‌شود.</p><h3>هشدار نمونه</h3><p>{"عبور فرضی از آستانه تعریف‌شده ثبت شد؛ هشدار پس از لغو غیرفعال است." if report["alert"]["example"] else "هشداری ثبت نشد."}</p></section></main></html>'''

def main():
    p=argparse.ArgumentParser(description="ONLY synthetic input; do not enter real private data")
    p.add_argument("--bank-toman",default="10000000");p.add_argument("--gold-grams",default="3");p.add_argument("--coins",default="1");p.add_argument("--usd",default="100");p.add_argument("--out",default="demo-output")
    a=p.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    report=build(a.bank_toman,a.gold_grams,a.coins,a.usd)
    (out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8");(out/"index.html").write_text(render(report),encoding="utf-8")
    print("SYNTHETIC fixture report:",out)
if __name__=="__main__":main()
