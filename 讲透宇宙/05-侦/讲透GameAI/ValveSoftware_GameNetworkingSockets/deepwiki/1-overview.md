<!-- source: DeepWiki mcp.deepwiki.com · repo ValveSoftware/GameNetworkingSockets · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- README_P2P.md
- SECURITY.md
- examples/trivial_signaling_server.py
- include/steam/isteamnetworkingsockets.h
- include/steam/isteamnetworkingutils.h
- include/steam/steamnetworkingsockets_flat.h
- include/steam/steamnetworkingtypes.h
- src/steamnetworkingsockets/clientlib/SNP_WIRE_FORMAT.md
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_flat.cpp
- src/steamnetworkingsockets/steamnetworkingsockets_internal.h

</details>



GameNetworkingSockets is a comprehensive networking library designed for game applications, providing reliable messaging over unreliable transports. It offers a connection-oriented API similar to TCP but with message-oriented delivery like UDP, allowing developers to build networked games with reliable connectivity, NAT traversal, and secure communications without requiring deep networking expertise.

This document introduces the core concepts, features, and use cases of the GameNetworkingSockets library. For more detailed information on specific aspects, refer to the [Architecture Overview](#2) and its sub-sections.

## Purpose and Core Concepts

GameNetworkingSockets addresses common networking challenges in games through a layered architecture that abstracts away the complexities of network communication while providing powerful features.

```mermaid
flowchart TD
    A["Game Application"] --> B["ISteamNetworkingSockets API"]
    B --> C["Connection Management"]
    C --> D["Transport Layer"]
    D --> E["Socket Operations"]
    
    C --> F["Message Management"]
    C --> G["Connection State Machine"]
    D --> H["UDP"] & I["P2P/ICE"] & J["SDR"]
    E --> K["Encryption"]
    E --> L["Network Simulation"]
    
    classDef default font-family:monospace
```

Sources: [README.md:4-43](), [include/steam/isteamnetworkingsockets.h:17-42]()

GameNetworkingSockets provides two main interfaces that most applications will interact with:

1. **`ISteamNetworkingSockets`**: The primary interface for creating connections, sending/receiving messages, and managing connections [include/steam/isteamnetworkingsockets.h:42-43]().
2. **`ISteamNetworkingUtils`**: Utility functions for configuration, diagnostics, and timing [include/steam/isteamnetworkingutils.h:20-21]().

Despite the "Steam" in the name, the library can be used independently of the Steam platform [README.md:90-112](). The naming reflects its origin from the Steamworks SDK, where the same API is provided with additional Steam-specific features.

## Key Features

GameNetworkingSockets offers numerous features designed to meet the networking needs of modern games:

### Connection-Based Messaging

Unlike raw UDP sockets, GameNetworkingSockets provides a connection-oriented API with managed connections. Its message-oriented approach means message boundaries are preserved, unlike stream-oriented protocols like TCP [include/steam/isteamnetworkingsockets.h:19-27]().

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "ISteamNetworkingSockets"
    participant Conn as "CSteamNetworkConnectionBase"
    participant Trans as "CConnectionTransport"
    
    App->>API: ConnectByIPAddress()
    API->>Conn: Create Connection
    Conn->>Trans: Initialize Transport
    Trans-->>Conn: Connection Established
    App->>API: SendMessageToConnection()
    API->>Conn: Queue Message
    Conn->>Trans: Send Packet
    
    Note over App,Trans: Messages preserve boundaries
```

Sources: [include/steam/isteamnetworkingsockets.h:19-27](), [README.md:6-11]()

### Reliability and Ordering

The library features a sophisticated reliability layer based on an "ack vector" model, similar to Google QUIC and DCCP [README.md:11-19](). This allows for:
- Reliable message delivery with retransmission [README.md:8-10]().
- Optional unreliable messages [README.md:8-10]().
- Message fragmentation and reassembly [README.md:9-10]().
- Congestion control and loss feedback [src/steamnetworkingsockets/clientlib/SNP_WIRE_FORMAT.md:131-135]().

### Multiple Transport Types

The library enumerates different kinds of transport in `ESteamNetTransportKind` [src/steamnetworkingsockets/steamnetworkingsockets_internal.h:145-157]():

| Transport Kind | Description |
|----------------|-------------|
| `k_ESteamNetTransport_UDP` | Ordinary UDP connection [src/steamnetworkingsockets/steamnetworkingsockets_internal.h:150](). |
| `k_ESteamNetTransport_SDRP2P` | P2P connection relayed over Steam Datagram Relay [src/steamnetworkingsockets/steamnetworkingsockets_internal.h:153](). |
| `k_ESteamNetTransport_TURN` | Relayed over TURN server [src/steamnetworkingsockets/steamnetworkingsockets_internal.h:152](). |
| `k_ESteamNetTransport_LoopbackBuffers` | Internal buffers, not using OS network stack [src/steamnetworkingsockets/steamnetworkingsockets_internal.h:148](). |

### Message Lanes and Prioritization

The library supports multiple message streams ("lanes") on a single connection with advanced bandwidth sharing and prioritization options [README.md:25-29](). Applications can configure up to 255 lanes [src/steamnetworkingsockets/steamnetworkingsockets_internal.h:117-119]().

```mermaid
flowchart TD
    subgraph "CSteamNetworkConnectionBase"
        L1["Lane 0 (High Priority)"]
        L2["Lane 1 (Medium Priority)"]
        L3["Lane 2 (Low Priority)"]
    end
    
    A["Game Logic"] --> L1 & L2 & L3
    L1 --> T["CConnectionTransport"]
    L2 --> T
    L3 --> T
```

Sources: [include/steam/isteamnetworkingsockets.h:100-103](), [README.md:25-29](), [src/steamnetworkingsockets/steamnetworkingsockets_internal.h:115-122]()

### Built-in Security

All connections get basic encryption with:
- AES-GCM-256 per packet [README.md:20-23]().
- Curve25519 for key exchange and certificate signatures [README.md:20-23]().
- Cryptographic details based on Google's QUIC protocol [README.md:22-23]().

### P2P Networking

The library provides extensive peer-to-peer networking support with:
- NAT traversal using WebRTC's ICE implementation [README_P2P.md:10-23]().
- Custom signaling service integration via `ISteamNetworkingConnectionSignaling` [include/steam/isteamnetworkingsockets.h:12-13]().
- Unique "symmetric connect" mode that handles connection race conditions [README_P2P.md:30-46]().
- Ad-hoc UDP-style interface via `ISteamNetworkingMessages` [README_P2P.md:47-68]().

Sources: [README_P2P.md:1-125]()

## Architecture Overview

GameNetworkingSockets employs a multi-layered design that separates concerns and provides flexibility:

```mermaid
graph TD
    subgraph "Application Layer"
        App["Game Application"]
    end
    
    subgraph "API Layer"
        API1["ISteamNetworkingSockets"]
        API2["ISteamNetworkingUtils"]
    end
    
    subgraph "Connection Layer"
        CM["CSteamNetworkConnectionBase"]
        MM["CSteamNetworkingMessage"]
    end
    
    subgraph "Transport Layer"
        UDP["CConnectionTransportUDP"]
        P2P["CConnectionTransportP2PICE"]
    end
    
    subgraph "Socket Layer"
        SO["IRawUDPSocket"]
    end
    
    App --> API1 & API2
    API1 --> CM & MM
    CM --> UDP & P2P
    UDP & P2P --> SO
```

Sources: [include/steam/isteamnetworkingsockets.h:42-43](), [include/steam/isteamnetworkingutils.h:20-21](), [src/steamnetworkingsockets/steamnetworkingsockets_internal.h:145-157]()

### Core Interfaces

#### ISteamNetworkingSockets

This is the primary interface for creating and managing network connections. The main operations include:

| Operation Type | Methods |
|----------------|---------|
| Listen Socket Creation | `CreateListenSocketIP`, `CreateListenSocketP2P` [include/steam/isteamnetworkingsockets.h:65, 114]() |
| Connection Creation | `ConnectByIPAddress`, `ConnectP2P` [include/steam/isteamnetworkingsockets.h:89, 127]() |
| Connection Management | `AcceptConnection`, `CloseConnection` [include/steam/isteamnetworkingsockets.h:133, 148]() |
| Message Handling | `SendMessageToConnection`, `ReceiveMessagesOnConnection` [include/steam/isteamnetworkingsockets.h:284, 334]() |
| Configuration | `ConfigureConnectionLanes` [include/steam/isteamnetworkingsockets.h:446]() |

Sources: [include/steam/isteamnetworkingsockets.h:42-564]()

#### ISteamNetworkingUtils

This interface provides utility functions for working with the networking library:

| Function Type | Examples |
|---------------|----------|
| Message Allocation | `AllocateMessage` [include/steam/isteamnetworkingutils.h:41]() |
| Relay Network Status | `GetRelayNetworkStatus` [include/steam/isteamnetworkingutils.h:81]() |
| Ping Estimation | `EstimatePingTimeBetweenTwoLocations` [include/steam/isteamnetworkingutils.h:134]() |
| Diagnostics | `SetDebugOutputFunction` [include/steam/isteamnetworkingutils.h:234]() |

Sources: [include/steam/isteamnetworkingutils.h:20-242]()

## Use Cases

### Client-Server Games

GameNetworkingSockets provides robust support for traditional client-server architecture:
1. Server creates a listen socket with `CreateListenSocketIP` [include/steam/isteamnetworkingsockets.h:65]().
2. Clients connect using `ConnectByIPAddress` [include/steam/isteamnetworkingsockets.h:89]().
3. Server accepts connections with `AcceptConnection` [include/steam/isteamnetworkingsockets.h:133]().

### Peer-to-Peer Games

For P2P architectures, the library offers several approaches:
1. Integrate a signaling service (custom implementation) [README_P2P.md:81-82]().
2. Peers initialize with `CreateListenSocketP2P` [include/steam/isteamnetworkingsockets.h:114]().
3. Connect peers with `ConnectP2P` [include/steam/isteamnetworkingsockets.h:127]().
4. Handle connection establishment via `ISteamNetworkingConnectionSignaling` [include/steam/isteamnetworkingsockets.h:12]().

### Simpler UDP-Style API

For cases where a UDP-style API is preferred:
1. Use `ISteamNetworkingMessages` interface [README_P2P.md:47-68]().
2. Send messages directly to an identity; connections are managed automatically [README_P2P.md:65-67]().

## Language Bindings and Integration

GameNetworkingSockets is written in C++ but provides a "flat" C interface in `steamnetworkingsockets_flat.h` to facilitate binding to other languages [include/steam/steamnetworkingsockets_flat.h:3-9]().

Third-party bindings exist for:
- C# [README.md:82-84]()
- Go [README.md:85-86]()
- Rust [README.md:87-88]()

Sources: [include/steam/steamnetworkingsockets_flat.h:1-168](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_flat.cpp:1-170](), [README.md:75-88]()

---

