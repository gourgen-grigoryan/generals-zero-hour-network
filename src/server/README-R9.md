# GZH Server R9 — Match Integrity Intake

Development-only extension of R8. It separates participant claims and complaints from independently verified outcomes. It does not detect cheats, implement GameSpy wire messages, or establish game-client trust. This is an independent GZH service, not a recreation of an EA anti-cheat protocol.

Run `python3 integrity.py --database /path/to/development.sqlite3` for the cumulative R3–R9 HTTP service on loopback port 18088. R2 GP lab remains separate. Stop previous development services before running this increment against the same database. Preserve existing databases; use a fresh development database for clean trials. Do not expose this service publicly.

- Authenticated match participants may POST `/v1/matches/{match_id}/report` with `winner` (0 draw, 1 team one, 2 team two) for competitive matches. One immutable claim per player; identical retries are idempotent.
- POST `/v1/matches/{match_id}/flag` with `reason`: mismatch, disconnect, suspected_cheating, result_dispute.
- GET `/v1/matches/{match_id}/integrity` returns aggregate claim state to participants only.
- Disagreement or flags require review. Unanimous claims remain unverified. No ratings, ranked eligibility, or sanctions change through intake. No custom outcome claims until authoritative teams are available.
- R9 disables the R8 fixture-only result finalizer for its own runtime; historical development results remain unchanged. Earlier entry points still exist and must not be used for competitive play.

The report schema and state machine are provisional GZH development choices. Independent adjudication, trusted game telemetry, actual anti-cheat, native GameSpy compatibility, and production deployment remain open. No existing source files are replaced.
