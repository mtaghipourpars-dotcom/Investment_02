"""Instrument master v2: immutable, versioned fictional catalogue. No provider rights are inferred.
Reuse canonical v1 observations and the shared facade pricing/quality path.
"""
from copy import deepcopy
from functools import lru_cache
from facade import _TYPES, _asset, _rate_case, CUT, CLOSED_CUT, PRIOR
from contracts.canonical import validate_asset, MANUAL_ONLY
from market_calendar import load_calendar

VERSION = "2.0.0"
CATALOG_VERSION = "fixture-instruments-2026-01-v1"
ACCOUNTS = ("cash","broker","bank","physical","wallet")
ACCOUNT_LABELS = {"cash":"وجه نقد","broker":"کارگزاری نمونه","bank":"بانک نمونه","physical":"نگهداری شخصی","wallet":"کیف پول نمونه"}
def _item(key,t,code=None,label=None,price=None):
    a=_asset(t)
    if code:
        a.update(instrument_code=code,asset_id="IR:"+code)
    validate_asset(a)
    label=label or _TYPES[t][-1]
    cl=a["asset_class"]
    account="cash" if cl=="CASH" else "bank" if cl=="BANK_DEPOSIT" else "broker" if cl in ("EQUITY","ETF","OPEN_END_FUND") else "wallet" if cl=="USDT" else "physical"
    return {"instrument_id":key,"asset":a,"asset_type":t,"label":label,"unit":a["unit"],"asset_class":cl,
            "account":account,"manual":cl in MANUAL_ONLY,"integer_quantity":a["unit"] in ("SHARE","COIN","ITEM","IRR"),
            "price_irr":_TYPES[t][5] if price is None else price,"provider_mapping":None,"isin":None,"ins_code":None,
            "status":"SYNTHETIC_ONLY","catalog_version":CATALOG_VERSION}
# Specific identities replace the old generic security type in the new workflow.
# Legacy demo IDs never silently resolve to a real ticker.
_items=[]
for t in _TYPES:
    if t=="equity_sample":
        _items.extend([_item("stock-a",t,"FIXTURE-EQ-A","سهام نمونه آفتاب (A)",27500),
                       _item("stock-b",t,"FIXTURE-EQ-B","سهام نمونه باران (B)",41200),
                       _item("stock-split",t,"FIXTURE-EQ-S","سهام نمونه سپید (افزایش تعداد)",15000)])
    elif t.startswith(("etf_","fund_")):
        _items.extend([_item(t+"-a",t,"FIXTURE-"+t.upper()+"-A",_TYPES[t][-1]+" الف"),
                       _item(t+"-b",t,"FIXTURE-"+t.upper()+"-B",_TYPES[t][-1]+" ب",_TYPES[t][5]*13//10)])
    else:_items.append(_item(t,t))
CATALOG={i["instrument_id"]:i for i in _items}
assert len({i["asset"]["asset_id"] for i in _items})==len(_items)
INDEX={key:n+1 for n,key in enumerate(CATALOG)}
ACTIONS={"split-demo-1":{"action_id":"split-demo-1","instrument_id":"stock-split","kind":"SPLIT","effective_date":"2026-01-03","numerator":2,"denominator":1,"status":"CONFIRMED_FIXTURE"}}
def instrument(key):
    if not isinstance(key,str) or key not in CATALOG:raise ValueError("unresolved instrument")
    return CATALOG[key]
def search(q=""):
    if not isinstance(q,str) or len(q)>100:raise ValueError("query")
    q=q.strip().casefold().replace("ي","ی").replace("ك","ک")
    return [{k:deepcopy(v) for k,v in i.items() if k!="price_irr"} for i in CATALOG.values()
            if not q or q in (i["label"]+" "+i["instrument_id"]+" "+i["asset"]["instrument_code"]).casefold().replace("ي","ی").replace("ك","ک")]
def position_id(key,account):
    return "entry-"+str(INDEX[key]*10+ACCOUNTS.index(account)+1)
def _quote_case(key,quantity,state,private_rate=None,pending=False,*,prior=False):
    i=instrument(key);t=i["asset_type"];cut=PRIOR if prior else CLOSED_CUT if state=="CLOSED" else CUT
    if prior and state!="FRESH":raise ValueError("prior fixture mark requires fresh state")
    if i["manual"]:raise ValueError("manual valuation")
    actual=state
    if pending or t=="eur":actual="MISSING"
    elif state=="MANUAL" and private_rate is None:actual="MISSING"
    elif state=="CLOSED" and i["asset_class"]=="OPEN_END_FUND":actual="MISSING"
    elif state=="CLOSED" and t=="usdt":actual="FRESH"
    return _rate_case(t,quantity,actual,cut,load_calendar(),rate=private_rate if actual=="MANUAL" else i["price_irr"]*85//100 if prior else i["price_irr"],asset=i["asset"])

@lru_cache(maxsize=512)
def _shared_case(key,state,pending,prior):
    return _quote_case(key,"1",state,None,pending,prior=prior)
def quote_case(key,quantity,state,private_rate=None,pending=False,*,prior=False):
    if state=="MANUAL" and private_rate is not None:
        return _quote_case(key,quantity,state,private_rate,pending,prior=prior)
    c=deepcopy(_shared_case(key,state,pending,prior));c["quantity"]=quantity;return c

# Shared, non-personal lookup: no per-owner market copies. Cache only fixture catalog
# quotes, never private manual rates or holdings.
from qa.policy import decide
@lru_cache(maxsize=6)
def _public_quotes(state):
    rows=[]
    for key,i in CATALOG.items():
        if i["manual"]:continue
        c=quote_case(key,"1",state)
        r=decide(c);ok=c["state"] in ("FRESH","CLOSED","STALE")
        o=c["current"] if ok and r["value_irr"] is not None else None
        rows.append({**{k:o[k] if o is not None else None for k in ("source_id","rights_reference","receipt_sha256","effective_at","received_at","known_at")},"instrument_id":key,"asset_type":key,"label":i["label"],"asset_class":i["asset_class"],
                     "rate_irr":r["value_irr"] if ok else None,"status":"MISSING" if r["value_irr"] is None and c["state"] in ("FRESH","CLOSED","STALE") else c["state"],"as_of":r["as_of"] if ok else None,
                     "basis":c["price_type"],"warning":r["warning"],"customer_eligible":False})
    return rows
def public_quotes(state):return deepcopy(_public_quotes(state))
