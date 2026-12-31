"""Instrument ledger mixed-load evidence. Real HTTP, synthetic identities only."""
import asyncio,collections,json,os,secrets,socket,statistics,subprocess,sys,tempfile,time
import aiohttp,httpx
from .store import Store,digest,now,token
from .ledger_store import install,append,read
from .test_ledger import event

async def run(port,tokens):
    origin=f"http://127.0.0.1:{port}";n=len(tokens);go=asyncio.Event();active=ready=peak=0;lat=[];errors=[];codes=collections.Counter()
    async with aiohttp.ClientSession(base_url=origin,connector=aiohttp.TCPConnector(limit=n,force_close=True),timeout=aiohttp.ClientTimeout(total=120),trust_env=False) as c:
        async def task(i,t):
            nonlocal ready,active,peak
            ready+=1
            if ready==n:go.set()
            await go.wait()
            active+=1;peak=max(peak,active);start=time.perf_counter();h={"Origin":origin,"Authorization":"Bearer "+t}
            op="sale" if i<20 else "market" if i<50 else "read"
            try:
                if op=="sale":
                    d={"expected_revision":1,"request_id":f"load-ledger-sale-{i:08d}","event":event("SELL",quantity="1",fee_irr=0),"synthetic_consent":True}
                    async with c.post("/api/backend/ledger/events",json=d,headers=h) as r:
                        code=r.status;body=await r.json();ok=code==200 and body.get("revision")==2
                elif op=="market":
                    async with c.get("/api/backend/instrument-quotes",headers=h) as r:
                        code=r.status;body=await r.json();ok=code==200 and body.get("customer_eligible") is False
                else:
                    async with c.get("/api/backend/ledger",headers=h) as r:
                        code=r.status;body=await r.json();ok=code==200 and body.get("revision")==1 and body["positions"][0]["quantity"]==str(i+1)
                codes[str(code)]+=1
                if not ok:errors.append([i,op,code])
            except Exception as e:errors.append([i,op,type(e).__name__])
            finally:lat.append((op,time.perf_counter()-start));active-=1
        start=time.perf_counter();await asyncio.gather(*(task(i,t) for i,t in enumerate(tokens)));elapsed=time.perf_counter()-start
    def stats(op):
        a=sorted(t*1000 for o,t in lat if o==op)
        return {"n":len(a),"p50_ms":round(statistics.median(a),1),"p95_ms":round(a[int((len(a)-1)*.95)],1),"max_ms":round(a[-1],1)}
    return {"users":n,"peak_client_tasks_in_flight":peak,"elapsed_seconds":round(elapsed,3),"http_status":dict(codes),"errors":errors,
            **{op:stats(op) for op in ("read","sale","market")}}
def main():
    with tempfile.TemporaryDirectory() as d:
        s=Store(d);install(s);tokens=[];owners=[]
        for i in range(1000):
            t=token();u=secrets.token_hex(16);tokens.append(t);owners.append(u)
            with s.connect(True) as c:
                c.execute("INSERT INTO users VALUES(?,?,?,?,?)",(u,f"demo-ledger-load-{i}",os.urandom(16),os.urandom(32),now()))
                c.execute("INSERT INTO sessions VALUES(?,?,?)",(digest(t.encode()),u,now()+3600))
            append(s,u,t,0,f"load-ledger-seed-{i:08d}",event(quantity=str(i+1),fee_irr=0))
        with socket.socket() as sock:sock.bind(("127.0.0.1",0));port=sock.getsockname()[1]
        p=subprocess.Popen([sys.executable,"-m","backend.api","--port",str(port),"--data-dir",d],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        try:
            for _ in range(100):
                try:
                    if httpx.get(f"http://127.0.0.1:{port}/api/backend/health",timeout=.5,trust_env=False).status_code==200:break
                except httpx.HTTPError:time.sleep(.1)
            else:raise RuntimeError("server unavailable")
            result=asyncio.run(run(port,tokens))
            count=0;audit=0
            for i,u in enumerate(owners):
                x=read(s,u);q=sum(int(k["quantity"]) for k in x["positions"] if k["instrument_id"]=="stock-a")
                count+=x["revision"]==(2 if i<20 else 1) and q==(i if i<20 else i+1)
                audit+=len(s.audit(u))==(2 if i<20 else 1)
            result.update(verified_positions=count,verified_audit_chains=audit,read_slo_2s_pass=result["read"]["p95_ms"]<=2000,
                          functional_pass=not result["errors"] and count==1000 and audit==1000,workload="950 ledger reads, 20 partial/full sales, 30 shared market reads; fixture seeded sessions, not simultaneous logins")
            print(json.dumps(result,indent=2))
            if not result["functional_pass"]:sys.exit(1)
        finally:p.terminate();p.wait(timeout=10);s.close()
if __name__=="__main__":main()
