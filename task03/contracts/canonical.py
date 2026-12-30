"""Frozen v1 canonical contract. Sandbox only: no production feed or private data.
Money is integer IRR; quantity is a decimal string. No implicit rounding of quote.
"""
from __future__ import annotations
from datetime import datetime, timezone
from decimal import Decimal
from fractions import Fraction
import hashlib, json, re

VERSION="1.0.0"
MAX_INT=2**53-1 # exact JSON integers in browser and Python
MODES=("SYNTHETIC","HISTORICAL_RESEARCH","AUTHORIZED_MARKET","USER_ESTIMATE")
SESSIONS=("OPEN","CLOSED","HOLIDAY","UNKNOWN")
DELIVERY=("REALTIME","DELAYED","EOD","MANUAL","FIXTURE")
FRESH=("FRESH","STALE","MISSING","SUSPENDED","DISAGREEMENT","INVALID","NOT_APPLICABLE")
PRICE_TYPES=("MARKET_BID","MARKET_ASK","MARKET_MID","MARKET_CLOSE","FREE_MARKET","OFFICIAL","AGREED","NAV","FUND_SUBSCRIPTION","FUND_REDEMPTION","MANUAL_ESTIMATE")
ASSET_UNITS={
    "CASH":("IRR",),"BANK_DEPOSIT":("IRR",),
    "GOLD_18K":("GRAM_18K",),"GOLD_COIN":("COIN",),
    "FOREIGN_CURRENCY":("USD","EUR"),"USDT":("USDT",),
    "PROPERTY":("ITEM",),"VEHICLE":("ITEM",),
    "EQUITY":("SHARE",),"ETF":("FUND_UNIT",),"OPEN_END_FUND":("FUND_UNIT",),
}
MANUAL_ONLY={"CASH","BANK_DEPOSIT","PROPERTY","VEHICLE"}
FUND_CLASSES={"ETF","OPEN_END_FUND"}
COINS={"EMAMI","BAHAR_AZADI","HALF","QUARTER","GRAM"}
ID=r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$"
QTY=r"^(0|[1-9][0-9]{0,17})(\.[0-9]{1,12})?$"
UTC_PATTERN=r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d{1,6})?Z$"
SHA=r"^[a-f0-9]{64}$"
def fail(msg):raise ValueError(msg)
def enum(v,options,label):
    if not isinstance(v,str) or v not in options:fail(label)
def pattern(v,p,label):
    if not isinstance(v,str) or not re.fullmatch(p,v):fail(label)
def integer(x,min_=0,max_=MAX_INT):
    if type(x) is not int or not min_<=x<=max_:fail("integer range/type")
    return x
def utc(v):
    pattern(v,UTC_PATTERN,"UTC Z timestamp required")
    try:return datetime.fromisoformat(v[:-1]+"+00:00")
    except ValueError:fail("invalid calendar timestamp")
def qty(v):
    pattern(v,QTY,"quantity decimal string required")
    # Canonical: no trailing zeros, no arbitrary exponent or negative values.
    if "." in v and v.endswith("0"):fail("noncanonical quantity")
    return Fraction(v)
def fields(d,required):
    if type(d) is not dict or set(d)!=set(required):fail("missing or unexpected fields")
def version(v):
    if v!=VERSION:fail("unsupported schema version")
def stable_json(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")
def hash_json(x):return hashlib.sha256(stable_json(x)).hexdigest()

def normalize_irr(raw:str,currency:str)->int:
    """Boundary only: explicit decimal source string, exact IRR, never rounds quote."""
    pattern(raw,QTY,"raw price decimal string")
    enum(currency,("IRR","TOMAN"),"unsupported currency")
    result=Fraction(raw)*(10 if currency=="TOMAN" else 1)
    if result.denominator!=1:fail("fractional IRR quote rejected; no implicit rounding")
    return integer(result.numerator)

def value_irr(quantity:str,price:int)->int:
    """Exact ratio then deterministic integer half-even, once per line."""
    rational=qty(quantity)*integer(price)
    n,r=divmod(rational.numerator,rational.denominator)
    if 2*r>rational.denominator or (2*r==rational.denominator and n%2):n+=1
    return integer(n)
def total_irr(values):
    total=0
    for v in values:total=integer(total+integer(v))
    return total

ASSET_FIELDS=("asset_id","asset_class","unit","instrument_code","market_id","coin_type")
def validate_asset(a):
    fields(a,ASSET_FIELDS)
    for k in ("asset_id","instrument_code","market_id"):pattern(a[k],ID,k)
    enum(a["asset_class"],ASSET_UNITS,"asset class")
    enum(a["unit"],ASSET_UNITS[a["asset_class"]],"incompatible native unit")
    if a["asset_class"]=="GOLD_COIN":
        enum(a["coin_type"],COINS,"exact coin variant required")
        if a["instrument_code"]!=a["coin_type"]:fail("coin identity mismatch")
    elif a["coin_type"] is not None:fail("coin_type not applicable")
    # Explicit native instrument code for currency/rate mapping. USDT distinct from USD.
    if a["asset_class"] in {"FOREIGN_CURRENCY","USDT"} and a["instrument_code"]!=a["unit"]:fail("currency identity mismatch")
    # Global identity namespace; no guess based on a provider symbol alone.
    if a["asset_id"]!=f'{a["market_id"]}:{a["instrument_code"]}':fail("asset identity namespace")
    return a

OBS_FIELDS=("schema_version","observation_id","asset","value","currency","price_type","source_id","source_revision",
    "receipt_sha256","rights_reference","mode","owner_scope","effective_at","received_at","known_at","evaluated_at",
    "market_session","delivery","freshness_status","is_anomaly","quality_reason","max_age_seconds")
def validate_observation(o):
    fields(o,OBS_FIELDS);version(o["schema_version"]);a=validate_asset(o["asset"])
    for k in ("observation_id","source_id","source_revision"):pattern(o[k],ID,k)
    pattern(o["receipt_sha256"],SHA,"receipt hash")
    if o["rights_reference"] is not None:pattern(o["rights_reference"],ID,"rights reference")
    enum(o["mode"],MODES,"mode");enum(o["currency"],("IRR",),"canonical IRR only")
    enum(o["price_type"],PRICE_TYPES,"price type");enum(o["market_session"],SESSIONS,"market session")
    enum(o["delivery"],DELIVERY,"delivery");enum(o["freshness_status"],FRESH,"freshness")
    if type(o["is_anomaly"]) is not bool:fail("anomaly bool required")
    if o["quality_reason"] is not None:pattern(o["quality_reason"],ID,"quality reason")
    effective,received,known,evaluated=[utc(o[k]) for k in ("effective_at","received_at","known_at","evaluated_at")]
    if not effective<=received<=known<=evaluated:fail("chronology / look-ahead")
    if o["max_age_seconds"] is not None:integer(o["max_age_seconds"],1,31_536_000)
    if o["owner_scope"] is not None:pattern(o["owner_scope"],ID,"owner scope")
    pt=o["price_type"];cl=a["asset_class"];mode=o["mode"];status=o["freshness_status"]
    if mode=="USER_ESTIMATE":
        if pt!="MANUAL_ESTIMATE" or o["delivery"]!="MANUAL" or o["owner_scope"] is None or status!="NOT_APPLICABLE" or o["max_age_seconds"] is not None or o["is_anomaly"]:fail("manual scope/status mismatch")
    elif o["owner_scope"] is not None or pt=="MANUAL_ESTIMATE" or o["delivery"]=="MANUAL":fail("manual data cannot be market observation")
    if mode=="SYNTHETIC":
        if o["delivery"]!="FIXTURE" or o["rights_reference"] is not None:fail("synthetic delivery/rights scope")
    elif o["delivery"]=="FIXTURE":fail("fixture not real")
    if mode=="AUTHORIZED_MARKET" and o["rights_reference"] is None:fail("reference required; external verification still necessary")
    if cl in MANUAL_ONLY and mode!="USER_ESTIMATE":fail("manual-only asset")
    if pt in {"NAV","FUND_REDEMPTION","FUND_SUBSCRIPTION"} and cl not in FUND_CLASSES:fail("NAV only fund")
    if pt in {"FUND_REDEMPTION","FUND_SUBSCRIPTION"} and cl!="OPEN_END_FUND":fail("issuance/redemption only open end")
    if cl=="OPEN_END_FUND" and pt not in {"NAV","FUND_REDEMPTION","FUND_SUBSCRIPTION","MANUAL_ESTIMATE"}:fail("open-end basis")
    if pt in {"FREE_MARKET","OFFICIAL","AGREED"} and cl!="FOREIGN_CURRENCY":fail("FX price type only")
    if status in {"MISSING","SUSPENDED","INVALID"}:
        if o["value"] is not None:fail("unknown value must be null")
    else:
        integer(o["value"],1)
    if status!="FRESH" and status!="NOT_APPLICABLE" and not o["quality_reason"]:fail("non-fresh requires reason")
    if o["is_anomaly"] and (not o["quality_reason"] or status=="FRESH"):fail("anomaly not fresh")
    if mode!="USER_ESTIMATE":
        if status=="NOT_APPLICABLE" or o["max_age_seconds"] is None:fail("market freshness policy required")
        age=(evaluated-effective).total_seconds()
        if status=="FRESH" and age>o["max_age_seconds"]:fail("stale claimed fresh")
        if status=="STALE" and age<=o["max_age_seconds"]:fail("stale policy inconsistent")
    return o

LIQ_FIELDS=("basis_points","horizon_days","method","source_reference")
def validate_liquidity(x):
    if x is None:return
    fields(x,LIQ_FIELDS);integer(x["basis_points"],0,10000);integer(x["horizon_days"],1,3650)
    pattern(x["method"],ID,"liquidity method");pattern(x["source_reference"],ID,"liquidity provenance")

HOLD_FIELDS=("schema_version","holding_id","owner_scope","asset","quantity","manual_value_irr","valuation_price_type","liquidity","as_of","revision","mode")
def validate_holding(h):
    fields(h,HOLD_FIELDS);version(h["schema_version"]);a=validate_asset(h["asset"])
    for k in ("holding_id","owner_scope"):pattern(h[k],ID,k)
    utc(h["as_of"]);integer(h["revision"],1);enum(h["mode"],("SYNTHETIC","USER_ESTIMATE"),"sandbox holding mode")
    enum(h["valuation_price_type"],PRICE_TYPES,"valuation type")
    if (h["quantity"] is None)==(h["manual_value_irr"] is None):fail("exactly one quantity/manual balance")
    if h["manual_value_irr"] is not None:
        integer(h["manual_value_irr"])
        if h["valuation_price_type"]!="MANUAL_ESTIMATE":fail("manual type required")
    else:
        amount=qty(h["quantity"])
        if a["asset_class"] in MANUAL_ONLY:fail("manual-only holding")
        if a["unit"] in {"COIN","ITEM","SHARE"} and amount.denominator!=1:fail("integer count")
        if h["valuation_price_type"]=="MANUAL_ESTIMATE":fail("quantity requires market price basis")
    pt=h["valuation_price_type"]
    if pt in {"NAV","FUND_SUBSCRIPTION","FUND_REDEMPTION"} and a["asset_class"] not in FUND_CLASSES:fail("NAV not applicable")
    if pt in {"FUND_SUBSCRIPTION","FUND_REDEMPTION"} and a["asset_class"]!="OPEN_END_FUND":fail("issuance/redemption only open end")
    if pt in {"FREE_MARKET","OFFICIAL","AGREED"} and a["asset_class"]!="FOREIGN_CURRENCY":fail("FX basis only")
    if a["asset_class"]=="OPEN_END_FUND" and pt not in {"NAV","FUND_SUBSCRIPTION","FUND_REDEMPTION","MANUAL_ESTIMATE"}:fail("open-end basis")
    validate_liquidity(h["liquidity"]);return h

def comparable(a,b):
    validate_observation(a);validate_observation(b)
    return (a["asset"],a["price_type"],a["currency"],a["mode"],a["delivery"])==(b["asset"],b["price_type"],b["currency"],b["mode"],b["delivery"])

def permitted_sandbox(o, purpose, research_grants=None):
    """Research/fixture only. No rights inference from document fields."""
    validate_observation(o)
    if purpose=="fixture":return o["mode"]=="SYNTHETIC" and o["freshness_status"]=="FRESH" and not o["is_anomaly"]
    if purpose=="research":return o["mode"]=="HISTORICAL_RESEARCH" and o["rights_reference"] is not None and o["rights_reference"] in (research_grants or {}).get(o["source_id"],set())
    # Real private data/market serving are never enabled in this phase.
    return False

def value_holding(h,o=None):
    """Fixture valuation only; no real user data. Unknown never becomes zero."""
    validate_holding(h)
    if h["mode"]!="SYNTHETIC":fail("real personal data disabled")
    if h["manual_value_irr"] is not None:return h["manual_value_irr"]
    if o is None:return None
    if not permitted_sandbox(o,"fixture"):return None
    if h["asset"]!=o["asset"] or h["valuation_price_type"]!=o["price_type"]:return None
    if utc(o["evaluated_at"])!=utc(h["as_of"]):return None
    return value_irr(h["quantity"],o["value"])

# Encrypted file envelope contract only, no implementation or security approval.
VAULT_FIELDS=("schema_version","kind","cipher","kdf","kdf_iterations","salt_b64","nonce_b64","ciphertext_b64","created_at")
def validate_vault_envelope(v):
    import base64,binascii
    fields(v,VAULT_FIELDS);version(v["schema_version"]);utc(v["created_at"])
    if (v["kind"],v["cipher"],v["kdf"])!=("INVESTMENT02_ENCRYPTED_VAULT","AES-256-GCM","PBKDF2-SHA256"):fail("unsupported envelope algorithm")
    # Minimum contract bounds; real KDF tuning, authenticated metadata and crypto acceptance T03.05.
    integer(v["kdf_iterations"],600_000,5_000_000)
    for k,lo,hi in (("salt_b64",16,64),("nonce_b64",12,12),("ciphertext_b64",16,5_000_000)):
        s=v[k]
        if not isinstance(s,str) or len(s)>4*((hi+2)//3):fail("envelope size")
        try:b=base64.b64decode(s,validate=True)
        except (ValueError,binascii.Error):fail("invalid base64")
        if not lo<=len(b)<=hi or base64.b64encode(b).decode()!=s:fail("envelope encoding/length")
    return v

def validate_versioned_record(record):
    """Dispatch only reviewed version/kinds; no inferred legacy migration."""
    if type(record) is not dict:fail("record object required")
    version(record.get("schema_version"))
    if "observation_id" in record:return validate_observation(record)
    if "holding_id" in record:return validate_holding(record)
    if record.get("kind")=="INVESTMENT02_ENCRYPTED_VAULT":return validate_vault_envelope(record)
    fail("unknown record type")

def parse_versioned_json(raw:bytes, max_bytes=7_000_000):
    """Strict bounded JSON parser. Structure only; do not unlock/restore a vault."""
    if type(raw) is not bytes or not 0<len(raw)<=max_bytes:fail("record size/type")
    def unique(pairs):
        result={}
        for k,v in pairs:
            if k in result:fail("duplicate JSON key")
            result[k]=v
        return result
    try:
        record=json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=lambda _:fail("nonfinite JSON"))
    except (UnicodeError, RecursionError, json.JSONDecodeError):fail("malformed JSON")
    return validate_versioned_record(record)

def migrate_record(record, target_version=VERSION):
    """V1 is initial schema. Identity copy only; future versions require tested explicit migrations.
    Do not alter source, do not claim cryptographic authenticity or actual import.
    """
    from copy import deepcopy
    version(target_version);validate_versioned_record(record)
    return deepcopy(record)


class AssetRegistry:
    """Immutable sandbox instrument identity mapping, not a production reference-data service."""
    def __init__(self):self._assets={}
    def register(self,a):
        from copy import deepcopy
        validate_asset(a);key=a["asset_id"]
        if key in self._assets:
            if self._assets[key]!=a:fail("canonical asset identity conflict")
            return False
        self._assets[key]=deepcopy(a);return True
    def resolve(self,key):
        from copy import deepcopy
        if key not in self._assets:fail("unknown instrument")
        return deepcopy(self._assets[key])
