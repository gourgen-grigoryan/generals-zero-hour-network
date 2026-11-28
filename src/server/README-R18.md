# R18 — GameSpy Chat plaintext wire subset (local fixture)

Source reference: user-provided `GZH-GameSpy-SDK-Source.zip`, archive Git ID `d1deb2d1a951cf77933dda040b8d311cc09815a7`. Independently authored Python implementation; no SDK source copied into the package.

- `src/GameSpy/Chat/chatMain.c` lines 249–268: NICK/USER; 1463, 1502, 1536, 1632, 1760, 2141: JOIN/PART/PRIVMSG/TOPIC/MODE/NAMES.
- `src/GameSpy/Chat/chatHandlers.c` lines 43–59, 1698, 1763–1848: response numerics, PING/PONG and JOIN handling.
- `chatMain.c` lines 271–306, 502–525: distinct legacy authentication and secure-connection paths. These are not implemented.

`chat_wire_lab.py` provides a bounded, loopback-only TCP listener for CRLF-delimited ASCII messages. It uses the R17 runtime's existing PeerLobby/room chat operations, with two synthetic identities and a temporary SQLite database. It does not attach to the persistent R17 database or expose the R17 HTTP listener. Supported commands: NICK, USER, JOIN, PART, NAMES, read-only MODE/TOPIC, channel PRIVMSG, PING/PONG, QUIT. The only channel is `#gzh-lab`. No real credentials are required, recorded or accepted; legacy authentication/encryption commands terminate the connection. Nick selection is fixture assignment, not authentication. No public deployment, DNS changes or game binary modifications.

Run from `src/server` with R1–R17 already present:

```
python3 chat_wire_lab.py
```

Default local port: TCP 18091. Stop with Ctrl+C. Optional internal test: `python3 -m unittest -v test_chat_wire_lab`.

Four tests passed in the authoring environment: frame parsing, shared chat state and two-client message delivery, duplicate/non-member handling, and rejection of legacy authentication. Synthetic socket clients were used, not an actual GameSpy SDK or Zero Hour client. Native GameSpy compatibility, encrypted Chat, GP-to-Chat session binding, staging channels, Peer keys, QR2, NAT and statistics remain unvalidated or unimplemented. No production readiness or native game login claimed. Python remains a development choice, not an approved production stack.
