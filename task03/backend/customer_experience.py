"""Thin customer view over the frozen Wave 1 projection. Fictional, stateless.
Commands reuse the existing event normalizer/replay; no client evaluation or writes.
"""
from copy import deepcopy
from pathlib import Path
import json, re, hashlib
from fractions import Fraction
from contracts.canonical import integer, qty, total_irr
from .instrument_master import instrument, search
from .investment_ledger import normalize
from .ledger_valuation import project

ROOT=Path(__file__).parents[1]
COPY=json.loads((ROOT/"web/copy.fa.json").read_text(encoding="utf-8"))
TEXT=COPY["text"]
DIGITS=str.maketrans("0123456789","۰۱۲۳۴۵۶۷۸۹")
INPUT_DIGITS=str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٫٬","01234567890123456789.,")
DAY="2026-01-01"
BASE_DETAILS={"ownership":"PERSONAL","share_bps":10000,"encumbrance":"FREE","purpose":"INVESTABLE","settlement_days":0,"exit_cost_bps":0,"data_certainty":"EXACT"}

def amount(raw, *, money=False):
    if not isinstance(raw,str) or len(raw)>32:raise ValueError("amount")
    s=raw.translate(INPUT_DIGITS).strip()
    if "," in s:
        if not re.fullmatch(r"[0-9]{1,3}(?:,[0-9]{3})+(?:\.[0-9]+)?",s):raise ValueError("grouping")
        s=s.replace(",","")
    if not re.fullmatch(r"[0-9]{1,15}(?:\.[0-9]{1,12})?",s):raise ValueError("amount")
    a,_,b=s.partition(".");v=str(int(a))+("."+b.rstrip("0") if b.rstrip("0") else "")
    value=qty(v)
    if value<=0:raise ValueError("positive")
    if money:
        value*=10
        if value.denominator!=1:raise ValueError("IRR precision")
        return integer(int(value),1)
    return v

def fa(v):return str(v).translate(DIGITS)
def display(v,unit="IRR"):
    if v is None:return TEXT["unknown"]
    if unit=="IRR":
        q,r=divmod(abs(v),10)
        return ("−" if v<0 else "")+fa(format(q,",").replace(",","٬"))+("٫"+fa(r) if r else "")+" تومان"
    if unit=="BPS":
        q,r=divmod(v,100)
        return fa(q)+("٫"+fa(str(r).zfill(2).rstrip("0")) if r else "")+"٪"
    if unit=="QUANTITY_IRR":return display(int(v),"IRR")
    return fa(v).replace(".", "٫")+{"USD":" دلار","GOLD_18K_GRAM":" گرم طلای ۱۸ عیار"}.get(unit,"")

def open_event(key,ident,q,*,known=True,locked=False,estimate=None):
    i=instrument(key)
    e={"kind":"OPEN","instrument_id":key,"account":i["account"],"effective_date":DAY,"quantity":q,"cost_irr":None,"estimate_irr":estimate,
       "details":(BASE_DETAILS|({"encumbrance":"LOCKED"} if locked else {})) if known else {}}
    if key!="cash":e["instance_id"]=ident
    return e

def allocation(key,ident,aid,kind,value,required,unit="IRR",due="2026-04-01",months=None,expense=None):
    return {"kind":"RESERVE","instrument_id":key,"account":instrument(key)["account"],"instance_id":ident,"effective_date":DAY,
            "allocation":{"allocation_id":aid,"target_id":aid,"due_date":due,"allocation_mode":"FIXED_IRR","amount_irr":value,"share_bps":None,
                         "target":{"target_kind":kind,"goal_unit":unit,"required_quantity":required,"months":months,"monthly_essential_expense_irr":expense}}}

def presets(name):
    bank=[open_event("deposit","bank-demo","2000000000"),allocation("deposit","bank-demo","rent-demo","OBLIGATION",1500000000,"1500000000")]
    options={"empty":[],"bank":bank,"gold":bank+[open_event("gold","gold-demo","4"),open_event("usd","usd-demo","300")],
             "locked":bank+[open_event("stock-a","stock-demo","3600",locked=True),open_event("property","home-demo","1",locked=True,estimate=6000000000)]}
    if name not in options:raise ValueError("preset")
    return options[name]

def project_commands(events):
    if type(events) is not list or len(events)>40:raise ValueError("event limit")
    out=[]
    for e in events:
        normalized=normalize(e);out.append(normalized|{"seq":len(out)+1})
    return project(out)

def transition(events,command):
    if type(command) is not dict:raise ValueError("command")
    r=project_commands(events)
    kind=command.get("kind")
    if kind=="OPEN":
        if set(command)!={"kind","instrument","quantity","owned","free"}:raise ValueError("fields")
        i=instrument(command["instrument"])
        if command["owned"] not in ("YES","UNKNOWN") or command["free"] not in ("YES","LOCKED","UNKNOWN"):raise ValueError("status")
        q=str(amount(command["quantity"],money=True)) if i["unit"]=="IRR" else amount(command["quantity"])
        e=open_event(i["instrument_id"],"card-"+str(len(events)+1),q,known=False)
        # Explicit ownership and free status alone do not prove exit cost/maturity.
        if command["owned"]=="YES":e["details"].update(ownership="PERSONAL",share_bps=10000)
        if command["free"]=="LOCKED":e["details"]["encumbrance"]="LOCKED"
        if command["free"]=="YES":e["details"]["encumbrance"]="FREE"
    elif kind in ("BUY","SELL","ESTIMATE","CLEAR_ESTIMATE","RESERVE","RELEASE"):
        p=next((p for p in r["positions"] if p["position_id"]==command.get("position")),None)
        if p is None:raise ValueError("position")
        i=instrument(p["instrument_id"]);e={"kind":kind,"instrument_id":p["instrument_id"],"account":p["account"],"effective_date":DAY}
        if p["instance_id"]:e["instance_id"]=p["instance_id"]
        if kind in ("BUY","SELL"):
            if set(command)!={"kind","position","quantity","price"}:raise ValueError("fields")
            e.update(quantity=str(amount(command["quantity"],money=True)) if i["unit"]=="IRR" else amount(command["quantity"]),price_irr=1 if i["unit"]=="IRR" else amount(command["price"],money=True),fee_irr=None)
            e["funding" if kind=="BUY" else "destination"]="external"
        elif kind=="ESTIMATE":
            if set(command)!={"kind","position","price"}:raise ValueError("fields")
            new=amount(command["price"],money=True)
            if p["estimate_irr"] is not None:
                e.update(kind="EXPLICIT_USER_CORRECTION",old_amount_irr=p["estimate_irr"],new_amount_irr=new,confirmed=True)
            else:e["amount_irr"]=new
        elif kind=="CLEAR_ESTIMATE":
            if set(command)!={"kind","position"}:raise ValueError("fields")
        elif kind=="RELEASE":
            if set(command)!={"kind","position","allocation"}:raise ValueError("fields")
            e["allocation_id"]=command["allocation"]
        else:
            if set(command)!={"kind","position","target_kind","unit","required","amount","due","months","expense"}:raise ValueError("fields")
            k=command["target_kind"];unit=command["unit"];m=exp=None
            if k=="EMERGENCY_RESERVE":
                if unit!="IRR":raise ValueError("unit")
                m=integer(int(amount(command["months"])),1,24);
                if str(m)!=amount(command["months"]):raise ValueError("whole months")
                exp=amount(command["expense"],money=True);required=str(integer(m*exp,1))
            else:required=str(amount(command["required"],money=True)) if unit=="IRR" else amount(command["required"])
            if k=="GOAL" and any(t["target_kind"]=="OBLIGATION" and t["gap_irr"]!=0 for t in r["wave1_view_snapshot"]["targets"]):raise ValueError("obligation first")
            e=allocation(p["instrument_id"],p["instance_id"],"envelope-"+str(len(events)+1),k,amount(command["amount"],money=True),required,unit,command["due"],m,exp)
            if p["instance_id"] is None:e.pop("instance_id")
    else:raise ValueError("unknown command")
    candidate=events+[e];new=project_commands(candidate)
    if kind=="RESERVE":
        a=e["allocation"]["allocation_id"];source=next(p for p in new["positions"] if any(x["allocation_id"]==a for x in p["allocations"]))
        if source["envelope"]["shortfall_irr"]!=0 or a in source["envelope"]["timing_uncovered"]:raise ValueError("not available")
    return candidate,new

def view(result,profile=None):
    s=result["wave1_view_snapshot"];tokens={}
    def token(key,v,reason,unit="IRR",source="Wave 1 / دفتر نمونه",as_of=None):
        tokens[key]={"value":v,"unit":unit,"display":display(v,unit),"reason":reason,"source":source,"as_of":as_of or s["as_of"]}
        return key
    ring=s["dual_ring_risk"]
    for k,label in (("known_owned_irr","ارزش مالکانه معلوم؛ دارایی امانی و سهم دیگران حذف شده‌اند."),("known_free_irr","ارزش قابل خروج معلوم پس از کسر رزروها و هزینه خروج؛ فقط موارد احرازشده."),("known_locked_irr","ارزش مالکانه قفل‌شده؛ همچنان در معرض تغییر قیمت."),("equity_exposure_bps","سهم سهام از کل ارزش مالکانه معلوم، نه احتمال زیان."),("free_equity_exposure_bps","سهم سهام از سرمایه آزاد معلوم.")):
        token(k,ring[k],label,"BPS" if k.endswith("bps") else "IRR")
    for k in ("unknown_owned_count","unknown_free_count"):
        token(k,ring[k],"تعداد مواردی که داده کافی ندارند؛ صفر مالی فرض نشده است.","COUNT")
    cards=[]
    positions={p["position_id"]:p for p in result["positions"]}
    for i,c in enumerate(s["cards"]):
        p=positions[c["position_id"]]
        ep=c["effective_price"];e=c["envelope"];key="card."+str(i)
        token(key+".value",ep["value_irr"],ep["reason_fa"],source=ep["source_id"] or "ثبت نمونه",as_of=ep["as_of"])
        token(key+".free",e["free_irr"],display(e["net_exit_value_irr"])+" ارزش قابل خروج − "+display(e["reserved_irr"])+" مبالغ کنارگذاشته‌شده؛ کف صفر.")
        token(key+".reserved",e["reserved_irr"],"مجموع تخصیص ثبت‌شده؛ پولی در بانک جابه‌جا نمی‌شود.")
        token(key+".gap",e["shortfall_irr"],"کسری نسبت به مبلغ رزرو؛ نامعلوم به معنی صفر نیست.")
        token(key+".gain",p["economic_gain_irr"],"نتیجه رویدادهای ثبت‌شده، نه بازده تضمین‌شده.")
        cards.append({"id":c["position_id"],"title":p["label"],"instrument":c["instrument_id"],"account":p["account_label"],"unit":p["unit"],"status":ep["reason_fa"],"locked":p["details"]["encumbrance"]=="LOCKED","ownership":p["details"]["ownership"],"refs":{n:key+"."+n for n in ("value","free","reserved","gap","gain")},"allocations":[{"id":a["allocation_id"],"kind":a.get("target",{}).get("target_kind","UNKNOWN")} for a in e["allocations"]]})
    contributions=[tokens[c["refs"]["free"]]["display"] for c in cards if tokens[c["refs"]["free"]]["value"] is not None]
    if contributions:tokens["known_free_irr"]["reason"]=" + ".join(contributions)+"؛ جمع مبالغ آزاد معلوم پس از کسر رزروها. موارد نامعلوم در جمع وارد نشده‌اند."
    groups=[]
    for kind in ("OBLIGATION","EMERGENCY_RESERVE","GOAL"):
        ts=[]
        for i,t in enumerate(s["targets"]):
            if t["target_kind"]!=kind:continue
            key="target."+str(i)
            for name,label in (("required_irr_at_cut","مبلغ هدف در واحد ریال با نرخ معتبر نمونه یا مبلغ ریالی ثبت‌شده."),("reserved_known_irr","مبلغ پوشش معتبرِ ثبت‌شده؛ رزرو دیررس یا نامعتبر کنار گذاشته می‌شود."),("gap_irr","هدف منهای رزرو معتبر؛ اگر داده کامل نیست، نامعلوم.")):
                token(key+"."+name,t[name],label)
            token(key+".native",t["required_quantity"],"مقدار ثابت در واحد انتخاب‌شده؛ مستقل از تغییر نرخ مرجع.",t["goal_unit"] if t["goal_unit"]!="IRR" else "QUANTITY_IRR")
            ts.append({"id":t["target_id"],"due":t["due_date"],"unit":t["goal_unit"],"refs":{n:key+"."+n for n in ("required_irr_at_cut","reserved_known_irr","gap_irr","native")},"complete":t["coverage_complete"]})
        groups.append({"kind":kind,"targets":ts})
    groups.append({"kind":"FREE","ref":"known_free_irr"})
    story=[TEXT["story_sample"],TEXT["story_locked"] if ring["known_locked_irr"] else TEXT["story_ownership"],TEXT["story_unknown"] if ring["unknown_free_count"] else TEXT["story_reserve"],TEXT["story_obligation_gap"] if any(t["target_kind"]=="OBLIGATION" and t["gap_irr"]!=0 for t in s["targets"]) else TEXT["story_no_assumption"],TEXT["no_advice"]]
    if profile is None:profile={"tolerance":"","fomo":"","capacity":""}
    if type(profile) is not dict or set(profile)!={"tolerance","fomo","capacity"} or profile["tolerance"] not in ("","worried","wait","depends") or profile["fomo"] not in ("","worried","calm","depends") or profile["capacity"] not in ("","unknown","none","limited","flexible"):raise ValueError("profile")
    # Categories are self-reports only; no psychometric score or inferred loss capacity.
    return {"schema_version":"1.0.0","snapshot_revision":s["revision"],"as_of":s["as_of"],"trace_tokens":tokens,"cards":cards,"groups":groups,"story":story,"profile":profile,"live_state":s["live_state"],"copy_sha256":hashlib.sha256((ROOT/"web/copy.fa.json").read_bytes()).hexdigest()}

def preview(data):
    if type(data) is not dict or set(data)!={"preset","commands","profile","synthetic_consent"} or data["synthetic_consent"] is not True or type(data["commands"]) is not list or len(data["commands"])>20:raise ValueError("input")
    events=presets(data["preset"]);r=project_commands(events)
    for c in data["commands"]:events,r=transition(events,c)
    return view(r,data["profile"])

def catalogue():
    return [{"instrument":i["instrument_id"],"label":i["label"],"unit":i["unit"]} for i in search()]
