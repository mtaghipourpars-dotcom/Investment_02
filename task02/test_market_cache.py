import unittest
from datetime import datetime,timedelta,timezone
from decimal import Decimal
from dataclasses import replace
from market_cache import *
class Cache(unittest.TestCase):
    def setUp(self):
        self.now=datetime(2026,1,1,12,tzinfo=timezone.utc);self.age=timedelta(hours=1)
        self.c=MarketCache([SourceContract("a","SYNTHETIC",True,"one"),SourceContract("b","SYNTHETIC",True,"two")])
        self.o=Observation("a","USD","USD","FREE_SELL","TOMAN",Decimal("100"),self.now,self.now,"v1","SYNTHETIC")
    def select(self):return self.c.select("USD","USD","FREE_SELL",self.now,self.age,["a","b"])
    def test_normalize(self):
        self.c.add(self.o);self.assertEqual(self.select().price_irr,1000)
    def test_fallback(self):
        self.c.add(replace(self.o,observed_at=self.now-timedelta(hours=2),received_at=self.now-timedelta(hours=2)));self.c.add(replace(self.o,source="b"))
        self.assertEqual(self.select().reason,"fallback")
    def test_mismatch_and_stale(self):
        self.c.add(replace(self.o,source="b",rate_type="OFFICIAL"));self.assertEqual(self.select().status,"MISSING")
        self.c.add(replace(self.o,observed_at=self.now-timedelta(hours=2),received_at=self.now-timedelta(hours=2)))
        self.assertEqual(self.select().status,"STALE");self.assertIsNone(self.select().price_irr)
    def test_no_future_knowledge(self):
        self.c.add(replace(self.o,received_at=self.now+timedelta(seconds=1)));self.assertEqual(self.select().status,"MISSING")
    def test_no_synthetic_real(self):
        c=MarketCache([SourceContract("a","SYNTHETIC",True,"one")],mode="REAL")
        with self.assertRaises(ValueError):c.add(self.o)
    def test_idempotent_and_conflict(self):
        self.c.add(self.o);self.c.add(self.o);self.assertEqual(len(self.c.observations),1)
        with self.assertRaises(ValueError):self.c.add(replace(self.o,price=Decimal("101")))
        self.c.add(replace(self.o,revision="v2",price=Decimal("101")));self.assertEqual(self.select().status,"CONFLICT")
    def test_missing_rights(self):
        c=MarketCache([SourceContract("a","UNKNOWN",True,"one")],mode="REAL")
        with self.assertRaises(ValueError):c.add(replace(self.o,mode="REAL"))
if __name__=="__main__":unittest.main()
