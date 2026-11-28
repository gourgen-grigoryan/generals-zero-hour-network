"""R14: authenticated local game browser over the unified Peer runtime."""
import argparse
import tempfile
import threading
from pathlib import Path

from accounts import AccountError
from peer_runtime_lab import PeerRuntime, Handler as PeerHandler


class GameBrowser:
    def __init__(self, server):
        self.server = server

    @staticmethod
    def listing(room):
        host = next(p for p in room['players'] if p['profile_id'] == room['host_id'])
        count = len(room['players'])
        return dict(room_id=room['id'], hostname=host['nickname'],
                    room_name=room['name'], mapname=room['map'],
                    numplayers=count, maxplayers=room['capacity'],
                    open_slots=room['capacity']-count, password_required=False,
                    game_version=None, exe_crc=None, ini_crc=None,
                    compatibility_verified=False)

    def call(self, token, request):
        s = self.server
        with s.room_api_lock, s.rooms.lock:
            s.accounts.me(token)
            rows = [self.listing(r) for r in s.rooms.list()
                    if r['mode'] == 'custom' and r['state'] == 'staging']
            action = request.get('action')
            if action == 'details':
                key = request.get('room_id')
                if not isinstance(key, str) or not 1 <= len(key) <= 128:
                    raise AccountError(400, 'invalid_room_id')
                for row in rows:
                    if row['room_id'] == key:
                        return row
                raise AccountError(404, 'game_not_listed')
            if action != 'list':
                raise AccountError(400, 'unsupported_browser_operation')
            slots = request.get('open_slots_only', False)
            offset = request.get('offset', 0)
            limit = request.get('limit', 50)
            if type(slots) is not bool or type(offset) is not int or not 0 <= offset <= 1000 or type(limit) is not int or not 1 <= limit <= 100:
                raise AccountError(400, 'invalid_browser_filter')
            if slots:
                rows = [row for row in rows if row['open_slots'] > 0]
            rows.sort(key=lambda row: row['room_id'])
            return dict(games=rows[offset:offset+limit], total=len(rows),
                        next_offset=offset+limit if offset+limit < len(rows) else None)


class Handler(PeerHandler):
    def dispatch(self):
        if self.command == 'GET' and self.path == '/health':
            status, data = super().dispatch()
            data.update(version='0.14.0', game_browser_adapter=True,
                        native_qr2_wire_compatible=False)
            return status, data
        if self.command == 'POST' and self.path == '/v1/lab/browser':
            return 200, self.server.browser.call(self.token(), self.payload())
        return super().dispatch()


class BrowserRuntime(PeerRuntime):
    def __init__(self, database, http_port=0, gp_port=0, *, fixture_password=None):
        super().__init__(database, http_port, gp_port, fixture_password=fixture_password)
        self.http.browser = GameBrowser(self.http)
        self.http.RequestHandlerClass = Handler


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--http-port', type=int, default=18090)
    p.add_argument('--gp-port', type=int, default=18081)
    a = p.parse_args()
    with tempfile.TemporaryDirectory(prefix='gzh-browser-fixture-') as tmp:
        with BrowserRuntime(Path(tmp)/'fixture.sqlite3', a.http_port, a.gp_port) as runtime:
            print(f'R14 HTTP 127.0.0.1:{runtime.http.server_port}; GP fixture 127.0.0.1:{runtime.gp.server_address[1]}', flush=True)
            print('Authenticated local browser only; no native QR2 endpoint.', flush=True)
            try:
                threading.Event().wait()
            except KeyboardInterrupt:
                pass


if __name__ == '__main__':
    main()
