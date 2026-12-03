# GZH-ONLINE-SDK-001 — GameSpy dependency separation: working specification

Date: 2026-12-03 (Asia/Yerevan). Status: approved architectural direction; proposed implementation slices, documentation review candidate; not an implemented change.

## Baselines and evidence

- Canonical main (operator output): `cfb03c02cb3c65d55268466f4973a1620366ea89`, clean, local and remote match, no open PRs.
- Integrated candidate (previous scoped acceptance): `2fd4e60180fad4203246d36e8842ea7aaeddea4a`, tree `dc2fef9a0558f2032f85e048b5ccda849527b0b4`, branch `gzh/task-031-16-integrated`.
- Dependency graph baseline: `d34cedd91d94fa8ea9f161d55040f3977f1157ed` (P1C), not a fresh integrated source scan.
- Dependency graph SHA-256: `a34945b771b4bda1eb11feddeb3467cece6abac74729586770e4ee0f9c509ef1`.
- Integrated recovery archive SHA-256: `060a5dca2f28bf24ce706765dd95d2b876533cb5a381455de4f0f7f1f1a2c363`.
- API contract matrix is a historical lexical inventory. It is neither an exhaustive active-call proof nor authorization to adopt SDK source.

## Approved direction and invariants

EA GameEngine → independent engine-owned interfaces → independent GZH Online SDK → GZH Backend. Preserve the full original startup sequence including original cinematic, audio, synchronization and original skip behavior. Preserve offline, LAN, simulation, replay/save, UI and gameplay behavior. The existing Miles exception remains narrowly scoped; no new community implementation adoption. Historical GameSpy SDK research remains evidence only; stop new SDK searches. No fabricated success, no dummy providers, no forced feature removal, no unauthorized protection changes, no public binary/source archive distribution, no paid infrastructure.

## Observed compilation blockers

34 first-error units: Peer 24, GP 6, GHTTP 3, GPersist 1. Six of these units have recorded lexical SDK-symbol occurrences. The other 28 are candidates for dependency analysis, not guaranteed header-only fixes. Paths are relative to `GeneralsMD/Code/GameEngine/`.

| Unit | First missing header | Lexical distinct SDK symbols |
|---|---|---:|
| `Source/Common/Recorder.cpp` | `gamespy/peer/peer.h` | 0 |
| `Source/Common/UserPreferences.cpp` | `gamespy/peer/peer.h` | 0 |
| `Source/GameClient/GUI/GUICallbacks/Menus/NetworkDirectConnect.cpp` | `gamespy/peer/peer.h` | 0 |
| `Source/GameClient/GUI/GUICallbacks/Menus/PopupHostGame.cpp` | `gamespy/peer/peer.h` | 0 |
| `Source/GameClient/GUI/GUICallbacks/Menus/PopupJoinGame.cpp` | `gamespy/peer/peer.h` | 0 |
| `Source/GameClient/GUI/GUICallbacks/Menus/PopupLadderSelect.cpp` | `gamespy/peer/peer.h` | 0 |
| `Source/GameClient/GUI/GUICallbacks/Menus/PopupPlayerInfo.cpp` | `gamespy/peer/peer.h` | 0 |
| `Source/GameClient/GUI/GUICallbacks/Menus/ScoreScreen.cpp` | `gamespy/peer/peer.h` | 0 |
| `Source/GameClient/GUI/GUICallbacks/Menus/WOLBuddyOverlay.cpp` | `gamespy/peer/peer.h` | 0 |
| `Source/GameClient/GUI/GUICallbacks/Menus/WOLGameSetupMenu.cpp` | `gamespy/peer/peer.h` | 0 |
| `Source/GameClient/GUI/GUICallbacks/Menus/WOLLobbyMenu.cpp` | `gamespy/peer/peer.h` | 0 |
| `Source/GameClient/GUI/GUICallbacks/Menus/WOLLocaleSelectPopup.cpp` | `gamespy/peer/peer.h` | 0 |
| `Source/GameClient/GUI/GUICallbacks/Menus/WOLLoginMenu.cpp` | `gamespy/peer/peer.h` | 0 |
| `Source/GameClient/GUI/GUICallbacks/Menus/WOLMapSelectMenu.cpp` | `gamespy/peer/peer.h` | 0 |
| `Source/GameClient/GUI/GUICallbacks/Menus/WOLQuickMatchMenu.cpp` | `gamespy/peer/peer.h` | 0 |
| `Source/GameClient/GUI/GUICallbacks/Menus/WOLWelcomeMenu.cpp` | `gamespy/peer/peer.h` | 0 |
| `Source/GameClient/GUI/GUICallbacks/Diplomacy.cpp` | `gamespy/peer/peer.h` | 0 |
| `Source/GameClient/GUI/Shell/Shell.cpp` | `gamespy/peer/peer.h` | 0 |
| `Source/GameClient/GUI/LoadScreen.cpp` | `gamespy/peer/peer.h` | 0 |
| `Source/GameNetwork/GameSpy/Chat.cpp` | `gamespy/peer/peer.h` | 0 |
| `Source/GameNetwork/GameSpy/LadderDefs.cpp` | `gamespy/peer/peer.h` | 0 |
| `Source/GameNetwork/GameSpy/LobbyUtils.cpp` | `gamespy/peer/peer.h` | 0 |
| `Source/GameNetwork/GameSpy/PeerDefs.cpp` | `gamespy/peer/peer.h` | 0 |
| `Source/GameNetwork/NAT.cpp` | `gamespy/peer/peer.h` | 0 |
| `Source/GameLogic/System/GameLogic.cpp` | `gamespy/gp/gp.h` | 0 |
| `Source/GameClient/MessageStream/CommandXlat.cpp` | `gamespy/gp/gp.h` | 0 |
| `Source/GameNetwork/GameSpy/Thread/BuddyThread.cpp` | `gamespy/gp/gp.h` | 18 |
| `Source/GameNetwork/GameSpy/Thread/PeerThread.cpp` | `gamespy/gp/gp.h` | 40 |
| `Source/GameNetwork/GameSpyOverlay.cpp` | `gamespy/gp/gp.h` | 0 |
| `Source/GameNetwork/GameSpy/StagingRoomGameInfo.cpp` | `gamespy/gp/gp.h` | 0 |
| `Source/GameClient/GUI/GUICallbacks/Menus/MainMenu.cpp` | `gamespy/ghttp/ghttp.h` | 2 |
| `Source/GameClient/GUI/GUICallbacks/Menus/OptionsMenu.cpp` | `gamespy/ghttp/ghttp.h` | 1 |
| `Source/GameNetwork/GameSpy/MainMenuUtils.cpp` | `gamespy/ghttp/ghttp.h` | 5 |
| `Source/GameNetwork/GameSpy/Thread/PersistentStorageThread.cpp` | `gamespy/gstats/gpersist.h` | 8 |

Outside these 34, `Source/GameNetwork/GameSpyChat.cpp` has three lexical SDK symbols (`peerMessageRoom`, `peerMessagePlayer`, `peerGetPlayerFlags`); actual target membership and preprocessing need verification. `NameKeyGenerator.h` / `Bucket` and `StackDump.cpp` / `gsSymGetLineFromAddr` are documented false positives, not proof of SDK use. Additional Stats symbols are recorded separately; table counts refer only to `apiLexicalMatrix`.

## Direct include boundaries

| Original file | Line | Include |
|---|---:|---|
| `Include/GameNetwork/GameSpy/BuddyThread.h` | 34 | `GameSpy/GP/GP.h` |
| `Include/GameNetwork/GameSpy/PeerDefs.h` | 34 | `GameSpy/Peer/Peer.h` |
| `Include/GameNetwork/GameSpy/PeerDefs.h` | 35 | `GameSpy/GP/GP.h` |
| `Include/GameNetwork/GameSpy/PeerThread.h` | 34 | `GameSpy/Peer/Peer.h` |
| `Include/GameNetwork/GameSpy/PersistentStorageThread.h` | 34 | `GameSpy/gstats/gpersist.h` |
| `Include/GameNetwork/GameSpyChat.h` | 34 | `GameSpy/Peer/Peer.h` |
| `Include/GameNetwork/GameSpyGP.h` | 34 | `GameSpy/GP/GP.h` |
| `Include/GameNetwork/GameSpyGameInfo.h` | 36 | `GameSpy/Peer/Peer.h` |
| `Source/GameClient/GUI/GUICallbacks/Menus/MainMenu.cpp` | 33 | `GameSpy/ghttp/ghttp.h` |
| `Source/GameClient/GUI/GUICallbacks/Menus/NetworkDirectConnect.cpp` | 34 | `GameSpy/peer/peer.h` |
| `Source/GameClient/GUI/GUICallbacks/Menus/OptionsMenu.cpp` | 33 | `GameSpy/ghttp/ghttp.h` |
| `Source/GameClient/GUI/GUICallbacks/Menus/WOLWelcomeMenu.cpp` | 34 | `GameSpy/peer/peer.h` |
| `Source/GameNetwork/GameSpy/MainMenuUtils.cpp` | 46 | `GameSpy/ghttp/ghttp.h` |

## Proposed first implementation slice — Core separation

Start from the integrated commit, on a new isolated worktree after canonical documentation closure. Inspect `PeerDefs.h`, `BuddyThread.h`, `Recorder.cpp`, `UserPreferences.cpp`, `GameLogic.cpp`, `CommandXlat.cpp` and their actual declaration/definition consumers. Determine which includes are unused, which require engine-owned types, and which invoke genuine online behavior. Move only demonstrated shared contracts to provider-neutral headers; preserve underlying representation, serialized fields, equality, ownership, initialization and event semantics wherever used by original code. Do not introduce guessed vendor ABI declarations. Use forward declarations only for incomplete-type-safe uses. Keep direct online operations in their existing provider boundaries until independent replacements are implemented. Build the affected original TUs and reverse dependency closure; no arbitrary target-count guarantee.

## Subsequent provider slices (proposed, not delegated)

| Slice | Existing boundary | Required real behavior |
|---|---|---|
| HTTP | MainMenu, OptionsMenu, MainMenuUtils | Request ownership, completion, error, cancel, proxy, lifecycle; verify existing endpoint purpose and approved transport before choosing implementation |
| Identity/social | BuddyThread, GameSpyGP | Real login, identity, presence, friend operations; verified backend contracts, explicit failures, thread-safe events |
| Lobby/transport | PeerThread, PeerDefs, GameSpyChat, GameSpyGameInfo, NAT | Real room/roster/chat/discovery lifecycle and socket ownership; existing game simulation transport preserved; P2P/relay integration separately validated |
| Persistence | PersistentStorageThread | Verified stats and profile contracts; server-authoritative ranked results; no invented success |

Do not require completion of future Ranked, matchmaking or analytics features for the first startup unless actual call-graph evidence proves a minimum real dependency. Disconnected state must be honest, not an implementation substitute. Legacy Patching workspace entry is not established as required Release linkage.

## Integration gates

- Current tracked compilation coverage: 964/998 (318 foundation, 544/578 Engine, 102/102 Device); not whole-project completion. Device archive contains 103 physical objects including the decoder helper.
- Diagnostic link: 256 unique unresolved symbols / 705 occurrences, not 256 independent causes. WinMain blocked by SafeDisc header; retain authorized build/launch boundary. DirectX final-use link inputs, calibrated RunBenchmark, CameraShaker allocator, version inputs and historical EA NOX interoperability remain open. No RTS.exe or runtime acceptance.
- Validate source changes and affected include closure, build/link with actual x86 MSVC /MD configuration, compare unresolved inventory, regression test relevant saved data/replay/simulation/UI. Preserve accepted source trees. Stop and report unexpected failures.
- First startup acceptance: full original splash, EA logo, intro with A/V sync, skip path, loading screen, animated menu/music, clean exit; then Single Player, Skirmish, LAN and replay regression. No claim of runtime pass until actual executable is tested.

## Work ownership and canonical transfer

DEC-0097 remains authoritative. ChatGPT prepares specifications, independently authored change candidates and reviews; Operator runs local scripts and canonical Git operations; Codex may execute separately bounded tasks after documentation closure. No concurrent writes to the same paths/checkout, each task pins baseline and allowed paths. Reconcile changes with explicit reviewed commit and separate merge approval. No local execution or new Codex task performed by this specification. Canonical registration is proposed in the accompanying documentation patch; actual merge and verification remain pending. Implementation slices and technical choices remain subject to evidence and existing authority.
