# R26 — Encoded Chat / Peer fixture

Adds a localhost-only Chat stream encoding transport to the R25 service runtime.
Source contract: uploaded GameSpy SDK, `Chat/chatMain.c` (CRYPT),
`Chat/chatHandlers.c` (705 / secure-key handler), `Chat/chatCrypt.c` (stream
state), and `Chat/chatSocket.c` (encode/decode around the byte stream).
The original SDK C source and compiled probe are not included in this package.

Run from `src/server` with `python3 run_gzh_r26.py`. All listeners are loopback
only. Temporary database, synthetic title `gzh-lab`, public fixture-only key,
two synthetic users, separate directional cipher states. Legacy encoding is
not modern transport security. Fixture nickname registration is not real
account authentication. No retail title key, CD key, external credentials,
LOGIN or LOGINPREAUTH support. No client changes. No production deployment.
R25 and earlier files remain unchanged; R26 reuses the R19 Peer state and
R25 Master listener, R24 services and R17 backend. Statistics remains in-process.

Development tests: `python3 -m unittest -v test_chat_crypt_lab`.
Three tests passed locally: a 32-byte independent reference vector generated
from the supplied SDK C routines with a synthetic key, fragmented encrypted
room traffic across two clients, and rejection of nonfixture/plaintext/login
requests. Actual retail Zero Hour compatibility and full native authentication
remain unvalidated. SDK-related redistribution terms remain to be reviewed.
