"""R26 isolated encoded Chat + R25 Master runtime; no retail login."""
import argparse
import asyncio
from contextlib import AsyncExitStack, asynccontextmanager
from pathlib import Path
import tempfile
from run_gzh_r17 import PersistentRuntime
from run_gzh_r24 import serve
from run_gzh_r25 import Handler as R25Handler
from native_runtime_lab import PresenceGP
from chat_crypt_lab import EncodedPeerLab
from qr2_wire_lab import start_query_fixture
from master_list_lab import MasterList
from master_wire_lab import MasterListener
from natneg_wire_lab import NatNegLab, start_listener
from statistics_wire_lab import StatisticsWireLab


class Handler(R25Handler):
    def dispatch(self):
        code, data = super().dispatch()
        if self.command == 'GET' and self.path == '/health':
            data.update(version='0.26.0', chat_wire='encoded-synthetic-fixture',
                        native_gamespy_compatible=False)
        return code, data


@asynccontextmanager
async def runtime(http_port=0, gp_port=0, chat_port=0, query_port=0, nat_port=0, master_port=0):
    async with AsyncExitStack() as stack:
        tmp = stack.enter_context(tempfile.TemporaryDirectory(prefix='gzh-r26-'))
        http = stack.enter_context(PersistentRuntime(http_port, Path(tmp)/'fixture.sqlite3'))
        gp = stack.enter_context(PresenceGP(http.accounts, gp_port))
        peer = EncodedPeerLab(http)
        stack.push_async_callback(peer.close)
        chat = await peer.start(chat_port)
        query, qr = await start_query_fixture(peer, query_port)
        stack.callback(query.close)
        nat = NatNegLab(http)
        transport = await start_listener(nat, nat_port)
        stack.callback(transport.close)
        master = MasterList(peer, qr)
        listener = MasterListener(master)
        stack.push_async_callback(listener.close)
        master_tcp = await listener.start(master_port)
        stats = StatisticsWireLab(http.accounts)
        http.fixture_ports = dict(http_tcp=http.server_port, gp_tcp=gp.server_address[1],
            chat_tcp=chat, qr2_udp=qr, nat_udp=transport.get_extra_info('sockname')[1],
            transport_udp=http.transport.port, master_tcp=master_tcp)
        http.RequestHandlerClass = Handler
        stack.enter_context(serve(gp))
        stack.enter_context(serve(http))
        yield http, peer, master, nat, stats


async def run(args):
    async with runtime(args.http_port, args.gp_port, args.chat_port, args.query_port, args.nat_port, args.master_port) as (http, *_):
        print('GZH R26 — isolated encoded Chat fixture', flush=True)
        for name, port in http.fixture_ports.items():
            print(f'{name}: 127.0.0.1:{port}', flush=True)
        print('Synthetic fixtures only; no retail authentication.', flush=True)
        await asyncio.Event().wait()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name, port in [('http',18090),('gp',18081),('chat',18091),('query',18092),('nat',18093),('master',18094)]:
        p.add_argument(f'--{name}-port', type=int, default=port)
    try:
        asyncio.run(run(p.parse_args()))
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
