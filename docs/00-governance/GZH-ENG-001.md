# GZH-ENG-001 — Controlled GameEngine Feasibility Assessment

Version: 1.5.0 | Date: 2026-11-30 | TASK 030

Status: Profile A1 isolated build/static feasibility and read-only runtime prerequisite inventory PASS. Runtime readiness not established; environment preparation, launch, installation, adoption, legal release and production acceptance remain gated.

## Scope and authority

DEC-0082–0090 establish a unified native game experience, preserving the original Command & Conquer: Generals Zero Hour identity, visual design, gameplay and balance while adding approved native options and tabs. No standalone launcher GUI. Independent installer/updater components are intended; design and deployment are not accepted. DEC-0069, 0072 and 0073 continue to constrain implementation. DEC-0089 authorizes read-only source research, dependency and licensing audit only. Do not adopt third-party implementation, checkout a build workspace, configure, compile, link, execute third-party builds, modify installations, alter services/database, or distribute without separately approved scope. No external credential interception or binary patching. Existing Ranked requirements remain authoritative.

## Evidence baseline

- Canonical main 2453c0fe4178922f9e728ca132bcfad3d3efc497 (operator verified local and remote). TASK 029 increment 01 closed after PR #11; migration 009.
- Reference origin https://github.com/TheSuperHackers/GeneralsGameCode.git; pinned commit 967a361d7b4b89a13df4bcc058edfe444f1a89bb. Operator TASK 030.04 verified 19 selected source blobs. Shallow object storage; 4389 tracked entries, 4389 staged deletions; preserve as-is. TASK 030.05 fsck verified 4648 objects and unchanged HEAD. This is not proof of submodule or external dependency availability.
- Miles and Bink are static wrapper targets with local headers and dynamic runtime DLL resolution; successful DLL loading does not establish all exports or ABI compatibility. Original audio/video must actually work. No proprietary SDK requirement established for these wrapper targets; full transitive build remains unverified.
- CMake minimum 3.28, Windows x86 win32, win32-vcpkg and vc6 presets; z_generals executable target, version constants 1.4.601. vcpkg manifest baseline 9e593bb18ea69cc5095e012465dcd675a822ed0d with zlib and stb; optional FFmpeg feature, not selected. GeneralsReplays gitlink 4046a96c13c98decc1fd85dfe7f4a869fe602b65. Root configuration references DX8, GameSpy, LZHL, GameMath, STLport for VC6 and other dependencies. Individual upstream URLs, pins, licenses, availability, transitive target requirements and CI evidence remain to be reviewed.
- Retail configuration explicitly warns compilers other than VC6 SP6 (12.00.8804) are not retail CRC-compatible. Version constants and successful compilation are not synchronization evidence. Product Owner approved Profile A (VS2022, C++20, Windows x86, Release) as the primary development build candidate and Profile B (VC6 SP6) as a retail compatibility research reference (DEC-0091). CMake and Ninja Multi-Config are candidate tooling evidenced by upstream presets. Final technical acceptance is conditional on build and regression validation. Do not pursue two parallel implementations or infer retail interoperability from same-build testing. DEC-0092 subsequently authorizes a narrowly scoped isolated experiment; dependency review is required before configuration or compilation. Canonical source adoption remains prohibited.

## Legal and provenance gate

Pinned LICENSE.md identifies GPL-3.0-or-later and EA additional terms. The observed terms restrict distribution of modified programs using EA trademarks, require accurate origin/modification labeling and retention of required notices, and do not grant trademark/publicity rights. The original game identity requirement is not authorization to distribute under EA marks. Before distribution, obtain qualified legal review of naming/presentation, GPL corresponding-source obligations, third-party dependency compatibility, proprietary runtime/asset rights and installer/update behavior. No asset or DLL redistribution authorized. No EA affiliation claims. Respect upstream AI contribution policy; no autonomous submissions to upstream. Legal clearance not obtained.

## TASK 030.07 - Consolidated static readiness evidence

Operator evidence collected on 2026-11-29:

- Visual Studio Build Tools 2022 version 17.14.37628.2; complete and launchable.
- MSVC toolset 14.44.35207; x86 compiler 19.44.35228.0.
- Windows SDK 10.0.26100.0; required sampled x86 headers and libraries present.
- Standalone CMake 4.4.3 and Ninja 1.13.2; bundled CMake 3.31.6-msvc6 and Ninja 1.12.1. Version commands succeeded.
- Bundled vcpkg executable and toolchain present; version 2025-11-19-da1f056dc0775ac651bea7e3fbbf4066146a55f3.
- Miles mss32.dll version 6.5c, x86, 92/92 required decorated exports matched.
- Bink binkw32.dll version 1.5J, x86, 11/11 required decorated exports matched.
- Miles SHA256: 441B290E7DC6334EB5023CD9B7937739298FDD66C104D4C96E5EDCF642AE912D.
- Bink SHA256: 892A51C4056EFCB22297A3B44A3491E3F5888F28B08ED1B17030F24ACFFEDB44.
- DLL hashes remained unchanged during inspection. No DLL loading, playback or ABI execution test performed.
- GitHub API verified all nine audited dependency revisions. Recognized license metadata: GameSpy BSD-3-Clause, GeneralsReplays MIT, vcpkg MIT.
- GameMath and STB returned NOASSERTION. DirectX8, LZHL, legacy ZLib and STLport license metadata unresolved.
- Upstream CI source defines VS2022 x86 win32 and win32-vcpkg builds. Successful CI execution at the pinned revision was not independently established.
- Upstream replay CI uses VC6 builds for retail replay checks; no modern-build retail replay compatibility established.
- Both canonical and reference revisions and the reference staged-change evidence remained unchanged.

### Pinned dependency inventory

| Dependency | Repository | Revision |
|---|---|---|
| DirectX8 | TheSuperHackers/min-dx8-sdk | 7bddff8c01f5fb931c3cb73d4aa8e66d303d97bc |
| GameSpy | TheSuperHackers/GamespySDK | 07e3d15c500415abc281efb74322ab6d9c857eb8 |
| GameMath | TheSuperHackers/GameMath | 59f7ccd494f7e7c916a784ac26ef266f9f09d78d |
| LZHL | TheSuperHackers/lzhl-1.0 | dfd96e2ca64adaddb35dd4ebadd6add7d5586783 |
| STB | TheSuperHackers/stb | 5c205738c191bcb0abc65c4febfa9bd25ff35234 |
| ZLib | TheSuperHackers/zlib-1.1.4 | ac753eee3990a2f592bd4807ff0b30ff572c2104 |
| STLport | TheSuperHackers/stlport-4.5.3 | 501824065f5b1eab77ca7f53ed3a227acf965eb1 |
| GeneralsReplays | TheSuperHackers/GeneralsReplays | 4046a96c13c98decc1fd85dfe7f4a869fe602b65 |
| vcpkg | microsoft/vcpkg | 9e593bb18ea69cc5095e012465dcd675a822ed0d |

Commit verification does not establish license clearance, complete dependency contents, transitive dependency closure or safe execution.

## TASK 030.08 - Approved isolated experiment

DEC-0092 authorizes the isolated experiment in `E:\GZH-BuildLab\TASK-030`.

Candidate configuration:

- Pinned upstream revision 967a361d7b4b89a13df4bcc058edfe444f1a89bb.
- Visual Studio 2022, C++20, host x64, target x86.
- Windows SDK 10.0.26100.0.
- Bundled CMake 3.31.6-msvc6 and Ninja 1.12.1.
- win32 preset, Ninja Multi-Config, Release, z_generals target.
- Initial parallelism limited to four jobs.
- Zero Hour enabled; original Generals, extra tools, FFmpeg, tests, benchmarks and profiling disabled for the initial experiment.
- No source modifications or canonical source adoption.

Before configuration, inspect actual dependency license notices, transitive build requirements and executable build scripts. Establish lawful local research use and stop on unresolved material restrictions.

The upstream source contains an external Online service default and automatic installation-path discovery. Do not run the game or install build artifacts. Do not access external Online services.

Retain exact source/dependency revisions, toolchain inventory, configuration logs, compiler/linker logs, exit codes, artifact hashes and static PE inspection evidence. No build success or executable compatibility is claimed yet.

## TASK 030.08B-E - Profile A1 checkpoint (2026-11-29)

Product Owner explicitly selected and approved Profile A1 (DEC-0093): preserve the pinned upstream engine and dependencies without substitution or modification. Profile A2 (local SDK adapter) is deferred. DEC-0092 and its pre-configuration review gate remain in force.

### Verified and reported evidence

- PR #13 merged at 2026-11-29T14:49:48Z: 8713067007f053bfd4c4974ccbea888baef87a45; reviewed head c24079be23051fb7527a6f72718894490c24777d. Operator verified both parents, complete remote diff, three merged blobs and clean synchronized main.
- TASK 030.08B R2: six isolated directories initialized; 860.01 GiB free before initialization. Original reference physical index absent, logical index empty, 4389 staged deletions retained. Four sampled installed game file hashes unchanged.
- TASK 030.08C: independent shallow clone; detached pinned HEAD 967a361d7b4b89a13df4bcc058edfe444f1a89bb, tree a67e53dc95adb97298de9a5f75560691f600bb0a, 4389 index entries, fsck 4648/4648 objects, clean checkout reported. GeneralsReplays not initialized.
- TASK 030.08D R1: six pinned dependency bare object stores acquired, fsck passed per operator log, no checkout. 1451 dependency tree entries total. STLport, vcpkg and GeneralsReplays excluded from this acquisition. Archive integrity and all 46 recorded internal evidence hashes independently matched.
- R2: seven sampled LZHL source headers contain permissive custom terms allowing use, modification and distribution subject to retaining notices and marking altered versions. ZLib 1.1.4 contains Zlib license terms. Preserve all required notices. These observations are not full component-wide legal clearance.
- R1/R2 preliminary license identification: GameSpy BSD-3-Clause; GameMath mixed permissive notices; STB MIT/public-domain alternatives; ZLib Zlib; LZHL custom permissive. Further component-specific and production review remains required.
- R3: DirectX 9.0 SDK Update (October 2004) EULA section 1.1 permits licensed development/testing subject to its conditions; sections 2 and 3 constrain redistribution and excluded-license combinations. The EULA alone does not establish rights to the exact upstream DirectX 8 files. Local d3d8.lib matches the upstream blob; local d3dx8.lib differs; Windows SDK 10.0.26100.0 supplies x86 dinput8.lib and dxguid.lib candidates. No substitutions accepted; no ABI equivalence claimed.

### Immutable evidence chain (SHA256)

Under E:\GZH-BuildLab\TASK-030\evidence:

| Evidence | SHA256 |
|---|---|
| lab-baseline.json | D34BB86B662488B6D8F16DC901F5E8F60219B9813A0D3FB8E87B4926892D733B |
| source-materialization.json | 99EB6D85516EBE33EF13B978AC883D6B7F452C5BABF79BD4FFC8469EE21D9FD5 |
| dependency-review-r1.zip | CE4CD7AE084CDAD606A3D58EACDD946E9CAAF959D383158C4DF766CC96154D6B |
| manifest.json inside R1 ZIP | 7B2E11014227D5A76B40BEE974FF930673957E3595CB68291A9321E99341A068 |

### Remaining gate (historical TASK 030.08E assessment; see 030.08F below)

- Exact DirectX component provenance and lawful local-use basis remain unresolved. Product Owner considers licensing not an obstacle and selects A1; this is not independent rights verification or a waiver of DEC-0092. Age of the game is not license clearance.
- Complete static transitive build and executable build-script review before configuration. Determine deterministic local dependency selection, including system package discovery; do not substitute dependencies. Record residual security concerns from legacy compression and linker settings separately from license identification.
- Build and artifact directories remain empty at last evidence; no CMake configuration, compiler/linker build, installation, game execution or external Online service use. No new backend/database or production change.
- Next permitted work: documentation integration, read-only preparation and resolution of remaining pre-configuration prerequisites. Do not open TASK 030.09A until the DEC-0092 gate is satisfied. No source adoption or distribution authorized.

## TASK 030.08F - Historical pre-configuration preparation (2026-11-29; see TASK 030.09 below)

See [GZH-TASK-030.08F-R3-Review](GZH-TASK-030.08F-R3-Review.md) for the preserved review candidate and rights attestation. SHA256: B8E6BE1DF7CF780947C5B89C78C1C4CF5BD93FDA9AB48947C5116CB88D581F34.

- R1: operator verified local file-only Git resolution for all six pinned dependencies; this does not establish clone, checkout or full offline CMake operation.
- R2: operator verified VS2022 x64 host/x86 target, toolset 14.44.35207, SDK 10.0.26100.0, bundled CMake 3.31.6-msvc6 and Ninja 1.12.1. Build and artifact directories empty at last probe.
- R3: selected-branch static dependency review complete with conditions. Generated graph, effective flags, actual dependency selection and executable build behavior remain unverified. Preserve pinned inputs; no substitutions. Local Git mapping is not comprehensive network isolation. Configuration can execute compiler probes and helper processes.
- Product Owner stated on 2026-11-29 that EA granted permission and confirmed local DirectX use. Status: OWNER CONFIRMED - INDEPENDENT VERIFICATION NOT PERFORMED. No permission document or component-specific grant supplied. EA permission does not establish Microsoft SDK rights; exact upstream component provenance and scope of authorization remain independently unverified. Prior findings above are retained as historical evidence. No distribution rights established.
- Proposed internal local-use basis: owner attestation, subject to acceptance under DEC-0092. This is a record of the assertion, not legal clearance or approval to disregard material restrictions. If permission does not cover the exact components or material restrictions remain, stop. DEC-0092 and DEC-0093 remain unchanged.
- Configuration HOLD: accept the documented review and confirm applicable local-use basis and controlled execution/isolation guards before TASK 030.09A. No engine changes, installation, game execution, external Online access, canonical adoption, distribution or production changes.

## TASK 030.09 - Build and static artifact feasibility (2026-11-29)

See [GZH-TASK-030-BUILD-001](GZH-TASK-030-BUILD-001.md) for consolidated evidence, exact artifact hashes, dependency trees, warnings and acceptance boundaries.

- Profile A1 isolated configuration and incremental Windows x86 Release build passed. R1 install-script validation HOLD resolved in R3; R1 compilation failed on missing afxres.h, official v14.44 MFC recovery passed, R4 exit 0. Static PE and EXE/PDB identity validation passed. Earlier pre-build status statements are historical. Owner attestation was applied for local use; independent rights clearance remains unverified. Host-offline checks are not a sandbox.
- Final native executable naming candidate requested by Product Owner: generals.exe only if compatible with final native architecture and compatibility requirements. No final name approval; current generalszh.exe remains unchanged.
- Installer/updater must account for original EA retail CD/DVD base Generals installation prerequisite, edition-specific behavior, distinct registry/installation paths, shared and separate assets/runtime requirements and preservation of both games. Do not infer universal runtime dependency; verify legitimate installation scenarios. Compatible Microsoft Visual C++ x86 runtime detection required for current build. Final supported editions and installation design remain open.
- x64 migration is a future candidate only, not an approved architecture change. Preserve Profile A1 x86.
- Runtime, installation, external Online access, adoption and distribution remain prohibited until separately authorized. Next gate is an approved isolated runtime regression plan, not immediate execution.

## TASK 030.10A - Read-only runtime prerequisite audit (evidence 2026-11-29)

See [GZH-TASK-030-AUDIT-001](GZH-TASK-030-AUDIT-001.md), preserved review candidate v0.1.0, SHA256 F429C87BB0358E2E611F19156A7B3B97D1513623386B5C483FE9FDAB8065B04A. Product Owner separately approved read-only audit and TASK 030.10A-R7 documentation integration in conversation; the report's pending integration authorization language is historical. No environment preparation or launch approved.

- PR #16 merged at 2026-11-29T19:34:47Z; canonical main 7f38bd644062f757f6e8deaafcf61c969a4a7a82. Operator verified both parents, three document blobs and synchronized clean main. TASK 030.09D CLOSED.
- Both installed games discovered; HKLM 32-bit metadata consistent with Generals 1.08 and Zero Hour 1.04, not proof of pristine retail binaries or assets. Exact base key is SOFTWARE\Electronic Arts\EA Games\Generals; Zero Hour key ends in Command and Conquer Generals Zero Hour. HKCU queried first per value then HKLM on read failure; blank HKCU outputs do not distinguish missing and empty values. Preserve both installations and profiles.
- Pinned BIGFileSystem::init loads current-directory archives then original Generals archives via registered InstallPath under RTS_ZEROHOUR. This establishes source-level base-game asset loading, not a mandatory Release crash or universal edition dependency. Both loads use overwrite=FALSE; mod loading uses TRUE. Archive insertion logic supports intended precedence; effective lookup, loose-file priority and actual asset resolution remain untested.
- User data resolves via Windows Documents APIs and Registry UserDataLeafName, with Zero Hour default on failed value read. Separate executable folder alone is insufficient isolation. Registry setters exist; complete startup write-path analysis not established. Dynamic Miles/Bink/D3D8 loading and silent multimedia fallback require real regression checks.
- Host x86 VC runtime v14.51.36247.00 and sampled DLL inventory present except d3dx8.dll in SysWOW64; absence is not an established blocker. Actual DLL resolution and ABI untested. Host Hyper-V indicators collected; guest graphics/audio and rollback not tested. Existing game provenance remains unverified; do not alter or bypass existing protections.
- Read-only inventory and selected source review PASS; runtime readiness NOT ESTABLISHED. Prefer evaluating dedicated isolated Windows VM, not a final architecture decision. Physical host option requires separately reviewed isolation/protection plan. No repeated general inventory unless evidence changes.
- Next: close this documentation-only checkpoint via reviewed commit/push/PR and separate merge approval. Propose TASK 030.10B environment selection/preparation for separate authorization. Before 030.10C, verify isolation, lawful installations, protection manifest, rollback, and remaining environment-specific dependencies. No game execution, installation, Registry changes, renaming, external Online access, source adoption or distribution authorized.

## Gates and acceptance

1. Static research: TASK 030.07 evidence collected; verdict CONDITIONAL. Dependency licensing and transitive closure remain open and gate the isolated configure/build.
2. DEC-0092 approval received for a pinned, isolated, unmodified candidate build and dependency acquisition, subject to the dependency and licensing gate; preserve original reference and active installation. Record exact toolchain/configuration, dependency revisions, logs and hashes; stop on unexpected failure. No canonical adoption.
3. Separate runtime-test approval: actual original GUI, audio, music, video, Single Player, Skirmish, LAN, save/load, replay, 12 armies and unchanged balance. Validate missing/incorrect runtime behavior without treating fallback as success.
4. Demonstrate deterministic multiplayer synchronization across real clients; distinguish same-build GZH compatibility from retail 1.04 interoperability. No official ratings or production deployment.
5. Only after baseline acceptance, separately approve a minimal native GUI extension POC (one tab and one real harmless local setting), then decide source adoption and integration architecture. No unrelated engine modernization.

No gate is passed merely by a static source observation. The isolated compilation and static artifact checks passed as documented above; runtime, multiplayer, legal clearance and release are not established. Any scope expansion requires Product Owner approval and a recorded decision. Preserve earlier evidence and use the canonical handover.
