# TASK 030.08F-R3 — Profile A1 Static Review and Rights Record

Date: 2026-11-29 | Status: REVIEW CANDIDATE | Decisions: GZH-DEC-0092, GZH-DEC-0093

## Baseline and evidence

Canonical main: `2ca664dcd125c5aa3dcd5fac0bd6d7d63f7aeaa5` (operator verified after PR #14 merge at 2026-11-29T16:35:03Z). Reviewed PR head: `6f67f03545e60cf1620ff42c912c572d90f6080a`. First parent: `8713067007f053bfd4c4974ccbea888baef87a45`. Approval: https://github.com/gourgen-grigoryan/generals-zero-hour-network/pull/14#issuecomment-7259016958. All three merged document blobs and full normalized PR diff matched; clean synchronized main reported.

R1 evidence archive SHA256: `CE4CD7AE084CDAD606A3D58EACDD946E9CAAF959D383158C4DF766CC96154D6B`. All 46 manifest-listed hashes independently matched. Archive contains 126 engine and 33 dependency build-definition records; this review inspects relevant target links, conditional dependency declarations, package discovery, execution and write operations. It is not an exhaustive C/C++ source security audit or a generated dependency graph.

030.08F-R1 operator output: six file-only Git ls-remote tests resolve the exact pinned branches; build/artifacts empty. No persistent Git config changes reported. This tests lookup, not clone/checkout or CMake execution.

030.08F-R2 operator output: vcvarsall x64_x86; target x86, host x64; toolset 14.44.35207; SDK 10.0.26100.0; first cl/link/lib/dumpbin paths Hostx64/x86; resource compiler x64 host; bundled CMake 3.31.6-msvc6, Ninja 1.12.1. Build/artifacts empty. No compiler or configure invoked in these probes.

## Static dependency selection

Engine revision `967a361d7b4b89a13df4bcc058edfe444f1a89bb`. Original pinned source and dependencies only; no substitution.

| Dependency | Pin | Selection mechanism |
|---|---|---|
| DirectX8 | 7bddff8c01f5fb931c3cb73d4aa8e66d303d97bc | Windows 32-bit FetchContent_MakeAvailable |
| GameSpy | 07e3d15c500415abc281efb74322ab6d9c857eb8 | FetchContent_MakeAvailable |
| GameMath | 59f7ccd494f7e7c916a784ac26ef266f9f09d78d | Modern compiler FetchContent_MakeAvailable |
| LZHL | dfd96e2ca64adaddb35dd4ebadd6add7d5586783 | Direct FetchContent_Populate; liblzhl |
| STB | 5c205738c191bcb0abc65c4febfa9bd25ff35234 | find_package(Stb QUIET), pinned fallback |
| ZLib | ac753eee3990a2f592bd4807ff0b30ff572c2104 | find_package(ZLIB), direct FetchContent_Populate fallback; libzlib with Z_PREFIX |

Target path: z_generals -> z_gameenginedevice -> z_gameengine, core interfaces, WWVegas, compression, DirectX8, GameSpy, STB, Bink/Miles wrappers, Windows SDK, resources and shared build settings. GameMath is enabled for modern compiler and its include directory is made available globally. Exact generated link graph and selected libraries still require configure/build evidence. Bink/Miles export matches are not ABI or playback acceptance.

Relevant evidence sections: engine root CMakeLists.txt; cmake/config-build.cmake, dx8.cmake, gamespy.cmake, gamemath.cmake, lzhl.cmake, stb.cmake, zlib.cmake; Core/GameEngine/CMakeLists.txt, Core/GameEngineDevice/CMakeLists.txt, Core/Libraries/Source/Compression/CMakeLists.txt; GeneralsMD/Code/{Main,GameEngine,GameEngineDevice}/CMakeLists.txt; dependencies' CMakeLists.txt. GameSpy root defines GS_OPENSSL, GS_INCLUDE_VOICE, GS_BUILD_TESTS, GS_WINSOCK2, and GS_SECURESECONNECT. Upstream engine sets GS_OPENSSL FALSE; voice defaults OFF; tests default off as subproject. GameMath tests forced OFF by engine. Excluded by selected branches: VC6 STLport and MaxSDK, Speex, OpenSSL, FFmpeg, Tracy, GoogleTest, Google Benchmark, vcpkg preset, replay test submodule and extra tools/docs. No additional required fetch was identified in the reviewed selected branches; this does not prove all CMake modules, environment overrides or generated build commands are safe or complete.

## Configuration candidate (not executed)

Use upstream win32 preset with explicit external build directory E:\GZH-BuildLab\TASK-030\build; Ninja Multi-Config; Release build target z_generals; x86 via vcvarsall x64_x86; four jobs for later compilation. Preset defaults otherwise retained, including retail compatibility DEFAULT (not proof of retail CRC compatibility).

Set RTS_BUILD_ZEROHOUR=ON; RTS_BUILD_GENERALS=OFF; RTS_BUILD_CORE_TOOLS=OFF; RTS_BUILD_CORE_EXTRAS=OFF; RTS_BUILD_ZEROHOUR_TOOLS=OFF; RTS_BUILD_ZEROHOUR_EXTRAS=OFF; RTS_BUILD_ZEROHOUR_DOCS=OFF; RTS_BUILD_OPTION_FFMPEG=OFF; RTS_BUILD_OPTION_TESTS=OFF; RTS_BUILD_OPTION_BENCHMARKS=OFF; RTS_BUILD_OPTION_PROFILE=OFF; RTS_BUILD_OPTION_PROFILE_TRACY=OFF. Explicitly disable system ZLIB and Stb package discovery to select pins (CMAKE_DISABLE_FIND_PACKAGE_ZLIB=ON; CMAKE_DISABLE_FIND_PACKAGE_Stb=ON). Explicitly keep GS_INCLUDE_VOICE and GS_BUILD_TESTS OFF and check effective GS_OPENSSL FALSE. Do not enable FETCHCONTENT_FULLY_DISCONNECTED on a fresh unpopulated build as a substitute for local acquisition; direct Populate paths require separate treatment. Use local Git mappings scoped to the build process; no persistent config writes, no external dependency substitution. Verify effective toolchain and actual dependency checkout revisions after configuration. Proposed settings are not an executed or approved final build result.

## Execution and write boundaries

- resources/gitinfo/git_watcher.cmake invokes local Git status/show/rev-list/describe, configures gitinfo.cpp, writes git-state-hash and defines check_git; generated state belongs in build tree.
- GeneralsMD/Code/Main/CMakeLists.txt writes GeneratedVersion.h and BuildVersion.h under CMAKE_CURRENT_BINARY_DIR, sets executable output name generalszh and version 1.4.601; linker options include /NODEFAULTLIB:libci.lib and /MANIFEST:NO in modern MSVC branch.
- GeneralsMD/CMakeLists.txt reads Windows Registry and defines install rules pointing at detected game installation. Never invoke install targets or cmake --install. Consider CMAKE_SKIP_INSTALL_RULES=ON as an additional candidate guard; verify effective rules. No installation is authorized.
- GameSpy upstream embeds server.cnc-online.net and has legacy SSL behavior when OpenSSL is disabled. Do not launch game or contact external Online services. Legacy compression and /SAFESEH:NO are residual security risks; no production security acceptance.
- CMake configuration executes CMake logic and may invoke compiler checks or helper processes. File-only Git protocol restriction is not an OS sandbox or comprehensive network isolation. Use a controlled offline execution environment before configuration; verify inputs, clean build directory and protected baselines, inspect generated cache and target graph, record logs and stop on unexpected access/failure. No resulting game executable execution. No configure, compiler build or runtime executed in this review.

## Product Owner rights attestation

On 2026-11-29 the Product Owner stated: "DirectX local-use rights okay e UNRESOLVED chi karox enq ogtagorcel EA indz tul e tvel". Record as OWNER CONFIRMED — INDEPENDENT VERIFICATION NOT PERFORMED. The owner reports permission and confirms local DirectX use is allowed. No permission document, exact grant, authorized Microsoft component list or independent legal opinion was supplied. EA permission and Microsoft SDK rights are separate; do not infer that EA can license Microsoft files. Prior DirectX October 2004 EULA and binary provenance findings remain intact; exact upstream file provenance remains independently unverified. No distribution, sublicensing, trademark or production rights established.

Proposed disposition: record the owner's attestation as the internal local-use basis for the narrow DEC-0092 experiment, subject to acceptance under that decision; no independent legal clearance or waiver of material restrictions. If the reported permission does not cover the exact components or any material restriction is identified, stop. No public release or SDK redistribution authorized. This report does not alter DEC-0092 or DEC-0093, open configuration automatically or approve new scope.

## Verdict and next step

Static selected-branch review: COMPLETE WITH CONDITIONS. Generated graph, actual dependency selection, compiler/linker success, ABI, runtime, deterministic synchronization, legal clearance and production security remain unverified. Local Git resolution and toolchain probes PASS based on operator evidence. Owner attestation recorded; independent provenance verification outstanding. Configuration remains HOLD until the documented pre-configuration review is accepted under DEC-0092 and isolation controls are confirmed. No database or services changed; Migration 009 and service status are last verified historical baseline, not a new health probe. Ranked remains locked. Next: integrate this review and rights record into canonical governance documents, review and merge using standard workflow, then finalize 030.09A execution guards. No repeat of completed inventories.
