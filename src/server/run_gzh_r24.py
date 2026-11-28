"""Unified loopback fixture runtime for existing GZH R17–R23 components."""
import argparse
import asyncio
from contextlib import AsyncExitStack, asynccontextmanager, contextmanager
from pathlib import Path
import tempfile
import threading

from run_gzh_r17 import PersistentRuntime, Handler as R17Handler
from native_runtime_lab import PresenceGP
from peer_wire_lab import PeerWireLab
from qr2_wire_lab import start_query_fixture
from master_list_lab import MasterList
from natneg_wire_lab import NatNegLab, start_listener
from statistics_wire_lab import StatisticsWireLab


class Handler(R17Handler):
    def dispatch(self):
        if self.command == 'GET' and self.path == '/health':
            return 200, dict(service='gzh-server', version='0.24.0', status='ok',
                environment='isolated-fixture', persistent_database=False,
                listeners=self.server.fixture_ports.copy(),
                master_list_codec='in-process', statistics_codec='in-process',
                native_gamespy_compatible=False, verified_statistics_available=False,
                anticheat_verified=False)
        return super().dispatch()


@contextmanager
def serve(server):
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield server
    finally:
        server.shutdown()
        thread.join()


@asynccontextmanager
async def runtime(http_port=0, gp_port=0, chat_port=0, query_port=0, nat_port=0):
    # Fixtures must never be mixed with the persistent R17 account database.
    async with AsyncExitStack() as stack:
        tmp = stack.enter_context(tempfile.TemporaryDirectory(prefix='gzh-r24-'))
        http = stack.enter_context(PersistentRuntime(http_port, Path(tmp)/'fixture.sqlite3'))
        gp = stack.enter_context(PresenceGP(http.accounts, gp_port))
        peer = PeerWireLab(http)
        stack.push_async_callback(peer.close)
        chat = await peer.start(chat_port)
        query, qr = await start_query_fixture(peer, query_port)
        stack.callback(query.close)
        nat = NatNegLab(http)
        transport = await start_listener(nat, nat_port)
        stack.callback(transport.close)
        master = MasterList(peer, qr)
        stats = StatisticsWireLab(http.accounts)
        http.fixture_ports = dict(http_tcp=http.server_port, gp_tcp=gp.server_address[1],
            chat_tcp=chat, qr2_udp=qr, nat_udp=transport.get_extra_info('sockname')[1],
            transport_udp=http.transport.port)
        http.RequestHandlerClass = Handler
        stack.enter_context(serve(gp))
        stack.enter_context(serve(http))
        yield http, peer, master, nat, stats


async def run(args):
    async with runtime(args.http_port, args.gp_port, args.chat_port,
                       args.query_port, args.nat_port) as (http, *_):
        print('GZH R24 — isolated local fixture runtime', flush=True)
        for name, port in http.fixture_ports.items():
            print(f'{name}: 127.0.0.1:{port}', flush=True)
        print('Master list and statistics: in-process only. Native game login not supported.', flush=True)
        await asyncio.Event().wait()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name, default in [('http',18090),('gp',18081),('chat',18091),('query',18092),('nat',18093)]:
        parser.add_argument(f'--{name}-port', type=int, default=default)
    args = parser.parse_args()
    try:
        asyncio.run(run(args))
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
