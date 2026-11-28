import json
import socket
import tempfile
import time
import unittest
from pathlib import Path
from urllib.request import urlopen
from gp_lab import USER, digest, frame
from native_runtime_lab import NativeRuntime, Stream


class NativeRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.secret = 'fixture-only-password-1234'
        self.runtime = NativeRuntime(Path(self.tmp.name)/'fixture.db', fixture_password=self.secret)
        self.runtime.__enter__()
        self.addCleanup(self.runtime.__exit__, None, None, None)
        self.accounts = self.runtime.http.accounts

    def connect(self):
        sock = socket.create_connection(self.runtime.gp.server_address, timeout=4)
        self.addCleanup(sock.close)
        stream = Stream(sock)
        _, challenge = stream.read()
        v = digest(self.secret)
        response = digest(v+' '*48+USER+'CLIENT123'+challenge['challenge']+v)
        sock.sendall(frame('login', '', user=USER, challenge='CLIENT123', response=response, id=1))
        cmd, reply = stream.read()
        self.assertEqual(cmd, 'lc')
        self.assertEqual(reply['lc'], '2')
        self.assertEqual(int(reply['profileid']), self.runtime.gp.profile)
        return sock, reply['sesskey']

    def snapshot(self):
        with self.accounts.connection() as db:
            row = db.execute('SELECT status FROM accounts WHERE id=?', (self.runtime.gp.profile,)).fetchone()
            count = db.execute('SELECT count(*) FROM sessions WHERE account_id=?', (self.runtime.gp.profile,)).fetchone()[0]
            return row['status'], count

    def wait_for(self, expected):
        for _ in range(100):
            if self.snapshot() == expected:
                return
            time.sleep(.02)
        self.assertEqual(self.snapshot(), expected)

    def test_presence_and_logout(self):
        sock, session = self.connect()
        self.wait_for(('online', 1))
        msg = frame('status', 5, sesskey=session, statstring='Away', locstring='')
        sock.sendall(msg[:7]); sock.sendall(msg[7:]+frame('ka',''))
        self.wait_for(('away',1))
        sock.sendall(frame('status', 2, sesskey=session, statstring='', locstring=''))
        self.wait_for(('busy',1))
        sock.sendall(frame('logout','',sesskey=session))
        self.assertEqual(sock.recv(1), b'')
        self.wait_for(('busy',0))

    def test_disconnect_cleanup(self):
        sock, _ = self.connect()
        sock.close()
        self.wait_for(('online',0))

    def test_invalid_session(self):
        sock, session = self.connect()
        sock.sendall(frame('status', 5, sesskey='0', statstring='',locstring=''))
        self.assertEqual(sock.recv(1), b'')
        self.wait_for(('online',0))

    def test_health_scope(self):
        with urlopen(f'http://127.0.0.1:{self.runtime.http.server_port}/health',timeout=4) as r:
            health=json.load(r)
        self.assertTrue(health['gp_fixture_presence'])
        self.assertFalse(health['native_gamespy_compatible'])


if __name__ == '__main__':
    unittest.main()
