# GZH-ENG-001 — Controlled GameEngine Feasibility Assessment

Version: 1.15.0 | Date: 2026-12-03 | TASK 030–031

Status: TASK 030 historical POC only. TASK 031.16 integrated partial x86 build and link diagnostics accepted locally; 964/998 tracked units, full RTS.exe link and runtime pending. Current continuation is the final section.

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

Earlier gates and status statements above describe historical TASK 030 stages; current TASK 031 scope is the transition section.

## TASK 031.05A-E - Independent Westwood Foundation CP001

Checkpoint date: 2026-12-01

Authority: GZH-DEC-0094.
Scope: independent official EA source modernization.
Development build acceptance only.

### Source and build baseline

- Official EA base: 0a05454d8574207440a5fb15241b98ad0b435590
- Local branch: gzh/task-031-wwdebug-compatibility
- Local HEAD: ec3af9b0d8d288a9672cac59f62dbb504cf8995a
- Working tree: clean per captured operator status.
- Build Lab: E:/GZH-BuildLab/TASK-031
- Toolchain: MSVC 19.44.35228.0, CMake, Ninja.
- Configuration: Windows x86 Release, C++20, /MD.
- Five independent compatibility commits.
- 19 modified source/header files, 108 insertions, 101 deletions.
- No community implementation or build system adopted in this increment.
- Local source commits have not been pushed to EA upstream.

### Clean build evidence

| Library | Sources | Errors | Warnings | Local commit |
|---|---:|---:|---:|---|
| WWDebug | 3 | 0 | 3 | 69442be8587ada56a800bc3f09bf8a2129c927ae |
| WWLib | 80 | 0 | 170 | 9c8202f338a6be9fcefcc05c988f542574e4e0c5 |
| WWMath | 35 | 0 | 1 | 15d13c18a0016806052ffcd5e4fb019b1639c109 |
| WWUtil | 2 | 0 | 5 | 02840f7908fc4076df5dbbcce5cba39e171e86a2 |
| WWSaveLoad | 12 | 0 | 10 | ec3af9b0d8d288a9672cac59f62dbb504cf8995a |

Total: 5/9 libraries, 132/287 inventoried source entries.
The denominator represents the initial Westwood inventory,
not the entire engine or an accepted Release build graph.

### Artifact manifest

| Artifact | Bytes | Operator SHA256 |
|---|---:|---|
| WWDebug.lib | 176462 | C9036D5AFF97BEC37E82E39B95C8449644B21EA66906843F4FCBD2B28876EE6F |
| WWLib.lib | 1306226 | B16497DCFD49CF0274C8401BF21D34220C0D2355711A5986F5C06866CF1251EF |
| WWMath.lib | 1139542 | B47BFD7FA2509B10C4CFBC9480665B551A3B8478B108F2CF1AF7C1887855DDBA |
| WWUtil.lib | 21092 | 182C787F718B60DBAF1F08E1281DD6283E9D3C76D7256434702F93316160A64C |
| WWSaveLoad.lib | 594830 | E296B30BC40B3E094A05B240C4421E59AED519E06B25521B38FF6001E5BD2944 |

### Recovery checkpoint

- Archive: checkpoints/GZH-TASK031-CP001.zip
- Size: 61799 bytes.
- SHA256: 8832CF2E9F39DCD2D68DBBB5654859022757273E6E3D98258EAADE8B914E382F
- Archive CRC and 26/26 manifest entries independently verified.
- 27 archived files, including the manifest itself.
- Five individual patches match the cumulative patch sections.
- Cumulative patch SHA256: 44F1BE9AAE5C1B113DE8E0CBD711D5EA155FFB97F27B4A2637F2076BB0E60E7A
- CMakeLists.txt SHA256: 89FC83DE738CEFD7621779C8A3D1059C5D3A89F883F1BF78FE4EC3DDC8413C0A
- DirectX dependency manifest SHA256: 8A13C024DE7E52D3FBA0846D565D36FDB15ED6E9D0861666CCD5073F2B4D3B9A
- All five clean build logs reviewed: 132 compiled units,
  189 warnings and no compiler errors.
- Compiled libraries and SDK binaries are not archived.
  Artifact hashes are operator evidence, not independently
  recomputed from binaries.
- Patch application on a fresh checkout and full recovery
  execution have not yet been validated.
- Raw recovery archive retained locally; this checkpoint
  does not establish off-host recovery or public distribution rights.

### Open engineering obligations

- Warning inventory: 165 C4996, 20 C4838, 4 C4477.
- Prioritize WWLib ini.cpp:1566 format/type mismatch before
  runtime acceptance; review Except.cpp pointer formatting.
- Validate random.cpp narrowing and simulation determinism.
- Review timer arithmetic, argv ABI and diagnostic changes.
- Review WWUtil ctime failure handling and legacy CRT usage.
- Preserve existing notices and complete modification/date
  marking and licensing review before distribution.
- DirectX 8 headers enabled for WWMath; final D3DX linkage,
  SDK licensing and redistribution remain open.
- Review existing collision assertions and TGA conversion.
- Rebuild integrated libraries from a consistent source baseline.
- Serialization, ABI, gameplay, graphics, LAN and synchronization
  regression remain unverified.
- No independent final executable or production acceptance.
- No new infrastructure, database, service or VM changes.

### Next engineering step

TASK 031.05F: review official WW3D2 Release DSP manifest,
actual source exclusions, defines and graphics SDK dependencies.
Implement the independent WW3D2 CMake target.
Do not repeat completed library builds without cause.

## TASK 031.05F - WW3D2 and Miles Dependency Recovery

Date: 2026-12-01.

Authority: GZH-DEC-0094 and GZH-DEC-0095.

### R4I3 compilation checkpoint

- Independent EA base:
  0a05454d8574207440a5fb15241b98ad0b435590.
- Engine branch: gzh/task-031-wwdebug-compatibility.
- Engine HEAD:
  ec3af9b0d8d288a9672cac59f62dbb504cf8995a.
- 39 modified source/header files, uncommitted.
- R4I3 cumulative compilation coverage: 108/109.
- animatedsoundmgr.cpp remains blocked by missing Mss.H.
- No completed WW3D2 static library.
- Incremental compilation is not final clean-build
  acceptance.
- R4A upstream-guided compatibility changes were
  rejected and rolled back before independent recovery.
  Preserve historical rejected evidence.

### Miles runtime evidence

- Miles SDK header and import library missing from
  the scoped local inventory.
- Two local mss32.dll candidates identified with
  identical operator-reported SHA256 hashes.
- Runtime version: 6.5c.
- Runtime size: 349696 bytes.
- Runtime SHA256:
  441B290E7DC6334EB5023CD9B7937739298FDD66C104D4C96E5EDCF642AE912D.
- PE32 / x86 architecture.
- 363 named exports; 329 normalized AIL export names.
- EA lexical inventory: 106 names, 93 direct matches,
  13 unmatched names.
- Lexical matching does not establish full ABI.
- Local game.dat: 60/60 decorated Miles imports match.
- Local WorldBuilder.exe: 63/63 match.
- Installed game provenance remains unverified.
- Third-party executable imports are not authoritative
  evidence for the independent EA implementation.

Evidence archives retained locally:

- ww3d2-r5-miles-audit.zip
  SHA256:
  57779dd7cf0464bf96f8a9721a6dc0c1b8194287c55dd093c4799beeb55bba56
- ww3d2-r5.2-miles-abi.zip
  SHA256:
  9f7abe4d542039a79239398b0b1e504adb478637be7ca6ead1b1dd87daf4c945
- ww3d2-r5.2a-original-imports.zip
  SHA256:
  c5d86f004313919f99e4d0de65fab587cf755db90c02d0b534561baaf371d6e1

### Selected architecture

DEC-0095 authorizes a controlled Miles-only dependency
exception. Upstream PR 3272 introduces explicit runtime
loading and API forwarding with a local compatibility
header and decorated x86 export resolution.

The source review identified three primary Miles files
and associated Miles-specific audio integration changes.

Exact transitive dependency closure remains pending.
Do not adopt the entire PR, its Bink implementation,
upstream build system or unrelated engine changes.

Original EA branding, intro, loading screens, GUI,
audio and gameplay must remain unchanged.

The upstream neutral fallback for missing exports or
missing DLLs must not count as successful audio
regression acceptance.

### Next step

R5.3B: review the pinned PR revision, exact Miles-only
source files, license provenance, core_utility dependency,
call-site adaptations and DLL resolution behavior.

Prepare an explicit inclusion/exclusion manifest before
copying any external source.

No runtime loader integration, build or runtime test
has been completed under DEC-0095.

## TASK 031.05F - CP002 Static Build and Recovery Acceptance

Date: 2026-12-01.
Authority: GZH-DEC-0094 and GZH-DEC-0095.

Status: local static compilation and recovery accepted.
Runtime, release and distribution acceptance remain open.

### Source baseline

- Official EA base: 0a05454d8574207440a5fb15241b98ad0b435590.
- CP001 parent: ec3af9b0d8d288a9672cac59f62dbb504cf8995a.
- CP002 local commit: 3693718242a26afde0af02c7e6265e6d3d896ff9.
- CP002 tree: dd59ecf8e32dbf515c4a043cf20860e7b25dd00f.
- Branch: gzh/task-031-wwdebug-compatibility.
- Six local compatibility commits since the EA baseline.
- CP002 increment: 42 paths, 116 insertions, 100 deletions.
- Cumulative modified paths: 61.
- Live engine working tree clean per operator evidence.
- No EA upstream push.

### Controlled Miles dependency

- Upstream reference: TheSuperHackers/GeneralsGameCode PR 3272.
- Pinned revision: fd5caf0e9dfc48075c7964608c0643220185eb1b.
- MilesLoader.cpp: 035633c732c62e01ad4fdf101ff24c9024387d6c.
- MilesLoader.h: 4029ea35f48e22a7a39e60fa829260053c2341f9.
- mss/mss.h: 1203a40e91a7850ff5b71d36c982c4e277d6e947.
- LICENSE.md: 8c13acc1961a5c8c65769d392afc901c0366a4c6.
- All four preserved files independently matched the
  selected reference archive and provenance hashes.
- Independent gzh_miles_runtime static target integrated
  into the GZH CMake configuration.
- Integrated CMake SHA256:
  f1bf56cb53ff8e86c79e6644752f6b4be91eaef8e743df399ba69963d94a8a32.
- No upstream CMake, core_utility, Bink implementation,
  branding, intro or loading-screen assets adopted.
- Miles runtime execution and audio acceptance pending.

### Recovered clean build

Toolchain: MSVC 19.44.35228.0, CMake, Ninja.
Configuration: Windows x86 Release, C++20, /MD.

| Library | Objects | Errors | Warnings |
|---|---:|---:|---:|
| WWDebug | 3 | 0 | 3 |
| WWLib | 80 | 0 | 170 |
| WWMath | 35 | 0 | 1 |
| WWUtil | 2 | 0 | 5 |
| WWSaveLoad | 12 | 0 | 10 |
| WW3D2 | 109 | 0 | 207 |
| GZH_MilesLoader | 1 | 0 | 0 |
| Total | 242 | 0 | 396 |

Westwood inventory coverage: 241/287 (83.97%), 6/9 libraries.
Miles is an additional dependency and excluded from that denominator.
This is not whole-engine or executable completion.

### Independently verified recovered artifacts

| Artifact | Bytes | SHA256 |
|---|---:|---|
| GZH_MilesLoader.lib | 73428 | 868fb7fb31ad9cd5bcfc309301473e781afde08908df0395026841f405681d15 |
| WWDebug.lib | 176640 | b8e6925d9de9a1050b90e4e4df29164f3cb3ec7a0568fff9cd76bcd1a8c3e25e |
| WWLib.lib | 1311106 | 6e6f4eebaca8c971760a8da06a40a59ea946ddc49cda9fb81c778582246ece6b |
| WWMath.lib | 1141644 | c60b4b0efe852dcf53ab3450448d7a2771802309e0c26ac122781b042624810e |
| WWUtil.lib | 21206 | 5f05f15e72724c68d9673163ac90a9913e3dd647d7da7cea46a56f7c0efff33d |
| WWSaveLoad.lib | 595498 | 40bacad33a451392e3ad1874494cfad004bc4d7f9ba6958811742004094babb5 |
| WW3D2.lib | 8911832 | bb0bb69eba5fdc56ff1c42c71fc04a1147b70a31aeb6b72d7ab482d45c45d192 |

All seven recovered library hashes independently recomputed.
All 242 recovered COFF object headers are x86 (0x014C).
Both original R5.4E integrated archives also inspected:
110/110 object headers are x86.
Total: nine archived libraries and 352 object members.
Archive member names match the captured inventory logs.

### Recovery evidence

- Dual-baseline source restoration tested locally:
  EA-to-CP002 and CP001-to-CP002 produce the same tree.
- All 61 source postimages verified.
- Git blob hashes match patch index values after
  CRLF-to-LF normalization.
- Fresh recovered static build: 242/242 units, seven libraries.
- R2 evidence ZIP: 18056 bytes.
- R2 evidence SHA256:
  cdb09bc491f6f4dcdee634449436c79b3c3329887e322feda1f6b31e0398be93.
- R2 report SHA256:
  47c1496e0945081f780ef3c1d46092f8e36438901e37084fec4ed4407069b425.
- All 15 R2 report log hashes independently verified.
- Eleven historical R5 logs match previously uploaded evidence.

Final archive:

- E:/GZH-BuildLab/TASK-031/checkpoints/GZH-TASK031-CP002.zip
- 5981642 bytes, 23 entries.
- SHA256:
  38c7a2fcc5bc20f840b0d07829c60d30eb07d7aa5f9f68af7f7c426d8d5c4bd5.
- Final manifest: 22/22 verified.
- Nested CP002 candidate: 86/86 manifest hashes verified.
- Nested CP001: 26/26 manifest hashes verified.
- All four ZIP CRC checks passed.

Incremental Git bundle:

- 12190 bytes.
- SHA256:
  bfe5edfedbd0d1ab9df8e9c16044f02282605fb11d479e9548d41b263ccdbd1a.
- Advertised commit and prerequisite verified.
- Internal Git pack SHA1 checksum verified.
- Local isolated import succeeded after explicit shallow
  baseline handling, per operator evidence.
- Requires exact EA baseline and its reachable objects.
- No independent off-host import or build performed.

### Recorded execution blockers and corrections

- CP002-R1: Windows PowerShell stderr handling interrupted
  the initial clone wrapper. Separate retry passed.
- CP002-R2: log redirection conflict interrupted execution.
  Single-redirection command wrapper passed.
- CP002-C2: isolated baseline fetch rejected shallow roots.
  Shallow-aware baseline import passed; original bundle reused.
- Failed attempts and original finalization evidence preserved.
- No source changes were required to correct these wrappers.

### Outstanding engineering obligations

- 396 warnings retained: C4996=294, C4005=53,
  C4731=20, C4838=20, C4477=4, C4018=3,
  C4474=1, C5033=1.
- Review inline assembly frame-pointer/register warnings,
  narrowing and format mismatches before runtime acceptance.
- Miles DLL trusted-path resolution, mandatory export
  validation, ABI, callbacks, stream ownership, lifecycle
  and real audio regression remain open.
- No silent missing-audio fallback may count as acceptance.
- DirectX final linkage and licensing obligations remain open.
- No executable linkage, runtime or gameplay regression
  acceptance; binary reproducibility not established.
- No proprietary DLL or game assets distributed.
- No public archive distribution or production authorization.
- Preserve original EA identity and DEC-0090 regression scope.

### Next engineering step

TASK 031.06: review the official EA WWShade Release DSP,
23 inventoried source entries, actual exclusions and
dependencies. Implement an independent static target
after review. Do not repeat accepted CP002 builds without cause.

Remaining Westwood inventory:
WWShade 23, WWAudio 19, WWDownload 4.

Earlier pending TASK 031.05F statements are historical
and superseded by this CP002 checkpoint.

## TASK 031 CP003 - Complete Westwood static recovery acceptance

Date: 2026-12-01. Authority: DEC-0094 and DEC-0095.
Scope: local recovered static build only; no new architecture decision.
Canonical main before this documentation update: dbbc7410a8b57ea949bdc48ef4d8f25797f50248 (CP002 PR #21 merge, operator verified local/remote).

### Source and configuration baseline

- Official EA baseline: 0a05454d8574207440a5fb15241b98ad0b435590.
- Engine branch: gzh/task-031-wwdebug-compatibility.
- Engine HEAD: 9f2fa28bce5cab9317172137e9c740647cc259d9.
- Engine tree: 71cb6183a295571f72dc401ff3dadc438fbca5f4.
- Nine local compatibility commits; 71 cumulative modified source paths.
- CMake SHA256: 39e0570efa57e824bbc1673377119323161c38bc46498cc1e856a61908072cd2.
- GenerateWWShade.cmake SHA256: a70660125c0e7c9443c8bd43ba81812df319f965b67b6d97150bd28dd714fac9.
- Live engine source and configuration unchanged during full-chain recovery, per operator report.

### Incremental implementation history

- WWShade (TASK 031.06): 23 units, 52 warnings. Two files changed for string-literal const correctness and standard loop scope. The original EA shdpp executable was used locally; 46 pinned staged inputs (including the executable), 14 generated headers, repeated output hash equality. No shader placeholders. Initial whitespace gate and incomplete shader staging failures were corrected; failed evidence retained. Legacy executable safety is not independently established.
- WWAudio (TASK 031.07): 19 units, 33 warnings. Eight files changed for C++ compatibility, Miles sample/stream volume-pan adaptation, callback signatures, and stream allocation candidate. Pooled reservation retained with separate stream allocation; static build only, runtime acceptance pending. DEC-0095 remains narrowly scoped; no new third-party implementation adopted.
- WWDownload (TASK 031.08): four units, 37 warnings. One source file changed to pass mutable registry class strings to the Windows API. Original DSP SUBTRACT CPP /Fr reviewed; initial configuration gate and two C2664 errors resolved. Registry/network runtime not tested.

### Full-chain local recovery

The isolated operator recovery started with the exact EA baseline and verified all later commits absent. Four incremental bundles imported sequentially. All 71 source postimages and 46 shader inputs matched; all 14 generated shader output hashes matched the accepted WWShade evidence. CMake configured successfully and Ninja completed 436/436 actions; 288 unique compile commands. Ten static libraries built in one recovered configuration, MSVC 19.44.35228.0, Windows x86 Release, C++20, /MD.

| Recovery stage | Commit | Cumulative commits since EA | Archive SHA256 |
|---|---|---:|---|
| GZH-TASK031-CP002.zip | 3693718242a26afde0af02c7e6265e6d3d896ff9 | 6 | 38c7a2fcc5bc20f840b0d07829c60d30eb07d7aa5f9f68af7f7c426d8d5c4bd5 |
| GZH-TASK031-WWSHADE-06F.zip | 9a784fe336eed8ccf8fa5e7240bce690c91e3778 | 7 | 210871f542d057f8ee893569b6be0bdedc5b67b9f0c433e20806bb9f7a2dc304 |
| GZH-TASK031-WWAUDIO-07F.zip | 2cb4870fe16ee440b897ec22f92856529c8bb6b2 | 8 | 82cf299ca76b347f08dce50ab24c64cd5f5df6c99596caf1a2922469d509a224 |
| GZH-TASK031-WWDOWNLOAD-08F.zip | 9f2fa28bce5cab9317172137e9c740647cc259d9 | 9 | a94411a3db50fb9cbd5062032e3362006a1347b9949ef11c53cefed1aabb046d |

Bundle SHA256 values (in the same order):

- bfe5edfedbd0d1ab9df8e9c16044f02282605fb11d479e9548d41b263ccdbd1a
- adb9007df8589f7db7bf94ef60c77aa35a90544f530d09d6029b90648e582d57
- f9b818ab538e4bfce83ddb892125e38a87cbcba2e26c2e31bd3a5c1ab5a0bd00
- 42355962cf67408f680cf2e2568400248ae8f29125dd12912012377f39daff36

### Recovered static artifact inventory

| Artifact | Objects | Bytes | SHA256 |
|---|---:|---:|---|
| GZH_MilesLoader.lib | 1 | 73448 | 24f8c8918280b33a17a20a2073117f2e14aa476de17dd4919454f90d44ea38fa |
| WW3D2.lib | 109 | 8914012 | 7a6e2077952f9ba98083d9f7ef006e739d1b3366ed895923e6e853601ec4d53b |
| WWAudio.lib | 19 | 957782 | ab4aa0190d31607ab28cfab6bf6e192d7b976b703e88a74c485d86dc4a3d0d1a |
| WWDebug.lib | 3 | 176700 | 60dea470010e867aba3bf6ea9b0f94dfc4b1908cfa9c8ab79ee30fe5c6438896 |
| WWDownload.lib | 4 | 145736 | bce04e50e93fc36e769da9e11179ad18148dba511c7b810b2cb2cfa12ba0f2a9 |
| WWLib.lib | 80 | 1312706 | 7db995c9f652dca3c038d13c5faa1aa4932fbe0d91bd5d10826ca1062b3dd54a |
| WWMath.lib | 35 | 1142344 | f88ba5d64728d0c1f7f5160694be63f7b76a62ac548c930f351bebdf17bce776 |
| WWSaveLoad.lib | 12 | 595738 | 09a7e3357c7b1032b9d821caff0c90277fc510073841a3a890f2b56b175711cb |
| WWShade.lib | 23 | 1235300 | bd5d5648ffaea8529480cf93e27010923be251526d553e456a94347c584b248f |
| WWUtil.lib | 2 | 21246 | c6ee784a250cc8f9886cc34267326cdaaa223cff5b718a8e1ac78e573bf772c4 |

Total: 10 libraries, 288 x86 COFF objects, 14575012 bytes. Westwood coverage is 287/287 units (100%), 9/9 libraries; the additional Miles Loader is outside the Westwood denominator. Zero compiler errors; 518 warnings. All recovered library hashes and member inventories independently checked. All ten recovered archive hashes differ from their prior individual builds; bit-for-bit binary reproducibility is not established.

Warning inventory: C4996=396, C4005=72, C4838=20, C4731=20, C4477=4, C4018=3, C4474=1, C5033=1, C4244=1. Review frame-pointer/register warnings, format mismatches, narrowing, macro redefinitions and other diagnostics before runtime acceptance. Warning count matches the earlier cumulative static builds; this alone is not proof of semantic equivalence.

### Recovery package and independent evidence

- Local archive: E:/GZH-BuildLab/TASK-031/checkpoints/GZH-TASK031-CP003.zip.
- Size: 14663007 bytes; SHA256: ea7586f42fe4297a93a01ede6bf5b751958d1ba397a206c5891e7e17910c02a4.
- 66 ZIP entries, CRC pass; 65/65 manifest hashes verified independently.
- Four parent checkpoint archives byte-identical to prior evidence. Their manifests, bundle headers and pack checksums verified; the exact source postimage inventory, seven configuration files, shader output hashes and 288 recovered COFF object headers checked against the archived evidence.
- Full-chain import, source recovery and fresh compilation are operator-executed on the same Windows host. No independent off-host import or compilation performed.
- Recovery requires exact EA baseline and reachable objects, approved local DX8 SDK and compatible toolchain. Archive is not authorized for public distribution.

### Outstanding gates and next engineering step

- No final executable linkage, Miles linkage, runtime, registry API execution, off-host recovery, or original gameplay regression acceptance.
- WWAudio risks: extra physical sample capacity, streamed filter routing, device close/reopen, loader lifecycle and ABI, stream open failure/retry. Trusted DLL path, mandatory export checks, callbacks and actual audio regression remain open. No silent missing-audio fallback counts as acceptance.
- DirectX final linkage, licensing, original graphics/audio/video, offline modes, save/replay, LAN, synchronization and gameplay regression remain open. No distribution or production authorization.
- Canonical documentation only; no engine source, binaries, proprietary DLLs, SDK or archives uploaded. No new VM, database, service or infrastructure changes.
- Next after CP003 documentation PR approval, merge and remote verification: TASK 031.09, proposed read-only inventory of remaining official EA GameEngine/RTS project dependencies and build order. Review actual Release DSP/linker configuration and unresolved dependencies before selecting the next target. Do not repeat accepted Westwood builds without a technical reason.

CP002 and intermediate pending WWShade/WWAudio/WWDownload statements are historical and superseded for local static build/recovery status only. Existing authority, legal and runtime gates remain unchanged.

## TASK 031.09–11F — Dependency audit and Benchmark architecture

Date: 2026-12-01. Authority: DEC-0094/0095/0096/0097 (0096/0097 approved in conversation; canonical registration in this review).

CP003 documentation PR #22 merged at f2a7625f9f9f170853c97e615d1732ddced76b26; local and remote main matched in operator preflight. Earlier CP003 pending merge statements are historical.

TASK 031.09B: 758 Release source entries inventoried, 730 present, 28 missing/generated at audit time. GameEngine 578, GameEngineDevice 102, RTS 1. Evidence SHA256 b526cbd22fba4363fc4709ed77fe558d6366d2267d747be2963333614e4f4db5. Remaining dependencies include Benchmark, Compression, GameSpy, Bink, Granny and version generation; full dependency closure pending.

TASK 031.10F: local EABrowserDispatch static candidate built from original EA IDL with Windows SDK MIDL; one x86 C object, GUID consumer compile/link passed, consumer not executed. Archive GZH-TASK031-BROWSERDISPATCH-10F.zip SHA256 54891fe59de035b64e368b53d3bef4a279681ed41527b3e2e1c5f0cd4568b591. Promoted CMake SHA256 fcb8f2796da1a9fcfb6a50ba24be70c7f37f0ca269960a5dd26ddefcd5c34c9c; staged IDL SHA256 04569670ee1885638cb9cc5407c17c5b1aa022f1e09705daee5443e947eae2f6. Engine HEAD unchanged. Aggregate accepted static target inventory: 11 libraries, 289 units, not a new full-chain integrated build. COM runtime, RTS linkage and combined recovery pending.

TASK 031.11A–C: original Benchmark header exposes int RunBenchmark(int argc, char *argv[], float *floatResult, float *intResult, float *memResult) with C linkage. Five original C units and seven headers missing. Historical local repositories and seven archives audited; six identical EA archives, no missing implementation recovered. SuperHackers constant-score replacement rejected; NBench exact provenance and license compatibility unestablished. Evidence: benchmark-11a-evidence.zip SHA256 14bef19b9881d47120d77f66934d944560e9c39e1bf6cf2723bdfb0be154a0fd; benchmark-11c-provenance.json SHA256 ade67fd0b279e1addb6181b81b7b9646ae424ec93833fe149db579815a197d20.

TASK 031.11D: Product Owner approved independent measurement engine, EA ABI and mandatory calibration. Develop bounded, repeatable integer, floating-point and memory workloads, monotonic timing, statistical processing, error handling and optimizer-resistant results. No fixed scores; no unvalidated legacy normalization. Proposed targets (3 seconds, 32 MiB, 5 percent variability) remain feasibility candidates, not accepted results. Preserve argument and output ordering, original GameLOD and forceBenchmark behavior subject to tests. Caller error handling needs review.

TASK 031.11E: operator host i7-10750H, 6 cores/12 threads, 16 GiB RAM configured 2933 MT/s, Silent power plan. Installed binary provenance unverified. Non-elevated launcher probe yielded zero fresh Benchmark.txt files; binary hashes and Options.ini unchanged per operator. Read-only follow-up found Benchmark.txt and BenchProfile markers in game.dat but not forceBenchmark in either main binary; this does not establish code removal. Calibration blocked; no dataset or coefficients accepted. No repeated launch without new evidence. Measurement engine can be developed in isolation; legacy integration remains gated. Independent Compression work may proceed under existing authority after dependency and license review.

No engine modifications, compilation, runtime acceptance, service or infrastructure changes in this documentation checkpoint. Preserve all prior runtime, legal, recovery and regression gates. DEC-0097 permits batched scripts and independent work, not skipped reviews or merge approval.

Hybrid execution under DEC-0097: Codex is optional and limited to bounded, independently testable tasks; first task only after this documentation checkpoint is merged and verified. ChatGPT coordinates architecture and independent review; the Product Owner retains material decisions and merge authority. Use disjoint branches/worktrees and explicit baseline/path/validation gates. Persist source changes, task state and logs incrementally; if interrupted, inspect actual Git status, diff and artifacts and resume manually or through ChatGPT without waiting for quota reset. Incomplete work is not accepted. No automatic merge, unauthorized publishing of engine source/binaries or new external dependencies. Benchmark raw measurement engine and Compression provenance review may run independently; uncalibrated scores must not be integrated as legacy results.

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

## TASK 031.13–031.16 — Consolidated local engineering acceptance (2026-12-03)

Authority: DEC-0090/0091/0094–0099 and the subsequent controlled decisions recorded in this documentation candidate. Canonical pre-update baseline `cfb03c02cb3c65d55268466f4973a1620366ea89` (PR #27, operator verified local/remote, clean; no open PRs at preflight). Historical pending steps above are superseded for current continuation only. Local candidate acceptance is not canonical merge, final executable linkage, game runtime, legal clearance or production release.

### Accepted and historical candidates

| Stage | Local commit | Scope and outcome |
|---|---|---|
| 031.13A R3/P1A/P1B | `d688f04c495af3d121c25f5f3819e6b1b1b46505` (R3); `efdecfa1ffbbe8db3ae0d20d4e76c9385a9dea36` (P1B) | Legacy hash compatibility and incremental compile-only recovery; P1B 543/578. Earlier intermediate diagnostics retained. |
| 031.13A P1C | `d34cedd91d94fa8ea9f161d55040f3977f1157ed` | 544/578 compile-only; 34 first missing-header failures; genuine GUIUtil starting-cash fallback correction. Focused hash/allocator/GUI/RNG evidence reviewed; no full-game regression. |
| 031.13B P0 / 031.14 A-P1/R1 | Research only | Historical GameSpy graph and API/provenance review; 34 blocked units, 13 include sites, 4 first missing headers. SDK API/ABI differences and file-level rights gaps remain; no SDK adoption. |
| 031.14 B R04 | `d69160bd5522bdcb76b9b634fad7c54ba29ae8fc` | 95/102 Device slots compile-only; seven dependency-first failures. Superseded by media candidate. |
| 031.14 C-P2 | `4e5ce2467b0bde9928a35de19219797df25b5439` | Author LZHL adaptation and genuine EA wrapper linked in isolated fixtures; three byte-identical author payload vectors. Historical EA NOX golden interoperability open. |
| 031.14 D | `eeb6e64f8467c21b09f3f7b87d54f1cb196f648c`; `b2e51688d6e425f439e7a038568a4a54357d6a11` | Original resource, debug/profile archives and two version helpers; version helpers not executed; WinMain remains blocked. |
| 031.15 | `171dd0b3861b83085264aefc5c5e1bda9c89c93e` | 102/102 Device slots, 103 physical library members including media decoder; separate WindowVideoManager object. Isolated media playback/decoding evidence accepted, not in-game runtime. |
| 031.16 | `2fd4e60180fad4203246d36e8842ea7aaeddea4a` | ACCEPTED FOR INTEGRATED PARTIAL BUILD AND LINK DIAGNOSTICS SCOPE. |

P1C tree `ebe6e31420570a96ece049990f93a5b48a3c4aed`; C-P2 tree `d7e3538ea7e0031c82f514dffe307c6cb824e540`; media tree `e992d3cc8846fad03ef688db12faa65705a48e41`; integrated tree `dc2fef9a0558f2032f85e048b5ccda849527b0b4`, branch `gzh/task-031-16-integrated`. Protected source checkout remains at CP003 `9f2fa28bce5cab9317172137e9c740647cc259d9` per local evidence. No engine source commits are published to canonical GitHub.

### GameSpy research disposition

The original EA workspace references five GameSpy projects but lacks the SDK payload. P1C first errors: Peer 24, GP 6, GHTTP 3, GPersist 1. Historical GP subset: 15 GP + 19 support C units, 40 headers, three included Win32 C fragments, one root notice; 78 selected entries. Rights review: 48 attribution-signaled entries, 26 root-only, two RSA, one mixed-origin and one root notice. Root BSD-3-Clause notice alone does not settle every exact-file rights question. GP API arity and callback/lifecycle mismatches, Peer socket/callback ownership, GHTTP length ABI, stats time/ownership and the unverified historical SDK provenance remain recorded. No historical SDK production or local adoption accepted. TheAssemblyArmada and TheSuperHackers SDKs remain research references only; no new SDK search or implementation import. Supersede the conditional historical SDK recovery direction for future implementation, not the research evidence or original behavioral requirements.

### Compression and media

LZHL: author October 1998 CUJ archive, nested `ignatch.zip` SHA-256 `1b8d69e0709e5ad294ab610f9c2bea5ba5c6d36d365569b832d9e5e851a546f9`; seven core files carry explicit grant, four directly included tables have no individual grant. Controlled local evaluation approved on the same-archive inclusion basis; exclude TCP demo/sample; retain notices and mark modifications. No distribution clearance. No historical EA NOX vector found in bounded scan (32 BIG archives, 26,260 member prefixes). The C-P2 author reference comparison is not proof of historical EA interoperability.

Bink P3 found the local retail runtime but no matching approved SDK header/import library; historical blocker retained. TASK-031.15 independently authored FFmpeg integration replaced the SDK-specific player, not the original video content. FFmpeg 9.1 configured shared, GPL/nonfree/version3 disabled, Bink video and DCT/RDFT audio decoding enabled, network disabled. Source archive SHA-256 `1a4d394ae63d190a526cd052eb4415c156b5c5e2df37efab41a7de0b8fde2433`; supplied signature verified against supplied key in prior review; trust/redistribution obligations remain separate. Five x86 FFmpeg DLLs/import libraries; no Bink SDK import in inspected media artifacts. Isolated witnesses reported 2,170 decoded frames across three original BIK fixtures, first-frame/full PCM fingerprint checks against reference CLI, four pixel formats, seek/loop and invalid input handling. Actual fixture assets were not supplied for independent replay. RDFT runtime, full game A/V sync, focus/pause, device/provider lifecycle and original startup remain unverified. Do not infer complete media runtime from isolated witnesses.

### Integrated candidate results

MSVC 14.44.35207, Windows SDK 10.0.26100.0, x86 Release C++20 /MD. GameEngine available archive 544 members (including media WindowVideoManager replacement), Device 103 members (102 slots + helper). Compression.lib 14 physical members (three LZHL, three newly compiled, eight unchanged EAC); raw Benchmark library five members. EAH capacity/expansion and NOX bounded block output/completion handling corrected; targeted logs report 4,096-byte EAH payload from 4,131-byte frame, guards, metadata, 13 tags and byte-identical author multiblock NOX payload. Do not treat targeted tests as exhaustive malformed-data safety or historical compatibility. Benchmark 12/12 reported pass; raw medians 526.99 M integer iterations/s, 257.77 M floating-point iterations/s, 15.10 logical GB/s; memory within-run CV 12.47%; legacy RunBenchmark calibration remains open. Rebuilt original resource, debug/profile and version helpers retained; version generation not executed.

Tracked compilation accounting: 318 foundation units + 544/578 Engine slots + 102/102 Device slots = 964/998 (96.59%). This is the established scoped accounting, not total project percentage or a single fresh integrated build of 964 units; extra helpers and other auxiliary units not added to the denominator.

Actual combined diagnostic DLL link (normal MSVC CRT, explicit available Engine archive replacing obsolete autolink name only for this diagnostic) ended LNK1120: 256 unique unresolved symbols, 705 LNK2001/LNK2019 occurrences. No usable DLL or RTS.exe. GameSpy-dependent omitted original units account for many downstream core, replay, preferences and menu symbols; exact provider attribution for every name is not established. WinMain.cpp C1083 on Common/SafeDisc/CdaPfn.h. Other blockers: exact authorized d3d8/d3dx8 final-link inputs, CameraShaker static allocator, calibrated RunBenchmark, reviewed version metadata. Preserve authorized edition-specific launch/protection requirements. No protection bypass, fabricated SDK, fake scores, missing-feature stubs or omitted required units to force a link. Historical EA NOX compatibility and final game runtime also remain open.

### Recovery and review references

The following local archive SHA-256 values were recomputed during documentation preparation; ZIP CRC checks passed. Prior independent artifact/manifest reviews retain their original scope. No fresh Windows build, full Git-tree reconstruction or game execution in this documentation preparation. Local evidence and archives must not be published to canonical GitHub.

| Archive | SHA-256 |
|---|---|
| `GZH-TASK031-13A-R4-P1C-VALIDATION.zip` | `259a440b390d6f3f0373d0261005af9f35fae2d84beac672530ed981ddacadb3` |
| `GZH-TASK031-13A-R4-P1C-OBJECTS.zip` | `f6971edf7b32cc1612047cce7daa98a8860ffe55399a2dc442c297e91f2f2ff4` |
| `GZH-TASK031-13A-R4-P1C-REGRESSION-BINARIES.zip` | `c8793b3553337dac328e0e3e6654e602581f61f344cdc5f9546880fbacffef4b` |
| `GZH-TASK031-13B-P0-GAMESPY-AUDIT.zip` | `d65550084c5e4ff2101cdbc7e03d91125dc04bdf43a318bd63735faee7f673eb` |
| `GZH-TASK031-14-INDEPENDENT-BUILD-SAFE-CHECKPOINT.zip` | `35c692fbc725ed30d9b7b8dc3f2a331634c1cb840ba726c9d00513608cdcf012` |
| `GZH-TASK031-14-INDEPENDENT-BUILD-SAFE-CHECKPOINT-BINARIES.zip` | `138f5bbdf94a45f751f4b086cdb1b0b55c50d25b95439c238f151ca54fbc7ebd` |
| `GZH-TASK031-14-B-R04-DEVICE-CANDIDATE.zip` | `c157c4dbf5065d4d1d9aea84315ce798243b9bfbf442dea71894eee8091df2a6` |
| `GZH-TASK031-14-C-P2-LZHL-CANDIDATE.zip` | `3135a81f7707a628411b96630eee95c1d8222d315b9e8a07d8716e32b4e3837b` |
| `GZH-TASK031-15-MEDIA-CANDIDATE.zip` | `239d0b959de8bee3e8543608a40b95f3f9cb3a5236ea2acc06896786075fb3b9` |
| `GZH-TASK031-16-INTEGRATED-CANDIDATE.zip` | `060a5dca2f28bf24ce706765dd95d2b876533cb5a381455de4f0f7f1f1a2c363` |

Integrated manifest 145/145 previously independently matched; report, patch, handover, symbol JSON and manifest matched archived counterparts. Patch SHA-256 `f154f0c234f26434cf06fe6453e902b303f065056223eac30c34cac3a079e782`; unresolved inventory SHA-256 `9473eaa026d874c76aebb43a4ee44672fc0794b7d66a18228b1bc12c8aa602cd`. Local evidence directory `E:/GZH-BuildLab/TASK-031/evidence/task16`. No new database, VM, service or infrastructure work. Last evidenced Migration 009; GZH-DEV-01 last evidenced OFF; services last active at TASK029 validation; no fresh probe. Increment 02 deferred, Ranked locked, full restore open.

### Current engineering direction

First independent executable and original startup remain the primary milestone. Follow [GZH-ONLINE-SDK-001](GZH-ONLINE-SDK-001.md): independent provider-neutral interfaces, project-owned native Online SDK and first-party backend. No dependency on GameSpy in final architecture. First slice is focused core separation at the integrated pin; verify actual source/consumer types and include closure, preserve behavior and only replace genuine provider operations with real implementation. No requirement to finish unrelated future competitive features before startup unless necessary for a genuine dependency. ChatGPT/Operator and bounded Codex work may proceed in separate worktrees with non-overlapping ownership under DEC-0097. Keep all existing review, evidence, license and runtime gates. Next exact action after documentation PR merge verification: inspect the integrated source declarations and uses listed in GZH-ONLINE-SDK-001, prepare the smallest justified source change, and compile its affected genuine x86 units. Do not repeat completed SDK research or accepted builds without technical cause.
