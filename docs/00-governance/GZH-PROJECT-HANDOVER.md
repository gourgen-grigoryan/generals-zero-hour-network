# GZH Project Handover

- Checkpoint date: 2026-11-28
- Last evidenced implementation commit: `29087e8` on `main` (before this handover).
- Repository: `https://github.com/gourgen-grigoryan/generals-zero-hour-network`
- Windows workspace: `C:\Users\gourg\Documents\Generals Zero Hour Network`
- Development only; production release not authorized.
- Canonical charter, decision register and reconciliation ledger remain authoritative. This checkpoint supplements them; it does not replace their history. Read current HEAD and the canonical documents at the beginning of each new chat. Update this handover at substantive checkpoints and commit/push it. Do not assume chat memory is complete.

## Approved direction and scope

Preserve native Zero Hour 1.04 gameplay, original Online UI and EA/GameSpy behavioral contracts where feasible. Independent first-party service; existing game client first. No copying third-party server implementations. One global multiplayer environment; direct P2P and relay fallback; 1v1–4v4, 12 armies plus Random, Custom, Normal and Ranked, MMR (Normal hidden, Ranked visible), military ranks, calibration, competitive integrity, anti-cheat, mismatch handling. Preserve offline modes, audio and graphics. Unified website, account, profiles, social, professional Dotabuff-style statistics, replays and analytics. Official Discord community is optional for gameplay; bot and account-linking particulars remain proposals. Plus only after legal/payment review; no pay-to-win, free core Online, donation-supported, EUR 350 initial monthly production budget; no new paid infrastructure without authorization.

DEC-0021: independent hybrid authentication with persistent automatic login. DEC-0023/0024: unified identifiers and extensible synchronized database. DEC-0030: unified financial data integration. DEC-0065/0068/0069: original reference behavior and third-party research-only policy. DEC-0070–0074: existing client first, independent server, full engine build suspension, minimum necessary integration and original gameplay/multimedia preservation. Product Owner subsequently approved a narrow exception for client compilation/relink strictly needed for Native Online Integration; see `../21-decisions/GZH-DEC-NATIVE-ONLINE-SCOPE.md`. Full engine reconstruction remains suspended. Do not resume unrelated Miles/Bink/DirectX/rendering work. No credential interception, external account impersonation or fabricated authentication success.

## Development environment and evidence

- Ubuntu 24.04 VM `GZH-DEV-01`, SSH alias `gzh-dev-01`, management IP `192.168.240.10`. User `gzhdev`, workspace `~/gzh-alpha1`. Windows host address on management network `192.168.240.1`. Keep services local; no public ports. Do not store secrets in repo.
- R1–R26 lab runtime: commit `da76df3`. `python3 run_gzh_r26.py` reported HTTP 18090, GP 18081, Chat 18091, QR2 UDP 18092, NAT UDP 18093, Master 18094 and a dynamic UDP transport port, all loopback. Synthetic fixtures only; not retail authentication, real lobby, or real multiplayer. Runtime state needs checking only when necessary; foreground SSH sessions may have closed.
- Bootstrap: `562284b`, `src/server/bootstrap.py`; local TCP 18095 via SSH forward. Native Online Login UI opened in local development test after temporary Bootstrap configuration. This is not proof of login success. Restore temporary host/registry settings after testing; no authentication hostname changes.
- Database: `b424c2d`, PostgreSQL 16.15, `gzh_network_dev`, localhost, UTC database setting. Migration 001 committed, 12 armies seeded. PostgreSQL approved as primary database engine. Redis and object storage are later implementation choices; not yet deployed. SQLite lab accounts are not migrated.
- Identity: `ffbc0f5`, migration 002, `gzh-identity.service`, TCP 18096 localhost, restricted database role via Unix socket; Argon2id, sessions and outbox. User-observed API registration, login, UUID agreement and logout passed. Synchronization consumers, email/phone verification, production TLS, rate limiting policy and production security review remain open. Eight-hour session is a provisional development setting; persistent automatic login is not implemented.
- Native numeric profile mapping: `29087e8`, migration 003 and updated Identity API deployed. Backfill inserted one row, migration committed, health passed. Actual API mapping exchange after migration 003 not yet verified. `src/client/identity` C++14 adapter uses libcurl/json-c; standalone Linux build previously reported passed, Windows x86 not yet verified. Not linked to the game. No actual retail authentication or authenticated Peer lobby.

## Authoritative data and synchronization

PostgreSQL is the source of truth. Preserve account/player UUIDs and map native numeric profile IDs to UUIDs. Do not create duplicate account stores for Game, Website, Statistics, Discord, Plus or Finance. Use versioned additive migrations, constrained service roles, transactionally persisted outbox events and idempotent consumers. Statistics must separate match modes and preserve historical data. Exact telemetry availability, rating/calibration formula, Plus feature/pricing details and Discord integrations remain to be implemented/approved as appropriate.

## Immediate next work

1. Build the existing first-party Identity Adapter for Windows x86 only using `src/client/identity/build-win32.ps1`; not the game or engine. Record actual result; do not repeat already successful Linux/API tests.
2. Establish a supported, authorized source-level integration target with a legitimate buildable baseline and matching ABI. EA `GeneralsMD/Code/GameEngine/GameEngine.dsp` includes the Online translation units; `GeneralsMD/Code/RTS.dsp` links GameEngine static library and other dependencies. There is no independently loadable auth module evidenced by these project files. Prior core and shader build evidence is partial; no compatible complete GameEngine library or game link is evidenced. Do not expand scope to fix missing multimedia/engine libraries. Stop and report this blocker if a compatible baseline cannot be provided within scope.
3. Implement explicit first-party GZH authentication and authenticated Peer/Lobby session at the supported integration boundary. A successful HTTP identity response or synthetic GP reply alone does not satisfy native login. No retail binary patch or third-party credential redirection is part of this checkpoint.
4. Acceptance: native client uses a GZH-owned account, real authenticated Online Lobby opens, then chat and create/join functionality, then actual match. Keep the project focused; no additional unrelated fixture milestones. Alpha 1 is incomplete.

## Continuity protocol

When chat context is exhausted or a new chat starts, use this file plus current canonical decision register and HEAD. Confirm the last evidenced checkpoint from actual Git output; do not restart completed infrastructure, SDK audits or database migrations. If a blocker cannot be resolved within approved scope, state it explicitly rather than silently reopening suspended work. Keep sensitive credentials and private logs out of handover.
