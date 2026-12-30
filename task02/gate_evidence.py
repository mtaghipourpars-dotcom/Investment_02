"""Offline gate calculation; never grants rights or operational acceptance.
Inputs must be independently reviewed actual evidence. No network or private data.
"""
import argparse, csv, hashlib, json
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo
from core import positive

MARKETS = {"GOLD_18K_GRAM":"per_gram_18K", "COIN_IMAMI":"per_full_imami_coin",
           "USD_FREE_MARKET":"per_USD"}
TZ = ZoneInfo("Asia/Tehran")

def instant(value):
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None or dt.utcoffset() is None: raise ValueError("timezone required")
    return dt.astimezone(timezone.utc)

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":"), allow_nan=False).encode()).hexdigest()

def assess_polls(plan, receipts, as_of):
    """Count all frozen eligible slots including failures/missing. No implied authorization."""
    cut = instant(as_of)
    slots = {}
    groups = {}
    providers = plan["providers"]
    if not isinstance(providers, dict): raise ValueError("provider mapping required")
    start = datetime.fromisoformat(plan["start_date"]).date()
    days = {start + timedelta(days=i) for i in range(7)}
    if any(type(plan[k]) is not int or plan[k]<=0 for k in ("max_age_seconds","max_poll_delay_seconds")):
        raise ValueError("positive integer polling limits required")
    frozen = instant(plan["frozen_at"])
    first = datetime.combine(start, datetime.min.time(), TZ).astimezone(timezone.utc)
    end = first + timedelta(days=7)
    if frozen >= first: raise ValueError("plan must be frozen before window")
    for s in plan["slots"]:
        due = instant(s["due_at"])
        key = (s["provider"], s["market"], due)
        if due.astimezone(TZ).date() not in days or key in slots or s["market"] not in MARKETS or s["provider"] not in providers:
            raise ValueError("invalid or duplicate planned slot")
        slots[key] = s
        groups.setdefault(key[:2], set()).add(due)
    if not slots: return {"status":"BLOCKED","reason":"no eligible schedule","plan_sha256":digest(plan),"groups":[]}
    seen = {}; invalid = []
    for r in receipts:
        key = (r["provider"], r["market"], instant(r["due_at"]))
        if key not in slots: invalid.append("unscheduled receipt"); continue
        seen.setdefault(key, []).append(r)
    results = []
    for (provider, market), dues in sorted(groups.items()):
        valid = 0; reasons = {}
        for due in sorted(dues):
            rows = seen.get((provider,market,due), [])
            reason = None
            if len(rows) != 1: reason = "missing" if not rows else "duplicate"
            else:
                r = rows[0]
                try:
                    if r["status"] != "success": raise ValueError("poll failed")
                    received, effective = instant(r["received_at"]), instant(r["effective_at"])
                    if not due <= received <= min(cut,due+timedelta(seconds=plan["max_poll_delay_seconds"])): raise ValueError("late or future")
                    if not effective <= received or received-effective > timedelta(seconds=plan["max_age_seconds"]): raise ValueError("stale or future quote")
                    if r["unit"] != MARKETS[market] or r["currency"] != "IRR" or r["rate_type"] != plan["rate_types"][market]: raise ValueError("incomparable quote")
                    positive(r["price"])
                    if r["mode"] != "OBSERVED" or digest(r["raw_payload"]) != r["raw_sha256"]: raise ValueError("missing raw integrity or non-observed")
                except (KeyError, ValueError, TypeError, ArithmeticError, OverflowError) as e:
                    reason = str(e) if isinstance(e, ValueError) else "malformed"
            if reason: reasons[reason] = reasons.get(reason,0)+1
            else: valid += 1
        p = providers[provider]
        results.append({"provider":provider,"market":market,"expected":len(dues),"valid":valid,
                        "ratio":str(Decimal(valid)/len(dues)),"threshold_met":valid*100>=95*len(dues),
                        "rights_reference_present":bool(p.get("rights_reference")),
                        "upstream_reference_present":bool(p.get("upstream_reference")),"failures":reasons})
    candidate = cut >= end and not invalid and all(r["threshold_met"] and r["rights_reference_present"] and r["upstream_reference_present"] for r in results)
    for market in MARKETS:
        eligible = {r["provider"] for r in results if r["market"]==market}
        # Distinct asserted upstreams are not independent verification.
        upstreams = {providers[p].get("upstream_id") for p in eligible} - {None,""}
        candidate &= len(eligible)>=2 and len(upstreams)>=2
    return {"status":"CANDIDATE_REVIEW_REQUIRED" if candidate else "BLOCKED","plan_sha256":digest(plan),
            "seven_days_elapsed":cut>=end,"unplanned":invalid,"groups":results,
            "notice":"Independent review of schedule eligibility, original receipts, rights and upstream independence required; not gate approval."}

def replay_vintages(rows, cut):
    """Select newest edition actually known at cut. No reconstruction of old vintages."""
    t=instant(cut); best={}; identities=set()
    for r in rows:
        known,effective=instant(r["known_at"]),instant(r["effective_at"])
        if known<effective or digest(r["payload"])!=r["sha256"]: raise ValueError("invalid vintage receipt")
        key=(r["provider"],r["market"],effective)
        identity=key+(known,)
        if identity in identities: raise ValueError("duplicate vintage identity")
        identities.add(identity)
        if known<=t and effective<=t and (key not in best or known>instant(best[key]["known_at"])):
            best[key]=r
    return [best[k] for k in sorted(best)]

BOOL_FIELDS=("eligibility_confirmed","consent_confirmed","entry_unaided_correct",
"temperature_correct_non_signal","stale_missing_estimate_correct","networth_distinction",
"flow_distinction","concentration_understood","profile_history_understood","alert_optin_cancel_understood",
"critical_unit_error","critical_privacy_error","withdrawn")
def assess_customers(rows):
    codes=set(); complete=[]; withdrawn=0
    for r in rows:
        code=r["participant_code"]
        if not code or code in codes: raise ValueError("duplicate or empty participant code")
        codes.add(code)
        if any(r[k] not in ("true","false") for k in BOOL_FIELDS): raise ValueError("invalid boolean")
        if r["withdrawn"]=="true": withdrawn+=1; continue
        if r["eligibility_confirmed"]!="true" or r["consent_confirmed"]!="true" or not all(r[k] for k in ("fixture_version","prototype_commit","observer_code")):
            raise ValueError("incomplete eligibility, consent, or references")
        sec=Decimal(r["entry_seconds"])
        if not sec.is_finite() or sec<0: raise ValueError("invalid entry duration")
        complete.append(r)
    n=len(complete)
    metrics={k:sum(r[k]=="true" for r in complete) for k in BOOL_FIELDS[2:-1]}
    metrics["entry_under_120_unaided"]=sum(r["entry_unaided_correct"]=="true" and Decimal(r["entry_seconds"])<120 for r in complete)
    candidate=(n==10 and metrics["entry_under_120_unaided"]>=8 and metrics["temperature_correct_non_signal"]>=8 and metrics["stale_missing_estimate_correct"]>=9 and not metrics["critical_unit_error"] and not metrics["critical_privacy_error"])
    return {"status":"CANDIDATE_REVIEW_REQUIRED" if candidate else "BLOCKED",
            "completed":n,"withdrawn":withdrawn,"counts":metrics,
            "notice":"The rows do not authenticate real people, consent or independent observation. Review original evidence before approval."}

if __name__=="__main__":
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest="cmd",required=True)
    s=sub.add_parser("polls"); s.add_argument("plan");s.add_argument("receipts");s.add_argument("--as-of",required=True)
    s=sub.add_parser("customers"); s.add_argument("csv")
    a=p.parse_args()
    if a.cmd=="polls": result=assess_polls(json.loads(Path(a.plan).read_text()),json.loads(Path(a.receipts).read_text()),a.as_of)
    else:
        with open(a.csv,encoding="utf-8",newline="") as f: result=assess_customers(list(csv.DictReader(f)))
    print(json.dumps(result,ensure_ascii=False,indent=2))
