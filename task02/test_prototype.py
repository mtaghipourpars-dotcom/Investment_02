import re,threading,unittest,urllib.request,urllib.parse,urllib.error
from prototype_server import make_server,DEFAULTS
class Prototype(unittest.TestCase):
    def setUp(self):
        self.s=make_server(0);self.url=f"http://127.0.0.1:{self.s.server_port}/"
        self.t=threading.Thread(target=self.s.serve_forever,daemon=True);self.t.start()
    def tearDown(self):
        self.s.shutdown();self.s.server_close();self.t.join()
    def test_quick_entry(self):
        with urllib.request.urlopen(self.url) as r:
            h=r.read().decode();self.assertIn("نمونه آزمایشی",h);self.assertEqual(r.headers["Cache-Control"],"no-store")
        token=re.search(r'name="token" value="([^"]+)"',h).group(1)
        body=urllib.parse.urlencode({**DEFAULTS,"bank_toman":"10000001","token":token}).encode()
        with urllib.request.urlopen(self.url,data=body) as r:self.assertIn("18,000,001",r.read().decode())
    def test_persian_number(self):
        body=urllib.parse.urlencode({**DEFAULTS,"bank_toman":"۱۰٬۰۰۰٬۰۰۱","token":self.s.fixture_token}).encode()
        with urllib.request.urlopen(self.url,data=body) as r:self.assertIn("18,000,001",r.read().decode())
    def test_bad_token(self):
        body=urllib.parse.urlencode({**DEFAULTS,"token":"wrong"}).encode()
        with self.assertRaises(urllib.error.HTTPError) as c:urllib.request.urlopen(self.url,data=body)
        self.assertEqual(c.exception.code,403)
    def test_bad_quantity(self):
        body=urllib.parse.urlencode({**DEFAULTS,"usd":"-1","token":self.s.fixture_token}).encode()
        with self.assertRaises(urllib.error.HTTPError) as c:urllib.request.urlopen(self.url,data=body)
        self.assertEqual(c.exception.code,400)
if __name__=="__main__":unittest.main()
