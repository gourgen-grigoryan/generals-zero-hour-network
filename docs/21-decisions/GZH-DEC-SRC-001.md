# Source Research and Primary Development Baseline

| Field | Value |
|---|---|
| Document ID | GZH-DEC-SRC-001 |
| Version | 1.0.0 |
| Date | 2026-11-27 (Asia/Yerevan) |
| Work item | TASK 004 — Source Code & Architecture Research |
| Decision status | Product Owner approved; conditional development baseline |
| Integration status | Prepared for controlled Git integration |
| Technical status | CONDITIONALLY FEASIBLE — static research only |

> **Historical baseline notice (2026-11-28):** This record preserves TASK 004 as originally approved. Under [GZH-DEC-CLI-001](GZH-DEC-CLI-001.md), DEC-0066 is superseded and DEC-0067 is deferred for the full game rebuild. DEC-0065, 0068 and 0069 remain in force. TASK 006 and its full-game dependency gates are suspended; the historical next increment below is not the active roadmap. EA Original remains the primary research reference.

## 1. Decision and scope

On 2026-11-27 the Product Owner explicitly approved the five principles: EA Original as the conditional primary C++ development baseline; SuperHackers and GeneralsOnline as research references only; independent build-system development; maximum preservation of original GameSpy logic and APIs; prior discussion and approval of material changes. The approval is not a build acceptance, SDK integration approval, distribution clearance or production release authorization.

| Decision | Approved policy | Rationale and qualification |
|---|---|---|
| GZH-DEC-0065 | Original EA / GameSpy First Policy | Original EA logic and verified behavior are authoritative; preserve gameplay, native workflows and networking to the maximum feasible extent. |
| GZH-DEC-0066 | EA Original Primary Development Baseline | Select `GeneralsMD` at the pinned EA revision for independent development. Conditional on dependency, build and regression gates. |
| GZH-DEC-0067 | Independent Build System Modernization | Develop our build configuration from original project evidence; do not copy alternative project implementations. Compiler, generator and flags remain subject to validation. |
| GZH-DEC-0068 | Original GameSpy API Compatibility Policy | Preserve original call contracts and behavior where feasible; evaluate lawful SDK candidates and minimal independent compatibility changes. Do not retain insecure mechanisms merely for historical fidelity. |
| GZH-DEC-0069 | Third-Party Projects — Research Only | SuperHackers and GeneralsOnline are secondary research references, not code or architecture donors. No wholesale adoption or copying. |

Rejected as primary baselines: SuperHackers and GeneralsOnline. The rationale is product identity, control of deviations and original behavior preservation, rather than a claim that either project is technically inferior. Existing approved Charter requirements and governance remain in force, including independent authentication, data authority, offline mode regression, security and approved Normal/Ranked enhancements. Any conflict between historical behavior and approved security/product requirements must be explicitly resolved; neither is silently discarded.

## 2. Pinned source references

| Reference | Repository | Revision | Role |
|---|---|---|---|
| EA | https://github.com/electronicarts/CnC_Generals_Zero_Hour | `0a05454d8574207440a5fb15241b98ad0b435590` | Primary source; Zero Hour subtree `GeneralsMD` |
| SH | https://github.com/TheSuperHackers/GeneralsGameCode | `967a361d7b4b89a13df4bcc058edfe444f1a89bb` | Secondary technical research |
| GO client | https://github.com/GeneralsOnlineDevelopmentTeam/GameClient | `6ff4044368943bfa2103daf928cff02c74c82033` | Secondary inventory reference; deep analysis deferred |
| GO services | https://github.com/GeneralsOnlineDevelopmentTeam/Services | `85dfbc7ac6f9e336f5d18939f3cd1eb20663b6ea` | Secondary inventory reference; deep analysis deferred |
| SDK candidate | https://github.com/nitrocaster/GameSpy | `d1deb2d1a951cf77933dda040b8d311cc09815a7` | Historical SDK snapshot, not confirmed 2003 release; adoption pending |

The reference clones are outside the canonical project under `Documents/GZH-References`. Do not modify or import them into the project at this stage. The pinned revisions are from the operator's acquisition/extraction evidence; no live upstream re-fetch or source build was conducted as part of this record. A local clone or header match is not integration approval.

## 3. Research evidence manifest

SHA-256 values below were computed from the supplied report bytes during documentation preparation. The reports are external evidence, not repository deliverables. Preserve them locally and do not publish raw SDK dumps or unrelated source files. Hash equality identifies report bytes, not correctness or completeness of the original source extraction. For the build architecture and initial online source reports, no independent original console hash comparison is asserted here.

| Report filename (under `GZH-References`) | SHA-256 |
|---|---|
| `GZH-EA-Build-Architecture-Analysis.txt` | `1f7b4260c7c305004d57a07015c86d0da1b5ab779dbe27808af3f908e7525976` |
| `GZH-EA-Dependency-Audit.txt` | `388c011a9acf50b9944b5d4c879046f3b7d6e05dc0741f8f8d9fbcb31247562e` |
| `GZH-EA-GameSpy-API-Audit.txt` | `18866dce48d7bed33961e8f49a6d9f37ea47e35f1cf1534c6c69782c5ad8eba5` |
| `GZH-EA-Network-Replay-Statistics-Analysis.txt` | `19b9c10e84d0ef3fd61e225116ef165d69be5d9f77d41f5ead0b3b42a6a2a5f3` |
| `GZH-EA-Online-Extended-Analysis.txt` | `7b6e5d596dfe325339c1f5ccf537076a45f2cb9516527a7494c3872a530bf4e1` |
| `GZH-EA-Online-Source-Analysis.txt` | `00ea8818309ca386b02beb65d579ed6d0b2f7062e7717d68553f7cc0665e1675` |
| `GZH-GameSpy-SDK-Compatibility-Audit.txt` | `52d550d157702c7ae0616bb209e31d32240f5a5d592e214c5ee1647a66087437` |
| `GZH-SuperHackers-Architecture-Analysis.txt` | `8fa28459e1081c5e938e9211f8a5657a67fc5a24592f1f07ebed01cc17a020e2` |

## 4. Verified static findings and boundaries

References below identify original source files and original source line numbers where specified, not report line numbers. Unless noted, EA paths are relative to `GeneralsMD/Code/`.

| Domain | Evidence / finding | Boundary |
|---|---|---|
| Native Online | `GameEngine/Source/GameClient/GUI/GUICallbacks/Menus/MainMenu.cpp:1468–1493` separates Online patch-check entry from LAN lobby entry. | Does not establish a working Online service. |
| QuickMatch | `WOLQuickMatchMenu.cpp:1324–1356,1648` and `GameEngine/Source/GameNetwork/GameSpy/Thread/PeerThread.cpp:1829–1849,2452` show matched response, game seed and MatchBot message handling. | Full callback/state transition and original service behavior require targeted confirmation. |
| MatchBot | `Tools/matchbot/generals.cpp:467–505,628–634` in Zero Hour shows rating filters, map intersection check, weighted fitness and a loop incrementing `i3` while testing `i5`. | Potential bugs require isolated regression cases; no runtime reproduction or patch approved. |
| Build | EA `README.md` describes Win32/VC6 and modern compiler migration requirements; `RTS.dsp`, `RTS.dsw` document original target and dependencies. | Modern compiler/independent build system not configured or tested. |
| GameSpy dependency | Dependency audit identifies 29 of 34 workspace project paths; five absent GameSpy projects (HTTP, Patching, Peer, Presence, Stats). | Counts refer to project paths, not build readiness or all missing dependencies. |
| SDK symbol discovery | 78 of 82 lexical candidate names have header hits in the pinned SDK; four misses include internal/debug names. | Not 95% API/ABI or runtime compatibility. Lexical discovery can miss APIs, macros and indirect calls; comments can create false positives. |
| SDK signature mismatch | EA `BuddyThread.cpp:273` uses two arguments for `gpInitialize`; candidate `src/GameSpy/GP/gp.h:847–856` requires four. Its `gpConnectNewUser` declaration at 913–925 also contains unique nickname and CD-key parameters. | Compatibility mapping and authentication design remain open. |
| SDK evolution | `src/GameSpy/GP/changelog.txt:75,152–155` records partner ID and namespace additions. | Exact EA-era SDK version unverified. |
| Routing | `GameEngine/Source/GameNetwork/ConnectionManager.cpp:1474–1508` shows conditional direct-send and player packet-router paths. | External relay is not equivalent to the in-game packet router. |
| Frame synchronization | `Network.cpp:489–496` computes execution frame from current frame + run-ahead and previous execution frame; `ConnectionManager.cpp:1552–1593` checks readiness, requests resend and consults disconnect manager. | Preserve semantics; deterministic behavior under modern compiler must be tested. |
| Replay | `GameEngine/Source/Common/Recorder.cpp:553–562,827–840` uses GENREP and writes/reads native `time_t` fields. | Binary compatibility risk; need retail fixtures and explicit layout tests. |
| Statistics | `GameEngine/Include/Common/ScoreKeeper.h:74–100,125–131` tracks economy and object counts; `StatsCollector.h:74–110` tracks commands and periodic telemetry. | Exact metric definitions, persistence, eligibility, completeness and server authority not validated. |
| Secondary research | SH README and CMake extraction demonstrate a modern C++20/VS2022 build direction. GO client/services inventory identifies candidate domains. | No external implementation adopted; deep GO comparison deferred by scope decision. |

Behavioral reference: `https://www.youtube.com/watch?v=vM9nD-0cnHg`, relevant segment 00:00–00:25 (operator-supplied reference). Use for native QuickMatch UX comparison, not as proof of server implementation, latency target or exact revision.

## 5. Dependency resolution and feasibility

All entries remain open for actual integration. Prefer legally available original-compatible components; independently implement adapters/replacements only when justified and approved. Use dependency manifests, provenance, version pinning, build tests and functional regression. No unsupported SDK downloads or execution are authorized by this document.

| Dependency group | Candidate resolution | Gate |
|---|---|---|
| GameSpy GP, Peer, HTTP, Patching, Stats, Chat, QR2 and supporting modules | Evaluate pinned historical SDK, signature and callback semantics; independent services and minimal adapters | Source provenance, license, dependency closure, offline test harness, secure auth and integration PoC |
| DirectX / D3DX8 | Preserve legacy rendering semantics initially | Lawful compatible SDK, compile/link and device initialization |
| STLport 4.5.3 | Evaluate original patch and current MSVC STL migration requirements | Memory allocator, container and deterministic simulation tests |
| Miles / Bink / Asimp3 | Evaluate lawful SDKs/runtime and interface-compatible alternatives | License, actual target references, audio/video regression |
| zlib / LZH-Light | Maintain original compression format compatibility | Version/security/license review and golden file tests |
| BYTEmark / Granny / SafeDisk / 3DSMax / NVASM | Establish actual configuration-specific necessity; defer tooling only if justified | Build graph, legal assessment and explicit scope decisions |
| Version generators | Preserve version/replay semantics; assess reproducible metadata and privacy | Stable version contract; no personal-machine identifiers in public artifacts |

EA README requires ownership of the game for compiled binaries; game assets and trademarks are not licensed merely by GPL source availability. EA license is GPL-3.0-or-later with additional terms; retain notices, mark modifications and meet corresponding-source obligations where applicable. The SDK report contains an IGN 2011 BSD-style three-condition notice; individual component provenance and obligations remain to be verified. Neither a root license nor API similarity establishes legal clearance for every dependency. No copyrighted game assets or proprietary SDK binaries are approved for redistribution.

## 6. Open risks and quality gates

| Candidate risk | Evidence / concern | Required next validation |
|---|---|---|
| Source/build incompatibility | Legacy compiler flags, missing external projects and SDKs | Clean x86 compile/link, documented fixes; keep original source selection/exclusion rules |
| SDK contract drift | GP signature changes and incomplete lexical inventory | Full used API/type/callback contract and isolated tests |
| Lockstep/replay drift | Compiler, floating point, native serialization and CRC differences | Real retail replay corpus, multi-client frame/CRC and gameplay regression |
| NAT/latency | Original routing, changing NAT environments and player performance | Direct/relay feasibility, jitter/loss, timeout and packet-router failover tests |
| MatchBot correctness | Suspected rating fitness and iterator issues in original source | Reproduce in controlled tests and discuss intended behavior before change |
| Uninitialized frame result | `ConnectionManager.cpp:1554–1580` may read uninitialized `frameRetVal` if no eligible frame-data entry | Establish reachable path, regression test before repair |
| Result authority | Client-origin statistics and historical submission patterns | Idempotent backend validation and dispute/desync handling |
| Credential exposure | `PersistentStorageThread.cpp:619,872` includes password logging | Never log credentials; verify modern auth and secret handling |
| Licensing and redistribution | Missing proprietary dependencies, game assets and trademarks | Component-specific license review; release clearance separate |

Status: research findings, not formal tested defects or accepted residual production risks. No severity score is asserted before risk assessment. Earlier exploratory reports contained preliminary conclusions; only the narrow static findings above are relied on for the baseline decision. Runtime tests, full API completeness and full cross-version comparison are not claimed.

## 7. TASK 004 disposition and next increment

| Step | Disposition |
|---|---|
| 01–04 | Acquisition, revision identification and discovery recorded |
| 05–07 | Selected original online, MatchBot and build architecture static evidence reviewed; detailed contract/bug verification continues when relevant |
| 08 | Conditional dependency/SDK feasibility; unresolved integrations retained |
| 09–10 | Selected networking, replay and statistics static findings recorded; runtime gates pending |
| 11 | Scoped secondary comparison; GO deep dive intentionally deferred (research only) |
| 12 | CONDITIONALLY FEASIBLE, not proof of a working build |
| 13 | Product Owner approved EA Original conditional baseline and five principles |
| 14 | Pending reviewed diff, commit, push, PR approval, merge and synchronized main verification |

Next increment: TASK 005, read-only Windows C++ toolchain inventory and dependency planning. Initial candidate is Win32/x86 with MSVC and independent CMake; confirm compiler, SDK, generator and standard in the relevant feasibility gate. TASK 006 is independent baseline build; offline startup, Single Player, Skirmish, LAN and replay regression precede native Online restoration. Detailed ordering and technology choices beyond the approved five principles remain planning proposals. Do not install dependencies or import upstream source in TASK 004.

## 8. Change history

| Version | Date | Description |
|---|---|---|
| 1.0.0 | 2026-11-27 | Record Product Owner's EA-first decision, static evidence, conditional feasibility, deferred alternatives and integration gates. |
