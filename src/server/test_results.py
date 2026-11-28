import tempfile
import unittest
from pathlib import Path
from accounts import AccountError
from results import Results, RecordedMatches

class ResultTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/'db.sqlite'
        self.db=Results(self.path)
        with self.db.connection() as conn:
            for i in (1,2):
                conn.execute('INSERT INTO accounts(id,email,nickname,salt,verifier) VALUES(?,?,?,?,?)',(i,f'p{i}@example.test',f'player{i}',b'x',b'x'))
        self.roster={i:dict(profile_id=i,team=i) for i in (1,2)}
    def tearDown(self):
        self.tmp.cleanup()
    def capture(self,mid='m1',mode='normal'):
        self.db.capture(dict(match_id=mid,queue_mode=mode,map='Test',players=self.roster))
    def test_normal(self):
        self.capture()
        self.db.finalize_development('m1',1,60,'fixture-1')
        a=self.db.competitive(1)
        self.assertEqual((a['normal_mmr'],a['ranked_mmr'],a['normal_matches'],a['play_seconds']),(1516,1500,0,0))
        self.assertEqual(self.db.statistics(1)['summary']['normal']['wins'],1)
        self.assertEqual(self.db.statistics(2)['summary']['normal']['losses'],1)
    def test_ranked(self):
        self.capture(mode='ranked')
        self.db.finalize_development('m1',2,60,'fixture-2')
        self.assertEqual(self.db.competitive(1)['ranked_mmr'],1484)
        self.assertEqual(self.db.competitive(1)['normal_mmr'],1500)
    def test_duplicate_conflict(self):
        self.capture()
        self.db.finalize_development('m1',1,60,'fixture-1')
        self.assertEqual(self.db.finalize_development('m1',1,60,'fixture-1')['status'],'already_recorded')
        with self.assertRaises(AccountError):
            self.db.finalize_development('m1',2,60,'fixture-1')
        self.assertEqual(self.db.competitive(1)['normal_mmr'],1516)
    def test_custom(self):
        self.capture(mode='custom')
        self.db.finalize_development('m1',1,60,'fixture-3')
        self.assertEqual(self.db.competitive(1)['normal_mmr'],1500)
        self.assertEqual(self.db.statistics(1)['summary']['custom']['unclassified'],1)
    def test_restart(self):
        self.capture()
        self.db.finalize_development('m1',0,60,'fixture-4')
        self.assertEqual(Results(self.path).statistics(1)['summary']['normal']['draws'],1)
    def test_capture_on_start(self):
        rooms=RecordedMatches(self.db)
        a,b=[dict(profile_id=i,nickname=f'p{i}') for i in (1,2)]
        rooms.enqueue(a,1,'Test')
        rooms.enqueue(b,1,'Test')
        key=rooms.membership[1]
        for i in (1,2): rooms.ready(key,i,True)
        result=rooms.start(key,1)
        self.assertEqual(self.db.statistics(1)['history'][0]['match_id'],result['match_id'])
        self.assertEqual(self.db.statistics(1)['history'][0]['outcome'],'pending')

if __name__=='__main__': unittest.main()
