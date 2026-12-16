<!-- source: DeepWiki mcp.deepwiki.com · repo colyseus/colyseus · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .all-contributorsrc
- .github/FUNDING.yml
- README.md
- bundles/colyseus/package.json
- media/header.png
- media/logo.svg
- package.json
- packages/example/package.json
- packages/serializer/legacy-schema-serializer/package.json
- packages/testing/package.json
- pnpm-lock.yaml

</details>



This document provides a high-level introduction to the Colyseus framework architecture. It covers the framework's purpose, core components, and how they interact to enable multiplayer game development. For detailed information about specific subsystems, refer to the dedicated sections: [Monorepo Structure](#1.1), [Core Concepts](#1.2), [Server Architecture](#2), [Room System](#3), [MatchMaker System](#4), [State Synchronization](#5), [Distributed Architecture](#6), [Authentication and Authorization](#7), [Deployment and Operations](#8), and [Development and Testing](#9).

## What is Colyseus?

Colyseus is an authoritative multiplayer framework for Node.js that provides WebSocket-based real-time communication, automatic state synchronization, and matchmaking capabilities. The framework is designed as a modular system where core functionality is provided by `@colyseus/core`, with pluggable transport layers, persistence backends, and serialization strategies.

**Key Characteristics:**
- **Authoritative Server Model**: Game logic executes on the server, preventing client-side cheating
- **Delta-Compressed State Sync**: Only changes are transmitted to clients, minimizing bandwidth
- **Room-Based Architecture**: Game sessions are isolated in `Room` instances with independent state
- **Horizontal Scalability**: Multi-process deployment using Redis for coordination
- **Transport Agnostic**: Supports multiple WebSocket implementations and protocols

**Sources:** [README.md:24-42](), [package.json:1-6]()

## System Architecture

The following diagram maps runtime behavior to actual TypeScript class and singleton names in `@colyseus/core`:

**Runtime Component Map**

```mermaid
graph TB
    subgraph "Client - @colyseus/sdk"
        ColyseusSDK["ColyseusSDK (Client)"]
    end

    subgraph "Server Runtime - @colyseus/core"
        Server["Server"]

        subgraph "Connection Management"
            Transport["Transport (abstract class)"]
            Protocol["Protocol (shared-types enum)"]
        end

        subgraph "Session Management"
            matchMaker["matchMaker (singleton)"]
            Room["Room (base class)"]
        end

        subgraph "State Synchronization"
            SchemaSerializer["SchemaSerializer"]
            schema["@colyseus/schema"]
        end

        subgraph "Distributed Components"
            Presence["Presence (interface)"]
            MatchMakerDriver["MatchMakerDriver (interface)"]
        end
    end

    ColyseusSDK -->|"HTTP /matchmake/* + WS upgrade"| Transport
    Transport -->|"Protocol messages"| matchMaker
    matchMaker -->|"creates / assigns"| Room
    Room -->|"encodes via"| SchemaSerializer
    SchemaSerializer -->|"uses"| schema
    Room -->|"state patches"| Transport
    Transport -->|"binary frames"| ColyseusSDK

    matchMaker -->|"room metadata"| MatchMakerDriver
    matchMaker -->|"pub/sub events"| Presence
    Server -->|"initializes"| Transport
    Server -->|"initializes"| matchMaker
    Server -->|"configures"| Presence
    Server -->|"configures"| MatchMakerDriver
```

**Architecture Layers:**

| Layer | Classes / Interfaces | Purpose |
|-------|---------------------|---------|
| **Connection** | `Transport`, `Protocol` | Handle WebSocket connections and binary message encoding |
| **Session** | `matchMaker` (singleton), `Room` | Match clients to rooms and manage game sessions |
| **State** | `SchemaSerializer`, `@colyseus/schema` | Synchronize game state with delta compression |
| **Distribution** | `Presence`, `MatchMakerDriver` | Enable multi-process scaling and coordination |

Sources: [README.md:34-40](), [bundles/colyseus/package.json:42-51]()

## Core Components

### Server

The `Server` class is the main orchestrator that initializes and coordinates all subsystems. It manages the lifecycle of the application, attaches transport layers, and configures distributed components.

**Key Responsibilities:**
- Initialize `Transport` for handling client connections
- Configure `MatchMaker` with room definitions
- Set up `Presence` for inter-process communication
- Attach `Driver` for room metadata persistence

For detailed information, see [Server Architecture](#2).

### Room

`Room` is the fundamental abstraction for a multiplayer game session. Each room instance maintains independent state, handles client messages, and manages the lifecycle of a single game match.

**Key Methods:**
- `onCreate(options)`: Initialize room state
- `onAuth(client, options)`: Authenticate joining clients
- `onJoin(client, options)`: Handle client join
- `onMessage(type, callback)`: Register message handlers
- `onLeave(client, consented)`: Handle client disconnect
- `onDispose()`: Clean up resources

For detailed information, see [Room System](#3).

### MatchMaker

The `MatchMaker` subsystem handles room discovery, creation, and client assignment. It exposes HTTP endpoints for matchmaking and coordinates room availability across processes.

**Matchmaking Methods:**
- `joinOrCreate(roomName, options)`: Join existing or create new room
- `create(roomName, options)`: Force creation of new room
- `join(roomName, options)`: Join existing room only
- `joinById(roomId, options)`: Join specific room by ID
- `reconnect(roomId, sessionId)`: Reconnect to previous session

For detailed information, see [MatchMaker System](#4).

### Transport

The `Transport` interface abstracts network communication. Multiple implementations support different WebSocket libraries and runtime environments.

**Available Transports:**
- `@colyseus/ws-transport`: Uses `ws` library (default)
- `@colyseus/uwebsockets-transport`: High-performance µWebSockets.js
- `@colyseus/tcp-transport`: Raw TCP sockets
- `@colyseus/h3-transport`: H3 server integration
- `@colyseus/bun-websockets`: Bun runtime

For detailed information, see [Transport Layer](#2.2).

### State Synchronization

State synchronization uses `@colyseus/schema` to define synchronizable data structures. The `Serializer` encodes state changes into binary deltas every `patchRate` milliseconds (default 50ms).

**Key Features:**
- Change tracking on schema properties
- Binary delta encoding
- Per-client state filtering with `@view()` decorator
- View-based caching for optimization

For detailed information, see [State Synchronization](#5).

### Presence and Driver

`Presence` and `Driver` enable horizontal scaling by coordinating multiple server processes.

**Presence:** Handles inter-process communication via pub/sub
- `LocalPresence`: Single-process (development)
- `RedisPresence`: Multi-process via Redis pub/sub (`@colyseus/redis-presence`)

**Driver (`MatchMakerDriver` interface):** Persists room metadata for cross-process matchmaking
- `LocalDriver`: In-memory storage (development)
- `RedisDriver`: Redis-backed persistence (`@colyseus/redis-driver`)
- `MongooseDriver`: MongoDB persistence (`@colyseus/mongoose-driver`)
- `DrizzleDriver`: PostgreSQL-backed persistence (`@colyseus/drizzle-driver`)

For detailed information, see [Distributed Architecture](#6).

Sources: [pnpm-lock.yaml:273-358]()

## Monorepo Package Organization

Colyseus uses Lerna and pnpm to manage a monorepo containing multiple interdependent packages under the `packages/` and `bundles/` directories.

**Monorepo Package Dependency Graph**

```mermaid
graph TB
    subgraph "Core - packages/core, packages/shared-types"
        core["@colyseus/core"]
        schema["@colyseus/schema"]
        sharedtypes["@colyseus/shared-types"]
    end

    subgraph "Transport - packages/transport/*"
        ws["@colyseus/ws-transport"]
        uws["@colyseus/uwebsockets-transport"]
        tcp["@colyseus/tcp-transport"]
        h3["@colyseus/h3-transport"]
        bun["@colyseus/bun-websockets"]
    end

    subgraph "Infrastructure - packages/drivers/* and packages/presence/*"
        redisdriver["@colyseus/redis-driver"]
        redispresence["@colyseus/redis-presence"]
        mongoose["@colyseus/mongoose-driver"]
        drizzle["@colyseus/drizzle-driver"]
    end

    subgraph "Serialization - packages/serializer/*"
        fossil["@colyseus/fossil-delta-serializer"]
        legacy["@colyseus/legacy-schema-serializer"]
    end

    subgraph "Auth - packages/auth"
        auth["@colyseus/auth"]
    end

    subgraph "Dev Tools - packages/*"
        tools["@colyseus/tools"]
        loadtest["@colyseus/loadtest"]
        testing["@colyseus/testing"]
        monitor["@colyseus/monitor"]
        playground["@colyseus/playground"]
    end

    subgraph "Client - packages/sdk"
        sdk["@colyseus/sdk"]
    end

    subgraph "Bundle - bundles/colyseus"
        bundle["colyseus"]
    end

    ws --> core
    uws --> core
    tcp --> core
    h3 --> core
    bun --> core

    redisdriver --> core
    redispresence --> core
    mongoose --> core
    drizzle --> core

    fossil --> core
    legacy --> core

    auth --> core
    monitor --> core
    playground --> core
    tools --> core
    testing --> core

    core --> schema
    core --> sharedtypes
    sdk --> sharedtypes

    bundle --> core
    bundle --> auth
    bundle --> redisdriver
    bundle --> redispresence
    bundle --> ws
    bundle --> tools
    bundle --> monitor
    bundle --> playground
```

**Package Categories:**

| Category | Packages | Purpose |
|----------|----------|---------|
| **Core** | `@colyseus/core`, `@colyseus/schema`, `@colyseus/shared-types` | Fundamental abstractions, state structures, and shared protocol types |
| **Transport** | `@colyseus/ws-transport`, `@colyseus/uwebsockets-transport`, `@colyseus/tcp-transport`, `@colyseus/h3-transport`, `@colyseus/bun-websockets` | WebSocket and network protocol implementations |
| **Infrastructure** | `@colyseus/redis-driver`, `@colyseus/redis-presence`, `@colyseus/mongoose-driver`, `@colyseus/drizzle-driver` | Distributed state persistence and inter-process pub/sub |
| **Serialization** | `@colyseus/fossil-delta-serializer`, `@colyseus/legacy-schema-serializer` | Alternative state encoding strategies |
| **Auth** | `@colyseus/auth` | JWT, OAuth, email/password authentication |
| **Dev Tools** | `@colyseus/tools`, `@colyseus/loadtest`, `@colyseus/testing`, `@colyseus/monitor`, `@colyseus/playground` | Server setup helpers, load testing, unit testing, monitoring UI, and dev playground |
| **Client SDK** | `@colyseus/sdk` | JavaScript/TypeScript client library for browsers and Node.js |
| **Bundle** | `colyseus` | Batteries-included package: core + auth + redis + ws-transport + monitor + playground |

For detailed package information, see [Monorepo Structure](#1.1) and [Package Reference](#11).

Sources: [package.json:1-68](), [bundles/colyseus/package.json:42-74](), [pnpm-lock.yaml:99-415]()

## Client Connection Flow

The following diagram shows the typical execution flow from client connection to active gameplay:

```mermaid
sequenceDiagram
    participant C as Client
    participant T as Transport
    participant M as MatchMaker
    participant D as Driver
    participant R as Room
    participant S as Serializer
    
    Note over C,S: Phase 1: Matchmaking (HTTP)
    C->>T: POST /matchmake/joinOrCreate
    T->>M: joinOrCreate(roomName, options)
    M->>D: findOneRoomAvailable()
    
    alt Room Available
        D-->>M: Return roomId
    else No Room
        M->>R: new Room(), onCreate()
        M->>D: createRoom(metadata)
    end
    
    M->>R: _reserveSeat(sessionId)
    R-->>M: SeatReservation
    M-->>T: {roomId, sessionId, ...}
    T-->>C: Room credentials
    
    Note over C,S: Phase 2: WebSocket Connection
    C->>T: WebSocket connect
    T->>R: _onJoin(client)
    R->>R: onAuth(client, options)
    
    alt Auth Success
        R->>R: onJoin(client, options)
        R->>S: getFullState()
        S-->>R: Binary state buffer
        R->>C: ROOM_STATE message
    else Auth Failure
        R->>C: Close(4xxx)
    end
    
    Note over C,S: Phase 3: Active Session
    loop Every patchRate (50ms)
        R->>S: applyPatches()
        S->>C: ROOM_STATE_PATCH
    end
    
    loop Custom Messages
        C->>R: ROOM_DATA
        R->>R: onMessage handler
    end
    
    Note over C,S: Phase 4: Disconnection
    C->>R: Close connection
    R->>R: onLeave(client)
    
    alt autoDispose enabled
        R->>R: onDispose()
        R->>M: Remove from registry
    end
```

**Connection Phases:**

1. **Matchmaking (HTTP)**: Client requests room via HTTP, `MatchMaker` finds or creates room, reserves seat
2. **WebSocket Connection**: Client upgrades to WebSocket, authenticates via `Room.onAuth()`, receives full state
3. **Active Session**: Room broadcasts state patches via `Serializer`, handles custom messages via `Room.onMessage()`
4. **Disconnection**: `Room.onLeave()` called, room auto-disposes if empty (when configured)

**Sources:** High-level system architecture diagrams

## Development vs Production

Colyseus distinguishes between development and production environments to provide different feature sets:

**Development Mode:**
- Detected via `isDevMode()` function
- `LocalPresence` with persistence to `.devmode.json`
- Room state caching for hot-reload (`onCacheRoom()`, `onRestoreRoom()`)
- `SchemaSerializerDebug` writes detailed logs to `schema-debug.txt`
- `simulateLatency()` API for network testing
- Extensive debug logging via `debugPatch`, `debugMessage`, etc.

**Production Mode:**
- `RedisPresence` for inter-process communication
- `RedisDriver` or `MongooseDriver` for shared state
- PM2 for process management with zero-downtime updates
- NGINX for load balancing
- Metrics collection via `report-stats.js`
- System tuning via `system-boot.js`

For detailed information, see [Development and Testing](#9) and [Deployment and Operations](#8).

**Sources:** High-level system architecture diagrams

## Runtime Requirements

From the repository metadata:

- **Node.js**: >= 20.0.0
- **Package Manager**: pnpm >= 8.15.0
- **Monorepo Tool**: Lerna 7.x
- **Build Tool**: esbuild for fast compilation
- **Language**: TypeScript with strict type checking

**Sources:** [package.json:64-67]()

## Next Steps

- **[Monorepo Structure](#1.1)**: Details on package organization, build process, and workspace management
- **[Core Concepts](#1.2)**: Deep dive into fundamental abstractions (Room, Client, State, MatchMaker, Transport)
- **[Server Architecture](#2)**: Server initialization, configuration, and lifecycle management
- **[Room System](#3)**: Complete guide to Room lifecycle, client management, and message handling
- **[State Synchronization](#5)**: Schema definition, delta encoding, and view-based filtering

---

