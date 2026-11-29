# GZH-ENG-001 — Controlled GameEngine Feasibility Assessment

Version: 1.0.0 | Date: 2026-11-29 | TASK 030

Status: Product direction and primary candidate build strategy approved; static feasibility CONDITIONAL; implementation not authorized.

## Scope and authority

DEC-0082–0090 establish a unified native game experience, preserving the original Command & Conquer: Generals Zero Hour identity, visual design, gameplay and balance while adding approved native options and tabs. No standalone launcher GUI. Independent installer/updater components are intended; design and deployment are not accepted. DEC-0069, 0072 and 0073 continue to constrain implementation. DEC-0089 authorizes read-only source research, dependency and licensing audit only. Do not adopt third-party implementation, checkout a build workspace, configure, compile, link, execute third-party builds, modify installations, alter services/database, or distribute without separately approved scope. No external credential interception or binary patching. Existing Ranked requirements remain authoritative.

## Evidence baseline

- Canonical main 2453c0fe4178922f9e728ca132bcfad3d3efc497 (operator verified local and remote). TASK 029 increment 01 closed after PR #11; migration 009.
- Reference origin https://github.com/TheSuperHackers/GeneralsGameCode.git; pinned commit 967a361d7b4b89a13df4bcc058edfe444f1a89bb. Operator TASK 030.04 verified 19 selected source blobs. Shallow object storage; 4389 tracked entries, 4389 staged deletions; preserve as-is. TASK 030.05 fsck verified 4648 objects and unchanged HEAD. This is not proof of submodule or external dependency availability.
- Miles and Bink are static wrapper targets with local headers and dynamic runtime DLL resolution; successful DLL loading does not establish all exports or ABI compatibility. Original audio/video must actually work. No proprietary SDK requirement established for these wrapper targets; full transitive build remains unverified.
- CMake minimum 3.28, Windows x86 win32, win32-vcpkg and vc6 presets; z_generals executable target, version constants 1.4.601. vcpkg manifest baseline 9e593bb18ea69cc5095e012465dcd675a822ed0d with zlib and stb; optional FFmpeg feature, not selected. GeneralsReplays gitlink 4046a96c13c98decc1fd85dfe7f4a869fe602b65. Root configuration references DX8, GameSpy, LZHL, GameMath, STLport for VC6 and other dependencies. Individual upstream URLs, pins, licenses, availability, transitive target requirements and CI evidence remain to be reviewed.
- Retail configuration explicitly warns compilers other than VC6 SP6 (12.00.8804) are not retail CRC-compatible. Version constants and successful compilation are not synchronization evidence. Product Owner approved Profile A (VS2022, C++20, Windows x86, Release) as the primary development build candidate and Profile B (VC6 SP6) as a retail compatibility research reference (DEC-0091). CMake and Ninja Multi-Config are candidate tooling evidenced by upstream presets. Final technical acceptance is conditional on build and regression validation. Do not pursue two parallel implementations or infer retail interoperability from same-build testing. No acquisition, configure, compilation or source adoption authorization.

## Legal and provenance gate

Pinned LICENSE.md identifies GPL-3.0-or-later and EA additional terms. The observed terms restrict distribution of modified programs using EA trademarks, require accurate origin/modification labeling and retention of required notices, and do not grant trademark/publicity rights. The original game identity requirement is not authorization to distribute under EA marks. Before distribution, obtain qualified legal review of naming/presentation, GPL corresponding-source obligations, third-party dependency compatibility, proprietary runtime/asset rights and installer/update behavior. No asset or DLL redistribution authorized. No EA affiliation claims. Respect upstream AI contribution policy; no autonomous submissions to upstream. Legal clearance not obtained.

## Gates and acceptance

1. Static research: close dependency inventory, upstream provenance, legal constraints and local toolchain/runtime DLL evidence; no build execution. Current verdict CONDITIONAL.
2. Separate approval for a pinned, isolated, unmodified candidate build and dependency acquisition; preserve original reference and active installation. Record exact toolchain/configuration, dependency revisions, logs and hashes; stop on unexpected failure. No canonical adoption.
3. Separate runtime-test approval: actual original GUI, audio, music, video, Single Player, Skirmish, LAN, save/load, replay, 12 armies and unchanged balance. Validate missing/incorrect runtime behavior without treating fallback as success.
4. Demonstrate deterministic multiplayer synchronization across real clients; distinguish same-build GZH compatibility from retail 1.04 interoperability. No official ratings or production deployment.
5. Only after baseline acceptance, separately approve a minimal native GUI extension POC (one tab and one real harmless local setting), then decide source adoption and integration architecture. No unrelated engine modernization.

No gate is passed merely by a static source observation. No successful compilation, runtime, multiplayer, legal clearance or release claimed. Any scope expansion requires Product Owner approval and a recorded decision. Preserve earlier evidence and use the canonical handover.
