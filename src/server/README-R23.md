# R23 — GameSpy statistics decoded read codec (development only)

Source basis: supplied SDK `src/GameSpy/gstats/gstats.c` (`GetPersistDataValuesModifiedA`, `ProcessGetData`) and `gpersist.h` (`persisttype_t`, `GetPersistDataValues[Modified]`). Independent Python implementation; SDK code not redistributed.

- Parses a bounded, complete decoded `getpd` request, correlates `pid` and `lid` in `getpdr`, and emits a byte-length-delimited response.
- Uses R16 `StatisticsView` and an already authenticated R17 session supplied separately by a trusted in-process caller. Only the caller's private read-only index zero is supported. Invalid identity, unknown keys and unsupported data types return failure.
- Returns four GZH-specific development counters, not the original Zero Hour persistent-data schema. No MMR or official statistics are returned. Match claims remain unverified. No write or rating-update operation is implemented.
- Modification-time requests are unsupported (nonzero `mod` fails); response `mod=0` is a fixture convention. Data includes a terminating NUL in its byte length.
- No TCP listener, legacy authentication, encryption, native game login, snapshot upload, or real-client compatibility. Do not expose the decoded codec as a native statistics service.

Tests: `python3 -m unittest -v test_statistics_wire_lab` in `src/server` with R1–R22 present. Uses temporary local database and existing R17 runtime; no external networking.
