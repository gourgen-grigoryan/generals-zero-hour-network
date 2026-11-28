import asyncio
import socket
import tempfile
import unittest
from pathlib import Path

from accounts import AccountError
from run_gzh_r17 import PersistentRuntime
from natneg_wire_lab import NatNegLab, start_listener, BASE, INIT, CONNECT, MAGIC, LOOP, GAME


class NatNegTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.s = PersistentRuntime(0, Path(tmp.name)/'fixture.sqlite3')
        self.addCleanup(self.s.server_close)
        self.tokens = []
        self.ids = []
        self.socks = []
        for name in ('alpha', 'bravo', 'charlie'):
            email = name+'@fixture.invalid'
            password = 'local-fixture-password'
            self.ids.append(self.s.accounts.register(email,name,password)['profile_id'])
            self.tokens.append(self.s.accounts.login(email,password)['token'])
            sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
            sock.bind(('127.0.0.1',0))
            sock.setblocking(False)
            self.socks.append(sock)
            self.addCleanup(sock.close)
        self.endpoints = tuple(s.getsockname() for s in self.socks)
        self.room = self.s.peer.call(self.tokens[0],dict(action='create_staging',name='Test',capacity=2))['id']
        self.s.peer.call(self.tokens[1],dict(action='join_staging',room_id=self.room))
        self.lab = NatNegLab(self.s)

    def start(self):
        for pid in self.ids[:2]:
            self.s.rooms.ready(self.room,pid,True)
        self.s.rooms.start(self.room,self.ids[0],'Map')
        return self.lab.authorize(self.room,self.tokens[:2],self.endpoints[:2])

    def packet(self,cookie,index,porttype):
        return BASE.pack(MAGIC,3,0,cookie)+INIT.pack(porttype,index,0,LOOP,self.endpoints[index][1])+GAME

    async def test_udp_rendezvous(self):
        cookie=self.start()
        listener=await start_listener(self.lab)
        self.addCleanup(listener.close)
        address=listener.get_extra_info('sockname')
        loop=asyncio.get_running_loop()
        async def recv(sock):
            return (await asyncio.wait_for(loop.sock_recvfrom(sock,512),2))[0]
        for index in (0,1):
            for porttype in (1,2,3):
                sock=self.socks[index]
                await loop.sock_sendto(sock,self.packet(cookie,index,porttype),address)
                ack=await recv(sock)
                self.assertEqual(BASE.unpack_from(ack),(MAGIC,3,1,cookie))
                self.assertEqual(len(ack),21)
        for index in (1,0):
            sock=self.socks[index]
            if index==0:
                await loop.sock_sendto(sock,self.packet(cookie,index,3),address)
                await recv(sock)
            reply=await recv(sock)
            self.assertEqual(BASE.unpack_from(reply),(MAGIC,3,5,cookie))
            self.assertEqual(CONNECT.unpack_from(reply,12),(LOOP,self.endpoints[1-index][1],0,0))

    async def test_reject_outsider_and_malformed(self):
        cookie=self.start()
        data=self.packet(cookie,0,1)
        self.assertEqual(self.lab.handle(data,self.endpoints[2]),())
        self.assertEqual(self.lab.handle(data[:-1],self.endpoints[0]),())
        self.assertEqual(self.lab.handle(data,('192.0.2.1',1234)),())
        self.assertEqual(self.lab.handle(self.packet(cookie,0,0),self.endpoints[0]),())
        self.assertEqual(self.lab.handle(self.packet(cookie^1,0,1),self.endpoints[0]),())

    async def test_room_membership_and_expiry(self):
        with self.assertRaises(AccountError):
            self.lab.authorize(self.room,self.tokens[:2],self.endpoints[:2])
        cookie=self.start()
        with self.assertRaises(AccountError):
            self.lab.authorize(self.room,(self.tokens[0],self.tokens[2]),(self.endpoints[0],self.endpoints[2]))
        self.lab.pairs[cookie].expires=0
        self.assertEqual(self.lab.handle(self.packet(cookie,0,1),self.endpoints[0]),())
        cookie=self.lab.authorize(self.room,self.tokens[:2],self.endpoints[:2])
        self.s.rooms.leave(self.room,self.ids[0])
        self.assertEqual(self.lab.handle(self.packet(cookie,1,1),self.endpoints[1]),())


if __name__ == '__main__': unittest.main()
