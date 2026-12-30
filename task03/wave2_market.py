"""Wave 2 synthetic instruments, not actual market symbols, quotes or source approval."""
from fractions import Fraction
from contracts.canonical import validate_observation, utc, MAX_INT
TYPES = {
 "coin_bahar":("GOLD_COIN","BAHAR_AZADI","COIN","BAHAR_AZADI","physical_gold",1700000000,"سکه بهار آزادی"),
 "coin_half":("GOLD_COIN","HALF","COIN","HALF","physical_gold",980000000,"نیم‌سکه"),
 "coin_quarter":("GOLD_COIN","QUARTER","COIN","QUARTER","physical_gold",560000000,"ربع‌سکه"),
 "deposit_short":("BANK_DEPOSIT","DEPOSIT-SHORT","IRR",None,None,None,"سپرده کوتاه‌مدت"),
 "deposit_long":("BANK_DEPOSIT","DEPOSIT-LONG","IRR",None,None,None,"سپرده بلندمدت"),
 "equity_sample":("EQUITY","DEMO-EQUITY","SHARE",None,"equity_future_inactive",27500,"سهام (نمونه)"),
 "etf_fixed":("ETF","DEMO-ETF-FIXED","FUND_UNIT",None,"equity_future_inactive",120000,"صندوق بورسی درآمد ثابت (نمونه)"),
 "etf_gold":("ETF","DEMO-ETF-GOLD","FUND_UNIT",None,"equity_future_inactive",380000,"صندوق بورسی طلا (نمونه)"),
 "etf_equity":("ETF","DEMO-ETF-EQUITY","FUND_UNIT",None,"equity_future_inactive",47000,"صندوق بورسی سهامی (نمونه)"),
 "etf_leveraged":("ETF","DEMO-ETF-LEVERAGED","FUND_UNIT",None,"equity_future_inactive",72000,"صندوق بورسی اهرمی (نمونه)"),
 "fund_fixed":("OPEN_END_FUND","DEMO-FUND-FIXED","FUND_UNIT",None,"equity_future_inactive",1100000,"صندوق صدور و ابطال درآمد ثابت (نمونه)"),
 "fund_mixed":("OPEN_END_FUND","DEMO-FUND-MIXED","FUND_UNIT",None,"equity_future_inactive",2500000,"صندوق صدور و ابطال مختلط (نمونه)"),
}
WAVE2_SECURITIES=frozenset(k for k,v in TYPES.items() if v[0] in {"EQUITY","ETF","OPEN_END_FUND"})

def nav_gap(price,nav,cut):
    """Exact ratio expressed as signed basis points; no ranking, price substitution or signal."""
    try:
        for x in (price,nav):
            validate_observation(x)
            if (x["mode"]!="SYNTHETIC" or x["freshness_status"]!="FRESH" or x["is_anomaly"]
                or x["market_session"]!="OPEN" or x["value"] is None or utc(x["known_at"])>utc(cut)
                or utc(x["evaluated_at"])>utc(cut) or (utc(cut)-utc(x["effective_at"])).total_seconds()>x["max_age_seconds"]):
                return None
        if (price["asset"]!=nav["asset"] or price["asset"]["asset_class"]!="ETF" or
            price["price_type"]!="MARKET_MID" or nav["price_type"]!="NAV" or
            price["effective_at"]!=nav["effective_at"]):
            return None
        bp=round(Fraction(price["value"]-nav["value"],nav["value"])*10000)
        if abs(bp)>MAX_INT:return None
        return {"price_irr":price["value"],"nav_irr":nav["value"],"gap_basis_points":bp,
                "as_of":price["effective_at"],"label":"فاصله قیمت نمونه از ارزش خالص دارایی همان صندوق؛ نه توصیه معامله",
                "historical_gap_available":False}
    except (ValueError,TypeError,KeyError,ArithmeticError):
        return None

def historical_nav_gap(price, nav, pairs, calendar, market, cut):
    """Same 90-calendar-day/80%-sessions/minimum-30 quartile rule, exact paired gaps.
    Separate from absolute price history; synthetic only; no look-ahead or filling.
    """
    from datetime import timedelta
    from zoneinfo import ZoneInfo
    from market_calendar import sessions_for, classify
    from four_questions import _percentile
    result={"historical_gap_available":False,"gap_position":None,"gap_samples":0,"gap_expected":None}
    current=nav_gap(price,nav,cut)
    if current is None:return result
    # Explicitly qualified fictional classes only; leveraged/unknown fund excluded.
    if price["asset"]["instrument_code"] not in {TYPES[k][1] for k in ("etf_fixed","etf_gold","etf_equity")}:return result
    try:
        if classify(calendar,market,cut)["state"]!="OPEN":return result
        tz=ZoneInfo(calendar["timezone"])
        today=utc(price["effective_at"]).astimezone(tz).date()
        expected=set()
        for i in range(1,91):
            day=today-timedelta(days=i); sessions=sessions_for(calendar,market,day)
            if sessions is None:return result
            if sessions:expected.add(day)
        result["gap_expected"]=len(expected)
        observed={}
        for p,n in pairs:
            day=utc(p["effective_at"]).astimezone(tz).date()
            if (day not in expected or day in observed or p["asset"]!=price["asset"]
                or utc(p["effective_at"])>=utc(price["effective_at"])
                or utc(p["known_at"])>utc(price["effective_at"]) or utc(n["known_at"])>utc(price["effective_at"])
                or nav_gap(p,n,p["effective_at"]) is None
                or classify(calendar,market,p["effective_at"])["state"]!="OPEN"):
                return result
            observed[day]=Fraction(p["value"]-n["value"],n["value"])
        result["gap_samples"]=len(observed)
        if len(observed)<30 or len(observed)*5<len(expected)*4:return result
        vals=sorted(observed.values()); g=Fraction(price["value"]-nav["value"],nav["value"])
        low=_percentile(vals,Fraction(1,4));high=_percentile(vals,Fraction(3,4))
        result.update(historical_gap_available=True,gap_position="LOWER" if g<low else "UPPER" if g>high else "MIDDLE")
        return result
    except (ValueError,TypeError,KeyError,ArithmeticError):return result
