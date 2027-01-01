"""One backend-owned projection; no recommendation or executable allocation."""
from contracts.canonical import qty,total_irr,MAX_INT
from fractions import Fraction
REASONS={"FRESH":"نرخ بازار نمونه","CLOSED":"بازار بسته است؛ آخرین نرخ جلسه","STALE":"نرخ با تأخیر","ANOMALY":"ناهماهنگی نرخ؛ فقط آخرین نرخ معتبر","MISSING":"نرخ نامعلوم؛ نه صفر","MANUAL":"مبنای محاسبه: نرخ دستی خصوصی","RECORDED":"مبلغ ثبت‌شده","CLOSED_POSITION":"دارایی تسویه‌شده"}
def snapshot(result):
    s=result["summary"];cards=[];targets={}
    for p in result["positions"]:
        e=p["envelope"];q=p["quote"] or {};status=p["status"]
        cards.append({"position_id":p["position_id"],"instrument_id":p["instrument_id"],"effective_price":{"status":status,"coverage":p["coverage"],"value_irr":p["value_irr"],"rate_irr":q.get("value"),"basis":q.get("price_type",q.get("tier","RECORDED" if status=="RECORDED" else None)),"source_id":q.get("source_id"),"as_of":p["as_of"],"reason_fa":REASONS.get(status,"وضعیت نیازمند بررسی")},"envelope":e})
        for a in e["allocations"]:
            t=a.get("target")
            if t is None:continue
            row=targets.setdefault(a["target_id"],{"target_id":a["target_id"],"due_date":a["due_date"],**t,"reserved_known_irr":0,"coverage_complete":True})
            # Never attribute oversubscribed or late cash to multiple targets.
            if e["shortfall_irr"]!=0 or a["allocation_id"] in e["timing_uncovered"]:row["coverage_complete"]=False;continue
            n=a["amount_irr"] if a["allocation_mode"]=="FIXED_IRR" else e["net_exit_value_irr"]*a["share_bps"]//10000
            row["reserved_known_irr"]=total_irr([row["reserved_known_irr"],n])
    for t in targets.values():
        unit=t["goal_unit"];rate=1 if unit=="IRR" else next((m["rate_irr"] for m in s["market"]["items"] if m["asset_type"]==("usd" if unit=="USD" else "gold") and m["status"] in ("FRESH","CLOSED") and m["rate_irr"]),None)
        t["reference_rate_irr"]=rate
        required=round(qty(t["required_quantity"])*rate) if rate else None
        t["required_irr_at_cut"]=required if required is not None and required<=MAX_INT else None
        t["gap_irr"]=max(0,t["required_irr_at_cut"]-t["reserved_known_irr"]) if t["coverage_complete"] and t["required_irr_at_cut"] is not None else None
    return {"schema_version":"1.0.0","mode":"SYNTHETIC_FIXTURES_ONLY","revision":result["revision"],"as_of":s["portfolio"]["as_of"],"cards":cards,"targets":list(targets.values()),"dual_ring_risk":s["risk"]["dual_ring"],"live_state":"BLOCKED_BY_GATE","actual_bank_hold":False}
