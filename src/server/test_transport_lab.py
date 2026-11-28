import socket
import struct
import time
import unittest
from accounts import AccountError
from matches import Matches
from transport_lab import Transport,MAGIC

class TransportTests(unittest.TestCase):
    def setUp(self):
        self.rooms=Matches()
        self.t=Transport(self.rooms)
        self.addCleanup(self.t.close)
    def room(self,a,b,start=True):
        u=lambda p:dict(profile_id=p,nickname=f'P{p}')
        key=self.rooms.create(u(a),'Test',2)['id']
        self.rooms.join(key,u(b))
        if start:
            for p in (a,b): self.rooms.ready(key,p,True)
            self.rooms.start(key,a,'Map')
        return key
    def peer(self,key,p):
        ticket=bytes.fromhex(self.t.issue(key,p)['ticket'])
        s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        self.addCleanup(s.close)
        s.bind(('127.0.0.1',0));s.settimeout(.3)
        self.send(s,ticket,0)
        end=time.monotonic()+1
        while time.monotonic()<end:
            if p in self.t.status(key,p)['connected']: break
            time.sleep(.005)
        self.assertIn(p,self.t.status(key,p)['connected'])
        return s,ticket
    def send(self,s,ticket,seq,payload=b''):
        s.sendto(MAGIC+ticket+struct.pack('!Q',seq)+payload,('127.0.0.1',self.t.port))
    def test_relay(self):
        k=self.room(1,2);a,ta=self.peer(k,1);b,tb=self.peer(k,2)
        self.assertTrue(self.t.status(k,1)['all_connected'])
        self.send(a,ta,1,b'hello')
        self.assertEqual(b.recv(2048),MAGIC+struct.pack('!QQ',1,1)+b'hello')
        self.send(a,ta,1,b'hello')
        with self.assertRaises(socket.timeout): b.recv(2048)
    def test_other_match_isolated(self):
        k=self.room(1,2);j=self.room(3,4)
        a,ta=self.peer(k,1);b,tb=self.peer(j,3)
        self.send(a,ta,1,b'hello')
        with self.assertRaises(socket.timeout): b.recv(2048)
    def test_not_started_and_outsider(self):
        k=self.room(1,2,False)
        with self.assertRaises(AccountError): self.t.issue(k,1)
        with self.assertRaises(AccountError): self.t.issue(k,3)
    def test_room_closed(self):
        k=self.room(1,2);a,ta=self.peer(k,1);b,tb=self.peer(k,2)
        self.rooms.leave(k,1);self.send(a,ta,1,b'hello')
        with self.assertRaises(socket.timeout): b.recv(2048)
    def test_wrong_socket(self):
        k=self.room(1,2);a,ta=self.peer(k,1);b,tb=self.peer(k,2)
        self.send(b,ta,1,b'hello')
        with self.assertRaises(socket.timeout): a.recv(2048)
        with self.assertRaises(socket.timeout): b.recv(2048)
