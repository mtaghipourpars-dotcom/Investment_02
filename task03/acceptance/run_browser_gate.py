"""Strict acceptance harness: real browser only, exact inventory, no acceptance on skip."""
import argparse
import json
import os
import platform
import subprocess
import sys
import unittest
from pathlib import Path
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from test_browser_vault import BrowserVaultTests
from test_customer_ui import CustomerBrowserTests
from test_wave2_browser import Wave2Browser
from test_dossier_browser import DossierBrowser

class Result(unittest.TextTestResult):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.passed=[]
    def addSuccess(self,test):
        super().addSuccess(test)
        self.passed.append(test.id())

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output",required=True,type=Path)
    args=p.parse_args()
    out=args.output.resolve()
    out.mkdir(parents=True,exist_ok=True)
    os.environ["INVESTMENT02_BROWSER_EVIDENCE"]=str(out)
    suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(c) for c in (BrowserVaultTests,CustomerBrowserTests,Wave2Browser,DossierBrowser))
    expected=sorted(t.id() for group in suite for t in group)
    if len(expected)!=23:raise RuntimeError("unexpected acceptance inventory")
    chrome=os.environ.get("CHROMIUM_PATH")
    version=None
    if chrome:
        try:
            v=subprocess.run([chrome,"--version"],capture_output=True,text=True,timeout=10)
            version=(v.stdout+v.stderr).strip()[:500]
        except (OSError,subprocess.TimeoutExpired) as e:version=str(e)
    started=datetime.now(timezone.utc).isoformat()
    with (out/"browser-test.log").open("w",encoding="utf-8") as fp:
        result=unittest.TextTestRunner(stream=fp,verbosity=2,resultclass=Result).run(suite)
    passed=set(result.passed)
    success=result.wasSuccessful() and not result.skipped and passed==set(expected)
    report={"scope":"SYNTHETIC_ONLY_ACTUAL_BROWSER_NOT_G09","commit":os.environ.get("GITHUB_SHA"),"run_id":os.environ.get("GITHUB_RUN_ID"),"started_at":started,"ended_at":datetime.now(timezone.utc).isoformat(),"platform":platform.platform(),"browser_version":version,"defined":len(expected),"executed":result.testsRun,"pass":len(passed),"acceptance": "PASS" if success else "NOT_PASS","passed":sorted(passed),"not_passed":sorted(set(expected)-passed),"skips":[[str(t),why] for t,why in result.skipped],"failures":[str(t) for t,_ in result.failures],"errors":[str(t) for t,_ in result.errors]}
    (out/"browser-result.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
    print((out/"browser-test.log").read_text(encoding="utf-8"))
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0 if success else 1

if __name__=="__main__":raise SystemExit(main())
