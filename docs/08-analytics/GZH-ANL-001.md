# GZH-ANL-001 — Advanced Statistics and Plus: Product Research and Architecture Baseline

Date: 2026-11-28 | Version: 0.2 | Status: research and proposed implementation specification; core analytics requirement approved, detailed definitions and Plus scope subject to Product Owner review.

## 1. Authority and boundaries

Traceability: charter sections 15–17, GZH-DEC-0023/0024 (unified data and synchronization), 0025/0027 (free core and no pay-to-win), 0030/0031/0033 (financial integration and Plus subject to legal/payment review), 0012/0015 (official Discord, optional for gameplay), 0070–0074 (existing game and restricted client scope). This document does not supersede the decision register. Last evidenced implementation commit: `c5b9763`. PostgreSQL 16.15 with migrations 001–004 is deployed. Native game authentication remains blocked by missing compatible build baseline; no actual multiplayer results or telemetry have been demonstrated. Current lobby functional test is HTTP API only. Do not restart full engine build or delay native integration to implement dashboards.

## 2. Reference research (public sources reviewed 2026-11-28)

Dotabuff is a product reference, not a source of code, proprietary formulas, data or design assets. Its public pages describe a layered analytics product: public profiles and aggregated statistics, filterable meta views, parsed replay data, personal comparisons and a subscription. The public description of TrueSight explains why match-level API data alone is insufficient and why parsing capacity and replay availability matter. Hero Mastery compares individual performance to peers and a higher skill bracket, including four-minute interval comparisons. The public Plus page lists $6/month and $56/year; those are reference prices only, not GZH pricing. GZH should retain basic statistics for all players, with optional enhanced retrospective analysis only after legal review.

References:
- https://www.dotabuff.com/pages/about
- https://www.dotabuff.com/heroes/
- https://www.dotabuff.com/heroes/meta
- https://www.dotabuff.com/heroes/trends
- https://www.dotabuff.com/pages/faq
- https://www.dotabuff.com/pages/truesight
- https://www.dotabuff.com/plus
- https://www.dotabuff.com/blog/2022-02-07-updated-hero-mastery
- https://www.dotabuff.com/blog/2016-10-31-big-improvements-to-match-pages-and-player-profiles
- https://www.dotabuff.com/blog/2017-09-25-comparing-your-matches-to-improve-in-dota
- https://github.com/bill-rich/cncstats (public reference; not approved dependency)
- https://www.dennissalzner.de/gamemods/2023/11/25/Sa-DecodingCommandAndConquerReplays.html (public replay research)

## 3. Proposed product surfaces

| Surface | Scope |
|---|---|
| Player overview | Career, recent results, mode/format breakdowns, streaks, ranked MMR history, military rank, seasonal progress, sample size |
| Match history | Filters by mode, format, period, map, version, chosen/resolved army, teammates/opponents, result and integrity |
| Match detail | Teams, slots, map revision, duration, result status, rating changes where public, replay provenance and coverage; detailed tabs when supported |
| Armies | All 12 armies; Random is a selection, not a thirteenth resolved army; pick rate, win rate, duration, matchup, map and skill distributions |
| Matchups | 12x12 1v1 matrix including mirrors; team compositions and pairwise associations separate from 1v1; sample sizes and uncertainty |
| Maps | Map identity/revision, format, popularity, win rate by army and spawn position when known, duration and balance |
| Units and buildings | Construction/production orders and actual completion, losses, costs, captures, upgrades, effectiveness where evidence supports |
| Strategy library | Opening sequences, timing distributions, popular build paths, replay links, expert and cohort comparison |
| Competitive | Ranked leaderboards, seasons, military ranks, calibration status, verified tournament results, records |
| Community | Public profiles, friends/teammates, opt-in activity feeds and Discord summaries; no private data in public endpoints |

Global filter contract: product mode (normal/ranked); preserve historical storage modes normal/ranked/custom and provenance until approved mapping, format (1v1/2v2/3v3/4v4; custom uneven/FFA separate), date range UTC, version/ruleset, map revision, army selection and resolved army, season, rating band (pre-match, ranked/public only), integrity status and sample count. Do not publish private Normal skill rating or derive an identifiable proxy from it. Default competitive aggregation uses verified outcomes only. Keep tournament/imported matches distinct unless explicitly eligible. No manual region selection requirement. No cross-mode pooling without explicit label.

## 4. Metric catalogue and evidence tiers

S = server match/session contract after actual integration; R = candidate replay command/header evidence; T = requires state simulation or explicit post-match telemetry; D = derived from verified source fields. All tiers are future feasibility targets, not claims about current capture. Replay commands are not necessarily executed successfully. Null means unavailable, never zero. Track provenance and completeness per metric.

| Metric family | Examples | Candidate tier |
|---|---|---|
| Match facts | UUID, start/end, mode, format, slots, participants, map/version, result, disconnect cause | S (result requires validation) |
| Career | matches, wins/losses/draws, win rate, streak, valid playtime, duration | D/S |
| Competitive | pre/post ranked MMR, delta, season, calibration, algorithm/rules version, correction ledger | S/D |
| Army selection | chosen army, Random flag, resolved army, matchup, pick/win rate | S/R/D |
| Player relationships | teammate/opponent sample, shared wins, team compositions | D/S |
| Opening | construct/train/upgrade/power commands and game-time offsets | R |
| Actual production | completed/cancelled buildings, units and upgrades; captures/sales | T (R commands are not proof) |
| Economy | income by source, collected supplies, oil/black market/drop/hacker income, spending, cash and asset value, power outages | T |
| Combat | unit/building deaths, damage, value destroyed/lost, engagements, friendly fire, power effects | T |
| Micro/macro | eligible command APM from replay, effective APM only after validation; idle/production utilization | R/D; T for state-based metrics |
| Map control | expansion positions, contested areas, movement intent vs actual presence, territorial estimate | R/T/D |
| General powers | selection, activation orders, actual effects and damage | R/T |
| Team analysis | team economy, assistance, shared combat and coordination indicators | S/T/D |
| Network/integrity | permitted latency samples, disconnect, mismatch, disputes, result revisions | S; sensitive evidence restricted |
| Replay | hash, bytes, format, parser version, map/ruleset hash, parse status, coverage | S/R |

## 5. Metric definitions (proposals for review)

- Win rate: wins / (wins + losses + draws), with draws shown separately; exclude abandoned/unresolved/invalid outcomes by default; show count and denominator. If alternate win-equivalent measure is introduced, label it explicitly.
- Resolved army pick rate: player slots with army / slots with known resolved army in the filtered cohort. Selection rate separately includes Random. Show unknown coverage.
- 1v1 matchup: directional W/L/D and count, with mirror matches deduplicated at game level and both player perspectives available. Do not treat 2v2–4v4 as independent 1v1 samples. Raw win rate is not causal proof of army strength; stratify by map/version/skill and publish uncertainty (e.g. Wilson interval, appropriate for defined binary win outcome; draw handling explicit). Suppress unstable rankings for low sample sizes using a reviewed threshold; never display missing as 0%.
- APM: eligible recorded player-issued commands / active minutes; versioned inclusion list, exclude automatic events and define pause handling. Effective APM is a separate, unvalidated heuristic.
- Economy: distinguish cumulative earned resources, current cash and asset value. Income/min uses actual confirmed earned resources / active minutes. Cost ratios use versioned costs, not guesses. Commands and attempted purchases do not establish actual resource flow.
- Build timing: game tick offset to command vs completion as separate metrics; include map, army, opponent, version, and starting conditions. Compare fixed checkpoints (proposed 2/5/10/15/20 minutes; only matches reaching checkpoint, with survivor bias disclosed).
- Army Mastery: separate from competitive MMR; compare against same-army, same-version, format, map and public skill cohort where samples permit. Percentiles and a composite score require a separate versioned methodology and approval. No score with missing/insufficient input.
- All comparisons record formula version, sample count, filters, time window and as-of time. Never infer cause of defeat solely from correlation. Corrected match outcomes trigger deterministic recomputation, not duplicate increments.

## 6. Replay Intelligence design

A Zero Hour replay is primarily a command stream that can support opening/order analysis. Public implementations describe extracting command and header data and the need for matching INI object mappings; they do not prove availability of every state metric. Study third-party projects as references only under DEC-0069; verify license and Product Owner approval before reuse. Our independent parser should be offline/post-match, isolated from public API and bounded by file size, CPU, memory and processing time. Record original permitted artifact digest, source, version, map/ruleset and parser version. Deduplicate by digest and link to match UUID; multiple reports/replays are evidence, not multiple matches. Never execute uploaded content. Keep unverified imports separate from authoritative results/MMR. No real-time enemy-state publication or unfair coaching. Release analysis only after match conclusion and integrity/privacy policy checks. Preserve lawful raw evidence to allow reparsing; retention and deletion policies govern storage and access. Replay distribution requires licensing/permission review.

Proposed capture stages: match result contract -> replay capture from authorized client flow -> independent command extraction -> validate against labeled fixtures -> optional authorized state telemetry/reconstruction only where necessary and within approved client scope. A command parser is not proof of unit deaths, exact cash balance, completed builds, or damage. Do not add invasive instrumentation or full engine build without separate approval.

## 7. Unified data architecture (future additive migrations, not implemented here)

Migration 001 already defines `identity.accounts`, `identity.players`, `identity.external_identifiers`, `game.armies`, `game.maps`, `game.versions`, `matches.matches`, `matches.participants`, `integration.outbox_events`, `integration.consumer_receipts`. Existing participants already distinguish selected army, Random, actual army, team and result; match tracks mode, map, version, status and integrity. Migrations 002–004 add credentials/sessions, native profile IDs and lobby. Do not alter applied migrations or create duplicate master identities. Extend in new migrations when needed.

| Proposed logical entities | Purpose |
|---|---|
| matches.result_reports / result_revisions | immutable submissions, reconciliation, evidence and correction lineage |
| matches.match_rulesets / map revisions | versioned settings, map digest, team/format, starting resources |
| competitive.rating_ledger / seasons / calibration | atomic verified rating changes, public vs private projections; algorithm version and correction records |
| replay.artifacts / parse_runs | object key, digest, size, match link, status, parser version, coverage |
| telemetry.events / snapshots | match UUID, player UUID or slot, game tick, event type, schema version, provenance; ordered/deduplicated ingestion |
| game.unit_catalog / building_catalog / upgrade_catalog | stable canonical IDs and versioned mappings/costs |
| analytics.metric_definitions / fact_aggregates | versioned metric contracts, counts, numerator/denominator, cohort keys, freshness, quality |
| premium.entitlements / report_jobs | access controls and retrospective report jobs; no competitive privilege |

Use PostgreSQL transactional authoritative match/rating writes and outbox. Event examples (proposed, not deployed): `match.created`, `match.started`, `match.result_verified`, `match.result_corrected`, `replay.available`, `replay.parsed`, `analytics.updated`. Consumers must be idempotent by event ID and revision; enforce one effective rating update per match/player/pool and serialize competing rating transactions. Derived aggregate refresh can be eventual, with as-of markers and reconciliation. Strong consistency for verified competitive changes. Clients, web, Discord and Plus use controlled APIs, not direct DB connections. Separate service roles, private account data and integrity evidence, no raw IP/email/password/token/payment credentials in public analytics. Redis/object storage/OLAP later only with measured need and explicit cost approval; PostgreSQL is the foundation, not a commitment to storing all large binary replay objects in SQL.

## 8. Plus product model (proposed; DEC-0031 conditional)

Dotabuff Plus offers expanded replay analysis, hero mastery, personal dashboards and comparisons. Adopt value creation through retrospective learning, not competitive benefits. Free: native Online, Normal/Ranked, core public profiles, verified results, match history, public army/map/matchup statistics, leaderboards and basic replay analysis when available and permitted. Plus candidates: advanced personal longitudinal reports; army mastery/cohort benchmarking; side-by-side build timing and opening comparison; deeper post-match analysis; personal trend and practice recommendations; exports; optional customization. AI coach only after evidence quality is sufficient and strictly after match. Do not use payment status to change matchmaking, rating, queue priority, bandwidth, anti-cheat, opponent access, basic replay capture or authoritative retention. No real-time advantage, hidden enemy information, or exclusive competitive eligibility. No payments/price commitments before EA/legal/payment-provider review. Financial records and entitlements link to existing account identity; do not store card credentials. Discord optional; account linking/bot remain proposals, use public or explicitly consented data, and must not block gameplay.

## 9. Prioritized implementation and acceptance

P0 (now): preserve existing UUIDs and match/participant tables; next server increment is Migration 008 trusted lifecycle, adjudication and replay foundation for both entry paths. Preserve historical facts and separate rating pools. Do not simulate verified match outcomes or issue ranked MMR for synthetic fixtures. Ranked unlock remains 50 validated Normal PvP, 20 valid hours, verified email and phone, no active restriction, required anti-cheat and compatible version. Calibration algorithm, rank thresholds, rating pools and formula are still open. Fail closed on missing eligibility evidence.

P1 (after real match path available): integrate supported native client/lobby boundary, collect actual matches, reconcile reported results, record result revisions and outbox. Demonstrate real two-player match, not just HTTP test. Validate duplicate/reordered reports, concurrent matches, invalidation and modes.

P2: lawful offline replay ingestion and version-aware independent parser; a representative corpus of original 1.04, all 12 armies, multiple maps, formats and invalid/truncated files; compare against manually reviewed gameplay/replay evidence. Record coverage and unsupported fields; no fabricated metrics. Add state metrics only when validated.

P3: public analytics read model/API and website. Acceptance: exact denominators, correct filters, identity continuity after rename, match deduplication, corrections propagated, low-sample handling, no hidden rating or private data exposure. Monitor processing lag and cost. Provide documented freshness/coverage.

P4: advanced comparison and personal reports; Plus after legal/product/pricing/security acceptance. Discord after integration/privacy approval. No live gameplay advantage. No change to primary focus: Native Login -> Online Lobby -> real match. Native build blocker remains open; avoid unrelated engine build.

## 10. Status and unresolved decisions

Research complete for listed public sources; no Plus account was purchased, no gated dashboard was inspected, and internal Dotabuff architecture/formulas are not asserted. The metric dictionary, entity names, thresholds, sampling intervals and Free/Plus feature allocation are proposals. No migrations, parser, analytics service, payments or production infrastructure are deployed by this document. Actual replay compatibility and telemetry coverage, capacity and retention policy require evidence and approval. This is a durable handover reference, not a substitute for canonical decisions.

## 11. Dual-Track alignment (2026-11-29)

GZH-DEC-0075–0081 supersede the former three-product-mode proposal. Ranked QuickMatch and Normal Custom Match have separate verified statistics, analytics and rating state. Normal may include statistics-only formats subject to eligibility policy. Do not silently relabel historical queue or custom records. Public native lobby nickname hover (including inside Custom Lobby) and Persona expose Normal statistics with separate Ranked MMR; omit Elo and Monthly Elo. No private Normal rating or identifiable proxy. See [GZH-MM-001](../06-competitive/GZH-MM-001.md). Metrics and replay availability remain feasibility targets, not live capture.
