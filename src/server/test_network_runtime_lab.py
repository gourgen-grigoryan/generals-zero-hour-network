import json
import tempfile
import unittest
from pathlib import Path
from urllib.request import Request, urlopen
from accounts import AccountError
from network_runtime_lab import NetworkRuntime


class NetworkTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        runtime = NetworkRuntime(Path(tmp.name)/'fixture.db')
        runtime.__enter__()
        self.addCleanup(runtime.__exit__, None, None, None)
        self.s = runtime.http
        self.tokens = []
        self.ids = []
        for name in ('alpha', 'bravo', 'charlie'):
            email = name+'@fixture.invalid'
            secret = 'local-fixture-password'
            self.ids.append(self.s.accounts.register(email,name,secret)['profile_id'])
            self.tokens.append(self.s.accounts.login(email,secret)['token'])
        self.room = self.s.peer.call(self.tokens[0], {'action':'create_staging','name':'Test','capacity':2})['id']
        self.s.peer.call(self.tokens[1], {'action':'join_staging','room_id':self.room})

    def start(self):
        for pid in self.ids[:2]:
            self.s.rooms.ready(self.room,pid,True)
        self.s.rooms.start(self.room,self.ids[0],'Map')

    def call(self, index, action):
        return self.s.connections.call(self.tokens[index],self.room,action)

    def test_staging_and_outsider_rejected(self):
        with self.assertRaises(AccountError): self.call(0,'prepare')
        self.start()
        with self.assertRaises(AccountError): self.call(2,'status')
        with self.assertRaises(AccountError): self.call(2,'cancel')

    def test_prepare_cancel_and_privacy(self):
        self.start()
        a=self.call(0,'prepare'); b=self.call(1,'prepare')
        state=self.call(1,'status')
        self.assertEqual([p['state'] for p in state['players']],['prepared','prepared'])
        self.assertFalse(state['all_connected'])
        self.assertNotIn(a['ticket'],json.dumps(state))
        self.assertNotIn(b['ticket'],json.dumps(state))
        self.call(0,'cancel')
        self.assertEqual([p['state'] for p in self.call(1,'status')['players']],['waiting','prepared'])
        self.assertNotIn(bytes.fromhex(a['ticket']),self.s.transport.tickets)
        self.assertIn(bytes.fromhex(b['ticket']),self.s.transport.tickets)

    def test_room_closure(self):
        self.start()
        ticket=self.call(0,'prepare')['ticket']
        self.s.rooms.leave(self.room,self.ids[0])
        with self.assertRaises(AccountError): self.call(1,'status')
        with self.s.rooms.lock:
            import time
            self.s.transport.prune(time.monotonic())
            self.assertNotIn(bytes.fromhex(ticket),self.s.transport.tickets)

    def test_http_status(self):
        self.start()
        base=f'http://127.0.0.1:{self.s.server_port}'
        with urlopen(base+'/health',timeout=4) as r:
            health=json.load(r)
        self.assertTrue(health['connection_lifecycle'])
        self.assertFalse(health['native_nat_compatible'])
        req=Request(base+f'/v1/rooms/{self.room}/connection',headers={'Authorization':'Bearer '+self.tokens[0]})
        with urlopen(req,timeout=4) as r:
            self.assertEqual(json.load(r)['players'][0]['state'],'waiting')


if __name__ == '__main__': unittest.main()
