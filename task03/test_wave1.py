"""Synthetic acceptance vectors. No customer research or real data."""
import json
import unittest
from copy import deepcopy
from pathlib import Path
from contracts.adapter import FixtureAdapter
from contracts.canonical import VERSION, MAX_INT
from qa.policy import OWNER
from wave1 import summarize_wave1

PACK=json.loads((Path(__file__).parent/"qa/six-state-fixtures.json").read_text())
CASES={case["case_id"]:case for case in PACK["cases"]}
CUT=CASES["fresh"]["cut"]
NOW="2026-01-02T09:55:00Z"

def asset(cl,code,unit,coin=None):
    return {"asset_id":"IR:"+code,"asset_class":cl,"unit":unit,
            "instrument_code":code,"market_id":"IR","coin_type":coin}
def holding(hid,a,quantity=None,manual=None,price_type="MARKET_MID"):
    return {"schema_version":VERSION,"holding_id":hid,"owner_scope":OWNER,
            "asset":a,"quantity":quantity,"manual_value_irr":manual,
            "valuation_price_type":"MANUAL_ESTIMATE" if manual is not None else price_type,
            "liquidity":None,"as_of":NOW,"revision":1,"mode":"SYNTHETIC"}
def quote_case(h,price):
    a=h["asset"]
    raw={"asset_id":a["asset_id"],"raw_value":str(price),"raw_currency":"IRR",
         "effective_at":NOW,"received_at":NOW,"known_at":NOW,
         "price_type":h["valuation_price_type"],"revision":"r1","session":"OPEN"}
    return {**CASES["fresh"],"asset":a,"quantity":h["quantity"],
         "price_type":h["valuation_price_type"],"current":FixtureAdapter({a["asset_id"]:raw}).normalize(raw,a,CUT)}

class Wave1Tests(unittest.TestCase):
    def test_all_six_quality_states_and_manual_reference(self):
        for key in ["fresh","stale","closed","anomaly","missing","manual-reference"]:
            with self.subTest(key=key):
                c=CASES[key]; h=holding("h",c["asset"],c["quantity"],price_type=c["price_type"])
                p=summarize_wave1([h],{"h":c},CUT)
                self.assertEqual(p["total_value_known_irr"],c["expected_value_irr"])
                self.assertEqual(p["holdings"][0]["status"],c["state"])
                self.assertFalse(p["market_history_publication_enabled"])
                if key=="anomaly":
                    self.assertEqual(p["holdings"][0]["market_history"],"DISABLED")
                    self.assertEqual(p["holdings"][0]["valuation_basis"],"LAST_VERIFIED")
                if key=="missing":
                    self.assertIn("نه صفر",p["holdings"][0]["unknown_label"])
                    self.assertFalse(p["allocation_available"])
                if key=="manual-reference":
                    self.assertIn("نرخ دستی",p["holdings"][0]["warning"])
                    self.assertEqual(p["holdings"][0]["coverage"],"ESTIMATE")

    def test_wave1_integrated_all_classes(self):
        hs=[
            holding("cash",asset("CASH","IRR","IRR"),manual=500),
            holding("deposit",asset("BANK_DEPOSIT","DEPOSIT","IRR"),manual=500),
            holding("gold",CASES["fresh"]["asset"],"2"),
            holding("coin",asset("GOLD_COIN","EMAMI","COIN","EMAMI"),"1"),
            holding("usd",asset("FOREIGN_CURRENCY","USD","USD"),"5",price_type="FREE_MARKET"),
            holding("eur",asset("FOREIGN_CURRENCY","EUR","EUR"),"2",price_type="FREE_MARKET"),
            holding("usdt",asset("USDT","USDT","USDT"),"3"),
            holding("house",asset("PROPERTY","HOME","ITEM"),manual=8000),
            holding("car",asset("VEHICLE","CAR","ITEM"),manual=1000),
        ]
        cases={"gold":CASES["fresh"],"coin":quote_case(hs[3],5000),"usd":quote_case(hs[4],1000),
               "eur":quote_case(hs[5],1500),"usdt":quote_case(hs[6],1200)}
        p=summarize_wave1(hs,cases,CUT)
        self.assertEqual(p["total_value_known_irr"],46600-0) # 500+500+20000+5000+5000+3000+3600+8000+1000
        self.assertEqual(p["holding_coverage"]["by_status"],{"KNOWN":5,"RECORDED":2,"ESTIMATE":2,"STALE_ESTIMATE":0,"UNKNOWN":0})
        self.assertEqual(sum(r["share"]["tenths"] for r in p["asset_allocation"]),1000)
        self.assertIsNotNone(p["estimate_warning"])
        self.assertEqual(p["holding_coverage"]["valued"],9)

    def test_partial_same_asset_no_zero(self):
        c=CASES["fresh"]; h=holding("known",c["asset"],"2"); u={**h,"holding_id":"unknown"}
        p=summarize_wave1([h,u],{"known":c},CUT)
        self.assertEqual(p["total_value_known_irr"],20000)
        self.assertEqual(p["holding_coverage"]["valued"],1)
        self.assertEqual(p["holding_coverage"]["total"],2)
        self.assertEqual(p["asset_allocation"][0]["share"]["tenths"],1000)
        self.assertTrue(p["asset_allocation"][0]["partial"])
        self.assertIsNone(p["holdings"][1]["value_irr"])
        self.assertIsNotNone(p["coverage_warning"])

    def test_zero_known_and_empty(self):
        h=holding("zero",asset("CASH","IRR","IRR"),manual=0)
        p=summarize_wave1([h],{},CUT)
        self.assertEqual(p["total_value_known_irr"],0)
        self.assertFalse(p["allocation_available"])
        self.assertIsNone(summarize_wave1([],{},CUT)["total_value_known_irr"])

    def test_deterministic_tie_and_tiny_share(self):
        hs=[holding(k,asset("BANK_DEPOSIT",k,"IRR"),manual=2000) for k in ("z","a","b")]
        hs += [holding("t",asset("CASH","TINY","IRR"),manual=1)]
        p=summarize_wave1(hs,{},CUT)
        self.assertEqual(p,summarize_wave1(list(reversed(hs)),{},CUT))
        amounts={g["asset_id"]:g["share"] for g in p["asset_allocation"]}
        self.assertEqual(amounts["IR:a"]["tenths"],334)
        self.assertTrue(amounts["IR:TINY"]["below_0_1"])

    def test_fail_closed_scope_mismatch_and_duplicates(self):
        c=deepcopy(CASES["fresh"]); h=holding("h",c["asset"],"2")
        for bad in [{**h,"owner_scope":"other"},{**h,"mode":"USER_ESTIMATE"},{**h,"as_of":"2026-01-03T00:00:00Z"}]:
            with self.assertRaises(ValueError):
                summarize_wave1([bad],{},CUT)
        for bad in [{**c,"owner_scope":"other"},{**c,"quantity":"3"},{**c,"price_type":"MARKET_CLOSE"},
                    {**c,"cut":"2026-01-03T00:00:00Z"}, {**c,"current":{**c["current"],"mode":"AUTHORIZED_MARKET"}}]:
            with self.assertRaises(ValueError):
                summarize_wave1([h],{"h":bad},CUT)
        with self.assertRaises(ValueError):
            summarize_wave1([h,h],{"h":c},CUT)
        with self.assertRaises(ValueError):
            summarize_wave1([h],{"other":c},CUT)
        with self.assertRaises(ValueError):
            summarize_wave1([h],{"h":CASES["manual-estimate"]},CUT)

    def test_anomaly_without_verified_fallback(self):
        c={**CASES["anomaly"],"last_valid":None}; h=holding("h",c["asset"],"2")
        p=summarize_wave1([h],{"h":c},CUT)
        self.assertIsNone(p["total_value_known_irr"])
        self.assertEqual(p["holdings"][0]["status"],"ANOMALY")

    def test_aggregate_overflow_rejected(self):
        hs=[holding("cash",asset("CASH","IRR","IRR"),manual=MAX_INT),
            holding("deposit",asset("BANK_DEPOSIT","DEP","IRR"),manual=1)]
        with self.assertRaises(ValueError):
            summarize_wave1(hs,{},CUT)

if __name__=="__main__":
    unittest.main()
