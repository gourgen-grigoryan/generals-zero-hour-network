"""Local match coordination, not a native GameSpy transport or game simulation."""
import argparse
import threading
import time
import uuid
from pathlib import Path
from http.server import ThreadingHTTPServer
from accounts import Accounts, AccountError
from rooms import Rooms, Handler as RoomHandler


class Matches(Rooms):
    def __init__(self):
        super().__init__()
        self.queue = {}

    @staticmethod
    def snapshot(room):
        out = Rooms.snapshot(room)
        out.update(mode=room.get('mode', 'custom'), state=room.get('state', 'staging'),
                   map=room.get('map'), match_id=room.get('match_id'))
        return out

    def expire(self):
        now = time.monotonic()
        for pid in list(self.queue):
            if self.queue[pid]['deadline'] <= now:
                del self.queue[pid]

    def available(self, pid):
        self.expire()
        if pid in self.queue:
            raise AccountError(409, 'already_queued')

    def create(self, user, name, capacity):
        with self.lock:
            self.available(user['profile_id'])
            return super().create(user, name, capacity)

    def join(self, key, user):
        with self.lock:
            self.available(user['profile_id'])
            room = self.find(key)
            if room.get('state', 'staging') != 'staging' or room.get('mode') == 'quickmatch':
                raise AccountError(409, 'room_not_joinable')
            return super().join(key, user)

    def ready(self, key, pid, value):
        with self.lock:
            room = self.member(key, pid)
            if room.get('state', 'staging') != 'staging':
                raise AccountError(409, 'match_started')
            return super().ready(key, pid, value)

    def leave(self, key, pid):
        with self.lock:
            room = self.member(key, pid)
            # A QuickMatch roster is fixed; a departure cancels this prototype staging/launch record.
            if room.get('mode') == 'quickmatch' or room.get('state') == 'started':
                for player in room['players']:
                    del self.membership[player]
                del self.rooms[key]
                return {'closed': True}
            return super().leave(key, pid)

    def disconnect(self, pid):
        with self.lock:
            self.queue.pop(pid, None)
            super().disconnect(pid)

    def start(self, key, pid, map_name=None):
        with self.lock:
            room = self.member(key, pid)
            if room['host_id'] != pid:
                raise AccountError(403, 'host_required')
            if room.get('state', 'staging') != 'staging':
                raise AccountError(409, 'match_started')
            if len(room['players']) < 2 or not all(p['ready'] for p in room['players'].values()):
                raise AccountError(409, 'players_not_ready')
            if room.get('mode') == 'quickmatch':
                if map_name is not None and map_name != room['map']:
                    raise AccountError(409, 'map_locked')
            else:
                room['map'] = self.text(map_name, 96, 'invalid_map')
            room['state'] = 'started'
            room['match_id'] = uuid.uuid4().hex
            return self.snapshot(room)

    def enqueue(self, user, team_size, map_name):
        if type(team_size) is not int or not 1 <= team_size <= 4:
            raise AccountError(400, 'invalid_team_size')
        map_name = self.text(map_name, 96, 'invalid_map')
        pid = user['profile_id']
        with self.lock:
            self.expire()
            if pid in self.membership:
                raise AccountError(409, 'already_in_room')
            if pid in self.queue:
                raise AccountError(409, 'already_queued')
            if len(self.queue) >= 1000:
                raise AccountError(409, 'queue_limit')
            self.queue[pid] = dict(user=dict(user), team_size=team_size, map=map_name,
                                   deadline=time.monotonic()+120)
            group = [v for v in self.queue.values() if v['team_size'] == team_size and v['map'] == map_name]
            count = team_size * 2
            if len(group) >= count and len(self.rooms) < 1000:
                selected = group[:count]
                host = selected[0]['user']
                # Use base room operations under the same lock for atomic allocation.
                key = super().create(host, 'QuickMatch', count)['id']
                room = self.rooms[key]
                for index, entry in enumerate(selected):
                    u = entry['user']
                    other = u['profile_id']
                    if index:
                        super().join(key, u)
                    room['players'][other]['team'] = 1 if index < team_size else 2
                    del self.queue[other]
                room.update(mode='quickmatch', state='staging', map=map_name)
            return self.queue_status(pid)

    def queue_status(self, pid):
        with self.lock:
            self.expire()
            if pid in self.queue:
                entry = self.queue[pid]
                return dict(status='queued', team_size=entry['team_size'], map=entry['map'])
            key = self.membership.get(pid)
            if key and self.rooms[key].get('mode') == 'quickmatch':
                return dict(status='matched', room=self.snapshot(self.rooms[key]))
            return dict(status='idle')

    def cancel(self, pid):
        with self.lock:
            self.expire()
            self.queue.pop(pid, None)
            return self.queue_status(pid)


class MatchServer(ThreadingHTTPServer):
    daemon_threads = True
    def __init__(self, port, database):
        self.accounts = Accounts(database)
        self.rooms = Matches()
        self.room_api_lock = threading.RLock()
        super().__init__(('127.0.0.1', port), Handler)


class Handler(RoomHandler):
    def dispatch(self):
        if self.command == 'GET' and self.path == '/health':
            return 200, dict(service='gzh-matches', version='0.5.0', status='ok', native_gamespy_compatible=False)
        parts = self.path.split('/')
        if self.path.startswith('/v1/quickmatch/') or (len(parts) == 5 and parts[1:3] == ['v1', 'rooms'] and parts[4] == 'start'):
            with self.server.room_api_lock:
                user = self.server.accounts.me(self.token())
                pid = user['profile_id']
                rooms = self.server.rooms
                if self.command == 'GET' and self.path == '/v1/quickmatch/status':
                    return 200, rooms.queue_status(pid)
                if self.command == 'POST':
                    if self.path == '/v1/quickmatch/join':
                        p = self.payload()
                        return 200, rooms.enqueue(user, p.get('team_size'), p.get('map'))
                    if self.path == '/v1/quickmatch/cancel':
                        return 200, rooms.cancel(pid)
                    if len(parts) == 5 and parts[4] == 'start':
                        return 200, rooms.start(parts[3], pid, self.payload().get('map'))
                raise AccountError(404, 'not_found')
        return super().dispatch()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--port', type=int, default=18084)
    p.add_argument('--database', type=Path, default=Path.home()/'.local/share/gzh-dev/accounts.sqlite3')
    args = p.parse_args()
    with MatchServer(args.port, args.database) as server:
        print(f'GZH matches 0.5.0 listening on 127.0.0.1:{server.server_port}', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
