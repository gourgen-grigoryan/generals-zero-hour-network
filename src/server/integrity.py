"""R9 match integrity intake. Player claims are not verified game outcomes."""
import argparse
import json
import re
import time
from pathlib import Path
from accounts import AccountError
from results import Results, ResultsServer, RecordedMatches, Handler as ResultsHandler
from transport_lab import Transport
from http.server import ThreadingHTTPServer
import threading


class Integrity(Results):
    def __init__(self, path):
        super().__init__(path)
        with self.connection() as db:
            db.executescript('''
                CREATE TABLE IF NOT EXISTS match_claims (
                    match_id TEXT NOT NULL REFERENCES result_matches(match_id),
                    account_id INTEGER NOT NULL REFERENCES accounts(id),
                    winner INTEGER NOT NULL CHECK(winner IN (0,1,2)),
                    submitted INTEGER NOT NULL,
                    PRIMARY KEY(match_id, account_id)
                );
                CREATE TABLE IF NOT EXISTS match_flags (
                    match_id TEXT NOT NULL REFERENCES result_matches(match_id),
                    account_id INTEGER NOT NULL REFERENCES accounts(id),
                    reason TEXT NOT NULL,
                    submitted INTEGER NOT NULL,
                    PRIMARY KEY(match_id, account_id, reason)
                );
            ''')

    @staticmethod
    def member_match(db, match_id, pid):
        if not isinstance(match_id, str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,128}', match_id):
            raise AccountError(404, 'match_not_found')
        row = db.execute('SELECT * FROM result_matches WHERE match_id=?', (match_id,)).fetchone()
        if row is None or pid not in {p['profile_id'] for p in json.loads(row['roster'])}:
            raise AccountError(404, 'match_not_found')
        return row

    @staticmethod
    def state(db, row):
        claims = db.execute('SELECT winner FROM match_claims WHERE match_id=?', (row['match_id'],)).fetchall()
        flags = db.execute('SELECT COUNT(*) FROM match_flags WHERE match_id=?', (row['match_id'],)).fetchone()[0]
        expected = len(json.loads(row['roster']))
        distinct = {r['winner'] for r in claims}
        if flags or len(distinct) > 1:
            status = 'review_required'
        elif row['completed'] is not None:
            status = 'development_result_recorded'
        elif len(claims) == expected:
            status = 'agreement_unverified'
        else:
            status = 'awaiting_reports'
        return dict(match_id=row['match_id'], status=status, reports_received=len(claims),
                    reports_expected=expected, has_flags=bool(flags),
                    verified=False, rating_updated_by_intake=False)

    def review_state(self, token, match_id):
        with self.connection() as db:
            db.execute('BEGIN')
            pid = self.identity(db, token)['id']
            return self.state(db, self.member_match(db, match_id, pid))

    def report(self, token, match_id, winner):
        if type(winner) is not int or winner not in (0, 1, 2):
            raise AccountError(400, 'invalid_outcome')
        with self.connection() as db:
            db.execute('BEGIN IMMEDIATE')
            pid = self.identity(db, token)['id']
            row = self.member_match(db, match_id, pid)
            if row['mode'] == 'custom':
                raise AccountError(409, 'custom_outcome_not_supported')
            if row['completed'] is not None:
                raise AccountError(409, 'match_closed')
            prior = db.execute('SELECT winner FROM match_claims WHERE match_id=? AND account_id=?', (match_id,pid)).fetchone()
            if prior is not None and prior['winner'] != winner:
                raise AccountError(409, 'report_already_submitted')
            if prior is None:
                db.execute('INSERT INTO match_claims VALUES(?,?,?,?)', (match_id,pid,winner,int(time.time())))
            return self.state(db, row)

    def flag(self, token, match_id, reason):
        if reason not in ('mismatch', 'disconnect', 'suspected_cheating', 'result_dispute'):
            raise AccountError(400, 'invalid_reason')
        with self.connection() as db:
            db.execute('BEGIN IMMEDIATE')
            pid = self.identity(db, token)['id']
            row = self.member_match(db, match_id, pid)
            db.execute('INSERT OR IGNORE INTO match_flags VALUES(?,?,?,?)', (match_id,pid,reason,int(time.time())))
            return self.state(db, row)

    def finalize_development(self, *args, **kwargs):
        # Do not carry the R8 fixture-only rating writer into R9 runtime.
        raise AccountError(409, 'independent_adjudication_required')


class Handler(ResultsHandler):
    def dispatch(self):
        if self.command == 'GET' and self.path == '/health':
            return 200, dict(service='gzh-integrity',version='0.9.0',status='ok',
                             native_gamespy_compatible=False, anticheat_verified=False)
        parts = self.path.split('/')
        if len(parts) == 5 and parts[1:3] == ['v1','matches']:
            a, mid, op = self.server.accounts, parts[3], parts[4]
            if self.command == 'GET' and op == 'integrity':
                return 200, a.review_state(self.token(), mid)
            if self.command == 'POST' and op == 'report':
                return 200, a.report(self.token(), mid, self.payload().get('winner'))
            if self.command == 'POST' and op == 'flag':
                return 200, a.flag(self.token(), mid, self.payload().get('reason'))
        return super().dispatch()


class IntegrityServer(ResultsServer):
    def __init__(self, port, database):
        self.accounts = Integrity(database)
        self.rooms = RecordedMatches(self.accounts)
        self.room_api_lock = threading.RLock()
        ThreadingHTTPServer.__init__(self, ('127.0.0.1',port), Handler)
        try:
            self.transport = Transport(self.rooms)
        except Exception:
            ThreadingHTTPServer.server_close(self)
            raise


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--port',type=int,default=18088)
    p.add_argument('--database',type=Path,default=Path.home()/'.local/share/gzh-dev/accounts.sqlite3')
    args = p.parse_args()
    with IntegrityServer(args.port,args.database) as s:
        print(f'GZH integrity 0.9.0 listening on 127.0.0.1:{s.server_port}',flush=True)
        try:
            s.serve_forever()
        except KeyboardInterrupt:
            pass

if __name__ == '__main__':
    main()
