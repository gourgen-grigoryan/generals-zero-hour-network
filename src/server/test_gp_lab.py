import hashlib
import secrets
import socket
import threading
import unittest
from gp_lab import GPLab, USER, END, LIMIT


class GPTests(unittest.TestCase):
    def setUp(self):
        self.password = secrets.token_hex(24)
        self.server = GPLab(0, fixture_password=self.password)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def connect(self):
        s = socket.create_connection(self.server.server_address, timeout=3)
        self.addCleanup(s.close)
        fields = self.receive(s)
        self.assertEqual(fields['lc'], '1')
        return s, fields['challenge']

    def receive(self, s):
        data = b''
        while not data.endswith(END):
            chunk = s.recv(4096)
            if not chunk:
                self.fail('connection closed before complete response')
            data += chunk
        p = data[:-len(END)].decode('ascii').split('\\')[1:]
        return dict(zip(p[::2], p[1::2]))

    def calculate(self, first, second, password=None):
        md5 = lambda s: hashlib.md5(s.encode('ascii'), usedforsecurity=False).hexdigest()
        v = md5(password if password is not None else self.password)
        return md5(v + ' ' * 48 + USER + first + second + v)

    def login(self, challenge, user=USER, password=None):
        c = 'FIXTURE123'
        response = self.calculate(c, challenge, password)
        return (f'\\login\\\\challenge\\{c}\\user\\{user}\\partnerid\\0'
                f'\\response\\{response}\\id\\1\\final\\').encode('ascii')

    def test_valid_mutual_proof(self):
        s, challenge = self.connect()
        s.sendall(self.login(challenge))
        result = self.receive(s)
        self.assertEqual(result['lc'], '2')
        self.assertEqual(result['profileid'], '1')
        self.assertEqual(result['proof'], self.calculate(challenge, 'FIXTURE123'))
        self.assertGreater(int(result['sesskey']), 0)
        self.assertEqual(s.recv(1), b'')

    def test_wrong_password(self):
        s, challenge = self.connect()
        s.sendall(self.login(challenge, password='wrong'))
        self.assertEqual(self.receive(s)['err'], '260')

    def test_unknown_identity(self):
        s, challenge = self.connect()
        s.sendall(self.login(challenge, user='another@fixture.invalid'))
        self.assertEqual(self.receive(s)['err'], '260')

    def test_fragmented_frame(self):
        s, challenge = self.connect()
        wire = self.login(challenge)
        for part in (wire[:13], wire[13:-3], wire[-3:]):
            s.sendall(part)
        self.assertEqual(self.receive(s)['lc'], '2')

    def test_duplicate_fields_rejected(self):
        s, challenge = self.connect()
        s.sendall(self.login(challenge)[:-len(END)] + b'\\id\\2' + END)
        self.assertEqual(s.recv(1), b'')

    def test_registration_rejected(self):
        s, _ = self.connect()
        s.sendall(b'\\newuser\\\\id\\1\\final\\')
        self.assertEqual(self.receive(s)['err'], '260')

    def test_oversized_rejected(self):
        s, _ = self.connect()
        s.sendall(b'x' * (LIMIT + 1))
        self.assertEqual(s.recv(1), b'')

    def test_old_challenge_rejected(self):
        first, challenge = self.connect()
        wire = self.login(challenge)
        first.sendall(wire)
        self.assertEqual(self.receive(first)['lc'], '2')
        second, fresh = self.connect()
        self.assertNotEqual(challenge, fresh)
        second.sendall(wire)
        self.assertEqual(self.receive(second)['err'], '260')

    def test_loopback_only(self):
        self.assertEqual(self.server.server_address[0], '127.0.0.1')


if __name__ == '__main__':
    unittest.main()
