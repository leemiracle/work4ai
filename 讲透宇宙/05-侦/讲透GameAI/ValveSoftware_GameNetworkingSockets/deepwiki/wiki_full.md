# Page: Overview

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/steam/steamnetworkingtypes.h
- src/steamnetworkingsockets/clientlib/csteamnetworkingsockets.cpp
- src/steamnetworkingsockets/clientlib/csteamnetworkingsockets.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h
- src/steamnetworkingsockets/steamnetworkingsockets_internal.h

</details>



This document provides a high-level overview of the GameNetworkingSockets library architecture, explaining the major components and how they interact. It covers the core systems, networking stack, connection management, and transport mechanisms. For specific details about P2P networking, see [P2P Networking](#4), and for information about the Steam Networking Protocol (SNP), see [Steam Networking Protocol (SNP)](#3).

## Core Architecture

GameNetworkingSockets is designed as a connection-oriented, message-based networking library built on top of potentially unreliable transports like UDP. It provides features such as reliable messaging, encryption, congestion control, and prioritization while maintaining a simple API for applications.

```mermaid
flowchart TB
    subgraph "API Layer"
        API["ISteamNetworkingSockets Interface"]
        Utils["ISteamNetworkingUtils Interface"]
        Msgs["ISteamNetworkingMessages Interface"]
    end
    
    subgraph "Implementation Layer"
        CSNS["CSteamNetworkingSockets"]
        CONN["Connection Management"]
        LISTEN["Listen Sockets"]
        POLL["Poll Groups"]
        CONFIG["Configuration System"]
    end
    
    subgraph "Core Networking"
        SNP["Steam Networking Protocol (SNP)"]
        TRANS["Transport Abstraction"]
        CRYPTO["Cryptography"]
        STATS["Statistics & Diagnostics"]
    end
    
    subgraph "Transports"
        UDP["UDP Transport"]
        LOOP["Loopback Transport"]
        P2P["P2P Transports"]
        P2P --> ICE["ICE/WebRTC"]
        P2P --> SDR["Steam Datagram Relay"]
    end
    
    API --> CSNS
    Utils --> CONFIG
    Msgs --> CSNS
    
    CSNS --> CONN
    CSNS --> LISTEN
    CSNS --> POLL
    
    CONN --> SNP
    CONN --> TRANS
    CONN --> CRYPTO
    CONN --> STATS
    
    TRANS --> UDP
    TRANS --> LOOP
    TRANS --> P2P
```

Sources:
- [src/steamnetworkingsockets/clientlib/csteamnetworkingsockets.cpp:34-159]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:256-375]()
- [src/steamnetworkingsockets/clientlib/csteamnetworkingsockets.h:36-116]()

## Key Components and Classes

The library is organized around several core classes that handle different aspects of network communication:

```mermaid
classDiagram
    class ISteamNetworkingSockets {
        <<interface>>
        +CreateListenSocketIP()
        +ConnectByIPAddress()
        +AcceptConnection()
        +CloseConnection()
        +CreatePollGroup()
        +ReceiveMessagesOnConnection()
        +SendMessageToConnection()
    }
    
    class CSteamNetworkingSockets {
        -m_mapListenSockets
        -m_mapConnections
        -m_mapPollGroups
        -m_connectionConfig
        +GetIdentity()
        +BInitLowLevel()
        +KillConnections()
    }
    
    class CSteamNetworkConnectionBase {
        -m_hConnectionSelf
        -m_eConnectionState
        -m_pTransport
        -m_senderState
        -m_receiverState
        +APICloseConnection()
        +APIReceiveMessages()
        +APISendMessageToConnection()
        +SNP_SendMessage()
    }
    
    class CSteamNetworkListenSocketBase {
        -m_hListenSocketSelf
        -m_mapChildConnections
        +Destroy()
        +BAddChildConnection()
    }
    
    class CSteamNetworkPollGroup {
        -m_hPollGroupSelf
        -m_vecConnections
        -m_queueRecvMessages
    }
    
    class CConnectionTransport {
        <<abstract>>
        +SendDataPacket()
        +RecvDataPacket() 
    }
    
    ISteamNetworkingSockets <|-- CSteamNetworkingSockets
    CSteamNetworkingSockets *-- CSteamNetworkConnectionBase
    CSteamNetworkingSockets *-- CSteamNetworkListenSocketBase
    CSteamNetworkingSockets *-- CSteamNetworkPollGroup
    CSteamNetworkConnectionBase o-- CConnectionTransport
```

**Key Classes:**

1.  **ISteamNetworkingSockets** - Primary interface for creating connections, listen sockets, and sending/receiving messages [src/steamnetworkingsockets/clientlib/csteamnetworkingsockets.h:36-116]().
2.  **CSteamNetworkingSockets** - Concrete implementation that manages collections of connections, listen sockets, and poll groups [src/steamnetworkingsockets/clientlib/csteamnetworkingsockets.cpp:424-507]().
3.  **CSteamNetworkConnectionBase** - Abstract base class for connections that contains common functionality regardless of transport [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:285-364]().
4.  **CSteamNetworkListenSocketBase** - Base class for sockets that listen for incoming connections [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:210-250]().
5.  **CSteamNetworkPollGroup** - Allows efficiently checking for received messages on multiple connections at once [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:215-280]().
6.  **CConnectionTransport** - Abstract interface for different transport implementations (UDP, WebRTC, etc.) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:701-742]().

Sources:
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:285-364]()
- [src/steamnetworkingsockets/clientlib/csteamnetworkingsockets.cpp:424-507]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:285-352]()

## Connection Lifecycle and State Management

Connections in GameNetworkingSockets go through various states during their lifecycle, managed by a state machine defined in `ESteamNetworkingConnectionState` [include/steam/steamnetworkingtypes.h:105-130]().

```mermaid
stateDiagram-v2
    [*] --> None: Create
    None --> Connecting: ConnectByIPAddress/ConnectP2P
    Connecting --> Connected: Connection established
    Connecting --> FinWait: Connection failed
    Connecting --> ProblemDetectedLocally: Error detected
    Connected --> ClosedByPeer: Peer closed
    Connected --> ProblemDetectedLocally: Error detected
    Connected --> FinWait: CloseConnection
    ClosedByPeer --> FinWait: Acknowledge
    ProblemDetectedLocally --> FinWait: Acknowledge
    FinWait --> Linger: All reliable data acked
    FinWait --> Dead: Timeout
    Linger --> Dead: Timeout
    Dead --> [*]: Destroy
```

For details, see [Connection Management](#2.2).

Sources:
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:549-596]()
- [include/steam/steamnetworkingtypes.h:105-130]()

## Transport Layer

The library provides multiple transport implementations that share a common `CConnectionTransport` interface [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:701](). This allows the library to adapt to different network environments while providing a consistent API.

```mermaid
flowchart TB
    subgraph "Connection"
        CSteamNetworkConnectionBase["CSteamNetworkConnectionBase"]
    end
    
    subgraph "Transport Abstraction"
        CConnectionTransport["CConnectionTransport"]
    end
    
    subgraph "Transport Implementations"
        UDPTransport["CConnectionTransportUDP"]
        P2PTransportICE["CConnectionTransportP2PICE"]
        P2PTransportSDR["CConnectionTransportP2PSDR"]
        LoopbackTransport["CConnectionTransportLoopback"]
    end
    
    CSteamNetworkConnectionBase --> CConnectionTransport
    CConnectionTransport <|-- UDPTransport
    CConnectionTransport <|-- P2PTransportICE
    CConnectionTransport <|-- P2PTransportSDR
    CConnectionTransport <|-- LoopbackTransport
    
    UDPTransport --> Socket["OS Socket APIs"]
    P2PTransportICE --> WebRTC["WebRTC"]
    P2PTransportSDR --> SteamRelay["Steam Relay Network"]
    LoopbackTransport --> Memory["Memory Buffers"]
```

For details, see [Transport Layer](#2.3).

Sources:
- [src/steamnetworkingsockets/steamnetworkingsockets_internal.h:145-156]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:701-742]()

## Steam Networking Protocol (SNP)

SNP is the reliability layer implemented in `SSNPSenderState` and `SSNPReceiverState` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:68-201](). It provides reliable, ordered message delivery over potentially unreliable transports.

```mermaid
flowchart TB
    subgraph "Application Messages"
        ReliableMsg["Reliable Messages"]
        UnreliableMsg["Unreliable Messages"]
    end
    
    subgraph "SNP Layer"
        SNPSender["SSNPSenderState"]
        SNPReceiver["SSNPReceiverState"]
        Lanes["Message Lanes"]
        Congestion["Congestion Control"]
        Fragmentation["Fragmentation & Reassembly"]
        AckSystem["Ack/Nack System"]
    end
    
    subgraph "Transport"
        Packets["Packets"]
    end
    
    ReliableMsg --> SNPSender
    UnreliableMsg --> SNPSender
    
    SNPSender --> Lanes
    Lanes --> Congestion
    Congestion --> Fragmentation
    Fragmentation --> Packets
    
    Packets --> SNPReceiver
    SNPReceiver --> AckSystem
    AckSystem --> SNPSender
    
    SNPReceiver --> ReliableMsg
    SNPReceiver --> UnreliableMsg
```

For details, see [Steam Networking Protocol (SNP)](#3).

Sources:
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:68-201]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:267-533]()

## Message Flow and Processing

Messages flow from the API layer through the SNP reliability layer and finally to the Transport layer for wire transmission.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "ISteamNetworkingSockets"
    participant Conn as "CSteamNetworkConnectionBase"
    participant SNP as "SNP Layer"
    participant Transport as "CConnectionTransport"
    participant Net as "Network"
    
    App->>API: SendMessageToConnection()
    API->>Conn: APISendMessageToConnection()
    Conn->>SNP: SNP_SendMessage()
    
    Note over SNP: Add to message queue
    Note over SNP: Apply priority/lane rules
    Note over SNP: Fragment if needed
    
    SNP->>Transport: SendDataPacket()
    Transport->>Net: Send encrypted packet
    
    Net-->>Transport: Receive packet
    Transport-->>Conn: RecvDataChunk()
    Conn-->>SNP: Process packet
    
    Note over SNP: Update stats
    Note over SNP: Send acknowledgments 
    Note over SNP: Reassemble fragments
    
    SNP-->>Conn: Queue received message
    Conn-->>API: Add to message queue
    App->>API: ReceiveMessagesOnConnection()
    API-->>App: Return message
```

Sources:
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:300-533]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:1058-1073]()

## Configuration System

The library provides an extensive configuration system using `DEFINE_GLOBAL_CONFIGVAL` and `DEFINE_CONNECTON_DEFAULT_CONFIGVAL` [src/steamnetworkingsockets/clientlib/csteamnetworkingsockets.cpp:43-109]().

| Configuration Level | Scope | Examples |
|---------------------|-------|----------|
| Global | Affects all connections | `FakePacketLoss_Send`, `FakePacketLag_Send` |
| Listen Socket | Affects accepted connections | `SymmetricConnect`, `TimeoutInitial` |
| Connection | Affects a single connection | `SendRateMin`, `SendRateMax`, `NagleTime` |

Sources:
- [src/steamnetworkingsockets/clientlib/csteamnetworkingsockets.cpp:42-142]()
- [include/steam/steamnetworkingtypes.h:682-800]()

## Security Model

The library implements a comprehensive security model with encryption (AES-GCM) and authentication (Ed25519) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:1026]().

```mermaid
flowchart TD
    subgraph "Identity & Authentication"
        SteamID["Steam ID"]
        GenericString["Generic String"]
        IPAddress["IP Address"]
        Cert["Certificate"]
    end
    
    subgraph "Key Exchange"
        PrivateKey["Private Key (Ed25519)"]
        PublicKey["Public Key"]
        Curve25519["Curve25519 Key Exchange"]
    end
    
    subgraph "Packet Encryption"
        AESGCM["AES-GCM-256"]
        PerPacketIV["Per-Packet IV"]
        AuthTag["Authentication Tag"]
    end
    
    SteamID --> Cert
    GenericString --> Cert
    IPAddress --> Cert
    
    Cert --> PublicKey
    PrivateKey --> PublicKey
    
    PublicKey --> Curve25519
    Curve25519 --> SharedSecret["Shared Secret"]
    
    SharedSecret --> AESGCM
    PerPacketIV --> AESGCM
    AESGCM --> EncryptedPacket["Encrypted Packet"]
    AESGCM --> AuthTag
```

Sources:
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:1026-1056]()
- [src/steamnetworkingsockets/clientlib/csteamnetworkingsockets.cpp:642-750]()

---

# Page: Core Interfaces

# Core Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/steam/isteamnetworkingmessages.h
- include/steam/isteamnetworkingsockets.h
- include/steam/isteamnetworkingutils.h
- include/steam/steamnetworkingsockets_flat.h
- src/steamnetworkingsockets/clientlib/csteamnetworkingmessages.cpp
- src/steamnetworkingsockets/clientlib/csteamnetworkingmessages.h
- src/steamnetworkingsockets/clientlib/csteamnetworkingsockets.cpp
- src/steamnetworkingsockets/clientlib/csteamnetworkingsockets.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_flat.cpp

</details>



This page documents the primary interfaces in the GameNetworkingSockets library: `ISteamNetworkingSockets` and `ISteamNetworkingUtils`. These interfaces form the foundation of the networking API that applications use to create connections, send and receive messages, and configure the network stack. 

## Interface Architecture

The GameNetworkingSockets library uses a well-defined interface architecture with two primary abstract interfaces that applications interact with: `ISteamNetworkingSockets` and `ISteamNetworkingUtils`. These interfaces are implemented by concrete classes that provide the actual functionality.

### Code Entity Space: Interface Hierarchy

```mermaid
classDiagram
    class ISteamNetworkingSockets {
        <<interface>>
        +CreateListenSocketIP()
        +ConnectByIPAddress()
        +CreateListenSocketP2P()
        +ConnectP2P()
        +AcceptConnection()
        +CloseConnection()
        +SendMessageToConnection()
        +ReceiveMessagesOnConnection()
        +GetConnectionInfo()
        +CreatePollGroup()
        +GetIdentity()
        +SetCertificate()
    }
    
    class IClientNetworkingSockets {
        <<interface>>
    }
    
    class CSteamNetworkingSockets {
        -m_pSteamNetworkingUtils
        -m_identity: SteamNetworkingIdentity
        -m_msgSignedCert
        -m_keyPrivateKey
        +InternalGetIdentity()
        +BHasAnyConnections()
        +BHasAnyListenSockets()
    }
    
    class ISteamNetworkingUtils {
        <<interface>>
        +AllocateMessage()
        +GetLocalTimestamp()
        +SetDebugOutputFunction()
        +SetConfigValue()
        +GetConfigValue()
        +SetGlobalConfigValueInt32()
        +EstimatePingTimeFromLocalHost()
    }
    
    class CSteamNetworkingUtils {
        +GetAppID()
        +GetTimeSecure()
    }
    
    ISteamNetworkingSockets <|-- IClientNetworkingSockets
    IClientNetworkingSockets <|.. CSteamNetworkingSockets
    ISteamNetworkingUtils <|.. CSteamNetworkingUtils
    CSteamNetworkingSockets --> CSteamNetworkingUtils : uses
```
Sources: [src/steamnetworkingsockets/clientlib/csteamnetworkingsockets.h:36-126](), [include/steam/isteamnetworkingsockets.h:42-141](), [include/steam/isteamnetworkingutils.h:20-353]().

## ISteamNetworkingSockets Interface

`ISteamNetworkingSockets` is the core interface for network communications. It provides all the primary methods for creating connections, sending and receiving data, and managing network resources.

### Key Responsibilities

1. **Socket and Connection Management**: Creating listen sockets (UDP, P2P), initiating connections, and accepting incoming connections [include/steam/isteamnetworkingsockets.h:65-131]().
2. **Message Handling**: Sending messages with reliability options and receiving messages from connections [include/steam/isteamnetworkingsockets.h:133-162]().
3. **Connection Information**: Retrieving connection status, statistics, and diagnostics [include/steam/isteamnetworkingsockets.h:168-189]().
4. **Poll Groups**: Efficiently checking multiple connections for incoming messages [include/steam/isteamnetworkingsockets.h:215-236]().
5. **Authentication**: Certificate management and authentication status tracking [include/steam/isteamnetworkingsockets.h:283-305]().

### Handle Management
The interface uses opaque handles to identify resources. These are defined in `steamnetworkingtypes.h`:
* `HSteamNetConnection`: Identifies a connection to a remote host [include/steam/isteamnetworkingsockets.h:133]().
* `HSteamListenSocket`: Identifies a socket listening for incoming connections [include/steam/isteamnetworkingsockets.h:65]().
* `HSteamNetPollGroup`: Identifies a group of connections to be polled together [include/steam/isteamnetworkingsockets.h:215]().

## ISteamNetworkingUtils Interface

`ISteamNetworkingUtils` provides utility functions for network configuration, time management, debugging, and other supporting features.

### Key Responsibilities

1. **Message Allocation**: `AllocateMessage` provides pre-allocated `SteamNetworkingMessage_t` objects for zero-copy or efficient sending [include/steam/isteamnetworkingutils.h:41-41]().
2. **Time Functions**: `GetLocalTimestamp` provides monotonic time for the networking stack [include/steam/isteamnetworkingutils.h:242-242]().
3. **Configuration System**: Setting and getting configuration values at Global, ListenSocket, or Connection scopes [include/steam/isteamnetworkingutils.h:297-353]().
4. **Network Status**: Estimating ping times via `EstimatePingTimeFromLocalHost` and `EstimatePingTimeBetweenTwoLocations` [include/steam/isteamnetworkingutils.h:112-144]().

## Implementation: CSteamNetworkingSockets

`CSteamNetworkingSockets` is the primary concrete implementation. It manages the identity of the local host and tracks all active network resources.

### Identity and Certificates
The class maintains the local identity (`m_identity`) and cryptographic material:
* `m_msgSignedCert`: The signed certificate identifying this instance [src/steamnetworkingsockets/clientlib/csteamnetworkingsockets.h:43-43]().
* `m_keyPrivateKey`: The private key associated with the certificate [src/steamnetworkingsockets/clientlib/csteamnetworkingsockets.h:45-45]().
* `InternalGetIdentity()`: Safely retrieves the identity, caching it if necessary [src/steamnetworkingsockets/clientlib/csteamnetworkingsockets.h:66-71]().

### Configuration Scopes
Configuration values are defined with specific scopes in `csteamnetworkingsockets.cpp`:
* **Global**: Affects the entire library instance (e.g., `FakePacketLoss_Send`) [src/steamnetworkingsockets/clientlib/csteamnetworkingsockets.cpp:43-43]().
* **Connection Default**: Default values inherited by new connections (e.g., `TimeoutInitial`, `SendBufferSize`) [src/steamnetworkingsockets/clientlib/csteamnetworkingsockets.cpp:76-78]().

Sources: [src/steamnetworkingsockets/clientlib/csteamnetworkingsockets.cpp:43-109](), [src/steamnetworkingsockets/clientlib/csteamnetworkingsockets.h:42-58]().

## Messaging API: ISteamNetworkingMessages

For applications requiring a UDP-style (connectionless) interface, `ISteamNetworkingMessages` provides a layer on top of the connection-oriented core.

### Code Entity Space: Messaging Architecture

```mermaid
graph TD
    subgraph "Messaging API Layer"
        M_API["ISteamNetworkingMessages"]
        C_MESSAGES["CSteamNetworkingMessages"]
    end
    
    subgraph "Core Connection Layer"
        ENDPOINT["CMessagesEndPoint"]
        SESSION["CMessagesEndPointSession"]
        CONN["CSteamNetworkConnectionBase"]
    end

    M_API -- "Implemented by" --> C_MESSAGES
    C_MESSAGES -- "Inherits" --> ENDPOINT
    C_MESSAGES -- "Manages" --> SESSION
    SESSION -- "Wraps" --> CONN
    
    C_MESSAGES -- "Uses" --> S_SOCKETS["ISteamNetworkingSockets"]
```
Sources: [src/steamnetworkingsockets/clientlib/csteamnetworkingmessages.h:136-136](), [src/steamnetworkingsockets/clientlib/csteamnetworkingmessages.cpp:52-68]().

### Key Messaging Concepts
* **Implicit Connections**: Calling `SendMessageToUser` implicitly creates an underlying `ISteamNetworkingSockets` connection if one does not exist [include/steam/isteamnetworkingmessages.h:39-44]().
* **Channels**: Multiple virtual channels can be multiplexed over a single physical connection using the `nRemoteChannel` parameter [include/steam/isteamnetworkingmessages.h:50-55]().
* **Session Management**: Sessions are automatically timed out if idle for `k_usecSteamNetworkingP2PSessionIdleTimeout` (default 3 minutes) [src/steamnetworkingsockets/clientlib/csteamnetworkingmessages.cpp:36-36]().

Sources: [src/steamnetworkingsockets/clientlib/csteamnetworkingmessages.h:68-127](), [include/steam/isteamnetworkingmessages.h:36-114]().

## Access Patterns and Initialization

The library supports both a C++ API and a "flat" C API for language bindings.

| API Type | Access Function | File Reference |
| :--- | :--- | :--- |
| **C++ Sockets** | `SteamNetworkingSockets()` | [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_flat.cpp:18-18]() |
| **C++ Utils** | `SteamNetworkingUtils()` | [include/steam/isteamnetworkingutils.h:445-445]() |
| **Flat C Sockets** | `SteamAPI_SteamNetworkingSockets_v009()` | [include/steam/steamnetworkingsockets_flat.h:24-24]() |
| **Flat C Utils** | `SteamAPI_ISteamNetworkingUtils_GetLocalTimestamp()` | [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_flat.cpp:468-468]() |

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_flat.cpp:16-19](), [include/steam/steamnetworkingsockets_flat.h:1-24]().

---

# Page: Connection Management

# Connection Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/steam/steamnetworkingtypes.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h
- src/steamnetworkingsockets/steamnetworkingsockets_internal.h

</details>



This page explains how GameNetworkingSockets manages network connections, including connection establishment, state transitions, data flow, and termination. This document focuses on the core architecture for managing connections across different transport types. For information about the Steam Networking Protocol (SNP) that provides reliable messaging, see [Steam Networking Protocol (SNP)](#3).

## Connection Management Overview

The GameNetworkingSockets connection management system provides a flexible framework for establishing, maintaining, and terminating network connections. It supports different transport types (primarily UDP, but also P2P connections) with a common interface, handling connection state transitions, authentication, encryption, and connection tracking.

```mermaid
flowchart TD
    subgraph "Connection Management"
        Creation["Connection Creation"]
        State["State Management"]
        Authentication["Identity & Authentication"]
        Termination["Connection Termination"]
        Transport["Transport Layer"]
    end
    
    App["Application"] --> Creation
    Creation --> State
    State --> Transport
    Authentication --> State
    State --> Termination
    
    Creation -.-> Authentication
    Transport --> State
```

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:339-457](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:549-631]()

## Connection Architecture

At the heart of the connection system are two key class hierarchies:

```mermaid
classDiagram
    class CSteamNetworkConnectionBase {
        +ConnectionState_Connected()
        +ConnectionState_FinWait()
        +ConnectionQueueDestroy()
        +BInitConnection()
        -m_eConnectionState
        -m_pTransport
    }
    
    class CSteamNetworkListenSocketBase {
        +BAddChildConnection()
        +Destroy()
        +AboutToDestroyChildConnection()
        +m_mapChildConnections
    }
    
    class CConnectionTransport {
        +SendDataPacket()
        +SendEncryptedDataChunk()
        +TransportFreeResources()
    }
    
    CSteamNetworkConnectionBase <|-- CSteamNetworkConnectionUDP
    CSteamNetworkConnectionBase <|-- CSteamNetworkConnectionP2P
    CSteamNetworkListenSocketBase <|-- CSteamNetworkListenSocketDirectUDP
    CConnectionTransport <|-- CConnectionTransportUDPBase
    CConnectionTransportUDPBase <|-- CConnectionTransportUDP
    
    CSteamNetworkConnectionBase o-- CConnectionTransport
    CSteamNetworkListenSocketBase o-- CSteamNetworkConnectionBase
```

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:340-753](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:81-247]()

## Connection Lifecycle States

Connections go through several states during their lifecycle, controlled by a state machine defined in `ESteamNetworkingConnectionState`:

```mermaid
stateDiagram-v2
    [*] --> None: Create
    None --> Connecting: InitConnection
    Connecting --> FindingRoute: For P2P
    Connecting --> Connected: Accept/Connect OK
    FindingRoute --> Connected: Route Found
    Connected --> Linger: Application closes
    Connected --> FinWait: Connection closing
    Connected --> ProblemDetectedLocally: Error detected
    Connected --> ClosedByPeer: Peer closed
    Linger --> FinWait: After linger time
    FinWait --> Dead: After timeout
    ProblemDetectedLocally --> Dead
    ClosedByPeer --> Dead
    Dead --> [*]: Destroy
```

Internal states (assigned negative values) are collapsed to API-visible states via `CollapseConnectionStateToAPIState` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:195-201]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:465-471](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:419-434]()

## Connection Establishment

Connections can be established in two primary ways:

1. **Client-initiated connections**:
   - Application calls `ConnectByIPAddress()` or similar.
   - Connection object created in `k_ESteamNetworkingConnectionState_None` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:421]().
   - `BInitConnection()` initializes the connection [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:864-996]().
   - State transitions to `Connecting`.
   - Transport sends connection request.
   - When accepted, state changes to `Connected`.

2. **Server-accepted connections**:
   - Listen socket receives a connection request (e.g., `Received_ConnectRequest` in `CSteamNetworkListenSocketDirectUDP` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.cpp:220]()).
   - `BAddChildConnection()` creates a new connection [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:386-423]().
   - Connection added to the listen socket's map `m_mapChildConnections`.
   - Application accepts the connection with `AcceptConnection()`.
   - Connection state changes to `Connected`.

```mermaid
sequenceDiagram
    participant Client as "Client Connection"
    participant ClientTransport as "Transport (Client)"
    participant Network as Network
    participant ServerTransport as "Transport (Server)"
    participant Server as "Listen Socket"
    participant ServerConn as "Server Connection"
    
    Client->>ClientTransport: Initialize
    ClientTransport->>Network: Send Connect Request
    Network-->>ServerTransport: Receive Request
    ServerTransport-->>Server: Process Request
    Server->>ServerConn: BAddChildConnection()
    note over ServerConn: State: Connecting
    ServerConn->>ServerTransport: Accept
    ServerTransport->>Network: Send Connect OK
    Network-->>ClientTransport: Receive Connect OK
    ClientTransport-->>Client: Process Connect OK
    note over Client: State: Connected
    note over ServerConn: State: Connected
```

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:864-996](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:453-518](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.cpp:220]()

## Connection Identity and Cryptographic Handshake

Each connection has a unique identity and authentication mechanism:

- **Connection IDs**: Each side assigns a random 32-bit ID (`m_unConnectionIDLocal` and `m_unConnectionIDRemote`) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:487-491]().
- **SteamNetworkingIdentity**: Identifies the remote peer (e.g., SteamID, IP address) [include/steam/steamnetworkingtypes.h:137-164]().
- **Cryptographic Handshake**: Uses Curve25519 for key exchange and Ed25519 for signatures.
- **Challenge-Response**: `CSteamNetworkListenSocketDirectUDP::Received_ChallengeRequest` generates a challenge to prevent IP spoofing [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.cpp:217]().

The local connection ID is randomly generated in `BInitConnection` to avoid predictability, and `s_vecRecentLocalConnectionIDs` is checked to ensure it hasn't been used recently [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:917-942]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:917-942](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:487-491](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.cpp:217]()

## Connection Transport Layer

Connections use a transport layer abstraction `CConnectionTransport` that handles the actual sending and receiving of packets:

```mermaid
classDiagram
    class CConnectionTransport {
        +SendDataPacket()
        +SendEncryptedDataChunk()
        +TransportFreeResources()
    }
    
    class CConnectionTransportUDPBase {
        +SendEndToEndStatsMsg()
        +RecvStats()
        +Received_Data()
    }
    
    class CConnectionTransportUDP {
        +BConnect()
        +BAccept()
        +IBoundUDPSocket* m_pSocket
    }
    
    CConnectionTransport <|-- CConnectionTransportUDPBase
    CConnectionTransportUDPBase <|-- CConnectionTransportUDP
```

The transport layer:
- Handles actual packet transmission/reception via `SendPacket` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:151]().
- Encapsulates protocol-specific details (e.g., UDP headers `UDPDataMsgHdr` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:28-44]()).
- Provides statistics via `GetDetailedConnectionStatus` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:139]().
- Manages encryption via `SendEncryptedDataChunk` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:137]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:127-195](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.cpp:522-901]()

## Locking Strategy

GameNetworkingSockets uses a sophisticated locking hierarchy to ensure thread safety without causing deadlocks.
- **Global Lock**: `g_lockAllRecvMessageQueues` protects all received message queues [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:167]().
- **Connection Locks**: Each connection instance typically has its own lock to protect internal state and the SNP sender/receiver states.
- **Short Duration Locks**: The `ShortDurationLock` class is used for high-contention areas to minimize latency [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:167]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:167-173](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:205]()

## Data Flow and Message Management

Connection management includes handling message flow through the connection using `CSteamNetworkingMessage` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:81-143]():

```mermaid
flowchart TD
    App["Application"] -->|"SendMessage"| Connection["Connection"]
    Connection -->|"Queue Message"| SSNPSenderState["SNP Sender State"]
    SSNPSenderState -->|"Prepare Packet"| Transport["Transport"]
    Transport -->|"Send Packet"| Network["Network"]
    
    Network -->|"Receive Packet"| Transport
    Transport -->|"Decrypt/Process"| SSNPReceiverState["SNP Receiver State"]
    SSNPReceiverState -->|"Queue Message"| MessageQueue["Message Queue"]
    MessageQueue -->|"ReceiveMessages"| App
```

Key components:
- **Message Queues**: `SteamNetworkingMessageQueue` maintains messages [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:169-207]().
- **SNP Sender State**: `SSNPSenderState` manages reliable messaging, retransmission, and ordering [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:82-92]().
- **Message Lifecycle**: Messages are created via `CSteamNetworkingMessage::New` and released via `ReleaseFunc` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:89-158]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:89-207](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:68-92]()

## Connection Termination

Connections can be terminated in several ways:

1. **Graceful Closure**:
   - Application calls API to close the connection.
   - Connection transitions to `FinWait` state.
   - Sends `CMsgSteamSockets_UDP_ConnectionClosed` to peer [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.cpp:224]().
   - Waits for acknowledgment or `k_usecFinWaitTimeout` (5 seconds) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:34]().

2. **Remote Closure**:
   - Receives closure message from peer.
   - Transitions to `ClosedByPeer` state.

3. **Error Detection**:
   - Internal error or timeout detected.
   - Transitions to `ProblemDetectedLocally`.

The actual resource cleanup happens through `ConnectionQueueDestroy()`, which prepares the connection for deletion by the socket thread [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:439]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:640-750](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:34-37](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.cpp:224-226]()

## Listen Sockets and Poll Groups

**Listen Sockets** manage multiple incoming connections:
- `CSteamNetworkListenSocketBase` maintains `m_mapChildConnections` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:325]().
- `BAddChildConnection` adds new connections to the map [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:386]().

**Poll Groups** provide an efficient way to receive messages:
- `CSteamNetworkPollGroup` aggregates messages from multiple connections into a single queue `m_queueRecvMessages` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:268]().
- Connections are associated via `m_pPollGroup` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:541]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:215-286](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:248-333]()

## Connection Configuration

Connections can be configured with various parameters via the `ConnectionConfig` structure. Key parameters include:
- `IP_AllowWithoutAuth`: Controls whether unauthenticated connections are permitted [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.cpp:79-92]().
- `k_usecConnectRetryInterval`: The interval (500ms) for retrying connection requests [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:33]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:33-34](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.cpp:79-92]()

---

# Page: Transport Layer

# Transport Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/common/steamnetworkingsockets_messages.proto
- src/steamnetworkingsockets/clientlib/csteamnetworkingsockets.cpp
- src/steamnetworkingsockets/clientlib/csteamnetworkingsockets.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h

</details>



The Transport Layer is the component of the GameNetworkingSockets library responsible for abstracting the actual transmission of packets over various network transport mechanisms. It provides a pluggable framework that enables higher-level connection logic to operate with different underlying transports, allowing the library to adapt to various network environments and connectivity challenges.

For information about the reliable messaging protocol that sits on top of this transport layer, see Steam Networking Protocol (SNP).

## Overview

```mermaid
classDiagram
    direction TB
    
    CSteamNetworkConnectionBase --> CConnectionTransport: "uses"
    
    CConnectionTransport <|-- CConnectionTransportUDPBase: "inherits"
    CConnectionTransportUDPBase <|-- CConnectionTransportUDP: "inherits"
    
    CConnectionTransport <|-- CConnectionTransportP2PSDR: "inherits"
    
    CConnectionTransportUDPBase <|-- CConnectionTransportP2PICE: "inherits"
    CConnectionTransportP2PBase <|-- CConnectionTransportP2PICE: "implements"
    
    class CConnectionTransport {
        <<abstract>>
        +SendDataPacket()
        +SendEndToEndConnectRequest()
        +BCanSendEndToEndData()
        +TransportConnectionStateChanged()
    }
    
    class CConnectionTransportUDPBase {
        +SendDataPacket()
        +SendEncryptedDataChunk()
        +SendEndToEndStatsMsg()
        #Received_Data()
        #SendPacket()*
        #SendPacketGather()*
    }
    
    class CConnectionTransportP2PBase {
        +P2PTransportUpdateRouteMetrics()
        +P2PTransportThink()
        +m_routeMetrics
    }
    
    class CConnectionTransportUDP {
        +BConnect()
        +BAccept()
        +SendConnectOK()
        +m_pSocket: IBoundUDPSocket
    }
    
    class CConnectionTransportP2PICE {
        +RecvRendezvous()
        +PopulateRendezvousMsg()
        +m_eCurrentRouteKind
    }
    
    class CConnectionTransportP2PSDR {
        +SendPacket()
        +SendPacketGather()
    }
```

This diagram shows the class hierarchy of the transport layer. The base class `CConnectionTransport` defines the core interface that all transport implementations must provide. The P2P transports (ICE and SDR) utilize the `CConnectionTransportP2PBase` mixin for route discovery and selection.

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:130-196](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:109-195](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.h:21-63]().

## Transport Abstraction

The transport layer uses an abstract base class `CConnectionTransport` to define a common interface. This allows `CSteamNetworkConnectionBase` to interact with any transport via a uniform set of methods.

### Key Interfaces

```mermaid
classDiagram
    direction TB
    
    CSteamNetworkConnectionBase o-- CConnectionTransport: "owns"
    
    class CSteamNetworkConnectionBase {
        +m_pTransport: CConnectionTransport*
        +SNP_SendPacket()
        +DecryptDataChunk()
    }
    
    class CConnectionTransport {
        <<abstract>>
        +m_connection: CSteamNetworkConnectionBase&
        +SendDataPacket()*
        +SendEndToEndConnectRequest()*
        +BCanSendEndToEndConnectRequest()*
        +BCanSendEndToEndData()*
        +SendEndToEndStatsMsg()*
        +TransportConnectionStateChanged()*
        +TransportPopulateConnectionInfo()*
        +TransportFreeResources()*
    }
```

The key methods of the transport interface include:

- `SendDataPacket(usecNow)`: Encapsulates and sends an encrypted data packet [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:136-136]().
- `SendEndToEndStatsMsg(eRequest, usecNow, pszReason)`: Sends standalone or inline statistics [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:138-138]().
- `BCanSendEndToEndData()`: Returns whether the transport is currently capable of carrying application data [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:171-171]().
- `TransportConnectionStateChanged()`: Responds to lifecycle changes in the parent connection [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:176-176]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:130-178](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:1-100]().

## Supported Transport Types

### UDP Transport (Direct IP)
Direct UDP transport is used when IP addresses are known and directly accessible. It utilizes `CSharedSocket` to manage multiple connections over a single physical UDP port [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:84-118]().

- **Listen Socket**: `CSteamNetworkListenSocketDirectUDP` handles incoming `k_ESteamNetworkingUDPMsg_ChallengeRequest` and `k_ESteamNetworkingUDPMsg_ConnectRequest` packets [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.cpp:214-223]().
- **Connection**: `CConnectionTransportUDP` implements the direct IP transport for established connections [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:163-178]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.cpp:100-223](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:84-178]().

### ICE Transport (P2P NAT Traversal)
The ICE transport enables NAT traversal using STUN and TURN. It gathers candidates and performs connectivity checks [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp:43-155]().

- **Candidate Gathering**: Gathers `k_EICECandidate_Any_HostPrivate`, `k_EICECandidate_Any_Reflexive`, and `k_EICECandidate_Any_Relay` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp:114-163]().
- **Signaling**: Uses `PopulateRendezvousMsg` to share candidates with peers via the signaling service [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.h:41-41]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp:43-196](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.h:21-63]().

### SDR Transport (Steam Datagram Relay)
The SDR transport routes packets through Valve's relay network. It uses relay authentication tickets to authorize access to the backbone [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:51-57]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:150-163](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:51-57]().

## Transport Selection Mechanism

For P2P connections (`CSteamNetworkConnectionP2P`), the library dynamically selects the optimal transport based on ping and connectivity metrics.

```mermaid
sequenceDiagram
    participant Conn as CSteamNetworkConnectionP2P
    participant SDR as CConnectionTransportP2PSDR
    participant ICE as CConnectionTransportP2PICE
    
    Note over Conn: Connection initialized
    Conn->>Conn: CheckInitICE()
    
    loop Regular intervals
        Conn->>Conn: m_usecNextEvaluateTransport
        Conn->>SDR: P2PTransportUpdateRouteMetrics()
        SDR-->>Conn: m_routeMetrics updated
        Conn->>ICE: P2PTransportUpdateRouteMetrics()
        ICE-->>Conn: m_routeMetrics updated
        
        Note over Conn: Select best transport score
    end
```

### Selection Criteria
The `P2PRouteQualityMetrics` struct tracks the quality of each route:
- `m_nScoreCurrent`: The current ping-based score [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:142-142]().
- `m_nTotalPenalty`: Sum of penalties (e.g., `k_nRoutePenaltyNotNominated` = 100) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:28-28](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:147-147]().
- `m_nBucketsValid`: Number of recent valid ping intervals [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:151-151]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:28-36](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:139-165](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:129-164]().

## Low-Level Socket Infrastructure

The transport layer sits atop `IRawUDPSocket`, which abstracts the platform-specific socket API.

```mermaid
classDiagram
    direction LR
    class IRawUDPSocket {
        <<interface>>
        +BSendRawPacket()
        +BSendRawPacketGather()
        +Close()
        +SetCallbackRecvPacket()
    }
    class CSharedSocket {
        +BInit()
        +m_pRawSock: IRawUDPSocket*
    }
    IRawUDPSocket <|-- CRealRawUDPSocket
    CSharedSocket --> IRawUDPSocket: "wraps"
```

- **IRawUDPSocket**: A thin wrapper around `sendto`, supporting gather-based sends [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel.h:105-139]().
- **CSharedSocket**: Allows multiple `CConnectionTransportUDP` instances to share a single physical port by dispatching incoming packets based on the connection ID in the `UDPDataMsgHdr` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:100-118]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel.h:105-182](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:28-44]().

## Packet Structure

### UDP Data Packet Header
The `UDPDataMsgHdr` defines the wire format for direct UDP and ICE data packets:
- `m_unMsgFlags`: Flags like `kFlag_ProtobufBlob` (stats) or `kFlag_TimeSincePrev` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:32-36]().
- `m_unToConnectionID`: The recipient's local connection ID [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:37-37]().
- `m_unSeqNum`: 16-bit wire sequence number [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:38-38]().

### Padded Messages
Control messages like `CMsgSteamSockets_UDP_ChallengeRequest` are padded to `k_cbSteamNetworkingMinPaddedPacketSize` (512 bytes) to prevent amplification attacks and discover MTU issues [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:19-26]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:19-44](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.cpp:55-75]().

---

# Page: Steam Networking Protocol (SNP)

# Steam Networking Protocol (SNP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- README_P2P.md
- SECURITY.md
- examples/trivial_signaling_server.py
- src/steamnetworkingsockets/clientlib/SNP_WIRE_FORMAT.md
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h

</details>



The Steam Networking Protocol (SNP) is a custom reliable transport protocol layer implemented within GameNetworkingSockets. It provides reliable, ordered message delivery over inherently unreliable transport protocols (such as UDP). SNP is responsible for many core networking features including message framing, fragmentation, reassembly, ordering, reliability guarantees, bandwidth estimation, congestion control, and prioritized message delivery through lanes.

For information about P2P connectivity and NAT traversal, see [P2P Networking](#4). For details on low-level socket implementation, see [Low-Level Socket Management](#5).

## Architecture Overview

SNP operates between the high-level messaging API and the low-level transport layer. It manages the state for both sending (`SSNPSenderState`) and receiving (`SSNPReceiverState`) data.

```mermaid
graph TD
    subgraph "Application Layer"
        App["Application"] --> API["ISteamNetworkingSockets API"]
    end
    
    subgraph "SNP Layer [steamnetworkingsockets_snp.h]"
        API --> SenderState["SSNPSenderState"]
        API --> ReceiverState["SSNPReceiverState"]
        
        SenderState --> MessageQueues["Message Queues & Lanes"]
        SenderState --> TokenBucket["Token Bucket Rate Control"]
        SenderState --> ReliableSegments["Reliable Segment Tracking"]
        SenderState --> InFlightTracker["In-Flight Packet Tracking"]
        
        ReceiverState --> PacketGaps["Packet Gap Tracking"]
        ReceiverState --> AckSystem["Acknowledgment System"]
        ReceiverState --> ReliableStream["Reliable Stream Reassembly"]
        ReceiverState --> UnreliableReassembly["Unreliable Message Reassembly"]
    end
    
    subgraph "Transport Layer [steamnetworkingsockets_lowlevel.h]"
        SenderState --> Transport["CConnectionTransport"]
        Transport --> ReceiverState
    end
```

Sources:
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:13-640]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:68-266]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:43-52]()

## Message Structure and Processing

SNP supports both reliable and unreliable messages. Reliable messages are treated as a continuous stream per lane, while unreliable messages are treated as discrete units that can be fragmented if they exceed the MTU.

```mermaid
flowchart TD
    App["Application"] -->|"ISteamNetworkingSockets::SendMessageToConnection"| MsgQueue["CSteamNetworkingMessage"]
    
    subgraph "Message Processing [steamnetworkingsockets_snp.cpp]"
        MsgQueue --> TypeCheck{"k_nSteamNetworkingSend_Reliable?"}
        TypeCheck -->|"Yes"| ReliableProc["Assign Stream Position"]
        TypeCheck -->|"No"| UnreliableProc["Assign Message Number"]
        
        ReliableProc --> ReliableQueue["SSNPSenderState::m_listSentReliableSegments"]
        UnreliableProc --> UnreliableQueue["SSNPSenderState::m_cbPendingUnreliable"]
    end
    
    subgraph "Packetization"
        ReliableQueue --> Fragmenter["SNPSegmentCollector"]
        UnreliableQueue --> Fragmenter
        Fragmenter --> PacketBuilder["SNP_SendPacket"]
        PacketBuilder --> RateLimit["Token Bucket"]
    end
    
    RateLimit --> Transmit["CConnectionTransport::SendPacket"]
```

Sources:
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:300-533]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:81-177]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:111-158]()

### Message Representation
Messages are represented by the `CSteamNetworkingMessage` class, which extends the API-visible `SteamNetworkingMessage_t`. For reliable messages, SNP reuses the `m_identityPeer` field internally to store `ReliableSendInfo_t`, which tracks stream positions and headers [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:124-141]().

## Reliability and Congestion Control
SNP uses a selective acknowledgment (SACK) system based on the "ack vector" model. This allows the sender to know the fate of every packet and retransmit only the specific missing segments rather than rewinding a sliding window.

*   **ACK/NACK Logic**: The receiver tracks gaps in packet numbers [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:38-40]() and communicates them back via `SNPAckSerializerHelper` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:16-52]().
*   **Rate Limiting**: Bandwidth is controlled via a token bucket algorithm to prevent network congestion [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:279-317]().

For details, see [Congestion Control and Reliability](#3.2).

## Message Lanes and Prioritization
SNP supports multiple "lanes" on a single connection. Each lane can have its own priority and weight, allowing developers to prevent "head-of-line blocking" where a large bulk transfer (like a map download) stalls critical game state updates.

*   **Weighted Fair Queueing (WFQ)**: SNP uses virtual finish times to decide which lane's message to send next [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:68-76]().
*   **Lane Configuration**: Configured via `ISteamNetworkingSockets::ConfigureConnectionLanes`.

For details, see [Message Lanes and Prioritization](#3.1).

## Wire Format and Framing
SNP uses a frame-based wire format. A single UDP packet can contain multiple frames of different types:

| Frame Type | Description | Wire Prefix |
| :--- | :--- | :--- |
| **Unreliable Segment** | A fragment of an unreliable message. | `00emosss` |
| **Reliable Segment** | A fragment of the reliable stream. | `010mmsss` |
| **Stop Waiting** | Tells the receiver to stop tracking old packets. | `100000ww` |
| **Ack** | Acknowledges received packets and reports gaps. | `1001wnnn` |

The protocol uses variable-length encoding for packet numbers and stream positions to minimize overhead [src/steamnetworkingsockets/clientlib/SNP_WIRE_FORMAT.md:9-150]().

Sources:
- [src/steamnetworkingsockets/clientlib/SNP_WIRE_FORMAT.md:1-150]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:699-1078]()

## Tuning Parameters
SNP includes several hard-coded constants to ensure stability:
*   `k_usecNackFlush`: 3ms wait before NACKing to allow for out-of-order delivery [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:34]().
*   `k_cbMaxUnreliableMsgSizeSend`: Messages larger than ~16.5KB are automatically converted to reliable to avoid fragmentation-induced loss [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:55]().
*   `k_nMaxPacketGaps`: Limits tracking to 62 gaps to prevent resource exhaustion from malicious senders [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:38]().

Sources:
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:18-62]()

---

# Page: Message Lanes and Prioritization

# Message Lanes and Prioritization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- README_P2P.md
- SECURITY.md
- examples/trivial_signaling_server.py
- include/steam/steamnetworkingtypes.h
- src/steamnetworkingsockets/clientlib/SNP_WIRE_FORMAT.md
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h
- src/steamnetworkingsockets/steamnetworkingsockets_internal.h

</details>



This page details the message lanes and prioritization system in GameNetworkingSockets, which allows applications to divide network traffic into multiple logical streams with different priority levels. This system helps optimize bandwidth usage by ensuring higher-priority messages are delivered before lower-priority ones, and manages bandwidth sharing among streams with the same priority level.

For information about congestion control and reliability mechanisms, see [Congestion Control and Reliability](#3.2).

## Key Concepts

### Message Lanes

Message lanes provide separate logical streams within a single network connection. Each connection can have up to `STEAMNETWORKINGSOCKETS_MAX_LANES` lanes (defined as 255 by default) [src/steamnetworkingsockets/steamnetworkingsockets_internal.h:115-122](). Lanes allow you to separate different types of traffic, such as game state updates, voice chat, and asset downloads.

Each lane maintains its own state, including queues for pending reliable and unreliable data [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:352-364]().

Sources: [src/steamnetworkingsockets/steamnetworkingsockets_internal.h:115-122](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:348-390]()

### Priority and Weight System

Lanes are organized using a two-level prioritization system:

1.  **Priority Classes**: Lanes with the same priority value are grouped into a priority class. Higher priority traffic is always sent before lower priority traffic [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:588-605]().
2.  **Weights**: Within a priority class, lanes are assigned weights that determine their relative bandwidth allocation. Lanes with higher weights receive proportionally more bandwidth via Weighted Fair Queueing [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:610-630]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:574-610](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:335-345]()

### Weighted Fair Queueing

The system implements Weighted Fair Queueing (WFQ) to allocate bandwidth among lanes.

```mermaid
flowchart TD
    subgraph "Priority Class 1 (Higher Priority)"
        L1["Lane 1 (Weight: 2)"] --> |50%| PC1["Priority Class 1 Output"]
        L2["Lane 2 (Weight: 2)"] --> |50%| PC1
    end

    subgraph "Priority Class 2 (Lower Priority)"
        L3["Lane 3 (Weight: 3)"] --> |75%| PC2["Priority Class 2 Output"]
        L4["Lane 4 (Weight: 1)"] --> |25%| PC2
    end

    PC1 --> Scheduler["Scheduler"]
    PC2 --> Scheduler
    
    Scheduler --> Network["Network"]
```

Key aspects of the implementation:
*   Each message is assigned a `VirtualSendTime` (virtual finish time) when it is queued [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:75-76]().
*   The virtual finish time is calculated based on message size and the lane's weight relative to the priority class [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:443-452]().
*   Lanes with higher weights result in smaller increments to virtual time, thus their messages appear "earlier" in the schedule [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:68-74]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:67-76](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:443-452]()

## Configuring Lanes

Lanes are configured via the `ISteamNetworkingSockets::ConfigureConnectionLanes` API, which maps to the internal `SNP_ConfigureLanes` method [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:535]().

```cpp
EResult CSteamNetworkConnectionBase::SNP_ConfigureLanes(
    int nLanes,
    const int *pLanePriorities,
    const uint16 *pLaneWeights
)
```

By default, all connections have a single lane (index 0) with priority 0 and weight 1 [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:552-560](). When reconfiguring:
1.  The `m_vecLanes` vector is resized to `nLanes` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:574]().
2.  Lanes are grouped into `m_vecPriorityClasses` based on unique priority values [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:588-605]().
3.  Virtual time multipliers are calculated for each lane based on the sum of weights in its class [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:610-630]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:535-660](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:995-996]()

## Internal Implementation Details

The relationship between connections, lanes, and messages is managed within `SSNPSenderState`.

```mermaid
classDiagram
    class CSteamNetworkConnectionBase {
        +SSNPSenderState m_senderState
        +SNP_ConfigureLanes()
        +SNP_SendMessage()
    }
    
    class SSNPSenderState {
        +vector~Lane~ m_vecLanes
        +vector~PriorityClass~ m_vecPriorityClasses
        +SteamNetworkingMessageQueue m_messagesQueued
    }
    
    class Lane {
        +SteamNetworkingMessageQueue m_messagesQueued
        +int m_cbPendingUnreliable
        +int m_cbPendingReliable
        +float m_flBytesToVirtualTime
        +uint16 m_idxPriorityClass
    }
    
    class PriorityClass {
        +VirtualSendTime m_virtTimeCurrent
        +vector~int~ m_vecLaneIdx
    }
    
    class CSteamNetworkingMessage {
        +uint8 m_idxLane
        +SNPSend_VirtualFinishTime()
    }
    
    CSteamNetworkConnectionBase *-- SSNPSenderState
    SSNPSenderState *-- Lane
    SSNPSenderState *-- PriorityClass
    Lane o-- CSteamNetworkingMessage
```

### Message Processing Flow

When `SNP_SendMessage` is called [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:300]():
1.  The message is assigned to a lane via `m_idxLane` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:153]().
2.  For reliable messages, the system assigns a `m_nStreamPos` within that lane's reliable stream [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:120-121]().
3.  The `VirtualSendTime` is calculated using `m_virtTimeCurrent` of the lane's `PriorityClass` plus the cost of the message size [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:443-452]().
4.  The message is linked into the lane's `m_messagesQueued` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:352]().

When the transport is ready to send (e.g., `SendQueuedPackets`), the SNP sender iterates through priority classes from highest to lowest, selecting the lane with the minimum `VirtualSendTime` for its head message [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:664-697]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:300-533](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:664-697](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:352-375]()

### Rate Limiting and Nagle

The SNP sender uses a token bucket to control the transmission rate [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:214-230]().

```mermaid
flowchart TD
    TokenRate["Token Rate (bytes/sec)"] --> TokenBucket["Token Bucket (m_nTokenBucketTokens)"]
    Time["Time Passing"] --> AddTokens["Add Tokens"]
    AddTokens --> TokenBucket
    TokenBucket --> HasTokens{"Enough Tokens?"}
    HasTokens -->|"Yes"| Send["Send via SNP_SendPacket"]
    HasTokens -->|"No"| Wait["Wait/Schedule Thinker"]
```

*   **Token Bucket**: The `m_nTokenBucketTokens` variable tracks available credit in bytes [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:293]().
*   **Nagle's Algorithm**: Small messages are held in the queue until the Nagle timer expires (`m_usecTimeNextStealthSend`) or enough data accumulates to fill a packet [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:425-429](). This can be bypassed using `k_nSteamNetworkingSend_NoNagle` [src/steamnetworkingsockets/clientlib/csteamnetworkingsockets.cpp:86]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:214-305](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:267-289](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:425-429]()

## Wire Format Impact

Lanes affect the wire format by requiring lane-switching frames. The `SNP_WIRE_FORMAT.md` specifies that reliable and unreliable segments are associated with the "current lane" in the packet [src/steamnetworkingsockets/clientlib/SNP_WIRE_FORMAT.md:23-37](). If a packet contains data for multiple lanes, the sender must insert a lane-switching frame (implied by the frame header logic) to inform the receiver which lane the subsequent segments belong to [src/steamnetworkingsockets/clientlib/SNP_WIRE_FORMAT.md:58-63]().

Sources: [src/steamnetworkingsockets/clientlib/SNP_WIRE_FORMAT.md:1-84]()

---

# Page: Congestion Control and Reliability

# Congestion Control and Reliability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h
- src/steamnetworkingsockets/steamnetworking_stats.h
- src/steamnetworkingsockets/steamnetworking_statsutils.h
- src/steamnetworkingsockets/steamnetworkingsockets_shared.cpp
- src/steamnetworkingsockets/steamnetworkingsockets_stats.cpp

</details>



This page details how GameNetworkingSockets implements network congestion control and provides reliable messaging over unreliable transports. It explains the mechanisms used to detect and respond to packet loss, network congestion, and manage bandwidth appropriately. For information about message lanes and prioritization, see Message Lanes and Prioritization.

## Overview

The Steam Networking Protocol (SNP) provides a reliable messaging layer over unreliable datagram transports like UDP. It uses two core mechanisms to ensure efficient data delivery:

1.  **Reliability System** - Ensures messages are delivered through acknowledgments, timeout detection, and retransmissions.
2.  **Congestion Control** - Adjusts sending rates to match available network bandwidth and avoid overwhelming the network.

### SNP Reliability and Congestion Flow
```mermaid
flowchart TD
    subgraph "Congestion Control (SSNPSenderState)"
        TokenBucket["Token Bucket Rate Limiter\nm_flTokenBucket"]
        BBR["Bandwidth Estimation\nm_flCurrentSendRateUsed"]
        PacketLossDetection["Packet Loss Detection\nm_mapInFlightPacketsByPktNum"]
    end
    
    subgraph "Reliability (SSNPSenderState / SSNPReceiverState)"
        SequenceNumbers["Packet Sequence Numbers\nm_nNextSendSequenceNumber"]
        Acks["Acknowledgment System\nSNPAckSerializerHelper"]
        NackSystem["Negative Acknowledgments\nSSNPPacketGap"]
        RetransmitQueue["Retransmission Queue\nm_listReadyRetryReliableRange"]
    end
    
    Application["Application"] --> |"Send Message"| SNP["CSteamNetworkConnectionBase::SendMessage"]
    SNP --> Reliability
    SNP --> |"Rate Control"| "Congestion Control"
    "Congestion Control" --> |"Affects"| "Reliability"
    Reliability --> |"Send Packets"| Transport["CConnectionTransport"]
    Transport --> |"Receive Packets"| Reliability
    Transport --> |"Packet Loss Info"| "Congestion Control"
```
Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:215-336](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:584-626]()

## Congestion Control

GameNetworkingSockets uses a token bucket rate limiter combined with bandwidth estimation to control packet sending rates.

### Token Bucket Algorithm

The token bucket algorithm is a fundamental mechanism used for rate limiting. It works by accumulating "tokens" over time, representing the right to send data. When sending a packet, tokens are consumed from the bucket.

*   `m_flTokenBucket`: Tracks available bandwidth in bytes [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:282]().
*   `m_usecTokenBucketTime`: Tracks when tokens were last added [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:285]().
*   `k_flSendRateBurstOverageAllowance`: Allows bursting up to a certain limit beyond the current rate [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:280]().

### Bandwidth and Rate Limiting
```mermaid
flowchart LR
    subgraph "Token Bucket Model (SSNPSenderState)"
        TokensIn["Token Generator\n(m_flCurrentSendRateUsed)"] --> |"Adds tokens at\ncurrent rate"| Bucket["Token Bucket\n(m_flTokenBucket)"]
        Bucket --> |"Consume tokens\nwhen sending"| SendPacket["SNP_SendPacket"]
        FailedSend["Wait"] --> |"Check Thinker"| Bucket
        Bucket --> |"Enough tokens?"| Decision{"Enough\nTokens?"}
        Decision --> |"Yes"| SendPacket
        Decision --> |"No"| FailedSend
    end
```
Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:279-316](), [src/steamnetworkingsockets/steamnetworking_statsutils.h:370-406]()

### Send Rate Calculation

The system initializes send rates using logic derived from RFC 3390, clamping based on RTT and packet size:
*   Initial rate is set in `SSNPSenderState::Init` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:283-289]().
*   The rate is dynamically adjusted as `m_statsEndToEnd.m_ping.m_nSmoothedPing` changes [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:59-65]().

## Reliability Mechanisms

SNP implements a comprehensive reliability system that ensures ordered, complete message delivery.

### Packet Sequence Numbering

Every packet sent includes a sequence number, allowing the receiver to detect lost packets, identify duplicates, and reorder out-of-sequence packets [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:1057-1072]().

### Acknowledgment (ACK) Processing

1.  **ACK Serialization**: `SNPAckSerializerHelper` handles the encoding of packet acknowledgments [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:16-52]().
2.  **Delayed ACKs**: ACKs are often delayed to save bandwidth, with delay precision defined by `k_nAckDelayPrecisionShift` (5 bits) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:18-19]().
3.  **NACKs (Negative ACKs)**: When a receiver detects a gap, it waits `k_usecNackFlush` (3ms) before sending a NACK to allow for out-of-order delivery [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:34]().

### Retransmission Timeout (RTO) and Stop-Waiting

*   **In-Flight Tracking**: `SNPInFlightPacket_t` tracks sent packets in `m_mapInFlightPacketsByPktNum` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:254-276]().
*   **Reliable Segments**: Reliable messages are broken into segments (`SNPSendReliableSegment_t`). If a packet containing these segments is NACKed or times out, the segments are moved back to `m_listReadyRetryReliableRange` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:73-75]().
*   **Stop-Waiting**: To prevent old unacknowledged packets from stalling the pipeline, the sender can advance the "stop-waiting" index, telling the receiver to ignore missing packets below a certain sequence number.

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:68-129](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:254-276]()

## Reliable vs. Unreliable Messages

| Feature | Reliable Messages | Unreliable Messages |
| :--- | :--- | :--- |
| **Retransmission** | Retried until ACKed | Dropped on loss |
| **Ordering** | Guaranteed within lane | Best effort |
| **Max Size** | Virtually unlimited (streamed) | `k_cbMaxUnreliableMsgSizeSend` (16.5KB) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:55]() |
| **Fragmentation** | Segmented into stream | Max `k_nMaxBufferedUnreliableSegments` (20) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:50]() |

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:50-61](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:329-333]()

## Statistics and Diagnostics

The reliability layer feeds into the `LinkStatsTrackerBase` and `PingTracker` systems to provide real-time diagnostics.

*   **Ping Tracking**: `PingTracker::ReceivedPing` uses a "best of three" approach to calculate `m_nSmoothedPing`, ignoring spikes [src/steamnetworkingsockets/steamnetworking_stats.cpp:134-167]().
*   **Quality Histograms**: `QualityHistogram` buckets connection performance from 100% down to "Dead" [src/steamnetworkingsockets/steamnetworking_stats.h:125-167]().
*   **Jitter**: `JitterHistogram` tracks microsecond-level variance in packet arrival [src/steamnetworkingsockets/steamnetworking_stats.h:170-203]().

### Statistics Code Entity Mapping
```mermaid
classDiagram
    class CSteamNetworkConnectionBase {
        +LinkStatsTrackerBase m_statsEndToEnd
    }
    class LinkStatsTrackerBase {
        +PingTracker m_ping
        +SequencedPacketCounters m_recvPktStats
    }
    class PingTracker {
        +int m_nSmoothedPing
        +WorstPingInRecentSample()
    }
    class SSNPSenderState {
        +m_flCurrentSendRateUsed
        +m_flTokenBucket
    }
    CSteamNetworkConnectionBase *-- LinkStatsTrackerBase
    LinkStatsTrackerBase *-- PingTracker
    CSteamNetworkConnectionBase *-- SSNPSenderState
```
Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:584-626](), [src/steamnetworkingsockets/steamnetworking_statsutils.h:127-180](), [src/steamnetworkingsockets/steamnetworking_stats.h:207-250]()

## Key Functions and Classes

*   `SNP_SendPacket`: Main entry point for serializing and transmitting a packet via SNP [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:765]().
*   `SSNPSenderState::RemoveRefCountReliableSegment`: Manages the lifecycle of reliable segments as they are acknowledged [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:202-220]().
*   `GetUsecPingWithFallback`: Helper to get a conservative RTT estimate for congestion logic [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:57-65]().
*   `CSteamNetworkingMessage`: Internal message representation including lane and reliability metadata [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:81-158]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:57-220](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:81-158]()

---

# Page: P2P Networking

# P2P Networking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- README_P2P.md
- SECURITY.md
- examples/trivial_signaling_server.py
- src/common/steamnetworkingsockets_messages.proto
- src/steamnetworkingsockets/clientlib/SNP_WIRE_FORMAT.md
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.h

</details>



This page documents the peer-to-peer (P2P) networking capabilities of GameNetworkingSockets. The library provides a comprehensive system for establishing direct connections between peers, with automatic NAT traversal and transport selection to achieve the best possible connection quality.

For information about non-P2P client-server connectivity, see [Transport Layer](#2.3).

## Overview

GameNetworkingSockets P2P networking enables direct connections between peers regardless of network topology. Key features include:

- Multiple transport options (ICE/WebRTC, SDR relay)
- Automatic NAT traversal
- Dynamic transport selection based on quality metrics
- Symmetric connection mode
- Integration with external signaling services
- Fallback to relay when direct connection is impossible

```mermaid
flowchart TD
    subgraph "P2P Connection System"
        App["Application"] --> P2PAPI["P2P Connection Interface"]
        P2PAPI --> Connection["CSteamNetworkConnectionP2P"]
        Connection --> Signaling["Connection Signaling"]
        Connection --> TransportManager["Transport Selection"]
        
        TransportManager --> ICE["ICE Transport"]
        TransportManager --> SDR["SDR Transport"]
        
        ICE --> WebRTC["WebRTC NAT Traversal"]
        ICE --> Candidates["ICE Candidates"]
        WebRTC --> STUN["STUN Client"]
        WebRTC --> TURN["TURN Client"]
        
        SDR --> SDRNetwork["Steam Datagram Relay"]
    end
```

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:198-516](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.h:22-64]()

## Key Components

### P2P Connection Classes

The P2P system is built around these main classes:

| Class | Purpose |
|-------|---------|
| `CSteamNetworkConnectionP2P` | Main P2P connection class that manages the overall connection lifecycle [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:129-516]() |
| `CSteamNetworkListenSocketP2P` | Socket for accepting incoming P2P connections on a virtual port [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:76-107]() |
| `CConnectionTransportP2PBase` | Mixin base class for P2P transport implementations [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:110-195]() |
| `CConnectionTransportP2PICE` | ICE-based direct P2P transport [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.h:22-63]() |
| `ISteamNetworkingConnectionSignaling` | Interface for exchanging connection information between peers [include/steam/isteamnetworkingcustomsignaling.h]() |

```mermaid
classDiagram
    class CSteamNetworkConnectionBase
    class CSteamNetworkListenSocketBase
    
    CSteamNetworkConnectionBase <|-- CSteamNetworkConnectionP2P
    CSteamNetworkListenSocketBase <|-- CSteamNetworkListenSocketP2P
    
    CSteamNetworkConnectionP2P o-- CConnectionTransportP2PBase
    CSteamNetworkConnectionP2P o-- ISteamNetworkingConnectionSignaling
    
    class CSteamNetworkConnectionP2P {
        +m_pSignaling : ISteamNetworkingConnectionSignaling*
        +m_pCurrentTransportP2P : CConnectionTransportP2PBase*
        +CheckInitICE()
        +ThinkSelectTransport()
        +ProcessSignal()
    }
    
    class CSteamNetworkListenSocketP2P {
        +LocalVirtualPort() int
        +BInit() bool
    }
    
    class CConnectionTransportP2PBase {
        +m_pszP2PTransportDebugName : const char*
        +m_bNeedToConfirmEndToEndConnectivity : bool
        +m_routeMetrics : P2PRouteQualityMetrics
        +P2PTransportUpdateRouteMetrics()
    }
    
    CConnectionTransportP2PBase <|-- CConnectionTransportP2PICE
```

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:76-107](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:110-195](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:129-516]()

## Connection Establishment

P2P connections are managed through a state machine that transitions to the `FindingRoute` state while transports are evaluated.

### Connection Flow

```mermaid
sequenceDiagram
    participant Client as "Peer A"
    participant Server as "Peer B"
    participant Signaling as "Signaling Service"
    
    Client->>Client: BInitConnect()
    Client->>Signaling: Send ConnectRequest
    Signaling->>Server: Deliver ConnectRequest
    Server->>Server: BBeginAcceptFromSignal()
    Server->>Signaling: Send ConnectOK
    Signaling->>Client: Deliver ConnectOK
    
    Note over Client,Server: Both peers enter FindingRoute state
    
    par Transport Negotiation
        Client->>Server: ICE connectivity checks
        Server->>Client: ICE connectivity response
    and
        Client->>Server: SDR ping packets
        Server->>Client: SDR ping response
    end
    
    Note over Client,Server: ThinkSelectTransport() selects best route
    
    Client->>Server: Begin sending data
    Server->>Client: Begin sending data
```

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:264-351](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:472-497](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:1082-1203]()

### Virtual Ports

P2P connections use "virtual ports" instead of physical UDP ports to multiplex multiple connections between two identities.

- `VirtualPortRender` is used for debugging port IDs [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:48-70]().
- `k_nVirtualPort_Messages` is a reserved port for ad-hoc messaging [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:54]().
- Listen sockets are mapped in `m_mapListenSocketsByVirtualPort` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:88-93]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:48-70](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:101-121]()

## Transport Management

The P2P system can use multiple transports simultaneously and selects the best one based on metrics.

### Available Transports

1. **ICE Transport**: Direct peer-to-peer connection using WebRTC's Interactive Connectivity Establishment. For details, see [ICE and NAT Traversal](#4.1).
2. **SDR Transport**: Connection via Steam Datagram Relay network (available in Steam-enabled builds).
3. **Special Case Transports**: Includes `CConnectionTransportToSDRServer` and `CConnectionTransportFromSDRClient` for hosted environments [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:52-53]().

### Transport Selection

The `ThinkSelectTransport` method dynamically selects the best transport based on `P2PRouteQualityMetrics` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:1082-1203]().

- **Scoring**: Transports are scored based on ping, with penalties for non-nominated routes (`k_nRoutePenaltyNotNominated`) or unconfirmed connectivity (`k_nRoutePenaltyNeedToConfirmConnectivity`) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:28-29]().
- **Stickiness**: To prevent "flapping," the system uses `m_bTransportSticky` to avoid switching transports for minor ping differences [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:1150-1160]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:1082-1203](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:28-32]()

## NAT Traversal with ICE

The library handles NAT traversal using the ICE protocol, supporting host, reflexive (STUN), and relay (TURN) candidates.

- **Session Management**: Managed via `CSteamNetworkingICESession` (or WebRTC equivalent) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp:43-62]().
- **Configuration**: ICE is enabled via `P2P_Transport_ICE_Enable` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp:65-95]().
- **Candidates**: The system gathers local candidates and exchanges them via signaling [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp:100-232]().

For details, see [ICE and NAT Traversal](#4.1).

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp:42-386](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.h:22-64]()

## Signaling System

P2P connections require a signaling mechanism to exchange connection information (rendezvous messages).

- **Interface**: Developers implement `ISteamNetworkingCustomSignaling` to integrate with their own backend [include/steam/isteamnetworkingcustomsignaling.h]().
- **Rendezvous Format**: Data is serialized into `CMsgSteamNetworkingP2PRendezvous` protobuf messages [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:1013-1080]().
- **Reliability**: Signals use a reliable retry mechanism with an RTO defined by `k_usecP2PSignalReliableRTO` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:46]().

For details, see [Signaling Service Integration](#4.3).

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:46](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:1013-1080]()

## Symmetric Connection Mode

Symmetric connect mode allows both peers to initiate connection attempts to each other simultaneously, resolving race conditions into a single connection.

- **Resolution**: If two peers connect to each other, the system uses connection IDs and identities to determine which connection to keep and which to discard [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:499-598]().
- **Configuration**: Enabled via `k_ESteamNetworkingConfig_SymmetricConnect` [README_P2P.md:43-45]().

For details, see [Symmetric Connect Mode](#4.2).

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:499-598](), [README_P2P.md:28-46]()

## Connection Roles and Control

### Controlling Agent

In P2P connections, one peer is designated as the "controlling agent" (usually the server or the peer with the higher connection ID in symmetric mode) which makes the primary decisions about route selection.

- `IsControllingAgent()` determines the role during ICE negotiation [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp:111]().
- The controlled agent adds `k_nRoutePenaltyNotNominated` to routes not selected by the controller [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:28]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:255-272](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp:105-111]()

---

# Page: ICE and NAT Traversal

# ICE and NAT Traversal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/common/steamnetworkingsockets_messages.proto
- src/external/steamwebrtc/ice_session.cpp
- src/external/steamwebrtc/ice_session.h
- src/external/steamwebrtc/steamwebrtc_internal.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_webrtc.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_webrtc.h
- tests/test_common.cpp
- tests/test_common.h

</details>



## Purpose and Overview

This document explains the Interactive Connectivity Establishment (ICE) protocol implementation and Network Address Translation (NAT) traversal techniques used in GameNetworkingSockets for establishing peer-to-peer connections. ICE allows direct connectivity between devices that would otherwise be unable to communicate due to NAT devices and firewalls.

The library provides two paths for ICE: a native "Valve" implementation (`CSteamNetworkingICESession`) and a wrapper for the WebRTC ICE stack (`CConnectionTransportP2PICE_WebRTC`).

Sources:
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp:3-13]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.cpp:3-7]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_webrtc.cpp:23-28]()

## ICE Architecture Overview

The ICE transport is a specialized P2P transport that manages candidate gathering, connectivity checks, and nomination. It interfaces with the signaling system to exchange candidates with the remote peer.

### Code Entity Space Mapping

The following diagram bridges the high-level ICE concepts to the specific classes and files in the codebase.

```mermaid
graph TD
    subgraph "Core P2P Logic"
        P2PConn["CSteamNetworkConnectionP2P (steamnetworkingsockets_p2p.h)"]
    end

    subgraph "ICE Transport Layer"
        BaseICE["CConnectionTransportP2PICE (steamnetworkingsockets_p2p_ice.h)"]
        WebRTCICE["CConnectionTransportP2PICE_WebRTC (steamnetworkingsockets_p2p_webrtc.h)"]
        ValveICE["CConnectionTransportP2PICE_Valve (Internal)"]
    end

    subgraph "Native Implementation Space"
        ICESess["CSteamNetworkingICESession (steamnetworkingsockets_ice_client.h)"]
        ICEInt["ICESessionInterface (steamnetworkingsockets_ice_client.h)"]
        RawSock["IRawUDPSocket (steamnetworkingsockets_lowlevel.h)"]
    end

    P2PConn -->|"owns"| BaseICE
    BaseICE <|-- WebRTCICE
    BaseICE <|-- ValveICE
    
    ValveICE -->|"uses"| ICESess
    ICESess -->|"manages 1..N"| ICEInt
    ICEInt -->|"owns"| RawSock
```

Sources:
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:159-163]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.h:22-26]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.h:144-150]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel.h:105-106]()

## Candidate Types and NAT Traversal

ICE uses different types of candidates (potential connection endpoints) to establish peer-to-peer connectivity. The library categorizes these using the `ICECandidateKind` enum.

| Candidate Kind | Code Identifier | Description |
|----------------|-----------------|-------------|
| Host | `ICECandidateKind::Host` | Local network interfaces (Private or Public IPs) |
| Server Reflexive | `ICECandidateKind::ServerReflexive` | Public IP:port discovered via STUN |
| Relayed | `ICECandidateKind::Relayed` | Relayed address discovered via TURN |
| Peer Reflexive | `ICECandidateKind::PeerReflexive` | Address discovered during connectivity checks |

Sources:
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.h:45-52]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.cpp:26-35]()

## Native ICE Session Implementation

The native implementation (`CSteamNetworkingICESession`) manages the lifecycle of STUN and TURN operations without external dependencies.

### Candidate Discovery Data Flow

The `ICESessionInterface` struct represents a single local network interface and handles the STUN/TURN state machine for that interface.

```mermaid
graph LR
    subgraph "STUN / TURN Operations"
        BindReq["QueueBindRequest()"]
        AllocReq["QueueAllocateRequest()"]
        RefReq["QueueRefreshRequest()"]
    end

    subgraph "Discovery Logic"
        HandleSTUN["RecvSTUNPacketCallback_t"]
        Notify["NotifyLocalCandidateDiscovered()"]
    end

    BindReq -->|"STUN BINDING"| HandleSTUN
    HandleSTUN -->|"Success"| Notify
    AllocReq -->|"TURN ALLOCATE"| HandleSTUN
    Notify -->|"Callback"| OnLocalCandidate["CSteamNetworkingICESession::OnLocalCandidateDiscovered"]
```

Sources:
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.h:60-150]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.h:127-136]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.cpp:85-102]()

### STUN and TURN Details
- **STUN Attributes**: Handled via `STUNAttribute` and `DecodeSTUNAttribute` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.cpp:85-102]().
- **TURN Auth**: Uses MD5-based long-term credentials (`m_arrTURNKey`) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.h:104-109]().
- **Keepalives**: Managed via `m_usecRefreshAfter` and periodic `QueueRefreshRequest` calls [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.h:111-114]().

## ICE Session Establishment Process

The initialization of ICE occurs in `CSteamNetworkConnectionP2P::CheckInitICE`. This function reads configuration, generates credentials, and starts gathering.

```mermaid
sequenceDiagram
    participant P2P as CSteamNetworkConnectionP2P
    participant ICE as CConnectionTransportP2PICE
    participant Sess as CSteamNetworkingICESession
    participant Signal as ISteamNetworkingConnectionSignaling

    P2P->>P2P: CheckInitICE()
    P2P->>ICE: Init(ICESessionConfig)
    ICE->>Sess: StartGathering()
    Sess->>Sess: LocalCandidateGathered()
    Sess->>ICE: LocalCandidateGathered()
    ICE->>Signal: Send CMsgICECandidate
    Signal->>ICE: Recv CMsgICERendezvous
    ICE->>Sess: AddRemoteIceCandidate()
    Note over Sess: Connectivity Checks Start
    Sess->>ICE: OnWritableState()
```

Sources:
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp:43-62]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_webrtc.cpp:46-65]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.h:46-46]()

## Route Evaluation and Selection

ICE routes are classified into several types to help the P2P transport selection logic.

| Route Kind | Code Constant |
|------------|---------------|
| Unknown | `k_ESteamNetTransport_Unknown` |
| TURN Relay | `k_ESteamNetTransport_TURN` |
| Local UDP | `k_ESteamNetTransport_UDPProbablyLocal` |
| Public UDP | `k_ESteamNetTransport_UDP` |

Route selection uses penalties to prefer better paths:
- **LAN Bonus**: Any route detected as a LAN route (via `IsRemoteAddressOnLocalSubnet`) avoids the `k_nRoutePenaltyNotLan` penalty [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:30-30]().
- **Nomination**: The controlling agent nominates a route. The controlled agent applies `k_nRoutePenaltyNotNominated` (100) to non-nominated routes [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:28-28]().

Sources:
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_webrtc.cpp:135-169]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:28-31]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.cpp:26-35]()

## Failure Diagnosis and Handling

The ICE transport tracks failures using internal close codes and summary messages.

- **Special Close Codes**:
    - `k_nICECloseCode_Local_UserNotEnabled`: ICE disabled in settings [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:39-39]().
    - `k_nICECloseCode_Local_Special`: Forced transport selection [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:40-40]().
- **Summary**: `m_msgICESessionSummary` collects stats like `remote_candidate_types` and `failure_reason_code` for diagnostics [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp:60-61]().

Sources:
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:38-42]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp:43-62]()

## WebRTC Implementation Details

When `STEAMNETWORKINGSOCKETS_ENABLE_WEBRTC` is defined, the library can use the WebRTC ICE stack via `CConnectionTransportP2PICE_WebRTC`.

- **Initialization**: Calls `g_SteamNetworkingSockets_CreateICESessionFunc` to create the session [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_webrtc.cpp:50-65]().
- **Data Flow**: `BSendData` is used to push packets into the WebRTC transport [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_webrtc.cpp:73-78]().
- **Route Updates**: `UpdateRoute()` polls the WebRTC session for the current active candidate pair [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_webrtc.cpp:120-134]().

Sources:
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_webrtc.cpp:23-28]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_webrtc.cpp:120-134]()
- [src/external/steamwebrtc/ice_session.cpp:77-85]()

---

# Page: Symmetric Connect Mode

# Symmetric Connect Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- README_P2P.md
- SECURITY.md
- examples/trivial_signaling_server.py
- src/common/steamnetworkingsockets_messages.proto
- src/steamnetworkingsockets/clientlib/SNP_WIRE_FORMAT.md
- src/steamnetworkingsockets/clientlib/csteamnetworkingmessages.cpp
- src/steamnetworkingsockets/clientlib/csteamnetworkingmessages.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.h

</details>



Symmetric Connect Mode is a feature in `GameNetworkingSockets` that simplifies peer-to-peer connection establishment when both peers initiate a connection to each other simultaneously. This mode prevents duplicate connections and provides a deterministic mechanism to resolve which peer should act as the "server" and which as the "client" in the connection.

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:69-107](), [README_P2P.md:28-46]()

## Problem and Solution

### The Problem with Simultaneous Connection Attempts
In peer-to-peer applications, two peers may attempt to connect simultaneously (e.g., in a lobby system where both click "Join" at the same time). Without handling, this leads to:
1. **Duplicate Connections**: Two separate sockets between the same peers.
2. **State Conflict**: Both sides trying to be the "controlling agent" for ICE or SDR routing.
3. **Application Complexity**: The application must manually reconcile which connection to use.

### Symmetric Connect Mode Solution
Symmetric Connect Mode handles these race conditions by:
1. **Detection**: Identifying matching inbound and outbound connection attempts.
2. **Role Resolution**: Using a deterministic algorithm (typically based on connection IDs) to decide which peer becomes the "controlling agent".
3. **Automatic Transition**: One peer's outbound connection is abandoned, and the other's is transitioned into an accepted inbound connection via `ChangeRoleToServerAndAccept()`.

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:498-598](), [README_P2P.md:49-67]()

## How It Works

### Logic Flow for Symmetric Handshake
The following diagram illustrates the interaction between `CSteamNetworkConnectionP2P` and the connection management logic when symmetric mode is active.

```mermaid
sequenceDiagram
    participant PeerA as "Peer A (CSteamNetworkConnectionP2P)"
    participant PeerB as "Peer B (CSteamNetworkConnectionP2P)"
    
    Note over PeerA,PeerB: Both set k_ESteamNetworkingConfig_SymmetricConnect = 1
    
    PeerA->>PeerB: Connect Request (Signal)
    PeerB->>PeerA: Connect Request (Signal)
    
    Note over PeerA: Recv P2P Signal
    PeerA->>PeerA: FindDuplicateConnection()
    
    alt Role Resolution: PeerA becomes "Server"
        PeerA->>PeerA: ChangeRoleToServerAndAccept()
        PeerA->>PeerB: ConnectOK Signal
        Note over PeerB: Abandons local outbound connection
    else Role Resolution: PeerB becomes "Server"
        PeerB->>PeerB: ChangeRoleToServerAndAccept()
        PeerB->>PeerA: ConnectOK Signal
        Note over PeerA: Abandons local outbound connection
    end
    
    Note over PeerA,PeerB: Single established connection exists
```
Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:498-598](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:685-760]()

## Implementation Details

### Enabling Symmetric Mode
Symmetric mode is controlled by the `k_ESteamNetworkingConfig_SymmetricConnect` option. It can be enabled:
1. **Explicitly**: By setting the option to `1` in the `SteamNetworkingConfigValue_t` array during `ConnectP2P`.
2. **Implicitly**: A `CSteamNetworkListenSocketP2P` can be configured with symmetric mode, which will then apply to all incoming connections it handles.

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:82-85](), [src/steamnetworkingsockets/clientlib/csteamnetworkingmessages.cpp:111-112]()

### Mapping Code Entities to Symmetric Logic
The following diagram bridges the high-level symmetric concept to the internal classes and methods responsible for its execution.

```mermaid
flowchart TD
    subgraph "Connection Management (Code Entities)"
        P2PConn["CSteamNetworkConnectionP2P"]
        FindDup["FindDuplicateConnection()"]
        ChangeRole["ChangeRoleToServerAndAccept()"]
        ListenSocket["CSteamNetworkListenSocketP2P"]
    end

    subgraph "Symmetric Logic State"
        SymFlag["m_connectionConfig.SymmetricConnect"]
        InitiatedRemotely["m_bConnectionInitiatedRemotely"]
        AgentRole["IsControllingAgent()"]
    end

    ListenSocket -->|BSupportsSymmetricMode| P2PConn
    P2PConn -->|Consults| SymFlag
    P2PConn -->|Triggers| FindDup
    FindDup -->|If Collision| ChangeRole
    ChangeRole -->|Sets| InitiatedRemotely
    InitiatedRemotely -->|Determines| AgentRole
```
Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:129-164](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:498-598](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:76-107]()

### Duplicate Connection Detection
The system uses `FindDuplicateConnection` to scan `g_mapP2PConnectionsByRemoteInfo`. A duplicate is defined as a connection that matches the remote identity and the local/remote virtual ports.

```cpp
// Defined in steamnetworkingsockets_p2p.cpp
CSteamNetworkConnectionP2P *FindDuplicateConnection(
    CSteamNetworkingSockets *pInterfaceLocal,
    int nLocalVirtualPort,
    const SteamNetworkingIdentity &identityRemote,
    int nRemoteVirtualPort,
    bool bOnlySymmetricConnections,
    CSteamNetworkConnectionP2P *pIgnore
);
```
Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:41-41](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:685-760]()

### Role Switching and Crypto Handshake
When a collision is resolved, the "winning" connection calls `ChangeRoleToServerAndAccept()`. This function:
1. Flushes existing connection state.
2. Sets `m_bConnectionInitiatedRemotely = true`.
3. Resets the cryptographic handshake to act as the responder (server).
4. Re-initializes transports like `CConnectionTransportP2PICE` with the correct `k_EICERole_Controlling` or `k_EICERole_Controlled` role.

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:498-598](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp:110-112]()

## Interaction with ISteamNetworkingMessages
The `ISteamNetworkingMessages` interface relies heavily on Symmetric Connect Mode. Because it provides a UDP-like "ad-hoc" interface, it must automatically create connections when `SendMessageToUser` is called. 

1. `CMessagesEndPoint::BCreateListenSocket()` sets `k_ESteamNetworkingConfig_SymmetricConnect` to `1` by default.
2. When two peers call `SendMessageToUser` simultaneously, the underlying `CSteamNetworkConnectionP2P` instances use Symmetric Connect logic to merge the attempts into a single session.

Sources: [src/steamnetworkingsockets/clientlib/csteamnetworkingmessages.cpp:103-123](), [src/steamnetworkingsockets/clientlib/csteamnetworkingmessages.h:136-150]()

## Transport Considerations
Role resolution is critical for ICE (Interactive Connectivity Establishment). The "Controlling Agent" (the peer who becomes the server) is responsible for nominating the final pair of candidates. 
* If symmetric mode is not used, simultaneous connections would result in two ICE sessions, potentially both trying to be "Controlling", leading to negotiation failure.
* Symmetric mode ensures one peer is `k_EICERole_Controlling` and the other is `k_EICERole_Controlled`.

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp:110-112](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:25-31]()

---

# Page: Signaling Service Integration

# Signaling Service Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- README_P2P.md
- SECURITY.md
- examples/trivial_signaling_client.cpp
- examples/trivial_signaling_client.h
- examples/trivial_signaling_server.py
- include/steam/steamnetworkingcustomsignaling.h
- src/common/steamnetworkingsockets_messages.proto
- src/steamnetworkingsockets/clientlib/SNP_WIRE_FORMAT.md
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.h

</details>



This page explains how to implement and integrate custom signaling services for P2P connection establishment in GameNetworkingSockets. P2P connections require an initial out-of-band communication mechanism ("signaling") to exchange necessary information before a direct peer-to-peer connection can be established. The library provides interfaces that enable you to implement your own signaling service to integrate with your existing infrastructure.

For information about P2P networking in general, see [P2P Networking](#4). For details about ICE and NAT traversal, see [ICE and NAT Traversal](#4.1).

## Signaling Service Overview

In P2P connections, peers need to exchange information such as:
- Network addresses and port numbers.
- ICE candidates for NAT traversal [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp:45-47]().
- Cryptographic parameters for secure communication (e.g., `CMsgSteamDatagramSessionCryptInfo`) [src/common/steamnetworkingsockets_messages.proto:26-47]().
- Connection identifiers (Local/Remote Connection IDs) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:130-140]().

The signaling service acts as an intermediary channel that relays this information between peers before a direct connection is established.

```mermaid
graph TD
    subgraph "Peer A"
        AppA["Application"]
        GNSA["GameNetworkingSockets API"]
        SignalingA["ISteamNetworkingConnectionSignaling"]
    end
    
    subgraph "Custom Signaling Service"
        SignalingServiceImpl["Your Signaling Implementation"]
    end
    
    subgraph "Peer B"
        AppB["Application"]
        GNSB["GameNetworkingSockets API"]
        SignalingB["ISteamNetworkingConnectionSignaling"]
    end
    
    AppA -->|"1. Connect"| GNSA
    GNSA -->|"2. Send Signal"| SignalingA
    SignalingA -->|"3. Deliver"| SignalingServiceImpl
    SignalingServiceImpl -->|"4. Deliver"| SignalingB
    SignalingB -->|"5. Receive Signal"| GNSB
    GNSB -->|"6. Connection Request"| AppB
    AppB -->|"7. Accept"| GNSB
    GNSB -->|"8. Send Signal"| SignalingB
    SignalingB -->|"9. Deliver"| SignalingServiceImpl
    SignalingServiceImpl -->|"10. Deliver"| SignalingA
    SignalingA -->|"11. Receive Signal"| GNSA
```
**Sources:** [include/steam/steamnetworkingcustomsignaling.h:7-20](), [README_P2P.md:75-95]()

## Core Interfaces

GameNetworkingSockets provides two primary interfaces that you need to implement for custom signaling:

### ISteamNetworkingConnectionSignaling

This interface is responsible for sending signals for a specific connection:

```mermaid
classDiagram
    class ISteamNetworkingConnectionSignaling {
        +bool SendSignal(HSteamNetConnection hConn, const SteamNetConnectionInfo_t& info, const void* pMsg, int cbMsg)
        +void Release()
    }
    
    note for ISteamNetworkingConnectionSignaling "Responsible for sending signals\nto the remote peer"
```

- `SendSignal()`: Called when the library needs to send signaling data to the remote peer. Must be thread-safe as it can be called from any thread [include/steam/steamnetworkingcustomsignaling.h:35-40]().
- `Release()`: Called when the connection no longer needs to send signals [include/steam/steamnetworkingcustomsignaling.h:46-47]().

### ISteamNetworkingSignalingRecvContext

This interface handles incoming signals:

```mermaid
classDiagram
    class ISteamNetworkingSignalingRecvContext {
        +ISteamNetworkingConnectionSignaling* OnConnectRequest(HSteamNetConnection hConn, const SteamNetworkingIdentity& identityPeer, int nLocalVirtualPort)
        +void SendRejectionSignal(const SteamNetworkingIdentity& identityPeer, const void* pMsg, int cbMsg)
    }
    
    note for ISteamNetworkingSignalingRecvContext "Used when processing\nreceived signals"
```

- `OnConnectRequest()`: Called when a signal represents a connection request. Returns a new signaling object for the connection or null to ignore/reject [include/steam/steamnetworkingcustomsignaling.h:71-75]().
- `SendRejectionSignal()`: Called to communicate rejection or failure to the remote peer [include/steam/steamnetworkingcustomsignaling.h:89-93]().

**Sources:** [include/steam/steamnetworkingcustomsignaling.h:20-97]()

## Rendezvous Message Format

P2P signals typically carry a `CMsgSteamNetworkingP2PRendezvous` protobuf message. This message contains several critical fields for route establishment:

| Field | Purpose |
| :--- | :--- |
| `from_connection_id` | The local connection ID of the sender [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:145](). |
| `connect_request` | Encapsulates the cryptographic handshake and initial connection metadata. |
| `ice` | Contains ICE-specific data like `CMsgICERendezvous` (candidates, ufrag, pwd) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.h:41-42](). |
| `reliable_msg_id` | Sequence number for signaling messages that require reliability [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:145-146](). |

**Sources:** [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:140-160](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.h:41-42]()

## Reliable Unacked Message Queue

Because signaling services are often unreliable (best-effort), the library maintains a mechanism to ensure critical rendezvous messages (like connection requests) are delivered.

- **RTO**: The retry timeout for reliable P2P signals is defined by `k_usecP2PSignalReliableRTO` (1 second) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:46]().
- **Message IDs**: Each signal is assigned a `m_nLastSendRendesvousMessageID`. The peer tracks the `m_nLastRecvRendesvousMessageID` to detect duplicates and order [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:145-146]().
- **Min Interval**: Signals are throttled to prevent flooding the signaling service, controlled by `k_usecP2PSignalMinSendInterval` (100ms) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:49]().

**Sources:** [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:40-50](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:45-50]()

## Example Implementation: Trivial Signaling Client

The repository includes a reference implementation in `trivial_signaling_client.cpp`. It demonstrates how to wrap a simple TCP socket into the `ISteamNetworkingConnectionSignaling` interface.

```mermaid
classDiagram
    class ITrivialSignalingClient {
        <<Interface>>
        +CreateSignalingForConnection()
        +Poll()
        +Release()
    }
    
    class CTrivialSignalingClient {
        -SOCKET m_sock
        -string m_sGreeting
        -deque m_queueSend
        +Send(string)
        +Poll()
    }
    
    class ConnectionSignaling {
        -CTrivialSignalingClient* m_pOwner
        -string m_sPeerIdentity
        +SendSignal(HSteamNetConnection, SteamNetConnectionInfo_t, void*, int)
    }
    
    ITrivialSignalingClient <|-- CTrivialSignalingClient
    ISteamNetworkingConnectionSignaling <|-- ConnectionSignaling
    CTrivialSignalingClient "1" *-- "many" ConnectionSignaling : manages
```

### Signal Encoding
The trivial example uses a simple text-based protocol where signals are hex-encoded:
1. The peer identity is prepended.
2. The binary message is converted to hex digits.
3. A newline `\n` terminates the signal [examples/trivial_signaling_client.cpp:88-98]().

### Fault Simulation
The example includes built-in loss and duplication simulation (`m_nLossPct`, `m_nDupPct`) to test the library's robustness against unreliable signaling channels [examples/trivial_signaling_client.cpp:100-111]().

**Sources:** [examples/trivial_signaling_client.cpp:59-120](), [examples/trivial_signaling_client.h:12-28]()

## ICE Integration

When ICE is enabled (`STEAMNETWORKINGSOCKETS_ENABLE_ICE`), the connection gathers candidates and formats them into the rendezvous signal.

```mermaid
sequenceDiagram
    participant CSteamNetworkConnectionP2P
    participant CConnectionTransportP2PICE
    participant ISteamNetworkingConnectionSignaling
    
    CSteamNetworkConnectionP2P->>CConnectionTransportP2PICE: CheckInitICE()
    Note over CConnectionTransportP2PICE: Gather Local Candidates
    CConnectionTransportP2PICE->>CSteamNetworkConnectionP2P: LocalCandidateGathered()
    CSteamNetworkConnectionP2P->>ISteamNetworkingConnectionSignaling: SendSignal(CMsgICERendezvous)
```

- `CheckInitICE()`: Generates local ufrag and password fragments [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp:102-108]().
- `PopulateRendezvousMsg()`: Serializes ICE-specific data into the outgoing signal [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.h:41]().

**Sources:** [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp:43-112](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.h:22-63]()

## Summary of Integration Steps

1. **Implement `ISteamNetworkingConnectionSignaling`**: Handle the actual transmission of the `void* pMsg` buffer over your service [include/steam/steamnetworkingcustomsignaling.h:35]().
2. **Implement `ISteamNetworkingSignalingRecvContext`**: Provide a factory for creating signaling objects when an inbound connection request arrives [include/steam/steamnetworkingcustomsignaling.h:71]().
3. **Initiate Connection**: Call `ConnectP2PCustomSignaling()` passing your custom signaling object [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:471]().
4. **Process Inbound**: When your service receives data, call `ReceivedP2PCustomSignal()` to inject it into the state machine [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:779]().

**Sources:** [include/steam/isteamnetworkingsockets.h:1-100](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:471-825]()

---

# Page: Low-Level Socket Management

# Low-Level Socket Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/common/steamnetworkingsockets_messages.proto
- src/public/tier1/fmtstr.h
- src/public/tier1/netadr.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel_misc.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_mock.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_socketthread.cpp
- src/tier1/ipv6text.h
- src/tier1/netadr.cpp
- tests/test_p2p.cpp

</details>



This document describes the low-level socket management system in GameNetworkingSockets, focusing on how the library interfaces with operating system socket APIs, handles packet sending/receiving, implements network simulation, and manages the service thread for packet polling.

The low-level socket management layer serves as the foundation for the higher-level connection management ([Connection Management](#2.2)) and transport layers ([Transport Layer](#2.3)). It abstracts platform-specific socket details and provides unified interfaces for sending and receiving UDP packets.

## Overview

The low-level socket system in GameNetworkingSockets provides:

1.  Cross-platform UDP socket management via `IRawUDPSocket` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel.h:105-174]().
2.  Efficient packet polling using platform-specific mechanisms (epoll, poll, WSAEventSelect) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_socketthread.cpp:93-102]().
3.  Network condition simulation (packet loss, lag, jitter, reordering) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_socketthread.cpp:6-9]().
4.  Thread-safe packet processing through a dedicated service thread [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_socketthread.cpp:3-8]().
5.  A global locking hierarchy to prevent deadlocks and ensure thread safety [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel_misc.cpp:53-55]().

```mermaid
flowchart TD
    subgraph "Low-Level Socket System"
        RawSocket["IRawUDPSocket Interface"]
        SocketImpl["CRawUDPSocketImpl"]
        BoundSocket["IBoundUDPSocket Interface"]
        SharedSocket["CSharedSocket"]
        
        ThreadMgmt["Socket Thread Management"]
        Polling["Socket Polling Loop"]
        PacketProc["RecvPktInfo_t Processing"]
        
        NetSim["Network Simulation (Fake Lag/Loss)"]
        LockSys["Global Locking Hierarchy"]
        ThinkerSys["Thinker System (Tasks)"]
        
        RawSocket --> SocketImpl
        RawSocket --> BoundSocket
        BoundSocket --> SharedSocket
        
        SocketImpl --> Polling
        Polling --> PacketProc
        ThreadMgmt --> Polling
        
        SocketImpl --> NetSim
    end
    
    App["Application Code"] --> RawSocket
    App --> BoundSocket
    
    SocketImpl --> OS["OS Socket APIs (Berkeley/Winsock)"]
```

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel.h:49-62](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_socketthread.cpp:1-15](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel_misc.cpp:53-55]()

## Socket Classes and Interfaces

The system provides several levels of socket abstractions to handle different connectivity patterns:

### IRawUDPSocket Interface
This is the base interface for all UDP communication. It provides methods for sending packets, which may be subject to simulated network conditions like fake loss or lag [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel.h:105-174]().

Key operations:
*   `BSendRawPacket()`: Sends a single buffer to a destination [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel.h:113-125]().
*   `BSendRawPacketGather()`: Sends multiple buffers (gather-write) to a destination [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel.h:128-134]().
*   `Close()`: Logically closes the socket, though physical closure may be slightly delayed [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel.h:139-139]().
*   `SetCallbackRecvPacket()`: Assigns the `CRecvPacketCallback` used when data arrives [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel.h:164-164]().

### CSharedSocket and IBoundUDPSocket
`CSharedSocket` manages a single underlying `IRawUDPSocket` that can communicate with multiple remote hosts. It acts as a multiplexer, routing incoming packets to specific `IBoundUDPSocket` instances based on the remote address.

```mermaid
classDiagram
    class IRawUDPSocket {
        <<interface>>
        +m_boundAddr: SteamNetworkingIPAddr
        +BSendRawPacket() bool
        +BSendRawPacketGather() bool
        +Close() void
        +SetCallbackRecvPacket() void
    }
    
    class CRecvPktInfo_t {
        +m_pPkt: void*
        +m_cbPkt: int
        +m_adrFrom: netadr_t
        +m_pSock: IRawUDPSocket*
    }
    
    class CRecvPacketCallback {
        +m_fnCallback: FCallbackRecvPacket
        +m_pContext: void*
        +operator(info) void
    }

    IRawUDPSocket ..> CRecvPktInfo_t : "Passes to callback"
    CRecvPacketCallback o-- CRecvPktInfo_t : "Invokes"
```

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel.h:50-62](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel.h:75-102](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel.h:105-174]()

## Threading and Polling Model

The library manages a dedicated background thread (the "Socket Thread") to handle I/O operations efficiently without blocking the main application thread.

### The Socket Thread
The socket thread is responsible for:
*   Polling OS sockets (using `poll`, `epoll`, or `WSAEventSelect`) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_socketthread.cpp:7-9]().
*   Draining received packets and dispatching them to registered callbacks.
*   Managing the `Thinker` system for scheduled tasks like retransmissions [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_socketthread.cpp:19-20]().
*   Executing background tasks that do not require the global lock.

### Polling Mechanism
On Posix platforms, the system uses a standard `poll` or `epoll` loop. On Windows, it leverages `WSAEventSelect` to associate socket events with Win32 Event objects, allowing the thread to sleep until data is ready or a timeout occurs [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_socketthread.cpp:27-37]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_socketthread.cpp:1-20](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_socketthread.cpp:93-102]()

## Locking Hierarchy

To ensure thread safety across the service thread and application threads, the library uses a global locking strategy.

### Global Lock
Most internal data structures are protected by a single recursive global lock (`s_mutexGlobalLock`) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel_misc.cpp:54-54](). 

### Lock Hygiene and Debugging
The library includes a sophisticated lock debugging system that:
*   Enforces a strict lock order to prevent deadlocks [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel_misc.cpp:202-206]().
*   Warns if a lock is held for an excessive amount of time (e.g., >5ms) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel_misc.cpp:69-72]().
*   Tracks lock acquisition via "tags" to identify which code paths are causing contention [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel_misc.cpp:151-173]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel_misc.cpp:49-80](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel_misc.cpp:189-232]()

## Platform Abstractions

The library provides helpers to classify and manage IP addresses across different network topologies.

### IP Classification
The `ClassifyIP` function identifies the nature of an address (IPv4 vs IPv6, Public vs LAN vs Localhost). This is critical for P2P route selection and determining if a connection should be prioritized as "local" [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_socketthread.cpp:104-165]().

### Mock Network
For testing, the library can bypass the OS socket layer entirely and use a "Mock" network. This allows for deterministic testing of NAT traversal and congestion control in a controlled environment [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_mock.h:12-30]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_socketthread.cpp:104-174](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_mock.h:1-92]()

## Related Systems

The low-level socket management layer interacts closely with two other core systems:

### Network Condition Simulation
Detailed control over fake packet loss, lag, and jitter is provided by the simulation layer. This allows developers to test application behavior under poor network conditions.
For details, see [Network Condition Simulation](#5.1).

### Thinker System
The library uses a unified task scheduling system called "Thinkers." This system handles periodic events such as connection heartbeats, retransmission timers, and ICE connectivity checks.
For details, see [Thinker System](#5.2).

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_socketthread.cpp:6-19](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:135-145]()

---

# Page: Network Condition Simulation

# Network Condition Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/steam/steamnetworkingtypes.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel_misc.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_mock.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_socketthread.cpp
- src/steamnetworkingsockets/steamnetworkingsockets_internal.h
- tests/stun_server.py
- tests/test_p2p.cpp
- tests/test_p2p.py

</details>



The Network Condition Simulation system in GameNetworkingSockets allows developers to test their applications under a wide variety of network conditions. This helps identify problems that might occur in the real world but are difficult to reproduce in a controlled development environment. By simulating conditions like packet loss, latency, jitter, reordering, and bandwidth limitations, you can ensure your application behaves correctly even under challenging network conditions.

For information about the general socket structure and implementation, see [Low-Level Socket Management](#5).

## Overview of Network Simulation Features

GameNetworkingSockets provides a comprehensive set of network simulation features that can be configured at runtime:

1.  **Packet Loss Simulation** - Randomly drops packets to simulate unreliable networks.
2.  **Latency Simulation** - Adds artificial delay to packets.
3.  **Packet Reordering** - Simulates packets arriving out of order.
4.  **Bandwidth Limitation** - Restricts the send and receive rates using a token bucket mechanism.
5.  **Jitter** - Simulates variable latency.
6.  **Mock Network Layer** - A sophisticated testing framework that simulates complex NAT topologies, gateways, and internal/external latencies without requiring actual network hardware.

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_socketthread.cpp:5-9](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_mock.h:12-29]()

## Configuration Parameters

Network condition simulation is controlled through global configuration parameters. While these are often set via the `ISteamNetworkingUtils` interface, the internal implementation classifies IP addresses to determine which simulation rules apply (e.g., distinguishing between LAN and Public Internet).

### IP Classification Logic
The library uses `ClassifyIP` to determine the "nature" of a route, which influences how simulation and routing are handled:

| Flag | Meaning | Source Logic |
| :--- | :--- | :--- |
| `k_nIPClassify_Localhost` | Loopback address | `127.0.0.1` or `::1` |
| `k_nIPClassify_LAN` | Private network space | `10.x.x.x`, `192.168.x.x`, `fc00::/7` |
| `k_nIPClassify_Public` | Simulated or real internet | `127.0.100.x` (Mock) or standard public IPs |
| `k_nIPClassify_Mock` | Part of the mock framework | Addresses in the `127.0.x.x` range when mock is active |

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_socketthread.cpp:104-165](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_socketthread.cpp:181-195]()

## Mock Network Framework

The Mock Network system allows for deterministic testing of P2P scenarios, including NAT traversal and ICE. It is enabled via `STEAMNETWORKINGSOCKETS_ENABLE_MOCK`.

### Mock Entity Mapping
The following diagram bridges the natural language concepts of network topology to the specific structures defined in `steamnetworkingsockets_mock.h`.

```mermaid
graph TD
    subgraph "Mock Topology Space"
        NAT["NAT Gateway"]
        Adapter["Network Interface"]
        Config["Global Mock Config"]
    end

    subgraph "Code Entity Space"
        TEST_mocknetwork_gateway_t["TEST_mocknetwork_gateway_t"]
        TEST_mocknetwork_interface_t["TEST_mocknetwork_interface_t"]
        TEST_mocknetwork_config_t["TEST_mocknetwork_config_t"]
        TEST_mocknetwork_nat_type["TEST_mocknetwork_nat_type"]
    end

    NAT --- TEST_mocknetwork_gateway_t
    Adapter --- TEST_mocknetwork_interface_t
    Config --- TEST_mocknetwork_config_t
    
    TEST_mocknetwork_gateway_t -->|"m_natType"| TEST_mocknetwork_nat_type
    TEST_mocknetwork_config_t -->|"m_vecGateways"| TEST_mocknetwork_gateway_t
    TEST_mocknetwork_config_t -->|"m_vecInterfaces"| TEST_mocknetwork_interface_t
```

### Mock Configuration Details
- **Gateways**: Defined by `TEST_mocknetwork_gateway_t`. Can simulate `FullCone`, `RestrictedCone`, `PortRestrictedCone`, or `Symmetric` NAT types [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_mock.h:14-29]().
- **Latency Models**:
    - `m_nInternalLatencyMS`: Host to Gateway (VPN/Tunnel) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_mock.h:42-44]().
    - `m_nExternalLatencyMS`: Gateway to Internet (WAN) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_mock.h:46-48]().
    - `m_nSendLatencyMS`: Local interface jitter/delay [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_mock.h:60-62]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_mock.h:31-82]()

## Implementation Architecture

The simulation is integrated into the low-level socket thread, intercepting packets before they reach the OS or the application.

```mermaid
flowchart TD
    subgraph "SNP & Connection Layer"
        SNP["SNP Logic"]
    end

    subgraph "Socket Thread Simulation"
        Lagger["CPacketLagger (Lag/Jitter)"]
        MockNet["Mock Network Layer (NAT/Route)"]
        Loss["Drop Logic (Loss)"]
    end

    subgraph "Transport"
        UDP["IRawUDPSocket / OS UDP"]
    end

    SNP --> Loss
    Loss --> Lagger
    Lagger --> MockNet
    MockNet --> UDP
```

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_socketthread.cpp:1-10](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_mock.h:84-86]()

## Testing with P2P Simulation

The `test_p2p.py` and `test_p2p.cpp` files demonstrate how to orchestrate complex network tests using both the mock network and external signaling.

### Signaling Simulation
The P2P test suite allows simulating loss and duplication specifically for the signaling channel (out-of-band data):
- `--signaling-loss <pct>`: Drops outbound signals [tests/test_p2p.cpp:79]().
- `--signaling-dup <pct>`: Duplicates outbound signals [tests/test_p2p.cpp:80]().

### Mock STUN/TURN Server
For ICE testing, `stun_server.py` provides a minimal STUN/TURN implementation that supports:
- **Binding Requests**: For reflexive address discovery [tests/stun_server.py:31-32]().
- **TURN Allocations**: With configurable `TURN_DEFAULT_LIFETIME` [tests/stun_server.py:21-23]().
- **Artificial Relay Latency**: Via `_schedule_relay_send` which uses a delayed send queue [tests/stun_server.py:88-93]().

Sources: [tests/test_p2p.cpp:79-96](), [tests/stun_server.py:1-43]()

## Monitoring and Diagnostics

During simulation, the library tracks ICE counters and route types to verify that the expected network path is being taken (e.g., verifying that a Symmetric NAT forces a TURN relay).

| Metric | Source | Purpose |
| :--- | :--- | :--- |
| `TEST ROUTE` | `PrintRouteInfo()` | Identifies if the path is `local`, `udp`, or `relay` [tests/test_p2p.cpp:139-154](). |
| `TEST_ICE_ctr_xxx` | `RunProcessInThread` | Parsed from stdout to verify ICE candidate success/failure [tests/test_p2p.py:126-128](). |

Sources: [tests/test_p2p.cpp:139-154](), [tests/test_p2p.py:115-134]()

## Conclusion

Network condition simulation in GameNetworkingSockets is not merely a "lag switch" but a comprehensive virtualization of the network stack. By utilizing the `TEST_mocknetwork` structures and the accompanying Python orchestration scripts, developers can validate their application's performance across everything from perfect LANs to complex, multi-layered NAT environments with high loss and jitter.

---

# Page: Thinker System

# Thinker System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/steam/steamnetworkingsockets.h
- src/public/minbase/minbase_decls.h
- src/public/minbase/minbase_macros.h
- src/public/tier0/memdbgon.h
- src/public/tier1/utlpriorityqueue.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h
- src/steamnetworkingsockets/steamnetworkingsockets_thinker.cpp
- src/steamnetworkingsockets/steamnetworkingsockets_thinker.h

</details>



## Overview

The Thinker System is a periodic task scheduling and processing framework that serves as the foundation for time-based operations throughout the `GameNetworkingSockets` library. It provides a standardized way for various components—such as connections, ICE sessions, and congestion controllers—to schedule work to be performed at specific times without requiring dedicated threads or complex timer management. For information about low-level socket implementation, see Low-Level Socket Management.

Sources: [src/steamnetworkingsockets/steamnetworkingsockets_thinker.h:11-15]()

## Core Components

The Thinker System is built around several key entities that manage the lifecycle and execution of scheduled tasks.

| Entity | Role |
| :--- | :--- |
| `IThinker` | Base interface for any object requiring periodic callbacks. |
| `s_queueThinkers` | A global `CUtlPriorityQueue` of `IThinker` pointers, sorted by scheduled time. |
| `ScheduledMethodThinker` | A template wrapper that allows scheduling a specific class method as a callback. |
| `Thinker_ProcessThinkers` | The main execution loop called by the service thread. |

Sources: [src/steamnetworkingsockets/steamnetworkingsockets_thinker.h:21-83](), [src/steamnetworkingsockets/steamnetworkingsockets_thinker.cpp:30-47]()

### Class Hierarchy

The system provides multiple levels of abstraction to handle different locking requirements.

```mermaid
classDiagram
    class "IThinker" {
        -SteamNetworkingMicroseconds m_usecNextThinkTime
        -int m_queueIndex
        +SetNextThinkTime(usecTarget)
        +EnsureMinThinkTime(usecTarget)
        +ClearNextThinkTime()
        +SetNextThinkTimeASAP()
        +TryLock() bool
        #Think(usecNow)*
    }
    
    class "ILockableThinker~L~" {
        +L* m_pLock
        +TryLock() bool
        +Unlock()
    }
    
    class "ScheduledMethodThinker~TOuter~" {
        -TOuter* m_pOuter
        -TMethod m_method
        +Schedule(usecWhen)
        +Cancel()
    }
    
    class "ScheduledMethodThinkerLockable~TOuter~" {
        +TryLock() bool
        +Think(usecNow)
    }
    
    IThinker <|-- "ILockableThinker~L~"
    IThinker <|-- "ScheduledMethodThinker~TOuter~"
    "ScheduledMethodThinker~TOuter~" <|-- "ScheduledMethodThinkerLockable~TOuter~"
```

Sources: [src/steamnetworkingsockets/steamnetworkingsockets_thinker.h:21-192]()

## Scheduling Mechanism

The Thinker System uses a priority queue to track when components need processing. Time is measured in `SteamNetworkingMicroseconds`.

### Key Constants
- `k_nThinkTime_Never` (`INT64_MAX`): Indicates no scheduled processing [src/steamnetworkingsockets/steamnetworkingsockets_thinker.h:17]().
- `k_nThinkTime_ASAP` (`1`): Indicates immediate processing is required (0 is avoided to prevent confusion with uninitialized variables) [src/steamnetworkingsockets/steamnetworkingsockets_thinker.h:18]().

### The Scheduling Flow
When a thinker calls `SetNextThinkTime()`, it is inserted into `s_queueThinkers`. The queue uses `ThinkerSetIndex` to track the element's position (`m_queueIndex`), allowing $O(\log n)$ updates via `RevaluateElement` if the schedule changes.

```mermaid
sequenceDiagram
    participant "CSteamNetworkConnectionBase" as Conn
    participant "IThinker" as IT
    participant "s_queueThinkers" as TQ
    participant "ServiceThread" as ST
    
    Conn->>IT: SetNextThinkTime(usecNow + 5000)
    IT->>TQ: Insert() or RevaluateElement()
    
    Note over ST, TQ: Service thread wakes up
    ST->>TQ: Thinker_ProcessThinkers()
    TQ-->>ST: Pop IThinker (m_usecNextThinkTime <= usecNow)
    ST->>IT: TryLock()
    IT-->>ST: Success
    ST->>IT: Think(usecNow)
    IT->>Conn: Retransmit packets / Keepalive
    ST->>IT: Unlock()
```

Sources: [src/steamnetworkingsockets/steamnetworkingsockets_thinker.cpp:71-173](), [src/steamnetworkingsockets/steamnetworkingsockets_thinker.cpp:185-244]()

## Priority Queue Implementation

The system relies on `CUtlPriorityQueue` with a custom comparator `ThinkerLess`.

- **Comparator**: `ThinkerLess` ensures that the element with the *smallest* (earliest) timestamp is at the head of the heap [src/steamnetworkingsockets/steamnetworkingsockets_thinker.cpp:30-36]().
- **Performance**:
    - **Insert**: $O(\log n)$ [src/public/tier1/utlpriorityqueue.h:213-220]().
    - **RemoveAtHead**: $O(\log n)$ [src/public/tier1/utlpriorityqueue.h:103-114]().
    - **RevaluateElement**: $O(\log n)$ when an existing thinker updates its schedule [src/public/tier1/utlpriorityqueue.h:132-149]().

Sources: [src/steamnetworkingsockets/steamnetworkingsockets_thinker.cpp:43-47](), [src/public/tier1/utlpriorityqueue.h:25-90]()

## Execution and Thread Safety

The global function `Thinker_ProcessThinkers` is responsible for task execution. It manages thread safety using a "Try-Lock" pattern to avoid deadlocks between the global thinker lock and component-specific locks.

### The Try-Lock Pattern
1. The service thread acquires `s_mutexThinkerTable` [src/steamnetworkingsockets/steamnetworkingsockets_thinker.cpp:188]().
2. It checks the head of the queue. If `m_usecNextThinkTime > usecNow`, it stops [src/steamnetworkingsockets/steamnetworkingsockets_thinker.cpp:208]().
3. It removes the thinker from the queue and calls `TryLock()` [src/steamnetworkingsockets/steamnetworkingsockets_thinker.cpp:218]().
4. **If `TryLock()` fails**: The thinker is rescheduled for 1ms in the future (`usecNow + 1000`) and the loop continues to the next task [src/steamnetworkingsockets/steamnetworkingsockets_thinker.cpp:224-229]().
5. **If `TryLock()` succeeds**: The global `s_mutexThinkerTable` is released, the thinker's `Think()` method is executed, and then the global lock is re-acquired for the next iteration [src/steamnetworkingsockets/steamnetworkingsockets_thinker.cpp:233-242]().

Sources: [src/steamnetworkingsockets/steamnetworkingsockets_thinker.cpp:185-244](), [src/steamnetworkingsockets/steamnetworkingsockets_thinker.h:49-51]()

## Helper Classes

### ScheduledMethodThinker
This template allows a class to have multiple independent timers by embedding `ScheduledMethodThinker` objects as members.

```cpp
// Example: Retransmission timer in SNP
ScheduledMethodThinker<CSteamNetworkConnectionBase> m_thinkerRetransmit;

// Initialization
m_thinkerRetransmit.Schedule( this, &CSteamNetworkConnectionBase::RetransmitThink, usecNext );
```

Sources: [src/steamnetworkingsockets/steamnetworkingsockets_thinker.h:98-161]()

### ScheduledMethodThinkerLockable
A specialized version for objects that require their own mutex (like `CSteamNetworkConnectionBase`) to be held during the callback. It automatically calls `pOuter->TryLock()` before execution and `pOuter->Unlock()` after [src/steamnetworkingsockets/steamnetworkingsockets_thinker.h:165-188]().

## System Integration

The Thinker System is heavily utilized by:
- **`CSteamNetworkConnectionBase`**: For RTO (Retransmission Timeout) and connection heartbeats [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:43]().
- **`SSNPSenderState`**: For Nagle timers and delayed ACKs [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:93-94]().
- **ICE Sessions**: For STUN binding request retransmissions and consent checks.

```mermaid
flowchart LR
    subgraph "Thinker Sources"
        SNP["SNP (Nagle/Retransmit)"]
        ICE["ICE (STUN Checks)"]
        Conn["Connection (Timeouts)"]
    end

    subgraph "Core Engine"
        PQ["s_queueThinkers (Priority Queue)"]
        Proc["Thinker_ProcessThinkers()"]
    end

    SNP -->|Schedule| PQ
    ICE -->|Schedule| PQ
    Conn -->|Schedule| PQ

    Proc -->|Pop & Lock| PQ
    Proc -->|Callback| SNP
    Proc -->|Callback| ICE
    Proc -->|Callback| Conn
```

Sources: [src/steamnetworkingsockets/steamnetworkingsockets_thinker.h:11-15](), [src/steamnetworkingsockets/steamnetworkingsockets_thinker.cpp:185-188]()

---

# Page: Network Statistics and Diagnostics

# Network Statistics and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/common/percentile_generator.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h
- src/steamnetworkingsockets/steamnetworking_stats.h
- src/steamnetworkingsockets/steamnetworking_statsutils.h
- src/steamnetworkingsockets/steamnetworkingsockets_shared.cpp
- src/steamnetworkingsockets/steamnetworkingsockets_stats.cpp

</details>



## Introduction

The GameNetworkingSockets library includes a comprehensive system for gathering, analyzing, and reporting network statistics. This system provides detailed insights into network performance, helps diagnose connection issues, and informs critical decisions such as path selection and congestion control. This document covers the statistics tracking components, how metrics are collected, stored, and utilized throughout the library.

Sources: [src/steamnetworkingsockets/steamnetworking_statsutils.h:3-4](), [src/steamnetworkingsockets/steamnetworking_stats.h:2-5]()

## Core Statistical Metrics

GameNetworkingSockets tracks numerous metrics that provide insights into the health and performance of network connections. The most important metrics include:

- **Ping (Latency)**: Round-trip time between endpoints.
- **Packet Loss**: Percentage of packets that fail to arrive.
- **Jitter**: Variance in packet arrival times.
- **Packet Sequence Issues**: Out-of-order, duplicate, or delayed packets.
- **Data Rates**: Bytes and packets sent/received per second.
- **Quality**: A composite score of connection reliability.

These metrics are tracked both as instantaneous values (recent measurements) and lifetime aggregates (historical data over the entire connection).

```mermaid
graph TD
    subgraph "Key Network Metrics"
        Ping["Ping Measurements"]
        Loss["Packet Loss"]
        Jitter["Jitter (Latency Variance)"]
        Sequence["Sequence Abnormalities"]
        Rates["Data Rates"]
        Quality["Connection Quality Score"]
    end

    subgraph "Statistical Processing"
        Raw["Raw Measurements"] --> Process["Statistical Processing"]
        Process --> Instant["Instantaneous Stats"]
        Process --> Lifetime["Lifetime Stats"]
        Process --> Histograms["Statistical Distributions"]
    end

    Ping --> Raw
    Loss --> Raw
    Jitter --> Raw
    Sequence --> Raw
    Rates --> Raw
    Quality --> Raw
```

Sources: [src/steamnetworkingsockets/steamnetworking_stats.h:29-66](), [src/steamnetworkingsockets/steamnetworking_stats.h:205-331]()

## Data Structures and Organization

### Core Statistics Structures

The statistics system is built around several key data structures that organize and represent network measurements:

```mermaid
classDiagram
    class SteamDatagramLinkStats {
        +SteamDatagramLinkInstantaneousStats m_latest
        +SteamDatagramLinkLifetimeStats m_lifetime
        +SteamDatagramLinkInstantaneousStats m_latestRemote
        +SteamDatagramLinkLifetimeStats m_lifetimeRemote
        +float m_flAgeLatestRemote
        +float m_flAgeLifetimeRemote
        +Clear()
    }
    
    class SteamDatagramLinkInstantaneousStats {
        +float m_flOutPacketsPerSec
        +float m_flOutBytesPerSec
        +float m_flInPacketsPerSec
        +float m_flInBytesPerSec
        +int m_nPingMS
        +float m_flPacketsDroppedPct
        +float m_flPacketsWeirdSequenceNumberPct
        +int m_usecMaxJitter
        +int m_nSendRate
        +int m_nPendingBytes
        +Clear()
    }
    
    class SteamDatagramLinkLifetimeStats {
        +int m_nConnectedSeconds
        +int64 m_nPacketsSent
        +int64 m_nBytesSent
        +int64 m_nPacketsRecv
        +int64 m_nBytesRecv
        +int64 m_nPktsRecvSequenced
        +int64 m_nPktsRecvDropped
        +int64 m_nPktsRecvOutOfOrder
        +int64 m_nPktsRecvDuplicate
        +PingHistogram m_pingHistogram
        +QualityHistogram m_qualityHistogram
        +JitterHistogram m_jitterHistogram
        +Clear()
    }
    
    SteamDatagramLinkStats --> SteamDatagramLinkInstantaneousStats
    SteamDatagramLinkStats --> SteamDatagramLinkLifetimeStats
    SteamDatagramLinkLifetimeStats --> PingHistogram
    SteamDatagramLinkLifetimeStats --> QualityHistogram
    SteamDatagramLinkLifetimeStats --> JitterHistogram
```

**`SteamDatagramLinkInstantaneousStats`** contains current metrics about a connection, such as recent ping times, packet rates, and loss percentages [src/steamnetworkingsockets/steamnetworking_stats.h:29-66]().

**`SteamDatagramLinkLifetimeStats`** maintains aggregate statistics over the entire lifetime of a connection, including total packets sent/received, various histograms, and statistical percentiles [src/steamnetworkingsockets/steamnetworking_stats.h:205-331]().

**`SteamDatagramLinkStats`** combines both instantaneous and lifetime stats, including both local measurements and those received from the remote peer [src/steamnetworkingsockets/steamnetworking_stats.h:334-363]().

Sources: [src/steamnetworkingsockets/steamnetworking_stats.h:29-66](), [src/steamnetworkingsockets/steamnetworking_stats.h:205-331](), [src/steamnetworkingsockets/steamnetworking_stats.h:334-363]()

### Statistical Distributions and Histograms

To provide richer statistical information, the system maintains several histogram data structures that track the distribution of key metrics:

- **`PingHistogram`**: Buckets ping times from <25ms to >300ms [src/steamnetworkingsockets/steamnetworking_stats.h:69-122]().
- **`QualityHistogram`**: Tracks connection quality intervals (e.g., 100%, 99%, 97%) [src/steamnetworkingsockets/steamnetworking_stats.h:125-167]().
- **`JitterHistogram`**: Categorizes jitter from negligible (<1ms) to >20ms [src/steamnetworkingsockets/steamnetworking_stats.h:170-203]().

Sources: [src/steamnetworkingsockets/steamnetworking_stats.h:69-203]()

## Statistics Collection System

### Tracking Classes Hierarchy

The core of the statistics tracking system is built around several specialized classes that collect and process network metrics. The base functionality is provided by `LinkStatsTrackerBase` [src/steamnetworkingsockets/steamnetworkingsockets_stats.cpp:186-193]().

```mermaid
classDiagram
    class LinkStatsTrackerBase {
        +PingTrackerDetailed m_ping
        +Rate_t m_sent
        +PacketRate_t m_recv
        +SequencedPacketCounters m_seqPktCounters
        +QualityHistogram m_qualityHistogram
        +JitterHistogram m_jitterHistogram
        +GetLinkStats()
        +GetLifetimeStats()
    }
    
    class PingTracker {
        +Ping m_arPing[3]
        +int m_nValidPings
        +int m_nSmoothedPing
        +ReceivedPing(int nPingMS, usecNow)
        +CalcConservativeTimeout()
    }
    
    class PingTrackerDetailed {
        +CPercentileGenerator m_sample
        +PingHistogram m_histogram
        +ReceivedPing(int nPingMS, usecNow)
    }
    
    class Rate_t {
        +int64 m_nCurrentInterval
        +int64 m_nAccumulator
        +float m_flRate
        +Process(int64 nIncrement)
        +UpdateInterval(float flDuration)
    }
    
    LinkStatsTrackerBase *-- PingTrackerDetailed
    PingTracker <|-- PingTrackerDetailed
    LinkStatsTrackerBase *-- Rate_t
```

The `LinkStatsTracker<T>` template serves as the primary interface for tracking statistics. `PingTracker` manages the sliding window of recent RTT samples to produce a smoothed ping [src/steamnetworkingsockets/steamnetworking_statsutils.h:127-180]().

Sources: [src/steamnetworkingsockets/steamnetworking_statsutils.h:26-1204](), [src/steamnetworkingsockets/steamnetworkingsockets_stats.cpp:186-193]()

### Collection Process and Intervals

The statistics system operates using several key intervals:

- **Link Stats Interval**: 5 seconds (`k_usecSteamDatagramLinkStatsDefaultInterval`) [src/steamnetworkingsockets/steamnetworking_statsutils.h:31]().
- **Speed Stats Interval**: 1 second (`k_usecSteamDatagramSpeedStatsDefaultInterval`) [src/steamnetworkingsockets/steamnetworking_statsutils.h:34]().
- **Tracer Ping Interval**: 5-7 seconds [src/steamnetworkingsockets/steamnetworking_statsutils.h:41-42]().
- **Lifetime Report Interval**: 120-140 seconds [src/steamnetworkingsockets/steamnetworking_statsutils.h:50-51]().

Sources: [src/steamnetworkingsockets/steamnetworking_statsutils.h:30-52]()

## Ping Tracking and Measurement

Ping (round-trip time) measurement is critical for congestion control and timeout estimation.

### Ping Tracking Algorithm
The `PingTracker` maintains a 3-sample buffer (`m_arPing`) [src/steamnetworkingsockets/steamnetworking_statsutils.h:137]().
1. **Filtering**: When a new sample arrives, if it is received very quickly after the last one, the system may update the existing sample if the new one is lower (taking the minimum) [src/steamnetworkingsockets/steamnetworkingsockets_stats.cpp:105-117]().
2. **Smoothing**:
   - 1 sample: Smoothed = Sample.
   - 2 samples: Smoothed = `min(s1, s2)`.
   - 3 samples: Smoothed = `(s1 + s2 + s3 - max(s1, s2, s3)) / 2` (average of the two best) [src/steamnetworkingsockets/steamnetworkingsockets_stats.cpp:153-167]().

Sources: [src/steamnetworkingsockets/steamnetworking_statsutils.h:126-180](), [src/steamnetworkingsockets/steamnetworkingsockets_stats.cpp:74-184]()

## Sequence Number Processing

Tracking packet sequence numbers via `SequencedPacketCounters` allows the detection of loss and reordering [src/steamnetworkingsockets/steamnetworking_statsutils.h:428-506]().

### Packet Anomaly Detection
The system tracks:
- **Dropped**: Missing sequence numbers.
- **Duplicate**: Sequence numbers already received.
- **Out-of-Order**: Sequence numbers arriving later than expected.
- **Lurch**: Large jumps in sequence numbers [src/steamnetworkingsockets/steamnetworking_stats.h:223-228]().

A sliding window mask (`m_recvPktNumberMask`) is used to efficiently track recently received packets for duplicate detection.

Sources: [src/steamnetworkingsockets/steamnetworking_statsutils.h:428-506](), [src/steamnetworkingsockets/steamnetworkingsockets_stats.cpp:429-501]()

## Statistics Exchange Between Peers

Peers exchange statistics to provide a bidirectional view of the connection.

### Protocol Implementation
For UDP transports, statistics can be sent in two ways:
1. **Inline**: As part of a data packet header (`kFlag_ProtobufBlob` in `UDPDataMsgHdr`) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:32]().
2. **Standalone**: Via `CMsgSteamSockets_UDP_Stats` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:48]().

The `UDPSendPacketContext_t` structure manages the population of these stats during the packet serialization process [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:53-61]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:28-66](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.cpp:214-226]()

## Rate and Bandwidth Tracking

The system uses `Rate_t` and `PacketRate_t` to monitor throughput [src/steamnetworkingsockets/steamnetworking_statsutils.h:69-124]().

- **`Rate_t`**: Tracks an accumulator and calculates a float rate based on interval duration [src/steamnetworkingsockets/steamnetworking_statsutils.h:84-89]().
- **`PacketRate_t`**: Combines two `Rate_t` instances to track both packet counts and byte throughput simultaneously [src/steamnetworkingsockets/steamnetworking_statsutils.h:100-118]().

Sources: [src/steamnetworkingsockets/steamnetworking_statsutils.h:69-124]()

## Diagnostic Reporting

The library provides diagnostic spew for "bad" packets to help debug network issues.

- **`ReallyReportBadUDPPacket`**: Formats and logs details about malformed or unexpected UDP packets [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.cpp:28-41]().
- **`BCheckRateLimitReportBadPacket`**: Prevents log flooding by rate-limiting bad packet reports to once every 2 seconds [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.cpp:19-26]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.cpp:19-45]()

## Usage in Decision Making

Statistics drive the internal logic of the protocol:
- **Retransmission Timeouts (RTO)**: Calculated via `CalcConservativeTimeout()`, which uses the `WorstPingInRecentSample()` [src/steamnetworkingsockets/steamnetworking_statsutils.h:149-155]().
- **Keepalives**: Triggered by `k_usecKeepAliveIntervalActive` (10s) or `k_usecKeepAliveIntervalIdle` (60s) if no application data is flowing [src/steamnetworkingsockets/steamnetworking_statsutils.h:57-58]().
- **Aggressive Pinging**: If a connection is timing out, the system switches to a 200ms ping interval (`k_usecAggressivePingInterval`) to attempt recovery [src/steamnetworkingsockets/steamnetworking_statsutils.h:54]().

Sources: [src/steamnetworkingsockets/steamnetworking_statsutils.h:54-58](), [src/steamnetworkingsockets/steamnetworking_statsutils.h:149-155]()

---

# Page: Cryptography and Security

# Cryptography and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmake/Findsodium.cmake
- src/common/crypto.cpp
- src/common/crypto.h
- src/common/crypto_25519.h
- src/common/crypto_25519_donna.cpp
- src/common/crypto_25519_libsodium.cpp
- src/common/crypto_25519_openssl.cpp
- src/common/crypto_bcrypt.cpp
- src/common/crypto_digest_opensslevp.cpp
- src/common/crypto_libsodium.cpp
- src/common/crypto_openssl.cpp
- src/common/crypto_sha1_wpa.cpp
- src/common/crypto_symmetric_opensslevp.cpp
- src/common/keypair.cpp
- src/common/keypair.h
- src/common/opensslwrapper.cpp
- src/common/steamnetworkingsockets_messages_certs.proto
- src/external/ed25519-donna/ed25519-hash-bcrypt.h
- src/external/ed25519-donna/ed25519-hash-openssl.h
- src/external/ed25519-donna/ed25519-hash-ref.h
- src/external/ed25519-donna/ed25519-hash.h
- src/public/tier0/basetypes.h
- src/public/vstdlib/strtools.h
- src/steamnetworkingsockets/certtool/steamnetworkingsockets_certtool.cpp
- src/steamnetworkingsockets/steamnetworkingsockets_certs.cpp
- src/steamnetworkingsockets/steamnetworkingsockets_certstore.cpp
- src/steamnetworkingsockets/steamnetworkingsockets_certstore.h
- src/vstdlib/strtools.cpp
- tests/test_crypto.cpp

</details>



## Purpose and Scope

This document describes the cryptographic and security components of the GameNetworkingSockets library. It covers the library's approach to key management, digital signatures, encryption, and certificates. These systems are essential for establishing secure connections between clients and servers, authenticating messages, and encrypting network traffic.

For information on connection establishment and security protocols, see [Connection Management (2.2)](). For P2P networking security specifics, see [P2P Networking (4)]().

## Overview

GameNetworkingSockets uses industry-standard cryptographic primitives to secure network communications. The library implements a comprehensive security model with:

1.  **Key Management** - Ed25519 and Curve25519 key pairs for authentication and key exchange.
2.  **Certificate System** - Signed certificates for identity verification and authorization scoping.
3.  **Symmetric Encryption** - AES-GCM for encrypted communications.
4.  **Pluggable Backends** - Support for OpenSSL, libsodium, and Windows BCrypt.

```mermaid
flowchart TD
    subgraph "Security Infrastructure"
        KeySystem["Key Management System"]
        CertSystem["CertStore / CertTool"]
        EncSystem["AES-GCM Encryption"]
        AuthSystem["Ed25519 Signatures"]
    end
    
    subgraph "Cryptographic Operations"
        KeyGen["Key Generation"]
        SigGen["Signature Generation"]
        SigVer["Signature Verification"]
        KeyExch["X25519 Key Exchange"]
        SymEnc["Symmetric Encryption"]
        SymDec["Symmetric Decryption"]
    end
    
    KeySystem --> KeyGen
    KeySystem --> SigGen
    KeySystem --> SigVer
    KeySystem --> KeyExch
    
    CertSystem --> KeySystem
    
    EncSystem --> SymEnc
    EncSystem --> SymDec
    EncSystem --> KeyExch
    
    AuthSystem --> SigGen
    AuthSystem --> SigVer
    
    Connection["CSteamNetworkConnectionBase"]
    Connection --> CertSystem
    Connection --> EncSystem
    Connection --> AuthSystem
```

Sources: [src/common/keypair.h:19-35](), [src/common/crypto.h:22-61](), [src/steamnetworkingsockets/steamnetworkingsockets_certstore.h:12-25]()

## Key Management System

### Key Types

GameNetworkingSockets supports multiple cryptographic key types defined in the `ECryptoKeyType` enumeration. Ed25519 is preferred for performance and resistance to side-channel attacks [src/common/keypair.h:19-25]().

```mermaid
classDiagram
    class ECryptoKeyType {
        <<enumeration>>
        k_ECryptoKeyTypeRSAPublic
        k_ECryptoKeyTypeSigningPublic (Ed25519)
        k_ECryptoKeyTypeSigningPrivate (Ed25519)
        k_ECryptoKeyTypeKeyExchangePublic (X25519)
        k_ECryptoKeyTypeKeyExchangePrivate (X25519)
    }
    
    class CCryptoKeyBase {
        <<abstract>>
        +IsValid() bool
        +Wipe()
        +GetRawData(pData) uint32
        +SetRawDataAndWipeInput(pData, cbData) bool
    }
    
    class CEC25519KeyBase {
        #m_evp_pkey (OpenSSL)
        #m_pData (Donna/Sodium)
    }
    
    CCryptoKeyBase <|-- CCryptoKeyBase_RawBuffer
    CCryptoKeyBase_RawBuffer <|-- CEC25519KeyBase
    CEC25519KeyBase <|-- CECSigningPublicKey
    CEC25519KeyBase <|-- CECKeyExchangePrivateKey
```

Sources: [src/common/keypair.h:26-35](), [src/common/keypair.h:115-146]()

### Key Classes and Implementations

The library abstracts the underlying crypto provider using specific key classes:
*   `CECSigningPublicKey` / `CECSigningPrivateKey`: Used for Ed25519 digital signatures [src/common/keypair.h:157-158]().
*   `CECKeyExchangePublicKey` / `CECKeyExchangePrivateKey`: Used for Curve25519 (X25519) Diffie-Hellman key exchange [src/common/keypair.h:155-156]().

The implementation varies based on the selected backend:
*   **OpenSSL**: Uses `EVP_PKEY` handles and `EVP_PKEY_new_raw_private_key` [src/common/crypto_25519_openssl.cpp:84-116]().
*   **Donna**: Uses raw buffers and calls `curve25519_donna` or `ed25519_sign` [src/common/crypto_25519_donna.cpp:144-170]().
*   **libsodium**: Uses `crypto_aead_aes256gcm_beforenm` for pre-calculating shared keys [src/common/crypto_libsodium.cpp:60-65]().

Sources: [src/common/crypto_25519_openssl.cpp:27-70](), [src/common/crypto_25519_donna.cpp:133-156]()

## Certificate System

The certificate system binds an identity (e.g., SteamID) to a public key and is used during the cryptographic handshake.

### CertStore and Trust

The `CertStore` manages a cache of certificates and their trust status. Trust levels are defined in `ETrust`:
*   `k_ETrust_Trusted`: Explicitly trusted (e.g., via a CA) [src/steamnetworkingsockets/steamnetworkingsockets_certstore.cpp:133]().
*   `k_ETrust_Hardcoded`: Root CA keys compiled into the library [src/steamnetworkingsockets/steamnetworkingsockets_certstore.cpp:134]().
*   `k_ETrust_Revoked`: Specifically blacklisted keys [src/steamnetworkingsockets/steamnetworkingsockets_certstore.cpp:129]().

### Certificate Scoping

Certificates can be restricted using `CertAuthScope` [src/steamnetworkingsockets/steamnetworkingsockets_certstore.cpp:148]():
*   **AppIDs**: Restricts the certificate to specific games [src/steamnetworkingsockets/steamnetworkingsockets_certstore.cpp:210-218]().
*   **POPs**: Restricts usage to specific data centers (Points of Presence) [src/steamnetworkingsockets/steamnetworkingsockets_certstore.cpp:201-209]().
*   **Expiry**: All certificates must have an expiry timestamp [src/steamnetworkingsockets/steamnetworkingsockets_certstore.cpp:194-199]().

Sources: [src/steamnetworkingsockets/steamnetworkingsockets_certstore.cpp:141-229](), [src/steamnetworkingsockets/steamnetworkingsockets_certs.cpp:173-185]()

## Symmetric Encryption

The library uses AES-256-GCM for authenticated encryption of all data packets.

### AES-GCM Contexts

Encryption is handled through context classes to avoid re-initializing keys for every packet:
*   `AES_GCM_EncryptContext`: Used for outbound traffic [src/common/crypto.h:74-91]().
*   `AES_GCM_DecryptContext`: Used for inbound traffic [src/common/crypto.h:94-111]().

| Feature | Requirement | Code Reference |
| :--- | :--- | :--- |
| **Key Size** | 256-bit (32 bytes) | [src/common/crypto_libsodium.cpp:45-49]() |
| **IV/Nonce** | 96-bit (12 bytes) | [src/common/crypto_libsodium.cpp:50-54]() |
| **Auth Tag** | 128-bit (16 bytes) | [src/common/crypto_libsodium.cpp:67-68]() |

### Pluggable Backends

| Backend | Implementation File | Details |
| :--- | :--- | :--- |
| **OpenSSL** | `crypto_symmetric_opensslevp.cpp` | Uses `EVP_CIPHER_CTX` [src/common/crypto_openssl.cpp:20-40]() |
| **libsodium** | `crypto_libsodium.cpp` | Requires hardware AES (CLMUL) [src/common/crypto_libsodium.cpp:35-44]() |
| **BCrypt** | `crypto_bcrypt.cpp` | Windows-native `BCRYPT_AES_ALGORITHM` [src/common/crypto_bcrypt.cpp:141-150]() |

Sources: [src/common/crypto.h:65-71](), [src/common/crypto_bcrypt.cpp:172-197](), [src/common/crypto_libsodium.cpp:89-106]()

## Digital Signatures and Key Exchange

### Ed25519 Signatures
Used to verify the authenticity of certificates and handshake messages. `CECSigningPrivateKey::GenerateSignature` produces a 64-byte signature [src/common/keypair.h:16-17]().

### X25519 Key Exchange
`CCrypto::PerformKeyExchange` takes a local private key and a remote public key to produce a `SHA256Digest_t` shared secret [src/common/crypto_25519_openssl.cpp:118-152](). This secret is then used to derive the AES-GCM session keys.

Sources: [src/common/crypto_25519_donna.cpp:133-156](), [src/common/crypto_25519_openssl.cpp:155-194]()

## CertTool Utility

The `steamnetworkingsockets_certtool` is a standalone utility for managing the certificate ecosystem.

### Key Commands
*   `gen_keypair`: Generates Ed25519 keys for signing [src/steamnetworkingsockets/certtool/steamnetworkingsockets_certtool.cpp:118]().
*   `create_cert`: Creates a certificate blob signed by a CA [src/steamnetworkingsockets/certtool/steamnetworkingsockets_certtool.cpp:122]().
*   `gen_keyexchange_keypair`: Generates X25519 keys for DH [src/steamnetworkingsockets/certtool/steamnetworkingsockets_certtool.cpp:131]().
*   `create_hostedserver_ticket`: (SDR only) Creates tickets for relay authorization [src/steamnetworkingsockets/certtool/steamnetworkingsockets_certtool.cpp:137]().

### Output Formats
The tool can output keys and certificates in:
*   **Base64**: Standard protobuf-encoded blobs [src/steamnetworkingsockets/certtool/steamnetworkingsockets_certtool.cpp:241-247]().
*   **OpenSSH**: `authorized_keys` compatible format for public keys [src/steamnetworkingsockets/certtool/steamnetworkingsockets_certtool.cpp:195-201]().
*   **JSON**: For integration with web-based configuration tools [src/steamnetworkingsockets/certtool/steamnetworkingsockets_certtool.cpp:168]().

Sources: [src/steamnetworkingsockets/certtool/steamnetworkingsockets_certtool.cpp:111-176](), [src/steamnetworkingsockets/certtool/steamnetworkingsockets_certtool.cpp:332-419]()

---

# Page: Building and Integration

# Building and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- BUILDING.md
- BUILDING_WINDOWS_MANUAL.md
- CMakeLists.txt
- CMakePresets.json
- cmake/apple/build-apple-deps.sh
- cmake/apple/make-xcframework.sh
- cmake/apple/run-ios-smoke-test.sh
- cmake/tryCompileTestBCrypt.cpp
- examples/vcpkg_example_chat/CMakeLists.txt
- src/CMakeLists.txt
- tests/CMakeLists.txt
- tests/ios_smoke_test.cpp
- vcpkg.json
- vcpkg_ports/gamenetworkingsockets/portfile.cmake
- vcpkg_ports/gamenetworkingsockets/vcpkg.json

</details>



This document provides comprehensive instructions for building the GameNetworkingSockets library and integrating it into your applications. It covers build system configuration, dependencies, platform support, and integration methods.

## Build System Overview

GameNetworkingSockets uses CMake as its build system, supporting a variety of platforms including Windows, Linux, macOS, iOS, and others [CMakeLists.txt:25-47](). The library can be built as either a static or shared library [CMakeLists.txt:64-77]().

```mermaid
flowchart TD
    subgraph "Build Process"
        CMake["CMake Generation"] --> BuildSystem["Native Build System (Ninja/Make/MSVC)"]
        BuildSystem --> Outputs["Output Artifacts (.a / .so / .lib / .dylib / .framework)"]
    end

    subgraph "Configuration Options"
        BuildType["Build Type\n(Debug/Release)"]
        LibType["Library Type\n(BUILD_STATIC_LIB/BUILD_SHARED_LIB)"]
        CryptoBackend["USE_CRYPTO\n(OpenSSL/libsodium/BCrypt)"]
        P2PSupport["ENABLE_ICE / USE_STEAMWEBRTC"]
        Components["BUILD_EXAMPLES / BUILD_TESTS / BUILD_TOOLS"]
    end

    subgraph "Dependencies"
        Required["Required\n- Protobuf\n- Threads"]
        Optional["Optional\n- OpenSSL\n- libsodium\n- WebRTC"]
    end

    Configuration["CMake Configuration"] --> CMake
    BuildType --> Configuration
    LibType --> Configuration
    CryptoBackend --> Configuration
    P2PSupport --> Configuration
    Components --> Configuration
    Required --> BuildSystem
    Optional --> BuildSystem
```

Sources: [CMakeLists.txt:25-106](), [src/CMakeLists.txt:1-128]()

## Core Dependencies

GameNetworkingSockets requires certain dependencies to build, with some additional optional components depending on your configuration.

### Required Dependencies
- **CMake**: Version 3.15 or later [BUILDING.md:6]().
- **C++ Compiler**: Must be C++17-compliant (GCC 7.3+, Clang 3.3+, or VS 2017+) due to Protobuf 22+ requirements [BUILDING.md:8-14]().
- **Protobuf**: Google Protobuf 2.6.1+ is required for message serialization [BUILDING.md:21](). The `protoc` compiler and `libprotobuf` runtime versions must match [src/CMakeLists.txt:51-84]().

### Crypto Backend Options
One of the following crypto implementations is required via the `USE_CRYPTO` option [CMakeLists.txt:92-94]():

| Backend | Platform Support | Notes |
|---------|------------------|-------|
| `OpenSSL` | All platforms | Default. Requires version 1.1.1+ [BUILDING.md:16](). |
| `libsodium` | x86/x86_64 | Alternative option; AES implementation is CPU-specific [CMakeLists.txt:171-174](). |
| `BCrypt` | Windows only | Native Windows API; primary for Xbox requirements [BUILDING.md:18-20](). |

Sources: [BUILDING.md:4-27](), [CMakeLists.txt:92-102](), [src/CMakeLists.txt:136-170]()

## Build Configuration Options

For a detailed explanation of all build flags, including ICE/WebRTC enablement, LTO, and sanitizer support, see **[Build Options and Dependencies](#8.1)**.

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_STATIC_LIB` | ON | Build the static link version of the client library [CMakeLists.txt:64](). |
| `BUILD_SHARED_LIB` | ON/OFF | Build the shared library (Default OFF on embedded Apple) [CMakeLists.txt:72-77](). |
| `ENABLE_ICE` | ON | Enable NAT-punched P2P support [CMakeLists.txt:85](). |
| `USE_STEAMWEBRTC` | OFF | Use Google's WebRTC for ICE support [CMakeLists.txt:86](). |
| `LTO` | OFF | Enable Link-Time Optimization [CMakeLists.txt:84](). |

Sources: [CMakeLists.txt:64-88]()

## Building the Library

### Standard CMake Workflow
On most Unix-like systems (Linux/macOS):
```bash
mkdir build
cd build
cmake -G Ninja ..
ninja
```
Sources: [BUILDING.md:55-62]()

### Windows (vcpkg Manifest Mode)
It is recommended to use `vcpkg` for dependency management on Windows [BUILDING.md:80-82]().
```powershell
# From root folder
git clone https://github.com/microsoft/vcpkg
.\vcpkg\bootstrap-vcpkg.bat
cmake -S . -B build -G Ninja
cd build
ninja
```
Sources: [BUILDING.md:86-121]()

### Apple Platforms (macOS, iOS, tvOS)
For macOS, dependencies can be installed via Homebrew [BUILDING.md:124-138](). For iOS, the library supports cross-compilation and framework bundling [CMakeLists.txt:78-80]().
- **macOS Preset**: `cmake --preset macos` [BUILDING.md:162-167]().
- **iOS Smoke Test**: A script `cmake/apple/run-ios-smoke-test.sh` is provided to verify builds in the simulator [cmake/apple/run-ios-smoke-test.sh:1-9]().

## Integration Methods

### CMake Integration
The library exports targets that can be consumed by other CMake projects.
- `GameNetworkingSockets::shared`
- `GameNetworkingSockets::static`

For static linking, users must define `STEAMNETWORKINGSOCKETS_STATIC_LINK` [examples/vcpkg_example_chat/CMakeLists.txt:18-24]().

### C API and Language Bindings
The library provides a "flat" C API to facilitate FFI (Foreign Function Interface) for other languages. The primary entry point for this is `steamnetworkingsockets_flat.h`.

For details on implementing language bindings or using the flat C API, see **[C API and Language Bindings](#8.2)**.

```mermaid
flowchart LR
    subgraph "Native C++ Core"
        CppAPI["ISteamNetworkingSockets (ISteamNetworkingSockets.h)"]
    end
    
    subgraph "Flat C Wrapper"
        CFlat["steamnetworkingsockets_flat.cpp"]
        CHeader["steamnetworkingsockets_flat.h"]
    end
    
    subgraph "Integration"
        AppCpp["C++ Application"]
        AppFFI["Language Bindings (C#, Rust, Go)"]
    end
    
    CppAPI --> CFlat
    CFlat --> CHeader
    CppAPI -.-> AppCpp
    CHeader -.-> AppFFI
```

Sources: [src/src/CMakeLists.txt:116](), [examples/vcpkg_example_chat/CMakeLists.txt:10-24]()

## Testing the Build
The project includes a suite of tests that can be enabled with `-DBUILD_TESTS=ON` [CMakeLists.txt:82]().
- **Connection Tests**: `test_connection` [tests/CMakeLists.txt:10-18]().
- **Crypto Tests**: `test_crypto` [tests/CMakeLists.txt:20-28]().
- **P2P Tests**: `test_p2p` (requires Python for orchestration) [tests/CMakeLists.txt:34-59]().

Sources: [tests/CMakeLists.txt:1-59]()

---

# Page: Build Options and Dependencies

# Build Options and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/build.sh
- .github/install.sh
- .github/update-packages/ubuntu.sh
- .github/workflows/build-ubuntu.yml
- .github/workflows/build-windows.yml
- .github/workflows/linux-flavors.yml
- .github/workflows/macos.yml
- .github/workflows/soak.yml
- .gitignore
- .gitmodules
- BUILDING.md
- BUILDING_WINDOWS_MANUAL.md
- CMakeLists.txt
- CMakePresets.json
- cmake/FindASan.cmake
- cmake/FindMSan.cmake
- cmake/FindSanitizers.cmake
- cmake/FindTSan.cmake
- cmake/FindUBSan.cmake
- cmake/apple/build-apple-deps.sh
- cmake/apple/make-xcframework.sh
- cmake/apple/run-ios-smoke-test.sh
- cmake/asan-wrapper
- cmake/sanitize-helpers.cmake
- cmake/tryCompileTestBCrypt.cpp
- examples/vcpkg_example_chat/CMakeLists.txt
- src/CMakeLists.txt
- tests/CMakeLists.txt
- tests/ios_smoke_test.cpp
- vcpkg.json
- vcpkg_ports/gamenetworkingsockets/portfile.cmake
- vcpkg_ports/gamenetworkingsockets/vcpkg.json

</details>



This page provides a comprehensive guide to the build system, configuration options, and dependencies required to build the GameNetworkingSockets library. It covers crypto backend selection, ICE/WebRTC enablement, protobuf integration, and platform-specific workflows like vcpkg and Apple framework generation.

## Build System Overview

GameNetworkingSockets uses CMake 3.15 or later [BUILDING.md:6]() as its build system, providing a platform-independent way to generate build files. The library targets C++17 compliance due to modern Protobuf requirements [BUILDING.md:13-14]().

### Build Configuration Logic
The build process is managed by `CMakeLists.txt` at the root and in the `src` directory. It defaults to a `RelWithDebInfo` build type if none is specified [CMakeLists.txt:49]().

```mermaid
graph TD
    subgraph "Build Configuration"
        CMake["CMake System"] --> BuildType["Build Type"]
        BuildType --> Debug["Debug"]
        BuildType --> Release["Release"]
        BuildType --> RelWithDebInfo["RelWithDebInfo (Default)"]
    
        CMake --> Options["Build Options"]
        Options --> LibType["Library Type"]
        LibType --> Static["BUILD_STATIC_LIB (Default: ON)"]
        LibType --> Shared["BUILD_SHARED_LIB (Default: ON/OFF per platform)"]
    
        Options --> Features["Feature Options"]
        Features --> ICE["ENABLE_ICE (Default: ON)"]
        Features --> WebRTC["USE_STEAMWEBRTC (Default: OFF)"]
        Features --> Examples["BUILD_EXAMPLES (Default: OFF)"]
        Features --> Tests["BUILD_TESTS (Default: OFF)"]
    
        Options --> Crypto["Crypto Options"]
        Crypto --> CryptoLib["USE_CRYPTO (OpenSSL|libsodium|BCrypt)"]
    end
```

Sources: [CMakeLists.txt:64-94](), [src/CMakeLists.txt:1-20]()

## Build Options

Options are passed to CMake using the `-D` flag (e.g., `-DBUILD_EXAMPLES=ON`).

### Library and Feature Options

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_STATIC_LIB` | ON | Build `GameNetworkingSockets::static` [CMakeLists.txt:64](). |
| `BUILD_SHARED_LIB` | Platform Dependent | ON for desktop, OFF for embedded Apple platforms (iOS/tvOS) [CMakeLists.txt:72-77](). |
| `BUILD_FRAMEWORK` | Platform Dependent | On Apple, packages the shared lib as a `.framework` bundle [CMakeLists.txt:78-80](). |
| `BUILD_EXAMPLES` | OFF | Build example applications [CMakeLists.txt:81](). |
| `BUILD_TESTS` | OFF | Build crypto, PKI, and connection tests [CMakeLists.txt:82](). |
| `LTO` | OFF | Enable Link-Time Optimization [CMakeLists.txt:84](). |
| `ENABLE_ICE` | ON | Enable native ICE client for P2P NAT traversal [CMakeLists.txt:85](). |
| `USE_STEAMWEBRTC` | OFF | Use Google's WebRTC library for ICE instead of native [CMakeLists.txt:86](). |

### Cryptography Backends

The library supports three primary crypto backends for AES-GCM, SHA256, and Ed25519/Curve25519 operations [CMakeLists.txt:90-94]().

| Backend (`USE_CRYPTO`) | Platform Support | Source Files |
|-----------------------|------------------|--------------|
| `OpenSSL` (Default) | All | `crypto_openssl.cpp`, `crypto_25519_openssl.cpp` [src/CMakeLists.txt:151-160]() |
| `libsodium` | x86/x86_64 only | `crypto_libsodium.cpp`, `crypto_25519_libsodium.cpp` [src/CMakeLists.txt:162-175]() |
| `BCrypt` | Windows only | `crypto_bcrypt.cpp`, Donna reference for 25519 [src/CMakeLists.txt:136-149]() |

Sources: [CMakeLists.txt:92-103](), [src/CMakeLists.txt:136-175]()

## Dependencies and Code Mapping

The build system maps options to specific implementation files and external libraries.

```mermaid
graph TD
    subgraph "Code Entity Mapping"
        GNS_LIB["GameNetworkingSockets"] --> PROTO["Protobuf Generated Sources"]
        GNS_LIB --> CRYPTO["Crypto Implementation"]
        GNS_LIB --> ICE_IMPL["ICE Implementation"]

        subgraph "Protobuf Integration"
            PROTO_FILES["*.proto"] -- "protoc" --> PB_CC["*.pb.cc / *.pb.h"]
            PB_CC --> GNS_LIB
        end

        subgraph "Crypto Selection (USE_CRYPTO)"
            CRYPTO -- "OpenSSL" --> SSL_WRAP["opensslwrapper.cpp"]
            CRYPTO -- "libsodium" --> SODIUM_WRAP["crypto_libsodium.cpp"]
            CRYPTO -- "BCrypt" --> BCRYPT_WRAP["crypto_bcrypt.cpp"]
        end

        subgraph "P2P/ICE Selection"
            ICE_IMPL -- "ENABLE_ICE=ON" --> NATIVE_ICE["steamnetworkingsockets_p2p_ice.cpp"]
            ICE_IMPL -- "USE_STEAMWEBRTC=ON" --> WEBRTC_ICE["steamnetworkingsockets_p2p_webrtc.cpp"]
        end
    end
```

### Protocol Buffers
The library requires `protoc` and `libprotobuf` to be the same version [src/CMakeLists.txt:51-55]().
* **Cross-compilation:** When cross-compiling (e.g., for iOS), you must provide a host-runnable `protoc` via `-DGNS_HOST_PROTOC` [src/CMakeLists.txt:32-49]().
* **Linking:** `Protobuf_USE_STATIC_LIBS` controls whether to link the runtime statically [CMakeLists.txt:87]().

### Sanitizers
The build system supports Address (ASAN), Thread (TSAN), Memory (MSAN), and Undefined Behavior (UBSAN) sanitizers [CMakeLists.txt:50-54]().
* **CI Usage:** The Linux CI workflow runs a matrix of sanitizers, specifically using TSAN with libsodium to avoid false positives common in OpenSSL [.github/build.sh:124-132]().

Sources: [src/CMakeLists.txt:7-84](), [CMakeLists.txt:50-54](), [BUILDING.md:21-23]()

## Platform Specifics

### vcpkg Integration
The library supports vcpkg in "manifest mode" via `vcpkg.json` [BUILDING.md:82]().
* **Automatic Toolchain:** If a `vcpkg` submodule is detected at the root, CMake automatically sets `CMAKE_TOOLCHAIN_FILE` [CMakeLists.txt:3-8]().
* **Features:** Features like `ice`, `webrtc`, and `libsodium` can be toggled via vcpkg features [vcpkg.json:15-40]().

### Apple Platforms (macOS, iOS, tvOS)
* **Frameworks:** On embedded Apple platforms, `BUILD_SHARED_LIB` is OFF by default, but if enabled, it creates a `.framework` bundle [CMakeLists.txt:66-80]().
* **Universal Binaries:** Homebrew does not provide universal binaries. To build for both arm64 and x86_64, use the provided helper script: `cmake/apple/make-xcframework.sh --macos` [BUILDING.md:180-185]().
* **iOS Cross-compiling:** Requires building dependencies (OpenSSL/Protobuf) specifically for the iOS SDK before building the library [BUILDING.md:189-204]().

### Linux Flavors
The library is verified across a matrix of distributions including Ubuntu (Jammy, Noble, Rolling), Fedora, Arch Linux, and Alpine [.github/workflows/linux-flavors.yml:25-62]().

Sources: [CMakeLists.txt:3-80](), [vcpkg.json:1-41](), [BUILDING.md:64-185]()

## Continuous Integration (CI) Workflows

The repository uses GitHub Actions for extensive validation:
* **Ubuntu/Windows/macOS:** Standard builds and tests on every push/PR [.github/workflows/macos.yml:1-82]().
* **Soak Tests:** A scheduled "soak" test runs `test_connection soak` nightly to detect long-term stability issues, but only if new commits exist [.github/workflows/soak.yml:1-44]().
* **Mock Networking:** P2P tests (`test_p2p.py`) utilize mock IP setups to simulate NAT environments during CI [.github/workflows/macos.yml:17-19]().

Sources: [.github/workflows/soak.yml:3-44](), [.github/workflows/macos.yml:1-120](), [.github/build.sh:137-142]()

---

# Page: C API and Language Bindings

# C API and Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmake/GameNetworkingSocketsConfig.cmake.in
- examples/CMakeLists.txt
- include/steam/isteamnetworkingsockets.h
- include/steam/isteamnetworkingutils.h
- include/steam/steamnetworkingsockets_flat.h
- src/external/steamwebrtc/CMakeLists.txt
- src/external/steamwebrtc/webrtc_sdp.cc
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_flat.cpp
- tests/test_flat.c

</details>



This page documents the C API for GameNetworkingSockets and how to create language bindings for other programming languages. The C API is designed to provide a language-agnostic interface to the library, making it accessible to applications written in languages other than C++.

## 1. C API Overview

GameNetworkingSockets provides a "flat" C API that wraps the C++ class interfaces, enabling integration with programs that cannot directly use C++ interfaces or those written in other programming languages. This API is designed to match the style used in Valve's Steamworks SDK.

### System Mapping: API Layer to Code Entities
The following diagram maps high-level API concepts to the specific code entities that implement them.

```mermaid
graph TD
    subgraph "Language Binding Layer"
        FFI["FFI Consumers (Rust, C#, Go)"]
        TestFlat["test_flat.c"]
    end

    subgraph "Flat C Interface (steamnetworkingsockets_flat.h)"
        FlatSockets["SteamAPI_ISteamNetworkingSockets_*"]
        FlatUtils["SteamAPI_ISteamNetworkingUtils_*"]
        FlatMsg["SteamAPI_SteamNetworkingMessage_t_Release"]
    end

    subgraph "C++ Core (isteamnetworkingsockets.h)"
        CppSockets["ISteamNetworkingSockets"]
        CppUtils["ISteamNetworkingUtils"]
        CppMsg["SteamNetworkingMessage_t"]
    end

    FFI --> FlatSockets
    TestFlat --> FlatSockets
    FlatSockets --> CppSockets
    FlatUtils --> CppUtils
    FlatMsg --> CppMsg
```
Sources: [include/steam/steamnetworkingsockets_flat.h:1-20](), [tests/test_flat.c:1-6]()

### 1.1 Design Principles
The C API follows these design principles:
1.  **Plain C Linkage**: Uses `extern "C"` linkage (though implemented in C++) to ensure compatibility with standard C linkers and FFI systems [include/steam/steamnetworkingsockets_flat.h:6-7]().
2.  **Explicit Context**: Unlike the C++ methods which have an implicit `this` pointer, every flat function takes an explicit `self` pointer to the interface instance [include/steam/steamnetworkingsockets_flat.h:25-28]().
3.  **No C++ Exceptions**: Error handling is performed through `EResult` return codes or boolean flags [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_flat.cpp:36-43]().
4.  **Naming Convention**: Functions follow the pattern `SteamAPI_InterfaceName_FunctionName` [include/steam/steamnetworkingsockets_flat.h:25-30]().

Sources: [include/steam/steamnetworkingsockets_flat.h:1-12](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_flat.cpp:1-13]()

## 2. C API Structure and Implementation

The C API is structured as a set of flat function wrappers around the C++ class methods, preserving the same functionality while making it accessible through C function calls.

### 2.1 Interface Functions
The C API provides functions corresponding to each method in the C++ interfaces:

*   **ISteamNetworkingSockets**: Connection management, messaging, and poll groups [include/steam/steamnetworkingsockets_flat.h:24-63]().
*   **ISteamNetworkingUtils**: Configuration, ping estimation, and time utilities [include/steam/steamnetworkingsockets_flat.h:67-97]().
*   **Data Structures**: Helper functions for `SteamNetworkingIPAddr` and `SteamNetworkingIdentity` [include/steam/steamnetworkingsockets_flat.h:100-134]().

### 2.2 Implementation Strategy
The implementation in `steamnetworkingsockets_flat.cpp` serves as a shim. Each function retrieves the appropriate interface and calls the corresponding C++ method.

**Example Data Flow: Creating a Listen Socket**
```mermaid
sequenceDiagram
    participant C as "C Application / FFI"
    participant Flat as "steamnetworkingsockets_flat.cpp"
    participant Core as "CSteamNetworkingSockets (C++ Interface)"
    
    C->>Flat: SteamAPI_ISteamNetworkingSockets_CreateListenSocketIP(self, addr, nOpts, pOpts)
    Note over Flat: Unwraps 'self' pointer
    Flat->>Core: self->CreateListenSocketIP(addr, nOpts, pOpts)
    Core-->>Flat: return HSteamListenSocket
    Flat-->>C: return HSteamListenSocket
```
Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_flat.cpp:20-23](), [include/steam/isteamnetworkingsockets.h:65]()

## 3. Key Components of the C API

### 3.1 Interface Accessors
To use the library, you must first obtain a pointer to the singleton interfaces:
*   `SteamAPI_SteamNetworkingSockets_v009()`: Returns the global `ISteamNetworkingSockets` instance [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_flat.cpp:16-19]().
*   `SteamAPI_SteamNetworkingUtils_v003()`: Returns the global `ISteamNetworkingUtils` instance [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_flat.cpp:190-193]().

### 3.2 Messaging and Memory Management
A critical part of the C API is managing `SteamNetworkingMessage_t` objects. When receiving messages, the library returns an array of pointers. The caller **must** release these pointers to avoid memory leaks.

*   `SteamAPI_ISteamNetworkingSockets_ReceiveMessagesOnConnection`: Fills an array with message pointers [include/steam/steamnetworkingsockets_flat.h:39]().
*   `SteamAPI_SteamNetworkingMessage_t_Release`: Frees the message and its internal buffer [include/steam/steamnetworkingsockets_flat.h:134]().

Sources: [include/steam/steamnetworkingsockets_flat.h:39-42](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_flat.cpp:76-83]()

## 4. Custom Signaling for P2P
For P2P connections where the default Steam signaling is not used, the C API provides hooks for custom signaling.

*   **Signaling Context**: You can provide a `void*` context to the signaling functions, which is passed back to your C callbacks [include/steam/steamnetworkingsockets_flat.h:147-158]().
*   **Implementation**: `SteamAPI_ISteamNetworkingSockets_CreateCustomSignaling` allows you to wrap C function pointers into an `ISteamNetworkingConnectionSignaling` object [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_flat.cpp:484-512]().

Sources: [include/steam/steamnetworkingsockets_flat.h:146-166](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_flat.cpp:473-546]()

## 5. Guidance for FFI Consumers

When creating bindings for languages like Rust, Go, or C#, follow these technical requirements:

### 5.1 Callback Handling
The library uses callbacks for connection state changes. In the C API, you register these using `SteamAPI_ISteamNetworkingUtils_SetGlobalCallback_SteamNetConnectionStatusChanged` [include/steam/steamnetworkingsockets_flat.h:87]().
*   **Warning**: Ensure your language's garbage collector does not move the callback function memory if the library holds a long-lived pointer.
*   **Context**: Use the `nUserData` field in connections to map C++ handles back to your native objects [include/steam/steamnetworkingsockets_flat.h:32]().

### 5.2 Struct Alignment
Data structures like `SteamNetworkingIPAddr` and `SteamNetworkingIdentity` have specific memory layouts.
*   `SteamNetworkingIPAddr`: Contains a 16-byte union for IPv4/IPv6 and a `uint16` port [include/steam/steamnetworkingtypes.h]().
*   `SteamNetworkingIdentity`: A complex union/struct that must be handled carefully in FFI to ensure alignment matches the C++ compiler's expectations [include/steam/steamnetworkingtypes.h]().

Sources: [include/steam/steamnetworkingsockets_flat.h:100-134](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_flat.cpp:320-450]()

## 6. Smoke Testing the C API
The codebase includes `tests/test_flat.c` as a minimal smoke test. It verifies that `steamnetworkingsockets_flat.h` can be included and linked in a pure C environment.

```c
#include <steamnetworkingsockets/steamnetworkingsockets_flat.h>

int main(int argc, char **argv)
{
	return 0;
}
```
Sources: [tests/test_flat.c:1-6]()

## 7. Technical Summary Table

| Feature | C API Function | C++ Equivalent |
| :--- | :--- | :--- |
| **Initialization** | `SteamAPI_SteamNetworkingSockets_v009` | `SteamNetworkingSockets()` |
| **Listen (UDP)** | `SteamAPI_ISteamNetworkingSockets_CreateListenSocketIP` | `CreateListenSocketIP()` |
| **Connect (UDP)** | `SteamAPI_ISteamNetworkingSockets_ConnectByIPAddress` | `ConnectByIPAddress()` |
| **Send Msg** | `SteamAPI_ISteamNetworkingSockets_SendMessageToConnection` | `SendMessageToConnection()` |
| **Poll Msg** | `SteamAPI_ISteamNetworkingSockets_ReceiveMessagesOnPollGroup` | `ReceiveMessagesOnPollGroup()` |
| **Config** | `SteamAPI_ISteamNetworkingUtils_SetConfigValue` | `SetConfigValue()` |

Sources: [include/steam/steamnetworkingsockets_flat.h:24-98](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_flat.cpp:20-316]()

---

# Page: Testing and Examples

# Testing and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/example_chat.cpp
- src/common/crypto.cpp
- src/common/crypto.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel_misc.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_mock.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_socketthread.cpp
- tests/make_test_certs.py
- tests/stun_server.py
- tests/test_connection.cpp
- tests/test_crypto.cpp
- tests/test_p2p.cpp
- tests/test_p2p.py
- tests/test_pki.cpp

</details>



This document provides an overview of the test suite and example applications included with the GameNetworkingSockets library. These tools help verify the library's functionality, demonstrate proper usage patterns, and provide reference implementations for common networking scenarios.

For information about testing network conditions in your own application, see [Network Statistics and Diagnostics](#6).

## Testing Framework Overview

The library includes a common testing framework that provides utilities for initialization, logging, and test execution. This is defined in the `tests/test_common.h` and `tests/test_common.cpp` files.

```mermaid
classDiagram
    class TEST_Functions {
        +TEST_Init(identity)
        +TEST_InitLog(filename)
        +TEST_Printf(format, ...)
        +TEST_Fatal(format, ...)
        +TEST_PumpCallbacks()
        +TEST_Kill()
    }
    
    class TestUtils {
        +DebugOutput(type, message)
    }
    
    TEST_Functions --> TestUtils
```

The framework provides several key functions:
- `TEST_Init`: Initializes the library with a specified identity.
- `TEST_InitLog`: Sets up logging to a file.
- `TEST_Printf`: Outputs formatted text to logs.
- `TEST_PumpCallbacks`: Processes callbacks from the library.
- `TEST_Fatal`: Reports fatal errors and exits.
- `TEST_Kill`: Shuts down the library.

Sources: [tests/test_connection.cpp:1-17](), [tests/test_p2p.cpp:1-15]()

## Connection Tests

The connection tests in `tests/test_connection.cpp` validate the core functionality of the library, including connection establishment, message delivery, and performance under various network conditions.

### Basic Connection Test Flow

The connection tests create a client and server using `SFakePeer` [tests/test_connection.cpp:46-174](), establish a connection, and exchange `TestMsg` [tests/test_connection.cpp:36-44]() structures.

```mermaid
sequenceDiagram
    participant Client as "SFakePeer (Client)"
    participant Server as "SFakePeer (Server)"
    
    Note over Client,Server: Setup Phase
    Client->>Client: Reset()
    Server->>Server: Reset()
    Server->>Server: CreateListenSocketIP
    Client->>Client: ConnectByIPAddress
    
    Note over Client,Server: Connection Phase
    Client->>Server: Connection Request
    Server->>Client: Accept Connection
    
    Note over Client,Server: Test Phase
    Client->>Server: SendRandomMessage()
    Server->>Client: SendRandomMessage()
    
    Note over Client,Server: Verification Phase
    Client->>Client: Recv() & Verify MsgNum
    Server->>Server: Recv() & Verify MsgNum
    
    Note over Client,Server: Cleanup Phase
    Client->>Server: CloseConnection()
    Server->>Client: CloseConnection()
```

Sources: [tests/test_connection.cpp:179-240](), [tests/test_connection.cpp:486-566]()

### Network Condition Testing

The library provides extensive capabilities to simulate various network conditions via the `k_ESteamNetworkingConfig_FakePacket*` configuration values [tests/test_connection.cpp:375-383](). The `TestNetworkConditions` function tests connections under specific rates, loss, and lag [tests/test_connection.cpp:362-484]().

| Configuration Option | Description |
|----------------------|-------------|
| `k_ESteamNetworkingConfig_FakePacketLoss_Send` | Percentage of packets to drop (outbound) |
| `k_ESteamNetworkingConfig_FakePacketLag_Send` | Additional latency in ms (outbound) |
| `k_ESteamNetworkingConfig_FakePacketReorder_Send` | Percentage of packets to reorder (outbound) |

Sources: [tests/test_connection.cpp:375-383](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_socketthread.cpp:5-10]()

## P2P and NAT Testing

The P2P tests demonstrate peer-to-peer connection establishment, NAT traversal, and message exchange. These tests often utilize a Python orchestration framework.

For details, see [P2P Testing](#9.2).

### Mock Network Infrastructure
The library includes a sophisticated mock network system for testing P2P scenarios without real hardware. This system uses `TEST_mocknetwork_config_t` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_mock.h:72-82]() to define:
- **NAT Gateways**: Defined by `TEST_mocknetwork_gateway_t` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_mock.h:31-49](), supporting NAT types like `Symmetric` and `FullCone`.
- **Network Interfaces**: Defined by `TEST_mocknetwork_interface_t` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_mock.h:51-70]().

### P2P Test Orchestration
The `tests/test_p2p.py` script manages the lifecycle of P2P tests by running three processes: two clients and a dummy signaling service [tests/test_p2p.py:3-4](). It also monitors ICE counters (e.g., `TEST_ICE_ctr_...`) to verify the route type [tests/test_p2p.py:123-128]().

```mermaid
graph TD
    subgraph "Python Orchestrator (test_p2p.py)"
        PY[test_p2p.py]
    end

    subgraph "Processes"
        SIG[trivial_signaling_server]
        C1[test_p2p --client]
        C2[test_p2p --server]
        STUN[stun_server.py]
    end

    PY -->|Spawns| SIG
    PY -->|Spawns| STUN
    PY -->|Spawns| C1
    PY -->|Spawns| C2
    
    C1 <-->|Signaling| SIG
    C2 <-->|Signaling| SIG
    C1 -->|STUN/TURN| STUN
    C2 -->|STUN/TURN| STUN
    C1 <-->|P2P Data| C2
```

Sources: [tests/test_p2p.py:77-135](), [tests/test_p2p.cpp:157-191](), [tests/stun_server.py:1-7]()

## Example Applications

### Chat Example Application
The chat example demonstrates a simple client-server application. It covers basic library initialization via `GameNetworkingSockets_Init` [examples/example_chat.cpp:97]() and connection handling.

For details, see [Chat Example Application](#9.1).

### Cryptography and PKI Tests
The library includes specific tests for its security layer:
- **test_crypto.cpp**: Validates AES-GCM encryption, Base64 encoding, and hex processing [tests/test_crypto.cpp:75-172](). It uses NIST test vectors for validation [tests/test_crypto.cpp:176-185]().
- **test_pki.cpp**: Tests the certificate store and Public Key Infrastructure (PKI). It simulates certificate generation [tests/test_pki.cpp:15-40]() and revocation [tests/test_pki.cpp:101-102]().

Sources: [tests/test_crypto.cpp:5-20](), [tests/test_pki.cpp:1-13]()

## Summary of Test Executables

| File | Purpose | Key Symbols |
|------|---------|-------------|
| `test_connection.cpp` | Core protocol and lane testing | `SFakePeer`, `TestMsg` |
| `test_p2p.cpp` | P2P and NAT traversal testing | `ITrivialSignalingClient`, `PrintRouteInfo` |
| `test_crypto.cpp` | Cryptographic primitive validation | `CCrypto::HexEncode`, `AES_GCM_EncryptContext` |
| `test_pki.cpp` | Certificate and identity validation | `CertStore_AddCertFromBase64`, `CMsgSteamDatagramCertificate` |
| `example_chat.cpp` | High-level API usage example | `ChatServer`, `ChatClient` |

Sources: [tests/test_connection.cpp:24-29](), [tests/test_p2p.cpp:27-34](), [src/common/crypto.h:74-111](), [examples/example_chat.cpp:231-617]()

---

# Page: Chat Example Application

# Chat Example Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmake/GameNetworkingSocketsConfig.cmake.in
- examples/CMakeLists.txt
- examples/example_chat.cpp
- examples/trivial_signaling_client.cpp
- examples/trivial_signaling_client.h
- examples/vcpkg_example_chat/README.md
- examples/vcpkg_example_chat/vcpkg.json
- include/steam/steamnetworkingcustomsignaling.h
- src/external/steamwebrtc/CMakeLists.txt
- src/external/steamwebrtc/webrtc_sdp.cc
- tests/test_connection.cpp

</details>



This page documents the chat example application included with GameNetworkingSockets, which demonstrates fundamental concepts of the library in a practical, easy-to-understand context. This simple client-server chat application shows how to establish connections, send and receive messages, and handle connection state changes.

Sources: [examples/example_chat.cpp:1-5]()

## Overview

The chat example is a basic text-based chat application with two components:
1. A server that accepts multiple client connections and relays messages.
2. A client that connects to the server and exchanges messages.

The application demonstrates core functionality of the GameNetworkingSockets library, including:
- Connection establishment and management.
- Reliable message transmission.
- Connection status monitoring.
- Poll groups for efficient message handling.

### Architecture Diagram

```mermaid
graph TD
    subgraph "Client [ChatClient]"
        C_Input["LocalUserInput_GetNext()"] --> C_Send
        C_Send["SendMessageToConnection()"] --> C_Connection
        C_Connection["m_hConnection [HSteamNetConnection]"] --> C_Recv
        C_Recv["ReceiveMessagesOnConnection()"] --> C_Display["Printf()"]
        C_Callbacks["OnSteamNetConnectionStatusChanged()"]
    end

    subgraph "Server [ChatServer]"
        S_Listen["CreateListenSocketIP()"] --> S_Accept["AcceptConnection()"]
        S_Accept --> S_Connections["m_mapClients [std::map]"]
        S_PollGroup["m_hPollGroup [HSteamNetPollGroup]"] --> S_Recv["ReceiveMessagesOnPollGroup()"]
        S_Recv --> S_Process["ProcessCommand()"]
        S_Process --> S_Broadcast["SendStringToAllClients()"]
        S_Callbacks["OnSteamNetConnectionStatusChanged()"]
    end

    C_Connection <--> Network((("Network"))) <--> S_Connections
```

Sources: [examples/example_chat.cpp:231-232](), [examples/example_chat.cpp:554-555](), [examples/example_chat.cpp:244-252](), [examples/example_chat.cpp:311-361](), [examples/example_chat.cpp:567-570]()

## Application Components

### Initialization and Common Infrastructure

Both client and server share common infrastructure for initializing the library, managing user input, and providing debug output.

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant GNS as "GameNetworkingSockets"
    participant Input as "User Input Thread"
    
    Main->>GNS: GameNetworkingSockets_Init()
    Main->>Input: LocalUserInput_Init()
    alt Server mode
        Main->>+ChatServer: Run(port)
    else Client mode
        Main->>+ChatClient: Run(serverAddr)
    end
    ChatServer-->>-Main: Return after quit
    ChatClient-->>-Main: Return after quit
    Main->>GNS: GameNetworkingSockets_Kill()
    Main->>Main: NukeProcess(0)
```

Sources: [examples/example_chat.cpp:719-779](), [examples/example_chat.cpp:93-119](), [examples/example_chat.cpp:149-172](), [examples/example_chat.cpp:130-135]()

### Connection State Management

Both client and server handle connection state changes through a callback system. The example uses `SteamNetworkingConfigValue_t` to pass the callback function pointer during socket creation.

```mermaid
stateDiagram-v2
    [*] --> Connecting: Client initiates connection
    Connecting --> Connected: Connection established
    Connecting --> ClosedByPeer: Server rejects
    Connecting --> ProblemDetectedLocally: Connection timeout
    Connected --> ClosedByPeer: Remote closes
    Connected --> ProblemDetectedLocally: Network problem
    ClosedByPeer --> [*]: Clean up connection
    ProblemDetectedLocally --> [*]: Clean up connection
```

Sources: [examples/example_chat.cpp:390-531](), [examples/example_chat.cpp:630-687](), [examples/example_chat.cpp:244-246]()

## Server Implementation

The server component (`ChatServer` class) manages multiple client connections, routes messages between clients, and handles connection events.

### Server Components:

1. **Listen Socket**: Created with `CreateListenSocketIP()` to accept incoming connections [examples/example_chat.cpp:244-248]().
2. **Poll Group**: Created with `CreatePollGroup()` for efficient message gathering from multiple clients [examples/example_chat.cpp:249-251]().
3. **Client Map**: A `std::map<HSteamNetConnection, ClientInfo>` that stores connection handles and client nicknames [examples/example_chat.cpp:265-265]().
4. **Connection Callback**: `SteamNetConnectionStatusChangedCallback` processes connection status changes [examples/example_chat.cpp:382-388]().

### Connection Handling

The server processes connection state changes in the `OnSteamNetConnectionStatusChanged` callback:

1. **New Connection Request** (`k_ESteamNetworkingConnectionState_Connecting`):
   - Accept the connection with `AcceptConnection()` [examples/example_chat.cpp:417-422]().
   - Add to poll group with `SetConnectionPollGroup()` [examples/example_chat.cpp:484-484]().
   - Assign a random nickname and add to client map [examples/example_chat.cpp:471-482]().

2. **Connection Closed** (`k_ESteamNetworkingConnectionState_ClosedByPeer` or `k_ESteamNetworkingConnectionState_ProblemDetectedLocally`):
   - Remove from client map [examples/example_chat.cpp:453-453]().
   - Notify other clients of the departure [examples/example_chat.cpp:440-448]().
   - Clean up with `CloseConnection()` [examples/example_chat.cpp:455-455]().

Sources: [examples/example_chat.cpp:390-531]()

### Message Processing

The server processes incoming messages by:

1. Calling `ReceiveMessagesOnPollGroup()` to collect messages from all clients [examples/example_chat.cpp:315-315]().
2. Parsing commands (e.g., `/nick` to change nickname) [examples/example_chat.cpp:338-356]().
3. Broadcasting regular chat messages to all other clients using `SendStringToAllClients()` [examples/example_chat.cpp:358-358]().

Sources: [examples/example_chat.cpp:311-361]()

## Client Implementation

The client component (`ChatClient` class) connects to a server, sends user input, and displays received messages.

### Client Components:

1. **Connection**: Established with `ConnectByIPAddress()` [examples/example_chat.cpp:567-570]().
2. **Message Sending**: Transmits user input to the server via `SendMessageToConnection()` [examples/example_chat.cpp:615-615]().
3. **Message Receiving**: Processes and displays messages from the server via `ReceiveMessagesOnConnection()` [examples/example_chat.cpp:588-588]().
4. **Connection Callback**: Handles connection status changes [examples/example_chat.cpp:630-687]().

Sources: [examples/example_chat.cpp:554-703]()

## P2P Signaling Example

While the main `example_chat.cpp` uses direct IP connections, the library provides a "trivial signaling" example to demonstrate Peer-to-Peer (P2P) connectivity.

### Trivial Signaling Components

1. **Trivial Signaling Server**: A simple Python script (`trivial_signaling_server.py`) that relays hex-encoded signals between peers [examples/CMakeLists.txt:4-15]().
2. **Trivial Signaling Client**: A C++ implementation (`CTrivialSignalingClient`) that connects to the signaling server via TCP and implements the `ISteamNetworkingConnectionSignaling` interface [examples/trivial_signaling_client.cpp:59-60]().

### Signaling Data Flow

```mermaid
sequenceDiagram
    participant PeerA as "Peer A (Client)"
    participant SigServer as "trivial_signaling_server.py"
    participant PeerB as "Peer B (Client)"
    
    Note over PeerA, PeerB: P2P Connection Establishment
    PeerA->>SigServer: SendSignal(hex_data)
    SigServer->>PeerB: Forward Signal
    PeerB->>GNS: ReceivedP2PCustomSignal(data)
    PeerB->>SigServer: SendSignal(reply_hex_data)
    SigServer->>PeerA: Forward Signal
    PeerA->>GNS: ReceivedP2PCustomSignal(reply_data)
```

Sources: [examples/trivial_signaling_client.cpp:81-112](), [examples/trivial_signaling_client.cpp:227-250](), [include/steam/steamnetworkingcustomsignaling.h:24-56]()

## Integration with vcpkg

The project includes a dedicated example for integrating the library using the `vcpkg` package manager in manifest mode.

### vcpkg Integration Steps:
1. **Manifest**: Define `gamenetworkingsockets` as a dependency in `vcpkg.json` [examples/vcpkg_example_chat/vcpkg.json:6-6]().
2. **CMake**: Use `find_package(GameNetworkingSockets)` and link against the shared or static target [examples/vcpkg_example_chat/README.md:9-13]().
3. **Build**: Run CMake with the `CMAKE_TOOLCHAIN_FILE` pointing to the vcpkg script [examples/vcpkg_example_chat/README.md:41-47]().

Sources: [examples/vcpkg_example_chat/README.md:1-54]()

## Key Networking Concepts

### Reliable Messaging

The example uses reliable messaging (`k_nSteamNetworkingSend_Reliable`) to ensure chat messages are delivered in order without loss [examples/example_chat.cpp:298-300]().

### Poll Groups

The server uses `HSteamNetPollGroup` to efficiently collect messages from multiple clients without iterating through every connection handle manually [examples/example_chat.cpp:249-251](), [examples/example_chat.cpp:484-484]().

### Graceful Connection Closure

The example demonstrates proper connection closure using `CloseConnection()`. 
- **Linger Mode**: When a client quits, it sets `bEnableLinger` to `true` to ensure the "Goodbye" message is flushed before the socket is destroyed [examples/example_chat.cpp:620-622]().
- **Immediate Close**: The server closes connections without linger when a peer has already disconnected [examples/example_chat.cpp:455-455]().

Sources: [examples/example_chat.cpp:620-622](), [examples/example_chat.cpp:450-456]()

## Conclusion

The chat example serves as the primary entry point for developers learning the GameNetworkingSockets API. It covers the lifecycle of both client and server applications, message exchange, and the integration of custom signaling for P2P scenarios.

---

# Page: P2P Testing

# P2P Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel_misc.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_mock.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_socketthread.cpp
- tests/stun_server.py
- tests/test_common.cpp
- tests/test_common.h
- tests/test_p2p.cpp
- tests/test_p2p.py

</details>



This document explains how to use and understand the peer-to-peer (P2P) testing system in GameNetworkingSockets. The system allows you to test P2P connection establishment and communication between two endpoints using the library's NAT traversal and custom signaling capabilities. For information about the general P2P networking architecture, see [P2P Networking](#4).

## Purpose

The P2P testing system provides:

1.  A complete test environment for validating P2P connectivity.
2.  Examples of implementing custom signaling for P2P connections.
3.  Test cases for both client/server and symmetric connection modes.
4.  Tools for debugging P2P connection establishment and ICE negotiation.
5.  **Mock Network Simulation**: Ability to test against specific NAT types (Full Cone, Symmetric, etc.) and network conditions without real hardware.

Sources: [tests/test_p2p.py:1-13](), [tests/test_p2p.cpp:1-26](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_mock.h:12-29]()

## Test Architecture

The P2P testing system consists of three main components:

1.  **Python Orchestrator (`test_p2p.py`)**: Coordinates the test by starting all necessary processes, managing the mock environment, and monitoring execution. [tests/test_p2p.py:77-138]()
2.  **Signaling Server (`trivial_signaling_server`)**: Simple TCP-based service that relays signaling messages between peers. [examples/trivial_signaling_client.cpp:59-99]()
3.  **Mock STUN/TURN Server (`stun_server.py`)**: A Python-based implementation of RFC 5389 (STUN) and RFC 5766 (TURN) used to test NAT traversal. [tests/stun_server.py:1-7]()
4.  **Test Clients (`test_p2p.cpp`)**: C++ instances that establish P2P connections and validate communication. [tests/test_p2p.cpp:21-34]()

#### P2P Test System Components

```mermaid
graph TD
    subgraph "Orchestration (Python)"
        TestPy["test_p2p.py"]
        StunPy["stun_server.py"]
    end
    
    subgraph "Signaling"
        SignalServer["trivial_signaling_server"]
        SignalClient1["CTrivialSignalingClient (Peer 1)"]
        SignalClient2["CTrivialSignalingClient (Peer 2)"]
    end
    
    subgraph "Test Clients (C++)"
        TestClient1["test_p2p (Peer 1)"]
        TestClient2["test_p2p (Peer 2)"]
    end
    
    TestPy -->|"starts"| SignalServer
    TestPy -->|"starts"| StunPy
    TestPy -->|"starts with role & identity"| TestClient1
    TestPy -->|"starts with role & identity"| TestClient2
    
    TestClient1 -->|"creates"| SignalClient1
    TestClient2 -->|"creates"| SignalClient2
    
    SignalClient1 <-->|"TCP connection"| SignalServer
    SignalClient2 <-->|"TCP connection"| SignalServer
    
    TestClient1 <-->|"ICE (STUN/TURN)"| StunPy
    TestClient2 <-->|"ICE (STUN/TURN)"| StunPy
    
    TestClient1 <-->|"P2P Data"| TestClient2
```

Sources: [tests/test_p2p.py:15-80](), [tests/test_p2p.cpp:149-182](), [examples/trivial_signaling_client.cpp:59-99](), [tests/stun_server.py:31-43]()

## Mock NAT Topologies

A key feature of the P2P test suite is the ability to simulate complex NAT environments using `steamnetworkingsockets_mock.h`. The `test_p2p.py` script can configure specific topologies to ensure ICE correctly handles various scenarios.

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Gateway** | `TEST_mocknetwork_gateway_t` | Simulates a NAT device with a specific `m_natType`. [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_mock.h:31-49]() |
| **Interface** | `TEST_mocknetwork_interface_t` | Simulates a local network adapter bound to a gateway. [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_mock.h:51-70]() |
| **NAT Types** | `TEST_mocknetwork_nat_type` | Includes `FullCone`, `RestrictedCone`, `PortRestrictedCone`, and `Symmetric`. [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_mock.h:14-29]() |

The test orchestrator uses the `--mock-nat` flag to verify that `CSteamNetworkingICESession` successfully traverses different NAT combinations. [tests/test_p2p.py:53-61]()

## ICE Counter Verification

To ensure that ICE is behaving efficiently (e.g., not sending excessive STUN requests or correctly using TURN relays), the C++ test code exports global counters that are parsed by the Python script.

| Counter | Description |
| :--- | :--- |
| `TEST_ICE_ctr_binding_req_send` | Total STUN Binding Requests sent. |
| `TEST_ICE_ctr_srflx_send` | STUN requests sent specifically for server-reflexive candidate discovery. |
| `TEST_ICE_ctr_allocate_send` | TURN Allocate requests sent. |
| `TEST_ICE_ctr_send_ind_send` | Data sent via TURN Send Indications. |

Sources: [tests/test_common.h:34-52](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.cpp:129-142]()

The Python script uses regex `TEST_ICE_ctr_(\w+)=(\d+)` to capture these values and verify them against expected thresholds for each test case. [tests/test_p2p.py:126-128]()

## Test Execution Workflow

```mermaid
sequenceDiagram
    participant TestPy as test_p2p.py
    participant StunPy as stun_server.py
    participant Client1 as test_p2p (Peer 1)
    participant Client2 as test_p2p (Peer 2)
    
    TestPy->>StunPy: Start Mock STUN/TURN
    TestPy->>Client1: Start (Identity=A, Role=Server)
    TestPy->>Client2: Start (Identity=B, Role=Client)
    
    Note over Client1, Client2: ICE Candidate Gathering
    Client1->>StunPy: STUN Binding Request
    StunPy-->>Client1: XOR-MAPPED-ADDRESS
    Client2->>StunPy: TURN Allocate Request
    StunPy-->>Client2: XOR-RELAYED-ADDRESS
    
    Note over Client1, Client2: Signaling via trivial_signaling_server
    Client2->>Client1: P2P Signal (ICE Candidates)
    Client1->>Client2: P2P Signal (ICE Candidates)
    
    Note over Client1, Client2: ICE Connectivity Checks
    Client1<->Client2: STUN Binding Checks (Pings)
    Client1->>Client2: ICE Nomination
    
    Client1<-->>Client2: P2P Connection Established
    Client2->>Client1: Send test message
    Client1->>Client2: Send response message
    
    TestPy->>Client1: Check Exit Code & ICE Counters
```

Sources: [tests/test_p2p.py:102-122](), [tests/test_p2p.cpp:217-262](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.cpp:1224-1260]()

## Running the Tests

The P2P tests are typically invoked via the Python wrapper:

```bash
# Basic run
./test_p2p.py

# Run with specific debug levels
./test_p2p.py --spewlevel verbose --loglevel-p2prendezvous debug

# Repeat tests to check for race conditions
./test_p2p.py --repeat 5
```

### Key Command Line Options (`test_p2p.cpp`)

- `--identity-local`: Sets the `SteamNetworkingIdentity` for the local node. [tests/test_p2p.cpp:61]()
- `--symmetric`: Enables symmetric connect mode, where both sides call `ConnectP2PCustomSignaling` simultaneously. [tests/test_p2p.cpp:66]()
- `--mock-nat <type>`: Configures the simulated NAT behavior for the test run. [tests/test_p2p.cpp:92]()
- `--expect-failure`: Inverts the exit code logic; useful for testing that connections *fail* as expected under impossible network conditions. [tests/test_p2p.cpp:77]()

Sources: [tests/test_p2p.cpp:56-98](), [tests/test_p2p.py:33-74]()

## Implementation Details

### Mock Network Logic
The mock network is activated by setting `TEST_mocknetwork_active = true`. When active, the library bypasses standard OS socket calls and routes packets through a simulated switch that applies latency and loss based on the `TEST_mocknetwork_config_t`.

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_mock.h:86-92](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_socketthread.cpp:113-124]()

### ICE Session Integration
The test client uses `CSteamNetworkingICESession` to manage the ICE state machine. During the `FindingRoute` state, the session gathers candidates via `ICESessionInterface::NotifyLocalCandidateDiscovered`.

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.h:124-127](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.cpp:930-950]()

### Diagnostic Output
The test uses `PrintRouteInfo()` to output the final selected transport (e.g., `local`, `udp`, or `relay`). This allows the Python script to verify that the library chose the most efficient path available.

Sources: [tests/test_p2p.cpp:139-154]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- README_P2P.md
- SECURITY.md
- examples/trivial_signaling_server.py
- include/steam/steam_api_common.h
- include/steam/steamclientpublic.h
- include/steam/steamnetworkingtypes.h
- include/steam/steamtypes.h
- src/common/steamid.cpp
- src/common/steamid.h
- src/common/steamnetworkingsockets_messages.proto
- src/steamnetworkingsockets/clientlib/SNP_WIRE_FORMAT.md
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h
- src/steamnetworkingsockets/steamnetworking_stats.h
- src/steamnetworkingsockets/steamnetworking_statsutils.h
- src/steamnetworkingsockets/steamnetworkingsockets_internal.h
- src/steamnetworkingsockets/steamnetworkingsockets_shared.cpp
- src/steamnetworkingsockets/steamnetworkingsockets_stats.cpp
- tests/test_common.cpp
- tests/test_common.h

</details>



This page provides definitions for codebase-specific terminology, jargon, and abbreviations used within the `GameNetworkingSockets` library. It is intended to assist onboarding engineers in navigating the architecture and implementation details.

---

## Core Networking Terms

### SNP (Steam Networking Protocol)
The custom reliability layer that provides connection-oriented, message-based communication over unreliable transports (like UDP). It handles fragmentation, reassembly, and congestion control.
*   **Implementation**: `SSNPSenderState` manages the transmission pipeline, including unacked reliable messages and in-flight packets [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:68-79]().
*   **Wire Format**: The protocol uses a sophisticated "ack vector" model, where the receiver communicates the status of every packet number to the sender [README.md:11-19]().

### Lane
A logical sub-channel within a single connection. Lanes allow for head-of-line blocking control by letting different streams of messages share bandwidth based on priority or weight [README.md:25-29]().
*   **Implementation**: Defined in `SSNPSenderState::Lane` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:172-188]().
*   **Configuration**: The maximum number of lanes is defined by `STEAMNETWORKINGSOCKETS_MAX_LANES`, defaulting to 255 [src/steamnetworkingsockets/steamnetworkingsockets_internal.h:117-119]().

### Poll Group
A mechanism to group multiple connections together to retrieve received messages efficiently in a single call, rather than polling each connection individually.
*   **Implementation**: `CSteamNetworkPollGroup` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:215-220]().

### HSteamNetConnection
A unique `uint32` handle used to identify a connection to a remote host within the API [include/steam/steamnetworkingtypes.h:73-74]().

---

## P2P and NAT Traversal

### ICE (Interactive Connectivity Establishment)
A protocol used to find the best path for P2P connections, typically involving NAT traversal. It gathers "candidates" (IP/port pairs) and performs connectivity checks.
*   **Implementation**: Managed by `CSteamNetworkingICESession` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.h:17]().
*   **Session Configuration**: `ICESessionConfig` defines the local ufrag, password, and candidate types (Host, Reflexive, Relay) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p_ice.cpp:100-116]().

### STUN (Session Traversal Utilities for NAT)
A protocol used by ICE to discover public IP addresses (Server Reflexive candidates) and perform connectivity checks.
*   **Data Structures**: `STUNHeader` and `STUNAttribute` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.h:19-31]().
*   **Functions**: `DecodeSTUNAttribute` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.cpp:85-102]() and `WriteMappedAddress` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.cpp:164-184]().

### TURN (Traversal Using Relays around NAT)
An extension of STUN that allows peers to communicate via a relay server when direct P2P or NAT-punched paths fail.
*   **Implementation**: `ICESessionInterface` handles TURN allocations and refreshes [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.h:132-136]().

### Signaling
The out-of-band mechanism used by P2P endpoints to exchange ICE candidates and connection parameters.
*   **Interface**: `ISteamNetworkingSignaling` (referred to as `m_pSignaling` in connection objects) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:134]().

---

## Architecture & Data Flow

### Data Flow: Message to Packet
The following diagram bridges the natural language concept of "Sending a Message" to the specific code entities involved in the SNP pipeline.

**SNP Transmission Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["App calls SendMessage"]
        B["Reliability Layer"]
        C["Transport Selection"]
    end

    subgraph "Code Entity Space"
        A --> CMsg["CSteamNetworkingMessage"]
        CMsg --> Sender["SSNPSenderState"]
        Sender --> Queue["m_messagesQueued"]
        Queue --> Collector["SNPSegmentCollector"]
        Collector --> Trans["CConnectionTransport"]
        Trans --> Raw["IRawUDPSocket::BSendRawPacket"]
    end
```
*   **Sources**: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:71-79](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel.h:105-128](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:47-52]().

### Connection Lifecycle States
The library uses internal states that are collapsed into a simpler API state for the user.
*   **API State Function**: `CollapseConnectionStateToAPIState` maps internal negative-value states to `k_ESteamNetworkingConnectionState_None` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:195-201]().

---

## Low-Level Infrastructure

### Thinker
A system for scheduling periodic tasks or delayed callbacks (e.g., retransmissions, pings, ICE heartbeats) without spawning individual threads for every task.
*   **Interface**: `IThinker` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:17]().

### IRawUDPSocket
The abstraction for the platform's underlying UDP socket. It provides methods for gather-based sending and handles simulated network conditions.
*   **Functions**: `BSendRawPacketGather` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel.h:128-134]().
*   **Simulation**: Sockets are subject to fake loss, lag, and reordering [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel.h:110-113]().

### LinkStatsTracker
A base class for tracking network performance metrics like ping, jitter, and packet loss.
*   **Implementation**: `LinkStatsTrackerBase` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel.h:72]().
*   **Ping Tracking**: `PingTracker` calculates smoothed pings and conservative timeouts [src/steamnetworkingsockets/steamnetworking_statsutils.h:127-158]().

---

## Internal Utility Classes

| Term | Description | Code Pointer |
| :--- | :--- | :--- |
| **AutoWipeFixedSizeBuffer** | A buffer for sensitive data (keys) that zeros itself on destruction. | [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:64-75]() |
| **RemoteConnectionKey_t** | A composite key (Identity + Connection ID) used to look up P2P connections. | [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:78-94]() |
| **Rate_t** | Utility for tracking the frequency of events (e.g., packets per second). | [src/steamnetworkingsockets/steamnetworking_statsutils.h:69-97]() |
| **FakeIP** | A system to allow connections using synthetic IP addresses, primarily for Steam compatibility. | [src/steamnetworkingsockets/steamnetworkingsockets_internal.h:61-71]() |

### P2P Transport Mapping
This diagram shows how different P2P transport implementations relate to the base connection class.

**P2P Transport Hierarchy**
```mermaid
classDiagram
    class CSteamNetworkConnectionBase {
        +m_statsEndToEnd
    }
    class CSteamNetworkConnectionP2P {
        +m_pCurrentTransportP2P
        +CheckInitICE()
    }
    class CConnectionTransport {
        <<interface>>
        +SendPacket()
    }
    class CConnectionTransportP2PBase {
        +m_pszP2PTransportDebugName
    }
    
    CSteamNetworkConnectionBase <|-- CSteamNetworkConnectionP2P
    CConnectionTransport <|-- CConnectionTransportP2PBase
    CConnectionTransportP2PBase <|-- CConnectionTransportICE
    CConnectionTransportP2PBase <|-- CConnectionTransportSDRP2P
```
*   **Sources**: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:43-46](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.h:149-164](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_p2p.cpp:129-164]().

---
**Sources:**
*   [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:68-200]()
*   [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_ice_client.h:12-153]()
*   [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:63-210]()
*   [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_lowlevel.h:30-185]()
*   [include/steam/steamnetworkingtypes.h:72-103]()
*   [src/steamnetworkingsockets/steamnetworking_statsutils.h:69-183]()