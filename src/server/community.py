"""R10 local community API, not a native GameSpy wire endpoint."""
import argparse
import threading
import time
from pathlib import Path
from http.server import ThreadingHTTPServer
from accounts import AccountError
from integrity import Integrity, IntegrityServer, Handler as IntegrityHandler
from results import RecordedMatches
from transport_lab import Transport


class Community(Integrity):
    def __init__(self, path):
        super().__init__(path)
        with self.connection() as db:
            db.execute('''CREATE TABLE IF NOT EXISTS friendships (
                low_id INTEGER NOT NULL REFERENCES accounts(id),
                high_id INTEGER NOT NULL REFERENCES accounts(id),
                requester INTEGER NOT NULL REFERENCES accounts(id),
                accepted INTEGER NOT NULL DEFAULT 0 CHECK(accepted IN (0,1)),
                created INTEGER NOT NULL,
                PRIMARY KEY(low_id, high_id), CHECK(low_id < high_id),
                CHECK(requester IN (low_id, high_id)))''')

    @staticmethod
    def require_profile(db, pid):
        if type(pid) is not int or not 0 < pid <= 2**63-1:
            raise AccountError(404, 'profile_not_found')
        row = db.execute('SELECT id,nickname,status FROM accounts WHERE id=?', (pid,)).fetchone()
        if row is None:
            raise AccountError(404, 'profile_not_found')
        return row

    def public_profile(self, pid):
        with self.connection() as db:
            row = self.require_profile(db, pid)
            return dict(profile_id=row['id'], nickname=row['nickname'],
                        ranked_mmr=None, military_rank=None,
                        verified_statistics_available=False)

    def friends(self, token):
        with self.connection() as db:
            pid = self.identity(db, token)['id']
            rows = db.execute('''SELECT a.id,a.nickname,a.status,f.accepted,f.requester,
                EXISTS(SELECT 1 FROM sessions s WHERE s.account_id=a.id AND s.expires>?) AS active
                FROM friendships f JOIN accounts a ON a.id=CASE WHEN f.low_id=? THEN f.high_id ELSE f.low_id END
                WHERE f.low_id=? OR f.high_id=? ORDER BY a.id''', (int(time.time()),pid,pid,pid)).fetchall()
            return {'friends': [dict(profile_id=r['id'], nickname=r['nickname'],
                relationship='accepted' if r['accepted'] else 'outgoing' if r['requester']==pid else 'incoming',
                presence=(r['status'] if r['active'] else 'offline') if r['accepted'] else None) for r in rows]}

    def relationship(self, token, target, action):
        with self.connection() as db:
            db.execute('BEGIN IMMEDIATE')
            pid = self.identity(db, token)['id']
            self.require_profile(db,target)
            if pid == target:
                raise AccountError(400, 'self_relationship')
            lo,hi = sorted((pid,target))
            row = db.execute('SELECT * FROM friendships WHERE low_id=? AND high_id=?',(lo,hi)).fetchone()
            if action == 'request':
                if row is None:
                    db.execute('INSERT INTO friendships VALUES(?,?,?,0,?)',(lo,hi,pid,int(time.time())))
                    status = 'outgoing'
                elif row['accepted']:
                    status = 'accepted'
                elif row['requester']==pid:
                    status = 'outgoing'
                else:
                    raise AccountError(409,'incoming_request_requires_acceptance')
            elif action == 'accept':
                if row is None or row['requester']==pid:
                    raise AccountError(409,'no_incoming_request')
                db.execute('UPDATE friendships SET accepted=1 WHERE low_id=? AND high_id=?',(lo,hi))
                status = 'accepted'
            elif action == 'remove':
                db.execute('DELETE FROM friendships WHERE low_id=? AND high_id=?',(lo,hi))
                status = 'none'
            else:
                raise AccountError(400,'invalid_action')
            return dict(profile_id=target,relationship=status)


class Handler(IntegrityHandler):
    def dispatch(self):
        a = self.server.accounts
        if self.command=='GET' and self.path=='/health':
            return 200,dict(service='gzh-community',version='0.10.0',status='ok',native_gamespy_compatible=False,verified_statistics_available=False)
        if self.command=='GET' and self.path=='/v1/community/friends':
            return 200,a.friends(self.token())
        if self.command=='POST' and self.path=='/v1/community/friends':
            payload=self.payload()
            return 200,a.relationship(self.token(),payload.get('profile_id'),payload.get('action'))
        parts=self.path.split('/')
        if self.command=='GET' and len(parts)==4 and parts[1:3]==['v1','profiles']:
            if not parts[3].isascii() or not parts[3].isdigit() or len(parts[3])>19:
                raise AccountError(404,'profile_not_found')
            return 200,a.public_profile(int(parts[3]))
        return super().dispatch()


class CommunityServer(IntegrityServer):
    def __init__(self,port,database):
        self.accounts=Community(database)
        self.rooms=RecordedMatches(self.accounts)
        self.room_api_lock=threading.RLock()
        ThreadingHTTPServer.__init__(self,('127.0.0.1',port),Handler)
        try:
            self.transport=Transport(self.rooms)
        except Exception:
            ThreadingHTTPServer.server_close(self)
            raise


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--port',type=int,default=18089)
    p.add_argument('--database',type=Path,default=Path.home()/'.local/share/gzh-dev/accounts.sqlite3')
    args=p.parse_args()
    with CommunityServer(args.port,args.database) as s:
        print(f'GZH community 0.10.0 listening on 127.0.0.1:{s.server_port}',flush=True)
        try:
            s.serve_forever()
        except KeyboardInterrupt:
            pass

if __name__=='__main__':
    main()
