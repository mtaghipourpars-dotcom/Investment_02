import unittest
from decimal import Decimal
from pathlib import Path
from datetime import date,timedelta
from demo import build,render
from historical_analysis import analyse,START,END
class Integration(unittest.TestCase):
    def test_all_seven_features(self):
        r=build()
        self.assertEqual(r["mode"],"SYNTHETIC")
        self.assertEqual(Decimal(r["holdings"]["total_value_irr"]),180000000)
        self.assertEqual(Decimal(r["benchmarks"]["usd"]),1800)
        self.assertEqual(Decimal(r["benchmarks"]["gold18_grams"]),36)
        self.assertEqual(r["comparison"]["return_status"],"FLOWS_UNKNOWN_OR_PRESENT")
        self.assertEqual(len(r["market"]["rows"]),3)
        self.assertEqual(r["temperature"]["category"],"HIGH_RELATIVE")
        self.assertEqual(r["risk"]["known_denominator_irr"],"180000000")
        self.assertEqual(len(r["profile_history"]),2)
        self.assertEqual(len(r["audit"]),3)
        self.assertIsNotNone(r["alert"]["example"]);self.assertIsNone(r["alert"]["after_cancel"])
    def test_quick_entry_change(self):
        a,b=build(),build(bank_toman="10000001")
        self.assertEqual(Decimal(b["holdings"]["total_value_irr"])-Decimal(a["holdings"]["total_value_irr"]),10)
    def test_invalid_quick_entry(self):
        with self.assertRaises(ValueError):build(usd="-1")
    def test_render_has_warning_and_three_routes(self):
        h=render(build())
        for s in ["نمونه آزمایشی","نه ثروت خالص","پیش‌بینی یا توصیه معامله نیست","#assets","#market","#risk"]:self.assertIn(s,h)
    def test_historical_reproducibility(self):
        d=analyse(Path(__file__).parent/"historical-data")
        self.assertEqual(d["mode"],"RETROSPECTIVE_ARCHIVE_NOT_LIVE")
        self.assertEqual([d["input_metadata"][k]["rows"] for k in ["gold","coin","usd"]],[5375,5663,5887])
        self.assertEqual(len(d["daily_results"]),(END-START).days+1)
        self.assertEqual(sum(d["evaluation"]["categories"].values()),len(d["daily_results"]))
        self.assertTrue(all(x["samples"]<=90 for x in d["daily_results"]))
if __name__=="__main__":unittest.main()
