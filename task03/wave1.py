"""Wave 1 portfolio projection — SYNTHETIC internal sandbox, not customer-facing.
No network, persistence, execution, recommendation or market history publication.
All monetary amounts are integer IRR; unknown valuations are null, not zero.
"""
from contracts.canonical import VERSION, MANUAL_ONLY, validate_asset, validate_holding, validate_observation, utc, total_irr
from qa.policy import OWNER, decide
from qa.precision import shares

WAVE1_CLASSES = frozenset({"CASH", "BANK_DEPOSIT", "GOLD_18K", "GOLD_COIN",
    "FOREIGN_CURRENCY", "USDT", "PROPERTY", "VEHICLE"})
LABELS = {
    "FRESH": "نرخ تازه (داده نمونه)",
    "STALE": "آخرین نرخ معتبر؛ به‌روزرسانی با تأخیر",
    "CLOSED": "بازار بسته؛ نرخ پایان جلسه",
    "ANOMALY": "ناهماهنگی نرخ؛ ارزش نیازمند احتیاط",
    "MISSING": "ارزش نامعلوم؛ نه صفر",
    "MANUAL": "ارزش یا نرخ ثبت دستی",
    "RECORDED": "موجودی ثبت‌شده؛ تأیید بانکی نشده",
}
def _manual_case(h, cut):
    return {"case_id": h["holding_id"], "state": "MANUAL", "asset": h["asset"],
      "quantity": "1", "price_type": "MANUAL_ESTIMATE", "current": None,
      "last_valid": None, "cut": cut, "owner_scope": OWNER,
      "max_valuation_age_seconds": 1,
      "manual": {"kind":"ASSET_ESTIMATE", "owner_scope":OWNER,
        "effective_at":h["as_of"], "value_irr":h["manual_value_irr"]}}

def _case_for(h, case, cut):
    if case is None:
        return {"case_id": h["holding_id"], "state": "MISSING",
            "asset": h["asset"], "quantity": h["quantity"],
            "price_type": h["valuation_price_type"], "cut": cut,
            "owner_scope": OWNER, "max_valuation_age_seconds": 1,
            "current":None, "last_valid":None, "manual":None}
    if type(case) is not dict:
        raise ValueError("case shape")
    if (case.get("asset") != h["asset"] or case.get("quantity") != h["quantity"] or
        case.get("price_type") != h["valuation_price_type"] or
        case.get("owner_scope") != OWNER or utc(case.get("cut")) != utc(cut)):
        raise ValueError("holding/valuation mismatch")
    # Reject all non-synthetic or private observations, even if the state ignores them.
    for key in ("current", "last_valid"):
        obs = case.get(key)
        if obs is not None:
            validate_observation(obs)
            if (obs["mode"] != "SYNTHETIC" or obs["asset"] != h["asset"] or
                obs["price_type"] != h["valuation_price_type"] or
                utc(obs["known_at"]) > utc(cut) or utc(obs["evaluated_at"]) > utc(cut)):
                raise ValueError("observation scope/basis/cut")
    if case.get("state") == "MANUAL":
        if ((case.get("manual") or {}).get("kind") != "REFERENCE_RATE" or
            case.get("current") is not None or case.get("last_valid") is not None):
            raise ValueError("manual reference must be isolated")
    return case

def _summarize(holdings, cases, cut, owner_scope, allowed_classes, missing_manual=()):
    """Cases keyed by holding_id; per-asset allocation groups holding values.
    No balance inferred from absent data; total_value_known_irr is never net worth.
    """
    now = utc(cut)
    if owner_scope != OWNER or type(holdings) is not list or type(cases) is not dict:
        raise ValueError("fixture-only owner and inputs")
    rows=[]; seen=set(); assets={}
    for h in holdings:
        validate_holding(h)
        hid=h["holding_id"]; a=validate_asset(h["asset"]); aid=a["asset_id"]; cl=a["asset_class"]
        if (h["mode"] != "SYNTHETIC" or h["owner_scope"] != OWNER or
            utc(h["as_of"]) > now or cl not in allowed_classes or hid in seen):
            raise ValueError("scope, unsupported class, future or duplicate holding")
        seen.add(hid)
        if cl in MANUAL_ONLY:
            if hid in cases:
                raise ValueError("manual asset cannot use market case")
            result=decide(_manual_case(h, cut))
            if cl in {"CASH", "BANK_DEPOSIT"}:
                result.update(coverage="RECORDED", basis="RECORDED_BALANCE",
                              state="RECORDED", warning=LABELS["RECORDED"])
        else:
            if h["quantity"] is None:
                raise ValueError("market asset requires quantity; use scoped manual rate")
            result=decide(_case_for(h,cases.get(hid),cut))
        amount=result["value_irr"]
        row={"holding_id":hid,"asset_id":aid,"asset_class":cl,"value_irr":amount,
             "unit":a["unit"],"quantity":h["quantity"],"as_of":result["as_of"],
             "status":result["state"],"status_label":LABELS[result["state"]],
             "coverage":result["coverage"],"valuation_basis":result["basis"],
             "warning":result["warning"],"market_history":result["market_history"],"last_verified":result["last_verified"]}
        if amount is None:
            row["unknown_label"]=LABELS["MISSING"]
        rows.append(row)
        group=assets.setdefault(aid,{"asset":a,"values":[],"holding_count":0,"valued_count":0})
        if group["asset"] != a:
            raise ValueError("inconsistent asset identity")
        group["holding_count"]+=1
        if amount is not None:
            group["valued_count"]+=1
            group["values"].append(amount)
    if set(cases) - seen:
        raise ValueError("case without holding")
    # New ledger may know ownership without knowing the private estimate. Never
    # fabricate a zero/manual holding to pass the frozen v1 exactly-one contract.
    for missing in missing_manual:
        if set(missing)!={"holding_id","asset"}:raise ValueError("missing manual shape")
        hid=missing["holding_id"];a=validate_asset(missing["asset"]);aid=a["asset_id"]
        if hid in seen or a["asset_class"] not in {"PROPERTY","VEHICLE"}:raise ValueError("missing manual scope")
        seen.add(hid)
        rows.append({"holding_id":hid,"asset_id":aid,"asset_class":a["asset_class"],"value_irr":None,"unit":a["unit"],"quantity":None,
          "as_of":None,"status":"MISSING","status_label":LABELS["MISSING"],"coverage":"UNKNOWN","valuation_basis":None,
          "warning":"برآورد شخصی هنوز ثبت نشده است","market_history":"DISABLED","last_verified":None,"unknown_label":LABELS["MISSING"]})
        group=assets.setdefault(aid,{"asset":a,"values":[],"holding_count":0,"valued_count":0})
        if group["asset"]!=a:raise ValueError("inconsistent asset identity")
        group["holding_count"]+=1
    vals={aid:total_irr(g["values"]) if g["valued_count"] else None for aid,g in assets.items()}
    allocation=shares(vals)
    groups=[]
    for aid,g in sorted(assets.items()):
        groups.append({"asset_id":aid,"known_value_irr":vals[aid],
            "holding_count":g["holding_count"],"valued_count":g["valued_count"],
            "partial":g["valued_count"]!=g["holding_count"],
            "share": (allocation["shares"] or {}).get(aid)})
    by_coverage={key:0 for key in ("KNOWN","RECORDED","ESTIMATE","STALE_ESTIMATE","UNKNOWN")}
    for row in rows:
        by_coverage[row["coverage"]]+=1
    valued_count=sum(row["value_irr"] is not None for row in rows)
    return {"schema_version":VERSION,"mode":"SYNTHETIC_FIXTURES_ONLY","as_of":cut,
        "total_value_known_irr":allocation["known_total"] if valued_count else None,
        "holdings":sorted(rows,key=lambda x:x["holding_id"]),"asset_allocation":groups,
        "holding_coverage":{"valued":valued_count,"total":len(rows),"by_status":by_coverage},
        "allocation_available":allocation["shares"] is not None,
        "allocation_empty_label":allocation.get("empty_label"),
        "coverage_warning":"جمع فقط بر مبنای دارایی‌های دارای ارزش معلوم است"
        if valued_count<len(rows) else None,
        "estimate_warning":"جمع شامل مبالغ برآوردی است"
        if by_coverage["ESTIMATE"] or by_coverage["STALE_ESTIMATE"] else None,
        "market_history_publication_enabled":False}


def summarize_wave1(holdings, cases, cut, owner_scope=OWNER):
    return _summarize(holdings,cases,cut,owner_scope,WAVE1_CLASSES)

def summarize_portfolio(holdings,cases,cut,owner_scope=OWNER,*,missing_manual=()):
    """Same hardened projection, expanded fixture classes only."""
    return _summarize(holdings,cases,cut,owner_scope,WAVE1_CLASSES | {"EQUITY","ETF","OPEN_END_FUND"},missing_manual)
