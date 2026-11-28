import json
import tempfile
import unittest
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from peer_runtime_lab import PeerRuntime
from accounts import AccountError


class PeerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.runtime = PeerRuntime(Path(self.tmp.name)/'fixture.db')
        self.runtime.__enter__()
        self.addCleanup(self.runtime.__exit__, None, None, None)
        self.s = self.runtime.http
        self.peer = self.s.peer
        self.tokens = []
        self.ids = []
        for name in ('alpha', 'bravo', 'charlie'):
            email = name+'@fixture.invalid'
            password = 'local-fixture-password'
            self.ids.append(self.s.accounts.register(email,name,password)['profile_id'])
            self.tokens.append(self.s.accounts.login(email,password)['token'])

    def call(self, index, action, **fields):
        return self.peer.call(self.tokens[index], dict(action=action, **fields))

    def test_group_staging_shared_state(self):
        self.assertEqual(self.call(0,'join_group')['group_id'],1)
        self.assertEqual(len(self.call(0,'enum_group')['players']),3)
        self.call(0,'room_message',message='group hello')
        self.assertEqual(self.call(1,'room_history')['messages'][0]['message'],'group hello')
        room = self.call(0,'create_staging',name='Local',capacity=2)['id']
        self.assertEqual(self.call(1,'list_games')['rooms'][0]['id'],room)
        self.call(1,'join_staging',room_id=room)
        self.assertEqual(len(self.call(2,'enum_group')['players']),1)
        self.assertEqual(len(self.call(1,'enum_staging',room_id=room)['players']),2)
        self.call(1,'room_message',message='staging hello')
        self.assertEqual(self.s.rooms.chat(room,self.s.accounts.me(self.tokens[0]))[0]['message'],'staging hello')
        self.assertEqual(self.call(2,'room_history')['messages'][0]['message'],'group hello')
        self.call(0,'join_group')
        self.assertEqual(self.s.rooms.list(),[])

    def test_permission_and_start(self):
        room = self.call(0,'create_staging',name='Local',capacity=2)['id']
        self.call(1,'join_staging',room_id=room)
        for index,action,fields in [(2,'enum_staging',{}),(1,'start_game',{'map':'Map'}),(0,'start_game',{'map':'Map'})]:
            with self.assertRaises(AccountError): self.call(index,action,room_id=room,**fields)
        for i in (0,1): self.call(i,'ready',room_id=room,ready=True)
        started = self.call(0,'start_game',room_id=room,map='Map')
        self.assertEqual(started['state'],'started')
        self.assertEqual(self.call(2,'list_games')['rooms'],[])
        with self.s.accounts.connection() as db:
            self.assertIsNotNone(db.execute('SELECT match_id FROM result_matches WHERE match_id=?',(started['match_id'],)).fetchone())

    def test_auth_and_unsupported(self):
        with self.assertRaises(AccountError): self.peer.call('invalid',{'action':'list_games'})
        with self.assertRaises(AccountError): self.call(0,'unknown')
        with self.assertRaises(AccountError): self.call(0,'create_staging',name='Local',capacity=2,password='secret')
        self.s.accounts.logout(self.tokens[2])
        self.assertEqual(len(self.call(0,'enum_group')['players']),2)

    def test_local_http_adapter(self):
        base = f'http://127.0.0.1:{self.s.server_port}'
        with urlopen(base+'/health',timeout=4) as r:
            h=json.load(r)
        self.assertTrue(h['peer_operation_adapter'])
        self.assertFalse(h['native_gamespy_compatible'])
        self.assertFalse(h['native_peer_wire_compatible'])
        req=Request(base+'/v1/lab/peer',data=json.dumps({'action':'list_games'}).encode(),
                    headers={'Content-Type':'application/json','Authorization':'Bearer '+self.tokens[0]})
        with urlopen(req,timeout=4) as r:
            self.assertEqual(json.load(r),{'rooms':[]})


if __name__ == '__main__': unittest.main()
