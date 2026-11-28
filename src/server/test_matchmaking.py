import tempfile
import unittest
from pathlib import Path
from accounts import AccountError
from matchmaking import CompetitiveAccounts, Matchmaking


class MatchmakingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.a = CompetitiveAccounts(Path(self.tmp.name)/'test.db')
        with self.a.connection() as db:
            for i in range(1,9):
                db.execute('INSERT INTO accounts(id,email,nickname,salt,verifier) VALUES(?,?,?,?,?)',
                           (i,f'p{i}@example.test',f'P{i}',b'test',b'test'))
        self.m = Matchmaking(self.a)

    def u(self,i):
        return dict(profile_id=i,nickname=f'P{i}')

    def eligible(self,i):
        self.a.competitive(i)
        with self.a.connection() as db:
            db.execute('''UPDATE competitive_profiles SET normal_matches=50,play_seconds=72000,
                       email_verified=1,phone_verified=1,anticheat_ok=1,client_compatible=1
                       WHERE account_id=?''',(i,))

    def test_ranked_locked(self):
        with self.assertRaises(AccountError) as e:
            self.m.enqueue(self.u(1),1,'Map','ranked')
        self.assertEqual(e.exception.code,'ranked_locked')
        self.assertEqual(len(self.a.eligibility(1)['missing']),6)

    def test_modes_separate(self):
        self.eligible(2); self.eligible(3)
        self.m.enqueue(self.u(1),1,'Map')
        self.assertEqual(self.m.enqueue(self.u(2),1,'Map','ranked')['status'],'queued')
        r = self.m.enqueue(self.u(3),1,'Map','ranked')
        self.assertEqual(r['room']['queue_mode'],'ranked')
        self.assertEqual(self.m.queue_status(1)['status'],'queued')
        self.assertNotIn('normal_mmr',str(r))

    def test_all_formats(self):
        for size in range(1,5):
            m = Matchmaking(self.a)
            for i in range(1,2*size+1):
                r=m.enqueue(self.u(i),size,'Map')
            self.assertEqual(r['status'],'matched')
            self.assertEqual(sum(p['team']==1 for p in r['room']['players']),size)

    def test_balance(self):
        for i,mmr in enumerate((1800,1600,1400,1200),1):
            self.a.competitive(i)
            with self.a.connection() as db:
                db.execute('UPDATE competitive_profiles SET normal_mmr=? WHERE account_id=?',(mmr,i))
        for i in range(1,5):
            r=self.m.enqueue(self.u(i),2,'Map')
        team1=[p['profile_id'] for p in r['room']['players'] if p['team']==1]
        self.assertEqual(team1,[1,4])

    def test_restriction_recheck(self):
        self.eligible(1); self.eligible(2)
        self.m.enqueue(self.u(1),1,'Map','ranked')
        with self.a.connection() as db:
            db.execute('UPDATE competitive_profiles SET restricted=1 WHERE account_id=1')
        self.assertEqual(self.m.enqueue(self.u(2),1,'Map','ranked')['status'],'queued')
        self.assertEqual(self.m.queue_status(1)['status'],'idle')

    def test_independent_pools(self):
        self.a.competitive(1)
        with self.a.connection() as db:
            db.execute('UPDATE competitive_profiles SET normal_mmr=1700 WHERE account_id=1')
        self.assertEqual(self.a.competitive(1)['ranked_mmr'],1500)
        self.assertNotIn('normal_mmr',self.a.eligibility(1))

if __name__ == '__main__': unittest.main()
