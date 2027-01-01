"""Instrument-aware valuation, personal P&L, and qualified market reference projections."""
from datetime import datetime,time
from zoneinfo import ZoneInfo
from fractions import Fraction
from facade import CUT,CLOSED_CUT,PRIOR,public_market
from contracts.canonical import VERSION as CANONICAL,qty,integer,utc
from qa.policy import OWNER,decide
from wave1 import summarize_portfolio
from four_questions import risk_summary
from .investment_ledger import replay,plus,signed
from .instrument_master import instrument,quote_case,CATALOG_VERSION,VERSION,ACCOUNT_LABELS,ACTIONS
from market_calendar import z
from .financial_truth import allocation_projection,dual_ring

from .wave1_snapshot import snapshot
POLICY="ledger-fifo-v2.2.0-wave1"
def trade_day(cut):return utc(cut).astimezone(ZoneInfo("Asia/Tehran")).date().isoformat()
def day_utc(day):return z(datetime.combine(datetime.fromisoformat(day).date(),time.min,ZoneInfo("Asia/Tehran")))

def _project(events,state="FRESH",*,prior=False):
    cut=PRIOR if prior else CLOSED_CUT if state=="CLOSED" else CUT
    ledger=replay(events,trade_day(cut))
    hs=[];cases={};missing=[];line={};positions=ledger["positions"]
    if len(positions)>100:raise ValueError("position limit")
    for pos in positions:
        i=instrument(pos["instrument_id"]);hid=pos["position_id"];a=i["asset"];q=qty(pos["quantity"])
        if not q:continue
        h={"schema_version":CANONICAL,"holding_id":hid,"owner_scope":OWNER,"asset":a,
           "quantity":None if i["manual"] else pos["quantity"],"manual_value_irr":None,
           "valuation_price_type":"MANUAL_ESTIMATE","liquidity":None,"as_of":cut,"revision":1,"mode":"SYNTHETIC"}
        if i["manual"]:
            value=int(q) if i["asset_class"] in ("CASH","BANK_DEPOSIT") else pos["estimate_irr"]
            if value is None:
                missing.append({"holding_id":hid,"asset":a});continue
            h["manual_value_irr"]=integer(value)
            if pos["estimate_date"]:h["as_of"]=day_utc(pos["estimate_date"])
        else:
            pending=pos["corporate_action_pending"] or prior and any(a["instrument_id"]==i["instrument_id"] for a in ACTIONS.values())
            private=(pos["estimate_irr"],pos["estimate_date"],"CARD_OVERRIDE") if pos["estimate_irr"] is not None else (pos["overlay"][0],pos["overlay"][1],"PRIVATE_INSTRUMENT_OVERLAY") if pos["overlay"] else None
            # One selected card or instrument, not a global manual mode. Quarantine
            # unresolved corporate actions even if a private price was supplied.
            base_state="FRESH" if state=="MANUAL" else state
            c=quote_case(i["instrument_id"],pos["quantity"],base_state,None,pending,prior=prior)
            if private and not pending:
                c.update(state="MANUAL",current=None,last_valid=None,manual={"kind":"REFERENCE_RATE","owner_scope":OWNER,"effective_at":day_utc(private[1]),"value_irr":private[0]})
            
            h["valuation_price_type"]=c["price_type"];cases[hid]=c
            result=decide(c);o=c["last_valid"] if c["state"]=="ANOMALY" else c["current"]
            if result["value_irr"] is not None and o is not None:
                line[hid]={k:o[k] for k in ("observation_id","source_id","receipt_sha256","effective_at","known_at","price_type","value","rights_reference")}
            elif result["value_irr"] is not None and c["manual"] is not None:
                line[hid]={"observation_id":None,"source_id":"PRIVATE_MANUAL","value":c["manual"]["value_irr"],"effective_at":c["manual"]["effective_at"],"tier":private[2]}
        hs.append(h)
    p=summarize_portfolio(hs,cases,cut,missing_manual=missing)
    mapping={x["holding_id"]:x for x in p["holdings"]}
    realized=0;unrealized=0;income=0;expenses=0;known_cost=0;known_gain_count=0;unknown_gain_count=0
    for pos in positions:
        i=instrument(pos["instrument_id"]);hid=pos["position_id"];h=mapping.get(hid)
        pos.update(label=pos["details"]["friendly_label"] or i["label"],asset_type=i["asset_type"],asset_class=i["asset_class"],unit=i["unit"],account_label=ACCOUNT_LABELS[pos["account"]])
        if h:
            h.update(label=i["label"],asset_type=i["asset_type"],instrument_id=i["instrument_id"],account=pos["account"])
            pos.update(value_irr=h["value_irr"],status=h["status"],coverage=h["coverage"],quote=line.get(hid),as_of=h["as_of"])
        else:pos.update(value_irr=0,status="CLOSED_POSITION",coverage="KNOWN",quote=None,as_of=cut)
        cost=pos["cost_irr"];value=pos["value_irr"]
        # Estimates are explicitly marked. Unqualified corporate transformations block gain.
        u=None if cost is None or value is None or pos["corporate_action_pending"] else signed(value-cost)
        r=None if pos["corporate_action_pending"] else pos["realized_irr"]
        pos.update(unrealized_irr=u,realized_irr=r,unrealized_return_bps=None if u is None or not cost else signed(round(Fraction(u*10000,cost))))
        pos["economic_gain_irr"]=plus(plus(plus(r,u),pos["income_irr"]),-pos["expenses_irr"])
        # Not a tax calculation; no guarantee of executable sale proceeds.
        pos["gain_quality"]="UNKNOWN" if pos["economic_gain_irr"] is None else "ESTIMATE" if pos["coverage"] in ("ESTIMATE","STALE_ESTIMATE") or pos["details"]["data_certainty"]=="APPROXIMATE" else "RECORDED_FIXTURE"
        pos["envelope"]=allocation_projection(pos,pos["allocations"],trade_day(cut))
        known_cost=integer(known_cost+pos["known_cost_irr"])
        realized=plus(realized,r);unrealized=plus(unrealized,u);income=plus(income,pos["income_irr"]);expenses=plus(expenses,pos["expenses_irr"])
        if pos["economic_gain_irr"] is None:unknown_gain_count+=1
        else:known_gain_count+=1
    gain=plus(plus(plus(realized,unrealized),income),None if expenses is None else -expenses)
    market=public_market("FRESH" if state=="MANUAL" else state,cut) if not prior else public_market("FRESH",CUT)
    # Benchmark current equivalents: never imply relative period performance without
    # sufficient independent same-time historical marks & external cash flows.
    comps=[]
    for key,label in (("usd","معادل دلار آزاد"),("gold","معادل گرم طلای ۱۸ عیار")):
        m=next((x for x in market["items"] if x["asset_type"]==key),None)
        v=p["total_value_known_irr"]
        eligible=m and m["status"] in ("FRESH","CLOSED") and m["rate_irr"] and v is not None and p["holding_coverage"]["valued"]==p["holding_coverage"]["total"]
        current=round(Fraction(v*1000000,m["rate_irr"])) if eligible else None
        comps.append({"asset_type":key,"label":label,"current_units_scaled":current if current is None or current<=2**53-1 else None,"scale":1000000,"comparison_status":"PERIOD_HISTORY_REQUIRED"})
    if not positions:gain=realized=unrealized=None
    perf={"status":"LEDGER","label":"سود و زیان ثبت‌شده و ارزش روز نمونه؛ بازده دوره‌ای کل نیازمند تاریخچه ارزش‌گذاری و جریان‌های وجه است.",
          "realized_irr":realized,"unrealized_irr":unrealized,"income_irr":income,"expense_irr":expenses,"economic_gain_irr":gain,
          "known_cost_irr":known_cost,"gain_known_count":known_gain_count,"gain_unknown_count":unknown_gain_count,
          "return_percent":None,"time_weighted_return":None,"money_weighted_return":None,"reason":"QUALIFIED_PERIOD_MARKS_REQUIRED",
          "value_change_irr":None,"start_irr":None,"end_irr":p["total_value_known_irr"],"start_at":None,"end_at":cut,"comparators":comps}
    # Reuse risk and fit projections; they consume the instrument-specific value/quantity
    # and keep any future personalized allocation behind the existing gate.
    summary={"mode":"SYNTHETIC_FIXTURES_ONLY","state":state,"portfolio":p,"market":market,"performance":perf,"risk":risk_summary(p)}
    summary["risk"]["dual_ring"]=dual_ring(positions)
    for h in p["holdings"]:
        pos=next(x for x in positions if x["position_id"]==h["holding_id"])
        if pos["details_recorded"] or pos["allocations"]:
            h["financial_truth"]={"details":pos["details"],"envelope":pos["envelope"]}
    return {"schema_version":VERSION,"catalog_version":CATALOG_VERSION,"policy_version":POLICY,"revision":len(events),
            "effective_date":trade_day(cut),"positions":positions,"cash_flows":ledger["cash_flows"],"movements":ledger["movements"],
            "pending_actions":ledger["pending_actions"],"applied_actions":ledger["applied_actions"],"summary":summary}

def project(events,state="FRESH"):
    result=_project(events,state)
    if state!="FRESH":
        result["wave1_view_snapshot"]=snapshot(result);return result
    pf=result["summary"]["performance"]
    past=_project(events,"FRESH",prior=True)
    curr=result["summary"]["portfolio"];prev=past["summary"]["portfolio"]
    def complete(p):
        c=p["holding_coverage"]
        return c["valued"]==c["total"] and not any(c["by_status"][k] for k in ("UNKNOWN","ESTIMATE","STALE_ESTIMATE"))
    a,b=prev["total_value_known_irr"],curr["total_value_known_irr"]
    after=[f for f in result["cash_flows"] if f["effective_date"]>trade_day(PRIOR)]
    # An opening inventory is not a recorded cash flow. No false return.
    if complete(prev) and complete(curr) and a is not None and a>0 and b is not None and all(f["amount_irr"] is not None for f in after):
        net=signed(sum(f["amount_irr"] for f in after));delta=signed(b-a-net)
        pf.update(start_irr=a,end_irr=b,start_at=PRIOR,end_at=CUT,value_change_irr=signed(b-a),net_external_flow_irr=net,flow_adjusted_change_irr=delta)
        if not after:
            pf.update(time_weighted_return_bps=signed(round(Fraction((b-a)*10000,a))),reason="TWO_QUALIFIED_FIXTURE_MARKS_NO_EXTERNAL_FLOWS")
            for comp in pf["comparators"]:
                key=comp["asset_type"];old=quote_case(key,"1","FRESH",prior=True)["current"];new=quote_case(key,"1","FRESH")["current"]
                if old and new and old["price_type"]==new["price_type"]:
                    comp.update(relative_return_bps=signed(round((Fraction(b*old["value"],a*new["value"])-1)*10000)),comparison_status="NO_EXTERNAL_FLOWS_FIXTURE")
        else:pf["reason"]="INTERMEDIATE_MARKS_REQUIRED_FOR_TWR"
    for pos in result["positions"]:
        i=instrument(pos["instrument_id"]);pos["market_price_change_bps"]=None
        if i["manual"] or pos["quote"] is None or pos["coverage"]!="KNOWN" or any(a["instrument_id"]==i["instrument_id"] for a in ACTIONS.values()):continue
        old=quote_case(i["instrument_id"],"1","FRESH",prior=True)["current"]
        q=pos["quote"]
        if old is not None and old["price_type"]==q["price_type"]:
            pos["market_price_change_bps"]=signed(round((Fraction(q["value"],old["value"])-1)*10000))
    result["wave1_view_snapshot"]=snapshot(result)
    return result
