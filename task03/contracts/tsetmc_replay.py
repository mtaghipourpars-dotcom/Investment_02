"""IMP01/R02: read-only TSETMC05 API contract replay; strictly fictional.
No external URL, upstream call, credential, storage, or customer data. A successful
normalization is not qualification; no route from this module to customer pricing.
"""
from copy import deepcopy
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import hashlib
import json
from .adapter import DataAdapter
from .canonical import (VERSION, fields, fail, utc, integer, pattern, SHA,
                        validate_asset, normalize_irr)

PIN = "ae331a83b0d9d3c3eeea048e4d3f1045208bda97"
SOURCE = "TSETMC05_REPLAY"
# Synthetic identity only; no real insCode or inferred instrument type.
BINDINGS = {"IR:DEMO-EQUITY": ("99000000000000001", "EQUITY", "SHARE"),
            "IR:DEMO-ETF-GOLD": ("99000000000000002", "ETF", "FUND_UNIT")}
# Explicit paired dates for this fixture pack only; not an official calendar.
DATE_PAIRS = {"20260105": "1404-10-15", "20260104": "1404-10-14"}
ENDPOINT = "closing_info"
ROW_FIELDS = {"id", "natural_key", "request_id", "source", "endpoint", "instrument_code", "symbol",
              "date_shamsi", "time_shamsi", "data_class", "quality", "raw", "recorded_at"}
MAX_ROWS = 100


def source_digest(row):
    """Pinned normalization.digest(source, endpoint, code, d, tm, row)."""
    parts = (row["source"], row["endpoint"], row["instrument_code"], row["date_shamsi"], row["time_shamsi"], row["raw"])
    return hashlib.sha256(json.dumps(parts, ensure_ascii=False, sort_keys=True, allow_nan=False).encode()).hexdigest()


def parse_recorded(value):
    if not isinstance(value, str) or len(value) > 40: fail("recorded_at")
    t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if t.utcoffset() is None: fail("source timestamp lacks offset")
    return t.astimezone(timezone.utc)


def z(t): return t.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def asset_binding(asset):
    validate_asset(asset)
    b = BINDINGS.get(asset["asset_id"])
    if not b or (asset["asset_class"], asset["unit"]) != b[1:]: fail("unmapped fictional identity")
    return b[0]


def validate_row(row, code):
    fields(row, ROW_FIELDS)
    integer(row["id"], 1); integer(row["request_id"], 1)
    if (row["source"], row["endpoint"], row["instrument_code"], row["data_class"]) != ("tsetmc", ENDPOINT, code, "LIVE"):
        fail("incompatible source identity/basis")
    if row["symbol"] != "نمونه-غیرواقعی": fail("non-fixture symbol")
    if row["quality"] != []: fail("provider quality flag")
    raw = row["raw"]
    fields(raw, {"insCode", "dEven", "hEven", "pClosing", "pDrCotVal"})
    if raw["insCode"] != code: fail("raw instrument mismatch")
    d = str(raw["dEven"])
    if d not in DATE_PAIRS or DATE_PAIRS[d] != row["date_shamsi"]: fail("unverified date pair")
    if type(raw["hEven"]) is not int or not 0 <= raw["hEven"] <= 235959: fail("source time")
    time = str(raw["hEven"]).zfill(6)
    t = datetime.strptime(d + time, "%Y%m%d%H%M%S").replace(tzinfo=ZoneInfo("Asia/Tehran"))
    if t.strftime("%H:%M:%S") != row["time_shamsi"]: fail("source time mismatch")
    effective = t.astimezone(timezone.utc)
    received = parse_recorded(row["recorded_at"])
    if received < effective: fail("source time order")
    pattern(row["natural_key"], SHA, "source digest")
    if source_digest(row) != row["natural_key"]: fail("source digest mismatch")
    # Unit/basis is explicitly the fixture's pClosing IRR/share or IRR/unit.
    # No last-trade substitution; no guessing a real upstream unit.
    raw_price=raw["pClosing"]
    if type(raw_price) is int: raw_price=str(raw_price)
    value=normalize_irr(raw_price, "IRR")
    integer(value, 1)
    return effective, received, value


class TsetmcReplayAdapter(DataAdapter):
    """Consume exactly the stored observations API envelope, not a bespoke provider format.
    Only complete bounded fixture pages qualify for replay. No live transport exists.
    """
    def __init__(self, pages): self._pages = deepcopy(pages)

    def fetch(self, asset_id, as_of):
        utc(as_of)
        return deepcopy(self._pages.get(asset_id))

    def normalize(self, receipt, asset, as_of):
        code = asset_binding(asset); cut = utc(as_of)
        fields(receipt, {"total", "limit", "offset", "items"})
        total=integer(receipt["total"], 1, MAX_ROWS)
        limit=integer(receipt["limit"], 1, MAX_ROWS)
        if receipt["offset"] != 0 or type(receipt["offset"]) is not int or total > limit or type(receipt["items"]) is not list or len(receipt["items"]) != total:
            fail("partial page or invalid envelope")
        candidates=[]; identifiers=set(); natural_keys=set()
        for row in receipt["items"]:
            effective, received, value=validate_row(row, code)
            if row["id"] in identifiers or row["natural_key"] in natural_keys: fail("duplicate row")
            identifiers.add(row["id"]); natural_keys.add(row["natural_key"])
            if effective <= cut and received <= cut:
                candidates.append((effective, received, value, row))
        if not candidates: fail("no observation known at cut")
        latest=max(c[0] for c in candidates)
        same=[c for c in candidates if c[0] == latest]
        if len({c[2] for c in same}) != 1: fail("conflicting close at same effective time")
        effective, received, value, row = max(same, key=lambda c: (c[1], c[3]["id"]))
        stale=(cut-effective).total_seconds()>900
        digest=self.record_receipt(receipt)
        return self.validate({"schema_version":VERSION,"observation_id":"tsetmc-replay:"+digest[:32],"asset":deepcopy(asset),
            "value":value,"currency":"IRR","price_type":"MARKET_CLOSE","source_id":SOURCE,
            "source_revision":row["natural_key"],"receipt_sha256":digest,"rights_reference":None,
            "mode":"SYNTHETIC","owner_scope":None,"effective_at":z(effective),"received_at":z(received),
            "known_at":z(received),"evaluated_at":as_of,"market_session":"UNKNOWN","delivery":"FIXTURE",
            "freshness_status":"STALE" if stale else "FRESH","is_anomaly":False,
            "quality_reason":"AGE_LIMIT" if stale else None,"max_age_seconds":900})


def qualification_report(adapter, asset, as_of):
    """Admission remains closed, even on a successful replay; no consumer rate is returned."""
    result=adapter.read(asset, as_of)
    o=result["observation"]
    return {"status":result["status"],"receipt_sha256":result["receipt_sha256"],"quality":result["quality"],
            "source_revision":o["source_revision"] if o else None,"customer_eligible":False,"customer_value_irr":None,
            "reasons":["SYNTHETIC_ONLY","G04_OPEN","G07_OPEN","G09_OPEN","NO_VERIFIED_SESSION_OR_UNIT"]}
