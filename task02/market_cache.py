"""Small cache/fallback reference, no network acquisition. Only qualified supplied data enters real mode."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Optional

@dataclass(frozen=True)
class SourceContract:
    source: str
    permission: str # SYNTHETIC or VERIFIED_SUPPLIED; no implied license
    active: bool
    upstream: str
@dataclass(frozen=True)
class Observation:
    source: str
    instrument: str
    unit: str   # quantity unit
    rate_type: str
    currency: str # IRR or TOMAN
    price: Decimal
    observed_at: datetime
    received_at: datetime
    revision: str
    mode: str  # SYNTHETIC, REAL
@dataclass(frozen=True)
class Selection:
    status: str
    observation: Optional[Observation]
    price_irr: Optional[Decimal]
    reason: str

class MarketCache:
    def __init__(self, contracts, mode="SYNTHETIC"):
        if mode not in {"REAL","SYNTHETIC"}:raise ValueError("invalid mode")
        self.contracts={x.source:x for x in contracts};self.mode=mode;self.observations={}
    def add(self,o):
        c=self.contracts.get(o.source)
        if not c or not c.active or o.mode!=self.mode or c.permission!=("SYNTHETIC" if self.mode=="SYNTHETIC" else "VERIFIED_SUPPLIED"):raise ValueError("source/mode unauthorized")
        if o.currency not in {"IRR","TOMAN"} or not isinstance(o.price,Decimal) or not o.price.is_finite() or o.price<=0:raise ValueError("unit/price")
        if any(x.tzinfo is None or x.utcoffset() is None for x in (o.observed_at,o.received_at)) or o.received_at<o.observed_at or not o.revision:raise ValueError("time/revision")
        key=(o.source,o.instrument,o.unit,o.rate_type,o.observed_at,o.revision)
        if key in self.observations and self.observations[key]!=o:raise ValueError("changed source revision")
        self.observations[key]=o
    def select(self,instrument,unit,rate_type,as_of,max_age,preferred):
        if as_of.tzinfo is None or as_of.utcoffset() is None or max_age<timedelta(0):raise ValueError("invalid selection")
        rows=[x for x in self.observations.values() if (x.instrument,x.unit,x.rate_type)==(instrument,unit,rate_type) and x.observed_at<=as_of and x.received_at<=as_of and self.contracts[x.source].active and x.source in preferred]
        if not rows:return Selection("MISSING",None,None,"no comparable qualified observation")
        # Prefer an eligible fresh observation. Fall back only to a compatible authorized source.
        for source in preferred:
            candidates=[x for x in rows if x.source==source and as_of-x.observed_at<=max_age]
            if candidates:
                latest=max(candidates,key=lambda x:(x.observed_at,x.received_at))
                tied=[x for x in candidates if (x.observed_at,x.received_at)==(latest.observed_at,latest.received_at)]
                if len({(x.price,x.currency) for x in tied})>1:return Selection("CONFLICT",None,None,"ambiguous correction")
                return Selection("FRESH",latest,latest.price*(10 if latest.currency=="TOMAN" else 1),"primary" if source==preferred[0] else "fallback")
        return Selection("STALE",max(rows,key=lambda x:x.observed_at),None,"no fresh comparable quote; not valued")
