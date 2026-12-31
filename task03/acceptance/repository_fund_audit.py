"""Research-only source audit of pinned fund exports, not a quote adapter.

No external calls or customer output. Dates and fields are source claims,
not a verified market calendar, instrument identity, price unit or adjustment.
"""
import argparse, hashlib, json, re
from collections import Counter
from datetime import datetime
from decimal import Decimal
from pathlib import Path

HEADER=(" <TICKER> <DTYYYYMMDD> <FIRST> <HIGH> <LOW> <CLOSE> <VALUE> <VOL> "
        "<OPENINT> <PER> <OPEN> <LAST>").split()
NUMERIC=re.compile(r"[0-9]+(?:\.[0-9]+)?\Z")
def cells(line):
    return [x.strip() for x in line.split("|")[1:-1]]
def decimal_value(s):
    if not NUMERIC.fullmatch(s):raise ValueError("invalid nonnegative decimal")
    v=Decimal(s)
    if not v.is_finite():raise ValueError("nonfinite")
    return v
def integer_value(s):
    v=decimal_value(s)
    if v!=v.to_integral_value():raise ValueError("fractional count")
    return int(v)
def verify_blob(raw,entry):
    if len(raw)!=entry["size"]:raise ValueError("size mismatch")
    actual=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    if actual!=entry["git_blob_sha"]:raise ValueError("git blob mismatch")
    return hashlib.sha256(raw).hexdigest()
def audit_daily(text):
    rows=[cells(l) for l in text.splitlines() if l.startswith("|")]
    if len(rows)<3 or rows[0]!=HEADER:raise ValueError("daily schema mismatch")
    parsed=[];invalid=[];anomaly=[];identities=set()
    for k,r in enumerate(rows[2:],3):
        try:
            if len(r)!=len(HEADER):raise ValueError("column count")
            name,d,*_=r
            if not name or not re.fullmatch(r"[0-9]{8}",d) or r[9]!="D":raise ValueError("daily key")
            datetime.strptime(d,"%Y%m%d")
            prices=[decimal_value(r[i]) for i in (2,3,4,5,10,11)]
            for i in (6,7,8):integer_value(r[i])
            first,high,low,close,previous,last=prices
            identities.add(name);parsed.append((d,previous,close))
            if high<max(first,low,close) or low>min(first,high,close):
                anomaly.append({"date":d,"row":k,"reason":"FIRST_OR_CLOSE_OUTSIDE_HIGH_LOW"})
            if any(x==0 for x in (first,high,low,close)):
                anomaly.append({"date":d,"row":k,"reason":"ZERO_PRICE_NEEDS_CONTEXT"})
        except (ValueError,ArithmeticError):invalid.append(k)
    if len(identities)>1:raise ValueError("multiple instruments in daily file")
    parsed.sort(key=lambda x:x[0])
    duplicates=sum(n-1 for n in Counter(x[0] for x in parsed).values())
    comparisons=[(a,b) for a,b in zip(parsed,parsed[1:]) if a[0]!=b[0]]
    return {"rows":len(rows)-2,"parsed":len(parsed),"invalid_lines":invalid,
            "duplicate_dates":duplicates,"source_label":next(iter(identities),None),
            "first_date":parsed[0][0] if parsed else None,"last_date":parsed[-1][0] if parsed else None,
            "prior_close_equals_open":sum(a[2]==b[1] for a,b in comparisons),"adjacent_comparisons":len(comparisons),
            "anomalies":anomaly,"price_unit":"UNKNOWN","adjustment_method":"UNKNOWN",
            "identity_status":"LABEL_ONLY","open_semantics":"PREVIOUS_CLOSE_CANDIDATE_NOT_EXECUTION_PRICE"}
def audit_snapshot(text):
    rows=[cells(l) for l in text.splitlines() if l.startswith("|")]
    header=next((i for i,r in enumerate(rows) if r[:3]==["نماد","نام","تعداد"]),None)
    if header is None:raise ValueError("snapshot schema mismatch")
    dates=[r[0] for r in rows[:header] if r and "دیده بان بازار :" in r[0]]
    if len(dates)!=1:raise ValueError("snapshot date missing or ambiguous")
    records=[];invalid=[];scientific_value=0
    for i,r in enumerate(rows[header+1:],header+2):
        if r and all(re.fullmatch(r"[- :]*",v) for v in r):continue
        try:
            if len(r)!=15 or not r[0]:raise ValueError("shape")
            for j in (2,3):integer_value(r[j])
            # Excel-derived scientific notation loses significant digits;
            # preserve/count it as approximate, never use as exact turnover.
            approx=bool(re.fullmatch(r"[0-9]+(?:\.[0-9]+)?[Ee]\+[0-9]{1,2}",r[4]))
            if not approx:integer_value(r[4])
            first=decimal_value(r[6]);records.append((r[0],first));scientific_value+=approx
        except (ValueError,ArithmeticError):invalid.append(i)
    return {"rows":len(records),"invalid_lines":invalid,"source_date_label":dates[0],
            "duplicate_symbol_rows":sum(n-1 for n in Counter(x[0] for x in records).values()),
            "zero_first":sum(x[1]==0 for x in records),"scientific_notation_value_rows":scientific_value,
            "capture_time":"UNKNOWN","data_kind":"DAILY_SNAPSHOT_NOT_ORDER_BOOK"}
def audit(root,manifest):
    out=[];seen=set()
    for e in manifest["files"]:
        rel=Path(e["path"])
        if rel.is_absolute() or rel.parts[:1]!=("Data",) or len(rel.parts)!=2 or rel.suffix!=".md" or e["path"] in seen:
            raise ValueError("unexpected or duplicate manifest path")
        seen.add(e["path"]);p=root/rel
        if p.is_symlink() or p.resolve().parent!=(root/"Data").resolve():raise ValueError("unexpected path")
        raw=p.read_bytes();sha=verify_blob(raw,e);s=raw.decode("utf-8")
        if e["kind"]=="DAILY_EXPORT":stats=audit_daily(s)
        elif e["kind"]=="SNAPSHOT":stats=audit_snapshot(s)
        else:raise ValueError("unknown source kind")
        out.append({**e,"sha256":sha,**stats})
    return {"schema_version":"1.0.0","repository":manifest["repository"],"commit":manifest["commit"],"tree":manifest["tree"],
            "classification":"HISTORICAL_RESEARCH_ONLY","customer_eligible":False,"live_eligible":False,
            "rights_status":"UNVERIFIED","canonical_observation_emitted":False,
            "limitations":["No verified instrument code/ISIN or price unit","Adjustment/corporate actions and publication timestamp unknown",
                           "No source independence, calendar confirmation, NAV or permission for commercial republication",
                           "Not an executable fill or order-book history","Snapshot scientific-notation turnover is approximate; not an exact canonical amount"],"files":out}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("source",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--manifest",type=Path,default=Path(__file__).with_name("repository-fund-manifest.json"))
    args=p.parse_args();result=audit(args.source,json.loads(args.manifest.read_text(encoding="utf-8")))
    with args.output.open("x",encoding="utf-8") as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write("\n")
if __name__=="__main__":main()
