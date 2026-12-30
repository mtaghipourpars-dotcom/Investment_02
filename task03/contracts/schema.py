"""Generate machine-readable wire schema from canonical v1 vocabulary.
JSON Schema checks shape only; canonical.py enforces relational/semantic rules.
"""
import json
from pathlib import Path
from . import canonical as c
def string(pattern=None):
    s={"type":"string"}
    if pattern:s["pattern"]=pattern
    return s
def integer(minimum=0,maximum=c.MAX_INT):return {"type":"integer","minimum":minimum,"maximum":maximum}
def null_or(s):return {"anyOf":[s,{"type":"null"}]}
def enum(values):return {"type":"string","enum":list(values)}
def obj(fields):
    return {"type":"object","properties":fields,"required":list(fields),"additionalProperties":False}
def ref(name):return {"$ref":"#/$defs/"+name}
id_=string(c.ID);ts=string(c.UTC_PATTERN);ver={"const":c.VERSION}
asset=obj({"asset_id":id_,"asset_class":enum(c.ASSET_UNITS),"unit":enum(sorted({u for units in c.ASSET_UNITS.values() for u in units})),
           "instrument_code":id_,"market_id":id_,"coin_type":null_or(enum(sorted(c.COINS)))})
observation=obj({"schema_version":ver,"observation_id":id_,"asset":ref("Asset"),"value":null_or(integer(1)),"currency":{"const":"IRR"},
 "price_type":enum(c.PRICE_TYPES),"source_id":id_,"source_revision":id_,"receipt_sha256":string(c.SHA),"rights_reference":null_or(id_),
 "mode":enum(c.MODES),"owner_scope":null_or(id_),"effective_at":ts,"received_at":ts,"known_at":ts,"evaluated_at":ts,"market_session":enum(c.SESSIONS),
 "delivery":enum(c.DELIVERY),"freshness_status":enum(c.FRESH),"is_anomaly":{"type":"boolean"},"quality_reason":null_or(id_),"max_age_seconds":null_or(integer(1,31536000))})
liquidity=obj({"basis_points":integer(0,10000),"horizon_days":integer(1,3650),"method":id_,"source_reference":id_})
holding=obj({"schema_version":ver,"holding_id":id_,"owner_scope":id_,"asset":ref("Asset"),"quantity":null_or(string(c.QTY)),
 "manual_value_irr":null_or(integer()),"valuation_price_type":enum(c.PRICE_TYPES),"liquidity":null_or(ref("Liquidity")),"as_of":ts,"revision":integer(1),"mode":enum(("SYNTHETIC","USER_ESTIMATE"))})
b64={"type":"string","pattern":"^[A-Za-z0-9+/]+={0,2}$"}
envelope=obj({"schema_version":ver,"kind":{"const":"INVESTMENT02_ENCRYPTED_VAULT"},"cipher":{"const":"AES-256-GCM"},"kdf":{"const":"PBKDF2-SHA256"},
 "kdf_iterations":integer(600000,5000000),"salt_b64":{**b64,"minLength":24,"maxLength":88},"nonce_b64":{**b64,"minLength":16,"maxLength":16},
 "ciphertext_b64":{**b64,"minLength":24,"maxLength":6666668},"created_at":ts})
def schema():
    return {"$schema":"https://json-schema.org/draft/2020-12/schema","title":"Investment_02 canonical contract v1 — sandbox", "$id":"urn:investment02:canonical:1.0.0",
     "$comment":"Shape only; semantic validation in canonical.py mandatory. No operational authorization inferred.",
     "$defs":{"Asset":asset,"MarketObservation":observation,"Liquidity":liquidity,"Holding":holding,"VaultEnvelope":envelope},
     "oneOf":[ref(n) for n in ("MarketObservation","Holding","VaultEnvelope")]}
if __name__=="__main__":
    path=Path(__file__).with_name("canonical-v1.schema.json")
    path.write_text(json.dumps(schema(),ensure_ascii=False,indent=2)+"\n")
