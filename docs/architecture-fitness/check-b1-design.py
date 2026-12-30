#!/usr/bin/env python3
"""Synthetic design-time checks of declared B1 model, NOT application implementation."""
import json
from pathlib import Path
from copy import deepcopy
from fractions import Fraction

MODEL = json.loads(Path(__file__).with_name("b1-design-model.json").read_text())
results = []
def check(name, predicate):
    if not predicate:
        raise AssertionError(name)
    results.append(name)
def balanced(postings):
    return bool(postings) and all(side in ("D","C") and type(amount) is int and amount > 0 for _,side,amount in postings) and sum(amount if side=="D" else -amount for _,side,amount in postings)==0
def fifo(lots, qty):
    lots=deepcopy(lots); cost=0
    if qty<=0 or qty>sum(l["qty"] for l in lots): raise ValueError("invalid quantity")
    for lot in lots:
        take=min(qty,lot["qty"])
        if not take: continue
        amount=lot["cost"] if take==lot["qty"] else int(Fraction(lot["cost"]*take,lot["qty"]))
        lot["qty"]-=take; lot["cost"]-=amount; qty-=take; cost+=amount
    return cost,lots
def validate_structure(model):
    return all(model["ownership"].get(agg)==ctx for ctx,agg in model["writes"])
def validate_events(model):
    return len({(e["owner"],e["name"]) for e in model["events"]})==len(model["events"]) and all(e["owner"] in model["contexts"] and e["schemaVersion"] and "schemaVersion" in e["envelope"] for e in model["events"])
check("F01 owner-only declared writes", validate_structure(MODEL))
bad=deepcopy(MODEL);bad["writes"].append(["C10","AccountLedger"]);check("F01 reject foreign write",not validate_structure(bad))
check("F03 event version and producer", validate_events(MODEL))
bad=deepcopy(MODEL);bad["events"][0]["schemaVersion"]="";check("F03 reject missing schema version",not validate_events(bad))
check("F02 no order port",not any("order" in p.lower() or "execute" in p.lower() for p in MODEL["ports"]))
check("F04 decision evidence reference","EvidenceReference" in MODEL["mandatoryRefs"]["DecisionCase"])
check("F05 human review revision reference","DecisionRevision" in MODEL["mandatoryRefs"]["HumanReview"])
f=MODEL["fixture"]; scope=f["scope"]; prior=f["opening"]
check("A1 opening journal balanced",balanced(prior["postings"]))
check("A1 reject unbalanced journal",not balanced([["CASH_SETTLED","D",100],["TRADE_PAYABLE","C",99]]))
state={"qty":prior["qty"],"cost":prior["cost"],"version":1,"quality":"MATCHED","journals":[prior["id"]],"audit":[],"receipts":{}}
# Synthetic trace, explicitly conceptual owner transaction. Claims cannot post.
claim=f["claim"]
state["quality"]="DISPUTED";state["version"]+=1
check("W3 claim does not change quantity or cost",state["qty"]==10 and state["cost"]==1000 and not claim["verified"])
check("W3 material dispute blocks current decision",state["quality"]!="MATCHED" and state["version"]==2)
def resolve(s,e,p,audit_available=True):
    # Contract guard illustration; not operational transaction/authorization code.
    key=p["id"]
    payload=json.dumps({"e":e,"p":p},sort_keys=True)
    if key in s["receipts"]:
        return "DUPLICATE" if s["receipts"][key]==payload else "CONFLICT"
    if not audit_available or not e["verified"] or e["scope"]!=scope or e["id"]!=p["evidence"] or not p["approver"] or p["proposer"]==p["approver"] or p["expectedVersion"]!=s["version"] or e["qty"]!=p["qty"] or e["cost"]!=p["cost"] or not balanced(p["postings"]):
        return "BLOCKED"
    # Synthetic all-or-nothing state update.
    s["qty"]+=p["qty"];s["cost"]+=p["cost"];s["version"]+=1
    s["journals"].append(key);s["audit"].append("resolution:"+key);s["receipts"][key]=payload;s["quality"]="MATCHED"
    return "RESOLVED"
e=f["verified"];p=f["correction"]
for name,mod_e,mod_p,audit in [
    ("unverified source",{"verified":False},{},True),("cross-scope",{"scope":"other"},{},True),
    ("same actor",{},{"approver":p["proposer"]},True),("stale fence",{},{"expectedVersion":1},True),
    ("unbalanced",{},{"postings":[["POSITION_COST","D",200]]},True),("audit absent",{},{},False)]:
    sample=deepcopy(state);before=deepcopy(sample)
    check("W3 blocks "+name,resolve(sample,{**e,**mod_e},{**p,**mod_p},audit)=="BLOCKED" and sample==before)
check("W3 verified approved correction posts",resolve(state,e,p)=="RESOLVED" and state["qty"]==12 and state["cost"]==1200 and state["version"]==3 and len(state["audit"])==1)
before=deepcopy(state);check("W3 identical reimport idempotent",resolve(state,e,p)=="DUPLICATE" and state==before)
check("W3 conflicting same key blocked",resolve(state,e,{**p,"cost":201})=="CONFLICT" and state==before)
check("W3 verified outcome only after receipt",state["quality"]=="MATCHED" and p["id"] in state["receipts"])
lot=f["fifo"];spent,lots=fifo(lot["lots"],lot["quantitySold"])
check("A2 FIFO quantity/cost conservation",spent==lot["expectedCost"] and sum(l["qty"] for l in lots)==lot["expectedRemainingQty"] and sum(l["cost"] for l in lots)==lot["expectedRemainingCost"])
try: fifo(lot["lots"],13)
except ValueError: rejected=True
else: rejected=False
check("A5 oversell rejected",rejected)
spent,lots=fifo([{"qty":3,"cost":100}],1);spent2,rest=fifo(lots,2)
check("A2 final lot absorbs IRR rounding",spent+spent2==100 and sum(l["cost"] for l in rest)==0)
check("A1 sale trade balanced",balanced([["TRADE_RECEIVABLE","D",1500],["POSITION_COST","C",1100],["REALIZED_GAIN_LOSS","C",400]]))
check("A1 sale settlement balanced",balanced([["CASH_SETTLED","D",1480],["FEES_EXPENSE","D",20],["TRADE_RECEIVABLE","C",1500]]))
check("A1 dividend entitlement and payment balanced",balanced([["DIVIDEND_RECEIVABLE","D",100],["DIVIDEND_INCOME","C",100]]) and balanced([["CASH_SETTLED","D",100],["DIVIDEND_RECEIVABLE","C",100]]))
split_before=deepcopy(lot["lots"]);split_after=[{"qty":Fraction(x["qty"])*2,"cost":x["cost"]} for x in split_before]
check("A2 synthetic split preserves historical cost",sum(x["qty"] for x in split_after)==24 and sum(x["cost"] for x in split_after)==sum(x["cost"] for x in split_before))
print(json.dumps({"mode":MODEL["mode"],"status":"PASS","checks":len(results),"results":results,"w3_final":{k:state[k] for k in ("qty","cost","version","quality","journals","audit")},"limitations":"Declared model and synthetic trace only; no application, DB, source, CI or production test."},ensure_ascii=False,indent=2))
