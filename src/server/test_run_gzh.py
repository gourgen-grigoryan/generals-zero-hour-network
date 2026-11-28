import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from run_gzh import GZHServer


class RuntimeTests(unittest.TestCase):
    def test_full_local_flow(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp)/'test.sqlite3'
            with GZHServer(0, db) as s:
                thread = threading.Thread(target=s.serve_forever, daemon=True)
                thread.start()
                def req(path, data=None, token=None, status=200):
                    headers = {'Content-Type': 'application/json'}
                    if token:
                        headers['Authorization'] = 'Bearer '+token
                    request = Request(f'http://127.0.0.1:{s.server_port}'+path,
                                      data=None if data is None else json.dumps(data).encode(), headers=headers)
                    try:
                        with urlopen(request, timeout=5) as r:
                            self.assertEqual(r.status, status)
                            return json.load(r)
                    except HTTPError as e:
                        with e:
                            self.assertEqual(e.code, status)
                            return json.load(e)
                try:
                    self.assertFalse(req('/health')['native_gamespy_compatible'])
                    users = []
                    for name in ('alpha','bravo'):
                        payload = dict(email=name+'@fixture.invalid', password='local-fixture-password')
                        p = req('/v1/accounts',dict(payload,nickname=name),status=201)
                        login = req('/v1/login',payload)
                        users.append((p['profile_id'],login['token']))
                    (a,ta),(b,tb) = users
                    req('/v1/community/friends',dict(profile_id=b,action='request'),ta)
                    req('/v1/community/friends',dict(profile_id=a,action='accept'),tb)
                    self.assertEqual(req('/v1/community/friends',token=ta)['friends'][0]['relationship'],'accepted')
                    self.assertFalse(req('/v1/ranked/eligibility',token=ta)['eligible'])
                    self.assertEqual(req('/v1/quickmatch/join',dict(team_size=1,map='Fixture Map',mode='normal'),ta)['status'],'queued')
                    matched = req('/v1/quickmatch/join',dict(team_size=1,map='Fixture Map',mode='normal'),tb)
                    self.assertEqual(matched['status'],'matched')
                    room=matched['room']['id']
                    path='/v1/rooms/'+room
                    req(path+'/chat',dict(message='ready to play'),ta,status=201)
                    self.assertEqual(len(req(path+'/chat',token=tb)['messages']),1)
                    req(path+'/ready',dict(ready=True),ta)
                    req(path+'/ready',dict(ready=True),tb)
                    started=req(path+'/start',{},ta)
                    mid=started['match_id']
                    ticket=req(path+'/transport',{},ta,status=201)
                    self.assertEqual(ticket['match_id'],mid)
                    self.assertFalse(ticket['native_gamespy_compatible'])
                    base='/v1/matches/'+mid
                    req(base+'/report',dict(winner=1),ta)
                    result=req(base+'/report',dict(winner=1),tb)
                    self.assertEqual(result['status'],'agreement_unverified')
                    self.assertFalse(result['verified'])
                    self.assertFalse(result['rating_updated_by_intake'])
                    self.assertEqual(req('/v1/statistics/me',token=ta)['history'][0]['outcome'],'pending')
                    self.assertFalse(req('/v1/profiles/'+str(a))['verified_statistics_available'])
                finally:
                    s.shutdown(); thread.join()

if __name__ == '__main__':
    unittest.main()
