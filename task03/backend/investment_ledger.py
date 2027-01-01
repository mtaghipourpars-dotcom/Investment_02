"""Private event-sourced financial domain. Exact quantities/IRR; no brokerage execution.
A single replay model drives positions, cash, FIFO lots, performance and dossier.
"""
from collections import defaultdict
from datetime import date
from fractions import Fraction
from copy import deepcopy
from contracts.canonical import qty,integer,value_irr,MAX_INT
from .instrument_master import instrument,ACCOUNTS,CATALOG,ACTIONS,position_id,VERSION
from facade import CUT,CLOSED_CUT
from .financial_truth import details,reservation,DETAIL_DEFAULTS
from contracts.canonical import pattern,ID
from zoneinfo import ZoneInfo
from datetime import datetime

KINDS={
 "OPEN":{"quantity","cost_irr","estimate_irr"},"BUY":{"quantity","price_irr","fee_irr","funding"},
 "SELL":{"quantity","price_irr","fee_irr","destination"},"RIGHTS_SUBSCRIPTION":{"quantity","price_irr","fee_irr","funding"},
 "TRANSFER":{"quantity","to_account"},"CONTRIBUTION":{"amount_irr"},"WITHDRAWAL":{"amount_irr"},
 "INCOME":{"amount_irr","destination"},"EXPENSE":{"amount_irr","funding"},"ESTIMATE":{"amount_irr"},
 "SPLIT":{"action_id"},"VOID":{"target_seq"},
 "EXPLICIT_USER_CORRECTION":{"old_amount_irr","new_amount_irr","confirmed"}, "DETAILS":{"details"},"RATE_OVERLAY":{"amount_irr"},"CLEAR_ESTIMATE":set(),"RESERVE":{"allocation"},"RELEASE":{"allocation_id"}}
BASE={"kind","instrument_id","account","effective_date"}
def signed(x):
    if type(x) is not int or abs(x)>MAX_INT:raise ValueError("amount range")
    return x
def plus(a,b):return None if a is None or b is None else signed(a+b)
def amount(x,optional=False,positive=False):
    if x is None and optional:return None
    return integer(x,1 if positive else 0)
def decimal(q):
    # Fractions originating in bounded decimal input or exact split/transfer.
    if q<0:raise ValueError("negative position")
    n,d=q.numerator,q.denominator
    whole,rem=divmod(n,d);digits=""
    while rem:
        if len(digits)==12:raise ValueError("quantity precision exceeded")
        digit,rem=divmod(rem*10,d);digits+=str(digit)
    s=str(whole)+("." + digits if digits else "")
    qty(s);return s
def account_compatible(i,a):
    if not isinstance(a,str) or a not in ACCOUNTS:raise ValueError("account")
    if (i["asset_type"]=="cash")!=(a=="cash"):raise ValueError("cash account")
    if i["asset_class"]=="BANK_DEPOSIT" and a!="bank":raise ValueError("bank account")
    if i["asset_class"] in ("PROPERTY","VEHICLE") and a!="physical":raise ValueError("manual account")
def normalize(e):
    if type(e) is not dict or not isinstance(e.get("kind"),str) or e["kind"] not in KINDS:raise ValueError("event kind")
    k=e["kind"]
    required=BASE|KINDS[k]
    optional={"instance_id"} if k not in ("VOID","RATE_OVERLAY","CONTRIBUTION","WITHDRAWAL","SPLIT") else set()
    if k=="OPEN":optional.add("details")
    if k=="BUY":optional.add("reason_chip")
    if "reason_chip" in e:details({"reason_chip":e["reason_chip"]})
    if not required<=set(e) or set(e)-required-optional:raise ValueError("event fields")
    if "instance_id" in e:
        pattern(e["instance_id"],ID,"instance_id")
        if len(e["instance_id"])>80:raise ValueError("instance length")
    if "details" in e:details(e["details"])
    if k=="RESERVE":reservation(e["allocation"])
    if k=="EXPLICIT_USER_CORRECTION":
        integer(e["old_amount_irr"],0);integer(e["new_amount_irr"],1)
        if e["confirmed"] is not True or e["old_amount_irr"]==e["new_amount_irr"]:raise ValueError("explicit correction required")
    if k=="RELEASE":pattern(e["allocation_id"],ID,"allocation_id")
    if k=="RIGHTS_SUBSCRIPTION":raise ValueError("verified entitlement not supported")
    if not isinstance(e["effective_date"],str) or len(e["effective_date"])!=10:raise ValueError("date")
    d=date.fromisoformat(e["effective_date"])
    if d.isoformat()!=e["effective_date"] or d<date(1900,1,1) or d>date.fromisoformat(CUT[:10]):raise ValueError("fixture date outside cutoff")
    if k=="VOID":
        if e["instrument_id"] is not None or e["account"] is not None:raise ValueError("void metadata")
        integer(e["target_seq"],1,500)
        return deepcopy(e)
    i=instrument(e["instrument_id"]);account_compatible(i,e["account"])
    if i["asset_class"]=="CASH" and "instance_id" in e:raise ValueError("use canonical cash account")
    if i["asset_class"]=="USDT" and e["account"]!="wallet":raise ValueError("unsupported custody")
    if i["asset_class"] in ("EQUITY","ETF","OPEN_END_FUND") and e["account"]!="broker":raise ValueError("unsupported custody")
    if k=="RATE_OVERLAY" and (i["manual"] or e["amount_irr"] is not None and (type(e["amount_irr"]) is not int or e["amount_irr"]<=0)):raise ValueError("overlay")
    if "quantity" in e:
        q=qty(e["quantity"])
        if not q or q>10**15 or i["integer_quantity"] and q.denominator!=1:raise ValueError("quantity")
    for f in ("cost_irr","estimate_irr","price_irr","fee_irr","amount_irr"):
        if f in e:amount(e[f],optional=f in ("cost_irr","estimate_irr","fee_irr") or k=="RATE_OVERLAY",positive=f=="price_irr" or f=="amount_irr" and k!="ESTIMATE")
    if k in ("BUY","SELL","RIGHTS_SUBSCRIPTION"):
        if i["asset_type"]=="cash":raise ValueError("use cash flow")
        if i["asset_class"]=="BANK_DEPOSIT" and e["price_irr"]!=1:raise ValueError("deposit unit is IRR")
        if k=="RIGHTS_SUBSCRIPTION" and i["asset_class"]!="EQUITY":raise ValueError("rights only equity")
        flow=e["funding"] if k!="SELL" else e["destination"]
        if flow not in ("cash","external"):raise ValueError("funding")
        if flow=="cash" and e["fee_irr"] is None:raise ValueError("cash fee required")
    if k=="OPEN":
        if (not i["manual"] and e["estimate_irr"] is not None) or (i["asset_type"] in ("cash","deposit","deposit_short","deposit_long") and (e["cost_irr"] is not None or e["estimate_irr"] is not None)):raise ValueError("opening values")
    if k in ("CONTRIBUTION","WITHDRAWAL") and i["asset_type"]!="cash":raise ValueError("cash flow instrument")
    if k in ("INCOME","EXPENSE"):
        if (e.get("destination") if k=="INCOME" else e.get("funding")) not in ("cash","external"):raise ValueError("cash destination")
    if k=="TRANSFER":
        account_compatible(i,e["to_account"])
        if "instance_id" in e:raise ValueError("explicit card transfer not supported")
        if i["asset_class"] in ("EQUITY","ETF","OPEN_END_FUND","USDT"):raise ValueError("unsupported custody transfer")
        if e["account"]==e["to_account"] or i["manual"]:raise ValueError("transfer account")
    if k in ("ESTIMATE","EXPLICIT_USER_CORRECTION") and i["asset_type"] in ("cash","deposit","deposit_short","deposit_long"):raise ValueError("use balance events")
    if k=="ESTIMATE" and not i["manual"] and not e["amount_irr"]:raise ValueError("positive manual reference")
    if k=="SPLIT":
        if not isinstance(e["action_id"],str) or e["action_id"] not in ACTIONS:raise ValueError("unverified action")
        a=ACTIONS[e["action_id"]]
        if a["instrument_id"]!=e["instrument_id"] or a["effective_date"]!=e["effective_date"]:raise ValueError("action mismatch")
    return deepcopy(e)

def active_events(events,day=None):
    """Corrections are append-only and explicit; no deletion/reversal of a VOID."""
    by={e["seq"]:e for e in events};void=set()
    for e in events:
        if e["kind"]!="VOID":continue
        target=e["target_seq"]
        if target>=e["seq"] or target not in by or target in void or by[target]["kind"]=="VOID":raise ValueError("invalid correction")
        if e["effective_date"]<by[target]["effective_date"]:raise ValueError("correction date")
        if day is None or e["effective_date"]<=day:void.add(target)
    return sorted((e for e in events if e["kind"]!="VOID" and e["seq"] not in void and (day is None or e["effective_date"]<=day)),key=lambda e:(e["effective_date"],0 if e["kind"]=="SPLIT" else 1,e["seq"]))

def replay(events,day=None):
    cards=set()
    for e in events:
        if e["kind"]=="OPEN" and e.get("instance_id"):
            if e["instance_id"] in cards:raise ValueError("immutable instance id")
            cards.add(e["instance_id"])
    lots=defaultdict(list); realized=defaultdict(int); income=defaultdict(int); expenses=defaultdict(int)
    estimates={}; meta={}; overlays={}; reservations={}; identities={}; flows=[]; movements=[]; applied=set(); opens=set(); pending=set()
    def total(key):return sum((l["remaining"] for l in lots[key]),Fraction())
    def change_cash(delta,source):
        signed(delta);key=("cash","cash","")
        if delta>0:add(key,Fraction(delta),delta,source)
        elif delta<0:consume(key,Fraction(-delta))
    def add(key,q,cost,e):
        if q<=0:raise ValueError("nonpositive lot")
        decimal(total(key)+q)
        if cost is not None:integer(cost)
        lots[key].append({"lot_seq":e["seq"],"date":e["effective_date"],"remaining":q,"cost":cost})
        lots[key].sort(key=lambda l:(l["date"],l["lot_seq"]))
    def consume(key,q):
        if q<=0 or total(key)<q:raise ValueError("insufficient holdings")
        remaining=q;parts=[]
        for l in lots[key]:
            if not remaining:break
            if not l["remaining"]:continue
            n=min(remaining,l["remaining"])
            cost=None if l["cost"] is None else l["cost"] if n==l["remaining"] else round(Fraction(l["cost"])*n/l["remaining"])
            parts.append({**l,"remaining":n,"cost":cost})
            l["remaining"]-=n
            if l["cost"] is not None:l["cost"]-=cost
            remaining-=n
        costs=[p["cost"] for p in parts]
        return parts,None if any(c is None for c in costs) else integer(sum(costs))
    def flow(e,v,kind):flows.append({"seq":e["seq"],"effective_date":e["effective_date"],"amount_irr":v,"kind":kind})
    for e in active_events(events,day):
        k=e["kind"];i=instrument(e["instrument_id"]);key=(e["instrument_id"],e["account"],e.get("instance_id",""))
        if key[2]:
            old=identities.setdefault(key[2],key)
            if old!=key:raise ValueError("instance identity collision")
        if k=="RATE_OVERLAY":
            if e["amount_irr"] is None:overlays.pop(key[0],None)
            else:overlays[key[0]]=(e["amount_irr"],e["effective_date"],e["seq"])
            continue
        if k=="DETAILS":
            if not total(key):raise ValueError("missing card")
            meta[key]=details(e["details"]);continue
        if k=="RESERVE":
            if not total(key):raise ValueError("missing source")
            a=reservation(e["allocation"])
            if a["allocation_id"] in reservations:raise ValueError("duplicate allocation")
            for _,other in reservations.values():
                if other["target_id"]==a["target_id"] and (other.get("target")!=a.get("target") or other["due_date"]!=a["due_date"]):raise ValueError("target contract mismatch")
            reservations[a["allocation_id"]]=(key,deepcopy(a));continue
        if k=="RELEASE":
            old=reservations.get(e["allocation_id"])
            if old is None or old[0]!=key:raise ValueError("allocation source")
            del reservations[e["allocation_id"]];continue
        if k=="CLEAR_ESTIMATE":
            if not total(key):raise ValueError("missing card")
            estimates.pop(key,None);continue
        q=qty(e["quantity"]) if "quantity" in e else None
        if k=="OPEN":
            if key in opens or total(key):raise ValueError("opening only once per position")
            opens.add(key)
            if "details" in e:meta[key]=details(e["details"])
            cost=int(q) if i["asset_class"] in ("CASH","BANK_DEPOSIT") else e["cost_irr"]
            add(key,q,cost,e);flow(e,None,"OPENING_BALANCE")
            if e["estimate_irr"] is not None:estimates[key]=(e["estimate_irr"],e["effective_date"],e["seq"])
        elif k in ("BUY","RIGHTS_SUBSCRIPTION"):
            if k=="BUY" and key[2] and key not in opens and not total(key):raise ValueError("open card first")
            gross=value_irr(e["quantity"],e["price_irr"]);cost=plus(gross,e["fee_irr"])
            if e["funding"]=="cash":change_cash(-cost,e)
            else:flow(e,cost,"EXTERNAL_CONTRIBUTION")
            add(key,q,cost,e)
        elif k=="SELL":
            for action_id,action in ACTIONS.items():
                if action["instrument_id"]==key[0] and action_id not in applied and e["effective_date"]>=action["effective_date"] and any(l["remaining"] and l["date"]<action["effective_date"] for l in lots[key]):raise ValueError("pending action before sale")
            pieces,cost=consume(key,q);gross=value_irr(e["quantity"],e["price_irr"])
            net=plus(gross,-e["fee_irr"] if e["fee_irr"] is not None else None)
            if net is not None and net<0:raise ValueError("fee exceeds sale")
            gain=None if cost is None or net is None else signed(net-cost)
            realized[key]=plus(realized[key],gain)
            movements.append({"seq":e["seq"],"kind":k,"instrument_id":key[0],"cost_irr":cost,"net_irr":net,"realized_irr":gain,
                              "consumptions":[{"lot_seq":p["lot_seq"],"quantity":decimal(p["remaining"]),"cost_irr":p["cost"]} for p in pieces]})
            if e["destination"]=="cash":
                if net:change_cash(net,e)
            else:flow(e,None if net is None else -net,"EXTERNAL_WITHDRAWAL")
        elif k=="CONTRIBUTION":
            change_cash(e["amount_irr"],e);flow(e,e["amount_irr"],"EXTERNAL_CONTRIBUTION")
        elif k=="WITHDRAWAL":
            change_cash(-e["amount_irr"],e);flow(e,-e["amount_irr"],"EXTERNAL_WITHDRAWAL")
        elif k=="TRANSFER":
            pieces,cost=consume(key,q)
            dest=(key[0],e["to_account"],"")
            for p in pieces:add(dest,p["remaining"],p["cost"],{"seq":p["lot_seq"],"effective_date":p["date"]})
        elif k=="INCOME":
            if not lots[key]:raise ValueError("income requires acquisition history")
            income[key]=plus(income[key],e["amount_irr"])
            if e["destination"]=="cash":change_cash(e["amount_irr"],e)
            else:flow(e,-e["amount_irr"],"INCOME_WITHDRAWN")
        elif k=="EXPENSE":
            if not total(key):raise ValueError("expense requires position")
            expenses[key]=plus(expenses[key],e["amount_irr"])
            if e["funding"]=="cash":change_cash(-e["amount_irr"],e)
            else:flow(e,e["amount_irr"],"EXTERNAL_EXPENSE_FUNDING")
        elif k=="EXPLICIT_USER_CORRECTION":
            if not total(key) or key not in estimates or estimates[key][0]!=e["old_amount_irr"]:raise ValueError("correction old value mismatch")
            estimates[key]=(e["new_amount_irr"],e["effective_date"],e["seq"])
        elif k=="ESTIMATE":
            if not total(key):raise ValueError("estimate requires position")
            estimates[key]=(e["amount_irr"],e["effective_date"],e["seq"])
        elif k=="SPLIT":
            action=ACTIONS[e["action_id"]]
            if e["action_id"] in applied:raise ValueError("duplicate action")
            found=False
            for pos,ls in lots.items():
                if pos[0]!=key[0]:continue
                for l in ls:
                    if not l["remaining"]:continue
                    found=True;l["remaining"]*=Fraction(action["numerator"],action["denominator"])
                    if l["remaining"].denominator!=1:raise ValueError("fractional share action")
                    decimal(l["remaining"])
            if not found:raise ValueError("action requires holdings")
            applied.add(e["action_id"])
    # Known fixture action not applied: earlier accounts cannot be valued on post-action quote.
    for aid,a in ACTIONS.items():
        if aid not in applied and (day is None or day>=a["effective_date"]):
            if any(k[0]==a["instrument_id"] and any(l["remaining"] and l["date"]<a["effective_date"] for l in ls) for k,ls in lots.items()):
                pending.add(a["instrument_id"])
    positions=[]
    for key in sorted(set(lots)|set(realized)|set(income)|set(expenses)):
        ls=[l for l in lots[key] if l["remaining"]];q=total(key)
        if not q and not (key in realized or key in income or key in expenses or any(k==key for k,a in reservations.values())):continue
        unknown=sum((l["remaining"] for l in ls if l["cost"] is None),Fraction())
        cost=integer(sum(l["cost"] or 0 for l in ls))
        # Estimate tied to entire recorded property quantity. Invalidate if quantity changes (no silent reuse).
        est=estimates.get(key)
        if est is not None and instrument(key[0])["asset_class"] in ("PROPERTY","VEHICLE"):
            if any((e["effective_date"],e["seq"])>(est[1],est[2]) and e["kind"] in ("BUY","SELL","RIGHTS_SUBSCRIPTION") and e["instrument_id"]==key[0] and e["account"]==key[1] and e.get("instance_id","")==key[2] for e in active_events(events,day)):
                est=None
        positions.append({"position_id":position_id(*key[:2])+(":"+key[2] if key[2] else ""),"instrument_id":key[0],"account":key[1],"instance_id":key[2] or None,"details":meta.get(key,dict(DETAIL_DEFAULTS)),"details_recorded":key in meta,"allocations":[a for k,a in reservations.values() if k==key],"quantity":decimal(q),
                          "known_cost_irr":cost,"cost_irr":None if unknown else cost,"unknown_cost_quantity":decimal(unknown),
                          "realized_irr":realized[key],"income_irr":income[key],"expenses_irr":expenses[key],
                          "estimate_irr":est[0] if est else None,"estimate_date":est[1] if est else None,"overlay":overlays.get(key[0]),
                          "corporate_action_pending":key[0] in pending,
                          "lots":[{"lot_seq":l["lot_seq"],"acquired_date":l["date"],"quantity":decimal(l["remaining"]),"cost_irr":l["cost"]} for l in ls]})
    return {"positions":positions,"cash_flows":flows,"movements":movements,"applied_actions":sorted(applied),"pending_actions":sorted(pending)}
