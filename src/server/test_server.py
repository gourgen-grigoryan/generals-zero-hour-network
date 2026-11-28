import json
import threading
import unittest
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from concurrent.futures import ThreadPoolExecutor
from server import LocalServer


class Tests(unittest.TestCase):
    def setUp(self):
        self.server = LocalServer(0)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f'http://127.0.0.1:{self.server.server_port}'

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def request(self, path, data=None):
        req = Request(self.base + path, data=None if data is None else json.dumps(data).encode(), headers={'Content-Type': 'application/json'})
        try:
            with urlopen(req, timeout=5) as response:
                return response.status, json.load(response)
        except HTTPError as response:
            with response:
                return response.code, json.load(response)

    def create(self, cap=2):
        code, room = self.request('/v1/lobbies', dict(name='Test', host='Host', capacity=cap))
        self.assertEqual(code, 201)
        return room

    def test_health(self):
        code, body = self.request('/health')
        self.assertEqual(code, 200)
        self.assertEqual(body['status'], 'ok')
        self.assertFalse(body['native_gamespy_compatible'])

    def test_create_and_list(self):
        room = self.create()
        self.assertEqual(self.request('/v1/lobbies'), (200, {'lobbies': [room]}))

    def test_join_capacity(self):
        room = self.create()
        path = '/v1/lobbies/' + room['id'] + '/join'
        self.assertEqual(self.request(path, {'player': 'Guest'} )[1]['players'], ['Host', 'Guest'])
        self.assertEqual(self.request(path, {'player': 'Extra'}), (409, {'error': 'lobby_full'}))

    def test_duplicate(self):
        room = self.create()
        self.assertEqual(self.request('/v1/lobbies/' + room['id'] + '/join', {'player': 'Host'}), (409, {'error': 'duplicate_player'}))

    def test_invalid_capacity(self):
        for cap in (1, 9, True, '8'):
            self.assertEqual(self.request('/v1/lobbies', dict(name='Test', host='Host', capacity=cap))[0], 400)

    def test_missing_lobby(self):
        self.assertEqual(self.request('/v1/lobbies/absent/join', {'player': 'Guest'})[0], 404)

    def test_concurrent_join(self):
        room = self.create(8)
        path = '/v1/lobbies/' + room['id'] + '/join'
        with ThreadPoolExecutor(max_workers=8) as pool:
            statuses = list(pool.map(lambda i: self.request(path, {'player': f'P{i}'})[0], range(12)))
        self.assertEqual(statuses.count(200), 7)
        self.assertEqual(statuses.count(409), 5)
        self.assertEqual(len(self.request('/v1/lobbies')[1]['lobbies'][0]['players']), 8)

    def test_multiple_lobbies(self):
        self.create(8)
        self.create(8)
        self.assertEqual(len(self.request('/v1/lobbies')[1]['lobbies']), 2)


if __name__ == '__main__':
    unittest.main()
