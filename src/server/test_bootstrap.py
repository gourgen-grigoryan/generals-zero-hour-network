import threading
import unittest
from http.client import HTTPConnection
from bootstrap import make_server, PREFIX, CONFIG

class BootstrapTests(unittest.TestCase):
    def test_metadata(self):
        # Synthetic registry identifiers, not a claim about retail binaries.
        with make_server(123, 456, 'english', 0) as server:
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                for method, path, expected in [
                    ('GET', 'english-123.txt', 200), ('GET', 'maps-456.txt', 200),
                    ('GET', 'MOTD-english.txt', 200), ('GET', 'config.txt', 200),
                    ('HEAD', 'config.txt', 200), ('GET', 'english-999.txt', 404),
                    ('GET', 'maps-999.txt', 404), ('GET', '../accounts', 404)]:
                    with self.subTest(method=method, path=path):
                        conn = HTTPConnection('127.0.0.1', server.server_port, timeout=2)
                        try:
                            conn.request(method, PREFIX + path)
                            res = conn.getresponse()
                            body = res.read()
                            self.assertEqual(res.status, expected)
                            if path == 'config.txt':
                                self.assertGreaterEqual(int(res.getheader('Content-Length')), 100)
                                self.assertEqual(body, CONFIG if method == 'GET' else b'')
                        finally:
                            conn.close()
            finally:
                server.shutdown()
                worker.join(timeout=2)

if __name__ == '__main__':
    unittest.main()
