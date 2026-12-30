"""Per-market calendar evidence from explicit, versioned *synthetic* config.
No official dates inferred, no market closure asserted where config coverage ends.
"""
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import json
from contracts.canonical import utc

CALENDAR_FILE=Path(__file__).with_name("market-calendar-fixture.json")

def load_calendar(path=CALENDAR_FILE):
    data=json.loads(Path(path).read_text())
    if data["mode"]!="SYNTHETIC_NOT_OFFICIAL" or data["timezone"]!="Asia/Tehran":
        raise ValueError("fixture calendar only")
    if data["schema_version"]!="1.0.0" or not data["calendar_version"]:raise ValueError("calendar version")
    if date.fromisoformat(data["valid_from"])>date.fromisoformat(data["valid_through"]):
        raise ValueError("invalid validity")
    for market in data["markets"].values():
        days=market["weekdays"]
        if len(set(days))!=len(days) or any(type(d) is not int or d not in range(7) for d in days):
            raise ValueError("weekdays")
        for day in market["exceptions"]:
            if not date.fromisoformat(data["valid_from"])<=date.fromisoformat(day)<=date.fromisoformat(data["valid_through"]):raise ValueError("exception outside validity")
        for sessions in [market["sessions"],*market["exceptions"].values()]:
            prev=0
            for start,end in sessions:
                a,b=_minute(start),_minute(end)
                if not 0<=prev<=a<b<=1440:raise ValueError("invalid or overlapping sessions")
                prev=b
    return data

def _minute(t):
    if t=="24:00":return 1440
    if len(t)!=5:raise ValueError("invalid session clock")
    parsed=time.fromisoformat(t)
    return 60*parsed.hour+parsed.minute

def sessions_for(calendar,market,day):
    if type(day) is not date:raise ValueError("date only")
    if market not in calendar["markets"]:return None
    if not date.fromisoformat(calendar["valid_from"])<=day<=date.fromisoformat(calendar["valid_through"]):return None
    c=calendar["markets"][market]
    return c["exceptions"].get(day.isoformat(),c["sessions"] if day.weekday() in c["weekdays"] else [])
    
def _at(day,minute,tz):return datetime.combine(day,time.min,tz)+timedelta(minutes=minute)
def z(d):return d.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")

def classify(calendar,market,cut):
    at=utc(cut);tz=ZoneInfo(calendar["timezone"]);d=at.astimezone(tz).date()
    today=sessions_for(calendar,market,d)
    result={"market":market,"state":"UNKNOWN","next_expected_at":None,"last_close_at":None,"calendar_version":calendar["calendar_version"],"mode":calendar["mode"]}
    if today is None:return result
    for start,end in today:
        if _at(d,_minute(start),tz)<=at<_at(d,_minute(end),tz):
            result["state"]="OPEN";return result
    result["state"]="CLOSED"
    for i in range(0,32):
        day=d+timedelta(days=i);sessions=sessions_for(calendar,market,day)
        if sessions is None:break
        for start,end in sessions:
            start_dt=_at(day,_minute(start),tz)
            if start_dt>at:
                result["next_expected_at"]=z(start_dt);break
        if result["next_expected_at"]:break
    for i in range(0,32):
        day=d-timedelta(days=i);sessions=sessions_for(calendar,market,day)
        if sessions is None:break
        for start,end in reversed(sessions):
            end_dt=_at(day,_minute(end),tz)
            if end_dt<=at:
                result["last_close_at"]=z(end_dt);break
        if result["last_close_at"]:break
    if not result["last_close_at"] or not result["next_expected_at"]:result["state"]="UNKNOWN"
    return result
