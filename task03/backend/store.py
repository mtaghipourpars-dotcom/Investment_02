"""Owner-scoped sandbox persistence. No real identities/financial data permitted."""
import hashlib,hmac,json,os,re,secrets,sqlite3,time,threading
from pathlib import Path
from contextlib import contextmanager
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

MODE='SYNTHETIC_FIXTURES_ONLY'
class Fault(Exception):
    def __init__(self,status,code): self.status=status;self.code=code

def canonical(x): return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def digest(x): return hashlib.sha256(x).hexdigest()
def now(): return int(time.time())
def token(): return secrets.token_urlsafe(32)
def password_hash(p,s): return hashlib.pbkdf2_hmac('sha256',p.encode(),s,600000)
def valid_credentials(name,password):
    if not isinstance(name,str) or not re.fullmatch(r'demo-[a-z0-9-]{3,48}',name) or not isinstance(password,str) or not 12<=len(password)<=128:
        raise Fault(400,'INVALID_DEMO_CREDENTIALS')

SCHEMA="""
CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY, alias TEXT UNIQUE NOT NULL, salt BLOB NOT NULL, verifier BLOB NOT NULL, created INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS sessions(hash TEXT PRIMARY KEY, owner TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE, expires INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS sessions_owner ON sessions(owner);
CREATE TABLE IF NOT EXISTS versions(owner TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE, revision INTEGER NOT NULL, nonce BLOB NOT NULL UNIQUE, payload BLOB NOT NULL, created INTEGER NOT NULL, PRIMARY KEY(owner,revision));
CREATE TABLE IF NOT EXISTS events(owner TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE, seq INTEGER NOT NULL, kind TEXT NOT NULL, revision INTEGER NOT NULL, at INTEGER NOT NULL, previous TEXT NOT NULL, mac TEXT NOT NULL, PRIMARY KEY(owner,seq));
CREATE TABLE IF NOT EXISTS requests(owner TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE, key TEXT NOT NULL, fingerprint TEXT NOT NULL, revision INTEGER NOT NULL, PRIMARY KEY(owner,key));
CREATE TABLE IF NOT EXISTS alerts(owner TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE, id TEXT NOT NULL, instrument TEXT NOT NULL, direction TEXT NOT NULL, threshold INTEGER NOT NULL, prior INTEGER, last_cut TEXT, PRIMARY KEY(owner,id));
CREATE TABLE IF NOT EXISTS notices(owner TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE, rule TEXT NOT NULL, cut TEXT NOT NULL, PRIMARY KEY(owner,rule,cut));
CREATE TABLE IF NOT EXISTS invoices(owner TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE, id TEXT PRIMARY KEY, plan TEXT NOT NULL, amount INTEGER NOT NULL, state TEXT NOT NULL, created INTEGER NOT NULL, UNIQUE(owner,id));
"""

class Store:
    def __init__(self,dir):
        self.dir=Path(dir);self.dir.mkdir(mode=0o700,parents=True,exist_ok=True)
        if self.dir.is_symlink(): raise RuntimeError('invalid data directory')
        self.db=self.dir/'sarang.sqlite3'; keypath=self.dir/'sandbox.key'
        if self.db.exists() and not keypath.exists(): raise RuntimeError('missing encryption key')
        try:
            fd=os.open(keypath,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        except FileExistsError: pass
        else:
            with os.fdopen(fd,'wb') as f:f.write(secrets.token_bytes(32))
        self.key=keypath.read_bytes()
        if len(self.key)!=32:raise RuntimeError('invalid key')
        self.aead=AESGCM(self.key);self.auditkey=hmac.digest(self.key,b'audit-v1','sha256')
        with self.connect() as c:
            c.execute('PRAGMA journal_mode=WAL');c.executescript(SCHEMA)
        if os.name!='nt':os.chmod(self.db,0o600)
        self._read_lock=threading.Lock();self._reader=sqlite3.connect(self.db,timeout=15,isolation_level=None,check_same_thread=False);self._reader.row_factory=sqlite3.Row
        self._reader.execute('PRAGMA query_only=ON')
    def close(self):
        with self._read_lock:self._reader.close()
    @contextmanager
    def connect(self,write=False):
        c=sqlite3.connect(self.db,timeout=15,isolation_level=None);c.row_factory=sqlite3.Row
        try:
            c.execute('PRAGMA foreign_keys=ON');c.execute('PRAGMA busy_timeout=15000');c.execute('PRAGMA secure_delete=ON')
            if write:c.execute('BEGIN IMMEDIATE')
            yield c
            if write:c.commit()
        except BaseException:
            if write:c.rollback()
            raise
        finally:c.close()
    def event(self,c,owner,kind,rev):
        a=c.execute('SELECT seq,mac FROM events WHERE owner=? ORDER BY seq DESC LIMIT 1',(owner,)).fetchone()
        seq=a['seq']+1 if a else 1; previous=a['mac'] if a else 'GENESIS'; at=now()
        mac=hmac.digest(self.auditkey,canonical([owner,seq,kind,rev,at,previous]),'sha256').hex()
        c.execute('INSERT INTO events VALUES(?,?,?,?,?,?,?)',(owner,seq,kind,rev,at,previous,mac))
    def register(self,name,password):
        valid_credentials(name,password);owner=secrets.token_hex(16);salt=os.urandom(16);v=password_hash(password,salt)
        try:
            with self.connect(True) as c:
                c.execute('INSERT INTO users VALUES(?,?,?,?,?)',(owner,name,salt,v,now()));self.event(c,owner,'ACCOUNT_CREATED',0)
        except sqlite3.IntegrityError:raise Fault(409,'ALIAS_UNAVAILABLE')
        return self.login(name,password)
    def login(self,name,password):
        valid_credentials(name,password)
        with self.connect() as c:u=c.execute('SELECT * FROM users WHERE alias=?',(name,)).fetchone()
        candidate=password_hash(password,u['salt'] if u else b'\x00'*16)
        if not u or not hmac.compare_digest(candidate,u['verifier']):raise Fault(401,'INVALID_CREDENTIALS')
        t=token()
        with self.connect(True) as c:
            c.execute('DELETE FROM sessions WHERE owner=? AND expires<=?',(u['id'],now()))
            # Bound demo session accumulation.
            c.execute('DELETE FROM sessions WHERE hash IN (SELECT hash FROM sessions WHERE owner=? ORDER BY expires DESC LIMIT -1 OFFSET 9)',(u['id'],))
            c.execute('INSERT INTO sessions VALUES(?,?,?)',(digest(t.encode()),u['id'],now()+3600));self.event(c,u['id'],'SESSION_CREATED',0)
        return {'token':t,'expires_in':3600,'alias':name,'mode':MODE}
    def authenticate(self,t):
        if not isinstance(t,str) or not re.fullmatch(r'[A-Za-z0-9_-]{43}',t):raise Fault(401,'AUTH_REQUIRED')
        with self.connect() as c:r=c.execute('SELECT owner FROM sessions WHERE hash=? AND expires>?',(digest(t.encode()),now())).fetchone()
        if not r:raise Fault(401,'AUTH_REQUIRED')
        return r['owner']
    def logout(self,owner,t):
        with self.connect(True) as c:
            c.execute('DELETE FROM sessions WHERE owner=? AND hash=?',(owner,digest(t.encode())));self.event(c,owner,'SESSION_REVOKED',0)
    def current(self,c,owner):
        return c.execute('SELECT COALESCE(MAX(revision),0) FROM versions WHERE owner=?',(owner,)).fetchone()[0]
    def save(self,owner,expected,key,raw,record,*,ledger_revision=None,session_token=None):
        if type(expected) is not int or expected<0 or not isinstance(key,str) or not re.fullmatch(r'[A-Za-z0-9_-]{16,80}',key):raise Fault(400,'INVALID_REVISION_OR_KEY')
        fp=hmac.digest(self.auditkey,canonical(raw),'sha256').hex()
        with self.connect(True) as c:
            if ledger_revision is not None:
                from .ledger_store import _auth,_load
                _auth(self,c,owner,session_token)
                data,_=_load(self,c,owner)
                if len(data)!=ledger_revision:raise Fault(409,'REVISION_CONFLICT')
            old=c.execute('SELECT * FROM requests WHERE owner=? AND key=?',(owner,key)).fetchone()
            if old:
                if not hmac.compare_digest(old['fingerprint'],fp):raise Fault(409,'IDEMPOTENCY_CONFLICT')
                return {'revision':old['revision'],'replayed':True}
            rev=self.current(c,owner)
            if expected!=rev:raise Fault(409,'REVISION_CONFLICT')
            if rev>=100:raise Fault(409,'VERSION_LIMIT')
            rev+=1;nonce=os.urandom(12);blob=self.aead.encrypt(nonce,canonical(record),canonical([owner,rev,'v1']))
            c.execute('INSERT INTO versions VALUES(?,?,?,?,?)',(owner,rev,nonce,blob,now()))
            c.execute('INSERT INTO requests VALUES(?,?,?,?)',(owner,key,fp,rev));self.event(c,owner,'ASSESSMENT_SAVED',rev)
            return {'revision':rev,'replayed':False}
    def read(self,owner,rev=None):
        with self.connect() as c:
            if rev is None:rev=self.current(c,owner)
            r=c.execute('SELECT * FROM versions WHERE owner=? AND revision=?',(owner,rev)).fetchone()
        if not r:
            if rev==0:return {'revision':0,'record':None}
            raise Fault(404,'VERSION_NOT_FOUND')
        try:record=json.loads(self.aead.decrypt(r['nonce'],r['payload'],canonical([owner,rev,'v1'])))
        except Exception:raise Fault(409,'CORRUPTED_RECORD')
        return {'revision':rev,'record':record,'at':r['created']}
    def authenticated_latest(self,t,raw=False):
        """One snapshot and one connection for the dominant authenticated read."""
        if not isinstance(t,str) or not re.fullmatch(r'[A-Za-z0-9_-]{43}',t):raise Fault(401,'AUTH_REQUIRED')
        with self._read_lock:
            r=self._reader.execute("""SELECT s.owner,v.revision,v.nonce,v.payload,v.created
                FROM sessions s LEFT JOIN versions v ON v.owner=s.owner
                AND v.revision=(SELECT MAX(revision) FROM versions WHERE owner=s.owner)
                WHERE s.hash=? AND s.expires>?""",(digest(t.encode()),now())).fetchone()
        if not r:raise Fault(401,'AUTH_REQUIRED')
        if r['revision'] is None:return b'{"revision":0,"record":null}' if raw else {'revision':0,'record':None}
        try:plain=self.aead.decrypt(r['nonce'],r['payload'],canonical([r['owner'],r['revision'],'v1']))
        except Exception:raise Fault(409,'CORRUPTED_RECORD')
        if raw:return b'{"revision":'+str(r['revision']).encode()+b',"at":'+str(r['created']).encode()+b',"record":'+plain+b'}'
        return {'revision':r['revision'],'record':json.loads(plain),'at':r['created']}
    def history(self,owner):
        with self.connect() as c:
            return [dict(r) for r in c.execute('SELECT revision,created FROM versions WHERE owner=? ORDER BY revision DESC',(owner,))]
    def audit(self,owner):
        with self.connect() as c:rows=[dict(r) for r in c.execute('SELECT * FROM events WHERE owner=? ORDER BY seq',(owner,))]
        prev='GENESIS'
        for i,r in enumerate(rows,1):
            calc=hmac.digest(self.auditkey,canonical([owner,i,r['kind'],r['revision'],r['at'],prev]),'sha256').hex()
            if r['seq']!=i or r['previous']!=prev or not hmac.compare_digest(calc,r['mac']):raise Fault(409,'AUDIT_INTEGRITY_FAILURE')
            prev=r['mac'];r.pop('owner');r.pop('previous');r.pop('mac')
        return rows
    def erase(self,owner):
        with self.connect(True) as c:c.execute('DELETE FROM users WHERE id=?',(owner,))
    def rule(self,owner,instrument,direction,threshold):
        from .instrument_master import CATALOG
        if not isinstance(instrument,str) or instrument not in CATALOG or CATALOG[instrument]['manual'] or instrument=='eur' or direction not in ('ABOVE','BELOW') or type(threshold) is not int or not 0<threshold<10**13:raise Fault(400,'INVALID_RULE')
        rid=secrets.token_hex(16)
        with self.connect(True) as c:
            if c.execute('SELECT COUNT(*) FROM alerts WHERE owner=?',(owner,)).fetchone()[0]>=20:raise Fault(409,'RULE_LIMIT')
            c.execute('INSERT INTO alerts VALUES(?,?,?,?,?,NULL,NULL)',(owner,rid,instrument,direction,threshold));self.event(c,owner,'RULE_CREATED',0)
        return {'id':rid}
    def poll(self,owner,items,cut):
        with self.connect(True) as c:
            for r in c.execute('SELECT * FROM alerts WHERE owner=?',(owner,)).fetchall():
                x=next((x for x in items if x['asset_type']==r['instrument']),None)
                if not x or x['status']!='FRESH' or not x['rate_irr'] or r['last_cut'] and cut<=r['last_cut']:continue
                rate=x['rate_irr'];prior=r['prior'];t=r['threshold']
                crossed=prior is not None and (prior<t<=rate if r['direction']=='ABOVE' else prior>t>=rate)
                c.execute('UPDATE alerts SET prior=?,last_cut=? WHERE owner=? AND id=?',(rate,cut,owner,r['id']))
                if crossed:
                    c.execute('INSERT OR IGNORE INTO notices VALUES(?,?,?)',(owner,r['id'],cut));self.event(c,owner,'RULE_CROSSED',0)
            return [dict(r) for r in c.execute('SELECT rule,cut FROM notices WHERE owner=? ORDER BY cut DESC',(owner,))]
    def remove_rule(self,owner,rid):
        with self.connect(True) as c:
            if c.execute('DELETE FROM alerts WHERE owner=? AND id=?',(owner,rid)).rowcount!=1:raise Fault(404,'RULE_NOT_FOUND')
            self.event(c,owner,'RULE_REMOVED',0)
    def checkout(self,owner,plan):
        # Fictional service fee ledger, not funds/custody or a PSP connection.
        if plan!='demo-plus':raise Fault(400,'UNKNOWN_PLAN')
        with self.connect(True) as c:
            old=c.execute("SELECT id,state,amount FROM invoices WHERE owner=? AND plan=? ORDER BY created DESC LIMIT 1",(owner,plan)).fetchone()
            if old:return dict(old)
            iid=secrets.token_hex(16);amount=100000
            c.execute('INSERT INTO invoices VALUES(?,?,?,?,?,?)',(owner,iid,plan,amount,'SIMULATED_PENDING',now()));self.event(c,owner,'INVOICE_CREATED',0)
        return {'id':iid,'state':'SIMULATED_PENDING','amount':amount}
    def simulate(self,owner,iid):
        with self.connect(True) as c:
            r=c.execute('SELECT * FROM invoices WHERE owner=? AND id=?',(owner,iid)).fetchone()
            if not r:raise Fault(404,'INVOICE_NOT_FOUND')
            if r['state']=='SIMULATED_PENDING':
                c.execute("UPDATE invoices SET state='SIMULATED_PAID' WHERE id=?",(iid,));self.event(c,owner,'SIMULATED_SERVICE_FEE',0)
            return {'id':iid,'state':'SIMULATED_PAID','amount':r['amount'],'real_payment':False}
