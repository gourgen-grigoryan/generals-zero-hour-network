# GZH Project Handover

- Checkpoint date: 2026-12-03
- Last evidenced implementation integration: `60ffff397d56da826f0b1621381503be6aa549cc` (TASK 029 Increment 01, PR #10, Migration 009); this update is documentation-only.
- Repository: `https://github.com/gourgen-grigoryan/generals-zero-hour-network`
- Windows workspace: `C:\Users\gourg\Documents\Generals Zero Hour Network`
- Development only; production release not authorized.
- Canonical charter, decision register and reconciliation ledger remain authoritative. This checkpoint supplements them; it does not replace their history. Read current HEAD and the canonical documents at the beginning of each new chat. Update this handover at substantive checkpoints and commit/push it. Do not assume chat memory is complete.

## Approved direction and scope

Current controlling continuation: see TASK 031.16 below and GZH-ONLINE-SDK-001. The pre-DEC-0094 suspension and earlier next-step statements in historical sections do not prohibit the approved independent TASK 031 build; original behavioral and legal restrictions remain.

Current scope clarification: DEC-0094 establishes the independent official EA source foundation. DEC-0092/0093 are retained as historical TASK 030 POC authority. Approved native gameplay, regression, security and licensing requirements remain applicable. See the latest TASK 031 transition below.

Preserve native Zero Hour 1.04 gameplay, original Online UI and EA/GameSpy behavioral contracts where feasible. Independent first-party service; existing game client first. No copying third-party server implementations. One global multiplayer environment; direct P2P and relay fallback; 1v1–4v4, 12 armies plus Random, Normal Custom Match and Ranked QuickMatch, official MMR (Ranked only), private independent Normal skill rating, military ranks, calibration, competitive integrity, anti-cheat, mismatch handling. Preserve offline modes, audio and graphics. Unified website, account, profiles, social, professional Dotabuff-style statistics, replays and analytics. Official Discord community is optional for gameplay; bot and account-linking particulars remain proposals. Plus only after legal/payment review; no pay-to-win, free core Online, donation-supported, EUR 350 initial monthly production budget; no new paid infrastructure without authorization.

DEC-0021: independent hybrid authentication with persistent automatic login. DEC-0023/0024: unified identifiers and extensible synchronized database. DEC-0030: unified financial data integration. DEC-0065/0068/0069: original reference behavior and third-party research-only policy. DEC-0070–0074: existing client first, independent server, full engine build suspension, minimum necessary integration and original gameplay/multimedia preservation. Product Owner subsequently approved a narrow exception for client compilation/relink strictly needed for Native Online Integration; see `../21-decisions/GZH-DEC-NATIVE-ONLINE-SCOPE.md`. Full engine reconstruction remains suspended. Do not resume unrelated Miles/Bink/DirectX/rendering work. No credential interception, external account impersonation or fabricated authentication success.

## Development environment and evidence

- Ubuntu 24.04 VM `GZH-DEV-01`, SSH alias `gzh-dev-01`, management IP `192.168.240.10`. User `gzhdev`, workspace `~/gzh-alpha1`. Windows host address on management network `192.168.240.1`. Keep services local; no public ports. Do not store secrets in repo.
- R1–R26 lab runtime: commit `da76df3`. `python3 run_gzh_r26.py` reported HTTP 18090, GP 18081, Chat 18091, QR2 UDP 18092, NAT UDP 18093, Master 18094 and a dynamic UDP transport port, all loopback. Synthetic fixtures only; not retail authentication, real lobby, or real multiplayer. Runtime state needs checking only when necessary; foreground SSH sessions may have closed.
- Bootstrap: `562284b`, `src/server/bootstrap.py`; local TCP 18095 via SSH forward. Native Online Login UI opened in local development test after temporary Bootstrap configuration. This is not proof of login success. Restore temporary host/registry settings after testing; no authentication hostname changes.
- Database: `b424c2d`, PostgreSQL 16.15, `gzh_network_dev`, localhost, UTC database setting. Migration 001 committed, 12 armies seeded. PostgreSQL approved as primary database engine. Redis and object storage are later implementation choices; not yet deployed. SQLite lab accounts are not migrated.
- Identity: `ffbc0f5`, migration 002, `gzh-identity.service`, TCP 18096 localhost, restricted database role via Unix socket; Argon2id, sessions and outbox. User-observed API registration, login, UUID agreement and logout passed. Synchronization consumers, email/phone verification, production TLS, rate limiting policy and production security review remain open. Eight-hour session is a provisional development setting; persistent automatic login is not implemented.
- Native numeric profile mapping: `29087e8`, migration 003 and updated Identity API deployed. Backfill inserted one row, migration committed, health passed. Actual API mapping exchange after migration 003 not yet verified. `src/client/identity` C++14 adapter uses libcurl/json-c; standalone Linux build previously reported passed, Windows x86 Release static library build succeeded after pinning vcpkg baseline and defining NOMINMAX; output `gzh_identity_client.lib`. Not linked to the game. No actual retail authentication or authenticated Peer lobby.

- Authenticated Lobby: `c5b9763`, migration 004, `gzh-lobby.service`, TCP 18097 local. User-observed functional smoke passed presence, create/join, chat, host transfer, closure and revoked session rejection. Synthetic accounts remain in Development. This is not native game login.

- Matchmaking: `a18c824`, migration 005 deployed. User-observed Normal 1v1 assignment, shared UUID, army metadata, room exclusion, cancellation and Ranked gate passed. FIFO only, 2v2–4v4 not individually verified. Analytics research/Plus document committed in `9d18312`.
- Match lifecycle: migration 006 deployed and committed in `49b9819`; user-observed smoke passed acceptance, participant isolation, immutable claims, agreement/conflict detection, cancellation and official result unchanged. No trusted start/end, verified match results, replay upload, MMR or Ranked activation.
- Competitive rating: migration 007 contains six competitive tables, private mode/season/pool state, calibration storage, policy versions, ledger and correction links, rank definitions and a ranked-only ungranted view. Offline draft Elo preview tests passed; deployment 001–007 and competitive foundation reverified by operator (exit 0); PostgreSQL 16.15 and Identity/Lobby/PostgreSQL services active. No live writer, no approved rating policy, no seed ratings and no Ranked activation. See `../../src/server/rating_service/README.md`.

## Authoritative data and synchronization

PostgreSQL is the source of truth. Preserve account/player UUIDs and map native numeric profile IDs to UUIDs. Do not create duplicate account stores for Game, Website, Statistics, Discord, Plus or Finance. Use versioned additive migrations, constrained service roles, transactionally persisted outbox events and idempotent consumers. Statistics must separate match modes and preserve historical data. Exact telemetry availability, rating/calibration formula, Plus feature/pricing details and Discord integrations remain to be implemented/approved as appropriate.

## Analytics and Plus continuity (mandatory product scope)

See [`GZH-ANL-001`](../08-analytics/GZH-ANL-001.md) for public Dotabuff/TrueSight/Plus research, Zero Hour-specific metric definitions, evidence tiers, schema proposals, synchronization and implementation gates. Rich Dotabuff-style analytics across all 12 armies, separate modes, preserved verified historical match data, lawful replay/telemetry, and future Plus are mandatory product direction. The detailed metrics are feasibility targets, not implemented capture. Plus remains conditional on legal/payment review, with no competitive advantage. Do not collect or publish hidden opponent data during live play. Carry the requirement into the next matchmaking implementation without building unrelated dashboards first.

## Immediate next work

1. COMPLETE: Windows x86 Release Identity Adapter build. Handover and scoped build decision committed in `7e62e7b`; vcpkg baseline and NOMINMAX fixes committed and pushed in `5c036c3`. Do not repeat this build merely to establish the checkpoint.
2. Establish a supported, authorized source-level integration target with a legitimate buildable baseline and matching ABI. EA `GeneralsMD/Code/GameEngine/GameEngine.dsp` includes the Online translation units; `GeneralsMD/Code/RTS.dsp` links GameEngine static library and other dependencies. There is no independently loadable auth module evidenced by these project files. Prior core and shader build evidence is partial; no compatible complete GameEngine library or game link is evidenced. Do not expand scope to fix missing multimedia/engine libraries. The user ran a recursive `GameEngine*.lib` search in `Documents/GZH-References` and received no matches. This does not prove absence elsewhere, but no compatible baseline is evidenced. Native client integration is BLOCKED within current approved scope. No more generic searches or full engine work. Resume the source-level integration only when an authorized compatible baseline exists, or the Product Owner explicitly changes the build constraint.
3. While the native build is blocked, the recommended independent server task is an authenticated, PostgreSQL-backed lobby using the existing GZH Identity API. This lobby service is now implemented and functionally tested as HTTP API (`c5b9763`). Matchmaking migration 005 is now deployed and Normal 1v1 tested. Migration 006 readiness and unverified result intake deployed. Migration 007 rating foundation committed; deployment 001–007 and competitive foundation reverified by operator (exit 0). Next independent server work after 007: trusted game lifecycle evidence, adjudication and replay capture when supported; then approved rating policy, atomic rating writer, outbox consumers and eligibility. Do not build further artificial result fixtures as a substitute for actual gameplay. Keep Ranked locked; preserve GZH-ANL-001. No synthetic match may count as verified real gameplay. This is not native client acceptance. When the supported integration boundary is available, implement explicit first-party GZH authentication and authenticated Peer/Lobby session at the supported integration boundary. A successful HTTP identity response or synthetic GP reply alone does not satisfy native login. No retail binary patch or third-party credential redirection is part of this checkpoint.
4. Acceptance: native client uses a GZH-owned account, real authenticated Online Lobby opens, then chat and create/join functionality, then actual match. Keep the project focused; no additional unrelated fixture milestones. Alpha 1 is incomplete.

## Continuity protocol

When chat context is exhausted or a new chat starts, use this file plus current canonical decision register and HEAD. Confirm the last evidenced checkpoint from actual Git output; do not restart completed infrastructure, SDK audits or database migrations. If a blocker cannot be resolved within approved scope, state it explicitly rather than silently reopening suspended work. Keep sensitive credentials and private logs out of handover.

## 2026-11-29 approved continuation

- GZH-DEC-0075–0081: QuickMatch = Ranked; Custom Match = Normal; independent Glicko-2-based rating, statistics and analytics. Official MMR is public Ranked only. Original nickname hover in both lobbies and Persona show permitted Normal statistics plus separate Ranked MMR; no Overall/Monthly Elo. See [technical specification](../06-competitive/GZH-MM-001.md) and [player guide](../06-competitive/GZH-MM-PUBLIC-001.md).
- Historical Normal FIFO assignments and `custom` storage values are not silently reclassified; additive changes only. Migration 006 is assignment-bound; the Migration 007 format check depends on assignment too. No changes to applied 001–007. Existing approved Ranked eligibility remains 50 validated Normal PvP matches, 20 valid hours, verified email and phone, required anti-cheat, supported version and no active restriction. Exact eligibility mapping and Glicko-2 numerical parameters remain open.
- Native UI reference recording and operator narration confirm the presentation requirements only; no GZH native authentication or real match is demonstrated. Native client integration remains blocked at last recorded checkpoint. No client rebuild, paid infrastructure, unrelated dashboard or Codex work.
- Current documentation change: AGENTS.md, Charter, Decision Register, Reconciliation, Analytics, Handover, GZH-MM-001 and GZH-MM-PUBLIC-001. No SQL, service or client changes. Source baseline `5566313527514cf59edd462a8797e37b965f98db`. Review branch `docs/dual-track-rating-architecture`. Prior connector Git Tree write failed HTTP 403; local Git workflow is used instead. Check actual HEAD, branch, PR and push status from Git; this file does not assert a future commit hash or successful merge.
- Next exact step: review documentation staged diff; commit/push/verify and obtain PR merge approval. After synchronized main, proceed with Migration 008 server-side trusted lifecycle/result/replay foundation (both origins) and explicit acceptance gates. A trusted game start/end source and replay capture integration are not yet proven; preserve pending/unverified status in their absence. No live rating writer and no Ranked activation. Do not repeat the completed setup or audits.

## Mandatory checkpoint handover (Product Owner requirement)

At every substantive change, completed checkpoint or blocker, refresh this canonical file with the last verified revision, branch/push status, approved decisions, completed/pending work, changed paths, database migration/deployment status, service state, evidence and test outcomes, scope restrictions, blockers and the next exact action. Include it in the same checkpoint commit when practical; verify remote synchronization and do not call a checkpoint closed without an up-to-date handover. On a new chat read AGENTS.md, this file and the canonical decision register, then verify Git baseline before resuming. No secrets or private player data. Record pre-commit status truthfully; obtain the resulting commit hash from Git after commit rather than embedding a self-referential hash.

## TASK 028 candidate — evidence foundation

- PR #8 merged; local and remote main verified equal `eeeaa8ab2928c3ada12be4e807a27c827ec2a53a`. Last implementation remains `5566313`.
- Operator verified GZH-DEV-01, PostgreSQL 16.15, active PostgreSQL/Identity/Lobby, migrations 001–007, empty competitive state and restricted lobby access. Initial `psql -f` permission failure resolved with stdin redirection; no permission changes.
- GitHub CLI 2.102.0 authenticated under canonical account; mandatory CLI workflow recorded in AGENTS.md.
- Candidate branch `feat/trusted-match-evidence-008`: AGENTS.md, this handover, GZH-MATCH-001.md, additive 008 SQL, match_evidence verification and isolated test scripts. No existing migration edits, no service changes, no actual replay collection or result adjudication. No new runtime privileges.
- Next exact step: inspect staged diff, then run isolated PostgreSQL scratch validation using only schema and migration history. No application to live development DB until validation and approval. Record actual test results and deployment status in this handover before checkpoint closure. Ranked locked; no official MMR writer. Native trusted start/end and replay source remain unproven.

## TASK 028 deployment evidence ? 2026-11-29

- Migration 008 isolated PostgreSQL validation: PASS, exit code 0.
- Initial execution, idempotency, checksum rejection, origin/mode
  constraints, participant FK, duplicate claim protection, artifact
  size, review chain and unchanged official results verified.
- Scratch transaction rolled back; scratch database cleanup verified.
- Pre-deployment backup created and SHA-256 verified.
  Full backup restoration test has not been performed.
- Migration 008 applied to gzh_network_dev.
- Applied UTC: 2026-11-28 22:07:25.672069.
- Migration SHA-256:
  7fcd4b2de70ed8cc64fb4671763b540e5e7fef6b364094ccc56de935df60db02
- Database migrations 001-008 verified.
- Four evidence tables verified empty.
- Lobby and Identity schema access restrictions verified.
- Official rating state remains empty.
- PostgreSQL, Identity and Lobby services active.
- Deployment exit code: 0.
- No service restart, live rating writer or Ranked activation.
- Actual replay upload, trusted gameplay evidence ingestion and
  authoritative result adjudication remain unimplemented.
- This evidence supersedes the earlier candidate deployment status.
- Current branch: feat/trusted-match-evidence-008.
- Baseline: eeeaa8ab2928c3ada12be4e807a27c827ec2a53a.
- Next: review final documentation, commit, push, GitHub CLI PR,
  Product Owner merge approval and remote synchronization.
- Next engineering gate: general server-side match lifecycle and
  authenticated evidence ingestion across both match origins.

## TASK 029 increment 01 - candidate registration and claim intake

- TASK 028 completed: PR #9 merged at 2026-11-28T22:24:05Z with Product Owner approval comment 7246708849. Operator verified clean local and remote main at `28b9143465122c7cb5afd3dc12c5330813f70709`; implementation commit `6fa59825aa9de66ba5c513fadd66ed5ab5f8ebba`. Earlier pre-merge handover status is historical.
- Migration 008 deployed and verified on GZH-DEV-01, PostgreSQL 16.15; PostgreSQL/Identity/Lobby active at last deployment. Backup hash verified, full restore test not performed. No new server probe in this stage.
- Candidate branch `feat/unified-match-lifecycle-009`: additive 009, unified_lifecycle.py, service.py integration, verify/test/isolated runner, GZH-MATCH-002 and this handover, plus status correction in GZH-MATCH-001. No deployment or service restart; no changes to applied 001-008.
- Scope: Custom Normal registration, human membership snapshot (not actual game slots), provisional registration lease, readiness, opaque authenticated claim intake; new shared tables, no Ranked registration. No native launch, trusted gameplay, replay upload, official rating or verified outcome. Existing historical FIFO preserved. Product format and native source blockers remain.
- Next exact step: inspect staged diff, verify transfer digests, run isolated PostgreSQL migration and real dispatch tests; then obtain separate development deployment approval and validate live HTTP Identity integration and legacy regressions. No commit/push until evidence reviewed. Full backup restore test remains open.

## TASK 029 increment 01 - deployment evidence

- Canonical baseline: 28b9143465122c7cb5afd3dc12c5330813f70709.
- Branch: feat/unified-match-lifecycle-009.
- Nine candidate files staged and reviewed. Git integration pending.
- Isolated PostgreSQL migration and service-dispatch tests passed.
- Migration idempotency and incorrect checksum rejection verified.
- Scratch database cleanup verified; live database remained at 008
  before authorized development deployment.
- Pre-deployment activity: zero active queue entries, reservations,
  running matches and open rooms.
- Database, Lobby source and systemd configuration backed up.
  Backup checksums passed 5/5. Full restore test remains open.
- Migration 009 deployed on GZH-DEV-01, PostgreSQL 16.15.
- Applied UTC: 2026-11-28 23:38:03.576040.
- Migration SHA-256:
  2bc8d8564d3ea0bda5b41ee655f39230fd67e0bf3832328545b7603b52d593cc
- Migrations 001-009 verified. Previous migrations unchanged.
- Lobby Service upgraded and restarted. PostgreSQL and Identity
  were not restarted by the deployment procedure.
- Initial Lobby health connection failed during startup;
  subsequent health check succeeded. No rollback required.
- Deployed source integrity verified. Legacy matchmaking.py
  and lifecycle.py remain unchanged.
- Deployment exit code: 0.
- Authenticated HTTP integration exit code: 0.
- Real Identity account registration, bearer authentication,
  missing/revoked session rejection, host authorization,
  participant authorization, readiness, registration and
  observation idempotency, conflicting request rejection,
  active registration exclusion and cancellation verified.
- Legacy room creation, join, host transfer, closure and
  matchmaking state verified. Ranked remains locked.
- Test match UUID: 53a9460a-7864-4961-9f01-2322d45da9dc.
- Database post-validation exit code: 0.
- Test match: custom_lobby / normal / cancelled / pending.
- Two participants, two readiness records, one unverified
  start_claim observation and one associated payload.
- No trusted start/end, participant result, actual army,
  replay artifact or official rating was recorded.
- Test match reservations released and room closed.
- Test sessions revoked. Three synthetic development accounts
  and cancelled registration evidence remain as test history.
- PostgreSQL, Identity and Lobby services active.
- HTTP tests exercised sequential requests; parallel load,
  production security and complete legacy regressions remain open.
- HTTP smoke and post-validation evidence are operator-observed;
  the inline scripts are not yet versioned in the repository.
- No native gameplay acceptance, actual game launch,
  complete roster/ruleset, Ranked activation, replay upload,
  trusted adjudication or Glicko-2 calculation.
- Native integration blocker and full restore-test gap remain.
- Next exact step: review final documentation and staged diff,
  commit, push, create PR using GitHub CLI, obtain Product Owner
  merge approval, merge and verify local/remote main.
- Next engineering gate: complete the lifecycle contract,
  establish supported native gameplay provenance and replay
  capture boundaries before authoritative result processing.

## TASK 029 increment 01 - final merge evidence

- Product Owner decision: APPROVED.
- Pull Request: #10.
- Approval record:
  https://github.com/gourgen-grigoryan/generals-zero-hour-network/pull/10#issuecomment-7247840906
- Reviewed implementation commit:
  29d7ee58b164251bdf79317656e99140e6a796a1
- Verified implementation merge commit:
  60ffff397d56da826f0b1621381503be6aa549cc
- Merged UTC: 2026-11-29T00:03:18Z.
- Merge strategy: merge commit; both parents verified.
- Operator verified matching local and remote main revisions
  and a clean working tree after synchronization.
- Previous Git integration pending status is historical.
- Development runtime acceptance passed.
- Database migration baseline: 009.
- PostgreSQL, Identity and Lobby were active at the last
  runtime validation. No new service probe in this checkpoint.
- Recovery backup directory:
  /home/gzhdev/gzh-backup-008.9HXzvk6r
- Full backup restore verification remains open.
- No native gameplay, trusted results or official ratings.
- Ranked remains locked.
- No database or runtime changes in this documentation closure.
- Next engineering gate: TASK 029 increment 02 requirements
  and architecture review for complete match lifecycle,
  gameplay configuration and evidence provenance.
- Documentation closure requires its own review and Git
  integration before final checkpoint closure.

## TASK 030 - native game feasibility checkpoint (2026-11-29)

- Last verified canonical main: 2453c0fe4178922f9e728ca132bcfad3d3efc497, local and remote matched; clean main before this documentation candidate. PR #11 merged 2026-11-29T00:17:56Z, reviewed head eeee77b4b0d7a7870c403e34ba7fb52c672f3eac; approval: https://github.com/gourgen-grigoryan/generals-zero-hour-network/pull/11#issuecomment-7248014256. TASK 029 increment 01 CLOSED; PR #10 implementation/runtime evidence remains valid within its development scope.
- Product Owner explicitly approved DEC-0082–0090 on 2026-11-29, source research, dependency and licensing audit only. Original game title: Command & Conquer: Generals Zero Hour; independent GZH service; preserve original design and gameplay; native extensions, no standalone launcher GUI. No adoption or full rebuild authorization. See GZH-ENG-001.
- Product Owner separately approved the primary VS2022/C++20/Windows x86/Release candidate and VC6 SP6 retail compatibility reference on 2026-11-29 (DEC-0091). Final technical acceptance requires build and regression evidence. No parallel VC6 development, compiler acquisition, compilation or source adoption authorized.
- TASK 029 increment 02: proposed deferment during feasibility assessment; not implemented. Existing ranked policy and lock remain unchanged.
- TASK 030.01 baseline audit passed; 030.02 approval received; 030.03 reference identified; 030.04 static loader inspection completed; 030.05 static dependency/license evidence collected, external dependency and rights verification remain open.
- Reference: TheSuperHackers/GeneralsGameCode at 967a361d7b4b89a13df4bcc058edfe444f1a89bb; shallow, 4389 tracked entries and 4389 staged deletions; no working source checkout. 19 selected blobs verified; fsck checked 4648 objects successfully. Preserve reference storage and earlier SDK/build evidence. No checkout, fetch, configure, compile, install or runtime probe performed in this assessment.
- Miles/Bink static wrappers and z_generals executable target found; runtime ABI and audio/video behavior unverified. Upstream explicitly warns non-VC6 SP6 compiler builds are not retail CRC-compatible. EA additional terms prohibit distribution using EA marks and misrepresentation of modifications; legal release gate remains blocked pending resolution.
- Development DB migration 009; Identity, Lobby and PostgreSQL active at last TASK 029 runtime acceptance; no new probe, no database/service changes. Full restore test remains open; no native gameplay or official rating acceptance.
- Documentation review branch: docs/task-030-native-game-feasibility; commit, push and PR review pending at preparation. Changed paths: Charter, Decision Register, this handover and GZH-ENG-001 only. Do not mark this checkpoint closed until reviewed, merged and verified.
- Next exact step: review documentation diff, commit, push, verify and open PR through GitHub CLI; record Product Owner merge approval, merge with matched head, verify main. Then continue focused read-only dependency closure and toolchain/DLL inventory. Any isolated configure/build or third-party adoption requires a separate decision. No production or paid infrastructure authorization.

## TASK 030.08 - isolated build authorization checkpoint (2026-11-29)

- Canonical baseline: 36e4f7a6a9f7efdf48ee8ab1d579c8f62a318b67.
- PR #12 merged 2026-11-29T14:09:12Z; reviewed head d7a5c3f0868cddff60db0d921b77b6bd086ac2ba; approval https://github.com/gourgen-grigoryan/generals-zero-hour-network/pull/12#issuecomment-7257080285.
- Operator verified merge parents, four document blobs, matching local/remote main and clean working tree. TASK 030.06 CLOSED.
- TASK 030.07A-D: static inventory and provenance inspection completed. VS2022 x86 tools found; Miles/Bink 103/103 required exports matched; nine dependency commit references verified. See GZH-ENG-001 v1.1.0.
- Dependency license metadata remains incomplete for six audited repositories. Full dependency closure, actual compilation, ABI/runtime and synchronization are unverified.
- Product Owner approved GZH-DEC-0092 in conversation on 2026-11-29. Authorized isolated workspace: E:\GZH-BuildLab\TASK-030.
- No installation, game execution, external Online service access, canonical source adoption or public distribution authorized.
- Reference HEAD remains 967a361d7b4b89a13df4bcc058edfe444f1a89bb. Preserve the existing shallow reference and staged deletions.
- Development database remains at last verified Migration 009. No service/database changes or new runtime health probe in TASK 030.
- TASK 029 Increment 02 remains unimplemented; Ranked policy and lock unchanged.
- Documentation branch: docs/task-030-isolated-build-authorization. Commit, push, PR review and merge pending.
- Next exact step: review staged documentation, commit, push, verify, open PR and obtain merge approval. After verified integration, prepare the isolated Build Lab and pinned dependency/license review. Do not configure or compile before the review gate is satisfied.

## TASK 030.08E - Profile A1 selection and evidence checkpoint (2026-11-29)

- Last verified canonical main: 8713067007f053bfd4c4974ccbea888baef87a45. PR #13 MERGED at 2026-11-29T14:49:48Z; reviewed head c24079be23051fb7527a6f72718894490c24777d; first parent 36e4f7a6a9f7efdf48ee8ab1d579c8f62a318b67. Approval: https://github.com/gourgen-grigoryan/generals-zero-hour-network/pull/13#issuecomment-7257608069. Operator verified full diff, both merge parents, three document blobs and clean local/remote main. TASK 030.08A CLOSED; earlier pending state is historical.
- DEC-0093 explicitly approved in conversation on 2026-11-29: Profile A1, unmodified pinned upstream source and dependencies; retain DEC-0092 restrictions and document unresolved licensing/provenance. A2 deferred.
- TASK 030.08B R1 stopped before writes because it required an index file. R2 passed: physical reference index absent, zero logical entries, 4389 staged deletions. Build Lab E:\GZH-BuildLab\TASK-030 initialized with six directories. Baseline manifest SHA256 D34BB86B662488B6D8F16DC901F5E8F60219B9813A0D3FB8E87B4926892D733B.
- TASK 030.08C PASS: isolated source checkout at 967a361d7b4b89a13df4bcc058edfe444f1a89bb; tree a67e53dc95adb97298de9a5f75560691f600bb0a; 4389 index entries and 4648 verified objects, detached clean shallow checkout per operator. No initialized submodule. Source manifest SHA256 99EB6D85516EBE33EF13B978AC883D6B7F452C5BABF79BD4FFC8469EE21D9FD5.
- TASK 030.08D R1 acquisition PASS: six independent bare dependency stores, 1451 tree entries, no checkout; operator fsck reports passed. Archive dependency-review-r1.zip SHA256 CE4CD7AE084CDAD606A3D58EACDD946E9CAAF959D383158C4DF766CC96154D6B; internal manifest SHA256 7B2E11014227D5A76B40BEE974FF930673957E3595CB68291A9321E99341A068; 46/46 recorded evidence file hashes independently matched. Original reference, canonical baseline and four installed game file hashes unchanged in operator checks.
- TASK 030.08D R2/R3: LZHL and ZLib license notices identified; five of six dependencies have preliminary license identification. DirectX 2004 EULA and available libraries inspected; exact upstream DirectX provenance and local-use rights unresolved. Complete transitive build-script/dependency review still open. See GZH-ENG-001 v1.2.0. No final legal clearance or security acceptance.
- Build configuration and compilation NOT STARTED. DEC-0092 gate remains CLOSED. Do not substitute DirectX files or modify engine source. No installation, executable runtime, external Online access, canonical adoption or distribution.
- Development DB last verified Migration 009; PostgreSQL, Identity and Lobby active at last runtime acceptance; no new health probe or service/database change. Full restore test remains open. TASK 029 increment 02 not implemented; no authoritative match results or official ratings; Ranked remains locked.
- Documentation candidate branch: docs/task-030-profile-a1-checkpoint; only GZH-ENG-001, Decision Register and this handover changed. Commit, push, PR review and separate merge approval pending. Do not close the documentation checkpoint before verified merge.
- Next exact step: review staged documentation, commit, push, verify and create PR using GitHub CLI. After approved merge, resolve the remaining pre-configuration prerequisites for A1; configuration remains blocked until the gate is satisfied.

## TASK 030.08F - Pre-configuration review documentation checkpoint (2026-11-29)

- Last operator-verified canonical main: 2ca664dcd125c5aa3dcd5fac0bd6d7d63f7aeaa5. PR #14 merged 2026-11-29T16:35:03Z; first parent 8713067007f053bfd4c4974ccbea888baef87a45; reviewed second parent 6f67f03545e60cf1620ff42c912c572d90f6080a. Approval: https://github.com/gourgen-grigoryan/generals-zero-hour-network/pull/14#issuecomment-7259016958. Operator verified complete remote diff, both parents, three merged blobs and synchronized clean main. TASK 030.08E CLOSED; previous pending integration is historical.
- TASK 030.08F-R1 PASS: six local file-only Git lookups matched pinned revisions. R2 PASS: VS2022 x64_x86 environment, MSVC 14.44.35207, Windows SDK 10.0.26100.0, CMake 3.31.6-msvc6, Ninja 1.12.1; build/artifacts empty at last probe. No configure or compilation.
- R3 static selected-branch review complete with conditions; see GZH-TASK-030.08F-R3-Review.md, SHA256 B8E6BE1DF7CF780947C5B89C78C1C4CF5BD93FDA9AB48947C5116CB88D581F34. Actual generated graph, effective options, checkout revisions and full execution isolation are not established. No repeated inventory audits needed.
- Owner reports EA permission and confirms local DirectX use on 2026-11-29. OWNER CONFIRMED - INDEPENDENT VERIFICATION NOT PERFORMED. Exact permission scope and Microsoft component rights/provenance remain independently unverified. No rights document supplied. Proposed internal local-use basis is subject to acceptance under DEC-0092; no gate waiver or public distribution rights.
- DEC-0092 and DEC-0093 remain in force. Configuration HOLD pending acceptance of the review and applicable local-use basis, and confirmation of execution/isolation controls. No engine modification, substitution, installation, game execution, external Online access, canonical adoption or distribution.
- Database Migration 009 and PostgreSQL/Identity/Lobby active state are last verified historical baseline; no new service probe, service/database changes or full restore test. TASK 029 increment 02 remains unimplemented; Ranked locked.
- Documentation candidate branch: docs/task-030-preconfiguration-review. Changed paths: GZH-ENG-001, Decision Register, this handover and preserved R3 review document. Commit, push, PR review and separate merge approval pending.
- Next exact step: review staged diff, commit, push, verify and create PR through GitHub CLI. After approved merge, finalize TASK 030.09A execution guards and confirm all DEC-0092 preconditions before configuration. Do not close R4 until merge verified.

## TASK 030.09D - Build and static validation checkpoint (2026-11-29)

- Last operator-verified canonical main 90c9d56a000ec8dc1fb7b5b7e411382a0556989b; PR #15 merged 2026-11-29T17:54:15Z, parents 2ca664dcd125c5aa3dcd5fac0bd6d7d63f7aeaa5 and 9889945298ccaeda8aa5df9768705f678d29b6d1; approval https://github.com/gourgen-grigoryan/generals-zero-hour-network/pull/15#issuecomment-7260052914. Operator verified remote diff, four blobs and clean synchronized main; TASK 030.08F CLOSED.
- TASK 030.09A configuration PASS after R3 validation; six exact dependency pins; 44 Release targets, 42-target closure. TASK 030.09B R1 missing afxres.h failure preserved; R2 diagnosis, R3 official v14.44 MFC recovery and five binary hash comparisons PASS; R4 incremental compilation exit 0. TASK 030.09C static PE and EXE/PDB identity PASS. See GZH-TASK-030-BUILD-001.md for full evidence manifest and risks.
- Lab E:\GZH-BuildLab\TASK-030; source 967a361d7b4b89a13df4bcc058edfe444f1a89bb; build/GeneralsMD/Release/generalszh.exe (6528000 bytes), generalszh.pdb (53022720 bytes). Preserve source, artifacts, logs, evidence and original installed game. No repeat build or reconfiguration without a reason.
- Product Owner requests final generals.exe naming candidate conditional on native architecture and compatibility; no renaming now. Original retail base Generals installation prerequisite must be accounted for in edition-aware installer/updater and regression requirements; preserve both installations; compatible x86 VC runtime detection required. x64 migration future candidate only.
- DEC-0092/0093 unchanged; owner attestation is not independent legal clearance; host-offline is not sandbox isolation; production security, runtime, retail interoperability, distribution and adoption remain unaccepted.
- Last verified DB Migration 009, PostgreSQL/Identity/Lobby active at prior TASK 029 acceptance; no new service probe or DB change; full restore open, Ranked locked, TASK 029 increment 02 deferred.
- Documentation candidate branch docs/task-030-build-checkpoint: GZH-ENG-001 v1.4.0, this handover and new build report only. Next exact action: review staged diff, commit/push/PR, record separate Product Owner merge approval, merge and verify main. After closure propose TASK 030.10 isolated runtime regression plan for separate approval. Do not run or install the game, access external Online, rename artifacts or alter the active installation. TASK 030.11/12 gated.

## TASK 030.10A-R7 - Runtime prerequisite audit documentation checkpoint (evidence 2026-11-29)

- Last operator-verified canonical main 7f38bd644062f757f6e8deaafcf61c969a4a7a82; PR #16 merged 2026-11-29T19:34:47Z, parents 90c9d56a000ec8dc1fb7b5b7e411382a0556989b and f5b063aa7ff681e486cd74808ddbf1f3293983da; approval https://github.com/gourgen-grigoryan/generals-zero-hour-network/pull/16#issuecomment-7261390830. Operator verified three merged blobs, matching local/live remote main and clean worktree. TASK 030.09D CLOSED.
- Product Owner approved 030.10A read-only audit and separately 030.10A-R7 documentation-only integration in conversation. See GZH-TASK-030-AUDIT-001.md v0.1.0, SHA256 F429C87BB0358E2E611F19156A7B3B97D1513623386B5C483FE9FDAB8065B04A. Preserve reviewed report bytes; its pending documentation authorization wording is historical. Four uploaded console hashes independently matched; R1 recovery/R4/R5 operator transcripts not independently hashed as files.
- R1 inventory PASS after recovery of truncated console sections; pre/post sampled protected baselines matched per operator. R2-R6 selected pinned source review PASS. Both installation paths, exact Registry keys, HKCU/HKLM precedence, source-level base Generals asset loading, archive insertion behavior and Documents user-data resolution established within static scope. Both game versions are Registry metadata only; provenance unverified. Effective archive lookup, complete write paths and runtime resolution remain open.
- Profile A1 x86 unchanged; Lab E:\GZH-BuildLab\TASK-030, source 967a361d7b4b89a13df4bcc058edfe444f1a89bb, preserve EXE/PDB, logs, evidence and both game installations/profiles. No new build. Host VC x86 runtime v14.51.36247.00 sampled; Hyper-V active indicators, guest graphics/audio/rollback not tested. Dedicated isolated Windows VM preferred candidate only; no environment choice or provisioning approved.
- DEC-0092/0093 remain in force; independent rights/provenance and production security gates open. Runtime readiness NOT ESTABLISHED. No game execution, game installation, Registry modifications, artifact renaming, external Online access, source adoption, distribution or protection bypass authorized.
- Database Migration 009; PostgreSQL/Identity/Lobby last active at TASK 029 acceptance, not re-probed; no DB/service changes. Full restore open, Ranked locked, no official ratings; TASK 029 increment 02 deferred.
- Candidate branch docs/task-030-runtime-audit; only GZH-ENG-001 v1.5.0, this handover and new audit report. Decision Register and AGENTS unchanged. Next exact action: review complete staged diff, commit, push, verify and create PR; obtain explicit merge approval, merge and verify canonical main. Then propose TASK 030.10B isolated environment selection/preparation for separate approval. Verify lawful provenance, isolation, protection manifest and rollback before separate TASK 030.10C launch authorization; 030.11/12 gated.

## TASK 030 runtime POC and TASK 031 transition (2026-11-30)

- PR #17 merged at 2026-11-29T20:32:28Z, canonical main ee408ce1a79d1db307694b7e5d3b68656f9a7976; parents 7f38bd644062f757f6e8deaafcf61c969a4a7a82 and 71421b6ffb3a2e2907ab3c9bf45f2444cc121f18. Approval: https://github.com/gourgen-grigoryan/generals-zero-hour-network/pull/17#issuecomment-7262160571. Local/remote main clean and equal per operator 2026-11-30. TASK 030.10A closed.
- TASK 030.10B: approved Hyper-V architecture v0.2.0; GZH-RUNTIME-01 ID d32129d5-3e66-4f63-8267-dbb46d429f87, Gen2, 4 vCPU, fixed 4 GiB, dynamic 100 GiB VHDX under E:/GZH-RuntimeLab/vm/GZH-RUNTIME-01/disks. Secure Boot/TPM ready; automatic startup/checkpoints disabled; ProductionOnly; no GPU passthrough. Windows 11 Enterprise Evaluation 26H2 build 26300.9457 installed, official activation PASS; expiry 2027-02-28 02:03:14 Yerevan. ISO SHA256 BC3F24086EBADC94489066B5AD78089E2CF5C3491E90E790BB81A2B199C10E38. Evaluation terms reviewed, restricted temporary non-production testing; independent project-specific legal clearance not established. Temporary Default Switch attachment removed after activation. Guest gzhadmin/gzhtest, standard user medium token, password required both, Defender and all firewall profiles enabled. SEC-002 old Defender signatures deferred per owner; no current live VM probe.
- Operator reported installation of both games; exact guest patch versions and pristine provenance not independently verified. Original Zero Hour fullscreen failed DirectX initialization; -win Main Menu observed, Skirmish operator-reported PASS. Copied guest game directory to C:/GZH-RuntimeTest/ZeroHour (185 files, zero failures); separate copy does not isolate Registry/profile. Upstream artifact generalszh.exe SHA256 E860F2DBE5A2D0435C493AF869F215A46E13E9F2826DBCA6747DE48FF4FBE075 matched after staging and after video. First launch missing VCRUNTIME140.dll; x86 VC runtime recommended, subsequent source-built intro/Main Menu observed in operator video. Exact redistributable installation details not separately evidenced. No candidate gameplay, full original regression, LAN synchronization, complete protected manifests, checkpoint creation or rollback verification established. TASK 030 historical POC startup/menu PASS only, not production or full regression acceptance. Further POC execution paused in favor of independent EA foundation. Preserve all TASK-030 evidence and copyright notices.
- DEC-0094 approved in conversation 2026-11-30: use EA official source as new foundation; exclude The Super Hackers code, technical modifications and build system; develop independent CMake and modernization; preserve applicable EA/third-party license notices. Owner approved TASK-031 lab and official source acquisition. DEC-0092/0093 remain historical POC authority only. No public distribution, production, protection bypass, third-party source copying or blanket licensing clearance. VS2022/C++20/x86 Release candidate retained, x64 future candidate; original gameplay and native Online requirements unchanged.
- TASK 031.02 acquisition PASS per operator: E:/GZH-BuildLab/TASK-031/source, https://github.com/electronicarts/CnC_Generals_Zero_Hour.git, shallow clean main, commit 0a05454d8574207440a5fb15241b98ad0b435590, tree 334c559e182dd8938682f51dc5eb1183800b067e, 6076 tracked entries; official commit independently retrieved, tree/count operator evidence. No recursive submodule acquisition. Dependencies/build/artifacts/logs/evidence dirs created. No new build or source edits reported.
- TASK 031.03 initial review: GeneralsMD/Code/RTS.dsw and RTS.dsp, GameEngine/GameEngine.dsp, GameEngineDevice/GameEngineDevice.dsp. Original x86 Release RTS.exe, static engine/device targets and WWVegas/Compression/GameSpy/etc workspace dependencies. Exact transitive build graph, configuration-specific exclusions, generated files, PCH and actual linker closure not complete. Tools not automatically required.
- TASK 031.04 CURRENT: dependency inventory found DirectX, STLport, Max4SDK, engine SafeDisk and Asimp3 paths absent; other missing SDK directories contain only one/two files (NVASM, Benchmark, Miles, Bink, launcher SafeDisk, GameSpy, zlib, LZHL). Two prebuilt WOL DLLs only. WWMath, WWLib, Compression DSPs reviewed; independent provenance and lawful SDK resolution remain open. No dependency acquisition/configure/compile yet. Do not copy community build system. Derive minimal first CMake static target from EA Release DSP source entries/flags/exclusions; resolve its actual dependencies and compile only after implementation review. Preserve 12 armies, original gameplay and all approved native Online/regression requirements.
- TASK 031.04 Westwood source inventory: nine static library DSP manifests, 287 C/C++/ASM source entries: WW3D2=109, WWLib=80, WWMath=35, WWShade=23, WWAudio=19, WWSaveLoad=12, WWDownload=4, WWDebug=3, WWUtil=2. Counts are not the verified Release compilation set. First candidate target: WWDebug static library (wwdebug.cpp, wwmemlog.cpp, wwprofile.cpp). Review EA Release flags, exclusions and dependencies before implementing independent CMake. No compilation performed.
- DB last verified Migration 009; GZH-DEV-01 OFF at last host isolation check, services last active at TASK029 acceptance; no new health probe or DB/service changes. Inc02 deferred, Ranked locked; full restore open.

- Documentation candidate: docs/task-031-independent-ea-foundation; three documents only; review staged diff, commit/push/verify, create PR, obtain separate merge approval, merge and verify local/remote main. Earlier pending entries are historical. Next exact action after verified merge: resume TASK 031.04, derive minimal independent CMake target from EA Release DSP definitions; no repeat general inventory.

## TASK 031 CP001 - Current continuation checkpoint

Date: 2026-12-01.
Authority: DEC-0094; PR #18 merged.

- Canonical main baseline before this documentation update:
  6f16ef6ac238474317afb72623d8063128f37838.
- Independent source base:
  0a05454d8574207440a5fb15241b98ad0b435590.
- Local engine branch: gzh/task-031-wwdebug-compatibility.
- Local engine HEAD:
  ec3af9b0d8d288a9672cac59f62dbb504cf8995a.
- Five local compatibility commits; 19 modified files.
- Local source status captured as clean.
- TASK 031.05A-E clean builds PASS:
  WWDebug, WWLib, WWMath, WWUtil, WWSaveLoad.
- 132 compiled units, zero errors, 189 warnings.
- CP001 ZIP integrity and internal manifest verified.
- Recovery archive retained at:
  E:/GZH-BuildLab/TASK-031/checkpoints/GZH-TASK031-CP001.zip
- Archive SHA256:
  8832CF2E9F39DCD2D68DBBB5654859022757273E6E3D98258EAADE8B914E382F
- Detailed artifact hashes, evidence and open obligations:
  GZH-ENG-001.md, TASK 031.05A-E CP001 section.
- Source patches, CMake and build logs remain local.
  No source upstream push or public distribution authorized.
- Canonical documentation integration pending PR review,
  approval, merge and remote verification.
- Migration 009 remains the last evidenced DB baseline.
  No new service/VM/database changes or health probes.
  Increment 02 deferred; Ranked remains locked.
- Next: TASK 031.05F WW3D2 official Release DSP review
  and independent graphics-library build.
- Preserve all existing requirements, scope restrictions
  and licensing obligations.
- Earlier TASK 031.04 current/pending statements are
  historical and superseded by this checkpoint.

## TASK 031.05F - R5.3A Miles Exception Checkpoint

Date: 2026-12-01.

Current canonical baseline before documentation commit:

- b00d47b891c1aaeb5d4762dd3149f41ed57ed505

Current engine workspace:

- E:/GZH-BuildLab/TASK-031/source
- Branch: gzh/task-031-wwdebug-compatibility
- HEAD: ec3af9b0d8d288a9672cac59f62dbb504cf8995a
- 39 modified source/header files, uncommitted.
- R4I3 cumulative compilation: 108/109.
- WW3D2 blocked by missing Mss.H.
- Westwood clean-build acceptance remains 5/9.
- CP002 not accepted.

Completed evidence stages:

- R5 Miles dependency audit.
- R5.1 original runtime discovery.
- R5.2 PE and export inventory.
- R5.2A local game binary import audit.
- R5.3 Product Owner architecture approval.

DEC-0095 approved on 2026-12-01:

Selectively integrate the Miles runtime loader from
TheSuperHackers PR 3272 and indispensable audio
compatibility changes only.

DEC-0094 independent EA foundation remains authoritative
outside this narrow exception.

No TheSuperHackers intro, branding, loading screens,
Bink loader or upstream build system adoption.

No third-party implementation has yet been integrated
into TASK 031 under this exception.

No new engine build, runtime test, service, database,
infrastructure or VM changes.

Migration 009 remains the last evidenced DB baseline.
Increment 02 deferred; Ranked remains locked.
No new live service health verification.

Documentation branch:

- docs/task-031-miles-runtime-exception
- Decision register
- GZH-ENG-001.md
- GZH-PROJECT-HANDOVER.md

Documentation commit, push, PR review, separate merge
approval and remote verification remain pending.

Next exact step after documentation integration:

R5.3B selective Miles dependency and license audit.
Produce a pinned inclusion/exclusion manifest before
any source extraction. Preserve CP001 and R4I3 evidence.

## TASK 031 CP002 - Current Continuation Checkpoint

Date: 2026-12-01.
Authority: DEC-0094 and DEC-0095; Miles exception PR #20.

- Canonical main before this documentation update:
  ed809a14febb175761f2e4b712f23b4ead5b13cf.
- Canonical documentation only; no engine source or binaries
  included in this change.
- Local engine workspace: E:/GZH-BuildLab/TASK-031/source.
- Local branch: gzh/task-031-wwdebug-compatibility.
- EA base: 0a05454d8574207440a5fb15241b98ad0b435590.
- Local CP002 HEAD: 3693718242a26afde0af02c7e6265e6d3d896ff9.
- Parent: ec3af9b0d8d288a9672cac59f62dbb504cf8995a.
- Tree: dd59ecf8e32dbf515c4a043cf20860e7b25dd00f.
- Six local engineering commits, 61 cumulative modified paths.
- Local engine working tree clean per captured operator evidence.
- No engine upstream push.

Completed:

- Independent WW3D2 compatibility and clean build, 109/109.
- Controlled Miles static dependency integration.
- Dual-baseline source recovery and identical Git tree.
- Fresh recovered build: seven static libraries, 242 units,
  zero compiler errors, 396 warnings.
- Verified local CP002 source commit.
- Shallow-aware incremental Git bundle import.
- Final recovery archive creation and independent integrity audit.
- Nine archived static libraries, all 352 object headers x86.
- Final, nested candidate and CP001 manifests verified.
- Selected Miles source and license provenance verified.

Final local recovery archive:

- E:/GZH-BuildLab/TASK-031/checkpoints/GZH-TASK031-CP002.zip
- 5981642 bytes.
- SHA256:
  38c7a2fcc5bc20f840b0d07829c60d30eb07d7aa5f9f68af7f7c426d8d5c4bd5.

Current Westwood inventory coverage:
241/287 (83.97%), 6/9 libraries, plus Miles Loader.

Remaining:
WWShade 23, WWAudio 19, WWDownload 4.

Detailed build, binary, recovery, provenance and blocker
evidence: GZH-ENG-001.md, CP002 section.

Open obligations:
warning remediation, ABI, audio lifecycle, trusted DLL
resolution, executable linkage, original gameplay,
graphics/audio, offline/LAN, synchronization and regression.
Off-host recovery and binary reproducibility not established.
No distribution or production authorization.

Migration 009 remains the last evidenced database baseline.
No new VM, database, service or infrastructure changes.
GZH-DEV-01 last evidenced OFF; no fresh health probe.
TASK 029 Increment 02 remains deferred; Ranked remains locked.

Documentation branch: docs/task-031-cp002-acceptance.
Commit, push, PR review, separate merge approval and
remote main verification required.

Next exact step after documentation merge verification:
TASK 031.06 WWShade official EA Release DSP and dependency
review; independent static target. Preserve CP002 evidence.

Earlier pending CP002 and R5.3A implementation statements
are historical and superseded by this checkpoint.

## TASK 031 CP003 - Current Continuation Checkpoint

Date: 2026-12-01. Authority: DEC-0094/0095.

- Canonical main before this documentation update: dbbc7410a8b57ea949bdc48ef4d8f25797f50248 (CP002 PR #21 merge; local and remote main verified by operator).
- Local engine workspace: E:/GZH-BuildLab/TASK-031/source.
- Branch: gzh/task-031-wwdebug-compatibility.
- EA base: 0a05454d8574207440a5fb15241b98ad0b435590.
- Engine HEAD: 9f2fa28bce5cab9317172137e9c740647cc259d9.
- Tree: 71cb6183a295571f72dc401ff3dadc438fbca5f4.
- Nine local compatibility commits, 71 cumulative modified source paths; live baseline unchanged during recovery per operator evidence.
- CMake SHA256: 39e0570efa57e824bbc1673377119323161c38bc46498cc1e856a61908072cd2.
- Shader helper SHA256: a70660125c0e7c9443c8bd43ba81812df319f965b67b6d97150bd28dd714fac9.

Completed: WWShade 23/23, WWAudio 19/19 static candidate, WWDownload 4/4. All four incremental Git bundles imported from exact EA baseline in isolated local recovery. 71 source postimages, 46 staged shader inputs and 14 shader outputs verified. Fresh integrated static build: 287/287 Westwood units (9/9 libraries), plus one Miles Loader unit; 288/288 x86 objects, 10/10 libraries, 0 errors, 518 warnings. Independent archive and artifact verification passed. This is Westwood static completion, not whole-engine or executable completion.

Final recovery archive:

- E:/GZH-BuildLab/TASK-031/checkpoints/GZH-TASK031-CP003.zip.
- 14663007 bytes; 66 entries; manifest 65/65 verified.
- SHA256: ea7586f42fe4297a93a01ede6bf5b751958d1ba397a206c5891e7e17910c02a4.
- Parent checkpoints: CP002, WWShade 06F, WWAudio 07F, WWDownload 08F. Preserve all evidence. See GZH-ENG-001.md v1.10.0 for full hashes, diagnostic inventory and implementation history.

Open gates: warning remediation, final executable and Miles linkage, trusted DLL resolution, mandatory exports, ABI/callbacks, stream capacity/filter routing/device reopen/failure-retry, registry behavior, DirectX/licensing, graphics/audio/video and full original gameplay/offline/LAN/save/replay/synchronization regression. Off-host recovery and bit-for-bit reproducibility not established. No distribution or production authorization. Do not publish engine source, binaries, SDK, proprietary DLLs or recovery archives in canonical documentation PR.

Migration 009 remains the last evidenced database baseline. GZH-DEV-01 last evidenced OFF; no fresh health probe or VM/database/service/infrastructure changes. TASK 029 Increment 02 deferred; Ranked remains locked.

Documentation branch: docs/task-031-cp003-acceptance. Commit, push, PR review, separate Product Owner merge approval and remote main verification pending. No new governance decision or AGENTS.md modification required for this evidence update.

Next exact step after documentation merge verification: proposed TASK 031.09 read-only audit of official EA GameEngine/RTS Release DSP and linker dependency inventory, remaining libraries and build order. Select the next independent target only after review. Do not repeat accepted Westwood builds without cause. Earlier CP002 and intermediate pending statements are historical; all runtime and release gates remain open.

## TASK 031.11F — Current Continuation Checkpoint

Date: 2026-12-01. Supersedes earlier pending CP003 merge and next-step statements for current continuation only. Canonical base f2a7625f9f9f170853c97e615d1732ddced76b26 (PR #22 merged). Documentation review branch docs/task-031-benchmark-architecture; commit, push, review, separate merge approval and remote verification pending at preparation.

Engine workspace E:/GZH-BuildLab/TASK-031/source; branch gzh/task-031-wwdebug-compatibility; last evidenced HEAD 9f2fa28bce5cab9317172137e9c740647cc259d9, tree 71cb6183a295571f72dc401ff3dadc438fbca5f4. Nine local compatibility commits. CP003 288 units/10 libraries recovered; TASK 031.10F adds one EABrowserDispatch unit, aggregate 289 units/11 libraries, not whole engine or combined recovery. Current promoted CMake SHA256 fcb8f2796da1a9fcfb6a50ba24be70c7f37f0ca269960a5dd26ddefcd5c34c9c. Preserve staged browser IDL in recovery. See GZH-ENG-001 v1.11.0 for evidence hashes and limits.

DEC-0096: Variant B independently authored Benchmark approved; original C ABI, real measurements and mandatory calibration. Legacy calibration probe no fresh result; original installed binary provenance unverified. No Benchmark implementation yet; no fabricated scores. DEC-0097: accelerated workflow approved; batch related actions and documentation, parallelize independent work within approved scope; preserve all mandatory rules and material approval gates.

Next exact step after documentation merge verification: isolated measurement-engine specification, implementation and tests without publishing uncalibrated scores as legacy indices; independent Compression dependency/provenance review may proceed in parallel. Revalidate engine/configuration pins before changes. Product Owner approved optional bounded Codex execution within DEC-0097 after this documentation checkpoint closes; this supersedes the earlier no-Codex instruction only within this approved scope. First proposed Codex task: isolated Benchmark raw measurement engine and tests, not legacy normalization or integration. Require a pinned baseline, disjoint worktree, incremental on-disk task state/diffs/logs, explicit acceptance and interruption recovery; no automatic merge. If usage is exhausted, continue through ChatGPT and operator tools using preserved evidence without waiting for reset. Compression review remains independent. Preserve CP003/09B/10F/11A/11C evidence. Full linkage, off-host recovery, runtime and DEC-0090 regression gates open. No engine code, binaries, SDKs or recovery archives in canonical PR. Migration 009 last evidenced; GZH-DEV-01 last evidenced OFF, no fresh health check; TASK 029 Increment 02 deferred, Ranked locked. No service, database, paid infrastructure or production change.

## TASK 031.12 - Parallel Engineering Continuation

Date: 2026-12-01. Authority: DEC-0094/0095/0096/0097.

PR #23 merged and verified. Canonical base before this clarification: e4cf281257aebb2855b72a7283a65d91ac5c0fb0.

Engine HEAD remains last evidenced at 9f2fa28bce5cab9317172137e9c740647cc259d9; tree 71cb6183a295571f72dc401ff3dadc438fbca5f4.

Track A: TASK 031.12A Codex onboarding stopped at a governance responsibility conflict. No worktree, implementation, build or measurements created. Blocker archive GZH-TASK031-12A-BLOCKED.zip SHA256 323f91ac899339c0d4ba72d607387e628aefb45f36b892a78180e540f1f51ccc. Archive CRC and six manifest hashes independently verified; separate TASK_STATE.md matches archived state.

Product Owner approved DEC-0097 responsibility clarification. ChatGPT and Operator handle canonical documentation synchronization and publishing; Codex handles local candidate implementation and evidence. No mandatory AGENTS.md rule waived. Resume the existing assignment only after clarification merge and verification, baseline revalidation and completion of onboarding.

Track B: TASK 031.12B.01 Compression source audit completed. Evidence SHA256 742e99dbdc40ddd37dd88d02227b50ac5624c665cb50d70ee0d9256e64b245eb. TASK 031.12B.02 isolated EAC configure and build exit codes were zero per operator evidence; nine source units compiled. Artifact validation remains pending due to a compiler flag spelling check defect. Evidence SHA256 e67b94f3f2df42ab4b20b68e2c56c14f2d2fc21926d688d6b3d9e0cd368bd236. Next step: existing artifact verification using TASK 031.12B.02-R2; no unnecessary rebuild.

Benchmark legacy calibration remains blocked. No uncalibrated legacy scores, game integration, runtime acceptance, production release, external dependency adoption or engine publishing authorized.

Migration 009 remains last evidenced. GZH-DEV-01 last evidenced OFF; no fresh health check. Ranked remains locked. No service, database or infrastructure changes.

## TASK 031.12 - Parallel Candidate Validation

Authority: DEC-0094/0095/0096/0097.
Date: 2026-12-01 (Asia/Yerevan).

PR #24 merged at 7e511a1f3368fd944bc633d65bb886f0c7c50ff5.
DEC-0097 responsibility clarification is active.

### Independent Benchmark

Codex candidate commit:
fa79bc8837d93c4621038c28126a45ada0f5c3ff

Engine base:
9f2fa28bce5cab9317172137e9c740647cc259d9

Eleven new files under GZH/Benchmark.
Independent source review and Linux Clang tests passed.
Independent Windows x86 Release build and 12/12 tests passed.
Original and independent artifact inventories: 10/10 each.
Five static library members verified for each build.
All ten corresponding binary hashes differ; bitwise
reproducibility is not established.

Candidate archive SHA256:
15b486753ff7a4478acb45a57af20056828d2580b1b253e27b1f8df9a808ff42

Independent R2 archive SHA256:
732696c4e6447d87334100d9702a1d07c2be79d6c59375a0af0bcb103df0863d

Accepted as an isolated raw measurement candidate only.
Memory variability 15.41 percent exceeds the proposed
5 percent feasibility target.
Legacy calibration remains blocked.
No RunBenchmark integration or legacy score publication.

### Compression

EAC static candidate: nine original EA units, x86.
Zero compiler errors; nine C4996 warnings.

EAC verified archive SHA256:
805c09b648c7502d0aafb248912fcd224cd0067743a4e84a7b5a9c4860e70e2e

Product Owner approved official ZLib 1.4 as a controlled
static dependency candidate on 2026-12-01.
Preserve Z_PREFIX, formats, licensing and compatibility gates.

Official source ZIP SHA256:
38bc7ed1c8ac3c870a159623deacf74a46c393ae1ad23f1dca1ed8e272deb058

ZLib candidate archive SHA256:
fe266a4e4ec4e6529562a8c5be4388d448255e8bd5bed334114acb6c2fb5662a

Fifteen x86 C units, zero compiler warnings/errors.
Prefixed symbols verified.
Operator API round-trip and short-buffer smoke tests passed.
Independent Linux/GCC historical interoperability:
162/162 tests passed between ZLib 1.1.4 and 1.4.
Windows x86 interoperability remains pending.
Historical 1.1.4 is research-only.

Aggregate inventory: 14 isolated static candidates,
318 library compilation units. Not a combined engine build.

No final CompressionManager integration, LZHL adoption,
legacy Benchmark calibration, game runtime acceptance,
production release or unauthorized engine publishing.

Current continuation:
- Track A: prepare bounded memory repeatability investigation.
- Track B: Windows x86 historical ZLib interoperability,
  then LZHL provenance and dependency specification.
- Preserve local Benchmark candidate branch and all evidence.
- Canonical documentation review, commit, push, PR approval,
  merge and remote verification remain mandatory.
- Migration 009 last evidenced; GZH-DEV-01 last evidenced OFF.
- TASK 029 Increment 02 deferred; Ranked remains locked.
- No VM, service, database or infrastructure changes.

## TASK 031.12 - Repeatability and Windows Interoperability

Authority: DEC-0094/0096/0097/0098.
Date: 2026-12-01 (Asia/Yerevan).

PR #25 merged and independently verified.
Canonical base:
e82614f233fe8a8e37833082cac228bc4bef31e9

### TASK 031.12A.02 - Memory Repeatability

Controlled investigation accepted.
30 measured launches, 750 raw samples and 90 workload
summaries. No failed or excluded measured launches.

Memory cross-run population CV:
- Default 24 MiB initial: 18.65 percent.
- Default 24 MiB interleaved: 22.13 percent.
- 48 passes: 11.65 percent.
- 15 samples: 11.19 percent.
- 2 MiB buffers: 1.87 percent.
- 32 MiB buffers: 15.37 percent.

The 2 MiB workload is cache-sensitive and not equivalent
to the 24 MiB default. One 2 MiB run reached 15.63 percent
within-run CV. Ten pooled default runs reached 21.04 percent
cross-run CV.

Retain the accepted implementation and default configuration.
The proposed 5 percent target is not a production threshold.
Further repeatability optimization is deferred.

Legacy calibration remains blocked.
No fabricated legacy scores or RunBenchmark integration.

Evidence SHA256:
b333714d501492a6628d207a91a697b9cafd1f99e7173e98f7277ae08abcff09

### TASK 031.12B.04-R2 - Windows ZLib Interoperability

Accepted within the tested synthetic data scope.

Windows x86/MSVC:
- ZLib 1.1.4 to 1.4: 81/81 PASS.
- ZLib 1.4 to 1.1.4: 81/81 PASS.
- Independent archived fixture verification: 162/162 PASS.
- Compression levels 1 through 9.
- Three payload sizes and three data patterns.
- R2 manifest: 517/517 verified.
- Nested R1 manifest: 36/36 verified.
- Artifact hashes: 19/19 verified.
- Recorded process exit codes: 330/330 successful.

Both static libraries were reused without rebuilding.
Historical library: 13 x86 COFF members.
Modern library: 15 x86 COFF members.
Both test executables verified as PE32 x86.

R1 failed because the compiler language override was
incorrectly applied to a static library input.
R2 separated compilation and explicit linking.

R2 evidence SHA256:
bfdf6d7aaa6897e262858701c97989672aba3bdd70deedc12313d93a544b4c68

Historical ZLib 1.1.4 remains research-only.
Modern ZLib 1.4 historical interoperability gate accepted.
CompressionManager integration remains pending.

No change to the aggregate inventory:
14 isolated static candidates and 318 library units.
Historical research and test helper units are excluded.

No combined engine build, legacy calibration, final
integration, runtime acceptance or production release.

Current continuation:
- Prioritize the first independent GameEngine executable.
- Prepare an isolated early GameEngine compilation probe.
- Audit the 578-unit GameEngine Release source inventory.
- Identify and group compiler and dependency blockers.
- Preserve all accepted engine and library baselines.
- Continue LZHL and remaining dependency recovery separately.
- No fake headers, fabricated implementations or skipped
  required source units to obtain a misleading build PASS.
- GameEngineDevice, final linkage and runtime regression
  remain separate mandatory stages.
- Migration 009 last evidenced.
- GZH-DEV-01 last evidenced OFF.
- TASK 029 Increment 02 deferred; Ranked remains locked.

## TASK 031.13A - GameEngine Compilation Diagnostics

Date: 2026-12-02 (Asia/Yerevan).
Authority: DEC-0091/0094/0095/0096/0097/0098/0099.

PR #26 merged and independently verified.
Canonical base:
e35033d499da2c444110e8f2e9936d437c302413

### Early compilation probe

Original EA DSP inventory: 583 entries, five explicit
Release exclusions, 578 required translation units.

Windows x86 C++20 Release configuration: PASS.
MSVC 19.44.35228.0, dynamic CRT /MD.

Actual compile-only results:
- Attempted: 578/578.
- Successfully compiled: 0.
- Failed: 578.
- Unattempted: 0.
- Error lines including cascades: 35258.
- Warning lines: 1734.
- Usable GameEngine objects: 0.

Shared blocking diagnostics:
- C2084 placement array allocation conflict.
- C2039 legacy hash_map template incompatibility.
- C1003 compiler diagnostic termination.

The BitTest macro collision and TerrainLOD declaration
remain separately scoped issues.

Four missing GameSpy public headers were witnessed.
The 34 potentially affected units are lexical findings,
not a verified full compilation failure count.

PreRTS.h candidate uses standard fstream and removes
the scoped-unused mapicode.h include.

Local diagnostic candidate:
d119e973e4b123040c5850531cb46ba2600b230e

Probe evidence SHA256:
30631abd90aea7bde42a36b147ae9b9a2fa3c13c1104e8ecffbc1cd67d84649e

### TASK 031.13A-R2 - Placement Allocation

Local candidate:
00cf63c602ba46178cf4d5179a690fb758e0affd

Candidate tree:
acfd0f4e05be37855f3c5ee9456d381ead766d92

Source patch SHA256:
909a2d67a84aa8b323fddd35d2cf21aea1a3c5bc8492a1c9cb21a201bbda6fc9

The narrow GameMemory.h correction guards duplicate
non-allocating array placement overloads when supplied
by the installed MSVC CRT.

Reported Windows x86 isolated test results:
- Release: 6/6 PASS.
- Release with debug allocation macro: 6/6 PASS.

Four representative GameEngine units emitted zero
C2084 and zero C5043 diagnostics after the correction.

All four remain blocked by C2039.
No usable GameEngine objects were produced.

Accept the placement correction as a local candidate
within the tested toolchain and isolated test scope.

The actual linked engine allocator has not been tested.
Architecture and execution evidence relies on the
preserved dumpbin and execution logs.

R2 evidence SHA256:
59c3beb2208b09eb656ccffd048b1bfae5462dbb62805f27066f0a0f83dda731

### GZH-DEC-0099 - Hash Container Architecture

Product Owner explicitly approved Variant A:
GZH Internal Compatibility Adapter.

Fourteen active Zero Hour hash map aliases were identified.
Four snapshot payloads emit entries in traversal order.
No direct hash traversal dependency on multiplayer CRC
was established by the inspected source paths.

Preserve historical content hashing, integral conversion,
allocator ownership, iterator behavior, node/reference
stability, growth and traversal semantics.

Historical reference fixtures and mandatory runtime
savegame, replay, synchronization and ABI gates remain.

Do not modify the sibling Generals tree as part of this
Zero Hour compatibility assignment.

No external STLport adoption, final container acceptance,
GameEngine static library creation or executable linkage.

Aggregate accepted foundation inventory remains:
14 isolated static candidates, 318 library units.

Current continuation:
- TASK-031.13A-R3: implement the approved independent
  legacy HashMap compatibility candidate in isolation.
- Verify historical reference provenance and golden fixtures.
- Validate hashing, allocation, iterators and traversal.
- Compile representative genuine GameEngine units.
- Attempt the complete 578-unit compile-only graph when
  the shared container blocker is resolved.
- Preserve all remaining errors and dependency blockers.
- Continue LZHL and remaining dependency recovery separately.
- No fabricated SDKs, gameplay stubs or legacy scores.
- Legacy Benchmark calibration remains blocked.
- Final CompressionManager integration remains pending.
- Migration 009 last evidenced.
- GZH-DEV-01 last evidenced OFF; no fresh health check.
- TASK 029 Increment 02 deferred; Ranked remains locked.
- No infrastructure, production or distribution changes.

## TASK 031.16 — Current continuation checkpoint (2026-12-03, Asia/Yerevan)

- Last operator-verified canonical main: `cfb03c02cb3c65d55268466f4973a1620366ea89`, PR #27 merged, clean local/main and live remote matched, no open PRs at preflight. Documentation review branch proposed: `docs/task-031-16-independent-online-checkpoint`. Commit/push/PR/merge not performed at preparation; separate Product Owner merge authorization required.
- Accepted local engine baseline: `2fd4e60180fad4203246d36e8842ea7aaeddea4a`, tree `dc2fef9a0558f2032f85e048b5ccda849527b0b4`, branch `gzh/task-031-16-integrated`. Local lab `E:/GZH-BuildLab/TASK-031`; evidence `evidence/task16`; verify exact worktree path via git worktree list before any write. Protected CP003 checkout and prior accepted worktrees retained; no canonical engine upload.
- TASK 031.13A P1C: 544/578 Engine units; 34 GameSpy first missing-header blockers. TASK 031.13B and 031.14 A: research only; no SDK adoption. B R04 95/102 superseded by 031.15 Device/media 102/102 slots (103 objects). C-P2 LZHL scoped local link/test acceptance; 031.16 integrated EAH/NOX fixes tested. D resource/debug/profile/version helpers retained, version inputs open. Raw Benchmark 12/12 reported tests, no calibrated legacy adapter. Detailed pins, hashes, acceptance boundaries and residual obligations: GZH-ENG-001 v1.15.0.
- Integrated archive `GZH-TASK031-16-INTEGRATED-CANDIDATE.zip`, SHA-256 `060a5dca2f28bf24ce706765dd95d2b876533cb5a381455de4f0f7f1f1a2c363`; prior manifest 145/145 verification. Integrated library counts 544 Engine, 103 Device, 14 Compression, five raw Benchmark. Tracked compilation inventory 964/998 = 96.59%, not total project completion. No final RTS.exe; diagnostic link LNK1120, 256 unique unresolved / 705 occurrences. WinMain missing SafeDisc header; preserve protection and lawful launch path. DirectX final-use inputs, CameraShaker allocator, RunBenchmark calibration, version metadata, historical EA NOX interoperability and actual game regression open.
- Product Owner approved independent EA engine -> independent interfaces -> GZH Online SDK -> GZH Backend. Historical SDK search stopped; no community code adoption outside existing narrow Miles exception. Full original startup (splash, EA animation, complete cinematic with synchronized audio, original skip behavior, loading, animated menu/music and clean exit) mandatory, subject to existing rights constraints. No launcher GUI. Preserve original Single Player, Skirmish, LAN, replay/save, balance and native Online requirements. Original user video is a visual reference, not authenticated build identity or runtime evidence for this candidate.
- DEC-0097 remains authoritative: ChatGPT prepares specifications, independently authored candidates and review; Operator executes local scripts/canonical Git; optional Codex owns disjoint bounded work only after checkpoint closure. Do not wait for quota reset. No concurrent edits to shared checkout/paths; exact baseline and reviewed diff required. No Codex task started in this preparation. Future repository separation is conditional only; no new repo created or source uploaded. Existing private-repository requirement retained; visibility must be verified before sensitive content publishing.
- Changed canonical documentation paths in candidate: GZH-ENG-001.md, GZH-PROJECT-HANDOVER.md, Decision Register, new GZH-ONLINE-SDK-001.md. No SQL, service, game source, SDK, binary, archive or infrastructure changes. Last evidenced DB migration 009; GZH-DEV-01 OFF at last host check; PostgreSQL/Identity/Lobby last active at TASK029 acceptance; no fresh probe. Full backup restore open; TASK029 increment 02 deferred, Ranked locked, no trusted gameplay evidence or official MMR writer.
- Next exact step: review documentation-only patch and verify actual baseline, commit/push/PR using GitHub CLI, obtain separate merge approval, merge with reviewed head and verify local/remote main. Then begin proposed TASK-031.17 first core-separation slice in an isolated worktree pinned to 031.16. Inspect actual PeerDefs.h, BuddyThread.h, Recorder.cpp, UserPreferences.cpp, GameLogic.cpp, CommandXlat.cpp and declaration/definition consumers; implement only evidence-backed provider-neutral extraction, compile affected originals and reverse include closure. See GZH-ONLINE-SDK-001 for scope and stop conditions. Independent remaining link issues can proceed with disjoint ownership and authorization. Do not re-run completed audits or invent recovered unit counts. No runtime launch before approved lawful build/test gate.

### Repository visibility clarification

- DEC-0107 approved by Product Owner on 2026-12-03.
- Canonical repository PUBLIC; temporary exception to DEC-0009.
- Final PRIVATE requirement retained; restoration date pending.
- Reviewed documentation-only publication authorized.
- No engine source, binaries, SDKs, recovery archives,
  secrets or private player data publication authorized.
- Visibility was not changed during this checkpoint.
- Documentation merge and remote verification remain pending.


---

## 2026-12-04 - TASK-031.17A through 17N continuation

### Checkpoint authority

This section supersedes older immediate-next-step statements
where they conflict with the current TASK-031 implementation.
Historical requirements and decisions remain preserved.

Canonical pre-update main:
427e239dab7092f77342d9c7b5720159452974cd

This is a documentation-only checkpoint. Engine implementation
and build evidence remain in the isolated local BuildLab.
Do not infer that local engine commits exist on canonical GitHub.

Evidence status is based on operator logs and previously reviewed
local candidate/evidence packages. Full independent RTS linking
and native game runtime have not been demonstrated.

### Engineering coverage

- Foundation: 318/318 tracked units.
- GameEngine: 563/578 tracked original units.
- GameEngineDevice: 102/102 tracked units.
- Combined: 983/998 tracked units (98.50%).
- Recovered original GameEngine units: 19/34.
- Remaining original GameEngine units: 15.
- Last measured unique linker blockers: 256.
- Coverage is cumulative compilation evidence, not game readiness.
- A fresh consolidated link measurement is required.
- Independent RTS.exe: not produced.
- Original startup sequence: not yet demonstrated.
- Codex usage for this continuation: zero.

### Accepted local implementation stages

17A:
Core Online boundary; Recorder, UserPreferences,
GameLogic and CommandXlat compilation.

17B:
LAN/UI dependency separation; NetworkDirectConnect,
Diplomacy and LadderDefs compilation.

17C:
Menu boundary; Shell, GameSpyOverlay and
PopupLadderSelect compilation.

17D:
Lobby UI boundary; WOLMapSelectMenu and
PopupJoinGame compilation.

17E:
Host/loading boundary; LoadScreen and
PopupHostGame compilation.

17F:
Locale boundary; WOLLocaleSelectPopup compilation.

17G:
Independent asynchronous WinHTTP transport.
Direct loopback HTTP contract: 13/13 PASS.
Product Owner approved Direct HTTP First,
Explicit Proxy Deferred.
External HTTPS and production transport remain open.
Previous explicit proxy failures remain historical evidence.

17H:
Native menu HTTP bridge: 12/12 PASS.
MainMenu, OptionsMenu and MainMenuUtils compilation.
Owner-thread result processing and bounded response handling.

17I:
Independent Identity Worker.
Linux fixture: 14/14 PASS.
Windows x86 fixture: 14/14 PASS.
Real development Identity API: 12/12 PASS.
PostgreSQL correlation: 6/6 PASS.
Registration, Argon2id format, authentication,
native profile mapping, presence and logout verified.
Test session revoked; no remaining active test session.

17J-R2A:
Native Login UI boundary separation.
WOLLoginMenu compilation: PASS.
Earlier R1 compilation failure and R2 branch
configuration failure preserved.
Accepted local commit:
f9390ff3a2d511506dd83cdf1d6c7da034cfaa51
Tree:
0b347ae674a2f37ed746a78fdade6640d0398a98

17K:
Authenticated Identity and Lobby Worker.
Linux Identity/Lobby fixtures: 14/14 and 16/16.
Windows x86 Identity/Lobby fixtures: 14/14 and 16/16.
Real two-player development Lobby API: 14/14 PASS.
PostgreSQL correlation: 10/10 PASS.
Two independent identities, presence, discovery,
room creation, guest join, host transfer, room closure
and both logouts verified.
Two test sessions revoked; zero active test sessions.
Closed test room has zero remaining members.
These tests do not establish multiplayer gameplay.

17L:
NativeOnlineSession controller.
Linux functional runtime: 14/14 PASS.
Windows x86 compile/link/idle runtime: PASS.
Accepted local commit:
79d16518754c0e0b98f3a7c32d399672f5422f1c
Tree:
2603a592ae799cbdab2949afca1bef2e43e52a8f

17M-R1:
NativeOnlineLifecycle bridge.
GameEngine and Win32GameEngine compilation: PASS.
Lifecycle probe: Linux 10/10 and Windows 10/10 PASS.
RTS CMake configuration: PASS with empty integration manifest.
Normal and minimized-window update hooks added.
Lazy initialization preserves offline admission behavior
at the isolated bridge level.
Full game offline/LAN regression remains pending.
Accepted local commit:
906876c67ed24ec54e27667bd4da4e7dd2206e8a
Tree:
491b576486471330fb8a722ac60ae2fe0469e8d7
Branch:
gzh/task-031-17m-engine-lifecycle-r1-local
Evidence archive:
GZH-TASK031-17M-R1-LOCAL-EVIDENCE.zip
SHA256:
4e936ec09b34c9f18adabd095924be384f4961c283098838dada8d187a989ad5

### Current continuation - 17N-R1

STATUS: CANDIDATE PREPARED; WINDOWS VALIDATION PENDING.

Do not mark 17N accepted before reviewing Windows evidence.

Candidate:
GZH-TASK031-17N-R1-LOCAL-CANDIDATE.zip
SHA256:
e102e8cbe8cf87c7516a9c9300fb3edb89b6b88e82bea744836b2cabd3224a48

Candidate branch:
gzh/task-031-17n-native-login-r1-local

Changed source files:
- WOLLoginMenu.cpp
- MainMenuUtils.cpp
- NativeOnlineLifecycle.h
- NativeOnlineLifecycle.cpp

Candidate scope:
- Connect original registration/login callbacks to the
  first-party NativeOnlineSession.
- Remove legacy provider initialization from the profile
  menu entry path.
- Stop reading and writing the legacy GameSpyLogin.ini
  credential cache from the modified Login UI.
- Preserve registration as distinct from authentication.
- Require confirmed profile, presence and lobby snapshot.
- Suppress abandoned login results and revoke sessions.
- Do not manufacture legacy Peer login success.

Previously reported Linux adapter checks: 19/19 PASS.
Additional Linux idle checks: 3/3 PASS.
These results do not establish Windows UI compilation
or whole-game runtime.

Known candidate limitations:
- Existing EA patch-check condition remains.
- Temporary development confirmation dialog instead
  of the unintegrated Welcome Menu.
- Remember Password disabled pending secure storage.
- Anonymous login not implemented in this flow.
- Windows compilation and UI runtime remain pending.

### Exact next operator action

1. Retrieve the existing 17N candidate ZIP.
2. Verify SHA256 against the value above.
3. Extract into a new directory.
4. Run Run-Task17N.ps1 with -ApproveLocalOnly.
5. Preserve and upload:
   GZH-TASK031-17N-R1-LOCAL-EVIDENCE.zip
6. Independently review evidence before acceptance.
7. Continue Native Welcome and Lobby UI integration,
   then remaining original compilation and linker blockers.
8. Consolidate build artifacts and produce a legitimate
   independently linked RTS.exe.
9. Validate original startup and offline/LAN behavior,
   then actual native Online authentication and gameplay.

Do not regenerate successful 17I or 17K test accounts.
Do not repeat accepted isolated fixture suites merely
to re-establish context.

### Backend and development state

- Last evidenced migration baseline: 001-009.
- No new deployment or migration in TASK-031.17.
- Development Identity and Lobby APIs were available
  during the latest real backend witness.
- PostgreSQL 16.15 database correlation passed.
- Synthetic accounts and historical audit records remain.
- Current service uptime must not be inferred.
- Local SSH forwarding may remain open.
- No production deployment or paid infrastructure approved.

### Remaining architectural gates

Native Welcome/Lobby UI still requires real group-room,
chat, statistics and compatible session data.
Do not substitute fabricated legacy events.

Complete actual Engine linking, original startup,
offline/Skirmish/LAN regressions, authenticated Online
UI and gameplay, P2P/relay transport, matchmaking,
trusted lifecycle/replay capture, anti-cheat and rating.

Preserve original presentation and gameplay behavior.
No unauthorized protection bypass or third-party
credential redirection.
No copying third-party community implementations.
Ranked remains locked until approved eligibility,
trusted result and rating gates are implemented.

### Continuity and repository governance

Read AGENTS.md, the canonical decision register,
GZH-ENG-001, GZH-ONLINE-SDK-001 and this latest handover
section before resuming in a new conversation.

Do not restart earlier audits, infrastructure setup,
database migrations or accepted compilation stages.

Keep engine sources, binaries, local recovery archives,
credentials and private data out of the public canonical repo.

Canonical GitHub read access was verified at this checkpoint.
Connector branch creation returned HTTP 403.
Use the approved local Git and GitHub CLI workflow.

This documentation records pre-commit state.
Verify the actual resulting commit, remote branch and PR.
Product Owner merge approval remains separate.

---

## TASK-031.17N-R1-LOCAL - Accepted Windows Validation

Date: 2026-12-04.

This section supersedes the earlier pending 17N Windows
validation status and immediate execution instructions.

STATUS: ACCEPTED FOR NATIVE LOGIN UI SOURCE COMPILATION,
BRIDGE LINK AND ISOLATED WINDOWS IDLE RUNTIME VALIDATION.

Accepted local commit:
60c32f9db6530323ffd02fcaf88a8ea49a3110f1

Tree:
060a83edefe2d56d876e9144e4e33c7ccf5de4aa

Parent:
906876c67ed24ec54e27667bd4da4e7dd2206e8a

Branch:
gzh/task-031-17n-native-login-r1-local

Evidence:
GZH-TASK031-17N-R1-LOCAL-EVIDENCE.zip

Archive bytes: 199295.

SHA256:
1ea14efaa8d51f6e6c07815f92c86f2cf785b3b16dfb9f07647d38cb5af42fb3

Independent evidence review:
- ZIP CRC PASS.
- Evidence hashes 13/13 MATCH.
- Build artifact hashes and sizes 4/4 MATCH.
- Original unit object and log hashes 4/4 MATCH.
- Candidate patch SHA256 MATCH.
- Three COFF x86 objects verified.
- Two PE32 x86 executables verified.
- Static library contains the archived lifecycle object.

Windows MSVC x86 Release C++20 validation:
- Configure PASS.
- Bridge build and link PASS.
- WOLLoginMenu compilation PASS.
- MainMenuUtils compilation PASS.
- Zero compiler errors; five warnings.
- NativeLoginProbe idle checks 3/3 PASS.
- No GP/Peer/GHTTP/GStats SDK headers observed
  in the two original unit compilation logs.

Previously reported Linux functional checks:
19/19 PASS; additional idle checks 3/3 PASS.
No repeat Linux or backend validation performed.

Prior archive and accepted dependency verification
is recorded by the Windows runner; the prior archive
contents were not independently revalidated here.

Full Windows authentication, actual game UI runtime,
full Engine linking and original startup remain open.
LifecycleProbe.exe was linked, not executed in this run.

Known limitations retained:
- Existing EA patch-check condition.
- Temporary development confirmation dialog.
- Secure credential persistence not implemented.
- Anonymous login not integrated.
- Final RTS integration manifest and link pending.

Coverage remains 983/998 tracked units:
Foundation 318/318, Engine 563/578, Device 102/102.
No duplicate counting of recompiled original units.

Last historical linker inventory: 256 unique symbols.
Fresh consolidated link measurement remains required.

Backend:
No new backend requests reported by the runner.
No new migrations or deployment.
Migration 009 remains the last evidenced baseline.
Current service uptime not independently established.
Ranked remains locked.

No Codex use, engine publishing or production changes.

Next proposed engineering slice:
TASK-031.17O - Native Welcome UI integration.

After canonical documentation merge and verification,
inspect the accepted 17N source and actual Welcome UI
callbacks, lifecycle transition and NativeOnlineSession
snapshot contracts in read-only scope.

Preserve authenticated session ownership during transition.
Do not fabricate legacy provider readiness or events.
Determine actual required backend capabilities and
separate unsupported chat, group-room and statistics
operations from verified session functionality.

Do not repeat accepted 17I/17K backend validation.
No implementation before the affected source contracts
and exact integration scope are reviewed.

Subsequent gates:
Native Lobby UI, remaining 15 original Engine units,
consolidated linkage, independently linked RTS.exe,
original startup, offline/LAN regression and actual
Native Online gameplay.

Engine sources, binaries and recovery archives remain
local under DEC-0107. Canonical publication is
documentation-only, with separate PR merge approval.

---

## TASK-031.17O - Accepted Native Welcome Checkpoint

Date: 2026-12-04.

This section supersedes the previous immediate-next-step
instructions where they conflict with TASK-031.17O progress.

Canonical pre-update main:
22071e9c0d03dca6376cb6e23eb455ef387addc2

PR #29 was merged and independently verified.
The previous 17A-N canonical checkpoint is closed.

### Acceptance scope

TASK-031.17O.03A:
ACCEPTED FOR SESSION HANDOVER BRIDGE FUNCTIONAL
VALIDATION AND WINDOWS PRODUCTION LINK/IDLE PROBE.

TASK-031.17O.03B-R2:
ACCEPTED FOR ORIGINAL WELCOME UI SOURCE COMPILATION
AND CALLBACK SYMBOL VERIFICATION ONLY.

Actual game UI runtime, full Engine linking and
independent RTS.exe remain pending.

Do not interpret source compilation acceptance as
successful in-game authentication or navigation.

### TASK-031.17O.03A - Native Welcome Session Handover

Accepted local commit:
0a10dc568b7a540891036ceecfd19f8c11d0f018

Tree:
07a7239225e7eb70979662baaf04e12ed4fda14b

Parent:
60c32f9db6530323ffd02fcaf88a8ea49a3110f1

Branch:
gzh/task17o-welcome-handover-r1-local

Worktree:
E:/GZH-BuildLab/TASK-031/worktrees/task17o-welcome-handover-r1-local

Commit scope:
NativeOnlineLifecycle.h and NativeOnlineLifecycle.cpp.
Two files, 66 insertions and one deletion.

Implementation:
- Explicit bounded login-to-welcome ownership transfer.
- Ordered begin, release and claim operations.
- Duplicate and premature transfer rejection.
- Existing authenticated session preservation.
- Cancellation, logout and readiness-loss handling.
- Unclaimed handover expiration and session cleanup.
- Preliminary handover timeout: 10 seconds.
- NativeOnlineSession implementation unchanged.

The timeout is an engineering parameter, not an
approved final Product requirement.

Linux C++20 functional fixture: 38/38 PASS.
Windows x86 Release functional fixture: 38/38 PASS.
Production static library linkage and idle probe: PASS.
Two PE32 x86 executable headers independently verified.

The functional fixtures use a test-only worker.
They do not constitute real backend revalidation
or original game UI runtime acceptance.

Accepted lifecycle library:
gzh_native_online_lifecycle.lib

Bytes: 93478.

SHA256:
1fc360e6adc580db9ec3540e54f9ed3111b5df2b05b6c051dd1a8eb91bd2d687

Original candidate:
GZH-TASK031-17O-03A-LOCAL-CANDIDATE.zip

SHA256:
1203e925a72d3f78516eb8c69e1d9e50d895d330e8c01b3d233ec6a615baf340

Original failed Windows evidence:
GZH-TASK031-17O-03A-LOCAL-EVIDENCE-20261204-163607-883451.zip

SHA256:
db630a62bb84f49c9de50b0af3943295b1de403fce6be36541e7bb07bb358150

Failure cause:
Raw postimage SHA256 mismatch caused by LF/CRLF
checkout representation.

Recovery preserved the original C++ patch and
continued from the existing isolated worktree.
Canonical, normalized and filtered blob verification
passed without changing Git configuration.

Accepted recovery evidence:
GZH-TASK031-17O-03A-RECOVERY-EVIDENCE-20261204-164103-112223.zip

Bytes: 68389.

SHA256:
927428c17f7fe64883ef91fc01fc34e343d89d15c4db1078311bc6b8eba04807

Independent evidence integrity: 16/16 MATCH.

### TASK-031.17O.03B-R2 - Original Welcome UI

Accepted local commit:
cdf2ae8eb42b869187180e14330a9b69b2518bf2

Tree:
1da9c63ae7fc78a5c0d08adb94b5ab37c8f842ad

Parent:
0a10dc568b7a540891036ceecfd19f8c11d0f018

Branch:
gzh/task17o-welcome-ui-r1-local

Worktree:
E:/GZH-BuildLab/TASK-031/worktrees/task17o-welcome-ui-r1-local

Commit scope:
- WOLLoginMenu.cpp
- WOLWelcomeMenu.cpp
- Shell.cpp

Three files, 259 insertions and 863 deletions.

Source changes:
- Connect Login callbacks to the accepted handover API.
- Replace the temporary successful-login dialog
  with an original Welcome screen transition path.
- Retain original WND and Shell navigation design.
- Introduce native session claim and identity display.
- Introduce Back/Escape and session cleanup paths.
- Add targeted Welcome layout-load failure handling.
- Disable unsupported controls temporarily.
- Do not fabricate legacy statistics or readiness.
- Preserve externally required callback signatures.

NativeOnlineLifecycle and NativeOnlineSession
source files remain unchanged from 03A.

Original R1 candidate:
GZH-TASK031-17O-03B-R1-LOCAL-CANDIDATE.zip

SHA256:
244105697fafca2e91de83e89b26592d8c0295842e9d1aed471f42979783ee48

Original R1 failure evidence:
GZH-TASK031-17O-03B-LOCAL-EVIDENCE-20261204-170307-082671.zip

SHA256:
e1556cbcf5d127551d2964f18f8db4e0c14d514f91ed1333fc203d9eb4b79b85

R1 Login compilation passed.
Welcome compilation failed with MSVC C2440:
cannot convert from Int to NameKeyType.

R2 corrected buttonBackID to Int.
The successful Login object and compiler log were
reused and independently verified byte-for-byte.

R2 recovery candidate:
GZH-TASK031-17O-03B-R2-RECOVERY.zip

SHA256:
819dcf62000dfd505cbc56886af81c92a06224f987cd0d0d7fa6d9acbfcc0ef6

Accepted R2 recovery evidence:
GZH-TASK031-17O-03B-RECOVERY-EVIDENCE-20261204-170623-859990.zip

Bytes: 136083.

SHA256:
71bd3df074fa82a04a64da109efe5ed840417053baa51fcd65ad7016246720a7

Independent evidence integrity: 19/19 MATCH.
Three source postimage Git blobs verified.
Three source postimage SHA256 hashes verified.
Forward and reverse patch applicability verified.

Windows MSVC x86 Release C++20:
- WOLLoginMenu.cpp: PASS; reused R1 object.
- WOLWelcomeMenu.cpp: PASS.
- Shell.cpp: PASS.
- Three x86 COFF objects independently verified.
- Zero errors and four compiler warnings.
- No legacy SDK include hits in these compiler logs.
- Nine required Welcome callback definitions verified.

Object inventory:

WOLLoginMenu.obj
Bytes: 174447.
SHA256:
d0124c9d2ba6fac5cd33c6a6c3c157e420846202a4e5f11f4b16f65aef16b978

WOLWelcomeMenu.obj
Bytes: 63158.
SHA256:
e502c1b5de39a738fd654292a9f945728155b153ab3cddfb2aabf3ee6558cc73

Shell.obj
Bytes: 67753.
SHA256:
ba39c6efe828118d03028f26bf2e21d5d674ed84068d699dbaabfd6c83bec837

Accepted source Git blobs:

WOLLoginMenu.cpp:
7fc0e6c49111af33dd6413363e8d8b055e26509e

WOLWelcomeMenu.cpp:
725c5c9e720f2f946b4a3911177bd38321e58c79

Shell.cpp:
4f470bdfcf7bac0d91e5185aaa76160432144b26

Operator checkpoint preflight:
- Accepted HEAD and tree PASS.
- Parent relationship PASS.
- Three source blobs MATCH.
- Exact three-file commit scope PASS.
- Git diff whitespace PASS.
- Clean local Engine worktree.
- Canonical local and live remote HEAD matched.
- Canonical repository PUBLIC.
- Zero open Pull Requests.

The canonical PR count check initially failed due
to PowerShell empty-array handling.
Direct GitHub API count confirmed zero open PRs.
The corrected operator preflight passed.

### Outstanding Welcome runtime obligations

The original WND resource has not been demonstrated
in the independent executable runtime.

Engine filesystem contracts support loose files
and archive filesystem resources.

Verify actual WND resource resolution, layout parsing,
callback bindings, animation timing and Shell stack
behavior during subsequent lawful runtime validation.

The targeted NULL-layout recovery path does not
establish complete parser-level failure safety.

Actual authenticated Login-to-Welcome navigation,
Back/Escape, readiness loss and session revocation
must be demonstrated in the original game UI.

Unsupported Custom Match, Quick Match, Friends,
My Info, Ladder, MOTD and statistics are not
accepted as complete product features.

Temporary control disablement is not a final
Product scope reduction.

### Cumulative engineering coverage

Foundation: 318/318.
GameEngine: 563/578.
GameEngineDevice: 102/102.
Combined: 983/998 tracked units (98.50%).

Remaining original GameEngine units: 15.
Recovered original units: 19/34.

No duplicate counting of recompiled original units.

The last historical linker inventory remains
256 unique unresolved symbols.
A fresh consolidated link measurement is required.

Compilation coverage is not total project completion.

Independent RTS.exe has not been produced.
Original startup and gameplay are not demonstrated.

### Backend and governance status

No new real backend validation in TASK-031.17O.
No database migrations or deployment performed.
Migration 009 remains the last evidenced baseline.
Current backend uptime is not independently established.

Ranked remains locked.

No Codex use.
No engine source or binary publication.
No paid infrastructure or production changes.
No new architecture decision approved.

DEC-0094, DEC-0097, DEC-0104, DEC-0105,
DEC-0106 and DEC-0107 remain authoritative.

The canonical repository is temporarily PUBLIC.
Publish reviewed documentation only.
Keep local Engine sources, binaries, recovery
archives, credentials and private data out of GitHub.

### Next proposed engineering increment

TASK-031.17P - Native Lobby UI integration.

Begin only after this documentation checkpoint
is reviewed, committed, pushed, merged with separate
Product Owner authorization and remotely verified.

Use the accepted 17O.03B-R2 local Engine commit:
cdf2ae8eb42b869187180e14330a9b69b2518bf2

Verify its exact tree and clean worktree before
creating a new isolated engineering branch.

First review actual original Custom Match Lobby
source contracts, Welcome navigation and existing
NativeOnlineSession and Lobby Worker capabilities.

Preserve authenticated session ownership during
Welcome-to-Lobby transition.

Use verified player and room snapshot data.
Use actual create, join and leave room operations.
Do not fabricate group rooms, chats or statistics.

Do not enable Quick Match or Ranked prematurely.
Do not repeat accepted 17I/17K backend validation
or accepted 17O functional fixtures without a
specific regression requirement.

Review exact affected source contracts and scope
before implementing the next candidate.

Subsequent mandatory gates:
- Remaining original compilation units.
- Consolidated artifact and link integration.
- Fresh unresolved-symbol inventory.
- Legitimate independent RTS.exe.
- Complete original cinematic startup.
- Single Player, Skirmish and LAN regressions.
- Save/load and replay regression.
- Actual Native Online UI and multiplayer gameplay.

The first independent executable remains the
primary engineering milestone.

This section records pre-commit documentation state.
Canonical commit, push, PR and merge verification
must be completed separately.

---

## TASK-031.17P - Native Lobby and Membership Checkpoint

Date: 2026-12-04.

Canonical pre-update main:
9efc044a317c33c050f8f39b1e5ce6d390924c42

PR #30 merged and independently verified.
TASK-031.17O canonical checkpoint is closed.

### Accepted local Engine checkpoints

17P.02-R1 - Bidirectional native session handover.

Commit:
7237c21ea8a72ad85a59ae30d2567dc74dece18a

Tree:
c7355bf89eef8db80fcb1bdc55a911921142592e

Parent:
cdf2ae8eb42b869187180e14330a9b69b2518bf2

Branch:
gzh/task17p-lobby-handover-r1-local

Linux functional fixture: 57/57 PASS.
Windows x86 functional fixture: 57/57 PASS.
Production library link and idle probe: PASS.
Four fixture sessions revoked once each.

Two lifecycle source files modified.
60 insertions, three deletions.

Evidence SHA256:
3baaf72e92187e7c6f4c1ccf164629ac8f3533d9b4aff7e7829bced0a67e7f0e

Independent evidence hashes: 18/18 MATCH.

Accepted lifecycle library SHA256:
7b1187db5b65c9a850a07416c515267baedec622445219cda29f9aa1538594ee

17P.03-R1 - Native Lobby Discovery UI.

Commit:
ec81fe5cfffc07ba68887acc742b6d6e13b180eb

Tree:
eee25d59fe8db812aef961df20e1309b83fbc4b2

Parent:
7237c21ea8a72ad85a59ae30d2567dc74dece18a

Branch:
gzh/task17p-lobby-render-r1-local

Accepted local worktree:
E:/GZH-BuildLab/TASK-031/worktrees/task17p-lobby-render-r1-local

Three original source files modified:
WOLWelcomeMenu.cpp, WOLLobbyMenu.cpp and Shell.cpp.

258 insertions, 1817 deletions.
Windows x86 Release compilation: 3/3 PASS.
Welcome and Lobby callback symbols: 18/18 verified.
Zero compiler errors; four warnings.

Evidence SHA256:
b729bf87451280391ab5e58e6c9e562c04cd24689b4063185de022f281d3152d

Independent evidence hashes: 19/19 MATCH.

Operator local HEAD, tree, parent, source blobs
and exact change scope verified.
Accepted worktree clean.

Implementation includes native Custom Match navigation,
player and room discovery rendering, asynchronous
Refresh, Back/Escape and bounded session ownership
transfer to and from Welcome.

Host and Join remain temporarily disabled.
No actual game UI runtime acceptance.

Known deferred linker dependency:
TheLobbyQueuedUTMs and its legacy PeerResponse
consumer in WOLGameSetupMenu.cpp.

No fabricated legacy events or SDK types.

### Approved membership architecture

Product Owner approved Variant C on 2026-12-04:
Authenticated Room Membership Query.

TASK-031.17P.04A.01 specifies:
GET /v1/rooms/membership

Use the existing Identity bearer token.
Return HTTP 200 with room_id null or the actual
room UUID for the authenticated player.

Errors never establish absence of membership.

The operation reuses the existing transaction,
advisory lock and presence maintenance.
Maintenance may update presence, reap expired
membership, reconcile rooms and emit events.

No direct create, join or leave operation is
performed by the new endpoint.

No new database migration is required by
the reviewed implementation.

The response is a point-in-time observation,
not proof of a specific mutation outcome.
No automatic retry of an ambiguous mutation.
No automatic leave for initial reconciliation.

### TASK-031.17P.04A.02 - Backend candidate

Review branch:
feat/task-031-17p04a-room-membership

Production file:
src/server/lobby_service/service.py

Original Git blob:
b85b8d8427643beb3466344fcb0db32f53cadff5

Reviewed candidate Git blob:
bf271be0e7e2b6c12c6a1fa3c43a415953d8477c

Production change: two insertions, zero deletions.

Add automated isolated contract tests and
MEMBERSHIP-CONTRACT.md alongside the service.

Candidate archive SHA256:
df65b0ac05c3a961d7dda1ae6f33456b2839e4e0ce8dd963da425a4312ed1050

Windows evidence archive SHA256:
0f55ea067b632a5f61828d9683c432bc40512e5edba8d386c0ac823524cd2678

Independent candidate manifest: 5/5 MATCH.
Independent evidence manifest: 3/3 MATCH.
Linux isolated contract tests: 14/14 PASS.
Windows isolated contract tests: 14/14 PASS.

Production handler, actor, dispatch and membership
query exercised with mocked external dependencies.

Actual PostgreSQL transaction, advisory lock,
expiry maintenance and live Identity integration
are not established by this isolated suite.

No live deployment, service restart, migration
or new real backend account creation performed.

Status:
ACCEPTED FOR ISOLATED CONTRACT VALIDATION ONLY.

### Cumulative engineering coverage

Foundation: 318/318.
GameEngine: 564/578.
GameEngineDevice: 102/102.
Combined: 984/998 tracked units (98.60%).

Recovered original GameEngine units: 20/34.
Remaining original units: 14.

WOLLobbyMenu.cpp is the newly recovered original unit.
Previously accepted recompiled units are not counted twice.

Historical unresolved linker symbols: 256.
Fresh consolidated link measurement required.

Independent RTS.exe and actual original startup
remain pending. Compilation coverage is not
total project completion.

### Governance and continuation

Canonical repository remains temporarily PUBLIC.
Engine source, binaries and local evidence archives
must not be published.

Only reviewed first-party backend implementation,
contract tests and documentation belong in this PR.

Migration 009 remains the last evidenced baseline.
Current backend uptime not independently established.
Ranked remains locked.
Codex usage: zero.

Complete this checkpoint review, commit, push,
PR, separate Product Owner merge authorization
and canonical verification.

Then perform separately authorized integrated
development validation for the new membership
endpoint without modifying production infrastructure.

Next engineering increments:

17P.04A.03 - Native SDK membership query.
17P.04A.04 - Native Room Membership Controller.
17P.04B - Original Host/Join UI integration.
17P.05 - Native Game Setup integration.

Continue from the accepted 17P.03 Engine baseline.

Keep mutation controls disabled until real membership
state is established. Unknown or ambiguous results
must not enable duplicate mutations.

Do not repeat accepted fixtures or previous backend
tests without an explicit regression requirement.

Actual WND runtime, Engine linkage, lawful startup,
offline/LAN regression and multiplayer gameplay
remain mandatory.

This entry records pre-commit review state.
Canonical commit, PR and merge verification pending.

---

## TASK-031.17P.04A - Validated Native Room Membership Integration

Date: 2026-12-04 (Asia/Yerevan).

This append-only checkpoint supersedes the earlier membership
validation status and immediate next step. Earlier evidence and
approved decisions remain authoritative within their scope.

Canonical pre-update main:
52836783285dded0f53077c19b64cb420dddb83a

PR #31 was merged and verified at this revision. Its reviewed
head was 6b3eeb7993af246e79bc568ffa8df7050d6b5877.
The first-party backend membership implementation is merged,
not deployed to the running development services.

### 17P.04A.02C - Real backend integration

Accepted: 20/20 isolated real PostgreSQL and HTTP checks.
Prior isolated backend contract suite: 14/14 Linux, 14/14 Windows.
No new migration required. Migration ledger remains 001-009.
The scratch instance used a schema-only copy, synthetic accounts,
separate roles, loopback HTTP services and a private Unix socket.
Actor isolation, expiry reconciliation, host transfer, closure,
revocation and failure behavior were verified. Scratch cleanup
and the measured live baseline comparison passed.

Backend integration evidence SHA256:
c65ad535b3d1208314711569b7270cc9e6c085d78c002b5d27939ccfae234973

### 17P.04A.03 - Native SDK R1

Recovered accepted 17K source and build provenance locally.
The recovered headers matched the accepted integration baseline;
source-to-binary provenance is supported by operator records,
not a reproducible binary build proof.

Recovery archive SHA256:
19147261217c308f9b9b2f653d3216b1e62d9a16a5f2e3cf0c572ac6612ff9ce

The project-owned identity client and asynchronous worker expose
explicit authenticated GET /v1/rooms/membership. The result is
Unknown, NotInRoom or InRoom with a canonical room UUID.
Strict bounded JSON validation rejects missing, extra, duplicate,
malformed and noncanonical data. HTTP and transport errors are
never evidence of absence. No implicit mutation or retry.

Linux functional fixture: 25/25 PASS.
Windows x86 Release functional fixture: 25/25 PASS.
Production-configured Windows compilation and linking: PASS.
The fixture build changes endpoint literals only for isolation;
its artifacts must not be substituted for production artifacts.
The original PowerShell wrapper had a parsing error; the corrected
wrapper ran successfully without a source change.

SDK R1 candidate SHA256:
04f3e2c0e27ab12476a014b76f36aa6ca06341d2fc420540b9b74f5e3d5e91fd

Windows evidence SHA256:
153a53e1458ae2ba93c06ab8ab2dc6e0cde2ff23d9184023f0a7e1b4705ee54f

### 17P.04A.04 and 04R - Membership Controller and regression

Explicit membership refresh is required. Login and mutation
responses do not imply a current authoritative observation.
Create and Join require a current lobby snapshot and NotInRoom;
Leave requires a current snapshot and InRoom. Mutation submission,
query failure, degradation, logout and shutdown invalidate the
observation. No blind mutation retry or automatic leave.
A failed query degrades the session; a fresh authenticated session
is the recovery path for the tested ambiguous-mutation case.
The conservative 30-second local observation freshness bound is an
engineering parameter, not a server-side reservation or a final
Product requirement. The server remains authoritative.

Functional fixture: 25/25 Linux and 25/25 Windows x86 PASS.
Production-configured idle and Windows static linkage probes: PASS.
Targeted lifecycle regression: 13/13 Linux and 13/13 Windows PASS.
Real monotonic-clock expiry, heartbeat, bounded ownership handover,
late membership result during logout, exactly-once result handling
and revocation were tested. The eight implementation sources were
unchanged between controller and regression packages.

Controller R1 candidate SHA256:
ba4fcc5e0a794f6f9f5804ce25620cefd48150a911e875f45a3a828e808d4678

Controller Windows evidence SHA256:
06721dc451d1a64cf259a4c4fe113dda0184719cd9400ecfaacf3958738e75bb

Regression R1 candidate SHA256:
66b25a07e2f2d32ad469ec907f6f822b2351ca31b5a14dcba045070a4f8c7bae

Regression Windows evidence SHA256:
d9d0b1d7e6e04dafa4e4e52c423205d3285e989618d7aaf43c4b969d8ec5b8a1

Accepted production Windows x86 Release library hashes
(operator build and local commit verification; binary bytes
not independently inspected):

- gzh_identity_client.lib: 441163be870e519b44d55008d98dbad27fa57351b5adca19cf8e23ecc069c00a
- gzh_identity_worker.lib: 99bf68f98afaddcd3be1e54c27a06567704b0156688c61dd14ac928349f10587
- gzh_native_online_session.lib: 97f2cd8f0131fabad30ba92adc750664ceda39302e85188ec4d588256d66b1ad
- gzh_native_online_lifecycle.lib: 978e5d8ea44144a3f22b375e2aa3778da3be6afb81c0e022f2b1fb318d0d3a49

IdentityResult and dependent object layouts have changed.
Rebuild all affected consumers against matching new headers and
libraries before consolidated linkage. Do not mix prior SDK,
session or lifecycle binary generations with this baseline.

### 17P.04A.05 - Accepted local Engine commit

Commit: 9d93d71a8112d8f1e537fd0b09bc25dddf9d7be3
Tree: 916b721fece8ff361865a8e130d00cd8dc96e53f
Parent: ec81fe5cfffc07ba68887acc742b6d6e13b180eb
Branch: gzh/task17p04a-membership-controller-r1-local
Local worktree:
E:/GZH-BuildLab/TASK-031/worktrees/task17p04a-membership-controller-r1-local

Commit message:
feat(online): enforce authoritative room membership admission

Only NativeOnlineSession.h and NativeOnlineSession.cpp changed.
Two files, 49 insertions and six deletions.
Header blob: 1c573bab4c848446242bd8d790fdc3ed0d0fa4d0
Source blob: 794248a291de139fabdd93239954d829154753da
Lifecycle sources unchanged. Operator verified exact parent,
postimage blobs, clean worktree and four production library hashes.
Previous Engine and canonical baselines remained unchanged.
No Engine push or deployment.

Local commit evidence SHA256:
66eb827180790f0259943d7dd40b4f4060d51dc173ece9fda64e81285d12ce2f

### 17P.04A.06R/R2 - Development toolchain recovery

Initial real controller integration stopped before scratch setup:
C++ compiler and required development libraries were absent.
Dependency audit and APT simulation identified 41 new packages,
zero upgrades and zero removals. Product Owner explicitly approved
Variant A on 2026-12-04: exact reviewed development toolchain only,
no existing package upgrades/removals, service restarts, database
changes or production changes.

Fresh and final APT plans, pre-install package metadata and actual
installed package versions matched the approved 41-package plan.
Existing package state comparison reported no changes. Automatic
needrestart processing was suspended for this transaction only.
C++20 compile/link/run smoke test passed. GCC/G++ 13.3.0,
libcurl 8.5.0, JSON-C 0.17 and pkg-config 1.8.1 available.
APT reported 226 MB additional installed disk space.
Measured live service, health, migration and source snapshots
matched before and after installation. No new paid infrastructure.
This is a development-only toolchain, not a Production build policy.

Dependency audit evidence SHA256:
5fa94c17c055d1da3e74644943b568343f3a302b32003eed794f63a6cfc375c8

Toolchain installation evidence SHA256:
830b28bdfcf43a566ed1ff3eb6e567d9407d1f503a3f5ffd992916e3f00806e2

### 17P.04A.06 - Real SDK / Controller integration

ACCEPTED FOR ISOLATED REAL LINUX C++ / BACKEND INTEGRATION.

The R1 integration package used eight accepted client sources,
a new witness and five pinned canonical backend source files.
The runtime test copy changed only endpoint literals in client
production sources. Actual Linux C++20 compilation and linkage
passed on the development server. The Windows production libraries
were not replaced by the Linux test artifacts.

Twelve C++ end-to-end checks passed: two independent registrations,
authentication, initial absence, create, join, actor isolation,
shared room identity/count, host transfer, last-member closure,
rejected join, fresh-session reconciliation and logout/shutdown.
SQL consistency and cleanup added two checks: 14/14 PASS total.
Final scratch state: two accounts, one closed room, zero remaining
memberships and zero active sessions. Scratch PostgreSQL stopped;
scratch and privileged staging directories removed. Exit code 0.

Candidate archive SHA256:
48a4bcb22cf0c4a3bd04996210d3c2e33193fc9f3113b05734df6f748f412efd

Integration evidence SHA256:
5b63c24c03f956eb110c6f36293cd255bbc5b57d02c6337e9e8e887da30ecd2b

Measured live baseline/final JSON objects matched exactly.
Five deployed source hashes, nine migration checksums, service
states/timestamps, PostgreSQL start time and both health endpoints
were unchanged. This does not establish a complete filesystem or
application-data audit. No new Membership API deployment occurred.

### Cumulative validation and remaining engineering gates

188/188 accepted membership test executions:
28 backend contract, 20 real backend, 50 SDK functional,
50 controller functional, 26 targeted lifecycle regression,
14 real C++/backend integration. Cross-platform executions are
counted separately, not as unique scenarios. No repeated counts
for recovery reruns; installation checks excluded.

Original compilation inventory remains 984/998 (98.60%):
Foundation 318/318, GameEngine 564/578, Device 102/102.
Recovered original units 20/34; remaining 14.
Historical linker inventory: 256 unresolved symbols; a fresh
consolidated link is required. This is not overall product progress.

Original game UI runtime, independent RTS.exe, complete original
cinematic startup, Single Player, Skirmish, LAN, save/load, replay
and actual multiplayer gameplay remain unverified. Ranked locked.
Codex usage: zero. No production release or distribution approval.

### Governance and exact continuation

Product Owner authorized TASK-031.17P.04A.07 documentation-only
preparation, review, commit, push and PR creation on 2026-12-04.
Only docs/00-governance/GZH-PROJECT-HANDOVER.md may change.
Canonical repository is temporarily PUBLIC under DEC-0107.
No Engine source, SDK, binary, raw evidence archive, credential
or private player data publication. Merge requires separate
Product Owner approval of the reviewed PR head.

This entry records pre-commit state. Canonical commit/push/PR and
merge verification remain separate gates; do not claim closure
until the merged canonical revision is verified.

Next: TASK-031.17P.04B - Original Host/Join UI source review.
After canonical merge verification, resume the exact accepted local
Engine HEAD 9d93d71a8112d8f1e537fd0b09bc25dddf9d7be3.
Review real WOLLobbyMenu, original Host/Join popups and WND/Shell
contracts before implementing a bounded local candidate. Identify
all consumers of changed SDK/session layouts and rebuild affected
objects using the matching libraries. Preserve original UI design,
exclusive session ownership, authoritative admission, bounded
freshness and safe reconciliation; never infer membership from
room-list data or a failed response. No fake provider events.
Do not enable unsupported controls, Quick Match or Ranked early.
Resolve the deferred WOLGameSetupMenu legacy dependency within
its reviewed scope. Do not repeat accepted test suites without a
specific regression need. Preserve DEC-0094, DEC-0097, DEC-0104,
DEC-0105, DEC-0106 and DEC-0107 and all licensing/runtime gates.

---

## TASK-031.17P.04B.04D - Native Host Foundation Checkpoint R1

### Scope and authority

Records the accepted local engineering checkpoints following merged PR #32.
Canonical base: `62329a147b247041a955a86dd9e73077207d88ca`.
The Native Host / Join Architecture R1 (17P.04B.02) was explicitly approved:
original EA UI, temporary eight-player capacity default, authoritative UUID
join, disabled unsupported settings, mandatory lifecycle return admission,
no automatic mutation retry and no automatic room leave.
This entry does not authorize runtime activation, deployment or distribution.
Publication and merge require separate Product Owner approval under DEC-0107.

### Local Engine checkpoints

These are local Git identities reported by the operator and supported by
reviewed evidence files; the private Git objects are not remotely verified.
All three commits are on the isolated build laboratory branches, not the
canonical GitHub repository. Operator reports confirm clean working trees,
exact parent and source scope, unchanged protected baselines and no push.

| Checkpoint | Local commit | Tree | Scope |
|---|---|---|---|
| 17P.04B.03C | `8ad0cb70a88b05deaf4f288ff6a643f8dd6e00bb` | `03583bcfb61dcf8b73e119d73f70eb25bea6e156` | 5 files, +53/-9 |
| 17P.04B.04B.02C | `6f8155e72ea66ed3ab6225d662607de4728e3992` | `31b5858e7c44127840d5e57e18e56eabf17b684b` | 5 files, +307/-0 |
| 17P.04B.04CC | `03fbc7edd81ad21fc44a35547487291305af090a` | `9b7bf074dbfa5bbba1d0c450da8063c82ef72ac5` | 1 file, +104/-0 |

First parent: `9d93d71a8112d8f1e537fd0b09bc25dddf9d7be3`.
Subsequent parents follow the table order. Resume the final local commit on
branch `gzh/task17p04b04c-host-operation-r1-local`.
New coordinator source blob: `c13ccc99616e372aaf788a8d5d244949b43ae03c`.

### Return admission (17P.04B.03)

The Session requires current Lobby snapshot, fresh authoritative NotInRoom,
empty room UUID, no unread result and no outstanding external operation.
Only an internal Presence heartbeat may coexist with the return gate.
Lifecycle admission is checked at begin, release, claim and pending transfer
ticks. Rejected begin retains Lobby ownership. Invalid in-flight transfer
uses existing fail-closed session retirement and logout, not a Leave API call.
Revocation can indirectly affect server-side room state.
Lobby Back/Escape drains outstanding refresh and requests membership before
attempting return. No automatic mutation retry or automatic room leave.
Windows Lobby and Welcome translation units compiled with current headers.
Linux 12/12 and Windows 12/12 targeted tests passed, including real membership
freshness expiry and exact HTTP fixture sequence. The specific concurrent
internal-heartbeat return timing case and WND runtime remain unverified.

### Host draft and original popup (17P.04B.04A/B)

Host draft validates UTF-16, Unicode scalar count (1-64), UTF-8 bytes (up to
256), whitespace trimming, forbidden controls and malformed surrogates.
No silent truncation or fallback room name. Capacity is temporarily eight.
Linux and Windows each passed 22/22 standalone Host Draft checks.
Actual original text-entry rendering/input limits remain unverified.

Original modal and window ownership contracts were reviewed. The dormant
Native Host Popup adapter preserves original callback and ladder helper
symbols. Required root/control ownership and modal stack inspection are
checked; cleanup must succeed before a draft can be consumed exactly once.
Two nonvirtual modal inspection methods do not change the class layout.
Unsupported settings remain disabled. No original layout replacement.
Linux and Windows each passed 15/15 portable popup state checks. The actual
PopupHostGame translation unit compiled on MSVC x86. Initial symbol inspection
failed with WinError 2 (tool executable discovery), exit 1. Recovery used an
absolute dumpbin path, exit 0; 13/13 section-defined external symbols were
verified, without repeating compilation or tests. The compiled popup object
hash matched the initial build. Witness hashes were first recorded during
recovery, not compared to earlier unavailable hashes. A legacy BitTest macro
redefinition warning remains nonblocking for the compiled translation unit.
Actual WND loading, partial parser failure, nested modal and external window
destruction behavior remain runtime gates. Loose resource path inventory
is not proof of absence from the original game archives.

### Host operation coordinator (17P.04B.04C)

Dormant provider-neutral header; original Lobby controls are still disabled.
Admission requires exclusive Lobby ownership, fresh NotInRoom and current
snapshot. A single validated draft submits one Create mutation. A successful
Create response records an expected UUID but is not authoritative membership.
Explicit snapshot refresh and membership query must reconcile the same UUID
before confirmation. Failure, owner loss, absence or mismatch blocks the
operation; no automatic mutation retry, Leave or Game Setup navigation.
Confirmation is a point-in-time observation, not a reservation or proof of
host role. Trusted popup draft is a prerequisite; arbitrary forged UTF-8
drafts are not independently fully validated by the coordinator.
Production-configured Windows witness linked the four accepted SDK/controller
libraries and passed idle probe. Linux and Windows each passed 16/16 fixture
checks; each run observed five Creates (one rejection), five revocations and
no Join/Leave. These are scripted loopback fixtures, not real PostgreSQL or
live development backend integration. No new backend or SDK implementation.

### Evidence identifiers (local custody, no raw archive publication)

| Evidence | SHA-256 |
|---|---|
| 17P.04B.01 source review archive | `fa4bab78f7896e3366d0929ff79cc5d9782c1e89614934e69a7765a0bcd328d6` |
| Return Gate candidate | `86c7711c4c451bb9534dc67d5d9ceb08bee59db6280243938fde49d9ab764277` |
| Return Gate Windows evidence | `8d3cdc71535cf59a4daf72a44c454ad22c967152657658a9076ba735ad562334` |
| Return Gate commit report | `eece15f3acc6584e810fb300c7c4e6b6d088016b9825ebd9e6c58fa3ca6109c4` |
| Host Draft candidate | `a7f375b0577e864eb0b0055cf87e43abad9edd57530a435b1752fdabb7310322` |
| Host Draft Windows evidence | `9e40fa2fef1c89d5332902955038dd1132fdc40b6076bfb9d35c1034cd2397be` |
| Popup contract review archive | `6ffcba88ad4366d3be302255835d5783539388309c12c5128cb4019d3ccfd7ba` |
| Popup candidate | `009c73eb81aca1f3a4ff9533327b697f3ae50011ead94d87cdf890c06dd466d1` |
| Popup partial Windows evidence | `54def458ea67e496de5731ced7de41a750cf70e6e50d9f318785024b6a3f8db4` |
| Popup symbol recovery evidence | `8bc05f99fc7bee963c0393cc2453f7be26f3a8e20b08522d04a2bfc976257390` |
| Popup commit report | `c57a563c889cae5045a52dcbacfe1d04ed9fc15158bebc28ecd7c3bde6a5301d` |
| Host operation candidate | `7c359189b2531cd6bce2d53b4db1f79273f91095bbcdc16c256b536a5ee9a435` |
| Host operation Windows evidence | `e01bb7ce177f73c5f3186f41d4a3b204d5d75c64a24f3bf6dc1c462d8c05f83f` |
| Host operation commit report | `b95f804ca2c2506a5b15331c3e5799eb4816c911c9c8eff86445dfd2082267f9` |

### Cumulative acceptance and exact continuation

318 accepted test executions: previous 188 + Return Gate 24 + Host Draft 44
+ Popup State 30 + Host Operation 32. Cross-platform runs count separately;
13 symbol checks, idle probes and tooling recovery are not added to the count.
Original compilation coverage remains 984/998 (98.60%), Foundation 318/318,
GameEngine 564/578, Device 102/102. Remaining original units 14; recovered
20/34. Historical unresolved linker symbols 256; fresh consolidated link
required. This is compilation inventory, not product completion percentage.

Next: integrate the dormant Host components into the original Lobby callbacks
under a bounded local candidate. Bind coordinator lifetime to the exclusive
Lobby ownership generation (including same-account new sessions), establish
one external result consumer, reconcile heartbeat submission contention,
prevent unsafe modal/navigation transitions, and keep activation disabled
until explicit room exit, Join UUID selection, Game Setup and runtime gates
are accepted. No automatic mutation retry or automatic leave. Do not treat
room-list data as membership evidence. Rebuild all affected ABI consumers.
No repeat of accepted suites absent a specific regression need.

Original WND runtime, full ABI closure, consolidated Engine link, independent
RTS.exe, original cinematic/audio/menu startup, offline and LAN regression,
save/replay and actual Native Online gameplay remain unverified. Ranked locked.
Membership API deployment remains pending; no live backend change in this
checkpoint. No Codex, production deployment or release authorization.
Preserve DEC-0094, DEC-0097, DEC-0104, DEC-0105, DEC-0106, DEC-0107 and all
licensing/runtime gates. Only the canonical handover document is proposed for
publication; no Engine/SDK source, binary, raw evidence, credential, private
player data or local machine paths. Merge requires separate explicit approval
of the exact reviewed PR head. This entry is a proposed pre-publication state.
