"""Offline adaptation of Task02 actual research capture; no network, no live authorization."""
from copy import deepcopy
from datetime import datetime, timezone
from decimal import Decimal
import hashlib,json
from .adapter import DataAdapter
from .canonical import validate_asset, normalize_irr, utc, VERSION, fail

MAP={"gold-18k":("IR:GOLD18K","GOLD_18K","GRAM_18K"),
     "coin-emami":("IR:EMAMI","GOLD_COIN","COIN"),
     "usd":("IR:USD","FOREIGN_CURRENCY","USD")}
RIGHTS_REF="nerkhara-publisher-research-20261230"
def provider_time(value):
    dt=datetime.fromisoformat(value)
    dt=dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)
    return dt.isoformat().replace("+00:00","Z")
class NerkhAraResearchReplay(DataAdapter):
    def __init__(self,report):
        if report.get("attribution")!="NerkhAra — https://nerkhara.com" or report.get("terms")!="https://nerkhara.com/en/api/":fail("unexpected research evidence")
        self.rows=deepcopy(report["observations"])
    def fetch(self,asset_id,as_of):
        utc(as_of)
        found=[x for x in self.rows if x.get("id") in MAP and MAP[x["id"]][0]==asset_id and x.get("status")=="RESEARCH_VALID"]
        if len(found)>1:fail("ambiguous receipt")
        return deepcopy(found[0]) if found else None
    def record_receipt(self,receipt):
        raw=receipt["raw_json_utf8"].encode("utf-8")
        h=hashlib.sha256(raw).hexdigest()
        if h!=receipt["sha256"]:fail("raw hash mismatch")
        return h
    def normalize(self,receipt,asset,as_of):
        validate_asset(asset);utc(as_of)
        h=self.record_receipt(receipt)
        iid=receipt["id"];mapping=MAP.get(iid)
        if mapping is None or mapping!=(asset["asset_id"],asset["asset_class"],asset["unit"]):fail("asset identity mismatch")
        if iid=="coin-emami" and asset["coin_type"]!="EMAMI":fail("coin variant mismatch")
        report=json.loads(receipt["raw_json_utf8"],parse_float=Decimal)
        item=report["item"]
        if (report["api"],item["id"],item["unit"],item["stale"])!=("nerkhara/v1",iid,"IRT",False) or item["stale"] is not False:fail("wrong source payload")
        if item["method"] not in ("average","lead") or type(item["sources"]) is not int or item["sources"]<1 or item["as_of"] is not None:fail("wrong research quote semantics")
        effective=provider_time(item["updated_utc"]);published=provider_time(report["generated_utc"]);received=provider_time(receipt["received_at"])
        if not utc(effective)<=utc(published)<=utc(received)<=utc(as_of):fail("point-in-time not known")
        price=normalize_irr(str(item["price"]),"TOMAN")
        # Validate against prior report; raw is authoritative and replay remains research-only.
        if Decimal(receipt["normalized"]["price_irr"])!=price:fail("prior normalized price mismatch")
        stale=(utc(as_of)-utc(effective)).total_seconds()>900
        o={"schema_version":VERSION,"observation_id":"research:"+h[:32],"asset":deepcopy(asset),"value":price,"currency":"IRR",
           "price_type":"FREE_MARKET" if iid=="usd" else "MARKET_MID","source_id":"NERKHARA","source_revision":h,
           "receipt_sha256":h,"rights_reference":RIGHTS_REF,"mode":"HISTORICAL_RESEARCH","owner_scope":None,
           "effective_at":effective,"received_at":received,"known_at":received,"evaluated_at":as_of,"market_session":"UNKNOWN","delivery":"DELAYED",
           "freshness_status":"STALE" if stale else "FRESH","is_anomaly":False,"quality_reason":"AGE_LIMIT" if stale else None,"max_age_seconds":900}
        return self.validate(o)
