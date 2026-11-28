import json
import tempfile
import unittest
from pathlib import Path
from urllib.request import Request, urlopen

from accounts import AccountError
from browser_runtime_lab import BrowserRuntime


class BrowserTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        runtime = BrowserRuntime(Path(tmp.name)/'test.db')
        runtime.__enter__()
        self.addCleanup(runtime.__exit__, None, None, None)
        self.s = runtime.http
        self.tokens = []
        for name in ('alpha', 'bravo', 'charlie'):
            email = name+'@fixture.invalid'
            password = 'local-fixture-password'
            self.s.accounts.register(email, name, password)
            self.tokens.append(self.s.accounts.login(email, password)['token'])

    def peer(self, i, action, **fields):
        return self.s.peer.call(self.tokens[i], dict(action=action, **fields))

    def browser(self, action='list', **fields):
        return self.s.browser.call(self.tokens[2], dict(action=action, **fields))

    def test_live_room_state(self):
        key = self.peer(0, 'create_staging', name='Local', capacity=2)['id']
        row = self.browser()['games'][0]
        self.assertEqual((row['room_id'], row['hostname'], row['numplayers'], row['open_slots']), (key, 'alpha', 1, 1))
        self.assertIsNone(row['exe_crc'])
        self.assertFalse(row['compatibility_verified'])
        self.peer(1, 'join_staging', room_id=key)
        self.assertEqual(self.browser('details', room_id=key)['numplayers'], 2)
        self.assertEqual(self.browser(open_slots_only=True)['total'], 0)
        for i in (0,1): self.peer(i, 'ready', room_id=key, ready=True)
        self.peer(0, 'start_game', room_id=key, map='Map')
        self.assertEqual(self.browser()['games'], [])
        with self.assertRaises(AccountError): self.browser('details', room_id=key)

    def test_pagination_and_removal(self):
        keys = [self.peer(i, 'create_staging', name='Local', capacity=2)['id'] for i in (0,1)]
        first = self.browser(limit=1)
        second = self.browser(limit=1, offset=first['next_offset'])
        self.assertEqual([first['games'][0]['room_id'], second['games'][0]['room_id']], sorted(keys))
        self.peer(0, 'leave_staging', room_id=keys[0])
        self.assertEqual(self.browser()['total'], 1)

    def test_auth_and_http(self):
        with self.assertRaises(AccountError): self.s.browser.call('invalid', {'action':'list'})
        with self.assertRaises(AccountError): self.browser(limit=101)
        base = f'http://127.0.0.1:{self.s.server_port}'
        with urlopen(base+'/health', timeout=4) as response:
            health = json.load(response)
        self.assertTrue(health['game_browser_adapter'])
        self.assertFalse(health['native_qr2_wire_compatible'])
        req = Request(base+'/v1/lab/browser', data=b'{"action":"list"}', headers={'Content-Type':'application/json','Authorization':'Bearer '+self.tokens[2]})
        with urlopen(req, timeout=4) as response:
            self.assertEqual(json.load(response)['total'], 0)


if __name__ == '__main__':
    unittest.main()
