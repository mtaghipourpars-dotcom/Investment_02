"""IMP01 tests against the pinned API page schema; all quotes invented."""
import unittest
from pathlib import Path
from contracts.tsetmc_replay import (TsetmcReplayAdapter, source_digest, qualification_report, BINDINGS)
from contracts.canonical import validate_observation
from facade import _asset

CUT="2026-01-05T07:30:00Z"
ASSET=_asset("equity_sample")
CODE=BINDINGS[ASSET["asset_id"]][0]


def row(price=27500, *, ident=1, date=20260105, time=105500, received="2026-01-05T07:26:00Z", code=CODE):
    r={"id":ident,"natural_key":"","request_id":7,"source":"tsetmc","endpoint":"closing_info",
       "instrument_code":code,"symbol":"نمونه-غیرواقعی","date_shamsi":"1404-10-15" if date==20260105 else "1404-10-14",
       "time_shamsi":f"{time:06d}"[:2]+":"+f"{time:06d}"[2:4]+":"+f"{time:06d}"[4:],"data_class":"LIVE","quality":[],
       "raw":{"insCode":code,"dEven":date,"hEven":time,"pClosing":price,"pDrCotVal":99999},"recorded_at":received}
    r["natural_key"]=source_digest(r);return r


def page(*rows): return {"total":len(rows),"limit":100,"offset":0,"items":list(rows)}
def adapter(p, asset=ASSET): return TsetmcReplayAdapter({asset["asset_id"]:p})


class Replay(unittest.TestCase):
    def test_exact_canonical_mapping_and_receipt(self):
        p=page(row());a=adapter(p);r=a.read(ASSET,CUT);o=r["observation"]
        self.assertEqual(r["status"],"NORMALIZED");validate_observation(o)
        self.assertEqual(o["value"],27500);self.assertEqual(o["effective_at"],"2026-01-05T07:25:00Z")
        self.assertEqual(o["price_type"],"MARKET_CLOSE");self.assertEqual(o["mode"],"SYNTHETIC")
        self.assertEqual(o["market_session"],"UNKNOWN");self.assertEqual(o["receipt_sha256"],a.record_receipt(p))
        self.assertIsNone(o["owner_scope"]);self.assertIsNone(o["rights_reference"])
    def test_etf_distinct_mapping(self):
        asset=_asset("etf_gold");r=adapter(page(row(code=BINDINGS[asset["asset_id"]][0])),asset).read(asset,CUT)
        self.assertEqual(r["observation"]["asset"],asset)
    def test_report_never_exposes_price(self):
        r=qualification_report(adapter(page(row())),ASSET,CUT)
        self.assertFalse(r["customer_eligible"]);self.assertIsNone(r["customer_value_irr"]);self.assertIn("G07_OPEN",r["reasons"])
    def test_missing_page(self): self.assertEqual(TsetmcReplayAdapter({}).read(ASSET,CUT)["status"],"NO_RECEIPT")
    def test_partial_page(self):
        p=page(row());p["total"]=2;self.assert_invalid(p)
    def test_duplicate_row(self): self.assert_invalid(page(row(),row()))
    def test_conflicting_closes(self): self.assert_invalid(page(row(),row(27501,ident=2)))
    def test_future_row_does_not_replace_past(self):
        p=page(row(),row(30000,ident=2,time=110500,received="2026-01-05T07:36:00Z"))
        self.assertEqual(adapter(p).read(ASSET,CUT)["observation"]["value"],27500)
    def test_future_only(self): self.assert_invalid(page(row(received="2026-01-05T07:31:00Z")))
    def test_latest_by_effective_not_input_order(self):
        old=row(20000,ident=2,date=20260104,received="2026-01-04T07:26:00Z")
        for p in (page(row(),old),page(old,row())): self.assertEqual(adapter(p).read(ASSET,CUT)["observation"]["value"],27500)
    def test_stale_not_fresh(self):
        self.assertEqual(adapter(page(row())).read(ASSET,"2026-01-05T08:30:00Z")["quality"],"STALE")
    def test_price_invalid_vectors(self):
        for price in (0,-1,None,True,1.0,"1e3","0.1",2**53):
            with self.subTest(price=price): self.assert_invalid(page(row(price)))
    def test_invalid_identity(self): self.assert_invalid(page(row(code="123")))
    def test_source_quality_flag(self):
        r=row();r["quality"]=["stale_source_date"];self.assert_invalid(page(r))
    def test_digest_tamper(self):
        r=row();r["raw"]["pClosing"]=27501;self.assert_invalid(page(r))
    def test_wrong_date_pair(self):
        r=row();r["date_shamsi"]="1404-10-14";r["natural_key"]=source_digest(r);self.assert_invalid(page(r))
    def test_wrong_time_pair(self):
        r=row();r["time_shamsi"]="10:54:00";r["natural_key"]=source_digest(r);self.assert_invalid(page(r))
    def test_recorded_without_timezone(self): self.assert_invalid(page(row(received="2026-01-05T07:26:00")))
    def test_chronology(self): self.assert_invalid(page(row(received="2026-01-05T07:24:59Z")))
    def test_utc_conversion(self):
        o=adapter(page(row(received="2026-01-05T10:56:00+03:30"))).read(ASSET,CUT)["observation"]
        self.assertEqual(o["received_at"],"2026-01-05T07:26:00Z")
    def test_unknown_asset(self):
        asset=_asset("gold");r=adapter(page(row()),asset).read(asset,CUT);self.assertEqual(r["status"],"INVALID_RECEIPT")
    def test_envelope_extra_rejected(self):
        p=page(row());p["customer_id"]="no";self.assert_invalid(p)
    def test_provider_real_symbol_rejected(self):
        r=row();r["symbol"]="واقعی";self.assert_invalid(page(r))
    def test_no_customer_route_import(self):
        root=Path(__file__).parent
        for p in (root/"facade.py",root/"web_server.py"):
            self.assertNotIn("tsetmc_replay",p.read_text())
    def test_page_copy(self):
        p=page(row());a=adapter(p);p["items"][0]["raw"]["pClosing"]=1
        self.assertEqual(a.read(ASSET,CUT)["observation"]["value"],27500)
    def assert_invalid(self,p):
        r=adapter(p).read(ASSET,CUT);self.assertEqual(r["status"],"INVALID_RECEIPT");self.assertIsNone(r["observation"])


if __name__=="__main__": unittest.main()
