"""Task02 deterministic reference model. No network, storage, advice or execution.

All sample_fixture() values, including coin weight assumptions and historical
series, are synthetic and unsuitable as market facts. Explicit mode required
throughout valuation/temperature. This module is not a production security,
source-rights or live-price layer.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict, is_dataclass
from datetime import datetime, date, timedelta, timezone
from decimal import Decimal, InvalidOperation
from typing import Optional, Iterable, Mapping, Sequence

D = Decimal
UTC = timezone.utc
MODES = {"SYNTHETIC", "LIVE"}
VALID_LIQUIDITY = {"fast", "conditional", "slow", "unknown"}
# Stable identifier, asset group, quantity unit, rate type.
ASSETS = {
    "bank": ("bank", None, None),
    "gold18g": ("gold", "gram", "market"),
    "emami_coin": ("gold", "coin", "market"),
    "usd_free": ("fx", "USD", "free_market"),
}


def dec(value) -> Decimal:
    """Exact decimal input. Floats rejected to avoid silent binary rounding."""
    if isinstance(value, bool) or isinstance(value, float):
        raise ValueError("use Decimal, integer or explicit decimal string")
    try:
        result = D(value)
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("invalid decimal") from None
    if not result.is_finite():
        raise ValueError("nonfinite decimal")
    return result


def nonnegative(value) -> Decimal:
    x = dec(value)
    if x < 0:
        raise ValueError("negative amount")
    return x


def positive(value) -> Decimal:
    x = dec(value)
    if x <= 0:
        raise ValueError("positive amount required")
    return x


def aware(t: datetime) -> datetime:
    if not isinstance(t, datetime) or t.utcoffset() is None:
        raise ValueError("timezone-aware timestamp required")
    return t


def to_irr(amount, currency: str) -> Decimal:
    x = dec(amount)
    if currency == "IRR":
        return x
    if currency == "TOMAN":
        return x * 10
    raise ValueError("unknown unit; IRR or TOMAN explicitly required")


def to_toman(irr) -> Decimal:
    return dec(irr) / 10


def require_mode(mode):
    if mode not in MODES:
        raise ValueError("explicit SYNTHETIC or LIVE required")


@dataclass(frozen=True)
class Quote:
    instrument: str
    price_irr: Decimal
    unit: str
    rate_type: str
    source: str
    effective_at: datetime
    received_at: datetime
    known_at: datetime
    version: str
    mode: str
    quality: str = "VALID"
    source_qualified: bool = False
    correction_ref: Optional[str] = None

    def __post_init__(self):
        if self.instrument == "bank" or self.instrument not in ASSETS:
            raise ValueError("unsupported market instrument")
        _, unit, rt = ASSETS[self.instrument]
        if self.unit != unit or self.rate_type != rt:
            raise ValueError("incompatible rate type or unit")
        object.__setattr__(self, "price_irr", positive(self.price_irr))
        require_mode(self.mode)
        if not self.source or not self.version:
            raise ValueError("provenance required")
        aware(self.effective_at); aware(self.received_at); aware(self.known_at)
        if not self.effective_at <= self.received_at <= self.known_at:
            raise ValueError("inconsistent observation chronology")
        if self.quality not in {"VALID", "SUSPENDED", "INVALID"}:
            raise ValueError("unknown quote quality")

    @property
    def receipt(self):
        return {
            "instrument": self.instrument, "source": self.source,
            "version": self.version, "effective_at": self.effective_at,
            "received_at": self.received_at, "known_at": self.known_at,
            "unit": self.unit, "rate_type": self.rate_type, "mode": self.mode,
            "quality": self.quality, "price_irr": self.price_irr,
        }


@dataclass(frozen=True)
class QuoteSelection:
    quote: Optional[Quote]
    status: str
    rejected: tuple[str, ...] = ()


def select_quote(quotes: Iterable[Quote], instrument: str, as_of: datetime,
                 *, mode: str, max_age: timedelta,
                 source_priority: Sequence[str] = ()) -> QuoteSelection:
    """Qualified, fresh, same-instrument fallback only. No latest-price guessing."""
    require_mode(mode); aware(as_of)
    if max_age < timedelta(0):
        raise ValueError("negative freshness")
    if instrument not in ASSETS or instrument == "bank":
        raise ValueError("unsupported market instrument")
    accepted, reasons = [], []
    by_source = {}
    for q in quotes:
        if q.instrument != instrument:
            continue
        if q.mode != mode:
            reasons.append("MODE_MISMATCH")
        elif q.effective_at > as_of or q.known_at > as_of:
            reasons.append("NOT_KNOWN_AT_CUT")
        else:
            old=by_source.get(q.source)
            # Latest known observation per source wins; a suspension/correction
            # cannot silently fall through to an earlier quote from that source.
            if old is None or (q.effective_at,q.known_at,q.version)>(old.effective_at,old.known_at,old.version):
                by_source[q.source]=q
    for q in by_source.values():
        if q.quality != "VALID":
            reasons.append(q.quality)
        elif mode == "LIVE" and not q.source_qualified:
            reasons.append("SOURCE_UNQUALIFIED")
        elif as_of - q.effective_at > max_age:
            reasons.append("STALE")
        else:
            accepted.append(q)
    if not accepted:
        status = "MISSING" if not reasons else "UNAVAILABLE"
        return QuoteSelection(None, status, tuple(sorted(set(reasons))))
    def order(q):
        try:
            priority = source_priority.index(q.source)
        except ValueError:
            priority = len(source_priority)
        # Freshest eligible quote; explicit priority precedes freshness.
        return (priority, -q.effective_at.timestamp(), -q.known_at.timestamp(), q.source, q.version)
    return QuoteSelection(sorted(accepted, key=order)[0], "VALID", tuple(sorted(set(reasons))))


@dataclass(frozen=True)
class Holding:
    holding_id: str
    asset: str
    scope: str
    observed_at: datetime
    liquidity: str = "unknown"
    quantity: Optional[Decimal] = None
    unit: Optional[str] = None
    manual_value_irr: Optional[Decimal] = None
    group_total: bool = False

    def __post_init__(self):
        if not self.holding_id or not self.scope or self.asset not in ASSETS:
            raise ValueError("valid holding ID, asset and scope required")
        aware(self.observed_at)
        if self.liquidity not in VALID_LIQUIDITY:
            raise ValueError("invalid liquidity")
        # No implicit liquidity assumption based on name; bank lock is user supplied.
        if (self.quantity is None) == (self.manual_value_irr is None):
            raise ValueError("choose exactly one valuation mode")
        if self.manual_value_irr is not None:
            object.__setattr__(self, "manual_value_irr", nonnegative(self.manual_value_irr))
            if self.unit is not None:
                raise ValueError("manual IRR value must not specify quantity unit")
        else:
            if self.asset == "bank" or self.group_total:
                raise ValueError("bank/group value must be manual IRR")
            if self.unit != ASSETS[self.asset][1]:
                raise ValueError("incompatible holding quantity unit")
            object.__setattr__(self, "quantity", nonnegative(self.quantity))

    @property
    def asset_group(self):
        return ASSETS[self.asset][0]


@dataclass(frozen=True)
class Snapshot:
    owner: str
    version: int
    as_of: datetime
    holdings: tuple[Holding, ...]
    mode: str

    def __post_init__(self):
        if not self.owner or type(self.version) is not int or self.version < 1:
            raise ValueError("owner and positive snapshot version required")
        aware(self.as_of); require_mode(self.mode)
        h = tuple(self.holdings)
        object.__setattr__(self, "holdings", h)
        if len({x.holding_id for x in h}) != len(h):
            raise ValueError("duplicate holding id")
        if any(x.observed_at > self.as_of for x in h):
            raise ValueError("holding observed after snapshot")
        groups = {}
        for x in h:
            groups.setdefault((x.scope, x.asset_group), []).append(x)
        for group in groups.values():
            if len(group) > 1 and any(x.group_total for x in group):
                raise ValueError("group total overlaps detailed holdings")
            if len({x.asset for x in group}) != len(group):
                raise ValueError("duplicate asset in same account/group")


@dataclass(frozen=True)
class HoldingValue:
    holding_id: str
    asset: str
    group: str
    value_irr: Optional[Decimal]
    status: str
    liquidity: str
    observed_at: datetime
    quote: Optional[Quote] = None
    rejected: tuple[str, ...] = ()


@dataclass(frozen=True)
class ValueSummary:
    owner: str
    version: int
    as_of: datetime
    mode: str
    known_value_irr: Decimal
    total_value_irr: Optional[Decimal]
    manual_value_irr: Decimal
    missing: tuple[str, ...]
    entries: tuple[HoldingValue, ...]

    @property
    def complete(self):
        return not self.missing


def valuation(snapshot: Snapshot, quotes: Iterable[Quote], *,
              max_age: timedelta, source_priority: Sequence[str] = ()) -> ValueSummary:
    quotes = tuple(quotes)
    vals = []
    for h in snapshot.holdings:
        if h.manual_value_irr is not None:
            vals.append(HoldingValue(h.holding_id,h.asset,h.asset_group,h.manual_value_irr,
                                     "MANUAL_ESTIMATE",h.liquidity,h.observed_at))
        else:
            chosen = select_quote(quotes,h.asset,snapshot.as_of,mode=snapshot.mode,
                                  max_age=max_age,source_priority=source_priority)
            q = chosen.quote
            vals.append(HoldingValue(h.holding_id,h.asset,h.asset_group,
                                     None if q is None else h.quantity*q.price_irr,
                                     chosen.status,h.liquidity,h.observed_at,q,chosen.rejected))
    known = sum((x.value_irr for x in vals if x.value_irr is not None),D(0))
    missing = tuple(x.holding_id for x in vals if x.value_irr is None)
    manual = sum((x.value_irr for x in vals if x.status=="MANUAL_ESTIMATE"),D(0))
    return ValueSummary(snapshot.owner,snapshot.version,snapshot.as_of,snapshot.mode,known,
                        None if missing else known,manual,missing,tuple(vals))


def benchmarks(value: ValueSummary, quotes: Iterable[Quote], *,
               max_age: timedelta, source_priority: Sequence[str] = ()) -> dict:
    qs = tuple(quotes)
    result = {"scope":"gross_assets", "coverage":"COMPLETE" if value.complete else "PARTIAL_KNOWN",
              "known_toman":to_toman(value.known_value_irr), "missing":value.missing, "mode":value.mode}
    for key, instrument in (("usd","usd_free"),("gold18_grams","gold18g")):
        sel = select_quote(qs,instrument,value.as_of,mode=value.mode,max_age=max_age,
                           source_priority=source_priority)
        result[key] = None if sel.quote is None else value.known_value_irr/sel.quote.price_irr
        result[key+"_quote"] = sel.quote
        result[key+"_status"] = sel.status
    return result


@dataclass(frozen=True)
class CashFlow:
    owner: str
    at: datetime
    amount_irr: Decimal
    kind: str
    known: bool
    def __post_init__(self):
        if not self.owner or self.kind not in {"CONTRIBUTION","WITHDRAWAL"} or type(self.known) is not bool:
            raise ValueError("invalid flow")
        aware(self.at)
        object.__setattr__(self,"amount_irr",nonnegative(self.amount_irr))


def benchmark_change(start: ValueSummary, end: ValueSummary, start_quotes: Iterable[Quote],
                     end_quotes: Iterable[Quote], *, confirmed_no_external_flows: bool,
                     flows: Sequence[CashFlow] = (), max_age: timedelta) -> dict:
    """No-flow comparator only. Flow-aware returns deliberately deferred.

    Value change is not investment return. Complete values, no-flow confirmation,
    and equivalent valid benchmarks are required for benchmark-relative change.
    """
    if start.owner != end.owner or start.mode != end.mode or end.as_of <= start.as_of:
        raise ValueError("incompatible snapshots")
    if any(f.owner != start.owner or not start.as_of < f.at <= end.as_of for f in flows):
        raise ValueError("flow outside owner/period")
    a,b=benchmarks(start,start_quotes,max_age=max_age),benchmarks(end,end_quotes,max_age=max_age)
    complete = start.complete and end.complete
    gross_change = end.total_value_irr-start.total_value_irr if complete else None
    valid = complete and start.total_value_irr > 0 and bool(confirmed_no_external_flows) and not flows
    reason = "NO_FLOW_CONFIRMED" if valid else ("INCOMPLETE" if not complete else
                "ZERO_START" if start.total_value_irr == 0 else "FLOWS_UNKNOWN_OR_PRESENT")
    out={"gross_value_change_irr":gross_change,
         "gross_value_change_pct":gross_change*100/start.total_value_irr if complete and start.total_value_irr>0 else None,
         "return_status":reason}
    for key in ("usd","gold18_grams"):
        # report benchmark-equivalent change separately, without calling it a return
        av,bv=a[key],b[key]
        out[key+"_equivalent_change"]=bv-av if complete and av is not None and bv is not None else None
        out[key+"_relative_change_pct"]=(bv/av-1)*100 if valid and av is not None and av>0 and bv is not None else None
    return out


def market_snapshot(current_quotes: Iterable[Quote], prior_quotes: Iterable[Quote],
                    current_cut: datetime, prior_cut: datetime, *, mode: str,
                    max_age: timedelta, source_priority: Sequence[str]=()) -> dict:
    if not aware(prior_cut) < aware(current_cut):
        raise ValueError("prior cut must precede current")
    current_quotes,prior_quotes=tuple(current_quotes),tuple(prior_quotes)
    rows=[]
    for instrument in ("gold18g","emami_coin","usd_free"):
        cur=select_quote(current_quotes,instrument,current_cut,mode=mode,max_age=max_age,source_priority=source_priority)
        old=select_quote(prior_quotes,instrument,prior_cut,mode=mode,max_age=max_age,source_priority=source_priority)
        rows.append({"instrument":instrument,"current":cur.quote,"prior":old.quote,
                     "quality":cur.status,"rejected":cur.rejected,
                     "change_pct":(cur.quote.price_irr/old.quote.price_irr-1)*100
                                  if cur.quote and old.quote else None})
    return {"mode":mode,"as_of":current_cut,"rows":rows}


@dataclass(frozen=True)
class GapPoint:
    day: date
    gap_pct: Decimal
    instrument: str
    mode: str
    method_ref: str
    coin_version: str
    gold_version: str
    known_at: datetime
    effective_at: datetime

    def __post_init__(self):
        require_mode(self.mode)
        object.__setattr__(self,"gap_pct",dec(self.gap_pct))
        aware(self.known_at); aware(self.effective_at)
        if not self.method_ref or not self.coin_version or not self.gold_version:
            raise ValueError("method and observation IDs required")
        if self.effective_at > self.known_at:
            raise ValueError("invalid gap point chronology")
        if self.day != self.effective_at.date():
            raise ValueError("gap date inconsistent with observation")


def coin_gap(coin: Quote, gold18: Quote, cut: datetime, *, mode: str, fine_grams,
             assumption_ref: str, max_age: timedelta,
             max_skew: timedelta=timedelta(hours=1)) -> Optional[GapPoint]:
    """Synthetic parameter in fixture; live weight/purity must be independently qualified."""
    if coin.instrument!="emami_coin" or gold18.instrument!="gold18g" or not assumption_ref:
        raise ValueError("specific matching coin and gold benchmark required")
    if max_skew < timedelta(0):
        raise ValueError("invalid skew")
    if not select_quote([coin],"emami_coin",cut,mode=mode,max_age=max_age).quote:
        return None
    if not select_quote([gold18],"gold18g",cut,mode=mode,max_age=max_age).quote:
        return None
    if abs(coin.effective_at-gold18.effective_at)>max_skew or coin.effective_at.date()!=gold18.effective_at.date():
        return None
    intrinsic=gold18.price_irr / D("0.75") * positive(fine_grams)
    gap=(coin.price_irr-intrinsic)/intrinsic*100
    return GapPoint(coin.effective_at.date(),gap,coin.instrument,mode,assumption_ref,
                    coin.version,gold18.version,max(coin.known_at,gold18.known_at),
                    max(coin.effective_at,gold18.effective_at))


def percentile(values: Sequence[Decimal], p) -> Decimal:
    p=dec(p)
    if not values or not D(0)<=p<=D(1):
        raise ValueError("nonempty percentile data and p in [0,1] required")
    ordered=sorted(dec(x) for x in values)
    k=(len(ordered)-1)*p
    low=int(k)
    if low==len(ordered)-1:
        return ordered[-1]
    return ordered[low]+(ordered[low+1]-ordered[low])*(k-low)


def coin_temperature(current: Optional[GapPoint], history: Iterable[GapPoint], cut: datetime,
                     *, mode: str, min_samples: Optional[int], min_coverage: Optional[Decimal]) -> dict:
    """90-calendar-day preceding history, same method/mode, unique day, no lookahead."""
    require_mode(mode); aware(cut)
    if (current is None or current.mode!=mode or current.known_at>cut
        or current.effective_at>cut or current.day!=cut.date()):
        return {"category":"UNKNOWN","reason":"CURRENT_UNAVAILABLE","mode":mode}
    if min_samples is None or min_coverage is None:
        return {"category":"UNKNOWN","reason":"COVERAGE_POLICY_UNSET","mode":mode}
    if type(min_samples) is not int or not 1<=min_samples<=90:
        raise ValueError("min_samples must be 1..90")
    min_coverage=dec(min_coverage)
    if not D(0)<min_coverage<=D(1):
        raise ValueError("invalid min coverage")
    start=current.day-timedelta(days=90)
    days={}
    for point in history:
        if (start<=point.day<current.day and point.known_at<=cut and point.effective_at<=cut
            and point.instrument==current.instrument and point.mode==mode
            and point.method_ref==current.method_ref):
            old=days.get(point.day)
            # Deterministic latest known version; duplicate rows do not inflate coverage.
            if old is None or (point.known_at,point.effective_at,point.coin_version,point.gold_version)>(old.known_at,old.effective_at,old.coin_version,old.gold_version):
                days[point.day]=point
    vals=[p.gap_pct for p in days.values()]
    n=len(vals); coverage=D(n)/90
    context={"gap_pct":current.gap_pct,"samples":n,"coverage":coverage,"window_start":start,
             "window_end_exclusive":current.day,"mode":mode,"method_ref":current.method_ref}
    if n<min_samples or coverage<min_coverage:
        return {**context,"category":"UNKNOWN","reason":"INSUFFICIENT_HISTORY"}
    p25,p75=percentile(vals,D(".25")),percentile(vals,D(".75"))
    category="LOW_RELATIVE" if current.gap_pct<p25 else "HIGH_RELATIVE" if current.gap_pct>p75 else "BALANCED_RELATIVE"
    return {**context,"category":category,"p25":p25,"p75":p75,"mean_gap_pct":sum(vals,D(0))/n,
            "interpretation":"Historical relative position only; not a trade signal or prediction."}


def risk_summary(summary: ValueSummary, *, concentration_threshold: Optional[Decimal]=None) -> dict:
    groups={}; liquidity={k:D(0) for k in sorted(VALID_LIQUIDITY)}
    for entry in summary.entries:
        if entry.value_irr is not None:
            groups[entry.group]=groups.get(entry.group,D(0))+entry.value_irr
            liquidity[entry.liquidity]+=entry.value_irr
    denom=summary.known_value_irr
    group_shares={k:v/denom*100 for k,v in groups.items()} if denom>0 else {}
    liq_shares={k:v/denom*100 for k,v in liquidity.items()} if denom>0 else {}
    warnings=[]
    if concentration_threshold is not None:
        t=dec(concentration_threshold)
        if not 0<t<=100:
            raise ValueError("invalid threshold")
        if summary.complete: # suppress overall claims if important missing
            warnings=[k for k,v in group_shares.items() if v>=t]
    return {"mode":summary.mode,"known_denominator_irr":denom,"complete":summary.complete,
            "missing":summary.missing,"group_values_irr":groups,"group_share_pct_of_known":group_shares,
            "liquidity_values_irr":liquidity,"liquidity_share_pct_of_known":liq_shares,
            "concentration_threshold_pct":concentration_threshold,"concentration_warnings":warnings,
            "warning_status":"UNKNOWN_COVERAGE" if not summary.complete else "DESCRIPTIVE",
            "liquidity_note":"User-provided or unknown; availability/restrictions are not inferred."}


@dataclass(frozen=True)
class ProfileVersion:
    owner: str
    version: int
    horizon: str
    liquidity_need: str
    volatility_tolerance: str
    unit_preference: str
    alert_consent: bool
    updated_at: datetime
    def __post_init__(self):
        if not self.owner or type(self.version) is not int or self.version<1:
            raise ValueError("invalid profile identity/version")
        if self.horizon not in {"short","medium","long","unknown"} or self.liquidity_need not in {"low","medium","high","unknown"} or self.volatility_tolerance not in {"low","medium","high","unknown"}:
            raise ValueError("invalid lightweight profile answer")
        if self.unit_preference not in {"IRR","TOMAN"} or type(self.alert_consent) is not bool:
            raise ValueError("invalid preference/consent")
        aware(self.updated_at)


@dataclass(frozen=True)
class AuditEvent:
    owner: str
    action: str
    object_kind: str
    old_version: Optional[int]
    new_version: int
    at: datetime


class Dossier:
    """In-memory functional reference only; caller principal must be authenticated outside."""
    def __init__(self, owner: str, *, mode: str):
        if not owner:
            raise ValueError("owner required")
        require_mode(mode)
        self._owner=owner; self._mode=mode
        self._profiles=[]; self._snapshots=[]; self._audit=[]
    def _authorize(self, principal):
        if principal!=self._owner:
            raise PermissionError("scope denied")
    def add_profile(self,principal: str,profile: ProfileVersion):
        self._authorize(principal)
        if profile.owner!=self._owner or profile.version!=len(self._profiles)+1 or (self._profiles and profile.updated_at<=self._profiles[-1].updated_at):
            raise ValueError("invalid profile append")
        self._profiles.append(profile)
        self._audit.append(AuditEvent(self._owner,"APPEND","PROFILE",profile.version-1 or None,profile.version,profile.updated_at))
    def add_snapshot(self,principal: str,snapshot: Snapshot):
        self._authorize(principal)
        if snapshot.owner!=self._owner or snapshot.mode!=self._mode or snapshot.version!=len(self._snapshots)+1 or (self._snapshots and snapshot.as_of<self._snapshots[-1].as_of):
            raise ValueError("invalid snapshot append")
        self._snapshots.append(snapshot)
        self._audit.append(AuditEvent(self._owner,"APPEND","SNAPSHOT",snapshot.version-1 or None,snapshot.version,snapshot.as_of))
    def history(self,principal: str):
        self._authorize(principal)
        return {"profiles":tuple(self._profiles),"snapshots":tuple(self._snapshots),"audit":tuple(self._audit),"mode":self._mode}


@dataclass(frozen=True)
class AlertRule:
    owner: str
    rule_id: str
    version: int
    metric: str
    threshold: Decimal
    direction: str
    cooldown: timedelta
    def __post_init__(self):
        if not self.owner or not self.rule_id or type(self.version) is not int or self.version<1:
            raise ValueError("rule identity/version required")
        if self.metric not in {"gold18g_price_irr","emami_coin_price_irr","usd_free_price_irr","coin_gap_pct","concentration_pct"}:
            raise ValueError("unsupported alert metric")
        if self.direction not in {"ABOVE","BELOW"} or self.cooldown<timedelta(0):
            raise ValueError("invalid alert rule")
        t=dec(self.threshold)
        if self.metric.endswith("price_irr") and t<=0:
            raise ValueError("positive price threshold required")
        if self.metric=="concentration_pct" and not 0<=t<=100:
            raise ValueError("invalid concentration threshold")
        object.__setattr__(self,"threshold",t)


@dataclass(frozen=True)
class AlertState:
    rule_id: str
    rule_version: int
    owner: str
    last_side: Optional[bool]=None
    last_observation: Optional[str]=None
    last_at: Optional[datetime]=None
    last_trigger_at: Optional[datetime]=None


def evaluate_alert(rule: AlertRule, state: AlertState, *, value: Optional[Decimal],
                   observation_id: str, at: datetime, qualified: bool, consent: bool) -> tuple[AlertState, Optional[dict]]:
    """Edge-only, no first observation trigger, missing resets continuity.

    Qualified flag originates from vetted quote/complete derived metric; this
    function does not assert source rights/freshness itself. Notification is a
    descriptive event only; no delivery is attempted.
    """
    if (state.owner,state.rule_id,state.rule_version)!=(rule.owner,rule.rule_id,rule.version):
        raise ValueError("rule/state mismatch")
    aware(at)
    if not observation_id:
        raise ValueError("observation identifier required")
    if state.last_at is not None and at<=state.last_at:
        return state,None
    if not qualified or not consent or value is None:
        # Even a repeated observation ID must reset continuity after revocation.
        return AlertState(rule.rule_id,rule.version,rule.owner,None,observation_id,at,state.last_trigger_at),None
    if observation_id==state.last_observation:
        return state,None
    v=dec(value)
    side=v>=rule.threshold if rule.direction=="ABOVE" else v<=rule.threshold
    edge=state.last_side is False and side
    cooldown_ok=state.last_trigger_at is None or at-state.last_trigger_at>=rule.cooldown
    event=None
    triggered=state.last_trigger_at
    if edge and cooldown_ok:
        triggered=at
        event={"owner":rule.owner,"rule_id":rule.rule_id,"rule_version":rule.version,
               "observation_id":observation_id,"at":at,"metric":rule.metric,"value":v,
               "threshold":rule.threshold,"direction":rule.direction,"kind":"DESCRIPTIVE_THRESHOLD_CROSSING"}
    return AlertState(rule.rule_id,rule.version,rule.owner,side,observation_id,at,triggered),event


def jsonable(value):
    """Serialize exact decimals as strings; never silently coerce to float."""
    if isinstance(value,Decimal): return str(value)
    if isinstance(value,(datetime,date)): return value.isoformat()
    if isinstance(value,timedelta): return value.total_seconds()
    if is_dataclass(value): return jsonable(asdict(value))
    if isinstance(value,Mapping): return {str(k):jsonable(v) for k,v in value.items()}
    if isinstance(value,(tuple,list)): return [jsonable(v) for v in value]
    return value


def fixture_quote(instrument: str, price, when: datetime, *, source: str="SYNTHETIC_FIXTURE",
                  version: Optional[str]=None) -> Quote:
    """Not a live quote. No use of actual Iran market prices is claimed."""
    _,unit,kind=ASSETS[instrument]
    return Quote(instrument,dec(price),unit,kind,source,when,when,when,
                 version or f"{source}:{instrument}:{when.isoformat()}","SYNTHETIC")


def sample_fixture() -> dict:
    """All values hypothetical (including the assumed coin fine-gold mass)."""
    t=datetime(2026,1,1,12,tzinfo=UTC)
    prior=t-timedelta(days=30)
    owner="synthetic-person"
    quotes=[fixture_quote("gold18g","5000000",t),fixture_quote("emami_coin","55000000",t),fixture_quote("usd_free","100000",t)]
    older=[fixture_quote("gold18g","4000000",prior),fixture_quote("emami_coin","45000000",prior),fixture_quote("usd_free","90000",prior)]
    def snap(at,v):
        return Snapshot(owner,v,at,(
            Holding("dep-1","bank","manual-bank",at,"conditional",manual_value_irr=D("100000000")),
            Holding("gold-1","gold18g","gold-home",at,"unknown",quantity=D("3"),unit="gram"),
            Holding("coin-1","emami_coin","gold-home",at,"unknown",quantity=D("1"),unit="coin"),
            Holding("usd-1","usd_free","cash-home",at,"unknown",quantity=D("100"),unit="USD"),
        ),"SYNTHETIC")
    # 7.5 hypothetical grams of pure gold gives a simple intrinsic of 10x 18k gram price.
    fine=D("7.5"); method="SYNTHETIC_ASSUMPTION_NOT_REAL_COIN_SPEC"
    hist=[]
    for i in range(90,0,-1):
        at=t-timedelta(days=i)
        g=fixture_quote("gold18g","5000000",at)
        coin=fixture_quote("emami_coin",D("50000000")*(1+D(i%10)/100),at)
        hist.append(coin_gap(coin,g,at,mode="SYNTHETIC",fine_grams=fine,assumption_ref=method,max_age=timedelta(days=1)))
    current=coin_gap(quotes[1],quotes[0],t,mode="SYNTHETIC",fine_grams=fine,assumption_ref=method,max_age=timedelta(days=1))
    return {"mode":"SYNTHETIC","snapshot":snap(t,2),"prior_snapshot":snap(prior,1),
            "quotes":quotes,"prior_quotes":older,"current_gap":current,"gap_history":hist,
            "coin_assumption_ref":method,"coin_fine_grams":fine,"max_age":timedelta(days=1),
            "sample_only_notice":"Hypothetical reference values; not actual prices, balances or historical source evidence."}
