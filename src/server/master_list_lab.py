"""Offline GameSpy ServerBrowser v1/encoding3 list codec over local R19/R20 state.
No network listener, encryption, external registration, or real game identity.
"""
from dataclasses import dataclass
import struct

from browser_runtime_lab import GameBrowser

GAME = 'gzh-lab'
FIELDS = {'hostname': 0, 'mapname': 0, 'numplayers': 1, 'maxplayers': 1}
LOCAL = b'\x7f\x00\x00\x01'


@dataclass(frozen=True)
class ListRequest:
    version: int
    fields: tuple
    limit: int


def parse_request(frame):
    """Decode the SDK list request subset; unsupported features fail closed."""
    if not isinstance(frame, bytes) or not 25 <= len(frame) <= 767:
        raise ValueError('invalid list frame length')
    if int.from_bytes(frame[:2], 'big') != len(frame) or frame[2:5] != b'\x00\x01\x03':
        raise ValueError('unsupported list frame')
    version = int.from_bytes(frame[5:9], 'little')
    pos = 9

    def text(maxlen):
        nonlocal pos
        end = frame.find(b'\x00', pos, min(len(frame), pos + maxlen + 1))
        if end < 0:
            raise ValueError('invalid string')
        value = frame[pos:end].decode('ascii')
        if value and not value.isprintable():
            raise ValueError('invalid string')
        pos = end + 1
        return value

    if text(64) != GAME or text(64) != GAME:
        raise ValueError('fixture game only')
    if pos + 8 > len(frame):
        raise ValueError('missing challenge')
    pos += 8  # Framing only. No authentication or encryption is provided.
    if text(256):
        raise ValueError('filters unsupported')
    raw = text(256)
    fields = tuple(raw[1:].split('\\')) if raw.startswith('\\') else ()
    if (raw and not fields) or any(k not in FIELDS for k in fields) or len(set(fields)) != len(fields):
        raise ValueError('unsupported fields')
    if len(frame) - pos < 4:
        raise ValueError('missing options')
    options = int.from_bytes(frame[pos:pos+4], 'big')
    pos += 4
    if options & ~129:
        raise ValueError('unsupported options')
    limit = 1  # R19 exposes one staging fixture and one query endpoint.
    if options & 128:
        if len(frame) - pos != 4:
            raise ValueError('invalid limit')
        count = int.from_bytes(frame[pos:pos+4], 'little')
        if not 1 <= count <= 1000:
            raise ValueError('invalid limit')
        limit = min(count, 1)
        pos += 4
    if pos != len(frame):
        raise ValueError('trailing bytes')
    return ListRequest(version, fields, limit)


class MasterList:
    """Registry is a live view of trusted in-process staging state, not heartbeat input."""
    def __init__(self, peer, query_port):
        if type(query_port) is not int or not 1 <= query_port < 65535:
            raise ValueError('invalid query port')
        self.peer = peer
        self.port = query_port

    def listings(self):
        runtime = self.peer.runtime
        with runtime.room_api_lock, runtime.rooms.lock:
            return [GameBrowser.listing(r) for r in runtime.rooms.list()
                    if r['id'] == self.peer.room_id and r['mode'] == 'custom'
                    and r['state'] == 'staging']

    def body(self, frame):
        """Return the decoded-list body for offline tests only, never a TCP response."""
        request = parse_request(frame)
        out = bytearray(LOCAL + struct.pack('!H', self.port))
        out.append(len(request.fields))
        for key in request.fields:
            out.extend(bytes([FIELDS[key]]) + key.encode('ascii') + b'\x00')
        out.append(0)  # no popular strings
        for row in self.listings()[:request.limit]:
            values = bytearray()
            for key in request.fields:
                value = row[key]
                if FIELDS[key] == 0:
                    text = '' if value is None else str(value)
                    if len(text) > 96 or not text.isascii() or (text and not text.isprintable()):
                        raise ValueError('invalid fixture metadata')
                    values.extend(b'\xff' + text.encode('ascii') + b'\x00')
                else:
                    if type(value) is not int or not 0 <= value <= 8:
                        raise ValueError('invalid player count')
                    values.append(value)
            out.extend(bytes([64 if request.fields else 0]) + LOCAL + values)
        out.extend(b'\x00\xff\xff\xff\xff')
        return bytes(out)
