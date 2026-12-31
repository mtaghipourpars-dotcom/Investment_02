"""Executable loopback backend. Private synthetic engineering mode, not a deployment."""
import argparse,asyncio,json,os,subprocess,threading,time
from functools import lru_cache
from contextlib import asynccontextmanager
import anyio
from pathlib import Path
from fastapi import FastAPI,Request
from fastapi.responses import Response,JSONResponse
from starlette.concurrency import run_in_threadpool
from .store import Store,Fault,MODE
from facade import evaluate,sample_entries,expanded_entries
from web_server import STATIC,CSP,STATES,ROOT

PORT=8765
MAX_BODY=65536
ENGINE=Path(__file__).with_name('engine.mjs')
slots=threading.BoundedSemaphore(4)
@lru_cache(maxsize=6)
def market(state):
    # This cache never contains private inputs. Fixture-only public data.
    return evaluate([],state)['market']

def compute(data):
    if type(data) is not dict or set(data)!={'entries','state','profile','metadata'} or not isinstance(data['state'],str) or data['state'] not in STATES:raise Fault(400,'INVALID_INPUT')
    entries=data['entries']
    if entries is not None and (type(entries) is not list or len(entries)>30):raise Fault(400,'INVALID_INPUT')
    metadata=data['metadata']
    if type(metadata) is not dict or len(metadata)>30:raise Fault(400,'INVALID_INPUT')
    if not slots.acquire(timeout=10):raise Fault(503,'ENGINE_BUSY')
    try:
        try:
            summary=evaluate(entries,data['state'])
            ids={h['holding_id'] for h in summary['portfolio']['holdings']}
            if not set(metadata)<=ids or any(type(m) is not dict or set(m)-{'ownership','purpose','restriction','shareBp','availableMonth','proceeds'} for m in metadata.values()):raise ValueError()
            p=subprocess.run(['node',str(ENGINE)],input=json.dumps({'summary':summary,'metadata':metadata,'profile':data['profile']},ensure_ascii=False),encoding='utf-8',capture_output=True,timeout=10)
            if p.returncode!=0:raise ValueError()
            result=json.loads(p.stdout)
            return {'mode':MODE,'inputs':data,'summary':summary,'assessment':result['assessment'],'fit':result['fit']}
        except (ValueError,TypeError,KeyError,OverflowError,ArithmeticError):raise Fault(400,'INVALID_ASSESSMENT')
        except subprocess.TimeoutExpired:raise Fault(503,'ENGINE_TIMEOUT')
    finally:slots.release()

def create_app(directory,port=PORT):
    @asynccontextmanager
    async def lifespan(app):
        anyio.to_thread.current_default_thread_limiter().total_tokens=8
        app.state.engine_limiter=anyio.CapacityLimiter(4)
        app.state.read_limiter=anyio.CapacityLimiter(2)
        try:yield
        finally:store.close()
    app=FastAPI(docs_url=None,redoc_url=None,openapi_url=None,lifespan=lifespan);store=Store(directory);app.state.store=store
    origin=f'http://127.0.0.1:{port}';host=f'127.0.0.1:{port}'
    headers={'Content-Security-Policy':CSP,'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY','Referrer-Policy':'no-referrer','Permissions-Policy':'camera=(), microphone=(), geolocation=(), payment=()','Cross-Origin-Resource-Policy':'same-origin'}
    limit_lock=threading.Lock();attempts={}
    def throttled(name):
        # Local sandbox only. Global + per-alias limit; fixed window, bounded state.
        with limit_lock:
            tick=int(time.monotonic()//60)
            if attempts.get('_tick')!=tick:attempts.clear();attempts['_tick']=tick
            n=attempts.get('_total',0);k='alias:'+str(name)[:64];m=attempts.get(k,0)
            if n>=60 or m>=6:raise Fault(429,'TRY_LATER')
            attempts['_total']=n+1;attempts[k]=m+1
    # Pure ASGI middleware avoids task/stream overhead per concurrent request.
    class Boundary:
        def __init__(self,app):self.app=app
        async def __call__(self,scope,receive,send):
            if scope['type']!='http':return await self.app(scope,receive,send)
            h=dict(scope['headers'])
            async def wrapped(message):
                if message['type']=='http.response.start':
                    message['headers']=[*message['headers'],*((k.lower().encode(),v.encode()) for k,v in headers.items())]
                await send(message)
            if h.get(b'host')!=host.encode() or (scope['method'] not in ('GET','HEAD') and h.get(b'origin')!=origin.encode()):
                return await JSONResponse({'error':'FORBIDDEN'},403)(scope,receive,wrapped)
            return await self.app(scope,receive,wrapped)
    app.add_middleware(Boundary)
    @app.exception_handler(Fault)
    async def fault(req,e):return JSONResponse({'error':e.code},e.status)
    async def body(req,fields):
        if req.headers.get('content-type','').split(';')[0]!='application/json':raise Fault(415,'JSON_REQUIRED')
        if req.headers.get('transfer-encoding') is not None:raise Fault(400,'INVALID_BODY')
        try:size=int(req.headers.get('content-length','0'))
        except ValueError:raise Fault(400,'INVALID_BODY')
        if not 0<size<=MAX_BODY:raise Fault(413,'INVALID_SIZE')
        buf=bytearray()
        async for part in req.stream():
            buf.extend(part)
            if len(buf)>MAX_BODY:raise Fault(413,'INVALID_SIZE')
        def reject(x):raise ValueError()
        def pairs(x):
            d=dict(x)
            if len(d)!=len(x):raise ValueError()
            return d
        try:d=json.loads(buf,parse_constant=reject,object_pairs_hook=pairs)
        except (ValueError,RecursionError):raise Fault(400,'INVALID_JSON')
        if type(d) is not dict or set(d)!=set(fields):raise Fault(400,'INVALID_FIELDS')
        return d
    def bearer(req):
        h=req.headers.get('authorization','')
        return h[7:] if h.startswith('Bearer ') else ''
    def owner(req):return store.authenticate(bearer(req))
    @app.get('/api/backend/health')
    def health():return {'mode':MODE,'backend':'1.0','live_data':False,'real_payment':False,'personal_allocation':'BLOCKED_BY_GATE'}
    @app.get('/api/sample')
    def sample():return {'entries':sample_entries(),'expanded_entries':expanded_entries(),'mode':MODE}
    @app.post('/api/summary')
    async def summary(req:Request):
        d=await body(req,('entries','state'))
        if not isinstance(d['state'],str) or d['state'] not in STATES or d['entries'] is not None and (type(d['entries']) is not list or len(d['entries'])>30):raise Fault(400,'INVALID_INPUT')
        try:return await run_in_threadpool(evaluate,d['entries'],d['state'])
        except (ValueError,TypeError,KeyError,OverflowError,ArithmeticError):raise Fault(400,'INVALID_INPUT')
    @app.post('/api/backend/outlook')
    async def outlook(req:Request):
        await run_in_threadpool(owner,req);d=await body(req,('initial','monthly','years','rates','pattern','inflation'))
        def work():
            try:
                p=subprocess.run(['node',str(ENGINE)],input=json.dumps({'operation':'outlook','inputs':d}),encoding='utf-8',capture_output=True,timeout=10)
                if p.returncode!=0:raise ValueError()
                return {'mode':'SYNTHETIC_EDUCATIONAL_SCENARIO','result':json.loads(p.stdout)}
            except ValueError:raise Fault(400,'INVALID_SCENARIO')
            except subprocess.TimeoutExpired:raise Fault(503,'ENGINE_TIMEOUT')
        return await anyio.to_thread.run_sync(work,limiter=app.state.engine_limiter)
    @app.get('/api/backend/research/{case}')
    def research_case(req:Request,case:str):
        owner(req)
        from .research_solver import research
        try:return research(case)
        except ValueError:raise Fault(404,'UNKNOWN_RESEARCH_FIXTURE')
    @app.get('/api/backend/market/{state}')
    def prices(state:str):
        if state not in STATES:raise Fault(400,'INVALID_STATE')
        return {'mode':MODE,'market':market(state),'customer_eligible':False}
    @app.post('/api/backend/register')
    async def register(req:Request):
        d=await body(req,('alias','password','synthetic_consent'))
        if d['synthetic_consent'] is not True:raise Fault(400,'CONSENT_REQUIRED')
        throttled(d['alias']);return await run_in_threadpool(store.register,d['alias'],d['password'])
    @app.post('/api/backend/login')
    async def login(req:Request):
        d=await body(req,('alias','password'));throttled(d['alias']);return await run_in_threadpool(store.login,d['alias'],d['password'])
    @app.post('/api/backend/logout')
    def logout(req:Request):
        store.logout(owner(req),bearer(req));return {'ok':True}
    @app.post('/api/backend/assess')
    async def assess(req:Request):
        await run_in_threadpool(owner,req);d=await body(req,('entries','state','profile','metadata'))
        return await anyio.to_thread.run_sync(compute,d,limiter=app.state.engine_limiter)
    @app.post('/api/backend/dossier')
    async def save(req:Request):
        u=await run_in_threadpool(owner,req);d=await body(req,('expected_revision','request_id','inputs','synthetic_consent'))
        if d['synthetic_consent'] is not True:raise Fault(400,'CONSENT_REQUIRED')
        record=await anyio.to_thread.run_sync(compute,d['inputs'],limiter=app.state.engine_limiter)
        return await run_in_threadpool(store.save,u,d['expected_revision'],d['request_id'],d,record)
    @app.get('/api/backend/dossier')
    async def latest(req:Request):
        result=await anyio.to_thread.run_sync(lambda:store.authenticated_latest(bearer(req),raw=True),limiter=app.state.read_limiter)
        return Response(result,media_type='application/json')
    @app.get('/api/backend/history')
    def history(req:Request):return {'versions':store.history(owner(req))}
    @app.get('/api/backend/dossier/{revision}')
    def revision(req:Request,revision:int):return store.read(owner(req),revision)
    @app.get('/api/backend/audit')
    def audit(req:Request):return {'events':store.audit(owner(req))}
    @app.post('/api/backend/erase')
    async def erase(req:Request):
        u=await run_in_threadpool(owner,req);d=await body(req,('confirm',))
        if d['confirm']!='DELETE_SYNTHETIC_ACCOUNT':raise Fault(400,'CONFIRMATION_REQUIRED')
        await run_in_threadpool(store.erase,u);return {'ok':True}
    @app.post('/api/backend/rules')
    async def rule(req:Request):
        u=await run_in_threadpool(owner,req);d=await body(req,('instrument','direction','threshold'))
        return await run_in_threadpool(store.rule,u,d['instrument'],d['direction'],d['threshold'])
    @app.delete('/api/backend/rules/{rid}')
    def remove(req:Request,rid:str):store.remove_rule(owner(req),rid);return {'ok':True}
    @app.post('/api/backend/monitor')
    def monitor(req:Request):
        u=owner(req);m=market('FRESH');return {'notices':store.poll(u,m['items'],'2026-01-05T07:30:00Z'),'mode':MODE}
    @app.post('/api/backend/checkout')
    async def checkout(req:Request):
        u=await run_in_threadpool(owner,req);d=await body(req,('plan',));return await run_in_threadpool(store.checkout,u,d['plan'])
    @app.post('/api/backend/simulate-payment')
    async def simulate(req:Request):
        u=await run_in_threadpool(owner,req);d=await body(req,('invoice',));return await run_in_threadpool(store.simulate,u,d['invoice'])
    @app.api_route('/{path:path}',methods=['GET','HEAD'])
    def static(path:str):
        routes={**STATIC,'/web/backend-ui.mjs':('web/backend-ui.mjs','text/javascript')}
        spec=routes.get('/'+path)
        if not spec:return JSONResponse({'error':'NOT_FOUND'},404)
        p,m=spec
        return Response((ROOT/p).read_bytes(),media_type=m)
    return app

if __name__=='__main__':
    import uvicorn
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=PORT);p.add_argument('--data-dir',default=str(Path.home()/'.sarang-synthetic-backend'));args=p.parse_args()
    uvicorn.run(create_app(args.data_dir,args.port),host='127.0.0.1',port=args.port,access_log=False,log_level='warning',backlog=2048,timeout_keep_alive=30)
