"""Financial domain calculations behind facade; synthetic only; no advice/returns.
Uses QA projection/precision, separate benchmark history from private portfolio.
"""
from datetime import timedelta
from fractions import Fraction
from zoneinfo import ZoneInfo
from contracts.canonical import comparable, validate_observation, utc, total_irr
from qa.precision import shares, equivalent
from market_calendar import sessions_for, classify

ASSET_LABELS={"CASH":"وجه نقد","BANK_DEPOSIT":"سپرده بانکی","GOLD_18K":"طلای ۱۸ عیار","GOLD_COIN":"سکه","FOREIGN_CURRENCY":"ارز","USDT":"تتر","PROPERTY":"مسکن","VEHICLE":"خودرو","EQUITY":"سهام","ETF":"صندوق بورسی","OPEN_END_FUND":"صندوق صدور و ابطال"}
LIQ_LABELS={"FAST":"وجه نقد","CONDITIONAL":"مشروط به امکان فروش","SLOW":"احتمالاً زمان‌بر","UNKNOWN":"نقدشوندگی نامشخص"}
LIQ_METHOD={"CASH":"FAST","BANK_DEPOSIT":"UNKNOWN","GOLD_18K":"CONDITIONAL","GOLD_COIN":"CONDITIONAL","FOREIGN_CURRENCY":"CONDITIONAL","USDT":"CONDITIONAL","PROPERTY":"SLOW","VEHICLE":"SLOW","EQUITY":"UNKNOWN","ETF":"UNKNOWN","OPEN_END_FUND":"UNKNOWN"}

# Mechanism, not asserted settlement schedule or guaranteed availability.
LIQ_CONTEXT={
    "cash":"وجه نقد ثبت‌شده؛ دسترسی واقعی تأیید نشده است.",
    "deposit":"شرایط برداشت سپرده و جریمه احتمالی نامعلوم است.",
    "deposit_short":"شرایط برداشت سپرده کوتاه‌مدت باید از قرارداد بانک مشخص شود.",
    "deposit_long":"موعد برداشت و هزینه احتمالی شکستن سپرده بلندمدت تأیید نشده است.",
    "gold":"فروش فیزیکی، نرخ خرید و هزینه معامله وابسته به شرایط فروش است.",
    "equity_sample":"فروش منوط به امکان معامله؛ توقف نماد، صف، کارمزد و زمان تسویه بررسی نشده است.",
    "etf_fixed":"فروش واحد بورسی درآمد ثابت؛ امکان معامله، عمق بازار و تسویه تأیید نشده است.",
    "etf_gold":"فروش واحد بورسی طلا؛ نقدشوندگی و تسویه مانند طلای فیزیکی فرض نمی‌شود.",
    "etf_equity":"فروش واحد بورسی سهامی؛ نوسان، امکان معامله و تسویه بررسی نشده است.",
    "etf_leveraged":"ریسک اهرم و شرایط نقدشوندگی این صندوق جداگانه بررسی نشده؛ خط‌کش تاریخی غیرفعال است.",
    "fund_fixed":"ابطال واحد طبق شرایط صندوق؛ مبلغ نمایش‌داده‌شده قبل از هزینه احتمالی ابطال است و زمان پرداخت تأیید نشده است.",
    "fund_mixed":"ابطال واحد طبق شرایط صندوق؛ مبلغ نمایش‌داده‌شده قبل از هزینه احتمالی ابطال است و زمان پرداخت تأیید نشده است.",
}
def risk_summary(portfolio):
    class_values={};buckets={k:[] for k in LIQ_LABELS}
    unknown_value_count=0;unknown_liquidity_count=0;liquidity_details={}
    for row in portfolio["holdings"]:
        k=row["asset_class"];bucket=LIQ_METHOD[k];v=row["value_irr"]
        kind=row.get("asset_type");
        if kind in LIQ_CONTEXT:
            liquidity_details[kind]={"label":row.get("label",ASSET_LABELS[k]),"explanation":LIQ_CONTEXT[kind],"settlement_days":None,"cash_proceeds_irr":None}
        class_values.setdefault(k,[])
        if v is None:
            unknown_value_count+=1;continue
        class_values[k].append(v); buckets[bucket].append(v)
        if bucket=="UNKNOWN":unknown_liquidity_count+=1
    class_totals={k:total_irr(v) if v else None for k,v in class_values.items()}
    class_shares=shares(class_totals)
    bucket_totals={k:total_irr(v) for k,v in buckets.items()}
    bucket_shares=shares(bucket_totals)
    def ten(result,key):
        row=(result["shares"] or {}).get(key)
        return row["tenths"] if row is not None else None
    def label(result,key):
        return ((result["shares"] or {}).get(key) or {}).get("label_fa")
    status="PARTIAL" if unknown_value_count or unknown_liquidity_count else "SAMPLE"
    if not class_shares["known_total"]:status="UNAVAILABLE"
    return {"status":status,"label":"تمرکز فقط روی ارزش‌های معلوم؛ نقدشوندگی برآورد دسته‌ای است، نه توان قطعی فروش. شرایط سپرده معلوم نیست.",
            "liquidity_details":list(liquidity_details.values()),"denominator_known_irr":class_shares["known_total"],"unknown_value_count":unknown_value_count,
            "unknown_liquidity_count":unknown_liquidity_count,"assumption_label":"فرض نمونه؛ معاملات، قفل سپرده، هزینه یا زمان تسویه سنجیده نشده است.",
            "concentration":[{"asset_class":k,"label":ASSET_LABELS[k],"value_irr":v,"share_tenths":ten(class_shares,k),
                              "share_label":label(class_shares,k)} for k,v in sorted(class_totals.items())],
            "liquidity":[{"bucket":k,"label":LIQ_LABELS[k],"value_irr":v,"share_tenths":ten(bucket_shares,k),"share_label":label(bucket_shares,k)}
                         for k,v in bucket_totals.items()]}

def _complete_observed(p):
    c=p["holding_coverage"]
    return (p["total_value_known_irr"] is not None and c["total"]>0 and c["total"]==c["valued"]
            and not any(c["by_status"][x] for x in ("ESTIMATE","STALE_ESTIMATE","UNKNOWN")))

def _qualified(obs,cut):
    try:
        validate_observation(obs)
        return (obs["mode"]=="SYNTHETIC" and obs["delivery"]=="FIXTURE" and obs["freshness_status"]=="FRESH" and not obs["is_anomaly"]
                and obs["owner_scope"] is None and obs["market_session"]=="OPEN"
                and obs["value"] is not None and utc(obs["known_at"])<=utc(cut)
                and utc(obs["evaluated_at"])<=utc(cut)
                and 0<=(utc(cut)-utc(obs["effective_at"])).total_seconds()<=obs["max_age_seconds"])
    except (ValueError,TypeError,KeyError):return False

def _benchmark_identity(row,key):
    """Match exact instrument and basis. Official/other USD is not free-market USD."""
    try:
        asset=row["asset"]
        expected={"usd":("FOREIGN_CURRENCY","USD","USD","FREE_MARKET"),"gold":("GOLD_18K","GOLD18K","GRAM_18K","MARKET_MID")}[key]
        return (asset["market_id"]=="IR" and asset["asset_id"]=="IR:"+expected[1]
            and (asset["asset_class"],asset["instrument_code"],asset["unit"],row["price_type"])==expected and asset["coin_type"] is None)
    except (TypeError,KeyError):return False

def performance_summary(current,previous=None,benchmarks=None):
    """Two recorded portfolio values, not investment return. No cash flows inferred."""
    missing={"status":"UNAVAILABLE","label":"دو ثبت کامل و نرخ هم‌مبنای دلار و طلا لازم است؛ بازده سرمایه‌گذاری از اختلاف مبلغ مشخص نمی‌شود.",
             "value_change_irr":None,"start_irr":None,"end_irr":current["total_value_known_irr"],"comparators":[],"start_at":None,"end_at":current["as_of"],
             "return_percent":None}
    if any(row.get("asset_class") in {"EQUITY","ETF","OPEN_END_FUND"} for snap in (current,previous or {}) for row in snap.get("holdings",[])):
        missing["label"]="برای سهام و صندوق‌ها، ثبت رویدادهای شرکتی، سود نقدی، جریان وجه و تغییر تعداد واحد باید بررسی شود؛ مقایسه عملکرد هنوز معتبر نیست."
        missing["reason"]="SECURITY_EVENT_AND_CASHFLOW_HISTORY_UNVERIFIED";return missing
    if not previous or not _complete_observed(current) or not _complete_observed(previous):return missing
    if not utc(previous["as_of"])<utc(current["as_of"]):return missing
    a,b=previous["total_value_known_irr"],current["total_value_known_irr"];out=[]
    for key,label in (("usd","معادل دلار آزاد"),("gold","معادل گرم طلای ۱۸ عیار")):
        pair=(benchmarks or {}).get(key)
        valid=False;start=end=None
        if isinstance(pair,(tuple,list)) and len(pair)==2:
            x,y=pair
            valid=(_benchmark_identity(x,key) and _benchmark_identity(y,key)
                   and _qualified(x,previous["as_of"]) and _qualified(y,current["as_of"]) and comparable(x,y))
            if valid:
                try:start,end=equivalent(a,x["value"]),equivalent(b,y["value"])
                except ValueError:valid=False;start=end=None
        out.append({"asset_type":key,"label":label,"status":"SAMPLE" if valid else "UNAVAILABLE",
                    "start_units_scaled":start,"end_units_scaled":end,"delta_units_scaled":end-start if valid else None,
                    "scale":1_000_000,"start_rate_irr":x["value"] if valid else None,"end_rate_irr":y["value"] if valid else None})
    return {"status":"SAMPLE","label":"تغییر ارزش دو ثبت نمونه؛ واریز یا برداشت ممکن است علت تغییر باشد. این عدد بازده سرمایه‌گذاری یا پیش‌بینی نیست.",
            "start_irr":a,"end_irr":b,"value_change_irr":b-a,"comparators":out,"start_at":previous["as_of"],"end_at":current["as_of"],"return_percent":None}

def _percentile(ordered,p):
    rank=Fraction(len(ordered)-1)*p
    i=int(rank);frac=rank-i
    return Fraction(ordered[i])*(1-frac)+Fraction(ordered[min(i+1,len(ordered)-1)])*frac

def historical_ruler(current,history,calendar,market,cut,state):
    """Point-in-time same-basis 90-calendar-day descriptive price range.
    No intrinsic value or premium inference; no data rights/real history claims.
    """
    base={"position":None,"position_label":"موقعیت تاریخی قابل تعیین نیست","sample_count":0,"expected_days":None,"history_basis":"90_CALENDAR_DAYS_PRICE_ONLY"}
    try:
        validate_observation(current)
        if current["mode"]!="SYNTHETIC" or current["is_anomaly"] or current["value"] is None:return base
        if utc(current["evaluated_at"])>utc(cut) or utc(current["known_at"])>utc(cut):return base
        if state=="FRESH":
            if not _qualified(current,cut) or classify(calendar,market,cut)["state"]!="OPEN":return base
        elif state=="CLOSED":
            session=classify(calendar,market,cut)
            if (session["state"]!="CLOSED" or current["market_session"] not in ("CLOSED","HOLIDAY") or
                current["price_type"]!="MARKET_CLOSE" or current["effective_at"]!=session["last_close_at"] or
                current["freshness_status"] not in ("FRESH","STALE")):return base
        else:return base
        tz=ZoneInfo(calendar["timezone"]);as_day=utc(current["effective_at"]).astimezone(tz).date()
        expected=set()
        for n in range(1,91):
            day=as_day-timedelta(days=n);schedule=sessions_for(calendar,market,day)
            if schedule is None:return base
            if schedule:expected.add(day)
        base["expected_days"]=len(expected)
        seen={}
        for row in history:
            validate_observation(row)
            moment=utc(row["effective_at"]);day=moment.astimezone(tz).date()
            if (day not in expected or day in seen or not comparable(current,row) or
                row["freshness_status"]!="FRESH" or row["is_anomaly"] or row["value"] is None or
                utc(row["known_at"])>utc(current["effective_at"]) or
                utc(row["evaluated_at"])>utc(current["effective_at"]) or
                moment>=utc(current["effective_at"])):
                return base
            record_session=classify(calendar,market,row["effective_at"])
            if row["price_type"]=="MARKET_CLOSE":
                if record_session["state"]!="CLOSED" or record_session["last_close_at"]!=row["effective_at"] or row["market_session"]!="CLOSED":return base
            elif record_session["state"]!="OPEN" or row["market_session"]!="OPEN":return base
            seen[day]=row["value"]
        base["sample_count"]=len(seen)
        if len(seen)<30 or len(seen)*5<len(expected)*4:return base
        prices=sorted(seen.values());lower=_percentile(prices,Fraction(1,4));upper=_percentile(prices,Fraction(3,4))
        position="LOWER" if current["value"]<lower else "UPPER" if current["value"]>upper else "MIDDLE"
        base.update(position=position,position_label={"LOWER":"نزدیک بخش پایین دامنه نمونه","MIDDLE":"نزدیک بخش میانی دامنه نمونه","UPPER":"نزدیک بخش بالای دامنه نمونه"}[position])
        return base
    except (ValueError,TypeError,KeyError):return base
