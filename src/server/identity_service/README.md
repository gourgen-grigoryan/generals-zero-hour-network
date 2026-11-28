# GZH Central Identity — development foundation

Builds on deployed migration 001 (commit b424c2d); does not edit it. Migration 002 adds Argon2id credential hashes and SHA-256 digests of random 256-bit session tokens, with eight-hour expiry and revocation. Registration inserts account, player, nickname history, credentials and an outbox event atomically. Existing UUIDs remain authoritative; no SQLite import. The event payload contains only a player UUID, no email or credentials.

## Deployment

Copy `identity_service/` and `database/migrations/002_identity.sql` into the existing `~/gzh-alpha1` layout. Run `bash identity_service/deploy-local.sh` as the development operator. Requires existing PostgreSQL 16 cluster and migration 001, Ubuntu package access, sudo and curl. Uses Ubuntu python3-psycopg2 and python3-argon2, a dedicated `gzh_identity` OS/DB role, default local peer authentication, and a root-owned systemd deployment. No database password is stored and no network configuration is changed. Existing R26 and bootstrap services are not restarted. Runtime listens on 127.0.0.1:18096 only. Deployment health checks database access but does not prove successful account creation or native login.

## API (development only)

All JSON requests and responses are local to the machine or an explicitly authenticated SSH tunnel. Do not enter real passwords or forward the port publicly; production TLS and abuse controls are not implemented.

- GET `/health`: database connectivity and schema access.
- POST `/v1/accounts`: JSON `email`, `nickname`, `password`; nickname 3–32 ASCII letters/digits/underscore/dot/hyphen, password 12–128 characters. Returns player UUID and nickname. No automatic login.
- POST `/v1/sessions`: JSON `email`, `password`; returns opaque bearer token on successful authentication.
- GET `/v1/me`: `Authorization: Bearer <token>`; returns player identity and email verification status.
- POST `/v1/logout`: same bearer header; revokes the session.

The service uses a single local worker and a coarse in-memory throttle of 20 login/registration requests per minute. The runtime role does not own database objects, cannot modify match records or read the outbox, and cannot change account status. SQL parameters are bound through psycopg2. Session tokens are returned once and stored only as digests. No logging of API request bodies or headers. API clients must protect returned tokens.

## Scope and limitations

This is the new independent GZH identity service, not a GameSpy protocol adapter or a production identity provider. No third-party credentials, EA login routing, native game login, email/phone verification, recovery, persistent refresh, Discord OAuth, event delivery worker or production transport are implemented. Outbox event insertion is not live synchronization. Account registration and authentication must be validated on the target VM using synthetic accounts before integration; PostgreSQL and psycopg2 were not installed in the artifact build environment. Local rate limit is not suitable for internet exposure. The nickname rule and session lifetime are initial development choices, not final product policies.

Stop the API with `sudo systemctl stop gzh-identity.service`; do not drop the database or edit applied migrations to roll back. Follow-up migrations should be additive and checksum-tracked.
