import asyncio
import json
import unittest
from urllib.request import urlopen
from chat_wire_lab import FIXTURES
from peer_wire_lab import STAGING
from master_wire_lab import LegacyListCipher, fixture_derived_key
from run_gzh_r25 import runtime
from test_master_list_lab import request


class CipherTests(unittest.TestCase):
    def test_sdk_reference_vector(self):
        key = fixture_derived_key(b'fixture1', bytes(range(8)))
        self.assertEqual(key.hex(), '6369103516056546')
        expected = bytes.fromhex('1d86157a6ddfd478a42e3220419ea9d7050eb25943656eba326f34fbccd35b7a')
        c = LegacyListCipher(key)
        self.assertEqual(c.transform(bytes(range(16))) + c.transform(bytes(range(16,32))), expected)
        self.assertEqual(LegacyListCipher(key).transform(expected, decode=True), bytes(range(32)))


class MasterRuntimeTests(unittest.IsolatedAsyncioTestCase):
    async def test_list_wire_shared_state(self):
        async with runtime() as (http, peer, master, *_):
            ports = http.fixture_ports.copy()
            def health():
                with urlopen(f'http://127.0.0.1:{ports["http_tcp"]}/health', timeout=3) as r:
                    return json.load(r)
            h = await asyncio.to_thread(health)
            self.assertEqual(h['version'], '0.25.0')
            self.assertFalse(h['native_gamespy_compatible'])
            async def query(frame):
                r,w = await asyncio.open_connection('127.0.0.1', ports['master_tcp'])
                try:
                    w.write(frame[:2]); await w.drain()
                    w.write(frame[2:]); await w.drain()
                    return await asyncio.wait_for(r.read(), 3)
                finally:
                    w.close(); await w.wait_closed()
            def decoded(data):
                self.assertEqual(data[:4], bytes((2 ^ 0xec,0,0,8 ^ 0xea)))
                return LegacyListCipher(fixture_derived_key(b'fixture1',data[4:12])).transform(data[12:],decode=True)
            frame = request()
            empty = decoded(await query(frame))
            self.assertEqual(empty, master.body(frame))
            r,w = await asyncio.open_connection('127.0.0.1', ports['chat_tcp'])
            try:
                w.write((f'NICK {FIXTURES[0]}\r\nUSER fixture localhost localhost :Fixture\r\nJOIN {STAGING}\r\n').encode())
                await w.drain()
                for fragment in (b' 001 ', b' JOIN ', b' 353 ', b' 366 '):
                    self.assertIn(fragment, await asyncio.wait_for(r.readline(), 3))
                listed = decoded(await query(frame))
                self.assertNotEqual(empty, listed)
                self.assertEqual(listed, master.body(frame))
                self.assertEqual(await query(request(game='external')), b'')
                self.assertEqual(await query(request(options=1)), b'')
                self.assertEqual(await query(b'\x00\x02'), b'')
            finally:
                w.close(); await w.wait_closed()
        with self.assertRaises(OSError):
            await asyncio.open_connection('127.0.0.1', ports['master_tcp'])


if __name__ == '__main__':
    unittest.main()
