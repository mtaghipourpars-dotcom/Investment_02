"""Reference output generator for a future Node transport; never a runtime fallback."""
import json
import sys
import tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "task03"))
from fastapi.testclient import TestClient
from backend.api import create_app

def capture():
    p = {"tolerance": "", "fomo": "", "capacity": ""}
    def payload(preset, commands=None, consent=True):
        return {"preset":preset, "commands":commands or [], "profile":p,
                "synthetic_consent":consent}
    cases = [
      ("empty", payload("empty")),
      ("bank-obligation-first", payload("bank")),
      ("gold-and-dollar", payload("gold")),
      ("locked-risk", payload("locked")),
      ("persian-decimal-unknown", payload("bank", [{"kind":"OPEN","instrument":"gold","quantity":"۲٫۵","owned":"YES","free":"UNKNOWN"}])),
      ("invalid-quantity", payload("bank", [{"kind":"OPEN","instrument":"gold","quantity":"1e6","owned":"YES","free":"UNKNOWN"}])),
      ("consent-denied", payload("bank", consent=False)),
    ]
    out = []
    with tempfile.TemporaryDirectory() as d, TestClient(create_app(d),base_url="http://127.0.0.1:8765") as client:
        for name, body in cases:
            r=client.post("/api/backend/experience/preview",json=body,headers={"Origin":"http://127.0.0.1:8765"})
            out.append({"id":name,"method":"POST","path":"/api/backend/experience/preview","request":body,"status":r.status_code,"response":r.json()})
    return {"schema_version":"1.0.0","fixture_mode":"SYNTHETIC_ONLY","baseline_commit":"7e0cfb3d1ff7fd669721e11a667680d432d155d6","cases":out}
if __name__ == "__main__":
    actual=capture()
    if sys.argv[1:] == ["--verify"]:
        expected=json.loads((ROOT/"studio/oracle-cases.json").read_text(encoding="utf-8"))
        if actual != expected:
            raise SystemExit("ORACLE_DRIFT: do not regenerate expected results to make tests pass")
        print(f"ORACLE PASS: {len(actual['cases'])} exact status/body comparisons")
    elif not sys.argv[1:]:
        print(json.dumps(actual,ensure_ascii=False,separators=(",",":"),sort_keys=True))
    else:
        raise SystemExit("usage: python studio/oracle.py [--verify]")
