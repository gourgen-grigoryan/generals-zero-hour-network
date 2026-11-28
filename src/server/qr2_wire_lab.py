"""Loopback-only QR2 selected server-key query fixture over R19 room state."""
import argparse
import asyncio
import tempfile
from pathlib import Path

from browser_runtime_lab import GameBrowser
from peer_wire_lab import PeerWireLab
from run_gzh_r17 import PersistentRuntime

# Standard QR2 reserved server keys; only public fixture metadata.
KEYS = {1: 'hostname', 5: 'mapname', 8: 'numplayers', 10: 'maxplayers'}


def answer_query(data, row):
    """Selected server keys, no player/team, challenge or split extensions."""
    if not 11 <= len(data) <= 15 or data[:3] != b'\xfe\xfd\x00':
        return None
    count = data[7]
    if not 1 <= count <= len(KEYS) or len(data) != 10 + count:
        return None
    keys = data[8:8 + count]
    if data[8 + count:] != b'\x00\x00' or len(set(keys)) != count:
        return None
    if row is None or any(key not in KEYS for key in keys):
        return None
    parts = []
    for key in keys:
        value = row.get(KEYS[key])
        # Do not claim an unknown map/version or transmit control characters.
        text = '' if value is None else str(value)
        if not text.isascii() or (text and not text.isprintable()) or len(text) > 64:
            return None
        parts.append(text.encode('ascii') + b'\x00')
    return b'\x00' + data[3:7] + b''.join(parts)


class QueryFixture(asyncio.DatagramProtocol):
    def __init__(self, peer):
        self.peer = peer
        self.transport = None

    def connection_made(self, transport):
        self.transport = transport

    def datagram_received(self, data, address):
        if address[0] != '127.0.0.1' or len(data) > 15:
            return
        room_id = self.peer.room_id
        if room_id is None:
            return
        runtime = self.peer.runtime
        with runtime.room_api_lock, runtime.rooms.lock:
            room = next((r for r in runtime.rooms.list()
                         if r['id'] == room_id and r['state'] == 'staging'), None)
            row = GameBrowser.listing(room) if room is not None else None
        reply = answer_query(data, row)
        if reply is not None:
            self.transport.sendto(reply, address)


async def start_query_fixture(peer, port=0):
    transport, _ = await asyncio.get_running_loop().create_datagram_endpoint(
        lambda: QueryFixture(peer), local_addr=('127.0.0.1', port))
    return transport, transport.get_extra_info('sockname')[1]


async def run(chat_port, query_port):
    with tempfile.TemporaryDirectory(prefix='gzh-r20-fixture-') as tmp:
        with PersistentRuntime(0, Path(tmp) / 'fixture.sqlite3') as runtime:
            peer = PeerWireLab(runtime)
            tcp = await peer.start(chat_port)
            udp = None
            try:
                udp, port = await start_query_fixture(peer, query_port)
                print(f'R20 fixture: TCP 127.0.0.1:{tcp}; UDP 127.0.0.1:{port}', flush=True)
                await asyncio.Event().wait()
            finally:
                if udp is not None:
                    udp.close()
                await peer.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chat-port', type=int, default=18091)
    parser.add_argument('--query-port', type=int, default=18092)
    args = parser.parse_args()
    try:
        asyncio.run(run(args.chat_port, args.query_port))
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
