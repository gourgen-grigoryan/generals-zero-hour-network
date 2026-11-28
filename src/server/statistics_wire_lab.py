"""R23: in-process, decoded GameSpy persistent-data read subset for local fixtures."""
from dataclasses import dataclass
import re

from accounts import AccountError
from statistics_runtime_lab import StatisticsView

FINAL = b'\\final\\'
MAX_REQUEST = 1024
KEYS = ('gzh_dev_custom_count', 'gzh_dev_normal_count',
        'gzh_dev_ranked_count', 'gzh_dev_verified_available')


class StatisticsProtocolError(ValueError):
    pass


@dataclass(frozen=True)
class ReadRequest:
    pid: int
    ptype: int
    index: int
    lid: int
    keys: tuple
    modified_since: int


def integer(value):
    if not re.fullmatch(r'[0-9]{1,10}', value):
        raise StatisticsProtocolError('invalid integer')
    result = int(value)
    if result > 2147483647:
        raise StatisticsProtocolError('integer out of range')
    return result


def parse_read(message):
    """Accept one complete decoded getpd statement, not an encrypted stream."""
    if not isinstance(message, bytes) or len(message) > MAX_REQUEST or not message.endswith(FINAL):
        raise StatisticsProtocolError('invalid frame')
    try:
        pieces = message[:-len(FINAL)].decode('ascii').split('\\')
    except UnicodeError as exc:
        raise StatisticsProtocolError('invalid encoding') from exc
    if pieces[:3] != ['', 'getpd', ''] or (len(pieces)-3) % 2:
        raise StatisticsProtocolError('unsupported statement')
    fields = {}
    for key, value in zip(pieces[3::2], pieces[4::2]):
        if key in fields or key not in ('pid','ptype','dindex','keys','lid','mod'):
            raise StatisticsProtocolError('invalid field')
        fields[key] = value
    if not {'pid','ptype','dindex','keys','lid'} <= fields.keys():
        raise StatisticsProtocolError('missing field')
    raw_keys = fields['keys']
    keys = tuple(raw_keys.lstrip('\x01').split('\x01')) if raw_keys else ()
    if any(not re.fullmatch(r'[A-Za-z0-9_]{1,64}', k) for k in keys) or len(set(keys)) != len(keys) or len(keys)>16:
        raise StatisticsProtocolError('invalid key selection')
    return ReadRequest(integer(fields['pid']), integer(fields['ptype']),
                       integer(fields['dindex']), integer(fields['lid']), keys,
                       integer(fields.get('mod','0')))


def response(req, success=False, data=b''):
    # The SDK callback correlates pid/lid and uses the explicit byte length.
    prefix = (f'\\getpdr\\{int(success)}\\pid\\{req.pid}\\lid\\{req.lid}'
              f'\\mod\\0\\length\\{len(data)}\\data\\').encode('ascii')
    return prefix + data + FINAL


class StatisticsWireLab:
    """Trusted in-process caller passes an existing R17 token separately.

    No listener, no legacy authentication, no writes, no official ratings.
    """
    def __init__(self, accounts):
        self.view = StatisticsView(accounts)

    def read(self, token, message):
        req = parse_read(message)
        # Only private read-only, index zero. No conditional modification contract.
        if req.ptype != 0 or req.index != 0 or req.modified_since != 0:
            return response(req)
        try:
            view = self.view.player(token)
        except AccountError:
            return response(req)
        if req.pid != view['profile_id']:
            return response(req)
        counts = view['recorded_match_counts']
        values = dict(zip(KEYS, (counts['custom'], counts['normal'], counts['ranked'], 0)))
        selected = req.keys or KEYS
        if any(key not in values for key in selected):
            return response(req)
        # GZH-specific fixture keys, NOT the original game's statistics schema.
        data = ''.join(f'\\{key}\\{values[key]}' for key in selected).encode('ascii') + b'\x00'
        return response(req, True, data)
