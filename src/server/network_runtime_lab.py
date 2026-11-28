"""R15: local match connection lifecycle; not native EA NAT negotiation."""
import argparse
import tempfile
import threading
import time
from pathlib import Path

from accounts import AccountError
from browser_runtime_lab import BrowserRuntime, Handler as BrowserHandler


class Connections:
    def __init__(self, server):
        self.server = server

    def call(self, token, room_id, action):
        s = self.server
        with s.room_api_lock, s.rooms.lock:
            pid = s.accounts.me(token)['profile_id']
            room = s.rooms.member(room_id, pid)
            if room.get('state') != 'started':
                raise AccountError(409, 'match_not_started')
            transport = s.transport
            transport.prune(time.monotonic())
            if action == 'prepare':
                # Reuse R7's loopback-only transport authorization.
                return transport.issue(room_id, pid)
            if action == 'cancel':
                for key, record in list(transport.tickets.items()):
                    if record['room'] == room_id and record['pid'] == pid:
                        del transport.tickets[key]
            elif action != 'status':
                raise AccountError(400, 'unsupported_connection_operation')
            records = {t['pid']: t for t in transport.tickets.values()
                       if t['room'] == room_id and t['match'] == room['match_id']}
            players = []
            for player_id in sorted(room['players']):
                record = records.get(player_id)
                state = ('waiting' if record is None else
                         'connected' if record['addr'] is not None else 'prepared')
                players.append(dict(profile_id=player_id, state=state))
            return dict(match_id=room['match_id'], players=players,
                        all_connected=all(p['state'] == 'connected' for p in players),
                        mode='loopback_lab', native_nat_compatible=False)


class Handler(BrowserHandler):
    def dispatch(self):
        if self.command == 'GET' and self.path == '/health':
            status, data = super().dispatch()
            data.update(version='0.15.0', connection_lifecycle=True,
                        native_nat_compatible=False)
            return status, data
        parts = self.path.split('/')
        if len(parts) == 5 and parts[1:3] == ['v1', 'rooms'] and parts[4] == 'connection':
            if self.command == 'GET':
                return 200, self.server.connections.call(self.token(), parts[3], 'status')
            if self.command == 'POST':
                action = self.payload().get('action')
                if action not in ('prepare', 'cancel'):
                    raise AccountError(400, 'unsupported_connection_operation')
                return (201 if action == 'prepare' else 200), self.server.connections.call(self.token(), parts[3], action)
        return super().dispatch()


class NetworkRuntime(BrowserRuntime):
    def __init__(self, database, http_port=0, gp_port=0, *, fixture_password=None):
        super().__init__(database, http_port, gp_port, fixture_password=fixture_password)
        self.http.connections = Connections(self.http)
        self.http.RequestHandlerClass = Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--http-port', type=int, default=18090)
    parser.add_argument('--gp-port', type=int, default=18081)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='gzh-network-fixture-') as tmp:
        with NetworkRuntime(Path(tmp)/'fixture.sqlite3', args.http_port, args.gp_port) as runtime:
            print(f'R15 HTTP 127.0.0.1:{runtime.http.server_port}; local UDP 127.0.0.1:{runtime.http.transport.port}', flush=True)
            print('Synthetic local accounts only; no native NAT endpoint.', flush=True)
            try:
                threading.Event().wait()
            except KeyboardInterrupt:
                pass


if __name__ == '__main__':
    main()
