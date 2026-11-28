# GZH Unified Database Foundation

Status: Product Owner approved PostgreSQL on 2026-11-28; initial development implementation.
Requirements: GZH-DEC-0023, 0024, 0030, 0031, 0064. This records the engine selection without assigning an unverified decision number or modifying the canonical register. No production authorization.

## Deployment

Ubuntu 24.04, PostgreSQL 16 or newer, `gzh_network_dev`, local access only (default port 5432), UTC. Run `bash database/deploy-local.sh` as the development SSH user. Sudo is required. The script installs the Ubuntu PostgreSQL package if no cluster exists, starts the PostgreSQL service, checks local listeners, creates a dedicated non-login owner and database, removes PUBLIC database access, and applies a checksum-tracked transaction. It does not change pg_hba.conf, open ports, create an application login, copy SQLite data, or modify running GZH services. If the existing PostgreSQL instance is unexpected, stop and investigate rather than overwrite it. A fresh Ubuntu default cluster is assumed; customized multi-cluster configurations are not supported by this installer. No cloud services are used.

## Implemented storage

- `identity`: independent account and permanent player UUID, nickname history and external identifier mapping (no external tokens, no credentials). Legacy profile mapping is an adapter concern; Discord account linking remains subject to its own approval.
- `game`: 12 canonical armies; Random is a selection flag, not a thirteenth army. Version and map catalogs await verified data.
- `matches`: match identity, mode, integrity state, time, human player slots (1–8), selected/actual army, outcome. No match results or MMR are fabricated. Complete lifecycle and finalization rules belong to the application layer.
- `integration`: versioned outbox events and per-consumer receipts. Future service writes must create outbox events in the same transaction as domain changes. Consumers must be idempotent and recoverable. No publisher or synchronization worker is implemented yet. Do not include secrets or personal contact information in event payloads.
- `gzh_meta`: immutable numbered migration history and SHA-256 checksums. Add a new migration rather than editing an applied one.

## Expansion and security

PostgreSQL is the authoritative store. Access from the game, website, analytics, Discord and future Plus components goes through authorized services, not a shared superuser credential. Additional migrations will introduce scoped login roles, authentication credentials/session lifecycle, nickname-change transactions, lobbies, rating history, replay metadata, telemetry, analytics, finance and entitlement records. Discord is optional; Plus requires legal approval and cannot confer competitive advantage. Replay binaries can later live in object storage; Redis is optional live state, not the durable source of truth. Keep development and production data separate. Production requires backup/restore, privacy, monitoring, capacity and security validation.

## Boundaries

Initial migration only; no authentication protocol, account registration endpoint, MMR, live service synchronization or production data. Existing SQLite fixtures remain untouched. The one-account/one-player model, schema names, local DB name and initial catalog keys are implementation defaults subject to change control. No PostgreSQL runtime was available in the packaging environment; deployment output is needed to establish SQL execution on the VM. Existing Bootstrap and R26 processes remain independent until application integration is implemented.
