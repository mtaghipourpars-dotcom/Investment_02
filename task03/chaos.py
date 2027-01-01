"""T03.02 deterministic fault injection. Synthetic-only, no live market or rights inference."""
from copy import deepcopy
from fractions import Fraction
from datetime import timedelta
from contracts.adapter import FixtureAdapter, ReceiptLedger
from contracts.canonical import comparable, integer, qty, utc, validate_asset, validate_observation, PRICE_TYPES

class CircuitBreaker:
    """One replay source; explicit replay clock, no sleeping/network/retries."""
    def __init__(self, failures=2, cooldown_seconds=60):
        self.limit=integer(failures,1);self.cooldown=integer(cooldown_seconds,1)
        self.failures=0;self.retry_at=None;self.probe=False;self.clock=None
    def permit(self, cut):
        now=utc(cut)
        if self.clock is not None and now<self.clock:raise ValueError("replay clock rewind")
        self.clock=now
        if self.retry_at is None:return True
        if now<self.retry_at or self.probe:return False
        self.probe=True;return True
    def failure(self):
        if self.clock is None:raise ValueError("permit required")
        self.failures+=1
        if self.probe or self.failures>=self.limit:
            self.retry_at=self.clock+timedelta(seconds=self.cooldown)
        self.probe=False
    def success(self):
        self.failures=0;self.retry_at=None;self.probe=False

def factor_ten(current, previous):
    """Diagnostic: 8–12x or 0.08–0.12x directed ratio; quarantine for review, never correct automatically."""
    if not comparable(current,previous) or previous["is_anomaly"] or current["value"] is None or previous["value"] is None:return False
    a,b=current["value"],previous["value"]
    return b>0 and (8*b<=a<=12*b or 8*b<=100*a<=12*b)

def triangulate_gold(*, usd_irr_per_usd, international_usd_per_troy_ounce, local_irr_per_gram_18k):
    """Exact-unit diagnostic, synthetic 18K gold only; not a substitute/approval of independent quotes."""
    fx=integer(usd_irr_per_usd,1)
    local=integer(local_irr_per_gram_18k,1)
    international=qty(international_usd_per_troy_ounce)
    if international<=0:raise ValueError("positive ounce price")
    theoretical=international*fx*Fraction(750,1000)/Fraction("31.1034768")
    deviation=(local-theoretical)/theoretical
    return {"role":"DIAGNOSTIC_ONLY","theoretical_irr_per_gram_18k":theoretical,"relative_deviation":deviation,"may_publish_quote":False}

class ReplayGate:
    def __init__(self,max_valuation_age_seconds=259200,max_receipt_delay_seconds=120):
        self.ledger=ReceiptLedger();self.breaker=CircuitBreaker();self.last={}
        self.bound=integer(max_valuation_age_seconds,1);self.delay=integer(max_receipt_delay_seconds,1)
    def read(self,asset,basis,cut,row=None,transport="OK"):
        """Every fault returns either bounded previous verified rate or unknown, never fake zero.
        'verified' means structural/synthetic policy pass, not source independence.
        """
        validate_asset(asset);now=utc(cut)
        if basis not in PRICE_TYPES or basis=="MANUAL_ESTIMATE":raise ValueError("market basis required")
        if transport not in ("OK","429","TIMEOUT"):raise ValueError("unknown synthetic transport")
        key=(asset["asset_id"],basis)
        prior=self.last.get(key)
        def output(reason, state="UNKNOWN", current=None, allow_prior=True):
            result={"reason":reason,"state":state,"price_irr":None,"as_of":None,"market_history":"DISABLED",
                    "last_verified":None,"diagnostic_only":True}
            if allow_prior and prior is not None and prior["asset"]==asset and utc(prior["known_at"])<=now:
                if current is None or comparable(prior,current):
                    result["last_verified"]={"effective_at":prior["effective_at"],"price_irr":prior["value"]}
                    age=(now-utc(prior["effective_at"])).total_seconds()
                    if age<=self.bound:
                        result.update(state="LAST_VERIFIED_ESTIMATE",price_irr=prior["value"],as_of=prior["effective_at"])
            return result
        if not self.breaker.permit(cut):return output("CIRCUIT_OPEN")
        if transport!="OK":
            self.breaker.failure();return output(transport)
        raw=FixtureAdapter({asset["asset_id"]:row} if row is not None else {}).read(asset,cut)
        if raw["status"]!="NORMALIZED":
            # malformed responses do not prove transport unhealthy, but do not reset circuit.
            self.breaker.failure();return output(raw["status"])
        obs=raw["observation"]
        if obs["price_type"]!=basis:
            self.breaker.failure();return output("BASIS_MISMATCH")
        try:
            added=self.ledger.append(obs)
        except ValueError:
            self.breaker.failure();return output("IMMUTABLE_REVISION_CONFLICT",current=obs)
        if not added:
            self.breaker.success();return output("DUPLICATE_REVISION",current=obs)
        if prior is not None and comparable(obs,prior):
            if utc(obs["effective_at"])<utc(prior["effective_at"]):
                self.breaker.success();return output("OUT_OF_ORDER",current=obs)
            if factor_ten(obs,prior):
                self.breaker.success();return output("UNIT_FACTOR_TEN_SUSPECTED",current=obs)
        delay=(utc(obs["received_at"])-utc(obs["effective_at"])).total_seconds()
        if delay>self.delay:
            self.breaker.success();return output("RECEIPT_DELAY",current=obs)
        if obs["freshness_status"]!="FRESH":
            self.breaker.success();return output("STALE_RECEIPT",current=obs)
        if obs["market_session"]!="OPEN":
            # No authoritative calendar here; never mislabel closed as open or fresh.
            self.breaker.success();return output("SESSION_EVIDENCE_REQUIRED",current=obs)
        if prior is not None and comparable(obs,prior) and obs["effective_at"]==prior["effective_at"] and obs["value"]!=prior["value"]:
            self.breaker.success();return output("SAME_TIME_DIFFERENT_PRICE",current=obs)
        self.last[key]=deepcopy(obs);self.breaker.success()
        return {"reason":"SYNTHETIC_POLICY_PASS","state":"FRESH_FIXTURE","price_irr":obs["value"],
                "as_of":obs["effective_at"],"market_history":"QUALIFIED_FIXTURE","last_verified":None,"diagnostic_only":True}
