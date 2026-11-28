# Decision Reconciliation — Charter Review

| Field | Value |
|---|---|
| Document ID | GZH-DEC-RECON-001 |
| Version | 1.1.0 |
| Date | 2026-11-26 |
| Status | Product Owner approved — repository integration pending; companion to canonical Decision Register |
| Companion | GZH-CHARTER-001 |

The original IDs 0001–0009 below were checked against the local Decision Register transcript supplied by the Product Owner. The Product Owner explicitly approved the v0.2.0 Charter, this reconciliation, its interpretation of the earlier short acknowledgments, and the proposed repository structure on 2026-11-26. The table retains the historical review statuses and qualifications; the canonical register records their controlled dispositions. Live remote freshness, ID availability, private visibility and PR #1 evidence remain mandatory preconditions to applying the updated register. Approval refers to product direction or policy, not implementation or technical verification. No repository update has been executed by preparing this package.

## 0. Repository evidence

Source: Product Owner PowerShell transcript supplied during final Charter review, 2026-11-26.

- Branch: `main`; clean working tree; local tracking ref `origin/main` agrees at `0acd35d`.
- History: `0acd35d`, `956f8cb`, `84f6bfb`, `d1821c7`; eight tracked files.
- Decision Register: `docs/21-decisions/README.md`, version 0.1.0; IDs 0001–0007 APPROVED, 0008–0009 PROPOSED.
- `AGENTS.md` and `docs/00-governance/README.md` preserve Product Owner approval, atomic commits, push verification and decision history.
- No Charter or new decision records are tracked.
- This evidence is local; no live remote fetch, repository privacy check or remote mutation was performed during reconciliation. Before any write, verify remote identity, freshness, branch availability and current repository state.

## 1. Reconciliation ledger

All numeric IDs in this table have prefix `GZH-DEC-`.

| ID | Decision / disposition | Review status |
|---|---|---|
| 0001 | Quality is the primary product differentiator | Existing APPROVED |
| 0002 | Enterprise-grade project documentation | Existing APPROVED |
| 0003 | Mandatory commit, push and verification | Existing APPROVED |
| 0004 | Preserve rejected, removed and deferred decisions | Existing APPROVED |
| 0005 | GitHub owner is gourgen-grigoryan | Existing APPROVED |
| 0006 | Canonical Windows workspace under the user's Documents directory | Existing APPROVED |
| 0007 | Local-first development without unnecessary hosting expenses | Existing APPROVED |
| 0008 | Windows and Hyper-V development architecture | Existing PROPOSED; ADR required |
| 0009 | Private GitHub repository | Existing PROPOSED; proposed transition to APPROVED after verifying private repository visibility and prior authorization; preserve previous status |
| 0010 | Preserve PR history with merge commits | Approved direction per prior discussion; local merge commit 0acd35d supports workflow; PR approval evidence to be checked before canonical entry |
| 0011 | Professional Native QuickMatch | Approved product intent |
| 0012 | Official Discord community | Approved product intent |
| 0013 | Proprietary Discord bot | PROPOSED |
| 0014 | Discord account linking | PROPOSED |
| 0015 | Discord optional, not a gameplay dependency | Required product constraint; confirm individual ID |
| 0016 | Shared Normal/Ranked queue integration for QuickMatch | PROPOSED; alternatives open |
| 0017 | Preserve native Online integration | Approved product intent |
| 0018 | Web-style mockup as the actual Native QuickMatch design | NOT ACCEPTED; preserve rejected concept; confirm disposition wording |
| 0019 | Original 2003 EA/GameSpy QuickMatch behavioral reference | Approved product intent; historical evidence pending |
| 0020 | Mandatory evidence-based feasibility validation | APPROVED |
| 0021 | Independent Hybrid Authentication with Persistent Automatic Login | APPROVED direction |
| 0022 | Original Game Modes Preservation & Mandatory Regression Testing | APPROVED |
| 0023 | Unified Data Architecture, Entity Identification & Cross-System Synchronization | APPROVED requirement; consolidate with 0024 without erasing history |
| 0024 | Flexible, Extensible and Synchronized Database Architecture | APPROVED |
| 0025 | Free Online Multiplayer access | APPROVED |
| 0026 | Community Donations as primary funding | APPROVED, legal/payment gate applies |
| 0027 | No Pay-to-Win and no paid priorities | APPROVED |
| 0028 | EUR 350 preliminary monthly Production budget | APPROVED planning baseline |
| 0029 | Public financial transparency | APPROVED |
| 0030 | Unified Financial Database Integration | APPROVED |
| 0031 | ZH Network Plus only after legal review | APPROVED conditional policy; not authorization to sell |
| 0032 | Three months of operating reserve target | APPROVED target |
| 0033 | Mandatory Legal & Payment Provider Validation | APPROVED |
| 0034 | Mandatory Enterprise Risk Management | Accepted direction; short acknowledgment |
| 0035 | Centralized Master Risk Register | Accepted direction; short acknowledgment |
| 0036 | 5×5 Risk Assessment Methodology | Accepted direction; short acknowledgment |
| 0037 | Risk Mitigation Before Critical Implementation | Accepted direction; short acknowledgment |
| 0038 | Mandatory Risk Ownership & Traceability | Accepted direction; short acknowledgment |
| 0039 | Business Continuity & Disaster Recovery | Accepted direction; short acknowledgment |
| 0040 | Continuous Risk Reassessment | Accepted direction; short acknowledgment |
| 0041 | Unacceptable Critical Risks Block Production Release | Accepted direction; short acknowledgment |
| 0042 | Enterprise Project Organization & Professional Roles | APPROVED |
| 0043 | Product Owner Final Decision Authority | APPROVED |
| 0044 | Explicit Roles & Responsibilities | APPROVED |
| 0045 | Mandatory Engineering Workflow | APPROVED |
| 0046 | Mandatory Definition of Done | APPROVED |
| 0047 | Full Requirements Traceability | APPROVED |
| 0048 | Mandatory Change Control | APPROVED |
| 0049 | Evidence-Based Acceptance & Verification | APPROVED |
| 0050 | Mandatory Multi-Level Acceptance Process | Accepted direction; latest short acknowledgment |
| 0051 | System-Specific Acceptance Criteria | Accepted direction; latest short acknowledgment |
| 0052 | Measurable Quality Objectives | Accepted direction; exact targets remain proposed |
| 0053 | Mandatory Database & Cross-System Validation | Accepted direction; latest short acknowledgment |
| 0054 | Comprehensive Testing Strategy | Accepted direction; latest short acknowledgment |
| 0055 | Mandatory Test Evidence & Traceability | Accepted direction; latest short acknowledgment |
| 0056 | Mandatory Production Release Gates | Accepted direction; latest short acknowledgment |
| 0057 | Product Owner Final Acceptance | Accepted direction; latest short acknowledgment |
| 0058 | Evidence-Based Project Success Evaluation | Accepted direction; latest short acknowledgment |

## 2. Historical dispositions to preserve

These entries need their own controlled decision records or links to existing decisions, after checking live ID availability. Do not silently assign new IDs to them before reconciliation.

| Item | Disposition / rationale |
|---|---|
| C:/Projects/Generals Zero Hour Network | Superseded by canonical Documents workspace; already recorded in initialization register. |
| Mandatory Wintun/VPN-based product | Superseded by Native Online direction; preserve prior prototype separately. |
| Global eight-player limit | Rejected; eight-player limit is per ordinary match, not whole service. |
| Manual region selection and server IP input | Excluded from normal player experience. |
| RP and redundant ranked-rating terminology | Removed; use MMR and clear mode context. |
| Lightweight-only anti-cheat | Superseded by defense-in-depth enterprise security objective; no guarantee of perfect detection. |
| Web-style interface as native QuickMatch | Not accepted; use original native behavior as reference. |
| ASCII separator lines and generated replacement rank art | Not accepted for native welcome design. |
| Final visual mockups | Deferred until native implementation feasibility can be tested. |
| Variant A, entirely native credentials | Not selected; Variant C selected. |
| Variant B, mandatory external identity providers | Not selected; independent authentication required. |
| Variant D, multi-provider identity | Not selected as baseline; optional integrations remain candidates. |
| Paid gameplay/priority/security/network advantage | Rejected. |
| Immediate commercial Plus or sponsorship launch | Deferred subject to legal, payment and technical approval. |
| Paid hosting during local development | Excluded absent an approved demonstrated need. |
| Forced early database/technology selection | Deferred to architecture and feasibility gates. |

## 3. Open decisions and validation obligations

| Area | Open issue / required evidence |
|---|---|
| Historical QuickMatch | Original manual and source verification; behavior versus internal algorithm; distinction between Generals and Zero Hour. |
| Queue architecture | Shared or separate queue design; population simulation and mode rules. |
| Military ranks | Exact historical names, graphics and lawful asset use; final MMR-to-rank mapping. |
| Rating | Algorithm, calibration, confidence, per-format pools, seasons and correction policy. |
| Match integrity | Authoritative validation under actual game networking constraints. |
| Anti-cheat | Threat model, map-information exposure, detection and enforcement design, false positives, privacy and independent review. |
| Data architecture | Database engine, identifier types and scope, schema, migration policy, synchronization SLAs, retention, recovery. |
| Identity | Provider/software, token handling, session policy, recovery, optional external sign-in and linking. |
| Phone verification | SMS provider, cost, abuse safeguards, recovery, uniqueness and privacy. |
| Installer | Actual Steam/EA support, isolation, original file preservation, updates, signing and rollback. |
| GUI | Native layout and typography capabilities, fixed links and original assets; actual client build/PoC. |
| Analytics | Replay capture/parser and telemetry feasibility; available fields and statistical definitions. |
| Web/Discord | Navigation, design, accessibility, bot/roles and optional linking. |
| Infrastructure | Host suitability, VM ADR, build dependencies, topology, relay location, capacity, recovery and deployment. |
| Financial/legal | Current EA policy, GPL obligations, trademark/assets, Armenia-specific payment/tax/privacy, provider terms and actual costs. |
| Quality | Exact numerical service objectives, workloads and acceptance methods. |
| Governance | Canonical IDs, detailed role assignments, risk thresholds and documentation standard. |

## 4. Conflicts resolved at draft level

- The logical 15-system breakdown and separate data acceptance domain are compatible: data architecture is cross-cutting, not a requirement for a sixteenth microservice.
- Preserve historical QuickMatch behavior without assuming its queue is necessarily distinct from Normal/Ranked or that its original algorithm has been recovered.
- Original military rank art preservation is distinct from the modern MMR progression design; historical rank points are not authorization to introduce RP.
- A unified data platform means authoritative ownership and consistent contracts, not a requirement that every subsystem connect directly to one physical database.
- Persistent login means no routine repeated authentication while a secure session can be restored, not an eternal or irrevocable session.
- Product approval is distinct from feasibility, implementation, test pass, legal clearance and release approval.
- Historical records are preserved subject to documented legal/privacy retention and correction requirements.
- Approved funding and reserve targets are not purchases or spending authorization.

## 5. Repository reconciliation and acceptance procedure

1. Verify the canonical workspace, current branch, clean status, remote identity and current `main` revision using a fresh fetch; supplied local baseline is reconciled, live verification pending.
2. The supplied contents of `docs/21-decisions/README.md`, `AGENTS.md` and the governance baseline have been compared with this draft. Recheck after fetch; resolve any new conflicts before assigning or modifying IDs.
3. Completed: Product Owner approved the v0.2.0 Charter and reconciliation, including the interpretation of short acknowledgments. Preserve unresolved technical questions.
4. On explicit approval, establish the approved branch and save the accepted Charter plus decision records using the repository's existing document conventions. Retain history; no blind replacement of the register.
5. Validate links, IDs, version, document status, encoding and diff; commit and push; verify remote revision. Obtain PR review and explicit merge approval, merge without history rewriting, synchronize main and verify the final checkpoint.

The proposed Charter path is `docs/00-governance/GZH-CHARTER-001.md`. The Product Owner approved this placement in the v0.2.0 review. Verify repository freshness before applying it. No branch, commit, push, PR or merge has been executed by creating these review artifacts.

## 6. Revision history

| Version | Date | Description |
|---|---|---|
| 0.1.0 | 2026-11-26 | Initial discussion reconciliation |
| 0.2.0 | 2026-11-26 | Reconciled with supplied repository transcript |
| 1.0.0 | 2026-11-26 | Explicit Product Owner approval recorded; historical ledger retained; Git integration pending |
| 1.1.0 | 2026-11-29 | Dual-Track approval recorded; historical entries retained |

## 7. Subsequent decision reconciliation

Historical 0016 was a proposal; current canonical disposition is SUPERSEDED under GZH-DEC-0075–0081. QuickMatch is Ranked only; Custom Match is Normal. Glicko-2 direction, dynamic calibration, confidence and independent statistics approved; team formula, rating periods, pooling, thresholds and eligibility details beyond existing rules remain open. Native tooltip and Persona show permitted Normal statistics plus separate Ranked MMR, no Elo. See current register and [GZH-MM-001](../06-competitive/GZH-MM-001.md).
