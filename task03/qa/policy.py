"""Sandbox shared six-state contract. NOT a production pricing or calendar policy."""
from contracts.canonical import validate_observation, utc, value_irr, comparable, integer
from copy import deepcopy
STATES=("FRESH","STALE","CLOSED","ANOMALY","MISSING","MANUAL")
OWNER="fixture-owner"
def decide(case):
    """Explicit fixture evidence; never infer rights, trading calendar or approved quote from data."""
    if case.get("state") not in STATES:raise ValueError("unknown state")
    state=case["state"]; current=case.get("current");last=case.get("last_valid");manual=case.get("manual");cut=utc(case["cut"])
    asset=case["asset"];quantity=case["quantity"];basis=case["price_type"]
    def valid(o):
        if o is None:return False
        validate_observation(o)
        return (o["mode"]=="SYNTHETIC" and o["asset"]==asset and o["price_type"]==basis and not o["is_anomaly"] and o["value"] is not None and o["freshness_status"] in ("FRESH","STALE") and utc(o["known_at"])<=cut and utc(o["evaluated_at"])<=cut)
    def age(o):return int((cut-utc(o["effective_at"])).total_seconds())
    bound=integer(case["max_valuation_age_seconds"],1)
    result={"case_id":case["case_id"],"state":state,"value_irr":None,"basis":None,"as_of":None,"market_history":"DISABLED","coverage":"UNKNOWN","warning":None,"last_verified":None}
    if state=="MANUAL":
        if not manual or manual.get("owner_scope")!=OWNER or case.get("owner_scope")!=OWNER or manual.get("kind") not in ("ASSET_ESTIMATE","REFERENCE_RATE"):raise ValueError("manual scope/kind")
        integer(manual["value_irr"]); at=utc(manual["effective_at"])
        if at>cut:raise ValueError("future estimate")
        if manual["kind"]=="REFERENCE_RATE" and manual["value_irr"]<=0:raise ValueError("positive manual rate")
        result.update(value_irr=manual["value_irr"] if manual["kind"]=="ASSET_ESTIMATE" else value_irr(quantity,manual["value_irr"]),
                      basis=manual["kind"],as_of=manual["effective_at"],coverage="ESTIMATE",warning="مبنای محاسبه: نرخ دستی" if manual["kind"]=="REFERENCE_RATE" else "ارزش تخمینی ثبت دستی")
        return result
    if manual is not None:raise ValueError("manual data cannot enter market policy")
    # Market closed is based on explicit session receipt, not weekday guessing.
    if state=="CLOSED":
        if current is None or not valid(current) or current["market_session"] not in ("CLOSED","HOLIDAY") or current["price_type"]!="MARKET_CLOSE":raise ValueError("closed session evidence")
        if case.get("session_evidence")!="SYNTHETIC_VERIFIED_LAST_CLOSE" or utc(case["next_expected_at"])<=cut:raise ValueError("session overdue or unverified")
        result.update(value_irr=value_irr(quantity,current["value"]),basis="LAST_SESSION_CLOSE",as_of=current["effective_at"],coverage="KNOWN",market_history="SESSION_CLOSE_ONLY")
        return result
    if state=="FRESH":
        if not valid(current) or current["freshness_status"]!="FRESH" or age(current)>current["max_age_seconds"]:raise ValueError("fresh status inconsistent")
        result.update(value_irr=value_irr(quantity,current["value"]),basis="CURRENT",as_of=current["effective_at"],coverage="KNOWN",market_history="QUALIFIED_FIXTURE")
        return result
    if state=="STALE":
        if not valid(current) or age(current)<=current["max_age_seconds"]:raise ValueError("stale status inconsistent")
        selected=current
    elif state=="ANOMALY":
        validate_observation(current)
        if current["asset"]!=asset or current["price_type"]!=basis or current["mode"]!="SYNTHETIC" or utc(current["known_at"])>cut or utc(current["evaluated_at"])>cut or not(current["is_anomaly"] or current["freshness_status"]=="DISAGREEMENT"):raise ValueError("quarantine evidence")
        selected=last if valid(last) and comparable(current,last) and utc(last["effective_at"])<utc(current["effective_at"]) else None
    else:
        if current is not None:
            validate_observation(current)
            if current["asset"]!=asset or current["price_type"]!=basis or current["freshness_status"]!="MISSING":raise ValueError("missing fixture")
        selected=None
    if selected:
        result["last_verified"]={"effective_at":selected["effective_at"],"price_irr":selected["value"]}
        # The private projection retains the last verified value as an estimate; the
        # feed/history has a separate time bound. No claim of a current market rate.
        beyond=age(selected)>bound
        result.update(value_irr=value_irr(quantity,selected["value"]),basis="LAST_VERIFIED",as_of=selected["effective_at"],coverage="STALE_ESTIMATE",market_history="STALE_LABEL_ONLY" if state=="STALE" and not beyond else "DISABLED")
        result["warning"]="نرخ آخرین ثبت معتبر؛ ارزش برآوردی است" if state=="STALE" else "ناهماهنگی منابع؛ نیازمند احتیاط؛ نرخ معیوب قرنطینه شد"
        if beyond:result.update(value_irr=None,coverage="UNKNOWN",basis=None,market_history="DISABLED",warning="آخرین نرخ معتبر بسیار قدیمی است و فقط سابقه است؛ ارزش امروز نامعلوم")
    else:result["warning"]="ارزش مشخص نیست؛ صفر نیست"
    return result
