# GZH Server R20 — QR2 selected server-key wire fixture

Independent implementation based on the supplied SDK `src/GameSpy/qr2/qr2.c` (query parsing, packet header, selected server-key response), `qr2.h` (magic), and `qr2regkeys.h` (reserved keys). No SDK code copied.

Extends R19's synthetic Peer staging room with a loopback-only UDP metadata query endpoint. Reads hostname, mapname, numplayers and maxplayers from existing R14/R17 state. Unknown map values are empty. No separate game registry. Only explicit selected server keys are accepted; other packet types, player/team queries, unknown keys, split extensions and absent rooms are ignored. All listeners bind to 127.0.0.1. Temporary database and synthetic identities only.

Run from `src/server`: `python3 qr2_wire_lab.py`. This replaces the standalone R19 fixture entry point, not the persistent R17 HTTP runtime. Defaults: TCP 18091 and UDP 18092. Do not expose these fixtures publicly or use real accounts.

Limitations: this is a direct query fixture, not a complete QR2 master server or Server Browser implementation. Heartbeats, master registration, query challenge, encrypted server list, native authentication and actual Zero Hour compatibility remain unimplemented/unverified. No changes to previous files or canonical repository made by this package.

Local tests: `python3 -m unittest -q test_qr2_wire_lab test_peer_wire_lab test_chat_wire_lab` — 9/9 passed (3 new, 6 previous). No Ubuntu or actual game-client test performed for R20.
