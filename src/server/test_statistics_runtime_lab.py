import json
import tempfile
import unittest
from pathlib import Path
from urllib.request import Request, urlopen
from accounts import AccountError
from statistics_runtime_lab import StatisticsRuntime


class StatisticsTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        runtime = StatisticsRuntime(Path(tmp.name)/'fixture.db')
        runtime.__enter__()
        self.addCleanup(runtime.__exit__, None, None, None)
        self.s = runtime.http
        self.ids, self.tokens = [], []
        for name in ('alpha', 'bravo', 'charlie'):
            email = name+'@fixture.invalid'
            secret = 'local-fixture-password'
            self.ids.append(self.s.accounts.register(email,name,secret)['profile_id'])
            self.tokens.append(self.s.accounts.login(email,secret)['token'])
        self.mid = 'synthetic-match'
        self.s.accounts.capture(dict(match_id=self.mid, map='Fixture', queue_mode='normal',
            players={self.ids[0]:dict(profile_id=self.ids[0],team=1), self.ids[1]:dict(profile_id=self.ids[1],team=2)}))

    def test_private_history(self):
        a=self.s.statistics_view.player(self.tokens[0])
        b=self.s.statistics_view.player(self.tokens[2])
        self.assertEqual(a['recorded_match_counts']['normal'],1)
        self.assertEqual(b['recorded_match_counts']['normal'],0)
        self.assertIsNone(a['official_statistics'])
        self.assertNotIn('normal_mmr',json.dumps(a))
        with self.assertRaises(AccountError): self.s.statistics_view.match(self.tokens[2],self.mid)

    def test_claims_never_verified(self):
        for token in self.tokens[:2]: self.s.accounts.report(token,self.mid,1)
        a=self.s.statistics_view.match(self.tokens[0],self.mid)
        self.assertEqual(a['status'],'agreement_unverified')
        self.assertFalse(a['verified'])
        self.assertFalse(a['rating_updated_by_intake'])
        self.s.accounts.flag(self.tokens[1],self.mid,'mismatch')
        self.assertEqual(self.s.statistics_view.player(self.tokens[0])['recent_matches'][0]['status'],'review_required')

    def test_http(self):
        base=f'http://127.0.0.1:{self.s.server_port}'
        with urlopen(base+'/health',timeout=4) as r: h=json.load(r)
        self.assertTrue(h['statistics_bridge'])
        self.assertFalse(h['native_statistics_compatible'])
        req=Request(base+'/v1/lab/statistics/me',headers={'Authorization':'Bearer '+self.tokens[0]})
        with urlopen(req,timeout=4) as r: self.assertFalse(json.load(r)['verified_statistics_available'])


if __name__=='__main__': unittest.main()
