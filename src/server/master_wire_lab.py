"""Loopback-only ServerBrowser encoding-3 response for the synthetic GZH title."""
import asyncio
import secrets
from master_list_lab import GAME, parse_request

# Deliberately public fixture key; not a retail game key or a security mechanism.
FIXTURE_KEY = b'GZH-lab-fixture'


class LegacyListCipher:
    """Encoding-3 state machine, scoped to local interoperability fixtures."""
    def __init__(self, key):
        if len(key) != 8:
            raise ValueError('expected eight-byte derived key')
        deck = list(range(256))
        acc = cursor = 0
        for last in range(255, 0, -1):
            mask = (1 << last.bit_length()) - 1
            for attempt in range(12):
                acc = (deck[acc] + key[cursor]) % 256
                cursor += 1
                if cursor == len(key):
                    cursor = 0
                    acc = (acc + len(key)) % 256
                slot = acc & mask
                if attempt == 11:
                    slot %= last
                if slot <= last:
                    break
            deck[last], deck[slot] = deck[slot], deck[last]
        self.deck = deck
        self.rotor, self.ratchet, self.avalanche = (deck[i] for i in (1, 3, 5))
        self.plain, self.cipher = deck[7], deck[acc]

    def transform(self, data, *, decode=False):
        out = bytearray()
        d = self.deck
        for value in data:
            self.ratchet = (self.ratchet + d[self.rotor]) % 256
            self.rotor = (self.rotor + 1) % 256
            saved = d[self.cipher]
            d[self.cipher] = d[self.ratchet]
            d[self.ratchet] = d[self.plain]
            d[self.plain] = d[self.rotor]
            d[self.rotor] = saved
            self.avalanche = (self.avalanche + d[saved]) % 256
            mask = d[(d[self.avalanche] + d[self.rotor]) % 256] ^ d[d[(d[self.plain] + d[self.cipher] + d[self.ratchet]) % 256]]
            result = value ^ mask
            self.plain, self.cipher = (result, value) if decode else (value, result)
            out.append(result)
        return bytes(out)


def fixture_derived_key(client, server):
    if len(client) != 8 or len(server) != 8:
        raise ValueError('invalid fixture challenge')
    result = bytearray(client)
    for i, value in enumerate(server):
        result[(i * FIXTURE_KEY[i % len(FIXTURE_KEY)]) % 8] ^= result[i % 8] ^ value
    return bytes(result)


def encode_list(master, request, challenge=None):
    parse_request(request)  # validates fixture game, length and supported options
    start = 9 + 2 * (len(GAME) + 1)
    client = request[start:start+8]
    end = request.index(b'\0', start+8)
    end = request.index(b'\0', end+1)
    options = int.from_bytes(request[end+1:end+5], 'big')
    if options not in (0, 128):
        raise ValueError('unsupported fixture request options')
    server = secrets.token_bytes(8) if challenge is None else challenge
    key = fixture_derived_key(client, server)
    header = bytes((2 ^ 0xec, 0, 0, 8 ^ 0xea)) + server
    return header + LegacyListCipher(key).transform(master.body(request))


class MasterListener:
    def __init__(self, master):
        self.master = master
        self.server = None
        self.clients = set()
        self.tasks = set()

    async def start(self, port=0):
        self.server = await asyncio.start_server(self.handle, '127.0.0.1', port, limit=1024, backlog=16)
        return self.server.sockets[0].getsockname()[1]

    async def handle(self, reader, writer):
        if len(self.clients) >= 8:
            writer.close()
            return
        self.clients.add(writer)
        task = asyncio.current_task()
        self.tasks.add(task)
        try:
            async def request():
                prefix = await reader.readexactly(2)
                size = int.from_bytes(prefix, 'big')
                if not 25 <= size <= 767:
                    raise ValueError('invalid frame size')
                return prefix + await reader.readexactly(size-2)
            frame = await asyncio.wait_for(request(), 3)
            writer.write(encode_list(self.master, frame))
            await asyncio.wait_for(writer.drain(), 3)
        except (ValueError, OSError, asyncio.TimeoutError, asyncio.IncompleteReadError):
            pass
        finally:
            writer.close()
            try:
                await writer.wait_closed()
            except OSError:
                pass
            self.clients.discard(writer)
            self.tasks.discard(task)

    async def close(self):
        if self.server is not None:
            self.server.close()
            await self.server.wait_closed()
        for writer in tuple(self.clients):
            writer.close()
        if self.tasks:
            await asyncio.gather(*tuple(self.tasks), return_exceptions=True)
