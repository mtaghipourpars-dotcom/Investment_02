import unittest
from concurrent.futures import ThreadPoolExecutor
from .test_ledger import event,seq
from . import test_ledger
from .ledger_valuation import project
from .investment_ledger import normalize
from facade import public_market
from .financial_truth import allocation_projection

D={"ownership":"PERSONAL","share_bps":10000,"encumbrance":"FREE","purpose":"INVESTABLE","settlement_days":0,"exit_cost_bps":0,"data_certainty":"EXACT"}
def card(key="deposit",acc="bank",id="a",q="2000000000",d=None,**kw):
    return event("OPEN",key,acc,instance_id=id,quantity=q,details=D|(d or {}),**kw)
def reserve(id="a",aid="x",amount=1500000000,mode="FIXED_IRR",bps=None,due="2026-03-01",key="deposit",acc="bank"):
    return dict(kind="RESERVE",instrument_id=key,account=acc,effective_date="2026-01-05",instance_id=id,allocation={"allocation_id":aid,"target_id":aid,"due_date":due,"allocation_mode":mode,"amount_irr":amount,"share_bps":bps})
def ev(kind,key,acc,**kw):return event("OPEN",key,acc,**kw) if kind=="OPEN" else dict(kind=kind,instrument_id=key,account=acc,effective_date="2026-01-05",**kw)
class Domain(unittest.TestCase):
    def test_two_contracts_and_two_properties(self):
        for key,acc,q in (("deposit","bank","100000"),("property","physical","1")):
            r=project(seq(card(key,acc,"a",q),card(key,acc,"b",q)))
            self.assertEqual(len(r["positions"]),2);self.assertNotEqual(*[p["position_id"] for p in r["positions"]])
    def test_identity_collision_and_custody_and_rights(self):
        with self.assertRaises(ValueError):project(seq(card(),card("property","physical","a","1")))
        for e in (event("OPEN","usdt","broker",quantity="1"),event("OPEN","stock-a","wallet"),event("RIGHTS_SUBSCRIPTION")):
            with self.assertRaises(ValueError):normalize(e)
    def test_overlay_scope_precedence_and_clear(self):
        a,b=card("gold","physical","a","2"),card("gold","physical","b","3")
        u=event("OPEN","usd","physical",quantity="1")
        overlay=ev("RATE_OVERLAY","gold","physical",amount_irr=1000)
        own=ev("ESTIMATE","gold","physical",instance_id="a",amount_irr=2000)
        before=public_market("FRESH")
        r=project(seq(a,b,u,overlay,own));p={p["instance_id"]:p for p in r["positions"]}
        self.assertEqual(p["a"]["value_irr"],4000);self.assertEqual(p["b"]["value_irr"],3000)
        self.assertEqual(p["a"]["quote"]["tier"],"CARD_OVERRIDE");self.assertEqual(p["b"]["quote"]["tier"],"PRIVATE_INSTRUMENT_OVERLAY")
        self.assertEqual(p[None]["status"],"FRESH");self.assertEqual(before,public_market("FRESH"))
        r=project(seq(a,b,u,overlay,own,ev("CLEAR_ESTIMATE","gold","physical",instance_id="a")))
        self.assertEqual(next(p["value_irr"] for p in r["positions"] if p["instance_id"]=="a"),2000)
        r=project(seq(a,b,u,overlay,own,ev("CLEAR_ESTIMATE","gold","physical",instance_id="a"),ev("RATE_OVERLAY","gold","physical",amount_irr=None)))
        self.assertTrue(all(p["status"]=="FRESH" for p in r["positions"]))
    def test_dual_ring_90_10(self):
        stock=card("stock-a","broker","a","3600",{"encumbrance":"LOCKED"})
        cash=event("OPEN","cash","cash",quantity="11000000",details=D)
        r=project(seq(stock,cash))["summary"]["risk"]["dual_ring"]
        self.assertEqual(r["equity_exposure_bps"],9000);self.assertEqual(r["known_locked_irr"],99000000)
        self.assertEqual(r["known_free_irr"],11000000);self.assertEqual(r["free_equity_exposure_bps"],0)
    def test_unknown_and_shared(self):
        r=project(seq(card(d={"ownership":"SHARED","share_bps":None})))["positions"][0]["envelope"];self.assertIsNone(r["owned_value_irr"]);self.assertIsNone(r["free_irr"])
        r=project(seq(card(d={"ownership":"SHARED","share_bps":5000})))["positions"][0]["envelope"];self.assertEqual(r["owned_value_irr"],1000000000)
    def test_fixed_shortfall_and_share(self):
        a=card()
        r=project(seq(a,reserve()))["positions"][0]["envelope"];self.assertEqual(r["free_irr"],500000000)
        p=project(seq(a,reserve()))["positions"][0];p["value_irr"]=1280000000
        self.assertEqual(allocation_projection(p,p["allocations"],"2026-01-05")["shortfall_irr"],220000000)
        p["value_irr"]=None
        self.assertIsNone(allocation_projection(p,p["allocations"],"2026-01-05")["shortfall_irr"])
        r=project(seq(a,reserve(amount=None,mode="SHARE_OF_ASSET",bps=5000)))["positions"][0]["envelope"]
        self.assertEqual(r["free_irr"],1000000000)
    def test_eur_missing_and_expired_observation(self):
        self.assertEqual(next(x for x in public_market("FRESH")["extended_items"] if x["asset_type"]=="eur")["status"],"MISSING")
        from facade import _rate_case,CUT,load_calendar
        from qa.policy import decide
        c=_rate_case("gold","1","STALE",CUT,load_calendar());c["max_valuation_age_seconds"]=1
        self.assertIsNone(decide(c)["value_irr"]);self.assertIsNotNone(decide(c)["last_verified"])
class Integration(test_ledger.API):
    # Reuse actual authenticated encrypted event endpoint, not a simulated CAS.
    def test_reservation_race_release_and_isolation(self):
        self.assertEqual(self.add(card()).status_code,200)
        with ThreadPoolExecutor(2) as pool:
            codes=list(pool.map(lambda i:self.add(reserve(aid=str(i)),1,f"wave1-reserve-{i:08d}").status_code,range(2)))
        self.assertEqual(sorted(codes),[200,409])
        r=self.get().json();self.assertEqual(r["positions"][0]["envelope"]["free_irr"],500000000)
        self.assertEqual(self.add(reserve(aid="over",amount=600000000),2,"wave1-extra-00001").status_code,400)
        self.assertEqual(self.get(i=1).json()["positions"],[])
        aid=r["positions"][0]["allocations"][0]["allocation_id"]
        self.assertEqual(self.add(ev("RELEASE","deposit","bank",instance_id="a",allocation_id=aid),2,"wave1-release-0001").status_code,200)
        self.assertEqual(self.get().json()["positions"][0]["envelope"]["free_irr"],2000000000)
    def test_maturity_and_manual_lock_block_reserve(self):
        self.assertEqual(self.add(card(d={"maturity_date":"2026-05-01"})).status_code,200)
        self.assertEqual(self.add(reserve(),1,"wave1-late-reserve").status_code,400)
        self.assertEqual(self.get().json()["revision"],1)

    def test_assessment_retains_authoritative_card_and_reserve(self):
        from .test_backend import PROFILE
        self.assertEqual(self.add(card()).status_code,200)
        self.assertEqual(self.add(reserve(),1,"wave1-fit-reserve-01").status_code,200)
        d={"expected_revision":0,"ledger_revision":2,"request_id":"wave1-fit-assess-01","state":"FRESH","profile":PROFILE|{"goalUnit":"toman","goalAmount":200000000},"metadata":{},"synthetic_consent":True}
        r=self.c.post("/api/backend/ledger/assessment",headers=self.h[0],json=d)
        self.assertEqual(r.status_code,200,r.text)
        record=self.get("dossier").json()["record"]
        self.assertEqual(record["assessment"]["summary"]["portfolio"]["holdings"][0]["financial_truth"]["envelope"]["free_irr"],500000000)
        self.assertEqual(record["fit"]["goal"]["percent"],25)
        self.assertEqual(record["fit"]["target"]["state"],"BLOCKED_BY_GATE")

    def test_shortfall_persisted_after_quantity_drop(self):
        self.assertEqual(self.add(card()).status_code,200)
        self.assertEqual(self.add(reserve(),1,"wave1-shock-reserve").status_code,200)
        sale=event("SELL","deposit","bank",day="2026-01-05",instance_id="a",quantity="720000000",price_irr=1,fee_irr=0)
        self.assertEqual(self.add(sale,2,"wave1-shock-sale-01").status_code,200)
        envelope=self.get().json()["positions"][0]["envelope"]
        self.assertEqual(envelope["shortfall_irr"],220000000)
        self.assertEqual(envelope["free_irr"],0)
        self.assertEqual(envelope["reserved_fixed_irr"],1500000000)
