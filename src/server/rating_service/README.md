# GZH Competitive Rating & MMR Foundation (Migration 007)

Development only. Base implementation commit: `49b9819`. Requires applied migration 006. No changes to existing service processes or migrations 001–006. PostgreSQL is the authoritative database; player and match UUIDs remain unchanged.

## Data contract

Six tables: `competitive.rating_policies`, `seasons`, `rating_pools`, `player_ratings`, `rating_ledger`, `military_rank_definitions`. A pool identifies mode, season, optional team size and policy version. Shared-format versus separate-format pools are not decided. No Custom rating pool. No initial policy, season, rank or player ratings are seeded. Calibration counters are storage only. Ledger references a real participant and supports one application per match/player/pool, plus linked correction records. A trigger checks approved policy, open season, mode, match completion, verified flag, result and applicable format on an application. This is defense in depth, not proof of gameplay or an authorized adjudication mechanism. Correction application, replay of subsequent ratings, concurrency locking, atomic rating+ledger+outbox writes, season transitions and calibration logic are future work. No application role can write or read this schema by design. The owner/administrator is trusted; the schema is not an immutable store against privileged SQL administrators.

The ranked-only view excludes Normal, Custom, uncalibrated players and draft seasons/policies; no role receives SELECT access in this migration. Future API must enforce privacy, eligibility, integrity and data freshness. Do not expose identifiable Normal MMR through any analytics/Plus/Discord view or derived proxy. Preserve pre/post MMR, algorithm policy and correction links for GZH-ANL-001. Do not publish artificial ratings.

## Unapproved offline preview

`preview.py` calculates an illustrative team-average Elo delta for two equally sized teams of 1–4, K=32 by default, scale=400, with a shared per-player delta. It is not the production algorithm; no persistence, initial-rating policy, rating floor, uncertainty model, calibration, team balancing, decay or eligibility computation. No API or worker imports it. Normal FIFO remains unchanged and Ranked remains locked. Team skill pooling, K, initial MMR, calibration, military rank thresholds, season dates and rollback policy require approval. The preview's input bounds are only numerical guards.

## Local deployment

From `~/gzh-alpha1`: `bash rating_service/deploy-local.sh`. The script runs six offline unittest methods, applies checksum-protected migration 007 in a transaction via local PostgreSQL, then checks migration record, six tables, empty rating state, no lobby schema access and empty ranked view. No synthetic accounts/matches are created. No packages installed, no ports opened, no running services restarted. The verifier is for the foundation only (before future migrations/activation); it will deliberately fail if official ratings already exist. SQL execution on actual PostgreSQL must be confirmed by the operator. Do not edit an applied migration; use an additive migration for corrections.

## Gates for activation

Trusted real match start/end, result adjudication and provenance, approved competitive policy, verification/eligibility, security review, atomic idempotent rating writer, outbox synchronization and correction processing. Ranked requirements from GZH-ANL-001 remain unchanged. Native client integration remains blocked under the approved scope, no full engine build. No MMR updates or ranked activation in 007.
