"""Local GZH account/profile foundation; independent API, not a GameSpy endpoint."""
import argparse
import contextlib
import hashlib
import hmac
import json
import re
import secrets
import sqlite3
import time
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROUNDS = 600_000
SESSION_TTL = 8 * 3600


class AccountError(Exception):
    def __init__(self, status, code):
        self.status, self.code = status, code


def password_digest(password, salt):
    return hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, ROUNDS)


def token_digest(token):
    return hashlib.sha256(token.encode('ascii')).digest()


class Accounts:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        # Create with private permissions before SQLite opens it.
        self.path.touch(mode=0o600, exist_ok=True)
        with self.connection() as db:
            db.executescript('''
                CREATE TABLE IF NOT EXISTS accounts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT NOT NULL UNIQUE,
                    nickname TEXT NOT NULL COLLATE NOCASE UNIQUE,
                    salt BLOB NOT NULL, verifier BLOB NOT NULL,
                    status TEXT NOT NULL DEFAULT 'online'
                );
                CREATE TABLE IF NOT EXISTS sessions (
                    digest BLOB PRIMARY KEY,
                    account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
                    expires INTEGER NOT NULL
                );
                CREATE INDEX IF NOT EXISTS sessions_account ON sessions(account_id, expires);
            ''')

    @contextlib.contextmanager
    def connection(self):
        db = sqlite3.connect(self.path, timeout=5)
        db.row_factory = sqlite3.Row
        try:
            db.execute('PRAGMA foreign_keys=ON')
            with db:
                yield db
        finally:
            db.close()

    @staticmethod
    def email(value):
        if not isinstance(value, str) or len(value) > 254 or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', value) or not value.isascii():
            raise AccountError(400, 'invalid_email')
        return value.lower()

    @staticmethod
    def password(value):
        if not isinstance(value, str) or not 12 <= len(value) <= 128:
            raise AccountError(400, 'invalid_password')
        return value

    def register(self, email, nickname, password):
        email, password = self.email(email), self.password(password)
        if not isinstance(nickname, str) or not re.fullmatch(r'[A-Za-z0-9_-]{3,24}', nickname):
            raise AccountError(400, 'invalid_nickname')
        salt = secrets.token_bytes(16)
        verifier = password_digest(password, salt)
        try:
            with self.connection() as db:
                cur = db.execute('INSERT INTO accounts(email,nickname,salt,verifier) VALUES(?,?,?,?)', (email,nickname,salt,verifier))
                return {'profile_id': cur.lastrowid, 'nickname': nickname}
        except sqlite3.IntegrityError:
            raise AccountError(409, 'account_exists') from None

    def login(self, email, password):
        email, password = self.email(email), self.password(password)
        with self.connection() as db:
            row = db.execute('SELECT * FROM accounts WHERE email=?', (email,)).fetchone()
        computed = password_digest(password, row['salt'] if row else b'\x00'*16)
        if not row or not hmac.compare_digest(computed, row['verifier']):
            raise AccountError(401, 'invalid_credentials')
        token = secrets.token_urlsafe(32)
        expires = int(time.time()) + SESSION_TTL
        with self.connection() as db:
            db.execute('DELETE FROM sessions WHERE expires<=?', (int(time.time()),))
            db.execute('INSERT INTO sessions VALUES(?,?,?)', (token_digest(token),row['id'],expires))
        return {'token': token, 'expires_at': expires, 'profile_id': row['id']}

    def identity(self, db, token):
        if not isinstance(token, str) or not re.fullmatch(r'[A-Za-z0-9_-]{43}', token):
            raise AccountError(401, 'unauthorized')
        row = db.execute('SELECT a.* FROM accounts a JOIN sessions s ON a.id=s.account_id WHERE s.digest=? AND s.expires>?', (token_digest(token),int(time.time()))).fetchone()
        if row is None:
            raise AccountError(401, 'unauthorized')
        return row

    def me(self, token):
        with self.connection() as db:
            row = self.identity(db, token)
            return {'profile_id': row['id'], 'nickname': row['nickname'], 'presence': row['status']}

    def presence(self, token, status):
        if status not in ('online', 'away', 'busy'):
            raise AccountError(400, 'invalid_presence')
        with self.connection() as db:
            row = self.identity(db, token)
            db.execute('UPDATE accounts SET status=? WHERE id=?', (status,row['id']))
        return self.me(token)

    def logout(self, token):
        with self.connection() as db:
            self.identity(db, token)
            db.execute('DELETE FROM sessions WHERE digest=?', (token_digest(token),))
        return {'status':'logged_out'}


class AccountServer(ThreadingHTTPServer):
    daemon_threads = True
    def __init__(self, port, database):
        self.accounts = Accounts(database)
        super().__init__(('127.0.0.1', port), Handler)


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(5)

    def log_message(self, *args):
        pass  # No credentials or session tokens in request logs.

    def reply(self, status, data):
        body = json.dumps(data).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type','application/json')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def payload(self):
        if self.headers.get_content_type() != 'application/json':
            raise AccountError(400,'expected_json')
        try:
            n = int(self.headers.get('Content-Length','0'))
            if not 0 < n <= 4096:
                raise ValueError()
            obj = json.loads(self.rfile.read(n))
            if not isinstance(obj,dict):
                raise ValueError()
            return obj
        except (ValueError, UnicodeError):
            raise AccountError(400,'invalid_body') from None

    def token(self):
        header = self.headers.get('Authorization','')
        if not header.startswith('Bearer '):
            raise AccountError(401,'unauthorized')
        return header[7:]

    def dispatch(self):
        a = self.server.accounts
        if self.command == 'GET':
            if self.path == '/health':
                return 200, {'service':'gzh-accounts','version':'0.3.0','status':'ok','native_gamespy_compatible':False}
            if self.path == '/v1/me':
                return 200, a.me(self.token())
        elif self.command == 'POST':
            if self.path == '/v1/accounts':
                p = self.payload()
                return 201,a.register(p.get('email'),p.get('nickname'),p.get('password'))
            if self.path == '/v1/login':
                p = self.payload()
                return 200,a.login(p.get('email'),p.get('password'))
            if self.path == '/v1/logout':
                return 200,a.logout(self.token())
            if self.path == '/v1/presence':
                return 200,a.presence(self.token(),self.payload().get('status'))
        raise AccountError(404,'not_found')

    def handle_api(self):
        try:
            status,data = self.dispatch()
        except AccountError as exc:
            status,data = exc.status,{'error':exc.code}
        except sqlite3.Error:
            status,data = 503,{'error':'database_unavailable'}
        self.reply(status,data)

    do_GET = do_POST = handle_api


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--port',type=int,default=18082)
    p.add_argument('--database',type=Path,default=Path.home()/'.local/share/gzh-dev/accounts.sqlite3')
    args = p.parse_args()
    with AccountServer(args.port,args.database) as s:
        print(f'GZH accounts 0.3.0 listening on 127.0.0.1:{s.server_port}',flush=True)
        try:
            s.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
