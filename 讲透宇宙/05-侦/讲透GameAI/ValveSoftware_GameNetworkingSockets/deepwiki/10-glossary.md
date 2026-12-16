<!-- source: DeepWiki mcp.deepwiki.com · repo ValveSoftware/GameNetworkingSockets · page 10 Glossary · fetched 2026-11-12 -->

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