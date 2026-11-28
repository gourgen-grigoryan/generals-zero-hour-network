"""Loopback-only match transport lab; not the EA/GameSpy wire protocol."""
import argparse
import secrets
import socket
import struct
import threading
import time
from pathlib import Path
from http.server import ThreadingHTTPServer
from accounts import AccountError
from matchmaking import CompetitiveAccounts, Matchmaking, Handler as QueueHandler

MAGIC = b'GZH7'
TTL = 120
MAX_PAYLOAD = 1000


class Transport:
    def __init__(self, rooms):
        self.rooms = rooms
        self.tickets = {}
        self.lock = rooms.lock
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind(('127.0.0.1', 0))
        self.sock.settimeout(.2)
        self.port = self.sock.getsockname()[1]
        self.stop = threading.Event()
        self.worker = threading.Thread(target=self.run, daemon=True)
        self.worker.start()

    def valid(self, ticket, now):
        room = self.rooms.rooms.get(ticket['room'])
        return (ticket['expires'] > now and room is not None
                and room.get('state') == 'started'
                and room.get('match_id') == ticket['match']
                and ticket['pid'] in room['players'])

    def prune(self, now):
        for key, ticket in list(self.tickets.items()):
            if not self.valid(ticket, now):
                del self.tickets[key]

    def issue(self, room_id, pid):
        with self.lock:
            room = self.rooms.member(room_id, pid)
            if room.get('state') != 'started':
                raise AccountError(409, 'match_not_started')
            now = time.monotonic()
            self.prune(now)
            for key, ticket in list(self.tickets.items()):
                if ticket['pid'] == pid:
                    del self.tickets[key]
            key = secrets.token_bytes(32)
            self.tickets[key] = dict(room=room_id, match=room['match_id'], pid=pid,
                                     expires=now+TTL, addr=None, seq=-1,
                                     credit=60., updated=now)
            return dict(match_id=room['match_id'], ticket=key.hex(),
                        host='127.0.0.1', port=self.port, expires_in=TTL,
                        mode='loopback_lab', native_gamespy_compatible=False)

    def status(self, room_id, pid):
        with self.lock:
            room = self.rooms.member(room_id, pid)
            self.prune(time.monotonic())
            ready = sorted(t['pid'] for t in self.tickets.values()
                           if t['room'] == room_id and t['addr'] is not None)
            return dict(match_id=room.get('match_id'), connected=ready,
                        expected=len(room['players']),
                        all_connected=len(ready)==len(room['players']), mode='loopback_lab')

    def process(self, data, addr):
        # No external addresses, no user-selected destination, no broadcast.
        if addr[0] != '127.0.0.1' or not 44 <= len(data) <= 44+MAX_PAYLOAD or data[:4]!=MAGIC:
            return
        key, seq, payload = data[4:36], struct.unpack('!Q',data[36:44])[0], data[44:]
        with self.lock:
            now = time.monotonic()
            self.prune(now)
            t = self.tickets.get(key)
            if t is None or seq <= t['seq']:
                return
            if t['addr'] is None:
                if payload or seq != 0:
                    return
                if any(other['addr']==addr for other in self.tickets.values()):
                    return
                t['addr'], t['seq'] = addr, seq
                return
            if addr != t['addr'] or not payload:
                return
            t['credit'] = min(60., t['credit']+(now-t['updated'])*30)
            t['updated'] = now
            if t['credit'] < 1:
                return
            t['credit'] -= 1
            t['seq'] = seq
            # Only fixed match members who registered their own local socket.
            frame = MAGIC+struct.pack('!QQ',t['pid'],seq)+payload
            for other in self.tickets.values():
                if other['match']==t['match'] and other['pid']!=t['pid'] and other['addr']:
                    try:
                        self.sock.sendto(frame,other['addr'])
                    except OSError:
                        pass

    def run(self):
        while not self.stop.is_set():
            try:
                data,addr=self.sock.recvfrom(2048)
            except socket.timeout:
                with self.lock:
                    self.prune(time.monotonic())
                continue
            except OSError:
                break
            self.process(data,addr)

    def close(self):
        self.stop.set()
        self.sock.close()
        self.worker.join(timeout=1)


class Handler(QueueHandler):
    def dispatch(self):
        if self.command=='GET' and self.path=='/health':
            return 200, dict(service='gzh-transport-lab',version='0.7.0',status='ok',native_gamespy_compatible=False)
        parts=self.path.split('/')
        if len(parts)==5 and parts[1:3]==['v1','rooms'] and parts[4]=='transport':
            with self.server.room_api_lock:
                pid=self.server.accounts.me(self.token())['profile_id']
                if self.command=='POST':
                    return 201,self.server.transport.issue(parts[3],pid)
                if self.command=='GET':
                    return 200,self.server.transport.status(parts[3],pid)
        return super().dispatch()


class TransportServer(ThreadingHTTPServer):
    daemon_threads=True
    def __init__(self,port,database):
        self.accounts=CompetitiveAccounts(database)
        self.rooms=Matchmaking(self.accounts)
        self.room_api_lock=threading.RLock()
        super().__init__(('127.0.0.1',port),Handler)
        try:
            self.transport=Transport(self.rooms)
        except Exception:
            super().server_close()
            raise

    def server_close(self):
        self.transport.close()
        super().server_close()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--port',type=int,default=18086)
    p.add_argument('--database',type=Path,default=Path.home()/'.local/share/gzh-dev/accounts.sqlite3')
    args=p.parse_args()
    with TransportServer(args.port,args.database) as server:
        print(f'GZH transport lab HTTP 127.0.0.1:{server.server_port}, UDP 127.0.0.1:{server.transport.port}',flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__=='__main__':
    main()
