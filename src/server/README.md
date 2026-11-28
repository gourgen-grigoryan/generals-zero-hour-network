# GZH Server R1 — local development prototype

Scope: existing-client-first decisions GZH-DEC-0070–0074. This is an independent, provisional server core, not a GameSpy-compatible service. No changes to the game or canonical repository. Python 3.10+ standard library, no third-party dependencies. The implementation stack is not a production architecture decision.

Run `python3 -m unittest -v`, then `python3 server.py`. From a second shell run `curl -fsS http://127.0.0.1:18080/health`.

Development API: GET /health, GET /v1/lobbies, POST /v1/lobbies (name, host, capacity 2–8), POST /v1/lobbies/{id}/join (player). State is in memory and resets on exit. No global eight-player limit; up to 100 rooms for this local prototype. Names are test labels, not authenticated identities. No real match transport, account system, persistence, GameSpy adapter, matchmaking or production security. Do not expose this development service to other hosts. Next integration increment must establish the actual original-client compatibility contract before building its adapter. No external service connections.
