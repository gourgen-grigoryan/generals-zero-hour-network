import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.request import Request, urlopen
from run_gzh_r17 import PersistentRuntime


class PersistentRuntimeTests(unittest.TestCase):
    def test_restart_and_shared_services(self):
        with tempfile.TemporaryDirectory() as tmp:
            database = Path(tmp)/'test.sqlite3'
            for iteration in range(2):
                with PersistentRuntime(0, database) as s:
                    thread = threading.Thread(target=s.serve_forever, daemon=True)
                    thread.start()
                    def req(path, data=None, token=None):
                        headers = {'Content-Type': 'application/json'}
                        if token:
                            headers['Authorization'] = 'Bearer '+token
                        r = Request(f'http://127.0.0.1:{s.server_port}'+path,
                            data=None if data is None else json.dumps(data).encode(), headers=headers)
                        with urlopen(r, timeout=5) as response:
                            return json.load(response)
                    try:
                        h = req('/health')
                        self.assertTrue(h['persistent_database'])
                        self.assertFalse(h['native_gamespy_compatible'])
                        self.assertFalse(h['gp_fixture_presence'])
                        payload = dict(email='alpha@fixture.invalid',password='local-fixture-password')
                        if iteration == 0:
                            pid = req('/v1/accounts', dict(payload,nickname='alpha'))['profile_id']
                        token = req('/v1/login',payload)['token']
                        self.assertEqual(s.accounts.me(token)['profile_id'],pid)
                        self.assertEqual(req('/v1/lab/browser',dict(action='list'),token)['games'],[])
                        room = req('/v1/lab/peer',dict(action='create_staging',name='Fixture',capacity=2),token)
                        self.assertEqual(req('/v1/lab/browser',dict(action='list'),token)['games'][0]['room_id'],room['id'])
                        self.assertFalse(req('/v1/lab/statistics/me',token=token)['verified_statistics_available'])
                    finally:
                        s.shutdown(); thread.join()

if __name__ == '__main__':
    unittest.main()
