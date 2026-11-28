"""Unified local GZH development runtime; no native game endpoint yet."""
import argparse
from pathlib import Path
from community import CommunityServer, Handler as CommunityHandler

VERSION = '0.11.0'

class Handler(CommunityHandler):
    def dispatch(self):
        if self.command == 'GET' and self.path == '/health':
            return 200, dict(service='gzh-server', version=VERSION, status='ok',
                             environment='development', native_gamespy_compatible=False,
                             verified_statistics_available=False, anticheat_verified=False)
        return super().dispatch()

class GZHServer(CommunityServer):
    def __init__(self, port, database):
        super().__init__(port, database)
        self.RequestHandlerClass = Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=18090)
    parser.add_argument('--database', type=Path,
                        default=Path.home()/'.local/share/gzh-dev/accounts.sqlite3')
    args = parser.parse_args()
    with GZHServer(args.port, args.database) as server:
        print(f'GZH {VERSION} HTTP 127.0.0.1:{server.server_port}; '
              f'local lab UDP 127.0.0.1:{server.transport.port}', flush=True)
        print('Native GameSpy compatibility not implemented; synthetic local accounts only.', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass

if __name__ == '__main__':
    main()
