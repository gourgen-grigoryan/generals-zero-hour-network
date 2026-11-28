import asyncio
import tempfile
import unittest
from pathlib import Path

from chat_wire_lab import CHANNEL, FIXTURES
from peer_wire_lab import PeerWireLab, STAGING
from run_gzh_r17 import PersistentRuntime


class PeerWireTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.runtime = PersistentRuntime(0, Path(self.tmp.name)/'fixture.sqlite3')
        self.lab = PeerWireLab(self.runtime)
        self.port = await self.lab.start()
        self.writers = []

    async def asyncTearDown(self):
        for w in self.writers:
            w.close()
            await w.wait_closed()
        await self.lab.close()
        self.runtime.server_close()
        self.tmp.cleanup()

    async def send(self, w, command):
        w.write((command+'\r\n').encode('ascii'))
        await w.drain()

    async def expect(self, r, fragment):
        line = (await asyncio.wait_for(r.readline(), 2)).decode('ascii')
        self.assertIn(fragment, line)
        return line

    async def register(self, nick):
        r, w = await asyncio.open_connection('127.0.0.1', self.port)
        self.writers.append(w)
        await self.send(w, 'NICK '+nick)
        await self.send(w, 'USER fixture localhost localhost :Fixture')
        await self.expect(r, ' 001 ')
        return r,w

    async def join(self, r,w,channel):
        await self.send(w, 'JOIN '+channel)
        await self.expect(r, ' JOIN '+channel)
        await self.expect(r, ' 353 ')
        await self.expect(r, ' 366 ')

    async def test_staging_shared_state_and_host_departure(self):
        a,aw = await self.register(FIXTURES[0])
        b,bw = await self.register(FIXTURES[1])
        await self.join(a,aw,STAGING)
        await self.join(b,bw,STAGING)
        await self.expect(a,' JOIN '+STAGING)
        rooms = self.runtime.rooms.list()
        self.assertEqual(len(rooms),1)
        self.assertEqual(len(rooms[0]['players']),2)
        await self.send(aw,'PRIVMSG '+STAGING+' :hello staging')
        await self.expect(b,' :hello staging')
        history = self.lab.call(next(c for c in self.lab.clients if c.nick==FIXTURES[1]), 'room_history')
        self.assertEqual(history['messages'][0]['message'],'hello staging')
        await self.send(aw,'PART '+STAGING)
        await self.expect(a,' PART '+STAGING)
        await self.expect(b,' PART '+STAGING)
        await self.expect(b,'Room closed')
        self.assertEqual(self.runtime.rooms.list(),[])
        await self.join(b,bw,CHANNEL)

    async def test_list_and_group_to_staging(self):
        a,aw = await self.register(FIXTURES[0])
        await self.join(a,aw,CHANNEL)
        await self.send(aw,'JOIN '+STAGING)
        await self.expect(a,' PART '+CHANNEL)
        await self.expect(a,' JOIN '+STAGING)
        await self.expect(a,' 353 ')
        await self.expect(a,' 366 ')
        await self.send(aw,'LIST *')
        await self.expect(a,' 321 ')
        await self.expect(a,' 322 '+FIXTURES[0]+' '+CHANNEL+' 0 ')
        await self.expect(a,' 322 '+FIXTURES[0]+' '+STAGING+' 1 ')
        await self.expect(a,' 323 ')
        await self.send(aw,'TOPIC '+STAGING)
        await self.expect(a,' 332 ')
        await self.send(aw,'PRIVMSG '+CHANNEL+' :not a member')
        await self.expect(a,' 404 ')
        await self.send(aw,'JOIN '+CHANNEL)
        await self.expect(a,' PART '+STAGING)
        await self.expect(a,' JOIN '+CHANNEL)
        await self.expect(a,' 353 ')
        await self.expect(a,' 366 ')
        self.assertEqual(self.runtime.rooms.list(),[])


if __name__ == '__main__':
    unittest.main()
