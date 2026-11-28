import tempfile
import unittest
import secrets
import time
from pathlib import Path
from accounts import AccountError, token_digest
from integrity import Integrity


class IntegrityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)/'integrity.db'
        self.db = Integrity(self.path)
        self.tokens = {i:secrets.token_urlsafe(32) for i in (1,2,3)}
        with self.db.connection() as conn:
            for i, token in self.tokens.items():
                conn.execute('INSERT INTO accounts(id,email,nickname,salt,verifier) VALUES(?,?,?,?,?)',
                             (i,f'p{i}@example.test',f'player{i}',b'x',b'x'))
                conn.execute('INSERT INTO sessions VALUES(?,?,?)',(token_digest(token),i,int(time.time())+3600))
        self.db.capture(dict(match_id='m1',queue_mode='normal',map='Test',players={i:dict(profile_id=i,team=i) for i in (1,2)}))

    def report(self, pid, winner):
        return self.db.report(self.tokens[pid],'m1',winner)

    def test_agreement_no_rating(self):
        self.assertEqual(self.report(1,1)['status'],'awaiting_reports')
        self.assertEqual(self.report(2,1)['status'],'agreement_unverified')
        self.assertEqual(self.db.competitive(1)['normal_mmr'],1500)
        self.assertEqual(self.db.competitive(1)['normal_matches'],0)
        self.assertEqual(self.db.statistics(1)['history'][0]['outcome'],'pending')

    def test_disagreement(self):
        self.report(1,1)
        self.assertEqual(self.report(2,2)['status'],'review_required')

    def test_duplicate(self):
        self.report(1,1)
        self.assertEqual(self.report(1,1)['reports_received'],1)
        with self.assertRaises(AccountError): self.report(1,2)

    def test_nonmember(self):
        with self.assertRaises(AccountError) as ctx: self.report(3,1)
        self.assertEqual(ctx.exception.status,404)

    def test_flag(self):
        self.report(1,1)
        self.report(2,1)
        self.assertEqual(self.db.flag(self.tokens[1],'m1','mismatch')['status'],'review_required')
        self.assertEqual(self.db.flag(self.tokens[1],'m1','mismatch')['status'],'review_required')
        self.assertEqual(self.db.competitive(1)['restricted'],0)

    def test_restart_and_finalize_block(self):
        self.report(1,1)
        self.db = Integrity(self.path)
        self.assertEqual(self.db.review_state(self.tokens[1],'m1')['reports_received'],1)
        with self.assertRaises(AccountError): self.db.finalize_development('m1',1,60,'fixture')

    def test_invalid(self):
        with self.assertRaises(AccountError): self.report(1,True)
        with self.assertRaises(AccountError): self.db.report('bad','m1',1)
        with self.assertRaises(AccountError): self.db.flag(self.tokens[1],'m1','unknown')

if __name__ == '__main__': unittest.main()
