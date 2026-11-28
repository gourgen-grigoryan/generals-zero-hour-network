"""GZH independent local server core. Development only; not a GameSpy endpoint."""
import argparse
import json
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class LobbyStore:
    def __init__(self):
        self.lock = threading.Lock()
        self.rooms = {}

    def list(self):
        with self.lock:
            return [self.snapshot(room) for room in self.rooms.values()]

    @staticmethod
    def snapshot(room):
        return {**room, 'players': list(room['players'])}

    def create(self, name, host, capacity):
        with self.lock:
            if len(self.rooms) >= 100:
                raise ValueError('lobby_limit')
            key = uuid.uuid4().hex
            room = dict(id=key, name=name, host=host, capacity=capacity, players=[host])
            self.rooms[key] = room
            return self.snapshot(room)

    def join(self, key, player):
        with self.lock:
            room = self.rooms.get(key)
            if room is None:
                raise KeyError('lobby_not_found')
            if player in room['players']:
                raise ValueError('duplicate_player')
            if len(room['players']) >= room['capacity']:
                raise ValueError('lobby_full')
            room['players'].append(player)
            return self.snapshot(room)


class LocalServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, port):
        self.store = LobbyStore()
        super().__init__(('127.0.0.1', port), Handler)


class Handler(BaseHTTPRequestHandler):
    server_version = 'GZHDev/0.1.0'
    sys_version = ''

    def setup(self):
        super().setup()
        self.connection.settimeout(5)

    def reply(self, status, data):
        raw = json.dumps(data, ensure_ascii=True).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(raw)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == '/health':
            self.reply(200, dict(service='gzh-server', version='0.1.0', status='ok', environment='development', native_gamespy_compatible=False))
        elif self.path == '/v1/lobbies':
            self.reply(200, {'lobbies': self.server.store.list()})
        else:
            self.reply(404, {'error': 'not_found'})

    def payload(self):
        if self.headers.get_content_type() != 'application/json':
            raise ValueError('expected_json')
        n = int(self.headers.get('Content-Length', '0'))
        if not 0 < n <= 4096:
            raise ValueError('invalid_body_length')
        obj = json.loads(self.rfile.read(n))
        if not isinstance(obj, dict):
            raise ValueError('expected_object')
        return obj

    @staticmethod
    def text_field(obj, name):
        val = obj.get(name)
        if not isinstance(val, str) or not 1 <= len(val.strip()) <= 48 or not val.isprintable():
            raise ValueError('invalid_' + name)
        return val.strip()

    def do_POST(self):
        parts = self.path.split('/')
        create = self.path == '/v1/lobbies'
        join = len(parts) == 5 and parts[:3] == ['', 'v1', 'lobbies'] and parts[4] == 'join'
        if not (create or join):
            self.reply(404, {'error': 'not_found'})
            return
        try:
            obj = self.payload()
            if create:
                name = self.text_field(obj, 'name')
                host = self.text_field(obj, 'host')
                capacity = obj.get('capacity')
                if type(capacity) is not int or not 2 <= capacity <= 8:
                    raise ValueError('invalid_capacity')
                result = self.server.store.create(name, host, capacity)
            else:
                result = self.server.store.join(parts[3], self.text_field(obj, 'player'))
        except KeyError:
            self.reply(404, {'error': 'lobby_not_found'})
            return
        except (ValueError, UnicodeError) as exc:
            reason = str(exc)
            known = {'lobby_full', 'duplicate_player', 'lobby_limit', 'invalid_capacity', 'invalid_name', 'invalid_host', 'invalid_player', 'expected_json', 'expected_object', 'invalid_body_length'}
            self.reply(409 if reason in {'lobby_full', 'duplicate_player', 'lobby_limit'} else 400, {'error': reason if reason in known else 'invalid_request'})
            return
        self.reply(201 if create else 200, result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=18080)
    args = parser.parse_args()
    with LocalServer(args.port) as server:
        print(f'GZH server 0.1.0 listening on 127.0.0.1:{server.server_port}', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
