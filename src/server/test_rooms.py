import tempfile
import threading
import unittest
import json
import urllib.request
import urllib.error
from pathlib import Path
from rooms import RoomServer, Rooms
from accounts import AccountError


class RoomTests(unittest.TestCase):
    def setUp(self):
        self.rooms = Rooms()
        self.a = dict(profile_id=1,nickname='Alpha')
        self.b = dict(profile_id=2,nickname='Bravo')
        self.c = dict(profile_id=3,nickname='Charlie')
        self.key = self.rooms.create(self.a,'Game',2)['id']

    def test_join_capacity_and_duplicate(self):
        self.rooms.join(self.key,self.b)
        for who, code in [(self.b,'already_in_room'),(self.c,'room_full')]:
            with self.assertRaises(AccountError) as e:
                self.rooms.join(self.key,who)
            self.assertEqual(e.exception.code,code)

    def test_ready(self):
        self.rooms.join(self.key,self.b)
        self.assertTrue(self.rooms.ready(self.key,2,True)['players'][1]['ready'])
        with self.assertRaises(AccountError): self.rooms.ready(self.key,3,True)
        with self.assertRaises(AccountError): self.rooms.ready(self.key,2,1)

    def test_chat_scope(self):
        self.rooms.join(self.key,self.b)
        self.rooms.chat(self.key,self.a,'hello',True)
        self.assertEqual(self.rooms.chat(self.key,self.b)[0]['profile_id'],1)
        with self.assertRaises(AccountError): self.rooms.chat(self.key,self.c)
        self.rooms.chat(None,self.c,'public',True)
        self.assertEqual(self.rooms.chat(None,self.c)[0]['message'],'public')
        with self.assertRaises(AccountError): self.rooms.chat(None,self.a)

    def test_host_close(self):
        self.rooms.join(self.key,self.b)
        self.assertTrue(self.rooms.leave(self.key,1)['closed'])
        self.assertEqual(self.rooms.list(),[])
        self.rooms.create(self.b,'Next',8)

    def test_leave_and_rejoin(self):
        self.rooms.join(self.key,self.b)
        self.assertFalse(self.rooms.leave(self.key,2)['closed'])
        self.rooms.join(self.key,self.c)
        self.assertEqual(len(self.rooms.list()[0]['players']),2)

    def test_multiple_rooms(self):
        self.rooms.create(self.b,'Second',8)
        self.assertEqual(len(self.rooms.list()),2)
        with self.assertRaises(AccountError): self.rooms.create(self.a,'Third',8)


class HTTPTests(unittest.TestCase):
    def test_authenticated_workflow(self):
        with tempfile.TemporaryDirectory() as tmp:
            with RoomServer(0,Path(tmp)/'accounts.sqlite3') as server:
                t=threading.Thread(target=server.serve_forever,daemon=True); t.start()
                def call(path, data=None, token=None):
                    headers={'Content-Type':'application/json'}
                    if token: headers['Authorization']='Bearer '+token
                    req=urllib.request.Request(f'http://127.0.0.1:{server.server_port}'+path, data=None if data is None else json.dumps(data).encode(),headers=headers)
                    try:
                        with urllib.request.urlopen(req,timeout=5) as r: return r.status,json.load(r)
                    except urllib.error.HTTPError as e: return e.code,json.load(e)
                try:
                    self.assertEqual(call('/v1/rooms')[0],401)
                    tokens=[]
                    for name in ['Alpha','Bravo']:
                        email=name+'@example.test'; pw='LocalTestPassword!'
                        self.assertEqual(call('/v1/accounts',dict(email=email,nickname=name,password=pw))[0],201)
                        status,login=call('/v1/login',dict(email=email,password=pw)); self.assertEqual(status,200); tokens.append(login['token'])
                    a,b=tokens
                    status,room=call('/v1/rooms',dict(name='Lab',capacity=2),a); self.assertEqual(status,201)
                    base='/v1/rooms/'+room['id']
                    self.assertEqual(call(base+'/chat',None,b)[0],403)
                    self.assertEqual(call(base+'/join',{},b)[0],200)
                    self.assertEqual(call(base+'/ready',{'ready':True},b)[0],200)
                    self.assertEqual(call(base+'/chat',{'message':'hello','profile_id':999},b)[1]['profile_id'],2)
                    self.assertEqual(call(base+'/chat',None,a)[1]['messages'][0]['nickname'],'Bravo')
                    self.assertEqual(call('/v1/logout',{},a)[0],200)
                    self.assertEqual(call('/v1/rooms',None,b)[1]['rooms'],[])
                    self.assertEqual(call('/v1/rooms',None,a)[0],401)
                finally:
                    server.shutdown(); t.join()

if __name__ == '__main__': unittest.main()
