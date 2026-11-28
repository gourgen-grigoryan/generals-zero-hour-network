# GZH Authenticated Online Lobby — Development

Based on the evidenced main checkpoint `cc88c22`. Additive migration 004, preserving migrations 001–003. This is a first-party HTTP JSON service, not a native GameSpy Peer implementation or a replacement for the approved native integration work. No new account store. No external endpoints or retail client changes.

## Deployment

From `~/gzh-alpha1`, after copying `lobby_service/` and `database/migrations/004_lobby.sql`, run `bash lobby_service/deploy-local.sh`. Uses the existing PostgreSQL 16 database and existing identity service, with a separate OS/DB peer-authenticated `gzh_lobby` role. Binds only to 127.0.0.1:18097. Re-running with unchanged migration checksum is supported. The service runs under systemd. It does not restart or alter the Identity service. `python3 lobby_service/smoke.py` is a single optional integrated functional check, not a native test; it leaves two development accounts, a closed room, chat message, and outbox records. Never use real passwords here.

## API contract

Except GET /health, all routes require the bearer token issued by the existing GZH Identity API. The service validates it through its fixed local /v1/me endpoint on every request, derives player UUID there, and never accepts a client-supplied actor identity. No password or token stored by Lobby. JSON POST bodies, max 4096 bytes.

| Method | Path | Body / behavior |
| --- | --- | --- |
| GET | /health | DB connectivity, no auth |
| POST | /v1/presence | `{}`; refresh 120-second presence lease |
| GET | /v1/players | active players, up to 1000 |
| GET | /v1/rooms | open rooms and member counts, up to 1000 |
| POST | /v1/rooms | `{"name":"Room","capacity":8}`; host joins |
| POST | /v1/rooms/join | `{"room_id":"UUID"}`; idempotent join of same room |
| POST | /v1/rooms/leave | `{}`; transfer host or close empty room |
| GET | /v1/chat | latest 50 global messages |
| POST | /v1/chat | `{"message":"Hello"}`; 1–512 characters |

All successful authenticated requests refresh presence. Clients should heartbeat about every 30 seconds. A player may belong to one staging room at a time. Concurrent rooms are allowed. Capacity 2–8 per room, not globally. Expired memberships are reaped on the next successful authenticated request; the oldest remaining member becomes host. Presence can remain visible for up to 120 seconds after logout/revocation (or until reaped); it is a player lease, not a session registry. Room history and chat persist. Room and chat events are written transactionally to the existing outbox; chat text and secrets are not included in event payloads. No event consumers deployed. Global serialization and single-process HTTP are deliberate local development simplifications, not a production performance claim.

## Limitations and open decisions

No authenticated native client/Peer integration, game start/transport, matchmaking, private chat, room chat, moderation, content retention rules, push notifications, pagination beyond the development limits, TLS/public access, distributed rate limits, or production load testing. Chat retention, presence lease, host transfer, single-room membership and 1-second chat throttle are proposed development defaults, not final product decisions. Native client integration remains blocked by the missing compatible engine build baseline; full engine build remains suspended. Never redirect legacy authentication traffic or submit real credentials to this dev service. Existing identity authorization is checked at request start; it does not provide atomic revocation with lobby writes. The implementation requires a successful real PostgreSQL migration and integrated smoke test before functional acceptance. No PostgreSQL runtime was available during packaging.
