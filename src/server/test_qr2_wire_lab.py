import asyncio
import socket
import tempfile
import unittest
from pathlib import Path

from chat_wire_lab import FIXTURES
from peer_wire_lab import PeerWireLab
from qr2_wire_lab import answer_query, start_query_fixture
from run_gzh_r17 import PersistentRuntime


class QueryTests(unittest.TestCase):
    def test_selected_keys(self):
        packet = bytes.fromhex('fe fd 00 01 02 03 04 04 01 05 08 0a 00 00')
        row = dict(hostname='Local', mapname=None, numplayers=1, maxplayers=2)
        self.assertEqual(answer_query(packet, row), b'\x00\x01\x02\x03\x04Local\x00\x001\x002\x00')

    def test_unsupported_requests(self):
        row = dict(hostname='Local')
        for request in (b'', bytes.fromhex('fe fd 00 01 02 03 04 ff 00 00'),
                        bytes.fromhex('fe fd 00 01 02 03 04 01 03 00 00'),
                        bytes.fromhex('fe fd 00 01 02 03 04 01 01 00 00 01')):
            self.assertIsNone(answer_query(request, row))
        self.assertIsNone(answer_query(bytes.fromhex('fe fd 00 01 02 03 04 01 01 00 00'), None))


class LiveTests(unittest.IsolatedAsyncioTestCase):
    async def test_shared_room_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            with PersistentRuntime(0, Path(tmp)/'fixture.sqlite3') as runtime:
                peer = PeerWireLab(runtime)
                udp, port = await start_query_fixture(peer)
                sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                sock.setblocking(False)
                loop = asyncio.get_running_loop()
                try:
                    a,b = [peer.tokens[n] for n in FIXTURES]
                    room = runtime.peer.call(a, dict(action='create_staging', name='Local', capacity=2))
                    peer.room_id = room['id']
                    packet = bytes.fromhex('fe fd 00 01 02 03 04 02 08 0a 00 00')
                    async def query():
                        await loop.sock_sendto(sock, packet, ('127.0.0.1', port))
                        data, _ = await asyncio.wait_for(loop.sock_recvfrom(sock, 256), 2)
                        return data[5:]
                    self.assertEqual(await query(), b'1\x002\x00')
                    runtime.peer.call(b, dict(action='join_staging', room_id=room['id']))
                    self.assertEqual(await query(), b'2\x002\x00')
                    runtime.peer.call(a, dict(action='leave_staging', room_id=room['id']))
                    await loop.sock_sendto(sock, packet, ('127.0.0.1', port))
                    with self.assertRaises(asyncio.TimeoutError):
                        await asyncio.wait_for(loop.sock_recvfrom(sock, 256), 0.15)
                finally:
                    sock.close()
                    udp.close()
                    await peer.close()


if __name__ == '__main__':
    unittest.main()
