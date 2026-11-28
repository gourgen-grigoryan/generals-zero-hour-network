# GZH Matchmaking Foundation — Migration 005

Development increment based on `c5b9763` lobby and `9d18312` analytics documentation. Additive, checksum-recorded migration; preserves UUIDs and all prior migrations. The existing authenticated lobby process on localhost:18097 is extended rather than creating another account store or port. Queue and room operations share the same PostgreSQL transaction advisory lock. The existing restricted lobby role is extended only for the required catalog, queue, assignment and match operations. No public listener or game executable change.

## Contract

All routes require a valid first-party Identity bearer session. `POST /v1/matchmaking/join` accepts `mode`, `team_size` (1–4), existing `map_id` and `version_id` UUIDs, and `army` (canonical army code or `random`). It renews a compatible queued request and matches the oldest eligible candidates in the identical pool. `GET /v1/matchmaking/state` reports only the caller's queue/assignment. `POST /v1/matchmaking/leave` with `{}` leaves the queue or cancels the whole pending assignment. Queue and assignment leases are 120 seconds; expiration maintenance occurs on authenticated lobby requests. A player cannot join a custom lobby room while queued or assigned, or enter the queue while in a room. Teams alternate by queue order. Existing Lobby routes are preserved.

When a pool fills, one transaction creates `matches.matches` (created/pending integrity), `matches.participants` (slot, team, selected army, Random; actual army and result remain NULL), assignment/reservations and `match.assigned` outbox event. Cancellation updates status to cancelled, releases reservations and emits `match.assignment_cancelled`. No game start, verified result, MMR change or analytics aggregation is implemented. A created assignment is not a played match. Future aggregates must exclude cancelled/unverified matches. Actual army remains unknown until a trusted match data source supplies it.

## Explicit development limitations

- Normal only, FIFO policy `dev-fifo-v1`; **not MMR pairing**. Ranked requests fail closed until verification, eligibility, calibration and rating policy are implemented. No final rating algorithm selected.
- Map/version catalogs must be registered by the operator; the smoke script creates isolated clearly marked development catalog entries. No authoritative retail map catalog is seeded here.
- Queue admission validates sessions, and candidate freshness uses presence/queue leases. Instant revocation of queued candidates between requests, acceptance handshake, disconnect recovery, party queue, automatic worker, map voting, game launch and transport are not implemented. Expiry is lazy. All assignments are development-only.
- Existing lobby HTTP server is local development infrastructure, not public production API. No actual GameSpy or retail authentication integration. Missing compatible engine libraries still block native integration under the approved scoped-build rule.
- Smoke leaves two synthetic accounts, a cancelled match and fixture catalog rows, not production data. No hidden Normal MMR is emitted. Statistics/Plus and Discord consumers remain future integrations under GZH-ANL-001 and approved decisions.

## Deployment

Copy `lobby_service/service.py`, `matchmaking.py`, `deploy-matchmaking.sh`, `smoke-matchmaking.py`, and migration 005 to the existing Ubuntu tree. Run `bash lobby_service/deploy-matchmaking.sh`, then `python3 lobby_service/smoke-matchmaking.py`. The smoke needs the development operator's existing sudo access to seed the catalog. Deployment restarts only `gzh-lobby.service`. Identity, database and bootstrap are not restarted. If application deployment fails after migration commit, migration remains applied; investigate the service before retrying. Do not modify an applied migration. No Git operations automated.
