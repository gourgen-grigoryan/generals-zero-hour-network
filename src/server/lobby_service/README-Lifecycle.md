# GZH Match Lifecycle & Result Intake — Migration 006

Development only. Depends on deployed migrations 001–005 and the existing first-party Identity/Lobby APIs. No new listener, service role, database or native game changes. All routes are loopback-only and require the existing GZH session. The shared lobby advisory lock serializes changes with queue maintenance and cancellation.

## Contract

All requests are POST JSON with the existing Bearer token and `match_id` UUID. Only participants may inspect the assignment. Accept/report require an active reservation, unexpired assignment and `created` match state. `/v1/matches/status` remains readable by participants after cancellation. `/v1/matches/accept` records one acceptance per participant, idempotently. `/v1/matches/report` requires every participant to have accepted; `claimed_winner_team` is 0 (draw), 1 or 2; optional `claimed_replay_sha256` is a lowercase 64-digit SHA-256 claim, not a validated file. A matching retry is idempotent; changing an existing claim is rejected. There is no replay upload, correction or adjudication API in this increment. Reports are restricted to this development assignment workflow; they are not a production ingestion contract. Do not submit real game credentials or sensitive evidence.

Readiness and report receipt are independent of the authoritative match status. All acceptance does not launch a game or establish that it started. Conflicting reports produce `claims_conflict`; unanimous reports produce `claims_agree_unverified`, not a verified result. Official match integrity remains pending, actual start/end and participant results remain unset. Existing expiry/cancellation releases reservations; the 120-second assignment deadline from migration 005 is unchanged and is not a real match runtime deadline. The existing outbox preserves acceptance, claim receipt, review-required and cancellation events transactionally; workers are not deployed. No MMR, public analytics or Ranked eligibility writes. Claims remain separate from future validated result revisions. No fake start/finish, no replay parsing or anti-cheat validation.

## Deployment and acceptance

Transfer the updated files and migration to the existing development VM. Run `bash lobby_service/deploy-lifecycle.sh && python3 lobby_service/smoke-lifecycle.py` in `~/gzh-alpha1`. The deployment checks migration history/checksum, restarts only gzh-lobby and checks new table access. Smoke tests two isolated assignments with three synthetic accounts, checks participant isolation, idempotence, contradictory and unanimous claims, cancellation and lack of official result mutations. It leaves synthetic accounts, catalog and cancelled matches with unverified reports in development. Do not promote these rows to production.

## Next gates

Supported Native Online integration remains blocked under the approved limited-build scope. A trusted game-start/end evidence source, result adjudication and versioned correction policy, actual replay artifacts/provenance and post-match parsing must be implemented before publishing verified results. Preserve the common UUIDs and Dotabuff-style analytics/Plus requirements in GZH-ANL-001. Ranked remains locked. No full engine rebuild, no client executable changes, no new external hosting.
