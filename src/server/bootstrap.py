"""GZH-owned read-only development bootstrap service (not authentication)."""
import argparse
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

PREFIX = '/servserv/GeneralsZH/'
# Original GSConfig.cpp defaults; no third-party servers or download URLs.
CONFIG = (b'<PingDuration>\r\nreps = 1\r\ntimeout = 1000\r\nlow = 300\r\nmed = 600\r\n'
          b'</PingDuration>\r\n<Custom>\r\nrestricted = 0\r\n</Custom>\r\n')
MOTD = b'Generals Zero Hour Network - Independent development server.\r\n'


def routes(version, map_version, language):
    if type(version) is not int or not 0 < version <= 2147483647:
        raise ValueError('Explicit supported game version required')
    if type(map_version) is not int or not 0 <= map_version <= 2147483647:
        raise ValueError('Explicit supported map version required')
    if not re.fullmatch(r'[a-zA-Z]{2,32}', language):
        raise ValueError('Invalid language')
    # An explicitly configured supported version has no patch offer in this lab.
    # Unknown versions are not accepted. No executable updates are distributed.
    return {
        PREFIX + f'{language}-{version}.txt': b'\r\n',
        PREFIX + f'maps-{map_version}.txt': b'\r\n',
        PREFIX + 'config.txt': CONFIG,
        PREFIX + f'MOTD-{language}.txt': MOTD,
    }


def make_server(version, map_version, language, port=18095):
    resources = routes(version, map_version, language)
    class Handler(BaseHTTPRequestHandler):
        protocol_version = 'HTTP/1.0'
        def do_GET(self):
            self.respond(False)
        def do_HEAD(self):
            self.respond(True)
        def respond(self, head):
            path = urlsplit(self.path).path
            body = resources.get(path)
            if body is None:
                status, body = 404, b'Unknown bootstrap resource or unsupported version.\r\n'
            else:
                status = 200
            self.send_response(status)
            self.send_header('Content-Type', 'text/plain; charset=us-ascii')
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            if not head:
                self.wfile.write(body)
        def log_message(self, fmt, *args):
            # Do not log URL queries, which could accidentally contain user data.
            print('Bootstrap request processed', flush=True)
    return ThreadingHTTPServer(('127.0.0.1', port), Handler)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version', type=int, required=True)
    parser.add_argument('--map-version', type=int, required=True)
    parser.add_argument('--language', required=True)
    parser.add_argument('--port', type=int, default=18095)
    args = parser.parse_args()
    with make_server(args.version, args.map_version, args.language, args.port) as server:
        print(f'GZH Bootstrap listening on 127.0.0.1:{server.server_port}', flush=True)
        print('Independent development metadata only; no authentication or game endpoint changes.', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass

if __name__ == '__main__':
    main()
