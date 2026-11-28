"""R12: explicitly local GP fixture session and unified GZH runtime."""
import argparse
import hmac
import secrets
import socket
import socketserver
import string
import tempfile
import threading
from pathlib import Path

from gp_lab import GPLab, END, LIMIT, USER, digest, frame
from accounts import AccountError
from run_gzh import GZHServer, Handler as RuntimeHandler

# GP enum from the supplied SDK source. R3 has a smaller presence vocabulary.
PRESENCE = {'1': 'online', '2': 'busy', '3': 'busy', '4': 'online', '5': 'away'}


class Stream:
    def __init__(self, sock):
        self.sock, self.buffer = sock, bytearray()

    def read(self):
        while True:
            pos = self.buffer.find(END)
            if pos >= 0:
                size = pos + len(END)
                if size > LIMIT:
                    raise ValueError('frame too large')
                raw = bytes(self.buffer[:pos])
                del self.buffer[:size]
                if not raw.startswith(b'\\') or any(b < 32 or b > 126 for b in raw):
                    raise ValueError('invalid frame')
                parts = raw[1:].decode('ascii').split('\\')
                fields = dict(zip(parts[::2], parts[1::2]))
                if len(parts) < 2 or len(parts) % 2 or len(fields)*2 != len(parts) or '' in fields:
                    raise ValueError('invalid fields')
                return parts[0], fields
            if len(self.buffer) >= LIMIT:
                raise ValueError('frame too large')
            data = self.sock.recv(min(1024, LIMIT-len(self.buffer)))
            if not data:
                raise EOFError()
            self.buffer.extend(data)


class PresenceGP(GPLab):
    daemon_threads = False
    block_on_close = True

    def __init__(self, accounts, port=0, *, fixture_password=None):
        self.accounts = accounts
        self.secret = fixture_password or secrets.token_hex(24)
        suffix = secrets.token_hex(6)
        self.email = 'gp-'+suffix+'@fixture.invalid'
        self.profile = accounts.register(self.email, 'gp_'+suffix, self.secret)['profile_id']
        self.active = threading.Lock()
        self.clients_lock = threading.Lock()
        self.clients = set()
        super().__init__(port, fixture_password=self.secret)
        self.RequestHandlerClass = PresenceHandler

    def process_request_thread(self, request, address):
        with self.clients_lock:
            self.clients.add(request)
        try:
            super().process_request_thread(request, address)
        finally:
            with self.clients_lock:
                self.clients.discard(request)

    def server_close(self):
        with self.clients_lock:
            for client in self.clients:
                try:
                    client.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass
        super().server_close()


class PresenceHandler(socketserver.BaseRequestHandler):
    def handle(self):
        s = self.server
        self.request.settimeout(120)
        stream = Stream(self.request)
        token = None
        acquired = False
        try:
            challenge = ''.join(secrets.choice(string.ascii_uppercase) for _ in range(10))
            self.request.sendall(frame('lc', 1, challenge=challenge, id=1))
            command, fields = stream.read()
            client = fields.get('challenge', '')
            # R2's existing synthetic identity contract; never use external accounts.
            if (command != 'login' or fields.get('user') != USER or
                fields.get('partnerid', '0') != '0' or fields.get('id') != '1' or
                'authtoken' in fields or 'uniquenick' in fields or
                not 1 <= len(client) <= 32 or not client.isalnum()):
                return self.reject()
            v = s.verifier
            expected = digest(v + ' '*48 + USER + client + challenge + v)
            if not hmac.compare_digest(fields.get('response', ''), expected):
                return self.reject()
            acquired = s.active.acquire(blocking=False)
            if not acquired:
                return self.reject()
            token = s.accounts.login(s.email, s.secret)['token']
            s.accounts.presence(token, 'online')
            session = str(secrets.randbelow(2**30)+1)
            proof = digest(v + ' '*48 + USER + challenge + client + v)
            self.request.sendall(frame('lc', 2, sesskey=session, userid=s.profile,
                                       profileid=s.profile, proof=proof, id=1))
            while True:
                command, fields = stream.read()
                if command == 'ka' and fields == {'ka': ''}:
                    continue  # SDK requires only TCP acknowledgement.
                if fields.get('sesskey') != session:
                    return
                if command == 'logout' and fields.get('logout') == '':
                    return
                if command == 'status':
                    state = fields.get('status')
                    if state == '0':
                        return  # Explicit lab policy: offline ends session.
                    if state not in PRESENCE:
                        return
                    s.accounts.presence(token, PRESENCE[state])
                    continue
                return  # Unsupported commands fail closed; no fabricated replies.
        except (OSError, ValueError, EOFError, AccountError):
            pass
        finally:
            if token is not None:
                try:
                    s.accounts.logout(token)
                except AccountError:
                    pass
            if acquired:
                s.active.release()

    def reject(self):
        self.request.sendall(frame('error', '', err=260, fatal='', errmsg='Lab login rejected', id=1))


class LabHandler(RuntimeHandler):
    def dispatch(self):
        if self.command == 'GET' and self.path == '/health':
            return 200, dict(service='gzh-server', version='0.12.0', status='ok',
                             environment='development', native_gamespy_compatible=False,
                             gp_fixture_presence=True, verified_statistics_available=False,
                             anticheat_verified=False)
        return super().dispatch()


class NativeRuntime:
    def __init__(self, database, http_port=0, gp_port=0, *, fixture_password=None):
        self.http = GZHServer(http_port, database)
        self.http.RequestHandlerClass = LabHandler
        try:
            self.gp = PresenceGP(self.http.accounts, gp_port, fixture_password=fixture_password)
        except Exception:
            self.http.server_close()
            raise
        self.threads = [threading.Thread(target=s.serve_forever, daemon=True) for s in (self.http, self.gp)]

    def __enter__(self):
        for t in self.threads:
            t.start()
        return self

    def __exit__(self, *exc):
        for s in (self.gp, self.http):
            s.shutdown()
        for t in self.threads:
            t.join()
        self.gp.server_close()
        self.http.server_close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--http-port', type=int, default=18090)
    p.add_argument('--gp-port', type=int, default=18081)
    a = p.parse_args()
    # No persistent/production database is accepted by this entry point.
    with tempfile.TemporaryDirectory(prefix='gzh-native-fixture-') as tmp:
        with NativeRuntime(Path(tmp)/'fixture.sqlite3', a.http_port, a.gp_port) as runtime:
            print(f'R12 HTTP 127.0.0.1:{runtime.http.server_port}; GP fixture 127.0.0.1:{runtime.gp.server_address[1]}', flush=True)
            print('Synthetic local accounts only; retail GameSpy compatibility unverified.', flush=True)
            try:
                threading.Event().wait()
            except KeyboardInterrupt:
                pass


if __name__ == '__main__':
    main()
