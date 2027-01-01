import hashlib,json,unittest
from pathlib import Path
from .test_financial_truth import card,reserve,ev
from .test_ledger import seq
from . import test_ledger
from .ledger_valuation import project
from .financial_truth import target_contract,allocation_projection
from .research_solver import check_feasibility,solve,Scenario
from .investment_ledger import normalize
from facade import public_market,_rate_case,CUT,CLOSED_CUT,load_calendar
from chaos import factor_ten
from contracts.nerkhara_replay import NerkhAraResearchReplay
from qa.policy import decide

def target(kind="GOAL",unit="USD",q="1000",months=None,expense=None):
    return dict(target_kind=kind,goal_unit=unit,required_quantity=q,months=months,monthly_essential_expense_irr=expense)
class Closure(unittest.TestCase):
    def test_symmetric_units(self):
        c=_rate_case("gold","1","FRESH",CUT,load_calendar())["current"]
        c=dict(c,value=10000)
        for value in (80000,120000,800,1200):self.assertTrue(factor_ten(dict(c,value=value),c),value)
        for value in (79999,120001,799,1201,10000):self.assertFalse(factor_ten(dict(c,value=value),c),value)
    def test_explicit_correction(self):
        a,b=card("gold","physical","a","2"),card("gold","physical","b","3")
        old=ev("ESTIMATE","gold","physical",instance_id="a",amount_irr=1000)
        new=ev("EXPLICIT_USER_CORRECTION","gold","physical",instance_id="a",old_amount_irr=1000,new_amount_irr=10000,confirmed=True)
        market=public_market("FRESH")
        r=project(seq(a,b,old,new));by={p["instance_id"]:p for p in r["positions"]}
        self.assertEqual(by["a"]["value_irr"],20000);self.assertEqual(by["b"]["status"],"FRESH");self.assertEqual(public_market("FRESH"),market)
        with self.assertRaises(ValueError):normalize(dict(new,confirmed=False))
        with self.assertRaises(ValueError):project(seq(a,b,old,dict(new,old_amount_irr=9)))
    def test_goal_unit_and_snapshot(self):
        a=reserve();a["allocation"]["target"]=target()
        r=project(seq(card(),a));s=r["wave1_view_snapshot"];t=s["targets"][0]
        self.assertEqual(t["required_quantity"],"1000");self.assertEqual(t["required_irr_at_cut"],1000*t["reference_rate_irr"])
        self.assertEqual(s["cards"][0]["envelope"]["free_irr"],500000000)
        self.assertEqual(s["dual_ring_risk"],r["summary"]["risk"]["dual_ring"]);self.assertFalse(s["actual_bank_hold"])
        stale=project(seq(card(),a),"STALE")["wave1_view_snapshot"]["targets"][0]
        self.assertIsNone(stale["required_irr_at_cut"]);self.assertEqual(stale["required_quantity"],"1000")
    def test_emergency_eligibility(self):
        a=reserve();a["allocation"]["target"]=target("EMERGENCY_RESERVE","IRR","1500000000",3,500000000)
        self.assertEqual(project(seq(card(),a))["wave1_view_snapshot"]["targets"][0]["gap_irr"],0)
        for d in ({"settlement_days":3},{"data_certainty":"APPROXIMATE"},{"maturity_date":"2026-02-01"}):
            r=project(seq(card(d=d),a));self.assertTrue(r["positions"][0]["envelope"]["timing_uncovered"])
            self.assertFalse(r["wave1_view_snapshot"]["targets"][0]["coverage_complete"])
        with self.assertRaises(ValueError):target_contract(target("EMERGENCY_RESERVE","IRR","1000",3,500))
    def test_target_identity(self):
        a,b=reserve(aid="a",amount=100),reserve(aid="b",amount=100)
        for x,t in ((a,target()),(b,target(q="2000"))):
            x["allocation"].update(target_id="same",target=t)
        with self.assertRaises(ValueError):project(seq(card(),a,b))
    def test_feasibility(self):
        p=check_feasibility((7000,4000,0,0),(10000,)*4,(0,)*4,10000)
        self.assertEqual(p["witness"]["excess_bps"],1000)
        p=check_feasibility((0,)*4,(10000,)*4,(1800,2000,3000,4000),1200)
        self.assertEqual(p["witness"]["code"],"LOSS_BUDGET")
        p=check_feasibility((3333,6667,0,0),(3333,6667,0,0),(0,)*4,10000)
        self.assertEqual(p["intervals"],[[3333,3333],[6667,6667],[0,0],[0,0]])
        s=Scenario((3332,6668,0,0),(1,1,1,1),(0,0,0,0),3333,1,1000,0,500)
        self.assertEqual(solve(s)["state"],"GRID_NO_SOLUTION")
    def test_snapshot_schema_all_states(self):
        from jsonschema import Draft202012Validator
        schema=json.loads((Path(__file__).parents[1]/"contracts/wave1-view-snapshot-1.schema.json").read_text())
        v=Draft202012Validator(schema)
        a=reserve();a["allocation"]["target"]=target()
        for state in ("FRESH","STALE","CLOSED","ANOMALY","MISSING","MANUAL"):
            for events in ([],seq(card(),a),seq(card("gold","physical","g","1"))):
                v.validate(project(events,state)["wave1_view_snapshot"])
    def test_recorded_replay_and_calendar(self):
        f=Path(__file__).parents[2]/"task02/research-evidence/manual-smoke-20261230T192533Z.json"
        report=json.loads(f.read_text());replay=NerkhAraResearchReplay(report)
        self.assertEqual(len(replay.rows),3)
        for row in replay.rows:self.assertEqual(replay.record_receipt(row),row["sha256"])
        c=_rate_case("gold","1","CLOSED",CLOSED_CUT,load_calendar());s=_rate_case("gold","1","STALE",CUT,load_calendar())
        self.assertNotEqual(decide(c)["state"],decide(s)["state"])

class Integration(test_ledger.API):
    def test_target_emergency_api(self):
        a=reserve();a["allocation"]["target"]=target("EMERGENCY_RESERVE","IRR","1500000000",3,500000000)
        self.assertEqual(self.add(card(d={"settlement_days":3})).status_code,200)
        self.assertEqual(self.add(a,1,"emergency-too-late").status_code,400)
        self.assertEqual(self.add(ev("DETAILS","deposit","bank",instance_id="a",details=card()["details"]),1,"emergency-detail-update").status_code,200)
        self.assertEqual(self.add(a,2,"emergency-reserve-okay").status_code,200)
        r=self.get().json()["wave1_view_snapshot"]
        self.assertEqual(r["targets"][0]["gap_irr"],0)
        self.assertEqual(r["cards"][0]["envelope"]["free_irr"],500000000)
        self.assertEqual(self.get(i=1).json()["wave1_view_snapshot"]["targets"],[])
