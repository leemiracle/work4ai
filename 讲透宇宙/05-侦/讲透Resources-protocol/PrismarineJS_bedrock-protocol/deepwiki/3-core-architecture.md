<!-- source: DeepWiki mcp.deepwiki.com · repo PrismarineJS/bedrock-protocol · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.md](HISTORY.md)
- [index.d.ts](index.d.ts)
- [package.json](package.json)
- [src/connection.js](src/connection.js)
- [src/datatypes/util.js](src/datatypes/util.js)
- [src/transforms/framer.js](src/transforms/framer.js)

</details>



This document provides an architectural overview of the `bedrock-protocol` library, explaining the high-level system design, major components, and how they interact to provide Minecraft Bedrock protocol functionality. The architecture is organized into distinct layers with clear separation of concerns, enabling the library to support multiple operational modes (client, server, and relay/proxy).

For detailed information about specific subsystems, see:
- Connection base class implementation: [Connection Base Class](#3.1)
- Packet serialization and protocol handling: [Protocol and Packets](#3.2)
- Network transport layer: [Network and RakNet](#3.3)
- Authentication flows: [Authentication](#4.1) and [Authentication Verification](#5.2)
- Encryption implementation: [Encryption](#7)

## Layered Architecture

The `bedrock-protocol` library is structured in five distinct layers, each with specific responsibilities:

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **Public API** | Entry points for library consumers | `createClient()`, `createServer()`, `Relay`, `ping()` |
| **Core Components** | Connection management and lifecycle | `Client`, `Server`, `Player`, `Connection` |
| **Protocol** | Packet serialization/deserialization | `Serializer`, `Deserializer`, `Framer` |
| **Transport** | Network communication | RakNet abstraction (`rak.js`) with multiple backends |
| **Infrastructure** | Shared utilities | Authentication, encryption, datatypes, version management |

Each layer depends only on layers below it, maintaining clean architectural boundaries.

**Layered System Structure**

```mermaid
graph TB
    subgraph "Layer 1: Public API"
        API["index.js"]
        API_createClient["createClient()"]
        API_createServer["createServer()"]
        API_Relay["Relay class"]
        API_ping["ping()"]
    end
    
    subgraph "Layer 2: Core Components"
        Client["Client class"]
        Server["Server class"]
        ServerPlayer["Player class"]
        RelayClass["Relay class"]
        RelayPlayer["RelayPlayer class"]
        Connection["Connection base<br/>src/connection.js"]
    end
    
    subgraph "Layer 3: Protocol Layer"
        Serializer["Serializer"]
        Deserializer["Deserializer"]
        Framer["Framer<br/>src/transforms/framer.js"]
        Protocol["Protocol definitions"]
    end
    
    subgraph "Layer 4: Transport Layer"
        RakAbstraction["RakNet abstraction"]
        JSPRakNet["jsp-raknet"]
        RakNative["raknet-native"]
        RakNode["raknet-node"]
    end
    
    subgraph "Layer 5: Infrastructure"
        Auth["Authentication"]
        Encryption["Encryption<br/>src/transforms/encryption.js"]
        Options["Options & Versions"]
        Datatypes["Custom datatypes<br/>src/datatypes/"]
    end
    
    API_createClient --> Client
    API_createServer --> Server
    API_Relay --> RelayClass
    
    Client --> Connection
    ServerPlayer --> Connection
    RelayPlayer --> Connection
    Server --> ServerPlayer
    RelayClass --> RelayPlayer
    
    Connection --> Serializer
    Connection --> Deserializer
    Connection --> Framer
    Connection --> RakAbstraction
    
    RakAbstraction --> JSPRakNet
    RakAbstraction --> RakNative
    RakAbstraction --> RakNode
    
    Serializer --> Protocol
    Deserializer --> Protocol
    Connection --> Encryption
    Client --> Auth
```

Sources: [index.js:1-100](), [src/connection.js:15-195](), [index.d.ts:72-169]()

## Component Hierarchy

The `Connection` class ([src/connection.js:15]()) serves as the foundational abstraction for all network connections in the library. It implements common functionality for packet handling, queuing, encryption, and status management. All connection types inherit from this base class:

**Core Component Class Hierarchy**

```mermaid
graph TB
    EventEmitter["EventEmitter<br/>(Node.js)"]
    Connection["Connection<br/>src/connection.js"]
    Client["Client<br/>index.d.ts:105"]
    Player["Player<br/>index.d.ts:124"]
    RelayPlayer["RelayPlayer"]
    
    Server["Server<br/>index.d.ts:159"]
    Relay["Relay"]
    
    EventEmitter --> Connection
    EventEmitter --> Server
    
    Connection --> Client
    Connection --> Player
    Connection --> RelayPlayer
    
    Server --> Relay
    
    Server -.manages.-> Player
    Relay -.manages.-> RelayPlayer
```

### Connection Base Class

The `Connection` class provides:

- **Status management**: Tracks connection state through `ClientStatus` enum ([src/connection.js:7-13]())
- **Packet queuing**: Maintains `sendQ` and `sendIds` arrays for batched packet transmission ([src/connection.js:17-18]())
- **Encryption support**: Manages encryption state and cipher objects ([src/connection.js:50-55]())
- **Version comparison**: Utility methods for protocol version checks ([src/connection.js:30-48]())
- **Packet I/O**: `write()`, `queue()`, and `sendBuffer()` methods ([src/connection.js:81-145]())

### Derived Classes

| Class | Purpose | Location |
|-------|---------|----------|
| `Client` | Represents outbound connections to servers | [index.d.ts:105]() |
| `Player` | Represents inbound client connections on a server | [index.d.ts:124]() |
| `Server` | Manages multiple `Player` connections | [index.d.ts:159]() |

Sources: [src/connection.js:15-195](), [index.d.ts:72-169]()

## Operational Modes

The library supports three distinct operational modes, each with different connection patterns:

**Connection Patterns by Mode**

```mermaid
graph LR
    subgraph "Client Mode"
        App1["Application"] --> Client1["Client instance"]
        Client1 --> Remote1["Remote server"]
    end
    
    subgraph "Server Mode"
        RemoteClient["Remote client"] --> Player1["Player instance"]
        Player1 --> ServerApp["Server instance"]
        ServerApp --> App2["Application"]
    end
    
    subgraph "Relay Mode"
        RemoteClient2["Remote client"] --> RelayPlayer1["RelayPlayer"]
        RelayPlayer1 --> RelayApp["Relay instance"]
        RelayApp --> App3["Application"]
    end
```

### Client Mode

Creates a `Client` instance that connects to a remote Bedrock server. The client authenticates, performs handshake, and maintains a single connection.

### Server Mode

Creates a `Server` instance that listens for incoming connections. Each connecting client is represented by a `Player` instance stored in the `Server.clients` Map ([index.d.ts:160]()).

### Relay Mode

Creates a `Relay` instance that acts as a man-in-the-middle proxy. Each connecting client gets a `RelayPlayer` instance with both downstream (to client) and upstream (to backend) connections.

Sources: [index.d.ts:105-185]()

## Packet Flow Architecture

Packets flow through multiple transformation stages in both directions:

**Outbound Packet Pipeline**

```mermaid
graph TB
    App["Application calls<br/>write() or queue()"]
    
    App --> Branch{Method?}
    
    Branch -->|"write()"| Immediate["Immediate send<br/>src/connection.js:81"]
    Branch -->|"queue()"| Queue["Add to sendQ[]<br/>src/connection.js:104"]
    
    Immediate --> Serialize1["Serialize packet<br/>serializer.createPacketBuffer()"]
    Queue --> Timer["Wait for tick<br/>batchingInterval default 20ms"]
    Timer --> FlushQ["Flush queue<br/>_tick() src/connection.js:108"]
    FlushQ --> Serialize2["Serialize all packets"]
    
    Serialize1 --> Framer1["Framer.addEncodedPacket()"]
    Serialize2 --> Framer2["Framer.addEncodedPackets()"]
    
    Framer1 --> FramerEncode["Framer.encode()<br/>src/transforms/framer.js:61"]
    Framer2 --> FramerEncode
    
    FramerEncode --> Compress{Compression?}
    Compress -->|Yes| DoCompress["zlib.deflateRawSync()"]
    Compress -->|No| NoCompress["No compression"]
    
    DoCompress --> CheckEnc{Encryption?}
    NoCompress --> CheckEnc
    
    CheckEnc -->|Enabled| Encrypt["AES encrypt<br/>src/connection.js:152"]
    CheckEnc -->|Disabled| SendPlain["Send plain"]
    
    Encrypt --> RakNet["connection.sendReliable()<br/>src/connection.js:160"]
    SendPlain --> RakNet
```

### Batching Mechanism

The connection maintains a packet queue that is flushed at regular intervals:

- Default interval: 20ms (configurable via `batchingInterval` option) ([index.d.ts:27](), [src/connection.js:126]())
- Timer started by `startQueue()` ([src/connection.js:124-127]())
- Queue flushed by `_tick()` callback ([src/connection.js:108-120]())
- Exception: `level_chunk` packets bypass queue for immediate sending ([src/connection.js:99-102]())

### Framer Component

The `Framer` class ([src/transforms/framer.js:5]()) handles:
- **Batching**: Combining multiple packets into a single compressed batch ([src/transforms/framer.js:77-91]())
- **Compression**: Applying Zlib compression based on configuration ([src/transforms/framer.js:18-24]())
- **Length Prefixing**: Adding VarInt length prefixes to individual packets in a batch ([src/transforms/framer.js:69-75]())

**Inbound Packet Pipeline**

```mermaid
graph TB
    Network["UDP network"] --> RakNet["RakNet transport"]
    
    RakNet --> ConnHandle["Connection.handle()<br/>src/connection.js:179"]
    
    ConnHandle --> CheckHeader{Valid header?}
    CheckHeader -->|Yes| CheckEnc{Encrypted?}
    
    CheckEnc -->|Yes| Decrypt["Decrypt via decipher<br/>src/connection.js:182"]
    CheckEnc -->|No| Decode["Framer.decode()<br/>src/transforms/framer.js:41"]
    
    Decrypt --> Split["Framer.getPackets()<br/>src/transforms/framer.js:97"]
    Decode --> Split
    
    Split --> ReadLoop["For each packet buffer"]
    ReadLoop --> Deserialize["deserializer.parsePacketBuffer()"]
    
    Deserialize --> EmitEvent["Emit 'packet' event"]
    EmitEvent --> AppHandler["Application handler"]
```

Sources: [src/connection.js:81-192](), [src/transforms/framer.js:5-109]()

## Protocol Versioning

The library supports multiple Minecraft Bedrock protocol versions simultaneously through a version-aware protocol system:

### Version Management

| Component | Purpose | Location |
|-----------|---------|----------|
| `Version` type | List of supported Bedrock versions | [index.d.ts:6]() |
| `Versions` object | Maps version strings to protocol numbers | [src/connection.js:3]() |
| `Options.version` | User-specified version for the connection | [index.d.ts:10]() |

### Version-Specific Logic

The `Connection` class provides comparison methods for conditional logic based on the connected protocol version:

```javascript
// Examples from src/connection.js:30-48
this.versionLessThan('1.21.0')
this.versionGreaterThanOrEqualTo(671)
```

These enable version-specific behavior, such as:
- Adjusting compression headers for newer versions ([src/transforms/framer.js:14]())
- Updating item palettes for specific runtime IDs ([src/connection.js:57-71]())
- Handling deprecated packets like `tick_sync` in 1.21+ ([HISTORY.md:80]())

Sources: [index.d.ts:6-28](), [src/connection.js:30-48](), [src/transforms/framer.js:14]()

## Dependency Graph

The library's external dependencies support specific architectural layers:

**External Dependencies by Layer**

```mermaid
graph TB
    subgraph "Transport Layer"
        JSP["jsp-raknet<br/>package.json:26"]
        RakNative["raknet-native<br/>package.json:33"]
        RakNode["raknet-node<br/>package.json:37"]
    end
    
    subgraph "Protocol Layer"
        MinecraftData["minecraft-data<br/>package.json:27"]
        Protodef["protodef<br/>package.json:32"]
        NBT["prismarine-nbt<br/>package.json:30"]
    end
    
    subgraph "Authentication"
        PrismarineAuth["prismarine-auth<br/>package.json:29"]
        PrismarineRealms["prismarine-realms<br/>package.json:31"]
        JWT["jsonwebtoken<br/>package.json:25"]
    end
```

### Pluggable RakNet Backend

The transport layer supports three RakNet implementations via the `raknetBackend` option ([index.d.ts:21]()):

- `jsp-raknet`: Pure JavaScript implementation.
- `raknet-native`: High-performance C++ bindings.
- `raknet-node`: Alternative native implementation (optional).

Sources: [package.json:23-38](), [index.d.ts:21]()

---

