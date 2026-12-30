"""Retrospective evidence only. No runtime changes, no synthetic relabeling, no live qualification.
Downloads explicitly documented NerkhAra endpoints. Retains small receipt + aggregate statistics
rather than bulk data pending upstream rights. AlanChand archived CSV with attribution.
"""
import sys, json, time
from pathlib import Path
from datetime import date, timedelta, datetime, timezone
from fractions import Fraction
from collections import Counter
from decimal import Decimal
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"task02"))
sys.path.insert(0,str(ROOT/"task03"))
from research_capture import request,archive_rows,provider_utc,write_once
from historical_analysis import load
from four_questions import _percentile

IDS=("usd","gold-18k","coin-emami","eur","usdt","coin-half","coin-quarter")
def capture():
    result={"scope":"RESEARCH_ONLY_NOT_G04","attribution":"NerkhAra — https://nerkhara.com","terms":"https://nerkhara.com/en/api/","observations":[]}
    for iid in IDS:
        row={"id":iid,"status":"FAILED"}
        try:
            rec,raw=request("latest/"+iid+".json");row.update(rec)
            obj=json.loads(raw); item=obj["item"]
            if obj["api"]!="nerkhara/v1" or item["id"]!=iid or item["unit"]!="IRT":raise ValueError("identity/unit mismatch")
            p=Decimal(str(item["price"])); now=datetime.fromisoformat(rec["received_at"])
            at=provider_utc(item["updated_utc"]); gen=provider_utc(obj["generated_utc"])
            age=(now-at).total_seconds()
            row.update(method=item.get("method"),reported_sources=item.get("sources"),age_seconds=age,as_of=item.get("as_of"),stale=item.get("stale"))
            if not p.is_finite() or p<=0 or not at<=gen<=now or not 0<=age<=900 or item["stale"] is not False or item.get("as_of") is not None:raise ValueError("quality/time/stale")
            if item.get("method") not in {"average","lead","volume-weighted"} or type(item.get("sources")) is not int or item["sources"]<1:raise ValueError("unsupported method/source")
            row.update(status="RESEARCH_VALID",price_irr=str(p*10),effective_at=at.isoformat())
        except Exception as exc:row["error"]=f"{type(exc).__name__}: {str(exc)[:160]}"
        result["observations"].append(row);time.sleep(.25)
    good={x["id"]:x for x in result["observations"] if x["status"]=="RESEARCH_VALID"}
    if "usd" in good and "usdt" in good:
        a,b=good["usd"],good["usdt"];delta=abs((datetime.fromisoformat(a["effective_at"])-datetime.fromisoformat(b["effective_at"])).total_seconds())
        result["usd_usdt_diagnostic"]={"time_delta_seconds":delta,"same_feed_not_independent":True,"ratio_usdt_to_cash_usd":str(Decimal(b["price_irr"])/Decimal(a["price_irr"])) if delta<=300 else None,"interpretation":"different venues/instruments; no automatic correction or live qualification"}
    return result
def classify_price(values,day):
    # Conservative research denominator is 90 calendar days; no official session assumptions.
    dates=[day-timedelta(days=i) for i in range(1,91)]
    previous=[Fraction(values[d]) for d in dates if d in values]
    if day not in values or len(previous)<72:return "UNKNOWN"
    low=_percentile(sorted(previous),Fraction(1,4)); high=_percentile(sorted(previous),Fraction(3,4))
    v=Fraction(values[day])
    return "LOWER" if v<low else "UPPER" if v>high else "MIDDLE"
def study(values,start,end):
    days=[start+timedelta(days=i) for i in range((end-start).days+1)]
    results={d:classify_price(values,d) for d in days}
    observed=[d for d in days if d in values]
    gaps=[];run=0
    for d in days:
        if d not in values:run+=1
        elif run:gaps.append(run);run=0
    if run:gaps.append(run)
    jumps=[];suspected=[]
    for a,b in zip(observed,observed[1:]):
        ratio=Decimal(values[b])/Decimal(values[a])
        if abs(ratio-1)>=Decimal(".10"):jumps.append({"day":str(b),"gap_days":(b-a).days,"ratio":str(ratio)})
        if ratio>=8 or ratio<=Decimal(1)/8:suspected.append(str(b))
    return results,{"days":len(days),"observed_days":len(observed),"missing_days":len(days)-len(observed),"longest_missing_run":max(gaps,default=0),"categories":dict(Counter(results.values())),"jumps_ge_10pct":jumps,"factor_10_candidates":suspected}
def replay():
    windows={"evaluation_184_days":(date(2026,6,29),date(2026,12,29)),"nowruz_window":(date(2026,3,15),date(2026,4,5))}
    out={"mode":"RETROSPECTIVE_PRICE_PERCENTILE_RESEARCH_NOT_RUNTIME","policy":"same quartile function from facade; minimum 72 of prior 90 calendar days (conservative; not authoritative market calendar); no current day in threshold","attribution":["AlanChand https://alanchand.com/ CC BY 4.0 https://creativecommons.org/licenses/by/4.0/","NerkhAra https://nerkhara.com/"],"limits":"daily archive editions not original known-at, no official session calendar or proof of independent sources, no synthetic reclassification, not acceptance of runtime historical_ruler or intrinsic premium thermometer","markets":{}}
    for name,iid in [("gold","gold-18k"),("coin","coin-emami"),("usd","usd")]:
        raw,metadata=load(ROOT/"task02"/"historical-data"/f"history-{name}.csv")
        base={d:v for d,(v,note) in raw.items() if not note}
        item={"alanchand":metadata,"windows":{}}
        other={}
        try:
            receipt,body=request("history/"+iid+".csv");other=archive_rows(body);item["nerkhara_receipt"]=receipt;item["nerkhara_rows"]=len(other)
        except Exception as exc:item["nerkhara_error"]=f"{type(exc).__name__}: {str(exc)[:160]}"
        for win,(start,end) in windows.items():
            a,aa=study(base,start,end)
            w={"alanchand":aa}
            if other:
                b,bb=study(other,start,end)
                comp=[d for d in a.keys() & b.keys() if a[d]!="UNKNOWN" and b[d]!="UNKNOWN"]
                w.update(nerkhara=bb,comparable_days=len(comp),category_agreement=sum(a[d]==b[d] for d in comp),category_disagreement=sum(a[d]!=b[d] for d in comp),unknown_either=len(a)-len(comp))
            item["windows"][win]=w
        out["markets"][name]=item
    return out
if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("command",choices=["capture","replay"]);p.add_argument("output");a=p.parse_args()
    write_once(a.output,capture() if a.command=="capture" else replay())
