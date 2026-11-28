# R15 — Local match connection lifecycle

Development increment on R14; no previous files modified. Requires R1–R14.

EA reference: GeneralsMD/Code/GameEngine/Source/GameNetwork/NAT.cpp, NAT::update and NAT::connectionUpdate distinguish establishing connections from transferring transport to the network. R15 preserves that separation as a local server operation, not a reproduction of the native peer negotiation protocol.

`python3 network_runtime_lab.py` runs the existing browser/GP fixture plus a local connection-state adapter. The runtime uses a temporary fixture database; all network endpoints remain loopback. No actual retail client or external addresses are supported.

Authenticated match members can prepare their own existing R7 transport ticket, query the roster's waiting/prepared/connected states, or cancel their own ticket. Started matches only. Status never contains transport tickets or socket addresses. Existing room lifecycle invalidates tickets when the match closes. `all_connected` means all participants registered with the local relay, not a verified P2P connection or a game start.

Native NAT negotiation, direct P2P, public relay, retail game connectivity and production authentication remain unimplemented. Existing R7 wire format is unchanged. The HTTP adapter is not an EA/GameSpy wire endpoint. No third-party services, public deployment or client changes.
