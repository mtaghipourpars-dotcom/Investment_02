"""Negative controls with hardcoded expectations. Never make live requests."""
import unittest
from fractions import Fraction
from qa.build_fixtures import A
from chaos import ReplayGate, triangulate_gold
BASE="2026-01-02T10:00:00Z";CUT="2026-01-02T10:01:00Z";NEXT="2026-01-02T10:02:00Z"
def receipt(price="1000",currency="TOMAN",at=BASE,received=None,revision="r1",basis="MARKET_MID",session="OPEN"):
    return {"asset_id":A["asset_id"],"raw_value":price,"raw_currency":currency,"effective_at":at,
      "received_at":received or at,"known_at":received or at,"price_type":basis,"revision":revision,"session":session}
class Chaos(unittest.TestCase):
    def seeded(self,**kwargs):
        g=ReplayGate(**kwargs)
        self.assertEqual(g.read(A,"MARKET_MID",BASE,receipt())["price_irr"],10000)
        return g
    def read(self,g,row=None,cut=CUT,transport="OK",basis="MARKET_MID"):
        return g.read(A,basis,cut,row,transport)
    def assertFallback(self,result,reason):
        self.assertEqual(result["reason"],reason)
        self.assertEqual(result["state"],"LAST_VERIFIED_ESTIMATE");self.assertEqual(result["price_irr"],10000)
        self.assertEqual(result["market_history"],"DISABLED")
    def test_explicit_units(self):
        g=ReplayGate()
        self.assertEqual(self.read(g,receipt("10000","IRR"))["price_irr"],10000)
    def test_ten_fold_both_directions(self):
        for p in ("100","10000"):
            with self.subTest(p=p):
                self.assertFallback(self.read(self.seeded(),receipt(p,at=CUT,revision="r2")),"UNIT_FACTOR_TEN_SUSPECTED")
    def test_bad_values(self):
        for p in ("0","-1",None,"NaN","0.01"):
            with self.subTest(p=p):
                self.assertFallback(self.read(self.seeded(),receipt(p,at=CUT,revision="r2")),"INVALID_RECEIPT")
    def test_delay(self):
        self.assertFallback(self.read(self.seeded(),receipt("1001",at="2026-01-02T10:00:01Z",received="2026-01-02T10:04:00Z",revision="r2"),cut="2026-01-02T10:04:00Z"),"RECEIPT_DELAY")
    def test_transport_timeout_then_429_then_open_then_recover(self):
        g=self.seeded()
        self.assertFallback(self.read(g,transport="TIMEOUT"),"TIMEOUT")
        self.assertFallback(self.read(g,cut=NEXT,transport="429"),"429")
        self.assertFallback(self.read(g,cut="2026-01-02T10:02:30Z"),"CIRCUIT_OPEN")
        result=self.read(g,receipt("1100",at="2026-01-02T10:03:00Z",revision="r2"),cut="2026-01-02T10:03:00Z")
        self.assertEqual(result["price_irr"],11000);self.assertEqual(result["state"],"FRESH_FIXTURE")
    def test_failed_probe_reopens(self):
        g=self.seeded();self.read(g,transport="429");self.read(g,cut=NEXT,transport="TIMEOUT")
        self.assertFallback(self.read(g,cut="2026-01-02T10:03:00Z",transport="TIMEOUT"),"TIMEOUT")
        self.assertFallback(self.read(g,cut="2026-01-02T10:03:30Z"),"CIRCUIT_OPEN")
    def test_duplicate_revision(self):
        self.assertFallback(self.read(self.seeded(),receipt()),"DUPLICATE_REVISION")
    def test_revision_conflict(self):
        self.assertFallback(self.read(self.seeded(),receipt("1100")),"IMMUTABLE_REVISION_CONFLICT")
    def test_out_of_order(self):
        self.assertFallback(self.read(self.seeded(),receipt("1100",at="2026-01-02T09:59:00Z",revision="r2")),"OUT_OF_ORDER")
    def test_stale(self):
        self.assertFallback(self.read(self.seeded(),receipt("1100",at="2026-01-02T10:00:01Z",revision="r2"),cut="2026-01-02T10:16:00Z"),"STALE_RECEIPT")
    def test_bound(self):
        r=self.read(self.seeded(max_valuation_age_seconds=30),transport="TIMEOUT")
        self.assertIsNone(r["price_irr"]);self.assertEqual(r["last_verified"]["price_irr"],10000)
    def test_missing_no_history(self):
        r=self.read(ReplayGate());self.assertIsNone(r["price_irr"]);self.assertEqual(r["state"],"UNKNOWN")
    def test_basis_not_comparable(self):
        r=self.read(self.seeded(),receipt(),basis="MARKET_CLOSE")
        self.assertEqual(r["reason"],"BASIS_MISMATCH");self.assertIsNone(r["price_irr"])
    def test_future_rejected(self):
        self.assertFallback(self.read(self.seeded(),receipt(at=NEXT)),"INVALID_RECEIPT")
    def test_session_requires_evidence(self):
        self.assertFallback(self.read(self.seeded(),receipt("1100",at=CUT,revision="r2",session="HOLIDAY")),"SESSION_EVIDENCE_REQUIRED")
    def test_same_time_diff_revision(self):
        self.assertFallback(self.read(self.seeded(),receipt("1100",revision="r2")),"SAME_TIME_DIFFERENT_PRICE")
    def test_triangulation(self):
        r=triangulate_gold(usd_irr_per_usd=1000000,international_usd_per_troy_ounce="3110.34768",local_irr_per_gram_18k=82500000)
        self.assertEqual(r["theoretical_irr_per_gram_18k"],75000000);self.assertEqual(r["relative_deviation"],Fraction(1,10));self.assertFalse(r["may_publish_quote"])
    def test_triangulation_zero(self):
        with self.assertRaises(ValueError):triangulate_gold(usd_irr_per_usd=1,international_usd_per_troy_ounce="0",local_irr_per_gram_18k=1)
    def test_rewind(self):
        g=self.seeded()
        with self.assertRaises(ValueError):self.read(g,cut="2026-01-02T09:00:00Z")
if __name__=="__main__":unittest.main()
