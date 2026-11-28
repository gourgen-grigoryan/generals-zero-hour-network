"""Persistent loopback development runtime for the existing R1–R16 services."""
import argparse
from pathlib import Path
from run_gzh import GZHServer
from peer_runtime_lab import PeerLobby
from browser_runtime_lab import GameBrowser
from network_runtime_lab import Connections
from statistics_runtime_lab import StatisticsView, Handler as StatisticsHandler

VERSION = '0.17.0'
DEFAULT_DATABASE = Path.home()/'.local/share/gzh-dev/r17.sqlite3'


class Handler(StatisticsHandler):
    def dispatch(self):
        if self.command == 'GET' and self.path == '/health':
            return 200, dict(service='gzh-server', version=VERSION, status='ok',
                environment='development', persistent_database=True,
                peer_operation_adapter=True, game_browser_adapter=True,
                connection_lifecycle=True, statistics_bridge=True,
                gp_fixture_presence=False, native_gamespy_compatible=False,
                native_peer_wire_compatible=False, native_qr2_wire_compatible=False,
                native_nat_compatible=False, native_statistics_compatible=False,
                verified_statistics_available=False, anticheat_verified=False)
        return super().dispatch()


class PersistentRuntime(GZHServer):
    def __init__(self, port, database):
        super().__init__(port, database)
        try:
            self.peer = PeerLobby(self)
            self.browser = GameBrowser(self)
            self.connections = Connections(self)
            self.statistics_view = StatisticsView(self.accounts)
            self.RequestHandlerClass = Handler
        except Exception:
            self.server_close()
            raise


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--port', type=int, default=18090)
    p.add_argument('--database', type=Path, default=DEFAULT_DATABASE)
    args = p.parse_args()
    with PersistentRuntime(args.port, args.database) as server:
        print(f'GZH {VERSION} HTTP 127.0.0.1:{server.server_port}; local UDP 127.0.0.1:{server.transport.port}', flush=True)
        print('Persistent local development database; native GameSpy endpoints disabled.', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
