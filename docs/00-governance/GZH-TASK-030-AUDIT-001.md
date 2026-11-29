# GZH-TASK-030-AUDIT-001 — Runtime Prerequisite Audit

Version: 0.1.0 | Evidence date: 2026-11-29 | TASK 030.10A-R7
Status: REVIEW CANDIDATE — read-only inventory and selected source review PASS; runtime readiness not established.

## Authority and baseline

- Product Owner approved TASK 030.10A only: read-only inspection without game execution, installation, file or Registry modification, or external Online access. No authorization for test environment creation, runtime, source adoption, renaming or distribution.
- Last operator-verified canonical main: `7f38bd644062f757f6e8deaafcf61c969a4a7a82`; PR #16 merged 2026-11-29T19:34:47Z, parents `90c9d56a000ec8dc1fb7b5b7e411382a0556989b` and `f5b063aa7ff681e486cd74808ddbf1f3293983da`. Approval: https://github.com/gourgen-grigoryan/generals-zero-hour-network/pull/16#issuecomment-7261390830. Operator verified matching local/remote main, both parents, three document blobs and clean main. TASK 030.09D closed.
- Engine revision `967a361d7b4b89a13df4bcc058edfe444f1a89bb`; lab `E:\GZH-BuildLab\TASK-030`. R1 reported matching canonical local baseline, six dependencies, twelve evidence/cache files, artifacts and protected game samples before/after. R6 source HEAD matched and status was empty. No live remote query in this audit; no continuous monitoring or full filesystem protection proof.
- Profile A1 remains unchanged. DEC-0092/0093 restrictions and independent licensing/provenance, production security and retail compatibility gates remain open. Build report: GZH-TASK-030-BUILD-001.md.

## R1 — Installation and prerequisites

| Item | Generals | Zero Hour |
|---|---|---|
| Installation path | `C:\Program Files (x86)\EA Games\Command and Conquer Generals` | `C:\Program Files (x86)\EA Games\Command & Conquer Generals Zero Hour` |
| Root BIG archive count | 15 | 17 |
| generals.exe bytes | 57392 | 98304 |
| game.dat bytes | 5701632 | 6483968 |
| Architecture of sampled binaries | x86 | x86 |
| Registry Version (R5) | 65544 (consistent with 1.08) | 65540 (consistent with 1.04) |
| Language (R5) | english | english |

- Sampled Miles `mss32.dll` (349696 bytes) and Bink `binkw32.dll` (358963 bytes) have identical SHA256 across the two installations. No loading or ABI test.
- Generals root contains a local x86 `d3d8.dll` (3843584 bytes); its provenance and behavior are unverified. Zero Hour root has EasyAntiCheat and plugins directories; both Window.big and WindowZH.big have later reported modification timestamps than most sampled archives. No cause, file authenticity or anti-cheat status inferred. Existing installations cannot be treated as pristine retail reference builds. Do not disable or bypass protections.
- Both Documents user-data directories exist, named `Command and Conquer Generals Data` and `Command and Conquer Generals Zero Hour Data`; Options.ini, Maps and Replays present in both. Zero Hour also has Screenshots and ReleaseCrashInfo.txt. No private content collected.
- R1 initially omitted the exact base-game Registry key. R4 checked two incorrect alternative names; their NOT_FOUND results do not establish a missing installation. R5 resolved the actual key.
- R1 uploaded console JSON was truncated during the x86 runtime inventory. Subsequent operator rerun parsed complete JSON in memory and printed the missing sections. No complete original JSON file was independently received.

### Host x86 prerequisite inventory

SysWOW64 sampled files: dinput8.dll, d3d8.dll, d3d9.dll, msvcp140.dll, msvcp140_atomic_wait.dll, vcruntime140.dll, ucrtbase.dll, winmm.dll, avifil32.dll, ws2_32.dll all present and x86. d3dx8.dll absent from this sampled directory. VC x86 Redistributable Registry Installed=1, Version=v14.51.36247.00 (32-bit view). No additional installation recommended merely from this inventory. This is not a complete loader-resolution, signature or ABI test. Direct/delay imports and literal source search did not identify d3dx8.dll; absence is not a demonstrated blocker, and dependency closure at runtime remains open.

## R2–R6 — Selected pinned source review

- R2 discovery: 78 installation/Registry, 80 working/user paths, 8 assets/multimedia, 93 persistence matches (90 displayed); grep counts are not exhaustive call graph or write-path coverage.
- `Core/GameEngine/Source/Common/System/BIGFileSystem.cpp`, `BIGFileSystem::init()` (R3): requires local filesystem initialization, first calls `loadArchiveFilesFromDirectory("", "*.big")`; under RTS_ZEROHOUR, resolves original Generals InstallPath and loads its BIG archives if nonempty. A debug assertion is present for an empty path; mandatory Release crash is not established. Base-game asset loading is a real source-level dependency, not just retail installer policy. Empty directory argument is consistent with current-directory discovery; effective process working directory must be verified.
- `GeneralsMD/Code/GameEngine/Source/Common/System/registry.cpp` (R4): base key `SOFTWARE\Electronic Arts\EA Games\Generals`; Zero Hour key `SOFTWARE\Electronic Arts\EA Games\Command and Conquer Generals Zero Hour`. HKCU queried first per value, then HKLM on read failure. Registry setter functions exist; actual startup writes not established.
- R5: both exact keys found in HKLM Registry32 with the above paths, language and version; HKLM Registry64 not found. HKCU Generals not found in either view; HKCU Zero Hour key exists in both views with blank printed values (missing vs empty string not distinguished). Zero Hour HKLM Registry32 UserDataLeafName=`Command and Conquer Generals Zero Hour Data`; Generals value printed blank. No Registry writes or secret values collected.
- `GeneralsMD/Code/GameEngine/Source/Common/GlobalData.cpp` (R3): Documents resolved through SHGetKnownFolderPath, legacy SHGetSpecialFolderPath when the newer function is unavailable; appends UserDataLeafName from Registry, falling back to `Command and Conquer Generals Zero Hour Data` on failed lookup. Known-folder redirection is relevant. A separate executable directory alone is not user-data isolation.
- `MilesAudioManager.cpp` and `BinkVideoPlayer.cpp` (R2): missing DLLs can disable audio/video rather than prevent startup. `dx8wrapper.cpp` dynamically loads D3D8.DLL. Startup alone does not pass multimedia regression.
- `BIGFileSystem::loadArchiveFilesFromDirectory` and `loadMods()` (R5): file listing requested with recursive flag TRUE; upstream skips duplicate `Data\INI\INIZH.big` in Zero Hour branch, with comment describing CRC mismatch prevention. Zero Hour and base-game archive loads default overwrite=FALSE; optional mod archive/directory load uses TRUE. No modification made by this project.
- `Core/GameEngine/Source/Common/System/ArchiveFileSystem.cpp`, lines 118–211 (R6): normalizes path case and inserts archive references into the in-memory directory tree; overwrite=TRUE attempts insertion at the start of equal-key entries, FALSE appends at the end. Debug logging corroborates intended precedence. Expected priority for default archive lookup: mods (if used), Zero Hour, then Generals. This is a source-level insertion result, not verified effective lookup order: getArchiveFile() body is incomplete in the evidence, file-instance selection, ordering within each archive group and loose-file precedence remain open. No archive modifications or runtime test established by this function.

## Hardware and candidate runtime environment

- Operator reported Windows 11 Pro x64 10.0.26300, i7-10750H (6C/12T), 16954847232 bytes physical RAM, RTX 2070 and Intel UHD Graphics, five audio devices reporting OK. Intel display reported 1920x1080; dedicated GPU resolution not reported.
- HypervisorPresent=True; VirtualMachinePlatform and Hyper-V features reported InstallState=1. CPU virtualization/SLAT flags returned False; these do not prove disabled firmware under an active hypervisor. No BIOS change.
- Free bytes: C: 289299709952; E: 921573359616. Guest graphics/audio, checkpoint/restore, Windows licensing/media and guest isolation not tested.
- Candidate A: dedicated isolated Windows VM with lawful Windows/game installations, fresh non-production guest profile, no external connectivity or host shares during test, and verified rollback. Preferred for protection; graphics feasibility unresolved. Candidate B: physical host testing only after separate isolation/protection design and approval if VM is unsuitable. No choice or provisioning authorized by this report.

## Evidence manifest (uploaded console files)

The following attachment bytes were independently hashed by the reviewer. R1 recovery, R4 and R5 are additional operator console transcripts in the conversation, not independently hashed standalone files. Evidence is operator-reported; the reviewer has not accessed or executed the Windows host.

| Evidence | Bytes | SHA256 |
|---|---:|---|
| R1 partial console `Pasted text(20261129-194329).txt` | 13423 | EA18B00E9B689793E95F59B9AC58A70C80A8977AD1144534F20B16E9FF97BDAF |
| R2 `Pasted text(20261129-195352).txt` | 11360 | C9FD33B6740273742E1B657B83E06C324D17DAEE102681635237A8EED55C377A |
| R3 `Pasted text(20261129-195733).txt` | 11843 | 0911DC8DD3CAB47AE2BD805A99982EB2F6585EE7A3354D3280CACD9204686D3D |
| R6 `Pasted text(20261129-200551).txt` | 20444 | DE42169F3A9B7983FC2F408E4E3655CE3726D15C857F521FE7FC1DC7214FBE5E |

R1 audit script SHA256 reported by operator: `9BAA383462440A48A436754104A75343E9FA5A16C153B690833E3FE000FC48CB`. No private user data, proprietary assets, executables or raw console logs proposed for canonical commit.

## Acceptance and exact continuation

Read-only prerequisite inventory and selected source inspection PASS within scope; runtime readiness remains NOT ESTABLISHED. No complete installation provenance, full recursive protection manifest, complete write-path/call-graph analysis, effective asset lookup or runtime DLL resolution, guest graphics/audio or rollback proof. Do not mistake inventory PASS for authorization to launch.

Next: TASK 030.10A-R7 documentation review and separate approval for documentation-only integration. Proposed paths: this report, GZH-ENG-001.md and GZH-PROJECT-HANDOVER.md. Preserve all historical evidence; record PR #16 merge, exact source dependency and Registry behavior, limitations and next gate. Decision Register unchanged; no new architecture decision. After reviewed commit/push/PR/merge verification, propose TASK 030.10B environment selection and preparation separately. Verify guest isolation, legitimate installation provenance, protection manifest and rollback before separate 030.10C first-launch approval. Complete remaining lookup/write-path checks as needed for the selected environment; no repeat general inventory absent changed inputs.

No game execution, game installation, Registry changes, artifact renaming, external Online access, source adoption or distribution authorized. No service/database changes; last verified Migration 009, PostgreSQL/Identity/Lobby active at prior TASK 029 acceptance, not re-probed; full restore test open; Ranked locked; no official ratings; TASK 029 increment 02 deferred. TASK 030.11/12 remain gated.
