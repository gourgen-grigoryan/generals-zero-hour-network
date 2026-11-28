import asyncio
import unittest
from chat_crypt_lab import ChatStream, TITLE
from chat_wire_lab import FIXTURES
from peer_wire_lab import STAGING
from run_gzh_r26 import runtime


class CipherTests(unittest.TestCase):
    def test_reference_vector(self):
        nonce = b'0123456789abcdef'
        expected = bytes.fromhex('1ad76c0319bfa6bdc90cc8c6ddd68bea48b501fa1d6c8f4b130fd453c3b8d3fd')
        c = ChatStream(nonce)
        self.assertEqual(c.transform(bytes(range(11))) + c.transform(bytes(range(11,32))), expected)
        self.assertEqual(ChatStream(nonce).transform(expected), bytes(range(32)))


class Client:
    def __init__(self, r, w, enc, dec):
        self.r, self.w, self.enc, self.dec = r,w,enc,dec
        self.buf = bytearray()

    @classmethod
    async def open(cls, port):
        r,w = await asyncio.open_connection('127.0.0.1',port)
        w.write(f'CRYPT des 1 {TITLE}\r\n'.encode()); await w.drain()
        reply = (await asyncio.wait_for(r.readline(),3)).split()
        assert reply[1] == b'705', reply
        return cls(r,w,ChatStream(reply[-2]),ChatStream(reply[-1]))

    async def send(self, text):
        raw = self.enc.transform(text.encode())
        self.w.write(raw[:3]); await self.w.drain()
        self.w.write(raw[3:]); await self.w.drain()

    async def line(self):
        while b'\r\n' not in self.buf:
            raw = await asyncio.wait_for(self.r.read(512),3)
            if not raw:
                raise EOFError('fixture connection closed')
            self.buf.extend(self.dec.transform(raw))
        end = self.buf.index(b'\r\n')+2
        line = bytes(self.buf[:end]); del self.buf[:end]
        return line

    async def close(self):
        self.w.close(); await self.w.wait_closed()


class WireTests(unittest.IsolatedAsyncioTestCase):
    async def test_shared_room_and_chat(self):
        async with runtime() as (http,peer,master,*_):
            port = http.fixture_ports['chat_tcp']
            a,b = await Client.open(port), await Client.open(port)
            try:
                for c,nick in zip((a,b),FIXTURES):
                    await c.send(f'NICK {nick}\r\nUSER fixture localhost localhost :Fixture\r\nJOIN {STAGING}\r\n')
                    for token in (b' 001 ',b' JOIN ',b' 353 ',b' 366 '):
                        self.assertIn(token,await c.line())
                self.assertIn(b' JOIN ',await a.line())
                self.assertEqual(len(peer.staging),2)
                await a.send(f'PRIVMSG {STAGING} :fixture message\r\n')
                self.assertIn(b'fixture message',await b.line())
                await b.send(f'PART {STAGING}\r\n')
                self.assertIn(b' PART ',await a.line())
                self.assertEqual(len(peer.staging),1)
            finally:
                await a.close(); await b.close()

    async def test_reject_nonfixture_and_plaintext(self):
        async with runtime() as (http,*_):
            for command in (b'CRYPT des 1 other-title\r\n', b'NICK FixtureAlpha\r\n'):
                r,w = await asyncio.open_connection('127.0.0.1',http.fixture_ports['chat_tcp'])
                try:
                    w.write(command); await w.drain()
                    self.assertEqual(await asyncio.wait_for(r.read(),3),b'')
                finally:
                    w.close(); await w.wait_closed()
            c = await Client.open(http.fixture_ports['chat_tcp'])
            try:
                await c.send('LOGIN fixture\r\n')
                self.assertIn(b'Legacy authentication disabled',await c.line())
            finally:
                await c.close()
