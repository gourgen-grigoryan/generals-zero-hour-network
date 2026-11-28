import json
import tempfile
import threading
import unittest
import urllib.request
import urllib.error
from pathlib import Path
from accounts import Accounts, AccountServer, AccountError

PW = 'fixture-only-password-123'

class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)/'accounts.db'
        self.a = Accounts(self.path)

    def register(self):
        return self.a.register('player@fixture.invalid','PlayerOne',PW)

    def login(self):
        return self.a.login('player@fixture.invalid',PW)['token']

    def test_restart_persistence(self):
        p = self.register()
        token = self.login()
        self.a = Accounts(self.path)
        self.assertEqual(self.a.me(token)['profile_id'],p['profile_id'])
        self.assertEqual(self.a.login('PLAYER@fixture.invalid',PW)['profile_id'],p['profile_id'])

    def test_duplicate(self):
        self.register()
        for email,nick in [('player@fixture.invalid','Other'),('other@fixture.invalid','playerone')]:
            with self.assertRaises(AccountError) as e:
                self.a.register(email,nick,PW)
            self.assertEqual(e.exception.status,409)

    def test_invalid_login(self):
        self.register()
        with self.assertRaises(AccountError) as e:
            self.a.login('player@fixture.invalid','wrong-password-123')
        self.assertEqual(e.exception.status,401)

    def test_logout_and_expiry(self):
        self.register()
        token = self.login()
        self.a.logout(token)
        with self.assertRaises(AccountError): self.a.me(token)
        token = self.login()
        with self.a.connection() as db: db.execute('UPDATE sessions SET expires=0')
        with self.assertRaises(AccountError): self.a.me(token)

    def test_presence(self):
        self.register()
        token = self.login()
        self.assertEqual(self.a.presence(token,'away')['presence'],'away')
        with self.assertRaises(AccountError): self.a.presence(token,'invalid')

    def test_no_plaintext(self):
        self.register()
        token = self.login()
        data = self.path.read_bytes()
        self.assertNotIn(PW.encode(),data)
        self.assertNotIn(token.encode(),data)

    def test_http_lifecycle(self):
        with AccountServer(0,self.path) as s:
            t = threading.Thread(target=s.serve_forever,daemon=True)
            t.start()
            def request(path, data=None, token=None):
                headers = {'Content-Type':'application/json'}
                if token: headers['Authorization'] = 'Bearer '+token
                req = urllib.request.Request(f'http://127.0.0.1:{s.server_port}'+path, data=None if data is None else json.dumps(data).encode(),headers=headers)
                try:
                    with urllib.request.urlopen(req,timeout=5) as r: return r.status,json.load(r)
                except urllib.error.HTTPError as r: return r.code,json.load(r)
            try:
                self.assertEqual(request('/health')[0],200)
                self.assertEqual(request('/v1/me')[0],401)
                self.assertEqual(request('/v1/accounts',{'email':'player@fixture.invalid','nickname':'PlayerOne','password':PW})[0],201)
                status,res = request('/v1/login',{'email':'player@fixture.invalid','password':PW})
                self.assertEqual(status,200)
                token=res['token']
                self.assertEqual(request('/v1/me',token=token)[1]['nickname'],'PlayerOne')
                self.assertEqual(request('/v1/presence',{'status':'busy'},token)[1]['presence'],'busy')
                self.assertEqual(request('/v1/logout',{},token)[0],200)
                self.assertEqual(request('/v1/me',token=token)[0],401)
            finally:
                s.shutdown(); t.join()
