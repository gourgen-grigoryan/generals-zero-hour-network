"""GZH R4 local authenticated room service. Not a native GameSpy transport."""
import argparse
import collections
import threading
import uuid
from pathlib import Path
from http.server import ThreadingHTTPServer
from accounts import Accounts, AccountError, Handler as AccountHandler


class Rooms:
    def __init__(self):
        self.lock = threading.RLock()
        self.rooms = {}
        self.membership = {}
        self.group_chat = collections.deque(maxlen=100)
        self.sequence = 0

    @staticmethod
    def text(value, limit, code):
        if not isinstance(value, str) or not 1 <= len(value.strip()) <= limit or not value.isprintable():
            raise AccountError(400, code)
        return value.strip()

    @staticmethod
    def snapshot(room):
        return dict(id=room['id'], name=room['name'], host_id=room['host_id'], capacity=room['capacity'],
                    players=[dict(p) for p in room['players'].values()])

    def list(self):
        with self.lock:
            return [self.snapshot(r) for r in self.rooms.values()]

    def create(self, user, name, capacity):
        name = self.text(name, 48, 'invalid_name')
        if type(capacity) is not int or not 2 <= capacity <= 8:
            raise AccountError(400, 'invalid_capacity')
        with self.lock:
            pid = user['profile_id']
            if pid in self.membership:
                raise AccountError(409, 'already_in_room')
            if len(self.rooms) >= 1000:
                raise AccountError(409, 'room_limit')
            key = uuid.uuid4().hex
            room = dict(id=key, name=name, host_id=pid, capacity=capacity,
                        players={pid:dict(profile_id=pid,nickname=user['nickname'],ready=False)},
                        chat=collections.deque(maxlen=100))
            self.rooms[key] = room
            self.membership[pid] = key
            return self.snapshot(room)

    def find(self, key):
        room = self.rooms.get(key)
        if room is None:
            raise AccountError(404, 'room_not_found')
        return room

    def member(self, key, pid):
        room = self.find(key)
        if pid not in room['players']:
            raise AccountError(403, 'not_room_member')
        return room

    def join(self, key, user):
        with self.lock:
            room = self.find(key)
            pid = user['profile_id']
            if pid in self.membership:
                raise AccountError(409, 'already_in_room')
            if len(room['players']) >= room['capacity']:
                raise AccountError(409, 'room_full')
            room['players'][pid] = dict(profile_id=pid,nickname=user['nickname'],ready=False)
            self.membership[pid] = key
            return self.snapshot(room)

    def leave(self, key, pid):
        with self.lock:
            room = self.member(key,pid)
            del self.membership[pid]
            del room['players'][pid]
            if pid == room['host_id']:
                # Host departure closes staging room; no unverified host migration.
                for other in room['players']:
                    del self.membership[other]
                del self.rooms[key]
                return {'closed': True}
            return {'closed': False, 'room': self.snapshot(room)}

    def disconnect(self, pid):
        with self.lock:
            if pid in self.membership:
                self.leave(self.membership[pid],pid)

    def ready(self, key, pid, value):
        if type(value) is not bool:
            raise AccountError(400, 'invalid_ready')
        with self.lock:
            room = self.member(key,pid)
            room['players'][pid]['ready'] = value
            return self.snapshot(room)

    def chat(self, key, user, message=None, write=False):
        with self.lock:
            pid = user['profile_id']
            if key is None:
                if pid in self.membership:
                    raise AccountError(409, 'in_staging_room')
                history = self.group_chat
            else:
                history = self.member(key,pid)['chat']
            if write:
                msg = self.text(message, 256, 'invalid_message')
                self.sequence += 1
                entry = dict(id=self.sequence, profile_id=pid,nickname=user['nickname'],message=msg)
                history.append(entry)
                return dict(entry)
            return [dict(x) for x in history]


class RoomServer(ThreadingHTTPServer):
    daemon_threads = True
    def __init__(self, port, database):
        self.accounts = Accounts(database)
        self.rooms = Rooms()
        # Serialize auth+room transitions, not password derivation.
        self.room_api_lock = threading.RLock()
        super().__init__(('127.0.0.1', port), Handler)


class Handler(AccountHandler):
    def dispatch(self):
        if self.command == 'GET' and self.path == '/health':
            return 200, {'service':'gzh-rooms','version':'0.4.0','status':'ok','native_gamespy_compatible':False}
        if self.path == '/v1/logout' and self.command == 'POST':
            with self.server.room_api_lock:
                user = self.server.accounts.me(self.token())
                result = super().dispatch()
                self.server.rooms.disconnect(user['profile_id'])
                return result
        if self.path != '/v1/group/chat' and not (self.path == '/v1/rooms' or self.path.startswith('/v1/rooms/')):
            return super().dispatch()
        with self.server.room_api_lock:
            user = self.server.accounts.me(self.token())
            pid = user['profile_id']
            rooms = self.server.rooms
            if self.path == '/v1/rooms':
                if self.command == 'GET':
                    return 200, {'rooms': rooms.list()}
                p = self.payload()
                return 201, rooms.create(user,p.get('name'),p.get('capacity'))
            if self.path == '/v1/group/chat':
                if self.command == 'GET':
                    return 200, {'messages': rooms.chat(None,user)}
                return 201, rooms.chat(None,user,self.payload().get('message'),True)
            parts = self.path.split('/')
            if len(parts) != 5:
                raise AccountError(404,'not_found')
            key, action = parts[3:]
            if action == 'chat' and self.command == 'GET':
                return 200, {'messages': rooms.chat(key,user)}
            if self.command == 'POST':
                if action == 'join':
                    return 200, rooms.join(key,user)
                if action == 'leave':
                    return 200, rooms.leave(key,pid)
                if action == 'ready':
                    return 200, rooms.ready(key,pid,self.payload().get('ready'))
                if action == 'chat':
                    return 201, rooms.chat(key,user,self.payload().get('message'),True)
            raise AccountError(404,'not_found')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,default=18083)
    parser.add_argument('--database',type=Path,default=Path.home()/'.local/share/gzh-dev/accounts.sqlite3')
    args = parser.parse_args()
    with RoomServer(args.port,args.database) as server:
        print(f'GZH rooms 0.4.0 listening on 127.0.0.1:{server.server_port}',flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
