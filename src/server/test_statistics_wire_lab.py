import tempfile
import unittest
from pathlib import Path
from run_gzh_r17 import PersistentRuntime
from statistics_wire_lab import StatisticsWireLab, StatisticsProtocolError, FINAL


class StatisticsWireTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        s = PersistentRuntime(0, Path(tmp.name)/'test.db')
        self.addCleanup(s.server_close)
        self.accounts = s.accounts
        self.ids, self.tokens = [], []
        for name in ('alpha', 'bravo'):
            email = name+'@fixture.invalid'
            password = 'local-fixture-password'
            self.ids.append(self.accounts.register(email, name, password)['profile_id'])
            self.tokens.append(self.accounts.login(email, password)['token'])
        self.accounts.capture(dict(match_id='fixture',map='Fixture',queue_mode='normal',
            players={pid:dict(profile_id=pid,team=i+1) for i,pid in enumerate(self.ids)}))
        self.wire = StatisticsWireLab(self.accounts)

    def request(self, pid=None, keys='', ptype=0, index=0, mod=0):
        if pid is None:
            pid=self.ids[0]
        return (f'\\getpd\\\\pid\\{pid}\\ptype\\{ptype}\\dindex\\{index}'
                f'\\keys\\{keys}\\lid\\7\\mod\\{mod}').encode()+FINAL

    def test_read_subset_and_length(self):
        msg=self.wire.read(self.tokens[0],self.request(keys='\x01gzh_dev_normal_count\x01gzh_dev_verified_available'))
        header, data=msg[:-len(FINAL)].split(b'\\data\\',1)
        self.assertTrue(header.startswith(b'\\getpdr\\1\\'))
        self.assertEqual(data,b'\\gzh_dev_normal_count\\1\\gzh_dev_verified_available\\0\x00')
        self.assertEqual(int(header.rsplit(b'\\',1)[-1]),len(data))

    def test_identity_boundary(self):
        for token in ('invalid-token',self.tokens[1]):
            msg=self.wire.read(token,self.request())
            self.assertTrue(msg.startswith(b'\\getpdr\\0\\'))
            self.assertTrue(msg.endswith(b'\\length\\0\\data\\'+FINAL))

    def test_unsupported_fields_fail_closed(self):
        for params in (dict(ptype=1),dict(index=1),dict(mod=1),dict(keys='normal_mmr')):
            self.assertTrue(self.wire.read(self.tokens[0],self.request(**params)).startswith(b'\\getpdr\\0\\'))
        for bad in (b'\\setpd\\'+FINAL, self.request()[:-1], self.request()[:-len(FINAL)]+b'\\pid\\1'+FINAL):
            with self.assertRaises(StatisticsProtocolError):
                self.wire.read(self.tokens[0],bad)

    def test_claims_remain_unverified(self):
        for token in self.tokens:
            self.accounts.report(token,'fixture',1)
        result=self.wire.read(self.tokens[0],self.request())
        self.assertIn(b'\\gzh_dev_verified_available\\0',result)
        self.assertNotIn(b'mmr',result)
        self.assertFalse(self.accounts.review_state(self.tokens[0],'fixture')['verified'])


if __name__=='__main__': unittest.main()
