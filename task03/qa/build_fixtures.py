from pathlib import Path
import json
from copy import deepcopy
from contracts.adapter import FixtureAdapter
from .policy import decide
A={"asset_id":"IR:GOLD18K","asset_class":"GOLD_18K","unit":"GRAM_18K","instrument_code":"GOLD18K","market_id":"IR","coin_type":None}
CUT="2026-01-02T10:00:00Z";OLD="2026-01-01T10:00:00Z";NOW="2026-01-02T09:55:00Z"
def obs(t,pt="MARKET_MID",price="1000",session="OPEN",rev="r1"):
    raw={"asset_id":A["asset_id"],"raw_value":price,"raw_currency":"TOMAN","effective_at":t,"received_at":t,"known_at":t,"price_type":pt,"revision":rev,"session":session}
    return FixtureAdapter({A["asset_id"]:raw}).normalize(raw,A,CUT)
def row(id,state,current=None,last=None,manual=None,price_type="MARKET_MID",**extra):
    return {"case_id":id,"state":state,"asset":A,"quantity":"2","price_type":price_type,"current":current,"last_valid":last,"manual":manual,
            "cut":CUT,"owner_scope":"fixture-owner","max_valuation_age_seconds":259200,**extra}
fresh=obs(NOW);stale=obs(OLD);anomaly={**obs(NOW,price="10000",rev="bad"),"is_anomaly":True,"freshness_status":"DISAGREEMENT","quality_reason":"UNIT_FACTOR_TEN"}
missing={**fresh,"value":None,"freshness_status":"MISSING","quality_reason":"NO_QUOTE"}
rows=[row("fresh","FRESH",fresh),row("stale","STALE",stale),row("closed","CLOSED",obs(OLD,"MARKET_CLOSE",session="HOLIDAY"),price_type="MARKET_CLOSE",session_evidence="SYNTHETIC_VERIFIED_LAST_CLOSE",next_expected_at="2026-01-03T10:00:00Z"),
row("anomaly","ANOMALY",anomaly,stale),row("missing","MISSING",missing),row("manual-estimate","MANUAL",manual={"kind":"ASSET_ESTIMATE","owner_scope":"fixture-owner","effective_at":NOW,"value_irr":30000}),
row("manual-reference","MANUAL",manual={"kind":"REFERENCE_RATE","owner_scope":"fixture-owner","effective_at":NOW,"value_irr":12000})]
expected=[20000,20000,20000,20000,None,30000,24000]
# Explicit independent expected values, not generated from implementation.
pack={"version":"1.0.0-qa","mode":"SYNTHETIC_FIXTURES_ONLY","cases":[{**r,"expected_value_irr":v} for r,v in zip(rows,expected)]}
if __name__=="__main__":Path(__file__).with_name("six-state-fixtures.json").write_text(json.dumps(pack,ensure_ascii=False,indent=2)+"\n")
