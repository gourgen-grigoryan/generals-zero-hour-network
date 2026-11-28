# Existing Game Client and Independent Multiplayer Server

| Field | Value |
|---|---|
| Document ID | GZH-DEC-CLI-001 |
| Version | 1.0.0 |
| Date | 2026-11-28 (Asia/Yerevan) |
| Decision status | Product Owner approved 0070–0074 |
| Integration status | Pending reviewed diff, commit, push, PR and merge |
| Reference baseline | `c43b8ba2a5e9e353e07c96d7da594810184c650c` |
| Technical status | Existing installation reported; compatibility not validated |

## Context and approval

The Product Owner clarified that the game is already installed and that a full Game Client build is not required. The five proposed decisions 0070–0074 were explicitly accepted with "ayo" (yes) in the project discussion on 2026-11-28. This approval changes the implementation scope, not the product objectives, and does not establish that an unmodified retail client supports all planned functions.

## Approved decisions

| ID | Policy | Consequence |
|---|---|---|
| GZH-DEC-0070 | Existing Game Client First | Use a lawful existing Zero Hour installation, target 1.04; verify actual version and integrity. Generals 1.08 is a candidate base-game reference. |
| GZH-DEC-0071 | Independent Multiplayer Server Development | Prioritize independent online services in the approved local development environment. Backend language, storage engine and protocol design remain open. |
| GZH-DEC-0072 | Full Game Engine Build Suspension | Suspend TASK 006 and full-engine dependency work, including Miles, Bink, DirectX/rendering, full-client compression and multimedia replacement work where needed only for the suspended build. |
| GZH-DEC-0073 | Minimum Necessary Client Integration | Assess existing client capabilities first. Any material client modification, adapter or protocol choice requires separate review and approval; do not assume unchanged-client compatibility. |
| GZH-DEC-0074 | Original Gameplay & Multimedia Preservation | Retain existing graphics, audio, video, simulation and offline modes. Validate Single Player, Skirmish, LAN and applicable replay/save compatibility before release. |

## Historical decision reconciliation

- DEC-0065, DEC-0068 and DEC-0069 remain approved: original EA/GameSpy first, compatible behavior and third-party research only.
- DEC-0066 is superseded as the primary full-client build baseline; the pinned EA source remains the primary research reference.
- DEC-0067 is deferred for the full game build. Independent reproducible builds remain required for newly developed GZH components.
- TASK 004 research remains preserved. TASK 005 remains open for evidence reconciliation and applicable integration feasibility; full-client-only work is suspended. TASK 006 is suspended, not completed or failed by this decision.
- All prior reports, scripts, diagnostic builds, SDK snapshots and original references remain intact. No previous PASS is broadened or invalidated. No OpenAL/FFmpeg adoption is approved.

## Product requirements and boundaries

All approved Charter requirements remain in force: native Multiplayer → Online, secure independent identity and persistent login, presence, social features, custom lobbies, original QuickMatch reference, Normal and Ranked matchmaking, all 12 armies, 1v1–4v4, competitive integrity, MMR, analytics, website, unified data, global environment, and validated connectivity. No mandatory VPN or external launcher. The existing-client approach may constrain new UI or telemetry capabilities; unresolved conflicts must return to Product Owner review, not silently reduce scope.

Use only lawful, verified game installations and authorized components. Do not use or distribute cracks, serial numbers, proprietary assets or SDKs without appropriate rights. No production deployment, security exception, or distribution is authorized.

## Next engineering increment

Existing Game Installation Audit: read-only inventory of installed game versions, executable metadata and SHA-256, relevant component presence and provenance. Compare to a trusted lawful reference before declaring integrity; version strings and hashes alone are not proof of authenticity. No binary changes or external service traffic in this increment.

After review, define the original Online service contract, assess minimum client integration and specify a local independent server proof of concept. Server and client compatibility, secure authentication, actual match completion, offline regression and product feature feasibility are separate acceptance gates. Use controlled local test installations and synthetic accounts. Do not connect to unrelated public services.

## Acceptance and change control

This record documents approval of scope only. Review the Git diff, commit and push on a dedicated branch, obtain PR approval, merge and verify synchronized main. No implementation PASS or successful native online session is claimed.
