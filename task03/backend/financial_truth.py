"""Wave 1 additive contracts on the existing encrypted ledger. No independent storage."""
from datetime import date
from fractions import Fraction
from contracts.canonical import integer, qty, pattern, ID, total_irr

DETAIL_DEFAULTS={"friendly_label":None,"custody_label":None,"ownership":"UNKNOWN","share_bps":None,
                 "encumbrance":"UNKNOWN","purpose":"UNKNOWN","maturity_date":None,
                 "settlement_days":None,"exit_cost_bps":None,"data_certainty":"UNKNOWN","reason_chip":None}
def details(raw):
    if type(raw) is not dict or set(raw)-set(DETAIL_DEFAULTS):raise ValueError("card details")
    d=DETAIL_DEFAULTS|raw
    for k in ("friendly_label","custody_label"):
        if d[k] is not None and (not isinstance(d[k],str) or not 1<=len(d[k])<=80 or any(ord(c)<32 for c in d[k])):raise ValueError(k)
    if d["ownership"] not in ("PERSONAL","SHARED","FIDUCIARY","UNKNOWN"):raise ValueError("ownership")
    if d["share_bps"] is not None:integer(d["share_bps"],0,10000)
    if d["ownership"]=="PERSONAL" and d["share_bps"]!=10000:raise ValueError("personal share")
    if d["ownership"]=="SHARED" and d["share_bps"] is not None and not 0<d["share_bps"]<10000:raise ValueError("shared share")
    if d["ownership"] in ("UNKNOWN","FIDUCIARY") and d["share_bps"] not in (None,0):raise ValueError("unknown share")
    if d["encumbrance"] not in ("FREE","LOCKED","UNKNOWN") or d["purpose"] not in ("INVESTABLE","CONSUMPTIVE","UNKNOWN"):raise ValueError("constraints")
    if d["data_certainty"] not in ("EXACT","APPROXIMATE","UNKNOWN"):raise ValueError("certainty")
    if d["reason_chip"] not in (None,"EMERGENCY","PURCHASING_POWER","LONG_TERM","EXPERIMENT"):raise ValueError("reason")
    if d["maturity_date"] is not None and date.fromisoformat(d["maturity_date"]).isoformat()!=d["maturity_date"]:raise ValueError("maturity")
    if d["settlement_days"] is not None:integer(d["settlement_days"],0,3650)
    if d["exit_cost_bps"] is not None:integer(d["exit_cost_bps"],0,10000)
    return d

def reservation(raw):
    required={"allocation_id","target_id","due_date","allocation_mode","amount_irr","share_bps"}
    if type(raw) is not dict or not required<=set(raw) or set(raw)-required-{"target"}:raise ValueError("allocation fields")
    if "target" in raw:target_contract(raw["target"])
    for k in ("allocation_id","target_id"):pattern(raw[k],ID,k)
    if date.fromisoformat(raw["due_date"]).isoformat()!=raw["due_date"]:raise ValueError("due date")
    if raw["allocation_mode"]=="FIXED_IRR" and raw["share_bps"] is None:integer(raw["amount_irr"],1)
    elif raw["allocation_mode"]=="SHARE_OF_ASSET" and raw["amount_irr"] is None:integer(raw["share_bps"],1,10000)
    else:raise ValueError("allocation mode")
    return raw

def target_contract(t):
    if type(t) is not dict or set(t)!={"target_kind","goal_unit","required_quantity","months","monthly_essential_expense_irr"}:raise ValueError("target fields")
    if t["target_kind"] not in ("GOAL","OBLIGATION","EMERGENCY_RESERVE") or t["goal_unit"] not in ("IRR","USD","GOLD_18K_GRAM"):raise ValueError("target unit")
    q=qty(t["required_quantity"])
    if q<=0 or q>10**15 or t["goal_unit"]=="IRR" and q.denominator!=1:raise ValueError("target quantity")
    if t["target_kind"]=="EMERGENCY_RESERVE":
        m=integer(t["months"],1,24);expense=integer(t["monthly_essential_expense_irr"],1)
        if t["goal_unit"]!="IRR" or q!=integer(m*expense):raise ValueError("emergency target")
    elif t["months"] is not None or t["monthly_essential_expense_irr"] is not None:raise ValueError("unexpected emergency fields")
    return t

def owned(value,d):
    if d["ownership"]=="FIDUCIARY":return 0
    if value is None or d["ownership"]=="UNKNOWN" or d["share_bps"] is None:return None
    return value*d["share_bps"]//10000

def allocation_projection(pos,allocs,day):
    d=pos["details"];v=owned(pos["value_irr"],d)
    # No assumption of ability to redeem early, zero fees or immediate liquidation.
    eligible=(d["encumbrance"]=="FREE" and d["purpose"]=="INVESTABLE"
              and d["ownership"] in ("PERSONAL","SHARED") and d["data_certainty"]!="UNKNOWN"
              and d["settlement_days"] is not None and d["exit_cost_bps"] is not None
              and pos["coverage"] in ("KNOWN","RECORDED"))
    ceiling=v*(10000-d["exit_cost_bps"])//10000 if eligible and v is not None else None
    fixed=total_irr(a["amount_irr"] for a in allocs if a["allocation_mode"]=="FIXED_IRR")
    shares=sum(a["share_bps"] for a in allocs if a["allocation_mode"]=="SHARE_OF_ASSET")
    if shares>10000:raise ValueError("share ceiling")
    # Round up aggregate share commitment so multiple small percentages cannot overbook.
    reserved_share=None if ceiling is None and shares else ((ceiling or 0)*shares+9999)//10000
    reserved=None if reserved_share is None else total_irr([fixed,reserved_share])
    from datetime import timedelta
    available=None
    if eligible:
        start=max(date.fromisoformat(day),date.fromisoformat(d["maturity_date"])) if d["maturity_date"] else date.fromisoformat(day)
        available=(start+timedelta(days=d["settlement_days"])).isoformat()
    end=(date.fromisoformat(day)+timedelta(days=2)).isoformat()
    mismatch=[a["allocation_id"] for a in allocs if available is None or available>a["due_date"] or
              (a.get("target",{}).get("target_kind")=="EMERGENCY_RESERVE" and (available>end or d["data_certainty"]!="EXACT"))]
    return {"owned_value_irr":v,"net_exit_value_irr":ceiling,"available_date":available,
            "reserved_fixed_irr":fixed,"reserved_share_bps":shares,"reserved_irr":reserved,
            "free_irr":None if ceiling is None or reserved is None else max(0,ceiling-reserved),
            "shortfall_irr":None if ceiling is None or reserved is None else max(0,reserved-ceiling),
            "timing_uncovered":mismatch,"allocations":allocs,"actual_bank_hold":False}

def dual_ring(positions):
    # Exposure ≠ probability of loss. Do not equate locked with safe.
    total=0;free=0;eq=0;free_eq=0;locked=0;unknown=0;free_unknown=0
    for p in positions:
        if qty(p["quantity"])==0:continue
        d=p["details"];e=p["envelope"];v=e["owned_value_irr"]
        if v is None:unknown+=1;free_unknown+=1;continue
        total=total_irr([total,v])
        equity=p["asset_type"] in ("equity_sample","etf_equity","etf_leveraged","fund_equity")
        if equity:eq=total_irr([eq,v])
        if d["encumbrance"]=="LOCKED":locked=total_irr([locked,v])
        if e["free_irr"] is None:
            if d["ownership"]!="FIDUCIARY" and d["encumbrance"]!="LOCKED" and d["purpose"]!="CONSUMPTIVE":free_unknown+=1
        else:
            free=total_irr([free,e["free_irr"]])
            if equity:free_eq=total_irr([free_eq,e["free_irr"]])
    return {"known_owned_irr":total if total or not unknown else None,"unknown_owned_count":unknown,
            "known_free_irr":free if free or not free_unknown else None,"unknown_free_count":free_unknown,
            "known_locked_irr":locked,"equity_exposure_bps":round(Fraction(eq*10000,total)) if total else None,
            "free_equity_exposure_bps":round(Fraction(free_eq*10000,free)) if free else None,
            "basis":"KNOWN_VALUES_ONLY","loss_probability":None}
