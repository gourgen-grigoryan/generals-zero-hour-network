# GZH-ENG-001 — Controlled GameEngine Feasibility Assessment

Version: 1.1.0 | Date: 2026-11-29 | TASK 030

Status: Static feasibility CONDITIONAL; DEC-0092 isolated build experiment approved; configuration and compilation gated on dependency and licensing review. Canonical implementation and runtime execution not authorized.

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

## Gates and acceptance

1. Static research: TASK 030.07 evidence collected; verdict CONDITIONAL. Dependency licensing and transitive closure remain open and gate the isolated configure/build.
2. DEC-0092 approval received for a pinned, isolated, unmodified candidate build and dependency acquisition, subject to the dependency and licensing gate; preserve original reference and active installation. Record exact toolchain/configuration, dependency revisions, logs and hashes; stop on unexpected failure. No canonical adoption.
3. Separate runtime-test approval: actual original GUI, audio, music, video, Single Player, Skirmish, LAN, save/load, replay, 12 armies and unchanged balance. Validate missing/incorrect runtime behavior without treating fallback as success.
4. Demonstrate deterministic multiplayer synchronization across real clients; distinguish same-build GZH compatibility from retail 1.04 interoperability. No official ratings or production deployment.
5. Only after baseline acceptance, separately approve a minimal native GUI extension POC (one tab and one real harmless local setting), then decide source adoption and integration architecture. No unrelated engine modernization.

No gate is passed merely by a static source observation. No successful compilation, runtime, multiplayer, legal clearance or release claimed. Any scope expansion requires Product Owner approval and a recorded decision. Preserve earlier evidence and use the canonical handover.
