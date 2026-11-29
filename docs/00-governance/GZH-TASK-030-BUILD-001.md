# GZH-TASK-030-BUILD-001 — Controlled GameEngine Build Evidence

Version: 1.0.0 | Date: 2026-11-29 | TASK 030.09D

Status: build and static artifact feasibility PASS; documentation candidate pending integration; runtime and adoption gates CLOSED.

## Scope and traceability

- DEC-0091: VS2022/C++20/x86 primary candidate; VC6 SP6 retail compatibility reference only. DEC-0092/0093: isolated unmodified Profile A1 experiment. No source adoption or runtime permission.
- Canonical baseline 90c9d56a000ec8dc1fb7b5b7e411382a0556989b; PR #15 merged 2026-11-29T17:54:15Z; parents 2ca664dcd125c5aa3dcd5fac0bd6d7d63f7aeaa5 and 9889945298ccaeda8aa5df9768705f678d29b6d1. Approval: https://github.com/gourgen-grigoryan/generals-zero-hour-network/pull/15#issuecomment-7260052914. Operator reported complete diff, 4/4 blobs and clean synchronized main.
- Isolated lab: `E:\GZH-BuildLab\TASK-030`; engine 967a361d7b4b89a13df4bcc058edfe444f1a89bb, tree a67e53dc95adb97298de9a5f75560691f600bb0a. Original reference storage and active game installation preserved in sampled operator checks.
- Local-use basis applied in experiment: Product Owner attestation. Independent legal verification not performed; exact Microsoft SDK rights/provenance and distribution rights remain unverified. This does not waive DEC-0092 or establish legal clearance.
- Host offline checks (zero active physical adapters and default routes at sampled times), file-only Git transport with local pinned stores; no OS sandbox or continuous network monitoring established. Internal virtual networks may remain reachable.

## Configuration and dependency closure

- TASK 030.09A-R1: CMake configure/generate exit 0; initial validation HOLD because six dependency-population installation scripts were detected. R2/R3 reviewed their contents and expected paths. Main installation rules skipped; three reviewed Ninja graph files contained no install target lines. Never execute installation commands.
- VS2022 17.14.40 developer prompt, MSVC 14.44.35207, Windows SDK 10.0.26100.0, x64 host/x86 target, CMake 3.31.6-msvc6, Ninja 1.12.1, win32 preset, Ninja Multi-Config, Release target z_generals, four build jobs. System ZLib/STB discovery disabled, CMAKE_SKIP_INSTALL_RULES=ON, install prefix isolated artifacts directory. No vcpkg toolchain, original Generals target, FFmpeg, extra tools/docs/tests/benchmarks, profiling or voice selected.
- TASK 030.09A-R3: 44 generated Release targets; 42 in z_generals dependency closure. All six checkout revisions and tree hashes matched and working trees clean in operator report. No explicit reconfiguration or clean build after acceptance.

| Dependency | Revision | Tree |
|---|---|---|
| dx8 | 7bddff8c01f5fb931c3cb73d4aa8e66d303d97bc | aec3138587f2fbfc88f4ccc121ef6779d57d6717 |
| gamemath | 59f7ccd494f7e7c916a784ac26ef266f9f09d78d | 2bd671eaeaaa8b8b4b8cf50769d62cae9cfed847 |
| gamespy | 07e3d15c500415abc281efb74322ab6d9c857eb8 | 620bcdc55aad096a2fa7ba1a74659a25af2bc30d |
| lzhl | dfd96e2ca64adaddb35dd4ebadd6add7d5586783 | c0630399b440d191e203831938c0b871d3fa84e1 |
| stb | 5c205738c191bcb0abc65c4febfa9bd25ff35234 | 92ed2d944f6b36cbae3744b7af4daa629fab81c1 |
| zlib | ac753eee3990a2f592bd4807ff0b30ff572c2104 | 1232c138ae49bdb3c3ad315f4077028e641b4b7b |

## Compilation and recovery

- TASK 030.09B-R1 exit 1: resource compiler dependency preprocessing failed on RTS.RC line 10, C1083 missing afxres.h. 513/1211 last reported Ninja step; 19 static-library link actions and 14 compiler warnings; EXE/PDB absent. Preserve failure evidence.
- R2 confirmed missing MFC header and include directory. R3 operator installed official v14.44 (17.14) MFC/ATL components through Visual Studio Installer; afxres.h SHA256 D326E5119FC8A11A3676F830418A90C288D7295CDA004BBDAAF4B5665552E19B. Five sampled binaries (cl, link, lib, cmake, ninja) matched pre-installation hashes; x86 target and ATLMFC include verified. Not a full toolchain binary equivalence proof.
- CMakeCache SHA256 E6EAD902309930F869BADE48F509A3E5649F596B61514BC355E354E9EA7D850C retained. Before-MFC CSV SHA256 AB89C4FEBE8A0CA28632459F6E4C5C12348D522F18AA94EBFC53E530CCC5A4D2 per R4 evidence.
- R4 incremental build exit 0; final [700/700] linking generalszh.exe. RTS.RC resource compiled; GameEngine and GameEngineDevice linked. Protected baselines, configuration and dependency checkouts unchanged in operator checks. No runtime execution or installation authorized.
- R1 warnings: C4018=9, C5287=3, C4535=1, C5055=1. R4 warnings: C4018=135, C5055=93, C4267=38, C4996=3, C4930=3; 272 warnings, zero recorded errors. Total 286 warning occurrences across both attempts, not necessarily unique defects. Retain as technical debt; no baseline source fixes.

## Static artifact acceptance

Under `build/GeneralsMD/Release/`:

| Artifact | Bytes | SHA256 |
|---|---:|---|
| generalszh.exe | 6528000 | E860F2DBE5A2D0435C493AF869F215A46E13E9F2826DBCA6747DE48FF4FBE075 |
| generalszh.pdb | 53022720 | 93C51AD7A69FA60C6156FC50C4EC83F5E3752202CDC409150B17B06D96A08637 |

- R1 PE32, x86 machine 0x014C, Windows GUI, six sections, entry point _WinMainCRTStartup, linker 14.44; resources, relocations and debug directories present. Dumpbin HEADERS, DEPENDENTS, IMPORTS and LOADCONFIG returned 0. Artifact hashes checked by operator; binaries not independently received by reviewer.
- R2: CodeView RSDS GUID D3CC3A20-3513-4642-B6B2-1C09C967041D, Age 1 matches MSF 7.0 PDB stream 1 GUID/Age (4096-byte blocks, 1144 streams). Debug identity PASS, not a complete symbol usability or runtime test.
- Direct import inventory: 26 DLL names, including 11 Windows libraries, 12 UCRT API sets and 3 Visual C++ runtime libraries (MSVCP140.dll, MSVCP140_ATOMIC_WAIT.dll, VCRUNTIME140.dll). Installer must detect compatible official x86 VC runtime prerequisites. Dynamic loads (Miles, Bink, DirectX) and actual resolution remain to be validated; absence from direct imports is not absence of dependency.
- ASLR and NX flags set; security cookie present; SafeSEH table absent, full CFG not established, embedded certificate directory absent; no writable/executable sections observed. Upstream /SAFESEH:NO and /MANIFEST:NO retained for experiment; no production security acceptance.

## Product Owner requirements captured for subsequent architecture work

- Preferred final executable name candidate: `generals.exe`, only if compatible with approved final native architecture and compatibility requirements. Final selection pending; retain current `generalszh.exe` and PDB unchanged. Preserve installed `generals.exe` and `game.dat`; no separate launcher GUI or assumed equivalence.
- Original EA retail CD/DVD installation requires the base Command & Conquer: Generals before its Zero Hour expansion. Account for this prerequisite in installer/updater, edition detection, installation paths, registry metadata, asset/runtime dependencies and regression matrix. Do not assume a universal runtime dependency or standalone support. Community edition reference (not locally tested): https://cncnz.com/features/technical-support-help-guides/installing-command-conquer-generals-zero-hour/ . Test edition-specific behavior through legitimate installation channels; preserve both installations during integration/update/uninstall. No proprietary asset redistribution or bypass of ownership checks.
- x64 engine migration is a future candidate only; not an approved roadmap change. Retain x86 Profile A1 and original multimedia compatibility until separate review.

## Evidence manifest (SHA256)

The following ten uploaded evidence files were independently hashed and their recorded links cross-checked; original files stay in the local Build Lab. Operator assertions are not independent observation of the Windows machine. No executable, PDB, SDK, game assets or logs are added to the canonical repository by this documentation checkpoint.

| Relative path | SHA256 |
|---|---|
| `evidence/configure-r1.json` | 5F8954293B32512257D316EAAECED40506B4FF966841BE3842CD3C122679B2E3 |
| `logs/configure-r1.log` | DE302BE79B55484D1F6B4F97627D3292CB59A8669B9D6B364F3B153A5C8B1FD0 |
| `evidence/configure-r3-review.json` | FD1602C403C806702F1B5ED540D1394BC8D6AEC6071ECB960529790534B2E3A7 |
| `evidence/compile-r1.json` | 91E2B94FAE2215399D18AA572777B424287B52B97132E3C96D548551C96BC854 |
| `logs/compile-r1.log` | 9796AC5AFD7F2CA5F0B17CF0FF39E2DE2125E7B5344CBDB4218D35FBEE6008B2 |
| `evidence/compile-r4.json` | 00858FAC1172A314321B7ED3DD882AB4C232A115742892C62CBFE0E23CA5DB12 |
| `logs/compile-r4.log` | 31F0CC818A138162BB55EEBDB39198FE739FFF6DC651E1008BEDB4016E29AA1B |
| `evidence/static-r1.json` | AD1032F1F69583CC3B301DF3FB9728F1C7C95F772D79F051CD82E6622A1257DC |
| `logs/static-r1-dumpbin.log` | A02D991580E988140671EFBFE272169FA99105E6AD09957E935557417D3CA82F |
| `evidence/static-r2-pdb-identity.json` | 5A081D106BA7BEC7870CD522018BA8F40344FECC7BD9EAEB4A6D69321F300A0F |

## Remaining gates and exact continuation

Build and static feasibility PASS only. No repeat configure/build or SDK inventory required absent changed evidence. TASK 030.09D: review documentation diff, commit, push, PR approval, merge commit and verify synchronized main. Then TASK 030.10: propose separately approved isolated runtime regression plan for original GUI/audio/music/video, Single Player, Skirmish, LAN, save/load/replay, all 12 armies and balance; protect original game and block external Online access. Same-build synchronization is distinct from retail 1.04 compatibility. No game execution, installation, renaming, source adoption, public distribution, external Online use or service/database changes authorized by this record. TASK 030.11 native GUI POC and 030.12 architecture GO/NO-GO remain gated. Last verified database Migration 009; services active at last TASK 029 acceptance, not re-probed; full backup restore outstanding; Ranked locked; no official ratings.
