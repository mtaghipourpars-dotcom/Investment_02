"""Actual loopback HTTP integration; no real browser/participants."""
import unittest, threading, json, http.client
from web_server import make_server
from facade import expanded_entries
class Wave2HTTP(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=make_server(0)
        cls.worker=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.worker.start()
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.worker.join();cls.server.server_close()
    def request(self,method,path,body=None):
        c=http.client.HTTPConnection("127.0.0.1",self.server.server_port,timeout=10)
        try:
            c.request(method,path,body,{"Origin":f"http://127.0.0.1:{self.server.server_port}","Content-Type":"application/json"})
            r=c.getresponse();return r.status,r.read()
        finally:c.close()
    def test_expanded_entry_and_four_question_projection(self):
        code,data=self.request("GET","/api/sample");self.assertEqual(code,200)
        items=json.loads(data)["expanded_entries"];self.assertEqual(items,expanded_entries())
        for s in ("FRESH","CLOSED","MISSING","STALE","ANOMALY","MANUAL"):
            code,data=self.request("POST","/api/summary",json.dumps({"state":s,"entries":items}))
            self.assertEqual(code,200)
            result=json.loads(data)
            self.assertEqual(result["portfolio"]["holding_coverage"]["total"],21)
            self.assertEqual(result["risk"]["denominator_known_irr"],result["portfolio"]["total_value_known_irr"])
            self.assertFalse(result["market"]["publication_enabled"])
            self.assertIsNone(result["performance"]["return_percent"])
    def test_unknown_type_and_invalid_quantity_rejected(self):
        for kind,q in (("TSE-REAL","5"),("coin_half","1.5"),("equity_sample","0")):
            code,_=self.request("POST","/api/summary",json.dumps({"entries":[{"id":"a","asset_type":kind,"amount":q}]}))
            self.assertEqual(code,400)
    def test_progressive_disclosure_and_no_external_link(self):
        code,html=self.request("GET","/");self.assertEqual(code,200)
        self.assertIn(b'id="load-expanded"',html);self.assertIn(b'id="extended-market"',html)
        for k in ("equity_sample","etf_gold","fund_fixed","coin_half"):
            self.assertIn(f'value="{k}"'.encode(),html)
        self.assertNotIn(b"https://",html)
        primary=html.split(b'<select id="asset">',1)[1].split(b"</select>",1)[0]
        self.assertEqual(primary.count(b"<option "),5)
        self.assertNotIn(b"etf_gold",primary)
        self.assertIn(b'<template id="advanced-assets">',html)
        self.assertIn(b'<details id="fixture-tools">',html)
    def test_nav_research_unreachable_from_http(self):
        code,data=self.request("POST","/api/summary",json.dumps({"state":"FRESH","entries":None}))
        self.assertEqual(code,200)
        for item in json.loads(data)["market"]["extended_items"]:
            self.assertIsNone(item["nav_gap"])
        code,_=self.request("POST","/api/summary",json.dumps({"state":"FRESH","entries":None,"research":True}))
        self.assertEqual(code,400)
