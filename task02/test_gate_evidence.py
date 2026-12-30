import unittest
from datetime import datetime,timedelta
from copy import deepcopy
from gate_evidence import *

class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.plan={"start_date":"2026-01-01","frozen_at":"2025-12-30T00:00:00+00:00","max_poll_delay_seconds":60,"max_age_seconds":300,
                   "providers":{p:{"rights_reference":"fixture","upstream_reference":"fixture","upstream_id":p} for p in ("a","b")},
                   "rate_types":{m:"fixture" for m in MARKETS},"slots":[]}
        self.receipts=[]
        for i in range(7):
            due=(datetime.fromisoformat("2026-01-01T10:00:00+03:30")+timedelta(days=i)).isoformat()
            for p in ("a","b"):
                for m,unit in MARKETS.items():
                    s={"provider":p,"market":m,"due_at":due}; self.plan["slots"].append(s)
                    self.receipts.append({**s,"status":"success","received_at":due,"effective_at":due,"unit":unit,"currency":"IRR","rate_type":"fixture","price":"42","mode":"OBSERVED","raw_payload":{"fake":True},"raw_sha256":digest({"fake":True})})
        self.cut="2026-01-08T00:00:00+03:30"
    def result(self):return assess_polls(self.plan,self.receipts,self.cut)
    def test_candidate_not_pass(self):self.assertEqual(self.result()["status"],"CANDIDATE_REVIEW_REQUIRED")
    def test_missing(self):
        self.receipts.pop();self.assertEqual(self.result()["status"],"BLOCKED")
    def test_duplicate(self):
        self.receipts.append(self.receipts[0]);self.assertEqual(self.result()["status"],"BLOCKED")
    def test_early(self):
        self.cut="2026-01-07T23:59:59+03:30";self.assertFalse(self.result()["seven_days_elapsed"])
    def test_no_rights(self):
        self.plan["providers"]["a"]["rights_reference"]="";self.assertEqual(self.result()["status"],"BLOCKED")
    def test_same_upstream(self):
        self.plan["providers"]["b"]["upstream_id"]="a";self.assertEqual(self.result()["status"],"BLOCKED")
    def test_bad_unit(self):
        self.receipts[1]["unit"]="unknown";self.assertEqual(self.result()["status"],"BLOCKED")
    def test_hash(self):
        self.receipts[1]["raw_payload"]={};self.assertEqual(self.result()["status"],"BLOCKED")
    def test_stale(self):
        self.receipts[0]["effective_at"]="2025-12-31T00:00:00+00:00";self.assertEqual(self.result()["status"],"BLOCKED")
    def test_duplicate_schedule(self):
        self.plan["slots"].append(self.plan["slots"][0])
        with self.assertRaises(ValueError):self.result()
    def test_vintage(self):
        a={"provider":"a","market":"usd","effective_at":"2026-01-01T08:00:00+00:00","known_at":"2026-01-01T09:00:00+00:00","payload":10,"sha256":digest(10)}
        b={**a,"known_at":"2026-01-02T09:00:00+00:00","payload":12,"sha256":digest(12)}
        self.assertEqual(replay_vintages([b,a],"2026-01-01T10:00:00+00:00"),[a])
        self.assertEqual(replay_vintages([b,a],"2026-01-03T10:00:00+00:00"),[b])
    def test_no_customer_evidence(self):self.assertEqual(assess_customers([])["status"],"BLOCKED")
    def test_customer_threshold(self):
        rows=[{**{k:"true" for k in BOOL_FIELDS},"participant_code":str(i),"entry_seconds":"50","fixture_version":"synthetic","prototype_commit":"fixture","observer_code":"fixture","withdrawn":"false","critical_unit_error":"false","critical_privacy_error":"false"} for i in range(10)]
        self.assertEqual(assess_customers(rows)["status"],"CANDIDATE_REVIEW_REQUIRED")
        rows[0]["critical_privacy_error"]="true";self.assertEqual(assess_customers(rows)["status"],"BLOCKED")
        rows[1]["participant_code"]="0"
        with self.assertRaises(ValueError):assess_customers(rows)
