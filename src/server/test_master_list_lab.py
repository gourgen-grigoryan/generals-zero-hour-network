import asyncio
import struct
import tempfile
import unittest
from pathlib import Path

from chat_wire_lab import FIXTURES
from master_list_lab import GAME, MasterList, parse_request
from peer_wire_lab import PeerWireLab
from qr2_wire_lab import start_query_fixture
from run_gzh_r17 import PersistentRuntime


def request(fields='\\hostname\\numplayers\\maxplayers', options=0, extra=b'', game=GAME, filter_text=''):
    game = game.encode('ascii') + b'\x00'
    data = (b'\x00\x01\x03' + struct.pack('<I', 1) + game + game + b'fixture1'
            + filter_text.encode() + b'\x00' + fields.encode() + b'\x00'
            + struct.pack('!I', options) + extra)
    return struct.pack('!H', len(data)+2) + data


class CodecTests(unittest.TestCase):
    def test_request(self):
        parsed = parse_request(request())
        self.assertEqual(parsed.fields, ('hostname', 'numplayers', 'maxplayers'))
        self.assertEqual(parsed.version, 1)

    def test_limit(self):
        self.assertEqual(parse_request(request(options=128, extra=struct.pack('<I', 8))).limit, 1)

    def test_reject_unsupported(self):
        for frame in (request(game='external'), request(filter_text='x'), request(fields='\\unknown'),
                      request(fields='\\hostname\\hostname'), request(options=8),
                      request(options=128), request(options=128, extra=b'\x00'*4),
                      request()[:-1], request()+b'\x00'):
            with self.subTest(frame=frame), self.assertRaises(ValueError):
                parse_request(frame)


class RegistryTests(unittest.IsolatedAsyncioTestCase):
    async def test_live_list(self):
        with tempfile.TemporaryDirectory() as tmp:
            with PersistentRuntime(0, Path(tmp)/'fixture.sqlite3') as runtime:
                peer = PeerWireLab(runtime)
                udp, port = await start_query_fixture(peer)
                try:
                    master = MasterList(peer, port)
                    frame = request()
                    header = (b'\x7f\x00\x00\x01' + struct.pack('!H', port) +
                              b'\x03\x00hostname\x00\x01numplayers\x00\x01maxplayers\x00\x00')
                    end = b'\x00\xff\xff\xff\xff'
                    self.assertEqual(master.body(frame), header + end)
                    a,b = [peer.tokens[n] for n in FIXTURES]
                    room = runtime.peer.call(a, dict(action='create_staging', name='Local', capacity=2))
                    peer.room_id = room['id']
                    row = b'\x40\x7f\x00\x00\x01\xffFixtureAlpha\x00'
                    self.assertEqual(master.body(frame), header + row + b'\x01\x02' + end)
                    runtime.peer.call(b, dict(action='join_staging', room_id=room['id']))
                    self.assertEqual(master.body(frame), header + row + b'\x02\x02' + end)
                    self.assertEqual(master.body(request(fields='\\mapname')),
                        b'\x7f\x00\x00\x01'+struct.pack('!H', port)+b'\x01\x00mapname\x00\x00\x40\x7f\x00\x00\x01\xff\x00'+end)
                    runtime.peer.call(a, dict(action='leave_staging', room_id=room['id']))
                    self.assertEqual(master.body(frame), header + end)
                finally:
                    udp.close()
                    await peer.close()


if __name__ == '__main__':
    unittest.main()
