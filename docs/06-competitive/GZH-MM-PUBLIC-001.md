# How matchmaking works — Generals Zero Hour Network

**Pre-release player guide | Draft v0.2.0 | 2026-11-29**

This guide describes the approved direction and proposed player experience, not a live service. The final published guide must be updated with the approved rating policy, eligibility implementation, confidence and rank thresholds, season dates, effective version and appeal/support link before Ranked opens. For technical details see [GZH-MM-001](GZH-MM-001.md).

## Normal Match

Normal Match is player-created Custom Match. Choose opponents and settings in the original lobby. Eligible verified Normal games contribute to independent private Glicko-2-based skill estimation; they never change official MMR. Normal statistics and match history are separate. Private skill rating is not published on profiles, match history, leaderboards, Discord or Plus. All core multiplayer is free.

## Ranked Match

Ranked is the competitive mode entered exclusively through QuickMatch. Your MMR (Matchmaking Rating) is a number estimating your skill. Your Military Rank is the corresponding military rank and medal, after calibration. They are two ways of describing the same competitive progression, not two separate points balances. Rank Confidence describes how certain the rating system is about your estimated level. Your confidence is not the chance that you will win the next game.

Ranked unlock requirements already approved for the project: 50 validated Normal PvP matches, 20 hours of valid playtime, verified email and phone, a supported client version, required anti-cheat, and no active restriction. All must be met. These checks are not live yet. Unlocking Ranked is not the same as completing calibration. The number of calibration matches and exact confidence threshold will be published when the policy is approved.

## How are opponents selected?

The goal is to find a fair match that is also playable over the network. The matchmaker is designed to consider skill estimates, uncertainty, connection quality, mode, requested format, game compatibility and waiting time. It is not designed to guarantee a 50% win rate for every player or to force wins and losses in a particular sequence. If a suitable match is not available, the search may broaden within reviewed limits or return without assigning a match. The final queue and team-balancing policy will be documented before launch. No mandatory geographic region selection is planned. Ranked QuickMatch supports 1v1–4v4. Normal Custom games are player-created; only eligible verified outcomes influence private Normal skill rating.

## Why do I gain different amounts of MMR?

Our approved direction is Glicko-2-based adaptive rating. It considers your skill estimate, uncertainty, opponents' estimated skill and the verified outcome. Beating a stronger opponent is typically more informative than beating a weaker one. If your skill estimate is uncertain, new evidence can change your rating more rapidly. Established ratings may move less; the exact amount is not a fixed reward for a win. Your teammates' and opponents' skill estimates matter in team matches; the team adaptation will be tested and documented before activation. We do not award official MMR for kills, APM, resource collection, replay detail or buying Plus. Inactivity may make the estimate less certain; it does not automatically mean you lost skill or points. The final inactivity policy will be published.

For illustration only, two players with equal MMR but different uncertainty can gain different amounts against the same opponent. No example value is a guaranteed reward. The technical specification includes reference equations and example calculations, with the parameters clearly marked as non-production.

## What happens if a game disconnects or the result is disputed?

Only eligible, trusted, validated outcomes are rated. A cancelled assignment is not a defeat. If a game is incomplete, mismatched or disputed, the result may be pending review. A disconnect does not by itself establish who won. The approved disconnect, surrender, abandon and integrity rules will determine classification. If an official result is corrected, related ratings and statistics may be recalculated with a recorded explanation. Players will have a way to request review; the exact procedure and support link remain to be established. We will not publish sensitive integrity evidence or personal account data.

## What will I see after a match?

The target Ranked match page includes the verified result or pending status, pre/post MMR, change where applicable, calibration status, rank changes, and a plain-language explanation with policy version. If rating is calculated in a batch period, a pending period is shown instead of inventing a per-match award. Normal pages show results and permitted statistics without revealing private skill rating or confidence. In both native lobby nickname tooltips and Persona, Normal statistics appear alongside separate Ranked MMR. Overall and Monthly Elo are removed. Separate statistics for both modes include army and map performance, match history, and more detailed data when available from verified results or permitted replays/telemetry. Missing data will be labelled unavailable, not zero.

## Does Plus make matchmaking easier?

No. Free access includes core Online play, competitive matchmaking and professional basic statistics. ZH Network Plus, conditional on legal/payment approval, is intended for extra retrospective analysis, such as personal reports, army mastery, benchmarking and build-order comparisons. It cannot change your rating, grant a higher rank, bypass eligibility, prioritize a queue, improve the connection by paid priority, or provide hidden opponent information during a game. Discord community participation is optional for gameplay.

## Where can I read the rules?

The published version of this guide will link to the active rating policy, rank thresholds, eligibility and result rules, release notes and review process. Policy versions and effective dates will be visible. Our architecture uses Glicko-2 research and Dota 2 as inspiration; it is not Valve's proprietary calculation. When parameters change, the guide must change with them. No live MMR or Ranked activation is claimed in this draft.
