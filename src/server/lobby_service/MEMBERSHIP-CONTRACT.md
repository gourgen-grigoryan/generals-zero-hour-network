# TASK-031.17P.04A — Authenticated room membership

Product Owner approved Variant C (2026-12-04). Baseline:
`9efc044a317c33c050f8f39b1e5ce6d390924c42`.

`GET /v1/rooms/membership` requires the existing Identity bearer token.
No request body, query parameters or caller-supplied actor ID. The existing
handler authenticates every request and derives the player UUID. HTTP 200
returns exactly `{"room_id": null}` or `{"room_id": "<room UUID>"}`. The
response is JSON and uses the existing `Cache-Control: no-store` header.
Existing 401 invalid_session, 503 identity_unavailable/database_unavailable,
and 500 internal_error semantics remain. Errors never mean no membership.

The route reuses membership(cur,pid) in the existing transaction, after
presence maintenance, matchmaking maintenance and unified lifecycle
maintenance. Existing advisory lock and 120-second presence lease are
preserved. It does not intentionally create, join or leave a room or emit
a direct membership event; existing maintenance can reap expired membership,
transfer hosts, close rooms and emit events. This is not a side-effect-free
transaction. No new SQL migration or permissions requested.

The response is a point-in-time observation, not a reservation or proof of
match readiness, and not proof of the outcome of a specific timed-out
mutation. Another session or presence expiry can change it. Do not retry
mutations automatically after an ambiguous outcome. Reconcile only after
pending work has drained and an authenticated session is valid. Unknown or
failed reconciliation must keep mutation controls disabled. No automatic
leave. The current Native SDK and UI remain unchanged in this increment.

Validation: isolated Python handler/dispatch/SQL-selection fixture; mocks
for external identity, transaction and maintenance. No real PostgreSQL,
Identity API or live HTTP service exercised by this suite. A separately
approved integrated development validation is needed before runtime acceptance.

Run: `python -B test_membership_contract.py service.py` from this directory.
