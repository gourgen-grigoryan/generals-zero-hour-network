"""R8 local results ledger. No client result submission or native GameSpy endpoint."""
import argparse
import json
import re
import threading
import time
from pathlib import Path
from http.server import ThreadingHTTPServer
from accounts import AccountError
from matchmaking import CompetitiveAccounts, Matchmaking
from transport_lab import Handler as TransportHandler, Transport

RANK_NAMES = ('Private', 'Corporal', 'Sergeant', 'Lieutenant', 'Captain', 'Major',
              'Colonel', 'Brigadier General', 'General', 'Commander in Chief')
POLICY = 'dev-elo-team-v1'


class Results(CompetitiveAccounts):
    def __init__(self, path):
        super().__init__(path)
        with self.connection() as db:
            db.executescript('''
                CREATE TABLE IF NOT EXISTS result_matches (
                    match_id TEXT PRIMARY KEY, mode TEXT NOT NULL,
                    map_name TEXT NOT NULL, started INTEGER NOT NULL,
                    roster TEXT NOT NULL, winner INTEGER, duration INTEGER,
                    evidence TEXT, completed INTEGER
                );
                CREATE TABLE IF NOT EXISTS rating_events (
                    match_id TEXT NOT NULL REFERENCES result_matches(match_id),
                    account_id INTEGER NOT NULL REFERENCES accounts(id),
                    mode TEXT NOT NULL, before_mmr INTEGER NOT NULL,
                    after_mmr INTEGER NOT NULL, policy TEXT NOT NULL,
                    PRIMARY KEY(match_id, account_id)
                );
            ''')

    def capture(self, room):
        mode = room.get('queue_mode') or 'custom'
        if mode not in ('normal', 'ranked', 'custom'):
            raise ValueError('invalid mode')
        roster = [{'profile_id': p['profile_id'], 'team': p.get('team')}
                  for p in room['players'].values()]
        if not 2 <= len(roster) <= 8 or len({p['profile_id'] for p in roster}) != len(roster):
            raise ValueError('invalid roster')
        if mode != 'custom':
            if any(p['team'] not in (1, 2) for p in roster) or sum(p['team']==1 for p in roster)*2 != len(roster):
                raise ValueError('invalid competitive teams')
        with self.connection() as db:
            db.execute('INSERT INTO result_matches(match_id,mode,map_name,started,roster) VALUES(?,?,?,?,?)',
                       (room['match_id'], mode, room['map'], int(time.time()), json.dumps(roster)))

    def finalize_development(self, match_id, winner, duration, evidence):
        """Internal trusted development fixture only; never exposed to player requests.

        Evidence is an opaque reference, not independently verified here. Production
        adjudication must replace this boundary before enabling competitive play.
        """
        if type(winner) is not int or winner not in (0, 1, 2):
            raise ValueError('invalid winner')
        if type(duration) is not int or not 1 <= duration <= 86400:
            raise ValueError('invalid duration')
        if not isinstance(evidence, str) or not re.fullmatch(r'[A-Za-z0-9_.:-]{1,128}', evidence):
            raise ValueError('invalid evidence reference')
        with self.connection() as db:
            db.execute('BEGIN IMMEDIATE')
            match = db.execute('SELECT * FROM result_matches WHERE match_id=?', (match_id,)).fetchone()
            if not match:
                raise AccountError(404, 'match_not_found')
            if match['completed'] is not None:
                if (match['winner'],match['duration'],match['evidence']) != (winner,duration,evidence):
                    raise AccountError(409, 'conflicting_result')
                return {'status':'already_recorded'}
            roster = json.loads(match['roster'])
            mode = match['mode']
            # Custom room team assignment is not authoritative in R5; no custom result
            # classification or rating updates are inferred from absent team data.
            if mode != 'custom':
                column = {'normal':'normal_mmr','ranked':'ranked_mmr'}[mode]
                values = {}
                for p in roster:
                    pid = p['profile_id']
                    db.execute('INSERT OR IGNORE INTO competitive_profiles(account_id) VALUES(?)',(pid,))
                    values[pid] = db.execute('SELECT '+column+' FROM competitive_profiles WHERE account_id=?',(pid,)).fetchone()[0]
                avgs = {t: sum(values[p['profile_id']] for p in roster if p['team']==t)/sum(p['team']==t for p in roster) for t in (1,2)}
                expected = 1/(1+10**(max(-12,min(12,(avgs[2]-avgs[1])/400))))
                delta = round(32*((0.5 if winner==0 else int(winner==1))-expected))
                for p in roster:
                    pid = p['profile_id']
                    old = values[pid]
                    new = max(0,old+(delta if p['team']==1 else -delta))
                    db.execute('UPDATE competitive_profiles SET '+column+'=? WHERE account_id=?',(new,pid))
                    db.execute('INSERT INTO rating_events VALUES(?,?,?,?,?,?)',(match_id,pid,mode,old,new,POLICY))
                    # Do NOT unlock ranked from unvalidated lab results.
            db.execute('UPDATE result_matches SET winner=?,duration=?,evidence=?,completed=? WHERE match_id=?',
                       (winner,duration,evidence,int(time.time()),match_id))
            return {'status':'recorded_development'}

    def statistics(self, pid):
        with self.connection() as db:
            rows = db.execute('SELECT * FROM result_matches ORDER BY started DESC,match_id').fetchall()
            summary = {m:dict(matches=0,wins=0,losses=0,draws=0,unclassified=0) for m in ('custom','normal','ranked')}
            history = []
            for row in rows:
                player = next((p for p in json.loads(row['roster']) if p['profile_id']==pid),None)
                if player is None:
                    continue
                outcome = 'pending'
                if row['completed'] is not None:
                    s = summary[row['mode']]
                    s['matches'] += 1
                    outcome = ('unclassified' if row['mode']=='custom' else 'draws' if row['winner']==0 else 'wins' if row['winner']==player['team'] else 'losses')
                    s[outcome] += 1
                if len(history)<100:
                    history.append(dict(match_id=row['match_id'],mode=row['mode'],map=row['map_name'],outcome=outcome,duration=row['duration']))
            return dict(development_only=True,summary=summary,history=history,military_rank=None,rank_policy='pending',rating_policy=POLICY)


class RecordedMatches(Matchmaking):
    def start(self, key, pid, map_name=None):
        with self.lock:
            room = self.member(key,pid)
            previous = dict(room)
            result = super().start(key,pid,map_name)
            try:
                self.accounts.capture(room)
            except Exception:
                room.clear()
                room.update(previous)
                raise
            return result


class Handler(TransportHandler):
    def dispatch(self):
        if self.command=='GET' and self.path=='/health':
            return 200, dict(service='gzh-results',version='0.8.0',status='ok',native_gamespy_compatible=False)
        if self.command=='GET' and self.path=='/v1/statistics/me':
            return 200,self.server.accounts.statistics(self.server.accounts.me(self.token())['profile_id'])
        return super().dispatch()


class ResultsServer(ThreadingHTTPServer):
    daemon_threads=True
    def __init__(self,port,database):
        self.accounts=Results(database)
        self.rooms=RecordedMatches(self.accounts)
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
    p.add_argument('--port',type=int,default=18087)
    p.add_argument('--database',type=Path,default=Path.home()/'.local/share/gzh-dev/accounts.sqlite3')
    args=p.parse_args()
    with ResultsServer(args.port,args.database) as server:
        print(f'GZH results 0.8.0 listening on 127.0.0.1:{server.server_port}',flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass

if __name__=='__main__':
    main()
