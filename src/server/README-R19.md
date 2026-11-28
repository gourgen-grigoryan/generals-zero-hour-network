# GZH Server R19 — Peer Room Wire Foundation

Extends R18's loopback plaintext Chat fixture with a staging channel backed by R17's existing PeerLobby/Matches state. No new independent room store and no changes to earlier source files.

Reference: supplied `GZH-GameSpy-SDK-Source.zip`, `src/GameSpy/Peer/peerRooms.c` (room departure and lifecycle), `src/GameSpy/Chat/chatMain.c` (LIST, JOIN, PART, PRIVMSG, NAMES, MODE, TOPIC), and `src/GameSpy/Chat/chatHandlers.c` (reply dispatch). The implementation is independent; it does not copy SDK code.

- Group and staging channel join/part, names, list, read-only mode/topic and room messages.
- First staging join creates a two-player room in the existing backend; second joins it. Host departure closes it and notifies remaining members.
- Synthetic identities, fixed fixture channel names, mutually exclusive group/staging membership, temporary database, localhost only. No HTTP listener is started by this entry point.
- Plaintext subset only; no real account authentication, CRYPT, native Peer channel naming, room keys, native readiness/start-game or Zero Hour connectivity. Do not expose publicly or supply real credentials.

Run from `src/server` with Python 3: `python3 peer_wire_lab.py` (alternative to R18 listener, not simultaneous on same port). Default 127.0.0.1:18091.

Local development tests: `python3 -m unittest -v test_peer_wire_lab test_chat_wire_lab` — 6/6 passed (2 new, 4 existing). No real game client or Ubuntu deployment tested for R19.
