"""Local synthetic-only dossier store. Not an identity provider or production security boundary."""
from contextlib import contextmanager
import hashlib, json, os, secrets, sqlite3
from datetime import datetime, timezone

def canonical(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
class Denied(Exception): pass
class Conflict(Exception): pass
class DossierStore:
    def __init__(self,path):
        self.path=path
        if not os.path.exists(path):
            fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
        with self.db() as c:
            c.executescript("""
            CREATE TABLE IF NOT EXISTS principal(id TEXT PRIMARY KEY, digest TEXT UNIQUE NOT NULL, revoked INTEGER NOT NULL DEFAULT 0);
            CREATE TABLE IF NOT EXISTS fact(owner TEXT NOT NULL REFERENCES principal(id), kind TEXT NOT NULL, version INTEGER NOT NULL,
            value TEXT NOT NULL, created TEXT NOT NULL, PRIMARY KEY(owner,kind,version));
            CREATE TABLE IF NOT EXISTS audit(owner TEXT NOT NULL REFERENCES principal(id), action TEXT NOT NULL, kind TEXT NOT NULL,
            version INTEGER NOT NULL, created TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS receipt(owner TEXT NOT NULL REFERENCES principal(id), key TEXT NOT NULL, request_hash TEXT NOT NULL,
            kind TEXT NOT NULL, version INTEGER NOT NULL, PRIMARY KEY(owner,key));
            """)
    @contextmanager
    def db(self):
        c=sqlite3.connect(self.path,timeout=5);c.row_factory=sqlite3.Row;c.execute("PRAGMA foreign_keys=ON")
        try:
            yield c
            c.commit()
        except BaseException:
            c.rollback();raise
        finally:c.close()
    @staticmethod
    def digest(token):
        if not isinstance(token,str) or len(token)<30:raise Denied("invalid local capability")
        return hashlib.sha256(token.encode()).hexdigest()
    def create_fixture_principal(self):
        token=secrets.token_urlsafe(32)
        with self.db() as c:c.execute("INSERT INTO principal(id,digest) VALUES(?,?)",(secrets.token_hex(16),self.digest(token)))
        return token
    def owner(self,c,token):
        row=c.execute("SELECT id FROM principal WHERE digest=? AND revoked=0",(self.digest(token),)).fetchone()
        if row is None:raise Denied("invalid local capability")
        return row["id"]
    def revoke(self,token):
        with self.db() as c:
            c.execute("BEGIN IMMEDIATE");owner=self.owner(c,token)
            c.execute("UPDATE principal SET revoked=1 WHERE id=?",(owner,))
            c.execute("INSERT INTO audit VALUES(?,?,?,?,?)",(owner,"revoke","session",0,datetime.now(timezone.utc).isoformat()))
    def save(self,token,kind,value,expected_version,key):
        if kind not in {"profile","holdings","alerts"} or not isinstance(value,dict) or value.get("mode")!="SYNTHETIC":
            raise ValueError("fixture-only data")
        allowed={"profile":{"mode","horizon","liquidity","volatility","display_unit","consent_alerts"},"holdings":{"mode","entries"},"alerts":{"mode","rules"}}[kind]
        if set(value)-allowed:raise ValueError("unexpected fixture field")
        if not isinstance(expected_version,int) or expected_version<0 or not isinstance(key,str) or not key or len(key)>128:raise ValueError("invalid version/key")
        payload=canonical(value)
        if len(payload)>65536:raise ValueError("payload too large")
        request_hash=hashlib.sha256(canonical([kind,expected_version,value]).encode()).hexdigest()
        with self.db() as c:
            c.execute("BEGIN IMMEDIATE")
            owner=self.owner(c,token)
            old=c.execute("SELECT request_hash,kind,version FROM receipt WHERE owner=? AND key=?",(owner,key)).fetchone()
            if old:
                if old["request_hash"]!=request_hash:raise Conflict("idempotency key conflict")
                return old["version"]
            v=c.execute("SELECT COALESCE(MAX(version),0) AS v FROM fact WHERE owner=? AND kind=?",(owner,kind)).fetchone()["v"]
            if v!=expected_version:raise Conflict("stale version")
            now=datetime.now(timezone.utc).isoformat();v+=1
            c.execute("INSERT INTO fact VALUES(?,?,?,?,?)",(owner,kind,v,payload,now))
            c.execute("INSERT INTO audit VALUES(?,?,?,?,?)",(owner,"save",kind,v,now))
            c.execute("INSERT INTO receipt VALUES(?,?,?,?,?)",(owner,key,request_hash,kind,v))
            if kind=="profile" and value.get("consent_alerts") is False:
                alert=c.execute("SELECT version,value FROM fact WHERE owner=? AND kind='alerts' ORDER BY version DESC LIMIT 1",(owner,)).fetchone()
                if alert and json.loads(alert["value"]).get("rules"):
                    av=alert["version"]+1
                    c.execute("INSERT INTO fact VALUES(?,?,?,?,?)",(owner,"alerts",av,canonical({"mode":"SYNTHETIC","rules":[]}),now))
                    c.execute("INSERT INTO audit VALUES(?,?,?,?,?)",(owner,"consent_withdrawal","alerts",av,now))
            return v
    def history(self,token,kind):
        if kind not in {"profile","holdings","alerts"}:raise ValueError("invalid kind")
        with self.db() as c:
            owner=self.owner(c,token)
            return [{"version":r["version"],"value":json.loads(r["value"]),"created":r["created"]} for r in c.execute("SELECT version,value,created FROM fact WHERE owner=? AND kind=? ORDER BY version",(owner,kind))]
    def audit_history(self,token):
        with self.db() as c:
            owner=self.owner(c,token)
            return [dict(r) for r in c.execute("SELECT action,kind,version,created FROM audit WHERE owner=? ORDER BY rowid",(owner,))]

    def backup(self,destination):
        """Fixture-only offline snapshot. Caller controls filesystem; no real user data."""
        fd=os.open(destination,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
        try:
            with self.db() as source:
                target=sqlite3.connect(destination)
                try:
                    source.backup(target)
                    target.execute("UPDATE principal SET revoked=1")
                    target.commit()
                    if target.execute("PRAGMA integrity_check").fetchone()[0]!="ok":raise ValueError("integrity failure")
                finally:target.close()
            with open(destination,"rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
        except BaseException:
            os.unlink(destination);raise

    @staticmethod
    def inspect_backup(path,expected_hash):
        """Integrity/row counts, no recovered session is usable. Not production restore."""
        with open(path,"rb") as f:
            if not secrets.compare_digest(hashlib.file_digest(f,"sha256").hexdigest(),expected_hash):raise ValueError("hash mismatch")
        from pathlib import Path
        c=sqlite3.connect(Path(path).resolve().as_uri()+"?mode=ro",uri=True)
        try:
            if c.execute("PRAGMA integrity_check").fetchone()[0]!="ok" or c.execute("PRAGMA foreign_key_check").fetchone() is not None:raise ValueError("invalid backup")
            if c.execute("SELECT count(*) FROM principal WHERE revoked=0").fetchone()[0]:raise ValueError("active session in backup")
            return {table:c.execute("SELECT count(*) FROM "+table).fetchone()[0] for table in ("principal","fact","audit","receipt")}
        finally:c.close()
