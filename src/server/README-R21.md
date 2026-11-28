# R21 — GameSpy ServerBrowser list codec (offline fixture)

Source basis: GameSpy SDK `serverbrowsing/sb_serverlist.c` (`SBServerListConnectAndQuery`, `ProcessMainListData`, `IncomingListParseServer`, `ParseServer`), `sb_internal.h`, and `sb_serverbrowsing.c` (`ServerBrowserBeginUpdate2`). Independent Python implementation; SDK source not redistributed.

- Parses the length-prefixed v1/encoding3 list request subset, including field names and optional result limit.
- Builds the **post-decryption list body**, including fixed header, key definitions, zero popular strings, selected staging-room record, and end marker.
- Uses the existing R19 room and R20 loopback query endpoint; live player counts and host departure automatically affect the list. No external registration or untrusted endpoint discovery.
- Only the synthetic `gzh-lab` game identifier, empty filter and four selected keys are accepted. The single staging fixture and one query endpoint are intentional scope restrictions.
- This is an in-process codec, not a runnable Master Server, not a native GameSpy client connection. The encrypted response envelope, master heartbeat/registration, push updates, production identity and multi-room query routing remain pending. Never expose the plaintext body as a native response.

Development tests: `python3 -m unittest -v test_master_list_lab` from `src/server` with R1–R20 present. No external network required.
