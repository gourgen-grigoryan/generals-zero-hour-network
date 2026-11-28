# GZH Alpha 1 — Online Bootstrap service

Standalone read-only HTTP metadata service for an explicitly configured development build. It is not an EA service, account service, or patch distributor. It listens on loopback only. The existing R26 runtime and database are unchanged.

## Source traceability

EA Original, `GeneralsMD/Code/GameEngine/Source/GameNetwork/GameSpy/MainMenuUtils.cpp`: `StartPatchCheck`, `reallyStartPatchCheck`, `gamePatchCheckCallback`, `configCallback`, `configHeadCallback`, `motdCallback`. The config body must have at least 100 bytes. `WWVegas/WWDownload/urlBuilder.cpp` defines the version, map, config and MOTD paths using `BaseURL`, `Language`, `Version`, `MapPackVersion`. `GSConfig.cpp` defines the configuration sections and defaults used here. Implementation is independently written Python.

## Start

`python3 bootstrap.py --version <supported registry version> --map-version <supported registry map version> --language <registry language>`

Use identifiers from a lawfully installed, approved reference build. These are registry identifiers, not a claimed binary-integrity check. The service rejects unknown resource paths and does not distribute patches or accept credentials. It does not change Windows registry, DNS, hosts, or executables. No retail login is enabled. The original game's fixed initial DNS lookup is a separate unresolved client integration issue. Do not point unrelated software at this development service.
