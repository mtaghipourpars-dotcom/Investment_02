"""Research-only paired archive diagnostics; never updates product formula or certifies source fault."""
import json
from collections import Counter
from datetime import date,timedelta
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from bisect import bisect_left,bisect_right
from research_gate import ROOT, load, request, archive_rows, classify_price, _percentile, write_once

START,END=date(2026,6,29),date(2026,12,29)
NOW_START,NOW_END=date(2026,3,15),date(2026,4,5)
PRIOR=Path(__file__).with_name("historical-price-ruler-replay.json")
PAIRS=(("gold","gold-18k"),("coin","coin-emami"),("usd","usd"))
def dates(start,end):
    return [start+timedelta(days=i) for i in range((end-start).days+1)]
def prior(values,d):
    return sorted(Fraction(values[a]) for a in dates(d-timedelta(days=90),d-timedelta(days=1)) if a in values)
def rank(v,history):
    # Midrank empirical CDF, as a diagnostic distinct from linearly interpolated quartiles.
    return Fraction(100*(bisect_left(history,v)+bisect_right(history,v)),2*len(history))
def describe(values,d):
    h=prior(values,d)
    c=classify_price(values,d)
    if c=="UNKNOWN":return None
    return (c,rank(Fraction(values[d]),h),len(h))
def proposed_category(r):
    return "LOWER" if r<22 else "UPPER" if r>78 else "MIDDLE"
def hysteresis(r,last):
    if last=="LOWER" and r<=28:return "LOWER"
    if last=="UPPER" and r>=72:return "UPPER"
    return proposed_category(r)
def compare(a,b):
    diff=[];counts=Counter();hyst=Counter();midrank=Counter();last=[None,None];raw_agree=0
    for d in dates(START,END):
        x,y=describe(a,d),describe(b,d)
        if not x or not y:
            counts["unknown"]+=1;last=[None,None];continue
        cx,rx,nx=x;cy,ry,ny=y
        m1="LOWER" if rx<25 else "UPPER" if rx>75 else "MIDDLE"
        m2="LOWER" if ry<25 else "UPPER" if ry>75 else "MIDDLE"
        midrank["agreement" if m1==m2 else "disagreement"]+=1
        last=[hysteresis(rx,last[0]),hysteresis(ry,last[1])]
        hyst["comparable"]+=1;hyst["agreement" if last[0]==last[1] else "disagreement"]+=1
        if cx==cy:raw_agree+=1;continue
        boundaries={"LOWER/MIDDLE":25,"MIDDLE/UPPER":75}
        boundary=boundaries.get("/".join(sorted((cx,cy))))
        gap=abs(rx-ry);price_gap=abs(a[d]-b[d])/a[d]*100
        if boundary is not None and gap<=3 and max(abs(rx-boundary),abs(ry-boundary))<=3 and price_gap<=1:
            label="BOUNDARY_SMALL_CANDIDATE"
        elif price_gap>=5:
            label="LARGE_RATE_DISCREPANCY_UNRESOLVED"
        else:
            label="UNRESOLVED_TIMESTAMP_OR_BASIS_OR_SOURCE"
        counts[label]+=1
        diff.append({"date":d.isoformat(),"alanchand_category":cx,"nerkhara_category":cy,"alanchand_percentile":round(float(rx),4),"nerkhara_percentile":round(float(ry),4),"rank_gap_pp":round(float(gap),4),"relative_price_gap_pct":round(float(price_gap),4),"prior_samples_alanchand":nx,"prior_samples_nerkhara":ny,"diagnostic_bucket":label,"cause_verified":False})
    return {"agreement":raw_agree,"disagreements":len(diff),"unknown":counts["unknown"],"buckets":dict(counts),"dates":diff,"midrank_without_hysteresis":dict(midrank),"hypothetical_percentile_hysteresis":dict(hyst)}
def gap_study(values):
    ds=dates(NOW_START,NOW_END);out=Counter()
    spans=[]
    for d in ds:
        h=prior(values,d)
        if d in values:out["current_observed"]+=1
        if d in values and len(h)>=72:out["qualified_72_of_90"]+=1
        if d in values and len(h)>=75:out["qualified_75_of_90"]+=1
        obs=sorted(x for x in values if x<d)
        if d in values and len(obs)>=90:
            out["qualified_90_observations"]+=1
            spans.append((d-obs[-90]).days)
    return {"days":len(ds),**out,"span_days_90_observations_min":min(spans,default=None),"span_days_90_observations_max":max(spans,default=None)}
def run():
    baseline=json.loads(PRIOR.read_text())
    result={"scope":"RETROSPECTIVE_DIAGNOSTICS_ONLY","sources":["AlanChand CC BY 4.0 https://alanchand.com/en/privacy","NerkhAra https://nerkhara.com/en/api/"],"policy":{"rank_metric":"empirical midrank; original labels use interpolated quartile","boundary_candidate":"adjacent categories, rank gap <=3 pp, both within 3pp of common threshold; relative rate gap <=1%","large_rate_discrepancy":">=5% relative quote gap; NOT proved source error","other":"unresolved: date-only archive has no time/type/venue provenance for causal attribution","hysteresis":"research only: enter low below 22 or upper above 78, retain low through 28 or upper through 72; unknown resets state; not tuned or approved","gap":"no forward fill; observations do not prove an official active session"},"markets":{}}
    for name,iid in PAIRS:
        item={}
        try:
            raw,meta=load(ROOT/"task02"/"historical-data"/f"history-{name}.csv")
            a={d:v for d,(v,n) in raw.items() if not n}
            rec,body=request(f"history/{iid}.csv");b=archive_rows(body)
            old=baseline["markets"][name]
            item={"receipt":rec,"same_archive_as_previous":rec["sha256"]==old["nerkhara_receipt"]["sha256"],"same_alanchand_as_previous":meta["sha256"]==old["alanchand"]["sha256"],**compare(a,b),"nowruz_window":{"alanchand":gap_study(a),"nerkhara":gap_study(b)}}
            item["same_counts_as_previous"]=item["disagreements"]==old["windows"]["evaluation_184_days"]["category_disagreement"]
        except Exception as exc:item={"error":type(exc).__name__+": "+str(exc)[:250]}
        result["markets"][name]=item
    return result
if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("output");args=p.parse_args()
    write_once(args.output,run())
