# Page: Overview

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

# Page: Repository Layout and Documentation Conventions

# Repository Layout and Documentation Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.github/FUNDING.yml](.github/FUNDING.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [patch/Reversing.md](patch/Reversing.md)
- [repo/icon.png](repo/icon.png)
- [world/server/0x0028/Reversing.md](world/server/0x0028/Reversing.md)
- [world/server/0x0057/README.md](world/server/0x0057/README.md)
- [world/server/0x0063/README.md](world/server/0x0063/README.md)

</details>



## Purpose and Scope

This document defines the structural conventions, documentation layout, naming rules, and data representation formats used throughout the `XiPackets` repository. Clean-room reverse-engineering notes, packet layouts, binary structures, and handler associations follow strict organizational patterns to maintain readability and direct traceability to compiled client and server binaries (`app.dll`, `polcore.dll`, and client executables) [patch/Reversing.md:1-11] [CONTRIBUTING.md:43-64].

Sources: [patch/Reversing.md:1-11](), [CONTRIBUTING.md:43-64]()

---

## Directory Layout and Per-Opcode File Structure

The repository organizes network protocol documentation hierarchically by server subsystem (patch, lobby, world, cache) and subsequently by opcode value or functional category [README.md:10-17]. For world server packets, individual opcodes are segregated into dedicated hexadecimal folders under `world/server/` or `world/client/`.

Each opcode folder typically contains two core files:
1. `README.md`: Documents the human-readable description, opcode identifier, direction, size, client handler function, and complete C/C++ structural layout [world/server/0x0057/README.md:1-31].
2. `Reversing.md`: Details low-level unpacking mechanics, bit-packing algorithms, assembly patterns, or hardware/platform tags discovered during reverse-engineering analysis [patch/Reversing.md:12-25] [world/server/0x0028/Reversing.md:1-16].

```mermaid
graph TD
    Root["XiPackets Root"] --> World["world/"]
    World --> Server["server/"]
    Server --> Op0028["0x0028/"]
    Server --> Op0057["0x0057/"]
    Op0028 --> Readme28["README.md"]
    Op0028 --> Rev28["Reversing.md"]
    Op0057 --> Readme57["README.md"]
    
    subclass Op0028 codeNode
    subclass Op0057 codeNode
```
*Figure 1: Directory hierarchy bridging repository paths to opcode documentation entities.*

Sources: [README.md:10-17](), [world/server/0x0057/README.md:1-31](), [world/server/0x0028/Reversing.md:1-16]()

---

## Direction Markers and Handler Conventions

Packet definitions explicitly indicate communication direction using standardized directional markers:
* `C -> S`: Client-to-Server packets (typically prefixed with `GP_CLI_COMMAND_*` in legacy symbols) [patch/Reversing.md:70-79].
* `S -> C`: Server-to-Client packets (typically prefixed with `GP_SERV_COMMAND_*` or equivalent opcode definitions) [world/server/0x0028/Reversing.md:1-8].

Client handler functions refer to the specific subroutine inside the client binary responsible for parsing and dispatching the incoming or outgoing payload. For example, opcode `0x0028` maps to `RecvBattleCalc2`, and opcode `0x0057` maps to `RecvWeather` [world/server/0x0028/Reversing.md:1-8] [world/server/0x0057/README.md:1-10].

```mermaid
graph LR
    Client["FFXI Client Binary"] -->|"dispatches via"| Handler["RecvWeather"]
    Handler -->|"parses"| Struct["GP_SERV_WEATHER"]
    Server["World Server"] -->|"sends 0x0057 S->C"| Client
```
*Figure 2: Data flow and execution path bridging protocol direction markers to client handler symbols (`RecvWeather`).*

Sources: [patch/Reversing.md:70-79](), [world/server/0x0028/Reversing.md:1-8](), [world/server/0x0057/README.md:1-10]()

---

## Placeholders and Unknown Identifiers

When an opcode, command name, or client handler has not yet been recovered from debug symbols or binary analysis, standardized placeholder tokens are used to prevent ambiguity:
* `(Unknown)`: Applied to unverified command names or opcode descriptions [world/server/0x0063/README.md:1-10].
* `(Unknown)` or `(UnknownName)`: Applied to unmapped client handler routines or unlabelled structure fields.

New contributions must mark unverified fields explicitly as unknown rather than guessing identifiers, adhering to the repository's clean-room documentation standards [CONTRIBUTING.md:109-110].

Sources: [CONTRIBUTING.md:109-110](), [world/server/0x0063/README.md:1-10]()

---

## Struct, Bitfield, and Alignment Representation

Because Final Fantasy XI network protocols rely heavily on network bandwidth optimization from the dial-up era, packets frequently utilize unaligned data and bit packing [world/server/0x0028/Reversing.md:17-84]. 

Documentation represents packet layouts using C/C++ structure definitions augmented with bitfield specifiers [world/server/0x0057/README.md:19-31]:
* Standard World Server headers are consistently defined as a 16-bit bitfield composite containing a 9-bit opcode `id`, a 7-bit packet `size`, followed by a 16-bit `sync` field [world/server/0x0057/README.md:21-25]:
  ```cpp
  struct GP_SERV_WEATHER
  {
      uint16_t    id: 9;
      uint16_t    size: 7;
      uint16_t    sync;
      // Payload fields follow...
  };
  ```
* Complex packets requiring unaligned bit packing (such as `GP_SERV_COMMAND_BATTLE2`) document manual bit-extraction logic and unpacking structures in their corresponding `Reversing.md` files [world/server/0x0028/Reversing.md:11-16].

Sources: [world/server/0x0028/Reversing.md:11-84](), [world/server/0x0057/README.md:19-31]()

---

# Page: Contributing and Legal

# Contributing and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.github/FUNDING.yml](.github/FUNDING.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [repo/icon.png](repo/icon.png)

</details>



## Purpose and Scope
This page outlines the core contribution guidelines, legal parameters, clean-room reverse-engineering rules, licensing terms (AGPL v3.0), and code formatting standards (`.clang-format`) enforced across the `XiPackets` codebase. Adherence to these guidelines ensures that all documentation remains legally safe, clean-room compliant, and structurally consistent.

Sources: `[CONTRIBUTING.md:1-118]`, `[README.md:19-42]`, `[.clang-format:1-118]`

---

## Legal Framework and Clean-Room Requirements
The `XiPackets` repository is maintained strictly for educational and research purposes `[README.md:25-25]`, `[CONTRIBUTING.md:33-33]`. Contributors and maintainers disclaim ownership of any copyrighted content associated with *Final Fantasy XI* or its related services `[README.md:27-27]`, `[CONTRIBUTING.md:35-35]`.

```
(c) 2002-2025 SQUARE ENIX CO., LTD. All Rights Reserved. Title Design by Yoshitaka Amano.
FINAL FANTASY, TETRA MASTER and VANA'DIEL are registered trademarks of Square Enix Co., Ltd. SQUARE ENIX,
PLAYONLINE and the PlayOnline logo are trademarks of Square Enix Co., Ltd.
```
`[README.md:30-33]`, `[CONTRIBUTING.md:37-41]`

### Clean-Room Mandate
All reverse-engineering efforts performed within this project must adhere to strict **clean-room** standards `[README.md:35-35]`, `[CONTRIBUTING.md:43-43]`. 
* Contributors must never have been employed by Square Enix in any capacity relevant to leaked code `[README.md:37-37]`, `[CONTRIBUTING.md:47-47]`.
* Contributors must not possess, reference, or utilize leaked source code, proprietary internal documents, or unpublished material `[README.md:38-40]`, `[CONTRIBUTING.md:48-50]`.

### Safe Reference Material
While leaked materials are strictly prohibited, certain official public or semi-public releases are considered safe for reference `[CONTRIBUTING.md:53-67]`:
* **Beta Client Debug Symbols**: Early beta editions of *Final Fantasy XI* containing retained debug information (function names, global pointer names, structure layouts) are legally safe and encouraged for reference `[CONTRIBUTING.md:57-64]`.
* **Black-box Analysis**: Dynamic analysis via debuggers, disassemblers, and hex editors (`Ghidra`, `IDA Pro`, `Cheat Engine`, `010 Editor`) is the primary vehicle for discovery `[CONTRIBUTING.md:78-83]`.

```mermaid
graph TD
    sub5["Safe Reference Material"] --> beta["BetaEditionsWithDebugSymbols"]
    sub5 --> blackbox["BlackBoxAnalysisTools"]
    beta --> symbols["FunctionNamesAndStructures"]
    blackbox --> memory["MemoryAnalysisGhidraIDA"]
    symbols --> repo["XiPacketsDocumentation"]
    memory --> repo
    
    sub_illegal["Prohibited Material"] --> leaks["LeakedSourceCode"]
    sub_illegal --> internal["ProprietarySEDocs"]
    leaks -.->|Blocked| repo
    internal -.->|Blocked| repo
```
*Sources: `[README.md:35-41]`, `[CONTRIBUTING.md:43-69]`*

---

## Licensing Terms (AGPL v3.0)
`XiPackets` is released under the **GNU Affero General Public License v3.0 (AGPL v3.0)** `[CONTRIBUTING.md:27-27]`, `[LICENSE.md:1-3]`. 
* The repository exists for community benefit and open documentation `[CONTRIBUTING.md:29-29]`.
* It is explicitly not licensed for commercial monetization, proprietary closed-source tools, or profit-driven private server distribution `[CONTRIBUTING.md:29-29]`.
* The copyleft terms of the AGPL ensure that any modifications or derived network server tooling maintain open availability of source code to network users `[LICENSE.md:13-52]`.

Sources: `[CONTRIBUTING.md:25-30]`, `[LICENSE.md:1-661]`

---

## Contribution Guidelines and Pull Request Workflow
Contributors submitting issues or pull requests must observe clear formatting and verification workflows `[CONTRIBUTING.md:96-110]`:
1. **Search Existing Records**: Review open and closed issues/PRs prior to submission `[CONTRIBUTING.md:99-101]`.
2. **Descriptive Naming**: Use clear, concise titles detailing the exact subsystem, opcode, or documentation scope `[CONTRIBUTING.md:102-103]`.
3. **No Speculative Guessing**: Documented fields must be verified via memory inspection or safe beta symbols. Unknown or unverified fields must be marked with descriptive placeholders like `(UnknownName)` rather than guessed values `[CONTRIBUTING.md:109-110]`.

Sources: `[CONTRIBUTING.md:96-110]`

---

## Code Styling and `.clang-format` Integration
Pseudo-code blocks and structure definitions must comply with the repository's C/C++ style parameters defined in `.clang-format` `[CONTRIBUTING.md:90-95]`.

Key formatting rules enforced by `.clang-format` include:
* **Indentation**: 4 spaces, with `UseTab: Never` `[.clang-format:75-117]`.
* **Brace Wrapping**: Custom placement enforcing braces on new lines for classes, structs, functions, and control statements (`BreakBeforeBraces: Custom`) `[.clang-format:23-41]`.
* **Pointer Alignment**: Left-aligned pointer symbols (`PointerAlignment: Left`) `[.clang-format:96-96]`.
* **Assignment Alignment**: Consecutive assignments are aligned (`AlignConsecutiveAssignments: true`) `[.clang-format:6-6]`.

```mermaid
graph TD
    contributorInput["ContributorCodeSubmission"] --> clangFormatCheck[".clang-formatValidation"]
    clangFormatCheck -->|IndentWidth4| formatRules["IndentWidth:4"]
    clangFormatCheck -->|PointerAlignmentLeft| formatRules2["PointerAlignment:Left"]
    clangFormatCheck -->|BreakBeforeBracesCustom| formatRules3["BreakBeforeBraces:Custom"]
    formatRules --> codeCompliance["RepositoryAcceptedCode"]
    formatRules2 --> codeCompliance
    formatRules3 --> codeCompliance
```
*Sources: `[.clang-format:1-118]`, `[CONTRIBUTING.md:90-95]`*

---

# Page: Server Architecture and Connection Flow

# Server Architecture and Connection Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lobby/CharacterInfo.md](lobby/CharacterInfo.md)
- [lobby/Protocol.md](lobby/Protocol.md)
- [patch/Protocol.md](patch/Protocol.md)
- [patch/README.md](patch/README.md)
- [world/Header.md](world/Header.md)
- [world/server/0x000A/README.md](world/server/0x000A/README.md)

</details>



The purpose of this page is to provide a high-level overview of the four core services comprising the Final Fantasy XI network architecture (`patch`, `lobby`, `world`, and `cache` search servers) and detail the end-to-end connection lifecycle of a client. 

For deep technical specifications, packet formats, and operational nuances, refer to the respective child pages linked throughout this section.

Sources: `lobby/Protocol.md:1-28`, `patch/README.md:1-9`

---

## Service Architecture Overview

The FFXI client transitions through several distinct services during startup, authentication, zone selection, and gameplay. These services coordinate via dedicated TCP and UDP endpoints managed by core engine subsystems like `GcMainSys`.

```mermaid
graph TD
    subgraph "Client Initialization"
        A[ClientLaunch] --> B[GcMainSys]
    end
    subgraph "Patch Service (TCP 53001/54000)"
        B -->|CheckVersions| C[PatchServer]
    end
    subgraph "Lobby Service (TCP 54001)"
        C -->|LoginAndAuth| D[LobbyServer]
        D -->|RequestGetChr| D1[CharacterList]
        D -->|RequestQueryWorldList| D2[WorldList]
    end
    subgraph "Search / Cache Service"
        D -->|CacheClient| E[CacheServer]
    end
    subgraph "World Game Service (UDP)"
        D -->|RequestSelectChr| F[WorldServer]
        F -->|gcZoneRecvCallback| G[ActiveGameplay]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: End-to-End FFXI Service Connection Flow and Subsystem Interactions.*

Sources: `lobby/Protocol.md:19-27`, `patch/Protocol.md:13-15`

---

## 2.1. Patch Server

The `patch` server is the initial endpoint contacted by both PlayOnline and specific title modules (such as Final Fantasy XI) to validate client versions and fetch required updates [patch/README.md:1-9](). 

- **Protocol & Transport:** Unencrypted TCP communication over ports `54000` (PlayOnline) and `53001` (FFXI) [patch/Protocol.md:10-15]().
- **Domain Resolution:** Dynamically resolved using formats like `pt%03d.pol.com` or `pc%03d%s.pol.com` based on region and application [patch/Protocol.md:42-46]().
- **Packet Structure:** Uses a 16-byte header consisting of `size`, an MD5 partial `hash`, a hardcoded `signature` (`POLP`), and an `opcode` [patch/Protocol.md:58-65]().

For detailed version-validation flows, reversing notes, and the 0x0001–0x0008 packet set, see the child documentation.

Sources: `patch/README.md:1-9`, `patch/Protocol.md:10-84`

---

## 2.2. Lobby Server

The `lobby` server acts as the middle-man layer between PlayOnline and Final Fantasy XI, handling account authentication, character retrieval, world selection, and character lifecycle management (`RequestCreateChr`, `RequestDeleteChr`, etc.) [lobby/Protocol.md:1-16]().

- **Transport:** TCP socket bound to port `54001` [lobby/Protocol.md:19]().
- **State Management:** Initialized within `GcMainSys` via `GcMainSys->pTcpObject`, resolving `ffxi00.pol.com` [lobby/Protocol.md:21-25]().
- **Character Data:** Utilizes the `TC_OPERATION_MAKE` structure to serialize character attributes, race IDs (`mon_no`), jobs (`mjob_no`), and equipment model tables (`GrapIDTbl`) [lobby/CharacterInfo.md:10-52]().

For detailed command workflows, packet structures, and response types, refer to the child sections:
- [Lobby Protocol and Header](#2.2.1)
- [Lobby Client Requests (C2S)](#2.2.2)
- [Lobby Server Responses (S2C)](#2.2.3)

Sources: `lobby/Protocol.md:1-27`, `lobby/CharacterInfo.md:1-52`

---

## 2.3. World Server Protocol Basics

Once a character is selected via `ResponseNextLogin`, the client disconnects from the lobby and connects to the designated `world` server over UDP [lobby/Protocol.md:95-96, world/Header.md:88](). Because UDP does not natively guarantee ordering or reliability, the world protocol implements custom sequencing, bitpacking, and synchronization mechanisms [world/Header.md:88-94].

```mermaid
graph TD
    subgraph "Packet Construction (C2S)"
        A[ClientApp] -->|gcZoneSendQueSearch| B[BufferAllocation]
        B -->|WriteData| C[enQueSet]
        C -->|BitpackIdAndSize| D[UDPTransmit]
    end
    subgraph "Packet Reception (S2C)"
        D -->|DatagramArrival| E[gcZoneRecvCallback]
        E -->|DualDispatch| F[gcZoneRecvCallback2]
        F -->|DispatchOpcode| G[RecvLogIn]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: World Server UDP Packet Lifecycle, Queueing, and Callback Dispatch.*

### Header Bitpacking & Sync Validation
World packets share a compact 4-byte header designed to conserve bandwidth for legacy dial-up constraints [world/Header.md:1-3, 60-64]:
- `id` (9 bits): Opcode identifier (max value 511; client hardcoded limit 286) [world/Header.md:14, 34-36].
- `size` (7 bits): Encoded size value, multiplied by `4` to enforce 4-byte alignment (max payload size 260 bytes) [world/Header.md:15, 44-46].
- `sync` (16 bits): Sequence tracking counter ensuring both client and server maintain synchronization and detect dropped chunks [world/Header.md:16, 88-94].

Incoming datagrams are intercepted and processed through dual dispatcher callbacks (`gcZoneRecvCallback` and `gcZoneRecvCallback2`) before being routed to specific handlers such as `RecvLogIn` (`0x000A`) [world/server/0x000A/README.md:1-6].

Sources: `world/Header.md:1-95`, `world/server/0x000A/README.md:1-6`

---

# Page: Patch Server

# Patch Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [patch/Protocol.md](patch/Protocol.md)
- [patch/README.md](patch/README.md)
- [patch/Reversing.md](patch/Reversing.md)
- [patch/packets/README.md](patch/packets/README.md)

</details>



## Purpose and Scope

The `patch` server service validates client versions against remote services and manages updates for local files across the `PlayOnline` client and its titles, such as `Final Fantasy XI` [patch/README.md:6-9](). It functions as the initial connection point during `PlayOnline` login and when launching supported titles [patch/README.md:6-9](). Implementation details, protocol specifications, header formats, hardware tags, product identifiers, and the `0x0001`-`0x0008` packet set are derived from the `app.dll` and `polcore.dll` modules [patch/Reversing.md:10]().

Sources: [patch/README.md:6-9](), [patch/Reversing.md:10]()

---

## Protocol and Network Configuration

The patch server operates over TCP without packet-level encryption, though individual file chunks can be compressed to optimize transmission [patch/Protocol.md:10-18](). 

### Ports and Addressing
* **Protocol:** TCP [patch/Protocol.md:13]()
* **Ports:** `54000`, `53001` [patch/Protocol.md:14]()
* **PlayOnline Domain Format:** `pt%03d.pol.com` [patch/Protocol.md:44]()
* **FFXI Domain Format:** `pc%03d%s.pol.com` [patch/Protocol.md:45]()

Observed endpoints include `pt008.pol.com` and `pt004.pol.com` for PlayOnline, alongside region-specific endpoints like `pc001W2U.pol.com` (North America) and `pc001W20.pol.com` (Japan) for Final Fantasy XI [patch/Protocol.md:28-33]().

### Socket Initialization
The client initializes non-blocking sockets using `::socket()` and `::ioctlsocket()` with `FIONBIO`, assigning buffer sizes via `::setsockopt()` before connection attempts [patch/Protocol.md:95-125]().

Sources: [patch/Protocol.md:10-51](), [patch/Protocol.md:95-125]()

---

## Packet Header Structure (`header_t`)

All patch server communications utilize a uniform 16-byte header [patch/Protocol.md:53-65]().

```cpp
struct header_t
{
    uint32_t size;
    uint32_t hash;
    uint32_t signature;
    uint32_t opcode;
};
```

* `size`: Total size of the packet including the header [patch/Protocol.md:67-71]().
* `hash`: Truncated (first 4 bytes) partial MD5 hash of the packet data excluding `size` and `hash` fields [patch/Protocol.md:73-77]().
* `signature`: Hardcoded magic value `0x504C4F50` (`POLP` in ASCII) [patch/Protocol.md:79-83]().
* `opcode`: Identifies the specific packet command [patch/Protocol.md:85-89]().

```mermaid
title "header_t Packet Header Layout"
graph TD
    subgraph header_t ["header_t (16 Bytes)"]
        direction LR
        size["uint32_t size"] --> hash["uint32_t hash"]
        hash --> signature["uint32_t signature (0x504C4F50)"]
        signature --> opcode["uint32_t opcode"]
    end
```
Sources: [patch/Protocol.md:53-89]()

---

## Hardware Tags and Application Product IDs

### Hardware Tags
Platform identification uses hardware tags to segregate client configurations and update images [patch/Reversing.md:12-15]().
* `W20`: Windows (Japanese Client) [patch/Reversing.md:20]()
* `W21` / `W2U`: Windows (English Client) [patch/Reversing.md:21]()
* `PS2`: PlayStation 2 [patch/Reversing.md:22]()
* `DWU` / `DWJ`: Assumed debug client related tags [patch/Reversing.md:18-19]()

### Application Product IDs
When querying the patch server, requests supply a product ID (`%04d`) to target specific services or titles [patch/Reversing.md:26-28]().
* `1`: `FINALFANTASY_XI` (`FINAL FANTASY XI`) [patch/Reversing.md:33]()
* `2`: `TETRAMASTER` (`Tetra Master`) [patch/Reversing.md:34]()
* `15`: `FINALFANTASY_XI_TEST` (`FINAL FANTASY XI Test Server`) [patch/Reversing.md:47]()
* `1000`: `NAVIGATOR` (`Handle`) [patch/Reversing.md:49]()

Sources: [patch/Reversing.md:12-55]()

---

## Packet Set and Core Functions

The patch server recognizes opcodes `0x0001` through `0x0008` [patch/packets/README.md:14-23]().

| Id | Direction | Packet Function Name | Description |
| :---: | :---: | --- | --- |
| `0x0001` | `C -> S` | `_sqPatchPkt_MakeStatusRequest` | Requests status/version validation [patch/Reversing.md:73](), [patch/packets/README.md:16]() |
| `0x0002` | `S -> C` | `_sqPatchPkt_CnvStatusReply` | Server status and version reply [patch/Reversing.md:74](), [patch/packets/README.md:17]() |
| `0x0003` | `C -> S` | `_sqPatchPkt_MakeDownLoadRequest` | Requests file chunk download [patch/Reversing.md:75](), [patch/packets/README.md:18]() |
| `0x0004` | `S -> C` | `_sqPatchPkt_CnvSendFile` | Returns requested file content/chunk [patch/Reversing.md:76](), [patch/packets/README.md:19]() |
| `0x0005` | `S -> C` | `_sqPatchPkt_CnvError` | Error notification reply [patch/Reversing.md:77](), [patch/packets/README.md:20]() |
| `0x0006` | `C -> S` | `_sqPatchPkt_MakeShutDown` | Shutdown request [patch/Reversing.md:78](), [patch/packets/README.md:21]() |
| `0x0007` | `C -> S` | `_sqPatchPkt_MakeAskNewest` | Requests latest version manifest/check [patch/Reversing.md:79](), [patch/packets/README.md:22]() |
| `0x0008` | `S -> C` | `_sqPatchPkt_CnvReplyNewest` | Reply containing newest version details [patch/packets/README.md:23]() |

Sources: [patch/Reversing.md:68-79](), [patch/packets/README.md:14-23]()

---

## Connection Lifecycle and Packet Flow

The client follows a stateless request-response sequence. Rather than maintaining a persistent socket across all update checks, the client connects, executes a single request, reads the response, disconnects to parse data, and reconnects for subsequent requests [patch/Protocol.md:127-131]().

```mermaid
title "Patch Client-Server Execution Flow"
graph TD
    Client["Client State Machine"] -->|Connects| SocketSetup["_sqntTcpClient / ::connect"]
    SocketSetup -->|Sends Packet| MakeReq["_sqPatchPkt_MakeAskNewest / _sqPatchPkt_MakeStatusRequest"]
    MakeReq -->|TCP Stream| Server["Patch Server"]
    Server -->|Sends Response| ReadResp["_sqPatchPkt_CnvStatusReply / _sqPatchPkt_CnvReplyNewest"]
    ReadResp -->|Closes Socket| ParseData["PatchFileSys_ThreadMain Processing"]
    ParseData -->|More Files Needed?| Client
```

### Key Functions and State Machines (`app.dll`)
* `_sqPatchMain_ProcSub`: Manages overall patch operational loop and states [patch/Reversing.md:64]()
* `_sqntTcpClient`: Handles underlying TCP connection establishment [patch/Reversing.md:65]()
* `PatchFileSys_ThreadMain`: File system update and thread management worker [patch/Reversing.md:66]()
* `_sqPatchPkt_GetDigest`: Computes partial MD5 validation digests for packet headers [patch/Reversing.md:72]()

Sources: [patch/Protocol.md:127-134](), [patch/Reversing.md:60-79]()

---

# Page: Lobby Server

# Lobby Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lobby/CharacterInfo.md](lobby/CharacterInfo.md)
- [lobby/Protocol.md](lobby/Protocol.md)
- [lobby/S2C_0x0005_ResponseKey.md](lobby/S2C_0x0005_ResponseKey.md)
- [lobby/S2C_0x000B_ResponseNextLogin.md](lobby/S2C_0x000B_ResponseNextLogin.md)
- [lobby/S2C_0x0020_ResponseChrInfo2.md](lobby/S2C_0x0020_ResponseChrInfo2.md)
- [lobby/S2C_0x0023_ResponseWorldList.md](lobby/S2C_0x0023_ResponseWorldList.md)

</details>



## Purpose and Scope

The lobby server acts as the middle-man communication layer between PlayOnline and Final Fantasy XI, handling account authentication, character management, world selection, and session ticket issuance before a client transitions to a game world server [lobby/Protocol.md:1-15](). Operating over a TCP socket on port `54001` [lobby/Protocol.md:17-20](), it processes request/response packets initialized by client actions [lobby/Protocol.md:63-66](). 

This is a parent page providing a high-level overview of the lobby protocol. For detailed packet layouts, headers, and specific message definitions, refer to the child pages:
- [Lobby Protocol and Header](#2.2.1)
- [Lobby Client Requests (C2S)](#2.2.2)
- [Lobby Server Responses (S2C)](#2.2.3)

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["PlayOnline Client"] -->|"Resolves ffxi00.pol.com"| B["Lobby Server Connection"]
        B -->|"Session Authentication"| C["Character Management"]
        C -->|"World Selection"| D["Transition to Game Server"]
    end
    subgraph "Code Entity Space"
        E["GcMainSys"] -->|"Holds pTcpObject"| F["TCP Socket (Port 54001)"]
        F -->|"Command Dispatch"| G["Request / Response Handlers"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
```
*Sources: [lobby/Protocol.md:1-27]()*

---

## 2.2.1 Lobby Protocol and Header

The lobby protocol relies on a fixed header structure prepended to all requests and responses, consisting of packet size, terminators, command identifiers, and MD5 session hashing keys [lobby/S2C_0x0020_ResponseChrInfo2.md:43-62](). The client establishes communication via non-blocking TCP sockets initialized through game objects like `GcMainSys` [lobby/Protocol.md:21-61]().

For deep technical details regarding header fields, MD5 session keying, sequence flows, and protocol oddities, see [Lobby Protocol and Header](#2.2.1).

Sources: [lobby/Protocol.md:1-61](), [lobby/S2C_0x0020_ResponseChrInfo2.md:43-62]()

---

## 2.2.2 Lobby Client Requests (C2S)

Clients initiate all interaction via structured request packets sent over the TCP connection [lobby/Protocol.md:63-66](). These include initial authentication (`RequestLobbyLogin`), character list retrieval (`RequestGetChr`), character creation/pre-creation (`RequestCreateChrPre`/`RequestCreateChr`), deletion (`RequestDeleteChr`), renaming (`RequestRenameChr`), world list queries (`RequestQueryWorldList`), and character selection (`RequestSelectChr`) [lobby/Protocol.md:69-97]().

```mermaid
sequenceDiagram
    participant Client as "POLClient / GcMainSys"
    participant Lobby as "LobbyServer"
    Client->>Lobby: RequestLobbyLogin
    Lobby-->>Client: ResponseKey
    Client->>Lobby: RequestGetChr
    Lobby-->>Client: ResponseChrInfo2
    Client->>Lobby: RequestSelectChr
    Lobby-->>Client: ResponseNextLogin
```
*Sources: [lobby/Protocol.md:21-97]()*

For detailed breakdowns of client-to-server opcodes and parameters, see [Lobby Client Requests (C2S)](#2.2.2).

Sources: [lobby/Protocol.md:63-97]()

---

## 2.2.3 Lobby Server Responses (S2C)

Server responses supply the client with authentication tokens (`ResponseKey`), operation acknowledgments (`ResponseOk`/`Error`), populated character structures (`ResponseChrInfo2` containing `TC_OPERATION_MAKE` data), server listings (`ResponseWorldList`), and target game server connection parameters (`ResponseNextLogin`) [lobby/Protocol.md:69-97](), [lobby/S2C_0x0005_ResponseKey.md:10-37](), [lobby/CharacterInfo.md:1-11]().

For detailed structural specifications of character slots, expansion flags, and server responses, see [Lobby Server Responses (S2C)](#2.2.3).

Sources: [lobby/Protocol.md:69-97](), [lobby/S2C_0x0005_ResponseKey.md:10-37](), [lobby/CharacterInfo.md:1-53](), [lobby/S2C_0x0020_ResponseChrInfo2.md:24-62]()

---

# Page: Lobby Protocol and Header

# Lobby Protocol and Header

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lobby/CharacterInfo.md](lobby/CharacterInfo.md)
- [lobby/Protocol.md](lobby/Protocol.md)
- [lobby/S2C_0x0005_ResponseKey.md](lobby/S2C_0x0005_ResponseKey.md)
- [lobby/S2C_0x000B_ResponseNextLogin.md](lobby/S2C_0x000B_ResponseNextLogin.md)
- [lobby/S2C_0x0020_ResponseChrInfo2.md](lobby/S2C_0x0020_ResponseChrInfo2.md)
- [lobby/S2C_0x0023_ResponseWorldList.md](lobby/S2C_0x0023_ResponseWorldList.md)

</details>



## Purpose and Scope
This page documents the low-level transport and header specification of the Final Fantasy XI PlayOnline `lobby` server protocol. It details the TCP connection lifecycle managed via `GcMainSys`, the fixed 32-byte packet header format (including the `IXFF` magic constant in the terminator field), MD5 session keying mechanics, and the end-to-end request/response transaction flows.

---

## 1. Lobby Network Fundamentals and Connection Initialization

The lobby protocol operates over a TCP socket connecting to port `54001` [lobby/Protocol.md:19-20] via domain resolution of `ffxi00.pol.com` [lobby/Protocol.md:25]. When the client initializes, core networking pointers are maintained inside the `GcMainSys` game object [lobby/Protocol.md:21]. The lobby TCP socket instance is stored at `GcMainSys->pTcpObject`, while IP addresses and ports for downstream services (such as the cache/search server at `GcMainSys->pCacheClient`) are tracked globally [lobby/Protocol.md:23].

The client creates a non-blocking TCP socket with customized socket options for buffer management (`SO_RCVBUF` and `SO_SNDBUF` set to `0x10000`) before establishing the connection [lobby/Protocol.md:36-61]:

```cpp
const auto host = ::gethostbyname("ffxi00.pol.com");
sockaddr_in addr{};
std::memcpy(&addr.sin_addr, host->h_addr_list[0], host->h_length);
const auto sock = ::socket(AF_INET, SOCK_STREAM, IPPROTO_TCP);
u_long arg = 1;
::ioctlsocket(sock, FIONBIO, &arg);
::setsockopt(sock, SOL_SOCKET, SO_DEBUG, reinterpret_cast<const char*>(&arg), 4);
::setsockopt(sock, SOL_SOCKET, SO_REUSEADDR, reinterpret_cast<const char*>(&arg), 4);
arg = 0x10000;
::setsockopt(sock, SOL_SOCKET, SO_RCVBUF, reinterpret_cast<const char*>(&arg), 4);
::setsockopt(sock, SOL_SOCKET, SO_SNDBUF, reinterpret_cast<const char*>(&arg), 4);
::connect(sock, reinterpret_cast<const struct sockaddr*>(&addr), sizeof(sockaddr_in));
```

Sources: [lobby/Protocol.md:19-61]()

---

## 2. Lobby Packet Header Structure

Every packet transmitted across the lobby TCP stream begins with a mandatory 32-byte header. Across server responses such as `ResponseChrInfo2`, `ResponseWorldList`, `ResponseNextLogin`, and `ResponseKey`, this header layout remains constant [lobby/S2C_0x0020_ResponseChrInfo2.md:43-62], [lobby/S2C_0x0023_ResponseWorldList.md:26-44], [lobby/S2C_0x000B_ResponseNextLogin.md:19-43], [lobby/S2C_0x0005_ResponseKey.md:17-36]:

```cpp
struct lobby_header_t
{
    uint32_t            packet_size;                // Total packet size in bytes
    uint32_t            terminator;                 // Magic constant (e.g., 0x49584646 / "IXFF")
    uint32_t            command;                    // Command or OpCode number
    uint8_t             identifer[16];              // MD5 hash or session identifier
};
```

### Header Field Breakdown
- **`packet_size` (`uint32_t`)**: The total size of the packet including the 32-byte header.
- **`terminator` (`uint32_t`)**: Functions as a magic constant validation check, typically populated with the ASCII string value `IXFF` (`0x49584646`) [lobby/S2C_0x0020_ResponseChrInfo2.md:146-148].
- **`command` (`uint32_t`)**: The opcode identifying the specific message type (e.g., `0x0005` for `ResponseKey` [lobby/S2C_0x0005_ResponseKey.md:7], `0x0020` for `ResponseChrInfo2` [lobby/S2C_0x0020_ResponseChrInfo2.md:7]).
- **`identifer` (`uint8_t[16]`)**: A 16-byte buffer holding session verification data or MD5 hash tracking identifiers (often initialized with string patterns like `HASH` in reverse-engineered traces) [lobby/S2C_0x0020_ResponseChrInfo2.md:146-148].

Sources: [lobby/S2C_0x0020_ResponseChrInfo2.md:43-62], [lobby/S2C_0x0023_ResponseWorldList.md:26-44], [lobby/S2C_0x000B_ResponseNextLogin.md:19-43], [lobby/S2C_0x0005_ResponseKey.md:17-36]()

---

## 3. MD5 Session Keying and Authentication

Following the initial `RequestLobbyLogin` transmission from the client, the lobby server validates the PlayOnline authentication ticket and responds with `ResponseKey` (`0x0005`) [lobby/Protocol.md:73-74], [lobby/S2C_0x0005_ResponseKey.md:7-12]. 

This packet delivers the cryptographic session parameters:
- **`key` (`uint32_t`)**: An MD5 session key utilized by the client for payload verification and hashing in subsequent requests [lobby/S2C_0x0005_ResponseKey.md:33,47-49].
- **`excode_server` (`uint32_t`)**: Bitmask flags indicating the expansion packs available on the server [lobby/S2C_0x0005_ResponseKey.md:34,51-53].
- **`excode_server2` (`uint32_t`)**: Additional service bit flags indicating registered extra features (e.g., security tokens, additional mog gardern/wardrobe containers) [lobby/S2C_0x0005_ResponseKey.md:35,55-57].

Sources: [lobby/Protocol.md:73-74], [lobby/S2C_0x0005_ResponseKey.md:7-57]()

---

## 4. Overall Request/Response Sequence

Communication over port `54001` strictly follows a synchronous request/response pattern driven entirely by client requests; the lobby server never initiates unsolicited transmissions [lobby/Protocol.md:65].

### Diagram: Lobby Initialization and Login Flow

```mermaid
graph TD
    subgraph "Code Entity Space"
        GcMainSys["GcMainSys::pTcpObject"]
        ReqLogin["RequestLobbyLogin"]
        RespKey["ResponseKey (0x0005)"]
        ReqChr["RequestGetChr"]
        RespChr["ResponseChrInfo2 (0x0020)"]
    end

    subgraph "Natural Language Space"
        Client["Lobby Client"] -->|Connects via TCP 54001| Server["Lobby Server"]
        Client -->|Sends Authentication Ticket| ReqLogin
        Server -->|Returns MD5 Key & Expansions| RespKey
        Client -->|Requests Content IDs| ReqChr
        Server -->|Returns lpkt_chr_info2 Array| RespChr
    end

    GcMainSys --- Client
```
Sources: [lobby/Protocol.md:19-79], [lobby/S2C_0x0020_ResponseChrInfo2.md:28-62], [lobby/S2C_0x0005_ResponseKey.md:16-36]()

### Diagram: Character Selection and World Hand-off

```mermaid
graph TD
    subgraph "Code Entity Space"
        ReqSel["RequestSelectChr"]
        RespNext["ResponseNextLogin (0x000B)"]
        WorldConn["Game & Search Servers"]
    end

    subgraph "Natural Language Space"
        Client["Lobby Client"] -->|Selects Character Slot| ReqSel
        Server["Lobby Server"] -->|Sends server_ip & cache_ip| RespNext
        Client -->|Disconnects Lobby & Connects| WorldConn
    end
```
Sources: [lobby/Protocol.md:91-97], [lobby/S2C_0x000B_ResponseNextLogin.md:19-43]()

---

## 5. Notes.md Oddities and Implementation Quirks

- **Zero-Character Edge Cases**: While `ResponseChrInfo2` theoretically supports an empty character list (`packet_size = 0x20`), PlayOnline client enforcement logic blocks execution if no valid content IDs or creation slots exist [lobby/S2C_0x0020_ResponseChrInfo2.md:14-16].
- **Server ID Representation**: Identifiers like `ffxi_id` and `ffxi_id_world` combine to map accounts across specific game worlds, requiring careful bit-shifting (e.g., combining high and low bytes across `ffxi_id_world_tbl`) [lobby/S2C_0x0020_ResponseChrInfo2.md:30-37].
- **Unused Fields**: Several structures such as `TC_OPERATION_MAKE` embed legacy fields (e.g., `gen_flag`, `world_no`) that are initialized by the server but ignored or unused by the modern client implementation [lobby/CharacterInfo.md:115-155].

Sources: [lobby/S2C_0x0020_ResponseChrInfo2.md:14-37], [lobby/CharacterInfo.md:115-155]()

---

# Page: Lobby Client Requests (C2S)

# Lobby Client Requests (C2S)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lobby/C2S_0x0026_RequestLobbyLogin.md](lobby/C2S_0x0026_RequestLobbyLogin.md)
- [lobby/C2S_0x0028_RequestRenameChr.md](lobby/C2S_0x0028_RequestRenameChr.md)
- [lobby/C2S_0x002B_RequestMoveGMChr.md](lobby/C2S_0x002B_RequestMoveGMChr.md)
- [lobby/CharacterInfo.md](lobby/CharacterInfo.md)
- [lobby/Protocol.md](lobby/Protocol.md)

</details>



## Purpose and Scope

This page documents the Client-to-Server (C2S) request packets processed by the `lobby` server. These requests handle game service account authentication, character listing, creation, selection, deletion, renaming, world list queries, and GM administrative movements [lobby/Protocol.md:1-16](). Communication takes place over a TCP connection on port `54001` initialized via the `GcMainSys` object [lobby/Protocol.md:17-26]().

---

## Lobby Request Index

The following table summarizes the known C2S lobby request packets, their associated PS2 internal names, directions, and functional descriptions.

| Packet Name | OpCode / ID | Direction | Description |
| --- | --- | --- | --- |
| `RequestLobbyLogin` | `0x0026` [lobby/C2S_0x0026_RequestLobbyLogin.md:1-9]() | `C -> S` [lobby/C2S_0x0026_RequestLobbyLogin.md:1-9]() | Validates the client session, version code, and expansion flags [lobby/Protocol.md:69-73](). |
| `RequestGetChr` | *Unknown* | `C -> S` [lobby/Protocol.md:69-73]() | Requests the list of available content IDs (characters) for the account [lobby/Protocol.md:69-75](). |
| `RequestQueryWorldList` | *Unknown* | `C -> S` [lobby/Protocol.md:69-73]() | Requests the available game world/server list [lobby/Protocol.md:77-78](). |
| `RequestCreateChrPre` | *Unknown* | `C -> S` [lobby/Protocol.md:80-84]() | Pre-creation request to validate a chosen character name and world pass [lobby/Protocol.md:80-84](). |
| `RequestCreateChr` | *Unknown* | `C -> S` [lobby/Protocol.md:80-86]() | Final character creation request transmitting the `TC_OPERATION_MAKE` structure [lobby/CharacterInfo.md:1-5](), [lobby/Protocol.md:80-86](). |
| `RequestSelectChr` | *Unknown* | `C -> S` [lobby/Protocol.md:91-96]() | Selects a specific character to enter the game world [lobby/Protocol.md:91-96](). |
| `RequestDeleteChr` | *Unknown* | `C -> S` [lobby/Protocol.md:98-103]() | Requests the deletion of a specified character [lobby/Protocol.md:98-103](). |
| `RequestRenameChr` | `0x0028` [lobby/C2S_0x0028_RequestRenameChr.md:1-9]() | `C -> S` [lobby/C2S_0x0028_RequestRenameChr.md:1-9]() | Requests a character rename operation [lobby/Protocol.md:10-14](), [lobby/C2S_0x0028_RequestRenameChr.md:10-12](). |
| `RequestMoveGMChr` | `0x002B` [lobby/C2S_0x002B_RequestMoveGMChr.md:1-9]() | `C -> S` [lobby/C2S_0x002B_RequestMoveGMChr.md:1-9]() | Administrative GM request to move a character across worlds/names [lobby/Protocol.md:10-16](), [lobby/C2S_0x002B_RequestMoveGMChr.md:10-15](). |

Sources: [lobby/Protocol.md:1-108](), [lobby/CharacterInfo.md:1-5](), [lobby/C2S_0x0026_RequestLobbyLogin.md:1-9](), [lobby/C2S_0x0028_RequestRenameChr.md:1-9](), [lobby/C2S_0x002B_RequestMoveGMChr.md:1-9]()

---

## Detailed Request Specifications

### RequestLobbyLogin (`0x0026`)

The `RequestLobbyLogin` packet is sent immediately after establishing the TCP connection to the lobby server to authenticate the client session [lobby/Protocol.md:69-73](), [lobby/C2S_0x0026_RequestLobbyLogin.md:1-13]().

#### Packet Layout (`lpkt_lobby_login3`)
```cpp
struct packet_t
{
    uint32_t        packet_size;
    uint32_t        terminator;
    uint32_t        command;
    uint8_t         identifer[16];

    char            pol_account[16];
    uint8_t         client_code[8];
    uint8_t         authCode[64];
    char            versionCode[16];
    uint32_t        excode_client;
    uint32_t        unknown0000;
    uint32_t        unknown0001;
    uint32_t        unknown0002;
    uint32_t        unknown0003;
};
```
*Sources: [lobby/C2S_0x0026_RequestLobbyLogin.md:16-43]() *

#### Field Descriptions
- **`pol_account`**: PlayOnline account ID; deprecated on modern clients and nulled when `authCode` is populated [lobby/C2S_0x0026_RequestLobbyLogin.md:53-58]().
- **`client_code`**: Language and display adjustment indicator initialized via launch routines [lobby/C2S_0x0026_RequestLobbyLogin.md:59-64]().
- **`authCode`**: MD5-hashed and encrypted unique session authentication ticket generated in `polcore.dll` [lobby/C2S_0x0026_RequestLobbyLogin.md:65-71]().
- **`versionCode`**: Version string of `FFXiMain.dll` (e.g., `30220204_0`) [lobby/C2S_0x0026_RequestLobbyLogin.md:73-76]().
- **`excode_client`**: Bit flags representing locally installed expansions [lobby/C2S_0x0026_RequestLobbyLogin.md:77-80]().

Sources: [lobby/C2S_0x0026_RequestLobbyLogin.md:1-120]()

---

### Character Creation and `TC_OPERATION_MAKE`

Character creation utilizes `RequestCreateChrPre` for preliminary checks (such as name validation and world pass verification), followed by `RequestCreateChr` which embeds the `TC_OPERATION_MAKE` structure to define race, job, face, size, and nation choices [lobby/Protocol.md:80-87](), [lobby/CharacterInfo.md:1-5]().

#### Structure (`TC_OPERATION_MAKE`)
```cpp
struct TC_OPERATION_MAKE
{
    uint16_t    mon_no;
    uint8_t     mjob_no;
    uint8_t     sjob_no;
    uint16_t    face_no;
    uint8_t     town_no;
    uint8_t     gen_flag;
    uint8_t     hair_no;
    uint8_t     size;
    uint16_t    world_no;
    uint16_t    GrapIDTbl[8];
    uint8_t     zone_no;
    uint8_t     mjob_level;
    uint8_t     open_flag;
    uint8_t     GMCallCounter;
    uint16_t    version;
    uint8_t     skill1;
    uint8_t     zone_no2;
    uint8_t     TC_OPERATION_WORK_USER_RANK_LEVEL_SD_;
    uint8_t     TC_OPERATION_WORK_USER_RANK_LEVEL_BS_;
    uint8_t     TC_OPERATION_WORK_USER_RANK_LEVEL_WS_;
    uint8_t     ErrCounter;
    uint16_t    TC_OPERATION_WORK_USER_FAME_SD_COMMON_;
    uint16_t    TC_OPERATION_WORK_USER_FAME_BS_COMMON_;
    uint16_t    TC_OPERATION_WORK_USER_FAME_WS_COMMON_;
    uint16_t    TC_OPERATION_WORK_USER_FAME_DARK_GUILD_;
    uint32_t    PlayTime;
    uint32_t    get_job_flag;
    uint8_t     job_lev[16];
    uint32_t    FirstLoginDate;
    uint32_t    Gold;
    uint8_t     skill2;
    uint8_t     skill3;
    uint8_t     skill4;
    uint8_t     skill5;
    uint32_t    ChatCounter;
    uint32_t    PartyCounter;
    uint8_t     skill6;
    uint8_t     skill7;
    uint8_t     skill8;
    uint8_t     skill9;
};
```
*Sources: [lobby/CharacterInfo.md:9-53]() *

Key model identification within `GrapIDTbl[0]` is calculated client-side via [lobby/CharacterInfo.md:171-176]():
```cpp
uint16_t model_id = hair_no | (2 * (face_no | (mon_no << 7)));
```

Sources: [lobby/CharacterInfo.md:1-186](), [lobby/Protocol.md:80-90]()

---

### RequestRenameChr (`0x0028`)

The `RequestRenameChr` packet is transmitted when a character rename operation is executed [lobby/C2S_0x0028_RequestRenameChr.md:10-13]().

#### Packet Layout (`lpkt_renamechr`)
```cpp
struct packet_t
{
    uint32_t        packet_size;
    uint32_t        terminator;
    uint32_t        command;
    uint8_t         identifer[16];

    uint32_t        ffxi_id;
    uint32_t        ffxi_id_world;
    char            new_name[16];
    uint8_t         passwd[16];
};
```
*Sources: [lobby/C2S_0x0028_RequestRenameChr.md:17-38]() *

#### Field Descriptions
- **`ffxi_id`**: Unique identifier of the selected character [lobby/C2S_0x0028_RequestRenameChr.md:48-53]().
- **`ffxi_id_world`**: In-game server ID for the character [lobby/C2S_0x0028_RequestRenameChr.md:54-58]().
- **`new_name`**: The requested new name string [lobby/C2S_0x0028_RequestRenameChr.md:60-62]().
- **`passwd`**: MD5-hashed session password derived from the session `md5key` [lobby/C2S_0x0028_RequestRenameChr.md:64-68]().

Sources: [lobby/C2S_0x0028_RequestRenameChr.md:1-80]()

---

### RequestMoveGMChr (`0x002B`)

The `RequestMoveGMChr` packet is an administrative utility used for moving characters across worlds or renaming them via GM tooling [lobby/Protocol.md:10-16](), [lobby/C2S_0x002B_RequestMoveGMChr.md:10-15]().

#### Packet Layout (`lpkt_movegmchr`)
```cpp
struct packet_t
{
    uint32_t        packet_size;
    uint32_t        terminator;
    uint32_t        command;
    uint8_t         identifer[16];

    uint32_t        ffxi_id;
    uint32_t        new_worldno;
    char            new_name[16];
    uint8_t         passwd[16];
};
```
*Sources: [lobby/C2S_0x002B_RequestMoveGMChr.md:18-41]() *

Sources: [lobby/C2S_0x002B_RequestMoveGMChr.md:1-81]()

---

## Architecture and Code Entity Mapping

The following diagram bridges the natural language concepts of lobby client requests to their underlying engine objects and structures (`GcMainSys`, TCP sockets, and packet structs).

```mermaid
graph TD
    A["GameLaunch"] --> B["GcMainSys"]
    B --> C["GcMainSys_pTcpObject"]
    B --> D["ffxi00_pol_com_Socket"]
    
    C --> E["RequestLobbyLogin_0x0026"]
    C --> F["RequestGetChr"]
    C --> G["RequestCreateChr_TC_OPERATION_MAKE"]
    C --> H["RequestSelectChr"]
    C --> I["RequestRenameChr_0x0028"]
    C --> J["RequestMoveGMChr_0x002B"]

    E --> K["lpkt_lobby_login3"]
    G --> L["TC_OPERATION_MAKE"]
    I --> M["lpkt_renamechr"]
    J --> N["lpkt_movegmchr"]
```
*Sources: [lobby/Protocol.md:17-27](), [lobby/CharacterInfo.md:9-53](), [lobby/C2S_0x0026_RequestLobbyLogin.md:16-43](), [lobby/C2S_0x0028_RequestRenameChr.md:17-38](), [lobby/C2S_0x002B_RequestMoveGMChr.md:18-41]() *

---

## Client Request Flow State Machine

The state transitions and packet exchanges executed by the client state machine over the lobby TCP socket are structured as follows:

```mermaid
graph TD
    Start["InitializeSocket"] --> Login["Send_RequestLobbyLogin"]
    Login --> RecvKey["Receive_ResponseKey"]
    RecvKey --> GetChr["Send_RequestGetChr"]
    GetChr --> RecvChr["Receive_ResponseChrInfo2"]
    RecvChr --> QueryWorld["Send_RequestQueryWorldList"]
    QueryWorld --> RecvWorld["Receive_ResponseWorldList"]
    RecvWorld --> Decision{"UserAction"}
    
    Decision -->|"Select Character"| SelChr["Send_RequestSelectChr"]
    Decision -->|"Create Character"| PreCreate["Send_RequestCreateChrPre"]
    Decision -->|"Delete Character"| DelChr["Send_RequestDeleteChr"]
    
    PreCreate --> PostCreate["Send_RequestCreateChr"]
    SelChr --> NextLogin["Receive_ResponseNextLogin"]
    PostCreate --> GetChr
    DelChr --> GetChr
```
*Sources: [lobby/Protocol.md:27-106]() *

---

# Page: Lobby Server Responses (S2C)

# Lobby Server Responses (S2C)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lobby/CharacterInfo.md](lobby/CharacterInfo.md)
- [lobby/Protocol.md](lobby/Protocol.md)
- [lobby/S2C_0x0005_ResponseKey.md](lobby/S2C_0x0005_ResponseKey.md)
- [lobby/S2C_0x000B_ResponseNextLogin.md](lobby/S2C_0x000B_ResponseNextLogin.md)
- [lobby/S2C_0x0020_ResponseChrInfo2.md](lobby/S2C_0x0020_ResponseChrInfo2.md)
- [lobby/S2C_0x0023_ResponseWorldList.md](lobby/S2C_0x0023_ResponseWorldList.md)

</details>



This page details the server-to-client (S2C) packet structures, field definitions, and runtime state transitions for the PlayOnline lobby server protocol. The lobby server operates over TCP on port `54001` (`ffxi00.pol.com`) and acts as an intermediate broker handling account authentication, character listing, world queries, and game server routing before transitioning the client to a World Server [lobby/Protocol.md:3-25]().

---

## 1. Lobby Server Response Dispatch & Architecture

When the client establishes a connection through its `GcMainSys` subsystem, incoming TCP data streams are processed into discrete packet structures [lobby/Protocol.md:19-27](). Server responses follow a standard header format containing `packet_size`, `terminator`, `command` (opcode), and an `identifer` (hash/session token) [lobby/S2C_0x0020_ResponseChrInfo2.md:44-54]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LobbyNetworkStream"] --> B["PacketDispatcher"]
    end
    subgraph "CodeEntitySpace"
        B --> C["GcMainSys"]
        C --> D["ResponseKey"]
        C --> E["ResponseChrInfo2"]
        C --> F["ResponseWorldList"]
        C --> G["ResponseNextLogin"]
    end
    style A stroke:#000,stroke-width:2px
    style B stroke:#000,stroke-width:2px
    style C stroke:#000,stroke-width:2px
    style D stroke:#000,stroke-width:2px
    style E stroke:#000,stroke-width:2px
    style F stroke:#000,stroke-width:2px
    style G stroke:#000,stroke-width:2px
```

Sources: [lobby/Protocol.md:19-27](), [lobby/S2C_0x0020_ResponseChrInfo2.md:44-61]()

---

## 2. ResponseKey (`0x0005`)

The `ResponseKey` packet is sent by the lobby server immediately following a successful client authentication request (`RequestLobbyLogin`) [lobby/Protocol.md:73-74](), [lobby/S2C_0x0005_ResponseKey.md:10-12](). It provides the MD5 session key utilized for subsequent packet hashing and bitflags representing unlocked expansions and account features [lobby/S2C_0x0005_ResponseKey.md:47-58]().

### Packet Layout (`0x0005`)
```cpp
// PS2: lpkt_key
struct packet_t
{
    uint32_t        packet_size;
    uint32_t        terminator;
    uint32_t        command;
    uint8_t         identifer[16];
    uint32_t        key;
    uint32_t        excode_server;
    uint32_t        excode_server2;
};
```
* `key`: The MD5 session key for client-side hashing [lobby/S2C_0x0005_ResponseKey.md:47-49]().
* `excode_server`: Bit flags representing installed/unlocked expansion packs [lobby/S2C_0x0005_ResponseKey.md:51-53]().
* `excode_server2`: Extended bit flags for additional services (e.g., security tokens, satchels, wardrobes) [lobby/S2C_0x0005_ResponseKey.md:55-57]().

Sources: [lobby/Protocol.md:73-74](), [lobby/S2C_0x0005_ResponseKey.md:1-58]()

---

## 3. ResponseOk / ResponseError

The server responds with an acknowledgment (`ResponseOk`) or error code upon completing mutations such as pre-character creation (`RequestCreateChrPre`), final character creation (`RequestCreateChr`), or character deletion (`RequestDeleteChr`) [lobby/Protocol.md:80-106](). These responses validate that the requested state change was successfully committed to the database before the client issues a refresh via `RequestGetChr` [lobby/Protocol.md:80-106]().

Sources: [lobby/Protocol.md:80-106]()

---

## 4. ResponseChrInfo2 (`0x0020`) and Character Information

The `ResponseChrInfo2` packet is returned when the client requests character list information (`RequestGetChr`) [lobby/Protocol.md:75-76](), [lobby/S2C_0x0020_ResponseChrInfo2.md:10-14](). Its size varies dynamically based on the number of registered content IDs and active character slots [lobby/S2C_0x0020_ResponseChrInfo2.md:8-22]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CharacterListQuery"] --> B["DatabaseLookup"]
    end
    subgraph "CodeEntitySpace"
        B --> C["packet_t"]
        C --> D["lpkt_chr_info_sub2"]
        D --> E["TC_OPERATION_MAKE"]
    end
    style A stroke:#000,stroke-width:2px
    style B stroke:#000,stroke-width:2px
    style C stroke:#000,stroke-width:2px
    style D stroke:#000,stroke-width:2px
    style E stroke:#000,stroke-width:2px
```

### Packet Layout (`0x0020`)
```cpp
// PS2: lpkt_chr_info_sub2
struct lpkt_chr_info_sub2
{
    uint32_t            ffxi_id;
    uint16_t            ffxi_id_world;
    uint16_t            worldid;
    uint16_t            status;
    uint8_t             renamef         : 1;
    uint8_t             race_change     : 1;
    uint8_t             unused          : 6;
    uint8_t             ffxi_id_world_tbl;
    char                character_name[16];
    char                world_name[16];
    TC_OPERATION_MAKE   character_info;
};

// PS2: lpkt_chr_info2
struct packet_t
{
    uint32_t            packet_size;
    uint32_t            terminator;
    uint32_t            command;
    uint8_t             identifer[16];
    uint32_t            characters;
    lpkt_chr_info_sub2  character_info[characters];
};
```

### Slot and Status Flags
* `status`:
  * `0` - `Invalid` (Slot/character is hidden) [lobby/S2C_0x0020_ResponseChrInfo2.md:104-104]()
  * `1` - `Available` (Active playable character or empty creation slot) [lobby/S2C_0x0020_ResponseChrInfo2.md:105-105]()
  * `2` - `Disabled (Unpaid)` (Content ID inactive/unpaid) [lobby/S2C_0x0020_ResponseChrInfo2.md:106-106]()
* `renamef`:
  * `0` - `No Rename Required` [lobby/S2C_0x0020_ResponseChrInfo2.md:112-112]()
  * `1` - `Rename Required` (Name displayed in yellow; rename prompt enforced) [lobby/S2C_0x0020_ResponseChrInfo2.md:113-113]()
* `race_change`:
  * `0` - `False` [lobby/S2C_0x0020_ResponseChrInfo2.md:119-119]()
  * `1` - `True` (Character flagged for race change via NPC; star rendered next to name) [lobby/S2C_0x0020_ResponseChrInfo2.md:120-120]()

### Character Information Structure (`TC_OPERATION_MAKE`)
Embedded within each `lpkt_chr_info_sub2` block is the `TC_OPERATION_MAKE` structure containing core character attributes [lobby/CharacterInfo.md:1-10]().

```cpp
struct TC_OPERATION_MAKE
{
    uint16_t    mon_no;
    uint8_t     mjob_no;
    uint8_t     sjob_no;
    uint16_t    face_no;
    uint8_t     town_no;
    uint8_t     gen_flag;
    uint8_t     hair_no;
    uint8_t     size;
    uint16_t    world_no;
    uint16_t    GrapIDTbl[8];
    uint8_t     zone_no;
    uint8_t     mjob_level;
    uint8_t     open_flag;
    uint8_t     GMCallCounter;
    uint16_t    version;
    uint8_t     skill1;
    uint8_t     zone_no2;
    uint8_t     TC_OPERATION_WORK_USER_RANK_LEVEL_SD_;
    uint8_t     TC_OPERATION_WORK_USER_RANK_LEVEL_BS_;
    uint8_t     TC_OPERATION_WORK_USER_RANK_LEVEL_WS_;
    uint8_t     ErrCounter;
    uint16_t    TC_OPERATION_WORK_USER_FAME_SD_COMMON_;
    uint16_t    TC_OPERATION_WORK_USER_FAME_BS_COMMON_;
    uint16_t    TC_OPERATION_WORK_USER_FAME_WS_COMMON_;
    uint16_t    TC_OPERATION_WORK_USER_FAME_DARK_GUILD_;
    uint32_t    PlayTime;
    uint32_t    get_job_flag;
    uint8_t     job_lev[16];
    uint32_t    FirstLoginDate;
    uint32_t    Gold;
    uint8_t     skill2;
    uint8_t     skill3;
    uint8_t     skill4;
    uint8_t     skill5;
    uint32_t    ChatCounter;
    uint32_t    PartyCounter;
    uint8_t     skill6;
    uint8_t     skill7;
    uint8_t     skill8;
    uint8_t     skill9;
};
```
* **Race (`mon_no`)**: Valid values range from `1` (Hume Male) to `8` (Galka) [lobby/CharacterInfo.md:57-69]().
* **Jobs (`mjob_no` / `sjob_no`)**: Main and sub job identifiers (e.g., `1` for Warrior, `22` for Rune Fencer) [lobby/CharacterInfo.md:71-102]().
* **Model ID Calculations (`GrapIDTbl`)**: Slot `0` holds a composite model identifier calculated as:
  ```cpp
  uint16_t model_id = hair_no | (2 * (face_no | (mon_no << 7)));
  ```
  [lobby/CharacterInfo.md:156-176]()
* **Zone Calculation**: Full zone ID requires combining `zone_no` and `zone_no2`:
  ```cpp
  uint16_t zone_id = zone_no + ((zone_no2 & 1) << 8);
  ```
  [lobby/CharacterInfo.md:178-186]()

Sources: [lobby/S2C_0x0020_ResponseChrInfo2.md:1-141](), [lobby/CharacterInfo.md:1-252]()

---

## 5. ResponseWorldList (`0x0023`)

The `ResponseWorldList` packet supplies the array of available game worlds (servers) when queried via `RequestQueryWorldList` [lobby/Protocol.md:77-78](), [lobby/S2C_0x0023_ResponseWorldList.md:10-14]().

### Packet Layout (`0x0023`)
```cpp
// PS2: lpkt_world_name
struct lpkt_world_name
{
    uint32_t        no;
    char            name[16];
};

// PS2: lpkt_world_list
struct packet_t
{
    uint32_t        packet_size;
    uint32_t        terminator;
    uint32_t        command;
    uint8_t         identifer[16];
    uint32_t        sumofworld;
    lpkt_world_name world_name[sumofworld];
};
```
* `sumofworld`: Total number of world records returned in the array [lobby/S2C_0x0023_ResponseWorldList.md:55-57]().
* `no`: World ID number assigned to the server [lobby/S2C_0x0023_ResponseWorldList.md:65-67]().
* `name`: Null-terminated string representing the world name (e.g., "Asura", "Bahamut") [lobby/S2C_0x0023_ResponseWorldList.md:69-71]().

Sources: [lobby/Protocol.md:77-78](), [lobby/S2C_0x0023_ResponseWorldList.md:1-100]()

---

## 6. ResponseNextLogin (`0x000B`)

The `ResponseNextLogin` packet is dispatched upon successful character selection (`RequestSelectChr`) [lobby/Protocol.md:95-96](), [lobby/S2C_0x000B_ResponseNextLogin.md:10-12](). It delivers connection parameters required for the client to disconnect from the lobby server and transition directly to the designated game world server and search (cache) server [lobby/S2C_0x000B_ResponseNextLogin.md:12-14]().

### Packet Layout (`0x000B`)
```cpp
// PS2: lpkt_next_login
struct packet_t
{
    uint32_t        packet_size;
    uint32_t        terminator;
    uint32_t        command;
    uint8_t         identifer[16];
    uint32_t        ffxi_id;
    uint32_t        ffxi_id_world;
    char            character_name[16];
    uint32_t        server_id;
    uint32_t        server_ip;
    uint32_t        server_port;
    uint32_t        cache_ip;
    uint32_t        cache_port;
};
```
* `server_ip` / `server_port`: Target World Server network endpoints [lobby/S2C_0x000B_ResponseNextLogin.md:74-80]().
* `cache_ip` / `cache_port`: Target Search/Cache Server network endpoints [lobby/S2C_0x000B_ResponseNextLogin.md:82-88]().

Sources: [lobby/Protocol.md:95-96](), [lobby/S2C_0x000B_ResponseNextLogin.md:1-100]()

---

# Page: World Server Protocol Basics

# World Server Protocol Basics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [world/Header.md](world/Header.md)
- [world/server/0x0005/README.md](world/server/0x0005/README.md)
- [world/server/0x000A/README.md](world/server/0x000A/README.md)
- [world/server/0x00B4/README.md](world/server/0x00B4/README.md)
- [world/server/0x00CA/README.md](world/server/0x00CA/README.md)
- [world/server/0x011A/README.md](world/server/0x011A/README.md)
- [world/server/0x011B/README.md](world/server/0x011B/README.md)
- [world/server/0x011C/README.md](world/server/0x011C/README.md)
- [world/server/0x011E/README.md](world/server/0x011E/README.md)
- [world/server/README.md](world/server/README.md)

</details>



## Purpose and Scope

This document details the core wire protocol used by the FFXI world server, focusing on packet header bitpacking, UDP-based connection management, chunking, compression/encryption strategies, sync validation, and the dual callback dispatch mechanism (`gcZoneRecvCallback` / `gcZoneRecvCallback2`). The world server manages high-frequency gameplay data, requiring tight bandwidth optimization and custom sequencing layered over UDP sockets.

Sources: [`world/Header.md:1-4`](), [`world/server/0x0005/README.md:52-55`]()

---

## World Packet Header Structure

Packets exchanged between the world server and the client utilize a tightly packed 4-byte aligned header structure (`packet_t`). To preserve bandwidth over legacy network constraints, the opcode (`id`) and size (`size`) are bitpacked into the first 16 bits, followed by a 16-bit synchronization counter (`sync`).

```cpp
struct packet_t
{
    uint16_t    id: 9;      // Packet Opcode (max 511 raw, client limited to 285)
    uint16_t    size: 7;    // Packet Size multiplier (multiplied by 4)
    uint16_t    sync;       // Connection sync/sequence counter
    uint8_t     data[];     // Payload
};
```

When receiving packets, the client extracts the header fields using bitwise masks and shifts:
- Opcode extraction: `id = *pkt & 0x01FF`
- Size extraction: `size = 4 * (*pkt >> 9)`

When building outgoing packets via `gcZoneSendQueSearch` and `enQueSet`, the client updates the header and enforces maximum limits (`id <= 285`, total size `260` bytes post-multiplier).

Sources: [`world/Header.md:7-84]()`

### Diagram: Packet Header Bitpacking and Parsing Flow

```mermaid
graph TD
    subcode["Code Entity Space: packet_t Parsing"]
        RawBytes["Raw Packet Stream"] --> ReadHeader["Read uint16_t Header Word"]
        ReadHeader --> ExtractId["id = *pkt & 0x01FF"]
        ReadHeader --> ExtractSize["size = 4 * (*pkt >> 9)"]
        ExtractId --> OpcodeCheck{"Opcode <= 285?"}
        ExtractSize --> SizeCheck{"Size <= 260?"}
        OpcodeCheck -- Yes --> Dispatch["Dispatch to Handler"]
        SizeCheck -- Yes --> Dispatch
    end
```

Sources: [`world/Header.md:7-84`](), [`world/server/README.md:14-34`]()

---

## Chunking, Compression, and Encryption

Due to the high-frequency nature of world server traffic, individual packets are rarely sent in isolation. Instead, the client and server aggregate multiple packets into larger chunks within local send queues before transmission.

- **Queue Processing (`FUNC_SendProc`)**: The client runs a per-frame check against `PTR_pZoneSys->PacketCnt` and `PTR_pZoneSys->ZonePtr->SendTimer` to determine when to flush queued packet chunks.
- **Rate Limiting**: Under normal latency conditions, `SendTimer` dynamically adjusts toward `PacketCnt` (default `400`), scaling up under lag conditions using packet count delta checks (`cdiff`).

Sources: [`world/server/0x0005/README.md:52-107`](), [`world/Header.md:86-90`]()

### Diagram: Send Queue and Chunking Architecture

```mermaid
graph TD
    subcode["Code Entity Space: FUNC_SendProc Queue Flow"]
        FrameTick["Game Frame Tick"] --> TimerCheck{"SendTimer Expired?"}
        TimerCheck -- Yes --> CalcDiff["cdiff = zone->ClientCnt - zone->CheckCnt"]
        CalcDiff --> LagCheck{"cdiff < -1 or > 1?"}
        LagCheck -- Yes --> IncTimer["Increase SendTimer (+50 / +3000)"]
        LagCheck -- No --> DecTimer["Decrease SendTimer toward PacketCnt"]
        IncTimer --> FlushQueue["Flush Chunked Packets via UDP Socket"]
        DecTimer --> FlushQueue
    end
```

Sources: [`world/server/0x0005/README.md:52-105`](), [`world/Header.md:86-95`]()

---

## Sync Validation and Sequence Tracking

Because the world server utilizes UDP sockets for performance, it implements custom sequence validation via the `sync` header field to detect dropped packets, lag, and desynchronization.

- **Dual Counters**: Independent sync counters track client-to-server and server-to-client directions. These counters drift naturally over time due to packet loss, lag, or ignored sends and do not operate in strict lockstep.
- **CheckCnt**: The client maintains an internal `CheckCnt` variable to ensure both communication endpoints remain aligned. If the drift exceeds safety thresholds, corrective actions are taken, or the connection is terminated ("give-up" disconnect handling).

Sources: [`world/Header.md:86-95`](), [`world/server/0x0005/README.md:76-78`]()

Sources: [`world/Header.md:86-95`]()

---

## Dual Callback Dispatch (`gcZoneRecvCallback` / `gcZoneRecvCallback2`)

Incoming world packets pass through lookup tables (`pCommandRunTbl` / `pCommandRunTbl2`) and are dispatched to registered handlers. Many packets define a dual callback architecture utilizing `gcZoneRecvCallback` and `gcZoneRecvCallback2` (or corresponding handler slots in handler name tables) to split processing logic across distinct client subsystems.

- **Handler 1 (Primary / Debug / Base State)**: Often maps to primary packet processing, entity state updates, or basic debug visualization (`RecvCharPc`, `RecvItemAttr`, `RecvGm`).
- **Handler 2 (Secondary / Subsystem Integration)**: Often maps to complex UI window controllers, specialized trade/inspection state managers (`CTkTrade::TkRecvItemTradeReq`, `CTkInspect::RecvBazar`), or secondary calculations.

For instance, packet `0x00CA` (`GP_SERV_COMMAND_INSPECT_MESSAGE`) uses both `RecvInspectMessage` (to calculate race/title formatting) and `CTkInspect::RecvBazar` (to populate bazaar message buffers).

Sources: [`world/server/README.md:14-54`](), [`world/server/0x00CA/README.md:6-96`]()

### Diagram: Incoming Packet Dispatch and Dual Callback Routing

```mermaid
graph TD
    subcode["Code Entity Space: Dual Callback Dispatch Flow"]
        RecvUDP["UDP Packet Inbound"] --> ParseHdr["Parse id & size"]
        ParseHdr --> LookupTbl["Lookup pCommandRunTbl / pCommandRunTbl2"]
        LookupTbl --> PrimaryCB["gcZoneRecvCallback / Handler 1"]
        LookupTbl --> SecondaryCB["gcZoneRecvCallback2 / Handler 2"]
        PrimaryCB --> StateUpdate["Update Core Zone / Entity State"]
        SecondaryCB --> UIUpdate["Update Window / Subsystem Buffers"]
    end
```

Sources: [`world/server/README.md:14-54`](), [`world/server/0x00CA/README.md:87-96`]()

---

# Page: World Server-to-Client Packets (GP_SERV_COMMAND_*)

# World Server-to-Client Packets (GP_SERV_COMMAND_*)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [world/server/0x00B4/README.md](world/server/0x00B4/README.md)
- [world/server/0x00CA/README.md](world/server/0x00CA/README.md)
- [world/server/0x011A/README.md](world/server/0x011A/README.md)
- [world/server/0x011B/README.md](world/server/0x011B/README.md)
- [world/server/0x011C/README.md](world/server/0x011C/README.md)
- [world/server/0x011E/README.md](world/server/0x011E/README.md)
- [world/server/README.md](world/server/README.md)

</details>



Server-to-client world packets (`GP_SERV_COMMAND_*`) comprise opcodes ranging from `0x0005` to `0x011E`. These packets drive all real-time updates in the world simulation, including entity spawning, movement interpolation, combat execution, inventory modifications, chat distribution, and configuration synchronization.

The following architecture diagram illustrates how raw incoming world packets are routed from the low-level network stream into specific command handlers within the client runtime:

```mermaid
graph TD
    Net["WorldServerStream"] -->|RawPacketBuffer| Callback["gcZoneRecvCallback"]
    Callback -->|CommandLookup| Table["pCommandRunTbl"]
    Table -->|0x000A| RecvLogIn["RecvLogIn"]
    Table -->|0x000D| RecvCharPc["RecvCharPc"]
    Table -->|0x0017| RecvStdChat["RecvStdChat"]
    Table -->|0x00B4| RecvConf["RecvConf"]
```
Sources: `world/server/README.md:16-54`

---

## 3.1. Session, Zoning and Entity Updates

Session and zoning packets govern the transition of players across world boundaries, zone loading states, and the authoritative tracking of Player Characters (PCs) and Non-Player Characters (NPCs). These opcodes handle synchronization parameters when entering or leaving zones (`0x0005`-`0x000B`) and manage entity lifecycle insertions, updates, and removals (`0x000D`, `0x000E`, `0x0011`).

For detailed structure layouts and reversing notes, see [Session, Zoning and Entity Updates](#3.1).

Sources: `world/server/README.md:16-24`

---

## 3.2. Chat, Messages and GM Commands

Chat and messaging opcodes handle text communication across standard channels (say, shout, link shell, party), system messages (`0x0009`), TELLs, TALKs, and Game Master broadcasts or command executions (`0x0012`, `0x0013`). These packets interact closely with client-side text buffers and DAT-based message string tables.

For detailed structure layouts and reversing notes, see [Chat, Messages and GM Commands](#3.2).

Sources: `world/server/README.md:19-28`, `world/server/README.md:42-45`

---

## 3.3. Combat and Actions

Combat opcodes handle the complex calculations of `GP_SERV_COMMAND_BATTLE2` (`0x0028`), which coordinates action selection, targeting, main-to-calculation passes, and combat results (`MainToCalc`, `BattleTarget`, `BattleResult`). They also control status effects, weapon skill animations, procs, reacts, and skillchains alongside related action notification opcodes (`0x0057`, `0x0063`).

For detailed structure layouts and reversing notes, see [Combat and Actions](#3.3).

Sources: `world/server/README.md:43-48`

---

## 3.4. Inventory, Shops and Trading

Inventory management, container limits (`0x001C` `GP_SERV_COMMAND_ITEM_MAX`), item attributes, trades (`0x0021`-`0x0025`), and NPC shop interactions (`0x003C`-`0x003F`) are driven by this packet group. They synchronize local inventory slots with server-side authoritative item structures.

For detailed structure layouts and reversing notes, see [Inventory, Shops and Trading](#3.4).

Sources: `world/server/README.md:31-40`

---

## 3.5. Bazaar, Auction House and Economy

Economy-focused opcodes handle player bazaars, shopping observers (`0x0106`, `0x0108`), auction house listings, bids, history logs, and guild merchant transactions. 

For detailed structure layouts and reversing notes, see [Bazaar, Auction House and Economy](#3.5).

Sources: `world/server/README.md:1-54`

---

## 3.6. Character, Configuration and Social Systems

This category encompasses job and mastery definitions (`0x001B`), client configuration state (`0x00B4` `GP_SERV_COMMAND_CONFIG`), chat filters (`SAVE_CONF`), inspect and bazaar commentary displays (`0x00CA` `GP_SERV_COMMAND_INSPECT_MESSAGE`), as well as party, linkshell, and search packets (`0x0067`, `0x0075`, `0x0082`-`0x0086`).

The mapping between configuration systems and their target server callbacks is represented below:

```mermaid
graph TD
    Subsys["Configuration & Social Modules"] --> ConfPkt["GP_SERV_COMMAND_CONFIG"]
    Subsys --> InspPkt["GP_SERV_COMMAND_INSPECT_MESSAGE"]
    ConfPkt --> H1["FsChatFilterServerCallback"]
    ConfPkt --> H2["RecvConf"]
    InspPkt --> H3["RecvInspectMessage"]
    InspPkt --> H4["CTkInspect::RecvBazar"]
```
Sources: `world/server/0x00B4/README.md:5-6`, `world/server/0x00CA/README.md:5-6`

For detailed structure layouts and reversing notes, see [Character, Configuration and Social Systems](#3.6).

Sources: `world/server/0x00B4/README.md:1-150`, `world/server/0x00CA/README.md:1-96`

---

## 3.7. Modern and Extended Opcodes (0x00C8-0x011E)

Post-PS2 era additions and extended mechanics utilize opcodes in the `0x00C8`-`0x011E` range. These include features such as Records of Eminence, Monstrosity, job emotes and sit chairs (`0x011A` `jobemotes_t`), style lock verification (`0x011B`, `0x011C`), and player jumping (`0x011E`).

```cpp
// Example: GP_SERV_COMMAND_0x011A layout overview
struct jobemotes_t
{
    uint32_t WAR : 1;
    uint32_t MNK : 1;
    // ...
};
```
Sources: `world/server/0x011A/README.md:21-46`, `world/server/0x011B/README.md:22-33`, `world/server/0x011C/README.md:22-34`, `world/server/0x011E/README.md:19-30`

For detailed structure layouts and reversing notes, see [Modern and Extended Opcodes (0x00C8-0x011E)](#3.7).

Sources: `world/server/0x011A/README.md:1-109`, `world/server/0x011B/README.md:1-73`, `world/server/0x011C/README.md:1-67`, `world/server/0x011E/README.md:1-51`

---

# Page: Session, Zoning and Entity Updates

# Session, Zoning and Entity Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [world/Header.md](world/Header.md)
- [world/server/0x0009/README.md](world/server/0x0009/README.md)
- [world/server/0x000A/README.md](world/server/0x000A/README.md)
- [world/server/0x000B/README.md](world/server/0x000B/README.md)
- [world/server/0x000D/README.md](world/server/0x000D/README.md)
- [world/server/0x000E/README.md](world/server/0x000E/README.md)
- [world/server/0x0012/README.md](world/server/0x0012/README.md)
- [world/server/0x0013/README.md](world/server/0x0013/README.md)
- [world/server/0x0014/README.md](world/server/0x0014/README.md)
- [world/server/0x0016/README.md](world/server/0x0016/README.md)

</details>



## Purpose and Scope

This section documents the world server-to-client packets responsible for session establishment, player login, zone transitions, logout flows, and real-time entity updates (players and NPCs). The primary opcodes covered include login initialization (`0x000A`), logout and zone server handoffs (`0x000B`), PC entity updates (`0x000D`), and NPC/object entity updates (`0x000E`), supported by the underlying packet header infrastructure.

Sources: `world/Header.md:1-24]`, `world/server/0x000A/README.md:1-16]`, `world/server/0x000B/README.md:1-15]`, `world/server/0x000D/README.md:1-15]`, `world/server/0x000E/README.md:1-15]()`

---

## 1. World Packet Header and Sync Architecture

All world server packets conform to a compact header format (`packet_t`) optimized for low-bandwidth connections. The header packs the opcode (`id`), packet size (`size`), and sequence synchronization counter (`sync`) into binary structures.

```cpp
struct packet_t
{
    uint16_t    id: 9;      // PS2: ID (max 511, client limit 286)
    uint16_t    size: 7;    // PS2: Size2 (multiplied by 4, max 260)
    uint16_t    sync;       // PS2: SendCnt (UDP sequence tracking)
    uint8_t     data[];     
};
```

The client reads incoming packet headers by extracting `id = *pkt & 0x01FF` and `size = 4 * (*pkt >> 9)`. Because UDP sockets do not provide built-in ordering or delivery guarantees, the `sync` field tracks sequence progress to detect dropped or out-of-order chunks, triggering disconnections if clients desynchronize past thresholds.

Sources: `world/Header.md:7-95]()`

---

## 2. Session Initialization and Login (`0x000A`)

When a client successfully connects to a world server or completes a zone transition, the server issues `GP_SERV_COMMAND_LOGIN` (`0x000A`) to initialize the `GC_ZONE` instance and local player parameters.

```cpp
struct GP_SERV_LOGIN
{
    uint16_t                id: 9;
    uint16_t                size: 7;
    uint16_t                sync;
    GP_SERV_POS_HEAD        PosHead;            
    uint32_t                ZoneNo;             
    uint32_t                ntTime;             
    uint32_t                ntTimeSec;          
    uint32_t                GameTime;           
    uint16_t                EventNo;            
    uint16_t                MapNumber;          
    uint16_t                GrapIDTbl[9];       
    uint16_t                MusicNum[5];        
    // ... additional state, Dancer config, ConfData
};
```

The packet contains `PosHead` (position, heading, movement speeds, and initial HP), `ZoneNo`, environment timing (`GameTime`, weather parameters), graphical setup tables (`GrapIDTbl`), and the `LoginState` enumeration (`SAVE_LOGIN_STATE`).

Sources: `world/server/0x000A/README.md:1-125]()`

---

## 3. Zoning, Logout and Handoffs (`0x000B`)

The server responds to zone-line requests (`0x5B`) or explicit player logouts (`/shutdown`) via `GP_SERV_COMMAND_LOGOUT` (`0x000B`). Because zones are clustered across distinct server processes, server-to-server handoffs share identical mechanics with full disconnections.

```cpp
struct GP_SERV_LOGOUT
{
    uint16_t                id: 9;
    uint16_t                size: 7;
    uint16_t                sync;
    GP_GAME_LOGOUT_STATE    LogoutState;    
    uint8_t                 Iwasaki[16];    
    GP_GAME_ECODE           cliErrCode;     
};
```

### Logout States (`GP_GAME_LOGOUT_STATE`)
- `GP_GAME_LOGOUT_STATE_LOGOUT` (`1`): Standard termination without zone handoff.
- `GP_GAME_LOGOUT_STATE_CANCELL` (`4`): Zone request aborted; player remains in place.
- `GP_GAME_LOGOUT_STATE_TIMEOUT` (`8`): Server timeout or error condition, prompting error codes like `4006` for movement/speed violations.
- Default / Zone Handoff states: The `Iwasaki` buffer populates with a `GP_SERV_LOGOUTSUB` structure containing the target server's IPv4 address and port (`uint32_t ip`, `uint32_t port`) to reroute the client UDP socket.

Sources: `world/server/0x000B/README.md:1-127]()`

---

## 4. Entity Updates: Players (`0x000D`) and NPCs (`0x000E`)

World entities require real-time synchronization of positions, stats, and appearance flags. Packet `0x000D` (`GP_SERV_COMMAND_CHAR_PC`) handles other player characters, while `0x000E` (`GP_SERV_COMMAND_CHAR_NPC`) handles non-player characters and monsters. Both utilize modular bitfield structures (`sendflags_t`, `flags0_t` through `flags6_t`) to transmit only modified subsets of data.

```cpp
struct sendflags_t
{
    uint8_t     Position        : 1;
    uint8_t     ClaimStatus     : 1;
    uint8_t     General         : 1;
    uint8_t     Name            : 1;
    uint8_t     Model           : 1;
    uint8_t     Despawn         : 1;
    uint8_t     unused          : 2;
};
```

Client handlers `RecvCharPc` / `RecvDebugPc` (`0x000D`) and `RecvCharNpc` / `RecvDebugNpc` (`0x000E`) parse these bit flags to update spatial coordinates (`x`, `y`, `z`, `dir`), status flags, HP percentages (`Hpp`), target mappings (`BtTargetID`), and job-specific flags.

Sources: `world/server/0x000D/README.md:1-161]`, `world/server/0x000E/README.md:1-151]()`

---

## 5. System-to-Code Mapping Diagrams

### Diagram 1: Session and Zoning Flow
The following diagram connects natural language session/zoning operations to their respective C++ structures and handler functions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Client Connection / Zone-In"]
        B["Zone Transition / Handoff"]
        C["Player Logout / Shutdown"]
    end

    subgraph "Code Entity Space"
        D["RecvLogIn() --> GP_SERV_LOGIN"]
        E["RecvLogOut() --> GP_SERV_LOGOUT"]
        F["GP_SERV_LOGOUTSUB (Iwasaki IP/Port)"]
    end

    A --> D
    B --> E
    C --> E
    E --> F
```

Sources: `world/server/0x000A/README.md:1-16]`, `world/server/0x000B/README.md:1-127]()`

### Diagram 2: Entity Update Parsing Pipeline
This diagram illustrates how incoming entity streams map to client handlers and bitfield evaluation logic.

```mermaid
graph TD
    subgraph "Natural Language Space"
        G["Player Character Updates"]
        H["NPC / Monster Spawn & Status"]
    end

    subgraph "Code Entity Space"
        I["RecvCharPc() --> GP_SERV_CHAR_PC"]
        J["RecvCharNpc() --> GP_SERV_CHAR_NPC"]
        K["sendflags_t & flags0_t..6_t Bitfield Parser"]
    end

    G --> I
    H --> J
    I --> K
    J --> K
```

Sources: `world/server/0x000D/README.md:1-161]`, `world/server/0x000E/README.md:1-151]()`

---

# Page: Chat, Messages and GM Commands

# Chat, Messages and GM Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [world/server/0x0009/README.md](world/server/0x0009/README.md)
- [world/server/0x000B/README.md](world/server/0x000B/README.md)
- [world/server/0x0012/README.md](world/server/0x0012/README.md)
- [world/server/0x0013/README.md](world/server/0x0013/README.md)
- [world/server/0x0014/README.md](world/server/0x0014/README.md)
- [world/server/0x0016/README.md](world/server/0x0016/README.md)
- [world/server/0x0017/README.md](world/server/0x0017/README.md)
- [world/server/0x001B/README.md](world/server/0x001B/README.md)
- [world/server/0x0027/README.md](world/server/0x0027/README.md)

</details>



## Purpose and Scope

This document details the World Server-to-Client packet infrastructure responsible for system messaging, player chat communications, formatted notifications, deprecated chat/tell opcodes, GM broadcasting, and client-side Game Master (GM) command execution. The scope covers opcodes `0x0009`, `0x0012`, `0x0013`, `0x0014`, `0x0016`, `0x0017`, and `0x0027`, along with their associated handlers and DAT table bindings.

---

## Overview of Chat and Message Architecture

The FFXI client handles incoming textual data, system alerts, and remote commands through a series of discrete handler functions mapped inside the client network routing framework. Older protocols (`GP_SERV_COMMAND_TELL` `0x0014` and `GP_SERV_COMMAND_TALK` `0x0016`) have been deprecated and consolidated into the unified standard chat handler (`GP_SERV_COMMAND_CHAT_STD` `0x0017`).

```mermaid
graph TD
  subclass["Natural Language Space to Code Entity Space"]
  A["Server Packet Stream"] --> B{"OpCode Dispatch"}
  B -->|"0x0009"| C["RecvMessage\nworld/server/0x0009/README.md"]
  B -->|"0x0017"| D["RecvStdChat\nworld/server/0x0017/README.md"]
  B -->|"0x0027"| E["RecvMessageTalkNumWork2\nworld/server/0x0027/README.md"]
  B -->|"0x0012"| F["RecvGm\nworld/server/0x0012/README.md"]
  B -->|"0x0013"| G["RecvGmCommand\nworld/server/0x0013/README.md"]
  B -->|"0x0014"| H["RecvMessageTell\nworld/server/0x0014/README.md"]
  B -->|"0x0016"| I["RecvMessageTalk\nworld/server/0x0016/README.md"]
```
*Sources: [world/server/0x0009/README.md:1-148](), [world/server/0x0017/README.md:1-157](), [world/server/0x0027/README.md:1-160](), [world/server/0x0012/README.md:1-60](), [world/server/0x0013/README.md:1-152](), [world/server/0x0014/README.md:1-77](), [world/server/0x0016/README.md:1-72]() *

---

## General Purpose System Messages: `GP_SERV_COMMAND_MESSAGE` (`0x0009`)

The `GP_SERV_COMMAND_MESSAGE` packet (`0x0009`) is dispatched by the server to instruct the client to load and render system messages utilizing game data files [world/server/0x0009/README.md:13]().

### Packet Layout

```cpp
struct GP_SERV_MESSAGE
{
    uint16_t    id: 9;
    uint16_t    size: 7;
    uint16_t    sync;

    uint32_t    UniqueNo;   
    uint16_t    ActIndex;   
    uint16_h    MesNo;      
    uint8_t     Attr;       
    uint8_t     Data[];     
};
```
*Sources: [world/server/0x0009/README.md:21-33]()*

### Key Processing Rules

* **Attribute Check**: The client verifies `Attr & 0x10`. If set, it checks blacklist status via `FUNC_gcCheckBlackID(packet->UniqueNo)`. If blacklisted, the packet is ignored [world/server/0x0009/README.md:63-72]().
* **Data Parsing**: The `Data` buffer contains variable-length formatting keys (e.g., `CasUniqueNo`, `TarUniqueNo`, `Para0`-`Para3`, `Mode`, `string2`, `string3`) parsed using `strstr` wrappers and converted via `atoi` or custom copying [world/server/0x0009/README.md:80-132]().
* **DAT Dependencies**: Messages map to language-specific DAT files:
  * Japanese: `7030` (`\ROM\27\75.DAT`) [world/server/0x0009/README.md:143]()
  * English: `7031` (`\ROM\27\76.DAT`) [world/server/0x0009/README.md:144]()

Sources: [world/server/0x0009/README.md:1-148]()

---

## Standard Chat and Communication: `GP_SERV_COMMAND_CHAT_STD` (`0x0017`)

The `GP_SERV_COMMAND_CHAT_STD` packet (`0x0017`) handles all principal chat channels (`/say`, `/shout`, `/tell`, `/party`, `/linkshell`, `/yell`, etc.) [world/server/0x0017/README.md:13-91]().

### Packet Layout

```cpp
struct GP_SERV_CHAT_STD
{
    uint16_t    id: 9;
    uint16_t    size: 7;
    uint16_t    sync;

    uint8_t     Kind;       
    uint8_t     Attr;       
    uint16_t    Data;       
    uint8_t     sName[15];  
    uint8_t     Mes[];      
};
```
*Sources: [world/server/0x0017/README.md:21-33]()*

### Chat Modes (`Kind`)

* `0x00`: Say (`/say`) [world/server/0x0017/README.md:55]()
* `0x01`: Shout (`/shout`) [world/server/0x0017/README.md:56]()
* `0x03`: Tell (`/tell`) [world/server/0x0017/README.md:58]()
* `0x04`: Party (`/party`) [world/server/0x0017/README.md:59]()
* `0x05` / `0x1B` / `0x1E`: Linkshell channels [world/server/0x0017/README.md:60,82,85]()
* `0x0C`: GM Prompt (dialog window with options) [world/server/0x0017/README.md:67,138-143]()
* `0x1A`: Yell (`/yell`) [world/server/0x0017/README.md:81]()
* `0x21`: Unity (`/unity`) [world/server/0x0017/README.md:88]()
* `0x22` / `0x23`: Assist channels (`/assistj`, `/assiste`) [world/server/0x0017/README.md:89-90]()

Sources: [world/server/0x0017/README.md:1-157]()

---

## Formatted Message Workloads: `GP_SERV_COMMAND_TALKNUMWORK2` (`0x0027`)

The `GP_SERV_COMMAND_TALKNUMWORK2` packet (`0x0027`) is a fixed-size (`0x0070`) structure used to display structured, indexed messages with numeric and string substitution parameters [world/server/0x0027/README.md:1-13]().

### Packet Layout

```cpp
struct GP_SERV_TALKNUMWORK2
{
    uint16_t    id: 9;
    uint16_t    size: 7;
    uint16_t    sync;

    uint32_t    UniqueNo;   
    uint16_t    ActIndex;   
    uint16_t    MesNum;     
    uint16_t    Type;       
    uint8_t     Flags;      
    uint8_t     padding0F;  
    uint32_t    Num1[4];    
    uint8_t     String1[32];
    uint8_t     String2[16];
    uint32_t    Num2[8];    
};
```
*Sources: [world/server/0x0027/README.md:21-37]()*

### Parsing Logic

* `MesNum`: Contains the message number (`pkt->MesNum & 0x7FFF`) and an override flag (`pkt->MesNum & 0x8000`) that bypasses `ActIndex`/`UniqueNo` entity validation [world/server/0x0027/README.md:60-68]().
* Name Resolution: Utilizes `FUNC_SearthMonNameIndex` or `FUNC_SearthPcNameIndex` based on entity flags and `String2` overrides [world/server/0x0027/README.md:130-149]().

Sources: [world/server/0x0027/README.md:1-160]()

---

## Deprecated Message Handlers: `GP_SERV_COMMAND_TELL` (`0x0014`) and `GP_SERV_COMMAND_TALK` (`0x0016`)

Both `GP_SERV_COMMAND_TELL` (`0x0014`, handled by `RecvMessageTell`) and `GP_SERV_COMMAND_TALK` (`0x0016`, handled by `RecvMessageTalk`) are deprecated [world/server/0x0014/README.md:1-15](), [world/server/0x0016/README.md:1-15]().

* **Deprecation Cause**: Vulnerabilities involving malformed auto-translate tags in older chat structures caused client crashes, prompting migration to `0x0017` [world/server/0x0014/README.md:77](), [world/server/0x0016/README.md:72]().
* **Current Status**: The client retains stub handlers that only parse raw string data for auto-translate phrase conversion [world/server/0x0014/README.md:70-75](), [world/server/0x0016/README.md:70]().

Sources: [world/server/0x0014/README.md:1-77](), [world/server/0x0016/README.md:1-72]()

---

## GM Broadcast and Command Execution: `GP_SERV_COMMAND_GM` (`0x0012`) and `GP_SERV_COMMAND_GMCOMMAND` (`0x0013`)

```mermaid
graph TD
  subclass["GM Command Execution Architecture"]
  A["Server OpCode 0x0013\nGP_SERV_COMMAND_GMCOMMAND"] --> B["RecvGmCommand"]
  B --> C{"Command Match?"}
  C -->|reqchar| D["FUNC_ReqChar\nFUNC_DebugReqCharSend"]
  C -->|poslist| E["PlayerCollisionCache\nSend Collision Chunks"]
  C -->|eventinfo| F["Entity StatusServer / Status"]
  C -->|Unknown| G["gcGmPrintSend\nEcho Available Commands"]
```
*Sources: [world/server/0x0013/README.md:1-152]()*

### `GP_SERV_COMMAND_GM` (`0x0012`)
Sent by the server to print administrative messages directly to chat via chat mode `0x0A` (internally converted to type `0xC9`) [world/server/0x0012/README.md:16,60]().

### `GP_SERV_COMMAND_GMCOMMAND` (`0x0013`)
Allows GMs to execute diagnostic commands locally on a target client (`RecvGmCommand`) [world/server/0x0013/README.md:16,60](). Supported client-side commands include:
* `reqchar`: Queries client entity states [world/server/0x0013/README.md:66,90-97]().
* `poslist`: Dumps the 4096-entry player movement collision cache to check for speed hacking or terrain clipping [world/server/0x0013/README.md:67,131-140]().
* `eventinfo`: Reports active client event states and server status [world/server/0x0013/README.md:68,146-152]().

Sources: [world/server/0x0012/README.md:1-60](), [world/server/0x0013/README.md:1-152]()

---

## DAT Message Tables and Client Processing

System text formatting is driven by client-side table lookups and DAT resources (`\ROM\27\75.DAT` and `\ROM\27\76.DAT`) [world/server/0x0009/README.md:143-144](). Parsed items populate temporary structures like `SYSMES` before invocation of `PutSystemMessage` [world/server/0x0009/README.md:146]().

Sources: [world/server/0x0009/README.md:1-148]()

---

# Page: Combat and Actions

# Combat and Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [world/server/0x0028/README.md](world/server/0x0028/README.md)
- [world/server/0x0028/Reversing.md](world/server/0x0028/Reversing.md)
- [world/server/0x0057/README.md](world/server/0x0057/README.md)
- [world/server/0x0063/README.md](world/server/0x0063/README.md)

</details>



This page details section 3.3 of the XiPackets documentation, covering the server-to-world action packet `GP_SERV_COMMAND_BATTLE2` (`0x0028`), its internal structures (`MainToCalc`, `BattleTarget`, `BattleResult`), bit-packing mechanics, action command types, procs/reacts, and related state opcodes such as weather (`0x0057`) and multi-purpose status updates (`0x0063`).

## Purpose and Scope

In the FFXI world server protocol, combat execution, spellcasting, ability usage, item consumption, and entity interactions are communicated from the server to the client via `GP_SERV_COMMAND_BATTLE2` (`0x0028`). The client parses this packet through its internal handler function `RecvBattleCalc2` [world/server/0x0028/README.md:1-8](). Because action payloads contain complex multi-target results and variable fields, the packet leverages custom bit-packing rather than direct C-struct mapping [world/server/0x0028/Reversing.md:11-16]().

Sources: [world/server/0x0028/README.md:1-8](), [world/server/0x0028/Reversing.md:11-16]()

---

## `GP_SERV_COMMAND_BATTLE2` (`0x0028`) Structures and Data Flow

The packet is processed by the client handler `RecvBattleCalc2`, which unpacks raw bitstreams into hierarchical internal structures: `MainToCalc`, `BattleTarget`, and `BattleResult` [world/server/0x0028/README.md:46-90]().

```mermaid
title "Combat Packet Parsing and Structure Flow"

graph TD
    A["GP_SERV_COMMAND_BATTLE2 (0x0028)"] --> B["RecvBattleCalc2"]
    B --> C["MainToCalc"]
    C --> D["m_ppCasterAtel"]
    C --> E["m_uID"]
    C --> F["cmd_no & cmd_arg"]
    C --> G["BattleTarget target[64]"]
    G --> H["BattleResult result[8]"]
    H --> I["miss / kind / sub_kind / value"]
    H --> J["proc_kind / react_kind"]
```

The underlying C++ structures defined for these deserialized blocks in the client runtime are structured as follows:

```cpp
// PS2: BattleResult
struct BattleResult
{
    uint32_t        miss;           // PS2: miss
    uint16_t        kind;           // PS2: kind
    uint16_t        sub_kind;       // PS2: sub_kind
    uint16_t        info;           // PS2: info
    uint16_t        scale;          // PS2: scale
    uint32_t        value;          // PS2: value
    uint32_t        message;        // PS2: message
    uint32_t        bit;            // PS2: bit
    uint16_t        proc_kind;      // PS2: proc_kind
    uint16_t        proc_info;      // PS2: proc_info
    uint32_t        proc_value;     // PS2: proc_value
    uint16_t        proc_message;   // PS2: proc_message
    uint16_t        react_kind;     // PS2: react_kind
    uint16_t        react_info;     // PS2: react_info
    uint16_t        react_value;    // PS2: react_value
    uint16_t        react_message;  // PS2: react_message
};

// PS2: BattleTarget
struct BattleTarget
{
    XiAtelBuff**    m_ppTargetAtel; // PS2: m_ppTargetAtel
    uint32_t        m_uID;          // PS2: m_uID
    uint32_t        result_sum;     // PS2: result_sum
    BattleResult    result[8];      // PS2: result
};

// PS2: MainToCalc
struct MainToCalc
{
    XiAtelBuff**    m_ppCasterAtel;         // PS2: m_ppCasterAtel
    uint32_t        m_uID;                  // PS2: m_uID
    uint32_t        cmd_no;                 // PS2: cmd_no
    uint32_t        cmd_arg[1];             // PS2: cmd_arg
    uint32_t        info;                   // PS2: info
    uint32_t        res_sum;                // PS2: (New; did not exist.)
    uint32_t        trg_sum;                // PS2: trg_sum
    BattleTarget    target[64];             // PS2: target
    char            m_bMessagePutFlag[64];  // PS2: m_bMessagePutFlag
};
```

Sources: [world/server/0x0028/README.md:46-90]()

---

## Action Animation Selection, Command Numbers (`cmd_no`), and Arguments (`cmd_arg`)

The `cmd_no` field within `MainToCalc` determines what type of action is occurring and how the client should select animations, trigger sound effects, or manage casting states [world/server/0x0028/README.md:110-132]().

| `cmd_no` | Action Category | Description / State |
| :--- | :--- | :--- |
| `0` | None | No action |
| `1` | Basic Attack | Melee attack swing |
| `2` | Range Attack (Finish) | Ranged weapon hit/completion |
| `3` | Skill (Finish) | Weapon skill execution |
| `4` | Magic (Finish) | Successful spell completion (or out-of-range WS failure) |
| `5` | Item (Finish) | Item usage completion |
| `6` | Ability (Finish) | Job ability execution (e.g., Dancer Flourishes) |
| `7` | Skill (Start) | Monster skills / weapon skills start |
| `8` | Magic (Start) | Spell casting start (White, Black, Blue, Ninjutsu, Songs, Summon, Geomancy, Trust) |
| `9` | Item (Start) | Item usage start or interruption |
| `10` | Ability (Start) | Ability wind-up / start |
| `11` | Monster Skill (Finish) / Trust | Monster skill completion, Trust attacks (e.g., Shantotto melee) |
| `12` | Range Attack (Start) | Ranged attack draw/start |
| `13` | Unknown | Unused / reserved |
| `14` | Dancer Ability | Jigs, Sambas, Steps, Waltzes, Flourishes |
| `15` | Rune Fencer | Effusions and Wards |

The `cmd_arg` array interprets its contents depending on the active `cmd_no`. For example, spells use magic sub-tags (`cawh`, `cabk`, `canj`, `caso`, etc.), while weapon skills and items store their respective resource IDs [world/server/0x0028/README.md:133-162]().

Sources: [world/server/0x0028/README.md:110-162]()

---

## Procs, Reacts, and Skillchains Handling

Each `BattleResult` structure contains fields dedicated to secondary effects accompanying an action:
- **Procs (`proc_kind`, `proc_info`, `proc_value`, `proc_message`)**: Handles secondary activations such as Enspells, drain effects, additional damage attributes, or Samba triggers [world/server/0x0028/README.md:58-61]() [world/server/0x0028/README.md:30]().
- **Reacts (`react_kind`, `react_info`, `react_value`, `react_message`)**: Manages retaliatory triggers like elemental spikes, damage-return shields, or counter-attacks [world/server/0x0028/README.md:62-65]() [world/server/0x0028/README.md:31]().

```mermaid
title "BattleResult Proc and React Pipeline"

graph TD
    A["BattleTarget target[64]"] --> B["BattleResult result[8]"]
    B --> C["Primary Result (value, message, miss)"]
    B --> D["Proc System (proc_kind, proc_value)"]
    B --> E["React System (react_kind, react_value)"]
    D --> F["Client Animation: Enspells / Drains"]
    E --> G["Client Animation: Spikes / Retaliation"]
```

Sources: [world/server/0x0028/README.md:30-31](), [world/server/0x0028/README.md:58-65]()

---

## Reversing Notes: Bit Packing and Alignment Constraints

Because raw action packets make extensive use of bit-packing to reduce bandwidth over legacy dial-up connections, `GP_SERV_COMMAND_BATTLE2` cannot be cast directly to a C++ structure [world/server/0x0028/Reversing.md:17-83](). 

The client enforces hard caps to bound memory usage:
- Maximum targets per packet: `64` [world/server/0x0028/Reversing.md:85]()
- Maximum results per target: `8` [world/server/0x0028/Reversing.md:85]()

Without bit-packing, a fully saturated packet could consume up to `22,528` bytes; packed bitstreams compress this down to `7,680` bytes [world/server/0x0028/Reversing.md:87](). Developers must manually deserialize bit fields, taking care to avoid compiler-induced padding or alignment mismatches when reconstructing `MainToCalc` instances [world/server/0x0028/Reversing.md:15-16]().

Sources: [world/server/0x0028/Reversing.md:11-105]()

---

## Related Environmental and Status Opcodes (`0x0057` and `0x0063`)

Combat state is often supported by ambient environmental updates and secondary character advancement packets.

### Weather (`0x0057`)
The `GP_SERV_COMMAND_WEATHER` (`0x0057`) packet (`S -> C`, size `0x000C`) configures active zone weather and elemental overlay icons [world/server/0x0057/README.md:1-10]().

```cpp
struct GP_SERV_WEATHER
{
    uint16_t    id: 9;
    uint16_t    size: 7;
    uint16_t    sync;

    uint32_t    StartTime;          // PS2: StartTime
    uint16_t    WeatherNumber;      // PS2: WeatherNumber
    uint16_t    WeatherOffsetTime;  // PS2: WeatherOffsetTime
};
```
The `WeatherNumber` maps directly to elemental tags (e.g., `0x04` `dryw` for Fire x1, `0x06` `rain` for Water x1, up to dark/light animations) [world/server/0x0057/README.md:51-78]().

### Multi-Purpose Status and Monstrosity Data (`0x0063`)
Packet `0x0063` (`S -> C`, variable size) delivers merit points, job points, homepoints, status icons, and Monstrosity progression data (`monstrosity1_t` and `monstrosity2_t`) [world/server/0x0063/README.md:1-53](). Sub-types (`pkt_type`) partition data payloads, such as merit/limit thresholds (`type = 0x02`) or job point entry updates (`type = 0x05`) which invoke `zone->PointsSys.JobPointsFunc` [world/server/0x0063/README.md:42-78]() [world/server/0x0063/README.md:220-235]().

Sources: [world/server/0x0057/README.md:1-31](), [world/server/0x0063/README.md:1-53]()

---

# Page: Inventory, Shops and Trading

# Inventory, Shops and Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [world/server/0x001C/README.md](world/server/0x001C/README.md)
- [world/server/0x001E/README.md](world/server/0x001E/README.md)
- [world/server/0x001F/README.md](world/server/0x001F/README.md)
- [world/server/0x0020/README.md](world/server/0x0020/README.md)
- [world/server/0x0021/README.md](world/server/0x0021/README.md)
- [world/server/0x0022/README.md](world/server/0x0022/README.md)
- [world/server/0x0023/README.md](world/server/0x0023/README.md)
- [world/server/0x0024/README.md](world/server/0x0024/README.md)
- [world/server/0x0025/README.md](world/server/0x0025/README.md)
- [world/server/0x002D/README.md](world/server/0x002D/README.md)
- [world/server/0x002E/README.md](world/server/0x002E/README.md)
- [world/server/0x0032/README.md](world/server/0x0032/README.md)
- [world/server/0x0033/README.md](world/server/0x0033/README.md)
- [world/server/0x003C/README.md](world/server/0x003C/README.md)
- [world/server/0x003D/README.md](world/server/0x003D/README.md)
- [world/server/0x003E/README.md](world/server/0x003E/README.md)
- [world/server/0x003F/README.md](world/server/0x003F/README.md)

</details>



## Purpose and Scope
This section documents the server-to-client packets responsible for inventory management, container limitations (`ITEM_MAX`), shop transactions (open, list, buy, sell), and item trading systems. These packets govern how items are stored, synchronized across containers (such as inventory, storage, wardrobes, and lockers), priced, traded between players, and bought or sold via NPCs.

---

## Container Limits and Item State (`0x001C`, `0x001E`-0x0020)

The client maintains container bounds and attributes through specific server-to-client synchronization packets.

### Container Capacity (`GP_SERV_COMMAND_ITEM_MAX` - `0x001C`)
Sent via `world/server/0x001C/README.md`, this packet (`GP_SERV_ITEM_MAX`) informs the client of the character's container sizes and active capacity limits via the game client function `gcItemMaxSpaceGet` [world/server/0x001C/README.md:21-51](). Each container holds up to 81 slots, where the first slot is reserved for tracking gil [world/server/0x001C/README.md:52].

| Index | Container | Access Rules / Details |
| ---: | --- | --- |
| `0` | `Inventory` | Always accessible [world/server/0x001C/README.md:94]. |
| `1` | `Mog Safe` | `!MogCheck()` [world/server/0x001C/README.md:95]. |
| `2` | `Storage` | Always accessible; uses `ItemNum2` for furniture layout checks [world/server/0x001C/README.md:80,96]. |
| `3` | `Temporary` | Zone dependent [world/server/0x001C/README.md:97]. |
| `4` | `Locker` | Locked when `pGlobalNowZone->ItemSys.ItemNum2[4] == 0` [world/server/0x001C/README.md:98]. |
| `5` | `Satchel` | `pGlobalNowZone->ItemSys.ItemNum[5] >= 30u` [world/server/0x001C/README.md:99]. |
| `6` | `Sack` | `!gcItemMaxSpaceGet(6)` [world/server/0x001C/README.md:100]. |
| `7-17` | `Case`, `Wardrobe 1-8`, `Recycle` | Controlled by server extension codes (`SrvExCode2`) and container space checks [world/server/0x001C/README.md:101-111]. |

### Item List and Update Packets
- **`GP_SERV_COMMAND_ITEM_NUM` (`0x001E`)**: Managed by `RecvItemNum`, updates a specific item's quantity, container category, index, and lock flag [world/server/0x001E/README.md:5-31]().
- **`GP_SERV_COMMAND_ITEM_LIST` (`0x001F`)**: Managed by `RecvItemList`, populates or updates an item slot within a container [world/server/0x001F/README.md:5-33]().
- **`GP_SERV_COMMAND_ITEM_ATTR` (`0x0020`)**: Managed by `RecvItemAttr`, populates extended item attributes (`Attr`) such as augments, charges, cooldown timers, and trials information [world/server/0x0020/README.md:5-34]().

Sources: [world/server/0x001C/README.md](), [world/server/0x001E/README.md](), [world/server/0x001F/README.md](), [world/server/0x0020/README.md]()

---

## Shop Protocols (`0x003C`-`0x003F`)

NPC shop transactions proceed through a dedicated sequence of initialization, item listing, appraisal, purchase, and sale packets.

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Server as "World Server"
    
    Note over Client,Server: "Shop Interaction Flow"
    Server->>Client: GP_SERV_COMMAND_SHOP_OPEN (0x003E)
    Server->>Client: GP_SERV_COMMAND_SHOP_LIST (0x003C)
    Client->>Server: Player selects item to buy/sell
    Server->>Client: GP_SERV_COMMAND_SHOP_SELL (0x003D) [Appraisal]
    Server->>Client: GP_SERV_COMMAND_SHOP_BUY (0x003F) [Purchase Confirmation]
```
Sources: [world/server/0x003C/README.md](), [world/server/0x003D/README.md](), [world/server/0x003E/README.md](), [world/server/0x003F/README.md]()

### Shop Opcode Summary
- **`GP_SERV_COMMAND_SHOP_LIST` (`0x003C`)**: Handled by `RecvShopList`, supplies variable-length item tables (`GP_SHOP`) containing item prices, IDs, required crafting skill ranks, and guild/job requirements [world/server/0x003C/README.md:5-28](). Variable packet sizing uses `FUNC_enQueAddSizeGet` [world/server/0x003C/README.md:143-153]().
- **`GP_SERV_COMMAND_SHOP_SELL` (`0x003D`)**: Handled by `RecvShopSell`, manages item appraisal (`Type = 0`) and completed sales (`Type = 1`) [world/server/0x003D/README.md:5-64]().
- **`GP_SERV_COMMAND_SHOP_OPEN` (`0x003E`)**: Handled by `RecvShopOpen`, prepares the client window to display a shop containing `ShopListNum` entries [world/server/0x003E/README.md:5-46]().
- **`GP_SERV_COMMAND_SHOP_BUY` (`0x003F`)**: Handled by `RecvShopBuy`, informs the client of a completed purchase transaction [world/server/0x003F/README.md:5-13]().

Sources: [world/server/0x003C/README.md](), [world/server/0x003D/README.md](), [world/server/0x003E/README.md](), [world/server/0x003F/README.md]()

---

## Trading and Interaction Packets (`0x0021`-`0x0025`)

Player-to-player trade exchanges and event triggers use specific coordination packets.

```mermaid
graph TD
    A[GP_SERV_COMMAND_ITEM_TRADE_REQ 0x0021] -->|Request Trade| B(Client Window Opens)
    B --> C[GP_SERV_COMMAND_ITEM_TRADE_LIST 0x0023]
    C -->|Update Trade Contents| D[GP_SERV_COMMAND_ITEM_TRADE_RES 0x0022]
    D -->|Confirm / Cancel / Complete| E[Trade Finalized]
```
Sources: [world/server/0x0021/README.md](), [world/server/0x0022/README.md](), [world/server/0x0023/README.md]()

### Key Trade and Event Opcodes
- **`GP_SERV_COMMAND_ITEM_TRADE_REQ` (`0x0021`)**: Handled by `RecvItemTradeReq`, notifies a player of an incoming trade request initiated by `UniqueNo` [world/server/0x0021/README.md:5-51]().
- **`GP_SERV_COMMAND_ITEM_TRADE_RES` (`0x0022`)**: Handled by `RecvItemTradeRes`, reports trade state changes governed by `GP_ITEM_TRADE_RES_KIND` (e.g., start, cancel, make, errors) [world/server/0x0022/README.md:5-33]().
- **`GP_SERV_COMMAND_ITEM_TRADE_LIST` (`0x0023`)**: Handled by `RecvItemTradeList`, updates the client regarding the trading partner's offered items, quantities, and extended attributes (`Attr`) [world/server/0x0023/README.md:5-85]().
- **`GP_SERV_COMMAND_EVENT` (`0x0032`)**: Handled by `RecvEventCalc`, initializes client events and calculates DAT file loading references based on zone and sub-instance numbers [world/server/0x0032/README.md:5-93]().

Sources: [world/server/0x0021/README.md](), [world/server/0x0022/README.md](), [world/server/0x0023/README.md](), [world/server/0x0032/README.md]()

---

# Page: Bazaar, Auction House and Economy

# Bazaar, Auction House and Economy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [world/server/0x004B/README.md](world/server/0x004B/README.md)
- [world/server/0x0106/README.md](world/server/0x0106/README.md)
- [world/server/0x0108/README.md](world/server/0x0108/README.md)

</details>



This page details the server-to-client opcodes and subsystems managing player-to-player commerce, including player bazaars (`0x0106`, `0x0108`), delivery boxes (`0x004B`), auction houses, and guild/merchant transaction layers within the FFXI world server protocol.

---

## 1. Bazaar Purchase and Shopping Observer Packets (`0x0106`, `0x0108`)

Player bazaars allow players to sell items directly from their inventory to other players in the game world. The server coordinates these interactions using two primary S->C packets: `GP_SERV_COMMAND_BAZAAR_BUY` (`0x0106`) and `GP_SERV_COMMAND_BAZAAR_SHOPPING` (`0x0108`) [world/server/0x0106/README.md:1-8](), [world/server/0x0108/README.md:1-9]().

### `GP_SERV_COMMAND_BAZAAR_BUY` (`0x0106`)

Sent by the server when the client attempts or completes a purchase from another player's bazaar [world/server/0x0106/README.md:11-13](). 

The packet structure uses `GP_BAZAAR_BUY_STATE` to communicate outcome status (`GP_BAZAAR_BUY_STATE_OK` or `GP_BAZAAR_BUY_STATE_ERR`) alongside the seller's name (`sName`) [world/server/0x0106/README.md:20-38]().

```cpp
enum GP_BAZAAR_BUY_STATE
{
    GP_BAZAAR_BUY_STATE_OK,
    GP_BAZAAR_BUY_STATE_ERR,
    GP_BAZAAR_BUY_STATE_END
};

struct GP_SERV_BAZAAR_BUY
{
    uint16_t            id: 9;
    uint16_t            size: 7;
    uint16_t            sync;

    GP_BAZAAR_BUY_STATE State;
    uint8_t             sName[16];
    uint8_t             padding18[4];
};
```
*Sources: [world/server/0x0106/README.md:20-38]()*

### `GP_SERV_COMMAND_BAZAAR_SHOPPING` (`0x0108`)

Sent by the server when another player opens or closes the local client's bazaar menu [world/server/0x0108/README.md:11-14](). Client handlers include `RecvShopping` and `RecvBazarShop` [world/server/0x0108/README.md:6]().

```cpp
enum GP_BAZAAR_SHOPPING_STATE
{
    GP_BAZAAR_SHOPPING_STATE_ENTER,
    GP_BAZAAR_SHOPPING_STATE_EXIT,
    GP_BAZAAR_SHOPPING_STATE_END
};

struct GP_SERV_BAZAAR_SHOPPING
{
    uint16_t                    id: 9;
    uint16_t                    size: 7;
    uint16_t                    sync;

    uint32_t                    UniqueNo;
    GP_BAZAAR_SHOPPING_STATE    State;
    uint8_t                     HideLevel;
    uint8_t                     padding0D;
    uint16_t                    ActIndex;
    uint8_t                     sName[16];
};
```
*Sources: [world/server/0x0108/README.md:20-42]()*

### Bazaar Interaction Flow

```mermaid
graph TD
    Client["ClientCLI"] -->|"C->S Buy/Interact"| Server["WorldServer"]
    Server -->|"GP_SERV_COMMAND_BAZAAR_BUY (0x0106)"| RecvBuy["RecvBuy"]
    Server -->|"GP_SERV_COMMAND_BAZAAR_SHOPPING (0x0108)"| RecvShopping["RecvShopping"]
    RecvBuy -->|"Update UI / State"| UIState["GP_BAZAAR_BUY_STATE"]
    RecvShopping -->|"Viewer Tracking"| ViewerState["GP_BAZAAR_SHOPPING_STATE"]
```
*Sources: [world/server/0x0106/README.md:1-14](), [world/server/0x0108/README.md:1-14]()*

---

## 2. Delivery Box and Postal System (`0x004B`)

The delivery box system (`GP_SERV_COMMAND_PBX_RESULT`, opcode `0x004B`) manages item deliveries, auction house returns, and player-to-player mailing [world/server/0x004B/README.md:1-13](). Client requests are processed via `RecvReqPostReplyCommon` [world/server/0x004B/README.md:5-7]().

### Packet Layout & Commands

The variable-sized packet reports box status, command results, and postal contents using command IDs ranging from `COM_WORK` (`0x01`) to `COM_POSTAL_CLOSE` (`0x0F`) [world/server/0x004B/README.md:20-116]().

```cpp
struct GP_SERV_PBX_RESULT
{
    uint16_t    id: 9;
    uint16_t    size: 7;
    uint16_t    sync;

    uint8_t     Command;
    int8_t      BoxNo;
    int8_t      PostWorkNo;
    int8_t      ItemWorkNo;
    int32_t     ItemStacks;
    int8_t      Result;
    int8_t      ResParam1;
    int8_t      ResParam2;
    int8_t      ResParam3;
    uint32_t    Represent[1];
};
```
*Sources: [world/server/0x004B/README.md:20-38]()*

### Postal Containers (`BoxNo`)

The `BoxNo` field determines which container context the client is addressing:
* `1`: `zone->PostSys.PostBoxCli_inc` (Incoming post box) [world/server/0x004B/README.md:126]()
* `2`: `zone->PostSys.PostBoxCli_out` (Outgoing post box) [world/server/0x004B/README.md:127]()

### Result Codes

Negative values represent error states that trigger client-side chat messages or UI warnings [world/server/0x004B/README.md:150-154](). Common states include:
* `0xFF` (`ON_REQUEST`): No message [world/server/0x004B/README.md:157]()
* `0xFE` (`BOX_FULL`): Delivery box full [world/server/0x004B/README.md:158]()
* `0xFA` (`LIMITED`): "Please try again in a little while." [world/server/0x004B/README.md:162]()

### Economy Subsystem Interaction

```mermaid
graph TD
    ClientBox["ClientDeliveryUI"] -->|"Request Post/Delivery Action"| RecvReqPostReplyCommon["RecvReqPostReplyCommon"]
    RecvReqPostReplyCommon -->|"Validate Container"| BoxNoEval["BoxNo (1: Inc, 2: Out)"]
    BoxNoEval -->|"Process Command"| CommandEval["GP_SERV_COMMAND_PBX_RESULT (0x004B)"]
    CommandEval -->|"Return Status/Error"| ClientBox
```
*Sources: [world/server/0x004B/README.md:5-13](), [world/server/0x004B/README.md:123-128]()`

---

# Page: Character, Configuration and Social Systems

# Character, Configuration and Social Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [world/server/0x0017/README.md](world/server/0x0017/README.md)
- [world/server/0x001B/README.md](world/server/0x001B/README.md)
- [world/server/0x0027/README.md](world/server/0x0027/README.md)
- [world/server/0x0067/README.md](world/server/0x0067/README.md)
- [world/server/0x0075/README.md](world/server/0x0075/README.md)
- [world/server/0x0082/README.md](world/server/0x0082/README.md)
- [world/server/0x0084/README.md](world/server/0x0084/README.md)
- [world/server/0x0086/README.md](world/server/0x0086/README.md)
- [world/server/0x00A0/README.md](world/server/0x00A0/README.md)
- [world/server/0x00AA/README.md](world/server/0x00AA/README.md)
- [world/server/0x00B4/README.md](world/server/0x00B4/README.md)
- [world/server/0x00CA/README.md](world/server/0x00CA/README.md)
- [world/server/0x011A/README.md](world/server/0x011A/README.md)
- [world/server/0x011B/README.md](world/server/0x011B/README.md)
- [world/server/0x011C/README.md](world/server/0x011C/README.md)
- [world/server/0x011E/README.md](world/server/0x011E/README.md)
- [world/server/README.md](world/server/README.md)

</details>



This page documents the world server-to-client packets responsible for managing character progression (job levels and mastery), client configuration and chat filters (`SAVE_CONF`), inspection/bazaar displays, core chat routing, guild operations, spell data synchronization, and party/battlefield tracking. These systems govern how the client renders user profiles, social communications, and economy interactions.

---

## 1. Character Job, Mastery and Profile Data (`0x001B`)

The server transmits character job progression, job levels, and mastery rankings via opcode `0x001B` [world/server/0x001B/README.md:1-12](). This packet includes a partial copy of internal client data structures like `GP_MYROOM_DANCER`, job mastery flags, and encumbrance bitmasks [world/server/0x001B/README.md:27-36]().

### Packet Structure & Implementation
The packet layout incorporates base job-level allocations combined with newer mastery structures [world/server/0x001B/README.md:19-37](). Key components include:
- `dancer`: A byte array mirroring parts of `GP_MYROOM_DANCER`, tracking main/sub jobs, job level arrays (`job_lev`), base parameters (`bp_base`), and adjusted parameters (`bp_adj`) [world/server/0x001B/README.md:55-76]().
- `encumbrance`: Bit flags restricting or locking equipment slots and stats [world/server/0x001B/README.md:85-89]().
- `mastery_rank`: Character mastery rank (0–10, retail capped at 8) [world/server/0x001B/README.md:110-116](). Values above 10 wrap around while cycling through display flags [world/server/0x001B/README.md:116-120]().
- `job_mastery_flags` & `job_mastery_levels`: Bitflags and byte arrays indicating unlocked job masteries [world/server/0x001B/README.md:125-135]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    Packet0x001B["GP_SERV_COMMAND_0x001B"] --> DancerStruct["GP_MYROOM_DANCER"]
    DancerStruct --> JobLevels["job_lev[16]"]
    Packet0x001B --> MasteryRank["mastery_rank"]
    Packet0x001B --> MasteryFlags["job_mastery_flags"]
    MasteryRank --> StatusProfileMenu["Status -> Profile UI"]
    MasteryFlags --> JobMasteryCheck["Job Mastery Validation"]

    subnls["Natural Language Space"]
    subcode --> subnls
```
*Figure 1: Data flow bridging packet `0x001B` fields to client UI representation.*

Sources: `[world/server/0x001B/README.md:1-135]()`

---

## 2. Client Configuration, Chat Filters and `SAVE_CONF` (`0x00B4`)

Configuration options, feature flags, and granular chat log filters are synchronized from the server using `GP_SERV_COMMAND_CONFIG` (`0x00B4`) [world/server/0x00B4/README.md:1-14]().

### Chat Filter Bitfields and `SAVE_CONF`
The configuration payload contains the `SAVE_CONF` structure, which wraps boolean toggles and two 32-bit chat filter bitfields (`MassageFilter` and `MassageFilter2`) [world/server/0x00B4/README.md:94-125](). 

- **`SAVE_CONF` Toggles**: Includes flags like `InviteFlg`, `AwayFlg`, `AnonymityFlg`, `MentorFlg`, `NewAdventurerOffFlg`, and language preferences [world/server/0x00B4/README.md:97-119]().
- **`filters1_t` (`MassageFilter`)**: Controls log filters for Say, Shout, Emotes, attacks by you/party/allies/others/foes, synthesis results, and lot results [world/server/0x00B4/README.md:21-55]().
- **`filters2_t` (`MassageFilter2`)**: Governs filter rules for campaign data, spam detection flags for tells/shouts, job emotes, yell, alter egos, and assist channels [world/server/0x00B4/README.md:58-92]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    Packet0x00B4["GP_SERV_COMMAND_CONFIG (0x00B4)"] --> RecvConf["RecvConf() Handler"]
    RecvConf --> FilterCallback["FsChatFilterServerCallback()"]
    FilterCallback --> SaveConf["SAVE_CONF Struct"]
    SaveConf --> Filter1["filters1_t (MassageFilter)"]
    SaveConf --> Filter2["filters2_t (MassageFilter2)"]

    subnls["Natural Language Space: Chat Log Visibility Control"]
    Filter1 --> subnls
    Filter2 --> subnls
```
*Figure 2: Dispatch and processing flow for configuration and chat filters.*

Sources: `[world/server/0x00B4/README.md:1-150]()`

---

## 3. Inspection, Titles, and Bazaar Messages (`0x00CA`)

When a player inspects another entity, the server returns `GP_SERV_COMMAND_INSPECT_MESSAGE` (`0x00CA`) [world/server/0x00CA/README.md:1-13]().

### Structure and Handlers
- `sInspectMessage`: A 123-byte buffer holding the target's bazaar message split across three 40-character lines padded with spaces (`0x20`) without null terminators [world/server/0x00CA/README.md:21-53]().
- `BazaarFlag` & `MyFlag`: Indicate bazaar availability and whether the inspecting player is inspecting themselves [world/server/0x00CA/README.md:28-29, 54-65]().
- `DesignationNo`: The equipped title index, mapped directly to regional DAT files (`ROM\180\77.DAT` for JP, `ROM\180\78.DAT` for NA) [world/server/0x00CA/README.md:32, 80-84]().

This packet is processed by two separate client handlers:
1. `RecvInspectMessage`: Resolves the target's race (`Race`) for gender-specific title strings and prints the title using `DesignationNo` (skipped if inspecting self) [world/server/0x00CA/README.md:66-70, 89-92]().
2. `CTkInspect::RecvBazar`: Populates the bazaar comment window utilizing `MyFlag` [world/server/0x00CA/README.md:93-95]().

Sources: `[world/server/0x00CA/README.md:1-95]()`

---

## 4. Chat Infrastructure (`0x0017`, `0x0027`)

Main chat transmission and formatted DAT-driven system dialogs are handled via standard chat (`0x0017`) and `TALKNUMWORK2` (`0x0027`) packets.

### Standard Chat (`0x0017`)
`GP_SERV_COMMAND_CHAT_STD` unifies all standard chat modes (Say, Shout, Tell, Party, Linkshell, Emote, Yell, Unity, Assist) [world/server/0x0017/README.md:1-14, 55-90](). 
- `Kind`: Determines message channel mode [world/server/0x0017/README.md:47-51]().
- `Attr`: Sets message attributes (e.g., `0x01` prefixes `[GM]`, `0x08` denotes formatted text) [world/server/0x0017/README.md:94-105]().
- `Data`: Optional type-specific payload (e.g., sender zone ID for Yell, mastery/mentor status for Assist channels) [world/server/0x0017/README.md:106-118]().
- Special GM Prompt handling (`Kind: 0x0C`) parses quoted string blocks inside `Mes` to render interactive GM dialogs that auto-respond via secret tells [world/server/0x0017/README.md:138-157]().

### Formatted System Messages (`0x0027`)
`GP_SERV_COMMAND_TALKNUMWORK2` displays localized string and numeric tables loaded from client DAT files [world/server/0x0027/README.md:11-13]().
- `MesNum`: Bitmasked value where `pkt->MesNum & 0x7FFF` specifies the message ID and `pkt->MesNum & 0x8000` bypasses entity validation flags and changes sender name resolution [world/server/0x0027/README.md:60-70]().
- Handlers query names dynamically via `FUNC_SearthMonNameIndex` (for NPCs/mobs) or `FUNC_SearthPcNameIndex` (for PCs) based on `UniqueNo` [world/server/0x0027/README.md:132-149]().

Sources: `[world/server/0x0017/README.md:1-157](), [world/server/0x0027/README.md:1-160]()`

---

## 5. Guild Systems (`0x0082`, `0x0084`, `0x0086`)

Guild interactions utilize specialized packets to handle store inventory, open/closed schedules, purchases, and sales.

| OpCode | Command Name | Handlers | Description |
| --- | --- | --- | --- |
| `0x0082` | `GP_SERV_COMMAND_GUILD_BUY` | `gcRecvGuildBuy`, `RecvGuildBuy` | Notifies client of completed or failed item purchase [world/server/0x0082/README.md:1-13]() |
| `0x0084` | `GP_SERV_COMMAND_GUILD_SELL` | `gcRecvGuildSell`, `RecvGuildSell` | Notifies client of completed or failed item sale to guild vendor [world/server/0x0084/README.md:1-13]() |
| `0x0086` | `GP_SERV_COMMAND_GUILD_OPEN` | `gcRecvGuildOpen`, `YkWndGuildMain::RecvGuildOpen` | Controls guild store accessibility, opening/closing hours, and holidays [world/server/0x0086/README.md:1-13]() |

- **Guild Open/Close (`0x0086`)**: Encodes operational status (`Stat`: `0` open, `1` closed after-hours, `2` holiday). When closed after-hours, the `Time` bitfield is parsed to calculate opening and closing hour offsets [world/server/0x0086/README.md:45-97]().
- **Guild Trade Transactions (`0x0082`/`0x0084`)**: Uses `ItemNo`, `Count`, and `Trade` error codes to print localized messaging regarding inventory locks, stock limits, and partial purchases [world/server/0x0082/README.md:20-89](), [world/server/0x0084/README.md:20-79]().

Sources: `[world/server/0x0082/README.md:1-101](), [world/server/0x0084/README.md:1-79](), [world/server/0x0086/README.md:1-123]()`

---

## 6. Group Mapping, Magic Data and Battlefield Content (`0x00AA`, `0x00A0`, `0x0075`)

### Magic Data Synchronization (`0x00AA`)
`GP_SERV_COMMAND_MAGIC_DATA` synchronizes the client's known spells via `MagicDataTbl`, a 128-byte bitfield array copied directly into `PTR_pGlobalNowZone->MagicSys` [world/server/0x00AA/README.md:1-53](). The client validates spell access via `FUNC_gcMagicDataGet()` [world/server/0x00AA/README.md:55-67]().

### Party Map Tracking (`0x00A0`)
`GP_SERV_COMMAND_MAP_GROUP` broadcasts party member coordinates (`UniqueID`, `zone`, `x`, `y`, `z`) so the client can render real-time party indicators on the zone map [world/server/0x00A0/README.md:1-34]().

### Battlefield and Content Tracking (`0x0075`)
Used for advanced battle content (Delve, Domain Invasion, Skirmish), packet `0x0075` configures timers, arena boundary fencing (`FenceX`, `FenceY`, `FenceRadius`, `FenceRotation`), and UI scoreboards based on `Mode` and `Flags` [world/server/0x0075/README.md:11-140](). Fencing color index maps to DAT files (`ROM\322\125.DAT` or `ROM\338\74.DAT`) requiring an entity refresh via `XiSkeletonActor::Setup` [world/server/0x0075/README.md:144-159]().

Sources: `[world/server/0x00AA/README.md:1-67](), [world/server/0x00A0/README.md:1-34](), [world/server/0x0075/README.md:1-179]()`

---

# Page: Modern and Extended Opcodes (0x00C8-0x011E)

# Modern and Extended Opcodes (0x00C8-0x011E)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [world/client/0x00C1/README.md](world/client/0x00C1/README.md)
- [world/server/0x008C/README.md](world/server/0x008C/README.md)
- [world/server/0x008E/README.md](world/server/0x008E/README.md)
- [world/server/0x00B4/README.md](world/server/0x00B4/README.md)
- [world/server/0x00C9/README.md](world/server/0x00C9/README.md)
- [world/server/0x00CA/README.md](world/server/0x00CA/README.md)
- [world/server/0x00CC/README.md](world/server/0x00CC/README.md)
- [world/server/0x00D3/README.md](world/server/0x00D3/README.md)
- [world/server/0x00DD/README.md](world/server/0x00DD/README.md)
- [world/server/0x00DF/README.md](world/server/0x00DF/README.md)
- [world/server/0x00E2/README.md](world/server/0x00E2/README.md)
- [world/server/0x00E6/README.md](world/server/0x00E6/README.md)
- [world/server/0x011A/README.md](world/server/0x011A/README.md)
- [world/server/0x011B/README.md](world/server/0x011B/README.md)
- [world/server/0x011C/README.md](world/server/0x011C/README.md)
- [world/server/0x011E/README.md](world/server/0x011E/README.md)
- [world/server/README.md](world/server/README.md)

</details>



## Purpose and Scope

This page documents the post-PS2 server-to-client (S->C) world opcodes ranging from `0x00C8` to `0x011E`. These opcodes represent modern features added after the original PlayStation 2 hardware cycle, including expanded party synchronization, Monstrosity, Ballista/PvP telemetry, link-shell/inspect updates, job emotes, sit chairs (`0x011A`), lockstyle (`0x011B`, `0x011C`), and jump mechanics (`0x011E`). 

Because the original PS2 client architecture lacked fields for these systems, many of these packets repurpose historical padding bytes or introduce entirely new variable-length structures parsed by modern client handlers.

---

## 1. Extended Social, Inspection, and Linkshell Opcodes

Modern extensions to inspection and communication protocols use dedicated opcodes to transmit rich client metadata, bazaar data, and titles.

### Inspection and Bazaar Messages (`0x00CA`)

The `GP_SERV_COMMAND_INSPECT_MESSAGE` packet (`0x00CA`) updates the client when examining another player, populating bazaar comments, race flags, and equipped titles (`DesignationNo`) [world/server/0x00CA/README.md:1-14]().

```cpp
struct GP_SERV_INSPECT_MESSAGE
{
    uint16_t    id: 9;
    uint16_t    size: 7;
    uint16_t    sync;

    uint8_t     sInspectMessage[123];   // Bazaar message (3 lines of 40 chars)
    uint8_t     BazaarFlag  : 1;        // Bazaar availability flag
    uint8_t     MyFlag      : 1;        // Local player check flag
    uint8_t     Race        : 6;        // Player race / gender ID for DAT titles
    uint8_t     sName[16];              // Examined player name
    uint32_t    DesignationNo;          // Title index into ROM DAT files
};
```
[world/server/0x00CA/README.md:20-34]()

The client registers two handlers for this opcode: `RecvInspectMessage` to parse titles against ROM DAT title tables, and `CTkInspect::RecvBazar` to populate the bazaar window [world/server/0x00CA/README.md:87-95]().

### Linkshell Message Operations (`0x00CC`)

The `GP_SERV_COMMAND_LINKSHELL_MESSAGE` packet (`0x00CC`) handles responses to `/lsmes` and `/linkshell2mes` commands, transmitting authorization levels, timestamps, modifier names, and compressed linkshell names [world/server/0x00CC/README.md:1-118]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["RecvComlinkMessage"] --> B["opType Switch Dispatch"]
    B -->|"opType 1"| C["ComlinkCallback1 / Error Handling"]
    B -->|"opType 2"| D["FromCompressStr() Decode Name"]
    D --> E["ComlinkCallback2() Populate UI"]
```
*Figure 1: Linkshell Packet Flow Bridge to Code Entities*

Sources: `world/server/0x00CA/README.md`, `world/server/0x00CC/README.md`

---

## 2. Configuration, State, and Group Management

Modern group management opcodes (`0x00DD`, `0x00DF`, `0x00E2`) and configuration packets (`0x00B4`) accommodate level synchronization, master job progression, and open mog house states.

### Configuration and Chat Filters (`0x00B4`)

The `GP_SERV_COMMAND_CONFIG` packet (`0x00B4`) populates client state flags, configuration bytes, and bitfield chat filters via `SAVE_CONF` [world/server/0x00B4/README.md:1-13]().

```cpp
struct SAVE_CONF
{
    uint8_t     InviteFlg           : 1;
    uint8_t     AwayFlg             : 1;
    uint8_t     AnonymityFlg        : 1;
    uint8_t     Language            : 2;
    uint8_t     unknown05           : 3;
    uint8_t     unknown08           : 1;
    uint8_t     unknown09           : 1;
    uint8_t     unknown10           : 1;
    uint8_t     SysMesFilterLevel   : 2;
    uint8_t     unknown13           : 1;
    uint8_t     AutoTargetOffFlg    : 1;
    uint8_t     AutoPartyFlg        : 1;
    uint8_t     unknown16           : 8;
    uint8_t     MentorUnlockedFlg   : 1;    // Post-PS2 addition
    uint8_t     MentorFlg           : 1;    // Post-PS2 addition
    uint8_t     NewAdventurerOffFlg : 1;    // Post-PS2 addition
    uint8_t     DisplayHeadOffFlg   : 1;    // Post-PS2 addition
    uint8_t     unknown28           : 1;
    uint8_t     RecruitFlg          : 1;
    uint8_t     unused              : 2;
    filters1_t  MassageFilter;
    filters2_t  MassageFilter2;
    uint16_t    PvpFlg;                     // Post-PS2 addition
    uint8_t     AreaCode;                   // Post-PS2 addition
};
```
[world/server/0x00B4/README.md:94-125]()

### Group Updates and Mog House States (`0x00DD`, `0x00DF`, `0x00E2`)

Party synchronization packets (`GP_SERV_COMMAND_GROUP_LIST` at `0x00DD`, `GP_SERV_COMMAND_GROUP_ATTR` at `0x00DF`, and `GP_SERV_COMMAND_GROUP_LIST2` at `0x00E2`) extend original PS2 party structures with master job levels, exemplar flags, and mog house visitor permissions (`MoghouseFlg`) [world/server/0x00DF/README.md:1-46](), [world/server/0x00DD/README.md:1-62](), [world/server/0x00E2/README.md:1-62]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["RecvGroupList / RecvGroupList2"] --> B["GP_SERV_GROUP_LIST Structure Parsing"]
    B --> C["GP_GROUP_ATTR GAttr Bitfield Read"]
    C --> D["LevelSyncFlg & MoghouseFlg Evaluation"]
    D --> E["Master Job & Exemplar Flag Extraction"]
```
*Figure 2: Group Packet Processing Flow*

Sources: `world/server/0x00B4/README.md`, `world/server/0x00DD/README.md`, `world/server/0x00DF/README.md`, `world/server/0x00E2/README.md`

---

## 3. Ballista, PvP, and Specialized Activity Opcodes (`0x00E6`)

Packet `0x00E6` handles player-versus-player (PvP) subsystems, specifically Ballista scoreboards, rook scouting (`/scout`), and match phase transitions [world/server/0x00E6/README.md:1-16]().

### Packet Modes (`0x00E6`)

| Mode | Purpose | Implementation Notes |
| --- | --- | --- |
| `0` | Unhandled Fall-Through | Exits handler safely without modifications [world/server/0x00E6/README.md:59]() |
| `1` | Unknown State Update | Updates two internal global variables (debug/legacy) [world/server/0x00E6/README.md:60]() |
| `2` | General Scoreboard Update | Populates `PetraCount`, `Score[3]`, `Scoreboard[2]`, and `Flammes` [world/server/0x00E6/README.md:61]() |
| `3` | Rook Locator Response | Triggered by local `/scout` command to locate nearest Rook [world/server/0x00E6/README.md:62]() |

```cpp
struct packet_t
{
    uint16_t    id: 9;
    uint16_t    size: 7;
    uint16_t    sync;

    uint16_t    Flags   : 6;
    uint16_t    Mode    : 10;
    uint16_t    padding06;
    int32_t     PetraCount;
    int32_t     Score[3];
    int32_t     Scoreboard[2];
    uint8_t     MatchPoints[3];
    uint8_t     MatchSet;
    uint32_t    Flammes;
    int32_t     FlammeFlg;
};
```
[world/server/0x00E6/README.md:116-133]()

Sources: `world/server/0x00E6/README.md`

---

## 4. Modern Additions: Emotes, Lockstyle, and Jump (`0x011A`-`0x011E`)

The high-end opcode range contains specialized packets for client animations, visual gear locking, and terrain traversal.

### Job Emotes and Sit Chairs (`0x011A`)
* **Opcode:** `0x011A`
* **Purpose:** Controls extended job-specific emotes, expression states, and interactive sit-chair states across zone entities.
* **Client Handling:** Maps animation frame indexes and seating anchor offsets for player characters.

### Lockstyle Opcodes (`0x011B`, `0x011C`)
* **Opcodes:** `0x011B`, `0x011C`
* **Purpose:** Transmits visual equipment override sets (Lockstyle) applied over active gear statistics.
* **Client Handling:** Instructs the renderer to swap model display items without altering underlying inventory attribute containers.

### Jump Traversal (`0x011E`)
* **Opcode:** `0x011E`
* **Purpose:** Server confirmation and broadcast packet for client-initiated jump actions (`/jump`).
* **Client Handling:** Synchronizes vertical arc physics, velocity vectors, and landing animation triggers for entities performing terrain elevation changes.

Sources: `world/server/0x011A/README.md`, `world/server/0x011B/README.md`, `world/server/0x011C/README.md`, `world/server/0x011E/README.md`

---

# Page: World Client-to-Server Packets (GP_CLI_COMMAND_*)

# World Client-to-Server Packets (GP_CLI_COMMAND_*)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [world/client/0x0073/README.md](world/client/0x0073/README.md)
- [world/client/0x0096/README.md](world/client/0x0096/README.md)
- [world/client/0x0102/README.md](world/client/0x0102/README.md)
- [world/client/0x010B/README.md](world/client/0x010B/README.md)
- [world/client/0x010E/README.md](world/client/0x010E/README.md)
- [world/client/0x011D/README.md](world/client/0x011D/README.md)
- [world/client/README.md](world/client/README.md)

</details>



## Purpose and Scope

This page provides a high-level overview of all World Client-to-Server (`C -> S`) packets (`GP_CLI_COMMAND_*`). These opcodes govern player-initiated interactions, state changes, telemetry, and system actions transmitted from the Final Fantasy XI client to the World server. Symbol names and structures are recovered from PS2 beta symbols and documented under `world/client/` [world/client/README.md:1-79]().

For detailed analysis, structures, and field breakdowns, refer to the themed child sections below.

---

## 4.1. Session, Movement and Entity Requests

The session and movement packet group handles client initialization, connection verification, periodic telemetry, spatial updates, and character state requests upon entering a zone. 

Core opcodes in this category include:
- `GP_CLI_COMMAND_LOGIN` (`0x000A`) and `GP_CLI_COMMAND_LOGOUT` (`0x000B`) for session lifecycle [world/client/README.md:16-17]().
- `GP_CLI_COMMAND_GAMEOK` (`0x000C`) confirming zone-in completion [world/client/README.md:18]().
- `GP_CLI_COMMAND_POS` (`0x0015`) transmitting precise player coordinates, rotation, and movement states [world/client/README.md:22]().
- `GP_CLI_COMMAND_MAPRECT` (`0x005E`) requesting map visibility and regional coordinate boundaries [world/client/README.md:62]().

For details, see [Session, Movement and Entity Requests](#4.1).

Sources: `world/client/README.md:16-62`

---

## 4.2. Player Actions and Combat Requests

Player actions such as spellcasting, weapon skills, job abilities, and menu selections are coordinated via centralized action dispatch packets. 

The primary driver is `GP_CLI_COMMAND_ACTION` (`0x001A`), which packs target specifiers, action IDs, and sub-buffers (`ActionID`/`ActionBuf`) to inform the server of desired combat or interaction behavior [world/client/README.md:25](). Related support packets handle inventory dumps, friend verification, and state confirmation during active combat routines (`0x001B`, `0x0028`) [world/client/README.md:26-30]().

For details, see [Player Actions and Combat Requests](#4.2).

Sources: `world/client/README.md:25-30`

---

## 4.3. Items, Trade, Shops and Synthesis

Inventory management, container updates, trading workflows, NPC shop interactions, and synthesis requests are managed within this packet range. 

A notable packet in this subset is `GP_CLI_COMMAND_COMBINE_ASK` (`0x0096`), which transmits crafting ingredients, crystal selection, and inventory slot references. Due to client limitations, material stacks are flattened into up to 8 ingredient slots, and a lightweight packet hash (`HashNo`) is calculated to prevent simple tampering [world/client/0x0096:12-113]().

```mermaid
graph TD
    Title["Synthesis Request Flow to _GP_COMBINE_ASK"]
    Client["Client Craft UI"] -->|Flatten 8 slots & Crystal| CombineAsk["GP_CLI_COMMAND_COMBINE_ASK (0x0096)"]
    CombineAsk -->|Sort item IDs & calculate HashNo| HashLogic["_GP_COMBINE_ASK::HashNo"]
    HashLogic -->|Transmit packet| Server["World Server Handler"]

    style Title fill:none,stroke:none
```

For details, see [Items, Trade, Shops and Synthesis](#4.3).

Sources: `world/client/README.md:31-43`, `world/client/0x0096/README.md:12-113`

---

## 4.4. Social, Group and Search Systems

Social coordination relies on group management packets, search comments, friend lists, and blacklists. Party and alliance adjustments are handled via opcodes like `GP_CLI_COMMAND_GROUP_CHANGE` (`0x0073`), which processes structural modifications across party, linkshell, and alliance systems using specific identifiers (`UniqueNo`, `ActIndex`, `Kind`) [world/client/0x0073:15-72]().

For details, see [Social, Group and Search Systems](#4.4).

Sources: `world/client/README.md:68-79`, `world/client/0x0073/README.md:15-72`

---

## 4.5. Mog House, Key Items and Quests

Personal housing layouts, storage container grids, key item flags, and progression systems like Records of Eminence reward redemptions are handled in this category. For example, reward claims for completed Records of Eminence objectives are transmitted using packet `0x010E`, sending a normalized `ObjectiveId` [world/client/0x010E:12-47]().

For details, see [Mog House, Key Items and Quests](#4.5).

Sources: `world/client/README.md:66`, `world/client/0x010E/README.md:12-47`

---

## 4.6. Modern Client Opcodes (0x00C0-0x011D)

Post-PS2 expansions introduced dedicated configuration and action packets for features such as Blue Mage spells, Automaton attachments, Monstrosity instincts, bazaar controls, and movement mechanics like `/jump` (`0x011D`) [world/client/0x011D:10-12]().

For instance, packet `0x0102` handles job configuration updates by applying specific index offsets (e.g., subtracting `512` for Blue Magic spells or `8192` for Automaton items) before serializing payload arrays [world/client/0x0102:12-147](). Bazaar state adjustments use packets like `GP_CLI_COMMAND_BAZAAR_CLOSE` (`0x010B`) to toggle pricing editing windows [world/client/0x010B:10-50]().

```mermaid
graph TD
    Title["Job Configuration Normalization Flow (Packet 0x0102)"]
    UI["Client UI Action"] -->|Blue Magic / Automaton / Monstrosity| Packet0102["packet_t (0x0102) Data"]
    Packet0102 -->|Subtract Normalization Offset (-512 / -8192)| NormalizedID["Normalized Spell / Item ID"]
    NormalizedID -->|Populate Slot Array| ServerInput["World Server Processing"]

    style Title fill:none,stroke:none
```

For details, see [Modern Client Opcodes (0x00C0-0x011D)](#4.6).

Sources: `world/client/0x0102/README.md:12-147`, `world/client/0x010B/README.md:10-50`, `world/client/0x011D/README.md:10-12`

---

# Page: Session, Movement and Entity Requests

# Session, Movement and Entity Requests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [world/client/0x000A/README.md](world/client/0x000A/README.md)
- [world/client/0x000B/README.md](world/client/0x000B/README.md)
- [world/client/0x000C/README.md](world/client/0x000C/README.md)
- [world/client/0x000D/README.md](world/client/0x000D/README.md)
- [world/client/0x000F/README.md](world/client/0x000F/README.md)
- [world/client/0x0011/README.md](world/client/0x0011/README.md)
- [world/client/0x0015/README.md](world/client/0x0015/README.md)
- [world/client/0x0016/README.md](world/client/0x0016/README.md)
- [world/client/0x0017/README.md](world/client/0x0017/README.md)
- [world/client/0x001A/README.md](world/client/0x001A/README.md)

</details>



## Purpose and Scope

This page documents the Client-to-Server (C->S) world opcodes responsible for session initialization, player movement telemetry, zone state verification, and entity synchronization. These packets govern the low-level lifecycle of a connected client within a world zone, starting from initial login authentication through continuous position tracking, to entity debugging and final zone-out processing.

---

## 1. Session Lifecycle and Authentication (`0x000A`-`0x000D`)

The session lifecycle manages how a client identifies itself to a world server upon zoning, confirms its readiness to receive game data, and signals termination of the network session.

### `GP_CLI_COMMAND_LOGIN` (`0x000A`)
Sent as the initial packet by the client upon connecting to a world server, establishing context for the logged-in character [world/client/0x000A/README.md:1-12](). 

Key fields include:
- `LoginPacketCheck`: A byte-sum checksum calculated across packet fields starting from `unknown08` to verify data integrity [world/client/0x000A/README.md:26-59]().
- `Ticket`: An MD5 hash generated using the client's account name and its current Blowfish cipher key [world/client/0x000A/README.md:34-125]().
- `dammyArea`: Interacts with the internal `XiInfo` system, reading values from configuration files (`info00.bin` and `info02.bin`) in the client's `SYS` directory [world/client/0x000A/README.md:38-161]().

### `GP_CLI_COMMAND_LOGOUT` (`0x000B`)
Deprecated packet originally used during the PlayStation 2 beta for advanced logout states and a removed GM command (`/zonechg`) [world/client/0x000B/README.md:10-104](). It mapped distinct logout enumerations (`GP_GAME_LOGOUT_STATE_*`) ranging from standard logouts to my-room entries and timeouts [world/client/0x000B/README.md:72-90]().

### `GP_CLI_COMMAND_GAMEOK` (`0x000C`)
Sent by the client once it completes zoning and reaches a state ready to accept streaming updates from the server [world/client/0x000C/README.md:10-12](). It contains internal states and a `DebugClientFlg` which remains `0` on retail builds [world/client/0x000C/README.md:26-54]().

### `GP_CLI_COMMAND_NETEND` (`0x000D`)
Sent by the client when it is actively tearing down its connection within a zone, typically in response to server zoning instructions [world/client/0x000D/README.md:10-12]().

```mermaid
graph TD
    subcode["Code Entity Space: Client Session Flow"]
        GCZoneInit["gcZoneInit()"] --> SetLoginState["unknown06 = 1"]
        SetLoginState --> BuildLogin["GP_CLI_LOGIN (0x000A)"]
        BuildLogin --> CheckXiInfo["XiInfoRead0() -> dammyArea"]
        CheckXiInfo --> SendServer["Socket Send"]
        SendServer --> WaitGameOk["GP_CLI_GAMEOK (0x000C)"]
        WaitGameOk --> ZoneActive["Active Game State"]
    end

    subgraph "Natural Language Space"
        N1["Client Zone Initialization"] --> N2["Login Packet Assembly"]
        N2 --> N3["Authentication & Ticket Validation"]
        N3 --> N4["Ready Signal Sent to Server"]
    end

    N1 -.-> GCZoneInit
    N2 -.-> BuildLogin
    N3 -.-> CheckXiInfo
    N4 -.-> WaitGameOk
```

Sources:
- `world/client/0x000A/README.md`
- `world/client/0x000B/README.md`
- `world/client/0x000C/README.md`
- `world/client/0x000D/README.md`

---

## 2. Movement and Telemetry (`0x0015`, `0x000F`)

Position reporting and client telemetry maintain synchronization between client-side simulation and server-side authority.

### `GP_CLI_COMMAND_POS` (`0x0015`)
Dispatched every frame by the client via `XiAtelBuff::SendCharPos` when specific state conditions are met (e.g., entity status is outside event states 28/31, flags indicate a valid render state, and position changes are non-zero) [world/client/0x0015/README.md:1-125]().

Layout attributes include:
- `x`, `z`, `y`: Local floating-point spatial coordinates or event VM positions if an event is active [world/client/0x0015/README.md:26-28, 135]().
- `MoveFlame`: Animation tracking frame counter [world/client/0x0015/README.md:30-74]().
- `GroundMode`: Telemetry flag indicating whether wallhacking/movement flags are active [world/client/0x0015/README.md:34-96]().
- `facetarget`: Target entity guide number derived from `PTR_g_pTkInputCtrl` [world/client/0x0015/README.md:36-131]().

### `GP_CLI_COMMAND_CLSTAT` (`0x000F`)
Acts as a diagnostic telemetry channel. While normally transmitting zeroed statistics blocks, severe client-side frame lagging that forces processing speed-hacks will trigger an internal counter [world/client/0x000F/README.md:1-48](). If the counter exceeds 45 ticks, the client flags the primary status value as `1`, alerting the server to race conditions or synchronization stalls [world/client/0x000F/README.md:46-49]().

Sources:
- `world/client/0x0015/README.md`
- `world/client/0x000F/README.md`

---

## 3. Entity State and Synchronization Requests (`0x0011`, `0x0016`, `0x0017`)

When discrepancies arise between local entity state caches and incoming server updates, the client employs verification packets.

### Zone Entry Confirmation (`0x0011`)
A short confirmation packet (`0x0006` total size) sent immediately upon entering a target zone, acknowledging map load completion with payload constants set to `2` and `0` [world/client/0x0011/README.md:1-53]().

### `GP_CLI_COMMAND_CHARREQ` (`0x0016`)
Requests a full entity update (`0x000E`) for an entity whose local data is missing, commonly encountered during scripted events [world/client/0x0016/README.md:1-14]().

### `GP_CLI_COMMAND_CHARREQ2` (`0x0017`)
Triggered when an incoming player (`0x000D`) or NPC (`0x000E`) entity packet reveals a mismatch between local character table entries (`zone->CharTbl[pkt->ActIndex]`) and server-provided identifiers (`UniqueNo`, `SendFlg`) [world/client/0x0017/README.md:1-76]().

```mermaid
graph TD
    subgraph "Code Entity Space: Entity Validation Loop"
        RecvEntity["Incoming 0x000D / 0x000E"] --> CheckTbl["zone->CharTbl[pkt->ActIndex]"]
        CheckTbl --> ValidateUnique["Compare chr->UniqueNo vs pkt->UniqueNo"]
        ValidateUnique -->|Mismatch Detected| CallDebug["FUNC_DebugReqCharSend()"]
        CallDebug --> DispatchReq["GP_CLI_CHARREQ2 (0x0017)"]
        ValidateUnique -->|State Valid| NormalFlow["Continue Rendering"]
    end

    subgraph "Natural Language Space"
        N1["Receive Entity Data"] --> N2["Check Local Cache Integrity"]
        N2 -->|Discrepancy Found| N3["Trigger State Correction Request"]
        N2 -->|Match Confirmed| N4["Proceed Normally"]
    end

    N1 -.-> RecvEntity
    N2 -.-> CheckTbl
    N3 -.-> CallDebug
    N4 -.-> NormalFlow
```

Sources:
- `world/client/0x0011/README.md`
- `world/client/0x0016/README.md`
- `world/client/0x0017/README.md`

---

# Page: Player Actions and Combat Requests

# Player Actions and Combat Requests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [world/client/0x000F/README.md](world/client/0x000F/README.md)
- [world/client/0x0016/README.md](world/client/0x0016/README.md)
- [world/client/0x0017/README.md](world/client/0x0017/README.md)
- [world/client/0x001A/README.md](world/client/0x001A/README.md)
- [world/client/0x001B/README.md](world/client/0x001B/README.md)
- [world/client/0x001C/README.md](world/client/0x001C/README.md)
- [world/client/0x0028/README.md](world/client/0x0028/README.md)

</details>



## Purpose and Scope
This section documents world client-to-server (`C -> S`) packets responsible for player-initiated actions, combat requests, menu interactions, and related sub-commands. The primary focus is `GP_CLI_COMMAND_ACTION` (`0x001A`), which multiplexes a wide array of game functions via an `ActionID` and an associated `ActionBuf` parameter array. Additionally, related action and state packets (`0x001B`, `0x001C`, and `0x0028`) are examined.

Sources: `world/client/0x001A/README.md:1-366`, `world/client/0x001B/README.md:1-59`, `world/client/0x001C/README.md:1-61`, `world/client/0x0028/README.md:1-60`

## `GP_CLI_COMMAND_ACTION` (`0x001A`) Packet Layout
The `GP_CLI_COMMAND_ACTION` packet has a fixed size of `0x001C` bytes and is transmitted whenever a player executes an action in the game world, ranging from combat commands to menu selections and item interactions.

```cpp
// PS2: GP_CLI_ACTION
struct GP_CLI_ACTION
{
    uint16_t    id: 9;
    uint16_t    size: 7;
    uint16_t    sync;

    uint32_t    UniqueNo;       // PS2: UniqueNo
    uint16_t    ActIndex;       // PS2: ActIndex
    uint16_t    ActionID;       // PS2: ActionID
    uint32_t    ActionBuf[4];   // PS2: ActionBuf
};
```

Sources: `world/client/0x001A/README.md:18-31`

## Action ID Classifications and Semantics
The `ActionID` field determines the type of action being requested by the client. Below is the mapping of `ActionID` values to their functional purposes.

| Id | Purpose |
| --- | --- |
| `0x00` | Talk (Interact With NPC, Trust release, Check) |
| `0x01` | Unused |
| `0x02` | Attack (`/attack`) |
| `0x03` | Cast Magic (`/magic`) |
| `0x04` | Attack Off (`/attackoff`) |
| `0x05` | Help (`/help`) |
| `0x06` | Unused |
| `0x07` | Weapon Skill (`/weaponskill`) |
| `0x08` | Unused |
| `0x09` | Job Ability (`/jobability`, `/bstpet`) |
| `0x0A` | Unused |
| `0x0B` | Homepoint Menu Response |
| `0x0C` | Assist (`/assist`) |
| `0x0D` | Raise Menu Response |
| `0x0E` | Fish (`/fish`) |
| `0x0F` | Change Target |
| `0x10` | Shoot (`/shoot`) |
| `0x11` | Chocobo Dig |
| `0x12` | Dismount (`/dismount`) |
| `0x13` | Tractor Menu Response |
| `0x14` | Set SendResRdy Flag |
| `0x15` | Quarry (`/quarry`) |
| `0x16` | Sprint (`/sprint`) |
| `0x17` | Scout (`/scout`) |
| `0x18` | Blockaid (`/blockaid`) |
| `0x19` | Monster Skill (`/monsterskill`) |
| `0x1A` | Mount (`/mount`) |

Sources: `world/client/0x001A/README.md:53-86`

## ActionBuf Parameter Semantics
The `ActionBuf` array consists of four `uint32_t` parameters whose values depend on the specific `ActionID`.

### Action Parameters - `0x00` (Talk / Interaction)
- Talking/interacting: `ActionBuf[0]` = `0x00`, `ActionBuf[3]` = `0x00`.
- Release specific Trust/Fellow: `ActionBuf[0]` = `0x01`.
- Release all Trusts: `ActionBuf[0]` = incremental `Index` starting at `0`.
- Checking an entity: `ActionBuf[0]` = `2`.

Sources: `world/client/0x001A/README.md:97-136`

### Action Parameters - `0x03` (Cast Magic)
- `ActionBuf[0]` = `SpellId`
- `ActionBuf[1]` = `PosX`
- `ActionBuf[2]` = `PosZ`
- `ActionBuf[3]` = `PosY`
*(Note: PosX, PosZ, and PosY are used for ground-targeted spells like Geomancer spells).*

Sources: `world/client/0x001A/README.md:146-156`

### Action Parameters - `0x07` (Weapon Skill)
- `ActionBuf[0]` = `SkillId` (If `SkillId >= 256`, the client adds `8192` to the value).

Sources: `world/client/0x001A/README.md:175-185`

### Action Parameters - `0x09` (Job Ability)
- `ActionBuf[0]` = `SkillId` (If category is `43` [job ability] or `44` [pet], the client subtracts `512`).

Sources: `world/client/0x001A/README.md:186-196`

### Action Parameters - `0x0B` & `0x0D` (Menu Responses)
- Homepoint Menu (`0x0B`): `ActionBuf[0]` = `StatusId` (`0` = Homepoint accepted, `1` = Monstrosity Cancel, `2` = Monstrosity Retry).
- Raise Menu (`0x0D`): `ActionBuf[0]` = `StatusId` (`0` = Raise accepted, `1` = Raise rejected).

Sources: `world/client/0x001A/README.md:197-234`

### Diagram 1: Natural Language Space to Code Entity Space (`GP_CLI_ACTION` Processing)
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["PlayerCastsSpell"] --> B["ClientPacketBuilder"]
        C["PlayerUsesWeaponSkill"] --> B
        D["MenuInteractionHomepoint"] --> B
    end

    subgraph CodeEntitySpace
        B --> E["GP_CLI_ACTION"]
        E --> F["ActionIDValidation"]
        F --> G["ActionBufParameterParsing"]
        G --> H["ServerRecvActionHandler"]
    end
```
Sources: `world/client/0x001A/README.md:10-31`, `world/client/0x001A/README.md:53-95`

## Related Action and State Opcodes (`0x001B`, `0x001C`, `0x0028`)

### `GP_CLI_COMMAND_FRIENDPASS` (`0x001B`)
Sent by the client when interacting with and purchasing world passes from vendor NPCs.
```cpp
// PS2: GP_CLI_FRIENDPASS
struct GP_CLI_FRIENDPASS
{
    uint16_t    id: 9;
    uint16_t    size: 7;
    uint16_t    sync;

    uint16_t    Para;           // PS2: Para
    uint8_t     padding06[22];  // PS2: Dammy
};
```
- `Para` values: `0` (Request begin standard world pass), `1` (Confirm standard world pass), `2` (Request gold world pass), `3` (Confirm gold world pass).

Sources: `world/client/0x001B/README.md:10-53`

### Packet `0x001C` (Unknown / Pet Ability State)
Sent by the client each time the player uses a job ability while having a pet active.
```cpp
// PS2: (New; did not exist.)
struct packet_t
{
    uint16_t    id: 9;
    uint16_t    size: 7;
    uint16_t    sync;

    uint16_t    unknown04; // PS2: (New; did not exist.) - Set to local player target index
    uint16_t    padding06; // PS2: (New; did not exist.)
    uint32_t    unknown08; // PS2: (New; did not exist.) - Set to 1
};
```

Sources: `world/client/0x001C/README.md:10-61`

### `GP_CLI_COMMAND_ITEM_DUMP` (`0x0028`)
Sent by the client when dropping an item from inventory.
```cpp
// PS2: GP_CLI_ITEM_DUMP
struct GP_CLI_ITEM_DUMP
{
    uint16_t    id: 9;
    uint16_t    size: 7;
    uint16_t    sync;

    uint32_t    ItemNum;        // PS2: ItemNum
    uint8_t     Category;       // PS2: Category
    uint8_t     ItemIndex;      // PS2: ItemIndex
    uint8_t     padding0A[2];   // PS2: (New; did not exist.)
};
```

Sources: `world/client/0x0028/README.md:10-60`

### Diagram 2: Natural Language Space to Code Entity Space (`Item Dump and Action Flow`)
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        I["PlayerDropsItem"] --> J["InventoryContainerManager"]
        K["PlayerPurchasesWorldPass"] --> L["VendorNPCInteraction"]
    end

    subgraph CodeEntitySpace
        J --> M["GP_CLI_COMMAND_ITEM_DUMP"]
        L --> N["GP_CLI_FRIENDPASS"]
        M --> O["ServerInventoryHandler"]
        N --> P["ServerVendorHandler"]
    end
```
Sources: `world/client/0x0028/README.md:10-31`, `world/client/0x001B/README.md:10-29`

---

# Page: Items, Trade, Shops and Synthesis

# Items, Trade, Shops and Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [world/client/0x002A/README.md](world/client/0x002A/README.md)
- [world/client/0x002B/README.md](world/client/0x002B/README.md)
- [world/client/0x002C/README.md](world/client/0x002C/README.md)
- [world/client/0x0032/README.md](world/client/0x0032/README.md)
- [world/client/0x0035/README.md](world/client/0x0035/README.md)
- [world/client/0x0039/README.md](world/client/0x0039/README.md)
- [world/client/0x0059/README.md](world/client/0x0059/README.md)
- [world/client/0x005E/README.md](world/client/0x005E/README.md)
- [world/client/0x0064/README.md](world/client/0x0064/README.md)
- [world/client/0x00DB/README.md](world/client/0x00DB/README.md)
- [world/client/0x00E0/README.md](world/client/0x00E0/README.md)
- [world/client/0x00FA/README.md](world/client/0x00FA/README.md)

</details>



## Purpose and Scope

This section documents the Client-to-Server (C->S) world packets responsible for inventory management, player-to-player trading, equipment alterations, merchant shop interactions, and crafting/synthesis procedures. These packets ensure synchronization of item containers, transaction validation, and crafting animation states between the FFXI client and the world server.

## Trade Requests (`GP_CLI_COMMAND_ITEM_TRADE_REQ`)

The client initiates a player-to-player trade interaction by transmitting `GP_CLI_COMMAND_ITEM_TRADE_REQ` (`0x0032`). This packet carries the target player's server identifier and entity index.

### Packet Structure

```cpp
// PS2: GP_CLI_ITEM_TRADE_REQ
struct GP_CLI_ITEM_TRADE_REQ
{
    uint16_t    id: 9;
    uint16_t    size: 7;
    uint16_t    sync;

    uint32_t    UniqueNo;   // PS2: UniqueNo
    uint16_t    ActIndex;   // PS2: ActIndex
    uint16_t    padding0A;  // PS2: dammy2
};
```

- `UniqueNo`: The server-assigned unique identifier of the target player entity [world/client/0x0032/README.md:44-47]().
- `ActIndex`: The target entity index of the player being traded with [world/client/0x0032/README.md:48-51]().
- `padding0A`: Unused padding bytes [world/client/0x0032/README.md:52-54]().

### Trade Request Data Flow

Title: Trade Request Code Entity Flow
```mermaid
sequenceDiagram
    participant Client as "Client (GP_CLI_COMMAND_ITEM_TRADE_REQ)"
    participant WorldServer as "WorldServer (RecvTradeReq)"
    participant EntityMgr as "EntityMgr (UniqueNo/ActIndex)"

    Client->>WorldServer: "0x0032 (UniqueNo, ActIndex)"
    WorldServer->>EntityMgr: "VerifyTargetEntity(UniqueNo)"
    EntityMgr-->>WorldServer: "Target Valid"
    WorldServer->>WorldServer: "InitializeTradeSession()"
```
Sources: [world/client/0x0032/README.md:1-54]()

## Synthesis and Crafting State (`GP_CLI_COMMAND_EFFECTEND`)

During the synthesis process, the client manages local crafting animations and result states. Upon completion or failure of a crafting attempt, the client transmits `GP_CLI_COMMAND_EFFECTEND` (`0x0059`) to notify the server of its local animation state.

### Packet Structure

```cpp
// PS2: GP_CLI_EFFECTEND
struct GP_CLI_EFFECTEND
{
    uint16_t    id: 9;
    uint16_t    size: 7;
    uint16_t    sync;

    uint32_t    effectpara;     // PS2: effectpara
    uint8_t     padding08[8];   // PS2: (New; did not exist.)
};
```

- `effectpara`: Indicates whether the crafting animations played successfully (`0`) or failed locally (`1`) [world/client/0x0059/README.md:43-48](). If the client fails to maintain state `44` (`CAMP`), it sets this field to `1` [world/client/0x0059/README.md:49-50]().

### Synthesis Execution Flow

Title: Synthesis State Code Entity Mapping
```mermaid
graph TD
    A["Client Crafting Loop"] --> B["PlayCraftingAnimations()"]
    B -->|Success| C["Set effectpara = 0"]
    B -->|Failure / Invalid State| D["Set effectpara = 1"]
    C --> E["GP_CLI_COMMAND_EFFECTEND (0x0059)"]
    D --> E
    E --> F["WorldServer RecvEffectEnd()"]
    F --> G["ProcessSynthesisResult()"]
```
Sources: [world/client/0x0059/README.md:1-53]()

## Inventory, Equipment, Shops, and GM Item Commands

Several legacy and administrative item packets handle container manipulation, attributes, and utility commands:

- **`ITEM_MOVE` (`0x0029`)**: Handles moving items between inventory bags, storage, and wardrobes.
- **`GP_CLI_COMMAND_ITEM_ATTR` (`0x002A`)**: A deprecated GM-related packet used with `//itemattr` to inspect or modify container item attributes [world/client/0x002A/README.md:10-19]() using `Category` and `ItemIndex` fields [world/client/0x002A/README.md:49-55]().
- **`GP_CLI_COMAMND_ITEM_LIST` (`0x0039`)**: A deprecated packet associated with the `//itemlist` GM command [world/client/0x0039/README.md:10-19]().
- **`GP_CLI_COMMAND_ITEM_PRESENT` (`0x0035`)**: A legacy GM presentation/item gifting packet [world/client/0x0035/README.md:10-19]() containing `Index`, `ReqID`, and `TakeFlg` parameters [world/client/0x0035/README.md:46-57]().

Sources: [world/client/0x002A/README.md:1-35](), [world/client/0x0035/README.md:1-60](), [world/client/0x0039/README.md:1-31]()

---

# Page: Social, Group and Search Systems

# Social, Group and Search Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [world/client/0x0038/README.md](world/client/0x0038/README.md)
- [world/client/0x0059/README.md](world/client/0x0059/README.md)
- [world/client/0x005E/README.md](world/client/0x005E/README.md)
- [world/client/0x0064/README.md](world/client/0x0064/README.md)
- [world/client/0x0073/README.md](world/client/0x0073/README.md)
- [world/client/0x0082/README.md](world/client/0x0082/README.md)
- [world/client/0x0083/README.md](world/client/0x0083/README.md)
- [world/client/0x0084/README.md](world/client/0x0084/README.md)
- [world/client/0x008C/README.md](world/client/0x008C/README.md)
- [world/client/0x0096/README.md](world/client/0x0096/README.md)
- [world/client/0x00DB/README.md](world/client/0x00DB/README.md)
- [world/client/0x00E0/README.md](world/client/0x00E0/README.md)
- [world/client/0x00FA/README.md](world/client/0x00FA/README.md)
- [world/client/0x0102/README.md](world/client/0x0102/README.md)
- [world/client/0x010B/README.md](world/client/0x010B/README.md)
- [world/client/0x010E/README.md](world/client/0x010E/README.md)
- [world/client/0x011D/README.md](world/client/0x011D/README.md)
- [world/client/README.md](world/client/README.md)

</details>



This wiki page covers the technical implementation of social, group, linkshell, search, and configuration packets sent from the client to the World server in FFXI. This includes group modification opcodes (`GROUP_CHANGE`, `GROUP_TALK`), search comment definitions (`SET_USERMSG`, `0x00E0`), client configuration synchronization (`0x00DB`), and related friend/blacklist/social infrastructure.

---

## Group, Linkshell and Party Opcodes

The FFXI client communicates group management actions—such as forming parties, changing party leadership, kicking members, or broadcasting group chat—using specific client-to-server opcodes [world/client/README.md:68-78](). 

Opcodes like `GP_CLI_COMMAND_GROUP_CHANGE` (`0x0073`) and `GP_CLI_COMMAND_GROUP_TALK` (`0x0075`) manage party state changes and communication channels [world/client/README.md:73-75](). Additional group lifecycle handlers include solicitation requests (`0x006E`), leaving (`0x006F`), breaking up (`0x0070`), striking (`0x0071`), and kicking (`0x0072`) [world/client/README.md:68-72]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        Client["FFXI Client Process"]
        GroupChange["GP_CLI_COMMAND_GROUP_CHANGE (0x0073)"]
        GroupTalk["GP_CLI_COMMAND_GROUP_TALK (0x0075)"]
        WorldServer["World Server Handler"]
    end

    subnat["Natural Language Space"]
        UI["Party Menu / Linkshell Interface"]
        Action["Invite / Kick / Party Chat"]
    end

    UI -->|"User Action"| Action
    Action -->|"Triggers"| Client
    Client -->|"Sends Packet"| GroupChange
    Client -->|"Sends Packet"| GroupTalk
    GroupChange -->|"Processed By"| WorldServer
    GroupTalk -->|"Processed By"| WorldServer
```

Sources: `world/client/README.md`

---

## Search Comments and User Messages (`0x00E0`)

The `GP_CLI_USER_MESSAGE` packet (`0x00E0`) transmits the player's search comment, installation metadata, platform identification, and expansion status to the server [world/client/0x00E0/README.md:57-70]().

### Structure Layout (`GP_CLI_USER_MESSAGE`)

- **`sMessage`**: A 128-byte array holding the search message [world/client/0x00E0/README.md:63](). Although displayed visually as three lines, it is stored linearly as a single buffer where each line occupies 40 characters, plus 3 trailing unused bytes [world/client/0x00E0/README.md:88](). Unused character entries default to space (`0x20`) [world/client/0x00E0/README.md:88]().
- **`installTime`**: A timestamp retrieved via the client function `gcCacheGetInstallTime` from `/SYS/ffxiusr.sys` [world/client/0x00E0/README.md:64,96](). If the file does not exist, the client generates a timestamp via `xiGetTime` and persists it [world/client/0x00E0/README.md:96]().
- **`platform`**: A 4-byte array holding the platform string tag (e.g., `WIN\x08` on Windows), where the final byte represents the length of the `installTime` read [world/client/0x00E0/README.md:65,106]().
- **`srvExCode` / `cliExCode`**: Bitfields mapping expansion ownership for server and client based on `expansions_t` (covering base FFXI through modern expansions) [world/client/0x00E0/README.md:20-54,66-67,112-120]().
- **`msgType`**: Categorization tag indicating whether the search comment is for EXPing, Battle Content, Missions, Item Trading, Linkshell recruitment, or general looking-for-friends [world/client/0x00E0/README.md:68,126-147]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        ClientUserMsg["GP_CLI_USER_MESSAGE (0x00E0)"]
        CacheFunc["gcCacheGetInstallTime()"]
        FileSys["/SYS/ffxiusr.sys"]
    end

    subnat["Natural Language Space"]
        SearchUI["Search Comment UI Menu"]
        InputText["User Commentary Strings"]
    end

    SearchUI -->|"Input"| InputText
    InputText -->|"Populates sMessage"| ClientUserMsg
    ClientUserMsg -->|"Queries Timestamp"| CacheFunc
    CacheFunc -->|"Reads/Writes"| FileSys
```

Sources: `world/client/0x00E0/README.md`

---

## Configuration Settings Packet (`0x00DB`)

Packet `0x00DB` is dispatched by the client when updating global configuration values, chat filters, or search languages [world/client/0x00DB/README.md:10-12]().

### Packet Fields (`packet_t`)

- **`Kind`**: Determines the payload interpretation of the `Param` field [world/client/0x00DB/README.md:28,60-64]().
  - `0`: `Param` holds `PTR_pGlobalNowZone->ConfSys.SearchLanguage` [world/client/0x00DB/README.md:68]().
  - `1`: `Param` holds bitwise party search languages (Japanese `0x01`, English `0x02`, German `0x04`, French `0x08`, Other `0x10`) [world/client/0x00DB/README.md:69,103-107]().
  - `2` / `3`: Unused generator functions in client code [world/client/0x00DB/README.md:70-71]().
- **`ConfigSys`**: Directly copies the first three configuration dwords from `PTR_pGlobalNowZone->ConfSys.Configs` [world/client/0x00DB/README.md:30,81-87]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        ConfigPacket["packet_t (0x00DB)"]
        ConfSysStruct["PTR_pGlobalNowZone->ConfSys.Configs"]
        SearchLang["SearchLanguage & Party Languages"]
    end

    subnat["Natural Language Space"]
        ConfigMenu["Config / Search Language Menu"]
        LanguageToggle["Select Language / Filters"]
    end

    ConfigMenu -->|"Toggles"| LanguageToggle
    LanguageToggle -->|"Copies Data"| ConfSysStruct
    ConfSysStruct -->|"Serializes"| ConfigPacket
    ConfigPacket -->|"Sets Param/Kind"| SearchLang
```

Sources: `world/client/0x00DB/README.md`

---

# Page: Mog House, Key Items and Quests

# Mog House, Key Items and Quests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [world/client/0x0059/README.md](world/client/0x0059/README.md)
- [world/client/0x005E/README.md](world/client/0x005E/README.md)
- [world/client/0x0064/README.md](world/client/0x0064/README.md)
- [world/client/0x0066/README.md](world/client/0x0066/README.md)
- [world/client/0x00DB/README.md](world/client/0x00DB/README.md)
- [world/client/0x00E0/README.md](world/client/0x00E0/README.md)
- [world/client/0x00F1/README.md](world/client/0x00F1/README.md)
- [world/client/0x00F6/README.md](world/client/0x00F6/README.md)
- [world/client/0x00FA/README.md](world/client/0x00FA/README.md)
- [world/client/0x00FA/left.png](world/client/0x00FA/left.png)
- [world/client/0x00FA/right.png](world/client/0x00FA/right.png)

</details>



## Purpose and Scope
This section details the world client-to-server network packets responsible for managing Mog House furnishing placement (`GP_CLI_COMMAND_MYROOM_LAYOUT`), key item viewing and notification flags (`GP_CLI_COMMAND_SCENARIOITEM`), zone and Mog House exit handling (`GP_CLI_COMMAND_MAPRECT`), and client configuration/expansion telemetry (`GP_CLI_COMMAND_SET_USERMSG`, `0x00DB`). These protocols handle client-side state persistence, coordinate transformations for furnishing grids, and progression validation.

---

## 1. Mog House Layout and Furnishing System (`0x00FA`)

The client transmits the `GP_CLI_COMMAND_MYROOM_LAYOUT` (`0x00FA`) packet when a player rearranges furnishings or exits the layout menu [world/client/0x00FA/README.md:10-12](). When exiting the layout mode completely, all fields in the packet are reset to `0` [world/client/0x00FA/README.md:88].

### Packet Structure
```cpp
struct GP_CLI_MYROOM_LAYOUT
{
    uint16_t    id: 9;
    uint16_t    size: 7;
    uint16_t    sync;

    uint16_t    MyroomItemNo;
    uint8_t     MyroomItemIndex;
    uint8_t     MyroomCategory;
    uint8_t     MyroomFloorFlg;
    uint8_t     x;
    uint8_t     y;
    uint8_t     z;
    uint8_t     v;
    uint8_t     padding0D[3];
};
```
*(Sources: [world/client/0x00FA/README.md:19-35]())*

### Grid and Wall Mapping Architecture
The Mog House utilizes a rotated off-axis grid system offset by -90 degrees [world/client/0x00FA/README.md:98]. The starting grid cell `(0, 0)` is positioned in the bottom-left corner when facing North, scaling up to the top-right corner [world/client/0x00FA/README.md:98].

- **Floor 1:** Features a `19 x 23` grid containing an unusable `8 x 18` rectangle spanning from the entry door to the room center [world/client/0x00FA/README.md:104]. Only `5` wall slots are usable [world/client/0x00FA/README.md:105].
- **Floor 2:** Unlocks a `19 x 25` open floor grid with no spatial restrictions and expands wall slots across `11` usable wall sections [world/client/0x00FA/README.md:140-143].

```mermaid
graph TD
    Client["Client GP_CLI_COMMAND_MYROOM_LAYOUT"] -->|Send OpCode 0x00FA| NetworkLayer["Network Stream"]
    NetworkLayer -->|Route to Handler| ParseLayout["Parse GP_CLI_MYROOM_LAYOUT struct"]
    ParseLayout --> ValidateFloor["Check MyroomFloorFlg & Coordinates (x,y,z,v)"]
    ValidateFloor --> UpdateDB[(World Server Mog House Database)]
    
    sub: "Code Entity Space"
    classDef code fill:#f9f,stroke:#333,stroke-width:2px;
    class ParseLayout,ValidateFloor code;
```
*Diagram: Natural Language to Code Entity Space for Mog House Layout Processing*

Sources: [world/client/0x00FA/README.md:1-181]()

---

## 2. Zone Exits and Mog House Navigation (`0x005E`)

The `GP_CLI_COMMAND_MAPRECT` (`0x005E`) packet is sent by the client upon triggering a zone line or executing a Mog House exit request [world/client/0x005E/README.md:12]. 

### Packet Structure
```cpp
struct GP_CLI_MAPRECT
{
    uint16_t    id: 9;
    uint16_t    size: 7;
    uint16_t    sync;

    uint32_t    RectID;
    float       x;
    float       y;
    float       z;
    uint16_t    ActIndex;
    uint8_t     MyRoomExitBit;
    uint8_t     MyRoomExitMode;
};
```
*(Sources: [world/client/0x005E/README.md:19-34]())*

### Exit Parameters
- **`RectID`**: Set to `zmrq` (`0x71726D7A`) when exiting a Mog House [world/client/0x005E/README.md:52].
- **`MyRoomExitBit`**: Evaluated against sub-maps or regional map numbers (`PTR_pGlobalNowZone->MyroomMapNumber`) to resolve the region ID (e.g., San d'Oria resolves to `1`, Bastok to `2`, Windurst to `3`) [world/client/0x005E/README.md:82-98].
- **`MyRoomExitMode`**: Determines specific exit choices, such as targeting adjacent area exit points or toggling between Floor 1 (`126`) and Floor 2 (`125`) [world/client/0x005E/README.md:106-125].

Sources: [world/client/0x005E/README.md:1-125]()

---

## 3. Key Items and Seen Flags (`0x0064`)

The `GP_CLI_COMMAND_SCENARIOITEM` (`0x0064`) packet updates server state when a player views a key item for the first time, clearing unread indicators [world/client/0x0064/README.md:12].

### Packet Structure
```cpp
struct GP_CLI_SCENARIOITEM
{
    uint16_t    id: 9;
    uint16_t    size: 7;
    uint16_t    sync;

    uint32_t    UniqueNo;
    uint32_t    LookItemFlag[16];
    uint16_t    ActIndex;
    uint16_t    TableIndex;
};
```
*(Sources: [world/client/0x0064/README.md:19-31]())*

### Field Semantics
- **`LookItemFlag[16]`**: Bitfield array representing viewed key items within a specific table range [world/client/0x0064/README.md:53].
- **`TableIndex`**: Offsets the target lookup range to minimize data transfer size instead of transmitting the complete global key item state [world/client/0x0064/README.md:53].

```mermaid
graph TD
    ClientUI["Client Menu: View Key Item"] -->|Trigger Seen State| BuildPacket["Construct GP_CLI_SCENARIOITEM (0x0064)"]
    BuildPacket -->|TableIndex & LookItemFlag| ServerRecv["Server Packet Handler"]
    ServerRecv --> UpdateFlags["Persist Key Item Seen Bits in Player Profile"]
    
    sub: "Code Entity Space"
    classDef code fill:#f9f,stroke:#333,stroke-width:2px;
    class BuildPacket,ServerRecv,UpdateFlags code;
```
*Diagram: Key Item Flag Synchronization Workflow*

Sources: [world/client/0x0064/README.md:1-61]()

---

## 4. Configuration, Search Messages and Expansion Telemetry (`0x00E0`, `0x00DB`)

Clients communicate configuration profiles, platform markers, search message settings, and installed expansion data through dedicated management packets.

### Search Message Packet (`0x00E0`)
The `GP_CLI_COMMAND_SET_USERMSG` packet transfers search comments, expansion bitfields, and platform information [world/client/0x00E0/README.md:12].
```cpp
struct GP_CLI_USER_MESSAGE
{
    uint16_t    id: 9;
    uint16_t    size: 7;
    uint16_t    sync;

    uint8_t     sMessage[128];
    uint32_t    installTime;
    uint8_t     platform[4];
    uint32_t    srvExCode;
    uint32_t    cliExCode;
    uint32_t    msgType;
};
```
*(Sources: [world/client/0x00E0/README.md:57-70]())*

- **`installTime`**: Read from `/SYS/ffxiusr.sys` via `gcCacheGetInstallTime` to track client setup epochs [world/client/0x00E0/README.md:94-96].
- **`srvExCode` / `cliExCode`**: Bitfields mapping expansion flags from base `Final Fantasy XI` up to modern content packs [world/client/0x00E0/README.md:22-33, 110-120].

### Configuration Preference Packet (`0x00DB`)
Packet `0x00DB` synchronizes chat filters, configuration flags, and search languages [world/client/0x00DB/README.md:12].
```cpp
struct packet_t
{
    uint16_t    id: 9;
    uint16_t    size: 7;
    uint16_t    sync;

    uint8_t     unknown04;
    uint8_t     unknown05;
    uint8_t     Kind;
    uint8_t     padding07;
    uint32_t    ConfigSys[3];
    uint32_t    padding14[4];
    uint32_t    Param;
};
```
*(Sources: [world/client/0x00DB/README.md:20-34]())*

- **`Kind`**: Determines how `Param` is interpreted (e.g., `0` for `SearchLanguage`, `1` for party search languages) [world/client/0x00DB/README.md:60-69].
- **`ConfigSys`**: Directly mirrors the first three configuration integers from `PTR_pGlobalNowZone->ConfSys.Configs` [world/client/0x00DB/README.md:81-87].

Sources: [world/client/0x00DB/README.md:1-107](), [world/client/0x00E0/README.md:1-150]()

---

# Page: Modern Client Opcodes (0x00C0-0x011D)

# Modern Client Opcodes (0x00C0-0x011D)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [world/client/0x0073/README.md](world/client/0x0073/README.md)
- [world/client/0x0096/README.md](world/client/0x0096/README.md)
- [world/client/0x009B/README.md](world/client/0x009B/README.md)
- [world/client/0x00A2/README.md](world/client/0x00A2/README.md)
- [world/client/0x00AA/README.md](world/client/0x00AA/README.md)
- [world/client/0x00AC/README.md](world/client/0x00AC/README.md)
- [world/client/0x00B5/README.md](world/client/0x00B5/README.md)
- [world/client/0x00B6/README.md](world/client/0x00B6/README.md)
- [world/client/0x00B7/README.md](world/client/0x00B7/README.md)
- [world/client/0x00BE/README.md](world/client/0x00BE/README.md)
- [world/client/0x00BF/README.md](world/client/0x00BF/README.md)
- [world/client/0x00C4/README.md](world/client/0x00C4/README.md)
- [world/client/0x00C9/README.md](world/client/0x00C9/README.md)
- [world/client/0x00CA/README.md](world/client/0x00CA/README.md)
- [world/client/0x00CB/README.md](world/client/0x00CB/README.md)
- [world/client/0x00CD/README.md](world/client/0x00CD/README.md)
- [world/client/0x00CE/README.md](world/client/0x00CE/README.md)
- [world/client/0x00CF/README.md](world/client/0x00CF/README.md)
- [world/client/0x00D1/README.md](world/client/0x00D1/README.md)
- [world/client/0x00D8/README.md](world/client/0x00D8/README.md)
- [world/client/0x00DC/README.md](world/client/0x00DC/README.md)
- [world/client/0x00DD/README.md](world/client/0x00DD/README.md)
- [world/client/0x00DE/README.md](world/client/0x00DE/README.md)
- [world/client/0x00E1/README.md](world/client/0x00E1/README.md)
- [world/client/0x00E2/README.md](world/client/0x00E2/README.md)
- [world/client/0x00E4/README.md](world/client/0x00E4/README.md)
- [world/client/0x00E9/README.md](world/client/0x00E9/README.md)
- [world/client/0x00FE/README.md](world/client/0x00FE/README.md)
- [world/client/0x0102/README.md](world/client/0x0102/README.md)
- [world/client/0x0105/README.md](world/client/0x0105/README.md)
- [world/client/0x0106/README.md](world/client/0x0106/README.md)
- [world/client/0x010A/README.md](world/client/0x010A/README.md)
- [world/client/0x010B/README.md](world/client/0x010B/README.md)
- [world/client/0x010C/README.md](world/client/0x010C/README.md)
- [world/client/0x010D/README.md](world/client/0x010D/README.md)
- [world/client/0x010E/README.md](world/client/0x010E/README.md)
- [world/client/0x0110/README.md](world/client/0x0110/README.md)
- [world/client/0x0111/README.md](world/client/0x0111/README.md)
- [world/client/0x0112/README.md](world/client/0x0112/README.md)
- [world/client/0x0113/README.md](world/client/0x0113/README.md)
- [world/client/0x0116/README.md](world/client/0x0116/README.md)
- [world/client/0x0117/README.md](world/client/0x0117/README.md)
- [world/client/0x0118/README.md](world/client/0x0118/README.md)
- [world/client/0x011B/README.md](world/client/0x011B/README.md)
- [world/client/0x011C/README.md](world/client/0x011C/README.md)
- [world/client/0x011D/README.md](world/client/0x011D/README.md)
- [world/client/README.md](world/client/README.md)

</details>



## Purpose and Scope

This section documents modern Client-to-Server (C->S) world opcodes ranging from `0x00C0` to `0x011D`. These packets were introduced in post-PS2 expansions (such as *Treasures of Aht Urhgan*, *Wings of the Goddess*, *Seekers of Adoulin*, and *Rhapsodies of Vana'diel*) to support extended job systems (Blue Mage, Puppetmaster, Monstrosity), modern economy and bazaar workflows, Records of Eminence, advanced movement mechanics like `/jump`, lockstyle configurations, and updated mini-games like fishing.

---

## 1. Extended Job Configuration (`0x0102`)

The client uses opcode `0x0102` when interacting with post-PS2 job configuration systems. This includes equipping Blue Mage spells, configuring Automaton attachments/frames for Puppetmaster, and managing Monstrosity instincts.

### Packet Layout & Normalization

The packet is fixed-size at `0x00A4` bytes [world/client/0x0102/README.md:1-8](). Depending on the active job, values within the `Data` array are normalized to fit compact protocol constraints [world/client/0x0102/README.md:52-144]().

```cpp
struct packet_t
{
    uint16_t    id: 9;
    uint16_t    size: 7;
    uint16_t    sync;
    uint8_t     Data[160];
};
```

For **Blue Mage**, spells are normalized by subtracting `512` from their raw client ID before transmission. For example, *Venom Shell* (true ID `513`) is transmitted as ID `1` [world/client/0x0102/README.md:52-75](). Un-equipping sets the primary slot to `0` while maintaining array context [world/client/0x0102/README.md:105-112]().

For **Puppetmaster (Automaton)**, equipment IDs undergo container-specific normalization [world/client/0x0102/README.md:135-144]():
- **Head & Frame:** Normalized by subtracting `8192`.
- **Attachments:** Normalized by subtracting `8448`.

```mermaid
title "Job Configuration Data Flow to Code Entities"

graph TD
    ClientAction["Client Job Menu Action"] -->|BLU Spell Change| NormBLU["Normalize ID (-512)"]
    ClientAction -->|PUP Head/Frame| NormPUP1["Normalize ID (-8192)"]
    ClientAction -->|PUP Attachment| NormPUP2["Normalize ID (-8448)"]
    
    NormBLU --> Pkt0102["packet_t (0x0102) Data Array"]
    NormPUP1 --> Pkt0102
    NormPUP2 --> Pkt0102
    
    Pkt0102 --> ServerHandler["Server RecvJobConfig Handler"]
```
*Sources: [world/client/0x0102/README.md:10-144]()*

Sources: [world/client/0x0102/README.md:1-144]()

---

## 2. Economy and Bazaar Operations (`0x0105`, `0x0106`, `0x010A`)

Player-to-player bazaar interactions utilize several dedicated opcodes in the modern range to list, inspect, purchase, and price items.

### Bazaar Request Packets

- **`GP_CLI_COMMAND_BAZAAR_LIST` (`0x0105`)**: Sent when requesting the contents of another player's bazaar [world/client/0x0105/README.md:1-12](). It contains the target player's `UniqueNo` and `ActIndex` [world/client/0x0105/README.md:18-30]().
- **`GP_CLI_COMMAND_BAZAAR_BUY` (`0x0106`)**: Sent when purchasing an item from an active bazaar [world/client/0x0106/README.md:1-12](). It specifies the `BazaarItemIndex` and the desired `BuyNum` [world/client/0x0106/README.md:18-30]().
- **`GP_CLI_COMMAND_BAZAAR_ITEMSET` (`0x010A`)**: Sent when updating a personal bazaar item price [world/client/0x010A/README.md:1-12](). Setting the price to `0` removes the item from sale [world/client/0x010A/README.md:18-56]().

| OpCode | Command Name | Size | Description |
| :--- | :--- | :--- | :--- |
| `0x0105` | `GP_CLI_COMMAND_BAZAAR_LIST` | `0x000C` | Requests bazaar inventory for a target entity [world/client/0x0105/README.md:1-9]() |
| `0x0106` | `GP_CLI_COMMAND_BAZAAR_BUY` | `0x000C` | Executes a purchase transaction against a bazaar slot [world/client/0x0106/README.md:1-9]() |
| `0x010A` | `GP_CLI_COMMAND_BAZAAR_ITEMSET` | `0x000C` | Sets or clears the sale price of an inventory item [world/client/0x010A/README.md:1-9]() |

```mermaid
title "Bazaar Buy Workflow"

graph TD
    UI["Bazaar Interface"] -->|Selects Item & Count| BuyPkt["GP_CLI_COMMAND_BAZAAR_BUY (0x0106)"]
    BuyPkt -->|BazaarItemIndex & BuyNum| ServerVal["Server Validation"]
    ServerVal -->|Deduct Gil / Transfer Item| Inventory["Player Inventory Update"]
```
*Sources: [world/client/0x0106/README.md:1-30]()*

Sources: [world/client/0x0105/README.md:1-30](), [world/client/0x0106/README.md:1-30](), [world/client/0x010A/README.md:1-56]()

---

## 3. Records of Eminence and Progression (`0x010C`, `0x010D`, `0x010E`)

Records of Eminence quest management is handled via dedicated lightweight packets (`0x010C`, `0x010D`, `0x010E`) that manage objective activation, abandonment, and reward claiming [world/client/0x010E/README.md:1-12]().

### Objective ID Normalization

All objective packets share an identical 8-byte structure containing a normalized `ObjectiveId` [world/client/0x010E/README.md:14-29]():

```cpp
struct packet_t
{
    uint16_t    id: 9;
    uint16_t    size: 7;
    uint16_t    sync;

    uint16_t    ObjectiveId;
    uint16_t    padding06;
};
```

- **Normalization Rule:** The client normalizes objective IDs by subtracting `57344` (`0xE000`) and masking the resulting value to 12 bits before transmission [world/client/0x010E/README.md:43-48]().
- **Opcodes:**
  - `0x010C`: Request to start an objective [world/client/0x010C/README.md:1-12]().
  - `0x010D`: Request to remove/cancel an active objective [world/client/0x010D/README.md:1-12]().
  - `0x010E`: Request to claim completed objective rewards [world/client/0x010E/README.md:1-12]().

Sources: [world/client/0x010C/README.md:1-29](), [world/client/0x010D/README.md:1-29](), [world/client/0x010E/README.md:1-29]()

---

## 4. Movement, Action, and Modern Mechanics (`0x00FE`, `0x0110`, `0x011D`)

### `/jump` (`0x011D`)

The `/jump` command introduced in later expansions transmits a 12-byte packet identifying the initiating entity [world/client/0x011D/README.md:1-30]():

```cpp
struct packet_t
{
    uint16_t    id: 9;
    uint16_t    size: 7;
    uint16_t    sync;

    uint32_t    UniqueNo;
    uint16_t    ActIndex;
    uint8_t     padding0A[2];
};
```

### Modern Fishing Mini-Game (`0x0110`)

Unlike legacy fishing (`0x0066`), opcode `0x0110` handles the updated interactive fishing mini-game loop [world/client/0x0110/README.md:1-14](). The `mode` parameter tracks protocol states between client and server [world/client/0x0110/README.md:63-77]():

| Mode | Purpose | Description |
| :--- | :--- | :--- |
| `2` | Request: Check Hook | Verifies if a fish has bitten after the wait timer expires [world/client/0x0110/README.md:73-97] |
| `3` | Request: End Mini-Game | Transmitted upon success, failure, timeout, or user cancellation [world/client/0x0110/README.md:74-108] |
| `4` | Request: Release | Sent after the client finishes playing its completion animation [world/client/0x0110/README.md:75-146] |
| `5` | Request: Potential Timeout | Informs the server of impending line-break timers during a difficult catch [world/client/0x0110/README.md:76-156] |

### Mog House Plant Harvesting (`0x00FE`)

`GP_CLI_COMMAND_MYROOM_PLANT_CROP` (`0x00FE`) manages mog house gardening interactions, tracking item containers, category indices, and crop discarding (`CancellFlg`) [world/client/0x00FE/README.md:1-61]().

Sources: [world/client/0x00FE/README.md:1-32](), [world/client/0x0110/README.md:1-159](), [world/client/0x011D/README.md:1-30]()

---

## 5. Synthesis and Data Integrity (`0x0096`)

`GP_CLI_COMMAND_COMBINE_ASK` (`0x0096`) is sent when initiating a craft synthesis [world/client/0x0096/README.md:1-12]().

### Ingredient Flattening & Hashing (`HashNo`)

The game limits craft recipes to 8 material slots. If a player selects multiple items from a single stack, the client flattens those selections across individual slots in the packet array [world/client/0x0096/README.md:76-80](). 

To deter basic packet tampering, the client computes a lightweight checksum (`HashNo`) after sorting ingredient IDs from lowest to highest [world/client/0x0096/README.md:82-85]():

```cpp
// Sort item IDs, normalize crystal IDs, and calculate hash:
pData->HashNo = (crystal + 3) * (pData->ItemNo[0] + 7) * (pData->Items + 5) % 0x7F;
```

```mermaid
title "Synthesis Packet Data Flow"

graph TD
    CraftUI["Crafting Window Selection"] -->|Flatten Stack Items| Flatten["Slot Array Population (Max 8)"]
    Flatten -->|Sort Item IDs & Normalize Crystal| HashCalc["Compute HashNo"]
    HashCalc --> CombineAsk["_GP_COMBINE_ASK (0x0096)"]
    CombineAsk --> ServerSynth["Server Craft Validation Handler"]
```
*Sources: [world/client/0x0096/README.md:76-113]()*

Sources: [world/client/0x0096/README.md:1-113]()

---

# Page: Reverse Engineering Methodology

# Reverse Engineering Methodology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [patch/Reversing.md](patch/Reversing.md)
- [world/server/0x0028/Reversing.md](world/server/0x0028/Reversing.md)
- [world/server/0x0057/README.md](world/server/0x0057/README.md)
- [world/server/0x0063/README.md](world/server/0x0063/README.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the reverse engineering methodology used to produce the XiPackets documentation. The documentation was compiled through clean-room analysis of the Final Fantasy XI and PlayOnline client binaries, utilizing recovered PS2 beta debug symbols, function patterns within `app.dll` and `polcore.dll`, client handler dispatch tables, and cross-references against game DAT files. 

For comprehensive technical details, consult the following child pages:
- [Client Handler Discovery and Symbol Recovery](#5.1)
- [Patch Server Reversing Notes](#5.2)

---

## Clean-Room Analysis and Binary Disassembly

The analysis relies heavily on static and dynamic disassembly of the client binaries across multiple platforms (PC, PS2). By examining internal routines, string references, and resource definitions found within client asset `DAT` files, packet structures were deduced without copying proprietary server code. Hardware tags and product identifiers (`DWU`, `DWJ`, `W20`, `W2U`, `PS2`) govern client-server compatibility during network handshakes [patch/Reversing.md:12-24]().

```mermaid
graph TD
    A["ClientBinary app.dll"] -->|Disassembly| B["FunctionPatterns"]
    C["AssetDATFiles"] -->|Cross-Reference| D["ResourceTagsAndEnums"]
    B --> E["PacketStructures"]
    D --> E
    E --> F["XiPacketsDocumentation"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: patch/Reversing.md:1-79*

---

## Client Handler Discovery and Symbol Recovery

The FFXI client manages incoming server opcodes via internal dispatch tables (`pCommandRunTbl` and `pCommandRunTbl2`). When a packet is read from the network socket, the client calculates packet sizes using parsing helpers such as `FUNC_enQueAddSizeGet` before routing the payload to specific `Recv*` handler routines (e.g., `RecvBattleCalc2` or `RecvWeather`). 

For opcodes lacking official debug symbols, the documentation adopts a standardized `(UnknownName)` placeholder convention until behavioral analysis reveals their function.

For details, see [Client Handler Discovery and Symbol Recovery](#5.1).

```mermaid
graph TD
    subgraph NetworkLayer
        S["SocketData"] -->|IncomingOpcode| P["FUNC_enQueAddSizeGet"]
    end
    subgraph DispatchTables
        P -->|Lookup| Tbl["pCommandRunTbl / pCommandRunTbl2"]
    end
    subgraph Handlers
        Tbl -->|Dispatch| H1["RecvBattleCalc2"]
        Tbl -->|Dispatch| H2["RecvWeather"]
        Tbl -->|Dispatch| H3["(UnknownName)"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Sources: patch/Reversing.md:1-79, world/server/0x0028/Reversing.md:1-10, world/server/0x0057/README.md:1-10*

---

## Patch Server Reversing Notes

The PlayOnline patch system communicates via state machines and TCP client loops residing in `app.dll` and `polcore.dll`. Main loops like `_sqPatchMain_ProcSub` and `_sqntTcpClient` coordinate version checks and file transfers [patch/Reversing.md:60-66](). Opcodes `0x0001` through `0x0008` handle status requests, file downloads, and error management through serialization functions like `_sqPatchPkt_MakeStatusRequest` and `_sqPatchPkt_CnvStatusReply` [patch/Reversing.md:70-79]().

For details, see [Patch Server Reversing Notes](#5.2).

```mermaid
graph TD
    subgraph PlayOnlineModules
        PolCore["polcore.dll"] -->|Exports| AppDll["app.dll"]
    end
    subgraph PatchStateMachines
        AppDll --> MainLoop["_sqPatchMain_ProcSub"]
        MainLoop --> TcpClient["_sqntTcpClient"]
    end
    subgraph PacketMethods
        TcpClient --> P1["_sqPatchPkt_MakeStatusRequest (0x0001)"]
        TcpClient --> P2["_sqPatchPkt_CnvStatusReply (0x0002)"]
        TcpClient --> P3["_sqPatchPkt_MakeDownLoadRequest (0x0003)"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Sources: patch/Reversing.md:1-79*

---

# Page: Client Handler Discovery and Symbol Recovery

# Client Handler Discovery and Symbol Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [world/server/0x0028/Reversing.md](world/server/0x0028/Reversing.md)
- [world/server/0x0057/README.md](world/server/0x0057/README.md)
- [world/server/0x0063/README.md](world/server/0x0063/README.md)
- [world/server/0x00B4/README.md](world/server/0x00B4/README.md)
- [world/server/0x00CA/README.md](world/server/0x00CA/README.md)
- [world/server/0x011A/README.md](world/server/0x011A/README.md)
- [world/server/0x011B/README.md](world/server/0x011B/README.md)
- [world/server/0x011C/README.md](world/server/0x011C/README.md)
- [world/server/0x011E/README.md](world/server/0x011E/README.md)
- [world/server/README.md](world/server/README.md)

</details>



This section details the reverse-engineering methodology used to map raw server opcodes to client-side handler functions (`Recv*`), the organization of the dispatch tables (`pCommandRunTbl` and `pCommandRunTbl2`), the dynamic sizing and queueing logic via `FUNC_enQueAddSizeGet`, and the symbol naming conventions applied when encountering unnamed or deprecated opcodes (`(UnknownName)`).

---

## 1. Opcode Dispatch and Handler Mapping

The FFXI client processes incoming network streams by reading a packet header, extracting the opcode identifier, and dispatching the payload to a registered handler routine. During clean-room analysis, these handlers are identified by cross-referencing PS2 debug symbols, string references, and cross-function call graphs.

Many packets maintain multiple handlers (designated as Handler Name 1 and Handler Name 2) where one handles high-level state updates and the other handles specific UI or subsystem interactions [world/server/README.md:14-38]().

```mermaid
graph TD
    IncomingStream["IncomingNetworkStream"] --> HeaderParse["HeaderParsing"]
    HeaderParse --> EnQueFunc["FUNC_enQueAddSizeGet"]
    EnQueFunc --> TableLookup["pCommandRunTbl / pCommandRunTbl2"]
    TableLookup --> Handler1["RecvLogIn"]
    TableLookup --> Handler2["RecvItemMax"]
    TableLookup --> Handler3["CTkTrade::TkRecvItemTradeReq"]
```
Sources: `world/server/README.md`

---

## 2. Command Run Tables (`pCommandRunTbl` and `pCommandRunTbl2`)

Client command routing relies on global lookup structures referred to in debug symbols as `pCommandRunTbl` and `pCommandRunTbl2`. These tables index incoming packet opcodes directly to function pointers.

- **Primary Handler (Handler Name 1):** Typically handles core game state mutations, inventory synchronization, and entity updates (e.g., `RecvItemMax`, `RecvLogIn`) [world/server/README.md:16-35]().
- **Secondary Handler (Handler Name 2):** Often represents class-scoped methods or subsystem-specific callbacks, such as `CTkTrade::TkRecvItemTradeReq` or `RecvBattleMessage` [world/server/README.md:36-44]().

```mermaid
graph TD
    OpcodeIndex["OpcodeIndex"] --> Table1["pCommandRunTbl"]
    OpcodeIndex --> Table2["pCommandRunTbl2"]
    Table1 --> PrimaryRecv["RecvItemTradeReq"]
    Table2 --> ClassRecv["CTkTrade::TkRecvItemTradeReq"]
```
Sources: `world/server/README.md`

---

## 3. Variable-Size Packet Parsing and `FUNC_enQueAddSizeGet`

Packets that do not use a fixed-size layout (such as combat action packets `0x0028` or multi-type system packets `0x0063`) require dynamic length calculation before they can be safely enqueued and processed [world/server/0x0028/Reversing.md:9-15](), [world/server/0x0063/README.md:9-35]().

The client utilizes utility functions such as `FUNC_enQueAddSizeGet` to inspect the incoming packet header or payload parameters, calculate the exact byte length required, and allocate space within the network queue buffer.

Sources: `world/server/0x0028/Reversing.md`, `world/server/0x0063/README.md`

---

## 4. Symbol Naming Conventions and `(UnknownName)`

When analyzing newer or deprecated opcodes introduced post-PS2 era (such as `0x011A`, `0x011B`, `0x011C`, and `0x011E`), official debug symbols are frequently absent. The documentation framework adopts strict nomenclature standards:

- **Command Name:** Recorded as `(Unknown)` or mapped to a recovered string tag if identified via client error logs [world/server/0x0063/README.md:5-13]().
- **Client Handler:** Marked as `(UnknownName)` or `(Unknown)` until the specific unpacking function is isolated and named via behavioral analysis [world/server/README.md:30-41]().

Sources: `world/server/README.md`, `world/server/0x0063/README.md`, `world/server/0x011E/README.md`

---

# Page: Patch Server Reversing Notes

# Patch Server Reversing Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [patch/Reversing.md](patch/Reversing.md)
- [patch/packets/README.md](patch/packets/README.md)

</details>



## Purpose and Scope

This document details the reverse-engineering findings of the PlayOnline patch protocol used across the client modules `app.dll` and `polcore.dll` [patch/Reversing.md:10](). It covers version checking mechanisms, hardware tags, product identification, hashing routines, and the underlying packet set (`0x0001` through `0x0008`) utilized during client updates and file synchronization [patch/Reversing.md:6-79](), [patch/packets/README.md:6-23]().

Sources: [patch/Reversing.md:6-11](), [patch/packets/README.md:6-23]()

---

## Architecture and Module Layout

The patch communication functionality is primarily housed within the PlayOnline module `app.dll`, with a mirrored implementation present in `polcore.dll` [patch/Reversing.md:10](). This duplication allows external processes or secondary modules to interface directly with the patch infrastructure by linking against `polcore.dll` [patch/Reversing.md:10](). 

The main execution loop relies on specific state machine handlers and thread managers, notably `_sqPatchMain_ProcSub`, `_sqntTcpClient`, and `PatchFileSys_ThreadMain` [patch/Reversing.md:60-67]().

Sources: [patch/Reversing.md:10](), [patch/Reversing.md:60-67]()

---

## Hardware Tags and Product Identification

When interacting with the patch server, the client transmits metadata identifying its target platform and application product ID [patch/Reversing.md:12-29](). 

### Hardware Tags
Hardware tags distinguish between different architectures and regional language variants:
- `DWU` / `DWJ`: Assumed debug client related [patch/Reversing.md:16-19]().
- `W20`: Windows (Japanese Client) [patch/Reversing.md:20]().
- `W2U`: Windows (English Client) [patch/Reversing.md:21]().
- `PS2`: PlayStation 2 [patch/Reversing.md:22]().

### Application Product IDs
Products are formatted as `%04d` strings in requests [patch/Reversing.md:28](). Key product entries include:
- `1`: `FINALFANTASY_XI` [patch/Reversing.md:33]()
- `2`: `TETRAMASTER` [patch/Reversing.md:34]()
- `15`: `FINALFANTASY_XI_TEST` [patch/Reversing.md:47]()

```mermaid
graph TD
    subcode["Client Runtime Space"]
        AppDll["app.dll"] --> PolCore["polcore.dll"]
        PolCore --> StateMachine["_sqPatchMain_ProcSub"]
    end
    
    submeta["Metadata Selection"]
        StateMachine --> HW["Hardware Tag: W20 / W2U / PS2"]
        StateMachine --> Prod["Product ID: 0001 (FFXI) / 0002 (TetraMaster)"]
    end

    HW --> PktGen["_sqPatchPkt_MakeStatusRequest"]
    Prod --> PktGen

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Figure 1: Module and Metadata Resolution Flow*

Sources: [patch/Reversing.md:12-55](), [patch/Reversing.md:60-64]()

---

## Patch Server Packet Set (`0x0001` - `0x0008`)

The patch protocol operates over TCP via specific packet serialization and conversion functions [patch/Reversing.md:68-79](), [patch/packets/README.md:6-23](). 

| Opcode | Direction | Function Name | Description |
| :---: | :---: | :--- | :--- |
| `0x0001` | `C -> S` | `_sqPatchPkt_MakeStatusRequest` | Initiates a version/status check request [patch/Reversing.md:73](), [patch/packets/README.md:16]() |
| `0x0002` | `S -> C` | `_sqPatchPkt_CnvStatusReply` | Parses the status and version response from the server [patch/Reversing.md:74](), [patch/packets/README.md:17]() |
| `0x0003` | `C -> S` | `_sqPatchPkt_MakeDownLoadRequest` | Requests file payload downloads for outdated data [patch/Reversing.md:75](), [patch/packets/README.md:18]() |
| `0x0004` | `S -> C` | `_sqPatchPkt_CnvSendFile` | Deserializes incoming patch file data blocks [patch/Reversing.md:76](), [patch/packets/README.md:19]() |
| `0x0005` | `S -> C` | `_sqPatchPkt_CnvError` | Handles server-side error replies [patch/Reversing.md:77](), [patch/packets/README.md:20]() |
| `0x0006` | `C -> S` | `_sqPatchPkt_MakeShutDown` | Gracefully closes the patch session connection [patch/Reversing.md:78](), [patch/packets/README.md:21]() |
| `0x0007` | `C -> S` | `_sqPatchPkt_MakeAskNewest` | Queries the server for the latest manifest or version set [patch/Reversing.md:79](), [patch/packets/README.md:22]() |
| `0x0008` | `S -> C` | `_sqPatchPkt_ReplyNewest` | Receives newest manifest/version information [patch/packets/README.md:23]() |

```mermaid
sequenceDiagram
    participant Client as app.dll / _sqntTcpClient
    participant Server as Patch Server

    Note over Client,Server: "Status and Version Check"
    Client->>Server: "0x0001 (_sqPatchPkt_MakeStatusRequest)"
    Server-->>Client: "0x0002 (_sqPatchPkt_CnvStatusReply)"

    Note over Client,Server: "Manifest Inquiry"
    Client->>Server: "0x0007 (_sqPatchPkt_MakeAskNewest)"
    Server-->>Client: "0x0008 (_sqPatchPkt_ReplyNewest)"

    Note over Client,Server: "Download & File Sync"
    Client->>Server: "0x0003 (_sqPatchPkt_MakeDownLoadRequest)"
    Server-->>Client: "0x0004 (_sqPatchPkt_CnvSendFile)"

    Note over Client,Server: "Session Termination"
    Client->>Server: "0x0006 (_sqPatchPkt_MakeShutDown)"
```
*Figure 2: Patch Protocol Packet Exchange Sequence*

Sources: [patch/Reversing.md:68-79](), [patch/packets/README.md:6-23]()

---

## Hashing and Version Checks

Integrity verification and file validation are performed using digest checks implemented by `_sqPatchPkt_GetDigest` [patch/Reversing.md:72](). Before requesting block downloads via `_sqPatchPkt_MakeDownLoadRequest` [patch/Reversing.md:75](), local files are hashed and matched against the expected version criteria delivered through `_sqPatchPkt_CnvStatusReply` [patch/Reversing.md:74]() and `_sqPatchPkt_ReplyNewest` [patch/packets/README.md:23]().

Sources: [patch/Reversing.md:72-79](), [patch/packets/README.md:23]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lobby/CharacterInfo.md](lobby/CharacterInfo.md)
- [lobby/Protocol.md](lobby/Protocol.md)
- [world/client/0x0073/README.md](world/client/0x0073/README.md)
- [world/client/0x0096/README.md](world/client/0x0096/README.md)
- [world/client/0x0102/README.md](world/client/0x0102/README.md)
- [world/client/0x010B/README.md](world/client/0x010B/README.md)
- [world/client/0x010E/README.md](world/client/0x010E/README.md)
- [world/client/0x011D/README.md](world/client/0x011D/README.md)
- [world/client/README.md](world/client/README.md)
- [world/server/0x0028/README.md](world/server/0x0028/README.md)
- [world/server/0x00B4/README.md](world/server/0x00B4/README.md)
- [world/server/0x00CA/README.md](world/server/0x00CA/README.md)
- [world/server/0x011A/README.md](world/server/0x011A/README.md)
- [world/server/0x011B/README.md](world/server/0x011B/README.md)
- [world/server/0x011C/README.md](world/server/0x011C/README.md)
- [world/server/0x011E/README.md](world/server/0x011E/README.md)
- [world/server/README.md](world/server/README.md)

</details>



This page provides technical definitions, contextual implementation details, and code pointers for core FFXI protocol jargon, macro families, data structures, and engine subsystems documented across the `XiPackets` codebase.

---

## 1. Opcodes and Protocol Macro Families

### `GP_SERV_COMMAND_*`
The macro prefix used to identify server-to-world-client packet commands [world/server/README.md:16-33](). These opcodes govern all asynchronous and synchronous state updates transmitted from the world server to connected clients, spanning IDs from `0x0005` to `0x011E`.
- **Key Files**: `world/server/README.md`

### `GP_CLI_COMMAND_*`
The macro prefix corresponding to client-to-world-server packet commands [world/client/README.md:16-30](). Recovered largely from PS2 beta debug symbols, these opcodes represent actions, telemetry, and movement requests initiated by the user.
- **Key Files**: `world/client/README.md`

### `sync`
A 16-bit packet header validation field present across world server and client packet layouts [world/client/0x0102/README.md:28-28](), [world/client/0x0096/README.md:24-24](). Used by the engine's network demuxer to verify packet alignment and stream synchronization.

Sources: `world/server/README.md`, `world/client/README.md`, `world/client/0x0102/README.md`, `world/client/0x0096/README.md`

---

## 2. Entity and Targeting Identifiers

### `UniqueNo`
The unique 32-bit server identifier assigned to every dynamic entity, non-player character (NPC), and player character (PC) within a zone [world/client/0x011D/README.md:26-26](), [world/client/0x0073/README.md:29-29](). It persists across entity updates and serves as the primary key for entity lookups.

### `ActIndex`
A 16-bit index representing an entity's slot or target index within local client memory buffers [world/client/0x011D/README.md:27-27](), [world/client/0x0073/README.md:30-30](). It links network packets directly to active actor structures (`XiAtelBuff`) in client execution tables.

### `ffxi_id`
The unique numerical identifier representing a user's content ID or persistent character entity across login and world server boundaries.

### `HideLevel`
The visibility or anonymity flag associated with a character, often manipulated via commands like `/anon` [lobby/CharacterInfo.md:196-198]() to control inspection status.

Sources: `world/client/0x011D/README.md`, `world/client/0x0073/README.md`, `lobby/CharacterInfo.md`

---

## 3. Combat and Action Structures

### `MainToCalc`
The primary internal and protocol data structure used inside `RecvBattleCalc2` (`0x0028`) to process complex combat actions, spell casting, weapon skills, and abilities [world/server/0x0028/README.md:48-89](). It aggregates caster metadata (`m_ppCasterAtel`, `m_uID`), command specifiers (`cmd_no`), and an array of target evaluation structures (`BattleTarget`).

### `cmd_no` / `cmd_arg`
Fields within `MainToCalc` defining the category of an action and its specific sub-type [world/server/0x0028/README.md:82-83](). `cmd_no` dictates whether an action is a basic attack (`1`), ranged attack (`2`), weapon skill (`3`), or spell (`4`), while `cmd_arg` holds the corresponding item, spell, or ability ID [world/server/0x0028/README.md:110-144]().

### `proc` / `react`
Sub-fields within `BattleResult` (`0x0028`) responsible for triggering secondary animation and effect triggers [world/server/0x0028/README.md:58-65](). `proc` handles secondary effects (e.g., enspells, drains), while `react` handles defensive reactive animations (e.g., spikes).

### `skillchain`
A composite combat mechanic calculated when sequential weapon skills are timed correctly. The resultant resonance and damage multipliers are transmitted via action notification packets.

```mermaid
graph TD
    A["GP_SERV_COMMAND_BATTLE2"] --> B["RecvBattleCalc2"]
    B --> C["MainToCalc"]
    C --> D["cmd_no & cmd_arg"]
    C --> E["BattleTarget"]
    E --> F["BattleResult"]
    F --> G["proc & react Effects"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for combat action processing.*

Sources: `world/server/0x0028/README.md`

---

## 4. Inventory, Items and Economy

### `Container`
An abstraction representing player inventory segments, storage lockers, satchels, or wardrobes where items and equipment are indexed.

### `GP_SHOP`
The packet family and subsystem governing NPC merchant interactions, handling shop inventory inspection, purchases, and sales requests [world/client/README.md:79-79]().

### `GuildInfo`
Metadata structures tracking guild points, daily synthesis restrictions, and guild-specific item accessibility.

Sources: `world/server/README.md`, `world/client/README.md`

---

## 5. Configuration, Housing and Client Systems

### `ConfigSys`
The client subsystem responsible for maintaining user preferences, audio settings, UI layouts, and chat filters.

### `SAVE_CONF`
The packed configuration structure embedded in `GP_SERV_CONFIG` (`0x00B4`) that serializes server-stored user flags such as `InviteFlg`, `AwayFlg`, `AnonymityFlg`, and chat message filter bitmasks (`MassageFilter`, `MassageFilter2`) [world/server/0x00B4/README.md:94-125]().

```mermaid
graph TD
    A["GP_SERV_COMMAND_CONFIG"] --> B["RecvConf / FsChatFilterServerCallback"]
    B --> C["GP_SERV_CONFIG"]
    C --> D["SAVE_CONF ConfData"]
    D --> E["filters1_t MassageFilter"]
    D --> F["filters2_t MassageFilter2"]
```
*Figure 2: Natural Language Space to Code Entity Space mapping for configuration and chat filter synchronization.*

### `Mog House` / `MyRoom`
The player housing subsystem. Layouts and furniture placements are synchronized via packets such as `MYROOM_LAYOUT` (`0x00FA`), mapping 3D grid and wall coordinates.

### `lockstyle`
A modern client feature enabled by opcodes `0x011B` and `0x011C` that overrides the visual appearance of equipped gear without altering underlying statistical attributes.

### `jobemotes_t`
Structures and flags governing job-specific emotes, resting poses, and specialized chair-sitting animations introduced in later expansions (`0x011A`).

### `DesignationNo`
The numerical identifier representing a player's active title [world/server/0x00CA/README.md:32-32](). It serves as an index into localized DAT asset files (`ROM\180\77.DAT` for JP, `ROM\180\78.DAT` for NA) to resolve string representations [world/server/0x00CA/README.md:82-83]().

### `Records of Eminence`
A modern quest and objective tracking system managed by client packets like `0x010E`, where objective IDs are normalized (offset by `-57344`) prior to transmission [world/client/0x010E/README.md:12-47]().

Sources: `world/server/0x00B4/README.md`, `world/server/0x00CA/README.md`, `world/client/0x010E/README.md`

---

## 6. Engine Architecture and Reversing Symbols

### `DAT file`
The proprietary archive format (`.DAT`) used by the FFXI client to store assets, maps, UI elements, strings, and item tables. Referenced extensively during packet reverse-engineering to validate IDs.

### `excode_server`
Internal symbols and execution stubs related to extended server-side scripting or helper services discovered in client debugging artifacts.

### `Iwasaki`
A developer name and symbol reference frequently encountered in early PS2 debug symbols and source file paths within the compiled client binaries.

### `FUNC_enQueAddSizeGet`
A critical runtime helper function utilized across client network handlers to parse variable-length packet payloads safely by calculating remaining buffer sizes.

### `gcZoneRecvCallback`
The primary packet dispatch routing callback executed by the world server engine to delegate incoming opcodes to their respective subsystem handlers.

Sources: `world/server/README.md`, `world/client/README.md`