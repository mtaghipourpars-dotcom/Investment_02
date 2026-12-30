"""Acceptance of the actual local launcher boundary, not a browser certificate."""
import http.client
import threading
import unittest
from pathlib import Path
from web_server import make_server, STATIC

class ReleaseBoundary(unittest.TestCase):
    def test_fixed_loopback_default_and_collision(self):
        launcher = (Path(__file__).parent / "START_WINDOWS.cmd").read_text()
        self.assertIn("--port 8765", launcher)
        with make_server() as server:
            self.assertEqual(server.server_address, ("127.0.0.1", 8765))
            with self.assertRaises(OSError):
                with make_server(): pass

    def test_every_production_slice_route_mime_and_security(self):
        with make_server(0) as server:
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                for path, (_, mime) in STATIC.items():
                    with self.subTest(path=path):
                        with_connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
                        try:
                            with_connection.request("GET", path)
                            response = with_connection.getresponse()
                            self.assertEqual(response.status, 200)
                            self.assertEqual(response.getheader("Content-Type"), mime+"; charset=utf-8")
                            self.assertEqual(response.getheader("X-Content-Type-Options"), "nosniff")
                            self.assertEqual(response.getheader("Cache-Control"), "no-store")
                            csp=response.getheader("Content-Security-Policy")
                            self.assertIn("script-src 'self'", csp)
                            self.assertNotIn("unsafe-inline", csp)
                            self.assertNotIn("unsafe-eval", csp)
                            self.assertTrue(response.read())
                        finally: with_connection.close()
            finally: server.shutdown(); worker.join()

    def test_alternative_origin_and_wrong_port_rejected(self):
        with make_server(0) as server:
            worker=threading.Thread(target=server.serve_forever,daemon=True);worker.start()
            try:
                for host in ("localhost:"+str(server.server_port), "127.0.0.1:1", "example.invalid"):
                    with self.subTest(host=host):
                        c=http.client.HTTPConnection("127.0.0.1",server.server_port,timeout=5)
                        try:
                            c.request("GET","/",headers={"Host":host})
                            r=c.getresponse();self.assertEqual(r.status,403);r.read()
                        finally:c.close()
            finally:server.shutdown();worker.join()
