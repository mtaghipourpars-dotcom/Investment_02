"""CI comparator against the prior committed lock; never certifies legal evidence."""
import argparse, json, subprocess
from pathlib import Path
from .release_gate import load_gate, GateBlocked, ROOT

def check_transition(previous, current):
    if previous.get("status") == "APPROVED_G08" and previous.get("sha256") != current["sha256"]:
        if current["status"] != "APPROVED_G08" or current.get("review_id") == previous.get("review_id"):
            raise GateBlocked("approved copy changed without a new G08 review ID")
    if current["status"] == "APPROVED_G08" and previous.get("status") != "APPROVED_G08":
        if not current.get("review_id"):
            raise GateBlocked("review ID required")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--base", required=True)
    a=p.parse_args()
    gate=load_gate()
    prior=json.loads(subprocess.check_output(["git","show",f"{a.base}:task03/web/copy-lock.json"],cwd=ROOT.parent,text=True,encoding="utf-8"))
    current=json.loads((ROOT/"web/copy-lock.json").read_text(encoding="utf-8"))
    check_transition(prior,current)
    # A previously approved hash cannot be re-approved with its old ID after
    # an intervening revocation/draft. The latest approved lock is the baseline.
    if current["status"]=="APPROVED_G08" and prior.get("status")!="APPROVED_G08":
        commits=subprocess.check_output(["git","log","--format=%H",a.base,"--","task03/web/copy-lock.json"],cwd=ROOT.parent,text=True,encoding="utf-8").splitlines()
        for rev in commits:
            historical=json.loads(subprocess.check_output(["git","show",f"{rev}:task03/web/copy-lock.json"],cwd=ROOT.parent,text=True,encoding="utf-8"))
            if historical.get("status")=="APPROVED_G08":
                check_transition(historical,current)
                break
    print("Copy drift guard passed. Legal approval is not inferred:",gate["copy_status"])

if __name__=="__main__":main()
