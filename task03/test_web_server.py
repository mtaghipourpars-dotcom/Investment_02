import http.client,json,threading,unittest
from web_server import make_server
class LoopbackBoundary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=make_server(0);cls.port=cls.server.server_port
        cls.worker=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.worker.start()
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.worker.join()
    def req(self,method,path,body=None,headers=None):
        c=http.client.HTTPConnection("127.0.0.1",self.port,timeout=10)
        try:
            h={"Origin":f"http://127.0.0.1:{self.port}","Content-Type":"application/json"};h.update(headers or {});c.request(method,path,body=body,headers=h)
            r=c.getresponse();return r.status,dict(r.getheaders()),r.read()
        finally:c.close()
    def test_headers(self):
        s,h,_=self.req("GET","/");self.assertEqual(s,200)
        self.assertIn("script-src 'self'",h["Content-Security-Policy"]);self.assertIn("worker-src 'none'",h["Content-Security-Policy"])
        self.assertEqual(h["Cache-Control"],"no-store");self.assertEqual(h["X-Frame-Options"],"DENY")
    def test_private_paths(self):
        for p in ("/contracts/canonical.py","/../docs/task-list.md","/qa/six-state-fixtures.json","/vault/../README.md"):
            with self.subTest(p=p):self.assertEqual(self.req("GET",p)[0],404)
    def test_host_origin(self):
        self.assertEqual(self.req("GET","/",headers={"Host":"attacker.example"})[0],403)
        self.assertEqual(self.req("POST","/api/summary",'{}',{"Origin":"https://attacker.example"})[0],403)
    def test_shape_limit(self):
        for b in ('[]','{"secret":"not accepted"}','{"state":"UNKNOWN"}','not-json'):
            with self.subTest(b=b):self.assertEqual(self.req("POST","/api/summary",b)[0],400)
        self.assertEqual(self.req("POST","/api/summary","x"*32769)[0],413)
        self.assertEqual(self.req("POST","/api/summary",'{}',{"Content-Type":"text/plain"})[0],415)
    def test_summary_sample(self):
        s,_,b=self.req("GET","/api/sample");self.assertEqual(s,200);sample=json.loads(b);self.assertEqual(sample["mode"],"SYNTHETIC_FIXTURES_ONLY")
        s,_,b=self.req("POST","/api/summary",json.dumps({"entries":sample["entries"],"state":"FRESH"}));self.assertEqual(s,200)
        self.assertTrue({"portfolio","performance","market","risk"}<=json.loads(b).keys())
if __name__=="__main__":unittest.main()
