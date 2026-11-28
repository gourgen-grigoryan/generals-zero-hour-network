# R11 — Unified development runtime and native integration boundary

Start `python3 run_gzh.py` from `src/server`. Python 3.10+; loopback HTTP 18090 and an ephemeral loopback UDP lab listener. The existing SQLite default is preserved. This entry point reuses the R10 service inheritance chain (R3–R10) rather than spawning competing account or room stores. R1 is a historical unauthenticated prototype; R2 remains an independent synthetic GP handshake lab, not connected to real accounts. No prior files are replaced.

The native EA/GameSpy adapter must translate the documented game service contracts into the shared domain services. Source references checked in the EA Original archive (Zero Hour, `GeneralsMD/Code/GameEngine/Source/GameNetwork/GameSpy/Thread/`):

| EA source | Responsibility | Existing internal service | Native status |
|---|---|---|---|
| BuddyThread.cpp:297,305,369,520,637 | GP connection, status, profile | Accounts, Community | isolated fixture handshake only |
| PeerThread.cpp:1209,1364,1411,1434,1478,1610,1703 | Peer session, group/staging room, chat, create/start | Rooms, Matchmaking | not implemented |
| PeerThread.cpp:1957,1967,2188 | group and staging player enumeration | Rooms, Matchmaking | not implemented |
| PersistentStorageThread.cpp:597,854,858,878,890 | stats connection, game snapshots, persistence | Results, Integrity | not implemented |
| GameNetwork/NAT.cpp | original connection coordination | Transport lab | not implemented |

These are API call sites, not a verified retail 1.04 wire specification. No third-party service is contacted, no official endpoint is impersonated, no game files or network configuration are changed. No legacy credential material is added to the account store. The existing R9 integrity gate remains in force. The integration test drives two synthetic HTTP clients from registration through friends, QuickMatch, readiness, match allocation, local ticket issuance, reports and pending statistics; it does not run the game. Production, public networking, native sessions and actual game results remain unvalidated. Python/SQLite remain provisional. Architecture traceability: DEC-0065, 0068, 0069, 0070–0074.

Next: implement a source-contract-driven native adapter in an explicitly configured local test environment; establish interoperability with a lawful test client before claiming native support. Do not replace the full game or its multimedia systems.
