<!-- source: DeepWiki mcp.deepwiki.com · repo Anuken/Mindustry · page 8 Networking and Multiplayer · fetched 2026-11-12 -->

# Networking and Multiplayer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- SERVERLIST.md
- core/src/mindustry/ai/RtsAI.java
- core/src/mindustry/core/NetClient.java
- core/src/mindustry/core/NetServer.java
- core/src/mindustry/core/UI.java
- core/src/mindustry/entities/comp/PlayerComp.java
- core/src/mindustry/entities/comp/SyncComp.java
- core/src/mindustry/entities/comp/WorldLabelComp.java
- core/src/mindustry/game/EventType.java
- core/src/mindustry/io/TypeIO.java
- core/src/mindustry/net/Administration.java
- core/src/mindustry/net/ArcNetProvider.java
- core/src/mindustry/net/Net.java
- core/src/mindustry/net/NetConnection.java
- core/src/mindustry/net/Packets.java
- core/src/mindustry/net/ServerGroup.java
- core/src/mindustry/net/SteamAdmin.java
- core/src/mindustry/net/Streamable.java
- core/src/mindustry/ui/Menus.java
- core/src/mindustry/ui/dialogs/HostDialog.java
- core/src/mindustry/ui/dialogs/PausedDialog.java
- core/src/mindustry/ui/fragments/LoadingFragment.java
- desktop/src/mindustry/desktop/steam/SNet.java
- server/src/mindustry/server/ServerControl.java
- servers_v6.json
- servers_v7.json

</details>



## Overview

The Mindustry networking system implements an authoritative server architecture with snapshot-based state synchronization. The server maintains the canonical game state and broadcasts snapshots to clients at regular intervals, while clients send input snapshots containing player actions. This page documents the core networking implementation, including connection management, packet handling, state synchronization, and server administration.

For information about the logic system's network capabilities, see [Logic and Automation](#7). For multiplayer UI components, see [User Interface](#11).

## Network Architecture

The networking system is organized into distinct layers: a high-level abstraction (`Net`), provider implementations (`ArcNetProvider`, `SNet`), and server/client logic (`NetServer`, `NetClient`).

```mermaid
graph TB
    subgraph "Client Application"
        NetClient["NetClient<br/>core/NetClient.java"]
        Player["Player Entity<br/>PlayerComp.java"]
        InputHandler["InputHandler"]
    end
    
    subgraph "Network Abstraction"
        Net["Net<br/>core/net/Net.java"]
        NetProvider["NetProvider<br/>Interface"]
    end
    
    subgraph "Network Providers"
        ArcNetProvider["ArcNetProvider<br/>TCP/UDP Sockets"]
        SNet["SNet<br/>Steam P2P"]
    end
    
    subgraph "Server Application"
        NetServer["NetServer<br/>core/NetServer.java"]
        Administration["Administration<br/>Bans/Permissions"]
        ServerControl["ServerControl<br/>Dedicated Server"]
    end
    
    subgraph "Serialization"
        TypeIO["TypeIO<br/>Packet Serialization"]
        NetworkIO["NetworkIO<br/>World Data I/O"]
    end
    
    NetClient --> Net
    InputHandler --> NetClient
    Player --> NetClient
    
    Net --> NetProvider
    NetProvider --> ArcNetProvider
    NetProvider --> SNet
    
    ArcNetProvider --> NetServer
    SNet --> NetServer
    
    NetServer --> Administration
    ServerControl --> NetServer
    
    Net --> TypeIO
    NetServer --> NetworkIO
    NetClient --> NetworkIO
```

**Sources:** [core/src/mindustry/net/Net.java:1-100](), [core/src/mindustry/core/NetServer.java:1-100](), [core/src/mindustry/core/NetClient.java:1-100](), [core/src/mindustry/net/ArcNetProvider.java:1-100](), [core/src/mindustry/entities/comp/PlayerComp.java:33-53]()

### Net Abstraction Layer

The `Net` class provides a unified interface for all networking operations, abstracting over different network providers:

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `Net` | [core/src/mindustry/net/Net.java]() | Central networking coordinator |
| `NetProvider` | [core/src/mindustry/net/Net.java:17-30]() | Interface for network implementations |
| `ArcNetProvider` | [core/src/mindustry/net/ArcNetProvider.java]() | Standard TCP/UDP implementation |
| `SNet` | [desktop/src/mindustry/desktop/steam/SNet.java]() | Steam P2P implementation |

For details, see [Server and Client Architecture](#8.1).

**Sources:** [core/src/mindustry/net/Net.java:23-75](), [core/src/mindustry/net/ArcNetProvider.java:29-42]()

### Packet Registration System

All network packets must be registered before use. Registration happens statically during class initialization:

```mermaid
graph LR
    PacketClasses["Packet Classes<br/>StreamBegin, StreamChunk<br/>ConnectPacket, etc"]
    RegisterPacket["Net.registerPacket()"]
    PacketProvs["packetProvs Seq<br/>Packet Factories"]
    PacketToId["packetToId Map<br/>Class to Byte ID"]
    
    PacketClasses --> RegisterPacket
    RegisterPacket --> PacketProvs
    RegisterPacket --> PacketToId
    
    PacketProvs --> Serialization["Packet Deserialization"]
    PacketToId --> GetPacketId["Net.getPacketId()"]
```

The `Call` class (generated code) registers all RPC packets automatically via `Call.registerPackets()` during static initialization. Each packet is assigned a sequential byte ID used for serialization.

**Sources:** [core/src/mindustry/net/Net.java:45-61]()

## Connection Management

### Connection Lifecycle

A `NetConnection` represents a single client-server connection and tracks connection state, timing, and rate limiting:

```mermaid
stateDiagram-v2
    [*] --> Connecting: Client connects
    Connecting --> Authenticating: Connection established
    Authenticating --> Loading: ConnectPacket validated
    Loading --> Connected: World data received
    Connected --> Disconnected: Disconnect/Kick
    Disconnected --> [*]
    
    note right of Authenticating
        - UUID/USID validation
        - Ban checking
        - Mod compatibility
        - Whitelist verification
    end note
    
    note right of Loading
        - WorldStream sent
        - Client loads map
        - connectConfirm RPC
    end note
```

**Sources:** [core/src/mindustry/net/NetConnection.java:1-125](), [core/src/mindustry/core/NetServer.java:143-306]()

### Authentication Flow

When a client connects, the server performs several validation steps through `NetServer` and `Administration`. For details on the security checks performed during this flow, see [Administration and Security](#8.2).

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    participant A as Administration
    
    C->>S: TCP Connection
    S->>A: Check IP/Subnet Ban
    alt Banned
        S->>C: Kick (banned)
    end
    
    C->>S: ConnectPacket (uuid, usid, mods)
    S->>A: Check UUID Ban
    S->>A: Check Kick Time
    S->>A: Check Player Limit
    S->>A: Check Mod Compatibility
    S->>A: Check Whitelist
    S->>A: Validate Version
    
    alt Authentication Failed
        S->>C: Kick (reason)
    else Success
        S->>S: Create Player Entity
        S->>S: Assign Team
        S->>C: WorldStream (compressed)
        C->>C: Load World
        C->>S: connectConfirm RPC
        S->>C: Begin Snapshots
    end
```

**Sources:** [core/src/mindustry/core/NetServer.java:143-303](), [core/src/mindustry/net/Administration.java:109-140]()

## State Synchronization

The server maintains authoritative state and synchronizes it to clients through a snapshot system. Clients send input snapshots, and the server broadcasts entity, block, and game state snapshots.

### Client Snapshot (Input)

Clients send their input state at regular intervals (defined by `playerSyncTime` in `NetClient`). This includes movement, shooting state, and build plans.

```mermaid
graph TB
    subgraph "Client Snapshot Data"
        SnapshotID["snapshotID<br/>Incremental Counter"]
        Position["x, y<br/>Player Position"]
        Pointer["mouseX, mouseY<br/>Aim Position"]
        Rotation["selectedRotation<br/>Build Rotation"]
        Velocity["shooting, boosting<br/>typing, building"]
        BuildQueue["BuildPlan Queue<br/>Construction Plans"]
    end
    
    ClientSync["NetClient.sync()"] --> ClientSnapshotRPC["Call.clientSnapshot()"]
    ClientSnapshotRPC --> SnapshotID
    ClientSnapshotRPC --> Position
    ClientSnapshotRPC --> Pointer
    ClientSnapshotRPC --> Rotation
    ClientSnapshotRPC --> Velocity
    ClientSnapshotRPC --> BuildQueue
```

The server validates client snapshots in `NetServer`, correcting position when necessary and processing build plans through action filters.

**Sources:** [core/src/mindustry/core/NetClient.java:42-45](), [core/src/mindustry/core/NetServer.java:637-784](), [core/src/mindustry/entities/comp/PlayerComp.java:43-47]()

### Server Snapshots

The server broadcasts three types of snapshots to clients:
1.  **Entity Snapshot**: Synchronizes unit and bullet positions/health using unreliable UDP.
2.  **Block Snapshot**: Synchronizes building state (e.g., power levels, item counts) for buildings in `buildHealthChanged`.
3.  **State Snapshot**: Broadcasts global game rules, wave timers, and core inventories.

For details on the snapshot serialization and compression, see [Server and Client Architecture](#8.1).

**Sources:** [core/src/mindustry/core/NetServer.java:862-1077](), [core/src/mindustry/core/NetClient.java:538-579]()

## Administration and Security

The `Administration` class manages server security, moderation, and rate limiting. It handles IP bans, UUID bans, and subnet bans.

| Feature | Code Entity | Purpose |
|---------|-------------|---------|
| Ban Management | `admins.isIPBanned()` | Check for banned IP addresses |
| Rate Limiting | `Ratekeeper` | Limit chat and interaction frequency |
| Action Filtering | `ActionFilter` | Validate block placement/destruction |
| Chat Filtering | `ChatFilter` | Transform or block chat messages |

For details, see [Administration and Security](#8.2).

**Sources:** [core/src/mindustry/net/Administration.java:23-94](), [core/src/mindustry/core/NetServer.java:55-56]()

## Server Discovery

Mindustry supports local LAN discovery via multicast and global discovery via a central list.

- **LAN Discovery**: Uses `ArcNetProvider` to listen for multicast packets on the local network.
- **Global List**: Fetches `servers_v7.json` from GitHub to populate the community server list.

For details, see [Server Discovery and Listings](#8.3).

**Sources:** [core/src/mindustry/net/ArcNetProvider.java:110-118](), [servers_v7.json:1-10]()

---

