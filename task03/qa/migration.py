"""Hypothetical migration rehearsal only. Production v1 parser remains strict."""
from copy import deepcopy
import re
from contracts.canonical import validate_versioned_record, VERSION
HYPOTHETICAL="1.1.0"
def rehearse(record):
    validate_versioned_record(record)
    new=deepcopy(record)
    new["schema_version"]=HYPOTHETICAL
    new["qa_optional_note"]=None
    return new
def read_rehearsal(record):
    if type(record) is not dict or record.get("schema_version")!=HYPOTHETICAL:raise ValueError("unsupported rehearsal version")
    r=deepcopy(record)
    note=r.pop("qa_optional_note",None)
    if note is not None and (type(note) is not str or len(note)>128):raise ValueError("invalid rehearsal field")
    r["schema_version"]=VERSION;validate_versioned_record(r)
    return {"schema_version":HYPOTHETICAL,"record":r,"qa_optional_note":note}
def read_current(record):
    try:return {"status":"OK","record":deepcopy(validate_versioned_record(record))}
    except ValueError:
        if isinstance(record,dict) and isinstance(record.get("schema_version"),str) and record["schema_version"]!=VERSION:
            v=record["schema_version"]
            future=bool(re.fullmatch(r"[0-9]{1,6}\.[0-9]{1,6}\.[0-9]{1,6}",v)) and tuple(map(int,v.split(".")))>(1,0,0)
            return {"status":"UnsupportedFutureVersion" if future else "UnsupportedVersion","message_fa":"نسخه فایل با این برنامه سازگار نیست؛ فایل اصلی بدون تغییر حفظ شد."}
        return {"status":"CorruptedPayload","message_fa":"ساختار فایل معتبر نیست."}
