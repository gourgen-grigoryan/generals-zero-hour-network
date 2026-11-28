"""Plaintext IRC-style Chat subset, isolated loopback fixtures only."""
import argparse
import asyncio
import secrets
import tempfile
from pathlib import Path

from accounts import AccountError
from run_gzh_r17 import PersistentRuntime

CHANNEL = '#gzh-lab'
SERVER = 'gzh-lab.local'
FIXTURES = ('FixtureAlpha', 'FixtureBravo')


def parse_line(raw):
    if len(raw) > 512 or not raw.endswith(b'\r\n'):
        raise ValueError('invalid frame')
    text = raw[:-2].decode('ascii')
    if not text or not text.isprintable() or text.startswith(':'):
        raise ValueError('invalid frame')
    head, sep, tail = text.partition(' :')
    words = head.split()
    if not words or len(words) > 15:
        raise ValueError('invalid command')
    return words[0].upper(), words[1:] + ([tail] if sep else [])


class ChatLab:
    def __init__(self, runtime):
        self.runtime = runtime
        self.tokens = {}
        self.clients = set()
        self.members = set()
        self.tasks = set()
        self.listener = None
        for nick in FIXTURES:
            email = nick.lower() + '@example.invalid'
            password = secrets.token_urlsafe(32)
            runtime.accounts.register(email, nick, password)
            self.tokens[nick] = runtime.accounts.login(email, password)['token']

    async def start(self, port=0):
        self.listener = await asyncio.start_server(self.handle, '127.0.0.1', port, limit=512)
        return self.listener.sockets[0].getsockname()[1]

    async def close(self):
        if self.listener:
            self.listener.close()
            await self.listener.wait_closed()
        for c in tuple(self.clients):
            c.writer.close()
        if self.tasks:
            await asyncio.gather(*tuple(self.tasks), return_exceptions=True)

    def broadcast(self, line, exclude=None):
        for c in tuple(self.members):
            if c is not exclude:
                c.send(line)

    def leave(self, c):
        if c in self.members:
            self.broadcast(f':{c.prefix} PART {CHANNEL} :Leaving')
            self.members.remove(c)

    async def handle(self, reader, writer):
        if len(self.clients) >= 8:
            writer.close()
            await writer.wait_closed()
            return
        c = Client(self, writer)
        task = asyncio.current_task()
        self.tasks.add(task)
        self.clients.add(c)
        try:
            while not writer.is_closing():
                raw = await asyncio.wait_for(reader.readline(), 30)
                if not raw:
                    break
                try:
                    command, args = parse_line(raw)
                except (ValueError, UnicodeError):
                    break
                if not c.command(command, args):
                    break
                await asyncio.wait_for(writer.drain(), 3)
        except (OSError, ValueError, asyncio.TimeoutError):
            pass
        finally:
            self.leave(c)
            self.clients.discard(c)
            writer.close()
            try:
                await writer.wait_closed()
            except OSError:
                pass
            self.tasks.discard(task)


class Client:
    def __init__(self, lab, writer):
        self.lab, self.writer = lab, writer
        self.nick = None
        self.user_seen = False
        self.registered = False

    @property
    def prefix(self):
        return f'{self.nick}!fixture@localhost'

    def send(self, line):
        if self.writer.is_closing():
            return
        raw = (line + '\r\n').encode('ascii')
        if len(raw) > 512 or self.writer.transport.get_write_buffer_size() > 16384:
            self.writer.close()
            return
        self.writer.write(raw)

    def numeric(self, code, text):
        self.send(f':{SERVER} {code} {self.nick or "*"} {text}')

    def names(self):
        names = ' '.join(sorted(c.nick for c in self.lab.members))
        self.numeric('353', f'= {CHANNEL} :{names}')
        self.numeric('366', f'{CHANNEL} :End of NAMES')

    def command(self, cmd, args):
        lab = self.lab
        # Never accept real legacy credentials or negotiate legacy encryption.
        if cmd in ('CRYPT', 'LOGIN', 'LOGINPREAUTH', 'PASS', 'CDKEY'):
            self.send('ERROR :Legacy authentication disabled in fixture runtime')
            return False
        if cmd == 'QUIT':
            return False
        if cmd == 'PING' and len(args) == 1 and len(args[0]) <= 64:
            self.send(f':{SERVER} PONG {SERVER} :{args[0]}')
            return True
        if cmd == 'PONG':
            return True
        if not self.registered:
            if cmd == 'NICK' and len(args) == 1:
                name = args[0]
                if name not in lab.tokens:
                    self.numeric('432', ':Fixture nickname required')
                    return True
                if any(c is not self and c.nick == name for c in lab.clients):
                    self.numeric('433', ':Nickname in use')
                    return True
                self.nick = name
            elif cmd == 'USER' and len(args) == 4:
                self.user_seen = True  # Discard supplied USER fields.
            else:
                self.numeric('451', ':Fixture registration required')
            if self.nick and self.user_seen:
                self.registered = True
                self.numeric('001', ':Welcome to GZH loopback chat fixture')
            return True
        if cmd == 'JOIN' and args in ([CHANNEL], [CHANNEL, '']):
            if self not in lab.members:
                lab.runtime.peer.call(lab.tokens[self.nick], {'action': 'join_group'})
                lab.members.add(self)
                lab.broadcast(f':{self.prefix} JOIN {CHANNEL}')
            self.names()
        elif cmd == 'PART' and 1 <= len(args) <= 2 and args[0] == CHANNEL:
            lab.leave(self)
        elif cmd == 'NAMES' and args == [CHANNEL]:
            self.names()
        elif cmd == 'MODE' and args == [CHANNEL]:
            self.numeric('324', f'{CHANNEL} +nt')
        elif cmd == 'TOPIC' and args == [CHANNEL]:
            self.numeric('331', f'{CHANNEL} :No topic is set')
        elif cmd == 'PRIVMSG' and len(args) == 2 and args[0] == CHANNEL:
            if self not in lab.members:
                self.numeric('404', f'{CHANNEL} :Join first')
            elif 1 <= len(args[1].strip()) <= 256:
                try:
                    entry = lab.runtime.peer.call(lab.tokens[self.nick], {
                        'action': 'room_message', 'message': args[1]})
                except AccountError:
                    self.numeric('404', f'{CHANNEL} :Message rejected')
                else:
                    lab.broadcast(f':{self.prefix} PRIVMSG {CHANNEL} :{entry["message"]}', exclude=self)
            else:
                self.numeric('412', ':Invalid message length')
        else:
            self.numeric('421', ':Unsupported fixture command')
        return True


async def run(port):
    with tempfile.TemporaryDirectory(prefix='gzh-r18-fixture-') as tmp:
        with PersistentRuntime(0, Path(tmp)/'fixture.sqlite3') as runtime:
            lab = ChatLab(runtime)
            actual = await lab.start(port)
            print(f'GZH R18 plaintext Chat fixture on 127.0.0.1:{actual}', flush=True)
            print('Synthetic identities only; native authentication disabled.', flush=True)
            try:
                await asyncio.Event().wait()
            finally:
                await lab.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=18091)
    args = parser.parse_args()
    try:
        asyncio.run(run(args.port))
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
