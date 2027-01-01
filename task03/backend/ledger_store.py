"""Owner-scoped append-only encrypted event and valuation journal.
Single SQLite transaction for revision, event, projections, idempotency and audit.
"""
import json,os,re,hmac,hashlib
from .store import canonical, now, Fault,digest
from .investment_ledger import normalize
from .ledger_valuation import project,POLICY
from facade import public_market,CUT
from .instrument_master import CATALOG,CATALOG_VERSION,search

SCHEMA="""
CREATE TABLE IF NOT EXISTS instrument_master_index(
 catalog_version TEXT NOT NULL, instrument_id TEXT NOT NULL, asset_id TEXT NOT NULL, metadata BLOB NOT NULL,
 PRIMARY KEY(catalog_version,instrument_id), UNIQUE(catalog_version,asset_id));
CREATE TABLE IF NOT EXISTS instrument_alias_index(
 catalog_version TEXT NOT NULL, instrument_id TEXT NOT NULL, namespace TEXT NOT NULL, alias TEXT NOT NULL,
 PRIMARY KEY(catalog_version,namespace,alias),
 FOREIGN KEY(catalog_version,instrument_id) REFERENCES instrument_master_index(catalog_version,instrument_id));
CREATE TABLE IF NOT EXISTS investment_ledger(
 owner TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 seq INTEGER NOT NULL CHECK(seq>0),
 request_key TEXT NOT NULL,
 fingerprint TEXT NOT NULL,
 previous TEXT NOT NULL,
 nonce BLOB NOT NULL UNIQUE,
 payload BLOB NOT NULL,
 created INTEGER NOT NULL,
 PRIMARY KEY(owner,seq), UNIQUE(owner,request_key));
"""
def install(store):
    with store.connect() as c:c.executescript(SCHEMA)
    # Catalog is a versioned shared read index; pin exact metadata to the executable
    # fixture edition. No provider archive, guessed ISIN, or user inputs copied.
    with store.connect(True) as c:
        for i in search():
            b=canonical(i);k=i["instrument_id"];a=i["asset"]["asset_id"]
            c.execute("INSERT OR IGNORE INTO instrument_master_index VALUES(?,?,?,?)",(CATALOG_VERSION,k,a,b))
            r=c.execute("SELECT asset_id,metadata FROM instrument_master_index WHERE catalog_version=? AND instrument_id=?",(CATALOG_VERSION,k)).fetchone()
            if r is None or r["asset_id"]!=a or r["metadata"]!=b:raise RuntimeError("instrument catalog drift")
            c.execute("INSERT OR IGNORE INTO instrument_alias_index VALUES(?,?,?,?)",(CATALOG_VERSION,k,"FIXTURE_CODE",i["asset"]["instrument_code"]))
        actual=c.execute("SELECT count(*) FROM instrument_master_index WHERE catalog_version=?",(CATALOG_VERSION,)).fetchone()[0]
        if actual!=len(CATALOG):raise RuntimeError("instrument catalog count")
def indexed_search(store,q):
    wanted={x["instrument_id"] for x in search(q)}
    with store.connect() as c:
        rows=c.execute("SELECT instrument_id,metadata FROM instrument_master_index WHERE catalog_version=? ORDER BY instrument_id",(CATALOG_VERSION,)).fetchall()
    result=[]
    for r in rows:
        if r["instrument_id"] not in wanted:continue
        row=json.loads(r["metadata"])
        if row not in search(r["instrument_id"]):raise Fault(409,"CATALOG_INTEGRITY_FAILURE")
        result.append(row)
    if len(result)!=len(wanted):raise Fault(409,"CATALOG_INTEGRITY_FAILURE")
    return result
def _load(store,c,owner):
    rows=c.execute("SELECT * FROM investment_ledger WHERE owner=? ORDER BY seq",(owner,)).fetchall()
    audits=c.execute("SELECT revision FROM events WHERE owner=? AND kind='LEDGER_EVENT' ORDER BY seq",(owner,)).fetchall()
    return _decode_rows(store,owner,rows,audits)
def _decode_rows(store,owner,rows,audits):
    results=[];prev="GENESIS"
    for seq,row in enumerate(rows,1):
        try:
            if row["seq"]!=seq or row["previous"]!=prev:raise ValueError()
            raw=store.aead.decrypt(row["nonce"],row["payload"],canonical(["ledger-v2",owner,seq,prev,row["request_key"],row["fingerprint"],row["created"]]))
            data=json.loads(raw)
            if data["event"]["seq"]!=seq or data["mark"]["revision"]!=seq:raise ValueError()
            results.append(data);prev=digest(row["nonce"]+row["payload"])
        except Exception:raise Fault(409,"LEDGER_INTEGRITY_FAILURE")
    # Cross-check existing append-only journal count for truncation and sequence.
    if [r["revision"] for r in audits]!=list(range(1,len(results)+1)):raise Fault(409,"LEDGER_INTEGRITY_FAILURE")
    return results,prev
def _auth(store,c,owner,token):
    if not isinstance(token,str) or not re.fullmatch(r"[A-Za-z0-9_-]{43}",token):raise Fault(401,"AUTH_REQUIRED")
    r=c.execute("SELECT owner FROM sessions WHERE hash=? AND expires>?",(digest(token.encode()),now())).fetchone()
    if not r or r["owner"]!=owner:raise Fault(401,"AUTH_REQUIRED")
def _mark(projected):
    return {"revision":projected["revision"],"schema_version":projected["schema_version"],"catalog_version":projected["catalog_version"],"policy_version":projected["policy_version"],
            "effective_date":projected["effective_date"],"positions":projected["positions"],"summary":{k:projected["summary"][k] for k in ("mode","state","portfolio","performance","risk")},
            **{k:projected[k] for k in ("cash_flows","movements","pending_actions","applied_actions","wave1_view_snapshot")}}
def read(store,owner,state="FRESH",revision=None):
    if state not in ("FRESH","STALE","CLOSED","ANOMALY","MISSING","MANUAL"):raise Fault(400,"INVALID_STATE")
    with store.connect() as c:
        c.execute("BEGIN")
        data,_=_load(store,c,owner)
    return _read_projection(data,state,revision)
def read_authenticated(store,token,state="FRESH"):
    if state not in ("FRESH","STALE","CLOSED","ANOMALY","MISSING","MANUAL"):raise Fault(400,"INVALID_STATE")
    if not isinstance(token,str) or not re.fullmatch(r"[A-Za-z0-9_-]{43}",token):raise Fault(401,"AUTH_REQUIRED")
    # Same bounded read connection already used by the assessment dossier. Take a
    # consistent SQL snapshot; release the lock before decrypting/serializing.
    with store._read_lock:
        c=store._reader;c.execute("BEGIN")
        try:
            session=c.execute("SELECT owner FROM sessions WHERE hash=? AND expires>?",(digest(token.encode()),now())).fetchone()
            if not session:raise Fault(401,"AUTH_REQUIRED")
            owner=session["owner"]
            rows=c.execute("SELECT * FROM investment_ledger WHERE owner=? ORDER BY seq",(owner,)).fetchall()
            audits=c.execute("SELECT revision FROM events WHERE owner=? AND kind='LEDGER_EVENT' ORDER BY seq",(owner,)).fetchall()
        finally:c.execute("ROLLBACK")
    data,_=_decode_rows(store,owner,rows,audits)
    return _read_projection(data,state,None)
def _read_projection(data,state,revision):
    if revision is not None:
        if type(revision) is not int or not 1<=revision<=len(data):raise Fault(404,"LEDGER_VERSION_NOT_FOUND")
        return {"record":data[revision-1],"revision":revision}
    events=[d["event"] for d in data]
    try:
        # Exact immutable FRESH projection from the atomic event commit. Rebuild
        # on other scenarios or any model version change. No private global cache.
        if state=="FRESH" and data and data[-1]["mark"]["catalog_version"]==CATALOG_VERSION and data[-1]["mark"]["policy_version"]==POLICY and "cash_flows" in data[-1]["mark"]:
            r=data[-1]["mark"];r["summary"]["market"]=public_market("FRESH",CUT)
        else:r=project(events,state)
    except (ValueError,TypeError,ArithmeticError,KeyError):raise Fault(409,"LEDGER_PROJECTION_FAILURE")
    r["events"]=events;r["dossier_versions"]=[{"revision":d["mark"]["revision"],"recorded_at":d["recorded_at"],
            "valuation_cut":d["mark"]["summary"]["portfolio"]["as_of"],"known_value_irr":d["mark"]["summary"]["portfolio"]["total_value_known_irr"],
            "economic_gain_irr":d["mark"]["summary"]["performance"]["economic_gain_irr"]} for d in data]
    return r
def append(store,owner,token,expected,key,raw):
    if type(expected) is not int or not 0<=expected<=500 or not isinstance(key,str) or not re.fullmatch(r"[A-Za-z0-9_-]{16,80}",key):raise Fault(400,"INVALID_REVISION_OR_KEY")
    try:event=normalize(raw)
    except (ValueError,TypeError,ArithmeticError,KeyError):raise Fault(400,"INVALID_LEDGER_EVENT")
    fp=hmac.digest(store.auditkey,canonical(event),"sha256").hex()
    with store.connect(True) as c:
        _auth(store,c,owner,token)
        data,prev=_load(store,c,owner)
        old=c.execute("SELECT seq,fingerprint FROM investment_ledger WHERE owner=? AND request_key=?",(owner,key)).fetchone()
        if old:
            if not hmac.compare_digest(fp,old["fingerprint"]):raise Fault(409,"IDEMPOTENCY_CONFLICT")
            return {"revision":old["seq"],"replayed":True}
        if len(data)!=expected:raise Fault(409,"REVISION_CONFLICT")
        if expected>=500:raise Fault(409,"LEDGER_LIMIT")
        seq=expected+1;event["seq"]=seq
        try:
            events=[d["event"] for d in data]+[event]
            result=project(events)
            if event["kind"]=="RESERVE":
                matches=[p for p in result["positions"] if any(a["allocation_id"]==event["allocation"]["allocation_id"] for a in p["allocations"])]
                if len(matches)!=1:raise ValueError("reservation source")
                e=matches[0]["envelope"]
                if e["shortfall_irr"]!=0 or e["timing_uncovered"]:raise ValueError("allocation unavailable")
            # No retroactive correction may turn a previously valid reservation
            # into an orphan: the shortfall is retained and displayed.
            if event["kind"]=="VOID" and data:
                prev_alloc={a["allocation_id"] for p in data[-1]["mark"]["positions"] for a in p.get("allocations",[])}
                now_alloc={a["allocation_id"] for p in result["positions"] for a in p["allocations"]}
                if prev_alloc-now_alloc:raise ValueError("release allocation before correction")
        except (ValueError,TypeError,ArithmeticError,KeyError):raise Fault(400,"LEDGER_EVENT_REJECTED")
        nonce=os.urandom(12);created=now()
        payload=store.aead.encrypt(nonce,canonical({"event":event,"mark":_mark(result),"recorded_at":created}),canonical(["ledger-v2",owner,seq,prev,key,fp,created]))
        c.execute("INSERT INTO investment_ledger VALUES(?,?,?,?,?,?,?,?)",(owner,seq,key,fp,prev,nonce,payload,created))
        store.event(c,owner,"LEDGER_EVENT",seq)
        return {"revision":seq,"replayed":False}
