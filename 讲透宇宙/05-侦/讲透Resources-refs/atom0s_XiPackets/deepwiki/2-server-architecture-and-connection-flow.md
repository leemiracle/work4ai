<!-- source: DeepWiki mcp.deepwiki.com · repo atom0s/XiPackets · page 2 Server Architecture and Connection Flow · fetched 2026-11-16 -->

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

