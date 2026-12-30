"""Wave 2 synthetic regression: explicit oracle, no human/real-data claims."""
import unittest
from copy import deepcopy
from facade import evaluate, expanded_entries, _rate_case, _observation, _market, CUT, PRIOR, _build
from market_calendar import load_calendar
from wave2_market import nav_gap, historical_nav_gap, WAVE2_SECURITIES
from four_questions import performance_summary

# Expected amounts given one unit (or 100 IRR for recorded/manual balances).
EXPECTED={
    "cash":100,"deposit":100,"gold":180000000,"coin":1800000000,"usd":1200000,"eur":1400000,
    "usdt":1210000,"property":100,"vehicle":100,"coin_bahar":1700000000,"coin_half":980000000,
    "coin_quarter":560000000,"deposit_short":100,"deposit_long":100,"equity_sample":27500,
    "etf_fixed":120000,"etf_gold":380000,"etf_equity":47000,"etf_leveraged":72000,
    "fund_fixed":1100000,"fund_mixed":2500000}
MANUAL={"cash","deposit","property","vehicle","deposit_short","deposit_long"}
STATES=("FRESH","STALE","CLOSED","ANOMALY","MISSING","MANUAL")

class Wave2Matrix(unittest.TestCase): pass
def make_case(kind,state,amount):
    def test(self):
        r=evaluate([{"id":"x","asset_type":kind,"amount":"100" if kind in MANUAL else "1"}],state)
        p=r["portfolio"]; row=p["holdings"][0]
        unknown=(state=="MISSING" and kind not in MANUAL) or (state=="CLOSED" and kind.startswith("fund_"))
        self.assertEqual(row["value_irr"],None if unknown else amount)
        self.assertEqual(p["total_value_known_irr"],None if unknown else amount)
        self.assertEqual(p["holding_coverage"]["valued"],int(not unknown))
        self.assertEqual(r["risk"]["denominator_known_irr"],0 if unknown else amount)
        self.assertFalse(p["market_history_publication_enabled"])
        if kind.startswith(("etf_","fund_")) or kind=="equity_sample":
            self.assertEqual(r["risk"]["unknown_liquidity_count"],0 if unknown else 1)
        if state in ("ANOMALY","MANUAL","MISSING"):
            self.assertTrue(all(x["rate_irr"] is None and x["nav_gap"] is None for x in r["market"]["extended_items"]))
    return test
for k,v in EXPECTED.items():
    for s in STATES:setattr(Wave2Matrix,"test_"+k+"_"+s.lower(),make_case(k,s,v))

class Wave2Integration(unittest.TestCase):
    def test_complete_portfolio_and_exact_allocation(self):
        for state in STATES:
            p=evaluate(expanded_entries(),state)["portfolio"]
            self.assertEqual(p["holding_coverage"]["total"],21)
            self.assertEqual(len(p["asset_allocation"]),21)
            self.assertEqual(sum(r["value_irr"] or 0 for r in p["holdings"]),p["total_value_known_irr"])
            self.assertEqual(sum(r["share"]["tenths"] for r in p["asset_allocation"] if r["share"]),1000)
    def test_nav_basis_and_precise_gap(self):
        r=_market("FRESH",CUT,load_calendar(),research=True)
        items={x["asset_type"]:x for x in r["extended_items"]}
        for kind in ("etf_fixed","etf_gold","etf_equity","etf_leveraged"):
            g=items[kind]["nav_gap"];self.assertIsNotNone(g)
            self.assertEqual(g["price_irr"],EXPECTED[kind]); self.assertEqual(g["gap_basis_points"],300)
            if kind=="etf_leveraged":self.assertFalse(g["historical_gap_available"])
            else:self.assertTrue(g["historical_gap_available"]); self.assertGreaterEqual(g["gap_samples"],30)
        self.assertIsNone(items["equity_sample"]["nav_gap"])
        self.assertIsNone(items["fund_fixed"]["nav_gap"])
        self.assertEqual(items["fund_fixed"]["price_type"],"FUND_REDEMPTION")
    def test_customer_projection_never_contains_security_rulers(self):
        for state in STATES:
            for row in evaluate(state=state)["market"]["extended_items"]:
                if row["asset_type"] in WAVE2_SECURITIES:
                    self.assertIsNone(row["nav_gap"])
                    self.assertNotIn("position",row)
                    self.assertNotIn("gap_position",row)
    def test_leverage_gap_history_fail_closed(self):
        cal=load_calendar();p=_rate_case("etf_leveraged","1","FRESH",CUT,cal)["current"]
        n=_observation("etf_leveraged",70000,p["effective_at"],CUT,"NAV")
        self.assertIsNotNone(nav_gap(p,n,CUT))
        self.assertFalse(historical_nav_gap(p,n,[],cal,"equity_future_inactive",CUT)["historical_gap_available"])
    def test_redemption_gross_only_and_liquidity_separation(self):
        r=evaluate(expanded_entries());p=r["portfolio"]
        for row in p["holdings"]:
            if row["asset_class"]=="OPEN_END_FUND":
                self.assertIsNone(row["net_cash_proceeds_irr"])
                self.assertIn("ناخالص",row["warning"])
        details=r["risk"]["liquidity_details"]
        self.assertTrue(any("ابطال" in x["explanation"] for x in details))
        self.assertTrue(any("توقف نماد" in x["explanation"] for x in details))
        self.assertTrue(any("اهرم" in x["explanation"] for x in details))
        self.assertTrue(all(x["settlement_days"] is None for x in details))
    def test_security_performance_blocked_even_with_two_complete_snapshots(self):
        cal=load_calendar()
        e=[{"id":"x","asset_type":"equity_sample","amount":"5"}]
        r=performance_summary(_build(e,"FRESH",CUT,cal),_build(e,"FRESH",PRIOR,cal,prior=True),{})
        self.assertEqual(r["reason"],"SECURITY_EVENT_AND_CASHFLOW_HISTORY_UNVERIFIED")
        self.assertIsNone(r["value_change_irr"]);self.assertEqual(r["comparators"],[])
    def test_nav_invalid_or_future_is_never_used(self):
        c=load_calendar()
        a=_rate_case("etf_gold","1","FRESH",CUT,c)["current"]
        b=_observation("etf_gold",350000,a["effective_at"],CUT,"NAV")
        self.assertIsNotNone(nav_gap(a,b,CUT))
        bad=[{**b,"value":0},{**b,"value":None},{**b,"price_type":"MARKET_MID"},
             {**b,"known_at":"2026-01-05T07:31:00Z"},
             {**b,"freshness_status":"DISAGREEMENT","is_anomaly":True,"quality_reason":"TEST"},
             _observation("etf_fixed",350000,a["effective_at"],CUT,"NAV")]
        for x in bad:self.assertIsNone(nav_gap(a,x,CUT))
    def test_nav_historical_insufficient_and_no_future(self):
        cal=load_calendar();p=_rate_case("etf_gold","1","FRESH",CUT,cal)["current"]
        n=_observation("etf_gold",350000,p["effective_at"],CUT,"NAV")
        for pairs in ([],[(p,n)],[(p,n),(p,n)]):
            self.assertFalse(historical_nav_gap(p,n,pairs,cal,"equity_future_inactive",CUT)["historical_gap_available"])
    def test_fractional_coin_and_share_rejected(self):
        for k in ("coin_half","coin_quarter","coin_bahar","equity_sample"):
            with self.assertRaises(ValueError):evaluate([{"id":"x","asset_type":k,"amount":"1.5"}])
    def test_fund_redemption_never_used_as_etf_market_price(self):
        r=evaluate([{"id":"x","asset_type":"fund_mixed","amount":"2.5"}])
        self.assertEqual(r["portfolio"]["total_value_known_irr"],6250000)
        self.assertIsNone(r["performance"]["return_percent"])
    def test_bad_instrument_no_guess(self):
        with self.assertRaises(ValueError):evaluate([{"id":"x","asset_type":"real_stock_symbol","amount":"2"}])
    def test_edited_portfolio_never_invents_history(self):
        r=evaluate(expanded_entries())
        self.assertEqual(r["performance"]["status"],"UNAVAILABLE")
        self.assertIsNone(r["performance"]["return_percent"])
    def test_market_preview_has_no_private_manual_value(self):
        r=evaluate([{"id":"x","asset_type":"etf_gold","amount":"3"}],"MANUAL")
        self.assertEqual(r["portfolio"]["total_value_known_irr"],1140000)
        self.assertTrue(all(x["rate_irr"] is None for x in r["market"]["extended_items"]))
if __name__=="__main__":unittest.main()
