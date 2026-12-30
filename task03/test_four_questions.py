"""Wave 1 parameterized matrix (54 individually reported cases) + negative/engine tests.
Every value is synthetic, separate from user observation and real market testing.
"""
import unittest
from copy import deepcopy
from datetime import timedelta
import ast,json
from pathlib import Path
from facade import evaluate,sample_entries,_rate_case,_history,CUT,CLOSED_CUT,PRIOR,_observation,_build
from four_questions import historical_ruler,performance_summary
from market_calendar import classify, load_calendar

TYPES={"cash":("500",500,"RECORDED"),"deposit":("500",500,"RECORDED"),
       "gold":("1.5",270_000_000,None),"coin":("1",1_800_000_000,None),
       "usd":("2",2_400_000,None),"eur":("2",2_800_000,None),"usdt":("2",2_420_000,None),
       "property":("500",500,"MANUAL"),"vehicle":("500",500,"MANUAL")}
STATES=("FRESH","STALE","CLOSED","ANOMALY","MISSING","MANUAL")

class AssetStateMatrix(unittest.TestCase):pass
def _test_case(t,state):
    def run(self):
        amount,value,manual_status=TYPES[t];r=evaluate([{"id":"h","asset_type":t,"amount":amount}],state)
        p=r["portfolio"];row=p["holdings"][0]
        self.assertEqual(row["asset_type"],t)
        if manual_status:
            self.assertEqual(row["status"],manual_status)
            self.assertEqual(row["value_irr"],value)
            self.assertEqual(row["coverage"],"RECORDED" if manual_status=="RECORDED" else "ESTIMATE")
            self.assertEqual(row["market_history"],"DISABLED")
        elif t=="usdt" and state=="CLOSED":
            self.assertEqual(row["status"],"FRESH")
            self.assertIn("state_exception",row);self.assertEqual(row["value_irr"],value)
        elif state=="MISSING":
            self.assertEqual(row["status"],state);self.assertIsNone(row["value_irr"])
            self.assertIsNone(p["total_value_known_irr"])
        else:
            self.assertEqual(row["status"],state)
            self.assertEqual(row["value_irr"],value)
            if state in ("ANOMALY","MANUAL"):
                self.assertEqual(row["market_history"],"DISABLED")
                self.assertEqual(row["coverage"],"STALE_ESTIMATE" if state=="ANOMALY" else "ESTIMATE")
        self.assertEqual(p["holding_coverage"]["valued"],0 if row["value_irr"] is None else 1)
        self.assertEqual(p["total_value_known_irr"],row["value_irr"])
        self.assertFalse(r["market"]["publication_enabled"])
        if state in ("MANUAL","ANOMALY","MISSING"):
            self.assertTrue(all(i["rate_irr"] is None and i["position"] is None for i in r["market"]["items"]))
    return run
for t in TYPES:
    for s in STATES:
        setattr(AssetStateMatrix,f"test_asset_{t}_{s.lower()}",_test_case(t,s))

class FourQuestionTests(unittest.TestCase):
    def test_exact_demo(self):
        r=evaluate();p=r["performance"]
        self.assertEqual(r["portfolio"]["total_value_known_irr"],2_280_000_000)
        self.assertEqual(p["start_irr"],2_018_000_000);self.assertEqual(p["value_change_irr"],262_000_000)
        self.assertIsNone(p["return_percent"]);self.assertIn("بازده سرمایه‌گذاری",p["label"])
        by={x["asset_type"]:x for x in p["comparators"]}
        self.assertEqual((by["usd"]["start_units_scaled"],by["usd"]["end_units_scaled"],by["usd"]["delta_units_scaled"]),
                         (1_978_431_373,1_900_000_000,-78_431_373))
        self.assertEqual((by["gold"]["start_units_scaled"],by["gold"]["end_units_scaled"],by["gold"]["delta_units_scaled"]),
                         (13_189_542,12_666_667,-522_875))
        self.assertEqual(r["mode"],"SYNTHETIC_FIXTURES_ONLY")
        json.dumps(r,allow_nan=False)
    def test_custom_baseline_absent(self):
        e=sample_entries();e[0]["amount"]="1"
        p=evaluate(e)["performance"];self.assertEqual(p["status"],"UNAVAILABLE")
        self.assertIsNone(p["value_change_irr"]);self.assertEqual(p["comparators"],[])
    def test_explicit_identical_entries_no_fabricated_history(self):
        self.assertEqual(evaluate(sample_entries())["performance"]["status"],"UNAVAILABLE")
    def test_performance_bad_benchmark(self):
        cal=load_calendar();cur=_build(sample_entries(),"FRESH",CUT,cal);prev=_build(sample_entries(),"FRESH",PRIOR,cal,prior=True)
        a=_rate_case("usd","1","FRESH",PRIOR,cal)["current"];b=_rate_case("usd","1","FRESH",CUT,cal)["current"]
        b["value"]=0
        r=performance_summary(cur,prev,{"usd":(a,b)})
        self.assertEqual(r["comparators"][0]["status"],"UNAVAILABLE")
        self.assertIsNone(r["comparators"][0]["end_units_scaled"])
    def test_official_usd_not_free_market(self):
        cal=load_calendar();cur=_build(sample_entries(),"FRESH",CUT,cal);prev=_build(sample_entries(),"FRESH",PRIOR,cal)
        a=_observation("usd",42000,PRIOR,PRIOR,"OFFICIAL")
        b=_observation("usd",42000,CUT,CUT,"OFFICIAL")
        r=performance_summary(cur,prev,{"usd":(a,b)})
        self.assertEqual(r["comparators"][0]["status"],"UNAVAILABLE")
    def test_performance_wrong_gold_basis_or_identity(self):
        cal=load_calendar();cur=_build(sample_entries(),"FRESH",CUT,cal);prev=_build(sample_entries(),"FRESH",PRIOR,cal)
        a=_observation("gold",180000000,PRIOR,PRIOR,"MARKET_CLOSE");b=_observation("gold",180000000,CUT,CUT,"MARKET_CLOSE")
        self.assertEqual(performance_summary(cur,prev,{"gold":(a,b)})["comparators"][1]["status"],"UNAVAILABLE")
        x=_observation("eur",1500000,PRIOR,PRIOR,"FREE_MARKET");y=_observation("eur",1500000,CUT,CUT,"FREE_MARKET")
        self.assertEqual(performance_summary(cur,prev,{"usd":(x,y)})["comparators"][0]["status"],"UNAVAILABLE")
    def test_performance_no_future_or_unknown(self):
        cal=load_calendar();cur=_build(sample_entries(),"FRESH",CUT,cal);prev=_build(sample_entries(),"FRESH",PRIOR,cal)
        self.assertEqual(performance_summary(prev,cur)["status"],"UNAVAILABLE")
        cur["holding_coverage"]["valued"]-=1
        self.assertEqual(performance_summary(cur,prev)["status"],"UNAVAILABLE")
    def test_risk_known_denominator(self):
        risk=evaluate()["risk"];self.assertEqual(risk["denominator_known_irr"],2_280_000_000)
        self.assertEqual({x["asset_class"]:x["share_tenths"] for x in risk["concentration"]},
                         {"BANK_DEPOSIT":526,"FOREIGN_CURRENCY":158,"GOLD_18K":316})
        self.assertEqual({x["bucket"]:x["share_tenths"] for x in risk["liquidity"]},
                         {"FAST":0,"CONDITIONAL":474,"SLOW":0,"UNKNOWN":526})
        self.assertEqual(risk["status"],"PARTIAL");self.assertEqual(risk["unknown_liquidity_count"],1)
    def test_risk_partial_missing_not_zero(self):
        risk=evaluate(state="MISSING")["risk"]
        self.assertEqual(risk["unknown_value_count"],2);self.assertEqual(risk["denominator_known_irr"],1_200_000_000)
        self.assertEqual({x["asset_class"]:x["share_tenths"] for x in risk["concentration"]},
                         {"BANK_DEPOSIT":1000,"FOREIGN_CURRENCY":None,"GOLD_18K":None})
    def test_zero_no_chart(self):
        r=evaluate([{"id":"z","asset_type":"cash","amount":"0"}])
        self.assertFalse(r["portfolio"]["allocation_available"]);self.assertEqual(r["risk"]["status"],"UNAVAILABLE")
        self.assertIsNone(r["risk"]["concentration"][0]["share_tenths"])
    def test_mixed_private_and_unknown(self):
        r=evaluate([{"id":"h","asset_type":"property","amount":"500"},{"id":"g","asset_type":"gold","amount":"1"},{"id":"c","asset_type":"coin","amount":"1"}],"MISSING")
        self.assertEqual(r["portfolio"]["total_value_known_irr"],500);self.assertEqual(r["risk"]["unknown_value_count"],2)
        self.assertEqual(r["portfolio"]["holding_coverage"]["by_status"]["ESTIMATE"],1)
    def test_tie_breaker_and_tiny_share(self):
        r=evaluate([{"id":"c","asset_type":"cash","amount":"2000"},{"id":"d","asset_type":"deposit","amount":"2000"},
                    {"id":"p","asset_type":"property","amount":"2000"},{"id":"v","asset_type":"vehicle","amount":"1"}])
        p=r["portfolio"];self.assertEqual(sum(x["share"]["tenths"] for x in p["asset_allocation"]),1000)
        self.assertEqual({x["asset_id"]:x["share"]["tenths"] for x in p["asset_allocation"]}["IR:DEPOSIT"],334)
        self.assertTrue(next(x["share"]["below_0_1"] for x in p["asset_allocation"] if x["asset_id"]=="IR:CAR"))
    def test_fractional_coin_rejected(self):
        with self.assertRaises(ValueError):evaluate([{"id":"x","asset_type":"coin","amount":"0.5"}])
    def test_zero_market_asset_rejected(self):
        with self.assertRaises(ValueError):evaluate([{"id":"x","asset_type":"coin","amount":"0"}])
    def test_non_18k_out_of_scope(self):
        with self.assertRaises(ValueError):evaluate([{"id":"x","asset_type":"gold","amount":"1","fineness":740}])
    def test_wave2_not_allowed(self):
        for kind in ("stock","fund","nav"):
            with self.subTest(kind=kind),self.assertRaises(ValueError):evaluate([{"id":"x","asset_type":kind,"amount":"1"}])
    def test_manual_impossible_market_quote(self):
        with self.assertRaises(ValueError):_rate_case("deposit","1","FRESH",CUT,load_calendar())
    def test_digital_impossible_normal_close(self):
        with self.assertRaises(ValueError):_rate_case("usdt","1","CLOSED",CLOSED_CUT,load_calendar())
    def test_stale_not_calendar_closure(self):
        with self.assertRaises(ValueError):_rate_case("gold","1","STALE",CLOSED_CUT,load_calendar())
    def test_calendar_friday_distinct_markets(self):
        c=load_calendar()
        self.assertEqual(classify(c,"physical_gold",CLOSED_CUT)["state"],"CLOSED")
        self.assertEqual(classify(c,"digital",CLOSED_CUT)["state"],"OPEN")
        self.assertIsNotNone(classify(c,"physical_fx",CLOSED_CUT)["next_expected_at"])
    def test_calendar_exception_and_short_session(self):
        c=load_calendar()
        self.assertEqual(classify(c,"physical_gold","2026-01-03T08:00:00Z")["state"],"CLOSED")
        self.assertEqual(classify(c,"physical_gold","2026-01-04T08:00:00Z")["state"],"OPEN")
        self.assertEqual(classify(c,"physical_gold","2026-01-04T11:00:00Z")["state"],"CLOSED")
    def test_calendar_unknown(self):
        c=load_calendar()
        self.assertEqual(classify(c,"physical_gold","2026-04-01T10:00:00Z")["state"],"UNKNOWN")
        self.assertEqual(classify(c,"unknown",CUT)["state"],"UNKNOWN")
    def test_history_qualified(self):
        c=load_calendar();o=_rate_case("gold","1","FRESH",CUT,c)["current"];h=_history("gold",o,c)
        r=historical_ruler(o,h,c,"physical_gold",CUT,"FRESH")
        self.assertEqual(r["position"],"MIDDLE");self.assertGreaterEqual(r["sample_count"],30)
    def test_history_missing_coverage(self):
        c=load_calendar();o=_rate_case("gold","1","FRESH",CUT,c)["current"];h=_history("gold",o,c)
        self.assertIsNone(historical_ruler(o,h[:1],c,"physical_gold",CUT,"FRESH")["position"])
    def test_history_exact_expected_session_coverage_boundary(self):
        c=load_calendar();o=_rate_case("gold","1","FRESH",CUT,c)["current"];h=_history("gold",o,c)
        expected=len(h);threshold=max(30,(expected*4+4)//5)
        self.assertEqual(expected,76);self.assertEqual(threshold,61)
        sufficient=historical_ruler(o,h[:threshold],c,"physical_gold",CUT,"FRESH")
        insufficient=historical_ruler(o,h[:threshold-1],c,"physical_gold",CUT,"FRESH")
        self.assertEqual((sufficient["sample_count"],sufficient["expected_days"]),(61,76))
        self.assertIsNotNone(sufficient["position"])
        self.assertEqual((insufficient["sample_count"],insufficient["expected_days"]),(60,76))
        self.assertIsNone(insufficient["position"])
    def test_history_unqualified_market_state_does_not_claim_coverage(self):
        for state in ("STALE","ANOMALY","MISSING","MANUAL"):
            for item in evaluate(state=state)["market"]["items"]:
                with self.subTest(state=state,asset=item["asset_type"]):
                    self.assertIsNone(item["position"]);self.assertIsNone(item["expected_days"])
    def test_history_duplicate_and_future(self):
        c=load_calendar();o=_rate_case("gold","1","FRESH",CUT,c)["current"];h=_history("gold",o,c)
        for altered in (h+[deepcopy(h[0])],h+[deepcopy(o)]):
            self.assertIsNone(historical_ruler(o,altered,c,"physical_gold",CUT,"FRESH")["position"])
    def test_history_private_not_published(self):
        for state in ("MISSING","MANUAL","ANOMALY","STALE"):
            self.assertTrue(all(x["position"] is None for x in evaluate(state=state)["market"]["items"]))
    def test_serialization_and_state_rejection(self):
        for s in STATES:json.dumps(evaluate(state=s),allow_nan=False)
        with self.assertRaises(ValueError):evaluate(state="NOT_REAL")
    def test_api_boundary(self):
        path=Path(__file__).with_name("web_server.py")
        tree=ast.parse(path.read_text())
        forbidden={"contracts","qa","wave1","four_questions","market_calendar","chaos"}
        referenced=set()
        for n in ast.walk(tree):
            if isinstance(n,ast.Import):
                referenced.update(x.name.split(".")[0] for x in n.names)
            elif isinstance(n,ast.ImportFrom):
                if n.level: self.fail("relative domain import from HTTP adapter")
                referenced.add((n.module or "").split(".")[0])
        self.assertIn("facade",referenced)
        self.assertFalse(referenced&forbidden)

if __name__=="__main__":unittest.main(verbosity=2)
