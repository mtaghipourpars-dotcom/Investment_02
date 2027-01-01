"""Candidate-only ports for server projections and strictly synthetic role administration."""
import json, os, re, secrets, sqlite3, subprocess
from pathlib import Path
import anyio
from fastapi import Request
from fastapi.routing import APIRoute
from starlette.concurrency import run_in_threadpool
from backend import ledger_store
from backend.api import compute, ENGINE, MAX_BODY
from backend.store import Fault, valid_credentials, password_hash, now, digest
from web_server import STATES

ROLES = ("ADMIN", "NORMAL", "PROFESSIONAL")
def install_roles(store):
    with store.connect(True) as c:
        c.execute("CREATE TABLE IF NOT EXISTS studio_roles(owner TEXT PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE, role TEXT NOT NULL CHECK(role IN ('ADMIN','NORMAL','PROFESSIONAL')))")
def role(c, owner):
    row = c.execute("SELECT role FROM studio_roles WHERE owner=?", (owner,)).fetchone()
    return row[0] if row else "NORMAL"
def token(req):
    h = req.headers.get("authorization", "")
    return h[7:] if h.startswith("Bearer ") else ""
def require(store, req, allowed=None):
    owner = store.authenticate(token(req))
    with store.connect() as c:
        r = role(c, owner)
    if allowed and r not in allowed:
        raise Fault(403, "ROLE_FORBIDDEN")
    return owner, r
def create_account(store, alias, password, selected, actor=None):
    valid_credentials(alias, password)
    if selected not in ROLES: raise Fault(400, "INVALID_ROLE")
    owner, salt = secrets.token_hex(16), os.urandom(16)
    verifier = password_hash(password, salt)
    try:
        with store.connect(True) as c:
            if actor is None:
                if selected != "ADMIN" or c.execute("SELECT 1 FROM studio_roles WHERE role='ADMIN'").fetchone(): raise Fault(409,"ADMIN_EXISTS")
            elif role(c, actor) != "ADMIN": raise Fault(403,"ROLE_FORBIDDEN")
            c.execute("INSERT INTO users VALUES(?,?,?,?,?)", (owner, alias, salt, verifier, now()))
            c.execute("INSERT INTO studio_roles VALUES(?,?)", (owner, selected))
            store.event(c, owner, "ACCOUNT_CREATED", 0)
            store.event(c, owner, "ROLE_ASSIGNED_"+selected, 0)
            if actor: store.event(c, actor, "ADMIN_CREATED_ACCOUNT", 0)
    except sqlite3.IntegrityError: raise Fault(409,"ALIAS_UNAVAILABLE")
    return {"alias":alias,"role":selected}

async def strict_body(req, keys):
    if req.headers.get("content-type","").split(";")[0]!="application/json":raise Fault(415,"JSON_REQUIRED")
    if req.headers.get("transfer-encoding") is not None:raise Fault(400,"INVALID_BODY")
    try:size=int(req.headers.get("content-length","0"))
    except ValueError:raise Fault(400,"INVALID_BODY")
    if not 0<size<=MAX_BODY:raise Fault(413,"INVALID_SIZE")
    raw=bytearray()
    async for part in req.stream():
        raw.extend(part)
        if len(raw)>MAX_BODY:raise Fault(413,"INVALID_SIZE")
    def pairs(xs):
        d=dict(xs)
        if len(d)!=len(xs):raise ValueError()
        return d
    def invalid(_):raise ValueError()
    try:obj=json.loads(raw,object_pairs_hook=pairs,parse_constant=invalid)
    except (ValueError,RecursionError):raise Fault(400,"INVALID_JSON")
    if type(obj) is not dict or set(obj) not in keys:raise Fault(400,"INVALID_FIELDS")
    return obj

def projection(fit):
    """Server-owned display fields; frontend only formats/plots these."""
    b=fit.get("buckets")
    if b:
        fit["consumptiveRestricted"]=str(int(b["consumptive"])+int(b["restricted"]))
        denominator=int(b["investable"])
        # A zero lower bound caused entirely by unknown ownership is not a known zero.
        fit["ownedKnownDisplay"]=None if int(fit["ownedKnown"])==0 and fit["unknownInvestable"] else fit["ownedKnown"]
        fit["investableDisplay"]=None if denominator==0 and fit["unknownInvestable"] else b["investable"]
        fit["exposurePercent"]={k:(int(v)*10000//denominator)/100 for k,v in fit["exposure"].items()} if denominator else {}
    return fit

def ledger_fit(store, req, d):
    r=ledger_store.read_authenticated(store,token(req),d["state"])
    if r["revision"]!=d["ledger_revision"]:raise Fault(409,"REVISION_CONFLICT")
    summary=r["summary"]
    if not set(d["metadata"])<={h["holding_id"] for h in summary["portfolio"]["holdings"]}:raise Fault(400,"INVALID_INPUT")
    try:
        result=subprocess.run(["node",str(ENGINE)],input=json.dumps({"summary":summary,"metadata":d["metadata"],"profile":d["profile"]},ensure_ascii=False),encoding="utf-8",capture_output=True,timeout=10)
        if result.returncode:raise ValueError()
        return json.loads(result.stdout)["fit"]
    except subprocess.TimeoutExpired:raise Fault(503,"ENGINE_TIMEOUT")
    except (ValueError,TypeError,KeyError):raise Fault(400,"INVALID_ASSESSMENT")

def install(app):
    store=app.state.store
    install_roles(store)
    def add(path, fn, methods):
        app.router.routes.insert(0,APIRoute(path,fn,methods=methods,include_in_schema=False))
    def who(req:Request):
        _,r=require(store,req)
        return {"role":r,"mode":"SYNTHETIC_FIXTURES_ONLY"}
    def users(req:Request):
        require(store,req,("ADMIN",))
        with store.connect() as c:
            return {"users":[dict(x) for x in c.execute("SELECT u.alias,COALESCE(r.role,'NORMAL') AS role FROM users u LEFT JOIN studio_roles r ON u.id=r.owner ORDER BY u.alias LIMIT 1000")]}
    async def create(req:Request):
        actor,_=await run_in_threadpool(require,store,req,("ADMIN",))
        d=await strict_body(req,[{"alias","password","role","synthetic_consent"}])
        if d["synthetic_consent"] is not True:raise Fault(400,"CONSENT_REQUIRED")
        return await run_in_threadpool(create_account,store,d["alias"],d["password"],d["role"],actor)
    async def change(req:Request):
        actor,_=await run_in_threadpool(require,store,req,("ADMIN",))
        d=await strict_body(req,[{"alias","role"}])
        if type(d["alias"]) is not str or d["role"] not in ROLES:raise Fault(400,"INVALID_ROLE")
        def work():
            with store.connect(True) as c:
                if role(c,actor)!="ADMIN":raise Fault(403,"ROLE_FORBIDDEN")
                target=c.execute("SELECT id FROM users WHERE alias=?",(d["alias"],)).fetchone()
                if not target:raise Fault(404,"UNKNOWN_USER")
                o=target[0]
                if role(c,o)=="ADMIN" and d["role"]!="ADMIN" and c.execute("SELECT COUNT(*) FROM studio_roles WHERE role='ADMIN'").fetchone()[0]<=1:raise Fault(409,"LAST_ADMIN")
                c.execute("INSERT INTO studio_roles VALUES(?,?) ON CONFLICT(owner) DO UPDATE SET role=excluded.role",(o,d["role"]))
                store.event(c,o,"ROLE_ASSIGNED_"+d["role"],0)
                if o!=actor:store.event(c,actor,"ADMIN_ROLE_CHANGED",0)
            return {"alias":d["alias"],"role":d["role"]}
        return await run_in_threadpool(work)
    async def fit(req:Request):
        keys={"state","profile","metadata","synthetic_consent"}
        d=await strict_body(req,[keys|{"entries"},keys|{"ledger_revision"}])
        if d.pop("synthetic_consent") is not True:raise Fault(400,"CONSENT_REQUIRED")
        if type(d["state"]) is not str or d["state"] not in STATES or type(d["metadata"]) is not dict or len(d["metadata"])>100:raise Fault(400,"INVALID_INPUT")
        if "ledger_revision" in d:
            if type(d["ledger_revision"]) is not int or d["ledger_revision"]<0:raise Fault(400,"INVALID_INPUT")
            f=await anyio.to_thread.run_sync(lambda:ledger_fit(store,req,d),limiter=app.state.engine_limiter)
        else:
            f=(await anyio.to_thread.run_sync(lambda:compute(d),limiter=app.state.engine_limiter))["fit"]
        return {"mode":"SYNTHETIC_FIXTURES_ONLY","fit":projection(f),"personal_allocation":"BLOCKED_BY_GATE"}
    add("/api/backend/studio/role",who,["GET"])
    add("/api/backend/studio/users",users,["GET"])
    add("/api/backend/studio/users",create,["POST"])
    add("/api/backend/studio/roles",change,["POST"])
    add("/api/backend/studio/fit",fit,["POST"])
    # Authorize the real server endpoints, not just menu visibility.
    for path in ("/api/backend/outlook","/api/backend/research/{case}","/api/backend/erase"):
        original=next(r.endpoint for r in app.router.routes if isinstance(r,APIRoute) and r.path==path)
        if path.endswith("{case}"):
            def guarded_research(req:Request,case:str):
                require(store,req,("ADMIN","PROFESSIONAL"))
                return research_original(req,case)
            research_original=original
            add(path,guarded_research,["GET"])
        elif path.endswith("outlook"):
            outlook_original=original
            async def guarded_outlook(req:Request):
                await run_in_threadpool(require,store,req,("ADMIN","PROFESSIONAL"))
                return await outlook_original(req)
            add(path,guarded_outlook,["POST"])
        else:
            erase_original=original
            async def guarded_erase(req:Request):
                o,r=await run_in_threadpool(require,store,req)
                # Admin must first be demoted by an authorized admin. No check/delete race.
                if r=="ADMIN":raise Fault(409,"ADMIN_ERASE_REQUIRES_DEMOTION")
                return await erase_original(req)
            add(path,guarded_erase,["POST"])
