import unittest
from accounts import AccountError
from matches import Matches


class MatchTests(unittest.TestCase):
    def setUp(self):
        self.m = Matches()

    def u(self, i):
        return dict(profile_id=i, nickname=f'Player{i}')

    def test_custom_start(self):
        key = self.m.create(self.u(1),'Game',4)['id']
        self.m.join(key,self.u(2))
        with self.assertRaises(AccountError): self.m.start(key,1,'Map')
        self.m.ready(key,1,True); self.m.ready(key,2,True)
        with self.assertRaises(AccountError): self.m.start(key,2,'Map')
        result = self.m.start(key,1,'Map')
        self.assertEqual(result['state'],'started')
        self.assertTrue(result['match_id'])
        with self.assertRaises(AccountError): self.m.join(key,self.u(3))
        with self.assertRaises(AccountError): self.m.start(key,1,'Map')

    def test_all_team_sizes(self):
        for size in range(1,5):
            m = Matches()
            for i in range(1,size*2+1):
                result = m.enqueue(self.u(i),size,'Map')
            self.assertEqual(result['status'],'matched')
            players = result['room']['players']
            self.assertEqual([p['team'] for p in players],[1]*size+[2]*size)
            self.assertEqual(m.queue,{})
            self.assertEqual(m.queue_status(1)['status'],'matched')

    def test_separate_queues(self):
        self.m.enqueue(self.u(1),1,'Map A')
        self.m.enqueue(self.u(2),1,'Map B')
        self.m.enqueue(self.u(3),2,'Map A')
        self.assertEqual(self.m.queue_status(1)['status'],'queued')
        self.assertEqual(self.m.enqueue(self.u(4),1,'Map A')['status'],'matched')
        self.assertEqual(len(self.m.queue),2)

    def test_cancel_and_disconnect(self):
        self.m.enqueue(self.u(1),1,'Map')
        self.assertEqual(self.m.cancel(1)['status'],'idle')
        self.m.enqueue(self.u(1),1,'Map'); self.m.disconnect(1)
        self.assertEqual(self.m.queue_status(1)['status'],'idle')

    def test_membership_exclusion(self):
        self.m.enqueue(self.u(1),1,'Map')
        with self.assertRaises(AccountError): self.m.create(self.u(1),'Other',2)
        with self.assertRaises(AccountError): self.m.enqueue(self.u(1),1,'Map')
        self.m.enqueue(self.u(2),1,'Map')
        key = self.m.queue_status(1)['room']['id']
        with self.assertRaises(AccountError): self.m.join(key,self.u(3))
        with self.assertRaises(AccountError): self.m.enqueue(self.u(1),1,'Map')
        self.m.leave(key,2)
        self.assertEqual(self.m.queue_status(1)['status'],'idle')

    def test_invalid_and_expired(self):
        for size in (0,5,True,'1'):
            with self.assertRaises(AccountError): self.m.enqueue(self.u(1),size,'Map')
        self.m.enqueue(self.u(1),1,'Map')
        self.m.queue[1]['deadline'] = 0
        self.assertEqual(self.m.queue_status(1)['status'],'idle')


if __name__ == '__main__': unittest.main()
