"""R24 runtime plus a loopback-only encoding-3 Master Server fixture listener."""
import argparse
import asyncio
from contextlib import asynccontextmanager
from run_gzh_r24 import runtime as r24_runtime, Handler as R24Handler
from master_wire_lab import MasterListener


class Handler(R24Handler):
    def dispatch(self):
        code, data = super().dispatch()
        if self.command == 'GET' and self.path == '/health':
            data.update(version='0.25.0', master_list_codec='encoding3-fixture-tcp',
                        native_gamespy_compatible=False)
        return code, data


@asynccontextmanager
async def runtime(http_port=0, gp_port=0, chat_port=0, query_port=0, nat_port=0, master_port=0):
    async with r24_runtime(http_port, gp_port, chat_port, query_port, nat_port) as (http, peer, master, nat, stats):
        listener = MasterListener(master)
        try:
            http.fixture_ports['master_tcp'] = await listener.start(master_port)
            http.RequestHandlerClass = Handler
            yield http, peer, master, nat, stats
        finally:
            await listener.close()


async def run(args):
    async with runtime(args.http_port, args.gp_port, args.chat_port, args.query_port, args.nat_port, args.master_port) as (http, *_):
        print('GZH R25 — isolated fixture runtime', flush=True)
        for name, port in http.fixture_ports.items():
            print(f'{name}: 127.0.0.1:{port}', flush=True)
        print('Synthetic title and key only. Native retail login not supported.', flush=True)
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
