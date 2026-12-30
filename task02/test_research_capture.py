import copy, hashlib, json, unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch
from research_capture import *
class ResearchCaptureTests(unittest.TestCase):
    def setUp(self):
        self.at=datetime.fromisoformat("2026-01-01T10:05:00+00:00")
        self.raw={"api":"nerkhara/v1","generated_utc":"2026-01-01T10:02:00","item":{"id":"usd","unit":"IRT","stale":False,"price":100,"method":"average","sources":2,"updated_utc":"2026-01-01T10:01:00","as_of":None}}
    def test_exact_unit(self):
        r=validate(self.raw,"usd",self.at)
        self.assertEqual(D(r["price_irr"]),D(1000));self.assertEqual(r["age_seconds"],240)
        self.assertEqual(r["mode"],"RESEARCH_ONLY_NOT_LIVE_QUALIFIED")
    def test_bad_values(self):
        for k,v in [("id","gold-18k"),("unit","IRR"),("stale",True),("price",-1),("method","derived"),("sources",0),("updated_utc","2026-01-01T10:06:00"),("updated_utc","2026-01-01T09:00:00")]:
            with self.subTest(k=k):
                x=copy.deepcopy(self.raw);x["item"][k]=v
                with self.assertRaises((ValueError,ArithmeticError)):validate(x,"usd",self.at)
    def test_archive_rows(self):
        self.assertEqual(archive_rows(b"date,value\n2026-01-01,10\n"),{date(2026,1,1):D(100)})
        with self.assertRaises(ValueError):archive_rows(b"date,value\n2026-01-01,10\n2026-01-01,11\n")
    def test_consensus_fail_closed(self):
        self.assertEqual(consensus_category("HIGH","LOW"),"UNKNOWN_SOURCE_DISAGREEMENT")
        self.assertEqual(consensus_category("HIGH","UNKNOWN"),"UNKNOWN_MISSING")
        self.assertEqual(consensus_category("LOW","LOW"),"LOW")
    def test_candidate_archive_cut(self):
        day=date(2026,1,1);a={day-timedelta(days=i):D(5) for i in range(1,91)}
        a[day]=D(6);a[day+timedelta(days=1)]=D(100)
        self.assertEqual(classify(a,day,60,D(".25"),D(".75")),"HIGH")
    def test_live_capture_replay_integrity(self):
        f=Path(__file__).parent/"research-evidence/initial-capture.json";r=json.loads(f.read_text())
        self.assertEqual(len(r["observations"]),3)
        for e in r["observations"]:
            if e["status"]=="RESEARCH_VALID":
                raw=e["raw_json_utf8"].encode()
                self.assertEqual(hashlib.sha256(raw).hexdigest(),e["sha256"])
                self.assertEqual(validate(json.loads(raw),e["id"],datetime.fromisoformat(e["received_at"])),e["normalized"])
    def test_failed_network_does_not_invent_observations(self):
        with patch("research_capture.request",side_effect=TimeoutError),patch("research_capture.time.sleep"):
            r=capture()
        self.assertEqual([x["status"] for x in r["observations"]],["FAILED"]*3)
        self.assertTrue(all("normalized" not in x for x in r["observations"]))
