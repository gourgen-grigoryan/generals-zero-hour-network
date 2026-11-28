# R14 — EA QR2-inspired game browser (local development)

Extends R13's shared room state. Reference: EA Original `GeneralsMD/Code/GameEngine/Source/GameNetwork/GameSpy/Thread/PeerThread.cpp`, server key callback (lines 790–842) and key enumeration (958–974). The original callback supplies host name, map, game version, executable/INI CRC, password and player counts. This adapter exposes only known local values; game version and CRCs are null and compatibility is unverified. Maps may be null until the underlying room selects one. No fabricated game or CRC values.

Run from `src/server`: `python3 browser_runtime_lab.py`. Authenticated local JSON endpoint `POST /v1/lab/browser` supports `list` (limit, offset, open_slots_only) and `details` (room_id). Lists custom staging rooms only, with live player counts; no duplicate registry. Pagination is a live view, not a stable snapshot between calls. R13 and the existing local HTTP APIs remain available. No public listener, native QR2 packet endpoint, external service routing, or retail client compatibility. Temporary fixture database only. Native integration is still pending. No prior files changed.

Focused test: `python3 -m unittest -v test_browser_runtime_lab`.
