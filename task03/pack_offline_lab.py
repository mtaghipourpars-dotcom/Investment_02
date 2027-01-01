"""Small explicit runtime archive, not a second application or a Python installer."""
import argparse, hashlib, json, zipfile
from pathlib import Path
from zoneinfo import TZPATH
ROOT=Path(__file__).resolve().parent
FILES=(
    "offline_lab.py","START_OFFLINE_STUDY.cmd","OFFLINE_STUDY.fa.md","gates.json",
    "web_server.py","facade.py","four_questions.py","market_calendar.py","market-calendar-fixture.json",
    "wave1.py","wave2_market.py",
    "contracts/__init__.py","contracts/canonical.py","contracts/adapter.py",
    "qa/__init__.py","qa/policy.py","qa/precision.py",
    "backend/__init__.py","backend/release_gate.py","backend/customer_experience.py",
    "backend/instrument_master.py","backend/investment_ledger.py","backend/ledger_valuation.py",
    "backend/financial_truth.py","backend/wave1_snapshot.py","web/customer.html","web/customer.mjs",
    "web/customer.css","web/copy.fa.json","web/copy-lock.json","web/fonts/LICENSE-NOTO.txt",
    "web/fonts/NotoSansArabic-Regular.woff2","web/fonts/NotoSansArabic-Bold.woff2"
)
def pack(destination,commit):
    files={p:(ROOT/p).read_bytes() for p in FILES}
    zone=next((Path(p)/"Asia/Tehran" for p in TZPATH if (Path(p)/"Asia/Tehran").is_file()),None)
    if zone is None:raise RuntimeError("IANA zoneinfo file required on build machine")
    files["tzdata/Asia/Tehran"]=zone.read_bytes()
    files["tzdata/NOTICE.txt"]=b"IANA timezone database, Asia/Tehran, taken from build system zoneinfo. IANA tzdb data is public domain. Synthetic calendar remains non-official.\n"
    files["manifest.json"]=json.dumps({"source_commit":commit,"mode":"SYNTHETIC_OFFLINE_LAB",
        "sha256":{p:hashlib.sha256(d).hexdigest() for p,d in sorted(files.items())}},indent=2).encode()
    with zipfile.ZipFile(destination,"w",compression=zipfile.ZIP_DEFLATED) as z:
        for name,data in sorted(files.items()):
            info=zipfile.ZipInfo(name,date_time=(2026,1,1,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,data)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("destination");p.add_argument("--commit",required=True);a=p.parse_args();pack(a.destination,a.commit)
