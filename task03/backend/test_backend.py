import json,tempfile,unittest,sqlite3
from concurrent.futures import ThreadPoolExecutor
from fastapi.testclient import TestClient
from .api import create_app,compute
from .store import Fault
from facade import sample_entries,expanded_entries
PROFILE={'horizon':'','obligations':None,'access':'','goalUnit':'','goalAmount':None,'debt':None,'capacity':None,'tolerance':'','knowledge':'','behavior':'','income':''}
def inputs(state='FRESH',entries=None):return {'entries':entries,'state':state,'profile':PROFILE,'metadata':{}}
class Backend(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.app=create_app(cls.tmp.name)
        cls.c=TestClient(cls.app,base_url='http://127.0.0.1:8765');cls.c.__enter__()
        cls.origin={'Origin':'http://127.0.0.1:8765'}
        cls.t=[]
        for name in ['demo-one','demo-two']:
            r=cls.c.post('/api/backend/register',json={'alias':name,'password':'fictional-password-123','synthetic_consent':True},headers=cls.origin)
            assert r.status_code==200,r.text;cls.t.append(r.json()['token'])
    @classmethod
    def tearDownClass(cls):cls.c.__exit__(None,None,None);cls.tmp.cleanup()
    def h(self,i=0):return {**self.origin,'Authorization':'Bearer '+self.t[i]}
    def post(self,path,data,i=0):return self.c.post('/api/backend/'+path,json=data,headers=self.h(i))
    def get(self,path,i=0):return self.c.get('/api/backend/'+path,headers=self.h(i))
    def test_01_boundary(self):
        self.assertEqual(self.c.get('/api/backend/dossier').status_code,401)
        self.assertEqual(self.c.post('/api/backend/login',json={}).status_code,403)
        self.assertEqual(self.c.get('/',headers={'Host':'evil.test'}).status_code,403)
        self.assertIn("script-src 'self'",self.c.get('/').headers['Content-Security-Policy'])
    def test_01b_public_cache_isolated(self):
        from facade import public_market
        a=public_market('FRESH');price=a['items'][0]['rate_irr'];a['items'][0]['rate_irr']=1
        self.assertEqual(public_market('FRESH')['items'][0]['rate_irr'],price)
        self.assertIsNone(public_market('MISSING')['items'][0]['rate_irr'])
    def test_02_assessment_all_six(self):
        for state in ['FRESH','STALE','CLOSED','ANOMALY','MISSING','MANUAL']:
            with self.subTest(state=state):
                r=self.post('assess',inputs(state,expanded_entries()));self.assertEqual(r.status_code,200,r.text)
                self.assertEqual(r.json()['fit']['target']['state'],'BLOCKED_BY_GATE')
                self.assertEqual(len(r.json()['summary']['portfolio']['holdings']),21)
    def test_03_save_replay_isolation(self):
        d={'expected_revision':0,'request_id':'test-idempotency-0001','inputs':inputs(),'synthetic_consent':True}
        r=self.post('dossier',d);self.assertEqual(r.status_code,200,r.text);self.assertEqual(r.json()['revision'],1)
        self.assertTrue(self.post('dossier',d).json()['replayed'])
        other={**d,'inputs':inputs('MISSING')};self.assertEqual(self.post('dossier',other).status_code,409)
        self.assertEqual(self.get('dossier/1',1).status_code,404)
        self.assertEqual(self.get('dossier',1).json()['revision'],0)
        self.assertEqual(self.get('dossier/1').json()['record']['fit']['knownTotal'],'2280000000')
        self.assertEqual(len(self.get('history').json()['versions']),1)
    def test_04_race(self):
        def f(n):return self.post('dossier',{'expected_revision':1,'request_id':'race-request-id-'+str(n),'inputs':inputs(),'synthetic_consent':True}).status_code
        with ThreadPoolExecutor(2) as pool:codes=list(pool.map(f,[1,2]))
        self.assertEqual(sorted(codes),[200,409]);self.assertEqual(self.get('dossier').json()['revision'],2)
    def test_05_invalid_no_write(self):
        for data in [{**inputs(),'profile':{}},{**inputs(),'entries':[{'id':'x','asset_type':'unknown','amount':'1'}]},{**inputs(),'metadata':{'wrong':{}}}]:
            self.assertEqual(self.post('assess',data).status_code,400)
        self.assertEqual(self.post('dossier',{'expected_revision':2,'request_id':'consent-request-000','inputs':inputs(),'synthetic_consent':False}).status_code,400)
        self.assertEqual(self.get('dossier').json()['revision'],2)
    def test_06_encryption_audit(self):
        s=self.app.state.store;u=s.authenticate(self.t[0])
        with s.connect() as c:
            rows=c.execute('SELECT nonce,payload FROM versions WHERE owner=?',(u,)).fetchall()
            self.assertEqual(len(set(r['nonce'] for r in rows)),2)
            self.assertNotIn(b'knownTotal',rows[0]['payload'])
        self.assertEqual(sum(r['kind']=='ASSESSMENT_SAVED' for r in self.get('audit').json()['events']),2)
        with s.connect(True) as c:c.execute("UPDATE events SET kind='FORGED' WHERE owner=? AND seq=1",(u,))
        self.assertEqual(self.get('audit').status_code,409)
        with s.connect(True) as c:c.execute("UPDATE events SET kind='ACCOUNT_CREATED' WHERE owner=? AND seq=1",(u,))
    def test_07_restart(self):
        app=create_app(self.tmp.name)
        with TestClient(app,base_url='http://127.0.0.1:8765') as c:
            self.assertEqual(c.get('/api/backend/dossier',headers=self.h()).json()['revision'],2)
    def test_08_rule_and_payment(self):
        r=self.post('rules',{'instrument':'usd','direction':'ABOVE','threshold':1200000});self.assertEqual(r.status_code,200)
        rid=r.json()['id']
        self.assertEqual(self.post('monitor',{}).json()['notices'],[])
        self.assertEqual(self.c.delete('/api/backend/rules/'+rid,headers=self.h(1)).status_code,404)
        inv=self.post('checkout',{'plan':'demo-plus'}).json()
        self.assertEqual(self.post('simulate-payment',{'invoice':inv['id']},1).status_code,404)
        self.assertFalse(self.post('simulate-payment',{'invoice':inv['id']}).json()['real_payment'])
        self.assertEqual(self.post('simulate-payment',{'invoice':inv['id']}).json()['state'],'SIMULATED_PAID')
    def test_09_erase_and_logout(self):
        self.assertEqual(self.post('logout',{},1).status_code,200);self.assertEqual(self.get('dossier',1).status_code,401)
        r=self.c.post('/api/backend/login',json={'alias':'demo-two','password':'fictional-password-123'},headers=self.origin);self.assertEqual(r.status_code,200)
        self.t[1]=r.json()['token'];self.assertEqual(self.post('erase',{'confirm':'DELETE_SYNTHETIC_ACCOUNT'},1).status_code,200)
        self.assertEqual(self.get('dossier',1).status_code,401)
    def test_09b_outlook(self):
        d={'initial':100000000,'monthly':10000000,'years':3,'rates':[10,20,30,40],'pattern':0,'inflation':20}
        self.assertEqual(self.post('outlook',d).status_code,200)
        self.assertEqual(self.post('outlook',{**d,'pattern':9}).status_code,400)
    def test_10_crossing_and_dedup(self):
        s=self.app.state.store;u=s.authenticate(self.t[0]);rid=s.rule(u,'gold','ABOVE',100)['id']
        def quote(value,status='FRESH'):return [{'asset_type':'gold','rate_irr':value,'status':status}]
        self.assertEqual(s.poll(u,quote(90),'2026-01-01T10:00:00Z'),[])
        self.assertEqual(s.poll(u,quote(110,'STALE'),'2026-01-02T10:00:00Z'),[])
        self.assertEqual(len(s.poll(u,quote(110),'2026-01-02T11:00:00Z')),1)
        self.assertEqual(len(s.poll(u,quote(110),'2026-01-02T11:00:00Z')),1)
        s.remove_rule(u,rid)
if __name__=='__main__':unittest.main()
