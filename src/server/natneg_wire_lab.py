"""R22: loopback-only GameSpy NATNeg v3 INIT/CONNECT fixture."""
import asyncio
import secrets
import struct
import time
from dataclasses import dataclass, field

from accounts import AccountError

MAGIC = bytes.fromhex('fdfc1e666ab2')
GAME = b'gzh-lab\0'
BASE = struct.Struct('!6sBBI')
INIT = struct.Struct('!BBB4sH')
CONNECT = struct.Struct('!4sHBB')
LOOP = b'\x7f\0\0\x01'


@dataclass
class Pair:
    room: str
    match: str
    tokens: tuple
    ids: tuple
    endpoints: tuple
    expires: float
    seen: tuple = field(default_factory=lambda: (set(), set()))


class NatNegLab:
    def __init__(self, runtime):
        self.runtime = runtime
        self.pairs = {}

    def _valid(self, pair):
        if time.monotonic() >= pair.expires:
            return False
        s = self.runtime
        try:
            with s.room_api_lock, s.rooms.lock:
                for token, pid in zip(pair.tokens, pair.ids):
                    if s.accounts.me(token)['profile_id'] != pid:
                        return False
                    room = s.rooms.member(pair.room, pid)
                    if room['state'] != 'started' or room['match_id'] != pair.match:
                        return False
                return True
        except AccountError:
            return False

    def _prune(self):
        for cookie, pair in list(self.pairs.items()):
            if not self._valid(pair):
                del self.pairs[cookie]

    def authorize(self, room_id, tokens, endpoints):
        """Trusted local fixture setup; no remote registration endpoint."""
        tokens, endpoints = tuple(tokens), tuple(endpoints)
        if len(tokens) != 2 or len(endpoints) != 2 or endpoints[0] == endpoints[1]:
            raise ValueError('two distinct local clients required')
        for ip, port in endpoints:
            if ip != '127.0.0.1' or type(port) is not int or not 1 <= port <= 65535:
                raise ValueError('loopback endpoint required')
        self._prune()
        if len(self.pairs) >= 64:
            raise ValueError('fixture capacity reached')
        s = self.runtime
        with s.room_api_lock, s.rooms.lock:
            ids = tuple(s.accounts.me(t)['profile_id'] for t in tokens)
            if ids[0] == ids[1]:
                raise ValueError('distinct profiles required')
            for pid in ids:
                room = s.rooms.member(room_id, pid)
                if room.get('state') != 'started':
                    raise AccountError(409, 'match_not_started')
            pair = Pair(room_id, room['match_id'], tokens, ids, endpoints, time.monotonic()+60)
        cookie = secrets.randbits(32)
        while not cookie or cookie in self.pairs:
            cookie = secrets.randbits(32)
        self.pairs[cookie] = pair
        return cookie

    def handle(self, data, source):
        """Reply only to the requesting, pre-authorized loopback endpoint."""
        if len(data) != BASE.size + INIT.size + len(GAME) or data[-len(GAME):] != GAME:
            return ()
        magic, version, kind, cookie = BASE.unpack_from(data)
        if (magic, version, kind) != (MAGIC, 3, 0):
            return ()
        porttype, index, gameport, ip, port = INIT.unpack_from(data, BASE.size)
        if porttype not in (1, 2, 3) or index not in (0, 1) or gameport != 0 or ip != LOOP:
            return ()
        pair = self.pairs.get(cookie)
        if pair is None or source != pair.endpoints[index]:
            return ()
        if not self._valid(pair):
            del self.pairs[cookie]
            return ()
        if port not in (0, source[1]):
            return ()
        pair.seen[index].add(porttype)
        ack = BASE.pack(MAGIC, 3, 1, cookie) + data[BASE.size:BASE.size+INIT.size]
        if all(seen == {1, 2, 3} for seen in pair.seen):
            # A retry by either client retrieves its partner's approved local endpoint.
            connect = BASE.pack(MAGIC, 3, 5, cookie) + CONNECT.pack(LOOP, pair.endpoints[1-index][1], 0, 0)
            return ack, connect
        return (ack,)


class Listener(asyncio.DatagramProtocol):
    def __init__(self, lab):
        self.lab = lab

    def connection_made(self, transport):
        self.transport = transport

    def datagram_received(self, data, address):
        if address[0] == '127.0.0.1':
            for reply in self.lab.handle(data, address):
                self.transport.sendto(reply, address)


async def start_listener(lab, port=0):
    transport, _ = await asyncio.get_running_loop().create_datagram_endpoint(
        lambda: Listener(lab), local_addr=('127.0.0.1', port))
    return transport
