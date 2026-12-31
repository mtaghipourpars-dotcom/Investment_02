"""1000 distinct authenticated synthetic sessions, one barrier burst over real HTTP.
Synthetic seeding bypasses registration/KDF, not request authentication.
"""
import asyncio,collections,json,os,resource,secrets,socket,statistics,subprocess,sys,tempfile,time
from pathlib import Path
import httpx
import aiohttp
from .store import Store,digest,now,token
from .api import compute
from .test_backend import inputs

async def run(port,tokens,warm=False):
    errors=[];samples=[];codes=collections.Counter();active=0;peak=0;ready=0
    gate=asyncio.Event();origin=f'http://127.0.0.1:{port}'
    conn=aiohttp.TCPConnector(limit=len(tokens),force_close=not warm)
    async with aiohttp.ClientSession(base_url=origin,connector=conn,timeout=aiohttp.ClientTimeout(total=60),trust_env=False) as c:
        if warm:
            async def prime():
                async with c.get('/api/backend/health') as r:await r.read()
            await asyncio.gather(*(prime() for _ in tokens))
        async def user(i,t):
            nonlocal active,peak,ready
            ready+=1
            if ready==len(tokens):gate.set()
            await gate.wait()
            active+=1;peak=max(peak,active);start=time.perf_counter()
            headers={'Authorization':'Bearer '+t,'Origin':origin}
            operation='write' if i<20 else 'monitor' if i<50 else 'read'
            try:
                if operation=='write':
                    r=await c.post('/api/backend/dossier',json={'expected_revision':1,'request_id':f'load-save-{i:08d}','inputs':inputs(),'synthetic_consent':True},headers=headers)
                    good=r.status==200 and (await r.json())['revision']==2
                elif operation=='monitor':
                    r=await c.post('/api/backend/monitor',json={},headers=headers);good=r.status==200
                else:
                    r=await c.get('/api/backend/dossier',headers=headers)
                    good=r.status==200 and (await r.json())['revision']==1 and (await r.json())['record']['fit']['knownTotal']=='2280000000'
                codes[str(r.status)]+=1; r.release()
                if not good:errors.append([i,operation,r.status])
            except Exception as e:errors.append([i,operation,type(e).__name__])
            finally:samples.append((operation,time.perf_counter()-start));active-=1
        start=time.perf_counter();await asyncio.gather(*(user(i,t) for i,t in enumerate(tokens)));elapsed=time.perf_counter()-start
    def stats(x):
        x=sorted(x);return {'n':len(x),'p50_ms':round(statistics.median(x)*1000,1),'p95_ms':round(x[int((len(x)-1)*.95)]*1000,1),'max_ms':round(x[-1]*1000,1)}
    return {'distinct_authenticated_sessions':len(tokens),'peak_client_tasks_in_flight':peak,'elapsed_seconds':round(elapsed,3),'connection_mode':'prewarmed' if warm else 'cold','http_status':dict(codes),'errors':errors,'read':stats([s for o,s in samples if o=='read']),'write':stats([s for o,s in samples if o=='write']),'monitor':stats([s for o,s in samples if o=='monitor'])}

def main():
    with tempfile.TemporaryDirectory() as d:
        s=Store(d);record=compute(inputs());tokens=[];owners=[]
        for i in range(1000):
            t=token();u=secrets.token_hex(16);tokens.append(t);owners.append(u)
            with s.connect(True) as c:
                c.execute('INSERT INTO users VALUES(?,?,?,?,?)',(u,f'demo-load-{i}',os.urandom(16),os.urandom(32),now()))
                c.execute('INSERT INTO sessions VALUES(?,?,?)',(digest(t.encode()),u,now()+3600))
            s.save(u,0,f'load-seed-{i:08d}',{'fixture':i},record)
        with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
        p=subprocess.Popen([sys.executable,'-m','backend.api','--port',str(port),'--data-dir',d],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        try:
            for _ in range(100):
                try:
                    if httpx.get(f'http://127.0.0.1:{port}/api/backend/health',timeout=.5,trust_env=False).status_code==200:break
                except httpx.HTTPError:time.sleep(.1)
            else:raise RuntimeError('server did not start')
            result=asyncio.run(run(port,tokens,warm="--warm" in sys.argv))
            actual=[s.read(u)['revision'] for u in owners]
            result['verified_revisions']=sum(a==(2 if i<20 else 1) for i,a in enumerate(actual))
            result['verified_owner_audit_chains']=sum(bool(s.audit(u)) for u in owners)
            result['fixture_seeded_sessions']=True;result['transport']='loopback HTTP, single Uvicorn process, SQLite WAL; 950 reads,20 writes,30 monitor requests'
            result['read_slo_2s_pass']=result['read']['p95_ms']<=2000
            result['functional_pass']=not result['errors'] and result['verified_revisions']==1000
            print(json.dumps(result,indent=2))
            if not result['functional_pass']:sys.exit(1)
        finally:p.terminate();p.wait(timeout=10)
if __name__=='__main__':main()
