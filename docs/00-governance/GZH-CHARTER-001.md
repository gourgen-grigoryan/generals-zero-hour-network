# Generals Zero Hour Network — Project Charter

## Document control

| Field | Value |
|---|---|
| Document ID | GZH-CHARTER-001 |
| Version | 1.3.0 |
| Approved review | 0.2.0 |
| Date | 2026-11-29 |
| Status | APPROVED product direction — Git integration pending |
| Classification | Internal |
| Checkpoint | GZH-P00-004 |
| Accountable authority | Product Owner |
| Repository | gourgen-grigoryan/generals-zero-hour-network |
| Integration branch | docs/task-030-native-game-feasibility |
| Companion document | GZH-DEC-RECON-001 — Decision Reconciliation |

This document consolidates the product direction discussed to date. Approval of an objective or requirement is not evidence that its implementation is feasible, complete, legally authorized or tested. Detailed requirements, decisions, risk records, architecture and acceptance evidence shall be maintained separately and linked to this charter. Numerical targets are planning candidates unless explicitly identified as approved budgets or eligibility rules.

## 1. Executive summary

Generals Zero Hour Network (ZH Network) is an independent community-oriented multiplayer ecosystem for Command & Conquer: Generals Zero Hour. It aims to preserve the original game's identity while improving native online connectivity, fair competition, player onboarding, security, reliable statistics and community services. The project will use a local-first, evidence-based engineering process. No production infrastructure, commercial service or public distribution is authorized by this charter alone.

## 2. Vision and mission

**Vision:** A trusted, unified global online environment where Zero Hour players can discover opponents, compete fairly, build a persistent player identity and study their performance without unnecessary technical barriers.

**Mission:** Develop, validate and operate a native online ecosystem that preserves the original game experience, prioritizes quality and integrity, and remains financially and technically sustainable.

## 3. Strategic objectives

| ID | Objective |
|---|---|
| OBJ-001 | Native integration directly through Multiplayer → Online. |
| OBJ-002 | One global environment without mandatory manual region selection. |
| OBJ-003 | Preserve original 2003 QuickMatch behavior as an explicit reference. |
| OBJ-004 | Ranked QuickMatch for 1v1–4v4; player-created Normal Custom Match. |
| OBJ-005 | Reliable competitive progression through MMR, calibration and Military Rank. |
| OBJ-006 | Defense-in-depth anti-cheat and validated results. |
| OBJ-007 | Professional, synchronized player, army, map and match analytics. |
| OBJ-008 | Independent account identity, secure persistent login and simple onboarding. |
| OBJ-009 | Automatic network optimization with direct connectivity and relay fallback where validated. |
| OBJ-010 | Integrated website, community, optional Discord services and competitive events. |
| OBJ-011 | Transparent community funding without competitive advantages. |
| OBJ-012 | Governed, extensible and synchronized data architecture. |
| OBJ-013 | Traceable engineering, reproducible builds and evidence-based release acceptance. |
| OBJ-014 | Preserve original offline and LAN gameplay. |

## 4. Product identity and guiding principles

Original game title: Command & Conquer: Generals Zero Hour. Project and independent service name: Generals Zero Hour Network. No game rebranding. Preservation of the original identity does not grant trademark rights or authorize distribution of a modified program under EA marks; modified origin must be accurately disclosed and public presentation requires legal clearance. Short name: ZH Network. Native online welcome title: **GENERALS ZERO HOUR ONLINE**. The project must not imply EA affiliation or endorsement. Branding and distribution are subject to legal review.

Quality, player experience, fairness, security, privacy, performance, original identity, maintainability, evidence-based feasibility, documentation, change traceability and financial sustainability guide every decision. The Product Owner retains final decision authority. English is the working language for code and repository documentation; Armenian is used for project discussions. Initial UI language is proposed as English; localization scope remains open.

## 5. Business requirements

| ID | Requirement |
|---|---|
| GZH-BR-001 | Independent online platform for Zero Hour. |
| GZH-BR-002 | Unified international player environment. |
| GZH-BR-003 | Fair, reliable competitive games. |
| GZH-BR-004 | Preserve the original game identity. |
| GZH-BR-005 | Minimize onboarding and networking friction. |
| GZH-BR-006 | Reliable professional analytics. |
| GZH-BR-007 | Protect players and service integrity against abuse. |
| GZH-BR-008 | Build a healthy international community. |
| GZH-BR-009 | Sustainable operation and financing. |
| GZH-BR-010 | No paid competitive advantage. |
| GZH-BR-011 | Long-term technical maintainability. |
| GZH-BR-012 | Controlled, reproducible infrastructure. |
| GZH-BR-013 | Complete, traceable technical documentation. |
| GZH-BR-014 | No unsupported implementation decisions. |
| GZH-BR-015 | Respect intellectual property and licensing obligations. |

## 6. Scope and system boundaries

The following logical domains are proposed for requirements ownership, not a mandate for separate services: Native Game Client; Native QuickMatch; Matchmaking; Competitive Progression; Enterprise Anti-Cheat; Advanced Analytics; Web Platform; Social and Community; Discord Ecosystem; Network Services; Identity and Authentication; Player Onboarding; Esports; Financial Sustainability; Infrastructure and Operations. Unified Data Architecture, governance, legal compliance and quality assurance are cross-cutting responsibilities.

Out of scope: a new game engine from scratch; full game engine rebuild under the current increment; mandatory VPN, virtual adapter, manual server IP, manual region or external launcher for normal play; paid matchmaking priority, rank advantage, improved network quality or differential anti-cheat; compulsory Discord; real-time coaching that provides unfair information; unauthorized redistribution of game assets; paid hosting without justified need; unsupported or unapproved features. Existing LAN prototype work is to remain untouched unless a separate decision authorizes changes.

## 7. Native client and original game preservation

The normal user entry point is the game itself, through Multiplayer → Online. Audit existing EA and candidate upstream code, GUI definitions, assets, dependencies and licensing; pin relevant upstream revisions. Use a lawful, verified existing Zero Hour installation (target 1.04) as the runtime baseline and an isolated test installation before modifying client behavior. The target is a unified native game experience with original visual identity and gameplay, including project-required tabs and extended options. DEC-0091 selects Visual Studio 2022, C++20, Windows x86, Release as the primary candidate build profile and VC6 SP6 as a retail compatibility research reference; final acceptance requires build and regression validation. Under DEC-0089, read-only engine feasibility research is authorized; a full game engine rebuild and third-party adoption remain suspended pending separate approval. Any implementation must follow approved requirements and validated feasibility. EA Original remains the primary source research reference. See [GZH-DEC-CLI-001](../21-decisions/GZH-DEC-CLI-001.md) and GZH-DEC-0070–0074. Do not modify the player's active third-party installation during experiments.

Review Main Menu, Multiplayer, Online login and welcome, QuickMatch and setup, Custom Match and Create Game, lobbies, My Persona, Communicator, Options, loading, in-game UI, disconnect/mismatch handling, results and Battle Honors. Changes must be justified by an approved requirement; review does not imply redesign of every screen.

Welcome screen requirements: exact title GENERALS ZERO HOUR ONLINE; professional typography and hierarchy; no ASCII separator lines; WEBSITE, STATISTICS, DISCORD and SUPPORT controls fixed independently of scrolling content; preserve original military portraits, rank medals and progress-bar identity rather than replacing them with generated assets. Use authorized original resources where available. Exact historical assets and rendering behavior must be verified. Visual mockups are deferred until native GUI capability is validated; they are not acceptance evidence.

Single Player, Skirmish and LAN must retain their original functionality and must not depend on ZH Network authentication or production service availability. Relevant changes and releases require regression testing of these modes, plus replay and save/load compatibility as applicable. Existing store or operating-system requirements are outside the new service's control.

## 8. Native QuickMatch and matchmaking

Preserve the original 2003 EA/GameSpy QuickMatch user-facing behavior as the reference, including historically documented setup, search and progress semantics where verified. Review the original Generals and Zero Hour manuals, source code and protocol behavior separately. The exact legacy matching algorithm is not yet established. No claim of identical historical implementation shall be made without evidence. Departures from the verified reference require documented approval.

Ranked QuickMatch is the sole automatic competitive matchmaking path and supports 1v1–4v4. Custom Match is the player-created Normal path. Only eligible verified Normal outcomes affect independent private Normal skill rating; Normal never changes official MMR. Matchmaking considers connection quality and skill under approved rules, not mandatory regions. Party support, acceptance, map/version compatibility, lobby creation and ready-state details require validation.

Shared Normal/Ranked QuickMatch queues are superseded by GZH-DEC-0075–0081. Simulate Ranked queue quality and waiting times before activation. No global eight-player limit: the game limit applies per match, with concurrent matches supported. Capacity must be demonstrated.

## 9. Competitive progression

Use MMR (Matchmaking Rating), Military Rank and Rank Medal terminology; RP and Elo display are excluded. Official MMR is exclusively Ranked; Normal skill rating is private and independent. Glicko-2 is the approved adaptive direction for both tracks; dynamic calibration and Rank Confidence are mandatory. Team adaptation, numerical parameters, rank thresholds, medal mapping, format pooling and season policy require validation and approval. Statistics and analytics remain independent. Online Lobby and Custom Game Lobby nickname hover and Persona expose permitted Normal statistics and separate Ranked MMR; preserve original UI. No identifiable private Normal rating proxy.

Ranked eligibility requires all of: 50 validated Normal PvP matches; 20 hours of valid playtime; verified email; mandatory phone verification; no active restriction; required anti-cheat and compatible client version. No paid exemptions. Calibration is separate from unlocking Ranked. A minimum of five matches and uncertainty/confidence-based placement were proposed, not accepted as final rules. Store rating changes with match identity, rule/algorithm version and audit evidence. Handle invalidated results under a separately approved correction policy.

## 10. Game lobbies and social experience

Define Community Room, Party Lobby and Game Lobby responsibilities. Provide a global community entry point without forced geographic division. Evaluate friends, blocking, chat, invites, party readiness and safe ownership transitions. Custom game discovery should support meaningful filters and game compatibility information; server-governed matchmaking lobbies use approved immutable competitive rules. Custom games may support AI and observers under validated game rules; competitive matchmaking is intended for human PvP. No unapproved changes to game rules.

Support the 12 original armies: USA, Air Force, Laser, Superweapon; China, Tank, Infantry, Nuke; GLA, Toxin, Stealth, Demolition. Random is a selection option, not a thirteenth army. Record both selected and resolved army when available and validated. Validate map, client version, teams, slots, rules and outcomes. Host recovery, timeouts, disconnect handling and match lifecycle require detailed feasibility assessment.

## 11. Identity and authentication

Approved direction: Variant C — Independent Hybrid Authentication with persistent automatic login. Own permanent player identity and account management; native login entry point, secure first-time authentication using the project's own service, and verified email. Download must not be unnecessarily coupled to registration (proposed onboarding detail). External providers may be considered optional integrations; they shall not be mandatory for core access.

Normal experience after successful first authentication: launch game → Multiplayer → Online → automatic session validation/refresh → welcome screen. No repeated manual credentials or browser prompt while the session can securely be restored, including after game or computer restart. Reauthentication is permitted when necessary for expiry, revocation, explicit sign-out or security. Never store plaintext passwords or expose tokens in logs. Provide secure account recovery, session invalidation and device/session management as requirements to specify. Nickname changes must preserve permanent user identity and match/rating history.

OAuth/OIDC, Authorization Code with PKCE, TLS, protected Windows token storage, token rotation and a self-hosted identity solution are candidates, not selected or tested architecture. Proposed token lifetimes (15-minute access, 90-day inactivity, 365-day maximum) and Remember Me default remain pending security review. Phone verification is mandatory for Ranked, not for ordinary offline use or ordinary registration. SMS vendor, phone-change rules, retention, recovery, fraud limits and costs remain open. Do not publish phone or private identity information.

## 12. Player onboarding, updates and support

Proposed journey: official website → installer → detect/select legitimate existing Zero Hour installation → validate and configure authorized components → launch game → native Online authentication → first match → validated stats → Ranked eligibility and calibration. Offer official acquisition guidance for players without a licensed copy; never imply that the project supplies unauthorized game data.

Assess Steam and EA installations; automatic detection and manual fallback; signed packages, integrity verification, backup, repair, safe uninstall and rollback. Preserve original installation and offline functionality. No standalone launcher GUI is part of the target product. Independent installer and updater components handle installation and maintenance; in-game options and status provide the normal user interface, subject to technical and legal validation. Updates must not interrupt ongoing multiplayer matches. Assess resume, atomic update and compatibility checks. Diagnostic messages must be actionable; collection of crash or network diagnostics must be privacy-conscious and appropriately consented. Installer, update and recovery behavior require practical tests.

## 13. Network optimization

One global service, multiple concurrent matches and no mandatory manual region/IP selection. Evaluate direct P2P connectivity, NAT traversal and relay fallback for the actual engine/network architecture. Use measured latency, jitter and loss where technically available; balance matchmaking quality, connectivity and waiting time. No paid network-quality advantage. Test across different NATs, connection types, regions and failure scenarios. Do not promise zero lag or a geographic capacity before measurements. Initial Europe control-plane hosting is a planning candidate; final locations and topology require testing and cost assessment.

## 14. Enterprise anti-cheat and trust

Security starts during architecture, not after feature development. Cover map information abuse, intentional desync/mismatch, game/client integrity, unauthorized memory or code manipulation, network and game-logic abuse, disconnect exploitation, fabricated results and replay tampering, boosting, match fixing, smurfing and ban evasion. Distinguish accidental technical failures from deliberate abuse. Assess hidden-information exposure inherent in lockstep networking; client integrity checks alone cannot guarantee protection from map hacks.

Use defense in depth, a documented threat model, evidence-based enforcement, privacy minimization, false-positive management, audit trails and appeals. No claim of unbypassable anti-cheat is authorized. Ranked eligibility and outcomes are subject to validated controls. All players receive equivalent protection; no invasive collection or kernel-level design is approved by this charter. Obtain appropriate independent security review before production where risk demands it; AI review is not an independent audit.

## 15. Statistics and analytics

Build professional Dotabuff-inspired analytics with original design. Scope includes player career, match history, mode and format breakdowns, periods, map/army performance, pick and win rates, all 12-by-12 army matchups, streaks, teammate/opponent performance, competitive leaderboards and validated match details. Provide sample-size context, explicit filter definitions and consistent statistical denominators. Store Random selection and resolved army separately. Replay access and unit/building/resource statistics depend on verified capture and lawful distribution.

Advanced APM, economy timelines, build orders, map control, army composition, battle timelines, post-match coaching and advanced comparative reports require replay parsing/telemetry R&D. No live competitive coaching. Additional website proposals such as player comparison, build-order academy, clan features, party finder, esports center, achievements, career timeline, shareable match cards, year-in-review and streamer tools remain candidates, not blanket commitments.

## 16. Unified data architecture

Maintain a single authoritative logical data model across authentication, client, backend, matchmaking, website, analytics, ratings, ranks, replays, social, security, Discord and authorized financial services. This does not require one physical database or direct access from each service. Define domain ownership, stable identifiers, entity relationships, data contracts and a master data dictionary. Clients and external integrations access controlled APIs, not database credentials.

Candidate identifiers include user_id, identity_id, session_id, match_id, match_participant_id, lobby_id, queue_entry_id, party_id, team_id, mode_id, format_id, army_id, map_id, map_version_id, game_version_id, ruleset_id, result_id, rating_event_id, rating_pool_id, calibration_id, rank_id, medal_id, replay_id, security_event_id and audit_event_id. Additional social, event and financial entities require documented necessity. Final naming, key types, scope, uniqueness, relationships and retention are open. Team identity may be match-scoped; IDs must be designed accordingly.

One match has one authoritative match_id and linked participants; all profile views refer to that match. Validate results before authoritative statistics/rating updates. Handle retries idempotently; prevent duplicate matches and duplicate rating changes through appropriate transactional and uniqueness controls. Use strong consistency for authoritative competitive changes; derived views may update asynchronously under explicit freshness and reconciliation requirements. Preserve historical facts, versions and auditability subject to lawful retention/deletion. Design for migrations, concurrency, access control, privacy, recovery and growth. No database engine, messaging technology or physical topology is selected yet.

## 17. Website, community, Discord and esports

The website is the official entry point for downloads, account management, statistics, rankings, match history, community, support, news, status and funding. Design responsive, accessible, professional and original interfaces; WCAG 2.2 AA is a proposed reference target. Multiple distinct HTML UI prototypes are intended for later review, not a substitute for implementation. Discord is an official community direction and must not be a dependency of core gameplay. Optional account linking, bot, roles, commands, moderation and notifications require API, security and privacy assessment. Tournaments and esports policies are separate specifications; no tournament format or paid eligibility is approved by this charter alone.

## 18. Financial sustainability and legal compliance

Approved financial decisions GZH-DEC-0025–0033: free Online access for eligible lawful game users; voluntary community donations as primary funding; no paid competitive advantages or priority; EUR 350/month preliminary production operating budget; public aggregate financial transparency; unified financial data integration; Plus only after legal review; reserve target of three months' operating expenses; mandatory legal and payment-provider validation.

At the approved planning budget, annual recurring baseline is EUR 4,200 and reserve target is EUR 1,050, excluding unmodeled taxes, fees and setup costs. These are targets, not actual expenses or authorization to spend. Local-first development has no paid hosting commitment. Evaluate small external staging/beta capacity before dedicated infrastructure; revalidate any Hetzner prices and actual capacity requirements before procurement. Costs for SMS, relay, backup and payments remain uncertain.

EA modding policy, GPL and other upstream license obligations, copyright, trademark use, asset distribution, privacy and local payment/tax requirements must be verified by appropriate evidence and qualified advice where necessary. Donations, sponsorship and Plus must not violate applicable conditions. Plus pricing and features are not approved for sale. No in-game payment, donor privileges or commercial launch before legal clearance. Use authorized hosted payment processing, verified callbacks, idempotent financial records and reconciliation; do not store full card credentials. Financial entitlements must not influence matchmaking, ratings, protection or network quality. Publish aggregate expenses, funding and reserves without exposing private donor data.

## 19. Infrastructure and development strategy

Local-first. Existing repository and host audit are the starting baseline. The Product Owner supplied a clean main working tree at 0acd35d, matching the locally recorded origin/main, with four commits and eight tracked files. Live remote freshness has not yet been independently checked. Canonical Windows workspace: `C:/Users/gourg/Documents/Generals Zero Hour Network`. The recorded host audit identifies Windows/Hyper-V availability and limited local resources. Windows C++ development plus Hyper-V Ubuntu Server is a proposed environment ADR, not a final architecture decision. No VM has been created at the recorded checkpoint. Proposed VM resource values, storage paths, Linux runtime paths and development toolchain must be checked against the host audit before implementation. Preserve existing WSL environments.

Evaluate modular backend before unnecessary service fragmentation. Containerization, CI/CD, configuration management, database, caching, observability, staging and production deployment tools require appropriate ADRs. Do not assume Kubernetes, microservices, high availability or a particular provider. Validate backups, recovery, capacity and production security. Use controlled versioned artifacts, deployment approvals and rollback procedures. No direct copying of an unvalidated development VM to production.

## 20. Project organization and authority

The Product Owner is accountable for final requirements, architecture decisions, budget, acceptance and release authorization. Engineering roles cover project/technical management, business and requirements analysis, system/software/database architecture, C++ and engine development, networking, backend/API/web, identity, anti-cheat/security, matchmaking/rating/replays, data engineering and analytics, DevOps/SRE, design, QA/performance, release/configuration, technical writing, compliance, finance, community, esports, support and incident management. These are responsibilities, not claims of a staffed organization. Detailed role register and responsibility assignments belong in governance documents. One person may hold several roles; independent review must not be falsely represented.

## 21. Engineering governance and change control

Discuss → Research → Feasibility → Specify → Design → Review → Approve → Implement → Validate → Document → Diff review → Commit → Push → Verify → PR review → Merge → Checkpoint. A research PoC may precede final feasibility only as separately approved, tracked work. Preserve approved, rejected, deferred, removed and superseded decisions with rationale and history. No silent requirements changes, destructive history rewrite, force push, unapproved spending or production deployment. Use atomic commits, linked requirements/issues/tests and verified remote changes. Preserve merge history using the approved PR workflow; check actual repository state before each write.

Definition of Done: approved requirements; applicable feasibility and architecture evidence; code and documentation alignment; functional, integration, security, regression, performance and data tests as applicable; resolved or formally accepted risks; traceability; reviewed diff; verified commit/push and PR merge; appropriate Product Owner acceptance. Mark genuinely inapplicable tests with rationale, never fabricated pass results. Documentation and code evolve together. Referenced industry standards are guidance, not a claim of certification.

## 22. Mandatory feasibility gate and risk management

Every material feature, architectural pattern or technology must be assessed before implementation approval. Examine source/dependencies, compatibility, networking, performance, security, privacy, legal constraints, infrastructure, costs, maintainability, testability and user experience. Cite evidence and pinned revisions; execute authorized PoCs as required. Verdicts: FEASIBLE, CONDITIONAL, UNVERIFIED or NOT FEASIBLE. Lack of evidence is UNVERIFIED, not proof of impossibility. Reject infeasible candidates with rationale and alternatives; preserve their decision history. Track product approval, technical feasibility, implementation and verification separately.

Maintain centralized risk register with owners, likelihood, impact, mitigation, residual risk, evidence, review cadence and escalation. Use the accepted 5×5 methodology direction; scoring thresholds and owners require detailed governance specification. Initial priority areas: engine/dependency limitations; anti-cheat and result integrity; account/session compromise; licensing; data loss/migration/recovery; DDoS/NAT/latency/desync; queue fragmentation; false positives; update and offline regressions; funding and hosting failures; privacy/SMS fraud; third-party changes; developer concentration and technical debt. Unacceptable critical risks block production release. Establish business continuity and disaster recovery plans and test them.

## 23. Acceptance and success criteria

Use requirement, component, system, integration, security, performance, operational, user and Product Owner acceptance levels. Define release-specific scope, measurable criteria and evidence before implementation. All applicable mandatory tests must pass. Testing includes unit, component, integration, end-to-end, regression, compatibility, security/anti-cheat, performance, load, stress, soak and recovery. Record test ID, version, environment, expected/actual outcomes and evidence. No unverified claim of readiness.

Proposed quality targets (measurement windows, percentiles, workload and support matrix remain to be specified):

| Metric | Planning target |
|---|---|
| Production service availability | ≥99.9% |
| Crash-free client sessions | ≥99.9% |
| Successful supported installations | ≥99% |
| Registration active time (excluding email delivery) | ≤60 s |
| Onboarding with compatible existing game | ≤5 min |
| Game detection | ≤10 s |
| Automatic authentication with valid session | ≤3 s |
| Website LCP at p75 | ≤2.5 s |
| RPO / RTO | ≤15 min / ≤4 h |
| Mandatory requirement traceability / applicable mandatory tests | 100% / 100% pass |
| Known unresolved critical vulnerabilities at release | 0 |
| Duplicate authoritative matches or rating updates in acceptance tests | 0 |
| Unauthorized Ranked access in acceptance tests | 0 |

Capacity, latency, FPS, queue time and synchronization freshness targets must be based on evidence. Acceptance must include repeated result submissions, concurrent matches, independent Normal/Ranked ratings, Normal Custom without official MMR change, nickname continuity, game/web/Discord consistency, restart/migration/restore, disputed outcomes, persistent authentication after restart and offline/LAN regression. Success also includes community health, financial sustainability, original identity and long-term maintainability.

Release gates: requirements and design approval; verified feasibility; applicable functional/security/network/data/regression tests; recovery evidence; legal review; documentation; operational readiness; Product Owner authorization. Unacceptable critical risks or missing mandatory evidence block release. Alpha/Beta testing is not production acceptance.

## 24. Roadmap and deliverables

Phase 00 Foundation; 01 Research and Feasibility; 02 Core Architecture; 03 Development Infrastructure; 04 Core Platform; 05 Native Client Integration; 06 Competitive Systems; 07 Security and Integrity; 08 Statistics; 09 Digital Ecosystem; 10 Onboarding/Distribution; 11 Integration and QA; 12 Closed Alpha; 13 Closed Beta; 14 Production Release; 15 Continuous Improvement. These are planning domains, not a rigid serial schedule: security starts at architecture, minimum local infrastructure is in Phase 00, and testing is continuous.

Phase 00 checkpoint baseline (reconciled with the Product Owner’s supplied local repository transcript, not a live remote verification):

| Checkpoint | Status |
|---|---|
| P00-001 Environment audit | Complete |
| P00-002 Repository foundation | Complete |
| P00-003 Infrastructure audit | Complete |
| P00-004 Project Charter | Product Owner approved — repository integration pending |
| P00-005 Engineering governance | Pending |
| P00-006 Documentation standard | Pending |
| P00-007 Git management | Pending |
| P00-008 Master requirements baseline | Pending |
| P00-009 Development environment ADR | Pending |
| P00-010 Hyper-V setup | Pending |
| P00-011 Ubuntu installation | Pending |
| P00-012 SSH/security | Pending |
| P00-013 Infrastructure validation | Pending |
| P00-014 Foundation baseline release | Pending |

Required future deliverables include requirements baseline, architecture/ADR register, feasibility reports, source/license audit, data entity register and dictionary, API/data contracts, native UI specs, security/threat model, matchmaking/rating specs, financial/legal policies, risk register, test plans/evidence, deployment/runbooks and release records. Create only needed documents and directories under version control; avoid empty placeholders.

## 25. Approval, open decisions and revision history

The Product Owner explicitly approved GZH-CHARTER-001 v0.2.0, GZH-DEC-RECON-001 and the proposed repository structure on 2026-11-26, and authorized preparation of v1.0.0 and controlled Git integration. This version preserves the approved substantive requirements and records that authorization. Live remote freshness and ID availability must be checked before any repository write. Save approved files in the canonical workspace, review diffs, commit and push, verify the remote branch, obtain PR approval, merge, synchronize main and verify the final checkpoint. Product approval does not imply technical validation, legal clearance, implementation completion or repository integration.

| Version | Date | Description | Status |
|---|---|---|---|
| 0.1.0 | 2026-11-26 | Consolidated charter review draft | Pending full-document approval |
| 0.2.0 | 2026-11-26 | Reconciled with supplied repository baseline; no scope changes | Pending full-document approval |
| 1.0.0 | 2026-11-26 | Approved v0.2.0 content promoted; approval and integration status recorded | Product Owner approved; Git integration pending |
| 1.1.0 | 2026-11-28 | Existing-client-first scope and full-game build suspension; product requirements retained | Product Owner approved scope; Git integration pending |
| 1.2.0 | 2026-11-29 | GZH-DEC-0075–0081; Dual-Track, Glicko-2 and native statistics requirements | Product Owner approved direction; implementation pending |
| 1.3.0 | 2026-11-29 | GZH-DEC-0082–0091; unified native experience, original title and visual identity, no standalone launcher GUI, controlled feasibility, candidate build strategy and legal gates | Product Owner approved direction; Git integration pending |
