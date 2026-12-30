import copy,json,unittest
from pathlib import Path
from qa.precision import shares,equivalent,gold_fine_grams
from qa.policy import decide
from qa.migration import rehearse,read_rehearsal,read_current
from contracts.canonical import MAX_INT,validate_observation,permitted_sandbox
from test_contract import holding, quote, ETF
P=Path(__file__).parent/"qa/six-state-fixtures.json"
class QA(unittest.TestCase):
    def setUp(self):self.cases={r["case_id"]:r for r in json.loads(P.read_text())["cases"]}
    def test_six_states(self):
        matrix={"fresh":("CURRENT","KNOWN","QUALIFIED_FIXTURE",False),
            "stale":("LAST_VERIFIED","STALE_ESTIMATE","STALE_LABEL_ONLY",True),
            "closed":("LAST_SESSION_CLOSE","KNOWN","SESSION_CLOSE_ONLY",False),
            "anomaly":("LAST_VERIFIED","STALE_ESTIMATE","DISABLED",True),
            "missing":(None,"UNKNOWN","DISABLED",True),
            "manual-estimate":("ASSET_ESTIMATE","ESTIMATE","DISABLED",True),
            "manual-reference":("REFERENCE_RATE","ESTIMATE","DISABLED",True)}
        for r in self.cases.values():
            with self.subTest(case=r["case_id"]):
                v=decide(r);self.assertEqual(v["value_irr"],r["expected_value_irr"])
                self.assertEqual((v["basis"],v["coverage"],v["market_history"],bool(v["warning"])),matrix[r["case_id"]])
                self.assertEqual(bool(v["as_of"]),v["value_irr"] is not None)
    def test_tie_stable(self):
        a=shares({"b":1,"a":1,"c":1});b=shares({"c":1,"b":1,"a":1})
        self.assertEqual(a,b);self.assertEqual(a["shares"]["a"]["tenths"],334)
        # equal remainder but larger value wins (1 and 3 of 8 => remainder .0? Use 1 and 3 of 16, both .5)
        r=shares({"z":1,"a":3,"other":12});self.assertEqual(r["shares"]["a"]["tenths"],188)
        self.assertEqual(sum(v["tenths"] for v in r["shares"].values()),1000)
    def test_tiny_zero_unknown(self):
        r=shares({"tiny":1,"big":9999,"unknown":None})
        self.assertTrue(r["shares"]["tiny"]["below_0_1"]);self.assertEqual(r["shares"]["tiny"]["label_fa"],"کمتر از ۰٫۱٪");self.assertEqual(r["coverage"],(2,3))
        self.assertIsNone(shares({"a":0,"b":None})["shares"])
    def test_exact_intermediate(self):
        self.assertEqual(equivalent(MAX_INT,MAX_INT,1_000_000),1_000_000)
        self.assertIsNone(equivalent(100,0));self.assertIsNone(equivalent(100,None))
        with self.assertRaises(ValueError):equivalent(MAX_INT,1,1_000_000)
        self.assertEqual(gold_fine_grams("2","GRAM",740)*100,148)
        with self.assertRaises(ValueError):gold_fine_grams("1","MITHQAL",750)
    def test_migration_and_downgrade(self):
        h=holding();before=copy.deepcopy(h);v2=rehearse(h)
        self.assertEqual(h,before);self.assertEqual(read_rehearsal(v2)["record"],h)
        self.assertEqual(read_current(v2)["status"],"UnsupportedFutureVersion")
        self.assertEqual(read_current({**v2,"schema_version":"2.0.0"})["status"],"UnsupportedFutureVersion")
        self.assertEqual(read_current(h)["record"],h)
        with self.assertRaises(ValueError):read_rehearsal({**v2,"qa_optional_note":123})
    def test_anomaly_fallback_missing(self):
        case=copy.deepcopy(self.cases["anomaly"])
        self.assertEqual(decide(case)["market_history"],"DISABLED")
        case["last_valid"]=None;self.assertIsNone(decide(case)["value_irr"])
        future=copy.deepcopy(case);future["current"]["evaluated_at"]="2026-01-03T10:00:00Z"
        with self.assertRaises(ValueError):decide(future)
        case=copy.deepcopy(self.cases["anomaly"]);case["max_valuation_age_seconds"]=10
        result=decide(case);self.assertEqual(result["value_irr"],20000);self.assertIsNotNone(result["last_verified"]);self.assertEqual(result["coverage"],"STALE_ESTIMATE");self.assertEqual(result["market_history"],"DISABLED");self.assertIn("بسیار قدیمی",result["warning"])
    def test_manual_isolation(self):
        r=self.cases["manual-reference"];self.assertEqual(decide(r)["basis"],"REFERENCE_RATE")
        self.assertEqual(decide(r)["market_history"],"DISABLED")
        with self.assertRaises(ValueError):decide({**r,"owner_scope":"other"})
        with self.assertRaises(ValueError):decide({**self.cases["fresh"],"manual":r["manual"]})
    def test_closed_requires_calendar_receipt(self):
        r=self.cases["closed"];self.assertEqual(decide(r)["basis"],"LAST_SESSION_CLOSE")
        with self.assertRaises(ValueError):decide({**r,"session_evidence":"GUESS"})
        with self.assertRaises(ValueError):decide({**r,"next_expected_at":r["cut"]})
    def test_zero_nav_and_unknown(self):
        o=quote(ETF,"NAV")
        with self.assertRaises(ValueError):validate_observation({**o,"value":0})
        o={**o,"value":None,"freshness_status":"MISSING","quality_reason":"NO_QUOTE"}
        validate_observation(o);self.assertFalse(permitted_sandbox(o,"fixture"))
    def test_no_unknown_to_zero(self):
        self.assertIsNone(decide(self.cases["missing"])["value_irr"])
    def test_fresh_must_match(self):
        r=copy.deepcopy(self.cases["fresh"]);r["current"]["value"]=0
        with self.assertRaises(ValueError):decide(r)
if __name__=="__main__":unittest.main()
