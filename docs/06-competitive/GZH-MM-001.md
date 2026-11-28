# GZH-MM-001 — Matchmaking and Adaptive Competitive Rating Specification

| Control | Value |
|---|---|
| Version | 0.2.0 |
| Date | 2026-11-29 |
| Product | Generals Zero Hour Network |
| Status | Glicko-2 direction approved; implementation specification proposed |
| Decision | [GZH-DEC-0075–0081](../21-decisions/README.md) |
| Implementation baseline | `5566313` on `main`; Migration 007 deployment previously reported; current runtime not rechecked |
| Public explanation | [GZH-MM-PUBLIC-001](GZH-MM-PUBLIC-001.md) (pre-release draft) |
| Related | [Analytics specification](../08-analytics/GZH-ANL-001.md); [Handover](../00-governance/GZH-PROJECT-HANDOVER.md) |

## 1. Purpose and normative status

Build a fair, explainable, skill-based service for the original Zero Hour Online experience. Separate skill estimation (rating), opponent selection (matchmaking), and visual progression (rank). This specification records the Product Owner's approval of a Glicko-2-based adaptive direction for individual and team matches, not approval of all numeric constants or activation of a production writer. MUST denotes existing approved requirements or a required safety/integrity gate; proposed choices are explicitly marked. Changes to published policy require versioning, review, and a player-facing explanation before deployment.

Sources: the project architecture baseline, current Migration 007 SQL/README, and GZH-ANL-001; public research references in section 14. Dota 2's published Glicko direction is a reference, not a claim of its internal implementation. No Valve or third-party server code is incorporated.

## 2. Product contract and terminology

| Field | Normal Match | Ranked Match |
|---|---|---|
| Entry | Player-created Custom Lobby | QuickMatch only; eligibility gate |
| Skill | Private independent Glicko-2-based skill rating | Official MMR; independent Glicko-2-based state |
| Display | Permitted Normal statistics; separately sourced Ranked MMR | MMR, Military Rank, medal; approved calibration/confidence presentation |
| Formats | Custom rules; rating eligibility separately reviewed | 1v1–4v4 |
| Analytics | Independent Normal | Independent Ranked |
| Results | Eligible verified PvP only affects private Normal rating | Eligible verified outcomes only affect official MMR |

MMR means Matchmaking Rating, the public numeric skill estimate for Ranked only. The user-facing rating label is MMR, not Elo or RP. Military Rank is the associated progression presentation; Rank Medal is the icon. Normal skill rating, RD and volatility are private. Preserve explicit mode context. Do not introduce a separate rating currency. Rank thresholds and detailed visual copy remain subject to review.

All 12 armies remain available, plus Random selection. Store selected army and resolved army separately. Preserve native 2003 Online UI and gameplay; automatic opponent selection does not authorize changes to original unit balance, rules, or engine. One global environment, no manual region requirement; the eight-player maximum applies to a match, not the platform.

## 3. Architecture and current evidence

The identity authority is PostgreSQL `gzh_network_dev`, with persistent UUIDs for players and matches. Lobby, match assignment and result evidence use the existing services. In development Migration 005 currently assigns Normal matches by FIFO, and Ranked is disabled. Migration 006 records readiness and immutable claims without trusted finalization. Migration 007 defines six competitive tables and a restricted ranked read projection; six offline Elo preview tests passed. No approved active season/policy, seed rating, live rating writer, or genuine verified gameplay is evidenced. The Elo K=32/400 preview remains an inactive historical comparison baseline; do not use it to award official MMR.

Logical flow: authenticated queue request -> eligible candidate selection -> balanced assignment -> acceptance -> trusted start/end -> evidence adjudication -> atomic rating update (or pending period) -> outbox -> statistics/read projections. A failure before adjudication must not be represented as a rated result. Native login/lobby remains blocked by the missing compatible client build baseline; full engine reconstruction remains suspended.

## 4. Glicko-2 mathematical core (reference model, not an activated policy)

The standard individual model maintains `r` (MMR), `RD` (uncertainty in rating units), and `sigma` (volatility on the internal scale). A rating is an estimate, not a guaranteed prediction. An approximate interval is `r +/- 2*RD`; this is not a percentage confidence score. Low RD normally implies a more precise estimate; volatility is a separate measure of changing skill. Define a versioned rating period and take a consistent start-of-period snapshot of all players. The original reference recommends evaluating period size rather than assuming one match per period is optimal.

Reference equations (C = 173.7178):

```text
mu = (r - 1500) / C
phi = RD / C
g(phi_j) = 1 / sqrt(1 + 3*phi_j^2/pi^2)
E_j = 1 / (1 + exp(-g(phi_j)*(mu - mu_j)))
s_j = 1 for win, 0.5 for a validated draw, 0 for loss
v = 1 / sum_j(g(phi_j)^2 * E_j * (1-E_j))
Delta = v * sum_j(g(phi_j) * (s_j-E_j))
a = ln(sigma^2)
f(x) = exp(x)*(Delta^2 - phi^2 - v - exp(x)) /
       (2*(phi^2 + v + exp(x))^2) - (x-a)/tau^2
sigma_new = exp(x_root/2)
phi_star = sqrt(phi^2 + sigma_new^2)
phi_new = 1/sqrt(1/phi_star^2 + 1/v)
mu_new = mu + phi_new^2 * sum_j(g(phi_j)*(s_j-E_j))
r_new = C*mu_new + 1500
RD_new = C*phi_new
```

Solve the volatility equation using the published stable bracketed iteration (reference [R1], steps 5–8), not an unconstrained Newton iteration. Use finite-input checks, positive RD/sigma, bounded iterations, stable logistic evaluation, and fail closed on numerical failure. Preserve full internal precision subject to a reviewed deterministic rounding policy; round only display by default. Empty rating periods preserve `r` and `sigma` while `phi_new = sqrt(phi^2 + sigma^2)`; the GZH inactivity clock, cap and requalification policy require separate approval. A draw may only be rated if recognized by the approved match rules. Never encode an invalid/missing result as a loss or draw.

Reference test vector [R1]: r=1500, RD=200, sigma=0.06, tau=0.5; opponents (1400,30,win), (1550,100,loss), (1700,300,loss); expected r'=1464.06, RD'=151.52, sigma'=0.05999 (rounded reference values). Use a tolerance and compare with a separate implementation. These are mathematical reference parameters, not GZH's initial official values.

### 4.1 Illustrative single-observation period

For illustration only: start MMR 1500, sigma 0.06, tau 0.5, opponent RD 50; one outcome in a single rating period, no idle periods. Computed with the reference equations and a bracketed solver; displayed rounded to two decimals. This is not an approved policy, guaranteed award, or a test of live GZH.

| Player RD | Opponent MMR | Model expected score | Win delta | Loss delta |
|---:|---:|---:|---:|---:|
| 50 | 1500 | 50.0% | +7.26 | -7.26 |
| 50 | 1700 | 24.3% | +11.06 | -3.55 |
| 200 | 1500 | 50.0% | +86.11 | -86.11 |
| 200 | 1700 | 24.3% | +139.42 | -44.72 |

Expected score is a model quantity, not a verified probability of winning when draws are possible. Rating changes may differ across opponents, and the sum of player deltas need not be zero. Do not impose an unexplained fixed +/-25 or +/-32. Evaluate the large provisional-player deltas before approving a production configuration.

## 5. Team rating adaptation (proposed research contract)

Standard Glicko-2 does not specify a unique allocation of one 2v2–4v4 result to individuals. Do not count a 4v4 as four independent wins per player, or award rating by kills/APM/resources. Evaluate team models against simulated and then trusted historical outcomes. For every team format, use one team result per match, pre-period snapshots, one effective update per player and pool, and individual uncertainty. For a first candidate, calculate team skill as the mean of members' internal mu; assuming independent errors, uncertainty of a team mean is sqrt(sum(phi_i^2))/n. Compare the difference between team means, with a symmetric uncertainty term for an expected team score. In a candidate generalized likelihood, h = g(sqrt(phi_A^2+phi_B^2))/n is the local slope for each member; substitute h for g in the information and score-gradient terms, using one shared team expected score for members and complementary outcome/expectation for the opponent. Apply the individual volatility/RD update using these terms. This is an approximation (independence, mean-skill and slope assumptions); it is not standard Glicko-2. Use exact standard 1v1 equations for the 1v1 reference; test the team candidate against alternative models, not an implied guarantee of continuity. Do not activate this adaptation before validation and approval.

Evaluate alternatives: team mean vs sum with size scaling; a shared team outcome with per-member uncertainty; hierarchical or Bayesian team skill models if predictive performance warrants. Fixed-party skill effects and party-size balance are candidate match-quality features; no undocumented rating multipliers. A strong teammate is not a reason to assign arbitrary extra loss; a weak teammate is not a reason to give a player automatic immunity. Team-specific formula, caps, game-size scaling and party handling remain open. Mode/format pools: compare a shared pool per mode, separate 1v1/team pools, and per-format pools. Sparse populations can make per-format calibration unreliable; do not pool without validating skill transfer. Migration 007 supports shared-format OR individual format pools, not the hybrid team pool directly; if selected, extend schema additively. No cross-mode rating changes.

## 6. Matchmaking selection (distinct from rating calculation)

A proposed scheduler:

1. Admit only authenticated, eligible players with compatible version/map/ruleset and requested mode/format; deduplicate queue membership and prevent active-room/match conflicts. Party support and party composition are not yet approved in detail.
2. Obtain current authorized rating/RD snapshot, queue age and permitted connection-quality observations. Keep Normal and Ranked rating data separate. Consider candidate opponents/teams meeting hard constraints. QuickMatch queue is Ranked-only under 0075; Custom Normal is player-created, not an automatic queue. The scheduler described here applies to Ranked.
3. Score eligible assignments by balance of expected team score around 0.5, uncertainty, connection quality, queue age and (if approved) party balance/repeat-opponent control. Compare candidate maps compatible with all participants. No paid priority or Plus advantage. Do not disclose exact abuse-detection thresholds. Skill and network weights are policy parameters, not fixed here.
4. Widen reviewed soft search bounds as wait grows, with a maximum quality/latency constraint and cancellation/timeout. Never relax eligibility, mode, client compatibility or integrity constraints. Explicitly inform players when a search expands or cannot find a suitable match.
5. Atomically reserve participants, assign stable match UUID, teams, ruleset and rating snapshot, obtain readiness, then authorize the game launch only through the supported integration. On decline/timeout release reservation; do not rate the cancellation. Prevent double assignments under concurrency. Queue-age preservation and requeue UX require validation.

Optimize expected score calibration, wait-time percentiles, completion rates, connection quality, repeated pairings, party imbalance and fairness across formats. A single global pool is a product environment, not a requirement to match players despite unacceptable connection quality. Network quality may affect candidate eligibility/quality, but not directly award MMR.

## 7. Eligibility, calibration, seasons and ranks

Preserve previously approved Ranked unlock requirements: at least 50 validated Normal PvP matches, 20 hours of valid playtime, verified email, mandatory phone verification, compatible client version, required anti-cheat, and no active restriction. All apply together. No purchased exemptions; synthetic, cancelled, unresolved and ineligible games do not count; only eligible verified Normal Custom PvP counts. Actual verification, anti-cheat and trusted result collection are not yet deployed. Keep Ranked locked.

Unlock is separate from calibration. Normal begins with an internal skill prior; Ranked initialization may use an approved uncertainty-aware prior or independent default; it must not copy private Normal skill rating into public fields. Mandatory dynamic calibration requires sufficient verified evidence and uncertainty below a reviewed threshold, not a guaranteed fixed number of games. Inactivity may widen RD and re-enter a provisional state without automatically deducting MMR. Rank Confidence is a user-facing measure derived from uncertainty, not a probability of victory and not a native Glicko-2 field. Candidate display mapping: `100*clamp((RD_max-RD)/(RD_max-RD_min),0,1)` with reviewed bounds and rounding; alternatively use evidence reliability bands. Do not publish exact thresholds or claim the candidate equals Valve's formula. RD need not decrease after every observation. Review whether confidence is visible only to the owner or also publicly; default proposed owner-only. Public leaderboard and rank require calibration and eligibility.

MMR is numeric; Military Rank is a versioned monotonic mapping from eligible calibrated MMR to rank threshold and medal. No independent RP or purchased rank. Rank names/assets, thresholds, hysteresis (if any), season schedules, rollover prior/reset, rating floor, tie-breaking and promotion/demotion policies require review. Preserve old season ratings and rank history. Do not manufacture an official rank for a provisional player; use Calibrating/Unranked status. Publish effective date and version of approved policies.

## 8. Outcome integrity and player-facing explanations

| Match state | Rating treatment |
|---|---|
| Assignment, decline, timeout before trusted start | No MMR change |
| Validated completed eligible game | Rate once in the appropriate pool |
| Disputed, incomplete or untrusted result | Pending review, no official change |
| Mismatch, disconnect, surrender or abandon | Classify under approved rules and evidence; never automatic loss merely on report |
| Confirmed invalid/cheating/collusion | Exclude or correct under authorized adjudication; separate sanctions |
| Corrected verified outcome | Linked correction and deterministic recalculation of affected history under applicable policy |

Collect result evidence, participant reports, permitted replay/telemetry and provenance; a matching report or file hash alone is not proof. Use independent trusted adjudication, evidence lineage and least-privilege service roles. Do not grant Lobby or player-facing API an unrestricted verified-result/rating writer. Rating updates depend on result and model state, not combat score, purchases, APM, army mastery, telemetry detail or subscription. Network incidents and penalties are separate reviewed policy. Players receive status, rating before/after/delta (Ranked only), calibration/rank change, policy version, reason category and correction/appeal path. Explain a pending review without revealing private evidence, opponent personal details or operational anti-cheat secrets.

## 9. PostgreSQL data and transaction contract

Keep Migration 007 immutable. It already provides `competitive.rating_policies`, `seasons`, `rating_pools`, `player_ratings`, `rating_ledger`, `military_rank_definitions`. SQL inspection confirms current rating and ledger contain MMR but no RD or sigma columns. It also has a ranked-only ungranted read view, and application trigger checking eligible verified results. The trigger is a guard, not a source of truth for adjudication. No runtime access granted by 007. Its nonnegative MMR constraint must be reconciled with the final rating-floor policy (do not silently clamp the reference algorithm).

Proposed additive competitive migration, numbered only when scheduled after intervening migrations: add RD, volatility, period/snapshot identifiers, algorithm/policy version, calibration state, last active period and full before/after state to rating history; store authoritative adjudication/revision references, deterministic input digest, outcome/period order, reason codes, supersession lineage and published projection timestamps. Preserve legacy data and treat missing uncertainty as unknown, not fabricated values. Define format pool uniqueness, immutable applied policy parameters, a single valid active policy/season per scope, correction ordering and access grants. No migration until schema reviewed and prerequisites exist.

Writer transaction: authorize trusted finalization; acquire locks in deterministic order for all affected rating identities and pool/period; recheck result revision and eligible roster, season and policy; take consistent snapshot; calculate all updates or fail atomically; insert ledger and state/outbox together; enforce unique effective application per player/match/pool and idempotent retry. For batched periods, close each once with immutable input ordering, and maintain auditable per-match references without pretending a sequential per-match delta exists when using batch updates. Corrections require recalculating dependent future states, not simply subtracting the original delta. Use checkpoint + deterministic replay of affected pool history; publish a coherent replacement projection after reconciliation. Protect correction operations with separate role and explicit approvals; audit all writes. Keep full precision state and use a tested versioned rounding strategy. No live writer until tested under concurrent delivery, failure and correction scenarios.

## 10. Dotabuff-style Analytics, Discord and Plus

GZH-ANL-001 is mandatory. Persist match UUID, player UUID, mode, format, map/ruleset revision, selected and resolved army, start/end, verified outcome, eligible rating period/policy, source coverage and revision. Preserve permitted raw replays/telemetry for post-match reprocessing. Publish verified cohort metrics separately for Normal and Ranked (historical storage modes retained separately pending approved mapping); support all 12 armies and Random, map/format/season filters and sample counts. Ranked MMR history, peak, rank changes and leaderboards use approved projections. Private Normal skill rating/RD/volatility/confidence remain private; no public or Plus/Discord inference proxy from hidden rating. No unofficial synthetic results in public metrics. A public rank-derived skill cohort must use only allowed data. Unknown metrics are null/unavailable, not zero. Army Mastery is analytics, not rating.

Transactional outbox + idempotent consumers share committed changes across Game, Website, Statistics, Discord and Plus; each exposes permitted fields via API with freshness/as-of marker. Do not let a delayed Discord/analytics consumer block a verified match transaction. Strong consistency for official rating state; eventual consistency for read models. Plus conditional on legal/payment approval; post-match analytics only, no privileged matchmaking, rating, calibration, latency, anti-cheat, eligibility or live enemy data. No new paid infrastructure here.

## 11. Parameter register (none of these numeric values approved)

| Parameter | Reference or candidate | Gate |
|---|---|---|
| Initial r/RD/sigma | 1500/350/0.06 reference example | Estimate from simulation and launch policy |
| tau and solver tolerance | tau=0.5 example; 1e-6 reference tolerance | Predictive/numeric testing |
| Rating period | Batch by reviewed duration vs per-match variant | Wait/quality/order and uncertainty evaluation |
| RD bounds / inactivity | Unset | Inactivity and calibration tests |
| Rank confidence display/threshold | Unset; mapping candidate in section 7 | Review and empirical calibration |
| Initial Ranked prior | Unset | Mode separation and fairness review |
| Team adaptation and format pools | Candidates in section 5 | Simulation and observed evidence |
| Search weights, bounds, expansion | Unset | Queue simulations and connection policy |
| Ranked unlock | Existing approved eligibility requirements | Implement and enforce; do not change |
| Rank thresholds / season policy | Unset | Product Owner approval |
| Disputes / abandoned games / rollback | Unset | Integrity policy and deterministic replay |

## 12. Acceptance and rollout

- MM-01: canonical individual test vector and independent implementation cross-check; finite/stable results, repeatability, draws, extreme ratings, inactive periods, and solver failures.
- MM-02: team symmetry under swapped teams, roster permutation invariance, one observation per participant, no equal-RD unexplained asymmetry, sensitivity to uncertain players, team-size effects; compare team candidate predictive log loss/Brier score with Elo baseline and alternatives. Evaluate 1v1, 2v2, 3v3, 4v4 separately; no claims from synthetic results alone.
- MM-03: queue simulation for sparse and busy populations; wait p50/p95, connection quality, balance, cancellations, concurrent assignments, party constraints and no paid priority. Select parameters on held-out data, avoid overfitting and document limits.
- MM-04: mode isolation (including all APIs/exports, Discord and Plus), calibrated-only leaderboard, Normal Custom exclusion from official MMR, ranked gate cannot be bypassed; tests for all eligibility predicates and false/unknown evidence.
- MM-05: only trusted eligible outcomes; duplicate delivery, conflicting reports, rollback and correction lineage, service restart and concurrent rating updates; no partial ledger/outbox writes or invalid public projections. No official test accounts or shadow results in public metrics.
- MM-06: versioned policy approval, privacy/security review, source licensing review where relevant, player FAQ and match explanation examples verified against active policy. Publish release notes and changes.
- MM-07: genuine supported native login, match launch/end, trusted evidence and actual multiplayer acceptance; no synthetic GP or API pass can replace gameplay. Preserve original offline modes, gameplay, audio and video.

Rollout: offline mathematical/reference implementation -> synthetic simulation isolated from official state -> shadow evaluation with permitted verified matches when available -> policy approval -> development integration and acceptance -> controlled production authorization. Ranked remains locked, and no live MMR writer is deployed today. Migration 008 remains the next planned result/replay foundation. This document does not authorize full Engine build or any new services.

## 13. Public transparency and change control

Maintain a versioned public guide, rating policy summary, match eligibility rules, calibration explanation and correction/appeal process. State which rules are live and their effective date; show outcome status and calculation explanations in match history. Do not present illustrative numbers as current production settings. Document policy changes and migration rationale in Git, keep older policy versions for reproducible history, and refresh the handover at each substantial checkpoint. Canonical decision register remains authoritative; apply GZH-DEC-0075–0081 under the project workflow.

## 14. Reference register

- R1 — Mark E. Glickman, *Example of the Glicko-2 system*, 2022-03-22. https://glicko.net/glicko/glicko2.pdf (individual model, numerical reference, periods and volatility solver). Mathematical equations and numerical reference used for independently specified GZH design.
- R2 — Valve, *The New Frontiers Update*, 7.33 (2023-04-20). https://www.dota2.com/newfrontiers?l=english (published move to Glicko and confidence-aware rating; complete proprietary equations/parameters not available). Public search extract verified; full dynamic page did not render in the research browser.
- R3 — GZH Architecture Baseline, sections 8–9, approved project scope and open matchmaking decisions; canonical source retained in project evidence.
- R4 — `src/server/database/migrations/007_competitive_rating.sql` and `src/server/rating_service/README.md` (inspected from delivered Migration 007 package); user-observed successful deployment at `5566313`.
- R5 — `docs/08-analytics/GZH-ANL-001.md`, existing Dotabuff/Plus research and requirements.

## 15. Approved Native UI and server read contract

Online Lobby and Custom Game Lobby nickname hover and Persona (right-click player name) preserve original Zero Hour presentation and expose permitted Normal match statistics plus a separate public Ranked MMR. Replace Overall Elo with MMR; remove Monthly Elo. The public label is MMR. Normal statistics include verified match counts, wins, losses, disconnect counts, favorite side, streaks and win percentage where evidenced; unavailable values are not invented. No private Normal skill state or identifiable proxy. Military Rank and Rank Medal are Ranked-derived under the approved future policy. Rank Confidence is mandatory, but its mapping, visibility and placement are not yet approved. Use authorized original assets. The supplied video is a functional reference, not evidence of GZH integration.

Normal rating eligibility for AI, observers, FFA, uneven teams and nonstandard settings is not approved; no rating without an approved eligibility rule. Statistics eligibility and rating eligibility are distinct; retain evidence and provenance. Record Stats behavior remains to be verified. Do not treat host-controlled settings or reported results as proof of eligibility.

Existing database modes and Normal FIFO are historical implementation state, not the target contract. No silent reclassification of existing rows and no edits to applied migrations. Migration 006 acceptance is assignment-bound; Migration 007 format-pool checks also depend on assignments. Migration 008 design must accommodate both entry paths via additive lifecycle contracts. Record actual game evidence and replay provenance when supported; no trusted result from claims or hashes alone, and no rating activation. Further decisions include season/pool rules, Glicko-2 parameters and team adaptation. Keep Ranked locked.

MM-08 (required acceptance): same player UUID and separately sourced official MMR across both lobby hover surfaces and Persona; only Normal statistics in the Normal section; no public Normal rating or Elo; missing/unrated data shown accurately. No client work until the approved integration dependency is resolved.
