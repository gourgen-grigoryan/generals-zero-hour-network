# R22 — GameSpy NATNeg v3 loopback rendezvous

Source basis: supplied GameSpy SDK `natneg/natneg.h` (magic), `nninternal.h` (packed header and payload layout), and `natneg.c` (`SendInitPackets`, `ProcessInitPacket`, `ProcessConnectPacket`). Independent Python implementation, no SDK source redistributed.

- Implements INIT parsing, INITACK serialization, and CONNECT endpoint response for two pre-authorized local participants in a started R17 match.
- Uses protocol version 3, 12-byte base header, 21-byte INITACK and 20-byte CONNECT. INIT uses the synthetic `gzh-lab` game identifier.
- Authorization is a trusted in-process fixture operation, requiring two distinct valid accounts in the same started match and their explicitly assigned loopback endpoints. No public registration API. Cookie expires after 60 seconds; room closure or session invalidation revokes access.
- The listener only binds loopback and replies to the authorized requesting endpoint. It never forwards packets or contacts arbitrary endpoints. A single socket per client emulates the three negotiation port types; after both complete INIT, a retry obtains the peer endpoint.
- This is not a full native NATNeg server. Multiple real NAT negotiation endpoints, game socket mode, ERT, CONNECT_ACK, CONNECT_PING, REPORT, NAT detection, external NAT traversal, relay fallback and real Zero Hour acceptance are not implemented. Do not expose this fixture publicly.

Run the development tests from `src/server` with previous increments present: `python3 -m unittest -v test_natneg_wire_lab`. The tests exercise the real loopback UDP listener, malformed or unapproved requests, membership and expiry. No external network is needed. The fixture is not enabled by the R17 entry point.
