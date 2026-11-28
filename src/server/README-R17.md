# R17 — Persistent unified development runtime

Run `python3 run_gzh_r17.py` from `src/server` (Python 3.10+). The default HTTP listener is 127.0.0.1:18090 and the existing lab UDP listener remains loopback-only. The default SQLite file is `~/.local/share/gzh-dev/r17.sqlite3`; `--database` and `--port` are optional. R17 uses a new default database rather than modifying the R11 default. Accounts, friendships and recorded match metadata persist; in-memory rooms, queues and transport sessions do not survive restart.

This entry point attaches the existing R13 Peer, R14 browser, R15 connection and R16 statistics handlers to the R11 shared domain objects. It does not create a second room store, new HTTP routes or a native wire endpoint. R12 synthetic GP runs separately in its existing temporary lab; it is not enabled on the persistent database. Health explicitly reports native compatibility and verified statistics as false. Keep this runtime private and use synthetic development accounts only.

EA/GameSpy-first traceability: R11–R16 source references remain applicable. The EA client call sites establish the required service operations, not a complete retail wire contract. Real 1.04 login, Peer, QR2, NAT negotiation and statistics interoperability are still outstanding; do not claim native online availability or deploy publicly. Next technical increment should address a concrete native protocol contract rather than add another HTTP operation adapter. No prior files or game binaries are changed. Python/SQLite remain provisional.

Focused test: `python3 -m unittest -v test_run_gzh_r17` exercises shared room/browser state, private statistics and account persistence across restart. Passed in the build environment; no retail client or remote deployment was tested.
