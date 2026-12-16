<!-- source: DeepWiki mcp.deepwiki.com · repo RPCS3/rpcs3 · extra page Network and PSN Emulation · fetched 2026-11-12 -->

# Network and PSN Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rdparty/OpenAL/CMakeLists.txt
- 3rdparty/curl/CMakeLists.txt
- 3rdparty/curl/libcurl.vcxproj
- 3rdparty/curl/libcurl.vcxproj.filters
- 3rdparty/wolfssl/CMakeLists.txt
- 3rdparty/wolfssl/extra/win32/user_settings.h
- 3rdparty/wolfssl/wolfssl.vcxproj
- CMakePresets.json
- rpcs3/Emu/Cell/Modules/sceNp.cpp
- rpcs3/Emu/Cell/Modules/sceNp.h
- rpcs3/Emu/Cell/Modules/sceNp2.cpp
- rpcs3/Emu/Cell/lv2/sys_net.cpp
- rpcs3/Emu/Cell/lv2/sys_net.h
- rpcs3/Emu/Cell/lv2/sys_net/lv2_socket.cpp
- rpcs3/Emu/Cell/lv2/sys_net/lv2_socket.h
- rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_native.cpp
- rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_native.h
- rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_p2p.cpp
- rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_p2p.h
- rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_p2ps.cpp
- rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_p2ps.h
- rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_raw.cpp
- rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_raw.h
- rpcs3/Emu/Cell/lv2/sys_net/network_context.cpp
- rpcs3/Emu/Cell/lv2/sys_net/network_context.h
- rpcs3/Emu/Cell/lv2/sys_net/nt_p2p_port.cpp
- rpcs3/Emu/Cell/lv2/sys_net/nt_p2p_port.h
- rpcs3/Emu/Cell/lv2/sys_net/sys_net_helpers.cpp
- rpcs3/Emu/Cell/lv2/sys_net/sys_net_helpers.h
- rpcs3/Emu/NP/ip_address.cpp
- rpcs3/Emu/NP/ip_address.h
- rpcs3/Emu/NP/np_cache.cpp
- rpcs3/Emu/NP/np_cache.h
- rpcs3/Emu/NP/np_handler.cpp
- rpcs3/Emu/NP/np_handler.h
- rpcs3/Emu/NP/np_notifications.cpp
- rpcs3/Emu/NP/np_requests.cpp
- rpcs3/Emu/NP/np_structs_extra.cpp
- rpcs3/Emu/NP/np_structs_extra.h
- rpcs3/Emu/NP/rpcn_client.cpp
- rpcs3/Emu/NP/rpcn_client.h
- rpcs3/Emu/NP/signaling_handler.cpp
- rpcs3/Emu/NP/signaling_handler.h
- rpcs3/Emu/NP/upnp_handler.cpp
- rpcs3/rpcs3qt/rpcn_settings_dialog.cpp
- rpcs3/rpcs3qt/rpcn_settings_dialog.h

</details>



This document describes RPCS3's emulation of PlayStation 3 network features and PlayStation Network (PSN) services. The system provides both simulated offline PSN functionality and online multiplayer through the RPCN (RPCS3 Network) custom server infrastructure, alongside a robust LV2 socket layer for standard networking.

## Purpose and Scope

The network and PSN emulation layer implements:

- **PSN API Modules**: High-level emulation of `sceNp`, `sceNp2`, and related modules that games use for network features. [rpcs3/Emu/Cell/Modules/sceNp.cpp:1-32](), [rpcs3/Emu/Cell/Modules/sceNp2.cpp:1-14]()
- **RPCN Client**: Secure communication with RPCN servers for online services including authentication, matchmaking, leaderboards, and messaging. [rpcs3/Emu/NP/rpcn_client.cpp:1-44]()
- **Signaling Handler**: Peer-to-peer connection establishment for direct gameplay communication via UDP. [rpcs3/Emu/NP/signaling_handler.cpp:1-20]()
- **LV2 Socket Layer**: Implementation of the `sys_net` syscalls supporting native, P2P, and P2PS socket types. [rpcs3/Emu/Cell/lv2/sys_net.cpp:37-43]()
- **Network State Management**: Connection status, user profiles, and session management. [rpcs3/Emu/NP/np_handler.h:96-138]()

## Architecture Overview

```mermaid
graph TD
    subgraph "Game Code"
        GAME["PS3 Game Binary"]
    end
    
    subgraph "PSN API Modules (HLE)"
        SCENP["sceNp.cpp<br/>Basic PSN Functions"]
        SCENP2["sceNp2.cpp<br/>Matching2/Modern APIs"]
        SYSNET["sys_net.cpp<br/>LV2 Socket Layer"]
    end
    
    subgraph "Core Network Handler"
        NPH["np::np_handler<br/>Central Coordinator"]
        NPCACHE["np_cache<br/>Room/Member Cache"]
        NPMEM["np_allocator<br/>Memory Management"]
    end
    
    subgraph "Online Services"
        RPCN["rpcn::rpcn_client<br/>Server Communication"]
        RPCN_READER["rpcn_reader_thread"]
        RPCN_WRITER["rpcn_writer_thread"]
    end
    
    subgraph "Peer-to-Peer"
        SIGH["signaling_handler<br/>P2P Connections"]
        UPNP["upnp_handler<br/>Port Forwarding"]
    end
    
    subgraph "LV2 Sockets"
        SO_NAT["lv2_socket_native"]
        SO_P2P["lv2_socket_p2p"]
        SO_P2PS["lv2_socket_p2ps"]
    end
    
    GAME --> SCENP
    GAME --> SCENP2
    GAME --> SYSNET
    
    SCENP --> NPH
    SCENP2 --> NPH
    SYSNET --> SO_NAT
    SYSNET --> SO_P2P
    SYSNET --> SO_P2PS
    
    NPH --> RPCN
    NPH --> SIGH
    NPH --> NPCACHE
    
    RPCN --> RPCN_READER
    RPCN --> RPCN_WRITER
    
    SIGH --> UPNP
    SO_P2P --> SIGH
```

**Sources:** [rpcs3/Emu/NP/np_handler.h:21-40](), [rpcs3/Emu/NP/rpcn_client.h:234-235](), [rpcs3/Emu/Cell/lv2/sys_net.cpp:37-43](), [rpcs3/Emu/NP/signaling_handler.h:1-15]()

## RPCN Client Architecture

### Connection Management

The `rpcn_client` class maintains a persistent SSL/TLS connection to RPCN servers using WolfSSL. [rpcs3/Emu/NP/rpcn_client.h:35-38](). It manages its lifecycle through dedicated threads:

| Thread | Purpose | Entry Point |
|--------|---------|-------------|
| `thread_rpcn` | Main state machine and UDP signaling | `rpcn_thread()` [rpcs3/Emu/NP/rpcn_client.cpp:520-610]() |
| `thread_rpcn_reader` | Asynchronous packet reception | `rpcn_reader_thread()` [rpcs3/Emu/NP/rpcn_client.cpp:355-435]() |
| `thread_rpcn_writer` | Asynchronous packet transmission | `rpcn_writer_thread()` [rpcs3/Emu/NP/rpcn_client.cpp:437-518]() |

**Sources:** [rpcs3/Emu/NP/rpcn_client.h:234-236](), [rpcs3/Emu/NP/rpcn_client.cpp:322-353]()

### Authentication and Security

Authentication involves a custom PBKDF2 derivation of the user's password. [rpcs3/rpcs3qt/rpcn_settings_dialog.cpp:61-77](). The client sends the NPID and derived hash to the server during the `Login` command phase. [rpcs3/Emu/NP/rpcn_client.cpp:2183-2250]().

- **Protocol Version**: Current RPCN protocol is version 30. [rpcs3/Emu/NP/rpcn_client.h:40]()
- **Encryption**: All communication is wrapped in TLS via WolfSSL. [rpcs3/Emu/NP/rpcn_client.cpp:2110-2181]()

## LV2 Socket Layer

The `sys_net` module provides the kernel-level socket implementation for the PS3's networking stack. It supports several specialized socket types through the `lv2_socket` base class. [rpcs3/Emu/Cell/lv2/sys_net/lv2_socket.h:1-20]()

### Socket Types

| Class | Type | Description |
|-------|------|-------------|
| `lv2_socket_native` | `SYS_NET_SOCK_STREAM`/`DGRAM` | Standard TCP/UDP using host OS sockets. [rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_native.cpp:17-20]() |
| `lv2_socket_p2p` | `SYS_NET_SOCK_DGRAM_P2P` | Peer-to-peer UDP sockets that utilize the signaling handler. [rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_p2p.cpp:1-30]() |
| `lv2_socket_p2ps` | `SYS_NET_SOCK_STREAM_P2P` | Peer-to-peer stream sockets (TCP-like over UDP signaling). [rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_p2ps.cpp:1-30]() |
| `lv2_socket_raw` | `SYS_NET_SOCK_RAW` | Raw socket access (limited support). [rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_raw.cpp:1-20]() |

**Sources:** [rpcs3/Emu/Cell/lv2/sys_net.cpp:104-120](), [rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_native.h:1-30]()

### Native Socket Implementation

`lv2_socket_native` maps PS3 socket calls directly to host OS calls (`::socket`, `::bind`, `::connect`, `::send`, `::recv`). [rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_native.cpp:65-88](). It handles address translation between the PS3's `sys_net_sockaddr` and the host's `sockaddr_in`. [rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_native.cpp:128-130]()

**DNS Hooking**: Native sockets check for connections to port 53 (DNS) and redirect them through the `dnshook` class to allow RPCS3 to intercept and resolve custom RPCN addresses. [rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_native.cpp:230-236]()

## PSN Module Implementation (sceNp)

### Ticket and DRM Management

The `sceNp` module handles PSN tickets used for authentication and content entitlement. The `np::ticket` class parses the binary ticket data provided by the server or local storage. [rpcs3/Emu/NP/np_handler.cpp:113-117]()

- **Parsing**: Tickets are parsed into a tree of `ticket_data` nodes. [rpcs3/Emu/NP/np_handler.cpp:261-283]()
- **Parameter Extraction**: `ticket::get_value` extracts specific fields like `SCE_NP_TICKET_PARAM_SUBJECT_ACCOUNT_ID`, `SCE_NP_TICKET_PARAM_SERVICE_ID`, and `SCE_NP_TICKET_PARAM_ISSUED_DATE`. [rpcs3/Emu/NP/np_handler.cpp:134-240]()

**Sources:** [rpcs3/Emu/NP/np_handler.h:42-87](), [rpcs3/Emu/Cell/Modules/sceNp.cpp:34-37]()

### Matching2 (sceNp2)

`sceNp2` implements the `Matching2` API, the modern PS3 matchmaking system. It relies on `np_handler` to perform asynchronous requests to RPCN. [rpcs3/Emu/NP/np_requests.cpp:25-41]()

**Key Matching2 Functions:**
- `create_join_room`: Requests the creation of a new room on the RPCN server. [rpcs3/Emu/NP/np_requests.cpp:161-177]()
- `search_room`: Queries the server for rooms matching specific attributes. [rpcs3/Emu/NP/np_requests.cpp:246-313]()
- `get_world_list`: Retrieves available game "worlds" from the server. [rpcs3/Emu/NP/np_requests.cpp:111-122]()

**Sources:** [rpcs3/Emu/Cell/Modules/sceNp2.cpp:17-137](), [rpcs3/Emu/NP/np_handler.h:168-185]()

## Peer-to-Peer Signaling

The `signaling_handler` facilitates direct connections between players, bypassing the main server for gameplay data. [rpcs3/Emu/NP/signaling_handler.cpp:42-44]()

### Signaling Handshake

```mermaid
sequenceDiagram
    participant A as Initiator (np::signaling_handler)
    participant B as Receiver (np::signaling_handler)
    
    Note over A,B: P2P Signaling via RPCN Server
    A->>B: signal_connect [rpcs3/Emu/NP/signaling_handler.cpp:262]
    B-->>A: signal_connect_ack
    A->>B: signal_confirm [rpcs3/Emu/NP/signaling_handler.cpp:234]
    
    Note over A,B: Connection ACTIVE
    loop Maintenance
        A->>B: signal_ping [rpcs3/Emu/NP/signaling_handler.cpp:28]
        B-->>A: signal_pong
    end
```

**Sources:** [rpcs3/Emu/NP/signaling_handler.cpp:21-40](), [rpcs3/Emu/NP/signaling_handler.cpp:234-260]()

### NAT Traversal and UPnP

To improve P2P success rates, RPCS3 uses `upnp_handler` to automatically forward the signaling port (default 3658) on compatible routers. [rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_native.cpp:193-194](). The signaling handler also validates incoming packets against a `SIGNALING_SIGNATURE` to ensure protocol compatibility. [rpcs3/Emu/NP/signaling_handler.cpp:200-206]()

## NP Context and Cache Management

The system maintains local state to minimize latency and provide consistent IDs to the game.

- **np_contexts**: Manages `SceNpMatching2ContextId` and `SceNpSignalingContextId` mapping. [rpcs3/Emu/NP/np_contexts.cpp:1-50]()
- **np_cache**: Stores information about rooms and members discovered during matchmaking. [rpcs3/Emu/NP/np_cache.cpp:1-40]()
- **np_allocator**: A specialized memory manager for NP structures using a pool provided by the game during `sceNpInit`. [rpcs3/Emu/NP/np_handler.cpp:126-127]()

**Sources:** [rpcs3/Emu/NP/np_handler.h:13-18](), [rpcs3/Emu/Cell/Modules/sceNp.cpp:577-630]()

---

