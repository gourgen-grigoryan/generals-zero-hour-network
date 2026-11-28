# GZH native identity integration foundation

Development only. This is a first-party C++ client library for the existing GZH Identity API, not an executable patch, GameSpy wire implementation, or replacement legacy authentication service. It sends only explicitly supplied GZH-owned credentials to the fixed local API via loopback; use the SSH forward only in the trusted local development environment. Production requires an authenticated HTTPS transport and a reviewed first-party integration point. No existing EA/GameSpy credentials, external hostname redirection, binary hooks, or fabricated login results are used.

## Database and API

Migration 003 adds `identity.native_profiles` with a positive signed 32-bit integer primary key and unique canonical player UUID foreign key. It backfills existing players and assigns IDs to future players in the same transaction as player creation. UUID remains authoritative. The API returns `native_profile_id` alongside `player_id` and `nickname` from `/v1/accounts`, `/v1/sessions`, and `/v1/me`. Existing routes, password hashes, sessions, and outbox semantics are preserved. The deployment restarts only Identity API; additive migration remains if runtime is rolled back.

## C++ library

Requires CMake >=3.20, C++14, libcurl and json-c with CMake package config. `cmake -S . -B build` followed by `cmake --build build` builds the library. Windows builds need compatible architecture-specific dependencies (e.g. a configured vcpkg toolchain). No dependency install or game rebuild is performed by this package. `IdentityClient` supports first-party registration, login, profile lookup and logout. It keeps the bearer token in process memory, not disk. It is synchronous, non-copyable and intended for a single application-owned worker thread; no concurrent use. Caller must present explicit GZH account UI and never log password/token data. For trusted Windows development only, the API is reachable through `ssh -N -L 127.0.0.1:18096:127.0.0.1:18096 gzh-dev-01`; this is not needed to deploy the server. No retail client endpoint is altered.

## Native boundary

EA source archive: GeneralsMD/Code/GameEngine/Source/GameNetwork/GameSpy/Thread/BuddyThread.cpp (connectCallback, lines 530–550) transitions from authenticated buddy connection to a Peer login. GeneralsMD/Code/GameEngine/Source/GameClient/GUI/GUICallbacks/Menus/WOLLoginMenu.cpp (lines 804–837) consumes the successful Peer login and player profile. A stable numeric ID is necessary but not sufficient. The original binary has not been linked to this adapter. An authorized client-side integration point and authenticated Peer/Lobby implementation remain required; do not mark the original UI logged in before a real lobby session is established. No full engine build is included.

## Verification

Python compilation, Bash syntax and Linux C++ static library compilation passed. Windows build, PostgreSQL execution of migration 003, real client API exchange and native lobby integration are not verified by this package.
