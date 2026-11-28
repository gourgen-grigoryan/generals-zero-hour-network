"""R13: local Peer operation adapter over the existing unified room state."""
import argparse
import tempfile
import threading
import time
from pathlib import Path

from accounts import AccountError
from native_runtime_lab import NativeRuntime, LabHandler


class PeerLobby:
    """Transport-neutral operations; accepts only an already authenticated local session."""
    def __init__(self, server):
        self.server = server

    def call(self, token, request):
        s = self.server
        with s.room_api_lock, s.rooms.lock:
            user = s.accounts.me(token)
            pid = user['profile_id']
            rooms = s.rooms
            action = request.get('action')
            if action == 'join_group':
                # Single local group. Moving from staging explicitly leaves that room.
                if pid in rooms.membership:
                    rooms.leave(rooms.membership[pid], pid)
                return {'group_id': 1, 'room_type': 'group'}
            if action == 'list_games':
                return {'rooms': [r for r in rooms.list()
                                  if r['mode'] == 'custom' and r['state'] == 'staging']}
            if action == 'enum_group':
                if pid in rooms.membership:
                    raise AccountError(409, 'in_staging_room')
                with s.accounts.connection() as db:
                    rows = db.execute('SELECT DISTINCT a.id,a.nickname FROM accounts a '
                                      'JOIN sessions s ON s.account_id=a.id WHERE s.expires>? '
                                      'ORDER BY a.id LIMIT 1001', (int(time.time()),)).fetchall()
                return {'players': [dict(profile_id=r['id'], nickname=r['nickname'])
                                    for r in rows[:1000] if r['id'] not in rooms.membership],
                        'truncated': len(rows)>1000}
            if action == 'create_staging':
                if request.get('password') not in (None, ''):
                    raise AccountError(400, 'protected_rooms_not_supported')
                return rooms.create(user, request.get('name'), request.get('capacity'))
            if action == 'join_staging':
                key = self.key(request)
                return rooms.join(key, user)
            if action == 'leave_staging':
                return rooms.leave(self.key(request), pid)
            if action == 'enum_staging':
                room = rooms.member(self.key(request), pid)
                return {'players': rooms.snapshot(room)['players']}
            if action == 'ready':
                return rooms.ready(self.key(request), pid, request.get('ready'))
            if action == 'room_message':
                return rooms.chat(rooms.membership.get(pid), user, request.get('message'), True)
            if action == 'room_history':
                return {'messages': rooms.chat(rooms.membership.get(pid), user)}
            if action == 'start_game':
                return rooms.start(self.key(request), pid, request.get('map'))
            raise AccountError(400, 'unsupported_peer_operation')

    @staticmethod
    def key(request):
        key = request.get('room_id')
        if not isinstance(key, str) or not 1 <= len(key) <= 128:
            raise AccountError(400, 'invalid_room_id')
        return key


class Handler(LabHandler):
    def dispatch(self):
        if self.command == 'GET' and self.path == '/health':
            status, data = super().dispatch()
            data.update(version='0.13.0', peer_operation_adapter=True,
                        native_peer_wire_compatible=False)
            return status, data
        if self.path == '/v1/lab/peer' and self.command == 'POST':
            return 200, self.server.peer.call(self.token(), self.payload())
        return super().dispatch()


class PeerRuntime(NativeRuntime):
    def __init__(self, database, http_port=0, gp_port=0, *, fixture_password=None):
        super().__init__(database, http_port, gp_port, fixture_password=fixture_password)
        self.http.peer = PeerLobby(self.http)
        self.http.RequestHandlerClass = Handler


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--http-port', type=int, default=18090)
    p.add_argument('--gp-port', type=int, default=18081)
    a = p.parse_args()
    with tempfile.TemporaryDirectory(prefix='gzh-peer-fixture-') as tmp:
        with PeerRuntime(Path(tmp)/'fixture.sqlite3', a.http_port, a.gp_port) as runtime:
            print(f'R13 local HTTP 127.0.0.1:{runtime.http.server_port}; GP fixture 127.0.0.1:{runtime.gp.server_address[1]}', flush=True)
            print('Peer operation adapter only; no native Peer wire endpoint.', flush=True)
            try:
                threading.Event().wait()
            except KeyboardInterrupt:
                pass


if __name__ == '__main__':
    main()
