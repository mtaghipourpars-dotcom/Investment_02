import os,tempfile,unittest,sqlite3
from concurrent.futures import ThreadPoolExecutor
from fastapi.testclient import TestClient
from .api import create_app
from .investment_ledger import normalize,replay
from .ledger_valuation import project
from .instrument_master import CATALOG,search
from .test_backend import PROFILE

def event(kind="BUY",key="stock-a",acc="broker",day="2025-11-01",**fields):
    defaults={"BUY":{"quantity":"1000","price_irr":2000,"fee_irr":10000,"funding":"external"},
              "SELL":{"quantity":"400","price_irr":2600,"fee_irr":4000,"destination":"external"},
              "OPEN":{"quantity":"1000","cost_irr":None,"estimate_irr":None},
              "INCOME":{"amount_irr":5000,"destination":"cash"},"EXPENSE":{"amount_irr":1000,"funding":"external"},
              "CONTRIBUTION":{"amount_irr":10000000},"WITHDRAWAL":{"amount_irr":100000},
              "TRANSFER":{"quantity":"200","to_account":"wallet"},"ESTIMATE":{"amount_irr":10000},
              "SPLIT":{"action_id":"split-demo-1"},"VOID":{"target_seq":1},
              "RIGHTS_SUBSCRIPTION":{"quantity":"20","price_irr":1000,"fee_irr":0,"funding":"external"}}
    return dict(kind=kind,instrument_id=key,account=acc,effective_date=day,**(defaults[kind]|fields))
def seq(*events):return [dict(normalize(e),seq=i+1) for i,e in enumerate(events)]
class Domain(unittest.TestCase):
    def test_instruments(self):
        self.assertEqual(len(CATALOG),len({x["asset"]["asset_id"] for x in CATALOG.values()}))
        self.assertEqual([x["instrument_id"] for x in search("باران")],["stock-b"])
        self.assertFalse(any(x["isin"] or x["ins_code"] for x in search()))
        with self.assertRaises(ValueError):normalize(event(key="equity_sample"))
    def test_distinct_quote_ids(self):
        r=project(seq(event(),event(key="stock-b")))
        a,b=r["positions"];self.assertEqual((a["value_irr"],b["value_irr"]),(27500000,41200000))
        self.assertNotEqual(a["quote"]["observation_id"],b["quote"]["observation_id"])
        self.assertEqual(r["summary"]["portfolio"]["total_value_known_irr"],68700000)
    def test_fifo_partial_sale(self):
        r=project(seq(event(),event("SELL",day="2025-12-10")))
        x=r["positions"][0];self.assertEqual(x["quantity"],"600");self.assertEqual(x["cost_irr"],1206000);self.assertEqual(x["realized_irr"],232000)
        self.assertEqual(r["movements"][0]["net_irr"],1036000)
    def test_multiple_lots_exact(self):
        r=replay(seq(event(quantity="3",price_irr=100,fee_irr=1),event(quantity="5",price_irr=200,fee_irr=7,day="2025-11-02"),event("SELL",quantity="4",price_irr=300,fee_irr=2,day="2025-11-03")))
        x=r["positions"][0];cost=r["movements"][0]["cost_irr"];self.assertEqual(cost+x["cost_irr"],1308);self.assertEqual(x["quantity"],"4");self.assertEqual(x["realized_irr"],1198-cost)
    def test_unknown_cost_or_fee(self):
        for e in [event("OPEN"),event(fee_irr=None)]:
            p=project(seq(e))["positions"][0];self.assertIsNone(p["unrealized_irr"]);self.assertIsNotNone(p["value_irr"])
        p=project(seq(event(),event("SELL",fee_irr=None)))["positions"][0];self.assertIsNone(p["realized_irr"])
    def test_unknown_sale_no_fake_cost(self):
        p=project(seq(event("OPEN"),event("SELL")))["positions"][0];self.assertIsNone(p["realized_irr"]);self.assertIsNone(p["economic_gain_irr"])
    def test_cash_reconciliation_and_flows(self):
        es=seq(event("CONTRIBUTION","cash","cash"),event(funding="cash"),event("SELL",destination="cash",day="2025-11-02"),event("INCOME",day="2025-11-03"))
        r=project(es);cash=next(p for p in r["positions"] if p["instrument_id"]=="cash")
        self.assertEqual(cash["quantity"],str(10000000-2010000+1036000+5000));self.assertEqual(cash["economic_gain_irr"],0)
        self.assertEqual(len(r["cash_flows"]),1)
    def test_external_income_expense(self):
        r=project(seq(event(),event("INCOME",destination="external"),event("EXPENSE")))
        p=r["positions"][0];self.assertEqual(p["income_irr"],5000);self.assertEqual(p["expenses_irr"],1000)
        self.assertEqual(p["economic_gain_irr"],p["unrealized_irr"]+4000)
    def test_transfer_preserves_cost(self):
        r=project(seq(event(key="usd",acc="physical"),event("TRANSFER",key="usd",acc="physical",to_account="bank",day="2025-11-02")))
        self.assertEqual(sum(p["cost_irr"] for p in r["positions"]),2010000);self.assertEqual(sum(int(p["quantity"]) for p in r["positions"]),1000)
        self.assertEqual(sum(p["realized_irr"] for p in r["positions"]),0)
    def test_oversell_and_insufficient_cash(self):
        for es in [seq(event(),event("SELL",quantity="1001")),seq(event(funding="cash")),seq(event("WITHDRAWAL","cash","cash"))]:
            with self.assertRaises(ValueError):project(es)
    def test_void_only_append(self):
        es=seq(event(),event("VOID",None,None,day="2026-01-01"));self.assertEqual(project(es)["positions"],[])
        with self.assertRaises(ValueError):project(seq(event(),event("SELL"),event("VOID",None,None,day="2026-01-01")))
        with self.assertRaises(ValueError):project(seq(event(),event("VOID",None,None),event("VOID",None,None,target_seq=2)))
    def test_split_pending_and_preserved_cost(self):
        es=seq(event(key="stock-split"))
        self.assertIsNone(project(es)["positions"][0]["value_irr"])
        r=project(seq(event(key="stock-split"),event("SPLIT","stock-split",day="2026-01-03")))
        p=r["positions"][0];self.assertEqual(p["quantity"],"2000");self.assertEqual(p["cost_irr"],2010000);self.assertEqual(p["value_irr"],30000000)
        self.assertIsNone(p["market_price_change_bps"])
        with self.assertRaises(ValueError):project(seq(event(key="stock-split"),event("SELL","stock-split",day="2026-01-04")))
    def test_six_states_all_instruments(self):
        for key,i in CATALOG.items():
            es=seq(event("OPEN",key,i["account"],quantity="1000" if i["unit"]=="IRR" else "1",estimate_irr=10 if i["asset_class"] in ("PROPERTY","VEHICLE") else None))
            for state in ("FRESH","STALE","CLOSED","ANOMALY","MISSING","MANUAL"):
                with self.subTest(key=key,state=state):
                    r=project(es,state);p=r["positions"][0]
                    if key=="eur" or state=="MISSING" and not i["manual"]:self.assertIsNone(p["value_irr"])
                    if state=="ANOMALY" and key not in ("eur","stock-split") and not i["manual"]:self.assertEqual(p["coverage"],"STALE_ESTIMATE")
    def test_manual_private_and_missing_estimate(self):
        es=seq(event("OPEN","property","physical",quantity="1",cost_irr=900))
        self.assertIsNone(project(es)["positions"][0]["value_irr"])
        r=project(seq(event("OPEN","property","physical",quantity="1",cost_irr=900),event("ESTIMATE","property","physical",amount_irr=1000)))
        self.assertEqual(r["positions"][0]["economic_gain_irr"],100)
        r=project(seq(event(),event("ESTIMATE",amount_irr=12345)),"MANUAL")
        self.assertEqual(r["positions"][0]["value_irr"],12345000)
        self.assertEqual(r["positions"][0]["quote"]["source_id"],"PRIVATE_MANUAL")
        self.assertNotEqual(project(seq(event()))["positions"][0]["value_irr"],12345000)
    def test_period_flow_and_benchmark(self):
        p=project(seq(event()))["summary"]["performance"];self.assertEqual(p["time_weighted_return_bps"],1765);self.assertEqual(p["comparators"][0]["relative_return_bps"],0)
        p=project(seq(event(),event("CONTRIBUTION","cash","cash",day="2025-12-02",amount_irr=1000000)))["summary"]["performance"]
        self.assertEqual(p["flow_adjusted_change_irr"],4125000);self.assertIsNone(p["time_weighted_return"])
        p=project(seq(event(day="2026-01-01")))["summary"]["performance"];self.assertIsNone(p["start_irr"])
    def test_bad_input_precision(self):
        for e in [event(quantity="1.5"),event(price_irr=2.2),event(fee_irr=-1),event(day="2026-02-01"),event(day="2025-02-30"),event(acc="cash"),event(quantity="1e3"),event(quantity="0"),event(quantity="1000000000000001"),event(kind="BUY",price_irr=True)]:
            with self.subTest(e=e),self.assertRaises(ValueError):normalize(e)
    def test_fund_basis(self):
        p=project(seq(event("OPEN","fund_fixed-a","broker")))["positions"][0];self.assertEqual(p["quote"]["price_type"],"FUND_REDEMPTION")
        p=project(seq(event("OPEN","fund_fixed-a","broker")),"CLOSED")["positions"][0];self.assertIsNone(p["value_irr"])
class API(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.app=create_app(self.tmp.name);self.c=TestClient(self.app,base_url="http://127.0.0.1:8765");self.c.__enter__()
        self.h=[]
        for i in range(2):
            h={"Origin":"http://127.0.0.1:8765"}
            r=self.c.post("/api/backend/register",json={"alias":f"demo-ledger-{i}","password":"fictional-ledger-password","synthetic_consent":True},headers=h)
            self.assertEqual(r.status_code,200);h["Authorization"]="Bearer "+r.json()["token"];self.h.append(h)
    def tearDown(self):
        self.c.__exit__(None,None,None);self.tmp.cleanup()
    def get(self,path="ledger",i=0):return self.c.get("/api/backend/"+path,headers=self.h[i])
    def add(self,e,revision=0,key="request-ledger-0001",i=0,consent=True):
        return self.c.post("/api/backend/ledger/events",headers=self.h[i],json={"expected_revision":revision,"request_id":key,"event":e,"synthetic_consent":consent})
    def test_catalog_market_and_rules(self):
        r=self.get("instruments?q=stock-b");self.assertEqual(r.status_code,200);self.assertEqual(r.json()["instruments"][0]["instrument_id"],"stock-b")
        rows=self.get("instrument-quotes").json()["quotes"];a=next(x for x in rows if x["instrument_id"]=="stock-a");b=next(x for x in rows if x["instrument_id"]=="stock-b")
        self.assertNotEqual(a["rate_irr"],b["rate_irr"]);self.assertFalse(a["customer_eligible"])
        r=self.c.post("/api/backend/rules",headers=self.h[0],json={"instrument":"stock-b","direction":"ABOVE","threshold":40000});self.assertEqual(r.status_code,200)
        r=self.c.post("/api/backend/monitor",headers=self.h[0],json={});self.assertEqual(r.status_code,200);self.assertEqual(r.json()["notices"],[])
    def test_roundtrip_replay_and_snapshot(self):
        r=self.add(event());self.assertEqual(r.status_code,200,r.text);self.assertTrue(self.add(event()).json()["replayed"])
        self.assertEqual(self.add(event(key="stock-b")).status_code,409)
        self.assertEqual(self.add(event("SELL"),1,"request-ledger-0002").status_code,200)
        self.assertEqual(self.get().json()["positions"][0]["quantity"],"600")
        x=self.get("ledger/versions/1").json()["record"]["mark"];self.assertEqual(x["positions"][0]["quantity"],"1000")
        self.assertEqual(self.get("ledger/versions/1",1).status_code,404);self.assertEqual(self.get(i=1).json()["positions"],[])
        self.assertEqual(self.c.get("/api/backend/ledger").status_code,401)
        self.assertEqual(self.c.get("/api/backend/instruments").status_code,401)
    def test_consent_invalid_and_race(self):
        self.assertEqual(self.add(event(),consent=False).status_code,400);self.assertEqual(self.add(event("SELL")).status_code,400)
        with ThreadPoolExecutor(2) as pool:r=list(pool.map(lambda i:self.add(event(),key=f"ledger-race-{i:08d}").status_code,range(2)))
        self.assertEqual(sorted(r),[200,409]);self.assertEqual(self.get().json()["revision"],1)
    def test_persistence_audit_tamper_and_erase(self):
        self.assertEqual(self.add(event()).status_code,200)
        s=self.app.state.store;u=s.authenticate(self.h[0]["Authorization"][7:])
        with s.connect() as c:
            r=c.execute("SELECT payload,nonce FROM investment_ledger WHERE owner=?",(u,)).fetchone()
            self.assertNotIn(b"stock-a",r["payload"]);self.assertNotIn(b"price_irr",r["payload"])
        app=create_app(self.tmp.name)
        with TestClient(app,base_url="http://127.0.0.1:8765") as c:self.assertEqual(c.get("/api/backend/ledger",headers=self.h[0]).json()["revision"],1)
        self.assertIn("LEDGER_EVENT",[e["kind"] for e in self.get("audit").json()["events"]])
        with s.connect(True) as c:c.execute("UPDATE investment_ledger SET payload=? WHERE owner=?",(b"forged",u))
        self.assertEqual(self.get().status_code,409)
        r=self.c.post("/api/backend/erase",headers=self.h[0],json={"confirm":"DELETE_SYNTHETIC_ACCOUNT"});self.assertEqual(r.status_code,200)
        with s.connect() as c:self.assertEqual(c.execute("SELECT count(*) FROM investment_ledger WHERE owner=?",(u,)).fetchone()[0],0)
    def test_authoritative_fit_and_assessment(self):
        self.assertEqual(self.add(event()).status_code,200)
        d={"expected_revision":0,"ledger_revision":1,"request_id":"ledger-assess-0001","state":"FRESH","profile":PROFILE,"metadata":{},"synthetic_consent":True}
        r=self.c.post("/api/backend/ledger/assessment",headers=self.h[0],json=d)
        self.assertEqual(r.status_code,200,r.text)
        p=self.get("dossier").json()["record"];self.assertEqual(p["ledger_revision"],1);self.assertEqual(p["summary"]["portfolio"]["total_value_known_irr"],27500000);self.assertEqual(p["fit"]["target"]["state"],"BLOCKED_BY_GATE")
        self.assertEqual(self.c.post("/api/backend/ledger/assessment",headers=self.h[1],json=d).status_code,409)
        self.assertEqual(self.add(event(key="stock-b"),1,"request-ledger-0002").status_code,200)
        self.assertEqual(self.c.post("/api/backend/ledger/assessment",headers=self.h[0],json=d).status_code,409)
if __name__=="__main__":unittest.main()
