<!-- source: DeepWiki mcp.deepwiki.com · repo ValveSoftware/GameNetworkingSockets · page 2 Architecture Overview · fetched 2026-11-12 -->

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

