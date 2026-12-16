<!-- source: DeepWiki mcp.deepwiki.com · repo lsalzman/enet · page 1 ENet Overview · fetched 2026-11-12 -->

# ENet Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- docs/FAQ.dox
- docs/design.dox
- docs/mainpage.dox
- include/enet/enet.h

</details>



## Purpose and Scope

ENet is a lightweight, cross-platform networking library built on top of UDP that provides reliable, in-order packet delivery for real-time applications. It aims to bridge the gap between raw UDP sockets (which are fast but unreliable) and TCP (which is reliable but introduces latency). This page provides a high-level overview of ENet's architecture, features, and components.

For more detailed information about specific features, see [Key Features](#1.1). For a deeper dive into the protocol implementation, refer to [Core Protocol Implementation](#2).

Sources: [include/enet/enet.h:1-28](), [docs/mainpage.dox:1-31](), [docs/design.dox:1-15]()

## What is ENet?

ENet is a reliable UDP networking library specifically designed for real-time applications such as multiplayer games. It provides a thin, efficient layer over raw UDP sockets that adds important functionality:

- Connection management
- Reliable and unreliable packet delivery
- Packet ordering and sequencing
- Channel-based communication
- Packet fragmentation and reassembly
- Bandwidth control and throttling

The library focuses on performance and low latency, making it ideal for applications where real-time responsiveness is critical, but where some reliability guarantees are also needed.

Sources: [docs/mainpage.dox:3-11](), [docs/design.dox:4-29]()

## Architecture Overview

### High-Level Architecture

```mermaid
graph TD
    User["Application Code"] -->|"uses"| ENET_API["ENet API Layer"]
    
    subgraph "ENet Library"
        ENET_API --> HostSystem["Host Management"]
        ENET_API --> PeerSystem["Peer Management"]
        ENET_API --> PacketSystem["Packet Management"]
        
        HostSystem --> ProtocolSystem["Protocol Implementation"]
        PeerSystem --> ProtocolSystem
        PacketSystem --> ProtocolSystem
        
        ProtocolSystem --> PlatformLayer["Platform Layer"]
    end
    
    PlatformLayer -->|"Windows"| WinSock["WinSock Implementation"]
    PlatformLayer -->|"Unix"| UnixSock["Unix Socket Implementation"]
    
    WinSock --> UDP["UDP"]
    UnixSock --> UDP
```

ENet employs a layered architecture with clear separation of concerns. The application interacts with the ENet API, which provides functionality through the host, peer, and packet management subsystems. The protocol implementation layer handles the core networking logic, while the platform layer abstracts the underlying socket APIs for different operating systems.

Sources: [include/enet/enet.h:10-19](), [docs/design.dox:111-116]()

### Core Component Relationships

```mermaid
classDiagram
    class ENetHost {
        socket
        address
        peers[]
        bandwidth limits
        compressor
        checksum
    }
    
    class ENetPeer {
        host
        address
        channels[]
        state
        incoming/outgoing queues
        bandwidth metrics
        roundTripTime
    }
    
    class ENetPacket {
        data
        dataLength
        flags
        referenceCount
        freeCallback
    }
    
    class ENetChannel {
        incomingReliableCommands
        incomingUnreliableCommands
        sequence numbers
    }
    
    ENetHost "1" -- "*" ENetPeer : manages
    ENetPeer "1" -- "*" ENetChannel : contains
    ENetPeer -- ENetPacket : sends/receives
    ENetHost -- ENetPacket : broadcasts
```

This diagram shows the relationships between the core data structures in ENet. A host represents the local endpoint that manages multiple peers (remote connections). Each peer contains multiple channels for separate streams of communication. Packets are the basic units of data that are sent and received between peers.

Sources: [include/enet/enet.h:85-397]()

## Key Features

### Reliable and Unreliable Packet Delivery

ENet supports both reliable and unreliable packet delivery, allowing applications to choose the appropriate level of reliability for different types of data:

- **Reliable Packets**: Guaranteed to be delivered in order, with automatic retransmission if packets are lost.
- **Unreliable Packets**: Sent without delivery guarantees, but still sequenced if they arrive.

```mermaid
flowchart TD
    A["Application"] -->|"enet_peer_send()"| B["Create Packet"]
    B --> C{"Reliable Flag Set?"}
    C -->|"Yes"| D["Add to reliable queue"]
    C -->|"No"| E["Add to unreliable queue"]
    
    D --> F["Assign sequence number"]
    F --> G["Store for potential retransmission"]
    
    E --> H["Assign sequence number"]
    
    G --> I["Send packet"]
    H --> I
    
    J["Packet received by remote peer"] --> K{"Reliable?"}
    K -->|"Yes"| L["Send acknowledgment"]
    K -->|"No"| M["No acknowledgment needed"]
    
    L --> N["Deliver to application"]
    M --> N
```

Applications specify reliability through the `flags` parameter when creating packets using `enet_packet_create()`.

Sources: [include/enet/enet.h:100-116](), [include/enet/enet.h:561-564](), [docs/design.dox:75-83]()

### Channels

ENet uses channels to provide independent sequenced streams of communication:

| Channel Feature | Description |
|-----------------|-------------|
| Independent sequencing | Each channel has its own sequence numbers |
| Stall isolation | Delivery issues on one channel don't affect others |
| Priority management | Different types of data can use different channels |
| Default limit | 255 channels per peer (configurable) |

Channels allow different types of game data (e.g., position updates, chat messages, game state) to be sent with different reliability requirements without interfering with each other.

Sources: [include/enet/enet.h:236-246](), [docs/design.dox:60-73]()

### Fragmentation and Reassembly

ENet automatically handles large packets by fragmenting them into smaller packets that fit within the MTU (Maximum Transmission Unit):

```mermaid
flowchart LR
    A["Large Packet"] --> B["Fragmentation"]
    B --> C["Fragment 1"]
    B --> D["Fragment 2"]
    B --> E["Fragment n"]
    
    C --> F["Network"]
    D --> F
    E --> F
    
    F --> G["Receiving Peer"]
    
    G --> H["Reassembly"]
    H --> I["Original Large Packet"]
```

This process is entirely transparent to the application. The fragmentation can use either reliable or unreliable delivery, depending on the packet flags.

Sources: [include/enet/enet.h:175-185](), [docs/design.dox:85-90]()

### Bandwidth Control

ENet implements several mechanisms for bandwidth management:

- **Static allocation**: Limits the total bandwidth used by a host or peer
- **Dynamic throttling**: Adjusts packet sending rate based on network conditions
- **Aggregation**: Combines multiple protocol commands into single packets
- **Packet loss monitoring**: Tracks and adapts to network quality

These features help prevent network congestion and ensure fair distribution of network resources.

Sources: [include/enet/enet.h:273-292](), [include/enet/enet.h:363-369](), [docs/design.dox:99-108]()

## Core Components

### ENetHost

The `ENetHost` structure represents your local endpoint, handling all network communications:

| Component | Description |
|-----------|-------------|
| Socket | Underlying UDP socket |
| Address | Host's network address |
| Peers | Array of peer connections |
| Bandwidth limits | Controls on incoming/outgoing data |
| Compressor | Optional packet compression |
| Dispatch queue | Manages event delivery |

Key operations:
- Creation/destruction: `enet_host_create()`, `enet_host_destroy()`
- Event processing: `enet_host_service()`
- Connection establishment: `enet_host_connect()`
- Broadcast capabilities: `enet_host_broadcast()`

Sources: [include/enet/enet.h:359-397](), [include/enet/enet.h:566-578]()

### ENetPeer

The `ENetPeer` structure represents a remote connection:

| Component | Description |
|-----------|-------------|
| Host | Reference to parent host |
| Address | Remote endpoint address |
| Channels | Array of communication channels |
| State | Connection state (connecting, connected, etc.) |
| RTT | Round-trip time statistics |
| Bandwidth metrics | Packet loss, throttle values |
| Command queues | Outgoing/incoming packet queues |

Key operations:
- Packet sending: `enet_peer_send()`
- Packet receiving: `enet_peer_receive()`
- Connection management: `enet_peer_disconnect()`, `enet_peer_reset()`
- Network quality monitoring: `enet_peer_ping()`

Sources: [include/enet/enet.h:259-321](), [include/enet/enet.h:581-598]()

### ENetPacket

The `ENetPacket` structure represents data to be sent or received:

| Field | Description |
|-------|-------------|
| data | Pointer to packet payload |
| dataLength | Size of the payload |
| flags | Reliability options |
| referenceCount | Used for memory management |
| freeCallback | Custom cleanup function |

Key flags:
- `ENET_PACKET_FLAG_RELIABLE`: Guarantees delivery
- `ENET_PACKET_FLAG_UNSEQUENCED`: Skips sequencing
- `ENET_PACKET_FLAG_NO_ALLOCATE`: Uses external memory
- `ENET_PACKET_FLAG_UNRELIABLE_FRAGMENT`: Uses unreliable fragmentation

Sources: [include/enet/enet.h:143-151](), [include/enet/enet.h:100-116]()

## Communication Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Host as "ENetHost"
    participant Proto as "Protocol Layer"
    participant Remote as "Remote Peer"
    
    App->>Host: enet_initialize()
    App->>Host: enet_host_create()
    
    Note over App, Remote: Connection Establishment
    App->>Host: enet_host_connect()
    Host->>Proto: Format connect command
    Proto->>Remote: Send connection request
    Remote->>Proto: Send verify connect
    Proto->>Host: Process command
    Host->>App: ENET_EVENT_TYPE_CONNECT event
    
    Note over App, Remote: Data Exchange
    App->>Host: enet_peer_send()
    Host->>Proto: Format reliable packet
    Proto->>Remote: Send data
    Remote->>Proto: Send acknowledgment
    Proto->>Host: Process acknowledgment
    
    Remote->>Proto: Send data
    Proto->>Host: Process packet
    Host->>App: ENET_EVENT_TYPE_RECEIVE event
    App->>App: Process packet data
    
    Note over App, Remote: Disconnection
    App->>Host: enet_peer_disconnect()
    Host->>Proto: Format disconnect command
    Proto->>Remote: Send disconnect
    Remote->>Proto: Send acknowledge disconnect
    Proto->>Host: Process acknowledgment
    Host->>App: ENET_EVENT_TYPE_DISCONNECT event
    
    App->>Host: enet_host_destroy()
    App->>Host: enet_deinitialize()
```

This sequence diagram illustrates the typical communication flow in an ENet application, from initialization through connection establishment, data exchange, and disconnection.

Sources: [include/enet/enet.h:400-442](), [include/enet/enet.h:458-473](), [include/enet/enet.h:566-589]()

## Getting Started with ENet

To use ENet in your application:

1. **Initialize the library**:
   ```c
   if (enet_initialize() != 0) {
       // Error handling
   }
   ```

2. **Create a host**:
   ```c
   ENetHost* host = enet_host_create(
       &address,     // NULL for client
       32,           // Maximum connected peers
       2,            // Number of channels
       0,            // Incoming bandwidth limit
       0             // Outgoing bandwidth limit
   );
   ```

3. **Process events in your main loop**:
   ```c
   ENetEvent event;
   while (enet_host_service(host, &event, 0) > 0) {
       switch (event.type) {
           case ENET_EVENT_TYPE_CONNECT:
               // Handle new connection
               break;
           case ENET_EVENT_TYPE_RECEIVE:
               // Process received packet
               enet_packet_destroy(event.packet);
               break;
           case ENET_EVENT_TYPE_DISCONNECT:
               // Handle disconnection
               break;
       }
   }
   ```

4. **Clean up when done**:
   ```c
   enet_host_destroy(host);
   enet_deinitialize();
   ```

Sources: [include/enet/enet.h:458-473](), [include/enet/enet.h:566-571]()

## Conclusion

ENet provides a powerful middle ground between raw UDP and TCP for networked applications requiring real-time communication with reliability options. Its lightweight design, flexible features, and cross-platform compatibility make it particularly well-suited for multiplayer games and other interactive applications.

For more in-depth information about specific features, refer to the [Key Features](#1.1) page. To understand the underlying protocol, see the [Core Protocol Implementation](#2) page.

Sources: [docs/mainpage.dox:3-11](), [docs/design.dox:123-124](), [LICENSE:1-7]()

---

