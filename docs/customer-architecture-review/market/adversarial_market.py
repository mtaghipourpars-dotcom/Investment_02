import unittest,copy
from facade import public_market,CUT
from qa.policy import decide
from market_calendar import classify,load_calendar
from backend.instrument_master import public_quotes,quote_case
from backend.ledger_valuation import project
from backend.test_ledger import event,seq
from test_chaos import receipt,BASE,CUT as CHAOS_CUT
from chaos import ReplayGate
from qa.build_fixtures import A

class StrictMarket(unittest.TestCase):
    def test_M01_private_manual_is_not_shared(self):
        manual_case=quote_case("stock-a","2","MANUAL",123450)
        self.assertEqual(decide(manual_case)["value_irr"],246900)
        shared=next(q for q in public_quotes("MANUAL") if q["instrument_id"]=="stock-a")
        self.assertIsNone(shared["rate_irr"])
        self.assertNotEqual(next(q for q in public_quotes("FRESH") if q["instrument_id"]=="stock-a")["rate_irr"],123450)

    def test_M02_no_public_value_on_anomaly(self):
        self.assertTrue(all(q["rate_irr"] is None for q in public_quotes("ANOMALY")))

    def test_M03_shared_quote_return_cannot_poison_cache(self):
        a=public_quotes("FRESH")
        k=a[0]["instrument_id"]; prior=a[0]["rate_irr"];a[0]["rate_irr"]=0
        q=next(q for q in public_quotes("FRESH") if q["instrument_id"]==k)
        self.assertEqual(q["rate_irr"],prior)

    def test_M04_closed_fund_missing_not_fake_close(self):
        a=next(q for q in public_quotes("CLOSED") if q["instrument_id"]=="fund_fixed-a")
        self.assertIsNone(a["rate_irr"]);self.assertEqual(a["status"],"MISSING")

    def test_M05_digital_not_closed_on_equity_holiday(self):
        a=next(q for q in public_quotes("CLOSED") if q["instrument_id"]=="usdt")
        self.assertIsNotNone(a["rate_irr"]);self.assertEqual(a["status"],"FRESH")

    def test_M06_euro_no_fresh_badge_without_value(self):
        a=next(q for q in public_market("FRESH")["extended_items"] if q["asset_type"]=="eur")
        self.assertIsNone(a["rate_irr"]);self.assertNotEqual(a["status"],"FRESH")

    def test_M07_mixed_private_manual_and_other_automatic_quotes(self):
        es=seq(event("OPEN","stock-a","broker"),event("OPEN","stock-b","broker"),
             event("ESTIMATE","stock-a","broker",amount_irr=123450))
        r=project(es,"MANUAL")
        p={x["instrument_id"]:x for x in r["positions"]}
        self.assertEqual(p["stock-a"]["value_irr"],123450000)
        self.assertEqual(p["stock-b"]["status"],"FRESH")

    def test_M08_old_quote_separated_from_current_estimate_when_bound_passed(self):
        c=quote_case("stock-a","1","STALE")
        result=decide(c)
        self.assertIsNotNone(result["last_verified"])
        self.assertIn("بسیار قدیمی",result["warning"])
        self.assertIsNone(result["value_irr"],"separate expired rate from current valuation; do not silently substitute")

    def test_M09_unproven_calendar_returns_unknown(self):
        a=classify(load_calendar(),"IR_EQUITY","2027-01-01T10:00:00Z")
        self.assertEqual(a["state"],"UNKNOWN")

    def test_M10_almost_tenfold_error_requires_quarantine_not_pass(self):
        g=ReplayGate()
        self.assertEqual(g.read(A,"MARKET_MID",BASE,receipt())["price_irr"],10000)
        r=g.read(A,"MARKET_MID",CHAOS_CUT,receipt("9900",at=CHAOS_CUT,revision="r2"))
        self.assertNotEqual(r["state"],"FRESH_FIXTURE")

    def test_M11_disallowed_live_customer_admission(self):
        self.assertFalse(any(q["customer_eligible"] for q in public_quotes("FRESH")))

    def test_M12_public_provenance_complete_for_live_candidate(self):
        x=next(q for q in public_quotes("FRESH") if q["instrument_id"]=="stock-a")
        self.assertTrue({"source_id","rights_reference","receipt_sha256","effective_at","received_at","known_at"}.issubset(x.keys()))

    def test_M13_fixture_cut_is_not_today(self):
        # Strict operational expectation: actual latest quote as-of must reflect current service cut.
        from datetime import datetime,timezone
        q=next(q for q in public_quotes("FRESH") if q["instrument_id"]=="stock-a")
        at=datetime.fromisoformat(q["as_of"].replace("Z","+00:00"))
        self.assertLess((datetime(2027,1,1,tzinfo=timezone.utc)-at).total_seconds(),259200)

if __name__=="__main__":unittest.main(verbosity=2)
