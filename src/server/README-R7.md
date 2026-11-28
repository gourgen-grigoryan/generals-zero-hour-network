# R7 — Match Transport Lab

Independent server increment following R6. EA Original `GeneralsMD/Code/GameEngine/Source/GameNetwork/NAT.cpp` separates peer connection negotiation from transport; `Transport.cpp` manages UDP sending and receiving. R7 follows that separation, without copying or claiming compatibility with the original wire protocol.

Run from `src/server`: `python3 transport_lab.py` (HTTP localhost port 18086; ephemeral UDP loopback port). This includes the R3–R6 account, room and matchmaking API on the same HTTP listener, not the separate GP lab. Use a started room and an authenticated account session to obtain a short-lived match transport ticket. Local synthetic UDP peers register their own socket; data is confined to other registered participants in the same active match. No arbitrary target address, no external binding. Tickets are replaced on reissue and expire after 120 seconds; room closure revokes routing. Payloads and per-peer rates are bounded, duplicate sequences rejected. This is a local functional prototype, not a security-reviewed production transport. No production credentials or public deployment.

Native GameSpy NAT negotiation, real P2P, external relay, original game packet compatibility, session renewal and integration with the original client remain unimplemented. R7 does not change previous components or the installed game. No game simulation or match result validation is provided. The local lab frame is a GZH-specific format, not an EA specification.

Tests: `python3 -m unittest -v` from a directory containing R1–R7 files. Existing R1–R6 remain intact.
