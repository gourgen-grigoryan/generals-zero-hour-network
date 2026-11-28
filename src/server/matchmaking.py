"""Development matchmaking service. Not a native GameSpy wire endpoint."""
import argparse
import itertools
import threading
import time
from pathlib import Path
from http.server import ThreadingHTTPServer
from accounts import Accounts, AccountError
from rooms import Rooms
from matches import Matches, Handler as MatchHandler


class CompetitiveAccounts(Accounts):
    def __init__(self, path):
        super().__init__(path)
        with self.connection() as db:
            db.execute('''CREATE TABLE IF NOT EXISTS competitive_profiles (
                account_id INTEGER PRIMARY KEY REFERENCES accounts(id),
                normal_mmr INTEGER NOT NULL DEFAULT 1500,
                ranked_mmr INTEGER NOT NULL DEFAULT 1500,
                normal_matches INTEGER NOT NULL DEFAULT 0,
                play_seconds INTEGER NOT NULL DEFAULT 0,
                email_verified INTEGER NOT NULL DEFAULT 0,
                phone_verified INTEGER NOT NULL DEFAULT 0,
                restricted INTEGER NOT NULL DEFAULT 0,
                anticheat_ok INTEGER NOT NULL DEFAULT 0,
                client_compatible INTEGER NOT NULL DEFAULT 0,
                calibration_matches INTEGER NOT NULL DEFAULT 0
            )''')

    def competitive(self, pid):
        with self.connection() as db:
            db.execute('INSERT OR IGNORE INTO competitive_profiles(account_id) VALUES(?)', (pid,))
            row = db.execute('SELECT * FROM competitive_profiles WHERE account_id=?', (pid,)).fetchone()
            return dict(row)

    @staticmethod
    def blockers(p):
        return [name for name, ok in (
            ('normal_matches', p['normal_matches'] >= 50),
            ('playtime', p['play_seconds'] >= 72000),
            ('email_verification', p['email_verified'] == 1),
            ('phone_verification', p['phone_verified'] == 1),
            ('restriction', p['restricted'] == 0),
            ('anticheat', p['anticheat_ok'] == 1),
            ('client_version', p['client_compatible'] == 1),
        ) if not ok]

    def eligibility(self, pid):
        p = self.competitive(pid)
        missing = self.blockers(p)
        return dict(eligible=not missing, missing=missing,
                    normal_matches=p['normal_matches'], play_seconds=p['play_seconds'],
                    calibration_matches=p['calibration_matches'],
                    calibration_policy='pending', military_rank=None)


class Matchmaking(Matches):
    def __init__(self, accounts):
        super().__init__()
        self.accounts = accounts

    @staticmethod
    def snapshot(room):
        out = Matches.snapshot(room)
        out['queue_mode'] = room.get('queue_mode')
        return out

    def enqueue(self, user, team_size, map_name, mode='normal'):
        if mode not in ('normal', 'ranked'):
            raise AccountError(400, 'invalid_queue_mode')
        if type(team_size) is not int or not 1 <= team_size <= 4:
            raise AccountError(400, 'invalid_team_size')
        map_name = self.text(map_name, 96, 'invalid_map')
        pid = user['profile_id']
        with self.lock:
            self.expire()
            if pid in self.membership or pid in self.queue:
                raise AccountError(409, 'already_in_room_or_queue')
            if len(self.queue) >= 1000:
                raise AccountError(409, 'queue_limit')
            profile = self.accounts.competitive(pid)
            if mode == 'ranked' and self.accounts.blockers(profile):
                raise AccountError(403, 'ranked_locked')
            self.queue[pid] = dict(user=dict(user), team_size=team_size, map=map_name,
                                   queue_mode=mode, mmr=profile[mode+'_mmr'],
                                   deadline=time.monotonic()+120)
            group = [v for v in self.queue.values() if v['team_size'] == team_size
                     and v['map'] == map_name and v['queue_mode'] == mode]
            # Recheck server-owned eligibility before allocating ranked seats.
            if mode == 'ranked':
                for v in group[:]:
                    other = v['user']['profile_id']
                    if self.accounts.blockers(self.accounts.competitive(other)):
                        self.queue.pop(other, None)
                        group.remove(v)
            count = team_size*2
            if len(group) >= count and len(self.rooms) < 1000:
                anchor = group[0]
                selected = [anchor] + sorted(group[1:], key=lambda v: abs(v['mmr']-anchor['mmr']))[:count-1]
                # Small bounded roster: choose split minimizing team MMR difference.
                indices = range(count)
                total = sum(v['mmr'] for v in selected)
                team1 = set(min((c for c in itertools.combinations(indices, team_size) if 0 in c),
                                key=lambda c: abs(2*sum(selected[i]['mmr'] for i in c)-total)))
                key = Rooms.create(self, anchor['user'], 'QuickMatch', count)['id']
                room = self.rooms[key]
                for i, entry in enumerate(selected):
                    other = entry['user']['profile_id']
                    if i:
                        Rooms.join(self, key, entry['user'])
                    room['players'][other]['team'] = 1 if i in team1 else 2
                    self.queue.pop(other)
                room.update(mode='quickmatch', state='staging', map=map_name, queue_mode=mode)
            return self.queue_status(pid)

    def queue_status(self, pid):
        with self.lock:
            result = super().queue_status(pid)
            if result['status'] == 'queued':
                result['queue_mode'] = self.queue[pid]['queue_mode']
            return result

    def start(self, key, pid, map_name=None):
        with self.lock:
            room = self.member(key, pid)
            if room.get('queue_mode') == 'ranked':
                for other in room['players']:
                    if self.accounts.blockers(self.accounts.competitive(other)):
                        raise AccountError(403, 'ranked_locked')
            return super().start(key, pid, map_name)


class Handler(MatchHandler):
    def dispatch(self):
        if self.command == 'GET' and self.path == '/health':
            return 200, dict(service='gzh-matchmaking', version='0.6.0', status='ok', native_gamespy_compatible=False)
        if self.command == 'GET' and self.path == '/v1/ranked/eligibility':
            user = self.server.accounts.me(self.token())
            return 200, self.server.accounts.eligibility(user['profile_id'])
        if self.command == 'POST' and self.path == '/v1/quickmatch/join':
            with self.server.room_api_lock:
                user = self.server.accounts.me(self.token())
                p = self.payload()
                return 200, self.server.rooms.enqueue(user,p.get('team_size'),p.get('map'),p.get('mode','normal'))
        return super().dispatch()


class MatchmakingServer(ThreadingHTTPServer):
    daemon_threads = True
    def __init__(self, port, database):
        self.accounts = CompetitiveAccounts(database)
        self.rooms = Matchmaking(self.accounts)
        self.room_api_lock = threading.RLock()
        super().__init__(('127.0.0.1',port), Handler)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--port',type=int,default=18085)
    p.add_argument('--database',type=Path,default=Path.home()/'.local/share/gzh-dev/accounts.sqlite3')
    args = p.parse_args()
    with MatchmakingServer(args.port,args.database) as server:
        print(f'GZH matchmaking 0.6.0 listening on 127.0.0.1:{server.server_port}',flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
