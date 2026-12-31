import json,threading,unittest
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit,parse_qs
from test_tsetmc_replay import ASSET,CUT,CODE,page,row
from .source_transport import qualify
class Transport(unittest.TestCase):
    def test_roundtrip(self):
        requests=[];reply={'status':200,'body':page(row())}
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*a):pass
            def do_GET(self):
                requests.append(self.path);body=json.dumps(reply['body']).encode()
                self.send_response(reply['status']);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(body)
        with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
            t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
            try:
                r=qualify(server.server_port,ASSET,CUT);self.assertEqual(r['status'],'NORMALIZED');self.assertFalse(r['customer_eligible'])
                self.assertEqual(parse_qs(urlsplit(requests[0]).query)['instrument_code'],[CODE])
                reply['status']=302;self.assertEqual(qualify(server.server_port,ASSET,CUT)['status'],'FETCH_FAILED')
                reply['status']=200;reply['body']={'total':2,'limit':100,'offset':0,'items':[row()]}
                self.assertEqual(qualify(server.server_port,ASSET,CUT)['status'],'INVALID_RECEIPT')
            finally:server.shutdown();t.join()
