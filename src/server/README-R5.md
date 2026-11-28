# GZH Server R5 — Custom Match and QuickMatch foundation

Development-only, additive increment. Run `python3 matches.py` (loopback port 18084); uses the R3 accounts and R4 rooms services. `python3 -m unittest -v` runs the available local tests.

Source research: EA Original `GeneralsMD/Code/GameEngine/Source/GameNetwork/GameSpy/Thread/PeerThread.cpp` staging room and `PEERREQUEST_STARTGAME` flow; `GeneralsMD/Code/GameEngine/Source/GameClient/GUI/GUICallbacks/Menus/WOLQuickMatchMenu.cpp` team size and map selection; `GeneralsMD/Code/GameEngine/Include/Common/QuickmatchPreferences.h` preferences. Independent server-side code; no third-party project code copied. These references inform concepts, not an assertion of protocol compatibility.

Authenticated development HTTP endpoints (R3 bearer session):
- Existing R4 room, readiness and chat routes remain available.
- `POST /v1/rooms/{id}/start` with `{"map":"Map name"}`: host only, at least two players, all ready, one start. Returns a local match identifier and roster, not an actual game launch.
- `POST /v1/quickmatch/join` with `{"team_size":2,"map":"Map name"}`: FIFO match for exact team size and map, 1v1 through 4v4, deterministic teams, one active queue or room per player.
- `GET /v1/quickmatch/status`, `POST /v1/quickmatch/cancel`: status/cancel pending queue. Matched staging room is left via existing leave route.

Prototype choices: exact map match, 120-second pending queue lifetime, no host migration, all players explicitly ready, no late joins to matched/started rooms. QuickMatch is unranked only; no MMR, map catalogue validation, parties, region/latency matching, result processing, session-expiry room cleanup, NAT or game transport yet. Room/queue state is in memory, a player departure closes fixed QuickMatch or started rooms. The start record is coordination only. No native GameSpy Peer or QuickMatch wire compatibility claimed. R2 GP lab remains separate. Keep loopback-only.
