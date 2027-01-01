"""SOLE public entry point for Wave 1 synthetic customer slice.
Only this module imports domain implementation; browser/server are presentation adapters.
No external feeds, personal values or production feature flags.
"""
from datetime import datetime,time,timedelta
from zoneinfo import ZoneInfo
from copy import deepcopy
from functools import lru_cache
import json
from contracts.canonical import VERSION, qty, integer, utc, validate_holding
from contracts.adapter import FixtureAdapter
from qa.policy import OWNER, STATES, decide
from wave1 import summarize_portfolio
from wave2_market import TYPES as EXTRA_TYPES, nav_gap, historical_nav_gap, WAVE2_SECURITIES
from four_questions import performance_summary, risk_summary, historical_ruler
from market_calendar import load_calendar, classify, sessions_for, z, _minute

MOD="SYNTHETIC_FIXTURES_ONLY"
CUT="2026-01-05T07:30:00Z"; CLOSED_CUT="2026-01-02T10:00:00Z"; PRIOR="2025-12-01T07:30:00Z"
# Each rate is an invented QA vector, not today's market price.
_TYPES={
 "cash":("CASH","IRR","IRR",None,None,None,"وجه نقد"),
 "deposit":("BANK_DEPOSIT","DEPOSIT","IRR",None,None,None,"سپرده بانکی"),
 "gold":("GOLD_18K","GOLD18K","GRAM_18K",None,"physical_gold",180_000_000,"طلای ۱۸ عیار"),
 "coin":("GOLD_COIN","EMAMI","COIN","EMAMI","physical_gold",1_800_000_000,"سکه امامی"),
 "usd":("FOREIGN_CURRENCY","USD","USD",None,"physical_fx",1_200_000,"دلار آزاد"),
 "eur":("FOREIGN_CURRENCY","EUR","EUR",None,"physical_fx",1_400_000,"یورو آزاد"),
 "usdt":("USDT","USDT","USDT",None,"digital",1_210_000,"تتر"),
 "property":("PROPERTY","HOME","ITEM",None,None,None,"مسکن"),
 "vehicle":("VEHICLE","CAR","ITEM",None,None,None,"خودرو"),
}
_TYPES.update(EXTRA_TYPES)

def sample_entries():
    return [{"id":"dep","asset_type":"deposit","amount":"1200000000"},
            {"id":"gold","asset_type":"gold","amount":"4"},
            {"id":"usd","asset_type":"usd","amount":"300"}]

def expanded_entries():
    """Full fictional coverage with no customer information; currency is canonical IRR."""
    quantities={"gold":"4","usd":"300","eur":"50","usdt":"100","coin":"1","coin_half":"1","coin_quarter":"2","coin_bahar":"1","deposit":"1200000000","cash":"10000000","property":"25000000000","vehicle":"4500000000","deposit_short":"250000000","deposit_long":"400000000"}
    return [{"id":"demo-"+k,"asset_type":k,"amount":quantities.get(k,"100")} for k in _TYPES]

def _sample_previous():
    return [{"id":"dep","asset_type":"deposit","amount":"1100000000"},
            {"id":"gold","asset_type":"gold","amount":"4"},
            {"id":"usd","asset_type":"usd","amount":"300"}]

def _asset(t):
    cl,code,unit,coin,_,_,_=_TYPES[t]
    return {"asset_class":cl,"instrument_code":code,"asset_id":"IR:"+code,"market_id":"IR","unit":unit,"coin_type":coin}
def _basis(t,state):
    if _TYPES[t][0]=="OPEN_END_FUND":return "FUND_REDEMPTION"
    return "MARKET_CLOSE" if state=="CLOSED" else "FREE_MARKET" if t in ("usd","eur") else "MARKET_MID"

def _observation(t,price,at,cut,basis,session="OPEN",rev="r1",asset=None):
    a=_asset(t) if asset is None else asset
    raw={"asset_id":a["asset_id"],"raw_value":str(price),"raw_currency":"IRR",
         "effective_at":at,"received_at":at,"known_at":at,"price_type":basis,"revision":rev,"session":session}
    return FixtureAdapter({a["asset_id"]:raw}).normalize(raw,a,cut)

def _entry(e,state,cut):
    if type(e) is not dict or set(e)!={"id","asset_type","amount"} or not isinstance(e["asset_type"],str) or e["asset_type"] not in _TYPES:raise ValueError("ورودی نمونه نامعتبر")
    t=e["asset_type"];a=_asset(t);manual=_TYPES[t][4] is None;amount=e["amount"]
    q=qty(amount)
    if manual:
        if q.denominator!=1:raise ValueError("مبلغ ریالی صحیح لازم است")
        v=integer(q.numerator)
    else:
        if q<=0:raise ValueError("مقدار دارایی باید مثبت باشد")
        v=None
    h={"schema_version":VERSION,"holding_id":e["id"],"owner_scope":OWNER,"asset":a,
       "quantity":None if manual else amount,"manual_value_irr":v,"valuation_price_type":"MANUAL_ESTIMATE" if manual else _basis(t,state),
       "liquidity":None,"as_of":cut,"revision":1,"mode":"SYNTHETIC"}
    validate_holding(h);return h

def _rate_case(t,q,state,cut,calendar,rate=None,asset=None):
    """Build verified fixture for one instrument. Impossible market states rejected."""
    market=_TYPES[t][4];price=_TYPES[t][5] if rate is None else rate
    if market is None or state not in STATES:raise ValueError("asset/state incompatible")
    evidence=classify(calendar,market,cut)
    actual=state
    if state=="CLOSED" and _TYPES[t][0]=="OPEN_END_FUND":state="MISSING"
    if state=="CLOSED" and evidence["state"]!="CLOSED":raise ValueError("normal closure unproved")
    if state in ("FRESH","STALE","ANOMALY") and evidence["state"]!="OPEN":raise ValueError("open-session fixture required")
    if evidence["state"]=="UNKNOWN" and state!="MISSING":raise ValueError("calendar coverage unknown")
    a=_asset(t) if asset is None else asset
    basis=_basis(t,actual);now=z(utc(cut)-timedelta(minutes=5));old=z(utc(cut)-timedelta(days=2))
    c={"case_id":t+":"+state,"state":state,"asset":a,"quantity":q,"price_type":basis,
       "current":None,"last_valid":None,"manual":None,"cut":cut,"owner_scope":OWNER,"max_valuation_age_seconds":259200}
    if state=="FRESH":c["current"]=_observation(t,price,now,cut,basis,asset=a)
    elif state=="STALE":c["current"]=_observation(t,price,old,cut,basis,asset=a)
    elif state=="ANOMALY":
        o=_observation(t,price*10,now,cut,basis,rev="bad",asset=a)
        o.update(is_anomaly=True,freshness_status="DISAGREEMENT",quality_reason="UNIT_FACTOR_TEN")
        c["current"]=o;c["last_valid"]=_observation(t,price,old,cut,basis,asset=a)
    elif state=="CLOSED":
        c["current"]=_observation(t,price,evidence["last_close_at"],cut,basis,session="CLOSED",asset=a)
        c["session_evidence"]="SYNTHETIC_VERIFIED_LAST_CLOSE";c["next_expected_at"]=evidence["next_expected_at"]
    elif state=="MANUAL":
        c["manual"]={"kind":"REFERENCE_RATE","owner_scope":OWNER,"effective_at":cut,"value_irr":price}
    return c

def _history(t,current,calendar):
    tz=ZoneInfo(calendar["timezone"]);d=utc(current["effective_at"]).astimezone(tz).date();market=_TYPES[t][4]
    basis=current["price_type"];price=_TYPES[t][5];out=[]
    for i in range(90,0,-1):
        day=d-timedelta(days=i);sessions=sessions_for(calendar,market,day)
        if not sessions:continue
        start,end=sessions[-1]; minute=_minute(end) if basis=="MARKET_CLOSE" else (_minute(start)+_minute(end))//2
        moment=z(datetime.combine(day,time.min,tz)+timedelta(minutes=minute))
        # invented history: bounded deterministic trend, never a fetched observation
        p=price*(85+(i%21))//100
        out.append(_observation(t,p,moment,moment,basis,session="CLOSED" if basis=="MARKET_CLOSE" else "OPEN",rev="h"+str(i)))
    return out

def _build(entries,state,cut,calendar,prior=False):
    if type(entries) is not list or len(entries)>100:raise ValueError("حداکثر صد دارایی نمونه")
    hs=[];cases={};kinds={};exceptions={}
    for e in entries:
        t=e.get("asset_type") if isinstance(e,dict) else None
        actual=state
        if t=="usdt" and state=="CLOSED":
            actual="FRESH";exceptions[e["id"]]="تتر در این تقویم نمونه باز است؛ وضعیت بازار بسته اعمال نشد."
        if t in _TYPES and _TYPES[t][0]=="OPEN_END_FUND" and state=="CLOSED":
            actual="MISSING";exceptions[e["id"]]="نرخ ابطال تأییدشده برای دوره بسته موجود نیست؛ ارزش نامعلوم است."
        h=_entry(e,actual,cut);hs.append(h);kinds[h["holding_id"]]=t
        if _TYPES[t][4] is not None:
            rate=_TYPES[t][5]*85//100 if prior else None
            cases[h["holding_id"]]=_rate_case(t,h["quantity"],actual,cut,calendar,rate=rate)
    p=summarize_portfolio(hs,cases,cut)
    for row in p["holdings"]:
        row["asset_type"]=kinds[row["holding_id"]];row["label"]=_TYPES[row["asset_type"]][-1]
        if row["holding_id"] in exceptions:row["state_exception"]=exceptions[row["holding_id"]]
        if row["asset_class"]=="OPEN_END_FUND" and row["value_irr"] is not None:
            row["warning"]="؛ ".join(filter(None,(row.get("warning"),"ارزش ناخالص بر مبنای نرخ نمونه ابطال/برآورد؛ مبلغ خالص دریافتی و هزینه ابطال نامعلوم است.")))
            row["net_cash_proceeds_irr"]=None
    return p

def _market(state,cut,calendar,*,research=False):
    items=[]
    for t in ("gold","coin","usd"):
        c=_rate_case(t,"1",state,cut,calendar);rule=decide(c);o=c["current"]
        # Never publish a private manual reference or anomalous quote. Stale source shown with explicit status.
        v=rule["value_irr"] if state in ("FRESH","CLOSED","STALE") else None
        r=historical_ruler(o,_history(t,o,calendar),calendar,_TYPES[t][4],cut,state) if o and state in ("FRESH","CLOSED") else {"position":None,"position_label":"موقعیت تاریخی قابل تعیین نیست","sample_count":0,"expected_days":None}
        items.append({"asset_type":t,"label":_TYPES[t][-1],"rate_irr":v,"as_of":rule["as_of"] if v is not None else None,
                      "status":state,"status_label":("داده دستی فقط در پرونده شخصی" if state=="MANUAL" else "منابع ناهماهنگ؛ نرخ معیوب پنهان شد" if state=="ANOMALY" else rule["warning"]),
                      **r})
    extended=[]
    for t in (*EXTRA_TYPES,"eur","usdt"):
        if _TYPES[t][4] is None:continue
        actual="MISSING" if state=="CLOSED" and _TYPES[t][0]=="OPEN_END_FUND" else "FRESH" if state=="CLOSED" and t=="usdt" else state
        c=_rate_case(t,"1",actual,cut,calendar);rule=decide(c);o=c["current"]
        valid=actual in ("FRESH","CLOSED","STALE")
        history=historical_ruler(o,_history(t,o,calendar),calendar,_TYPES[t][4],cut,actual) if o and actual in ("FRESH","CLOSED") and (research or t not in WAVE2_SECURITIES) and t!="etf_leveraged" else {}
        gap=None
        if research and t in WAVE2_SECURITIES and _TYPES[t][0]=="ETF" and actual=="FRESH":
            nav=_observation(t,_TYPES[t][5]*100//103,o["effective_at"],cut,"NAV")
            gap=nav_gap(o,nav,cut)
            if gap is not None and t!="etf_leveraged":
                pairs=[]
                for i,past in enumerate(_history(t,o,calendar)):
                    historical_nav=_observation(t,past["value"]*100//(97+(i%7)),past["effective_at"],past["effective_at"],"NAV",rev="nav-h"+str(i))
                    pairs.append((past,historical_nav))
                gap.update(historical_nav_gap(o,nav,pairs,calendar,_TYPES[t][4],cut))
        if t in WAVE2_SECURITIES and not research:
            history={};gap=None  # Customer-facing projection fails closed for securities indicators.
        if t=="etf_leveraged":
            history={}  # No historical position pending product-specific evidence.
        if t=="eur":
            history={};valid=False;actual="MISSING"  # EUR real research rejected: never present a shared fixture as a public reference.
        extended.append({"asset_type":t,"label":_TYPES[t][-1],"rate_irr":rule["value_irr"] if valid else None,"as_of":rule["as_of"] if valid else None,"status":actual,"price_type":_basis(t,actual),"nav_gap":gap,"nav_status":"RESEARCH_ONLY" if t in WAVE2_SECURITIES and _TYPES[t][0]=="ETF" else "NOT_APPLICABLE","note":"روش نرخ‌گذاری یورو تأیید نشده است." if t=="eur" else "فقط نرخ نمونه؛ منبع واقعی تأیید نشده است.",**history})
    return {"quality_overview":_market_quality([*items,*extended]),"extended_items":extended,"status":"SAMPLE" if state in ("FRESH","CLOSED") else "UNAVAILABLE","label":"دامنه قیمت ۹۰روزه نمونه؛ هیچ داده زنده یا سیگنال خریدوفروش نیست.",
            "publication_enabled":False,"items":items}

def _market_quality(items):
    """Descriptive coverage of the existing projection; no new quote or ranking.
    Count per instrument, not by capital or price units. Never treats EUR as usable
    just because its fixture status is FRESH. Normal closure is not stale.
    """
    groups={"precious": {"gold","coin","coin_bahar","coin_half","coin_quarter"},
            "fx":{"usd","eur","usdt"},"securities":WAVE2_SECURITIES}
    result=[]
    for key,types in groups.items():
        rows=[i for i in items if i["asset_type"] in types]
        if len({i["asset_type"] for i in rows})!=len(rows):raise ValueError("duplicate market identity")
        counts={k:0 for k in ("current","closed","delayed","unavailable")}
        for i in rows:
            rate=i.get("rate_irr");status=i.get("status")
            bucket=({"FRESH":"current","CLOSED":"closed","STALE":"delayed"}.get(status,"unavailable")
                    if type(rate) is int and rate>0 and i.get("as_of") else "unavailable")
            counts[bucket]+=1
        result.append({"group":key,"total":len(rows),**counts,"public_eligible":False})
    return result

@lru_cache(maxsize=6)
def _fixture_market_projection(state,cut,calendar_json):
    # Shared synthetic observations only: no private inputs or real data.
    return _market(state,cut,json.loads(calendar_json))

def public_market(state,cut=None,calendar=None):
    if state not in STATES:raise ValueError("invalid fixture state")
    cut=cut or (CLOSED_CUT if state=="CLOSED" else CUT)
    calendar=calendar or load_calendar()
    # Full content key detects calendar changes even if the version was not bumped.
    return deepcopy(_fixture_market_projection(state,cut,json.dumps(calendar,sort_keys=True,separators=(',',':'))))

def evaluate(entries=None,state="FRESH"):
    """Read-only sandbox public operation. No hidden real-data or execution path."""
    if state not in STATES:raise ValueError("وضعیت نمونه نامعتبر")
    is_demo=entries is None
    entries=sample_entries() if entries is None else deepcopy(entries)
    cut=CLOSED_CUT if state=="CLOSED" else CUT;calendar=load_calendar()
    current=_build(entries,state,cut,calendar)
    previous=None;benchmarks=None
    # Fixed example snapshots only. New/edited user entries lack genuine history.
    if is_demo and state=="FRESH":
        previous=_build(_sample_previous(),"FRESH",PRIOR,calendar,prior=True)
        benchmarks={t:(_rate_case(t,"1","FRESH",PRIOR,calendar,rate=_TYPES[t][5]*85//100)["current"],
                       _rate_case(t,"1","FRESH",cut,calendar)["current"]) for t in ("usd","gold")}
    return {"portfolio":current,"performance":performance_summary(current,previous,benchmarks),"market":public_market(state,cut,calendar),
            "risk":risk_summary(current),"mode":MOD,"state":state,"calendar_mode":calendar["mode"],"calendar_version":calendar["calendar_version"]}
