<!-- source: DeepWiki mcp.deepwiki.com · repo ValveSoftware/GameNetworkingSockets · page 4 P2P Networking · fetched 2026-11-12 -->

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

