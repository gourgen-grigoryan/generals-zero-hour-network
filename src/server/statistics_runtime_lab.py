"""R16: read-only local statistics bridge; no native GameSpy wire service."""
import argparse
import tempfile
import threading
from pathlib import Path

from network_runtime_lab import NetworkRuntime, Handler as NetworkHandler


class StatisticsView:
    def __init__(self, accounts):
        self.accounts = accounts

    def player(self, token):
        pid = self.accounts.me(token)['profile_id']
        with self.accounts.connection() as db:
            db.execute('BEGIN')
            self.accounts.identity(db, token)
            # Only the caller's matches. Claims and fixture results are not official.
            import json
            rows = db.execute('SELECT * FROM result_matches ORDER BY started DESC,match_id').fetchall()
            counts = {mode: 0 for mode in ('custom', 'normal', 'ranked')}
            recent = []
            for row in rows:
                if not any(p['profile_id'] == pid for p in json.loads(row['roster'])):
                    continue
                counts[row['mode']] += 1
                if len(recent) < 100:
                    state = self.accounts.state(db, row)
                    recent.append(dict(match_id=row['match_id'], mode=row['mode'],
                                       map=row['map_name'], status=state['status'], verified=False))
            return dict(profile_id=pid, recorded_match_counts=counts, recent_matches=recent,
                        verified_statistics_available=False, official_statistics=None,
                        development_only=True)

    def match(self, token, match_id):
        return self.accounts.review_state(token, match_id)


class Handler(NetworkHandler):
    def dispatch(self):
        if self.command == 'GET' and self.path == '/health':
            status, data = super().dispatch()
            data.update(version='0.16.0', statistics_bridge=True,
                        native_statistics_compatible=False, verified_statistics_available=False)
            return status, data
        if self.command == 'GET' and self.path == '/v1/lab/statistics/me':
            return 200, self.server.statistics_view.player(self.token())
        parts = self.path.split('/')
        if self.command == 'GET' and len(parts) == 6 and parts[1:4] == ['v1', 'lab', 'matches'] and parts[5] == 'statistics':
            return 200, self.server.statistics_view.match(self.token(), parts[4])
        return super().dispatch()


class StatisticsRuntime(NetworkRuntime):
    def __init__(self, database, http_port=0, gp_port=0, *, fixture_password=None):
        super().__init__(database, http_port, gp_port, fixture_password=fixture_password)
        self.http.statistics_view = StatisticsView(self.http.accounts)
        self.http.RequestHandlerClass = Handler


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--http-port', type=int, default=18090)
    p.add_argument('--gp-port', type=int, default=18081)
    args = p.parse_args()
    with tempfile.TemporaryDirectory(prefix='gzh-statistics-fixture-') as tmp:
        with StatisticsRuntime(Path(tmp)/'fixture.sqlite3', args.http_port, args.gp_port) as runtime:
            print(f'R16 HTTP 127.0.0.1:{runtime.http.server_port}; local fixture only', flush=True)
            try:
                threading.Event().wait()
            except KeyboardInterrupt:
                pass


if __name__ == '__main__':
    main()
