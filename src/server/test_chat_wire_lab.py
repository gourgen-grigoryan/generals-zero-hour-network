import asyncio
import tempfile
import unittest
from pathlib import Path

from chat_wire_lab import ChatLab, CHANNEL, FIXTURES, parse_line
from run_gzh_r17 import PersistentRuntime


class ParserTests(unittest.TestCase):
    def test_frames(self):
        self.assertEqual(parse_line(b'PRIVMSG #gzh-lab :hello world\r\n'),
                         ('PRIVMSG', [CHANNEL, 'hello world']))
        for raw in (b'PING x\n', b':fake JOIN #gzh-lab\r\n', b'PING \x00\r\n', b'X'*513+b'\r\n'):
            with self.assertRaises(ValueError):
                parse_line(raw)


class ChatTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.runtime = PersistentRuntime(0, Path(self.tmp.name)/'fixture.sqlite3')
        self.lab = ChatLab(self.runtime)
        self.port = await self.lab.start()
        self.writers = []

    async def asyncTearDown(self):
        for writer in self.writers:
            writer.close()
            await writer.wait_closed()
        await self.lab.close()
        self.runtime.server_close()
        self.tmp.cleanup()

    async def connect(self):
        r, w = await asyncio.open_connection('127.0.0.1', self.port)
        self.writers.append(w)
        return r,w

    async def read(self, reader):
        return (await asyncio.wait_for(reader.readline(), 2)).decode('ascii').strip()

    async def send(self, writer, *commands):
        writer.write(''.join(x+'\r\n' for x in commands).encode('ascii'))
        await writer.drain()

    async def register(self, name):
        r,w = await self.connect()
        await self.send(w, 'USER fixture localhost localhost :Fixture', 'NICK '+name)
        self.assertIn(' 001 '+name+' ', await self.read(r))
        return r,w

    async def join(self, r,w):
        await self.send(w, 'JOIN '+CHANNEL)
        for expected in (' JOIN ', ' 353 ', ' 366 '):
            self.assertIn(expected, await self.read(r))

    async def test_group_chat_and_shared_state(self):
        a,aw = await self.register(FIXTURES[0]); await self.join(a,aw)
        b,bw = await self.register(FIXTURES[1]); await self.join(b,bw)
        self.assertIn(' JOIN ', await self.read(a))
        await self.send(aw, 'PRIVMSG '+CHANNEL+' :hello')
        self.assertIn(' PRIVMSG '+CHANNEL+' :hello', await self.read(b))
        history = self.runtime.peer.call(self.lab.tokens[FIXTURES[1]], {'action':'room_history'})
        self.assertEqual(history['messages'][0]['message'], 'hello')
        await self.send(bw, 'PART '+CHANNEL)
        self.assertIn(' PART ', await self.read(a))
        self.assertIn(' PART ', await self.read(b))
        await self.send(aw, 'NAMES '+CHANNEL, 'MODE '+CHANNEL, 'TOPIC '+CHANNEL, 'PING :fixture')
        self.assertIn(' 353 ', await self.read(a))
        self.assertIn(' 366 ', await self.read(a))
        self.assertIn(' 324 ', await self.read(a))
        self.assertIn(' 331 ', await self.read(a))
        self.assertIn(' PONG ', await self.read(a))

    async def test_reject_legacy_auth(self):
        r,w = await self.connect()
        await self.send(w, 'CRYPT')
        self.assertIn('Legacy authentication disabled', await self.read(r))
        self.assertEqual(await self.read(r), '')

    async def test_duplicate_and_nonmember(self):
        a,aw = await self.register(FIXTURES[0])
        b,bw = await self.connect()
        await self.send(bw, 'NICK '+FIXTURES[0])
        self.assertIn(' 433 ', await self.read(b))
        await self.send(aw, 'PRIVMSG '+CHANNEL+' :not joined')
        self.assertIn(' 404 ', await self.read(a))
        self.assertEqual(self.runtime.peer.call(self.lab.tokens[FIXTURES[0]], {'action':'room_history'}), {'messages':[]})


if __name__ == '__main__':
    unittest.main()
