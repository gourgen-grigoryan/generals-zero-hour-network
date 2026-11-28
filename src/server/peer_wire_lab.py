"""Local plaintext Peer room subset over R17 state and R18 Chat framing."""
import argparse
import asyncio
import tempfile
from pathlib import Path

from accounts import AccountError
from chat_wire_lab import ChatLab, Client, CHANNEL, parse_line
from run_gzh_r17 import PersistentRuntime

STAGING = '#gzh-staging-fixture'
ROOM_NAME = 'Fixture staging room'


class PeerWireLab(ChatLab):
    def __init__(self, runtime):
        super().__init__(runtime)
        self.staging = set()
        self.room_id = None

    def call(self, client, action, **fields):
        return self.runtime.peer.call(self.tokens[client.nick], dict(action=action, **fields))

    def members_of(self, channel):
        return self.members if channel == CHANNEL else self.staging

    def emit(self, channel, line, exclude=None):
        for client in tuple(self.members_of(channel)):
            if client is not exclude:
                client.send(line)

    def leave_channel(self, client, channel):
        members = self.members_of(channel)
        if client not in members:
            return
        closed = False
        if channel == STAGING:
            outcome = self.call(client, 'leave_staging', room_id=self.room_id)
            closed = outcome['closed']
        self.emit(channel, f':{client.prefix} PART {channel} :Leaving')
        members.remove(client)
        if closed:
            for other in tuple(members):
                self.emit(channel, f':{other.prefix} PART {channel} :Room closed')
                members.remove(other)
            self.room_id = None

    def join_channel(self, client, channel):
        members = self.members_of(channel)
        if client not in members:
            if channel == STAGING:
                if self.room_id is None:
                    room = self.call(client, 'create_staging', name=ROOM_NAME, capacity=2)
                    self.room_id = room['id']
                else:
                    self.call(client, 'join_staging', room_id=self.room_id)
                self.leave_channel(client, CHANNEL)
            else:
                self.leave_channel(client, STAGING)
                self.call(client, 'join_group')
            members.add(client)
            self.emit(channel, f':{client.prefix} JOIN {channel}')
        client.room_names(channel)

    async def handle(self, reader, writer):
        if len(self.clients) >= 8:
            writer.close()
            await writer.wait_closed()
            return
        client = PeerClient(self, writer)
        task = asyncio.current_task()
        self.tasks.add(task)
        self.clients.add(client)
        try:
            while not writer.is_closing():
                raw = await asyncio.wait_for(reader.readline(), 30)
                if not raw:
                    break
                cmd, args = parse_line(raw)
                if not client.command(cmd, args):
                    break
                await asyncio.wait_for(writer.drain(), 3)
        except (OSError, ValueError, UnicodeError, asyncio.TimeoutError):
            pass
        finally:
            try:
                self.leave_channel(client, STAGING)
                self.leave_channel(client, CHANNEL)
            finally:
                self.clients.discard(client)
                writer.close()
                try:
                    await writer.wait_closed()
                except OSError:
                    pass
                self.tasks.discard(task)


class PeerClient(Client):
    def room_names(self, channel):
        names = ' '.join(sorted(c.nick for c in self.lab.members_of(channel)))
        self.numeric('353', f'= {channel} :{names}')
        self.numeric('366', f'{channel} :End of NAMES')

    def command(self, cmd, args):
        lab = self.lab
        if not self.registered or cmd in ('CRYPT', 'LOGIN', 'LOGINPREAUTH', 'PASS', 'CDKEY', 'QUIT', 'PING', 'PONG'):
            return super().command(cmd, args)
        if cmd == 'LIST' and (not args or args == ['*']):
            self.numeric('321', 'Channel :Users Name')
            self.numeric('322', f'{CHANNEL} {len(lab.members)} :Fixture group')
            if lab.room_id:
                self.numeric('322', f'{STAGING} {len(lab.staging)} :{ROOM_NAME}')
            self.numeric('323', ':End of LIST')
            return True
        if not args or args[0] not in (CHANNEL, STAGING):
            self.numeric('403', ':Unknown fixture channel')
            return True
        channel = args[0]
        members = lab.members_of(channel)
        try:
            if cmd == 'JOIN' and (len(args) == 1 or args[1:] == ['']):
                lab.join_channel(self, channel)
            elif cmd == 'PART' and len(args) <= 2:
                if self not in members:
                    self.numeric('442', f'{channel} :Not on channel')
                else:
                    lab.leave_channel(self, channel)
            elif cmd == 'NAMES' and len(args) == 1:
                self.room_names(channel)
            elif cmd == 'MODE' and len(args) == 1:
                mode = '+nt' if channel == CHANNEL else '+ntl 2'
                self.numeric('324', f'{channel} {mode}')
            elif cmd == 'TOPIC' and len(args) == 1:
                if channel == STAGING and lab.room_id:
                    self.numeric('332', f'{channel} :{ROOM_NAME}')
                else:
                    self.numeric('331', f'{channel} :No topic is set')
            elif cmd == 'PRIVMSG' and len(args) == 2:
                if self not in members:
                    self.numeric('404', f'{channel} :Join first')
                elif not 1 <= len(args[1].strip()) <= 256:
                    self.numeric('412', ':Invalid message length')
                else:
                    entry = lab.call(self, 'room_message', message=args[1])
                    lab.emit(channel, f':{self.prefix} PRIVMSG {channel} :{entry["message"]}', exclude=self)
            else:
                self.numeric('421', ':Unsupported fixture command')
        except AccountError:
            self.numeric('473', f'{channel} :Room operation rejected')
        return True


async def run(port):
    with tempfile.TemporaryDirectory(prefix='gzh-r19-fixture-') as tmp:
        with PersistentRuntime(0, Path(tmp)/'fixture.sqlite3') as runtime:
            lab = PeerWireLab(runtime)
            actual = await lab.start(port)
            print(f'GZH R19 Peer room fixture 127.0.0.1:{actual}', flush=True)
            try:
                await asyncio.Event().wait()
            finally:
                await lab.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--port', type=int, default=18091)
    try:
        asyncio.run(run(p.parse_args().port))
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
