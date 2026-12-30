"""Public NerkhAra research capture, not a production feed or G04 certification.
Attribution: NerkhAra — https://nerkhara.com. Publisher terms:
https://nerkhara.com/en/api/; underlying rights/independence still unverified.
"""
import argparse, csv, hashlib, io, json, statistics, time
from datetime import datetime, date, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlparse
from core import positive, percentile
from historical_analysis import load, START, END, WEIGHT, FINENESS
D=Decimal
BASE="https://nerkhara.com/api/v1/"
MAP={"gold-18k":("gold","GOLD_18K_GRAM"),"coin-emami":("coin","COIN_IMAMI"),"usd":("usd","USD_FREE_MARKET")}
ATTR="NerkhAra — https://nerkhara.com"
MAX_BYTES=2_000_000

def now():return datetime.now(timezone.utc)
def provider_utc(s):
    t=datetime.fromisoformat(s)
    return t.replace(tzinfo=timezone.utc) if t.tzinfo is None else t.astimezone(timezone.utc)
def validate(obj, iid, at):
    if obj["api"]!="nerkhara/v1":raise ValueError("unexpected api")
    item=obj["item"]
    if item["id"]!=iid or item["unit"]!="IRT" or item["stale"] is not False:raise ValueError("identity/unit/stale")
    if item["method"] not in ("average","lead") or type(item["sources"]) is not int or item["sources"]<1:raise ValueError("unqualified method")
    if item.get("as_of") is not None:raise ValueError("not current market quote")
    effective=provider_utc(item["updated_utc"]); generated=provider_utc(obj["generated_utc"])
    age=(at-effective).total_seconds()
    if not effective<=generated<=at or not 0<=age<=900:raise ValueError("outside research freshness window")
    return {"market":MAP[iid][1],"price_irr":str(positive(str(item["price"]))*10),"effective_at":effective.isoformat(),"age_seconds":age,
            "reported_source_count":item["sources"],"method":item["method"],"spread_pct":item.get("spread_pct"),
            "mode":"RESEARCH_ONLY_NOT_LIVE_QUALIFIED"}
def request(path):
    endpoint=BASE+path
    started=now()
    with urlopen(Request(endpoint,headers={"User-Agent":"Investment02-research/1.0","Accept":"application/json,text/csv"}),timeout=15) as response:
        if urlparse(response.geturl()).hostname!="nerkhara.com" or response.status!=200:raise ValueError("unexpected redirect/status")
        raw=response.read(MAX_BYTES+1)
        if not raw or len(raw)>MAX_BYTES:raise ValueError("empty or oversized response")
        receipt={"url":endpoint,"started_at":started.isoformat(),"received_at":now().isoformat(),
                 "http_status":response.status,"content_type":response.headers.get("Content-Type"),"http_date":response.headers.get("Date"),
                 "etag":response.headers.get("ETag"),"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
    return receipt,raw
def capture():
    observations=[]
    for iid in MAP:
        entry={"id":iid,"status":"FAILED"}
        try:
            receipt,raw=request("latest/"+iid+".json");entry.update(receipt)
            obj=json.loads(raw)
            entry["raw_json_utf8"]=raw.decode("utf-8")
            entry["normalized"]=validate(obj,iid,datetime.fromisoformat(receipt["received_at"]))
            entry["status"]="RESEARCH_VALID"
        except Exception as exc:entry["error"]=type(exc).__name__+": "+str(exc)[:150]
        observations.append(entry);time.sleep(0.25)
    return {"attribution":ATTR,"terms":"https://nerkhara.com/en/api/","scope":"single research capture; no G04 or rights approval","observations":observations}
def archive_rows(raw):
    rows={}
    for r in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
        day=date.fromisoformat(r["date"]);price=positive(r["value"])*10
        if day in rows:raise ValueError("duplicate date")
        rows[day]=price
    if not rows:raise ValueError("empty archive")
    return rows
def stats(v):
    if not v:return {"n":0}
    return {"n":len(v),"median_abs_pct":str(statistics.median(v)),"p95_abs_pct":str(percentile(v,D(".95"))),"max_abs_pct":str(max(v))}
def gap_map(gold,coin):
    return {day:(coin[day]/(gold[day]/D(".75")*WEIGHT*FINENESS)-1)*100 for day in gold.keys() & coin.keys()}
def classify(gaps,day,min_samples,lower,upper):
    hist=[v for d,v in gaps.items() if day-timedelta(days=90)<=d<day]
    if day not in gaps or len(hist)<min_samples:return "UNKNOWN"
    return "LOW" if gaps[day]<percentile(hist,lower) else "HIGH" if gaps[day]>percentile(hist,upper) else "BALANCED"
def consensus_category(a,b):
    if a not in {"LOW","BALANCED","HIGH"} or b not in {"LOW","BALANCED","HIGH"}:
        return "UNKNOWN_MISSING"
    return a if a==b else "UNKNOWN_SOURCE_DISAGREEMENT"

def compare_archives(directory, archive_dir=None, replay_manifest=None):
    other={};base={};results={}
    for iid,(name,_) in MAP.items():
        if replay_manifest is not None:
            rec=replay_manifest["receipts"][name];h=rec["sha256"]
            if len(h)!=64 or any(c not in "0123456789abcdef" for c in h):raise ValueError("invalid digest")
            raw=(archive_dir/f"{name}-{h}.csv").read_bytes()
            if hashlib.sha256(raw).hexdigest()!=h:raise ValueError("research checkpoint hash mismatch")
        else:rec,raw=request("history/"+iid+".csv")
        other[name]=archive_rows(raw)
        if archive_dir is not None and replay_manifest is None:
            with open(archive_dir/f"{name}-{rec['sha256']}.csv","xb") as f:f.write(raw)
        prev,_=load(directory/f"history-{name}.csv");base[name]={d:v for d,(v,note) in prev.items() if not note}
        dates=sorted(d for d in base[name].keys() & other[name].keys() if START<=d<=END)
        differences=[abs(other[name][d]-base[name][d])/base[name][d]*100 for d in dates]
        results[name]={"receipt":rec,"archive_rows":len(other[name]),"first":str(min(other[name])),"last":str(max(other[name])),
                       "common_window":stats(differences),"above_5pct":sum(v>5 for v in differences)}
    a=gap_map(base["gold"],base["coin"]);b=gap_map(other["gold"],other["coin"])
    dates=[START+timedelta(days=i) for i in range((END-START).days+1)]
    variants=[]
    for n,lower,upper in [(60,D(".25"),D(".75")),(75,D(".25"),D(".75")),(60,D(".20"),D(".80")),(60,D(".30"),D(".70"))]:
        pairs=[(classify(a,d,n,lower,upper),classify(b,d,n,lower,upper)) for d in dates]
        comparable=[p for p in pairs if "UNKNOWN" not in p]
        agreement=sum(x==y for x,y in comparable)
        from collections import Counter
        consensus=dict(Counter(consensus_category(x,y) for x,y in pairs))
        variants.append({"consensus":consensus,"min_samples":n,"percentiles":[str(lower),str(upper)],"comparable_days":len(comparable),
                         "agreement":agreement,"disagreement":len(comparable)-agreement,"unknown_days":len(pairs)-len(comparable)})
    return {"attribution":ATTR,"baseline":"AlanChand CC BY 4.0, historical-data/","mode":"RETROSPECTIVE_CROSS_SOURCE_RESEARCH",
            "window":[str(START),str(END)],"results":results,"thermometer_sensitivity":variants,
            "limits":"Provider method may differ; shared upstream possible, current archive editions not original known-at vintages. Archive notes absent from NerkhAra CSV; estimated rows cannot be excluded there. Neither accuracy nor independence proved."}
def write_once(path,obj):
    with open(path,"x",encoding="utf-8") as f:json.dump(obj,f,ensure_ascii=False,indent=2,allow_nan=False);f.write("\n")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("command",choices=["capture","compare"]);p.add_argument("output");p.add_argument("--private-archive-dir");p.add_argument("--replay-manifest");a=p.parse_args()
    archive=Path(a.private_archive_dir) if a.private_archive_dir else None
    if archive:
        archive.mkdir(mode=0o700,parents=True,exist_ok=True)
        if archive.resolve().is_relative_to(Path(__file__).parent.resolve()):raise ValueError("archive must be outside public repo")
    if a.replay_manifest and (a.command!="compare" or not archive):raise ValueError("replay needs archive directory and compare mode")
    manifest=json.loads(Path(a.replay_manifest).read_text()) if a.replay_manifest else None
    result=capture() if a.command=="capture" else compare_archives(Path(__file__).parent/"historical-data",archive,manifest)
    write_once(a.output,result)
    print(a.output)
