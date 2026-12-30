import re,threading,unittest,urllib.request,urllib.parse,urllib.error,http.cookiejar,tempfile,os
from workbench import make_server
from store import Denied
class Workbench(unittest.TestCase):
    def setUp(self):
        self.s=make_server(0);self.url=f"http://127.0.0.1:{self.s.server_port}/"
        self.t=threading.Thread(target=self.s.serve_forever,daemon=True);self.t.start()
        self.a=self.client();self.b=self.client()
    def tearDown(self):
        self.s.shutdown();self.s.server_close();self.t.join();self.s.tmp.cleanup()
    def client(self):return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    def get(self,c):
        with c.open(self.url) as r:return r.read().decode()
    def fields(self,h,action):
        form=next(x for x in re.findall(r'<form.*?</form>',h) if f'name="action" value="{action}"' in x)
        return dict(re.findall(r'type="hidden" name="([^"]+)" value="([^"]+)"',form))
    def post(self,c,h,action,**data):
        body=urllib.parse.urlencode({**self.fields(h,action),**data}).encode()
        with c.open(self.url,data=body) as r:return r.read().decode()
    def profile(self,h,consent=True):
        return self.post(self.a,h,"profile",horizon="long",liquidity="high",volatility="low",display_unit="IRR",**({"consent":"yes"} if consent else {}))
    def test_scope_and_history(self):
        a=self.get(self.a); b=self.get(self.b)
        a=self.post(self.a,a,"holdings",bank_toman="۱۲۳۴۵۶",gold="2",coin="0",usd="100")
        self.assertIn("2,123,456",a);self.assertIn("نسخه 1",a);self.assertNotIn("123456",self.get(self.b))
        a=self.profile(a);self.assertIn("21,234,560 ریال",a)
    def test_consent_alert_cancel(self):
        a=self.profile(self.get(self.a));a=self.post(self.a,a,"alert",threshold="11000",direction="ABOVE")
        a=self.post(self.a,a,"simulate");self.assertIn("عبور فرضی ثبت شد",a)
        a=self.profile(a,False);self.assertNotIn('name="action" value="simulate"',a)
        a=self.profile(a,True);self.assertNotIn('name="action" value="simulate"',a)
    def test_quality_view(self):
        h=self.get(self.a)
        self.assertIn("قدیمی — در جمع لحاظ نشده",h)
        self.assertIn("ناموجود — صفر نیست",h)
        self.assertIn("11,000,000 تومان",h)
    def test_explicit_cancel(self):
        a=self.profile(self.get(self.a));a=self.post(self.a,a,"alert",threshold="11000",direction="ABOVE")
        a=self.post(self.a,a,"cancel");self.assertNotIn('name="action" value="simulate"',a)
    def test_cross_session_csrf(self):
        a=self.get(self.a);self.get(self.b)
        with self.assertRaises(urllib.error.HTTPError) as c:self.post(self.b,a,"holdings",bank_toman="1",gold="1",coin="1",usd="1")
        self.assertEqual(c.exception.code,403)
    def test_retry_and_conflict(self):
        h=self.get(self.a);data=dict(bank_toman="1",gold="1",coin="1",usd="1")
        self.post(self.a,h,"holdings",**data);a=self.post(self.a,h,"holdings",**data)
        self.assertIn("1 رخداد",a)
        with self.assertRaises(urllib.error.HTTPError) as c:self.post(self.a,h,"holdings",**{**data,"gold":"2"})
        self.assertEqual(c.exception.code,409)
    def test_logout(self):
        h=self.get(self.a);self.post(self.a,h,"logout")
        with self.assertRaises(urllib.error.HTTPError) as c:self.post(self.a,h,"holdings",bank_toman="1",gold="1",coin="1",usd="1")
        self.assertEqual(c.exception.code,403)
    def test_backup_integrity(self):
        h=self.get(self.a);self.profile(h)
        with tempfile.TemporaryDirectory() as td:
            p=os.path.join(td,"backup.sqlite");digest=self.s.store.backup(p)
            self.assertEqual(self.s.store.inspect_backup(p,digest)["fact"],1)
            from store import DossierStore
            with self.assertRaises(Denied):DossierStore(p).history(next(iter(self.s.sessions)),"profile")
            with open(p,"ab") as f:f.write(b"x")
            with self.assertRaises(ValueError):self.s.store.inspect_backup(p,digest)
