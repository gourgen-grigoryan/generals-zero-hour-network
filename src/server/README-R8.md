# R8 — Development results and rating foundation

Run `python3 results.py` from `src/server` for the integrated R3–R8 loopback HTTP service. Uses the existing SQLite schema and R7 transport. R1 and the isolated R2 GP lab remain separate.

- Captures a match roster on start; stores match ID, map, queue mode, and pending result in SQLite.
- Internal development fixture finalization is atomic and idempotent. No player-facing result-write endpoint. Evidence references are not verified by this module; no real matches are adjudicated yet. Do not use live competitive databases for fixture finalization.
- Separate provisional Normal/Ranked Elo team calculations (K=32) and per-match rating events. Custom matches never change MMR. Custom results are unclassified because R5 does not guarantee team assignment.
- Authenticated `GET /v1/statistics/me` returns mode summaries and up to 100 history entries, without exposing hidden Normal MMR. This is lab data, not authoritative statistics. Lab finalization never increases validated eligibility or calibration counts.
- Historical military rank names are catalogued, but rank thresholds, medals, calibration and final rating rules remain pending approval.

Source references: EA Original `GeneralsMD/Code/GameEngine/Include/GameNetwork/RankPointValue.h` (rank vocabulary), `GZH-CHARTER-001.md` competitive progression, statistics and data architecture sections (independent ratings, validated results, transactional rating events). No claim of GameSpy statistics wire compatibility.
