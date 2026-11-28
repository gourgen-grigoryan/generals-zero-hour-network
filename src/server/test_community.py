import tempfile
import unittest
from pathlib import Path
from accounts import AccountError
from community import Community, CommunityServer
import threading
import json
from urllib.request import urlopen


class CommunityTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/'test.sqlite3'
        self.a=Community(self.path)
        for n in ('alpha','bravo','charlie'):
            self.a.register(n+'@example.test',n,'development-password')
        self.t=[self.a.login(n+'@example.test','development-password')['token'] for n in ('alpha','bravo','charlie')]

    def tearDown(self):
        self.tmp.cleanup()

    def test_public_profile_privacy(self):
        self.assertEqual(self.a.public_profile(1),dict(profile_id=1,nickname='alpha',ranked_mmr=None,military_rank=None,verified_statistics_available=False))

    def test_mutual_acceptance(self):
        self.a.relationship(self.t[0],2,'request')
        self.assertEqual(self.a.friends(self.t[1])['friends'][0]['relationship'],'incoming')
        self.assertIsNone(self.a.friends(self.t[0])['friends'][0]['presence'])
        with self.assertRaises(AccountError): self.a.relationship(self.t[0],2,'accept')
        self.a.relationship(self.t[1],1,'accept')
        self.assertEqual(self.a.friends(self.t[0])['friends'][0]['relationship'],'accepted')
        self.assertEqual(self.a.friends(self.t[2])['friends'],[])

    def test_persistence_and_remove(self):
        self.a.relationship(self.t[0],2,'request')
        self.a.relationship(self.t[1],1,'accept')
        b=Community(self.path)
        self.assertEqual(b.friends(self.t[1])['friends'][0]['relationship'],'accepted')
        b.relationship(self.t[1],1,'remove')
        self.assertEqual(self.a.friends(self.t[0])['friends'],[])

    def test_presence(self):
        self.a.relationship(self.t[0],2,'request')
        self.a.relationship(self.t[1],1,'accept')
        self.a.presence(self.t[1],'away')
        self.assertEqual(self.a.friends(self.t[0])['friends'][0]['presence'],'away')
        self.a.logout(self.t[1])
        self.assertEqual(self.a.friends(self.t[0])['friends'][0]['presence'],'offline')

    def test_invalid_requests(self):
        for token,target,action in [('invalid',2,'request'),(self.t[0],1,'request'),(self.t[0],99,'request'),(self.t[0],2,'unknown')]:
            with self.assertRaises(AccountError): self.a.relationship(token,target,action)
        self.assertEqual(self.a.friends(self.t[0])['friends'],[])

    def test_http_profile(self):
        with CommunityServer(0,self.path) as s:
            t=threading.Thread(target=s.serve_forever,daemon=True); t.start()
            try:
                with urlopen(f'http://127.0.0.1:{s.server_port}/v1/profiles/1',timeout=3) as r:
                    self.assertEqual(json.load(r)['nickname'],'alpha')
            finally:
                s.shutdown(); t.join()
