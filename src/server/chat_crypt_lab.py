"""Local-only synthetic GameSpy Chat stream-encoding fixture.
Legacy encoding is not modern encryption or authentication.
"""
import asyncio
import secrets
from chat_wire_lab import parse_line
from peer_wire_lab import PeerWireLab, PeerClient, STAGING, CHANNEL

TITLE = 'gzh-lab'
FIXTURE_KEY = b'GZH-chat-fixture'


class ChatStream:
    def __init__(self, nonce):
        if not isinstance(nonce, bytes) or len(nonce) != 16:
            raise ValueError('fixture nonce must be sixteen bytes')
        key = bytes(c ^ FIXTURE_KEY[i % len(FIXTURE_KEY)] for i, c in enumerate(nonce))
        self.deck = list(reversed(range(256)))
        j = 0
        for i in range(256):
            j = (j + self.deck[i] + key[i % len(key)]) & 255
            self.deck[i], self.deck[j] = self.deck[j], self.deck[i]
        self.i = self.j = 0

    def transform(self, data):
        out = bytearray()
        for byte in data:
            self.i = (self.i + 1) & 255
            self.j = (self.j + self.deck[self.i]) & 255
            self.deck[self.i], self.deck[self.j] = self.deck[self.j], self.deck[self.i]
            out.append(byte ^ self.deck[(self.deck[self.i] + self.deck[self.j]) & 255])
        return bytes(out)


class EncodedPeer(PeerClient):
    def __init__(self, lab, writer):
        super().__init__(lab, writer)
        self.outbound = None

    def send(self, line):
        if self.writer.is_closing():
            return
        raw = (line + '\r\n').encode('ascii')
        if len(raw) > 512 or self.writer.transport.get_write_buffer_size() > 16384:
            self.writer.close()
            return
        self.writer.write(self.outbound.transform(raw) if self.outbound else raw)


class EncodedPeerLab(PeerWireLab):
    async def handle(self, reader, writer):
        if len(self.clients) >= 8:
            writer.close()
            await writer.wait_closed()
            return
        client = EncodedPeer(self, writer)
        task = asyncio.current_task()
        self.tasks.add(task)
        self.clients.add(client)
        try:
            raw = await asyncio.wait_for(reader.readline(), 10)
            if parse_line(raw) != ('CRYPT', ['des', '1', TITLE]):
                return
            incoming, outgoing = (secrets.token_hex(8).encode() for _ in range(2))
            client.numeric('705', f'{incoming.decode()} {outgoing.decode()}')
            await asyncio.wait_for(writer.drain(), 3)
            decoder = ChatStream(incoming)
            client.outbound = ChatStream(outgoing)
            pending = bytearray()
            while not writer.is_closing():
                raw = await asyncio.wait_for(reader.read(512), 30)
                if not raw:
                    break
                pending.extend(decoder.transform(raw))
                while b'\r\n' in pending:
                    end = pending.index(b'\r\n') + 2
                    frame = bytes(pending[:end])
                    del pending[:end]
                    cmd, args = parse_line(frame)
                    if not client.command(cmd, args):
                        return
                if len(pending) >= 512:
                    break
                await asyncio.wait_for(writer.drain(), 3)
        except (OSError, ValueError, UnicodeError, asyncio.TimeoutError):
            pass
        finally:
            try:
                self.leave_channel(client, STAGING)
                self.leave_channel(client, CHANNEL)
            finally:
                self.clients.discard(client)
                writer.close()
                try:
                    await writer.wait_closed()
                except OSError:
                    pass
                self.tasks.discard(task)
