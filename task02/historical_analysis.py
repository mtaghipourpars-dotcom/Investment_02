"""Retrospective day-ordered validation on AlanChand CC BY 4.0 daily CSV archive.
Not point-in-time vintage replay; no live quotes, no trade recommendation."""
import csv, hashlib, json
from datetime import date,timedelta
from decimal import Decimal
from pathlib import Path
from collections import Counter
from core import percentile,jsonable
ROOT=Path(__file__).parent
D=Decimal
START=date(2026,6,29); END=date(2026,12,29)
WARMUP=START-timedelta(days=90); WEIGHT=D("8.136"); FINENESS=D(".9")
MIN_SAMPLES=60;MIN_COVERAGE=D(".60")
def load(path):
    raw=path.read_bytes();data={}
    with path.open(encoding="utf-8-sig",newline="") as fp:
        for row in csv.DictReader(fp):
            dt=date.fromisoformat(row["date"]);price=D(row["price_irr"])
            if dt in data or not price.is_finite() or price<=0:raise ValueError("invalid or duplicate row")
            data[dt]=(price,row.get("note","").strip())
    return data,{"sha256":hashlib.sha256(raw).hexdigest(),"rows":len(data),"first":min(data).isoformat(),"last":max(data).isoformat(),"notes":dict(Counter(n for _,n in data.values() if n))}
def analyse(directory):
    raw={};meta={}
    for name in ("gold","coin","usd"):
        raw[name],meta[name]=load(directory/f"history-{name}.csv")
    gaps={}
    for dt in sorted(raw["gold"].keys() & raw["coin"].keys()):
        g,gn=raw["gold"][dt];c,cn=raw["coin"][dt]
        if gn or cn:continue
        metal=g/D(".75")*WEIGHT*FINENESS
        gaps[dt]=(c-metal)/metal*100
    results=[];categories=Counter();reasons=Counter()
    for i in range((END-START).days+1):
        day=START+timedelta(days=i)
        prev=[g for d,g in gaps.items() if day-timedelta(days=90)<=d<day]
        n=len(prev);cov=D(n)/90
        if day not in gaps:category="UNKNOWN";reason="MISSING_OR_NOTED_ESTIMATE"
        elif n<MIN_SAMPLES or cov<MIN_COVERAGE:category="UNKNOWN";reason="INSUFFICIENT_HISTORY"
        else:
            p25,p75=percentile(prev,D(".25")),percentile(prev,D(".75"));v=gaps[day]
            category="LOW_RELATIVE" if v<p25 else "HIGH_RELATIVE" if v>p75 else "BALANCED_RELATIVE";reason=None
        row={"date":day,"samples":n,"coverage":cov,"category":category,"reason":reason}
        if category!="UNKNOWN":row.update(gap_pct=v,p25=p25,p75=p75)
        results.append(row);categories[category]+=1
        if reason:reasons[reason]+=1
    # Describe hypothetical fixed holdings using published historical USD/gold quotes, not real customer data.
    comparators=[]
    for day in (START,END):
        if all(day in raw[k] and not raw[k][day][1] for k in ("gold","coin","usd")):
            g=raw["gold"][day][0];c=raw["coin"][day][0];u=raw["usd"][day][0]
            total=D("50000000")+2*g+c+100*u
            comparators.append({"date":day,"hypothetical_units":{"bank_irr":50000000,"gold_g":2,"coin":1,"usd":100},"total_irr":total,"usd_equivalent":total/u,"gold18g_equivalent":total/g,"source":"AlanChand historical archive"})
        else:comparators.append({"date":day,"status":"UNKNOWN"})
    return jsonable({"mode":"RETROSPECTIVE_ARCHIVE_NOT_LIVE","provider":"AlanChand","license":"CC BY 4.0 daily price history only","attribution":"https://alanchand.com/en/privacy","input_metadata":meta,"evaluation":{"start":START,"end":END,"warmup_start":WARMUP,"calendar_days":len(results),"categories":dict(categories),"unknown_reasons":dict(reasons),"qualified_days":len(results)-categories["UNKNOWN"],"min_samples_provisional":MIN_SAMPLES,"min_coverage_provisional":MIN_COVERAGE,"method":"same-date coin vs gold18 metal content only; 8.136g gross x 0.9 fineness, no minting/fees; prior 90 calendar days excluding current, reject any note","coin_spec_reference":"https://nournews.ir/fa/news/171531/","limitation":"source archive is revised snapshot at acquisition; original known-at and source independence unavailable; not verified historical point-in-time backtest, no asserted predictive validity"},"hypothetical_comparators":comparators,"daily_results":results})
if __name__=="__main__":
    out=analyse(ROOT/"historical-data")
    print(json.dumps(out,ensure_ascii=False,indent=2))
