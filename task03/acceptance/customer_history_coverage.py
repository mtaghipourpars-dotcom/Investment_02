"""Reproducible retrospective coverage audit of retained AlanChand archive.
Counts qualified archive rows only, not verified market sessions or live eligibility.
No forward-fill or changes to runtime policy.
"""
import json
import sys
from pathlib import Path
from datetime import date,timedelta
from statistics import median
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"task02"))
from historical_analysis import load
WINDOWS={"recent_184":(date(2026,6,29),date(2026,12,29)),
         "nowruz_22":(date(2026,3,15),date(2026,4,5)),
         "post_nowruz_84":(date(2026,4,6),date(2026,6,28))}
def audit():
    result={"scope":"RETROSPECTIVE_ARCHIVE_ONLY_NOT_G04","source":"AlanChand CC BY 4.0 historical archive https://alanchand.com/en/privacy","policy":"90 calendar days before each evaluation date; exclude marked estimates; require current row; no fill; 72/75 research thresholds only; actual sessions not proved","windows":{k:[a.isoformat(),b.isoformat()] for k,(a,b) in WINDOWS.items()},"daily_columns":["valid_previous","current_valid","missing_previous","marked_previous"],"daily_order":"one row per evaluation date starting at the window start, inclusive","markets":{}}
    for market in ("gold","coin","usd"):
        rows,metadata=load(ROOT/"task02"/"historical-data"/f"history-{market}.csv")
        valid={d for d,(v,note) in rows.items() if not note}
        entry={"archive":metadata,"windows":{}}
        for name,(start,end) in WINDOWS.items():
            observations=[]
            for i in range((end-start).days+1):
                day=start+timedelta(days=i)
                previous=[day-timedelta(days=n) for n in range(1,91)]
                n=sum(d in valid for d in previous)
                observations.append({"date":day.isoformat(),"valid_previous":n,"current_valid":day in valid,
                          "missing_previous":sum(d not in rows for d in previous),"marked_previous":sum(d in rows and d not in valid for d in previous)})
            counts=[o["valid_previous"] for o in observations]
            entry["windows"][name]={"days":len(counts),"previous_min":min(counts),"previous_median":median(counts),"previous_max":max(counts),
                "current_valid":sum(o["current_valid"] for o in observations),
                "qualified_75":sum(o["current_valid"] and o["valid_previous"]>=75 for o in observations),
                "qualified_72":sum(o["current_valid"] and o["valid_previous"]>=72 for o in observations),
                "daily":[[o["valid_previous"],int(o["current_valid"]),o["missing_previous"],o["marked_previous"]] for o in observations]}
        result["markets"][market]=entry
    return result
if __name__=="__main__":
    print(json.dumps(audit(),ensure_ascii=False,separators=(",",":")))
