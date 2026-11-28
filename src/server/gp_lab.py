"""Loopback-only GameSpy GP handshake lab for a single synthetic GZH identity."""
import argparse
import hashlib
import hmac
import secrets
import socketserver
import string
import threading

END = b'\\final\\'
LIMIT = 4096
USER = 'gzh-lab@fixture.invalid'


def digest(text):
    # Legacy compatibility only. Never use this as a production password store.
    return hashlib.md5(text.encode('ascii'), usedforsecurity=False).hexdigest()


def frame(command, value='', **fields):
    pairs = [command, str(value)]
    for k, v in fields.items():
        pairs.extend((k, str(v)))
    return ('\\' + '\\'.join(pairs)).encode('ascii') + END


def read_frame(sock):
    data = bytearray()
    while len(data) <= LIMIT:
        chunk = sock.recv(min(1024, LIMIT + 1 - len(data)))
        if not chunk:
            raise ValueError('incomplete frame')
        data.extend(chunk)
        if END in data:
            if len(data) > LIMIT or not data.endswith(END) or data.count(END) != 1:
                raise ValueError('invalid frame')
            text = bytes(data[:-len(END)]).decode('ascii')
            if not text.startswith('\\') or any(ord(c) < 32 or ord(c) > 126 for c in text):
                raise ValueError('invalid frame')
            parts = text[1:].split('\\')
            if len(parts) % 2 or len(parts) < 2:
                raise ValueError('invalid pairs')
            fields = dict(zip(parts[::2], parts[1::2]))
            if len(fields) * 2 != len(parts) or '' in fields:
                raise ValueError('duplicate/empty key')
            return parts[0], fields
    raise ValueError('frame too large')


class GPLab(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True
    block_on_close = False

    def __init__(self, port=18081, *, fixture_password=None):
        self.verifier = digest(fixture_password or secrets.token_hex(24))
        self.slots = threading.BoundedSemaphore(8)
        super().__init__(('127.0.0.1', port), GPHandler)

    def process_request(self, request, address):
        if not self.slots.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, address)
        except BaseException:
            self.slots.release()
            raise

    def process_request_thread(self, request, address):
        try:
            super().process_request_thread(request, address)
        finally:
            self.slots.release()


class GPHandler(socketserver.BaseRequestHandler):
    def handle(self):
        self.request.settimeout(3)
        challenge = ''.join(secrets.choice(string.ascii_uppercase) for _ in range(10))
        try:
            self.request.sendall(frame('lc', 1, challenge=challenge, id=1))
            command, fields = read_frame(self.request)
            client = fields.get('challenge', '')
            # Only the local synthetic identity. No registration, external credentials,
            # credential storage, proxying or forwarding. No request logging.
            if (command != 'login' or fields.get('user') != USER or
                    fields.get('partnerid', '0') != '0' or fields.get('id') != '1' or
                    fields.get('authtoken') is not None or fields.get('uniquenick') is not None or
                    not 1 <= len(client) <= 32 or not client.isalnum()):
                self.reject()
                return
            v = self.server.verifier
            expected = digest(v + ' ' * 48 + USER + client + challenge + v)
            if not hmac.compare_digest(fields.get('response', ''), expected):
                self.reject()
                return
            proof = digest(v + ' ' * 48 + USER + challenge + client + v)
            self.request.sendall(frame('lc', 2, sesskey=secrets.randbelow(2**30)+1,
                                       userid=1, profileid=1, proof=proof, id=1))
            # This increment ends after the authenticated handshake; no session service yet.
        except (OSError, ValueError, UnicodeError):
            return

    def reject(self):
        # SDK GP_LOGIN_BAD_PASSWORD; same response for all rejected identities.
        self.request.sendall(frame('error', '', err=260, fatal='', errmsg='Lab login rejected', id=1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=18081)
    args = parser.parse_args()
    with GPLab(args.port) as service:
        print(f'GZH GP handshake lab listening on 127.0.0.1:{service.server_address[1]}', flush=True)
        print('Synthetic identity only; no real account login or ongoing session.', flush=True)
        try:
            service.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
