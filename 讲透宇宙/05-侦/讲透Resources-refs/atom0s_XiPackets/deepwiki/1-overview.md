<!-- source: DeepWiki mcp.deepwiki.com · repo atom0s/XiPackets · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.github/FUNDING.yml](.github/FUNDING.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [repo/icon.png](repo/icon.png)
- [world/client/0x0073/README.md](world/client/0x0073/README.md)
- [world/client/0x0096/README.md](world/client/0x0096/README.md)
- [world/client/0x0102/README.md](world/client/0x0102/README.md)
- [world/client/0x010B/README.md](world/client/0x010B/README.md)
- [world/client/0x010E/README.md](world/client/0x010E/README.md)
- [world/client/0x011D/README.md](world/client/0x011D/README.md)
- [world/client/README.md](world/client/README.md)
- [world/server/0x00B4/README.md](world/server/0x00B4/README.md)
- [world/server/0x00CA/README.md](world/server/0x00CA/README.md)
- [world/server/0x011A/README.md](world/server/0x011A/README.md)
- [world/server/0x011B/README.md](world/server/0x011B/README.md)
- [world/server/0x011C/README.md](world/server/0x011C/README.md)
- [world/server/0x011E/README.md](world/server/0x011E/README.md)
- [world/server/README.md](world/server/README.md)

</details>



## Purpose and Scope

XiPackets is a clean-room reverse-engineered documentation repository for the network protocols used by various servers in the MMORPG **Final Fantasy XI** (FFXI) [README.md:6-18](). The repository details packet formats, command layouts, handler naming conventions, encryption/compression schemes, and state logic across the core server tiers: patch, lobby, world, and cache servers. 

Designed for developers, emulation researchers, and technical analysts, this documentation bridges raw binary network streams with recovered client/server code structures derived from debug symbols and binary analysis [CONTRIBUTING.md:57-64]().

Sources: [README.md:6-18](), [CONTRIBUTING.md:57-64]()

---

## Architecture and Protocol Layers

The FFXI networking model is partitioned into distinct server types handling different phases of client connectivity and gameplay. Packet definitions within the repository are structured by direction (`C -> S` for client-to-server, `S -> C` for server-to-client) and mapped to internal handler functions discovered in client binaries [world/server/README.md:14-16]().

```mermaid
graph TD
    Client["ClientBinary"] -->|PatchProtocol| PatchServer["PatchServer\n(0x0001-0x0008)"]
    Client -->|LobbyProtocol| LobbyServer["LobbyServer\n(Auth/Chr Select)"]
    Client -->|WorldProtocol| WorldServer["WorldServer\n(gcZoneRecvCallback)"]
    WorldServer --> Dispatch["pCommandRunTbl\n(Command Dispatch)"]
    Dispatch --> Handlers["Handlers\n(RecvLogIn, RecvPacketControl)"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: High-level architectural mapping of FFXI protocol entry points to code dispatch entities.*

Sources: [world/server/README.md:14-54]()

---

## Repository Organization

The repository layout separates documentation by protocol domain, server type, and opcode direction. Each opcode directory contains a standardized `README.md` outlining the struct layouts, field descriptions, and operational notes [world/server/README.md:14-16]().

```mermaid
graph TD
    Root[XiPackets] --> World[world/]
    World --> WServer[server/]
    World --> WClient[client/]
    WServer --> Op0005[0x0005/README.md]
    WServer --> Op000A[0x000A/README.md]
    WClient --> CClient000A[0x000A/README.md]
    Root --> Contrib[CONTRIBUTING.md]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Directory structure hierarchy mapping storage paths for server and client packet definitions.*

For detailed information regarding documentation structure, naming conventions, and opcode folder organization, see [Repository Layout and Documentation Conventions](#1.1).

Sources: [world/server/README.md:14-25](), [world/client/README.md:16-20]()

---

## Contributing and Legal Framework

All contributions to XiPackets must adhere strictly to clean-room engineering standards [CONTRIBUTING.md:43-46](). No proprietary, leaked, or confidential Square Enix source code or unpublished material may be referenced or included [CONTRIBUTING.md:43-49](). Contributors may utilize safe reference materials, such as publicly released FFXI beta editions containing debug symbols (function names, global pointers, and structure layouts) [CONTRIBUTING.md:57-64]().

For complete contribution workflows, code formatting standards (`.clang-format`), and legal notices regarding Square Enix trademarks, see [Contributing and Legal](#1.2).

Sources: [CONTRIBUTING.md:43-64](), [README.md:23-41]()

---

## Child Pages

- **[Repository Layout and Documentation Conventions](#1.1)** — Detailed breakdown of opcode directory layouts, README structure, bitfield/struct conventions, direction markers (`C->S`, `S->C`), and `(UnknownName)` placeholders.
- **[Contributing and Legal](#1.2)** — Guidelines for submitting issues/pull requests, clean-room compliance rules, safe reference symbols, and licensing terms.

Sources: [CONTRIBUTING.md:1-118](), [README.md:1-41]()

---

