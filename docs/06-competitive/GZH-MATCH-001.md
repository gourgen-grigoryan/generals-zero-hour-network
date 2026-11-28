# GZH-MATCH-001 — Match Evidence Foundation

| Field | Value |
|---|---|
| Version | 0.1.0 |
| Status | Development evidence foundation deployed and validated; Git integration pending |
| Baseline | `eeeaa8ab2928c3ada12be4e807a27c827ec2a53a` (PR #8 merged) |
| Traceability | GZH-DEC-0075–0081, GZH-MM-001 §§8–9, 15, GZH-ANL-001, AGENTS.md |

## Scope

Migration 008 introduces an empty, access-restricted evidence foundation. It does not alter applied migrations 001–007, existing matches, results, accounts, ratings, services, or native game files. It creates no listener, worker, runtime writer, seed data, trusted source, verified result, replay upload or replay parser. Ranked remains locked. A separate approved integration must establish real gameplay provenance before any official finalization. This checkpoint is not a complete Trusted Match Result Processing service.

## Data contract

- `match_evidence.contexts`: one row per existing match UUID; explicit origin (`custom_lobby` or `quickmatch`), product mode (`normal` or `ranked`), room or assignment reference, ruleset and roster digests. QuickMatch references its own assignment; Custom references a room and has no assignment reference. Digests are not stored snapshots or proof of their contents. Canonical serialization, actual roster freeze and ruleset validation are future work. No historical backfill or storage-mode remapping. A context must not be interpreted as permission to launch or rate.
- `observations`: participant-bound start/end/result claims; source event UUID and payload digest, received timestamp. Uniqueness scopes event IDs to match/player; a future ingestion service must compare payloads on retry and reject conflicting retries. A digest is not an authenticated payload or proof of gameplay; no raw payload storage yet.
- `replay_artifacts`: participant-bound metadata for a future uploaded artifact; digest, positive byte count and opaque storage UUID. No actual bytes are stored or verified by this schema. A future authorized storage service must verify content and size, enforce limits and retention, quarantine/parse offline and bind provenance. Physical deduplication and replay format support remain open.
- `review_requests`: sequential per-match request revisions, predecessor link, reason code and server receipt timestamp. These are requests, not adjudications or official result revisions. No verified-state writer. Future adjudication must persist policy/evidence lineage and authoritative revisions atomically with outbox and official result projection; no rating based on a hash or agreement alone.

## Integrity and authorization

New schema owned by the existing migration owner, no PUBLIC or application-role grants. Existing Lobby and Identity cannot use it. Origin/product-mode combinations and references are constrained; additional cross-table mode guard checks existing match mode and rejects Custom contexts on assigned matches. Existing legacy modes remain untouched. Application-level authorization, immutable snapshots and insert-only roles are not delivered; owner/admin remains capable of maintenance. Foreign keys do not establish that a game actually happened. No changes to existing runtime grants or rating guards. Migration 006 assignment-bound acceptance and 007 format-pool restriction remain future integration work. Normal Custom and Ranked QuickMatch classification must be set by trusted server logic, never supplied as authoritative by clients. Record Stats, AI/FFA/uneven formats, eligibility, corrections, and rating periods remain subject to approval.

## Validation and rollout

1. Stage only against pinned clean Git baseline; review complete diff. No auto commit, push or deploy.
2. Run migration and checks in a temporary isolated PostgreSQL database derived from the development schema and migration-history rows only; no account, match or gameplay data copied. Run again with same checksum; mismatched checksum must fail. Constraint fixtures are rolled back and never enter development gameplay data. Verify no new access or official rating data. Scratch test is not native gameplay acceptance.
3. Review results and authorize deployment separately. Apply only on existing development database after verifying migration history, checksums and backup/recovery policy. Verify empty schema and unchanged official rating state. No service restart needed for this foundation. Do not deploy until scratch checks pass.
4. Update Handover with actual evidence; commit, push, PR review, Product Owner merge approval, merge commit, fast-forward main and verify local/remote SHA. Do not claim completed deployment before evidence.

## Next gate

Define a supported real match start/end and replay capture contract, general readiness and claim ingestion across both origins, authenticated evidence submission and bounded replay storage; then adjudication, immutable authoritative revisions, outbox, and later approved Glicko-2 writer. Native integration is still blocked at the last evidenced checkpoint. No synthetic gameplay acceptance, full engine build, paid hosting or unrelated dashboards.

## Development deployment evidence

Migration 008 was deployed on GZH-DEV-01 after isolated
PostgreSQL validation, scratch database cleanup, and backup
integrity verification. Deployment and verification exit code: 0.
PostgreSQL 16.15. Migrations 001-008 applied.

No trusted gameplay, replay upload, official result adjudication,
or live rating calculation is accepted by this checkpoint.
See the canonical GZH-PROJECT-HANDOVER.md for evidence and
remaining integration gates.
