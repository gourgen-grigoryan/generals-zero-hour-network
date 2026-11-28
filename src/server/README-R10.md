# GZH Server R10 — Community API (development)

Requires R1–R9. Run `python3 community.py` from the server directory. Default HTTP address: 127.0.0.1:18089. Uses the existing account SQLite database; adds a friendships table. The R9 integrity restrictions remain active. The R10 server inherits R3–R9 HTTP APIs; R1 and the isolated R2 GP lab remain separate.

- `GET /v1/profiles/{profile_id}`: nickname and profile ID; no private identity, Normal MMR, or unvalidated public rankings.
- `GET /v1/community/friends`: bearer-authenticated relationships; presence visible to accepted friends only, based on active sessions.
- `POST /v1/community/friends`: bearer-authenticated JSON with `profile_id` and `action` (`request`, `accept`, `remove`). Recipient acceptance required.
- `GET /v1/statistics/me`: inherited private development statistics.

Traceability: Charter community, competitive, analytics and website requirements; DEC-0070–0074. Friendship behavior is a proposed development policy, not an approved final social specification. No native GameSpy friend wire protocol, website frontend, production privacy/moderation or authoritative result validation is implemented. Public statistics/ranks deliberately unavailable until verified results are supported. No public internet deployment.
