"""Independent-reference fixtures for the deterministic Task02 model only."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from decimal import Decimal as D
import unittest
from core import *

class CoreTest(unittest.TestCase):
    def setUp(self):
        self.f=sample_fixture()
        self.s=self.f["snapshot"]
        self.q=self.f["quotes"]
        self.t=self.s.as_of
        self.age=self.f["max_age"]

    def val(self,q=None):
        return valuation(self.s,self.q if q is None else q,max_age=self.age)

    def test_exact_unit_conversion(self):
        self.assertEqual(to_irr("123.4","TOMAN"),D("1234"))
        self.assertEqual(to_toman(D(11)),D("1.1"))
        with self.assertRaises(ValueError): to_irr(1,"unknown")

    def test_reject_binary_float_nonfinite_negative(self):
        for x in [float("nan"),1.1,True,"NaN","Infinity"]:
            with self.subTest(x=x):
                with self.assertRaises(ValueError): dec(x)
        with self.assertRaises(ValueError): nonnegative("-1")

    def test_holding_modes(self):
        with self.assertRaises(ValueError):
            Holding("x","bank","s",self.t,quantity=D(1),unit="IRR")
        with self.assertRaises(ValueError):
            Holding("x","gold18g","s",self.t,quantity=D(1),unit="coin")
        with self.assertRaises(ValueError):
            Holding("x","gold18g","s",self.t,quantity=D(1),unit="gram",manual_value_irr=D(1))

    def test_duplicate_and_overlap(self):
        with self.assertRaises(ValueError):
            replace(self.s,holdings=self.s.holdings+(self.s.holdings[0],))
        g=Holding("aggregate","gold18g","gold-home",self.t,manual_value_irr=D(1),group_total=True)
        with self.assertRaises(ValueError):
            replace(self.s,holdings=self.s.holdings+(g,))

    def test_total_and_manual(self):
        v=self.val()
        self.assertEqual(v.total_value_irr,D("180000000"))
        self.assertEqual(v.known_value_irr,D("180000000"))
        self.assertEqual(v.manual_value_irr,D("100000000"))
        self.assertTrue(v.complete)
        self.assertEqual(v.entries[0].status,"MANUAL_ESTIMATE")

    def test_partial_not_zero(self):
        v=self.val(self.q[:-1])
        self.assertIsNone(v.total_value_irr)
        self.assertEqual(v.known_value_irr,D("170000000"))
        self.assertEqual(v.missing,("usd-1",))
        self.assertIsNone(v.entries[-1].value_irr)

    def test_true_zero_holding(self):
        bank=replace(self.s.holdings[0],manual_value_irr=D(0))
        v=valuation(replace(self.s,holdings=(bank,)),[],max_age=self.age)
        self.assertTrue(v.complete); self.assertEqual(v.total_value_irr,D(0))

    def test_quotes_require_unit_and_rate_type(self):
        with self.assertRaises(ValueError): replace(self.q[2],unit="EUR")
        with self.assertRaises(ValueError): replace(self.q[2],rate_type="official")

    def test_quote_reject_inconsistent_chronology(self):
        with self.assertRaises(ValueError): replace(self.q[0],received_at=self.t-timedelta(seconds=1))
        with self.assertRaises(ValueError): replace(self.q[0],effective_at=datetime(2026,1,1))

    def test_future_and_stale_quotes(self):
        prior=fixture_quote("usd_free",1,self.t-timedelta(days=2))
        future=fixture_quote("usd_free",2,self.t+timedelta(days=1))
        z=select_quote([prior,future],"usd_free",self.t,mode="SYNTHETIC",max_age=self.age)
        self.assertIsNone(z.quote); self.assertIn("STALE",z.rejected); self.assertIn("NOT_KNOWN_AT_CUT",z.rejected)

    def test_fail_closed_live_vs_fixture(self):
        z=select_quote(self.q,"usd_free",self.t,mode="LIVE",max_age=self.age)
        self.assertIsNone(z.quote)
        self.assertIn("MODE_MISMATCH",z.rejected)
        q=replace(self.q[2],mode="LIVE")
        z=select_quote([q],"usd_free",self.t,mode="LIVE",max_age=self.age)
        self.assertIsNone(z.quote)
        self.assertIn("SOURCE_UNQUALIFIED",z.rejected)

    def test_fallback_only_comparable_qualified(self):
        suspended=replace(self.q[2],source="source-a",quality="SUSPENDED")
        prior=fixture_quote("usd_free",90000,self.t-timedelta(minutes=1),source="source-a")
        backup=replace(self.q[2],source="source-b")
        selected=select_quote([prior,suspended,backup],"usd_free",self.t,mode="SYNTHETIC",max_age=self.age,source_priority=["source-a","source-b"])
        self.assertEqual(selected.quote.source,"source-b")
        self.assertIn("SUSPENDED",selected.rejected)

    def test_benchmarks_exact_and_provenance(self):
        b=benchmarks(self.val(),self.q,max_age=self.age)
        self.assertEqual(b["usd"],D(1800))
        self.assertEqual(b["known_toman"],D(18000000))
        self.assertEqual(b["gold18_grams"],D(36))
        self.assertEqual(b["usd_quote"].rate_type,"free_market")
        self.assertEqual(b["scope"],"gross_assets")

    def test_missing_benchmark_and_partial_label(self):
        b=benchmarks(self.val(self.q[:-1]),self.q[:-1],max_age=self.age)
        self.assertEqual(b["coverage"],"PARTIAL_KNOWN")
        self.assertIsNone(b["usd"])
        self.assertEqual(b["gold18_grams"],D(34))

    def test_no_flow_relative_change(self):
        p=valuation(self.f["prior_snapshot"],self.f["prior_quotes"],max_age=self.age)
        v=self.val()
        r=benchmark_change(p,v,self.f["prior_quotes"],self.q,confirmed_no_external_flows=True,max_age=self.age)
        self.assertEqual(p.total_value_irr,D(166000000))
        self.assertEqual(r["gross_value_change_irr"],D(14000000))
        self.assertEqual(r["gold18_grams_relative_change_pct"],(D(36)/D("41.5")-1)*100)
        self.assertEqual(r["return_status"],"NO_FLOW_CONFIRMED")

    def test_flow_unknown_or_present(self):
        p=valuation(self.f["prior_snapshot"],self.f["prior_quotes"],max_age=self.age)
        for confirmed,flows in [(False,()),(True,(CashFlow(self.s.owner,self.t,D(1000),"CONTRIBUTION",True),))]:
            r=benchmark_change(p,self.val(),self.f["prior_quotes"],self.q,confirmed_no_external_flows=confirmed,flows=flows,max_age=self.age)
            self.assertIsNone(r["usd_relative_change_pct"])
            self.assertEqual(r["gross_value_change_irr"],D(14000000))
            self.assertEqual(r["return_status"],"FLOWS_UNKNOWN_OR_PRESENT")

    def test_flow_cross_owner_rejected(self):
        p=valuation(self.f["prior_snapshot"],self.f["prior_quotes"],max_age=self.age)
        with self.assertRaises(ValueError):
            benchmark_change(p,self.val(),self.f["prior_quotes"],self.q,confirmed_no_external_flows=False,
                             flows=(CashFlow("other",self.t,D(1),"WITHDRAWAL",True),),max_age=self.age)

    def test_market_snapshot_descriptive(self):
        m=market_snapshot(self.q,self.f["prior_quotes"],self.t,self.f["prior_snapshot"].as_of,mode="SYNTHETIC",max_age=self.age)
        self.assertEqual(m["mode"],"SYNTHETIC")
        self.assertEqual(m["rows"][0]["change_pct"],D(25))
        self.assertEqual(m["rows"][0]["current"].unit,"gram")

    def test_coin_gap_formula(self):
        c=self.f["current_gap"]
        self.assertEqual(c.gap_pct,D(10))
        self.assertIn("SYNTHETIC",c.method_ref)
        self.assertEqual(c.mode,"SYNTHETIC")

    def test_gap_requires_synchronized_time(self):
        gold=fixture_quote("gold18g",5000000,self.t-timedelta(hours=2))
        g=coin_gap(self.q[1],gold,self.t,mode="SYNTHETIC",fine_grams="7.5",assumption_ref="test",max_age=self.age)
        self.assertIsNone(g)

    def test_temperature_deterministic(self):
        r=coin_temperature(self.f["current_gap"],self.f["gap_history"],self.t,mode="SYNTHETIC",min_samples=60,min_coverage=D(".6"))
        self.assertEqual(r["samples"],90)
        self.assertEqual(r["p25"],D(2))
        self.assertEqual(r["p75"],D(7))
        self.assertEqual(r["mean_gap_pct"],D("4.5"))
        self.assertEqual(r["category"],"HIGH_RELATIVE")
        self.assertEqual(r["coverage"],D(1))

    def test_temperature_unknown_without_qualified_policy(self):
        self.assertEqual(coin_temperature(self.f["current_gap"],self.f["gap_history"],self.t,mode="SYNTHETIC",min_samples=None,min_coverage=None)["category"],"UNKNOWN")

    def test_temperature_coverage_and_no_future(self):
        c=self.f["current_gap"]; history=self.f["gap_history"]
        future=replace(history[0],known_at=self.t+timedelta(days=1))
        duplicate=[history[1]]*90
        r=coin_temperature(c,[future,c]+duplicate,self.t,mode="SYNTHETIC",min_samples=10,min_coverage=D(".1"))
        self.assertEqual(r["samples"],1)
        self.assertEqual(r["reason"],"INSUFFICIENT_HISTORY")

    def test_temperature_no_mode_leak_and_stale_current(self):
        for mode,cut in [("LIVE",self.t),("SYNTHETIC",self.t+timedelta(days=1))]:
            r=coin_temperature(self.f["current_gap"],self.f["gap_history"],cut,mode=mode,min_samples=60,min_coverage=D(".6"))
            self.assertEqual(r["category"],"UNKNOWN")

    def test_percentile_boundary_and_negative_gap(self):
        c=self.f["current_gap"]
        history=[replace(p,gap_pct=p.gap_pct-20) for p in self.f["gap_history"]]
        for gap,label in [(-18,"BALANCED_RELATIVE"),(-13,"BALANCED_RELATIVE"),(-12,"HIGH_RELATIVE"),(-19,"LOW_RELATIVE")]:
            r=coin_temperature(replace(c,gap_pct=D(gap)),history,self.t,mode="SYNTHETIC",min_samples=60,min_coverage=D(".6"))
            self.assertEqual(r["category"],label)

    def test_risk_shares_and_liquidity(self):
        r=risk_summary(self.val(),concentration_threshold=D(50))
        self.assertEqual(sum(r["group_share_pct_of_known"].values()),D(100))
        self.assertEqual(r["concentration_warnings"],["bank"])
        self.assertEqual(r["liquidity_values_irr"]["conditional"],D(100000000))
        self.assertEqual(r["liquidity_values_irr"]["unknown"],D(80000000))

    def test_partial_risk_suppresses_overall_warning(self):
        r=risk_summary(self.val(self.q[:-1]),concentration_threshold=D(10))
        self.assertEqual(r["warning_status"],"UNKNOWN_COVERAGE")
        self.assertEqual(r["concentration_warnings"],[])

    def test_dossier_version_history_owner_scope(self):
        d=Dossier(self.s.owner,mode="SYNTHETIC")
        p=ProfileVersion(self.s.owner,1,"medium","high","low","TOMAN",True,self.t)
        d.add_profile(self.s.owner,p)
        d.add_profile(self.s.owner,replace(p,version=2,alert_consent=False,updated_at=self.t+timedelta(minutes=1)))
        d.add_snapshot(self.s.owner,self.f["prior_snapshot"])
        d.add_snapshot(self.s.owner,self.s)
        self.assertEqual(len(d.history(self.s.owner)["audit"]),4)
        self.assertFalse(d.history(self.s.owner)["profiles"][-1].alert_consent)
        with self.assertRaises(PermissionError): d.history("other")
        with self.assertRaises(PermissionError): d.add_snapshot("other",self.s)
        with self.assertRaises(ValueError): d.add_snapshot(self.s.owner,self.s)

    def test_alert_edges_dedupe_and_cooldown(self):
        r=AlertRule("u","rule",1,"usd_free_price_irr",D(100),"ABOVE",timedelta(hours=1))
        s=AlertState("rule",1,"u")
        def step(s,n,v,id=None,qualified=True,consent=True):
            return evaluate_alert(r,s,value=D(v),observation_id=id or str(n),at=self.t+timedelta(minutes=n),qualified=qualified,consent=consent)
        s,e=step(s,0,90); self.assertIsNone(e)
        s,e=step(s,1,100); self.assertIsNotNone(e)
        s2,e=step(s,2,100,id="1"); self.assertEqual(s2,s); self.assertIsNone(e)
        s,e=step(s,3,101); self.assertIsNone(e)
        s,e=step(s,4,99); self.assertIsNone(e)
        s,e=step(s,5,101); self.assertIsNone(e)
        s,e=step(s,62,90); self.assertIsNone(e)
        s,e=step(s,63,101); self.assertIsNotNone(e)

    def test_missing_or_revocation_resets_alert_continuity(self):
        r=AlertRule("u","rule",1,"usd_free_price_irr",D(100),"ABOVE",timedelta(0))
        s=AlertState("rule",1,"u")
        def step(s,n,value,qualified=True,consent=True):
            return evaluate_alert(r,s,value=D(value),observation_id=str(n),at=self.t+timedelta(minutes=n),qualified=qualified,consent=consent)
        s,_=step(s,0,90); s,e=step(s,1,101,qualified=False)
        self.assertIsNone(e); self.assertIsNone(s.last_side)
        s,e=step(s,2,110); self.assertIsNone(e)
        s,_=step(s,3,90); s,e=step(s,4,110,consent=False)
        self.assertIsNone(e); self.assertIsNone(s.last_side)
        s,e=step(s,5,110); self.assertIsNone(e)

    def test_alert_out_of_order_and_wrong_rule(self):
        r=AlertRule("u","rule",1,"usd_free_price_irr",D(100),"ABOVE",timedelta(0))
        s=AlertState("rule",1,"u")
        s,_=evaluate_alert(r,s,value=D(90),observation_id="a",at=self.t,qualified=True,consent=True)
        old,e=evaluate_alert(r,s,value=D(110),observation_id="b",at=self.t-timedelta(seconds=1),qualified=True,consent=True)
        self.assertEqual(s,old); self.assertIsNone(e)
        with self.assertRaises(ValueError): evaluate_alert(replace(r,version=2),s,value=D(100),observation_id="c",at=self.t+timedelta(seconds=1),qualified=True,consent=True)

    def test_json_preserves_decimal_precision(self):
        result=jsonable(self.val())
        self.assertEqual(result["known_value_irr"],"180000000")
        self.assertEqual(result["mode"],"SYNTHETIC")
        self.assertEqual(result["entries"][1]["quote"]["source"],"SYNTHETIC_FIXTURE")

if __name__=="__main__":
    unittest.main(verbosity=2)
