# GZH-MATCH-002 — Registration and Unverified Evidence Intake

| Field | Value |
|---|---|
| Version | 0.1.0 |
| Status | Development increment 01 deployed and validated; Git integration pending |
| Baseline | `28b9143465122c7cb5afd3dc12c5330813f70709` |
| Traceability | GZH-DEC-0023–0024, 0045–0049, 0053–0059, 0071, 0075–0081; GZH-MATCH-001 |

## Scope and constraints

TASK 029 increment 01 reuses the existing localhost Lobby service, Identity actor and PostgreSQL match UUID. Custom Normal registration is the only new enabled origin. Ranked remains fail-closed; no historical FIFO assignment is reclassified. The shared registration schema is designed for future origins, not an implemented Ranked path. No real game launch, trusted start/end, replay upload, authoritative result, eligibility or rating writer. Existing migration 001–008 files and legacy API contracts are preserved. No native build or paid infrastructure.

## Storage and transaction contract

Migration 009 adds four tables: registrations (request identity, roster and ruleset JSON snapshots, expiry/closure), active_players (unique player reservation), readiness (participant-bound acceptance), evidence_payloads (immutable payload attached to an observation). Snapshots are embedded rather than split into six tables. Match, participants, evidence context, registration, reservations and outbox are written atomically under existing Lobby advisory lock (20261128,4). Snapshot serialization v1 uses Python sorted keys, compact separators, ASCII escaping and SHA-256; this is a local contract, not a replay format or cross-language interoperability proof. No UPDATE/DELETE grants for snapshots, readiness or observations. Lobby gains only required SELECT/INSERT access to contexts/observations, not replay artifacts/review requests. Existing owner/admin maintenance remains possible. Direct database role is trusted service boundary, not per-player database authentication.

Registration uses an authenticated host, current open room and server membership, catalog map/version, and 2–8 humans. UUID sorted order is a provisional registration order, not actual game seat order. No chosen armies, AI slots, teams, game options, game build integrity or roster consent beyond readiness; this is explicitly not a complete gameplay ruleset. Full AI/FFA/uneven/team settings remain open and are not disallowed by product policy. Each player is reserved across new registrations and legacy matchmaking. Existing room leave is allowed; the frozen roster does not change when room membership changes. New room create/join and legacy queue join are blocked for active registrants. Existing shared lock serializes the service; no claim of multi-service concurrency safety beyond this boundary. No deployment until approved.

## API

All new routes are POST JSON, existing 4096-byte HTTP body limit and Identity bearer validation. Actor is derived by the existing service; client supplies no actor field. Old routes remain unchanged except active registration guards and maintenance.

| Route under /v1/matches | Exact request fields |
|---|---|
| register | request_id, room_id, map_id, version_id (UUIDs) |
| registration | match_id |
| readiness | match_id |
| observations | match_id, source_event_id, kind, payload |
| cancel | match_id |

Registration returns 201 or identical request retry 200; changed same request ID is 409. Readiness/status require participant membership. Only registering host can cancel. Observation kind is start_claim/end_claim/result_claim; payload is exactly {"claim_sha256":"<64 lower-case hexadecimal characters>"}. It is an opaque unverified digest claim, not actual gameplay or result content. All participants must accept first. Retry same event/kind/payload returns same observation ID (even after closure); changed retry returns 409. New claim after expiry/cancellation is rejected. Per-player per-registration cap of 16 observations is a provisional development bound, not a final game policy. No secrets or raw telemetry in outbox. No trusted match status transition; closure may cancel a created/pending registration match, but never sets start/end, integrity or participant result. Registration lease is 10 minutes from creation, not match runtime. Expiry is opportunistic on successful authenticated requests (failed transaction rolls back maintenance); no scheduler. No real matches should use this lease as gameplay duration. Future lifecycle needs actual launch/end source and separate runtime policy.

## Acceptance gates

1. Verify pinned source, manifest, staged diff, Python compilation and shell syntax.
2. Scratch PostgreSQL schema-only clone plus migration history; validate migration 009 initial apply/reapply/wrong checksum, runtime grants, real service dispatch under restricted DB role, registration retries, authorization, readiness, claim retries, busy guard, cancellation/expiry and unchanged official results. No live data copied. Fixtures are scratch only. No HTTP bearer/session or native test implied by direct dispatch.
3. Review scratch output and cleanup; separate live backup, deployment authorization and service upgrade procedure (including all modules, health and rollback). Do not run old migration 008 verification after 009 because intended Lobby access changes; use verify-009.sql. Actual HTTP Identity integration, legacy regression and service deployment validation remain required before runtime acceptance. No production approval.
4. Update handover with evidence, commit/push/PR review/approval/merge and verify local/remote HEAD.

## Development runtime evidence

Migration 009 and the updated Lobby Service were deployed on
GZH-DEV-01 after isolated PostgreSQL validation and verified
database/service backups.

Validation exit codes:

- Isolated PostgreSQL and service dispatch: 0.
- Pre-deployment backup and audit: 0.
- Development deployment: 0.
- Authenticated HTTP integration: 0.
- Database post-validation: 0.

The HTTP test used three synthetic development accounts and
one cancelled, unverified Normal Custom Match registration.
Two readiness records and one unverified observation were
confirmed in PostgreSQL. Reservations were released, the room
was closed and no official result or rating was written.

This is development acceptance of the registration and claim
intake increment only. It does not establish native gameplay,
complete ruleset coverage, trusted evidence, replay capture,
Ranked readiness or production readiness.

See GZH-PROJECT-HANDOVER.md for the complete evidence summary,
remaining blockers and integration status.
