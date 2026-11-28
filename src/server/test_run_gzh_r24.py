import asyncio
import json
import unittest
from urllib.request import urlopen
from run_gzh_r24 import runtime
from chat_wire_lab import FIXTURES
from peer_wire_lab import STAGING


class UnifiedFixtureTests(unittest.IsolatedAsyncioTestCase):
    async def test_shared_runtime(self):
        async with runtime() as (http, peer, master, nat, stats):
            def health():
                with urlopen(f'http://127.0.0.1:{http.server_port}/health', timeout=3) as r:
                    return json.load(r)
            h = await asyncio.to_thread(health)
            self.assertEqual(h['version'], '0.24.0')
            self.assertFalse(h['native_gamespy_compatible'])
            self.assertFalse(h['persistent_database'])
            self.assertEqual(len(h['listeners']), 6)
            self.assertEqual(h['master_list_codec'], 'in-process')
            self.assertIs(peer.runtime, http)
            self.assertIs(nat.runtime, http)
            self.assertEqual(master.listings(), [])
            r, w = await asyncio.open_connection('127.0.0.1', h['listeners']['chat_tcp'])
            try:
                w.write((f'NICK {FIXTURES[0]}\r\nUSER fixture localhost localhost :Fixture\r\n'
                         f'JOIN {STAGING}\r\n').encode('ascii'))
                await w.drain()
                for fragment in (b' 001 ', b' JOIN ', b' 353 ', b' 366 '):
                    self.assertIn(fragment, await asyncio.wait_for(r.readline(), 3))
                self.assertEqual(len(master.listings()), 1)
                self.assertEqual(len(http.rooms.list()), 1)
            finally:
                w.close()
                await w.wait_closed()
        with self.assertRaises(OSError):
            await asyncio.open_connection('127.0.0.1', h['listeners']['chat_tcp'])


if __name__ == '__main__':
    unittest.main()
