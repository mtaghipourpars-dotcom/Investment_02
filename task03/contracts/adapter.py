"""Stable provider port for explicitly authorized research or synthetic fixture.
No external connections. A declared rights reference is not a permission grant.
"""
from abc import ABC, abstractmethod
from copy import deepcopy
from .canonical import validate_observation, validate_asset, normalize_irr, hash_json, VERSION, fail, utc

class DataAdapter(ABC):
    @abstractmethod
    def fetch(self,asset_id,as_of): """Return raw receipt, exact transport metadata; no side effects on domain."""
    @abstractmethod
    def normalize(self,receipt,asset,as_of): """Map source-specific fields, units and status to canonical observation."""
    def validate(self,observation):return validate_observation(observation)
    def map_quality(self,observation):return observation["freshness_status"]
    def record_receipt(self,receipt):return hash_json(receipt)
    def read(self,asset,as_of):
        """Stable typed result; errors do not become zero or a successful quote."""
        try:
            validate_asset(asset);utc(as_of)
            receipt=self.fetch(asset["asset_id"],as_of)
        except (ValueError,TypeError,KeyError,ArithmeticError):
            return {"status":"INVALID_REQUEST","observation":None,"receipt_sha256":None,"quality":None}
        except OSError:
            return {"status":"FETCH_FAILED","observation":None,"receipt_sha256":None,"quality":None}
        if receipt is None:return {"status":"NO_RECEIPT","observation":None,"receipt_sha256":None,"quality":"MISSING"}
        try:
            digest=self.record_receipt(receipt)
            o=self.validate(self.normalize(receipt,asset,as_of))
            if o["receipt_sha256"]!=digest:fail("receipt mismatch")
            quality=self.map_quality(o)
        except (ValueError,TypeError,KeyError,ArithmeticError):
            return {"status":"INVALID_RECEIPT","observation":None,"receipt_sha256":None,"quality":"INVALID"}
        return {"status":"NORMALIZED","observation":o,"receipt_sha256":digest,"quality":quality}

class FixtureAdapter(DataAdapter):
    def __init__(self,rows):
        self.rows=deepcopy(rows)
    def fetch(self,asset_id,as_of):
        utc(as_of)
        if asset_id not in self.rows:return None
        return deepcopy(self.rows[asset_id])
    def normalize(self,receipt,asset,as_of):
        validate_asset(asset);utc(as_of)
        if not isinstance(receipt,dict) or set(receipt)!={"asset_id","raw_value","raw_currency","effective_at","received_at","known_at","price_type","revision","session"}:fail("invalid fixture receipt")
        if receipt["asset_id"]!=asset["asset_id"]:fail("identity mismatch")
        if any(utc(receipt[k])>utc(as_of) for k in ("effective_at","received_at","known_at")):fail("future receipt")
        stale=(utc(as_of)-utc(receipt["effective_at"])).total_seconds()>900
        obs={"schema_version":VERSION,"observation_id":"fixture:"+self.record_receipt(receipt)[:32],"asset":deepcopy(asset),
        "value":normalize_irr(receipt["raw_value"],receipt["raw_currency"]),"currency":"IRR","price_type":receipt["price_type"],
        "source_id":"FIXTURE","source_revision":receipt["revision"],"receipt_sha256":self.record_receipt(receipt),
        "rights_reference":None,"mode":"SYNTHETIC","owner_scope":None,"effective_at":receipt["effective_at"],
        "received_at":receipt["received_at"],"known_at":receipt["known_at"],"evaluated_at":as_of,
        "market_session":receipt["session"],"delivery":"FIXTURE","freshness_status":"STALE" if stale else "FRESH",
        "is_anomaly":False,"quality_reason":"AGE_LIMIT" if stale else None,"max_age_seconds":900}
        return self.validate(obs)

class ReceiptLedger:
    """In-memory interface reference; immutable idempotency, not a production database."""
    def __init__(self):self._records={}
    def append(self,o):
        validate_observation(o)
        # One source revision per exact identity, basis, mode and effective time.
        key=(o["source_id"],o["asset"]["asset_id"],o["price_type"],o["mode"],o["effective_at"],o["source_revision"],o["owner_scope"])
        # Freshness/evaluation are derived at a cut, not part of the immutable source edition.
        immutable={k:v for k,v in o.items() if k not in ("evaluated_at","freshness_status","quality_reason","is_anomaly","max_age_seconds")}
        digest=hash_json(immutable)
        if key in self._records:
            if self._records[key]!=digest:fail("immutable revision conflict")
            return False
        self._records[key]=digest;return True
