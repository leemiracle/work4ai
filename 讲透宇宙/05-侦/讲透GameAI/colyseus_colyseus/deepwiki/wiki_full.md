# Page: Overview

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

# Page: Monorepo Structure

# Monorepo Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/package.json
- package.json
- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Room.ts
- packages/core/src/utils/Utils.ts
- packages/example/package.json
- packages/serializer/legacy-schema-serializer/package.json
- packages/testing/package.json
- pnpm-lock.yaml

</details>



## Purpose and Scope

This document explains the organization of the Colyseus codebase as a monorepo, including workspace management with pnpm, versioning with lerna, the build system, and the release process. It covers the tooling and scripts used to manage multiple interdependent packages within a single repository.

For information about individual package contents and their APIs, see [Package Reference](#10). For development workflows and testing tools, see [Development and Testing](#9).

---

## Monorepo Overview

The Colyseus codebase is structured as a monorepo containing multiple npm packages that work together to provide the complete framework. This architecture allows:

- **Shared development tooling** across all packages
- **Atomic commits** spanning multiple packages
- **Simplified dependency management** between related packages
- **Unified versioning and release process**

The monorepo is managed using **lerna** for versioning/publishing and **pnpm** for workspace management and dependency installation.

**Sources:** [package.json:1-68]()

---

## Package Manager Configuration

### pnpm Workspaces

The monorepo uses `pnpm@10.9.0` as the package manager ([package.json:6]()), which provides workspace functionality. Workspaces allow packages to reference each other as dependencies while maintaining a single `node_modules` at the root level, with symlinks to workspace packages.

Key benefits of pnpm:
- **Efficient disk space usage** through content-addressable storage
- **Fast installation** via hard links from global store
- **Strict dependency isolation** preventing phantom dependencies
- **Native workspace support** for monorepos

### Lerna Integration

Lerna (`^7.2.0`) is used for:
- **Version management** across packages
- **Publishing workflow** to npm registry
- **Running scripts** across multiple packages
- **Dependency graph** analysis

**Sources:** [package.json:6](), [package.json:40]()

---

## Package Organization

The monorepo contains packages organized into functional categories:

### Diagram: Workspace Package Dependency Graph

The diagram below maps npm package names to their directory paths and shows `workspace:^` dependency edges. `@colyseus/schema` (external) and runtime-only peer dependencies are omitted for clarity.

```mermaid
graph TB
    subgraph "packages/core"
        core["@colyseus/core"]
    end

    subgraph "Internal Support"
        shared["@colyseus/shared-types\n(packages/shared-types)"]
        bettercall["@colyseus/better-call\n(packages/better-call — git submodule)"]
        greeting["@colyseus/greeting-banner\n(packages/greeting-banner)"]
    end

    subgraph "Transport"
        ws["@colyseus/ws-transport"]
        uws["@colyseus/uwebsockets-transport"]
        bun["@colyseus/bun-websockets"]
        h3["@colyseus/h3-transport"]
    end

    subgraph "Drivers"
        redis_driver["@colyseus/redis-driver"]
        mongoose["@colyseus/mongoose-driver"]
        drizzle["@colyseus/drizzle-driver"]
    end

    subgraph "Presence"
        redis_presence["@colyseus/redis-presence"]
    end

    subgraph "Serializers"
        fossil["@colyseus/fossil-delta-serializer"]
        legacy["@colyseus/legacy-schema-serializer"]
    end

    subgraph "Utilities & Tooling"
        auth["@colyseus/auth"]
        tools["@colyseus/tools"]
        testing["@colyseus/testing"]
        monitor["@colyseus/monitor"]
        playground["@colyseus/playground"]
        sdk["@colyseus/sdk"]
        loadtest["@colyseus/loadtest"]
    end

    subgraph "bundles/colyseus"
        colyseus["colyseus (bundle)"]
    end

    core --> shared
    core --> bettercall
    core --> greeting

    ws --> core
    uws --> core
    bun --> core
    h3 --> core

    redis_driver --> core
    mongoose --> core
    drizzle --> core
    redis_presence --> core

    fossil --> core
    legacy --> core

    auth --> core
    tools --> core
    testing --> core
    monitor --> core
    playground --> core

    sdk --> shared
    sdk --> bettercall

    loadtest --> sdk

    colyseus --> core
    colyseus --> auth
    colyseus --> tools
    colyseus --> ws
    colyseus --> redis_driver
    colyseus --> redis_presence
    colyseus --> monitor
    colyseus --> playground
```

Sources: [packages/core/package.json:48-95](), [bundles/colyseus/package.json:42-51](), [pnpm-lock.yaml:99-153]()

---

### Package Directory Map

| Category | Package Name | Directory | Purpose |
|----------|-------------|-----------|---------|
| **Core** | `@colyseus/core` | `packages/core` | `Room`, `MatchMaker`, `Server`, `Transport`, `Presence`, `Driver` abstractions |
| **Core** | `@colyseus/shared-types` | `packages/shared-types` | `Protocol`, `CloseCode`, `ErrorCode` enums; message type interfaces shared between server and client SDK |
| **Core** | `@colyseus/better-call` | `packages/better-call` *(git submodule)* | HTTP routing layer used internally by core and auth |
| **Core** | `@colyseus/greeting-banner` | `packages/greeting-banner` | Startup ASCII banner printed on server boot |
| **Transport** | `@colyseus/ws-transport` | `packages/transport/ws-transport` | WebSocket transport via the `ws` library |
| **Transport** | `@colyseus/uwebsockets-transport` | `packages/transport/uwebsockets-transport` | High-performance transport via `uWebSockets.js` |
| **Transport** | `@colyseus/bun-websockets` | `packages/transport/bun-websockets` | WebSocket transport for the Bun runtime |
| **Transport** | `@colyseus/h3-transport` | `packages/transport/h3-transport` | WebTransport / HTTP3 transport via the `h3` framework |
| **Drivers** | `@colyseus/redis-driver` | `packages/drivers/redis-driver` | `MatchMakerDriver` backed by Redis (`ioredis`) |
| **Drivers** | `@colyseus/mongoose-driver` | `packages/drivers/mongoose-driver` | `MatchMakerDriver` backed by MongoDB (`mongoose`) |
| **Drivers** | `@colyseus/drizzle-driver` | `packages/drivers/drizzle-driver` | `MatchMakerDriver` backed by PostgreSQL (`drizzle-orm`) |
| **Presence** | `@colyseus/redis-presence` | `packages/presence/redis-presence` | `Presence` interface backed by Redis pub/sub |
| **Serializers** | `@colyseus/fossil-delta-serializer` | `packages/serializer/fossil-delta-serializer` | Delta-compressed state using fossil-delta + msgpackr |
| **Serializers** | `@colyseus/legacy-schema-serializer` | `packages/serializer/legacy-schema-serializer` | Schema serializer compatibility shim |
| **Utilities** | `@colyseus/auth` | `packages/auth` | JWT, OAuth, email/password authentication |
| **Utilities** | `@colyseus/tools` | `packages/tools` | `listen()` helper, PM2 integration, environment loading |
| **Utilities** | `@colyseus/testing` | `packages/testing` | Test helpers: `WebSocketClient` mock, `createDummyClient()` |
| **Utilities** | `@colyseus/monitor` | `packages/monitor` | Web dashboard for real-time server statistics |
| **Utilities** | `@colyseus/playground` | `packages/playground` | Web UI for inspecting rooms and connections during development |
| **Client** | `@colyseus/sdk` | `packages/sdk` | JavaScript/TypeScript client library |
| **Client** | `@colyseus/loadtest` | `packages/loadtest` | CLI load-testing tool using `@colyseus/sdk` |
| **Bundle** | `colyseus` | `bundles/colyseus` | Aggregates core, auth, tools, ws-transport, redis-driver, redis-presence, monitor, playground |

> **Note:** `@colyseus/schema` is **not** part of this monorepo. It is an external dependency published from the separate [`colyseus/schema`](https://github.com/colyseus/schema) repository.

Sources: [packages/core/package.json:1-96](), [bundles/colyseus/package.json:1-75](), [packages/testing/package.json:1-61](), [pnpm-lock.yaml:99-153]()

---

## Build System

### TypeScript Compilation

The monorepo uses TypeScript (`^5.5.3`) for all packages, with compilation handled by a custom build script.

Key TypeScript configurations:
- **Target:** ES2020+
- **Module system:** ESM (ECMAScript Modules)
- **Type definitions:** Generated `.d.ts` files for each package
- **Source maps:** Enabled for debugging

**Sources:** [package.json:48]()

### Build Tooling

The build system uses multiple tools:

| Tool | Version | Purpose |
|------|---------|---------|
| `esbuild` | `^0.23.0` | Fast TypeScript/JavaScript bundling |
| `tsx` | `^4.1.2` | TypeScript execution without pre-compilation |
| `typescript` | `^5.5.3` | Type checking and declaration generation |

**Sources:** [package.json:35](), [package.json:47-48]()

### Build Scripts

The root `package.json` defines several build-related scripts:

```json
"scripts": {
  "build": "tsx build.ts",
  "clean": "lerna clean",
  "watch": "node compile-packages.mjs --watch"
}
```

- **`build`**: Executes `build.ts` using tsx to compile all packages
- **`clean`**: Removes `node_modules` from all packages via lerna
- **`watch`**: Runs continuous compilation via `compile-packages.mjs` for development

**Sources:** [package.json:8](), [package.json:9](), [package.json:14]()

### Diagram: Build Pipeline

```mermaid
flowchart LR
    subgraph "Source"
        ts["*.ts source files\n(packages/*/src/)"]
        submodule["packages/better-call\n(git submodule)"]
    end

    subgraph "build.ts via tsx"
        esbuild["esbuild\nbundler"]
    end

    subgraph "Per-package Output"
        mjs["build/index.mjs\n(ESM)"]
        cjs["build/index.cjs\n(CJS)"]
        dts["build/index.d.ts\n(types)"]
    end

    subgraph "Separate Builds"
        sdk_build["@colyseus/sdk\n(rollup)"]
        ui_build["@colyseus/playground\n@colyseus/monitor\n(vite)"]
    end

    publish["npm registry\n(lerna publish from-package)"]

    submodule --> esbuild
    ts --> esbuild
    esbuild --> mjs
    esbuild --> cjs
    esbuild --> dts

    mjs --> sdk_build
    sdk_build --> ui_build

    mjs --> publish
    cjs --> publish
    dts --> publish
    sdk_build --> publish
    ui_build --> publish
```

Sources: [package.json:7-18]()

---

## Release Process

### Publishing Workflow

The monorepo supports two publishing workflows:

#### Stable Release
```bash
pnpm run publish-from-package-stable
```

This command:
1. Runs `pnpm run build` to compile all packages
2. Executes `lerna publish from-package` to publish packages to npm with default `latest` tag

#### Preview Release
```bash
pnpm run publish-from-package-preview
```

This command:
1. Runs `pnpm run build` to compile all packages
2. Executes `lerna publish from-package --dist-tag preview` to publish with `preview` tag

**Sources:** [package.json:15-16]()

### Version Management

Lerna manages versioning across packages. When publishing:
- Lerna detects which packages have changed since the last release
- It automatically updates version numbers in `package.json` files
- It updates cross-package dependencies to match new versions
- It creates git tags for releases

### Diagram: Release Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Script as npm script
    participant Build as build.ts
    participant Lerna as lerna publish
    participant NPM as npm registry
    
    Dev->>Script: pnpm run publish-from-package-stable
    Script->>Build: tsx build.ts
    Build->>Build: Compile all packages
    Build-->>Script: Build complete
    Script->>Lerna: lerna publish from-package
    Lerna->>Lerna: Detect changed packages
    Lerna->>Lerna: Update versions
    Lerna->>NPM: Publish @colyseus/core
    Lerna->>NPM: Publish @colyseus/schema
    Lerna->>NPM: Publish transport packages
    Lerna->>NPM: Publish other packages
    NPM-->>Dev: Published successfully
```

**Sources:** [package.json:15-16]()

---

## Testing Infrastructure

### Test Execution

Tests are executed across all packages using lerna:

```bash
pnpm run test
```

This runs `lerna run test --stream`, which:
- Executes the `test` script in each package's `package.json`
- Streams output from all packages simultaneously
- Fails if any package's tests fail

**Sources:** [package.json:10]()

### Testing Tools

The monorepo provides several testing-related dependencies:

| Tool | Purpose |
|------|---------|
| `mocha` | Test framework |
| `sinon` | Test doubles (stubs, spies, mocks) |
| `c8` | Code coverage reporting |
| `@colyseus/testing` | Colyseus-specific test utilities (`WebSocketClient` mock, `createDummyClient()`) |
| `@colyseus/sdk` | Client SDK used for integration tests in `bundles/colyseus` |
| `httpie` | HTTP client for testing REST endpoints |

Sources: [package.json:22-51](), [packages/testing/package.json:42-57]()

---

## Development Workflow

### Running Examples

The monorepo includes an example package for testing:

```bash
pnpm run example
```

This executes `lerna run start --scope @colyseus/example --stream`, starting the example server in watch mode.

**Sources:** [package.json:11]()

### Watch Mode

For active development, the watch script enables continuous compilation:

```bash
pnpm run watch
```

This runs `compile-packages.mjs --watch`, which monitors source files and recompiles on changes.

**Sources:** [package.json:14]()

### Dependency Graph Visualization

To understand package relationships:

```bash
pnpm run graph
```

This executes `lerna list --graph`, outputting a visual representation of package dependencies.

**Sources:** [package.json:13]()

---

## Node.js and pnpm Requirements

The monorepo enforces minimum versions for runtime and tooling:

| Scope | Tool | Minimum Version | Notes |
|-------|------|----------------|-------|
| Root | Node.js | `>=20.0.0` | Required by root `package.json` `engines` field |
| Root | pnpm | `>=8.15.0` | Required by root `package.json` `engines` field |
| Most packages | Node.js | `>= 22.x` | Individual packages (e.g. `@colyseus/core`, `@colyseus/testing`) enforce `>= 22.x` in their own `engines` field |

These requirements are enforced via the `engines` field, causing installation failures if versions don't match.

Sources: [package.json:67-70](), [packages/core/package.json:44-46](), [packages/testing/package.json:39-41]()

---

## devDependencies Overview

The root `package.json` contains shared devDependencies available to all packages during development and CI.

### Type Definitions
- `@types/debug`, `@types/express`, `@types/fossil-delta`, `@types/ioredis`, `@types/koa`, `@types/mocha`, `@types/node`, `@types/sinon`

### Build Tools
- `esbuild`, `tsx`, `typescript`, `rimraf`, `fast-glob`, `minimist`

### Testing Tools
- `mocha`, `c8`, `sinon`, `ts-jest`, `assert`, `benchmark`

### Lerna Integration
- `@lerna/filter-packages`, `@lerna/project`, `lerna`

### Runtime Dependencies for Testing
- `express`, `koa`, `httpie`, `cors`
- `@colyseus/schema` — the external schema library used in tests and examples

### Miscellaneous
- `all-contributors-cli` for contributor management

Sources: [package.json:22-51]()

---

## Git Submodule: `@colyseus/better-call`

The `packages/better-call` directory is a **git submodule** pointing to the `better-call` HTTP routing library adapted for Colyseus. It must be initialized before the rest of the repo can be built.

The `preinstall` and `postinstall` hooks in the root `package.json` handle this automatically:

```
"preinstall": "git submodule update --init --recursive",
"postinstall": "pnpm --filter @better-auth/root run build"
```

After running `pnpm install`, `@colyseus/better-call` is available as a workspace package under `packages/better-call/packages/better-call` and is referenced using `workspace:^` in both `@colyseus/core` and `@colyseus/sdk`.

Sources: [package.json:19-20](), [packages/core/package.json:49-50](), [pnpm-lock.yaml:273-331]()

---

## Package Manager Configuration Details

The `packageManager` field specifies the exact pnpm version:

```json
"packageManager": "pnpm@10.9.0"
```

This enables:
- **Corepack** to automatically install the correct pnpm version
- **Consistent behavior** across development environments
- **Lock file compatibility** across the team

**Sources:** [package.json:6]()

---

## Module System

The monorepo uses ESM (ECMAScript Modules):

```json
"type": "module"
```

This means:
- `.js` files are treated as ES modules by default
- `import`/`export` syntax is used throughout
- `require()` is not available without special handling
- File extensions are required in relative imports

**Sources:** [package.json:5]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .all-contributorsrc
- .github/FUNDING.yml
- README.md
- bundles/colyseus/test/Integration.test.ts
- bundles/colyseus/test/Room.test.ts
- bundles/colyseus/test/RoomIntegration.test.ts
- bundles/colyseus/test/Server.test.ts
- bundles/colyseus/test/Stats.test.ts
- media/header.png
- media/logo.svg
- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Protocol.ts
- packages/core/src/Room.ts
- packages/core/src/utils/Utils.ts

</details>



This page defines the six fundamental abstractions in Colyseus: `Server`, `Room`, `matchMaker`, `Transport`, `Presence`, and `Driver` (`MatchMakerDriver`). Each is a distinct class or interface that appears throughout `@colyseus/core`. Understanding how they relate conceptually is the foundation for reading any part of the codebase. For implementation details, see the child pages for each abstraction.

## Framework Overview

Colyseus uses an authoritative server model. Game state lives on the server inside `Room` instances, and mutations are delta-encoded and pushed to connected clients automatically. The `Server` class composes `Transport`, `Presence`, and `MatchMakerDriver` at startup, then delegates all matchmaking logic to the `matchMaker` singleton.

**Component relationships in `@colyseus/core`**

```mermaid
graph TD
    subgraph "Client Layer"
        SDKClient["@colyseus/sdk Client"]
    end

    subgraph "Server Process"
        Server["Server"]
        Transport["Transport (abstract)"]
        matchMaker["matchMaker (singleton)"]
        Room["Room (class)"]
    end

    subgraph "Backing Services"
        Presence["Presence (interface)"]
        Driver["MatchMakerDriver (interface)"]
    end

    SDKClient -->|"WebSocket"| Transport
    Server -->|"composes"| Transport
    Server -->|"setup(presence, driver)"| matchMaker
    Transport -->|"POST /matchmake/*"| matchMaker
    Transport -->|"WS frames"| Room
    matchMaker -->|"creates and tracks"| Room
    matchMaker -->|"query / persist IRoomCache"| Driver
    matchMaker -->|"pub/sub IPC"| Presence
    Room -->|"scoped pub/sub"| Presence
```

Sources: [README.md:24-41](), [packages/core/src/Room.ts:121-236](), [packages/core/src/MatchMaker.ts:30-53]()

## Server

The `Server` class is the top-level entry point for a Colyseus process. It composes `Transport`, `Presence`, and `MatchMakerDriver` and wires them into the `matchMaker` singleton.

| Responsibility | Method / Property |
|---|---|
| Register room types | `server.define(name, RoomClass, options)` |
| Start listening | `server.listen(port)` |
| Graceful shutdown | `server.gracefullyShutdown()` |
| Development latency simulation | `server.simulateLatency(ms)` |
| Access the transport | `server.transport` |

`server.define()` is a thin wrapper around `matchMaker.defineRoomType()`. The `presence` and `driver` options passed to `Server` are forwarded to `matchMaker.setup()` during `listen()`.

Sources: [bundles/colyseus/test/Integration.test.ts:41-57](), [bundles/colyseus/test/Server.test.ts:13-34]()

---

## Rooms: Game Sessions

The `Room` class is the core building block in Colyseus. Each room represents a game session that clients can join. Rooms manage the game state, handle client connections, and process messages between clients and the server.

### Key Features of Rooms:

- **State Management**: Rooms maintain and synchronize the game state to all connected clients
- **Client Handling**: Rooms keep track of connected clients and handle joining/leaving
- **Message Exchange**: Rooms process messages between clients and the server
- **Lifecycle Hooks**: Rooms provide hooks for different stages (creation, join, leave, dispose)

**`Room` class API surface**

```mermaid
classDiagram
    class Room {
        +roomId: string
        +roomName: string
        +state: T
        +clients: ClientArray
        +presence: Presence
        +clock: ClockTimer
        +maxClients: number
        +patchRate: number
        +autoDispose: boolean
        +seatReservationTimeout: number
        +onCreate(options)
        +onAuth(client, options, context)
        +onJoin(client, options)
        +onLeave(client, code)
        +onDispose()
        +onMessage(type, callback)
        +broadcast(type, message, options)
        +lock()
        +unlock()
        +disconnect(closeCode)
        +allowReconnection(client, seconds)
        +setSimulationInterval(callback, delay)
        +setMatchmaking(updates)
    }
    class Client {
        +sessionId: string
        +auth: any
        +userData: any
        +reconnectionToken: string
        +send(type, message)
        +sendBytes(type, bytes)
        +leave(code)
        +error(code, message)
    }
    Room "1" --> "*" Client : "clients: ClientArray"
```

Sources: [packages/core/src/Room.ts:121-246](), [packages/core/src/Room.ts:459-509]()

### Room Lifecycle

A room goes through several lifecycle phases, each with corresponding hook methods that you can implement in your custom room classes:

**`RoomInternalState` lifecycle**

```mermaid
stateDiagram-v2
    direction LR
    [*] --> CREATING : "new Room() + __init()"
    CREATING --> CREATED : "onCreate() resolves"
    state CREATED {
        [*] --> Idle
        Idle --> Joining : "onAuth() then onJoin()"
        Joining --> Idle : "client added to clients[]"
        Idle --> Leaving : "onLeave()"
        Leaving --> Idle : "client removed"
    }
    CREATED --> DISPOSING : "disconnect() or last client + autoDispose"
    DISPOSING --> [*] : "onDispose() resolves"
```

`RoomInternalState` constants (`CREATING = 0`, `CREATED = 1`, `DISPOSING = 2`) are used internally to guard property mutations (e.g., `roomId` can only be set during `CREATING`).

Sources: [packages/core/src/Room.ts:94-99](), [packages/core/src/Room.ts:290-295](), [bundles/colyseus/test/Integration.test.ts:72-401]()

## MatchMaker: Room Management

The MatchMaker is responsible for creating rooms, connecting clients to rooms, and managing the discovery of available rooms. It acts as the entry point for clients looking to join game sessions.

### Key Features of MatchMaker:

- **Room Definition**: Register room types for different game modes or areas
- **Room Creation**: Create new room instances when needed
- **Client Joining**: Connect clients to appropriate rooms
- **Room Selection**: Find available rooms based on filters and sorting criteria

```mermaid
sequenceDiagram
    participant Client
    participant MatchMaker
    participant Driver
    participant Room
    
    Client->>MatchMaker: joinOrCreate("game")
    MatchMaker->>Driver: findOne({name:"game"})
    alt Room Found
        Driver-->>MatchMaker: Room metadata
        MatchMaker->>Room: reserveSeat(sessionId)
        Room-->>MatchMaker: true
    else No Room Available
        MatchMaker->>MatchMaker: createRoom("game")
        MatchMaker->>Room: new Room()
        Room->>Room: onCreate(options)
        Room-->>MatchMaker: Room created
        MatchMaker->>Room: reserveSeat(sessionId)
        Room-->>MatchMaker: true
    end
    MatchMaker-->>Client: SeatReservation
    Client->>Room: join(sessionId)
    Room->>Room: onJoin(client)
```

Sources: [packages/core/src/MatchMaker.ts:171-209](). [packages/core/src/MatchMaker.ts:310-328](), [packages/core/src/MatchMaker.ts:432-506]()

## State Synchronization

One of Colyseus' most powerful features is its automatic state synchronization. The framework automatically detects changes to your game state and sends only the modified data to clients, minimizing bandwidth usage.

### Schema-Based State Definition

Colyseus uses the `@colyseus/schema` package to define state structures that can be automatically synchronized. A schema defines the structure and types of your state, ensuring type safety and enabling efficient serialization.

```mermaid
graph TD
    subgraph "Server"
        ServerState["Room.state"]
        SchemaSerializer["SchemaSerializer"]
    end
    
    subgraph "Network"
        FullState["ROOM_STATE (First sync)"]
        Patches["ROOM_STATE_PATCH (Delta updates)"]
    end
    
    subgraph "Client"
        ClientState["client.state"]
    end
    
    ServerState -->|"Changes"| SchemaSerializer
    SchemaSerializer -->|"Initial state"| FullState
    SchemaSerializer -->|"Delta encoding"| Patches
    
    FullState -->|"Apply"| ClientState
    Patches -->|"Apply"| ClientState
```

Sources: [packages/core/src/Room.ts:110-113](). [packages/core/src/Room.ts:201-214](), [packages/core/src/serializer/SchemaSerializer.ts]()

### State Change Detection

The `@colyseus/schema` encoder automatically detects mutations on the state object and generates efficient binary patches. On each patch cycle (controlled by `patchRate`, default 50 ms / 20 fps), the `Room` calls `broadcastPatch()`, which invokes `SchemaSerializer.applyPatches()` to send only the changed fields to each connected client.

Setting `room.state` to a `@colyseus/schema` instance automatically selects `SchemaSerializer`. Setting `patchRate = null` disables automatic patching; the game loop can call `broadcastPatch()` manually.

Sources: [packages/core/src/Room.ts:200-210](), [packages/core/src/Room.ts:920-941](), [packages/core/src/Room.ts:37-38]()

## Presence and Driver Systems

Colyseus uses two key systems to enable scaling across multiple processes and servers:

### Presence System

The Presence interface provides pub/sub functionality and shared data storage for communication between different server processes. This allows Colyseus to scale horizontally across multiple processes.

```mermaid
graph TD
    subgraph "Process 1"
        Room1["Room Instance"]
        Room2["Room Instance"]
    end
    
    subgraph "Process 2"
        Room3["Room Instance"]
        Room4["Room Instance"]
    end
    
    subgraph "Presence Layer"
        RedisPresence["Redis Presence"]
    end
    
    Room1 -->|"Subscribe/Publish"| RedisPresence
    Room2 -->|"Subscribe/Publish"| RedisPresence
    Room3 -->|"Subscribe/Publish"| RedisPresence
    Room4 -->|"Subscribe/Publish"| RedisPresence
```

Sources: [packages/core/src/Room.ts:118](). [packages/core/src/presence/Presence.js]()

### Driver System

The Driver interface handles persisting and querying room metadata, enabling clients to discover available rooms across all server processes.

```mermaid
graph TD
    subgraph "MatchMaker"
        Query["matchMaker.query()"]
        Create["matchMaker.create()"]
        Join["matchMaker.join()"]
    end
    
    subgraph "Driver Interface"
        FindOne["driver.findOne()"]
        CreateInstance["driver.createInstance()"]
        Save["room.listing.save()"]
    end
    
    subgraph "Driver Implementations"
        RedisDriver["Redis Driver"]
        MongooseDriver["MongoDB Driver"]
        LocalDriver["Local Driver"]
    end
    
    Query --> FindOne
    Join --> FindOne
    Create --> CreateInstance
    
    FindOne --> RedisDriver
    FindOne --> MongooseDriver
    FindOne --> LocalDriver
    
    CreateInstance --> RedisDriver
    CreateInstance --> MongooseDriver
    CreateInstance --> LocalDriver
    
    Save --> RedisDriver
    Save --> MongooseDriver
    Save --> LocalDriver
```

Sources: [packages/core/src/MatchMaker.ts:97-101](). [packages/core/src/matchmaker/driver/api.js]()

## Transport Layer and Protocol

The Transport layer manages the WebSocket connections between clients and the server. Colyseus abstracts the transport implementation, allowing you to use different WebSocket libraries.

### Transport Interface

```mermaid
graph TD
    subgraph "Client Applications"
        GameClient["Game Client"]
        WebClient["Web Client"]
        MobileClient["Mobile Client"]
    end
    
    subgraph "Transport Layer"
        TransportInterface["Transport Interface"]
        subgraph "Implementations"
            WSTransport["WebSocket Transport"]
            UWSTransport["µWebSockets Transport"]
            H3Transport["HTTP/3 Transport"]
            BunTransport["Bun WebSockets"]
        end
    end
    
    subgraph "Colyseus Core"
        RoomInstance["Room Instance"]
        MatchMakerInstance["MatchMaker"]
    end
    
    GameClient -->|"WebSocket"| TransportInterface
    WebClient -->|"WebSocket"| TransportInterface
    MobileClient -->|"WebSocket"| TransportInterface
    
    TransportInterface --> WSTransport
    TransportInterface --> UWSTransport
    TransportInterface --> H3Transport
    TransportInterface --> BunTransport
    
    TransportInterface -->|"Route to"| MatchMakerInstance
    TransportInterface -->|"Messages"| RoomInstance
```

Sources: [packages/core/src/Transport.ts]()

### Protocol

The wire protocol is defined in the `Protocol` enum from `@colyseus/shared-types`. `packages/core/src/Protocol.ts` provides the `getMessageBytes` helper that serializes each message type into its binary frame.

| `Protocol` Member | Purpose |
|---|---|
| `JOIN_ROOM` | Server → Client: join acknowledgment, includes reconnection token and serializer handshake |
| `ERROR` | Server → Client: error code + message |
| `LEAVE_ROOM` | Client → Server: intentional leave |
| `ROOM_DATA` | Bidirectional: custom typed messages |
| `ROOM_STATE` | Server → Client: full state (initial sync) |
| `ROOM_STATE_PATCH` | Server → Client: delta patch |
| `PING` | Server → Client: keepalive |

Sources: [packages/core/src/Protocol.ts:1-112]()

## Putting It All Together

The following sequence diagram illustrates how these components work together in a typical client-server interaction:

```mermaid
sequenceDiagram
    participant Client
    participant MatchMaker
    participant Room
    participant Schema
    
    Client->>MatchMaker: joinOrCreate("game")
    MatchMaker->>Room: createRoom("game")
    Room->>Room: onCreate(options)
    MatchMaker->>Room: reserveSeat(sessionId)
    MatchMaker-->>Client: seat reservation
    
    Client->>Room: join(sessionId)
    Room->>Room: onJoin(client)
    Room->>Schema: getFullState()
    Schema-->>Client: ROOM_STATE (full state)
    
    Note over Client,Room: Gameplay begins
    
    Client->>Room: send("move", {x: 10, y: 20})
    Room->>Room: onMessage("move", handler)
    Room->>Room: update state
    
    Room->>Schema: generatePatch()
    Schema-->>Client: ROOM_STATE_PATCH (delta update)
    
    Client->>Room: leave()
    Room->>Room: onLeave(client)
    
    Note over Room: Last client leaves
    Room->>Room: onDispose()
    Room->>MatchMaker: dispose room
```

Sources: [packages/core/src/Room.ts:697-842](). [packages/core/src/Room.ts:584-629](), [bundles/colyseus/test/Integration.test.ts:72-401]()

## Summary

Understanding these core concepts provides a solid foundation for working with Colyseus:

1. **Rooms** are game sessions that manage state and client connections
2. **MatchMaker** handles room creation and client joining
3. **State Synchronization** automatically sends state changes to clients
4. **Presence and Driver** enable scaling across multiple processes
5. **Transport and Protocol** handle client-server communication

With these concepts in mind, you can start building multiplayer games with Colyseus by defining your room types, state schemas, and game logic.

Sources: [README.md:34-41]()

---

# Page: Server Architecture

# Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- package.json
- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Room.ts
- packages/core/src/Server.ts
- packages/core/src/Transport.ts
- packages/core/src/index.ts
- packages/core/src/matchmaker/controller.ts
- packages/core/src/router/index.ts
- packages/core/src/utils/Utils.ts
- packages/example/src/defineServer.ts

</details>



This page describes how all server-side components in Colyseus are composed and initialized. It covers the `Server` class as the top-level orchestrator, how `Transport`, `MatchMaker`, `Presence`, and `Driver` are wired together, and the full startup sequence from instantiation to accepting connections.

- For detail on `ServerOptions` and configuration, see [Server Initialization and Configuration](#2.1).
- For detail on the `Transport` abstraction and its implementations, see [Transport Layer](#2.2).
- For the `MatchMaker` subsystem, see [MatchMaker System](#4).
- For `Presence` and `Driver` implementations, see [Distributed Architecture](#6).

---

## Component Overview

Colyseus's server side is composed of five core abstractions that collaborate to accept WebSocket connections, route clients to rooms, and synchronize state.

| Abstraction | Primary Class / Module | Default Implementation | Provided By |
|---|---|---|---|
| Server | `Server` | — | `@colyseus/core` |
| Transport | `Transport` (abstract) | `WebSocketTransport` | `@colyseus/ws-transport` |
| MatchMaker | `matchMaker` (module) | — | `@colyseus/core` |
| Presence | `Presence` (interface) | `LocalPresence` | `@colyseus/core` |
| Driver | `MatchMakerDriver` (interface) | `LocalDriver` | `@colyseus/core` |

**Component Composition Diagram**

```mermaid
graph TD
  S["Server\n(Server.ts)"]
  T["Transport\n(Transport.ts, abstract)"]
  MM["matchMaker module\n(MatchMaker.ts)"]
  P["Presence\n(presence/Presence.ts)"]
  D["MatchMakerDriver\n(matchmaker/driver.ts)"]
  R["Router\n(router/index.ts)"]
  RH["RegisteredHandler\n(matchmaker/RegisteredHandler.ts)"]
  Room["Room instances\n(Room.ts)"]

  S -->|"owns"| T
  S -->|"calls setup()"| MM
  MM -->|"uses"| P
  MM -->|"uses"| D
  MM -->|"manages"| RH
  MM -->|"creates/tracks"| Room
  S -->|"binds"| R
  R -->|"bound to"| T
```

Sources: [packages/core/src/Server.ts:80-130](), [packages/core/src/MatchMaker.ts:39-53](), [packages/core/src/Transport.ts:19-41]()

---

## The `Server` Class

`Server` ([packages/core/src/Server.ts:80-365]()) is the entry point for all server-side configuration. It acts as a composition root that wires together the transport, matchmaker, presence, driver, and router.

### Key Properties

| Property | Type | Description |
|---|---|---|
| `transport` | `Transport` | Active transport layer |
| `router` | `Router` | HTTP/API route definitions |
| `options` | `ServerOptions` | Original constructor options |
| `presence` | `Presence` | Presence backend (protected) |
| `driver` | `MatchMakerDriver` | Room cache driver (protected) |

### `ServerOptions` Fields

| Option | Type | Default | Purpose |
|---|---|---|---|
| `transport` | `Transport` | `WebSocketTransport` | Override the transport layer |
| `presence` | `Presence` | `LocalPresence` | Override presence backend |
| `driver` | `MatchMakerDriver` | `LocalDriver` | Override room cache driver |
| `publicAddress` | `string` | — | Public URL reported in seat reservations |
| `gracefullyShutdown` | `boolean` | `true` | Register SIGINT/SIGTERM handlers |
| `devMode` | `boolean` | `false` | Enable hot-reload and room caching |
| `greet` | `boolean` | `true` | Print greeting banner on startup |
| `express` | `(app) => void` | — | Configure Express routes |
| `beforeListen` | `() => Promise<void>` | — | Pre-listen async hook |
| `selectProcessIdToCreateRoom` | `SelectProcessIdCallback` | load-balanced | Override process selection |
| `logger` | `any` | — | Custom logger |

Sources: [packages/core/src/Server.ts:22-69]()

### `defineServer()` Helper

`defineServer()` ([packages/core/src/Server.ts:375-392]()) is a declarative alternative to `new Server()` that accepts `rooms` and `routes` in a single options object:

```
defineServer({ presence, driver, rooms, routes, express, ... })
```

It creates a `Server` instance, assigns `routes` to `server.router`, and registers each room via `matchMaker.addRoomType()`. The example in [packages/example/src/defineServer.ts:16-48]() shows the pattern.

Sources: [packages/core/src/Server.ts:367-392](), [packages/example/src/defineServer.ts:1-51]()

---

## Startup Sequence

**Server Startup Flow**

```mermaid
sequenceDiagram
  participant App as "Application Code"
  participant S as "Server"
  participant MM as "matchMaker"
  participant T as "Transport"
  participant R as "Router / bindRouterToTransport"

  App->>S: "new Server(options) or defineServer(options)"
  S->>S: "setDevMode()"
  S->>S: "init presence (LocalPresence or custom)"
  S->>S: "init driver (LocalDriver or custom)"
  S->>S: "attach(options)"
  S->>T: "getDefaultTransport() or use options.transport"
  T-->>S: "Transport instance"
  S->>T: "getExpressApp() [if options.express provided]"
  S->>MM: "setup(presence, driver, publicAddress, selectProcessIdToCreateRoom)"
  MM->>MM: "generateId() → processId"
  MM->>MM: "driver.boot() [if driver has boot()]"
  MM-->>S: "onReady.resolve()"
  S->>S: "registerGracefulShutdown() [if gracefullyShutdown=true]"

  App->>S: "server.listen(port)"
  S->>S: "await beforeListen() [if provided]"
  S->>MM: "accept()"
  MM->>MM: "subscribeIPC(presence, processChannel)"
  MM->>MM: "healthCheckAllProcesses()"
  MM->>MM: "stats.persist()"
  MM->>MM: "reloadFromCache() [if devMode]"
  MM-->>S: "MatchMakerState.READY"
  S->>S: "greet() [if greet=true]"
  S->>T: "transport.listen(port, hostname, backlog, callback)"
  T-->>S: "(callback invoked)"
  S->>S: "setTransport(this.transport)"
  S->>S: "build/extend router"
  S->>R: "bindRouterToTransport(transport, router, useExpress)"
  R->>R: "add /__healthcheck endpoint"
  R->>R: "add / default route if missing"
  R->>T: "server.prependListener('request', corsHandler+routerHandler)"
```

Sources: [packages/core/src/Server.ts:101-234](), [packages/core/src/MatchMaker.ts:84-173](), [packages/core/src/router/index.ts:26-105]()

---

## `matchMaker` Module Internals

The `matchMaker` module ([packages/core/src/MatchMaker.ts]()) is not a class but a module with module-level state. All state is local to the module scope.

**Module-Level State Variables**

```mermaid
graph LR
  MM["matchMaker module\n(MatchMaker.ts)"]
  MM --> handlers["handlers: Record-string-RegisteredHandler\n(room type registry)"]
  MM --> rooms["rooms: Record-string-Room\n(local room instances)"]
  MM --> presence["presence: Presence"]
  MM --> driver["driver: MatchMakerDriver"]
  MM --> processId["processId: string\n(nanoid, per-process)"]
  MM --> publicAddress["publicAddress: string"]
  MM --> state["state: MatchMakerState\n(INITIALIZING|READY|SHUTTING_DOWN)"]
  MM --> selectFn["selectProcessIdToCreateRoom: SelectProcessIdCallback"]
```

Sources: [packages/core/src/MatchMaker.ts:35-52](), [packages/core/src/MatchMaker.ts:69-79]()

### `setup()` vs `accept()`

`matchMaker.setup()` and `matchMaker.accept()` are called separately because `setup()` must run before any room is defined (so it's called in the `Server` constructor), while `accept()` must run just before the transport starts listening.

| Function | When Called | What It Does |
|---|---|---|
| `setup()` | `Server` constructor | Assigns `presence`, `driver`, `processId`; calls `driver.boot()` |
| `accept()` | `server.listen()` | Subscribes to IPC, runs health checks, loads dev mode cache, sets state to `READY` |

Sources: [packages/core/src/MatchMaker.ts:84-173](), [packages/core/src/Server.ts:116-121](), [packages/core/src/Server.ts:188]()

---

## Transport Integration

The abstract `Transport` class ([packages/core/src/Transport.ts:19-41]()) defines the contract that each transport implementation must fulfill.

**Transport Abstract Interface**

```mermaid
classDiagram
  class Transport {
    +protocol: string
    +server: http.Server
    +listen(port, hostname, backlog, listeningListener) Transport
    +shutdown() void
    +simulateLatency(milliseconds) void
    +getExpressApp()* Promise~Application~
    +bindRouter(router)* void
  }
  class WebSocketTransport {
    <<ws package>>
  }
  class uWebSocketsTransport {
    <<uWebSockets.js>>
  }
  class BunWebSockets {
    <<Bun runtime>>
  }
  class H3Transport {
    <<h3 / WebTransport>>
  }
  Transport <|-- WebSocketTransport
  Transport <|-- uWebSocketsTransport
  Transport <|-- BunWebSockets
  Transport <|-- H3Transport
```

Sources: [packages/core/src/Transport.ts:19-41]()

If no `transport` option is provided, `Server.getDefaultTransport()` ([packages/core/src/Server.ts:348-358]()) dynamically imports `@colyseus/ws-transport` and instantiates `WebSocketTransport`.

---

## Router Binding

`bindRouterToTransport()` ([packages/core/src/router/index.ts:26-105]()) wires HTTP routes to the active transport after the transport starts listening. It:

1. Adds the `/__healthcheck` endpoint unconditionally.
2. Detects whether an Express app is attached to the transport or server.
3. Adds a default `GET /` route that returns the Colyseus version string if no root route exists.
4. If Express is present: removes Express from direct request listener, creates a combined handler that checks the router first and falls back to Express.
5. If Express is absent: uses `toNodeHandler(router.handler)` directly.
6. Prepends a CORS handler via `server.prependListener('request', ...)`.

The CORS headers are sourced from `controller.DEFAULT_CORS_HEADERS` and `controller.getCorsHeaders()` ([packages/core/src/matchmaker/controller.ts:13-44]()).

Sources: [packages/core/src/router/index.ts:26-105](), [packages/core/src/matchmaker/controller.ts:12-65]()

---

## Graceful Shutdown

`server.gracefullyShutdown()` ([packages/core/src/Server.ts:280-307]()) orchestrates a coordinated shutdown across all subsystems:

```mermaid
flowchart TD
  A["SIGINT / SIGTERM / uncaughtException"]
  B["onBeforeShutdownCallback()"]
  C["matchMaker.gracefullyShutdown()"]
  D["stats.excludeProcess(processId)"]
  E["lock all rooms + call onBeforeShutdown()"]
  F["wait for no-active-rooms event"]
  G["removeRoomsByProcessId(processId)"]
  H["presence.unsubscribe(processChannel)"]
  I["disconnectAll(SERVER_SHUTDOWN or MAY_TRY_RECONNECT)"]
  J["transport.shutdown()"]
  K["presence.shutdown()"]
  L["driver.shutdown()"]
  M["onShutdownCallback()"]
  N["process.exit()"]

  A --> B --> C
  C --> D --> E --> F --> G --> H --> I
  I --> J --> K --> L --> M --> N
```

Sources: [packages/core/src/Server.ts:280-307](), [packages/core/src/MatchMaker.ts:703-735](), [packages/core/src/MatchMaker.ts:659-701]()

---

## Room Definition and the `define()` API

`server.define()` ([packages/core/src/Server.ts:243-270]()) is the mechanism for registering room types with the matchmaker. It accepts either `(name, RoomClass, options)` or `(RoomClass, options)` (using the class name automatically).

Internally it delegates to `matchMaker.defineRoomType()` ([packages/core/src/MatchMaker.ts:389-409]()), which creates a `RegisteredHandler` and stores it in the module-level `handlers` map. At runtime, when a client requests a seat via any of the matchmaking endpoints (`joinOrCreate`, `join`, `create`, `joinById`), the matchmaker looks up the correct `RegisteredHandler` by name to instantiate a `Room`.

The `defineRoom()` helper ([packages/core/src/Server.ts:394-399]()) creates a `RegisteredHandler` without registering it, useful for the `defineServer()` pattern where rooms are declared inline.

Sources: [packages/core/src/Server.ts:243-270](), [packages/core/src/MatchMaker.ts:389-409](), [packages/core/src/Server.ts:394-399]()

---

## Latency Simulation

`server.simulateLatency(milliseconds)` ([packages/core/src/Server.ts:313-334]()) is a development utility. It:

- Calls `transport.simulateLatency(halfwayMS)` to add outbound delay.
- Monkey-patches `Room.prototype['_onMessage']` to add inbound delay (the other half of the round trip).
- Calling with `0` disables simulation and restores the original `_onMessage`.

Sources: [packages/core/src/Server.ts:313-334]()

---

## Relationship to Other Subsystems

```mermaid
graph LR
  Server["Server\n(Server.ts)"]
  MM["matchMaker module\n(MatchMaker.ts)"]
  Transport["Transport\n(Transport.ts)"]
  Router["Router + bindRouterToTransport\n(router/index.ts)"]
  RoomLifecycle["Room lifecycle\n(Room.ts)"]
  Presence["Presence\n(presence/)"]
  Driver["MatchMakerDriver\n(matchmaker/)"]
  Auth["@colyseus/auth"]
  Tools["@colyseus/tools\n(listen() helper)"]

  Server -->|"setup()"| MM
  Server -->|"owns"| Transport
  Server -->|"binds routes via"| Router
  MM -->|"creates/disposes"| RoomLifecycle
  MM -->|"pub/sub, IPC"| Presence
  MM -->|"query/persist rooms"| Driver
  Server -.->|"COLYSEUS_CLOUD delegates to"| Tools
  Auth -.->|"uses matchMaker.onReady"| MM
```

- For room lifecycle details see [Room System](#3) and [Room Lifecycle](#3.1).
- For multi-process scaling with Redis see [Distributed Architecture](#6).
- For the `@colyseus/tools` `listen()` entrypoint used in Colyseus Cloud see [Server Initialization with listen()](#8.1).

Sources: [packages/core/src/Server.ts:153-177](), [packages/core/src/MatchMaker.ts:67](), [packages/core/src/index.ts:1-97]()

---

# Page: Server Initialization and Configuration

# Server Initialization and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/core/src/Server.ts
- packages/core/src/Transport.ts
- packages/core/src/index.ts
- packages/core/src/matchmaker/controller.ts
- packages/core/src/router/index.ts
- packages/example/src/MyRoom.ts
- packages/example/src/app.config.ts
- packages/example/src/defineServer.ts
- packages/example/src/sdk_fullstack_types.ts
- packages/tools/package.json
- packages/tools/src/index.ts
- packages/tools/src/loadenv.ts

</details>



This page covers how the Colyseus server is instantiated, configured, and brought into a listening state. It documents the `Server` class constructor and `ServerOptions`, the `defineServer()` helper, the `listen()` function from `@colyseus/tools`, how rooms and HTTP routes are registered, and the full startup sequence from object construction to accepting connections.

For the abstract `Transport` interface and its concrete implementations, see [2.2](#2.2). For room registration details (filterBy, sortBy, enableRealtimeListing), see [4.1](#4.1). For multi-process deployment and Redis configuration, see [6.3](#6.3). For the `listen()` function's broader operational context (environment variables, PM2 integration), see [8.1](#8.1).

---

## Two Entry Points

There are two supported ways to initialize a server:

| Approach | Package | When to use |
|---|---|---|
| `new Server(options)` / `defineServer(options)` | `@colyseus/core` | Embedding Colyseus into an existing Node.js app; full manual control |
| `config(options)` + `listen()` | `@colyseus/tools` | Standard project setup; auto-selects transport, handles env, PM2, Colyseus Cloud |

Both paths converge on the same `Server` class and produce an identical running instance. `@colyseus/tools` is a higher-level wrapper that calls into `@colyseus/core`.

---

## `ServerOptions`

Defined in [packages/core/src/Server.ts:22-69]().

| Field | Type | Default | Description |
|---|---|---|---|
| `presence` | `Presence` | `LocalPresence` | Pub/sub and key-value store for cross-process coordination |
| `driver` | `MatchMakerDriver` | `LocalDriver` | Persistent room-list store used by the matchmaker |
| `transport` | `Transport` | `WebSocketTransport` | Network transport layer |
| `publicAddress` | `string` | — | Externally reachable address advertised to the matchmaker (used in multi-process setups) |
| `gracefullyShutdown` | `boolean` | `true` | Auto-register SIGTERM/SIGINT handlers that call `gracefullyShutdown()` |
| `greet` | `boolean` | `true` | Print the Colyseus ASCII banner at startup |
| `devMode` | `boolean` | `false` | Cache room state to disk between restarts (development only) |
| `logger` | any | built-in | Replace the default logger |
| `express` | `(app) => void` | — | Callback to configure Express routes. Triggers `transport.getExpressApp()` |
| `beforeListen` | `() => Promise<void>` | — | Async hook called just before the server binds to its port |
| `selectProcessIdToCreateRoom` | `SelectProcessIdCallback` | least-rooms heuristic | Override the process-selection algorithm for room creation |

---

## The `Server` Class

**File:** [packages/core/src/Server.ts:80-365]()

### Constructor

[packages/core/src/Server.ts:101-130]()

The constructor performs the following steps in order:

1. Reads `gracefullyShutdown` and `greet` from options (with defaults).
2. Calls `setDevMode(options.devMode === true)`.
3. Creates `this.presence` (`LocalPresence` if none provided).
4. Creates `this.driver` (`LocalDriver` if none provided).
5. Calls `this.attach(options)` — resolves the transport and Express app.
6. Calls `matchMaker.setup(presence, driver, publicAddress, selectProcessIdToCreateRoom)`.
7. If `gracefullyShutdown`, calls `registerGracefulShutdown(...)` to bind process signals.
8. If `options.logger` is set, calls `setLogger(options.logger)`.

### `attach(options)`

[packages/core/src/Server.ts:132-143]()

- Resolves `this.transport` — uses `options.transport` if provided, otherwise calls the protected `getDefaultTransport()`.
- If `options.express` is provided **and** the transport exposes `getExpressApp()`, immediately calls `transport.getExpressApp()` and passes the result to `options.express(app)`.
- Resolves the internal `_onTransportReady` deferred so that `listen()` can wait for the transport before proceeding.

### `define()`

[packages/core/src/Server.ts:243-270]()

Registers a room class with the matchmaker. Two call signatures are supported:

```ts
server.define("my_room", MyRoom, defaultOptions)
server.define(MyRoom, defaultOptions)  // uses class name as room identifier
```

Both delegate to `matchMaker.defineRoomType(name, roomClass, options)`, which returns a `RegisteredHandler`. The returned handler can be further configured with `.filterBy()`, `.sortBy()`, and `.enableRealtimeListing()`.

### `listen(port, hostname?, backlog?, listeningListener?)`

[packages/core/src/Server.ts:153-234]()

The full startup sequence:

**Startup Sequence Diagram — `Server.listen()`**

```mermaid
sequenceDiagram
    participant "caller" as "caller"
    participant "Server" as "Server"
    participant "matchMaker" as "matchMaker"
    participant "Transport" as "Transport"
    participant "bindRouterToTransport" as "bindRouterToTransport"

    "caller"->"Server": "listen(port)"
    "Server"->"Server": "await options.beforeListen?.()"
    "Server"->"matchMaker": "await matchMaker.accept()"
    note over "matchMaker": "Matchmaker ready (DevMode may restore rooms)"
    "Server"->"Server": "greet() if this.greet"
    "Server"->"Server": "await _onTransportReady"
    "Server"->"Transport": "setTransport(this.transport)"
    "Server"->"Transport": "transport.listen(port, hostname, backlog, cb)"
    "Transport"-->"Server": "callback(err)"
    "Server"->"Server": "resolve/build router"
    "Server"->"bindRouterToTransport": "bindRouterToTransport(transport, router, useExpress)"
    "bindRouterToTransport"-->"Server": "routes bound"
    "Server"-->"caller": "Promise<void> resolved"
```

Sources: [packages/core/src/Server.ts:153-234]()

### `gracefullyShutdown(exit?, err?)`

[packages/core/src/Server.ts:280-307]()

Initiates an ordered shutdown:

1. Calls `this.onBeforeShutdownCallback()` (custom hook, registered via `server.onBeforeShutdown(cb)`).
2. Calls `matchMaker.gracefullyShutdown()` — locks all rooms and waits for them to dispose.
3. Calls `this.transport.shutdown()`.
4. Calls `this.presence.shutdown()`.
5. Calls `await this.driver.shutdown()`.
6. Calls `this.onShutdownCallback()` (custom hook, registered via `server.onShutdown(cb)`).
7. Calls `process.exit(0)` (or `1` if an error was passed and devMode is off), unless `exit` is `false`.

If shutdown is already in progress (`matchMaker.state === MatchMakerState.SHUTTING_DOWN`), the method returns immediately to prevent double-shutdown.

### `simulateLatency(milliseconds)`

[packages/core/src/Server.ts:313-334]()

Adds artificial round-trip latency for development testing:

- Half the delay (`halfwayMS`) is applied to **outbound** messages by calling `this.transport.simulateLatency(halfwayMS)`.
- The other half is applied to **inbound** messages by monkey-patching `Room.prototype._onMessage` with a `setTimeout` wrapper.
- Calling with `milliseconds <= 0` disables the simulation and restores the original handler.
- Logs a warning to make the active state visible.

---

## `defineServer()` Helper

[packages/core/src/Server.ts:375-392]()

`defineServer()` is a convenience factory that combines server construction with room and route registration in a single call.

**Signature:**
```ts
defineServer<T, R>(options: DefineServerOptions<T, R>): Server<T, R>
```

`DefineServerOptions` extends `ServerOptions` with two additional fields:

| Field | Type | Description |
|---|---|---|
| `rooms` | `Record<string, RegisteredHandler>` | Map of room name → handler |
| `routes` | `Router` (optional) | Custom HTTP router built with `createRouter()` |

Internally it:
1. Creates `new Server(serverOptions)`.
2. Assigns `routes` to `server.router`.
3. Iterates `rooms`, sets `handler.name = name`, and calls `matchMaker.addRoomType(handler)` for each entry.
4. Returns the configured server.

**Component Relationship Diagram — `defineServer()` wiring**

```mermaid
graph TD
    DefineServerOptions["DefineServerOptions\n(rooms, routes, ...ServerOptions)"]
    defineServer["defineServer()"]
    ServerCtor["new Server(serverOptions)"]
    matchMakerAddRoomType["matchMaker.addRoomType(handler)"]
    serverRouter["server.router = routes"]
    ServerInstance["Server instance"]

    DefineServerOptions --> defineServer
    defineServer --> ServerCtor
    defineServer --> matchMakerAddRoomType
    defineServer --> serverRouter
    ServerCtor --> ServerInstance
    matchMakerAddRoomType --> ServerInstance
    serverRouter --> ServerInstance
```

Sources: [packages/core/src/Server.ts:375-392]()

---

## `@colyseus/tools`: `config()` and `listen()`

**File:** [packages/tools/src/index.ts]()

`@colyseus/tools` provides a higher-level initialization path with automatic transport selection, environment handling, and Colyseus Cloud support.

### `ConfigOptions`

[packages/tools/src/index.ts:25-41]()

`ConfigOptions` extends `SDKTypes` (for client-side type inference) and adds the following fields on top of `ServerOptions`:

| Field | Type | Description |
|---|---|---|
| `options` | `ServerOptions` | Passed through to the `Server` constructor |
| `displayLogs` | `boolean` | Print "Listening on…" message (default: `true`) |
| `rooms` | `Record<string, RegisteredHandler>` | Room definitions |
| `routes` | `Router` | HTTP router |
| `initializeTransport` | `(options) => Transport` | Factory override for the transport layer |
| `initializeExpress` | `(app) => void` | Express configuration callback |
| `initializeGameServer` | `(server: Server) => void` | Called with the fully constructed `Server` instance |
| `beforeListen` | `() => void \| Promise<void>` | Async hook before listening |

The config factory validates that only keys in `ALLOWED_KEYS` are provided and that their types match the expected values. [packages/tools/src/index.ts:43-68]()

### `config(options)`

The default export of `@colyseus/tools` is a no-op identity function that validates keys and returns the options object. Its purpose is purely type-safety: when the result is assigned to an exported constant (e.g. `export const server = config({...})`), the type information propagates to client-side SDKs via the `SDKTypes` interface.

### `listen(options | server, port?)`

[packages/tools/src/index.ts:97-164]()

`listen()` accepts either a `ConfigOptions` object or an already-constructed `Server` instance.

**Port resolution logic:**
1. `port` parameter defaults to `Number(process.env.PORT || 2567)`.
2. If `COLYSEUS_CLOUD` env var is set, port is forced to `2567`.
3. `NODE_APP_INSTANCE` (PM2 instance index) is added to the port to give each process a unique port.

**Execution flow:**

```mermaid
flowchart TD
    A["listen(options, port)"] --> B{"options instanceof Server?"}
    B -- "yes" --> E["use existing Server"]
    B -- "no" --> C["buildServerFromOptions()"]
    C --> D["await options.initializeGameServer?.(server)"]
    D --> E2["await matchMaker.onReady"]
    E2 --> F["await options.beforeListen?.()"]
    F --> E
    E --> G{"COLYSEUS_CLOUD set?"}
    G -- "yes" --> H["listen on Unix socket /run/colyseus/PORT.sock"]
    G -- "no" --> I["server.listen(port)"]
    H --> J["process.send('ready')"]
    I --> J
    J --> K["log Listening on http://localhost:PORT"]
```

Sources: [packages/tools/src/index.ts:97-164]()

### `getTransport(options)`

[packages/tools/src/index.ts:192-220]()

Resolves the transport to use, in priority order:

1. If `options.initializeTransport` is set, use it.
2. If running under Bun (`typeof Bun !== "undefined"`), dynamically import `@colyseus/bun-websockets` and use `BunWebSockets`.
3. Otherwise, use `WebSocketTransport` from `@colyseus/ws-transport`.

In all cases, an `http.createServer()` instance is created and passed to the transport factory.

### `buildServerFromOptions()` and Cloud Configuration

[packages/tools/src/index.ts:166-190]()

Before calling `defineServer()`, `buildServerFromOptions()` checks for `COLYSEUS_CLOUD`. If that env var is present and the machine has more than one CPU (or `REDIS_URI` is explicitly set), it auto-configures `RedisDriver` and `RedisPresence` via dynamic imports and sets `publicAddress` from the `SUBDOMAIN`, `SERVER_NAME`, and port environment variables.

---

## HTTP Router and Express Integration

Routes can be attached to the server in two ways:

| Mechanism | How | Used by |
|---|---|---|
| `createRouter()` + `routes` field | Better-call router; type-safe, introspectable | `defineServer()`, `config()` |
| `express` callback | Standard Express `app.use()` / `app.get()` etc. | `defineServer()`, `config()` |

Both can be used simultaneously. During `Server.listen()`, `bindRouterToTransport()` is called to wire everything together:

- The Better-call router handles requests whose paths it recognizes.
- Express handles all other requests as a fallback.
- CORS headers are prepended to all responses automatically.
- A `/__healthcheck` GET endpoint is always added.
- A default `GET /` handler returning the Colyseus version is added if no root route exists.

[packages/core/src/router/index.ts:26-105]()

**Route resolution flow:**

```mermaid
flowchart LR
    Request["Incoming HTTP Request"]
    CORS["Prepend CORS headers\n(controller.DEFAULT_CORS_HEADERS)"]
    RouterFindRoute["router.findRoute(method, url)"]
    BetterCallHandler["router.handler(request)\n(Better-call)"]
    ExpressFallback["expressApp.handle(req, res)\n(Express)"]
    NodeHandler["toNodeHandler(router.handler)\n(no Express)"]

    Request --> CORS
    CORS --> RouterFindRoute
    RouterFindRoute -- "route found" --> BetterCallHandler
    RouterFindRoute -- "not found + express present" --> ExpressFallback
    RouterFindRoute -- "not found + no express" --> NodeHandler
```

Sources: [packages/core/src/router/index.ts:26-105]()

---

## Full Initialization Diagram — Code Entity View

**Diagram: constructor to listen() code entity flow**

```mermaid
graph TD
    ConfigOptions["ConfigOptions\n(@colyseus/tools)"]
    listenFn["listen()\n(@colyseus/tools)"]
    buildServerFromOptions["buildServerFromOptions()"]
    getTransport["getTransport()"]
    defineServerFn["defineServer()\n(@colyseus/core)"]
    ServerCtor["new Server(ServerOptions)\n(@colyseus/core)"]
    attachFn["Server.attach()"]
    matchMakerSetup["matchMaker.setup()"]
    registerGracefulShutdown["registerGracefulShutdown()"]
    LocalPresence["LocalPresence (default)"]
    LocalDriver["LocalDriver (default)"]
    WebSocketTransport["WebSocketTransport (default)"]
    TransportGetExpressApp["transport.getExpressApp()"]
    ExpressCallback["options.express(app)"]
    listenMethod["Server.listen(port)"]
    matchMakerAccept["matchMaker.accept()"]
    bindRouterToTransport["bindRouterToTransport()"]
    transportListen["transport.listen(port)"]

    ConfigOptions --> listenFn
    listenFn --> buildServerFromOptions
    buildServerFromOptions --> getTransport
    buildServerFromOptions --> defineServerFn
    getTransport --> WebSocketTransport
    defineServerFn --> ServerCtor
    ServerCtor --> attachFn
    ServerCtor --> matchMakerSetup
    ServerCtor --> registerGracefulShutdown
    ServerCtor --> LocalPresence
    ServerCtor --> LocalDriver
    attachFn --> WebSocketTransport
    attachFn --> TransportGetExpressApp
    TransportGetExpressApp --> ExpressCallback
    listenFn --> listenMethod
    listenMethod --> matchMakerAccept
    listenMethod --> bindRouterToTransport
    listenMethod --> transportListen
```

Sources: [packages/core/src/Server.ts](), [packages/tools/src/index.ts]()

---

## Lifecycle Callbacks on `Server`

| Method | When it fires | Notes |
|---|---|---|
| `server.onBeforeShutdown(cb)` | Before rooms are disposed during shutdown | Useful for cleanup before room disposal |
| `server.onShutdown(cb)` | After all rooms disposed, transport/presence/driver stopped | Final teardown hook |
| `options.beforeListen` (ServerOptions) | Just before `transport.listen()` is called | Async; can block startup |
| `options.initializeGameServer` (ConfigOptions) | After `Server` is constructed, before matchmaker ready | Use to call `server.define()`, etc. |
| `options.beforeListen` (ConfigOptions) | After `matchMaker.onReady`, before `server.listen()` | Same name, different level than `ServerOptions.beforeListen` |

> **Note:** `ConfigOptions.beforeListen` and `ServerOptions.beforeListen` serve similar purposes but are invoked at slightly different points. `ConfigOptions.beforeListen` is called inside `listen()` from `@colyseus/tools`, while `ServerOptions.beforeListen` is called inside `Server.listen()` in `@colyseus/core`.

Sources: [packages/core/src/Server.ts:153-158](), [packages/tools/src/index.ts:130-133]()

---

## Minimal Usage Examples

### Using `defineServer()` directly

Defined in [packages/example/src/defineServer.ts:16-50]():

```
defineServer({
  presence: new LocalPresence(),
  driver: new LocalDriver(),
  rooms: { my_room: defineRoom(MyRoom) },
  express: (app) => { app.use("/playground", playground()); },
  routes: createRouter({ listThings }),
})
// then call gameServer.listen(2567)
```

### Using `@colyseus/tools` `config()` + `listen()`

Defined in [packages/example/src/app.config.ts:168-258]():

```
const server = config({
  options: { devMode: true },
  rooms: { my_room: defineRoom(MyRoom).filterBy(["progress"]) },
  routes: createRouter({ listThings }),
  initializeExpress: (app) => { app.use("/", playground()); },
  beforeListen: async () => { /* seed data, db connect, etc. */ },
});

await listen(server, port);
```

---

# Page: Transport Layer

# Transport Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/core/src/Server.ts
- packages/core/src/Transport.ts
- packages/core/src/index.ts
- packages/core/src/matchmaker/controller.ts
- packages/core/src/router/index.ts
- packages/example/src/defineServer.ts
- packages/transport/bun-websockets/package.json
- packages/transport/h3-transport/package.json
- packages/transport/uwebsockets-transport/package.json
- packages/transport/ws-transport/package.json

</details>



The Transport Layer in Colyseus provides the networking foundation for communication between game clients and the server. It abstracts the underlying WebSocket implementations and HTTP request handling, allowing Colyseus to support multiple transport technologies while maintaining a consistent interface.

## Purpose and Scope

This document covers the `Transport` abstract class interface, how it integrates with the `Server` class, what `bindRouter()` and `getExpressApp()` do, and which concrete implementations are available. For information about the wire protocol carried over these transports, see page 2.2.2. For implementation details of each transport, see page 2.2.1.

Sources: [packages/core/src/Transport.ts:19-41](), [packages/core/src/index.ts:43]()

## The Abstract `Transport` Class

`Transport` is an abstract class defined in `packages/core/src/Transport.ts`. All transport implementations must extend it and implement the three abstract methods. Two additional optional methods may be provided for Express and router integration.

**`Transport` class interface (`packages/core/src/Transport.ts:19-41`)**

| Member | Kind | Required | Description |
|---|---|---|---|
| `protocol` | property | no | Optional protocol string identifier |
| `server` | property | no | Underlying `http.Server` or `https.Server`, if applicable |
| `listen()` | abstract method | **yes** | Start the server and bind to a port or socket path |
| `shutdown()` | abstract method | **yes** | Stop the server and close all connections |
| `simulateLatency()` | abstract method | **yes** | Delay outgoing messages by a given number of milliseconds |
| `getExpressApp()` | optional method | no | Return an Express-compatible `Application` for HTTP route configuration |
| `bindRouter()` | optional method | no | Bind a `better-call` `Router` directly (used by uWebSockets transport) |

**Transport class hierarchy**

```mermaid
classDiagram
    class Transport["Transport (abstract)"] {
        +protocol string
        +server http.Server
        +listen()* this
        +shutdown()* void
        +simulateLatency()* void
        +getExpressApp()
        +bindRouter()
    }
    class WebSocketTransport["WebSocketTransport (@colyseus/ws-transport)"] {
        +listen() this
        +shutdown() void
        +simulateLatency() void
        +getExpressApp() Application
    }
    class uWebSocketsTransport["uWebSocketsTransport (@colyseus/uwebsockets-transport)"] {
        +app TemplatedApp
        +listen() this
        +shutdown() void
        +simulateLatency() void
        +getExpressApp() Application
        +bindRouter() void
    }
    class BunWebSockets["BunWebSockets (@colyseus/bun-websockets)"] {
        +listen() this
        +shutdown() void
        +simulateLatency() void
        +getExpressApp() Application
    }
    class H3Transport["H3Transport (@colyseus/h3-transport)"] {
        +listen() this
        +shutdown() void
        +simulateLatency() void
    }
    Transport <|-- WebSocketTransport
    Transport <|-- uWebSocketsTransport
    Transport <|-- BunWebSockets
    Transport <|-- H3Transport
```

Sources: [packages/core/src/Transport.ts:19-41]()

## Available Transport Implementations

| Class | Package | Underlying technology | Notes |
|---|---|---|---|
| `WebSocketTransport` | `@colyseus/ws-transport` | `ws` npm package | Default; Node.js `http.Server` based |
| `uWebSocketsTransport` | `@colyseus/uwebsockets-transport` | `uWebSockets.js` (C++) | High-throughput; optional `uwebsockets-express` for Express compat |
| `BunWebSockets` | `@colyseus/bun-websockets` | Bun native WebSocket | Requires Bun runtime; uses `bun-serve-express` |
| `H3Transport` | `@colyseus/h3-transport` | WebTransport / HTTP/3 via `@fails-components/webtransport` | Experimental HTTP/3 |

If no `transport` is supplied to `Server`, `getDefaultTransport()` dynamically imports `@colyseus/ws-transport` and instantiates `WebSocketTransport` with the same options object passed to `Server`.

See page 2.2.1 for detailed documentation of each implementation.

Sources: [packages/core/src/Server.ts:348-358](), [packages/transport/ws-transport/package.json:1-59](), [packages/transport/uwebsockets-transport/package.json:1-60](), [packages/transport/bun-websockets/package.json:1-52](), [packages/transport/h3-transport/package.json:1-46]()

## Integration with `Server`

The `Transport` is wired into `Server` through two methods: `attach()` and `listen()`.

**Server startup sequence involving Transport**

```mermaid
sequenceDiagram
    participant App as "Application code"
    participant Server as "Server (Server.ts)"
    participant Transport as "Transport (abstract)"
    participant MatchMaker as "matchMaker"
    participant bindRouterToTransport as "bindRouterToTransport (router/index.ts)"

    App->>Server: "new Server({ transport, express, ... })"
    Server->>Server: "attach(options)"
    Server->>Transport: "options.transport || getDefaultTransport()"
    Server->>Transport: "getExpressApp() [if options.express provided]"
    Transport-->>Server: "expressApp"
    Server->>App: "options.express(expressApp)"

    App->>Server: "listen(port)"
    Server->>MatchMaker: "matchMaker.accept()"
    Server->>Transport: "setTransport(this.transport)"
    Server->>Transport: "transport.listen(port, ...)"
    Transport-->>Server: "listening callback"
    Server->>bindRouterToTransport: "bindRouterToTransport(transport, router, useExpress)"
```

**`attach()` (`Server.ts:132-143`)**

Called from the constructor. Sets `this.transport`, then — if `options.express` is provided — calls `transport.getExpressApp()` and passes the resulting app to the user-supplied callback so HTTP routes can be configured before the server starts.

**`listen()` (`Server.ts:153-233`)**

1. Calls `options.beforeListen()` if provided.
2. Calls `matchMaker.accept()` to allow room creation.
3. Calls `setTransport(this.transport)` to register the transport globally.
4. Calls `transport.listen(port, ...)`.
5. Inside the listening callback, calls `bindRouterToTransport(transport, router, useExpress)`.

Sources: [packages/core/src/Server.ts:132-143](), [packages/core/src/Server.ts:153-233](), [packages/core/src/Transport.ts:19-41]()

## Client Connection Flow

When a WebSocket connection arrives, each transport implementation follows the same logical steps, ultimately delegating to the shared `connectClientToRoom()` helper defined in `Transport.ts`.

**WebSocket connection handling**

```mermaid
flowchart TD
    WS["WebSocket upgrade request"] --> OnConn["transport onConnection handler"]
    OnConn --> ExtractURL["Extract sessionId, roomId from URL path"]
    ExtractURL --> GetRoom["matchMaker.getLocalRoomById(roomId)"]
    GetRoom --> WrapClient["Create Client wrapper around raw socket"]
    WrapClient --> ConnectClient["connectClientToRoom(room, client, authContext, opts)"]
    ConnectClient --> CheckSeat{"room.hasReservedSeat(sessionId)"}
    CheckSeat -->|"valid"| OnJoin["room._onJoin(client, authContext, opts)"]
    CheckSeat -->|"expired / missing"| ErrSeat["throw ServerError MATCHMAKE_EXPIRED"]
    ErrSeat --> Close["close connection"]
    OnJoin --> Joined["client fully joined"]
```

`connectClientToRoom()` is the shared implementation in `Transport.ts` called by every transport. It validates the seat reservation and then calls the internal `room._onJoin()` lifecycle hook.

Sources: [packages/core/src/Transport.ts:222-236]()

## Router and Express Binding

After `transport.listen()` completes, `Server.listen()` calls `bindRouterToTransport()` from `packages/core/src/router/index.ts`.

**`bindRouterToTransport(transport, router, useExpress)` behaviour**

```mermaid
flowchart TD
    Start["bindRouterToTransport(transport, router, useExpress)"] --> AddHealth["router.addEndpoint('/__healthcheck')"]
    AddHealth --> FindExpress{"useExpress or express app\nfound on server listeners?"}
    FindExpress -->|"yes"| HasExpressApp["expressApp found"]
    FindExpress -->|"no"| NoExpress["no Express app"]

    NoExpress --> HasBindRouter{"transport.bindRouter defined?"}
    HasBindRouter -->|"yes (uWebSockets)"| BindRouter["transport.bindRouter(router)"]
    HasBindRouter -->|"no"| NodeHandler["server.prependListener using toNodeHandler(router.handler)"]

    HasExpressApp --> CombinedHandler["server.prependListener:\n router.findRoute → router.handler\n else → expressApp.handle"]

    AddHealth --> AddRoot["add '/' route if none exists"]
```

- **`getExpressApp()`**: Called during `attach()` when `options.express` is set. Each transport returns its Express (or compatible) application. For `uWebSocketsTransport`, this relies on the optional `uwebsockets-express` peer dependency.
- **`bindRouter()`**: An optional override point for transports that cannot use a Node.js `http.Server` listener (e.g. `uWebSocketsTransport` which has its own routing layer). When present, `bindRouterToTransport` delegates directly to it instead of attaching a `request` listener.
- **CORS**: `bindRouterToTransport` prepends a `request` listener that applies `controller.DEFAULT_CORS_HEADERS` and handles `OPTIONS` preflight requests for all routes.
- **`/__healthcheck`**: Always added as a `GET` endpoint returning `200 OK`.
- **`/`**: Added automatically if neither the router nor the Express app defines a root route.

Sources: [packages/core/src/router/index.ts:26-105](), [packages/core/src/Transport.ts:33-40](), [packages/core/src/matchmaker/controller.ts:12-44](), [packages/core/src/Server.ts:132-143]()

## The `Client` Interface

Defined in `packages/core/src/Transport.ts`, the `Client` interface is what room code interacts with. Each transport provides its own concrete implementation of this interface wrapping the underlying socket.

| Member | Type | Description |
|---|---|---|
| `sessionId` | `string` | Unique identifier for this client session |
| `state` | `ClientState` | One of `JOINING`, `JOINED`, `RECONNECTING`, `RECONNECTED`, `LEAVING`, `CLOSED` |
| `auth` | generic | Data returned by `onAuth()` |
| `userData` | generic | Server-only custom data attached to the connection |
| `reconnectionToken` | `string` | Token used to re-join after disconnection via `allowReconnection()` |
| `view` | `StateView` (optional) | Per-client state view when `@view()` decorator is used |
| `send()` | method | Send a typed, msgpack-encoded message |
| `sendBytes()` | method | Send a typed message with a raw byte payload |
| `raw()` | method | Send a raw `Uint8Array` immediately |
| `enqueueRaw()` | method | Enqueue a raw `Uint8Array` (optionally after next patch) |
| `leave()` | method | Disconnect this client |
| `error()` | method | Emit an error to the client-side `onError` handler |

`ClientPrivate` (same file) holds internal fields used by the framework: `_enqueuedMessages`, `_afterNextPatchQueue`, `_numMessagesLastSecond`, etc.

`ClientArray<C>` is a typed `Array` subclass that adds `getById(sessionId)` and `delete(client)` helpers, used as `room.clients`.

Sources: [packages/core/src/Transport.ts:43-211]()

## Simulating Network Conditions

`Server.simulateLatency(milliseconds)` adds artificial round-trip latency for testing:

1. Calls `transport.simulateLatency(milliseconds / 2)` to delay outgoing messages from the server.
2. Monkey-patches `Room.prototype._onMessage` to delay incoming messages by `milliseconds / 2`.

Passing `0` restores the original behaviour.

> **Note for uWebSockets.js users**: The buffer passed to `_onMessage` is backed by native memory that may be reclaimed before the timeout fires, so `simulateLatency` copies it with `Buffer.from(buffer)` before scheduling the delayed call.

Sources: [packages/core/src/Server.ts:313-334]()

## CORS and Security

CORS is handled centrally in `bindRouterToTransport()` rather than inside each transport. A `request` listener is prepended to `transport.server` that:

1. Merges `controller.DEFAULT_CORS_HEADERS` with the result of `controller.getCorsHeaders(headers)`.
2. For `OPTIONS` preflight requests, responds immediately with `204` and the CORS headers.
3. For all other requests, sets the CORS headers on the response before passing the request onward.

`controller.DEFAULT_CORS_HEADERS` is defined in `packages/core/src/matchmaker/controller.ts` and includes `Access-Control-Allow-Origin: *` by default. Override `controller.getCorsHeaders` to return origin-specific headers:

```
// Example (do not copy-paste — shows the pattern only)
import { matchMaker } from "@colyseus/core";
matchMaker.controller.getCorsHeaders = (headers) => ({
  'Access-Control-Allow-Origin': headers.get("origin") || "*",
});
```

`AuthContext` (defined in `Transport.ts`) carries the client's `token`, raw `headers`, and `ip` address into `onAuth()` hooks so room code can perform IP-based access control.

Sources: [packages/core/src/router/index.ts:86-104](), [packages/core/src/matchmaker/controller.ts:12-44](), [packages/core/src/Transport.ts:43-50]()

## Summary

The Transport Layer in Colyseus provides a flexible abstraction for network communication, supporting various WebSocket implementations through a consistent interface. It handles client connections, disconnections, and HTTP request routing for matchmaking operations.

By choosing the appropriate transport implementation, developers can optimize their Colyseus servers for different environments and performance requirements, from standard WebSockets for broad compatibility to specialized implementations like µWebSockets for high-performance production deployments.

---

# Page: Transport Implementations

# WebSocket Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/transport/bun-websockets/package.json
- packages/transport/bun-websockets/src/BunWebSockets.ts
- packages/transport/bun-websockets/src/WebSocketClient.ts
- packages/transport/h3-transport/package.json
- packages/transport/h3-transport/src/H3Client.ts
- packages/transport/h3-transport/src/H3Transport.ts
- packages/transport/uwebsockets-transport/package.json
- packages/transport/uwebsockets-transport/src/uWebSocketClient.ts
- packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts
- packages/transport/ws-transport/package.json
- packages/transport/ws-transport/src/WebSocketClient.ts
- packages/transport/ws-transport/src/WebSocketTransport.ts

</details>



This page documents the various WebSocket transport implementations available for Colyseus, their characteristics, configuration options, and selection criteria. The transport layer is responsible for handling the WebSocket connections between clients and the Colyseus server. For information about the Transport abstraction itself, see [Transport Layer](#4).

## Transport Architecture

The Colyseus framework uses a modular approach to WebSocket implementations through its Transport abstraction. All WebSocket implementations inherit from the abstract `Transport` class, which defines the core interface for any transport implementation.

```mermaid
classDiagram
    class Transport {
        <<abstract>>
        +protocol?: string
        +server?: Server
        +listen(port, hostname, backlog, listeningListener): this
        +shutdown(): void
        +simulateLatency(milliseconds): void
    }
    
    class WebSocketTransport {
        +wss: WebSocketServer
        +pingInterval: NodeJS.Timeout
        +pingIntervalMS: number
        +pingMaxRetries: number
        +constructor(options: TransportOptions)
        +listen(port, hostname, backlog, listeningListener): this
        +shutdown(): void
        +simulateLatency(milliseconds): void
    }
    
    class uWebSocketsTransport {
        +app: uWebSockets.TemplatedApp
        +expressApp: Application
        +clients: RawWebSocketClient[]
        +clientWrappers: WeakMap
        +constructor(options: TransportOptions, appOptions: AppOptions)
        +listen(port, hostname, backlog, listeningListener): this
        +shutdown(): void
        +simulateLatency(milliseconds): void
    }
    
    class BunWebSockets {
        +expressApp: Application
        +clients: ServerWebSocket[]
        +clientWrappers: WeakMap
        +constructor(options: TransportOptions)
        +listen(port, hostname, backlog, listeningListener): this
        +shutdown(): void
        +simulateLatency(milliseconds): void
    }
    
    Transport <|-- WebSocketTransport
    Transport <|-- uWebSocketsTransport
    Transport <|-- BunWebSockets
```

Sources: [packages/core/src/Transport.ts:9-17](), [packages/transport/ws-transport/src/WebSocketTransport.ts:18-156](), [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:17-345](), [packages/transport/bun-websockets/src/BunWebSockets.ts:21-224]()

## Available WebSocket Implementations

Colyseus provides three official WebSocket transport implementations:

| Transport | Package | Based On | Description |
|-----------|---------|----------|-------------|
| Standard WebSocket | `@colyseus/ws-transport` | `ws` | Standard WebSocket implementation based on the popular `ws` npm package. Good balance of compatibility and performance. |
| µWebSockets | `@colyseus/uwebsockets-transport` | `uWebSockets.js` | High-performance WebSocket implementation based on µWebSockets.js, which is a C++ WebSocket library with Node.js bindings. |
| Bun WebSockets | `@colyseus/bun-websockets` | Bun's native WebSockets | WebSocket implementation for the Bun JavaScript runtime, utilizing Bun's built-in WebSocket server. |

Sources: [packages/transport/ws-transport/package.json:1-46](), [packages/transport/uwebsockets-transport/package.json:1-48](), [packages/transport/bun-websockets/package.json:1-44]()

## Client-Server Communication Flow

```mermaid
sequenceDiagram
    participant Client
    participant Transport as WebSocket Transport
    participant Room as Colyseus Room
    participant MatchMaker as MatchMaker
    
    Note over Transport: Each transport implementation follows this flow
    
    Client->>+Transport: WebSocket Connection
    Transport->>Transport: onConnection()
    Transport->>-Room: _onJoin(client, authContext)
    
    Client->>+Transport: WebSocket Message
    Transport->>-Room: _onMessage(client, message)
    
    Room->>+Transport: client.send()
    Transport->>-Client: WebSocket Message
    
    Client->>+Transport: WebSocket Close
    Transport->>Transport: Handle client disconnect
    Transport->>-Room: _onLeave(client)
    
    Note over Transport, Room: Each transport also handles matchmaking routes
    Client->>+Transport: HTTP POST /matchmake/*
    Transport->>MatchMaker: handleMatchMakeRequest()
    MatchMaker->>Transport: response
    Transport->>-Client: HTTP Response with match details
```

Sources: [packages/transport/ws-transport/src/WebSocketTransport.ts:113-154](), [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:159-193](), [packages/transport/bun-websockets/src/BunWebSockets.ts:112-148]()

## Standard WebSocket Transport

The standard WebSocket transport (`@colyseus/ws-transport`) provides a WebSocket implementation based on the popular `ws` npm package. It offers a good balance of compatibility and performance for most use cases.

### Configuration Options

The `WebSocketTransport` constructor accepts options that are passed to the underlying `WebSocketServer` from the `ws` package, along with some additional options:

```typescript
interface TransportOptions extends ServerOptions {
  pingInterval?: number;     // Interval in ms for checking client connection (default: 3000)
  pingMaxRetries?: number;   // Maximum number of pings before terminating connection (default: 2)
}
```

Key configuration options include:

| Option | Default | Description |
|--------|---------|-------------|
| `pingInterval` | 3000 | Interval in milliseconds for checking client connections |
| `pingMaxRetries` | 2 | Maximum number of unanswered pings before terminating a client connection |
| `server` | Created internally | HTTP server to attach the WebSocket server to |
| `maxPayload` | 4 * 1024 (4KB) | Maximum allowed message size in bytes |
| `perMessageDeflate` | false | Whether to enable per-message deflate compression |

### Example Usage

```typescript
import { Server } from "colyseus";
import { WebSocketTransport } from "@colyseus/ws-transport";

const server = new Server({
  transport: new WebSocketTransport({
    pingInterval: 5000,
    pingMaxRetries: 3,
    // Other ws options as needed
  })
});

server.listen(3000);
```

Sources: [packages/transport/ws-transport/src/WebSocketTransport.ts:13-16](), [packages/transport/ws-transport/src/WebSocketTransport.ts:27-66]()

## µWebSockets Transport

The µWebSockets transport (`@colyseus/uwebsockets-transport`) is a high-performance WebSocket implementation based on the `uWebSockets.js` library, which is a C++ WebSocket library with Node.js bindings. It offers significant performance improvements over the standard WebSocket implementation, especially for high-concurrency scenarios.

### Configuration Options

The `uWebSocketsTransport` constructor accepts two parameter objects:

1. `options`: Options for the WebSocket behavior
2. `appOptions`: Options for the uWebSockets.js app (including SSL configuration)

```typescript
type TransportOptions = Omit<uWebSockets.WebSocketBehavior<any>, 
  "upgrade" | "open" | "pong" | "close" | "message">;
```

Key configuration options include:

| Option | Default | Description |
|--------|---------|-------------|
| `maxBackpressure` | 1024 * 1024 | Maximum backpressure in bytes allowed |
| `compression` | `uWebSockets.DISABLED` | WebSocket compression setting |
| `maxPayloadLength` | 4 * 1024 (4KB) | Maximum allowed message size in bytes |
| `sendPingsAutomatically` | true | Whether to automatically send pings to clients |
| `cert_file_name` (in appOptions) | - | SSL certificate file path (for SSL mode) |
| `key_file_name` (in appOptions) | - | SSL key file path (for SSL mode) |

### Example Usage

```typescript
import { Server } from "colyseus";
import { uWebSocketsTransport } from "@colyseus/uwebsockets-transport";

const server = new Server({
  transport: new uWebSocketsTransport({
    maxPayloadLength: 16 * 1024,  // 16KB
    // Other WebSocket behavior options
  }, {
    // App options, including SSL if needed
    // cert_file_name: "cert.pem",
    // key_file_name: "key.pem"
  })
});

server.listen(3000);
```

Sources: [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:9-16](), [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:27-114]()

## Bun WebSockets Transport

The Bun WebSockets transport (`@colyseus/bun-websockets`) is designed specifically for the Bun JavaScript runtime. It leverages Bun's built-in WebSocket server implementation for optimal performance in the Bun environment.

### Configuration Options

The `BunWebSockets` constructor accepts a parameter object with WebSocket handler options:

```typescript
type TransportOptions = Partial<Omit<WebSocketHandler, 
  "message" | "open" | "drain" | "close" | "ping" | "pong">>;
```

### Example Usage

```typescript
import { Server } from "colyseus";
import { BunWebSockets } from "@colyseus/bun-websockets";

const server = new Server({
  transport: new BunWebSockets({
    // Bun WebSocket handler options
  })
});

server.listen(3000);
```

Sources: [packages/transport/bun-websockets/src/BunWebSockets.ts:14](), [packages/transport/bun-websockets/src/BunWebSockets.ts:27-61]()

## Transport Implementation Comparison

```mermaid
graph TB
    subgraph "Selection Criteria"
        Performance[Performance Requirements]
        Ecosystem[JavaScript Ecosystem]
        Features[Feature Requirements]
        SSL[SSL/TLS Requirements]
    end

    subgraph "WebSocket Implementations"
        WS["Standard WebSocket<br>(ws)"]
        UWS["µWebSockets<br>(uWebSockets.js)"]
        BUN["Bun WebSockets"]
    end

    Performance -->|"Medium"| WS
    Performance -->|"High"| UWS
    Performance -->|"High (Bun runtime)"| BUN
    
    Ecosystem -->|"Node.js"| WS
    Ecosystem -->|"Node.js"| UWS
    Ecosystem -->|"Bun runtime"| BUN
    
    Features -->|"Full HTTP server integration"| WS
    Features -->|"Low-level control"| UWS
    Features -->|"Bun platform integration"| BUN
    
    SSL -->|"Standard Node.js SSL"| WS
    SSL -->|"Custom SSL implementation"| UWS
    SSL -->|"Bun SSL support"| BUN
```

Sources: [packages/transport/ws-transport/src/WebSocketTransport.ts:18-156](), [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:17-345](), [packages/transport/bun-websockets/src/BunWebSockets.ts:21-224]()

## Transport Selection Guide

When choosing a WebSocket implementation for your Colyseus server, consider the following factors:

### Standard WebSocket Transport (`@colyseus/ws-transport`)

**Best for:**
- General-purpose applications with moderate concurrency
- Projects requiring broad compatibility with standard Node.js environments
- Scenarios where standard HTTP/HTTPS server integration is needed

**Advantages:**
- Well-established and stable implementation
- Simple integration with Express or other Node.js HTTP frameworks
- Straightforward debugging and familiar API

### µWebSockets Transport (`@colyseus/uwebsockets-transport`)

**Best for:**
- High-performance applications requiring support for many concurrent connections
- Production environments where memory usage and CPU efficiency are critical
- Games with many simultaneous players

**Advantages:**
- Significantly higher throughput and lower latency compared to standard WebSockets
- Reduced memory footprint (up to 5-10x lower memory usage)
- Better CPU efficiency for high-concurrency scenarios

**Limitations:**
- Different API for HTTP handling compared to standard Node.js
- May require adaptation of existing middleware or HTTP routes

### Bun WebSockets Transport (`@colyseus/bun-websockets`)

**Best for:**
- Applications running in the Bun JavaScript runtime
- Projects wanting to leverage Bun's performance characteristics

**Advantages:**
- Native integration with Bun's performance optimizations
- Simplified deployment in Bun environments

**Limitations:**
- Requires using the Bun runtime instead of Node.js
- Newer implementation with potentially fewer community resources

Sources: [packages/core/src/Server.ts:72-405](), [packages/transport/ws-transport/package.json:1-46](), [packages/transport/uwebsockets-transport/package.json:1-48](), [packages/transport/bun-websockets/package.json:1-44]()

## Common Transport Interface

Despite their differences, all WebSocket transports in Colyseus implement the same core interface defined by the abstract `Transport` class:

```typescript
abstract class Transport {
    public protocol?: string;
    public server?: net.Server | http.Server | https.Server;

    public abstract listen(port?: number, hostname?: string, backlog?: number, listeningListener?: Function): this;
    public abstract shutdown(): void;
    public abstract simulateLatency(milliseconds: number): void;
}
```

This consistent interface ensures that your application code doesn't need to change when switching between different WebSocket implementations. You only need to change the transport instantiation.

Sources: [packages/core/src/Transport.ts:9-17]()

## Connection Handling Flow

Each WebSocket transport follows a similar pattern for handling client connections:

1. Client connects via WebSocket to the server
2. Transport's `onConnection` method processes the connection
3. Client parameters are extracted (sessionId, roomId, etc.)
4. The transport finds the target room via the MatchMaker
5. A client instance specific to the transport is created
6. The client is joined to the room via `room._onJoin()`
7. Error handling is implemented to manage failed connections

Each transport also handles the matchmaking HTTP routes through their specific HTTP/request handling mechanism.

Sources: [packages/transport/ws-transport/src/WebSocketTransport.ts:113-154](), [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:159-193](), [packages/transport/bun-websockets/src/BunWebSockets.ts:112-148]()

## Latency Simulation

All transport implementations include a `simulateLatency` method that allows developers to simulate network latency during development and testing. This is particularly useful for testing how your game behaves under sub-optimal network conditions.

Example usage:

```typescript
// Add 200ms round-trip latency
server.simulateLatency(200);
```

This works regardless of which transport implementation you're using, as it's part of the core Transport interface.

Sources: [packages/core/src/Server.ts:276-298](), [packages/transport/ws-transport/src/WebSocketTransport.ts:79-92](), [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:145-157](), [packages/transport/bun-websockets/src/BunWebSockets.ts:99-110]()

## Conclusion

Colyseus provides flexible WebSocket transport options to accommodate different performance requirements and runtime environments. By understanding the characteristics of each implementation, you can select the most appropriate transport for your specific use case.

For most applications, the standard WebSocket transport (`@colyseus/ws-transport`) provides a good balance of compatibility and performance. For high-concurrency applications or production environments with many simultaneous connections, the µWebSockets transport (`@colyseus/uwebsockets-transport`) offers significant performance benefits. For applications running in the Bun runtime, the Bun WebSockets transport (`@colyseus/bun-websockets`) provides native integration with Bun's performance optimizations.

---

# Page: Protocol and Message Flow

# Protocol and Message Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG_0.17.md
- bundles/colyseus/test/Integration.test.ts
- bundles/colyseus/test/Room.test.ts
- bundles/colyseus/test/RoomIntegration.test.ts
- bundles/colyseus/test/RoomReconnection.test.ts
- bundles/colyseus/test/Server.test.ts
- bundles/colyseus/test/Stats.test.ts
- packages/core/src/Protocol.ts
- packages/core/src/utils/DevMode.ts
- packages/sdk/src/Room.ts
- packages/shared-types/src/Protocol.ts
- packages/transport/bun-websockets/src/WebSocketClient.ts
- packages/transport/bun-websockets/tsconfig.json
- packages/transport/uwebsockets-transport/src/uWebSocketClient.ts
- packages/transport/ws-transport/src/WebSocketClient.ts

</details>



This document explains the binary protocol used for communication between Colyseus clients and servers, the message types (opcodes) defined by the Protocol class, error codes, and how messages flow through the transport layer.

For information about Transport implementations (WebSocket, µWebSockets, etc.), see [Transport Implementations](#2.2.1). For details on state synchronization and delta compression, see [State Synchronization](#5).

---

## Overview

The Colyseus protocol defines a lightweight binary message format for efficient communication between clients and servers. The `Protocol` class provides constants for message type identifiers (opcodes), while the `ErrorCode` enum defines standardized error codes for client notification. All messages are prefixed with a single-byte opcode that identifies the message type, followed by the message payload.

**Sources:** [packages/core/src/index.ts:6]()

---

## Protocol Message Types

The `Protocol` class defines numeric constants that identify different message types. These opcodes are used as the first byte of every message sent over the transport layer.

### Core Message Types

| Message Type | Direction | Purpose |
|--------------|-----------|---------|
| `ROOM_STATE` | Server → Client | Full state synchronization (initial state on join) |
| `ROOM_STATE_PATCH` | Server → Client | Incremental state updates (delta patches) |
| `ROOM_DATA` | Bidirectional | Custom application messages with type/payload |
| `ROOM_DATA_BYTES` | Bidirectional | Custom raw binary messages |

### Connection Lifecycle Messages

The protocol includes additional message types for managing the connection lifecycle, authentication, and error handling. These are used internally by the framework during the join/leave/reconnect flows.

**Sources:** [packages/core/src/index.ts:6](), [packages/core/src/serializer/SchemaSerializerDebug.ts:62]()

---

## Message Format

### Binary Structure

All Colyseus messages follow this basic structure:

```
[opcode:1 byte][payload:N bytes]
```

- **opcode**: Single byte identifying the message type (from Protocol constants)
- **payload**: Variable-length data depending on message type

### State Message Format

State synchronization messages (`ROOM_STATE` and `ROOM_STATE_PATCH`) are encoded by the serializer:

```
[Protocol.ROOM_STATE_PATCH:1 byte][encoded state changes:N bytes]
```

The encoder sets the opcode before encoding:

```typescript
this.encoder.sharedBuffer[0] = Protocol.ROOM_STATE_PATCH;
```

**Sources:** [packages/core/src/serializer/SchemaSerializerDebug.ts:61-62]()

### Custom Message Format

Application-defined messages use `ROOM_DATA` with MessagePack encoding:

```
[Protocol.ROOM_DATA:1 byte][message type][msgpack payload]
```

Messages sent via `client.send(type, message)` are automatically wrapped with the protocol opcode and encoded with MessagePack.

**Sources:** [packages/core/src/Transport.ts:97-98]()

---

## Error Codes

The `ErrorCode` enum provides standardized error codes that can be sent to clients. These codes are used throughout the framework to communicate specific failure reasons.

### Matchmaking Error Codes

```mermaid
graph TB
    subgraph "ErrorCode Enum"
        MATCHMAKE_NO_HANDLER["MATCHMAKE_NO_HANDLER<br/>Invalid matchmaking method"]
        MATCHMAKE_UNHANDLED["MATCHMAKE_UNHANDLED<br/>Unhandled matchmaking error"]
    end
    
    subgraph "Usage in Controller"
        invokeMethod["matchMaker.controller.invokeMethod()"]
        checkMethod["Check if method in exposedMethods"]
        throwError["throw ServerError"]
    end
    
    invokeMethod --> checkMethod
    checkMethod -->|"method not exposed"| throwError
    throwError --> MATCHMAKE_NO_HANDLER
    
    checkMethod -->|"exception during execution"| throwError
    throwError --> MATCHMAKE_UNHANDLED
```

**Sources:** [packages/core/src/matchmaker/controller.ts:7](), [packages/core/src/matchmaker/controller.ts:54](), [packages/core/src/matchmaker/controller.ts:61]()

### Sending Errors to Clients

The `Client.error()` method sends error notifications to clients:

```typescript
client.error(e.code, e.message, () => client.leave());
```

This triggers the `onError` callback on the client-side SDK, allowing graceful error handling before disconnection.

**Sources:** [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:192]()

---

## Message Flow Patterns

### Client-to-Server Message Flow

```mermaid
sequenceDiagram
    participant C as "Client<br/>(WebSocket)"
    participant T as "Transport<br/>(uWebSocketsTransport)"
    participant W as "uWebSocketWrapper"
    participant R as "Room"
    
    Note over C,R: Incoming Message Flow
    
    C->>T: ArrayBuffer (binary message)
    Note over T: message callback<br/>[uWebSocketsTransport.ts:110]()
    
    T->>W: emit('message', Buffer)
    Note over W: EventEmitter
    
    W->>R: _onMessage(client, buffer)
    Note over R: Protocol opcode parsing<br/>Message handler dispatch
    
    alt Custom Message (ROOM_DATA)
        R->>R: onMessage handler
    else State Request
        R->>R: Internal state handling
    end
```

**Sources:** [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:110-113]()

### Server-to-Client Message Flow

```mermaid
sequenceDiagram
    participant R as "Room"
    participant C as "Client"
    participant W as "uWebSocketWrapper"
    participant T as "Transport<br/>(raw WebSocket)"
    participant Net as "Network"
    
    Note over R,Net: Outgoing Message Flow
    
    alt State Synchronization
        R->>R: Serializer.applyPatches()
        Note over R: Encode state changes<br/>Prefix with Protocol.ROOM_STATE_PATCH
        R->>C: client.raw(encodedChanges)
    else Custom Message
        R->>C: client.send(type, message)
        Note over C: Encode with MsgPack<br/>Prefix with Protocol.ROOM_DATA
    else Raw Bytes
        R->>C: client.sendBytes(type, bytes)
    end
    
    C->>W: raw(buffer, options, callback)
    Note over W: May queue if options.afterNextPatch
    
    W->>T: ws.send(buffer)
    T->>Net: Binary frame
```

**Sources:** [packages/core/src/Transport.ts:86-107](), [packages/core/src/serializer/SchemaSerializerDebug.ts:83-84]()

### HTTP Matchmaking Request Flow

```mermaid
sequenceDiagram
    participant C as "Client"
    participant T as "Transport<br/>(HTTP Handler)"
    participant Ctl as "matchMaker.controller"
    participant MM as "MatchMaker"
    participant R as "Room"
    
    Note over C,R: Matchmaking via HTTP POST
    
    C->>T: POST /matchmake/{method}/{roomName}
    Note over C: JSON body with options<br/>Authorization header
    
    T->>T: Parse URL & Headers
    Note over T: Extract method, roomName<br/>Get Bearer token<br/>[uWebSocketsTransport.ts:256-263]()
    
    T->>T: readJson(res, callback)
    Note over T: Read request body<br/>[uWebSocketsTransport.ts:306-345]()
    
    T->>Ctl: invokeMethod(method, roomName, options, authContext)
    Note over Ctl: Validate method in exposedMethods<br/>[controller.ts:47-63]()
    
    alt Invalid Method
        Ctl-->>T: throw ServerError(MATCHMAKE_NO_HANDLER)
        T->>T: writeError(res, error)
        T-->>C: 406 + JSON error
    else Valid Method
        Ctl->>MM: matchMaker[method](roomName, options, authContext)
        MM->>R: Create/Join Room
        R-->>MM: SeatReservation
        MM-->>Ctl: {roomId, sessionId, ...}
        Ctl-->>T: response object
        T-->>C: 200 + JSON response
    end
```

**Sources:** [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:243-303](), [packages/core/src/matchmaker/controller.ts:47-63](), [packages/core/src/Server.ts:339-402]()

---

## WebSocket Connection Establishment

After HTTP matchmaking returns room details, clients establish WebSocket connections with the assigned room:

```mermaid
sequenceDiagram
    participant C as "Client"
    participant T as "Transport<br/>(WebSocket Handler)"
    participant W as "uWebSocketWrapper"
    participant MM as "MatchMaker"
    participant R as "Room"
    
    Note over C,R: WebSocket Connection Phase
    
    C->>T: WebSocket Upgrade<br/>/roomId?sessionId=xxx&_authToken=yyy
    Note over T: upgrade callback<br/>[uWebSocketsTransport.ts:62-86]()
    
    T->>T: Parse Query Params & Headers
    Note over T: Extract sessionId, token<br/>Build AuthContext
    
    T->>T: res.upgrade(userData, ...)
    Note over T: userData contains:<br/>url, searchParams, context
    
    T->>T: open callback
    Note over T: [uWebSocketsTransport.ts:88-91]()
    
    T->>W: new uWebSocketWrapper(rawClient)
    T->>W: Store in clientWrappers WeakMap
    Note over T: [uWebSocketsTransport.ts:162-165]()
    
    T->>MM: matchMaker.getLocalRoomById(roomId)
    MM-->>T: Room instance
    
    alt Seat Reservation Valid
        T->>R: room._onJoin(client, authContext)
        R->>R: onAuth(client, options, authContext)
        R->>R: onJoin(client, options, auth)
        R->>C: Protocol.ROOM_STATE + full state
    else Seat Reservation Expired
        T->>C: client.error(code, message)
        T->>C: client.leave()
    end
```

**Sources:** [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:62-194]()

---

## Message Queuing and Ordering

### afterNextPatch Option

The `ISendOptions` interface provides an `afterNextPatch` flag that allows deferring message delivery until after the next state patch:

```typescript
interface ISendOptions {
  afterNextPatch?: boolean;
}
```

This ensures that custom messages are sent in the correct order relative to state updates, maintaining consistency on the client side.

**Sources:** [packages/core/src/Transport.ts:28-30](), [packages/core/src/Transport.ts:97]()

### Client Message Queue

The `ClientPrivate` interface reveals internal queuing mechanisms:

```typescript
interface ClientPrivate {
  _enqueuedMessages?: any[];
  _afterNextPatchQueue: Array<[string | Client, IArguments]>;
}
```

Messages marked with `afterNextPatch: true` are queued in `_afterNextPatchQueue` and flushed after the next state synchronization patch is sent.

**Sources:** [packages/core/src/Transport.ts:139-144]()

---

## CORS Headers and HTTP Matchmaking

The matchmaking controller defines default CORS headers for HTTP endpoints:

### Default CORS Configuration

```typescript
DEFAULT_CORS_HEADERS: {
  'Access-Control-Allow-Headers': 'Origin, X-Requested-With, Content-Type, Accept, Authorization',
  'Access-Control-Allow-Methods': 'OPTIONS, POST, GET',
  'Access-Control-Allow-Credentials': 'true',
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Max-Age': '2592000',
}
```

### Dynamic Origin Handling

The `getCorsHeaders()` method allows dynamic CORS configuration based on the request:

```typescript
getCorsHeaders(req: IncomingMessage): { [header: string]: string } {
  const origin = (req.headers && req.headers['origin']) || 
                 (req as any).getHeader && (req as any).getHeader('origin');
  return {
    ['Access-Control-Allow-Origin']: origin || "*",
  };
}
```

This enables origin-specific CORS policies while maintaining broad compatibility.

**Sources:** [packages/core/src/matchmaker/controller.ts:13-45]()

---

## Transport-Specific Protocol Handling

### µWebSockets.js Implementation

The `uWebSocketsTransport` demonstrates how protocol messages are handled at the transport layer:

#### Message Reception

```mermaid
graph TB
    subgraph "µWebSockets.js Event Handlers"
        upgrade["upgrade<br/>[62-86]()"]
        open["open<br/>[88-91]()"]
        message["message<br/>[110-113]()"]
        close["close<br/>[97-108]()"]
    end
    
    subgraph "Wrapper Layer"
        wrapper["uWebSocketWrapper"]
        emitMessage["emit('message', Buffer)"]
        emitClose["emit('close', code)"]
    end
    
    subgraph "Client Management"
        clients["clients: RawWebSocketClient[]"]
        wrappers["clientWrappers: WeakMap"]
    end
    
    upgrade --> open
    open --> onConnection["onConnection(rawClient)"]
    onConnection --> wrapper
    onConnection --> clients
    onConnection --> wrappers
    
    message --> emitMessage
    emitMessage --> wrapper
    
    close --> emitClose
    close --> removeClient["spliceOne(clients, index)"]
    close --> deleteWrapper["clientWrappers.delete(ws)"]
```

**Sources:** [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:59-115]()

#### Buffer Handling

Messages received as `ArrayBuffer` from µWebSockets.js are converted to Node.js `Buffer` objects:

```typescript
message: (ws: RawWebSocketClient, message: ArrayBuffer, isBinary: boolean) => {
  // emit 'message' on wrapper
  this.clientWrappers.get(ws)?.emit('message', Buffer.from(message));
}
```

This ensures compatibility with the rest of the Colyseus framework, which expects Buffer instances.

**Sources:** [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:110-113]()

---

## AuthContext and Protocol Flow

The `AuthContext` object carries authentication data through the protocol flow:

```typescript
type AuthContext = {
  token?: string,
  headers: http.IncomingHttpHeaders,
  ip: string | string[];
  req?: http.IncomingMessage;
};
```

### AuthContext Construction

During WebSocket upgrade, the transport builds an `AuthContext`:

```typescript
context: {
  token: searchParams._authToken ?? getBearerToken(req.getHeader('authorization')),
  headers,
  ip: headers['x-real-ip'] ?? headers['x-forwarded-for'] ?? 
      Buffer.from(res.getRemoteAddressAsText()).toString(),
}
```

This context is passed to `room._onJoin(client, authContext)` for authentication and authorization.

**Sources:** [packages/core/src/Transport.ts:19-26](), [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:75-79](), [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:186]()

---

## Latency Simulation

The protocol supports artificial latency injection for testing:

```typescript
public simulateLatency(milliseconds: number) {
  if (this._originalRawSend == null) {
    this._originalRawSend = uWebSocketClient.prototype.raw;
  }

  const originalRawSend = this._originalRawSend;
  uWebSocketClient.prototype.raw = milliseconds <= Number.EPSILON 
    ? originalRawSend 
    : function (...args: any[]) {
        let [buf, ...rest] = args;
        buf = Buffer.from(buf); // copy buffer
        setTimeout(() => originalRawSend.apply(this, [buf, ...rest]), milliseconds);
      };
}
```

This delays all outgoing messages by the specified number of milliseconds, allowing developers to test their game logic under poor network conditions.

**Sources:** [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:147-159](), [packages/core/src/Server.ts:275-298]()

---

## Summary

The Colyseus protocol provides:

1. **Lightweight binary format**: Single-byte opcode + variable payload
2. **Standardized message types**: State synchronization, custom messages, lifecycle events
3. **Error code system**: Consistent error reporting via `ErrorCode` enum
4. **Message ordering**: `afterNextPatch` option ensures correct sequencing
5. **Transport abstraction**: Protocol works across WebSocket, µWebSockets, TCP, etc.
6. **AuthContext flow**: Unified authentication data structure through HTTP and WebSocket phases

The protocol design prioritizes efficiency (binary encoding, delta patches) while maintaining simplicity (opcode + payload) and extensibility (custom message types).

---

# Page: Room System

# Room System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/test/Integration.test.ts
- bundles/colyseus/test/Room.test.ts
- bundles/colyseus/test/RoomIntegration.test.ts
- bundles/colyseus/test/Server.test.ts
- bundles/colyseus/test/Stats.test.ts
- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Protocol.ts
- packages/core/src/Room.ts
- packages/core/src/utils/Utils.ts

</details>



The `Room` class is the fundamental unit of a Colyseus server. Each room instance represents a discrete game session or communication channel, hosting a group of clients, a shared state object, and all message-handling logic. This page gives a structural overview of the `Room` class and maps its major concerns to dedicated subsections.

> This page covers the `Room` class API surface and its relationship to the MatchMaker. For the lifecycle hooks in detail, see [Room Lifecycle](#3.1). For state broadcasting, see [State Management](#3.2). For client properties, see [Client Management](#3.3). For message registration, see [Message Handling](#3.4). For reconnection, see [Room Reconnection](#3.5). For built-in `LobbyRoom` and `QueueRoom`, see [Lobby and Queue Rooms](#3.6).

---

## What Is a Room?

A room is a server-side object that:

- Is created on demand by the **MatchMaker** in response to client join requests.
- Maintains an authoritative **state** object that is automatically synchronized to connected clients at a fixed `patchRate`.
- Provides **lifecycle hooks** (`onCreate`, `onAuth`, `onJoin`, `onLeave`, `onDispose`) that game logic implements by subclassing `Room`.
- Manages a **clock** and optional **simulation interval** for game-loop-style updates.
- Is automatically disposed when all clients leave, if `autoDispose` is `true`.

Room classes are registered with the server via `server.define(name, RoomClass)` and instantiated by the MatchMaker. A running room is never accessed directly by the client — all communication goes through the transport layer.

Sources: [packages/core/src/Room.ts:121-130](), [packages/core/src/MatchMaker.ts:522-625]()

---

## Room Class Structure

The `Room` class is defined in `packages/core/src/Room.ts`. It is generic over a `RoomOptions` type that lets you declare the types of `state`, `metadata`, and `client`:

```typescript
class MyRoom extends Room<{
  state: MyState,
  metadata: { difficulty: string },
  client: MyClient
}> { ... }
```

The three helper types `ExtractRoomState<T>`, `ExtractRoomMetadata<T>`, and `ExtractRoomClient<T>` are used throughout the class to provide typed access to `this.state`, `this.metadata`, and the `clients` array.

**Room Internal State Machine**

The `RoomInternalState` enum governs which operations are legal at a given point in time:

| Constant | Value | Meaning |
|---|---|---|
| `CREATING` | `0` | Room is being initialized; `onCreate` is executing |
| `CREATED` | `1` | Room is active and accepting clients |
| `DISPOSING` | `2` | Room is shutting down |

Sources: [packages/core/src/Room.ts:94-99](), [packages/core/src/Room.ts:121-125]()

---

## Key Properties at a Glance

| Property | Type | Default | Purpose |
|---|---|---|---|
| `roomId` | `string` | auto (9-char nanoid) | Unique identifier; settable only during `onCreate` |
| `roomName` | `string` | — | Name registered via `define()` |
| `clients` | `ClientArray` | `[]` | Array of connected clients |
| `state` | `ExtractRoomState<T>` | — | Synchronized game state |
| `presence` | `Presence` | scoped | Pub/sub and shared storage |
| `clock` | `ClockTimer` | started | Room-scoped timer; drives `setTimeout`/`setInterval` |
| `patchRate` | `number \| null` | `50` ms (20 fps) | How often state patches are sent to clients |
| `maxClients` | `number` | `Infinity` | Auto-locks room when reached |
| `autoDispose` | `boolean` | `true` | Dispose room when last client leaves |
| `seatReservationTimeout` | `number` | `15` s | How long a reserved seat is held before expiry |
| `maxMessagesPerSecond` | `number` | `Infinity` | Rate limit per client; exceeding disconnects the client |
| `metadata` | `ExtractRoomMetadata<T>` | — | Exposed to MatchMaker for filtering/sorting |
| `messages` | `Messages<this>` | — | Declarative message handler map (alternative to `onMessage`) |

Sources: [packages/core/src/Room.ts:178-256](), [packages/core/src/Room.ts:37-41]()

---

## Architecture: Room in Context

**Room creation and client join flow**

```mermaid
sequenceDiagram
    participant "Client SDK" as SDK
    participant "MatchMaker (HTTP)" as MM
    participant "Room Instance" as Room
    participant "Transport (WebSocket)" as WS

    SDK->>"MatchMaker (HTTP)": "POST /matchmake/joinOrCreate/:roomName"
    "MatchMaker (HTTP)"->>"Room Instance": "handleCreateRoom() → new RoomClass()"
    "Room Instance"->>"Room Instance": "__init() → onCreate(options)"
    "MatchMaker (HTTP)"->>SDK: "ISeatReservation {roomId, sessionId}"
    SDK->>"Transport (WebSocket)": "WebSocket connect /:processId/:roomId?sessionId=..."
    "Transport (WebSocket)"->>"Room Instance": "_onJoin(client, authContext)"
    "Room Instance"->>"Room Instance": "onAuth() → onJoin()"
    "Room Instance"->>SDK: "Protocol.JOIN_ROOM + state handshake"
```

Sources: [packages/core/src/MatchMaker.ts:522-625](), [packages/core/src/Room.ts:1088-1150]()

---

**Room class and its subsystem relationships**

```mermaid
classDiagram
    class Room {
        +roomId string
        +roomName string
        +clients ClientArray
        +state ExtractRoomState
        +presence Presence
        +clock ClockTimer
        +patchRate number
        +maxClients number
        +autoDispose boolean
        +onCreate(options)
        +onAuth(client, options, context)
        +onJoin(client, options, auth)
        +onLeave(client, code)
        +onDispose()
        +onMessage(type, callback)
        +onMessageBytes(type, callback)
        +broadcast(type, message, options)
        +allowReconnection(client, timeout)
        +lock()
        +unlock()
        +disconnect(closeCode)
        +setMatchmaking(updates)
    }

    class ClientArray {
        +length number
        +getById(sessionId) Client
    }

    class Serializer {
        <<interface>>
        +applyPatches(clients, state)
        +getFullState(client)
        +reset(newState)
    }

    class SchemaSerializer {
        +applyPatches(clients, state)
    }

    class ClockTimer {
        +tick()
        +setTimeout(fn, delay)
        +setInterval(fn, delay)
    }

    class Presence {
        <<interface>>
        +subscribe(topic, callback)
        +publish(topic, data)
    }

    class IRoomCache {
        +roomId string
        +name string
        +processId string
        +locked boolean
        +maxClients number
        +metadata any
    }

    Room --> "1" ClientArray : "clients"
    Room --> "1" Serializer : "_serializer"
    Room --> "1" ClockTimer : "clock"
    Room --> "1" Presence : "presence"
    Room --> "1" IRoomCache : "_listing"
    SchemaSerializer ..|> Serializer
```

Sources: [packages/core/src/Room.ts:175-280](), [packages/core/src/Room.ts:276]()

---

## Room Lifecycle Overview

The room progresses through hooks in a defined order. Each hook may be `async`.

**Room lifecycle hook sequence**

```mermaid
flowchart TD
    A["matchMaker.handleCreateRoom()"] --> B["new RoomClass()"]
    B --> C["room.__init()"]
    C --> D["onCreate(options)"]
    D --> E{"Client connects\nvia WebSocket"}
    E --> F["onAuth(client, options, context)"]
    F --> G{"auth result\ntruthy?"}
    G -- "No" --> H["reject client"]
    G -- "Yes" --> I["onJoin(client, options, auth)"]
    I --> J["client is JOINED"]
    J --> K{"client disconnects"}
    K --> L["onDrop() or onLeave()"]
    L --> M{"allowReconnection\ncalled?"}
    M -- "Yes" --> N["wait for reconnect\nor timeout"]
    N -- "reconnected" --> O["onReconnect(client)"]
    N -- "timeout/reject" --> P["onLeave() runs"]
    M -- "No" --> P
    P --> Q{"last client\n+ autoDispose?"}
    Q -- "Yes" --> R["onDispose()"]
    R --> S["room removed from MatchMaker"]
```

See [Room Lifecycle](#3.1) for hook semantics, error handling, and the `autoDispose` timeout.

Sources: [packages/core/src/Room.ts:449-571](), [packages/core/src/MatchMaker.ts:558-622]()

---

## Declaring a Room

There are two styles for registering message handlers:

**Imperative style** — calling `this.onMessage()` inside `onCreate`:

```typescript
// packages/core/src/Room.ts — onMessage() overloads at line 967-1009
this.onMessage("move", (client, message) => { ... });
this.onMessage("shoot", z.object({ x: z.number() }), (client, msg) => { ... });
```

**Declarative style** — using the `messages` property map:

```typescript
// packages/core/src/Room.ts — messages binding at line 382-400
messages = {
  move: (client, message) => { ... },
  shoot: validate(z.object({ x: z.number() }), (client, msg) => { ... }),
  _: (client, type, message) => { ... },  // wildcard fallback
};
```

The `_` key in `messages` maps to the `'*'` wildcard handler. The `validate()` helper (exported from `packages/core/src/Room.ts`) wraps a StandardSchema with a typed handler.

Sources: [packages/core/src/Room.ts:86-92](), [packages/core/src/Room.ts:382-400]()

---

## Room Registration and MatchMaker Integration

Rooms are registered with `matchMaker.defineRoomType()` (called internally by `server.define()`). This stores a `RegisteredHandler` keyed by the room name. When a client initiates matchmaking, the MatchMaker:

1. Selects a process to host the room (via `selectProcessIdToCreateRoom`).
2. Calls `handleCreateRoom(roomName, clientOptions)`, which instantiates the class, calls `__init()`, then `onCreate()`.
3. Stores the room's `IRoomCache` listing in the Driver for future matchmaking queries.
4. Returns an `ISeatReservation` to the client.

The room is then referenced both in the local `rooms` map and in the distributed Driver store.

**MatchMaker to Room binding**

```mermaid
flowchart LR
    subgraph "MatchMaker Module (MatchMaker.ts)"
        direction TB
        H["handlers: Record<string, RegisteredHandler>"]
        R["rooms: Record<roomId, Room>"]
        D["driver: MatchMakerDriver"]
    end

    subgraph "Room Instance (Room.ts)"
        direction TB
        RI["Room._listing: IRoomCache"]
        RE["Room._events: EventEmitter"]
    end

    H -- "new handler.klass()" --> RI
    R -- "rooms[roomId] = room" --> RI
    D -- "driver.persist(_listing)" --> RI
    RE -- "lock / unlock / join / leave / dispose" --> R
```

Sources: [packages/core/src/MatchMaker.ts:35-37](), [packages/core/src/MatchMaker.ts:522-625](), [packages/core/src/MatchMaker.ts:389-409]()

---

## Matchmaking Listing: `setMatchmaking()`

Once a room is `CREATED`, its matchmaking listing can be updated with `setMatchmaking()`, which performs a single `driver.update()` call:

```typescript
await this.setMatchmaking({
  metadata: { difficulty: "hard" },
  private: false,
  locked: false,
  maxClients: 10,
});
```

Convenience methods `setMetadata()` and `setPrivate()` also exist. Assigning `this.metadata` directly is only valid during `onCreate()`.

Sources: [packages/core/src/Room.ts:744-824](), [packages/core/src/Room.ts:140-165]()

---

## Room Dispose and `autoDispose`

When `autoDispose` is `true` (default), the room automatically emits `dispose` when the last client leaves and all `onLeave` promises resolve. The `disconnect(closeCode?)` method can also forcibly tear down a room.

The `_autoDisposeTimeout` is first set to `seatReservationTimeout` (15 s) at room creation. If no client successfully joins within that window, the room disposes itself. This guards against orphaned rooms when no client ever completes the join handshake.

Sources: [packages/core/src/Room.ts:196-198](), [packages/core/src/Room.ts:1051-1086](), [packages/core/src/Room.ts:402-403]()

---

## Subsection Map

| Topic | Subsection |
|---|---|
| `onCreate`, `onAuth`, `onJoin`, `onLeave`, `onDispose` hooks, `autoDispose` | [Room Lifecycle](#3.1) |
| `room.state`, `patchRate`, `broadcastPatch()`, `clock` | [State Management](#3.2) |
| `Client` interface, `ClientArray`, `client.send()`, `client.leave()`, `maxClients` | [Client Management](#3.3) |
| `onMessage()`, `onMessageBytes()`, `broadcast()`, `messages`, Zod validation, `maxMessagesPerSecond` | [Message Handling](#3.4) |
| `allowReconnection()`, reconnection tokens, `onDrop`, `seatReservationTimeout` | [Room Reconnection](#3.5) |
| `LobbyRoom`, `QueueRoom` | [Lobby and Queue Rooms](#3.6) |

---

# Page: Room Lifecycle

# Room Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/test/Integration.test.ts
- bundles/colyseus/test/Room.test.ts
- bundles/colyseus/test/RoomIntegration.test.ts
- bundles/colyseus/test/Server.test.ts
- bundles/colyseus/test/Stats.test.ts
- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Protocol.ts
- packages/core/src/Room.ts
- packages/core/src/utils/Utils.ts
- packages/example/src/MyRoom.ts
- packages/example/src/app.config.ts
- packages/example/src/sdk_fullstack_types.ts

</details>



## Purpose and Scope

This document details the complete lifecycle of a Room instance in Colyseus, covering the internal state transitions and lifecycle hooks that execute during room creation, client connections, disconnections, and disposal. This page focuses specifically on the lifecycle mechanics and hook execution order.

For state synchronization details, see [State Management](#3.2). For client-specific operations and properties, see [Client Management](#3.3). For message handling patterns, see [Message Handling](#3.4). For reconnection mechanisms, see [Room Reconnection](#3.5).

## Lifecycle States

Rooms maintain an internal state tracked by the `RoomInternalState` enum, which governs what operations are permitted:

| State | Value | Description |
|-------|-------|-------------|
| `CREATING` | 0 | Room is being initialized, `onCreate()` is in progress |
| `CREATED` | 1 | Room is active and can accept clients |
| `DISPOSING` | 2 | Room is shutting down, no new clients allowed |

The `_internalState` property on the Room instance tracks this state. Many operations check this state to prevent invalid transitions (e.g., you cannot call `disconnect()` during `onCreate()`).

**Sources:** [packages/core/src/Room.ts:36-40](), [packages/core/src/Room.ts:166]()

## Room Creation Flow

```mermaid
sequenceDiagram
    participant MM as "MatchMaker"
    participant H as "RegisteredHandler"
    participant R as "Room Instance"
    participant D as "Driver"
    
    Note over MM,D: Room Definition Phase
    MM->>H: defineRoomType(name, class, options)
    H-->>MM: RegisteredHandler instance
    
    Note over MM,D: Room Creation Phase
    MM->>MM: selectProcessIdToCreateRoom()
    MM->>MM: handleCreateRoom(roomName, options)
    MM->>H: new handler.klass()
    H-->>MM: Room instance
    
    MM->>R: roomId = generateId()
    MM->>R: __init()
    activate R
    Note over R: Initialize property getters/setters<br/>Start clock<br/>Set patchRate interval
    R-->>MM: 
    deactivate R
    
    MM->>R: roomName = name
    MM->>R: presence = presence
    MM->>D: createInstance({name, processId})
    D-->>MM: RoomCache listing
    MM->>R: listing = RoomCache
    
    MM->>R: onCreate(options)
    activate R
    Note over R: User-defined initialization<br/>Set state<br/>Configure room
    R-->>MM: 
    deactivate R
    
    MM->>R: _internalState = CREATED
    MM->>R: listing.save()
    
    Note over MM,D: Subscribe to IPC channels<br/>Emit 'create' event
```

**Room Creation Process:**

### 1. Room Type Registration

Room types are registered via `matchMaker.defineRoomType()`, which creates a `RegisteredHandler` that wraps the Room class and stores default options.

**Sources:** [packages/core/src/MatchMaker.ts:380-399]()

### 2. Instance Creation

When a room needs to be created (via `create()`, `joinOrCreate()`, etc.), the MatchMaker calls `handleCreateRoom()`:

1. **Instantiate Room:** `new handler.klass()` creates the room instance
2. **Generate ID:** Assigns a unique `roomId` (9 characters by default)
3. **Initialize Internal Properties:** `room['__init']()` sets up internal state management

**Sources:** [packages/core/src/MatchMaker.ts:510-530]()

### 3. Internal Initialization (`__init`)

The `__init()` method configures property getters/setters for key room properties:

- **`state`:** Automatically detects Schema types and sets appropriate serializer
- **`maxClients`:** Dynamically locks/unlocks room based on capacity
- **`autoDispose`:** Controls automatic disposal when empty
- **`patchRate`:** Manages the state broadcast interval (default 50ms)

This method also:
- Starts the room's `Clock` instance
- Initializes the patch interval timer
- Sets up auto-dispose timeout

**Sources:** [packages/core/src/Room.ts:194-289]()

### 4. User-Defined Creation (`onCreate`)

After internal initialization, the user's `onCreate()` hook is called with any options passed during matchmaking. This is where developers:
- Initialize room state (`this.state = new MyState()`)
- Set room configuration (`this.maxClients = 4`)
- Set up simulation intervals
- Configure metadata

The `onCreate()` hook can be synchronous or return a Promise. If it throws an error, the room creation fails and the error propagates to the client.

**Sources:** [packages/core/src/Room.ts:334](), [packages/core/src/MatchMaker.ts:548-559]()

### 5. Finalization

Once `onCreate()` completes successfully:
1. Internal state transitions to `CREATED`
2. Room metadata is saved to the driver
3. IPC subscription is established for remote calls
4. Event listeners are attached for lock/unlock/join/leave/dispose
5. Room becomes visible in matchmaking queries (unless marked private)

**Sources:** [packages/core/src/MatchMaker.ts:561-607]()

## Client Connection Flow

```mermaid
sequenceDiagram
    participant C as "Client"
    participant T as "Transport"
    participant MM as "MatchMaker"
    participant R as "Room"
    
    Note over C,R: Matchmaking Phase
    C->>MM: joinOrCreate(name, options)
    MM->>R: _reserveSeat(sessionId, options)
    R->>R: reservedSeats[sessionId] = [options, null, false, false]
    R->>MM: SeatReservation{sessionId, room}
    MM-->>C: {roomId, sessionId}
    
    Note over C,R: WebSocket Connection Phase
    C->>T: Connect to /roomId?sessionId=xxx
    T->>R: _onJoin(client, authContext)
    activate R
    
    alt Static onAuth defined
        R->>R: Room.onAuth(token, options, context)
        alt Auth fails
            R-->>C: Close connection (AUTH_FAILED)
        end
    end
    
    R->>R: Mark seat as consumed
    R->>R: reservedSeats[sessionId][2] = true
    
    alt Instance onAuth defined
        R->>R: onAuth(client, options, context)
        alt Auth fails
            R->>R: Delete seat reservation
            R-->>C: Close connection (AUTH_FAILED)
        end
        R->>R: client.auth = result
    end
    
    R->>R: clients.push(client)
    R->>R: onJoin(client, options, auth)
    
    alt onJoin fails
        R->>R: Call _onLeave(client)
        R-->>C: Close connection with error
    end
    
    R->>R: Delete reservedSeats[sessionId]
    R->>R: _events.emit('join', client)
    R->>C: Protocol.JOIN_ROOM + reconnectionToken
    R->>C: Full state snapshot
    
    deactivate R
    
    Note over C,R: Active Session
    C->>R: Protocol.JOIN_ROOM (acknowledgement)
    R->>R: client.state = ClientState.JOINED
    Note over R: Client can now receive patches<br/>and send messages
```

**Client Join Process:**

### 1. Seat Reservation

Before a WebSocket connection is established, the MatchMaker reserves a seat via `_reserveSeat()`:
- Creates an entry in `reservedSeats[sessionId]` with join options
- Increments client count in the room cache
- Starts a timeout (default 15 seconds) to expire the reservation

This reservation ensures the room doesn't exceed `maxClients` even with concurrent join requests.

**Sources:** [packages/core/src/Room.ts:983-1017](), [packages/core/src/MatchMaker.ts:714-765]()

### 2. Authentication (`onAuth`)

Colyseus supports two authentication patterns:

**Static Authentication (Recommended):**
Executes before WebSocket upgrade, during HTTP matchmaking:
```typescript
static async onAuth(token: string, options: any, context: AuthContext): Promise<any> {
  // Verify token, return user data or throw error
  return userData;
}
```

**Instance Authentication (Legacy):**
Executes after WebSocket connection, during `_onJoin()`:
```typescript
async onAuth(client: Client, options: any, context: AuthContext): Promise<any> {
  // Verify client, return auth data or throw error
  return authData;
}
```

If authentication fails (returns `false` or throws), the connection is rejected and the seat reservation is removed.

**Sources:** [packages/core/src/Room.ts:353-367](), [packages/core/src/Room.ts:756-773](), [packages/core/src/MatchMaker.ts:767-776]()

### 3. Join Hook (`onJoin`)

Once authenticated, `onJoin()` is called with the client instance and join options:

```typescript
async onJoin(client: Client, options: any, auth: any): Promise<void> {
  // Initialize client-specific data
  // Assign client to teams, etc.
}
```

**Important behaviors:**
- Client is added to `this.clients` array **before** `onJoin()` executes
- If client disconnects during async `onJoin()`, the hook still completes but `onLeave()` is called afterward
- Errors thrown here propagate to the client as join failures
- Seat reservation is deleted after successful `onJoin()`

**Sources:** [packages/core/src/Room.ts:335](), [packages/core/src/Room.ts:793-807]()

### 4. Connection Finalization

After `onJoin()` succeeds:
1. Client receives `Protocol.JOIN_ROOM` message with `reconnectionToken`
2. Client acknowledges by sending `Protocol.JOIN_ROOM` back
3. Client state transitions to `ClientState.JOINED`
4. Full state snapshot is sent to the client
5. Message handlers are bound to client connection
6. `'join'` event is emitted on the room

**Sources:** [packages/core/src/Room.ts:825-841](), [packages/core/src/Room.ts:1131-1146]()

## Client Disconnection Flow

```mermaid
sequenceDiagram
    participant C as "Client"
    participant T as "Transport"
    participant R as "Room"
    
    alt Client-initiated leave
        C->>R: Protocol.LEAVE_ROOM
        R->>R: _forciblyCloseClient(client)
    else Connection lost
        T->>R: 'close' event
        R->>R: client.ref['onleave'] callback
    end
    
    activate R
    R->>R: _onLeave(client, code)
    R->>R: client.state = ClientState.LEAVING
    R->>R: clients.delete(client)
    
    alt onLeave defined
        R->>R: #_onLeaveConcurrent++
        R->>R: onLeave(client, consented)
        activate R
        Note over R: User cleanup logic<br/>Optional: allowReconnection()
        deactivate R
        R->>R: #_onLeaveConcurrent--
    end
    
    alt Reconnection setup
        R->>R: Keep seat reserved
        Note over R: Wait for reconnection<br/>or timeout
    else No reconnection
        R->>R: _onAfterLeave(client)
        R->>R: _decrementClientCount()
        R->>R: _events.emit('leave', client)
        
        alt autoDispose && clients.length == 0
            R->>R: _disposeIfEmpty()
            R->>R: _events.emit('dispose')
        end
    end
    
    deactivate R
```

**Client Leave Process:**

### 1. Leave Trigger

A client disconnect can be triggered by:
- **Client-initiated:** Client sends `Protocol.LEAVE_ROOM`
- **Server-initiated:** Server calls `client.leave(code)`
- **Connection loss:** WebSocket 'close' event fires
- **Room shutdown:** `disconnect()` called on room

**Sources:** [packages/core/src/Room.ts:1147-1148](), [packages/core/src/Room.ts:1153-1162]()

### 2. Internal Leave Handling (`_onLeave`)

The `_onLeave()` method orchestrates the disconnect:

1. **State transition:** Client state becomes `ClientState.LEAVING`
2. **Remove from array:** Client is removed from `this.clients`
3. **Concurrency tracking:** `#_onLeaveConcurrent` is incremented to track simultaneous leaves

**Sources:** [packages/core/src/Room.ts:1164-1186]()

### 3. User Leave Hook (`onLeave`)

The `onLeave()` hook receives:
- **client:** The leaving client instance
- **consented:** `true` if client called `.leave()`, `false` if connection was lost

```typescript
async onLeave(client: Client, consented: boolean): Promise<void> {
  if (!consented) {
    // Connection lost - might want to allow reconnection
    await this.allowReconnection(client, 30);
  }
  // Cleanup client data
}
```

**Key behaviors:**
- Called **after** client is removed from `this.clients`
- `allowReconnection()` can be called here to enable reconnection (see [Room Reconnection](#3.5))
- Errors are caught and logged but don't prevent disposal
- Concurrent `onLeave()` calls are tracked via `#_onLeaveConcurrent`

**Sources:** [packages/core/src/Room.ts:336](), [packages/core/src/Room.ts:1175-1186]()

### 4. Post-Leave Cleanup

After `onLeave()` completes (if no reconnection is pending):

1. **Decrement client count:** Room cache updated
2. **Emit 'leave' event:** Handlers can react to client departure
3. **Auto-unlock:** If room was auto-locked at max capacity, it unlocks
4. **Auto-dispose check:** If `autoDispose = true` and no clients remain, disposal is triggered

**Sources:** [packages/core/src/Room.ts:1200-1208](), [packages/core/src/Room.ts:1224-1246]()

## Room Disposal Flow

```mermaid
sequenceDiagram
    participant R as "Room"
    participant C as "Clients"
    participant MM as "MatchMaker"
    
    alt Auto-disposal trigger
        Note over R: Last client left<br/>autoDispose = true
        R->>R: _disposeIfEmpty()
    else Manual disconnect
        R->>R: disconnect(closeCode)
    end
    
    R->>R: _internalState = DISPOSING
    R->>R: listing.remove()
    R->>R: Reject pending reconnections
    
    alt Has connected clients
        loop For each client
            R->>C: _forciblyCloseClient(client, code)
            C->>R: _onLeave(client, code)
            Note over R: Wait for onLeave() to complete
        end
    end
    
    R->>R: _events.emit('dispose')
    activate R
    
    R->>R: _dispose()
    R->>R: listing.remove()
    
    alt onDispose defined
        R->>R: onDispose()
        Note over R: User cleanup logic
    end
    
    R->>R: Clear patch interval
    R->>R: Clear simulation interval
    R->>R: clock.clear() & clock.stop()
    
    deactivate R
    
    R->>MM: stats.local.roomCount--
    R->>MM: Unsubscribe IPC channel
    MM->>MM: Delete rooms[roomId]
    
    R->>R: _events.emit('disconnect')
    Note over R: Room fully disposed
```

**Room Disposal Process:**

### 1. Disposal Triggers

Room disposal can be initiated by:

**Auto-disposal:**
- Last client disconnects
- `autoDispose = true` (default)
- No pending reconnections
- No concurrent `onLeave()` calls in progress

**Manual disconnect:**
- Calling `room.disconnect(closeCode)`
- Graceful shutdown (`onBeforeShutdown()` → `disconnect()`)

**Sources:** [packages/core/src/Room.ts:1019-1033](), [packages/core/src/Room.ts:660-695]()

### 2. Disconnect Clients

When `disconnect()` is called:

1. **State check:** Prevents multiple calls (returns resolved promise if already disposing)
2. **State transition:** `_internalState = DISPOSING`
3. **Remove from matchmaking:** `listing.remove()` hides room from queries
4. **Reject reconnections:** All pending `allowReconnection()` promises are rejected
5. **Close connections:** Each client's connection is closed via `_forciblyCloseClient()`

The method returns a Promise that resolves after all clients have disconnected and their `onLeave()` hooks complete.

**Sources:** [packages/core/src/Room.ts:660-695]()

### 3. Internal Disposal (`_dispose`)

Once all clients are gone, the `'dispose'` event triggers `_dispose()`:

1. **Call user hook:** `onDispose()` is invoked (if defined)
2. **Clear intervals:** Patch rate and simulation intervals are stopped
3. **Stop clock:** All scheduled timeouts/intervals are cleared
4. **Return user data:** Awaits and returns any data from `onDispose()`

**Sources:** [packages/core/src/Room.ts:1035-1065]()

### 4. User Disposal Hook (`onDispose`)

The `onDispose()` hook is the final lifecycle method called:

```typescript
async onDispose(): Promise<void> {
  // Save final state to database
  // Release external resources
  // Log analytics
}
```

**Key behaviors:**
- Called after all clients have left
- All intervals/timeouts are still active when this runs
- Can return a Promise for async cleanup
- Errors are caught and logged but don't prevent final cleanup

**Sources:** [packages/core/src/Room.ts:337](), [packages/core/src/MatchMaker.ts:967-999]()

### 5. Final Cleanup

After `onDispose()` completes:

1. **Update stats:** `stats.local.roomCount` decremented
2. **Unsubscribe IPC:** Remote call channel is closed
3. **Remove reference:** Room deleted from MatchMaker's `rooms` registry
4. **Emit 'disconnect':** Final event signaling complete disposal

**Sources:** [packages/core/src/MatchMaker.ts:967-999]()

## Exception Handling

Colyseus provides an optional unified exception handler that wraps all lifecycle methods and timed events.

### Enabling Exception Handling

Define the `onUncaughtException` method on your room:

```typescript
class MyRoom extends Room {
  onUncaughtException(error: RoomException, methodName: string): void {
    console.error(`Error in ${methodName}:`, error);
    // Log to monitoring service
    // Optionally disconnect clients
  }
}
```

When this method is present, the Room constructor automatically wraps these methods in try/catch:
- `onCreate`, `onAuth`, `onJoin`, `onLeave`, `onDispose`
- `onMessage` handlers
- `clock.setTimeout` and `clock.setInterval` callbacks
- `setSimulationInterval` callback

**Sources:** [packages/core/src/Room.ts:185-188](), [packages/core/src/Room.ts:351](), [packages/core/src/Room.ts:1248-1279]()

### Exception Types

Each lifecycle context receives a specific exception type:

| Exception Class | Used In | Additional Properties |
|----------------|---------|----------------------|
| `OnCreateException` | `onCreate()` | - |
| `OnAuthException` | `onAuth()` | - |
| `OnJoinException` | `onJoin()` | - |
| `OnLeaveException` | `onLeave()` | - |
| `OnDisposeException` | `onDispose()` | - |
| `OnMessageException` | `onMessage()` | `messageType` |
| `SimulationIntervalException` | `setSimulationInterval()` | - |
| `TimedEventException` | `setTimeout/setInterval` | `methodName` ('setTimeout' or 'setInterval') |

All exception types extend `RoomException`, which includes:
- `error`: The original thrown error
- `room`: Reference to the Room instance
- `methodName`: The lifecycle method that threw

**Sources:** [packages/core/src/errors/RoomExceptions.ts](), [packages/core/src/Room.ts:1248-1279]()

### Wrapper Implementation

The wrapper is implemented via `wrapTryCatch()` utility, which:
1. Wraps the original function
2. Catches any errors
3. Creates appropriate exception instance
4. Calls `onUncaughtException()` with the exception
5. Re-throws if necessary (for `onCreate`/`onAuth`/`onJoin` to properly reject)

**Sources:** [packages/core/src/utils/Utils.ts](), [packages/core/src/Room.ts:1248-1279]()

## Complete Lifecycle Overview

```mermaid
stateDiagram-v2
    [*] --> CREATING: matchMaker.createRoom()
    
    CREATING --> Initializing: new Room()
    Initializing --> Initializing: __init()
    Initializing --> CreatingUser: roomName, presence, listing
    
    CreatingUser --> CREATED: onCreate() succeeds
    CreatingUser --> [*]: onCreate() fails
    
    CREATED --> CREATED: _onJoin()<br/>onAuth()<br/>onJoin()
    CREATED --> CREATED: _onLeave()<br/>onLeave()
    
    CREATED --> CheckDisposal: Client leaves
    CheckDisposal --> CREATED: Has clients or<br/>autoDispose=false
    CheckDisposal --> DISPOSING: Empty and<br/>autoDispose=true
    
    CREATED --> DISPOSING: disconnect()
    
    DISPOSING --> DisposingClients: Close all clients
    DisposingClients --> DisposingClients: _onLeave() for each
    DisposingClients --> FinalCleanup: All clients gone
    
    FinalCleanup --> FinalCleanup: _dispose()
    FinalCleanup --> FinalCleanup: onDispose()
    FinalCleanup --> FinalCleanup: Clear intervals
    FinalCleanup --> [*]: Remove from MatchMaker
```

**Sources:** [packages/core/src/Room.ts](), [packages/core/src/MatchMaker.ts:510-607](), [packages/core/src/MatchMaker.ts:967-999]()

## Lifecycle Hook Execution Order

The following table summarizes when each lifecycle hook is called and what state the room is in:

| Hook | Internal State | Client State | Can Throw? | Async Supported? | Called When |
|------|---------------|--------------|------------|------------------|-------------|
| `onCreate(options)` | `CREATING` | N/A | Yes (rejects creation) | Yes | Room instance created |
| `Room.onAuth(token, options, context)` (static) | `CREATING` or `CREATED` | N/A | Yes (rejects join) | Yes | Before seat reservation (HTTP) |
| `onAuth(client, options, context)` (instance) | `CREATED` | `JOINING` | Yes (rejects join) | Yes | After WebSocket connection |
| `onJoin(client, options, auth)` | `CREATED` | `JOINING` | Yes (rejects join) | Yes | After authentication succeeds |
| `onLeave(client, consented)` | `CREATED` or `DISPOSING` | `LEAVING` | No (caught & logged) | Yes | Client disconnects |
| `onMessage(client, message)` | `CREATED` | `JOINED` | Optional (see Exception Handling) | Yes | Client sends message |
| `onBeforePatch(state)` | `CREATED` | N/A | Optional | Yes | Before each state patch |
| `onBeforeShutdown()` | `CREATED` | N/A | No | No | Graceful shutdown initiated |
| `onDispose()` | `DISPOSING` | N/A | No (caught & logged) | Yes | Room is being removed |

**Sources:** [packages/core/src/Room.ts:333-397](), [packages/core/src/Room.ts:1248-1279]()

## Special Lifecycle Scenarios

### Early Disconnection During onJoin

If a client disconnects while `onJoin()` is executing (async):
1. Client's `state` is set to `ClientState.LEAVING`
2. `onJoin()` completes its execution
3. After `onJoin()` returns, an "early_leave" error is thrown
4. `_onLeave()` is called immediately
5. `onLeave()` hook is invoked

This ensures `onLeave()` always runs after `onJoin()` completes, maintaining proper cleanup order.

**Sources:** [packages/core/src/Room.ts:797-820](), [bundles/colyseus/test/Integration.test.ts:1286-1380]()

### onCreate Failure

If `onCreate()` throws an error:
1. Error is caught by MatchMaker
2. Room instance is not registered in MatchMaker
3. Error propagates to the matchmaking client
4. Room object is garbage collected (no disposal needed)

**Sources:** [packages/core/src/MatchMaker.ts:548-559]()

### Disconnect During onCreate

Calling `disconnect()` during `onCreate()` throws an error:
```
Error: cannot disconnect during onCreate()
```

This prevents inconsistent state where a room might be partially created.

**Sources:** [packages/core/src/Room.ts:666](), [bundles/colyseus/test/Integration.test.ts:1001-1021]()

### Concurrent onLeave Calls

The `#_onLeaveConcurrent` counter tracks simultaneous `onLeave()` executions. This is checked during auto-disposal to ensure no leave hooks are still running before disposing the room.

**Sources:** [packages/core/src/Room.ts:79](), [packages/core/src/Room.ts:1177-1184](), [packages/core/src/Room.ts:1020-1026]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/publish_and_release.yml
- bundles/colyseus/test/Integration.test.ts
- bundles/colyseus/test/Room.test.ts
- bundles/colyseus/test/RoomIntegration.test.ts
- bundles/colyseus/test/Server.test.ts
- bundles/colyseus/test/Stats.test.ts
- packages/core/CHANGELOG.md
- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Protocol.ts
- packages/core/src/Room.ts
- packages/core/src/serializer/SchemaSerializer.ts
- packages/core/src/utils/Utils.ts
- packages/playground/CHANGELOG.md
- packages/transport/uwebsockets-transport/CHANGELOG.md

</details>



This page covers how room state is declared, how it triggers serializer setup, how the patch cycle sends state updates to connected clients, and how the clock timer interacts with that cycle. For a deeper look at the binary encoding and patch format sent over the wire, see [State Synchronization](#5). For the `SchemaSerializer` internals and view filtering, see [SchemaSerializer](#5.1).

---

## The `state` Property

A room's shared state lives on `Room.state`. It is declared as a plain class property and is upgraded at initialization time into a managed getter/setter pair by the `__init()` internal method.

**Declaration pattern** (two equivalent styles):

```typescript
// Property assignment style (modern)
class MyRoom extends Room<{ state: MyState }> {
  state = new MyState();
}

// setState() call inside onCreate() (legacy, still supported)
class MyRoom extends Room {
  onCreate() {
    this.setState(new MyState());
  }
}
```

`setState()` at [packages/core/src/Room.ts:666-668]() is now a thin alias for `this.state = newState`.

### Setter Logic and Serializer Selection

When `room.state` is assigned, the setter in `__init()` at [packages/core/src/Room.ts:319-329]() performs two actions:

1. **Detects the state type.** If the value carries `Symbol.metadata` or the `$changes` symbol (both set by `@colyseus/schema` v4+), it installs a `SchemaSerializer`. If the state carries a `_definition` key from the older schema v2 API, an error is thrown.
2. **Resets the serializer.** Calls `this._serializer.reset(newState)`, which initializes the encoder and calculates whether the state has per-client filters.

**Serializer Selection Diagram**

```mermaid
flowchart TD
    A["room.state = newState"] --> B{"newState has Symbol.metadata\nor newState[$changes]?"}
    B -- "yes" --> C["setSerializer(new SchemaSerializer())"]
    B -- "no (_definition key)" --> D["throw Error (schema v2 not supported)"]
    B -- "no ($changes undefined)" --> E["throw Error (multiple schema versions)"]
    C --> F["_serializer.reset(newState)"]
    F --> G["Encoder initialized\nhasFilters detected"]
```

Sources: [packages/core/src/Room.ts:319-329](), [packages/core/src/serializer/SchemaSerializer.ts:29-39]()

---

## The Patch Cycle

Colyseus sends state diffs (patches) to clients on a recurring timer. The key property is `patchRate`.

### `patchRate`

| Property | Default | Unit |
|---|---|---|
| `room.patchRate` | `50` | milliseconds |

Computed from `DEFAULT_PATCH_RATE = 1000 / 20` at [packages/core/src/Room.ts:37](), which targets 20 patches per second.

The `patchRate` setter at [packages/core/src/Room.ts:354-371]() manages a `setInterval` that calls `broadcastPatch()`:

- Clears any existing patch interval.
- If `milliseconds` is non-null and non-zero, schedules `broadcastPatch()` at the given rate.
- If `patchRate` is set to `0` or `null` **and** no simulation interval is running, a fallback interval runs at `DEFAULT_SIMULATION_INTERVAL` (16.66ms) to keep `room.clock` ticking.

Setting `patchRate = null` disables automatic patch broadcasting entirely, which is useful when you want to call `broadcastPatch()` manually or drive it from `setSimulationInterval`.

### `broadcastPatch()`

Defined at [packages/core/src/Room.ts:922-941]():

1. Calls `this.onBeforePatch(this.state)` if that hook is implemented.
2. Ticks `this.clock` (only if no simulation interval is running—the sim interval ticks the clock itself).
3. Returns early if `this.state` is not set.
4. Calls `this._serializer.applyPatches(this.clients, this.state)`, which encodes changes and dispatches them to each connected client.
5. Drains the `_afterNextPatchQueue` (messages queued with `afterNextPatch: true`).

**Patch Cycle Flow**

```mermaid
sequenceDiagram
    participant "patchInterval (setInterval)" as PI
    participant "Room.broadcastPatch()" as BP
    participant "Room.onBeforePatch()" as OBP
    participant "Clock.tick()" as CK
    participant "SchemaSerializer.applyPatches()" as AP
    participant "Client.raw()" as CR

    PI->>BP: fires every patchRate ms
    BP->>OBP: call (if defined)
    BP->>CK: tick() (if no simInterval)
    BP->>AP: applyPatches(clients, state)
    AP->>CR: send encoded patch bytes to each client
    BP->>BP: _dequeueAfterPatchMessages()
```

Sources: [packages/core/src/Room.ts:354-371](), [packages/core/src/Room.ts:922-941](), [packages/core/src/serializer/SchemaSerializer.ts:61-183]()

---

## The Clock Timer

Every `Room` instance exposes a `clock` property of type `ClockTimer` (from `@colyseus/timer`), initialized at [packages/core/src/Room.ts:177]():

```typescript
public clock: Clock = new Clock();
```

`room.clock` is started in `__init()` at [packages/core/src/Room.ts:405]() via `this.clock.start()`.

`clock.tick()` must be called regularly for clock-based helpers (`clock.setTimeout`, `clock.setInterval`) to fire. Colyseus calls `clock.tick()` automatically:

- Inside `broadcastPatch()` when no simulation interval is active.
- Inside `setSimulationInterval`'s callback on every tick.

**Clock tick responsibilities:**

| Scenario | Who calls `clock.tick()` |
|---|---|
| `patchRate > 0`, no simulation interval | `broadcastPatch()` |
| `patchRate = 0`, no simulation interval | A fallback 16.66ms interval |
| Simulation interval active | `setSimulationInterval` callback |

Sources: [packages/core/src/Room.ts:177](), [packages/core/src/Room.ts:362-368](), [packages/core/src/Room.ts:927-929](), [packages/core/src/Room.ts:649-653]()

---

## Simulation Interval

`setSimulationInterval(callback, delay?)` at [packages/core/src/Room.ts:640-654]() sets up a game loop:

- Default `delay` is `DEFAULT_SIMULATION_INTERVAL = 1000 / 60` ≈ 16.66ms (60fps).
- On every tick it calls `clock.tick()` then invokes the callback with `clock.deltaTime`.
- Only one simulation interval can be active at a time; calling the method again replaces the previous one.
- The patch interval (`patchRate`) runs independently and still drives state broadcast.

```typescript
this.setSimulationInterval((deltaTime) => {
  // mutate this.state here
}, 1000 / 60);
```

If `onUncaughtException` is implemented on the room, the callback is wrapped with error forwarding via `wrapTryCatch`.

Sources: [packages/core/src/Room.ts:640-654](), [packages/core/src/Room.ts:37-38]()

---

## `onBeforePatch` Hook

```typescript
public onBeforePatch?(state: ExtractRoomState<T>): void | Promise<any>;
```

Declared at [packages/core/src/Room.ts:454](), this optional hook is called at the very start of every `broadcastPatch()` invocation, before encoding begins. Use it to make final state adjustments (e.g., computing derived fields) immediately before clients receive the patch.

---

## State to Client Synchronization: Full Picture

**Data and control flow from state mutation to client receipt:**

```mermaid
flowchart LR
    A["room.state mutation\n(server game logic)"] --> B["broadcastPatch()\nevery patchRate ms"]
    B --> C["onBeforePatch?(state)"]
    C --> D["SchemaSerializer\n.applyPatches(clients)"]
    D --> E{"hasChanges?"}
    E -- "no" --> F["return false\n(discard changes)"]
    E -- "yes" --> G{"hasFilters?"}
    G -- "no" --> H["Encoder.encode()\none pass for all clients"]
    G -- "yes" --> I["Encoder.encodeView()\nper client.view"]
    H --> J["Client.raw(encodedBytes)\nPROTOCOL.ROOM_STATE_PATCH"]
    I --> J
    J --> K["Client receives diff\nand applies patch locally"]
```

Sources: [packages/core/src/Room.ts:922-941](), [packages/core/src/serializer/SchemaSerializer.ts:61-183]()

### New Client Join: Full State

When a new client joins, it receives a full state snapshot instead of a patch. The `SchemaSerializer.getFullState(client?)` method at [packages/core/src/serializer/SchemaSerializer.ts:41-58]() handles this:

- Calls `encoder.encodeAll()` to produce a full snapshot only if the state has changed since the last full encode (`needFullEncode` flag).
- If the state has per-client filters and the client has a `view`, it calls `encoder.encodeAllView()` to produce a filtered snapshot.
- The result is sent with the `Protocol.ROOM_STATE` message type (not `ROOM_STATE_PATCH`).

**Full State vs. Patch:**

| Message Type | When Sent | Method |
|---|---|---|
| `Protocol.ROOM_STATE` | On client join | `SchemaSerializer.getFullState(client)` |
| `Protocol.ROOM_STATE_PATCH` | Every patch cycle | `SchemaSerializer.applyPatches(clients)` |

Sources: [packages/core/src/serializer/SchemaSerializer.ts:29-58](), [packages/core/src/Protocol.ts:55-57]()

---

## Property and Method Reference

The following table summarizes the room-level API related to state management:

| Symbol | Type | Default | Description |
|---|---|---|---|
| `room.state` | property | `undefined` | Managed getter/setter. Setting triggers serializer init. |
| `room.patchRate` | property | `50` ms | Interval between patch broadcasts. Set to `null` to disable. |
| `room.clock` | property | `ClockTimer` | Per-room timer. Drives `clock.setTimeout` / `clock.setInterval`. |
| `room.setState(s)` | method | — | Deprecated alias for `room.state = s`. |
| `room.setPatchRate(ms)` | method | — | Deprecated alias for `room.patchRate = ms`. |
| `room.setSimulationInterval(cb, ms)` | method | 16.66ms | Sets a game loop. Ticks clock on each iteration. |
| `room.broadcastPatch()` | method | — | Manually trigger a patch broadcast. |
| `room.onBeforePatch?(state)` | hook | `undefined` | Called before every patch broadcast. |

Sources: [packages/core/src/Room.ts:37-38](), [packages/core/src/Room.ts:177](), [packages/core/src/Room.ts:200-221](), [packages/core/src/Room.ts:454](), [packages/core/src/Room.ts:640-668](), [packages/core/src/Room.ts:922-941]()

---

## Interaction Between `patchRate` and `setSimulationInterval`

These two mechanisms are orthogonal:

- **`setSimulationInterval`** is for running game logic (physics, AI, etc.) at a high frequency.
- **`patchRate`** is for controlling how frequently state changes are serialized and sent to clients.

It is valid—and common—to set a simulation interval at 60fps while keeping the default patch rate at 20fps. Mutations made during the simulation accumulate in the schema's change tracker and are flushed on the next patch tick.

**Diagram: dual interval relationship:**

```mermaid
timeline
    title "Time axis: simInterval at 16ms, patchRate at 50ms"
    section "0ms"
        "simInterval tick" : "mutate state"
    section "16ms"
        "simInterval tick" : "mutate state"
    section "32ms"
        "simInterval tick" : "mutate state"
    section "48ms"
        "simInterval tick" : "mutate state"
    section "50ms"
        "patchRate tick" : "broadcastPatch() encodes all accumulated changes"
    section "66ms"
        "simInterval tick" : "mutate state"
```

Sources: [packages/core/src/Room.ts:354-371](), [packages/core/src/Room.ts:640-654]()

---

# Page: Client Management

# Client Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/test/Integration.test.ts
- bundles/colyseus/test/Room.test.ts
- bundles/colyseus/test/RoomIntegration.test.ts
- bundles/colyseus/test/Server.test.ts
- bundles/colyseus/test/Stats.test.ts
- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Protocol.ts
- packages/core/src/Room.ts
- packages/core/src/utils/Utils.ts
- packages/transport/bun-websockets/src/WebSocketClient.ts
- packages/transport/uwebsockets-transport/src/uWebSocketClient.ts
- packages/transport/ws-transport/src/WebSocketClient.ts

</details>



## Purpose and Scope

This document explains the `Client` interface and `ClientArray` collection used to manage connected clients within a Room. It covers client properties (`sessionId`, `userData`, `auth`, `reconnectionToken`, `state`, `view`), the `ClientArray` collection class, and communication methods for sending messages to individual clients.

For information about the Room lifecycle and how clients join/leave rooms, see [Room Lifecycle](#3.1). For information about handling incoming messages from clients, see [Message Handling](#3.4). For reconnection mechanics, see [Room Reconnection](#3.5).

---

## Client Interface

The `Client` interface represents the server-side connection to an individual player or participant. Each client is uniquely identified within a room and provides methods for bidirectional communication.

**Important**: The server-side `Client` is distinct from the client-side SDK's `Client` class. The server-side `Client` is a transport-layer abstraction over the underlying WebSocket connection.

### Client Interface and Implementation Classes

The `Client` interface is defined in `packages/core/src/Transport.ts` and implemented by each transport package. The `ClientPrivate` interface adds internal-only fields used by the framework.

**Client interface and concrete implementations**

```mermaid
classDiagram
    class Client["Client (interface, Transport.ts)"] {
        +string id
        +string sessionId
        +ClientState state
        +any userData
        +any auth
        +string reconnectionToken
        +StateView view
        +send(type, message, options)
        +sendBytes(type, bytes, options)
        +raw(data, options, cb)
        +enqueueRaw(data, options)
        +leave(code, data)
        +error(code, message)
    }
    class ClientPrivate["ClientPrivate (interface, Transport.ts)"] {
        +any[] _enqueuedMessages
        +Array _afterNextPatchQueue
        +number _joinedAt
    }
    class WebSocketClient["WebSocketClient (ws-transport)"] {
        +WebSocket ref
        +number _numMessagesLastSecond
        +number _lastMessageTime
    }
    class uWebSocketClient["uWebSocketClient (uwebsockets-transport)"] {
        +uWebSocketWrapper _ref
        +number readyState
    }
    class BunWSClient["WebSocketClient (bun-websockets)"] {
        +WebSocketWrapper ref
    }
    class ClientState {
        <<enumeration>>
        JOINING
        JOINED
        RECONNECTED
        LEAVING
    }
    class ClientArray["ClientArray (of T extends Client)"] {
        +getById(sessionId) T
        +delete(client) boolean
        +length number
    }
    Client --> ClientState : "state"
    WebSocketClient ..|> Client
    WebSocketClient ..|> ClientPrivate
    uWebSocketClient ..|> Client
    uWebSocketClient ..|> ClientPrivate
    BunWSClient ..|> Client
    BunWSClient ..|> ClientPrivate
    ClientArray o-- Client
```

Sources: [packages/core/src/Room.ts:22](), [packages/transport/ws-transport/src/WebSocketClient.ts:10-103](), [packages/transport/uwebsockets-transport/src/uWebSocketClient.ts:22-135](), [packages/transport/bun-websockets/src/WebSocketClient.ts:19-119]()

---

## Client Properties

### sessionId

The `sessionId` is a unique identifier assigned to each client when they reserve a seat in a room. It persists across reconnections when using `allowReconnection()`.

```typescript
public sessionId: string;
```

The `sessionId` is generated during seat reservation and is used to:
- Uniquely identify clients within a room
- Look up specific clients via `ClientArray.getById()`
- Track reconnection attempts

Sources: [packages/core/src/Room.ts:22](), [packages/transport/ws-transport/src/WebSocketClient.ts:27-29]()

### id

The `id` property is initialized to the same value as `sessionId` on client construction. Both fields hold the same session identifier string throughout the client's lifetime.

```typescript
public id: string;
```

All three transport implementations assign both properties identically in the constructor, e.g.:
```typescript
this.sessionId = this.id = id;
```

Sources: [packages/transport/ws-transport/src/WebSocketClient.ts:11](), [packages/transport/ws-transport/src/WebSocketClient.ts:27-29](), [packages/transport/uwebsockets-transport/src/uWebSocketClient.ts:25](), [packages/transport/uwebsockets-transport/src/uWebSocketClient.ts:38-41]()

### userData

The `userData` property allows you to attach custom data to a client connection. This data is not synchronized with the client and should only be used for server-side bookkeeping.

```typescript
public userData?: UserData;
```

Common use cases:
- Storing player preferences
- Tracking player statistics
- Maintaining server-side state that doesn't belong in the synchronized room state

Sources: [packages/core/src/Room.ts:22]()

### auth

The `auth` property stores the authentication data returned by `Room.onAuth()`. It is available throughout the client's session.

```typescript
public auth?: AuthData;
```

The value is set during the join process:
- If using static `Room.onAuth()`, the auth data is passed from the matchmaking layer
- If using instance-level `onAuth()`, it's assigned after successful authentication

Sources: [packages/core/src/Room.ts:22](), [packages/core/src/Room.ts:1088-1130]()

### reconnectionToken

A unique token generated for each client that can be used to reconnect after disconnection when `allowReconnection()` is called.

```typescript
public reconnectionToken: string;
```

The token is:
- Generated automatically when a client joins: [packages/core/src/Room.ts:701]()
- Used during reconnection to identify the previous session: [packages/core/src/Room.ts:880]()
- Transferred to the new client instance upon successful reconnection: [packages/core/src/Room.ts:910]()

Sources: [packages/transport/ws-transport/src/WebSocketClient.ts:18](), [packages/core/src/Room.ts:1088-1130]()

### state

The `state` property tracks the client's connection lifecycle state using the `ClientState` enum.

```typescript
public state: ClientState;

export enum ClientState { 
  JOINING,      // Initial state when connecting
  JOINED,       // Successfully joined and active
  RECONNECTED,  // Successfully reconnected after disconnection
  LEAVING,      // In process of disconnecting
  CLOSED        // Connection fully closed
}
```

**State Transitions**:

```mermaid
stateDiagram-v2
    [*] --> JOINING: "Client connects"
    JOINING --> JOINED: "onJoin() succeeds"
    JOINING --> LEAVING: "onJoin() fails or early disconnect"
    JOINED --> LEAVING: "leave() called"
    LEAVING --> CLOSED: "onLeave() completes"
    JOINED --> RECONNECTED: "reconnection succeeds"
    RECONNECTED --> LEAVING: "leave() called"
    CLOSED --> [*]
```

Sources: [packages/transport/ws-transport/src/WebSocketClient.ts:17](), [packages/transport/uwebsockets-transport/src/uWebSocketClient.ts:29](), [bundles/colyseus/test/Stats.test.ts:159]()

### view

When using the `@view()` decorator for client-specific state filtering, the `view` property holds the `StateView` instance for this client.

```typescript
public view?: StateView;
```

This property is automatically managed by the `SchemaSerializer` when state filtering is enabled. For details on state filtering, see [State Filtering and Views](#5.2).

Sources: [packages/core/src/Room.ts:22]()

---

## ClientArray Collection

The `ClientArray` class extends the native JavaScript `Array` with additional methods for managing client collections. All connected clients in a room are stored in `room.clients`.

### ClientArray Methods

| Method | Description | Return Type |
|--------|-------------|-------------|
| `getById(sessionId)` | Find a client by their sessionId | `Client \| undefined` |
| `delete(client)` | Remove a client from the array | `boolean` |
| `push(client)` | Add a client (inherited from Array) | `number` |
| `length` | Number of connected clients (inherited) | `number` |

### ClientArray Structure

```mermaid
graph TB
    Room["Room Instance"] --> ClientArray["clients: ClientArray"]
    ClientArray --> Client1["Client (sessionId: 'abc123')"]
    ClientArray --> Client2["Client (sessionId: 'def456')"]
    ClientArray --> ClientN["Client (sessionId: 'xyz789')"]
    
    subgraph "Access Methods"
        GetById["clients.getById('abc123')"]
        Delete["clients.delete(client)"]
        Iterate["clients.forEach(...)"]
        Length["clients.length"]
    end
    
    ClientArray -.-> GetById
    ClientArray -.-> Delete
    ClientArray -.-> Iterate
    ClientArray -.-> Length
```

### Usage Examples

Finding a specific client:
```typescript
const client = this.clients.getById("abc123");
if (client) {
  client.send("message", { data: "found" });
}
```

Iterating over all clients:
```typescript
this.clients.forEach((client) => {
  console.log(client.sessionId, client.userData);
});
```

Removing a client:
```typescript
const removed = this.clients.delete(client);
```

Sources: [packages/core/src/Room.ts:235](), [packages/core/src/Room.ts:22]()

---

## maxClients and Room Locking

The `maxClients` property on `Room` controls how many clients may be simultaneously connected. When the combined count of connected clients and pending seat reservations reaches `maxClients`, the room is automatically locked, which prevents it from appearing in matchmaking queries.

```typescript
public maxClients: number = Infinity; // default: no limit
```

### Automatic Lock/Unlock Behavior

| Condition | Effect |
|-----------|--------|
| `clients.length + reservedSeats >= maxClients` | Room is automatically locked (`locked = true`) |
| A client leaves and count drops below `maxClients` | Room is automatically unlocked (unless explicitly locked) |
| `room.lock()` called explicitly | Room is locked; stays locked even when clients leave |
| `room.unlock()` called explicitly | Room is unlocked; auto-lock resumes on client count |

The `hasReachedMaxClients()` method checks the current condition:

```typescript
public hasReachedMaxClients(): boolean {
  return (
    (this.clients.length + Object.keys(this._reservedSeats).length) >= this.maxClients ||
    this._internalState === RoomInternalState.DISPOSING
  );
}
```

### Updating maxClients at Runtime

Use `setMatchmaking({ maxClients })` to update the limit after room creation. This persists the change to the matchmaking driver and updates the lock state accordingly:

```typescript
await this.setMatchmaking({ maxClients: 8 });
```

Setting `maxClients` directly via the property accessor also calls `setMatchmaking()` internally.

**Lock state machine**

```mermaid
stateDiagram-v2
    [*] --> "Unlocked"
    "Unlocked" --> "Auto-Locked" : "clients + reserved >= maxClients"
    "Auto-Locked" --> "Unlocked" : "client leaves, !_lockedExplicitly"
    "Unlocked" --> "Explicitly Locked" : "lock() called"
    "Auto-Locked" --> "Explicitly Locked" : "lock() called"
    "Explicitly Locked" --> "Unlocked" : "unlock() called"
```

Sources: [packages/core/src/Room.ts:186-189](), [packages/core/src/Room.ts:577-582](), [packages/core/src/Room.ts:779-799](), [packages/core/src/Room.ts:829-869]()

---

## Client Communication Methods

### send()

The primary method for sending typed messages to a client. Messages are automatically encoded using MessagePack.

```typescript
send(type: string | number, message?: any, options?: ISendOptions): void;
```

**Parameters**:
- `type`: String or numeric identifier the client SDK will use to receive this message
- `message`: Any JSON-serializable data structure
- `options`: Optional settings (e.g., `afterNextPatch`)

**Example**:
```typescript
client.send("update", { x: 100, y: 200 });
client.send(1, { action: "jump" }); // numeric type
client.send("ready"); // no payload
```

### sendBytes()

Send raw binary data to a client, useful for performance-critical data or custom binary protocols.

```typescript
sendBytes(type: string | number, bytes: Buffer | Uint8Array, options?: ISendOptions): void;
```

**Example**:
```typescript
const audioData = new Uint8Array([...]);
client.sendBytes("audio", audioData);
```

### raw()

Send raw bytes directly to the client without any encoding. Used internally by the framework for protocol messages.

```typescript
raw(data: Uint8Array | Buffer, options?: ISendOptions, cb?: (err?: Error) => void): void;
```

This method sends data immediately and includes an optional callback for error handling.

### enqueueRaw()

Queue raw bytes to be sent after the next state patch. Used internally for the `afterNextPatch` option.

```typescript
enqueueRaw(data: Uint8Array | Buffer, options?: ISendOptions): void;
```

### leave() / close()

Disconnect the client from the room.

```typescript
leave(code?: number, data?: string): void;
close(code?: number, data?: string): void; // deprecated, use leave()
```

**Parameters**:
- `code`: WebSocket close code (default: 1000)
- `data`: Optional reason string

**Common close codes**:
- `1000`: Normal closure (default)
- `4000-4999`: Application-specific codes

### error()

Send an error code to the client, triggering the client-side `onError` callback.

```typescript
error(code: number, message?: string): void;
```

**Example**:
```typescript
client.error(ErrorCode.INVALID_PAYLOAD, "Invalid move data");
```

### Client Communication Flow

```mermaid
sequenceDiagram
    participant Room
    participant Client
    participant Transport
    participant Network
    participant ClientSDK
    
    Note over Room,ClientSDK: Sending Messages
    
    Room->>Client: "send('update', data)"
    Client->>Client: "Encode with MessagePack"
    Client->>Client: "Wrap in Protocol.ROOM_DATA"
    Client->>Transport: "raw(encodedData)"
    Transport->>Network: "WebSocket frame"
    Network->>ClientSDK: "Binary message"
    ClientSDK->>ClientSDK: "Decode MessagePack"
    ClientSDK->>ClientSDK: "Trigger onMessage('update')"
    
    Note over Room,ClientSDK: Sending Bytes
    
    Room->>Client: "sendBytes('audio', bytes)"
    Client->>Client: "Wrap in Protocol.ROOM_DATA_BYTES"
    Client->>Transport: "raw(wrappedBytes)"
    Transport->>Network: "WebSocket frame"
    Network->>ClientSDK: "Binary message"
    ClientSDK->>ClientSDK: "Trigger onMessage('audio')"
    
    Note over Room,ClientSDK: Disconnection
    
    Room->>Client: "leave(4000)"
    Client->>Transport: "close(4000)"
    Transport->>Network: "WebSocket close frame"
    Network->>ClientSDK: "Connection closed"
    ClientSDK->>ClientSDK: "Trigger onLeave(4000)"
```

Sources: [packages/transport/ws-transport/src/WebSocketClient.ts:41-48](), [packages/transport/ws-transport/src/WebSocketClient.ts:32-38](), [packages/transport/ws-transport/src/WebSocketClient.ts:50-66](), [packages/transport/ws-transport/src/WebSocketClient.ts:78-80](), [packages/transport/ws-transport/src/WebSocketClient.ts:86-88](), [packages/transport/uwebsockets-transport/src/uWebSocketClient.ts:59-66](), [packages/transport/uwebsockets-transport/src/uWebSocketClient.ts:96-104](), [packages/transport/uwebsockets-transport/src/uWebSocketClient.ts:106-120]()

---

## Client Lifecycle in Rooms

### Adding Clients to a Room

Clients are added to `room.clients` during the `_onJoin` process after successful authentication:

```mermaid
sequenceDiagram
    participant MatchMaker
    participant Room
    participant Client
    participant ClientArray["room.clients"]
    
    MatchMaker->>Room: "_onJoin(client, authContext)"
    Room->>Room: "Generate reconnectionToken"
    Room->>Room: "Clear seat reservation timeout"
    
    alt Using static onAuth
        Room->>Room: "auth = authData (pre-authenticated)"
    else Using instance onAuth
        Room->>Room: "auth = await onAuth(client, options)"
    end
    
    Room->>ClientArray: "push(client)"
    Room->>Room: "await onJoin(client, options, auth)"
    
    alt onJoin succeeds
        Room->>Room: "state = ClientState.JOINED"
        Room->>Room: "Bind message handler"
        Room->>Client: "Send JOIN_ROOM + reconnectionToken"
        Room->>Room: "emit('join', client)"
    else onJoin fails
        Room->>Room: "_onLeave(client)"
        Room->>ClientArray: "Remove client"
    end
```

Sources: [packages/core/src/Room.ts:1088-1130]()

### Accessing Clients

Within a room instance, clients can be accessed via:

**All clients**:
```typescript
this.clients.forEach((client) => {
  // Process each client
});
```

**By sessionId**:
```typescript
const client = this.clients.getById(sessionId);
```

**By index**:
```typescript
const firstClient = this.clients[0];
```

**Client count**:
```typescript
const count = this.clients.length;
```

### Removing Clients from a Room

Clients are removed during the `_onLeave` process:

```mermaid
sequenceDiagram
    participant Client
    participant Room
    participant ClientArray["room.clients"]
    participant MatchMaker
    
    Client->>Room: "Connection closed / leave()"
    Room->>Room: "state = ClientState.LEAVING"
    
    alt allowReconnection() called
        Room->>Room: "Create reconnection deferred"
        Room->>Room: "Reserve seat for reconnection"
        Note over Room: Client remains in clients array
    else Normal leave
        Room->>Room: "await onLeave(client, consented)"
        Room->>ClientArray: "delete(client)"
        Room->>MatchMaker: "emit('leave', client)"
        
        alt autoDispose enabled and no clients
            Room->>Room: "emit('dispose')"
        end
    end
```

Sources: [packages/core/src/Room.ts:1113-1177]()

---

## Private Client Properties

The `ClientPrivate` interface defines internal properties used by the framework. These are not part of the public API but are important for understanding the client lifecycle.

| Property | Type | Purpose |
|----------|------|---------|
| `readyState` | `number` | Underlying WebSocket readyState; use `state` (ClientState) for lifecycle logic |
| `_enqueuedMessages` | `any[]` | Messages buffered while client is still in `JOINING` state |
| `_afterNextPatchQueue` | `Array` | Reference to the room's afterNextPatch delivery queue |
| `_joinedAt` | `number` | Timestamp (ms) when the client completed joining |

### Message Enqueueing During Join

During the `JOINING` state, messages sent to the client are enqueued and sent after the client fully joins. This prevents race conditions where messages arrive before the client is ready.

```mermaid
graph TB
    ClientConnects["Client Connects<br/>(state = JOINING)"]
    QueueMessages["Messages sent via<br/>send() are enqueued<br/>in _enqueuedMessages"]
    OnJoinCompletes["onJoin() completes<br/>(state = JOINED)"]
    FlushQueue["Enqueued messages<br/>are sent<br/>_enqueuedMessages = undefined"]
    NormalOperation["Normal message flow<br/>(direct send)"]
    
    ClientConnects --> QueueMessages
    QueueMessages --> OnJoinCompletes
    OnJoinCompletes --> FlushQueue
    FlushQueue --> NormalOperation
```

Sources: [packages/transport/ws-transport/src/WebSocketClient.ts:50-66](), [packages/transport/uwebsockets-transport/src/uWebSocketClient.ts:68-84](), [packages/transport/bun-websockets/src/WebSocketClient.ts:57-70]()

---

## Summary

The client management system in Colyseus provides:

1. **Client Interface**: A unified abstraction for connected players with properties for identification (`sessionId`), authentication (`auth`), custom data (`userData`), and state tracking (`state`)

2. **ClientArray Collection**: An enhanced array for managing multiple clients with helper methods like `getById()` and `delete()`

3. **Communication Methods**: Type-safe message sending (`send()`), binary data transfer (`sendBytes()`), and connection control (`leave()`, `error()`)

4. **Lifecycle Management**: Automatic handling of client states from `JOINING` through `JOINED` to `LEAVING`, with support for reconnection

5. **Integration Points**: Seamless integration with Room lifecycle hooks (`onJoin`, `onLeave`), state synchronization, and message handling

**Sources**: [packages/core/src/Transport.ts:1-154](), [packages/core/src/Room.ts:125](), [packages/core/src/Room.ts:697-842](), [packages/core/src/Room.ts:1113-1177]()

---

# Page: Message Handling

# Message Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/test/Integration.test.ts
- bundles/colyseus/test/Room.test.ts
- bundles/colyseus/test/RoomIntegration.test.ts
- bundles/colyseus/test/Server.test.ts
- bundles/colyseus/test/Stats.test.ts
- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Protocol.ts
- packages/core/src/Room.ts
- packages/core/src/utils/Utils.ts
- packages/example/src/MyRoom.ts
- packages/example/src/app.config.ts
- packages/example/src/sdk_fullstack_types.ts

</details>



This page documents how rooms receive messages from clients and broadcast messages back to them. This covers `onMessage()`, `onMessageBytes()`, the declarative `messages` property, schema validation, the `broadcast()` family of methods, `afterNextPatch` queuing, and `maxMessagesPerSecond` rate limiting.

For sending a targeted message to a single client, see the `client.send()` / `client.sendBytes()` methods described in [Client Management](#3.3). For the binary wire format used to carry these messages, see [Protocol and Message Flow](#2.2.2).

---

## Registering Message Handlers

### `onMessage()`

`onMessage` is defined on the `Room` class in [packages/core/src/Room.ts:967-1010](). It registers a callback to be invoked whenever a connected client sends a message of the specified type.

There are three call signatures:

| Signature | Purpose |
|---|---|
| `onMessage('*', (client, type, message) => {})` | Wildcard — receives all message types |
| `onMessage(type, (client, message) => {})` | Typed handler — string or number key |
| `onMessage(type, schema, (client, message) => {})` | Typed handler with validation schema |

- `messageType` is converted to a string internally via `.toString()`.
- If a validation schema is provided as the second argument, the raw decoded payload is passed through the schema before the callback is invoked.
- The return value of `onMessage()` is an **unbind function** — calling it removes the registered listener.

**Handler registration flow:**

```mermaid
flowchart TD
    A["onMessage(type, [schema], callback)"] --> B{"schema provided?"}
    B -- "yes" --> C["store in onMessageValidators[type]"]
    C --> D["register on onMessageEvents (nanoevents)"]
    B -- "no" --> D
    D --> E{"onUncaughtException defined?"}
    E -- "yes" --> F["wrap callback with wrapTryCatch(OnMessageException)"]
    E -- "no" --> G["register callback directly"]
    F --> G
    G --> H["return unbind function"]
```

Sources: [packages/core/src/Room.ts:967-1010]()

---

### `onMessageBytes()`

`onMessageBytes` is defined in [packages/core/src/Room.ts:1012-1043](). It is the binary variant of `onMessage()`. Internally it prefixes the provided type with `_$b` (e.g., `"bytes"` becomes `"_$bbytes"`) and delegates to `onMessage`.

It accepts the same overloads as `onMessage` — with or without a validation schema — and also returns an unbind function.

This handler is typically used when the message payload is a raw `Uint8Array` / `Buffer` rather than a msgpack-encoded object.

Sources: [packages/core/src/Room.ts:1012-1043]()

---

## Declarative `messages` Property

Instead of calling `onMessage()` imperatively inside `onCreate()`, you can declare all handlers as a class property named `messages`. The type is `Messages<ThisRoom>`, exported from `@colyseus/core`.

The `messages` object is processed during the internal `__init()` call [packages/core/src/Room.ts:383-400](), which runs before `onCreate()`. Each entry is registered via `onMessage`:

- If the value is a plain function, it is bound to the room instance and registered as a handler.
- If the value is a `{ format, handler }` object (produced by `validate()`), the `format` is used as the validation schema.
- If the key is `_`, it is registered as the wildcard fallback (`'*'`).

**`validate()` helper:**

`validate(schema, handler)` is a helper function [packages/core/src/Room.ts:87-92]() that returns `{ format: schema, handler }`. This is the recommended way to attach a validation schema when using the `messages` property.

```mermaid
flowchart TD
    A["Room.__init()"] --> B["messages !== undefined?"]
    B -- "yes" --> C["messages['_'] present?"]
    C -- "yes" --> D["onMessage('*', messages['_'].bind(this))"]
    C -- "no" --> E["iterate entries"]
    D --> E
    E --> F{"entry type?"}
    F -- "function" --> G["onMessage(type, fn.bind(this))"]
    F -- "{format, handler}" --> H["onMessage(type, format, handler.bind(this))"]
```

Sources: [packages/core/src/Room.ts:383-400](), [packages/core/src/Room.ts:87-92](), [packages/example/src/MyRoom.ts:58-78]()

---

## Schema Validation

Colyseus uses the **Standard Schema** interface (`StandardSchemaV1`, from `@standard-schema/spec`) to validate incoming message payloads [packages/core/src/Room.ts:25-26](). This interface is implemented by Zod v4 (and other schema libraries that adopt the spec).

When a schema is registered for a message type (via the third argument of `onMessage`, or via `validate()`), the incoming decoded payload is passed through `standardValidate()` [packages/core/src/Room.ts:999-1001](). The validated (and potentially transformed) value is what the callback receives.

**Validation failure behavior:**

| Environment | Behavior |
|---|---|
| Development (`isDevMode`) | Sends `ErrorCode.INVALID_PAYLOAD` error to client |
| Production | Closes the connection with `CloseCode.WITH_ERROR` |

The `onMessageValidators` map [packages/core/src/Room.ts:258]() holds the schema per message type. When all listeners for a type are removed (via the unbind function), its entry is also deleted from `onMessageValidators`.

**Example (Zod):**

Registering a `move` message that requires `{ x: number, y: number }`:

```
this.onMessage("move", z.object({ x: z.number(), y: z.number() }), (client, message) => {
  // message.x and message.y are guaranteed to be numbers here
});
```

Sources: [packages/core/src/Room.ts:987-1001](), [bundles/colyseus/test/Integration.test.ts:562-634]()

---

## The Wildcard Handler

Registering `onMessage('*', callback)` installs a catch-all listener. The callback receives three arguments: `(client, type, message)`, where `type` is the original message type string or number.

In the `messages` property, the key `_` is the equivalent of `'*'`.

**Priority:** The wildcard handler fires for every message, including those that already have a specific type handler registered. It does not suppress specific handlers.

**Unregistered type fallback:** If no specific handler (and no wildcard handler) exists for a message type, the built-in `__no_message_handler` callback [packages/core/src/Room.ts:260-274]() is invoked:

- In dev mode: sends an error frame to the client (`client.error(ErrorCode.INVALID_PAYLOAD, ...)`).
- In production: forcibly disconnects the client (`client.leave(CloseCode.WITH_ERROR, ...)`).

Sources: [packages/core/src/Room.ts:260-274](), [packages/core/src/Room.ts:386-388]()

---

## Unregistering Handlers

`onMessage()` returns a zero-argument function that, when called, removes the registered listener and cleans up its validation schema entry if no other listeners remain for that type.

```
const unbind = this.onMessage("move", (client, msg) => { ... });
// Later:
unbind();
```

Sources: [packages/core/src/Room.ts:1003-1009]()

---

## Broadcasting

### `broadcast()`

Defined in [packages/core/src/Room.ts:892-904](). Sends a msgpack-encoded message of the given type to all connected clients.

**Signature:**
```
broadcast(type, message?, options?)
```

**`IBroadcastOptions`** [packages/core/src/Room.ts:56-58]():

| Option | Type | Description |
|---|---|---|
| `except` | `Client \| Client[]` | Client(s) to exclude from the broadcast |
| `afterNextPatch` | `boolean` | Delay delivery until after the next state patch cycle |

When `afterNextPatch` is `true`, the call is enqueued into `_afterNextPatchQueue` [packages/core/src/Room.ts:277]() and the option is stripped from the arguments. The queue is drained by `_dequeueAfterPatchMessages()` inside `broadcastPatch()` [packages/core/src/Room.ts:936-938]().

### `broadcastBytes()`

Defined in [packages/core/src/Room.ts:909-917](). Sends a raw `Uint8Array` payload to all clients. Supports the same `except` and `afterNextPatch` options.

---

## `afterNextPatch` Delivery

**State-synchronized broadcasting diagram:**

```mermaid
sequenceDiagram
    participant "Room code" as Room
    participant "_afterNextPatchQueue" as Queue
    participant "broadcastPatch()" as Patch
    participant "Clients" as Clients

    Room->>Queue: "broadcast(type, msg, { afterNextPatch: true })"
    Note over Queue: "enqueued as ['broadcast', [type, msg]]"
    Patch->>Patch: "_serializer.applyPatches()"
    Patch->>Queue: "_dequeueAfterPatchMessages()"
    Queue->>Clients: "send enqueued messages"
    Patch->>Clients: "(state patch already sent above)"
```

This ordering ensures that clients receive any queued messages only after they have already received the latest state patch for that tick, preventing them from acting on data that references state they have not yet applied.

Sources: [packages/core/src/Room.ts:277](), [packages/core/src/Room.ts:897-900](), [packages/core/src/Room.ts:922-941]()

---

## Rate Limiting (`maxMessagesPerSecond`)

The `maxMessagesPerSecond` property [packages/core/src/Room.ts:215-216]() sets the maximum number of messages a single client may send per second. It is a plain public property on `Room` with a default of `Infinity` (no limit).

When the rate limit is exceeded, the offending client is disconnected.

| Property | Default | Effect when exceeded |
|---|---|---|
| `maxMessagesPerSecond` | `Infinity` | Client is disconnected |

This limit is enforced at the transport/session level for each individual client, not globally across the room.

Sources: [packages/core/src/Room.ts:212-216]()

---

## Complete Message Flow

The diagram below maps the full lifecycle from a client sending a message to the handler callback being invoked.

```mermaid
flowchart TD
    WS["WebSocket frame received"] --> Transport["Transport layer decodes Protocol.ROOM_DATA"]
    Transport --> Dispatch["_onMessage(client, type, data)"]
    Dispatch --> RateCheck{"maxMessagesPerSecond\nexceeded?"}
    RateCheck -- "yes" --> Kick["client.leave(CloseCode.WITH_ERROR)"]
    RateCheck -- "no" --> ValidatorCheck{"onMessageValidators[type]\nexists?"}
    ValidatorCheck -- "yes" --> StandardValidate["standardValidate(schema, payload)"]
    StandardValidate --> ValidationResult{"valid?"}
    ValidationResult -- "no, dev mode" --> ErrorMsg["client.error(INVALID_PAYLOAD)"]
    ValidationResult -- "no, production" --> KickClient["client.leave(CloseCode.WITH_ERROR)"]
    ValidationResult -- "yes" --> FireEvent["onMessageEvents.emit(type, client, validatedPayload)"]
    ValidatorCheck -- "no" --> FireEvent
    FireEvent --> HandlerFound{"listener registered\nfor type?"}
    HandlerFound -- "yes" --> UserCallback["user callback(client, message)"]
    HandlerFound -- "no" --> FallbackCheck{"wildcard '*'\nregistered?"}
    FallbackCheck -- "yes" --> WildcardCallback["wildcard callback(client, type, message)"]
    FallbackCheck -- "no" --> NoHandler["__no_message_handler: error or disconnect"]
```

Sources: [packages/core/src/Room.ts:260-274](), [packages/core/src/Room.ts:980-1010](), [packages/core/src/Room.ts:1023-1043]()

---

## API Summary

| API | Location | Purpose |
|---|---|---|
| `onMessage(type, cb)` | `Room` | Register a typed message handler |
| `onMessage(type, schema, cb)` | `Room` | Register a typed message handler with validation |
| `onMessage('*', cb)` | `Room` | Register wildcard handler |
| `onMessageBytes(type, cb)` | `Room` | Register raw-bytes message handler |
| `onMessageBytes(type, schema, cb)` | `Room` | Register raw-bytes handler with validation |
| `messages` | `Room` property | Declarative message registration object |
| `validate(schema, handler)` | exported function | Build a `MessageHandlerWithFormat` for `messages` |
| `broadcast(type, msg, opts)` | `Room` | Send to all clients |
| `broadcastBytes(type, bytes, opts)` | `Room` | Send raw bytes to all clients |
| `maxMessagesPerSecond` | `Room` property | Per-client message rate limit |
| `IBroadcastOptions.except` | option | Exclude one or more clients |
| `IBroadcastOptions.afterNextPatch` | option | Delay delivery until after next patch |

Sources: [packages/core/src/Room.ts:56-92](), [packages/core/src/Room.ts:215-216](), [packages/core/src/Room.ts:255-258](), [packages/core/src/Room.ts:892-1043]()

---

# Page: Room Reconnection

# Room Reconnection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG_0.17.md
- bundles/colyseus/test/Integration.test.ts
- bundles/colyseus/test/Room.test.ts
- bundles/colyseus/test/RoomIntegration.test.ts
- bundles/colyseus/test/RoomReconnection.test.ts
- bundles/colyseus/test/Server.test.ts
- bundles/colyseus/test/Stats.test.ts
- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Protocol.ts
- packages/core/src/Room.ts
- packages/core/src/utils/DevMode.ts
- packages/core/src/utils/Utils.ts
- packages/sdk/src/Room.ts
- packages/shared-types/src/Protocol.ts
- packages/transport/bun-websockets/tsconfig.json

</details>



## Purpose and Scope

This document explains the room reconnection mechanism in Colyseus, which allows clients to rejoin a room after an unexpected disconnection without losing their session state. The reconnection system is primarily implemented in the `Room` class and coordinated through the `MatchMaker`.

For information about initial room joining and seat reservation, see [Client Matchmaking](#4.2). For details on room lifecycle hooks, see [Room Lifecycle](#3.1).

---

## Overview

Room reconnection allows a client that has been disconnected (due to network issues, device sleep, or other interruptions) to rejoin the same room with the same `sessionId`, preserving their state and position in the room. The server holds the client's seat for a configurable timeout period while waiting for the client to reconnect.

The reconnection mechanism consists of three main components:

1. **Server-side opt-in**: The room must explicitly call `allowReconnection()` during `onLeave()`
2. **Reconnection token**: A unique token generated for each client that authorizes reconnection
3. **Seat reservation**: The client's seat is reserved while waiting for reconnection

Sources: [packages/core/src/Room.ts:854-920]()

---

## Reconnection Data Flow

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant MatchMaker as "MatchMaker"
    participant Room as "Room Instance"
    participant ReservedSeats as "reservedSeats{}"
    participant Reconnections as "_reconnections{}"

    Note over Client,Room: Initial Connection
    Client->>Room: "_onJoin()"
    Room->>Client: "Generate reconnectionToken"
    Room->>Client: "Send Protocol.JOIN_ROOM with reconnectionToken"
    
    Note over Client,Room: Client Disconnects
    Client->>Room: "Connection close"
    Room->>Room: "onLeave(client, consented=false)"
    Room->>Room: "allowReconnection(client, seconds)"
    
    Room->>ReservedSeats: "Set reservedSeats[sessionId]"
    Note over ReservedSeats: "[joinOptions, authData, false, true]"
    
    Room->>Reconnections: "Set _reconnections[reconnectionToken]"
    Note over Reconnections: "[sessionId, Deferred]"
    
    Room->>Room: "Set reservedSeatTimeouts[sessionId]"
    Note over Room: "setTimeout(reject, seconds * 1000)"
    
    Note over Client,Room: Client Reconnects
    Client->>MatchMaker: "reconnect(roomId, {reconnectionToken})"
    MatchMaker->>Room: "remoteRoomCall('checkReconnectionToken')"
    Room->>Reconnections: "Lookup reconnectionToken"
    Room-->>MatchMaker: "Return sessionId"
    MatchMaker-->>Client: "{room, sessionId}"
    
    Client->>Room: "WebSocket connect with sessionId"
    Room->>Room: "_onJoin(client)"
    Room->>Reconnections: "Resolve Deferred with newClient"
    Room->>Client: "Transfer userData, auth, view"
    Room->>ReservedSeats: "Delete reservedSeats[sessionId]"
    Room->>Reconnections: "Delete _reconnections[reconnectionToken]"
```

Sources: [packages/core/src/Room.ts:854-920](), [packages/core/src/MatchMaker.ts:242-270](), [packages/core/src/Room.ts:697-842]()

---

## Server-Side API: `allowReconnection()`

The `allowReconnection()` method must be called inside the `onLeave()` lifecycle hook to enable reconnection for a disconnected client. This method returns a `Deferred<Client>` promise that resolves when the client successfully reconnects or rejects if the reconnection times out.

### Method Signature

```typescript
allowReconnection(
  previousClient: Client,
  seconds: number | "manual"
): Deferred<Client>
```

### Parameters

- **`previousClient`**: The `Client` instance that just disconnected
- **`seconds`**: Timeout period in seconds, or `"manual"` for infinite timeout

### Return Value

A `Deferred<Client>` object that:
- **Resolves** with the new `Client` instance when reconnection succeeds
- **Rejects** when the timeout expires or the room is disposed

### Basic Usage Example

```typescript
class MyRoom extends Room {
  async onLeave(client: Client, consented: boolean) {
    if (consented) {
      // Client left intentionally
      return;
    }

    try {
      // Allow 30 seconds for reconnection
      const newClient = await this.allowReconnection(client, 30);
      
      console.log("Client reconnected!", newClient.sessionId);
      
      // newClient is now in the room
      // client.userData, client.auth, and client.view are preserved
      
    } catch (e) {
      // Reconnection timeout expired or room is disposing
      console.log("Client did not reconnect");
    }
  }
}
```

Sources: [packages/core/src/Room.ts:844-920]()

---

## Reconnection Token Lifecycle

Each client receives a unique `reconnectionToken` when they initially join a room. This token is:

1. **Generated** during `_onJoin()` using `generateId()` at [packages/core/src/Room.ts:701]()
2. **Sent to client** in the `Protocol.JOIN_ROOM` message at [packages/core/src/Room.ts:836-840]()
3. **Stored in `_reconnections`** map when `allowReconnection()` is called at [packages/core/src/Room.ts:886]()
4. **Verified** via `checkReconnectionToken()` during reconnection attempt at [packages/core/src/Room.ts:448-459]()
5. **Regenerated** for the new connection, with the old token becoming invalid

### Reconnection Token Storage Structure

```mermaid
graph TB
    subgraph "Room Instance Data Structures"
        ReconnectionToken["reconnectionToken: string<br/>(on Client instance)"]
        
        ReconnectionsMap["_reconnections<br/>Record&lt;string, [string, Deferred]&gt;"]
        
        ReservedSeats["reservedSeats<br/>Record&lt;string, [options, auth, consumed, isReconnection]&gt;"]
        
        ReconnectingMap["_reconnectingSessionId<br/>Map&lt;sessionId, reconnectionToken&gt;"]
    end
    
    ReconnectionToken -->|"Key"| ReconnectionsMap
    ReconnectionsMap -->|"Value[0]"| SessionId["sessionId: string"]
    ReconnectionsMap -->|"Value[1]"| Deferred["Deferred&lt;Client&gt;"]
    
    SessionId -->|"Key"| ReservedSeats
    ReservedSeats -->|"isReconnection=true"| Flag["allowReconnection flag"]
    
    SessionId -->|"Key"| ReconnectingMap
    ReconnectingMap -->|"Value"| ReconnectionToken
```

Sources: [packages/core/src/Room.ts:130-136](), [packages/core/src/Room.ts:426-459]()

---

## Client State Preservation

When a client reconnects, the following properties are transferred from the previous client instance to the new one:

| Property | Description | Transfer Location |
|----------|-------------|-------------------|
| `auth` | Authentication data returned by `onAuth()` | [packages/core/src/Room.ts:903]() |
| `userData` | Custom user data set during room lifecycle | [packages/core/src/Room.ts:904]() |
| `view` | `StateView` instance for filtered state synchronization | [packages/core/src/Room.ts:905]() |
| `sessionId` | Session identifier (preserved through reconnection) | Maintained via seat reservation |
| `reconnectionToken` | New token generated for subsequent reconnections | [packages/core/src/Room.ts:910]() |

The previous client's state is updated to `ClientState.RECONNECTED` at [packages/core/src/Room.ts:908](), and its `ref` property is updated to point to the new WebSocket connection at [packages/core/src/Room.ts:909]().

Sources: [packages/core/src/Room.ts:901-912]()

---

## Seat Reservation During Reconnection

When `allowReconnection()` is called, the room performs the following operations:

1. **Reserve the seat** by calling `_reserveSeat()` with `allowReconnection=true` at [packages/core/src/Room.ts:882]()
2. **Store reconnection data** in `_reconnections` map at [packages/core/src/Room.ts:886]()
3. **Set timeout** (if not infinite) at [packages/core/src/Room.ts:888-892]()
4. **Register cleanup callback** at [packages/core/src/Room.ts:894-917]()

The seat reservation structure for reconnection:

```typescript
reservedSeats[sessionId] = [
  joinOptions,    // Original join options
  authData,       // Client's auth data
  false,          // consumed flag
  true            // isWaitingReconnection flag
]
```

Sources: [packages/core/src/Room.ts:983-1017]()

---

## Reconnection Flow: MatchMaker Integration

```mermaid
graph TB
    subgraph "Client Reconnection Request"
        ClientReq["client.reconnect(reconnectionToken)"]
        HttpReq["POST /matchmake/reconnect"]
    end
    
    subgraph "MatchMaker.reconnect()"
        FindRoom["driver.findOne({roomId})"]
        CheckToken["remoteRoomCall('checkReconnectionToken')"]
        ValidateToken["Validate reconnectionToken"]
    end
    
    subgraph "Room.checkReconnectionToken()"
        LookupToken["_reconnections[reconnectionToken]"]
        GetSessionId["Extract sessionId from tuple"]
        CheckSeat["reservedSeats[sessionId]"]
        MarkReconnecting["_reconnectingSessionId.set(sessionId, token)"]
    end
    
    subgraph "Room._onJoin()"
        ConsumeReservation["Mark reservation as consumed"]
        WaitForReconnection["Await _reconnections[token][1].resolve()"]
        TransferState["Transfer auth, userData, view"]
        CleanupReconnection["Delete _reconnections, _reconnectingSessionId"]
    end
    
    ClientReq --> HttpReq
    HttpReq --> FindRoom
    FindRoom -->|"Room found"| CheckToken
    CheckToken --> ValidateToken
    ValidateToken --> LookupToken
    LookupToken --> GetSessionId
    GetSessionId --> CheckSeat
    CheckSeat -->|"Valid"| MarkReconnecting
    MarkReconnecting --> ClientReq
    
    ClientReq -->|"sessionId returned"| ConsumeReservation
    ConsumeReservation --> WaitForReconnection
    WaitForReconnection --> TransferState
    TransferState --> CleanupReconnection
```

Sources: [packages/core/src/MatchMaker.ts:242-270](), [packages/core/src/Room.ts:448-459](), [packages/core/src/Room.ts:737-753]()

---

## Timeout Behavior

The `allowReconnection()` method supports two timeout modes:

### Numeric Timeout (seconds)

When a numeric value is provided, the reconnection will automatically reject after the specified number of seconds:

```typescript
async onLeave(client: Client, consented: boolean) {
  try {
    // 60 second timeout
    await this.allowReconnection(client, 60);
  } catch (e) {
    console.log("Client failed to reconnect within 60 seconds");
  }
}
```

The timeout is implemented at [packages/core/src/Room.ts:888-892]():

```typescript
if (seconds !== Infinity) {
  this.reservedSeatTimeouts[sessionId] = setTimeout(() =>
    reconnection.reject(false), seconds * 1000);
}
```

### Manual Mode (infinite timeout)

When `"manual"` is passed, the reconnection will wait indefinitely until the client reconnects or the room is disposed:

```typescript
async onLeave(client: Client, consented: boolean) {
  try {
    // No automatic timeout
    await this.allowReconnection(client, "manual");
  } catch (e) {
    console.log("Room disposed before client could reconnect");
  }
}
```

Manual mode sets `seconds = Infinity` at [packages/core/src/Room.ts:870-872](), preventing the automatic timeout from being created.

Sources: [packages/core/src/Room.ts:854-920]()

---

## Edge Cases and Limitations

### 1. Client Must Be Fully Joined

The `allowReconnection()` method will reject immediately if the client never fully joined the room. This check is performed at [packages/core/src/Room.ts:860-863]():

```typescript
if ((previousClient as unknown as ClientPrivate)._enqueuedMessages !== undefined) {
  return Promise.reject(new Error("not joined"));
}
```

A client is considered "fully joined" only after `onJoin()` completes and the `Protocol.JOIN_ROOM` acknowledgment is received from the client.

### 2. Room Disposing

If `allowReconnection()` is called while the room is in `RoomInternalState.DISPOSING` state, it immediately rejects at [packages/core/src/Room.ts:874-877]():

```typescript
if (this._internalState === RoomInternalState.DISPOSING) {
  return Promise.reject(new Error("disposing"));
}
```

### 3. Reconnection During `disconnect()`

When `disconnect()` is called on a room, all pending reconnection promises are rejected at [packages/core/src/Room.ts:678-680]():

```typescript
for (const [_, reconnection] of Object.values(this._reconnections)) {
  reconnection.reject(new Error("disconnecting"));
}
```

### 4. Multiple Reconnection Attempts

Each reconnection token can only be used once. After a successful reconnection, a new token is generated for the client. Attempting to use an old token will fail the `checkReconnectionToken()` validation at [packages/core/src/Room.ts:448-459]().

### 5. Consented Leaves

If a client leaves with `consented=true` (intentional disconnect), `allowReconnection()` should not be called, as the client has explicitly chosen to leave the room.

Sources: [packages/core/src/Room.ts:854-920](), [packages/core/src/Room.ts:660-695]()

---

## Reconnection Validation Flow

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant MatchMaker as "MatchMaker"
    participant Room as "Room"
    participant Validation as "Validation Checks"

    Client->>MatchMaker: "reconnect(roomId, {reconnectionToken})"
    MatchMaker->>Room: "checkReconnectionToken(token)"
    
    Room->>Validation: "Check _reconnections[token] exists"
    alt Token not found
        Validation-->>MatchMaker: "undefined"
        MatchMaker-->>Client: "ErrorCode.MATCHMAKE_EXPIRED"
    end
    
    Room->>Validation: "Extract sessionId from tuple"
    Room->>Validation: "Check reservedSeats[sessionId]"
    alt Seat not reserved
        Validation-->>MatchMaker: "undefined"
        MatchMaker-->>Client: "ErrorCode.MATCHMAKE_EXPIRED"
    end
    
    Room->>Validation: "Check reservedSeats[sessionId][3] == true"
    alt Not waiting for reconnection
        Validation-->>MatchMaker: "undefined"
        MatchMaker-->>Client: "ErrorCode.MATCHMAKE_EXPIRED"
    end
    
    Room->>Room: "_reconnectingSessionId.set(sessionId, token)"
    Room-->>MatchMaker: "sessionId"
    MatchMaker-->>Client: "{room, sessionId}"
```

Sources: [packages/core/src/Room.ts:448-459](), [packages/core/src/MatchMaker.ts:242-270]()

---

## Auto-Dispose Behavior During Reconnection

When a client is waiting for reconnection, the room's auto-dispose mechanism is affected:

1. **Seat reservation counts toward occupancy**: The reserved seat is included in `hasReachedMaxClients()` check at [packages/core/src/Room.ts:405]()
2. **Auto-dispose timeout is reset**: After setting up reconnection, `resetAutoDisposeTimeout()` is called at [packages/core/src/Room.ts:916]()
3. **Room won't dispose while waiting**: The `_disposeIfEmpty()` check at [packages/core/src/Room.ts:1019-1033]() includes `Object.keys(this.reservedSeats).length === 0` condition

If the reconnection fails (timeout or rejection), the cleanup callback triggers `resetAutoDisposeTimeout()` at [packages/core/src/Room.ts:916](), allowing the room to dispose if no other clients remain.

Sources: [packages/core/src/Room.ts:922-933](), [packages/core/src/Room.ts:1019-1033]()

---

## Dev Mode Reconnection Support

In development mode (`isDevMode`), reconnection receives special handling to support hot-reloading scenarios. When `_reserveSeat()` is called with `devModeReconnection=true` parameter at [packages/core/src/Room.ts:989](), it sets up a reconnection mapping:

```typescript
if (devModeReconnection) {
  this._reconnectingSessionId.set(sessionId, sessionId);
}
```

This allows the room to restore client sessions after the server process restarts during development. The dev mode workaround is documented at [packages/core/src/Room.ts:1009-1014]().

Sources: [packages/core/src/Room.ts:1009-1014]()

---

## Implementation Details: Key Data Structures

### `_reconnections` Map

**Type**: `Record<reconnectionToken, [sessionId, Deferred<Client>]>`

Stores the mapping between reconnection tokens and their associated session IDs plus a deferred promise that resolves when reconnection occurs.

**Location**: [packages/core/src/Room.ts:135]()

### `reservedSeats` Map

**Type**: `Record<sessionId, [options, auth, consumed, isReconnection]>`

Tracks seat reservations, including reconnection seats. The fourth tuple element (`isReconnection`) indicates whether this seat is waiting for a reconnection.

**Location**: [packages/core/src/Room.ts:132]()

### `_reconnectingSessionId` Map

**Type**: `Map<sessionId, reconnectionToken>`

Temporary mapping used during the reconnection validation process to track which session IDs are currently in the process of reconnecting.

**Location**: [packages/core/src/Room.ts:136]()

### `reservedSeatTimeouts` Map

**Type**: `Record<sessionId, NodeJS.Timeout>`

Stores timeout handles for seat reservations, allowing them to be cleared when the client reconnects successfully or when cleanup is needed.

**Location**: [packages/core/src/Room.ts:133]()

Sources: [packages/core/src/Room.ts:130-136]()

---

## Related Error Codes

The following error codes are relevant to reconnection failures:

| Error Code | Scenario | Location |
|------------|----------|----------|
| `ErrorCode.MATCHMAKE_INVALID_ROOM_ID` | Room not found when attempting to reconnect | [packages/core/src/MatchMaker.ts:250]() |
| `ErrorCode.MATCHMAKE_UNHANDLED` | Missing `reconnectionToken` in options | [packages/core/src/MatchMaker.ts:255]() |
| `ErrorCode.MATCHMAKE_EXPIRED` | Invalid or expired reconnection token | [packages/core/src/MatchMaker.ts:268]() |
| `ErrorCode.MATCHMAKE_EXPIRED` | Seat reservation already consumed | [packages/core/src/Room.ts:725]() |

Sources: [packages/core/src/MatchMaker.ts:242-270](), [packages/core/src/Room.ts:697-842]()

---

# Page: Lobby and Queue Rooms

# Lobby and Queue Rooms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/test/Presence.test.ts
- bundles/colyseus/test/rooms/QueueRoom.test.ts
- packages/core/src/matchmaker/Lobby.ts
- packages/core/src/matchmaker/RegisteredHandler.ts
- packages/core/src/presence/LocalPresence.ts
- packages/core/src/presence/Presence.ts
- packages/core/src/rooms/LobbyRoom.ts
- packages/core/src/rooms/QueueRoom.ts
- packages/presence/redis-presence/src/index.ts

</details>



Colyseus ships two built-in room implementations that handle common matchmaking scenarios without requiring custom logic: `LobbyRoom` for broadcasting real-time room listings to connected clients, and `QueueRoom` for rank-based player matchmaking into new game rooms. This page documents both types, their configuration options, and the underlying pub/sub mechanism that powers `LobbyRoom`.

For information on how rooms are registered with the server, see [Room Registration and Definition](#4.1). For general room lifecycle hooks, see [Room Lifecycle](#3.1). For the Presence system that `LobbyRoom` subscribes to, see [Presence System](#6.1).

---

## LobbyRoom

`LobbyRoom` ([packages/core/src/rooms/LobbyRoom.ts:34-154]()) maintains a live list of all public, non-unlisted rooms and pushes incremental updates to each connected client. Clients may optionally send a `filter` message to restrict which rooms they receive.

### How It Works

**Diagram: LobbyRoom data flow from room events to client messages**

```mermaid
sequenceDiagram
    participant "GameRoom" as GameRoom
    participant "RegisteredHandler" as RegisteredHandler
    participant "Lobby.ts:updateLobby()" as updateLobby
    participant "Presence($lobby)" as Presence
    participant "Lobby.ts:subscribeLobby()" as subscribeLobby
    participant "LobbyRoom" as LobbyRoom
    participant "LobbyClient" as LobbyClient

    GameRoom->>RegisteredHandler: "lock / unlock / join / leave / dispose"
    RegisteredHandler->>updateLobby: "fires updateLobby(room)"
    updateLobby->>Presence: "publish('$lobby', roomId+flag)"
    Presence->>subscribeLobby: "callback(message)"
    subscribeLobby->>LobbyRoom: "callback(roomId, IRoomCache | null)"
    LobbyRoom->>LobbyClient: "send('+', [roomId, data]) or send('-', roomId)"
```

Sources: [packages/core/src/matchmaker/Lobby.ts:1-68](), [packages/core/src/rooms/LobbyRoom.ts:50-103](), [packages/core/src/matchmaker/RegisteredHandler.ts:76-91]()

#### The `$lobby` Presence Channel

The string constant `LOBBY_CHANNEL = '$lobby'` ([packages/core/src/matchmaker/Lobby.ts:6]()) is the Presence topic that coordinates all lobby updates.

- `updateLobby(room, removed)` ([packages/core/src/matchmaker/Lobby.ts:19-31]()) publishes a comma-separated message: `"<roomId>,0"` (updated) or `"<roomId>,1"` (removed). It skips rooms marked `unlisted` or `private`.
- `subscribeLobby(callback)` ([packages/core/src/matchmaker/Lobby.ts:33-68]()) subscribes to `$lobby`, parses messages, and calls `matchMaker.query({ roomId })` to fetch the full `IRoomCache` before invoking the callback. A `removedRoomIds` set guards against race conditions where a query completes after the room was already removed.

#### Enabling Real-Time Listing for a Room Type

For a game room type to appear in `LobbyRoom`, its `RegisteredHandler` must call `enableRealtimeListing()`:

```
server.define("my_room", MyRoom).enableRealtimeListing();
```

This hooks into `create`, `lock`, `unlock`, `join`, `leave`, `visibility-change`, `metadata-change`, and `dispose` events, calling `updateLobby` on each ([packages/core/src/matchmaker/RegisteredHandler.ts:76-91]()).

#### LobbyRoom Lifecycle

| Hook | Behavior |
|---|---|
| `onCreate` | Subscribes to `$lobby` via `subscribeLobby`. Queries all non-private, non-unlisted rooms as initial state. Marks itself `unlisted` to avoid self-listing. |
| `onJoin` | Stores per-client `LobbyOptions`. Immediately sends the full (filtered) room list via `client.send('rooms', ...)`. |
| `onLeave` | Deletes the client's entry from `clientOptions`. |
| `onDispose` | Calls `unsubscribeLobby()` to clean up the Presence subscription. |

Sources: [packages/core/src/rooms/LobbyRoom.ts:50-121]()

#### Client-Side Filtering

Each client can send a `filter` message to restrict their view. The `FilterInput` interface accepts:

| Field | Type | Description |
|---|---|---|
| `name` | `string` | Match rooms with this exact `name` field. |
| `metadata` | `object` | Match rooms where each key in `metadata` equals the room's corresponding metadata value. |

The `filter` message handler ([packages/core/src/rooms/LobbyRoom.ts:41-48]()) updates the stored filter and immediately re-sends the filtered list. Subsequent `+` and `-` updates also apply the filter per-client ([packages/core/src/rooms/LobbyRoom.ts:55-98]()).

The `filterItemForClient` method ([packages/core/src/rooms/LobbyRoom.ts:131-152]()) performs exact equality checks on `name` and each metadata field.

#### Messages Sent to Clients

| Message Type | Payload | When Sent |
|---|---|---|
| `rooms` | `IRoomCache[]` | On join, or when client sends a `filter` update. |
| `+` | `[roomId: string, room: IRoomCache]` | A room was added or its data changed. |
| `-` | `roomId: string` | A room was removed or became invisible. |

Sources: [packages/core/src/rooms/LobbyRoom.ts:17-24]()

---

**Diagram: LobbyRoom code entity relationships**

```mermaid
classDiagram
    class LobbyRoom {
        +rooms IRoomCache[]
        +clientOptions Map~sessionId LobbyOptions~
        +unsubscribeLobby Function
        +onCreate(options)
        +onJoin(client, options)
        +onLeave(client)
        +onDispose()
        #filterItemsForClient(options) IRoomCache[]
        #filterItemForClient(room, filter) bool
    }
    class FilterInput {
        +name string
        +metadata any
    }
    class LobbyOptions {
        +filter FilterInput
    }
    class RegisteredHandler {
        +realtimeListingEnabled bool
        +enableRealtimeListing()
    }
    class Lobby_ts {
        +updateLobby(room, removed)
        +subscribeLobby(callback)
        LOBBY_CHANNEL = "$lobby"
    }
    LobbyRoom --> LobbyOptions
    LobbyOptions --> FilterInput
    LobbyRoom --> Lobby_ts : "subscribeLobby on onCreate"
    RegisteredHandler --> Lobby_ts : "updateLobby on room events"
```

Sources: [packages/core/src/rooms/LobbyRoom.ts:1-154](), [packages/core/src/matchmaker/Lobby.ts:1-68](), [packages/core/src/matchmaker/RegisteredHandler.ts:62-91]()

---

## QueueRoom

`QueueRoom` ([packages/core/src/rooms/QueueRoom.ts:132-442]()) is a built-in room that accumulates players and periodically groups them by rank similarity. When a group reaches the required size, the `QueueRoom` creates a target game room and distributes seat reservations to the matched clients.

### Configuration: `QueueOptions`

All options are passed to `QueueRoom.onCreate` and configure the matching behavior:

| Option | Type | Default | Description |
|---|---|---|---|
| `matchRoomName` | `string` | *(required)* | Name of the room type to create when a group is ready. |
| `maxPlayers` | `number` | `4` | Players per match group before the group is dispatched. |
| `maxWaitingCycles` | `number` | `15` | Cycles before an incomplete group is allowed to start (requires `allowIncompleteGroups`). |
| `maxWaitingCyclesForPriority` | `number` | `10` | Cycles before a client gains `highPriority`, overriding rank incompatibility. |
| `maxTeamSize` | `number` | *(none)* | If set, enables team-based matching; teams of this size are grouped together. |
| `allowIncompleteGroups` | `boolean` | `false` | Allow a group to start with fewer than `maxPlayers` after `maxWaitingCycles`. |
| `compare` | `function` | rank diff ≤10 or ratio ≤2 | Custom function `(client, group) => boolean` determining rank compatibility. |
| `onGroupReady` | `function` | `matchMaker.createRoom(matchRoomName, {})` | Async function called with `QueueMatchGroup`; must return an `IRoomCache`. Overrides `matchRoomName`. |

Sources: [packages/core/src/rooms/QueueRoom.ts:9-54](), [packages/core/src/rooms/QueueRoom.ts:168-206]()

### Client Data: `QueueClientData`

When a client joins, their `options` object is read and stored as `client.userData`:

| Field | Type | Description |
|---|---|---|
| `rank` | `number` | Used for group compatibility checks. |
| `teamId` | `string` | Optional. Groups clients into named teams before cross-team matching. |
| `currentCycle` | `number` | Incremented each `reassignMatchGroups` call. |
| `highPriority` | `boolean` | Set when `currentCycle >= maxWaitingCyclesForPriority`. |
| `group` | `QueueMatchGroup` | Current group assignment. |
| `confirmed` | `boolean` | Set when client sends the `confirm` message after receiving a seat. |

Sources: [packages/core/src/rooms/QueueRoom.ts:69-110]()

### Match Cycle

`QueueRoom` uses `setSimulationInterval` to call `reassignMatchGroups` every `cycleTickInterval` milliseconds (default: `1000ms`).

**Diagram: QueueRoom match cycle**

```mermaid
flowchart TD
    A["setSimulationInterval (cycleTickInterval=1000ms)"]
    B["reassignMatchGroups()"]
    C{"maxTeamSize set?"}
    D["redistributeTeams(sortedClients)"]
    E["redistributeClients(sortedClients)"]
    F["evaluateHighPriorityGroups()"]
    G["processGroupsReady()"]
    H{"group.ready?"}
    I["onGroupReady(group) => IRoomCache"]
    J["matchMaker.reserveMultipleSeatsFor(room, clients)"]
    K["client.send('seat', seatReservation)"]
    L["client.send('clients', queueCount)"]

    A --> B
    B --> C
    C -- "yes" --> D
    C -- "no" --> E
    D --> F
    E --> F
    F --> G
    G --> H
    H -- "yes" --> I
    I --> J
    J --> K
    H -- "no" --> L
```

Sources: [packages/core/src/rooms/QueueRoom.ts:232-441]()

### Group Distribution Logic

#### Without Teams (`redistributeClients`)

Clients are sorted by `rank` ascending. Iterating in order:
1. If the current group is non-empty and `compare(client, group)` returns `false` (and client is not `highPriority`), a new group is created.
2. The client is added to the current group; `averageRank` is recalculated.
3. When `clients.length === maxPlayers`, the group is marked `ready` and a new group starts.
4. If `currentCycle >= maxWaitingCycles` and `allowIncompleteGroups`, the group is added to `highPriorityGroups`.
5. If `currentCycle >= maxWaitingCyclesForPriority`, `client.userData.highPriority = true`.

#### With Teams (`redistributeTeams`)

Clients sharing the same `teamId` are grouped into `QueueMatchTeam` objects. Teams are sorted by `averageRank` ascending and then fed into `redistributeClients` in slices of `maxTeamSize`.

Sources: [packages/core/src/rooms/QueueRoom.ts:317-371](), [packages/core/src/rooms/QueueRoom.ts:268-315]()

#### Default `compare` Function

```
diff = |client.rank - group.averageRank|
diffRatio = diff / group.averageRank
compatible = (diff < 10 || diffRatio <= 2)
```

Sources: [packages/core/src/rooms/QueueRoom.ts:125-130]()

### Dispatching a Ready Group

When `processGroupsReady` finds `group.ready === true` ([packages/core/src/rooms/QueueRoom.ts:386-441]()):

1. `onGroupReady(group)` is called (async). By default this calls `matchMaker.createRoom(this.matchRoomName, {})`.
2. `matchMaker.reserveMultipleSeatsFor(room, clients)` reserves a seat for each client in the group, passing their `sessionId`, `options`, and `auth`.
3. Each client receives `client.send('seat', seatReservation)` where `seatReservation` is built by `matchMaker.buildSeatReservation`.
4. On failure, all clients in the group receive `client.leave(1011, errorMessage)`.

After receiving the `seat` message, the client is expected to connect to the new room using the seat reservation. The client then sends a `confirm` message back to the `QueueRoom`, which triggers `client.leave(CloseCode.NORMAL_CLOSURE)`.

### Messages Exchanged

| Direction | Type | Payload | Description |
|---|---|---|---|
| Server → Client | `clients` | `number` | Current number of players in the client's match group. |
| Server → Client | `seat` | `ISeatReservation` | Seat reservation for the matched game room. |
| Client → Server | `filter` | `FilterInput` | *(LobbyRoom only)* Filter to apply to room listings. |
| Client → Server | `confirm` | *(any)* | Client acknowledges the seat and leaves the queue room. |

Sources: [packages/core/src/rooms/QueueRoom.ts:116-122](), [packages/core/src/rooms/QueueRoom.ts:156-166](), [packages/core/src/rooms/LobbyRoom.ts:17-24]()

---

**Diagram: QueueRoom code entity relationships**

```mermaid
classDiagram
    class QueueRoom {
        +maxPlayers number
        +maxWaitingCycles number
        +maxWaitingCyclesForPriority number
        +maxTeamSize number
        +allowIncompleteGroups bool
        +cycleTickInterval number
        +groups QueueMatchGroup[]
        +highPriorityGroups QueueMatchGroup[]
        +matchRoomName string
        +compare(client, group) bool
        +onGroupReady(group) IRoomCache
        +onCreate(options)
        +onJoin(client, options)
        +addToQueue(client, queueData)
        +reassignMatchGroups()
        +redistributeClients(clients, group, totalRank)
        +redistributeTeams(clients)
        +evaluateHighPriorityGroups()
        +processGroupsReady()
    }
    class QueueOptions {
        +matchRoomName string
        +maxPlayers number
        +maxWaitingCycles number
        +maxWaitingCyclesForPriority number
        +maxTeamSize number
        +allowIncompleteGroups bool
        +compare Function
        +onGroupReady Function
    }
    class QueueMatchGroup {
        +averageRank number
        +clients Client[]
        +ready bool
        +confirmed number
    }
    class QueueMatchTeam {
        +averageRank number
        +clients Client[]
        +teamId string
    }
    class QueueClientData {
        +rank number
        +teamId string
        +currentCycle number
        +highPriority bool
        +group QueueMatchGroup
        +confirmed bool
        +options any
    }
    QueueRoom --> QueueOptions : "configured via onCreate"
    QueueRoom --> QueueMatchGroup : "groups[]"
    QueueRoom --> QueueMatchTeam : "used in redistributeTeams"
    QueueMatchGroup --> QueueClientData : "client.userData"
```

Sources: [packages/core/src/rooms/QueueRoom.ts:1-442]()

---

## Summary Comparison

| Feature | `LobbyRoom` | `QueueRoom` |
|---|---|---|
| File | `packages/core/src/rooms/LobbyRoom.ts` | `packages/core/src/rooms/QueueRoom.ts` |
| Purpose | Display live room listings | Rank-based player matchmaking |
| State mechanism | Presence pub/sub (`$lobby`) | Internal timer + group arrays |
| Clients join then | Receive `rooms`, `+`, `-` updates | Wait in groups; receive `seat` reservation |
| Creates new rooms? | No | Yes, via `matchMaker.createRoom` |
| Requires enableRealtimeListing? | On the *tracked* rooms, yes | No |
| `autoDispose` default | Standard (inherits `Room`) | Standard (inherits `Room`) |

Sources: [packages/core/src/rooms/LobbyRoom.ts:1-154](), [packages/core/src/rooms/QueueRoom.ts:1-442](), [packages/core/src/matchmaker/Lobby.ts:1-68](), [packages/core/src/matchmaker/RegisteredHandler.ts:76-91]()

---

# Page: MatchMaker System

# MatchMaker System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/test/Driver.test.ts
- bundles/colyseus/test/MatchMaker.test.ts
- bundles/colyseus/test/utils/index.ts
- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Room.ts
- packages/core/src/utils/Utils.ts
- packages/drivers/drizzle-driver/package.json
- packages/drivers/drizzle-driver/src/PostgresDriver.ts
- packages/drivers/drizzle-driver/src/utils.ts

</details>



The MatchMaker is the coordination layer responsible for creating rooms, routing clients to room instances, and maintaining room state across processes. It is implemented as a stateful module singleton exported as `matchMaker` from `@colyseus/core`, rather than a class. It uses a **Driver** for persistent room metadata storage and **Presence** for inter-process pub/sub communication.

This page covers the matchMaker's overall role, internal state, initialization lifecycle, and cross-cutting concerns (process selection, health checks, graceful shutdown). For the specifics of:
- Room type registration and filter/sort options → see [Room Registration and Definition](#4.1)
- Client-facing matchmaking methods (`joinOrCreate`, `join`, `create`, `joinById`, `reconnect`) → see [Client Matchmaking](#4.2)
- Cross-process method invocation (`remoteRoomCall`) → see [Remote Room Calls](#4.3)
- Presence and Driver implementations → see [Distributed Architecture](#6)

---

## Module Structure

The matchMaker is not a class. It is a collection of exported functions and mutable module-level variables in [packages/core/src/MatchMaker.ts]().

**Key module-level state:**

| Variable | Type | Purpose |
|---|---|---|
| `processId` | `string` | Unique identifier for this server process |
| `publicAddress` | `string` | Public hostname used in seat reservations |
| `presence` | `Presence` | Pub/sub and key-value store for IPC |
| `driver` | `MatchMakerDriver` | Persistent store for room metadata (`IRoomCache`) |
| `state` | `MatchMakerState` | Current lifecycle state of the matchMaker |
| `onReady` | `Deferred` | Resolves when `setup()` completes |
| `selectProcessIdToCreateRoom` | `SelectProcessIdCallback` | Strategy for selecting which process creates a room |
| `handlers` | `{ [id: string]: RegisteredHandler }` | Map of room name → `RegisteredHandler` |
| `rooms` | `{ [roomId: string]: Room }` | Map of `roomId` → local `Room` instance |

Sources: [packages/core/src/MatchMaker.ts:35-52]()

---

## MatchMaker State Machine

The matchMaker progresses through three states defined by `MatchMakerState`:

**MatchMaker State Machine**

```mermaid
stateDiagram-v2
    [*] --> "INITIALIZING": "setup() called"
    "INITIALIZING" --> "READY": "accept() called"
    "READY" --> "SHUTTING_DOWN": "gracefullyShutdown() called"
    "SHUTTING_DOWN" --> [*]
```

| State | Value | Description |
|---|---|---|
| `INITIALIZING` | `0` | `setup()` has been called; `processId` and `driver` are being initialized |
| `READY` | `1` | `accept()` has completed; matchMaker is receiving room creation requests |
| `SHUTTING_DOWN` | `2` | `gracefullyShutdown()` is in progress; no new rooms are accepted |

Sources: [packages/core/src/MatchMaker.ts:69-80]()

---

## Initialization Sequence

Server startup calls `setup()` then `accept()` in sequence.

**Initialization Call Sequence**

```mermaid
sequenceDiagram
    participant "Server" as server
    participant "matchMaker" as mm
    participant "Presence" as pres
    participant "MatchMakerDriver" as drv
    participant "stats" as stats

    server->>mm: "setup(presence, driver, publicAddress)"
    mm->>pres: "initialize LocalPresence or RedisPresence"
    mm->>drv: "driver.boot() (if available)"
    mm->>mm: "processId = generateId()"
    mm->>mm: "onReady.resolve()"
    mm-->>server: "state = INITIALIZING → done"

    server->>mm: "accept()"
    mm->>pres: "subscribeIPC(getProcessChannel(), handler)"
    mm->>mm: "healthCheckAllProcesses()"
    mm->>stats: "stats.setAutoPersistInterval()"
    mm->>stats: "stats.persist()"
    mm-->>server: "state = READY"
```

### `setup()`

[packages/core/src/MatchMaker.ts:84-125]()

`setup()` accepts optional overrides for `presence`, `driver`, `publicAddress`, and `selectProcessIdToCreateRoom`. If not provided, defaults are resolved via `getDefaultPresence()` and `getDefaultDriver()` (which read environment variables like `REDIS_URI`). It then calls `driver.boot()` if the driver implements it.

In dev mode (`isDevMode`), it attempts to retrieve a previously cached `processId` from disk so rooms can be restored across restarts.

### `accept()`

[packages/core/src/MatchMaker.ts:132-173]()

`accept()` subscribes to the process-level IPC channel (keyed as `p:{processId}`) to receive two types of requests:

- `'healthcheck'` — responds `true` to signal the process is alive.
- Any other method — treated as a remote room creation request, forwarded to `handleCreateRoom()`.

After subscribing, it calls `healthCheckAllProcesses()` to clean up stale processes from previous ungraceful shutdowns, then sets `state = READY`.

Sources: [packages/core/src/MatchMaker.ts:84-173]()

---

## Core Concepts

### Room Cache (`IRoomCache`)

Each live room is represented in the driver as an `IRoomCache` entry. This is the record that matchmaking queries use to find available rooms.

| Field | Type | Description |
|---|---|---|
| `roomId` | `string` | Unique 9-character room identifier |
| `name` | `string` | Room type name (as registered in `defineRoomType`) |
| `processId` | `string` | ID of the process hosting this room |
| `clients` | `number` | Count of connected (+ reserved) clients |
| `maxClients` | `number` | Maximum allowed clients |
| `locked` | `boolean` | Whether the room rejects new joins |
| `private` | `boolean` | Whether the room is excluded from `joinOrCreate` |
| `metadata` | `any` | Arbitrary room-level data for filtering |
| `publicAddress` | `string` | Public hostname for client connection |
| `unlisted` | `boolean` | Whether the room is hidden from lobby listings |

Sources: [packages/core/src/MatchMaker.ts:18](), [packages/drivers/drizzle-driver/src/PostgresDriver.ts:21-33]()

### Seat Reservation (`ISeatReservation`)

Every matchmaking entry point returns an `ISeatReservation`. This is a lightweight object sent to the client; the client then opens a WebSocket using it.

| Field | Description |
|---|---|
| `roomId` | The room to connect to |
| `sessionId` | Pre-assigned session identifier for the client |
| `name` | Room type name |
| `processId` | Process hosting the room |
| `publicAddress` | Optional override hostname for connection |

Sources: [packages/core/src/MatchMaker.ts:843-858]()

---

## Room Type Registry

Room types are registered via `defineRoomType()`, which stores a `RegisteredHandler` keyed by room name in the module-level `handlers` map.

```
matchMaker.defineRoomType("battle", BattleRoom)
  → handlers["battle"] = new RegisteredHandler(BattleRoom, defaultOptions)
```

The `getHandler(roomName)` function looks up this registry and throws `MATCHMAKE_NO_HANDLER` if the name is not found. This is called by all matchmaking entry points before querying the driver.

See [Room Registration and Definition](#4.1) for `filterBy()`, `sortBy()`, `enableRealtimeListing()`, and metadata extraction.

Sources: [packages/core/src/MatchMaker.ts:389-431]()

---

## Matchmaking Flow

**Matchmaking: joinOrCreate Flow**

```mermaid
flowchart TD
    A["joinOrCreate(roomName, clientOptions)"] --> B["callOnAuth(roomName, ...)"]
    B --> C["findOneRoomAvailable(roomName, clientOptions)"]
    C -- "room found" --> G["reserveSeatFor(room, ...)"]
    C -- "no room" --> D["concurrentJoinOrCreateRoomLock(handler, concurrencyKey)"]
    D -- "room created concurrently" --> E["findOneRoomAvailable (retry)"]
    E -- "found" --> G
    E -- "not found" --> F["createRoom(roomName, clientOptions)"]
    F --> G
    G -- "SeatReservationError" --> A
    G -- "success" --> H["ISeatReservation"]
```

The retry wrapper around `joinOrCreate` uses `SeatReservationError` as its whitelist — up to 5 retries with exponential backoff are attempted when seat reservation fails due to race conditions.

Sources: [packages/core/src/MatchMaker.ts:178-218]()

---

## Room Creation

`createRoom()` selects which process should host the new room, then either creates it locally or delegates to the selected process via IPC.

**Room Creation: Process Selection and Delegation**

```mermaid
flowchart TD
    A["createRoom(roomName, clientOptions)"] --> B["selectProcessIdToCreateRoom(roomName, clientOptions)"]
    B -- "selectedProcessId == processId" --> C["handleCreateRoom(roomName, clientOptions)"]
    B -- "selectedProcessId != processId" --> D["requestFromIPC(getProcessChannel(selectedProcessId), ...)"]
    D -- "IPC timeout" --> E["healthCheckProcessId(selectedProcessId)"]
    E -- "process alive" --> F["throw ServerError"]
    E -- "process dead" --> G["stats.excludeProcess(selectedProcessId)"]
    G --> C
    D -- "success" --> H["IRoomCache"]
    C --> H
```

### `handleCreateRoom()`

[packages/core/src/MatchMaker.ts:522-625]()

This function runs on the process that will host the room:

1. Instantiates `new handler.klass()`.
2. Calls `room['__init__']()` to set up state/patchRate/autoDispose property interceptors.
3. Assigns `room.roomId`, `room.roomName`, `room.presence`.
4. Initializes `room['_listing']` via `initializeRoomCache(...)`.
5. Calls `await room.onCreate(options)`.
6. Sets `room['_internalState'] = RoomInternalState.CREATED`.
7. Registers event listeners on `room['_events']`: `lock`, `unlock`, `join`, `leave`, `dispose`.
8. Calls `createRoomReferences(room, true)` to index the room in the local `rooms` map and subscribe to the room's IPC channel.
9. Calls `driver.persist(room['_listing'], true)` to write the room to the backing store.

### Default Process Selection

The default `selectProcessIdToCreateRoom` fetches all process stats and returns the `processId` with the fewest active rooms:

```
(await stats.fetchAll())
  .sort((p1, p2) => p1.roomCount > p2.roomCount ? 1 : -1)[0]?.processId || processId
```

This can be overridden by passing a custom `SelectProcessIdCallback` to `setup()`.

Sources: [packages/core/src/MatchMaker.ts:446-520](), [packages/core/src/MatchMaker.ts:49-52]()

---

## Seat Reservation

`reserveSeatFor()` is called after a room is selected or created. It calls `remoteRoomCall(room.roomId, '_reserveSeat', [sessionId, options, authData])`, which may cross a process boundary via IPC.

**Seat Reservation Flow**

```mermaid
sequenceDiagram
    participant "matchMaker" as mm
    participant "remoteRoomCall" as rrc
    participant "Room._reserveSeat" as rs

    mm->>rrc: "remoteRoomCall(roomId, '_reserveSeat', [sessionId, ...])"
    alt "room is local"
        rrc->>rs: "room._reserveSeat(sessionId, options, authData)"
        rs-->>rrc: "true / false"
    else "room is remote"
        rrc->>rrc: "requestFromIPC(getRoomChannel(roomId), '_reserveSeat', ...)"
        rrc-->>mm: "true / false"
    end
    mm->>mm: "buildSeatReservation(room, sessionId)"
    mm-->>mm: "ISeatReservation"
```

If `_reserveSeat` returns `false` or the IPC call times out, a `SeatReservationError` is thrown. The `joinOrCreate` retry loop catches this and retries up to 5 times.

Sources: [packages/core/src/MatchMaker.ts:740-779]()

---

## Inter-Process Communication

The matchMaker uses two IPC channel types, both keyed on `presence`:

| Channel | Key Pattern | Purpose |
|---|---|---|
| Process channel | `p:{processId}` | Receive room creation requests and health checks |
| Room channel | `r:{roomId}` | Receive `remoteRoomCall` invocations for a specific room |

`subscribeIPC` registers a listener on the presence pub/sub layer. `requestFromIPC` sends a request and awaits a response within `REMOTE_ROOM_SHORT_TIMEOUT` (default: 2000ms, overridable with `COLYSEUS_PRESENCE_SHORT_TIMEOUT`).

**IPC Channel Architecture**

```mermaid
flowchart LR
    subgraph "Process A"
        mmA["matchMaker (processId=A)"]
        rA["rooms{roomId1, roomId2}"]
    end
    subgraph "Process B"
        mmB["matchMaker (processId=B)"]
        rB["rooms{roomId3}"]
    end
    subgraph "Presence (Redis / LocalPresence)"
        pA["p:A (subscribeIPC)"]
        pB["p:B (subscribeIPC)"]
        rCh1["r:roomId1 (subscribeIPC)"]
        rCh3["r:roomId3 (subscribeIPC)"]
    end

    mmA -->|"requestFromIPC"| pB
    mmB -->|"requestFromIPC"| pA
    mmA -->|"requestFromIPC"| rCh3
    mmB -->|"requestFromIPC"| rCh1
```

Sources: [packages/core/src/MatchMaker.ts:139-150](), [packages/core/src/MatchMaker.ts:350-387]()

---

## Health Checks

Health checks detect and clean up dead processes to prevent stale `IRoomCache` entries from being served to clients.

### `healthCheckAllProcesses()`

[packages/core/src/MatchMaker.ts:875-889]()

Called once during `accept()`. Fetches all entries from `stats`, then for any `processId` that is not the current process and whose IPC channel is not active, calls `healthCheckProcessId()`.

### `healthCheckProcessId(processId)`

[packages/core/src/MatchMaker.ts:895-941]()

Sends a `healthcheck` IPC request to `getProcessChannel(processId)`. If the process responds within `REMOTE_ROOM_SHORT_TIMEOUT`:
- The process is considered healthy.

If it times out:
- `stats.excludeProcess(processId)` removes it from the stats store.
- `driver.cleanup(processId)` removes all `IRoomCache` entries for that process.

Health checks are also triggered automatically when `_reserveSeat` IPC calls time out during matchmaking.

Health check behavior can be disabled globally with `setHealthChecksEnabled(false)`.

Sources: [packages/core/src/MatchMaker.ts:62-65](), [packages/core/src/MatchMaker.ts:875-941]()

---

## Graceful Shutdown

`gracefullyShutdown()` moves the matchMaker to `SHUTTING_DOWN` and drains all active rooms.

[packages/core/src/MatchMaker.ts:703-735]()

**Shutdown sequence:**

1. Sets `state = SHUTTING_DOWN`.
2. In dev mode, calls `cacheRoomHistory(rooms)` to persist room state and client reservations to disk.
3. Calls `lockAndDisposeAll()`:
   - Removes the current `processId` from the stats store (`stats.excludeProcess(processId)`).
   - Locks all local rooms.
   - Calls `room.onBeforeShutdown()` on each room.
   - Waits for the `no-active-rooms` event (fired when `stats.local.roomCount` reaches 0).
4. Calls `driver.cleanup(processId)` via `removeRoomsByProcessId()`.
5. Unsubscribes from the process IPC channel.
6. Calls `disconnectAll()` with `CloseCode.SERVER_SHUTDOWN`.

Sources: [packages/core/src/MatchMaker.ts:659-735]()

---

## Relationship to Room

The `Room` class interacts with `matchMaker` in several ways:

| Room action | matchMaker interaction |
|---|---|
| `room.lock()` | `driver.update(listing, { $set: { locked: true } })` |
| `room.unlock()` | `driver.update(listing, { $set: { locked: false } })` |
| `room.setMetadata()` | `driver.persist(listing)` |
| `room.setMatchmaking()` | `driver.update(listing, { $set: updates })` |
| `room.setPrivate()` | `driver.persist(listing)` |
| `room.disconnect()` | `driver.remove(listing.roomId)` |
| Client join/leave | `driver.update(listing, { $inc: { clients: ±1 } })` |

The `Room._listing` property holds a reference to the live `IRoomCache` object managed by the driver. All matchmaking-relevant mutations go through this object.

Sources: [packages/core/src/Room.ts:829-869](), [packages/core/src/Room.ts:674-709]()

---

## Summary: Key Functions and Their Locations

**Functions in `packages/core/src/MatchMaker.ts`**

| Function | Line range | Role |
|---|---|---|
| `setup()` | 84–125 | Initialize presence, driver, processId |
| `accept()` | 132–173 | Subscribe to IPC, run health checks, set READY |
| `joinOrCreate()` | 178–219 | Find or create a room for a client |
| `create()` | 224–228 | Always create a new room |
| `join()` | 233–244 | Join an existing room (fail if none) |
| `joinById()` | 287–300 | Join a specific room by ID |
| `reconnect()` | 249–276 | Resume a session via reconnection token |
| `createRoom()` | 446–520 | Select process and create or delegate room creation |
| `handleCreateRoom()` | 522–625 | Instantiate and initialize room on local process |
| `reserveSeatFor()` | 740–779 | Reserve a seat in a room via remoteRoomCall |
| `remoteRoomCall()` | 350–387 | Call a method on a room (local or via IPC) |
| `defineRoomType()` | 389–409 | Register a room class under a name |
| `healthCheckAllProcesses()` | 875–889 | Validate all known processes on startup |
| `healthCheckProcessId()` | 895–941 | Ping a specific process and clean up if dead |
| `gracefullyShutdown()` | 703–735 | Drain rooms and shut down |
| `findOneRoomAvailable()` | 321–339 | Query driver for an unlocked, public room |
| `query()` | 305–310 | Raw driver query for room listing |
| `buildSeatReservation()` | 842–858 | Build `ISeatReservation` from room and sessionId |

---

# Page: Room Registration and Definition

# Room Registration and Definition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/test/rooms/QueueRoom.test.ts
- packages/core/src/Server.ts
- packages/core/src/Transport.ts
- packages/core/src/index.ts
- packages/core/src/matchmaker/Lobby.ts
- packages/core/src/matchmaker/RegisteredHandler.ts
- packages/core/src/matchmaker/controller.ts
- packages/core/src/rooms/LobbyRoom.ts
- packages/core/src/rooms/QueueRoom.ts
- packages/core/src/router/index.ts
- packages/example/src/MyRoom.ts
- packages/example/src/app.config.ts
- packages/example/src/defineServer.ts
- packages/example/src/sdk_fullstack_types.ts

</details>



This document explains how room types are registered with the Colyseus server using `defineRoomType()`, how the `RegisteredHandler` class manages room configurations, and how room filtering and default options work. For information about the matchmaking process after rooms are registered, see [Client Matchmaking](#4.2). For details about the Room class lifecycle itself, see [Room Lifecycle](#3.1).

## Overview

Before clients can join rooms, room types must be registered with the server through the `defineRoomType()` function. This registration process creates a `RegisteredHandler` instance that stores the room class, configuration options, and filtering logic. The MatchMaker uses these registered handlers to instantiate rooms and match clients appropriately.

**Sources:** [packages/core/src/MatchMaker.ts:380-399]()

## Room Type Registration

### The defineRoomType Function

The `defineRoomType()` function is the primary API for registering room types with the server. It takes three parameters and returns a `RegisteredHandler` instance.

```mermaid
graph TB
    subgraph "Room Registration Flow"
        define["defineRoomType(roomName, klass, defaultOptions)"]
        handler["new RegisteredHandler()"]
        store["handlers[roomName] = handler"]
        check["Check onAuth() definition"]
        
        define --> handler
        handler --> store
        store --> check
    end
    
    subgraph "Handler Storage"
        handlers["handlers: {[id: string]: RegisteredHandler}"]
    end
    
    subgraph "Room Class"
        klass["Room Class<br/>(extends Room)"]
        onCreate["onCreate()"]
        onJoin["onJoin()"]
        onAuth["onAuth()<br/>(static or instance)"]
        
        klass --> onCreate
        klass --> onJoin
        klass --> onAuth
    end
    
    store --> handlers
    check --> onAuth
```

**Function Signature:**

```typescript
function defineRoomType<T extends Type<Room>>(
  roomName: string,
  klass: T,
  defaultOptions?: Parameters<NonNullable<InstanceType<T>['onCreate']>>[0],
): RegisteredHandler
```

**Parameters:**
- `roomName`: Unique identifier for the room type (used in matchmaking requests)
- `klass`: The Room class constructor
- `defaultOptions`: Optional default options that will be merged with client-provided options during `onCreate()`

**Sources:** [packages/core/src/MatchMaker.ts:380-399]()

### Registration Example

```typescript
// Simple registration
server.define("game_room", GameRoom);

// With default options
server.define("battle", BattleRoom, {
  mode: "deathmatch",
  maxDuration: 300
});

// With custom room handler configuration
const handler = server.define("lobby", LobbyRoom)
  .filterBy(['region', 'gameMode'])
  .sortBy({ clients: -1 });
```

**Sources:** [bundles/colyseus/test/Integration.test.ts:52-54](), [packages/core/src/MatchMaker.ts:380-399]()

## The RegisteredHandler Class

The `RegisteredHandler` class wraps a room type with its configuration and provides an event system for room lifecycle monitoring. Each registered room type has exactly one `RegisteredHandler` instance stored in the `handlers` object.

```mermaid
graph LR
    subgraph "RegisteredHandler Instance"
        name["name: string"]
        klass["klass: Type<Room>"]
        options["options: any"]
        filterOptions["getFilterOptions(opts)"]
        sortOptions["sortOptions: SortOptions"]
        events["EventEmitter"]
    end
    
    subgraph "Event Types"
        create["'create'"]
        join["'join'"]
        leave["'leave'"]
        lock["'lock'"]
        unlock["'unlock'"]
        visibility["'visibility-change'"]
        dispose["'dispose'"]
    end
    
    events --> create
    events --> join
    events --> leave
    events --> lock
    events --> unlock
    events --> visibility
    events --> dispose
```

### Handler Storage

All registered handlers are stored in the module-level `handlers` object:

| Variable | Type | Location | Purpose |
|----------|------|----------|---------|
| `handlers` | `{[id: string]: RegisteredHandler}` | [packages/core/src/MatchMaker.ts:40]() | Maps room names to their handlers |
| `rooms` | `{[roomId: string]: Room}` | [packages/core/src/MatchMaker.ts:41]() | Maps room IDs to active room instances |

**Sources:** [packages/core/src/MatchMaker.ts:40-41]()

### Handler Retrieval

```typescript
// Get a handler (throws error if not found)
function getHandler(roomName: string): RegisteredHandler

// Get the room class
function getRoomClass(roomName: string): Type<Room>

// Remove a room type
function removeRoomType(roomName: string): void
```

The `getHandler()` function is used internally by the MatchMaker whenever a room needs to be created or matched. It throws a `ServerError` with code `MATCHMAKE_NO_HANDLER` if the room type is not registered.

**Sources:** [packages/core/src/MatchMaker.ts:411-423]()

## Room Filtering and Sorting

### Filter Options

The `RegisteredHandler.getFilterOptions()` method extracts specific properties from client options to use as matchmaking criteria. This enables room filtering based on player preferences like region, game mode, or skill level.

```mermaid
graph TB
    subgraph "Matchmaking with Filters"
        client["Client Options<br/>{region: 'us-east', mode: 'ranked'}"]
        handler["RegisteredHandler"]
        filter["getFilterOptions()"]
        query["Driver Query"]
        
        client --> handler
        handler --> filter
        filter --> query
    end
    
    subgraph "Driver Query Construction"
        base["Base Query:<br/>locked: false<br/>name: roomName<br/>private: false"]
        filtered["+ Filter Options"]
        final["Final Query"]
        
        base --> filtered
        filtered --> final
    end
    
    query --> base
```

### Filter Configuration

Filters are configured using the `.filterBy()` method on the `RegisteredHandler`:

```typescript
server.define("game", GameRoom)
  .filterBy(['region', 'gameMode', 'skillLevel']);
```

When a client calls `joinOrCreate` with options `{region: 'us-east', gameMode: 'ctf', skillLevel: 3}`, the MatchMaker will only consider rooms that match these exact filter values.

**Sources:** [packages/core/src/MatchMaker.ts:312-330]()

### Sort Options

The `sortOptions` property determines the order in which available rooms are considered during matchmaking:

```typescript
// Sort by number of clients (descending)
handler.sortBy({ clients: -1 });

// Sort by creation time (ascending)  
handler.sortBy({ createdAt: 1 });
```

The `SortOptions` type is defined by the Driver interface and typically follows MongoDB-style sort syntax (`1` for ascending, `-1` for descending).

**Sources:** [packages/core/src/MatchMaker.ts:317-322]()

## Default Options

Default options provided during `defineRoomType()` are merged with client-provided options before being passed to `onCreate()`. This enables server-side defaults that can be overridden by clients.

```mermaid
sequenceDiagram
    participant Client
    participant MatchMaker
    participant Handler as RegisteredHandler
    participant Room
    
    Client->>MatchMaker: create("game", {map: "desert"})
    MatchMaker->>Handler: Get default options
    Handler-->>MatchMaker: {maxPlayers: 10, timeout: 300}
    MatchMaker->>MatchMaker: merge(clientOptions, defaultOptions)
    Note over MatchMaker: Result: {map: "desert", maxPlayers: 10, timeout: 300}
    MatchMaker->>Room: onCreate(mergedOptions)
```

### Option Merging

The merge happens during room creation in `handleCreateRoom()`:

```typescript
await room.onCreate(merge({}, clientOptions, handler.options));
```

This performs a shallow merge where:
1. Handler default options are applied first
2. Client options override defaults
3. The merged result is passed to `onCreate()`

**Sources:** [packages/core/src/MatchMaker.ts:550](), [packages/core/src/MatchMaker.ts:510-607]()

## Authentication Handling

### Static vs Instance onAuth

The `defineRoomType()` function checks whether `onAuth()` is defined at the static or instance level and logs a warning if both are defined:

```mermaid
graph TD
    define["defineRoomType(roomName, klass, defaultOptions)"]
    checkInstance["klass.prototype.onAuth !== Room.prototype.onAuth?"]
    checkStatic["klass.onAuth !== Room.onAuth?"]
    warn["Log: instance onAuth will be ignored"]
    register["Register handler"]
    
    define --> checkInstance
    checkInstance -->|Yes| checkStatic
    checkInstance -->|No| register
    checkStatic -->|Yes| warn
    checkStatic -->|No| register
    warn --> register
```

**Behavior:**
- If **only static** `onAuth()` is defined: It runs during matchmaking (before seat reservation)
- If **only instance** `onAuth()` is defined: It runs during WebSocket connection (after seat reservation)
- If **both** are defined: Static takes precedence, instance is ignored with a warning

**Sources:** [packages/core/src/MatchMaker.ts:389-396]()

### Authentication Flow Integration

```typescript
// Static onAuth (recommended)
class GameRoom extends Room {
  static async onAuth(token: string, options: any, context: AuthContext) {
    // Validate token, return auth data or throw error
    return await validateToken(token);
  }
}

// Instance onAuth (legacy, still supported)
class GameRoom extends Room {
  async onAuth(client: Client, options: any, context: AuthContext) {
    // Validate client, return auth data or throw error
    return await validateClient(client);
  }
}
```

The static `onAuth()` is called in `callOnAuth()` before seat reservation, while instance `onAuth()` is called during `_onJoin()` after the WebSocket connection is established.

**Sources:** [packages/core/src/MatchMaker.ts:767-776](), [packages/core/src/Room.ts:353-367]()

## Room Type Management

### Registered Handler Lookup

```mermaid
graph TB
    subgraph "Handler Access Patterns"
        byName["getHandler(roomName)"]
        byClass["getRoomClass(roomName)"]
        remove["removeRoomType(roomName)"]
    end
    
    subgraph "handlers Object"
        storage["handlers: {[name: string]: RegisteredHandler}"]
        handler1["'game' → RegisteredHandler"]
        handler2["'lobby' → RegisteredHandler"]
        handler3["'battle' → RegisteredHandler"]
        
        storage --> handler1
        storage --> handler2
        storage --> handler3
    end
    
    byName --> storage
    byClass --> storage
    remove --> storage
```

### Error Handling

When a room type is not found, `getHandler()` throws a `ServerError`:

```typescript
if (!handler) {
  throw new ServerError(
    ErrorCode.MATCHMAKE_NO_HANDLER,
    `provided room name "${roomName}" not defined`
  );
}
```

This error propagates to the client with error code `4212` (MATCHMAKE_NO_HANDLER).

**Sources:** [packages/core/src/MatchMaker.ts:411-419]()

## Handler Event System

The `RegisteredHandler` extends `EventEmitter` to provide lifecycle hooks for monitoring room activity without modifying room code.

### Available Events

| Event | Parameters | When Emitted | Location |
|-------|-----------|--------------|----------|
| `'create'` | `(room: Room)` | After room is created and `onCreate()` completes | [packages/core/src/MatchMaker.ts:604]() |
| `'join'` | `(room: Room, client: Client)` | After client successfully joins | [packages/core/src/MatchMaker.ts:940]() |
| `'leave'` | `(room: Room, client: Client, willDispose: boolean)` | After client leaves | [packages/core/src/MatchMaker.ts:948]() |
| `'lock'` | `(room: Room)` | When room is locked | [packages/core/src/MatchMaker.ts:953]() |
| `'unlock'` | `(room: Room)` | When room is unlocked | [packages/core/src/MatchMaker.ts:959]() |
| `'visibility-change'` | `(room: Room, isInvisible: boolean)` | When private/public status changes | [packages/core/src/MatchMaker.ts:964]() |
| `'dispose'` | `(room: Room)` | Before room is fully disposed | [packages/core/src/MatchMaker.ts:992]() |

### Event Usage Example

```typescript
const handler = server.define("game", GameRoom);

// Monitor room creation
handler.on('create', (room) => {
  console.log(`Room ${room.roomId} created`);
});

// Track player joins
handler.on('join', (room, client) => {
  console.log(`Client ${client.sessionId} joined room ${room.roomId}`);
  // Update external analytics, etc.
});

// Cleanup when room disposed
handler.on('dispose', (room) => {
  console.log(`Room ${room.roomId} disposed`);
});
```

**Sources:** [packages/core/src/MatchMaker.ts:573-578](), [packages/core/src/MatchMaker.ts:935-965]()

## Room Creation Process

The complete flow from registration to room instantiation:

```mermaid
sequenceDiagram
    participant App as Application
    participant MM as MatchMaker
    participant H as RegisteredHandler
    participant D as Driver
    participant R as Room Instance
    
    Note over App,MM: Registration Phase
    App->>MM: defineRoomType("game", GameRoom, {})
    MM->>H: new RegisteredHandler("game", GameRoom, {})
    MM->>MM: handlers["game"] = handler
    
    Note over App,R: Room Creation Phase
    App->>MM: createRoom("game", clientOptions)
    MM->>MM: getHandler("game")
    MM->>H: Get klass and defaultOptions
    MM->>R: new handler.klass()
    MM->>R: room.__init()
    MM->>R: room.roomName = "game"
    MM->>D: driver.createInstance(...)
    D-->>R: room.listing = RoomCache
    MM->>H: getFilterOptions(clientOptions)
    H-->>MM: filterOptions
    MM->>R: onCreate(merge(clientOptions, defaultOptions))
    MM->>H: handler.emit('create', room)
```

**Key Steps:**

1. **Registration:** `defineRoomType()` creates a `RegisteredHandler` and stores it in `handlers`
2. **Handler Lookup:** `getHandler()` retrieves the handler by room name
3. **Instantiation:** `new handler.klass()` creates the room instance
4. **Initialization:** `room.__init()` sets up internal state management
5. **Configuration:** Room properties (name, presence, listing) are set
6. **Creation:** `onCreate()` is called with merged options
7. **Event:** Handler emits `'create'` event for monitoring

**Sources:** [packages/core/src/MatchMaker.ts:380-399](), [packages/core/src/MatchMaker.ts:510-607]()

## Integration with Room Instantiation

### Room Properties Set During Creation

The following properties are set on the room instance during `handleCreateRoom()`:

| Property | Type | Set At | Source |
|----------|------|--------|--------|
| `roomId` | `string` | [packages/core/src/MatchMaker.ts:519]() | Generated via `generateId()` or restored from dev mode cache |
| `roomName` | `string` | [packages/core/src/MatchMaker.ts:531]() | From `defineRoomType()` first parameter |
| `presence` | `Presence` | [packages/core/src/MatchMaker.ts:532]() | Shared presence instance |
| `listing` | `RoomCache` | [packages/core/src/MatchMaker.ts:542-546]() | Created by driver with filter options |

### Filter Options in Room Listing

Filter options from the handler are merged into the room's listing data:

```typescript
const additionalListingData: any = handler.getFilterOptions(clientOptions);

room.listing = driver.createInstance({
  name: roomName,
  processId,
  ...additionalListingData  // Filter options included here
});
```

This ensures that rooms created with specific filter values can be queried by those values during matchmaking.

**Sources:** [packages/core/src/MatchMaker.ts:534-546]()

## Summary Table

| Concept | Purpose | Key Methods/Properties |
|---------|---------|----------------------|
| `defineRoomType()` | Register a room class with the server | Returns `RegisteredHandler` |
| `RegisteredHandler` | Wraps room configuration and provides events | `getFilterOptions()`, `sortOptions`, `emit()` |
| `handlers` object | Stores all registered room types | `{[roomName: string]: RegisteredHandler}` |
| `getHandler()` | Retrieve a registered handler | Throws error if not found |
| Filter Options | Enable matchmaking by custom criteria | Configured via `.filterBy()` |
| Sort Options | Control room selection order | Configured via `.sortBy()` |
| Default Options | Provide server-side defaults | Merged with client options in `onCreate()` |
| Static `onAuth()` | Pre-matchmaking authentication | Called before seat reservation |
| Handler Events | Monitor room lifecycle externally | `'create'`, `'join'`, `'leave'`, `'dispose'`, etc. |

**Sources:** [packages/core/src/MatchMaker.ts:1-1016]()

---

# Page: Client Matchmaking

# Client Matchmaking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/test/Driver.test.ts
- bundles/colyseus/test/Integration.test.ts
- bundles/colyseus/test/MatchMaker.test.ts
- bundles/colyseus/test/Room.test.ts
- bundles/colyseus/test/RoomIntegration.test.ts
- bundles/colyseus/test/Server.test.ts
- bundles/colyseus/test/Stats.test.ts
- bundles/colyseus/test/utils/index.ts
- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Protocol.ts
- packages/core/src/Room.ts
- packages/core/src/utils/Utils.ts
- packages/drivers/drizzle-driver/package.json
- packages/drivers/drizzle-driver/src/PostgresDriver.ts
- packages/drivers/drizzle-driver/src/utils.ts

</details>



This page covers the server-side matchmaking entry points: `joinOrCreate`, `join`, `create`, `joinById`, and `reconnect`. It explains how each produces a seat reservation, how rooms are selected or created, how the process selection algorithm works, and how `filterBy`/`sortBy` affect room selection.

For room registration and the `defineRoomType` / `filterBy` / `sortBy` APIs, see [4.1](#4.1). For the remote room call mechanism used internally during seat reservation, see [4.3](#4.3). For the client-side SDK that consumes seat reservations, see [10.1](#10.1).

---

## Entry Points

All matchmaking operations are exposed as functions on the `matchMaker` module exported from `@colyseus/core`. They are also reachable over HTTP via the routes mounted by `controller` in [packages/core/src/matchmaker/controller.ts]().

| Function | HTTP Route | Room Must Exist | Creates Room |
|---|---|---|---|
| `joinOrCreate` | `POST /matchmake/joinOrCreate/:roomName` | No | If none found |
| `join` | `POST /matchmake/join/:roomName` | Yes | No |
| `create` | `POST /matchmake/create/:roomName` | No | Always |
| `joinById` | `POST /matchmake/joinById/:roomId` | Yes (by ID) | No |
| `reconnect` | `POST /matchmake/reconnect/:roomId` | Yes | No |

Each function returns a `Promise<ISeatReservation>`. The client SDK uses this token to open a WebSocket to the correct process and room.

**Entry point → seat reservation flow**

```mermaid
flowchart TD
    joinOrCreate["joinOrCreate(roomName, opts)"]
    join["join(roomName, opts)"]
    create["create(roomName, opts)"]
    joinById["joinById(roomId, opts)"]
    reconnect["reconnect(roomId, opts)"]

    callOnAuth["callOnAuth()"]
    findOne["findOneRoomAvailable()"]
    createRoom["createRoom()"]
    reserveSeat["reserveSeatFor()"]
    buildSeat["buildSeatReservation()"]
    remoteReserve["remoteRoomCall(_reserveSeat)"]

    joinOrCreate --> callOnAuth
    join --> callOnAuth
    create --> callOnAuth
    joinById --> callOnAuth

    callOnAuth --> findOne
    callOnAuth --> createRoom
    callOnAuth --> reserveSeat

    findOne --> reserveSeat
    createRoom --> reserveSeat

    reserveSeat --> remoteReserve
    remoteReserve --> buildSeat

    reconnect --> remoteReserve
    remoteReserve --> buildSeat
```

Sources: [packages/core/src/MatchMaker.ts:178-300]()

---

## Data Structures

### `IRoomCache`

`IRoomCache` is the record persisted in the driver (in-memory, Redis, Postgres, etc.) for each active room. It is what the matchmaker queries and filters over.

| Field | Type | Description |
|---|---|---|
| `roomId` | `string` | Unique 9-character room identifier |
| `processId` | `string` | Process that owns this room |
| `name` | `string` | Room type name (e.g. `"battle"`) |
| `clients` | `number` | Current connected client count |
| `maxClients` | `number` | Maximum allowed clients |
| `locked` | `boolean` | Whether the room rejects new joins |
| `private` | `boolean` | Excluded from `joinOrCreate`/`join` searches |
| `metadata` | `any` | Arbitrary room metadata |
| `publicAddress` | `string` | Public host used in seat reservations |
| `unlisted` | `boolean` | Excluded from lobby listings |

Sources: [packages/drivers/drizzle-driver/src/PostgresDriver.ts:21-33](), [packages/core/src/MatchMaker.ts:18]()

### `ISeatReservation`

The object returned by all entry points. It is forwarded to the client SDK which uses it to establish the WebSocket connection.

| Field | Type | Description |
|---|---|---|
| `name` | `string` | Room type name |
| `sessionId` | `string` | Unique session ID for this client |
| `roomId` | `string` | Target room |
| `processId` | `string` | Process hosting the room |
| `publicAddress` | `string?` | Override host (multi-process deployments) |
| `devMode` | `boolean?` | Set in dev mode only |

Sources: [packages/core/src/MatchMaker.ts:842-858]()

---

## `joinOrCreate`

**Signature:** `joinOrCreate(roomName, clientOptions, authContext?): Promise<ISeatReservation>`

This is the most common entry point. It finds an available room or creates one if none exists. It retries the entire sequence up to 5 times on `SeatReservationError` (e.g. race conditions where a room fills between query and reservation).

**`joinOrCreate` detailed flow**

```mermaid
flowchart TD
    start["joinOrCreate(roomName, clientOptions)"]
    auth["callOnAuth(roomName, clientOptions, authContext)"]
    find["findOneRoomAvailable(roomName, clientOptions)"]
    roomFound{"room found?"}
    lock["concurrentJoinOrCreateRoomLock(handler, concurrencyKey)"]
    recheck["re-check driver.findOne(roomId)"]
    stillLocked{"room still\nlocked or missing?"}
    findAgain["findOneRoomAvailable()"]
    foundAgain{"found?"}
    create2["createRoom(roomName, clientOptions)"]
    publish["presence.publish(concurrent:name:key, roomId)"]
    reserve["reserveSeatFor(room, clientOptions, authData)"]
    seatErr{"SeatReservationError?"}
    retry["retry (up to 5x, exponential backoff)"]
    done["return ISeatReservation"]

    start --> auth
    auth --> find
    find --> roomFound
    roomFound -- "yes" --> reserve
    roomFound -- "no" --> lock
    lock --> recheck
    recheck --> stillLocked
    stillLocked -- "no" --> reserve
    stillLocked -- "yes" --> findAgain
    findAgain --> foundAgain
    foundAgain -- "yes" --> reserve
    foundAgain -- "no" --> create2
    create2 --> publish
    publish --> reserve
    reserve --> seatErr
    seatErr -- "yes" --> retry
    retry --> start
    seatErr -- "no" --> done
```

Sources: [packages/core/src/MatchMaker.ts:178-218](), [packages/core/src/utils/Utils.ts:55-81]()

**Concurrency lock:** The `concurrentJoinOrCreateRoomLock` function prevents multiple concurrent `joinOrCreate` calls with the same filter options from each creating their own room. The lock key is derived from `getLockId(filterOptions)`. Waiting requests subscribe via `presence.subscribe` and receive the new `roomId` once the first request finishes creating the room.

**Auth:** `callOnAuth` invokes the static `Room.onAuth(token, options, context)` before any room is found or created. If it throws or returns falsy, an `AUTH_FAILED` error is raised and no seat is reserved. Note that this is the *static* class-level `onAuth`, not the instance method (which runs later during join — see [3.1](#3.1)).

Sources: [packages/core/src/MatchMaker.ts:861-870]()

---

## `join`

**Signature:** `join(roomName, clientOptions, authContext?): Promise<ISeatReservation>`

Finds an existing available room. Throws `MATCHMAKE_INVALID_CRITERIA` if none is found. Retries up to 3 times (default) on `SeatReservationError`. Does **not** create a room.

Sources: [packages/core/src/MatchMaker.ts:233-244]()

---

## `create`

**Signature:** `create(roomName, clientOptions, authContext?): Promise<ISeatReservation>`

Always creates a new room regardless of whether matching rooms exist. Useful for game modes where each client should get their own fresh session.

Sources: [packages/core/src/MatchMaker.ts:224-228]()

---

## `joinById`

**Signature:** `joinById(roomId, clientOptions, authContext?): Promise<ISeatReservation>`

Joins a specific room by its `roomId`. Bypasses `private` flag — private rooms **can** be joined by ID. Throws if the room does not exist or is `locked`.

Sources: [packages/core/src/MatchMaker.ts:287-300]()

---

## `reconnect`

**Signature:** `reconnect(roomId, clientOptions): Promise<ISeatReservation>`

Used to rejoin a room after an ungraceful disconnect. `clientOptions.reconnectionToken` **must** be provided. The flow:

1. Looks up the room in the driver.
2. Calls `remoteRoomCall(room.roomId, 'checkReconnectionToken', [reconnectionToken])` on the room instance.
3. If the token is valid, reuses the existing `sessionId` and returns a seat reservation.
4. If the token is expired/invalid, throws `MATCHMAKE_EXPIRED`.

`checkReconnectionToken` is implemented on the `Room` class at [packages/core/src/Room.ts:613-628]().

Sources: [packages/core/src/MatchMaker.ts:249-276]()

---

## Seat Reservation Flow

Once a target `IRoomCache` is selected, `reserveSeatFor` is called. It communicates with the room instance (which may live on a different process) via `remoteRoomCall`.

**`reserveSeatFor` internals**

```mermaid
sequenceDiagram
    participant MM as "matchMaker (MatchMaker.ts)"
    participant IPC as "remoteRoomCall / IPC"
    participant Room as "Room._reserveSeat()"

    MM->>MM: "generate sessionId (or reuse from authData)"
    MM->>IPC: "remoteRoomCall(roomId, '_reserveSeat', [sessionId, options, authData])"
    IPC->>Room: "_reserveSeat(sessionId, options, authData)"
    Room-->>Room: "check hasReachedMaxClients()"
    alt "room full"
        Room-->>IPC: "return false"
        IPC-->>MM: "successfulSeatReservation = false"
        MM->>MM: "throw SeatReservationError"
    else "seat available"
        Room-->>Room: "add to _reservedSeats[sessionId]"
        Room-->>Room: "start seatReservationTimeout timer"
        Room-->>IPC: "return true"
        IPC-->>MM: "successfulSeatReservation = true"
        MM->>MM: "buildSeatReservation(room, sessionId)"
        MM-->>MM: "return ISeatReservation"
    end
```

The `_reservedSeats` map on the `Room` instance stores `[options, authData, consumed, isReconnection]` per `sessionId`. If the client does not connect within `seatReservationTimeout` seconds (default: 15s, configurable via `COLYSEUS_SEAT_RESERVATION_TIME` env), the reservation is cleared.

Sources: [packages/core/src/MatchMaker.ts:740-780](), [packages/core/src/Room.ts:249-250](), [packages/core/src/Room.ts:41]()

---

## Process Selection

`createRoom` selects which server process will own the new room using `selectProcessIdToCreateRoom`.

```mermaid
flowchart LR
    createRoom["createRoom(roomName, clientOptions)"]
    select["selectProcessIdToCreateRoom(roomName, clientOptions)"]
    stats["stats.fetchAll()"]
    isLocal{"selectedProcessId\n=== processId?"}
    handleLocal["handleCreateRoom() locally"]
    ipc["requestFromIPC(getProcessChannel(selectedProcessId), ...)"]
    timeout{"IPC timeout?"}
    healthCheck["healthCheckProcessId(selectedProcessId)"]
    fallback["handleCreateRoom() locally (fallback)"]

    createRoom --> select
    select --> stats
    stats --> select
    select --> isLocal
    isLocal -- "yes" --> handleLocal
    isLocal -- "no" --> ipc
    ipc --> timeout
    timeout -- "yes" --> healthCheck
    healthCheck --> fallback
    timeout -- "no" --> done["return IRoomCache"]
    handleLocal --> done
    fallback --> done
```

- **Default algorithm** (`selectProcessIdToCreateRoom`): Fetches all process stats and sorts by `roomCount` ascending, selecting the process with the fewest rooms. Configurable by setting `matchMaker.selectProcessIdToCreateRoom`.
- **Timeout**: `REMOTE_ROOM_SHORT_TIMEOUT` (default 2000ms, configurable via `COLYSEUS_PRESENCE_SHORT_TIMEOUT`).
- **Fallback**: If the remote process times out, `healthCheckProcessId` is called. If the process is stale, it is removed from stats and the room is created locally.

Sources: [packages/core/src/MatchMaker.ts:49-52](), [packages/core/src/MatchMaker.ts:446-520](), [packages/core/src/utils/Utils.ts:26-27]()

---

## Room Selection: `findOneRoomAvailable`

**Signature:** `findOneRoomAvailable(roomName, filterOptions, additionalSortOptions?): Promise<IRoomCache | undefined>`

Calls `driver.findOne` with the following implicit conditions always applied:

| Condition | Value |
|---|---|
| `locked` | `false` |
| `name` | `roomName` |
| `private` | `false` |

Additional conditions come from `handler.getFilterOptions(filterOptions)`, which applies any fields declared via `filterBy()` on the `RegisteredHandler`. Sort order comes from `handler.sortOptions`, set via `sortBy()`.

**filterBy example**

```
matchMaker.defineRoomType("battle", BattleRoom)
  .filterBy(['mode', 'map'])
  .sortBy({ clients: -1 });
```

With this definition, a call to `joinOrCreate("battle", { mode: "squad", map: "dust2" })` will only match rooms where `metadata.mode === "squad"` AND `metadata.map === "dust2"`, sorted by client count descending.

The concurrency key used in `concurrentJoinOrCreateRoomLock` is also derived from the filter options via `getLockId(filterOptions)`, so concurrent requests for the same filter set share a lock and do not each create a room.

Sources: [packages/core/src/MatchMaker.ts:321-339](), [bundles/colyseus/test/MatchMaker.test.ts:29-46](), [bundles/colyseus/test/MatchMaker.test.ts:151-162]()

---

## Error Codes

| `ErrorCode` constant | Meaning |
|---|---|
| `MATCHMAKE_NO_HANDLER` | Room type not registered via `defineRoomType` |
| `MATCHMAKE_INVALID_CRITERIA` | No rooms found (`join`) |
| `MATCHMAKE_INVALID_ROOM_ID` | Room not found or is locked (`joinById`, `reconnect`) |
| `MATCHMAKE_EXPIRED` | Reconnection token expired |
| `MATCHMAKE_UNHANDLED` | General / unexpected error |
| `AUTH_FAILED` | Static `onAuth()` returned falsy |

Sources: [packages/core/src/MatchMaker.ts:233-298]()

---

## Retry Behavior

`joinOrCreate` and `join` wrap their logic in `retry()` from [packages/core/src/utils/Utils.ts:55-81](). The retry is triggered only on `SeatReservationError`, which is thrown when:

- `_reserveSeat` returns `false` (room filled between query and reservation).
- The target process IPC call times out **and** health check confirms the process is gone.

`joinOrCreate` retries up to **5 times** with exponential backoff (`Math.floor(Math.random() * Math.pow(2, retries) * 400)` ms). `join` uses the default of **3 retries**.

Sources: [packages/core/src/MatchMaker.ts:179](), [packages/core/src/MatchMaker.ts:234](), [packages/core/src/utils/Utils.ts:55-81]()

---

# Page: Remote Room Calls

# Remote Room Calls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/test/Driver.test.ts
- bundles/colyseus/test/MatchMaker.test.ts
- bundles/colyseus/test/utils/index.ts
- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Room.ts
- packages/core/src/utils/Utils.ts
- packages/drivers/drizzle-driver/package.json
- packages/drivers/drizzle-driver/src/PostgresDriver.ts
- packages/drivers/drizzle-driver/src/utils.ts

</details>



This page documents the inter-process method invocation mechanism used by the Colyseus matchmaker: `remoteRoomCall()`, `healthCheckAllProcesses()`, and `healthCheckProcessId()`. These functions allow any Colyseus process to invoke a method on a room instance regardless of which process that room lives on.

For the matchmaking entry points that trigger remote room calls (such as `joinOrCreate`, `joinById`, and `reconnect`), see [Client Matchmaking](#4.2). For the IPC Presence substrate that these calls are built on, see [Presence System](#6.1).

---

## Overview

In a single-process deployment, every room is accessible directly in memory. In a multi-process deployment (Redis-backed), room instances are distributed across multiple Node.js processes. `remoteRoomCall()` abstracts over this distinction: callers provide a `roomId` and a method name; the function either calls the method locally or routes it over the Presence pub/sub channel to the process that owns the room.

**Call routing diagram**

```mermaid
flowchart TD
    Caller["Caller (any process)"]
    Check{"rooms[roomId]\nexists locally?"}
    LocalCall["Direct method call\non Room instance"]
    IPC["requestFromIPC()\nvia Presence pub/sub\ngetRoomChannel(roomId)"]
    OwnerProcess["Owner Process\n(subscribed to room channel)"]
    RoomInstance["Room instance method"]
    Result["Return value\n(awaited)"]

    Caller --> Check
    Check -- "yes" --> LocalCall
    Check -- "no" --> IPC
    LocalCall --> RoomInstance
    IPC --> OwnerProcess --> RoomInstance
    RoomInstance --> Result
```

Sources: [packages/core/src/MatchMaker.ts:350-387]()

---

## `remoteRoomCall()`

### Signature

```
remoteRoomCall<TRoom = Room>(
  roomId: string,
  method: keyof TRoom,
  args?: any[],
  rejectionTimeout?: number,
): Promise<ExtractMethodOrPropertyType<TRoom, typeof method>>
```

Defined in [packages/core/src/MatchMaker.ts:350-387]().

| Parameter | Type | Default | Description |
|---|---|---|---|
| `roomId` | `string` | — | Target room's unique ID |
| `method` | `keyof TRoom` | — | Method name or property to access on the room |
| `args` | `any[]` | `undefined` | Arguments to pass to the method |
| `rejectionTimeout` | `number` | `REMOTE_ROOM_SHORT_TIMEOUT` | Milliseconds before the IPC request times out |

`REMOTE_ROOM_SHORT_TIMEOUT` defaults to `2000` ms and is configurable via the environment variable `COLYSEUS_PRESENCE_SHORT_TIMEOUT` ([packages/core/src/utils/Utils.ts:26]()).

The return type is inferred using `ExtractMethodOrPropertyType<TRoom, method>` ([packages/core/src/utils/Utils.ts:18-23]()), which resolves to the awaited return type for methods, or the property type for non-function fields.

### Local vs. Remote routing

**Local path** (same process):

```
rooms[roomId]  →  room[method].apply(room, JSON.parse(JSON.stringify(args)))
```

If `rooms[roomId]` is present in the module-level `rooms` map, the method is called directly. Arguments are round-tripped through JSON (`JSON.parse(JSON.stringify(args))`) to guarantee the same serialization semantics as a remote call.

If `method` is not a function and no `args` are provided, the property value is returned directly without a function call.

**Remote path** (different process):

```
requestFromIPC(presence, getRoomChannel(roomId), method, args, rejectionTimeout)
```

The call is forwarded over the Presence pub/sub layer to the channel `getRoomChannel(roomId)`. The owner process has a subscription on that channel and executes the method there.

**Architecture diagram: code entities involved in a remote call**

```mermaid
sequenceDiagram
    participant CallerProcess as "Caller Process\n(MatchMaker.ts)"
    participant Presence as "Presence\n(LocalPresence / RedisPresence)"
    participant OwnerProcess as "Owner Process\n(createRoomReferences subscription)"
    participant RoomInst as "Room instance\n(rooms[roomId])"

    CallerProcess->>Presence: "requestFromIPC(presence, getRoomChannel(roomId), method, args)"
    Presence-->>OwnerProcess: "pub/sub message on room channel"
    OwnerProcess->>RoomInst: "roommethod"
    RoomInst-->>OwnerProcess: "return value"
    OwnerProcess-->>Presence: "reply"
    Presence-->>CallerProcess: "resolved Promise"
```

Sources: [packages/core/src/MatchMaker.ts:350-387](), [packages/core/src/MatchMaker.ts:955-]()

### Error handling

| Condition | Behavior |
|---|---|
| `method === '_reserveSeat'` and timeout | Re-throws the original `"ipc_timeout"` error (caller handles health check) |
| Any other method timeout | Throws `ServerError(ErrorCode.MATCHMAKE_UNHANDLED, ...)` with a descriptive message |

[packages/core/src/MatchMaker.ts:362-386]()

---

## Internal Callers of `remoteRoomCall()`

These are the matchmaker functions that call `remoteRoomCall()` internally:

| Caller function | method argument | Purpose |
|---|---|---|
| `reserveSeatFor()` | `'_reserveSeat'` | Reserve a single client seat on a (possibly remote) room |
| `reserveMultipleSeatsFor()` | `'_reserveMultipleSeats'` | Reserve multiple seats at once |
| `reconnect()` | `'checkReconnectionToken'` | Validate a client's reconnection token on the room that owns it |

**`reserveSeatFor()`** ([packages/core/src/MatchMaker.ts:740-779]()) calls `remoteRoomCall` and on IPC timeout triggers `healthCheckProcessId()` before potentially throwing a `SeatReservationError`.

**`reconnect()`** ([packages/core/src/MatchMaker.ts:249-276]()) calls `remoteRoomCall` with `'checkReconnectionToken'` and uses the returned `sessionId` to build the seat reservation.

---

## Public usage

`remoteRoomCall()` is also exposed on the `matchMaker` singleton and can be called from application code to invoke any public method on a room instance from outside that room's process:

```typescript
// Lock a room from a different process or HTTP handler
await matchMaker.remoteRoomCall(roomId, 'lock');

// Call a custom method with args
await matchMaker.remoteRoomCall(roomId, 'methodName', [arg1, arg2]);

// Access a property (no args)
const clients = await matchMaker.remoteRoomCall(roomId, 'clients');
```

Sources: [bundles/colyseus/test/MatchMaker.test.ts:255-262](), [bundles/colyseus/test/MatchMaker.test.ts:511-]()

> **Note:** Arguments are always JSON-serialized on both the local and remote paths, so only JSON-serializable values can be passed as arguments.

---

## Process Channels and Room Channels

The IPC layer uses two types of Presence pub/sub channels:

**Process channel diagram**

```mermaid
flowchart LR
    ProcessChannel["getProcessChannel(processId)\np:processId"]
    RoomChannel["getRoomChannel(roomId)\n(room-level channel)"]

    subgraph "Process channel handles"
        HC["'healthcheck' → return true"]
        CR["anything else → handleCreateRoom()"]
    end

    subgraph "Room channel handles"
        RM"room[method → return value"]
    end

    ProcessChannel --> HC
    ProcessChannel --> CR
    RoomChannel --> RM
```

- The process channel (`p:${processId}`) is subscribed in `accept()` ([packages/core/src/MatchMaker.ts:140-149]()). It handles health checks and remote room creation requests.
- The room channel is subscribed per-room inside `createRoomReferences()` at room creation time ([packages/core/src/MatchMaker.ts:955-]()). It dispatches arbitrary method calls to the room instance.

Sources: [packages/core/src/MatchMaker.ts:132-173]()

---

## Health Checks

Health checks exist to detect and clean up stale process entries left behind by ungraceful shutdowns. They are triggered in three scenarios:

1. **At startup** — `accept()` calls `healthCheckAllProcesses()` to remove entries from processes that are no longer alive.
2. **On room creation timeout** — if a remote process fails to create a room within `REMOTE_ROOM_SHORT_TIMEOUT`, `stats.excludeProcess()` is called.
3. **On `_reserveSeat` IPC timeout** — `reserveSeatFor()` calls `healthCheckProcessId()` before escalating the error.

Health checks are enabled by default but can be disabled via `setHealthChecksEnabled(false)` ([packages/core/src/MatchMaker.ts:63-65]()).

### `healthCheckAllProcesses()`

[packages/core/src/MatchMaker.ts:875-889]()

1. Calls `stats.fetchAll()` to get all known processes.
2. Calls `presence.channels("p:*")` to list which process channels are still actively subscribed.
3. For each process that has stats but no active channel (and is not the current process), calls `healthCheckProcessId()`.

### `healthCheckProcessId()`

[packages/core/src/MatchMaker.ts:896-941]()

```mermaid
flowchart TD
    Start["healthCheckProcessId(processId)"]
    Dedup{"Check already\nin progress?"}
    ReturnExisting["Return existing Promise"]
    IPC["requestFromIPC()\ngetProcessChannel(processId)\nmethod='healthcheck'"]
    OK["Process responded\nresolve(true)"]
    Fail["Process failed\n→ stats.excludeProcess()\n→ removeRoomsByProcessId()\nresolve(false)"]

    Start --> Dedup
    Dedup -- "yes" --> ReturnExisting
    Dedup -- "no" --> IPC
    IPC -- "success" --> OK
    IPC -- "timeout / error" --> Fail
```

Key behaviors:

- **Deduplication**: concurrent health checks for the same `processId` reuse a single `Promise` stored in `_healthCheckByProcessId` ([packages/core/src/MatchMaker.ts:895-901]()). This prevents redundant IPC traffic when multiple `_reserveSeat` calls fail for the same dead process simultaneously.
- On failure, `stats.excludeProcess(processId)` removes the process from load-balancing selection, and `removeRoomsByProcessId()` cleans up stale room cache entries via `driver.cleanup(processId)`.
- In dev mode, stale rooms are **not** removed (to support hot-reload reconnection).

Sources: [packages/core/src/MatchMaker.ts:875-941]()

---

## Configuration

| Environment Variable | Default | Description |
|---|---|---|
| `COLYSEUS_PRESENCE_SHORT_TIMEOUT` | `2000` | Milliseconds before a remote room call or health check times out |

[packages/core/src/utils/Utils.ts:26]()

The `rejectionTimeout` parameter on `remoteRoomCall()` can also be overridden per-call for long-running operations, though the internal matchmaker always uses `REMOTE_ROOM_SHORT_TIMEOUT`.

---

# Page: State Synchronization

# State Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/publish_and_release.yml
- packages/core/CHANGELOG.md
- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Room.ts
- packages/core/src/serializer/SchemaSerializer.ts
- packages/core/src/utils/Utils.ts
- packages/playground/CHANGELOG.md
- packages/transport/uwebsockets-transport/CHANGELOG.md

</details>



## Purpose and Scope

State synchronization is the core mechanism by which Colyseus automatically replicates server-side game state to connected clients. The server maintains an authoritative state object in each `Room` instance, tracks changes to that state, and periodically broadcasts delta-compressed patches to clients. This document covers the synchronization architecture, the `Serializer` interface, state lifecycle, delta compression, and the message protocol.

For details about the `SchemaSerializer` implementation and `@colyseus/schema` integration, see [SchemaSerializer](#5.1). For client-specific state filtering using `@view()` decorators, see [State Filtering and Views](#5.2). For alternative serialization strategies, see [Alternative Serializers](#5.3).

---

## State Synchronization Architecture

The state synchronization system consists of four primary components: the `Room` instance maintains the authoritative state, a `Serializer` encodes state changes into binary patches, the patch broadcasting mechanism sends updates to clients at a configurable rate, and clients decode patches to maintain synchronized local state replicas.

```mermaid
graph TB
    subgraph "Server Room Instance"
        RoomState["Room.state<br/>(Schema instance)"]
        Serializer["Serializer<br/>(SchemaSerializer)"]
        PatchRate["patchRate property<br/>(default: 50ms)"]
        BroadcastPatch["broadcastPatch()<br/>method"]
    end
    
    subgraph "Encoding Pipeline"
        ChangeTracking["Change Tracking<br/>(Schema mutations)"]
        DeltaEncoding["Delta Encoding<br/>(binary patches)"]
        Protocol["Protocol Wrapping<br/>(ROOM_STATE_PATCH)"]
    end
    
    subgraph "Client Communication"
        Client1["Client 1"]
        Client2["Client 2"]
        ClientN["Client N"]
    end
    
    subgraph "Client-Side"
        Decoder["Patch Decoder"]
        LocalState["Local State Replica"]
        StateCallbacks["onStateChange callbacks"]
    end
    
    RoomState -->|mutations| ChangeTracking
    ChangeTracking -->|tracked changes| Serializer
    Serializer -->|encode()| DeltaEncoding
    DeltaEncoding -->|wrap| Protocol
    
    PatchRate -->|triggers| BroadcastPatch
    BroadcastPatch -->|calls| Serializer
    
    Protocol -->|raw()| Client1
    Protocol -->|raw()| Client2
    Protocol -->|raw()| ClientN
    
    Client1 -->|binary patch| Decoder
    Decoder -->|apply| LocalState
    LocalState -->|trigger| StateCallbacks
```

**Sources:** [packages/core/src/Room.ts:922-941](), [packages/core/src/serializer/SchemaSerializer.ts:61-183](), [packages/core/src/serializer/Serializer.ts]()

---

## The Serializer Interface

All state serializers in Colyseus implement the `Serializer<T>` interface, which defines the contract for encoding and decoding state. The interface requires four methods: `reset()` for initialization, `getFullState()` for complete state encoding, `applyPatches()` for delta patch generation, and an optional `handshake()` for client initialization.

```mermaid
classDiagram
    class Serializer~T~ {
        <<interface>>
        +string id
        +reset(data: any) void
        +getFullState(client?: Client) Buffer
        +applyPatches(clients: Client[], state: T) boolean
        +handshake?() Buffer
    }
    
    class SchemaSerializer~T~ {
        +string id = "schema"
        -Encoder encoder
        -boolean hasFilters
        -Buffer handshakeCache
        -boolean needFullEncode
        -Buffer fullEncodeBuffer
        -Buffer fullEncodeCache
        -Map encodedViews
        +reset(newState: Schema) void
        +getFullState(client?: Client) Buffer
        +applyPatches(clients: Client[]) boolean
        +handshake() Buffer
    }
    
    class NoneSerializer {
        +string id = "none"
        +reset(data: any) void
        +getFullState(client?: Client) Buffer
        +applyPatches(clients: Client[]) boolean
    }
    
    class FossilDeltaSerializer {
        +string id = "fossil-delta"
        +reset(data: any) void
        +getFullState(client?: Client) Buffer
        +applyPatches(clients: Client[]) boolean
    }
    
    Serializer <|.. SchemaSerializer
    Serializer <|.. NoneSerializer
    Serializer <|.. FossilDeltaSerializer
```

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `reset(data)` | Initialize or replace the state being tracked | `void` |
| `getFullState(client?)` | Encode complete state for initial synchronization | `Buffer` |
| `applyPatches(clients, state)` | Generate and send delta patches to clients | `boolean` |
| `handshake()` | Provide schema metadata for client deserialization | `Buffer` |

**Sources:** [packages/core/src/serializer/Serializer.ts](), [packages/core/src/serializer/SchemaSerializer.ts:11-199]()

---

## State Initialization and Assignment

The `Room.state` property is automatically configured with getter/setter behavior during room initialization via `Room.__init()`. When a state object is assigned, the room detects whether it uses `@colyseus/schema` by checking for `Symbol.metadata` or `$changes` symbols, then automatically instantiates the appropriate `SchemaSerializer`.

```mermaid
sequenceDiagram
    participant MM as MatchMaker
    participant Room as Room Instance
    participant State as Schema State
    participant Serializer as SchemaSerializer
    
    Note over MM: handleCreateRoom()
    MM->>Room: new RoomClass()
    MM->>Room: __init()
    
    Note over Room: Initialize state property<br/>with getter/setter
    
    alt State assigned in onCreate
        Room->>Room: onCreate(options)
        Room->>State: this.state = new MyState()
        Note over Room: Setter detects Schema
        Room->>Serializer: new SchemaSerializer()
        Room->>Serializer: setSerializer(serializer)
        Room->>Serializer: reset(newState)
        Serializer->>Serializer: new Encoder(state)
        Serializer->>Serializer: Cache hasFilters flag
    end
    
    Note over Room: Start patch interval<br/>based on patchRate
```

The state assignment logic (inside `__init()`) checks for `@colyseus/schema` compatibility and throws errors for unsupported versions. The default serializer before any state is assigned is `noneSerializer` (a `NoneSerializer` instance).

| Detection | Action |
|-----------|--------|
| `newState?.constructor[Symbol.metadata]` or `newState[$changes]` | Auto-instantiate `SchemaSerializer` |
| `'_definition' in newState` | Throw error (schema v2 not supported) |
| `$changes === undefined` | Throw error (multiple schema versions detected) |

**Sources:** [packages/core/src/Room.ts:276](), [packages/core/src/Room.ts:309-406](), [packages/core/src/Room.ts:319-329](), [packages/core/src/serializer/SchemaSerializer.ts:28-38]()

---

## Change Tracking and Delta Encoding

State changes are tracked automatically by `@colyseus/schema` through property setters and collection mutations. The `SchemaSerializer` uses an `Encoder` instance that maintains a change buffer. When `applyPatches()` is called, the encoder generates a binary delta containing only modified fields, array/map additions/removals, and reference updates.

```mermaid
graph LR
    subgraph "Schema State Mutations"
        PropSet["Property Assignment<br/>state.x = 10"]
        ArrayOp["Array Operation<br/>state.items.push()"]
        MapOp["Map Operation<br/>state.players.set()"]
    end
    
    subgraph "Change Tracking"
        ChangeBuffer["Encoder.changes<br/>(internal buffer)"]
    end
    
    subgraph "Patch Generation"
        HasChanges{"encoder.hasChanges?"}
        EncodeChanges["encoder.encode(it)"]
        WrapProtocol["Wrap with<br/>ROOM_STATE_PATCH"]
        SendClients["client.raw(patch)"]
    end
    
    PropSet -->|tracked| ChangeBuffer
    ArrayOp -->|tracked| ChangeBuffer
    MapOp -->|tracked| ChangeBuffer
    
    ChangeBuffer --> HasChanges
    HasChanges -->|Yes| EncodeChanges
    HasChanges -->|No| DiscardChanges["encoder.discardChanges()"]
    
    EncodeChanges --> WrapProtocol
    WrapProtocol --> SendClients
    SendClients --> DiscardChanges
```

The encoding process produces a compact binary representation:

| Change Type | Encoding Strategy |
|-------------|-------------------|
| Primitive field | Field index + new value |
| Reference field | Field index + reference ID |
| Array addition | Item index + encoded item |
| Array removal | Item index + deletion marker |
| Map addition | Key hash + encoded value |
| Map removal | Key hash + deletion marker |

**Sources:** [packages/core/src/serializer/SchemaSerializer.ts:61-183](), [packages/core/src/Room.ts:922-941]()

---

## Broadcasting Patches via patchRate

The `patchRate` property controls the frequency of state patch broadcasts, defaulting to 50ms (20fps). The rate is implemented via `setInterval` and can be modified at runtime or set to `null` to disable automatic broadcasting. Manual broadcasts can be triggered via `broadcastPatch()`.

```mermaid
sequenceDiagram
    participant Clock as Room.clock
    participant Room as Room Instance
    participant Serializer as SchemaSerializer
    participant Clients as Client Array
    
    Note over Room: patchRate = 50ms<br/>(default: DEFAULT_PATCH_RATE)
    
    loop Every patchRate interval
        Room->>Room: broadcastPatch()
        
        opt onBeforePatch defined
            Room->>Room: onBeforePatch(state)
        end
        
        opt No simulation interval
            Room->>Clock: clock.tick()
        end
        
        Room->>Serializer: applyPatches(clients, state)
        
        alt Has changes
            Serializer->>Serializer: encoder.encode(it)
            Serializer->>Serializer: Wrap with ROOM_STATE_PATCH
            loop For each client
                Serializer->>Clients: client.raw(patchBuffer)
            end
            Serializer->>Serializer: encoder.discardChanges()
        else No changes
            Serializer->>Serializer: Skip encoding
        end
        
        Room->>Room: _dequeueAfterPatchMessages()
    end
```

| `patchRate` Value | Behavior |
|-------------------|----------|
| `50` (default) | Broadcast patches every 50ms (20fps) |
| `16.67` | Broadcast at 60fps |
| `null` or `0` | Disable automatic broadcasting |
| Custom number | Broadcast at specified interval in milliseconds |

**Sources:** [packages/core/src/Room.ts:37](), [packages/core/src/Room.ts:354-371](), [packages/core/src/Room.ts:922-941]()

---

## Full State Transmission

The full state is encoded and sent to clients in two scenarios: on initial connection (after successful `onJoin`) and when explicitly requested. The `SchemaSerializer` caches the full state encoding to avoid redundant work when serving multiple clients, re-encoding only when mutations occur.

```mermaid
sequenceDiagram
    participant Client as New Client
    participant Room as Room Instance
    participant Serializer as SchemaSerializer
    participant Protocol as Protocol.JOIN_ROOM
    
    Note over Client: WebSocket connected
    
    Client->>Room: _onJoin(client, authContext)
    Room->>Room: onAuth(client, options)
    Room->>Room: onJoin(client, options)
    
    Note over Room: Client successfully joined
    
    Room->>Serializer: getFullState(client)
    
    alt Full state cache valid
        Serializer->>Serializer: Return fullEncodeCache
    else Cache invalid or has changes
        Serializer->>Serializer: encoder.encodeAll(it, buffer)
        Serializer->>Serializer: Cache result
    end
    
    opt Client has view filter
        Serializer->>Serializer: encoder.encodeAllView(view, offset, it)
    end
    
    Serializer-->>Room: Full state buffer
    
    Room->>Protocol: getMessageBytes[JOIN_ROOM]
    Protocol->>Client: ROOM_STATE + full state
    
    Note over Client: State initialized<br/>onStateChange triggered
```

The full state encoding is optimized through caching:

| Cache Strategy | Condition |
|----------------|-----------|
| Use cached encoding | No changes since last full encode and `needFullEncode === false` |
| Re-encode state | Changes detected or `needFullEncode === true` |
| Per-view encoding | Client has state filter, encode filtered view |
| Shared view encoding | No filters, all clients receive same buffer |

**Sources:** [packages/core/src/Room.ts:1088](), [packages/core/src/serializer/SchemaSerializer.ts:40-58]()

---

## Protocol Message Types

State synchronization uses two primary protocol message types defined in `Protocol`: `ROOM_STATE` (0x01) for full state transmission and `ROOM_STATE_PATCH` (0x02) for delta patches. These message type bytes are prepended to the binary payload before transmission.

```mermaid
graph TB
    subgraph "Server Encoding"
        State["Room.state"]
        Encode["Serializer.encode()"]
        Buffer["Binary Buffer"]
    end
    
    subgraph "Protocol Wrapping"
        FullState["ROOM_STATE = 0x01<br/>(Protocol.ROOM_STATE)"]
        Patch["ROOM_STATE_PATCH = 0x02<br/>(Protocol.ROOM_STATE_PATCH)"]
    end
    
    subgraph "Message Structure"
        FullMsg["[0x01][full state bytes]"]
        PatchMsg["[0x02][delta patch bytes]"]
    end
    
    subgraph "Client Decoding"
        Receive["WebSocket.onmessage"]
        ParseType["Read byte[0]"]
        DecodeFull["Decode full state"]
        DecodePatch["Apply delta patch"]
    end
    
    State -->|encodeAll| Encode
    State -->|encode| Encode
    Encode --> Buffer
    
    Buffer -->|Initial join| FullState
    Buffer -->|Periodic update| Patch
    
    FullState --> FullMsg
    Patch --> PatchMsg
    
    FullMsg --> Receive
    PatchMsg --> Receive
    
    Receive --> ParseType
    ParseType -->|0x01| DecodeFull
    ParseType -->|0x02| DecodePatch
```

| Protocol Constant | Usage | Set In |
|-------------------|-------|--------|
| `Protocol.ROOM_STATE` | Full state on join — prepended to `fullEncodeBuffer` | [packages/core/src/serializer/SchemaSerializer.ts:33-34]() |
| `Protocol.ROOM_STATE_PATCH` | Delta patches — prepended to `sharedBuffer` | [packages/core/src/serializer/SchemaSerializer.ts:92](), [packages/core/src/serializer/SchemaSerializer.ts:116]() |
| `Protocol.JOIN_ROOM` | Join acknowledgement — includes reconnection token and serializer ID | [packages/core/src/Room.ts:1088]() |

**Sources:** [packages/core/src/serializer/SchemaSerializer.ts:32-34](), [packages/core/src/serializer/SchemaSerializer.ts:92](), [packages/core/src/serializer/SchemaSerializer.ts:116]()

---

## State Views and Filtering

When the state uses `@view()` decorators from `@colyseus/schema`, the `SchemaSerializer` detects this via the `hasFilters` flag and enters a per-client encoding mode. Each client with a unique `StateView` receives a separately encoded patch containing only the data visible to that view. Multiple clients sharing the same view receive identical encoded buffers through view caching.

```mermaid
graph TB
    subgraph "State Definition"
        StateClass["State extends Schema"]
        ViewDecorators["@view() decorated fields"]
    end
    
    subgraph "Serializer Detection"
        Encoder["new Encoder(state)"]
        HasFilters["encoder.context.hasFilters"]
    end
    
    subgraph "Patch Encoding"
        CheckFilters{"hasFilters?"}
        SharedEncode["Single encode for all clients"]
        PerViewEncode["Encode for each unique view"]
        ViewCache["Map<StateView, Buffer>"]
    end
    
    subgraph "Client Distribution"
        Client1["Client 1<br/>(view A)"]
        Client2["Client 2<br/>(view A)"]
        Client3["Client 3<br/>(view B)"]
    end
    
    StateClass --> ViewDecorators
    ViewDecorators --> Encoder
    Encoder --> HasFilters
    
    HasFilters --> CheckFilters
    CheckFilters -->|false| SharedEncode
    CheckFilters -->|true| PerViewEncode
    
    PerViewEncode -->|Cache by view| ViewCache
    
    ViewCache -->|Reuse| Client1
    ViewCache -->|Reuse| Client2
    ViewCache -->|Unique encode| Client3
    
    SharedEncode -->|Same buffer| Client1
    SharedEncode -->|Same buffer| Client2
    SharedEncode -->|Same buffer| Client3
```

The view-based encoding workflow:

| Step | Without Filters | With Filters |
|------|----------------|--------------|
| Detect filters | `hasFilters = false` | `hasFilters = true` |
| Encode changes | `encoder.encode(it)` once | `encoder.encodeView(view, offset, it)` per unique view |
| Cache strategy | Single `encodedChanges` buffer | `Map<StateView, Buffer>` |
| Client receives | Shared buffer for all | View-specific buffer |

**Sources:** [packages/core/src/serializer/SchemaSerializer.ts:14-15](), [packages/core/src/serializer/SchemaSerializer.ts:28-38](), [packages/core/src/serializer/SchemaSerializer.ts:135-167]()

---

## Performance Considerations

State synchronization performance is determined by several factors: the `patchRate` controls bandwidth usage (lower rates reduce network load), the size and complexity of state mutations affect encoding time, view filtering increases CPU cost but reduces per-client bandwidth, and full state caching minimizes redundant encoding work.

| Optimization | Technique | Trade-off |
|--------------|-----------|-----------|
| Patch rate adjustment | Lower `patchRate` (e.g., 100ms vs 50ms) | Reduces bandwidth, increases perceived latency |
| State partitioning | Split large states into smaller schemas | More granular change tracking, architectural complexity |
| View filtering | Use `@view()` for per-client data | Reduces bandwidth, increases encoding CPU cost |
| Full state caching | Automatic in `SchemaSerializer` | Saves CPU, requires memory for cache |
| Manual broadcasting | Set `patchRate = null`, call `broadcastPatch()` manually | Full control, requires careful implementation |

The `broadcastPatch()` method returns a boolean indicating whether changes were sent, allowing for conditional logic based on state activity.

**Sources:** [packages/core/src/Room.ts:99-105](), [packages/core/src/Room.ts:260-274](), [packages/core/src/serializer/SchemaSerializer.ts:18-19](), [packages/core/src/serializer/SchemaSerializer.ts:41-50](), [packages/core/src/serializer/SchemaSerializer.ts:65-183]()

---

# Page: SchemaSerializer

# Serializers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/publish_and_release.yml
- packages/core/CHANGELOG.md
- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Room.ts
- packages/core/src/serializer/SchemaSerializer.ts
- packages/core/src/utils/Utils.ts
- packages/playground/CHANGELOG.md
- packages/transport/uwebsockets-transport/CHANGELOG.md

</details>



## Purpose and Scope

This document covers the serialization system in Colyseus, which is responsible for encoding and transmitting game state between the server and clients. Serializers determine how game state is efficiently synchronized, focusing on minimizing bandwidth usage while maintaining responsiveness. 

For information about the Schema system that defines state structures, see [State Management](#2.2).

## Overview of Serializers

Serializers in Colyseus handle the encoding, transmission, and patching of game state. They are a critical component of the framework's real-time communication system, designed to optimize network traffic by sending only state changes (patches) rather than the full state after the initial connection.

```mermaid
flowchart TD
    subgraph "Server Side"
        Room["Room Instance"]
        State["Game State"]
        Serializer["Serializer"]
        
        Room --> |"maintains"| State
        Room --> |"uses"| Serializer
        Serializer --> |"encodes/patches"| State
    end
    
    subgraph "Client Side"
        Client["Client"]
        ClientState["Client-side State"]
    end
    
    Serializer -->|"ROOM_STATE (full)"| Client
    Serializer -->|"ROOM_STATE_PATCH (delta)"| Client
    Client -->|"applies to"| ClientState
```

Sources: [packages/core/src/serializer/Serializer.ts](), [packages/core/src/serializer/SchemaSerializer.ts]()

## The Serializer Interface

All serializers in Colyseus implement the `Serializer` interface, which defines the core methods required for state synchronization:

```mermaid
classDiagram
    class Serializer {
        <<interface>>
        +string id
        +reset(data: any) void
        +getFullState(client?: Client) Buffer
        +applyPatches(clients: Client[], state: T) boolean
        +handshake?() Buffer
    }
    
    class SchemaSerializer {
        +string id = "schema"
        +reset(data: Schema) void
        +getFullState(client?: Client) Buffer
        +applyPatches(clients: Client[]) boolean
        +handshake() Buffer
    }
    
    class FossilDeltaSerializer {
        +string id = "fossil-delta"
        +reset(data: any) void
        +getFullState() Buffer
        +applyPatches(clients: Client[]) boolean
        +handshake() Buffer
    }
    
    Serializer <|-- SchemaSerializer
    Serializer <|-- FossilDeltaSerializer
```

The interface methods serve the following purposes:

| Method | Description |
|--------|-------------|
| `id` | String identifier for the serializer type |
| `reset(data)` | Reinitializes the serializer with new state data |
| `getFullState(client?)` | Returns the encoded full state, optionally customized for a specific client |
| `applyPatches(clients, state)` | Encodes and transmits state changes to connected clients |
| `handshake()` | Optional method for encoding initial schema data for clients |

Sources: [packages/core/src/serializer/Serializer.ts]()

## Available Serializers

### SchemaSerializer

The `SchemaSerializer` is the default and recommended serializer in Colyseus. It works with the `@colyseus/schema` system and provides highly efficient state synchronization with these key features:

1. Binary encoding for minimized bandwidth usage
2. Automatic detection and transmission of state changes
3. Support for client-specific filtered views of the state
4. Optimized handling of nested data structures

```mermaid
sequenceDiagram
    participant Client
    participant Room
    participant SchemaSerializer
    participant GameState
    
    Client->>Room: connect()
    Room->>SchemaSerializer: handshake()
    SchemaSerializer->>GameState: encode schema definition
    SchemaSerializer-->>Room: handshake data
    Room-->>Client: send schema definition
    
    Room->>SchemaSerializer: getFullState()
    SchemaSerializer->>GameState: encodeAll()
    SchemaSerializer-->>Room: full state binary
    Room-->>Client: ROOM_STATE message
    
    Note over GameState: state changes occur
    
    Room->>SchemaSerializer: applyPatches()
    SchemaSerializer->>GameState: encode changes
    SchemaSerializer-->>Room: patches binary
    Room-->>Client: ROOM_STATE_PATCH message
```

Sources: [packages/core/src/serializer/SchemaSerializer.ts]()

### FossilDeltaSerializer

The `FossilDeltaSerializer` is an alternative serializer that uses Fossil SCM's delta compression algorithm for state synchronization:

- Uses JSON as the underlying data format
- Applies the Fossil delta algorithm to compute differences between states
- Doesn't require schema definitions
- Can be useful for projects migrating from older codebases

This serializer is available in the `@colyseus/fossil-delta-serializer` package.

Sources: [packages/serializer/fossil-delta-serializer/package.json]()

## Serialization Process

The serialization process in Colyseus follows these steps:

```mermaid
flowchart TD
    subgraph "Room Lifecycle"
        Create["Room Creation"]
        Init["Initialize State"]
        SetState["setState()"]
        Update["State Updates"]
        Sync["Synchronize State"]
    end
    
    subgraph "Serialization"
        SerializerSelect["Select Serializer"]
        Reset["Serializer.reset()"]
        InitialState["Send Full State"]
        Patches["Send State Patches"]
    end
    
    Create --> Init
    Init --> SetState
    SetState --> SerializerSelect
    SerializerSelect --> Reset
    Reset --> InitialState
    
    Update --> Sync
    Sync --> Patches
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Create,Init,SetState,Update,Sync,SerializerSelect,Reset,InitialState,Patches process;
```

1. When a room is created and `setState()` is called, Colyseus automatically selects the appropriate serializer
2. New clients receive the full state upon joining
3. During gameplay, only state changes are detected and transmitted
4. The serializer optimizes to avoid sending unnecessary updates

Sources: [packages/core/src/serializer/SchemaSerializer.ts](), [bundles/colyseus/test/Room.test.ts]()

## Using Serializers

### Automatic Serializer Selection

By default, Colyseus automatically selects the appropriate serializer based on your state's type:

```typescript
// Using SchemaSerializer (automatic)
class MyState extends Schema {
  // state definition here
}

class MyRoom extends Room<MyState> {
  onCreate() {
    this.setState(new MyState());
    // SchemaSerializer is automatically selected
  }
}
```

The SchemaSerializer is automatically used when your state extends from `Schema`.

Sources: [bundles/colyseus/test/Room.test.ts]()

### Client-Specific State Views

The SchemaSerializer supports filtering state for specific clients through the client's `view` property:

```mermaid
flowchart LR
    subgraph "Server"
        State["Complete Game State"]
        Filter["State Filtering"]
    end
    
    subgraph "Client Views"
        Client1["Client 1 View"]
        Client2["Client 2 View"]
        Client3["Client 3 View"]
    end
    
    State --> Filter
    Filter -->|"Player1 data"| Client1
    Filter -->|"Player2 data"| Client2
    Filter -->|"Player3 data"| Client3
```

When a client has a defined `view`, the serializer encodes only the relevant portions of the state for that client, providing:

1. Security benefits (hiding sensitive information)
2. Bandwidth optimization (sending only what each client needs)
3. Support for different player perspectives

Sources: [packages/core/src/serializer/SchemaSerializer.ts:47-57]()

## Performance Considerations

The serialization system in Colyseus has several optimizations:

1. **Caching**: The SchemaSerializer caches encoded states to avoid redundant processing
2. **Incremental Updates**: Only changed values are encoded and transmitted
3. **Binary Encoding**: Data is encoded in binary format for minimal packet size
4. **View Filtering**: Clients receive only the data relevant to them

This table compares theoretical network usage with and without delta encoding:

| State Update Action | Full State Transmission | Delta Encoding (Colyseus) |
|---------------------|-------------------------|---------------------------|
| Player position change | Entire game state | Only changed position values |
| Item pickup | Entire game state | Only inventory/item changes |
| Chat message | Entire game state | Only the new message |
| Multiple simultaneous changes | Entire game state | Only the specific changes |

Sources: [packages/core/src/serializer/SchemaSerializer.ts:60-147]()

## Creating Custom Serializers

For advanced use cases, you can implement custom serializers by implementing the `Serializer` interface:

1. Create a class that implements the `Serializer<T>` interface
2. Implement all required methods: `id`, `reset`, `getFullState`, and `applyPatches`
3. Optionally implement `handshake` for schema data transmission

```typescript
// Example structure for a custom serializer
class MyCustomSerializer implements Serializer<MyStateType> {
  public id = "my-custom-serializer";
  
  public reset(data: any): void {
    // Initialize or reset internal state
  }
  
  public getFullState(client?: Client): Buffer {
    // Return full encoded state
  }
  
  public applyPatches(clients: Client[], state: MyStateType): boolean {
    // Encode and send state changes
  }
  
  public handshake(): Buffer {
    // Optional: Return schema data
  }
}
```

Sources: [packages/core/src/serializer/Serializer.ts]()

## Debug Features

Colyseus includes debug capabilities for serializer operations, which can be enabled for troubleshooting state synchronization issues:

```mermaid
flowchart TD
    DebugFlag["debugPatch flag"]
    ApplyPatches["Serializer.applyPatches()"]
    DumpChanges["dumpChanges()"]
    LogOutput["Log patch details"]
    
    DebugFlag -->|"enables"| DumpChanges
    ApplyPatches -->|"if debugPatch.enabled"| DumpChanges
    DumpChanges -->|"format changes"| LogOutput
```

When enabled, the patch debugging system logs detailed information about:
- Size of patches sent
- Number of clients receiving updates
- Specific changes made to the state

Sources: [packages/core/src/serializer/SchemaSerializer.ts:73-75](), [packages/core/src/serializer/SchemaSerializer.ts:136-145]()

## Integration with Protocol

The serialization system works in tandem with the Colyseus protocol, using specific message types for state synchronization:

| Protocol Message Type | Constant | Purpose |
|-----------------------|----------|---------|
| `ROOM_STATE` | `Protocol.ROOM_STATE (14)` | Full state transmission |
| `ROOM_STATE_PATCH` | `Protocol.ROOM_STATE_PATCH (15)` | State patch transmission |

These message types are automatically handled by the client library to update the client-side state representation.

Sources: [packages/core/src/serializer/SchemaSerializer.ts:32-33](), [packages/core/src/serializer/SchemaSerializer.ts:80]()

## Summary

Serializers are a fundamental component of Colyseus's real-time communication architecture, providing efficient state synchronization between the server and clients. The default `SchemaSerializer` offers a powerful and efficient solution for most use cases, while alternative serializers and the ability to create custom implementations provide flexibility for specific requirements.

Understanding the serialization system is key to optimizing network performance in multiplayer games built with Colyseus.

---

# Page: State Filtering and Views

# State Filtering and Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/publish_and_release.yml
- packages/core/CHANGELOG.md
- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Room.ts
- packages/core/src/serializer/SchemaSerializer.ts
- packages/core/src/utils/Utils.ts
- packages/playground/CHANGELOG.md
- packages/transport/uwebsockets-transport/CHANGELOG.md

</details>



This page documents the state filtering and per-client view mechanism in `SchemaSerializer`: how the `hasFilters` flag activates per-client encoding, what `StateView` represents, how `client.view` is used during patch cycles, and the caching logic that keeps per-view encoding efficient.

For the broader state synchronization pipeline (patch rate, serializer selection, `broadcastPatch`), see [State Management](#3.2) and [SchemaSerializer](#5.1). For alternative serializers that do not support filtering, see [Alternative Serializers](#5.3).

---

## Overview

By default, every connected client receives an identical binary patch of the room state each tick. State filtering breaks this assumption: when a `@colyseus/schema` state definition declares filtered fields, each client can receive a different view of the state — seeing only the fields and objects they are permitted to see.

The filtering layer is entirely managed inside `SchemaSerializer` in [packages/core/src/serializer/SchemaSerializer.ts](), which orchestrates the `Encoder` (from `@colyseus/schema`) and the per-client `StateView` objects.

---

## The `hasFilters` Flag

When `room.state` is assigned, `SchemaSerializer.reset()` is called. It constructs a new `Encoder` and reads whether the schema context declares any filters:

[packages/core/src/serializer/SchemaSerializer.ts:29-39]()

```
hasFilters = this.encoder.context.hasFilters
```

| `hasFilters` value | Meaning |
|---|---|
| `false` | All fields are public; one encoded blob is sent to every client per tick. |
| `true` | At least one field or schema class uses `@filter` / `@filterChildren`; per-client encoding is activated. |

When `hasFilters` is `true`, `reset()` also allocates `encodedViews`, the `Map<StateView | SHARED_VIEW, Uint8Array>` used for view-level caching.

Sources: [packages/core/src/serializer/SchemaSerializer.ts:29-39]()

---

## StateView and `client.view`

`StateView` is a class exported from `@colyseus/schema`. A `StateView` instance describes the subset of a filtered schema that a specific client is allowed to observe. It tracks which objects from collections or references have been explicitly added for a given client.

The `Client` interface (defined in `packages/core/src/Transport.ts`) carries an optional `view` property of type `StateView`. Server code populates this during `onJoin` or elsewhere in the room lifecycle:

```typescript
// example: inside onJoin()
client.view = new StateView();
client.view.add(player);
```

Clients without an assigned `view` are treated as observing the full "unfiltered" portion of the state (the `SHARED_VIEW` sentinel path inside `SchemaSerializer`).

The `StateView` instance also exposes a `changes` set that tracks view membership changes (items added or removed since the last tick) independently of schema field mutations.

Sources: [packages/core/src/serializer/SchemaSerializer.ts:1-10](), [packages/core/src/serializer/SchemaSerializer.ts:27-27]()

---

## Patch Cycle Branching in `applyPatches`

`applyPatches(clients)` is called once per tick from `Room.broadcastPatch()`. Its behavior diverges based on `hasFilters`.

**Patch cycle decision flow:**

```mermaid
flowchart TD
    A["broadcastPatch()"] --> B["applyPatches(clients)"]
    B --> C{"encoder.hasChanges?"}
    C -- "No" --> D{"hasFilters?"}
    D -- "No" --> E["return false (no-op)"]
    D -- "Yes" --> F{"any client.view.changes.size > 0?"}
    F -- "No" --> E
    F -- "Yes" --> G["encodeView per changed client\nsend ROOM_STATE_PATCH"]
    C -- "Yes" --> H["encode(it) → encodedChanges\nset ROOM_STATE_PATCH header"]
    H --> I{"hasFilters?"}
    I -- "No" --> J["client.raw(encodedChanges)\nfor all JOINED clients"]
    I -- "Yes" --> K["for each JOINED client\nlookup client.view in encodedViews map"]
    K --> L{"view in cache?"}
    L -- "No, view == SHARED_VIEW" --> M["use encodedChanges as-is"]
    L -- "No, custom view" --> N["encodeView(client.view, sharedOffset, it)"]
    M --> O["encodedViews.set(view, result)"]
    N --> O
    O --> P["client.raw(encoded)"]
    P --> Q["encodedViews.clear()"]
```

Sources: [packages/core/src/serializer/SchemaSerializer.ts:61-183]()

### No-Filter Path

When `hasFilters` is `false`, `applyPatches` calls `encoder.encode(it)` once and sends the resulting `Uint8Array` to every connected client via `client.raw(encodedChanges)`.

[packages/core/src/serializer/SchemaSerializer.ts:119-133]()

### Filtered Path

When `hasFilters` is `true`, after encoding the shared/common portion of the changes, each client is handled individually:

1. `client.view || SHARED_VIEW` determines the lookup key.
2. The `encodedViews` map is checked. If a result for this view already exists (because a previous client in the same tick shares the same `StateView` instance), it is reused directly.
3. If not cached, `encoder.encodeView(client.view, sharedOffset, it)` encodes the view-specific portion starting from `sharedOffset` (the position just after the shared/common changes).
4. The result is stored in `encodedViews` and sent via `client.raw(encoded)`.
5. After all clients are processed, `encodedViews.clear()` resets the cache for the next tick.

[packages/core/src/serializer/SchemaSerializer.ts:135-166]()

### View-Only Changes (No State Mutation)

When `encoder.hasChanges` is `false` but `hasFilters` is `true`, there is still one scenario that requires a patch: a `StateView`'s membership changed (items added or removed from a view via `view.add()` / `view.remove()`) without any corresponding schema field mutation. In that case, `applyPatches` identifies clients whose `client.view.changes.size > 0` and sends them a patch via `encoder.encodeView`.

[packages/core/src/serializer/SchemaSerializer.ts:77-98]()

---

## Full State Delivery: `getFullState`

`getFullState(client?)` is called when a client first joins and needs the complete current state (as opposed to a delta patch). It is also used when no clients are present and a reconnecting client needs a full sync.

[packages/core/src/serializer/SchemaSerializer.ts:41-59]()

| Condition | Behavior |
|---|---|
| `needFullEncode` is true or pending changes exist | Re-encodes the full state into `fullEncodeBuffer` via `encoder.encodeAll(it, fullEncodeBuffer)` and caches the result and the offset in `sharedOffsetCache`. |
| `hasFilters` is false, or `client.view` is undefined | Returns the shared `fullEncodeCache` directly (no per-client work). |
| `hasFilters` is true and `client.view` is set | Calls `encoder.encodeAllView(client.view, sharedOffsetCache.offset, it, fullEncodeBuffer)` to produce a filtered full-state snapshot. |

The key optimization is `sharedOffsetCache.offset`: it records how far into `fullEncodeBuffer` the shared (unfiltered) portion ends. When a filtered client needs a full state, `encodeAllView` can reuse the already-encoded shared bytes and only encode the filtered fields from that offset forward.

Sources: [packages/core/src/serializer/SchemaSerializer.ts:41-59]()

---

## Code Entity Relationships

**SchemaSerializer internals and their relationships:**

```mermaid
classDiagram
    class SchemaSerializer {
        +id: string
        #encoder: Encoder
        #hasFilters: boolean
        #handshakeCache: Uint8Array
        #needFullEncode: boolean
        #fullEncodeBuffer: Uint8Array
        #fullEncodeCache: Uint8Array
        #sharedOffsetCache: Iterator
        #encodedViews: Map
        +reset(newState)
        +getFullState(client?)
        +applyPatches(clients)
        +handshake()
    }

    class Encoder {
        +context: EncoderContext
        +hasChanges: boolean
        +sharedBuffer: Uint8Array
        +encode(it): Uint8Array
        +encodeAll(it, buffer): Uint8Array
        +encodeView(view, sharedOffset, it): Uint8Array
        +encodeAllView(view, sharedOffset, it, buffer): Uint8Array
        +discardChanges()
    }

    class EncoderContext {
        +hasFilters: boolean
    }

    class StateView {
        +changes: Set
        +add(obj)
        +remove(obj)
    }

    class Client {
        +view: StateView
        +state: ClientState
        +raw(bytes)
    }

    class SHARED_VIEW {
        <<sentinel>>
    }

    SchemaSerializer --> Encoder : "owns"
    SchemaSerializer --> StateView : "reads client.view"
    SchemaSerializer --> SHARED_VIEW : "uses as map key when client.view undefined"
    Encoder --> EncoderContext : "reads hasFilters"
    Client --> StateView : "optional view property"
    SchemaSerializer ..> Client : "applyPatches(clients[])"
```

Sources: [packages/core/src/serializer/SchemaSerializer.ts:1-199]()

---

## `encodedViews` Caching Strategy

**Per-tick caching of view-encoded buffers:**

```mermaid
sequenceDiagram
    participant "Room" as Room
    participant "SchemaSerializer" as SS
    participant "Encoder" as Enc
    participant "ClientA (view1)" as CA
    participant "ClientB (view1)" as CB
    participant "ClientC (no view)" as CC

    "Room"->>SS: "applyPatches(clients)"
    SS->>Enc: "encode(it) → encodedChanges"
    SS->>SS: "sharedOffset = it.offset"

    SS->>SS: "lookup view1 in encodedViews → miss"
    SS->>Enc: "encodeView(view1, sharedOffset, it)"
    Enc-->>SS: "viewBytes1"
    SS->>SS: "encodedViews.set(view1, viewBytes1)"
    SS->>CA: "raw(viewBytes1)"

    SS->>SS: "lookup view1 in encodedViews → HIT"
    SS->>CB: "raw(viewBytes1)  ← reused"

    SS->>SS: "lookup SHARED_VIEW → miss"
    SS->>SS: "encodedView = encodedChanges (no encodeView call)"
    SS->>SS: "encodedViews.set(SHARED_VIEW, encodedChanges)"
    SS->>CC: "raw(encodedChanges)"

    SS->>SS: "encodedViews.clear()"
```

The map is keyed by object identity of the `StateView` instance. Multiple clients sharing the exact same `StateView` object (e.g., a team view) produce only one call to `encoder.encodeView`. The map is cleared at the end of each tick.

Sources: [packages/core/src/serializer/SchemaSerializer.ts:135-166]()

---

## Summary of Key Properties

| Property | Type | Purpose |
|---|---|---|
| `hasFilters` | `boolean` | Set from `encoder.context.hasFilters` on `reset()`; activates per-client encoding throughout the patch cycle. |
| `encodedViews` | `Map<StateView \| SHARED_VIEW, Uint8Array>` | Per-tick cache mapping `StateView` instances to their encoded patch bytes. Cleared after each `applyPatches` call. |
| `fullEncodeCache` | `Uint8Array` | Cached full-state encoding. Reused by clients without a view, or as the shared base for `encodeAllView`. |
| `sharedOffsetCache` | `Iterator` | Records the byte offset where the shared (filter-agnostic) portion of a full encode ends. Passed to `encodeAllView` for filtered clients. |
| `needFullEncode` | `boolean` | Marks whether the full-state cache must be rebuilt. Set to `true` whenever schema mutations occur; set to `false` after encoding. |
| `SHARED_VIEW` | `{}` (sentinel) | Used as a `Map` key for clients with no assigned `StateView`, so their encoding can also be cached and reused. |

Sources: [packages/core/src/serializer/SchemaSerializer.ts:9-27]()

---

# Page: Alternative Serializers

# Alternative Serializers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/package.json
- packages/drivers/mongoose-driver/package.json
- packages/drivers/redis-driver/package.json
- packages/example/package.json
- packages/presence/redis-presence/package.json
- packages/serializer/fossil-delta-serializer/package.json
- packages/serializer/legacy-schema-serializer/package.json
- packages/testing/package.json
- packages/transport/tcp-transport/package.json
- pnpm-lock.yaml

</details>



This document describes the alternative serialization options available in Colyseus beyond the default `SchemaSerializer`. These serializers provide different trade-offs between performance, flexibility, and compatibility requirements.

For information about the default `SchemaSerializer` and `@colyseus/schema`, see [SchemaSerializer](#5.1). For state filtering techniques that work with `SchemaSerializer`, see [State Filtering and Views](#5.2).

## Purpose and Scope

While `SchemaSerializer` (covered in [#5.1](#5.1)) is the recommended and most performant serializer, Colyseus provides alternative serialization strategies for specific use cases:

- **FossilDeltaSerializer** - For working with plain JavaScript objects and dynamic state structures
- **Legacy schema-serializer** - For backward compatibility with pre-1.0 Colyseus applications

This page covers when to use these alternatives, their implementation details, configuration, and trade-offs compared to the default `SchemaSerializer`.

---

## Overview of Serialization Options

Colyseus supports multiple serialization strategies through the `Serializer` interface defined in `@colyseus/core`. Each serializer handles state synchronization differently:

**Serializer Implementations and Their Packages**

```mermaid
graph TB
    subgraph "core[@colyseus/core]"
        SerializerIface["Serializer (interface)"]
        SchemaSerializer["SchemaSerializer\n(default)"]
    end

    subgraph "fossil[@colyseus/fossil-delta-serializer]"
        FossilDeltaSerializer["FossilDeltaSerializer"]
        FossilDeps["fossil-delta\nfast-json-patch\nmsgpackr"]
    end

    subgraph "legacy[@colyseus/legacy-schema-serializer (private)]"
        LegacySchemaSerializer["LegacySchemaSerializer"]
        LegacyDeps["@colyseus/schema (v4)"]
    end

    SerializerIface <|.. SchemaSerializer
    SerializerIface <|.. FossilDeltaSerializer
    SerializerIface <|.. LegacySchemaSerializer

    FossilDeltaSerializer --> FossilDeps
    LegacySchemaSerializer --> LegacyDeps
```

| Serializer Class | Package | State Type | Use Case |
|---|---|---|---|
| `SchemaSerializer` | `@colyseus/core` (built-in) | `@colyseus/schema` classes | New projects, typed state |
| `FossilDeltaSerializer` | `@colyseus/fossil-delta-serializer` | Plain JS objects | Dynamic/prototype state |
| `LegacySchemaSerializer` | `@colyseus/legacy-schema-serializer` *(private)* | Schema classes | Migration from 0.14.x only |

Sources: [packages/serializer/fossil-delta-serializer/package.json:1-44](), [packages/serializer/legacy-schema-serializer/package.json:1-43]()

---

## FossilDeltaSerializer

The `FossilDeltaSerializer` provides state synchronization for plain JavaScript objects using JSON patch operations and the fossil-delta binary compression algorithm.

### Architecture

**`FossilDeltaSerializer` state synchronization pipeline**

```mermaid
graph TB
    subgraph "server[Server: FossilDeltaSerializer]"
        setState["room.setState(plainObject)"]
        snapshot["previousState snapshot"]
        fastjsonpatch["fast-json-patch\n(compare snapshots -> JSON Patch ops)"]
        fossildelta["fossil-delta\n(binary compress patch)"]
        msgpackr["msgpackr\n(encode to binary)"]
        transport["Transport.send()"]
    end

    subgraph "client[Client-side]"
        receive["receive binary"]
        decodemsgpackr["msgpackr decode"]
        uncompressfossil["fossil-delta decompress"]
        applypatch["apply JSON Patch ops"]
        clientstate["client state mirror"]
    end

    setState --> snapshot
    snapshot --> fastjsonpatch
    fastjsonpatch --> fossildelta
    fossildelta --> msgpackr
    msgpackr --> transport
    transport -.->|"network"| receive
    receive --> decodemsgpackr
    decodemsgpackr --> uncompressfossil
    uncompressfossil --> applypatch
    applypatch --> clientstate
```

Sources: [packages/serializer/fossil-delta-serializer/package.json:23-27]()

### Key Characteristics

| Aspect | Details |
|--------|---------|
| **State Type** | Plain JavaScript objects (any JSON-serializable structure) |
| **Delta Algorithm** | JSON Patch (RFC 6902) + Fossil binary compression |
| **Change Tracking** | Full state comparison on each patch |
| **Type Safety** | No compile-time type checking |
| **Flexibility** | Complete flexibility in state structure |
| **Performance** | Lower than SchemaSerializer due to full state comparison |
| **Client Support** | Requires JSON Patch and fossil-delta client libraries |

### Dependencies

The `FossilDeltaSerializer` package depends on three core libraries:

- **`fast-json-patch`** - Generates JSON Patch operations by comparing state snapshots
- **`fossil-delta`** - Provides the Fossil SCM delta compression algorithm
- **`msgpackr`** - Binary serialization format for efficient wire transmission

**Sources:** [packages/serializer/fossil-delta-serializer/package.json:10-12]()

### When to Use FossilDeltaSerializer

**Use FossilDeltaSerializer when:**

1. **Dynamic State Structures** - Your game state structure changes frequently or isn't known at compile time
2. **Rapid Prototyping** - You want to iterate quickly without defining schema classes
3. **Plain Object Preference** - You prefer working with standard JavaScript objects
4. **Small State Size** - Your state is small enough that full comparison is acceptable

**Avoid FossilDeltaSerializer when:**

1. **Performance is Critical** - Large state objects or high update frequency
2. **Type Safety Required** - You need compile-time type checking
3. **Client Code Generation** - You want auto-generated client types
4. **View Filtering Needed** - Client-specific state visibility (not supported)

### Configuration

To use `FossilDeltaSerializer`, install the package then call `room.setSerializer()` inside `onCreate()` before calling `setState()`. Pass an instance of `FossilDeltaSerializer` (exported from `@colyseus/fossil-delta-serializer`). State can then be any JSON-serializable plain object.

**Installation:**
```bash
npm install @colyseus/fossil-delta-serializer
```

The entry point is [packages/serializer/fossil-delta-serializer/src/index.ts](), which exports `FossilDeltaSerializer`. The `setSerializer()` method is defined on the `Room` base class in `@colyseus/core`.

Sources: [packages/serializer/fossil-delta-serializer/package.json:1-44]()

### State Update Pattern

With `FossilDeltaSerializer`, state can be any JSON-serializable plain JavaScript object. Direct mutations (property assignment, array push/splice, etc.) are detected because the serializer performs a full state tree comparison on each patch cycle using `fast-json-patch`. There are no property setters or decorators involved — any structural change to the object will be captured.

### Performance Considerations

The `FossilDeltaSerializer` performs a full state comparison on every patch interval. This has performance implications:

**Change tracking comparison between serializers**

```mermaid
graph TB
    subgraph "SchemaSerializer"
        SchemaTrack["Property setter decorators\n(track changes at write time)"]
        SchemaEncode["Encoder: encode only\nchanged properties"]
        SchemaOutput["Minimal binary output\nO(changed properties)"]
    end

    subgraph "FossilDeltaSerializer"
        FossilCompare["fast-json-patch:\ncompare full state tree\n(on every patch interval)"]
        FossilPatch["JSON Patch operations\n(RFC 6902)"]
        FossilCompress["fossil-delta:\nbinary compress patch"]
        FossilOutput["Compressed binary output\nO(state size)"]
    end

    SchemaTrack --> SchemaEncode
    SchemaEncode --> SchemaOutput

    FossilCompare --> FossilPatch
    FossilPatch --> FossilCompress
    FossilCompress --> FossilOutput
```

**Performance Characteristics:**

- **CPU Usage**: Higher than SchemaSerializer due to full state comparison
- **Memory**: Requires storing previous state snapshot for comparison
- **Bandwidth**: Fossil compression provides good compression ratios
- **Scalability**: Less suitable for large state objects or many concurrent rooms

Sources: [packages/serializer/fossil-delta-serializer/package.json:23-27]()

### Limitations

The `FossilDeltaSerializer` has several limitations compared to `SchemaSerializer`:

1. **No View Filtering** - Cannot use `@view()` decorators for client-specific state
2. **No Type Generation** - Client code must manually define state interfaces
3. **Full State Comparison** - Performance degrades with state size
4. **No Schema Validation** - No compile-time or runtime structure validation
5. **Client Dependencies** - Clients must implement JSON Patch and fossil-delta

---

## Legacy Schema Serializer

> **Note:** `@colyseus/legacy-schema-serializer` is marked `"private": true` in its [packages/serializer/legacy-schema-serializer/package.json:2]() and is **not published to npm**. It exists only as an internal compatibility shim within the monorepo.

The `LegacySchemaSerializer` class provides backward compatibility with the pre-1.0 `@colyseus/schema` binary encoding. It depends on `@colyseus/schema` v4.

### Purpose

The `@colyseus/legacy-schema-serializer` package exists to:

1. Support migration from Colyseus 0.14.x to 1.0+
2. Maintain compatibility with existing clients during transition periods
3. Allow gradual migration of codebases

### When to Use

**Use the legacy serializer only when:**

- Migrating an existing Colyseus 0.14.x application
- Supporting clients that haven't been updated to the new SDK version
- During a transition period before full migration to `SchemaSerializer`

**Do not use for new projects** - Always use the modern `SchemaSerializer` for new development.

Sources: [packages/serializer/legacy-schema-serializer/package.json:1-43]()

### Migration Path

```mermaid
graph LR
    Old["Colyseus 0.14.x<br/>Legacy Schema"]
    Compat["Colyseus 1.0+<br/>Legacy Serializer<br/>(Compatibility Mode)"]
    Modern["Colyseus 1.0+<br/>SchemaSerializer<br/>(Modern)"]
    
    Old -->|"1. Upgrade server<br/>Keep legacy serializer"| Compat
    Compat -->|"2. Update clients<br/>Switch to SchemaSerializer"| Modern
    
    style Old fill:#f9f9f9
    style Compat fill:#fff9e6
    style Modern fill:#e6ffe6
```

### Configuration

Because `@colyseus/legacy-schema-serializer` is a private internal package, it is not installable from npm. During a migration, you would call `room.setSerializer()` inside `onCreate()` passing an instance of `LegacySchemaSerializer` (exported from the internal package path). State setup follows the same pattern as 0.14.x schema definitions. Prefer migrating to `SchemaSerializer` as quickly as possible.

Sources: [packages/serializer/legacy-schema-serializer/package.json:1-43]()

---

## Comparison Matrix

The following table compares the three serialization options:

| Feature | SchemaSerializer | FossilDeltaSerializer | Legacy Serializer |
|---------|------------------|----------------------|-------------------|
| **State Type** | Schema classes | Plain objects | Schema classes (old) |
| **Change Tracking** | Property setters | Full comparison | Property setters (old) |
| **Performance** | Highest | Medium | Medium-High |
| **Type Safety** | Yes (TypeScript) | No | Yes (TypeScript) |
| **Client Types** | Auto-generated | Manual | Auto-generated (old) |
| **View Filtering** | Yes (`@view()`) | No | Yes (old syntax) |
| **Bandwidth** | Minimal | Compressed | Minimal |
| **Flexibility** | Structured | Highly flexible | Structured |
| **Recommended For** | New projects | Prototyping, dynamic state | Migration only |
| **Client Support** | All official SDKs | Custom implementation | Old SDK versions |

---

## Serializer Interface

All serializers implement the `Serializer` interface defined in `@colyseus/core`. The interface is the contract between the `Room` class and any serialization backend.

**`Serializer` interface and implementations**

```mermaid
classDiagram
    class Serializer {
        <<interface>>
        +id string
        +reset(data)
        +getFullState(client) Buffer
        +applyPatches(clients)
        +hasState() bool
    }

    class SchemaSerializer {
        +id "schema"
        +reset(data Schema)
        +getFullState(client) Buffer
        +applyPatches(clients Client[])
        +hasState() bool
    }

    class FossilDeltaSerializer {
        +id "fossil-delta"
        +reset(data any)
        +getFullState(client) Buffer
        +applyPatches(clients Client[])
        +hasState() bool
    }

    class LegacySchemaSerializer {
        +id "schema"
        +reset(data Schema)
        +getFullState(client) Buffer
        +applyPatches(clients Client[])
        +hasState() bool
    }

    Serializer <|.. SchemaSerializer
    Serializer <|.. FossilDeltaSerializer
    Serializer <|.. LegacySchemaSerializer
```

### Method Responsibilities

| Method | Purpose | Called By |
|--------|---------|-----------|
| `reset(data)` | Initialize serializer with initial state | `Room.setState()` |
| `getFullState(client?)` | Encode full state for new clients | `Room._onJoin()` |
| `applyPatches(clients)` | Generate and send delta patches | `Room` patch loop |
| `hasState()` | Check if state has been initialized | Internal validation |

Sources: [packages/serializer/fossil-delta-serializer/package.json:1-44](), [packages/serializer/legacy-schema-serializer/package.json:1-43]()

---

## Custom Serializers

You can implement a custom serializer by implementing the `Serializer` interface from `@colyseus/core`. This is useful for integration with existing serialization systems, specialized compression, or domain-specific encoding.

### Implementation Requirements

A custom serializer must:

1. Implement all methods of the `Serializer` interface (`reset`, `getFullState`, `applyPatches`, `hasState`)
2. Set a unique `id` string property
3. Handle state initialization via `reset()`
4. Provide full state encoding for new clients via `getFullState()`
5. Generate and deliver delta patches via `applyPatches()`

The `Client` type used in `applyPatches` is from `@colyseus/core`. The room calls `client.raw()` or equivalent transport methods to push encoded state. Refer to the `FossilDeltaSerializer` source at [packages/serializer/fossil-delta-serializer/src/index.ts]() as a reference implementation.

---

## Best Practices

### Choosing the Right Serializer

Follow this decision tree:

```mermaid
graph TB
    Start["Choose Serializer"]
    NewProject{"New project?"}
    Migration{"Migrating from<br/>0.14.x?"}
    Performance{"Performance<br/>critical?"}
    TypeSafety{"Need type<br/>safety?"}
    Dynamic{"Highly dynamic<br/>state?"}
    
    Start --> NewProject
    NewProject -->|Yes| Performance
    NewProject -->|No| Migration
    
    Migration -->|Yes| Legacy["Use Legacy Serializer<br/>(temporarily)"]
    Migration -->|No| Performance
    
    Performance -->|Yes| TypeSafety
    Performance -->|No| Dynamic
    
    TypeSafety -->|Yes| Schema["Use SchemaSerializer<br/>(Recommended)"]
    TypeSafety -->|No| Dynamic
    
    Dynamic -->|Yes| Fossil["Use FossilDeltaSerializer"]
    Dynamic -->|No| Schema
    
    style Schema fill:#e6ffe6
    style Fossil fill:#fff9e6
    style Legacy fill:#ffe6e6
```

### General Guidelines

1. **Default to SchemaSerializer** - Use `SchemaSerializer` unless you have a specific reason not to
2. **Prototype with Fossil** - `FossilDeltaSerializer` is acceptable for prototyping, but plan to migrate
3. **Avoid Legacy** - Only use legacy serializer during active migration from 0.14.x
4. **Test Performance** - Profile your specific use case if considering alternatives
5. **Consider Client Complexity** - SchemaSerializer provides the best client developer experience

### Migration Strategy

If you need to switch serializers in an existing project:

1. **Test Thoroughly** - Serializer changes affect all clients
2. **Version Your API** - Consider running parallel room types during transition
3. **Update Clients First** - Ensure client SDK compatibility before server deployment
4. **Monitor Performance** - Watch for performance regressions after switching
5. **Document Breaking Changes** - Serializer changes are breaking changes for clients

---

## Package Information

### fossil-delta-serializer Package

**Package Name:** `@colyseus/fossil-delta-serializer`  
**Version:** see [packages/serializer/fossil-delta-serializer/package.json:4]()

**Dependencies:**

| Dependency | Role |
|---|---|
| `@colyseus/core` | Room, Client, Serializer interface |
| `fast-json-patch` | Compute JSON Patch ops (RFC 6902) by diffing state snapshots |
| `fossil-delta` | Binary delta compression of the JSON Patch payload |
| `msgpackr` | MessagePack binary encoding for wire transmission |

**Installation:**
```bash
npm install @colyseus/fossil-delta-serializer
```

Sources: [packages/serializer/fossil-delta-serializer/package.json:22-28]()

### legacy-schema-serializer Package

**Package Name:** `@colyseus/legacy-schema-serializer`  
**Visibility:** `"private": true` — not published to npm, internal monorepo only

**Dependencies:**

| Dependency | Role |
|---|---|
| `@colyseus/core` | Room, Client, Serializer interface |
| `@colyseus/schema` (v4) | Legacy schema encoding |

Sources: [packages/serializer/legacy-schema-serializer/package.json:1-43]()

---

## Related Documentation

- [SchemaSerializer](#5.1) - Default serializer documentation
- [State Filtering and Views](#5.2) - Client-specific state visibility (SchemaSerializer only)
- [Room System](#3) - Room lifecycle and state management
- [State Management](#3.2) - How rooms manage state objects

**Sources:** [packages/serializer/fossil-delta-serializer/package.json:1-30]()

---

# Page: Distributed Architecture

# Distributed Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .all-contributorsrc
- .github/FUNDING.yml
- README.md
- bundles/colyseus/test/Presence.test.ts
- media/header.png
- media/logo.svg
- packages/core/src/presence/LocalPresence.ts
- packages/core/src/presence/Presence.ts
- packages/presence/redis-presence/src/index.ts
- packages/tools/package.json
- packages/tools/src/index.ts
- packages/tools/src/loadenv.ts

</details>



## Purpose and Scope

This document explains how Colyseus scales across multiple processes and machines through the Presence and Driver abstractions. It covers the architecture for distributed deployments, inter-process communication, process discovery, and cross-process matchmaking.

For details on the MatchMaker system that uses these components, see [MatchMaker System](#4). For production deployment configurations using PM2 and Redis, see [Deployment and Operations](#8).

---

## Architecture Overview

Colyseus uses two pluggable abstractions to enable distributed architecture:

| Component | Purpose | Single-Process Implementation | Distributed Implementation |
|-----------|---------|------------------------------|---------------------------|
| **Presence** | Inter-process communication and distributed state | `LocalPresence` | `RedisPresence` |
| **Driver** | Room metadata storage and queries | `LocalDriver` | `RedisDriver`, `MongooseDriver` |

Both are initialized by the `Server` during startup and injected into the `MatchMaker`. In single-process deployments, the local implementations provide in-memory storage and direct function calls. In multi-process deployments, Redis-backed implementations enable processes to communicate and share data.

```mermaid
graph TB
    subgraph "Single Process Deployment"
        ServerA["Server"]
        MatchMakerA["MatchMaker"]
        LocalPresenceA["LocalPresence<br/>(in-memory EventEmitter)"]
        LocalDriverA["LocalDriver<br/>(in-memory Map)"]
        
        ServerA --> MatchMakerA
        MatchMakerA --> LocalPresenceA
        MatchMakerA --> LocalDriverA
    end
    
    subgraph "Multi-Process Deployment"
        ServerB1["Server (Process 1)"]
        ServerB2["Server (Process 2)"]
        ServerBN["Server (Process N)"]
        
        MatchMakerB1["MatchMaker"]
        MatchMakerB2["MatchMaker"]
        MatchMakerBN["MatchMaker"]
        
        RedisPresence["RedisPresence<br/>(Pub/Sub + shared state)"]
        RedisDriver["RedisDriver<br/>(shared room metadata)"]
        
        ServerB1 --> MatchMakerB1
        ServerB2 --> MatchMakerB2
        ServerBN --> MatchMakerBN
        
        MatchMakerB1 --> RedisPresence
        MatchMakerB2 --> RedisPresence
        MatchMakerBN --> RedisPresence
        
        MatchMakerB1 --> RedisDriver
        MatchMakerB2 --> RedisDriver
        MatchMakerBN --> RedisDriver
        
        Redis[("Redis<br/>Shared Infrastructure")]
        
        RedisPresence -.-> Redis
        RedisDriver -.-> Redis
    end
```

**Sources:** [packages/core/src/presence/Presence.ts:1-225](), [packages/core/src/presence/LocalPresence.ts:1-337](), [packages/presence/redis-presence/src/index.ts:1-213]()

---

## The Presence Interface

The `Presence` interface defines methods for inter-process communication and distributed state management. It provides a Redis-like API for pub/sub messaging and key-value storage.

### Core Operations

The interface is defined in [packages/core/src/presence/Presence.ts:12-225]() and includes:

**Pub/Sub Operations:**
- `subscribe(topic, callback)` - Subscribe to a topic for receiving messages
- `unsubscribe(topic, callback?)` - Unsubscribe from a topic
- `publish(topic, data)` - Publish a message to a topic
- `channels(pattern?)` - List active subscription channels

**Key-Value Operations:**
- `set(key, value)` - Store a string value
- `setex(key, value, seconds)` - Store with expiration
- `get(key)` - Retrieve a value
- `del(key)` - Delete a key
- `exists(key)` - Check if key exists
- `expire(key, seconds)` - Set expiration on existing key

**Set Operations:**
- `sadd(key, value)` - Add member to set
- `smembers(key)` - Get all set members
- `srem(key, value)` - Remove member from set
- `scard(key)` - Get set cardinality
- `sinter(...keys)` - Intersect multiple sets

**Hash Operations:**
- `hset(key, field, value)` - Set hash field
- `hget(key, field)` - Get hash field
- `hgetall(key)` - Get all hash fields
- `hdel(key, field)` - Delete hash field
- `hincrby(key, field, value)` - Increment hash field

**List Operations:**
- `rpush(key, ...values)` - Push to list tail
- `lpush(key, ...values)` - Push to list head
- `rpop(key)` - Pop from list tail
- `lpop(key)` - Pop from list head
- `brpop(...keys, timeout)` - Blocking pop from list tail

### Scoped Presence

The `createScopedPresence(room, presence)` factory function at [packages/core/src/presence/Presence.ts:229-262]() wraps a `Presence` instance so that all subscriptions made through it are automatically cleaned up when the room is disposed. It overrides `subscribe` to track active subscriptions and registers a listener on the room's `dispose` event to call `unsubscribe` on each one. This prevents resource leaks in long-running processes.

**Sources:** [packages/core/src/presence/Presence.ts:12-262]()

---

## LocalPresence Implementation

`LocalPresence` provides a single-process implementation using in-memory data structures. It is automatically used when no explicit `Presence` is configured.

### Internal State

```mermaid
graph LR
    LocalPresence["LocalPresence"]
    
    subscriptions["subscriptions: EventEmitter<br/>(topic → callbacks)"]
    data["data: Record<string, string[]><br/>(key → set members)"]
    hash["hash: Record<string, Record<string, string>><br/>(key → field → value)"]
    keys["keys: Record<string, string | number><br/>(key → value)"]
    timeouts["timeouts: Record<string, NodeJS.Timeout><br/>(key → timeout)"]
    
    LocalPresence --> subscriptions
    LocalPresence --> data
    LocalPresence --> hash
    LocalPresence --> keys
    LocalPresence --> timeouts
```

The implementation at [packages/core/src/presence/LocalPresence.ts:14-337]() maintains:
- `subscriptions` - EventEmitter for in-process pub/sub
- `data` - Map of sets (for `sadd`, `smembers`, etc.)
- `hash` - Nested maps for hash operations
- `keys` - Simple key-value storage
- `timeouts` - Scheduled key expirations

### Development Mode Persistence

When `isDevMode` is active, `LocalPresence` persists its in-memory state across process restarts using the `DevMode` utility functions. On construction, it checks `hasDevModeCache()` and, if a cache exists, calls `getDevModeCache()` to restore `data`, `hash`, and `keys`:

[packages/core/src/presence/LocalPresence.ts:20-33]()

On shutdown, it calls `writeDevModeCache()` to write the current state back to disk:

[packages/core/src/presence/LocalPresence.ts:321-329]()

This enables room state and presence data to survive hot-reloads during development.

**Sources:** [packages/core/src/presence/LocalPresence.ts:1-331]()

---

## RedisPresence Implementation

`RedisPresence` provides a distributed implementation backed by Redis, enabling communication between processes across multiple machines.

### Architecture

```mermaid
graph TB
    subgraph "Process A"
        PresenceA["RedisPresence"]
        SubA["sub: Redis client<br/>(subscription)"]
        PubA["pub: Redis client<br/>(publishing)"]
        SubscriptionsA["subscriptions: EventEmitter<br/>(local callbacks)"]
        
        PresenceA --> SubA
        PresenceA --> PubA
        PresenceA --> SubscriptionsA
    end
    
    subgraph "Process B"
        PresenceB["RedisPresence"]
        SubB["sub: Redis client"]
        PubB["pub: Redis client"]
        SubscriptionsB["subscriptions: EventEmitter"]
        
        PresenceB --> SubB
        PresenceB --> PubB
        PresenceB --> SubscriptionsB
    end
    
    Redis[("Redis Server<br/>Pub/Sub + Data")]
    
    SubA -.->|"SUBSCRIBE"| Redis
    PubA -.->|"PUBLISH, SET, HSET, etc."| Redis
    Redis -.->|"messages"| SubA
    
    SubB -.->|"SUBSCRIBE"| Redis
    PubB -.->|"PUBLISH, SET, HSET, etc."| Redis
    Redis -.->|"messages"| SubB
```

### Implementation Details

The implementation at [packages/presence/redis-presence/src/index.ts:7-212]() maintains two Redis client connections:

- `sub` — Dedicated subscription client (receives pub/sub messages via `SUBSCRIBE`)
- `pub` — Publishing/command client (sends `PUBLISH`, `SET`, `HSET`, and all other Redis commands)

The constructor accepts either single-node options (`RedisOptions`, connection string, or port number) or a `ClusterNode[]` array for Redis Cluster deployments. When an array is passed, both `sub` and `pub` are created as `Cluster` instances:

[packages/presence/redis-presence/src/index.ts:13-25]()

**Pub/Sub Message Flow:**

When `subscribe(topic, callback)` is called [packages/presence/redis-presence/src/index.ts:27-37]():
1. The callback is registered on the local `subscriptions` EventEmitter.
2. The `sub` client issues a Redis `SUBSCRIBE` command.
3. On the first subscription, a `message` listener is attached to `sub` that routes incoming messages to `handleSubscription`.
4. `handleSubscription` parses the JSON payload and emits it on the local EventEmitter, triggering all registered callbacks.

[packages/presence/redis-presence/src/index.ts:208-210]()

On `shutdown()`, both `sub` and `pub` connections are closed with `quit()`:

[packages/presence/redis-presence/src/index.ts:199-202]()

**Sources:** [packages/presence/redis-presence/src/index.ts:1-213]()

---

## The Driver Interface

The `Driver` interface (in `@colyseus/core`) defines methods for storing and querying room metadata. It enables the `MatchMaker` to discover available rooms across all processes.

### Core Operations

Drivers must implement:

**Room Metadata Management:**
- `createInstance(room)` — Store new room metadata
- `find(conditions)` — Query rooms by filter criteria
- `findOne(roomId)` — Retrieve single room by ID
- `setup()` — Initialize driver (create indexes, etc.)
- `shutdown()` — Cleanup on server shutdown

**Room Discovery:**
The `find()` method accepts filtering conditions that match room properties:
- `roomName` — Filter by room type
- `locked` — Filter by lock status
- `private` — Filter by privacy
- Custom metadata fields defined by `filterBy()` decorators (see page [4.1]())

**Sources:** `@colyseus/core` package driver definitions

---

## Driver Implementations

### LocalDriver

`LocalDriver` stores room metadata in an in-memory Map. It is suitable for single-process deployments.

**Characteristics:**
- In-memory storage
- Fast queries (no network latency)
- Data lost on process restart
- Cannot share data between processes

### RedisDriver

`RedisDriver` stores room metadata in Redis hashes, enabling cross-process queries.

**Package:** [packages/drivers/redis-driver/package.json:1-42]()

**Key Features:**
- Room metadata stored as Redis hashes
- Supports complex queries through Redis set operations
- Atomic operations for concurrent access
- Metadata survives process restarts

### MongooseDriver

`MongooseDriver` stores room metadata in MongoDB via Mongoose ODM.

**Key Features:**
- Persistent storage in MongoDB
- Rich query capabilities through Mongoose
- Suitable for long-term analytics
- Higher latency than Redis

### DrizzleDriver

`DrizzleDriver` (in `@colyseus/drizzle-driver`) stores room metadata using the Drizzle ORM, compatible with PostgreSQL and other SQL databases.

**Sources:** `@colyseus/redis-driver`, `@colyseus/mongoose-driver`, `@colyseus/drizzle-driver` packages

---

## Inter-Process Communication

Processes communicate through Presence pub/sub channels. The MatchMaker uses specific channel patterns for coordination.

### IPC Channel Patterns

```mermaid
graph TB
    subgraph "Process A"
        MatchMakerA["MatchMaker"]
        RoomA1["Room Instance A1"]
        RoomA2["Room Instance A2"]
    end
    
    subgraph "Process B"
        MatchMakerB["MatchMaker"]
        RoomB1["Room Instance B1"]
        RoomB2["Room Instance B2"]
    end
    
    subgraph "Redis Presence Channels"
        ProcessChannel["$PROCESS_ID<br/>(process-specific)"]
        RoomChannel["$ROOM_ID<br/>(room-specific)"]
        BroadcastChannel["*<br/>(wildcard patterns)"]
    end
    
    MatchMakerA -.->|"subscribe"| ProcessChannel
    MatchMakerB -.->|"subscribe"| ProcessChannel
    
    RoomA1 -.->|"publish events"| RoomChannel
    RoomB1 -.->|"subscribe"| RoomChannel
    
    MatchMakerA -.->|"remoteRoomCall"| RoomChannel
    RoomB2 -.->|"handles call"| RoomChannel
```

**Common Channel Patterns:**

| Channel | Purpose | Subscribers |
|---------|---------|-------------|
| `$processId` | Direct process-to-process messages | Specific MatchMaker instance |
| `$roomId` | Room-specific events | Room instances and MatchMakers |
| Room lifecycle events | `create`, `join`, `leave`, `dispose` | All MatchMakers (for stats) |
| `remoteRoomCall` | Cross-process method invocation | Target room's process |

### Remote Room Calls

The MatchMaker provides `remoteRoomCall()` for invoking methods on rooms in other processes:

**Flow:**
1. Client requests action on room in Process A
2. Process A's MatchMaker publishes to room's IPC channel
3. Process B (hosting the room) receives message
4. Process B invokes method on room instance
5. Result is published back to Process A
6. Process A returns result to client

This mechanism enables centralized APIs to interact with distributed rooms.

**Sources:** Architecture inferred from [packages/core/src/presence/Presence.ts:1-225]() and high-level diagrams

---

## Process Discovery and Health Monitoring

In distributed deployments, processes must discover each other and monitor health to coordinate effectively.

### Process Registration

When a Colyseus server starts with `RedisPresence`:

1. **Process ID Assignment**: Each process generates or receives a unique identifier
2. **Process Advertisement**: Process metadata is stored in Presence (typically as a set member)
3. **Heartbeat**: Process periodically updates a key with expiration (e.g., `setex`)
4. **Channel Subscription**: Process subscribes to its dedicated channel for direct messages

### Health Checks

```mermaid
sequenceDiagram
    participant ProcessA as "Process A"
    participant Presence as "Redis Presence"
    participant ProcessB as "Process B"
    
    Note over ProcessA,ProcessB: Process Registration
    ProcessA->>Presence: sadd("processes", processIdA)
    ProcessA->>Presence: setex("process:A:heartbeat", "alive", 30)
    ProcessB->>Presence: sadd("processes", processIdB)
    ProcessB->>Presence: setex("process:B:heartbeat", "alive", 30)
    
    Note over ProcessA,ProcessB: Periodic Heartbeats
    loop Every 10 seconds
        ProcessA->>Presence: setex("process:A:heartbeat", "alive", 30)
        ProcessB->>Presence: setex("process:B:heartbeat", "alive", 30)
    end
    
    Note over ProcessA,ProcessB: Health Monitoring
    ProcessA->>Presence: smembers("processes")
    Presence-->>ProcessA: [processIdA, processIdB, ...]
    
    loop For each process
        ProcessA->>Presence: exists("process:B:heartbeat")
        Presence-->>ProcessA: true/false
    end
    
    Note over ProcessA,ProcessB: Dead Process Cleanup
    ProcessA->>Presence: exists("process:C:heartbeat")
    Presence-->>ProcessA: false
    ProcessA->>Presence: srem("processes", "processIdC")
```

### Room Distribution

The MatchMaker's `selectProcessIdToCreateRoom()` method determines which process should host a new room. Strategies include:

- **Random**: Distribute evenly across processes
- **Round-robin**: Cycle through available processes
- **Load-based**: Select process with lowest CCU or room count
- **Custom**: User-defined logic based on process metadata

Process metadata (CCU, room count, CPU usage) is stored in Presence hashes and updated periodically for informed decisions.

**Sources:** Architecture inferred from [packages/core/src/presence/Presence.ts:1-225]() and system diagrams

---

## Cross-Process Matchmaking

The MatchMaker queries the Driver to find available rooms across all processes, enabling seamless matchmaking regardless of room location.

### Matchmaking Flow

```mermaid
sequenceDiagram
    participant Client
    participant MatchMaker as "MatchMaker (Process A)"
    participant Driver as "Redis Driver"
    participant Presence as "Redis Presence"
    participant Room as "Room (Process B)"
    
    Client->>MatchMaker: joinOrCreate("game_room", {mode: "deathmatch"})
    
    Note over MatchMaker,Driver: Query across all processes
    MatchMaker->>Driver: findOneRoomAvailable({<br/>  roomName: "game_room",<br/>  locked: false,<br/>  metadata.mode: "deathmatch"<br/>})
    
    alt Room found in another process
        Driver-->>MatchMaker: {roomId, processId: "B", ...}
        
        MatchMaker->>Presence: publish("process:B", {<br/>  method: "reserveSeat",<br/>  roomId: roomId,<br/>  sessionId: sessionId<br/>})
        
        Presence->>Room: (message delivered)
        Room->>Room: _reserveSeat(sessionId, options)
        
        Room->>Presence: publish("process:A", {<br/>  reservation: {...}<br/>})
        
        Presence->>MatchMaker: (message delivered)
        MatchMaker-->>Client: {roomId, sessionId, processId: "B"}
        
        Client->>Room: WebSocket connect to Process B
        
    else No room available
        Note over MatchMaker: Create new room
        MatchMaker->>MatchMaker: selectProcessIdToCreateRoom()
        MatchMaker->>Driver: createInstance(roomData)
        MatchMaker->>Presence: publish("process:X", {<br/>  method: "createRoom",<br/>  roomName: "game_room"<br/>})
    end
```

**Key Steps:**

1. **Query Phase**: MatchMaker queries Driver with filter criteria
2. **Room Discovery**: Driver returns room metadata including `processId`
3. **Cross-Process Reservation**: If room is remote, MatchMaker sends IPC message via Presence
4. **Seat Reservation**: Target process reserves seat and responds with reservation details
5. **Client Routing**: Client receives connection details pointing to correct process/server
6. **WebSocket Connection**: Client connects directly to process hosting the room

### Filtering and Metadata

Rooms expose metadata through the `filterBy()` decorator:

```typescript
class GameRoom extends Room {
  @filterBy("mode")
  mode: string;
  
  @filterBy("ranked")
  ranked: boolean;
}
```

The Driver indexes these fields, enabling efficient queries:
```typescript
driver.find({
  roomName: "game_room",
  "metadata.mode": "deathmatch",
  "metadata.ranked": true,
  locked: false
})
```

**Sources:** Architecture inferred from system diagrams and [packages/core/src/presence/Presence.ts:1-225]()

---

## Automatic Configuration via @colyseus/tools

`@colyseus/tools` can automatically configure `RedisPresence` and `RedisDriver` based on the runtime environment, removing the need for manual setup in most deployments.

### getColyseusCloudConfig

The internal `getColyseusCloudConfig()` function at [packages/tools/src/index.ts:226-264]() is invoked when `COLYSEUS_CLOUD` is set and determines whether Redis is needed:

```typescript
const useRedisConfig = (os.cpus().length > 1) || (process.env.REDIS_URI !== undefined);
```

If the condition is true and no `driver` or `presence` has been manually provided, `RedisDriver` and `RedisPresence` are instantiated using `process.env.REDIS_URI` and injected into `ServerOptions` automatically.

The `publicAddress` is also derived here from the `SUBDOMAIN`, `SERVER_NAME`, and port environment variables, allowing each process to advertise its own address to the MatchMaker.

### NODE_APP_INSTANCE Port Offset

When running multiple processes with PM2, each process receives a unique `NODE_APP_INSTANCE` value. The `listen()` function at [packages/tools/src/index.ts:97-164]() adds this value to the base port:

```typescript
const processNumber = Number(process.env.NODE_APP_INSTANCE || "0");
port += processNumber;
```

This ensures each process listens on a distinct port (e.g., 2567, 2568, 2569, ...) while sharing the same Redis-backed Presence and Driver.

**Sources:** [packages/tools/src/index.ts:97-264]()

---

## Package Dependencies

The distributed architecture is provided through these packages:

| Package | Redis Client | Role |
|---------|-------------|------|
| `@colyseus/redis-presence` | `ioredis` | Pub/Sub + shared state |
| `@colyseus/redis-driver` | `ioredis` | Room metadata storage |
| `@colyseus/mongoose-driver` | `mongoose` | Room metadata in MongoDB |
| `@colyseus/drizzle-driver` | Drizzle ORM | Room metadata in SQL |

**`@colyseus/redis-presence`** implements the full `Presence` interface against Redis. It uses `ioredis` and supports both standalone and Cluster configurations. See [packages/presence/redis-presence/src/index.ts:1-213]() for the full implementation.

**`@colyseus/redis-driver`** implements the `Driver` interface using Redis hashes for room metadata and Redis sets for indexed queries, enabling atomic cross-process operations.

**`@colyseus/mongoose-driver`** provides persistent room metadata storage in MongoDB, suitable when query richness or data durability beyond Redis is required.

**Sources:** [packages/presence/redis-presence/src/index.ts:1-213](), `@colyseus/redis-driver`, `@colyseus/mongoose-driver`, `@colyseus/drizzle-driver`

---

## Configuration Example

Manual distributed deployment configuration (passing options directly to `Server`):

```typescript
import { Server } from '@colyseus/core';
import { RedisPresence } from '@colyseus/redis-presence';
import { RedisDriver } from '@colyseus/redis-driver';

const gameServer = new Server({
  presence: new RedisPresence({
    host: 'redis.example.com',
    port: 6379,
    password: 'secret',
  }),
  driver: new RedisDriver({
    host: 'redis.example.com',
    port: 6379,
    password: 'secret',
  }),
});
```

For Redis Cluster, pass an array of `ClusterNode` objects:

```typescript
new RedisPresence([
  { host: 'redis-1.example.com', port: 6379 },
  { host: 'redis-2.example.com', port: 6379 },
  { host: 'redis-3.example.com', port: 6379 },
]);
```

When using `@colyseus/tools` with `REDIS_URI` set as an environment variable and more than one CPU available, `RedisPresence` and `RedisDriver` are configured automatically — no code changes required. See [packages/tools/src/index.ts:226-264]() for the automatic configuration logic.

**Sources:** [packages/presence/redis-presence/src/index.ts:13-25](), [packages/tools/src/index.ts:226-264]()

---

## Summary

The distributed architecture in Colyseus is built on two abstractions:

1. **Presence** - Enables pub/sub messaging and shared state across processes
2. **Driver** - Enables room metadata storage and cross-process queries

Together, these components allow the MatchMaker to coordinate matchmaking across multiple processes and machines, while maintaining the simple single-process development experience. The Redis-backed implementations provide production-grade distribution with minimal configuration changes.

For operational deployment guides using these components with PM2, NGINX, and monitoring, see [Deployment and Operations](#8).

---

# Page: Presence System

# Presence System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/test/Presence.test.ts
- packages/core/src/presence/LocalPresence.ts
- packages/core/src/presence/Presence.ts
- packages/drivers/mongoose-driver/package.json
- packages/drivers/redis-driver/package.json
- packages/presence/redis-presence/package.json
- packages/presence/redis-presence/src/index.ts
- packages/serializer/fossil-delta-serializer/package.json
- packages/transport/tcp-transport/package.json

</details>



The Presence system is a foundational component of Colyseus that enables inter-process communication and distributed state management. It provides a unified interface for publish/subscribe messaging, key-value storage, and various data structure operations required for coordinating multiple server processes in distributed deployments.

This document details the Presence interface, its implementations (`LocalPresence` and `RedisPresence`), and how it integrates with the core Colyseus architecture. For information about the Driver system (room metadata persistence), see page 6.2. For multi-process deployment patterns, see page 6.3.

## Purpose and Architecture

```mermaid
graph TB
    subgraph "Process A"
        ServerA["Server A"]
        RoomsA["Room Instances"]
        MatchMakerA["MatchMaker"]
    end
    
    subgraph "Process B"
        ServerB["Server B"]
        RoomsB["Room Instances"]
        MatchMakerB["MatchMaker"]
    end
    
    subgraph "Presence Layer"
        PresenceImpl["Presence Implementation<br/>(LocalPresence or RedisPresence)"]
        PubSub["Pub/Sub Channels<br/>(IPC, room events)"]
        SharedState["Shared State<br/>(keys, sets, hashes, lists)"]
    end
    
    ServerA --> PresenceImpl
    ServerB --> PresenceImpl
    RoomsA --> PubSub
    RoomsB --> PubSub
    MatchMakerA --> SharedState
    MatchMakerB --> SharedState
```

Sources:
- [packages/core/src/presence/Presence.ts:1-11]()

The Presence system serves three primary roles:

1. **Inter-Process Communication (IPC)**: Enables publish/subscribe messaging between server processes for broadcasting room events, process discovery, and coordinated operations.

2. **Shared State Storage**: Provides Redis-compatible data structure operations (keys, sets, hashes, lists, counters) for storing matchmaking data, room availability, and process health information.

3. **Process Coordination**: Facilitates distributed process discovery, health checks, and cross-process room method invocation.

## Presence Interface

The `Presence` interface defines a Redis-compatible API for data operations and messaging. It provides methods across several functional categories, enabling flexible distributed state management.

### Interface Definition

```mermaid
classDiagram
    class Presence {
        <<interface>>
        +subscribe(topic, callback) Promise~Presence~
        +unsubscribe(topic, callback?) Presence
        +publish(topic, data) Presence
        +channels(pattern?) Promise~string[]~
        
        +exists(key) Promise~boolean~
        +set(key, value) void
        +setex(key, value, seconds) void
        +expire(key, seconds) void
        +get(key) string
        +del(key) void
        
        +sadd(key, value) void
        +smembers(key) Promise~string[]~
        +sismember(key, field) Promise~number~
        +srem(key, value) void
        +scard(key) number
        +sinter(...keys) Promise~string[]~
        
        +hset(key, field, value) Promise~boolean~
        +hincrby(key, field, value) Promise~number~
        +hincrbyex(key, field, value, expireInSeconds) Promise~number~
        +hget(key, field) Promise~string|null~
        +hgetall(key) Promise~object~
        +hdel(key, field) Promise~boolean~
        +hlen(key) Promise~number~
        
        +incr(key) Promise~number~
        +decr(key) Promise~number~
        
        +llen(key) Promise~number~
        +rpush(key, ...values) Promise~number~
        +lpush(key, ...values) Promise~number~
        +rpop(key) Promise~string|null~
        +lpop(key) Promise~string|null~
        +brpop(...args) Promise~[string,string]|null~
        
        +setMaxListeners(number) void
        +shutdown() void
    }
```

Sources:
- [packages/core/src/presence/Presence.ts:12-225]()

### Method Categories

The Presence interface methods are organized into functional categories:

| Category | Methods | Use Cases in Colyseus |
|----------|---------|----------------------|
| **Pub/Sub** | `subscribe`, `unsubscribe`, `publish`, `channels` | IPC messages, room event broadcasting, process notifications |
| **Key-Value** | `exists`, `set`, `setex`, `expire`, `get`, `del` | Process registration, seat reservations, temporary tokens |
| **Sets** | `sadd`, `smembers`, `sismember`, `srem`, `scard`, `sinter` | Available room tracking, process ID lists, tag-based filtering |
| **Hashes** | `hset`, `hincrby`, `hincrbyex`, `hget`, `hgetall`, `hdel`, `hlen` | Room metadata, statistics aggregation, process health data |
| **Counters** | `incr`, `decr` | CCU tracking, room instance counting, atomic ID generation |
| **Lists** | `llen`, `rpush`, `lpush`, `rpop`, `lpop`, `brpop` | Message queues, task distribution, remote room call queues |
| **Lifecycle** | `setMaxListeners`, `shutdown` | Resource management, graceful shutdown |

Sources:
- [packages/core/src/presence/Presence.ts:13-224]()

## LocalPresence Implementation

`LocalPresence` provides an in-memory implementation of the Presence interface suitable for single-process deployments and development environments.

### Storage Architecture

```mermaid
graph TB
    subgraph "LocalPresence Class"
        EventEmitter["subscriptions: EventEmitter"]
        DataStructures["In-Memory Storage"]
        Timeouts["timeouts: {[name: string]: NodeJS.Timeout}"]
    end
    
    subgraph "Data Structures"
        Keys["keys: {[name: string]: string | number}<br/>Simple key-value pairs"]
        Data["data: {[roomName: string]: string[]}<br/>Sets and lists"]
        Hash["hash: {[roomName: string]: {[key: string]: string}}<br/>Hash tables"]
    end
    
    EventEmitter -->|"Pub/Sub operations"| PubSubMethods["subscribe()<br/>unsubscribe()<br/>publish()<br/>channels()"]
    Keys -->|"Key-value operations"| KVMethods["set()<br/>get()<br/>del()<br/>setex()<br/>expire()"]
    Data -->|"Set/List operations"| SetMethods["sadd()<br/>smembers()<br/>srem()<br/>rpush()<br/>lpop()"]
    Hash -->|"Hash operations"| HashMethods["hset()<br/>hget()<br/>hincrby()<br/>hgetall()"]
    
    DataStructures --> DataStructures
```

Sources:
- [packages/core/src/presence/LocalPresence.ts:14-38]()

### Key Implementation Details

**Pub/Sub with EventEmitter**: The `subscriptions` property is a Node.js `EventEmitter` that handles all publish/subscribe operations. Topics are event names, and callbacks are event listeners.

```typescript
// Internal structure
subscriptions: EventEmitter
```

**Storage Objects**: Three plain JavaScript objects store different data types:
- `keys`: Stores simple key-value pairs (strings or numbers)
- `data`: Stores arrays for sets and lists
- `hash`: Stores nested objects for hash tables

**Timeout Management**: The `timeouts` object tracks active timers for key expiration, implemented via `setTimeout()`.

Sources:
- [packages/core/src/presence/LocalPresence.ts:15-22]()

### Development Mode Persistence

When running in development mode (`isDevMode` is `true`), `LocalPresence` persists state to `.devmode.json` for hot-reloading support.

```mermaid
sequenceDiagram
    participant Constructor
    participant FileSystem
    participant LocalPresence
    participant Shutdown
    
    Constructor->>FileSystem: Check if .devmode.json exists
    alt File exists
        FileSystem-->>Constructor: File contents
        Constructor->>LocalPresence: Restore data, hash, keys
    end
    
    Note over LocalPresence: Server running...<br/>State changes in memory
    
    Shutdown->>LocalPresence: shutdown() called
    LocalPresence->>FileSystem: Write state to .devmode.json
```

The persistence file path is defined as:
```typescript
const DEVMODE_CACHE_FILE_PATH = path.resolve(".devmode.json");
```

Sources:
- [packages/core/src/presence/LocalPresence.ts:8-38]()
- [packages/core/src/presence/LocalPresence.ts:326-335]()

### Blocking Operations

`LocalPresence` implements blocking list operations (like `brpop`) using polling with timeouts:

```typescript
// brpop implementation uses 8 retries per second
const maxRetries = timeoutInSeconds * 8;
```

This simulates Redis's blocking behavior by checking for available items at intervals, up to the specified timeout.

Sources:
- [packages/core/src/presence/LocalPresence.ts:279-320]()

## RedisPresence Implementation

`RedisPresence` uses Redis as a backend for distributed presence operations, enabling multi-process and multi-server deployments.

### Redis Connection Architecture

```mermaid
graph TB
    subgraph "RedisPresence Instance"
        SubConnection["sub: Redis | Cluster<br/>(Subscribe connection)"]
        PubConnection["pub: Redis | Cluster<br/>(Publish/Command connection)"]
        Subscriptions["subscriptions: EventEmitter<br/>(Local event routing)"]
    end
    
    subgraph "Redis Server"
        PubSubChannels["Pub/Sub Channels"]
        DataStore["Data Store<br/>(keys, sets, hashes, lists)"]
    end
    
    SubConnection -->|"SUBSCRIBE<br/>UNSUBSCRIBE"| PubSubChannels
    PubConnection -->|"PUBLISH"| PubSubChannels
    PubConnection -->|"SET, HSET, SADD, etc."| DataStore
    
    PubSubChannels -->|"message event"| SubConnection
    SubConnection -->|"handleSubscription()"| Subscriptions
```

Sources:
- [packages/presence/redis-presence/src/index.ts:7-25]()

### Dual Connection Pattern

`RedisPresence` maintains two separate Redis connections:

1. **Subscribe Connection (`sub`)**: Dedicated to receiving pub/sub messages. Redis requires a separate connection for subscribe operations to avoid blocking.

2. **Publish Connection (`pub`)**: Handles all data operations (`SET`, `HSET`, `SADD`, etc.) and message publishing.

Both connections support Redis Cluster mode for high availability:

```typescript
constructor(options?: RedisOptions | ClusterNode[], clusterOptions?: ClusterOptions) {
    if (Array.isArray(options)) {
        // Redis Cluster mode
        this.sub = new Cluster(options, clusterOptions);
        this.pub = new Cluster(options, clusterOptions);
    } else {
        // Single Redis instance
        this.sub = new Redis(options as RedisOptions);
        this.pub = new Redis(options as RedisOptions);
    }
}
```

Sources:
- [packages/presence/redis-presence/src/index.ts:13-25]()

### Message Routing

When a message is received on a subscribed channel, it flows through the routing system:

```mermaid
sequenceDiagram
    participant RedisServer
    participant SubConnection
    participant Handler as handleSubscription
    participant LocalEmitter as subscriptions
    participant Callback
    
    RedisServer->>SubConnection: message event (channel, data)
    SubConnection->>Handler: handleSubscription(channel, message)
    Handler->>Handler: JSON.parse(message)
    Handler->>LocalEmitter: emit(channel, parsedData)
    LocalEmitter->>Callback: callback(parsedData)
```

The `handleSubscription` method parses JSON-encoded messages and re-emits them through the local `EventEmitter`:

```typescript
protected handleSubscription = (channel, message) => {
    this.subscriptions.emit(channel, JSON.parse(message));
}
```

Sources:
- [packages/presence/redis-presence/src/index.ts:208-210]()

### Subscription Management

`RedisPresence` tracks subscription counts to manage Redis subscriptions efficiently:

```typescript
async subscribe(topic: string, callback: Callback) {
    this.subscriptions.addListener(topic, callback);
    
    if (this.sub.listeners('message').length === 0) {
        this.sub.on('message', this.handleSubscription);
    }
    
    await this.sub.subscribe(topic);
    return this;
}
```

When unsubscribing, it only removes the Redis subscription when no local listeners remain:

```typescript
async unsubscribe(topic: string, callback?: Callback) {
    if (callback) {
        this.subscriptions.removeListener(topic, callback);
    } else {
        this.subscriptions.removeAllListeners(topic);
    }
    
    if (this.subscriptions.listenerCount(topic) === 0) {
        await this.sub.unsubscribe(topic);
    }
    
    return this;
}
```

Sources:
- [packages/presence/redis-presence/src/index.ts:27-52]()

### Redis Command Mapping

`RedisPresence` directly maps most methods to their Redis equivalents using the `ioredis` library:

| Presence Method | Redis Command | Implementation |
|----------------|---------------|----------------|
| `set(key, value)` | `SET` | `this.pub.set(key, value, resolve)` |
| `setex(key, value, sec)` | `SETEX` | `this.pub.setex(key, seconds, value, resolve)` |
| `sadd(key, value)` | `SADD` | `this.pub.sadd(key, value, resolve)` |
| `hset(key, field, val)` | `HSET` | `this.pub.hset(key, field, value)` |
| `hincrby(key, field, val)` | `HINCRBY` | `this.pub.hincrby(key, field, value, callback)` |
| `hincrbyex(...)` | `HINCRBY` + `EXPIRE` | Uses `multi()` for atomic execution |

Sources:
- [packages/presence/redis-presence/src/index.ts:70-173]()

### Implementation Comparison

| Feature | LocalPresence | RedisPresence |
|---------|---------------|---------------|
| **Storage** | In-memory (Node.js process) | Redis server |
| **Persistence** | Optional (`.devmode.json` in dev mode) | Redis persistence (RDB/AOF) |
| **Multi-Process** | No | Yes |
| **Pub/Sub Scope** | Single process only | Cross-process/machine |
| **Blocking Operations** | Simulated with polling | Native Redis blocking |
| **Setup** | None (default) | Requires Redis server |
| **Performance** | O(1) memory access | Network I/O latency |
| **Scalability** | Single process | Horizontal with Redis Cluster |
| **Use Case** | Development, small deployments | Production, distributed systems |

Sources:
- [packages/core/src/presence/LocalPresence.ts:14-337]()
- [packages/presence/redis-presence/src/index.ts:7-212]()

## Publish/Subscribe Pattern

The Presence system's pub/sub functionality enables real-time inter-process communication and event broadcasting.

### Subscription Flow

```mermaid
sequenceDiagram
    participant ProcessA
    participant Presence
    participant ProcessB
    
    ProcessA->>Presence: subscribe("room:events", callback)
    Note over Presence: Register callback for topic
    
    ProcessB->>Presence: publish("room:events", {event: "join", roomId: "abc"})
    Note over Presence: Broadcast message
    
    Presence->>ProcessA: callback({event: "join", roomId: "abc"})
    Note over ProcessA: Handle event
```

Sources:
- [packages/core/src/presence/Presence.ts:13-41]()

### Channel Patterns

The `channels()` method lists active subscription topics, optionally filtered by glob pattern:

```typescript
channels(pattern?: string): Promise<string[]>
```

In `LocalPresence`, patterns are converted to regular expressions:
- `*` matches any sequence of characters
- `?` matches a single character
- `.` and `$` are escaped as literals

Example patterns:
- `"room:*"` matches `"room:abc"`, `"room:xyz"`, etc.
- `"process:?"` matches `"process:1"`, `"process:2"`, etc.

Sources:
- [packages/core/src/presence/LocalPresence.ts:61-79]()
- [packages/presence/redis-presence/src/index.ts:62-64]()

### Use Cases in Colyseus

| Topic Pattern | Purpose | Subscribers |
|--------------|---------|-------------|
| `$p{processId}` | Process-specific IPC | MatchMaker in target process |
| `$r{roomId}` | Room-specific events | Rooms listening for remote calls |
| `$s:stats` | Statistics updates | Stats collection services |
| Custom topics | Application-specific events | Game logic, external services |

Sources:
- [packages/core/src/presence/Presence.ts:13-41]()

## Distributed State Management

The Presence system provides distributed state management primitives used throughout Colyseus for coordination across processes.

### Process Discovery and Health

Processes register themselves using key-value operations with expiration:

```mermaid
sequenceDiagram
    participant Process
    participant Presence
    participant HealthCheck
    
    Process->>Presence: setex(`process:{processId}`, processInfo, 30)
    Note over Presence: Register with 30s TTL
    
    loop Every 15 seconds
        Process->>Presence: setex(`process:{processId}`, processInfo, 30)
        Note over Process: Renew registration
    end
    
    HealthCheck->>Presence: smembers("processes")
    Presence-->>HealthCheck: List of active processes
    
    Note over HealthCheck: Process hasn't renewed<br/>for 30+ seconds
    HealthCheck->>Presence: srem("processes", deadProcessId)
```

Sources:
- [packages/core/src/presence/Presence.ts:49-87]()

### Room Availability Tracking

Sets are used to track available rooms by name:

```typescript
// Add room to availability set
presence.sadd("available:game", roomId);

// Find available rooms
const availableRooms = await presence.smembers("available:game");

// Remove room when full/locked
presence.srem("available:game", roomId);
```

The `sinter` method enables filtering rooms by multiple criteria:

```typescript
// Find rooms matching multiple tags
const matchingRooms = await presence.sinter(
    "available:game",
    "tag:casual",
    "region:us-west"
);
```

Sources:
- [packages/core/src/presence/Presence.ts:89-137]()

### Statistics Aggregation

Hash operations track aggregated statistics across processes:

```typescript
// Increment CCU for a region
await presence.hincrby("stats:ccu", "us-west", 1);

// Get all region CCU counts
const ccuByRegion = await presence.hgetall("stats:ccu");
```

The `hincrbyex` method combines increment with expiration for time-windowed statistics:

```typescript
// Increment hourly active users (expires in 1 hour)
await presence.hincrbyex(
    "stats:hourly_active",
    currentHour.toString(),
    1,
    3600
);
```

Sources:
- [packages/core/src/presence/Presence.ts:139-176]()

### Remote Room Call Queue

Lists implement message queues for remote room method invocation:

```mermaid
sequenceDiagram
    participant ProcessA as Process A (Caller)
    participant Presence
    participant ProcessB as Process B (Room Host)
    participant Room
    
    ProcessA->>Presence: rpush("$r:{roomId}:calls", methodCall)
    Note over Presence: Add to call queue
    
    ProcessB->>Presence: brpop("$r:{roomId}:calls", 5)
    Note over Presence: Blocking pop with 5s timeout
    
    Presence-->>ProcessB: [queueKey, methodCall]
    ProcessB->>Room: Invoke method with args
    Room-->>ProcessB: Return value
    
    ProcessB->>Presence: publish("$r:{roomId}:response", result)
    Presence->>ProcessA: Message received
```

The `brpop` method blocks until a message is available or timeout expires, providing efficient queue processing without polling.

Sources:
- [packages/core/src/presence/Presence.ts:192-220]()

## Integration with Core Systems

The Presence system integrates with multiple core components to enable distributed operations.

### MatchMaker Integration

The MatchMaker uses Presence for process coordination and room availability tracking:

```mermaid
sequenceDiagram
    participant Client
    participant MatchMaker
    participant Presence
    participant TargetProcess
    
    Client->>MatchMaker: joinOrCreate("game")
    
    MatchMaker->>Presence: smembers("available:game")
    Presence-->>MatchMaker: [roomId1, roomId2, ...]
    
    alt Suitable room exists locally
        MatchMaker->>MatchMaker: Reserve seat
    else Room in another process
        MatchMaker->>Presence: publish("$p{targetId}", {method: "reserveSeat"})
        Presence->>TargetProcess: IPC message
        TargetProcess-->>Presence: publish("$p{sourceId}:response", reservation)
        Presence-->>MatchMaker: Reservation received
    else No suitable room
        MatchMaker->>Presence: selectProcessIdToCreateRoom()
        Note over MatchMaker: Determine target process
        alt Create in current process
            MatchMaker->>MatchMaker: Create room locally
        else Create in another process
            MatchMaker->>Presence: publish("$p{targetId}", {method: "createRoom"})
        end
    end
```

Sources:
- [packages/core/src/presence/Presence.ts:13-41]()

### Room Integration

Rooms use Presence for event subscriptions and cross-process communication:

```mermaid
graph TB
    subgraph "Room Lifecycle"
        OnCreate["onCreate()"]
        Subscribe["presence.subscribe('$r{roomId}', handler)"]
        OnDispose["onDispose()"]
        Unsubscribe["presence.unsubscribe('$r{roomId}')"]
    end
    
    subgraph "Presence Operations"
        RoomEvents["Room Event Subscriptions"]
        RemoteCalls["Remote Method Calls"]
        StateSync["State Synchronization Triggers"]
    end
    
    OnCreate --> Subscribe
    Subscribe --> RoomEvents
    Subscribe --> RemoteCalls
    Subscribe --> StateSync
    
    OnDispose --> Unsubscribe
```

Rooms subscribe to their own topic for receiving remote method invocations from other processes.

Sources:
- [packages/core/src/presence/Presence.ts:13-41]()

### Server Initialization

The Server initializes Presence during startup and makes it available to all subsystems:

```typescript
// Server constructor
constructor(options: ServerOptions = {}) {
    this.presence = options.presence || new LocalPresence();
    this.driver = new LocalDriver(this.presence);
    this.matchMaker = new MatchMaker(this.presence, this.driver);
}
```

The Presence instance is passed to both the Driver and MatchMaker, creating a shared communication layer.

Sources:
- [packages/core/src/presence/Presence.ts:1-11]()

## Configuration

### Default Configuration (LocalPresence)

By default, Colyseus uses `LocalPresence` with no configuration required:

```typescript
import { Server } from "@colyseus/core";

// LocalPresence is used by default
const gameServer = new Server();
```

Sources:
- [packages/core/src/presence/LocalPresence.ts:14-24]()

### Redis Presence Configuration

For production deployments, configure `RedisPresence` with Redis connection options:

**Single Redis Instance:**
```typescript
import { Server } from "@colyseus/core";
import { RedisPresence } from "@colyseus/redis-presence";

const gameServer = new Server({
    presence: new RedisPresence({
        host: "redis.example.com",
        port: 6379,
        password: "your-redis-password",
        db: 0
    })
});
```

**Redis Cluster:**
```typescript
import { RedisPresence } from "@colyseus/redis-presence";

const gameServer = new Server({
    presence: new RedisPresence(
        [
            { host: "redis-node1.example.com", port: 6379 },
            { host: "redis-node2.example.com", port: 6379 },
            { host: "redis-node3.example.com", port: 6379 }
        ],
        {
            // Cluster options
            redisOptions: {
                password: "your-redis-password"
            }
        }
    )
});
```

**Connection String:**
```typescript
const gameServer = new Server({
    presence: new RedisPresence("redis://user:password@host:port/db")
});
```

Sources:
- [packages/presence/redis-presence/src/index.ts:13-25]()

### Redis Connection Options

The `RedisOptions` interface from the `ioredis` library provides extensive configuration:

| Option | Type | Description |
|--------|------|-------------|
| `host` | `string` | Redis server hostname |
| `port` | `number` | Redis server port (default: 6379) |
| `password` | `string` | Authentication password |
| `db` | `number` | Database index (0-15) |
| `connectionName` | `string` | Connection identifier for debugging |
| `connectTimeout` | `number` | Connection timeout in milliseconds |
| `keepAlive` | `number` | TCP keepalive interval |
| `retryStrategy` | `function` | Custom retry logic for failed connections |
| `enableReadyCheck` | `boolean` | Wait for Redis ready state |
| `maxRetriesPerRequest` | `number` | Max retries per command (default: 20) |

Sources:
- [packages/presence/redis-presence/src/index.ts:1-3]()

### Listener Limits

Both implementations support configuring the maximum number of event listeners to avoid memory leak warnings:

```typescript
// Increase listener limit for high-traffic applications
presence.setMaxListeners(1000);
```

By default, Node.js EventEmitters warn when more than 10 listeners are added to a single event. For applications with many subscriptions, increase this limit.

Sources:
- [packages/core/src/presence/LocalPresence.ts:322-324]()
- [packages/presence/redis-presence/src/index.ts:204-206]()

## Best Practices

1. **Development vs. Production**:
   - Use `LocalPresence` for development
   - Use `RedisPresence` for production or multi-server setups

2. **Driver Selection**:
   - Use `RedisDriver` for simpler deployments and high performance
   - Use `MongooseDriver` when you need advanced querying or already use MongoDB

3. **Scaling Considerations**:
   - When scaling to multiple servers, use `RedisPresence` to ensure proper communication
   - Configure Redis with appropriate persistence settings based on your requirements

4. **Performance Optimizations**:
   - Consider Redis Cluster for high-availability in production
   - Monitor Redis memory usage, especially with high CCU (Concurrent Connected Users)
   - Set appropriate timeout values for expiring keys

Sources:
- [packages/core/src/presence/Presence.ts:1-11]()
- [packages/presence/redis-presence/src/index.ts:7-208]()

## Summary

The Presence and Driver systems are foundational components of Colyseus that enable scalable, distributed multiplayer game server deployments. The Presence system facilitates inter-process communication and state tracking, while the Driver system manages room metadata persistence.

By choosing the appropriate implementations based on your deployment needs, you can effectively scale your Colyseus server from single-process development environments to distributed production deployments handling thousands of concurrent users.

---

# Page: Driver System

# Driver System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/test/Driver.test.ts
- bundles/colyseus/test/MatchMaker.test.ts
- bundles/colyseus/test/utils/index.ts
- packages/drivers/drizzle-driver/package.json
- packages/drivers/drizzle-driver/src/PostgresDriver.ts
- packages/drivers/drizzle-driver/src/utils.ts
- packages/drivers/mongoose-driver/package.json
- packages/drivers/redis-driver/package.json
- packages/presence/redis-presence/package.json
- packages/serializer/fossil-delta-serializer/package.json
- packages/transport/tcp-transport/package.json

</details>



The Driver System is the persistence layer that backs the MatchMaker. It stores and queries `IRoomCache` records — one per active room — so the MatchMaker can find, create, and destroy rooms across processes. The driver is passed directly to `matchMaker.setup()` at server startup.

This page covers the `MatchMakerDriver` interface, the `IRoomCache` data structure, and all concrete implementations. For how the MatchMaker *uses* the driver to assign clients to rooms, see [MatchMaker System](#4). For the complementary Presence system (pub/sub and key-value coordination), see [Presence System](#6.1).

---

## The `IRoomCache` Record

Every active room is represented as one `IRoomCache` object stored by the driver. The matchmaker reads and writes these records to decide where to route incoming clients.

| Field | Type | Description |
|---|---|---|
| `roomId` | `string` | Unique room identifier (nanoid, 9 chars) |
| `processId` | `string` | ID of the server process that owns the room |
| `name` | `string` | Room type name as registered with `defineRoomType()` |
| `clients` | `number` | Current reserved/connected client count |
| `maxClients` | `number` | Maximum allowed clients |
| `locked` | `boolean` | Whether the room rejects new joins |
| `private` | `boolean` | Whether the room is hidden from `joinOrCreate` / `join` |
| `unlisted` | `boolean` | Hidden from lobby listings but still joinable by ID |
| `metadata` | `object` | Arbitrary key-value data set by the room (for `filterBy` fields) |
| `publicAddress` | `string` | Optional public host override for the process |
| `createdAt` | `Date` | Timestamp of room creation |

The `initializeRoomCache()` helper (exported from `@colyseus/core`) constructs a new `IRoomCache` object with safe defaults. See its usage in [bundles/colyseus/test/Driver.test.ts:29-32]().

---

## The `MatchMakerDriver` Interface

All driver implementations satisfy the `MatchMakerDriver` interface exported from `@colyseus/core`.

**Interface diagram: MatchMakerDriver → concrete implementations**

```mermaid
classDiagram
    class MatchMakerDriver {
        <<interface>>
        +boot() Promise~void~
        +has(roomId) Promise~boolean~
        +query(conditions, sortOptions?) Promise~IRoomCache[]~
        +findOne(conditions, sortOptions?) Promise~IRoomCache~
        +persist(room, create?) Promise~boolean~
        +update(room, ops) Promise~boolean~
        +cleanup(processId) Promise~void~
        +remove(roomId) Promise~boolean~
        +shutdown() Promise~void~
        +clear() Promise~void~
    }
    class LocalDriver {
        +rooms: Map
    }
    class RedisDriver {
        +client: ioredis
    }
    class MongooseDriver {
        +model: mongoose.Model
    }
    class PostgresDriver {
        +db: PostgresJsDatabase
        +schema: pgTable
    }
    MatchMakerDriver <|.. LocalDriver
    MatchMakerDriver <|.. RedisDriver
    MatchMakerDriver <|.. MongooseDriver
    MatchMakerDriver <|.. PostgresDriver
```

Sources: [bundles/colyseus/test/Driver.test.ts:1-178](), [packages/drivers/drizzle-driver/src/PostgresDriver.ts:37-262]()

### Method Reference

| Method | Required | Description |
|---|---|---|
| `boot()` | Optional | Called once on startup. Used to create tables/indexes if needed. |
| `has(roomId)` | Required | Returns `true` if a room with that ID exists in the store. |
| `query(conditions, sortOptions?)` | Required | Returns all matching `IRoomCache` records. Empty conditions returns all rooms. |
| `findOne(conditions, sortOptions?)` | Required | Returns the first matching `IRoomCache`, or `undefined`. |
| `persist(room, create?)` | Required | Upserts a room cache. Pass `create = true` on initial insert. |
| `update(room, ops)` | Required | Applies `{ $set, $inc }` delta updates atomically (used for client count changes). |
| `cleanup(processId)` | Optional | Removes all rooms associated with a given `processId`. Called during health-check healing. |
| `remove(roomId)` | Required | Deletes a single room record by ID. |
| `shutdown()` | Required | Closes any open connections. |
| `clear()` | Required (tests) | Wipes all data. Primarily used in testing. |

---

## IRoomCache Lifecycle

**Diagram: IRoomCache state transitions mapped to driver methods**

```mermaid
sequenceDiagram
    participant MM as "matchMaker"
    participant D as "MatchMakerDriver"
    participant Store as "Backing Store"

    MM->>D: "persist(cache, true)"
    D->>Store: "INSERT room record"

    MM->>D: "query(conditions)"
    D->>Store: "SELECT WHERE ..."
    Store-->>D: "IRoomCache[]"
    D-->>MM: "IRoomCache[]"

    MM->>D: "update(room, {$set, $inc})"
    D->>Store: "UPDATE clients, locked, ..."

    MM->>D: "remove(roomId)"
    D->>Store: "DELETE WHERE roomId = ..."

    MM->>D: "cleanup(processId)"
    D->>Store: "DELETE WHERE processId = ..."
```

Sources: [bundles/colyseus/test/Driver.test.ts:29-126](), [packages/drivers/drizzle-driver/src/PostgresDriver.ts:102-238]()

---

## LocalDriver

**Package:** `@colyseus/core` (built-in, no extra install needed)

`LocalDriver` stores `IRoomCache` objects in an in-process `Map`. It is the default when no driver is specified and is suitable for single-process deployments.

- Zero external dependencies
- Data is lost on process restart
- Cannot coordinate room state across multiple server processes
- Used by default in `@colyseus/testing`

See [bundles/colyseus/test/utils/index.ts:36-41]() for how `LocalDriver` is selected as the default in test suites.

---

## RedisDriver

**Package:** `@colyseus/redis-driver`  
**NPM:** `@colyseus/redis-driver`  
**Peer dependency:** `ioredis ^5.3.2`

[packages/drivers/redis-driver/package.json:1-48]()

`RedisDriver` persists `IRoomCache` records in Redis. It enables horizontal scaling by allowing multiple Colyseus processes to share a single view of all active rooms. Typically paired with `RedisPresence`.

### Configuration

```ts
import { RedisDriver } from "@colyseus/redis-driver";

matchMaker.setup(undefined, new RedisDriver());
```

The driver connects to Redis using the `REDIS_URI` environment variable or a connection options object passed to the constructor.

### Behavior Notes

- `boot()` registers any required Redis data structures on startup.
- `query()` performs a Redis scan or hash lookup; results do not rely on insertion order (unlike `LocalDriver`).
- `cleanup(processId)` performs a batch delete of all keys associated with a given process.

---

## MongooseDriver

**Package:** `@colyseus/mongoose-driver`  
**NPM:** `@colyseus/mongoose-driver`  
**Peer dependency:** `mongoose ^8.4.4`

[packages/drivers/mongoose-driver/package.json:1-49]()

`MongooseDriver` persists `IRoomCache` as documents in a MongoDB collection via Mongoose. It is suitable for applications that already use MongoDB as their primary datastore.

- `boot()` connects to MongoDB and ensures the collection index.
- `cleanup(processId)` issues a `deleteMany` for the given process.
- `metadata` fields from `IRoomCache` are stored directly in the document, enabling queries on custom `filterBy` fields.

---

## PostgresDriver (Drizzle)

**Package:** `@colyseus/drizzle-driver`  
**NPM:** `@colyseus/drizzle-driver`  
**Dependencies:** `drizzle-orm ^0.38.4`, `postgres ^3.4.7`

[packages/drivers/drizzle-driver/package.json:1-55]()

`PostgresDriver` persists rooms in a PostgreSQL table called `roomcaches_v1`. It uses Drizzle ORM for type-safe queries.

### Table Schema

The default table is defined using the `roomcaches` Drizzle table object at [packages/drivers/drizzle-driver/src/PostgresDriver.ts:21-33]():

| Column | PG Type | Notes |
|---|---|---|
| `roomId` | `varchar(9)` | Primary key |
| `processId` | `varchar(9)` | |
| `name` | `varchar(64)` | NOT NULL |
| `clients` | `integer` | NOT NULL |
| `maxClients` | `integer` | NOT NULL |
| `locked` | `boolean` | |
| `private` | `boolean` | |
| `metadata` | `jsonb` | Custom `filterBy` fields are stored here |
| `publicAddress` | `varchar(255)` | |
| `createdAt` | `timestamp` | DEFAULT NOW() |
| `unlisted` | `boolean` | |

### Constructor Options

```ts
// Default: connects via DATABASE_URL env variable
new PostgresDriver()

// With an external Drizzle db instance
new PostgresDriver({ db: myDrizzleDb })

// With a custom schema/table name
new PostgresDriver({ schema: myCustomRoomcachesTable })
```

[packages/drivers/drizzle-driver/src/PostgresDriver.ts:42-58]()

### Atomic Client Count Updates

The `update()` method uses a SQL expression to compute the `locked` flag atomically when incrementing `clients`. This prevents a race condition where two concurrent seat reservations could both read an unlocked state and both write `locked = false`.

[packages/drivers/drizzle-driver/src/PostgresDriver.ts:190-213]()

The logic is:
```
locked = locked OR ((clients + increment) >= maxClients)
```

This is only applied for positive increments; decrements use the explicitly-provided `locked` value.

### Custom Filter Fields

Fields registered via `filterBy()` that are not top-level `IRoomCache` columns are stored inside the `metadata` JSONB column. The `buildWhereClause` helper generates `metadata->>'fieldName' = value` SQL for these cases.

[packages/drivers/drizzle-driver/src/utils.ts:46-63]()

Similarly, `buildOrderBy` handles JSONB field sorting with a numeric-aware `CASE` expression for `sortBy()` fields.

[packages/drivers/drizzle-driver/src/utils.ts:66-97]()

### `boot()` and `clear()`

`boot()` issues a `CREATE TABLE IF NOT EXISTS` and tolerates concurrent calls from multiple processes (handles error codes `42P07` and `42710`).

`clear()` drops and recreates the table entirely — intended for testing only.

[packages/drivers/drizzle-driver/src/PostgresDriver.ts:60-84](), [packages/drivers/drizzle-driver/src/PostgresDriver.ts:248-260]()

---

## Choosing a Driver

```mermaid
flowchart TD
    A["Single process?"]
    B["LocalDriver\n(built-in, no deps)"]
    C["Multi-process / horizontal scaling?"]
    D["Already using MongoDB?"]
    E["MongooseDriver\n(@colyseus/mongoose-driver)"]
    F["Already using PostgreSQL?"]
    G["PostgresDriver\n(@colyseus/drizzle-driver)"]
    H["RedisDriver\n(@colyseus/redis-driver)"]

    A -->|"Yes"| B
    A -->|"No"| C
    C -->|"Yes"| D
    D -->|"Yes"| E
    D -->|"No"| F
    F -->|"Yes"| G
    F -->|"No"| H
```

Sources: [bundles/colyseus/test/utils/index.ts:36-46](), [packages/drivers/redis-driver/package.json:1-48](), [packages/drivers/mongoose-driver/package.json:1-49](), [packages/drivers/drizzle-driver/package.json:1-55]()

| Driver | Package | External Dep | Multi-Process |
|---|---|---|---|
| `LocalDriver` | `@colyseus/core` | None | ❌ |
| `RedisDriver` | `@colyseus/redis-driver` | `ioredis` | ✅ |
| `MongooseDriver` | `@colyseus/mongoose-driver` | `mongoose` | ✅ |
| `PostgresDriver` | `@colyseus/drizzle-driver` | `drizzle-orm`, `postgres` | ✅ |

---

## Integration with MatchMaker

The driver is wired in during `matchMaker.setup()`:

```ts
import { matchMaker, LocalDriver } from "@colyseus/core";
import { RedisDriver } from "@colyseus/redis-driver";

matchMaker.setup(presence, new RedisDriver());
```

After setup, if the driver exposes a `boot()` method, the MatchMaker calls it before accepting connections. The MatchMaker calls `cleanup(processId)` via `healthCheckAllProcesses()` when it detects that a process has gone stale, removing orphaned room records.

See [bundles/colyseus/test/MatchMaker.test.ts:606-675]() for a detailed test of stale process cleanup and auto-healing behavior.

For multi-process deployment specifics (PM2, `NODE_APP_INSTANCE`, `@colyseus/tools` auto-configuration), see [Multi-Process Deployment](#6.3).

---

# Page: Multi-Process Deployment

# Multi-Process Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .all-contributorsrc
- .github/FUNDING.yml
- README.md
- media/header.png
- media/logo.svg
- packages/tools/package.json
- packages/tools/pm2/ActionMethods.js
- packages/tools/src/index.ts
- packages/tools/src/loadenv.ts
- packages/tools/test/.colyseus-ecosystem.json

</details>



This document explains how Colyseus manages multiple server processes, including process discovery, health checks, inter-process communication (IPC), and room creation across processes. Multi-process deployment enables horizontal scaling by running multiple Colyseus server instances that coordinate through shared infrastructure (typically Redis). For related topics, see [Presence System](#6.1) and [Driver System](#6.2).

## Overview

Multi-process deployment distributes rooms across multiple Node.js processes, each identified by a unique `processId`. Processes communicate via IPC channels, share statistics through Redis, and perform health checks to detect failures.

**Diagram: Multi-Process Architecture**

```mermaid
graph TB
    subgraph "Process A (processId: abc123)"
        RoomA1["Room Instance 1"]
        RoomA2["Room Instance 2"]
        StatsA["stats.local<br/>{roomCount: 2, ccu: 5}"]
    end
    
    subgraph "Process B (processId: xyz789)"
        RoomB1["Room Instance 3"]
        RoomB2["Room Instance 4"]
        StatsB["stats.local<br/>{roomCount: 2, ccu: 8}"]
    end
    
    subgraph "Redis (Shared State)"
        RedisPubSub["Pub/Sub Channels<br/>p:abc123, p:xyz789<br/>r:room1, r:room2"]
        RedisStats["Hash: 'roomcount'<br/>abc123: '2,5'<br/>xyz789: '2,8'"]
        RedisDriver["Room Metadata"]
    end
    
    StatsA -->|"persist()"| RedisStats
    StatsB -->|"persist()"| RedisStats
    
    RoomA1 -->|"subscribeIPC()"| RedisPubSub
    RoomB1 -->|"subscribeIPC()"| RedisPubSub
    
    RoomA1 -.->|"requestFromIPC()<br/>(remote call)"| RedisPubSub
    RedisPubSub -.->|"deliver"| RoomB1
    
    RoomA1 -->|"listing.save()"| RedisDriver
    RoomB1 -->|"listing.save()"| RedisDriver
```

Sources: [packages/core/src/MatchMaker.ts:79-118](), [packages/core/src/Stats.ts:1-107]()

## Process Discovery and Identification

Each Colyseus process is assigned a unique `processId` during initialization. This identifier is used for routing, statistics tracking, and IPC channel naming.

### ProcessId Generation

During `matchMaker.setup()`, the `processId` is either generated or restored:

```mermaid
flowchart LR
    A["matchMaker.setup()"] --> B{"isDevMode?"}
    B -->|Yes| C["getPreviousProcessId()"]
    B -->|No| D["generateId()"]
    C --> E{"Found cached ID?"}
    E -->|Yes| F["Restore processId"]
    E -->|No| D
    D --> G["New processId assigned"]
    F --> G
    G --> H["processId available globally"]
```

In development mode, `processId` is cached to allow room state restoration after restart. In production, a new ID is generated each time.

Sources: [packages/core/src/MatchMaker.ts:79-118]()

### Process Statistics Tracking

The `Stats` module tracks room count and CCU per process and persists them to Redis:

| Variable | Location | Purpose |
|----------|----------|---------|
| `stats.local` | In-memory | Current process statistics |
| `processId` | MatchMaker | Unique process identifier |
| `'roomcount'` hash | Redis | Maps processId → "roomCount,ccu" |

**Statistics Persistence Flow**

```mermaid
sequenceDiagram
    participant Room as Room Lifecycle
    participant Stats as stats.local
    participant Persist as stats.persist()
    participant Redis as Redis Hash 'roomcount'
    
    Note over Room,Redis: Room Created
    Room->>Stats: stats.local.roomCount++
    Stats->>Persist: Triggered
    Persist->>Redis: HSET roomcount processId "2,5"
    
    Note over Room,Redis: Client Joins
    Room->>Stats: stats.local.ccu++
    Stats->>Persist: Triggered (throttled)
    Persist->>Redis: HSET roomcount processId "2,6"
    
    Note over Room,Redis: Client Leaves
    Room->>Stats: stats.local.ccu--
    Stats->>Persist: Triggered (throttled)
    Persist->>Redis: HSET roomcount processId "2,5"
```

The `persist()` function throttles updates to once per second to avoid excessive Redis writes.

Sources: [packages/core/src/Stats.ts:35-54](), [packages/core/src/MatchMaker.ts:570-571](), [packages/core/src/MatchMaker.ts:936-946]()

### Fetching All Process Statistics

The `stats.fetchAll()` function retrieves statistics from all active processes:

```typescript
// Returns array of { processId, roomCount, ccu }
const allStats = await stats.fetchAll();
```

This data is used by:
- `selectProcessIdToCreateRoom` to choose the least-loaded process
- Health checks to identify processes for verification
- Monitoring dashboards (via `report-stats.js`)

Sources: [packages/core/src/Stats.ts:13-29](), [packages/core/src/MatchMaker.ts:112-115](), [packages/tools/report-stats.js:61-174]()

## Health Checks

Health checks ensure that processes listed in Redis are responsive. If a process crashes or becomes unavailable, health checks detect this and clean up stale data.

### When Health Checks Run

Health checks are performed in these scenarios:

| Scenario | Function | Purpose |
|----------|----------|---------|
| Server startup | `healthCheckAllProcesses()` | Clean up leftover processIds from crashed instances |
| Remote room creation timeout | `healthCheckProcessId()` | Verify process is responsive before retrying |
| Seat reservation timeout | `healthCheckProcessId()` | Check if target process is alive |

**Diagram: Health Check on Startup**

```mermaid
sequenceDiagram
    participant Accept as matchMaker.accept()
    participant Health as healthCheckAllProcesses()
    participant Stats as stats.fetchAll()
    participant Check as healthCheckProcessId()
    participant Redis as Redis Presence
    participant Cleanup as stats.excludeProcess()
    
    Accept->>Health: Run on startup
    Health->>Stats: Get all processIds
    Stats-->>Health: [processA, processB, processC]
    
    loop For each remote process
        Health->>Check: healthCheckProcessId(processId)
        Check->>Redis: requestFromIPC('healthcheck')
        
        alt Process responds
            Redis-->>Check: true
            Check-->>Health: Process alive
        else Timeout (REMOTE_ROOM_SHORT_TIMEOUT)
            Redis-->>Check: Error: ipc_timeout
            Check->>Cleanup: stats.excludeProcess(processId)
            Cleanup->>Redis: HDEL roomcount processId
            Check->>Redis: driver.cleanup(processId)
            Check-->>Health: Process removed
        end
    end
```

Sources: [packages/core/src/MatchMaker.ts:125-166](), [packages/core/src/MatchMaker.ts:781-850]()

### Health Check Implementation

The `healthCheckProcessId()` function sends a message to a process and waits for a response:

```typescript
// Simplified health check flow
async function healthCheckProcessId(processId: string): Promise<boolean> {
  try {
    await requestFromIPC(
      presence,
      getProcessChannel(processId),
      'healthcheck',
      [],
      REMOTE_ROOM_SHORT_TIMEOUT
    );
    return true; // Process responded
  } catch (e) {
    // Process failed to respond - clean it up
    await stats.excludeProcess(processId);
    await driver.cleanup(processId);
    return false;
  }
}
```

The `REMOTE_ROOM_SHORT_TIMEOUT` is typically set to a few seconds, balancing responsiveness with false positives.

Sources: [packages/core/src/MatchMaker.ts:804-850]()

### Health Check Subscription

Each process subscribes to its own channel during `matchMaker.accept()` and responds to health check requests:

```typescript
await subscribeIPC(presence, getProcessChannel(), (method, args) => {
  if (method === 'healthcheck') {
    return true; // Respond to health check
  } else {
    return handleCreateRoom.apply(undefined, args);
  }
});
```

The `getProcessChannel()` function returns a channel name like `"p:{processId}"`.

Sources: [packages/core/src/MatchMaker.ts:133-142]()

## Inter-Process Communication (IPC)

Processes communicate via Redis Pub/Sub channels. Two types of channels exist:

| Channel Type | Pattern | Purpose |
|--------------|---------|---------|
| Process-level | `"p:{processId}"` | Room creation requests, health checks |
| Room-level | `"r:{roomId}"` | Remote method calls on specific rooms |

### IPC Channel Subscription

During initialization, each process subscribes to its process-level channel:

```mermaid
flowchart TD
    A["matchMaker.accept()"] --> B["subscribeIPC(presence, getProcessChannel())"]
    B --> C["Subscribe to 'p:{processId}'"]
    C --> D{"Message received"}
    D -->|"method = 'healthcheck'"| E["Return true"]
    D -->|"method = undefined"| F["handleCreateRoom(roomName, options)"]
    E --> G["Respond via Pub/Sub"]
    F --> G
```

Similarly, when a room is created, it subscribes to its room-level channel to handle remote method calls.

Sources: [packages/core/src/MatchMaker.ts:125-166](), [packages/core/src/MatchMaker.ts:864-880]()

### Remote Room Calls

The `remoteRoomCall()` function allows invoking methods on rooms that exist in other processes:

**Diagram: Remote Room Call Flow**

```mermaid
sequenceDiagram
    participant ProcessA as Process A<br/>(caller)
    participant Redis as Redis Pub/Sub
    participant ProcessB as Process B<br/>(room owner)
    participant Room as Room Instance
    
    ProcessA->>ProcessA: remoteRoomCall(roomId, method, args)
    ProcessA->>ProcessA: Check if room is local
    
    alt Room is local
        ProcessA->>Room: Call method directly
        Room-->>ProcessA: Return result
    else Room is remote
        ProcessA->>Redis: requestFromIPC(getRoomChannel(roomId))
        Redis->>ProcessB: Deliver message
        ProcessB->>Room: room[method].apply(room, args)
        Room-->>ProcessB: Result
        ProcessB->>Redis: Publish response
        Redis-->>ProcessA: Deliver response
        ProcessA-->>ProcessA: Return result
    end
```

Common use cases:
- `remoteRoomCall(roomId, '_reserveSeat', [sessionId, options])` - Reserve a seat during matchmaking
- `remoteRoomCall(roomId, 'checkReconnectionToken', [token])` - Validate reconnection tokens
- `remoteRoomCall(roomId, 'customMethod', [arg1, arg2])` - Custom inter-room communication

Sources: [packages/core/src/MatchMaker.ts:341-378]()

### IPC Timeout Handling

Remote calls have a timeout (typically `REMOTE_ROOM_SHORT_TIMEOUT`). If a process doesn't respond:

1. An `ipc_timeout` error is thrown
2. A health check is triggered for that process
3. If the health check fails, the process is removed from Redis
4. The operation may be retried on the local process

Sources: [packages/core/src/MatchMaker.ts:466-496](), [packages/core/src/MatchMaker.ts:724-752]()

## Room Creation Across Processes

When a room needs to be created, Colyseus selects which process should host it using the `selectProcessIdToCreateRoom` callback.

### Default Process Selection Strategy

By default, Colyseus selects the process with the lowest room count:

```typescript
selectProcessIdToCreateRoom = async function(roomName, clientOptions) {
  return (await stats.fetchAll())
    .sort((p1, p2) => p1.roomCount > p2.roomCount ? 1 : -1)[0]?.processId || processId;
};
```

This ensures even distribution of rooms across processes.

Sources: [packages/core/src/MatchMaker.ts:112-115]()

### Custom Process Selection

Applications can provide custom selection logic during `matchMaker.setup()`:

```typescript
// Example: Route specific room types to specific processes
await matchMaker.setup(
  presence,
  driver,
  publicAddress,
  async (roomName, clientOptions) => {
    if (roomName === 'game') {
      // Route game rooms to high-performance processes
      return selectGameProcess();
    } else {
      // Route lobby rooms to any process
      return selectLobbyProcess();
    }
  }
);
```

Sources: [packages/core/src/MatchMaker.ts:79-118]()

### Room Creation Flow

**Diagram: Cross-Process Room Creation**

```mermaid
sequenceDiagram
    participant Client as Client Request
    participant MatchMaker as matchMaker.createRoom()
    participant Select as selectProcessIdToCreateRoom()
    participant Stats as stats.fetchAll()
    participant IPC as IPC (Redis)
    participant RemoteProcess as Process B
    
    Client->>MatchMaker: createRoom('battle', options)
    MatchMaker->>Select: Determine target process
    Select->>Stats: Get all process stats
    Stats-->>Select: [{processId: 'A', roomCount: 5}, {processId: 'B', roomCount: 3}]
    Select-->>MatchMaker: 'B' (lowest room count)
    
    alt Selected process is local
        MatchMaker->>MatchMaker: handleCreateRoom() locally
    else Selected process is remote
        MatchMaker->>IPC: requestFromIPC('p:B', undefined, [roomName, options])
        IPC->>RemoteProcess: Forward request
        RemoteProcess->>RemoteProcess: handleCreateRoom()
        RemoteProcess-->>IPC: Return room metadata
        IPC-->>MatchMaker: Room created
    end
    
    MatchMaker->>MatchMaker: Increment stats.local.roomCount
    MatchMaker->>Stats: persist()
    MatchMaker-->>Client: Room metadata (roomId, processId, etc.)
```

Sources: [packages/core/src/MatchMaker.ts:434-508]()

### Handling Remote Creation Failures

If remote creation times out:

```typescript
try {
  room = await requestFromIPC(
    presence,
    getProcessChannel(selectedProcessId),
    undefined,
    [roomName, clientOptions],
    REMOTE_ROOM_SHORT_TIMEOUT,
  );
} catch (e) {
  if (e.message === "ipc_timeout") {
    // Health check the unresponsive process
    if (enableHealthChecks) {
      await stats.excludeProcess(selectedProcessId);
    }
    // Fallback: create the room locally
    room = await handleCreateRoom(roomName, clientOptions);
  }
}
```

This ensures room creation succeeds even if a process becomes unresponsive.

Sources: [packages/core/src/MatchMaker.ts:466-496]()

## Best Practices for Scaling

### When to Use Redis Components

Use Redis components when:
- Deploying across multiple processes on a single machine
- Deploying across multiple servers
- Setting `REDIS_URI` environment variable to force Redis usage

### Environment-Specific Configuration

Colyseus supports environment-specific configuration files that are automatically loaded:

- `.env.development` or `.env.production` based on NODE_ENV
- `.env.cloud` for Colyseus Cloud deployments
- Region-specific configs like `.env.eu.production`

Sources: [packages/tools/src/loadenv.ts]()

### Memory Management

Each process has a default memory limit of 256MB, which can be adjusted in the PM2 configuration:

```
max_memory_restart: "256M"
```

Sources: [packages/tools/package.json:68-74]()

## Performance Monitoring

Colyseus integrates with PM2's monitoring capabilities through `@pm2/io`. After deployment, metrics are reset to ensure accurate measurements.

Sources: [packages/tools/post-deploy.js:123-133](), [packages/tools/package.json:47]()

## Alternative Storage Options

While Redis is the primary solution for scaled deployments, Colyseus also supports MongoDB through the Mongoose driver:

```mermaid
flowchart TD
    A["MatchMaker"] --> B{"Driver Selection"}
    B -->|Multi-process| C["RedisDriver"]
    B -->|Single process| D["LocalDriver"]
    B -->|Mongo DB| E["MongooseDriver"]
    
    F["Room System"] --> G{"Presence Selection"}
    G -->|Multi-process| H["RedisPresence"]
    G -->|Single process| I["LocalPresence"]
```

Sources: [packages/drivers/mongoose-driver/package.json](), [packages/drivers/redis-driver/package.json]()

## Conclusion

Scaling Colyseus for high CCU involves:

1. Using Redis for cross-process communication
2. Configuring system limits with colyseus-system-boot
3. Managing processes with PM2
4. Load balancing with NGINX

By following these patterns and using the provided tools, Colyseus applications can scale to handle thousands of concurrent users across multiple processes and servers.

---

# Page: Authentication and Authorization

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/auth/CHANGELOG.md
- packages/auth/package.json
- packages/auth/src/Hash.ts
- packages/auth/src/JWT.ts
- packages/auth/src/auth.ts
- packages/auth/src/index.ts
- packages/auth/src/oauth.ts
- packages/auth/test/Auth.test.ts
- packages/auth/test/Authentication.test.ts
- packages/auth/test/Middleware.test.ts

</details>



This page covers the `@colyseus/auth` package: its HTTP route structure, callback-based configuration interface, JWT utilities, password hashing, and OAuth integration. It explains how authentication integrates at both the Express HTTP layer and the Colyseus room layer.

For room-level `onAuth()` hook behavior and how auth data is attached to `client.auth`, see [Room-Level Authentication](#7.4). For JWT token lifecycle and the `Hash` utility in depth, see [JWT and Token Management](#7.2). For OAuth provider setup, see [OAuth Integration](#7.3).

---

## Package Overview

`@colyseus/auth` is an optional package (`packages/auth`) that provides:

- Email/password registration and login routes
- Anonymous sign-in
- Password reset flow (forgot/reset)
- Email address confirmation
- OAuth via the `grant` library
- JWT signing, verification, and Express/better-call middleware
- Configurable password hashing

It is a peer dependency consumer of `@colyseus/core` and `express`.

Sources: [packages/auth/package.json:1-70]()

---

## Architecture

**Auth integration diagram — `@colyseus/auth` in context**

```mermaid
flowchart TD
    Client["Client (Browser / SDK)"]
    ExpressApp["Express App"]
    AuthRouter["auth.routes() Router\n/auth/*"]
    OAuthRouter["oauth.routes() Router\n/auth/provider/*"]
    JWTMiddleware["auth.middleware()\n(JWT.middleware)"]
    RoomOnAuth["Room.onAuth()"]
    ClientAuth["client.auth"]
    MatchMaker["matchMaker\n(@colyseus/core)"]
    Presence["Presence (token blacklist)"]

    Client -->|"POST /auth/login\nPOST /auth/register\nPOST /auth/anonymous"| AuthRouter
    Client -->|"GET /auth/provider/:providerId"| OAuthRouter
    AuthRouter -->|"JWT token in response"| Client
    OAuthRouter -->|"JWT token via postMessage"| Client
    Client -->|"WebSocket upgrade + token"| RoomOnAuth
    RoomOnAuth -->|"populates"| ClientAuth
    AuthRouter -->|"invalidate reset tokens"| Presence
    JWTMiddleware -->|"protects HTTP routes"| ExpressApp
    AuthRouter -->|"onReady"| MatchMaker
```

Sources: [packages/auth/src/auth.ts:1-439](), [packages/auth/src/oauth.ts:1-245](), [packages/auth/src/JWT.ts:1-128]()

---

## The `auth` Object

The top-level export is the `auth` singleton defined in [packages/auth/src/auth.ts:65-430](). It holds:

| Property / Method | Type | Purpose |
|---|---|---|
| `auth.settings` | `AuthSettings` | Callbacks for user lookup, registration, hashing, token generation |
| `auth.prefix` | `string` | Route prefix (default: `"/auth"`) |
| `auth.backend_url` | `string` | Base URL, auto-detected from first request |
| `auth.oauth` | `oauth` object | OAuth provider management |
| `auth.middleware` | `JWT.middleware` | JWT verification middleware (Express + better-call) |
| `auth.routes(settings?)` | `Router` | Mounts all auth HTTP routes onto an Express `Router` |

### Mounting the Router

```
app.use(auth.prefix, auth.routes({ ...settings }));
```

The `settings` argument accepts a `Partial<AuthSettings>` and merges with the defaults. See [packages/auth/src/auth.ts:139-429]().

---

## `AuthSettings` Callbacks

All behavior is configured through callbacks on `auth.settings`. Required callbacks must be implemented; optional ones gate specific features.

| Callback | Required | Signature | Purpose |
|---|---|---|---|
| `onFindUserByEmail` | Yes | `(email) => Promise<{password, ...}>` | Look up user by email |
| `onRegisterWithEmailAndPassword` | Yes | `(email, password, options) => Promise<unknown>` | Persist new user |
| `onRegisterAnonymously` | Optional | `(options) => Promise<unknown>` | Persist anonymous user; falls back to in-memory object |
| `onForgotPassword` | Optional | `(email, html, link) => Promise<boolean>` | Send reset email; required alongside `onResetPassword` |
| `onResetPassword` | Optional | `(email, password) => Promise<unknown>` | Apply new password |
| `onSendEmailConfirmation` | Optional | `(email, html, link) => Promise<unknown>` | Send confirmation email after registration |
| `onEmailConfirmed` | Optional | `(email) => Promise<unknown>` | Invoked when confirmation link is visited |
| `onParseToken` | Optional | `(jwt) => Promise<unknown>` | Transform JWT payload for `/userdata` response |
| `onGenerateToken` | Optional | `(userdata) => Promise<string>` | Customize JWT encoding; defaults to `JWT.sign(userdata)` |
| `onHashPassword` | Optional | `(password) => Promise<string>` | Override password hashing; defaults to `Hash.make(password)` |

Sources: [packages/auth/src/auth.ts:28-43](), [packages/auth/src/auth.ts:76-126]()

---

## HTTP Routes

`auth.routes()` registers the following Express routes under `auth.prefix` (default `/auth`):

**Auth HTTP route table**

| Method | Path | Auth Required | Description |
|---|---|---|---|
| `POST` | `/auth/login` | No | Validates email+password, returns `{user, token}` |
| `POST` | `/auth/register` | Optional Bearer | Registers email+password user; upgrades anonymous token if Bearer present |
| `POST` | `/auth/anonymous` | No | Signs in anonymously; returns `{user, token}` |
| `POST` | `/auth/forgot-password` | No | Sends password-reset email |
| `GET` | `/auth/reset-password` | No | Renders HTML reset-password form |
| `POST` | `/auth/reset-password` | No | Validates token and updates password; blacklists token via Presence |
| `GET` | `/auth/confirm-email` | No | Validates confirmation token; calls `onEmailConfirmed` |
| `GET` | `/auth/userdata` | JWT (Bearer) | Returns `onParseToken(req.auth)` |
| `GET` | `/auth/provider/:providerId` | No | Initiates OAuth flow (if configured) |
| `GET` | `/auth/provider/:providerId/callback` | No | OAuth callback; returns token via `postMessage` |

Sources: [packages/auth/src/auth.ts:200-430](), [packages/auth/src/oauth.ts:97-224]()

---

## Authentication Flows

**Sequence diagram — email/password registration and login**

```mermaid
sequenceDiagram
    participant C as "Client"
    participant R as "POST /auth/register"
    participant L as "POST /auth/login"
    participant CB as "AuthSettings callbacks"
    participant JWT as "JWT.sign()"

    C->>R: "email, password, [Authorization Bearer]"
    R->>CB: "onFindUserByEmail(email)"
    CB-->>R: "null (new user)"
    R->>CB: "onHashPassword(password)"
    R->>CB: "onRegisterWithEmailAndPassword(email, hashedPw, options)"
    R->>CB: "onFindUserByEmail(email) — re-fetch"
    R->>CB: "onGenerateToken(user)"
    CB-->>R: "signed JWT"
    R-->>C: "{user, token}"

    C->>L: "email, password"
    L->>CB: "onFindUserByEmail(email)"
    CB-->>L: "{id, email, password: hashedPw}"
    L->>L: "Hash.make(req.body.password) === user.password"
    L->>CB: "onGenerateToken(user)"
    CB-->>L: "signed JWT"
    L-->>C: "{user, token}"
```

Sources: [packages/auth/src/auth.ts:213-297]()

**Sequence diagram — anonymous sign-in**

```mermaid
sequenceDiagram
    participant C as "Client"
    participant R as "POST /auth/anonymous"
    participant CB as "onRegisterAnonymously (optional)"
    participant JWT as "JWT.sign()"

    C->>R: "{options}"
    alt "onRegisterAnonymously defined"
        R->>CB: "onRegisterAnonymously(options)"
        CB-->>R: "user object"
    else "fallback"
        R->>R: "{anonymousId: generateId(21), anonymous: true}"
    end
    R->>JWT: "onGenerateToken(user)"
    JWT-->>R: "signed token"
    R-->>C: "{user, token}"
```

Sources: [packages/auth/src/auth.ts:325-342]()

---

## Password Reset Flow

The password reset flow requires both `onForgotPassword` and `onResetPassword` to be implemented. Used reset tokens are blacklisted in `Presence` for the duration of `RESET_PASSWORD_TOKEN_EXPIRATION_MINUTES` (30 minutes) to prevent replay.

```mermaid
sequenceDiagram
    participant C as "Client"
    participant F as "POST /auth/forgot-password"
    participant G as "GET /auth/reset-password"
    participant P as "POST /auth/reset-password"
    participant PR as "Presence"

    C->>F: "{email}"
    F->>F: "JWT.sign({email}, {expiresIn: '30m'})"
    F->>F: "onForgotPassword(email, html, resetLink)"
    F-->>C: "ok"

    C->>G: "?token=..."
    G-->>C: "HTML form"

    C->>P: "{token, password}"
    P->>P: "JWT.verify(token)"
    P->>PR: "get('reset-password:' + token)"
    PR-->>P: "null (not used)"
    P->>P: "onResetPassword(email, Hash.make(password))"
    P->>PR: "setex('reset-password:' + token, '1', 1800)"
    P-->>C: "redirect ?success=..."
```

Sources: [packages/auth/src/auth.ts:344-426]()

---

## JWT Utilities

The `JWT` object ([packages/auth/src/JWT.ts:17-118]()) wraps the `jsonwebtoken` library:

| Method / Property | Description |
|---|---|
| `JWT.sign(payload, options?)` | Signs a payload; uses `JWT.settings.verify.algorithms[0]` (default `HS256`) |
| `JWT.verify<T>(token, options?)` | Verifies and decodes; rejects on invalid/expired tokens |
| `JWT.decode` | Decodes without verification (re-exported from `jsonwebtoken`) |
| `JWT.middleware(options?)` | Returns a `JWTAuthMiddleware` that works with both Express and `better-call` |
| `JWT.settings.secret` | JWT secret; falls back to `process.env.JWT_SECRET` |
| `JWT.settings.verify.algorithms` | Allowed algorithms (default: `['HS256']`) |

### `JWTAuthMiddleware` Dual Mode

`JWT.middleware()` returns a single function that detects its call context:
- **Express**: called as `(req, res, next)` — delegates to `expressjwt`. Sets `req.auth`.
- **better-call**: called as `(ctx)` — manually extracts `Authorization: Bearer <token>`, calls `JWT.verify()`, returns `{ auth: decoded }`.

Sources: [packages/auth/src/JWT.ts:12-117]()

---

## Password Hashing — `Hash`

The `Hash` class ([packages/auth/src/Hash.ts:6-30]()) provides pluggable password hashing.

| Property | Default | Description |
|---|---|---|
| `Hash.algorithm` | `"scrypt"` | Active algorithm |
| `Hash.algorithms["sha1"]` | SHA-1 + salt | Legacy; fast but weaker |
| `Hash.algorithms["scrypt"]` | Node.js `crypto.scrypt` | Default; memory-hard |
| `Hash.make(password, salt?)` | — | Hashes using `Hash.algorithm`; salt defaults to `process.env.AUTH_SALT` or `"## SALT ##"` |

> **Important:** Set `AUTH_SALT` in your environment. The default literal `"## SALT ##"` is only a placeholder.

Sources: [packages/auth/src/Hash.ts:1-30]()

---

## OAuth Integration

OAuth is handled by the `oauth` object in [packages/auth/src/oauth.ts:57-244](), powered by the `grant` library. It integrates with Express sessions and optionally uses Redis (via `connect-redis`) when `matchMaker.presence` has a Redis connection.

**OAuth object members:**

| Member | Description |
|---|---|
| `oauth.defaults` | Base `grant` config (`transport: "session"`, `state: true`, etc.) |
| `oauth.prefix` | Route prefix for OAuth routes (default: `"/provider"`) |
| `oauth.providers` | Map of `OAuthProviderName → OAuthProviderConfig` |
| `oauth.addProvider(id, config)` | Register a provider (`key`, `secret`, `scope`, etc.) |
| `oauth.onCallback(fn)` | Set the callback called on successful OAuth; receives `GrantSession.response` |
| `oauth.routes(callback?)` | Returns an Express Router that mounts the OAuth flow |

**OAuth callback flow:**

```mermaid
sequenceDiagram
    participant U as "User Browser"
    participant G as "GET /auth/provider/:providerId"
    participant GR as "grant middleware"
    participant CB as "GET /auth/provider/:providerId/callback"
    participant OC as "oAuthProviderCallback"
    participant JWT as "auth.settings.onGenerateToken"
    participant W as "window.opener (postMessage)"

    U->>G: "browser redirect"
    G->>GR: "next() if provider configured"
    GR-->>U: "redirect to OAuth provider"
    U-->>CB: "provider redirects back"
    CB->>CB: "read session.grant.response"
    CB->>OC: "oAuthProviderCallback(data, provider)"
    OC-->>CB: "user object"
    CB->>JWT: "onGenerateToken(user)"
    JWT-->>CB: "token"
    CB-->>W: "postMessage({user, token})"
```

Sources: [packages/auth/src/oauth.ts:97-224]()

### Token Upgrade During OAuth

If the OAuth callback receives a `session.grant.dynamic.token`, it calls `JWT.verify()` on it and attaches the decoded payload as `data.upgradingToken`. This allows anonymous-to-authenticated upgrades in the same flow.

Sources: [packages/auth/src/oauth.ts:200-201]()

---

## Token Upgrade Pattern

Both the `/register` endpoint and OAuth support upgrading an anonymous token to a full account. When the client sends an `Authorization: Bearer <anonymous-token>` header during registration:

1. The `Authorization` header is extracted in `POST /auth/register`.
2. `JWT.verify(token)` decodes the anonymous token.
3. The decoded payload is passed as `options.upgradingToken` to `onRegisterWithEmailAndPassword`.
4. The application can then migrate anonymous user data to the new account.

Sources: [packages/auth/src/auth.ts:265-275]()

---

## Environment Variables

| Variable | Used By | Description |
|---|---|---|
| `JWT_SECRET` | `JWT.settings.secret` | Secret for signing/verifying JWTs |
| `AUTH_SALT` | `Hash.make()` | Salt appended before hashing passwords |
| `SESSION_SECRET` | OAuth session middleware | Secret for `express-session` |

Sources: [packages/auth/src/JWT.ts:120-127](), [packages/auth/src/Hash.ts:26](), [packages/auth/src/oauth.ts:111-116]()

---

## Integration With Room Authentication

After a client obtains a JWT token through any of the above flows, it passes the token during the WebSocket join handshake. The `onAuth()` lifecycle hook in a room receives the token and is responsible for verifying it:

```mermaid
flowchart LR
    SDKClient["SDK Client\n(token in header)"]
    MatchMaker["matchMaker\n(seat reservation)"]
    RoomOnAuth["Room.onAuth(client, options, request)"]
    JWTVerify["JWT.verify(token)"]
    ClientAuth["client.auth\n(populated)"]
    JoinReject["join rejected\n(error thrown)"]

    SDKClient -->|"joinOrCreate / join"| MatchMaker
    MatchMaker --> RoomOnAuth
    RoomOnAuth --> JWTVerify
    JWTVerify -->|"valid"| ClientAuth
    JWTVerify -->|"invalid"| JoinReject
```

The room-level `onAuth()` hook, `AuthContext`, and how `client.auth` is populated are covered in detail in [Room-Level Authentication](#7.4).

Sources: [packages/auth/src/JWT.ts:45-52]()

---

# Page: Authentication Methods

# Authentication Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/auth/CHANGELOG.md
- packages/auth/package.json
- packages/auth/src/Hash.ts
- packages/auth/src/JWT.ts
- packages/auth/src/auth.ts
- packages/auth/src/index.ts
- packages/auth/src/oauth.ts
- packages/auth/test/Auth.test.ts
- packages/auth/test/Authentication.test.ts
- packages/auth/test/Middleware.test.ts

</details>



This document describes the `auth` object exported from `@colyseus/auth`, the `AuthSettings` callback interface, the `auth.routes()` Express Router, and the built-in authentication flows: email/password, anonymous, and password reset.

For OAuth provider integration (Google, Facebook, Discord, etc.), see page 7.3. For JWT token generation and validation details, see page 7.2. For implementing room-level authorization logic, see page 7.4.

Sources: [packages/auth/src/auth.ts:1-439](), [packages/auth/src/index.ts:1-31]()

---

## The `auth` Object

The `auth` object is the primary export of `packages/auth/src/auth.ts`. It encapsulates configuration, settings, and route generation for the entire authentication system.

| Property | Type | Description |
|----------|------|-------------|
| `auth.backend_url` | `string` | Base URL used for OAuth callbacks and email confirmation links. Auto-detected from the first request if not set explicitly. |
| `auth.oauth` | `oauth` | Reference to the `oauth` object (see page 7.3). |
| `auth.settings` | `AuthSettings` | Object holding all developer-provided callbacks. Can be set via `auth.routes(settings)` or mutated directly. |
| `auth.prefix` | `string` | Route prefix, defaults to `"/auth"`. Change before calling `auth.routes()`. |
| `auth.middleware` | `JWTAuthMiddleware` | Alias for `JWT.middleware`. Validates Bearer tokens in Express and `better-call` handlers. |
| `auth.routes(settings?)` | `Router` | Returns an Express `Router` with all auth endpoints registered. Accepts an optional `AuthSettings` partial to configure callbacks inline. |

Sources: [packages/auth/src/auth.ts:65-430](), [packages/auth/src/JWT.ts:74-117]()

---

## `AuthSettings` Callback Interface

`AuthSettings` is defined in [packages/auth/src/auth.ts:28-43](). All callbacks are async and must be provided by the application developer to connect the auth system to a user store.

| Callback | Signature | Required | Purpose |
|----------|-----------|----------|---------|
| `onFindUserByEmail` | `(email) => Promise<{password: string}>` | Yes | Look up a user record by email. Must return the hashed password field. |
| `onRegisterWithEmailAndPassword` | `(email, password, options) => Promise<unknown>` | Yes | Create a new user. `password` is already hashed. `options` may include `upgradingToken`. |
| `onRegisterAnonymously` | `(options) => Promise<unknown>` | No | Create a persistent anonymous user. If omitted, a default in-memory object is returned. |
| `onSendEmailConfirmation` | `(email, html, confirmLink) => Promise<unknown>` | No | Send a verification email after registration. |
| `onEmailConfirmed` | `(email) => Promise<unknown>` | No | Invoked when a user visits the confirmation link. |
| `onForgotPassword` | `(email, html, resetLink) => Promise<boolean \| unknown>` | No* | Send a password reset email. Required if password reset is used. |
| `onResetPassword` | `(email, password) => Promise<unknown>` | No* | Update the user's hashed password. Required if password reset is used. |
| `onParseToken` | `(token: JwtPayload) => Promise<unknown>` | No | Transform JWT payload before returning it from `GET /auth/userdata`. Defaults to returning the raw payload. |
| `onGenerateToken` | `(userdata) => Promise<unknown>` | No | Generate a JWT from user data. Defaults to `JWT.sign(userdata)`. |
| `onHashPassword` | `(password) => Promise<string>` | No | Hash a plain-text password. Defaults to `Hash.make(password)`. |

\* Both `onForgotPassword` and `onResetPassword` must be set together for the reset flow to work.

Sources: [packages/auth/src/auth.ts:28-43](), [packages/auth/src/auth.ts:45-51]()

---

## Overview of Authentication Architecture

`auth.routes(settings)` builds and returns an Express `Router` that registers HTTP endpoints. Developers pass their `AuthSettings` callbacks, which wire up application-specific user storage. The package handles validation, password hashing via `Hash`, and token issuance via `JWT`.

**Diagram: `auth.routes()` — Endpoints, Callbacks, and Utilities**

```mermaid
graph TB
    subgraph "auth.routes() — packages/auth/src/auth.ts"
        POST_login["POST /auth/login"]
        POST_register["POST /auth/register"]
        POST_anonymous["POST /auth/anonymous"]
        POST_forgot["POST /auth/forgot-password"]
        GET_reset["GET /auth/reset-password"]
        POST_reset["POST /auth/reset-password"]
        GET_confirm["GET /auth/confirm-email"]
        GET_userdata["GET /auth/userdata"]
    end

    subgraph "AuthSettings callbacks"
        onFindUserByEmail["onFindUserByEmail"]
        onRegisterWithEmailAndPassword["onRegisterWithEmailAndPassword"]
        onRegisterAnonymously["onRegisterAnonymously"]
        onForgotPassword["onForgotPassword"]
        onResetPassword["onResetPassword"]
        onSendEmailConfirmation["onSendEmailConfirmation"]
        onEmailConfirmed["onEmailConfirmed"]
        onParseToken["onParseToken"]
        onGenerateToken["onGenerateToken"]
    end

    subgraph "packages/auth/src"
        JWTsign["JWT.sign()  — JWT.ts"]
        JWTverify["JWT.verify()  — JWT.ts"]
        Hashmake["Hash.make()  — Hash.ts"]
        JWTMiddleware["JWT.middleware()  — JWT.ts"]
    end

    POST_login --> onFindUserByEmail
    POST_login --> Hashmake
    POST_login --> onGenerateToken

    POST_register --> onFindUserByEmail
    POST_register --> Hashmake
    POST_register --> onRegisterWithEmailAndPassword
    POST_register --> onGenerateToken
    POST_register --> onSendEmailConfirmation

    POST_anonymous --> onRegisterAnonymously
    POST_anonymous --> onGenerateToken

    POST_forgot --> onFindUserByEmail
    POST_forgot --> JWTsign
    POST_forgot --> onForgotPassword

    GET_reset --> JWTverify
    POST_reset --> JWTverify
    POST_reset --> Hashmake
    POST_reset --> onResetPassword

    GET_confirm --> JWTverify
    GET_confirm --> onEmailConfirmed

    GET_userdata --> JWTMiddleware
    GET_userdata --> onParseToken
```

Sources: [packages/auth/src/auth.ts:131-430](), [packages/auth/src/JWT.ts:17-118](), [packages/auth/src/Hash.ts:1-31]()

---

## Email and Password Authentication

Email/password authentication validates format, enforces password minimums, hashes passwords before storage, and issues JWT tokens on success.

### Registration Flow

`POST /auth/register` accepts a JSON body with `email` and `password`. Validation is performed by `isValidEmail()` and `isValidPassword()` (private helpers in `auth.ts`). If an `Authorization: Bearer` header is present, the existing token is verified and passed as `options.upgradingToken` to `onRegisterWithEmailAndPassword`, enabling anonymous-to-registered account upgrades.

**Diagram: `POST /auth/register` Sequence**

```mermaid
sequenceDiagram
    participant Client
    participant "POST /auth/register"
    participant isValidEmail["isValidEmail()"]
    participant onFindUserByEmail
    participant isValidPassword["isValidPassword()"]
    participant "Hash.make()"
    participant onRegisterWithEmailAndPassword
    participant "JWT.sign()"
    participant onSendEmailConfirmation

    Client->>"POST /auth/register": "{ email, password, options? }"
    "POST /auth/register"->>isValidEmail: "validate format"
    isValidEmail-->>"POST /auth/register": "fail: 400 email_malformed"
    "POST /auth/register"->>onFindUserByEmail: "check duplicate"
    onFindUserByEmail-->>"POST /auth/register": "fail: 401 email_already_in_use"
    "POST /auth/register"->>isValidPassword: "length >= 6"
    isValidPassword-->>"POST /auth/register": "fail: 400 password_too_short"
    "POST /auth/register"->>"Hash.make()": "hash plaintext password"
    "Hash.make()"-->>"POST /auth/register": "hashed password"
    "POST /auth/register"->>onRegisterWithEmailAndPassword: "(email, hashedPassword, options)"
    "POST /auth/register"->>onFindUserByEmail: "re-fetch created user"
    "POST /auth/register"->>"JWT.sign()": "sign user object"
    "JWT.sign()"-->>"POST /auth/register": "token"
    "POST /auth/register"->>onSendEmailConfirmation: "(optional) send confirmation"
    "POST /auth/register"->>Client: "{ user, token }"
```

**Validation Rules:**

| Check | Rule |
|-------|------|
| Email format | `isValidEmail()`: regex `/^[^\s@]+@[^\s@]+\.[a-z]{2,}$/i` |
| Password length | `isValidPassword()`: minimum 6 characters |
| Duplicate email | `onFindUserByEmail` must return `null` |

The `password` field is deleted from the user object before it is included in the JWT payload.

Sources: [packages/auth/src/auth.ts:214-283](), [packages/auth/src/auth.ts:413-419]()

### Login Flow

`POST /auth/login` hashes the incoming password using `Hash.make()` and compares it with the stored hash returned by `onFindUserByEmail`. The `password` field is deleted from the user object before it is signed into the JWT.

**Diagram: `POST /auth/login` Sequence**

```mermaid
sequenceDiagram
    participant Client
    participant "POST /auth/login"
    participant isValidEmail["isValidEmail()"]
    participant onFindUserByEmail
    participant "Hash.make()"
    participant "JWT.sign()"

    Client->>"POST /auth/login": "{ email, password }"
    "POST /auth/login"->>isValidEmail: "validate format"
    isValidEmail-->>"POST /auth/login": "fail: 401 email_malformed"
    "POST /auth/login"->>onFindUserByEmail: "find user"
    onFindUserByEmail-->>"POST /auth/login": "user or null"
    "POST /auth/login"->>"Hash.make()": "hash input password"
    "Hash.make()"-->>"POST /auth/login": "hash string"
    "POST /auth/login"->>"POST /auth/login": "compare: user.password === hash"
    "POST /auth/login">>"POST /auth/login": "fail: 401 invalid_credentials"
    "POST /auth/login"->>Client: "{ user (no password), token }"
```

Sources: [packages/auth/src/auth.ts:199-217]()

### Email Confirmation (Optional)

When `onSendEmailConfirmation` is set, the registration handler reads `html/address-confirmation-email.html`, replaces the `[LINK]` placeholder with a URL of the form `{auth.backend_url}{auth.prefix}/confirm-email?token={jwt}`, and passes the resulting HTML string to the callback.

`GET /auth/confirm-email?token={jwt}` verifies the token, extracts `email`, calls `onEmailConfirmed(email)`, then redirects to `/auth/confirm-email?success=...`. On error it redirects to `/auth/confirm-email?error=...`. Visiting with `?success` or `?error` query parameters renders `html/address-confirmation.html` directly.

Sources: [packages/auth/src/auth.ts:268-301](), [packages/auth/src/auth.ts:54-61]()

---

## Anonymous Authentication

`POST /auth/anonymous` accepts an optional JSON body `{ options: {} }`. If `onRegisterAnonymously` is defined in `auth.settings`, it is called with the options and its return value becomes the user object. Otherwise, a default object is generated inline.

**Diagram: `POST /auth/anonymous` — `auth.ts` Logic**

```mermaid
flowchart LR
    A["POST /auth/anonymous"] --> B{"auth.settings.onRegisterAnonymously\ndefined?"}
    B -->|"Yes"| C["onRegisterAnonymously(options)"]
    B -->|"No"| D["generateId(21) from @colyseus/core"]
    D --> E["{...options, id: undefined,\nanonymousId, anonymous: true}"]
    C --> F["onGenerateToken(user)"]
    E --> F
    F --> G["{ user, token }"]
```

**Default anonymous user shape** (when `onRegisterAnonymously` is absent):

| Field | Value |
|-------|-------|
| `id` | `undefined` |
| `anonymousId` | 21-char string from `generateId(21)` |
| `anonymous` | `true` |
| `...options` | Any fields passed in `req.body.options` |

Sources: [packages/auth/src/auth.ts:306-323]()

### Upgrading Anonymous Users to Registered Accounts

When `POST /auth/register` receives an `Authorization: Bearer {token}` header, the handler calls `JWT.verify(token)` and attaches the decoded payload as `options.upgradingToken` before calling `onRegisterWithEmailAndPassword`. The type `MayHaveUpgradeToken` on the options parameter signals this pattern.

```
options.upgradingToken  →  decoded anonymous JWT payload
```

Developers can use this inside `onRegisterWithEmailAndPassword` to migrate anonymous game data to the new account.

Sources: [packages/auth/src/auth.ts:245-258](), [packages/auth/src/auth.ts:12](), [packages/auth/test/Auth.test.ts:90-111]()

---

## Password Reset Flow

The password reset flow spans three endpoints and uses `matchMaker.presence` for one-time token invalidation.

### Forgot Password Request

`POST /auth/forgot-password` requires both `onForgotPassword` and `onResetPassword` to be set (fails with a 401 error otherwise). It calls `onFindUserByEmail`, generates a JWT via `JWT.sign({ email }, { expiresIn: "30m" })`, reads `html/reset-password-email.html`, replaces the `[LINK]` placeholder, and passes the result to `onForgotPassword`.

The token expiry period is controlled by `RESET_PASSWORD_TOKEN_EXPIRATION_MINUTES = 30` at [packages/auth/src/auth.ts:63]().

**Diagram: Password Reset — Three-Endpoint Flow**

```mermaid
sequenceDiagram
    participant Client
    participant "POST /auth/forgot-password"
    participant onFindUserByEmail
    participant "JWT.sign()"
    participant onForgotPassword
    participant "GET /auth/reset-password"
    participant "POST /auth/reset-password"
    participant "JWT.verify()"
    participant "matchMaker.presence"
    participant "Hash.make()"
    participant onResetPassword

    Client->>"POST /auth/forgot-password": "{ email }"
    "POST /auth/forgot-password"->>onFindUserByEmail: "lookup user"
    onFindUserByEmail-->>"POST /auth/forgot-password": "fail: 401 email_not_found"
    "POST /auth/forgot-password"->>"JWT.sign()": "{ email }, expiresIn: 30m"
    "JWT.sign()"-->>"POST /auth/forgot-password": "reset token"
    "POST /auth/forgot-password"->>onForgotPassword: "(email, html, resetLink)"
    "POST /auth/forgot-password"->>Client: "true"

    Client->>"GET /auth/reset-password": "?token=xxx"
    "GET /auth/reset-password"->>Client: "HTML form (reset-password-form.html)"

    Client->>"POST /auth/reset-password": "{ token, password }"
    "POST /auth/reset-password"->>"JWT.verify()": "verify token"
    "JWT.verify()"-->>"POST /auth/reset-password": "fail: redirect with error"
    "POST /auth/reset-password"->>"matchMaker.presence": "get(reset-password:token)"
    "matchMaker.presence"-->>"POST /auth/reset-password": "fail: token_already_used"
    "POST /auth/reset-password"->>"Hash.make()": "hash new password"
    "POST /auth/reset-password"->>onResetPassword: "(email, hashedPassword)"
    "POST /auth/reset-password"->>"matchMaker.presence": "setex(reset-password:token, 1, 30m)"
    "POST /auth/reset-password"->>Client: "redirect ?success=..."
```

Sources: [packages/auth/src/auth.ts:325-408](), [packages/auth/src/auth.ts:63]()

### Reset Password Form and Submission

`GET /auth/reset-password?token={jwt}` reads `html/reset-password-form.html`, replaces `[ACTION]` with `{auth.prefix}/reset-password` and `[TOKEN]` with the token string, and sends the resulting HTML.

`POST /auth/reset-password` uses `express.urlencoded` body parsing and performs:
1. `JWT.verify(token)` — rejects expired/invalid tokens
2. `matchMaker.presence.get("reset-password:" + token)` — rejects already-used tokens
3. `isValidPassword(password)` — minimum 6 characters
4. `Hash.make(password)` — hashes the new password
5. `onResetPassword(email, hashedPassword)` — persists the change
6. `matchMaker.presence.setex("reset-password:" + token, "1", 60 * 30)` — invalidates the token

All errors redirect back to the form with `?error=...`. Success redirects to `?success=...`.

Sources: [packages/auth/src/auth.ts:359-408]()

---

## Password Hashing — `Hash` Class

`Hash` is defined in [packages/auth/src/Hash.ts:1-31](). It is a static class with a pluggable algorithm registry.

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `Hash.algorithm` | `string` | `"scrypt"` | Active algorithm key |
| `Hash.algorithms` | `{[id: string]: function}` | `{sha1, scrypt}` | Registered algorithm implementations |
| `Hash.make(password, salt?)` | `Promise<string>` | — | Hash using `Hash.algorithms[Hash.algorithm]` |
| `process.env.AUTH_SALT` | `string` | `"## SALT ##"` | Default salt if not passed explicitly |

**Diagram: `Hash.make()` Dispatch — `packages/auth/src/Hash.ts`**

```mermaid
flowchart LR
    A["Hash.make(password, salt)"] --> B{"Hash.algorithm"}
    B -->|"'sha1'"| C["crypto.createHash('sha1')\n.update(password+salt)\n.digest('hex')\nsync"]
    B -->|"'scrypt'"| D["crypto.scrypt(password, salt, 64)\nasync callback → hex string"]
    C --> E["hex string"]
    D --> E
```

The default algorithm is `"scrypt"`. SHA-1 is available via `Hash.algorithm = "sha1"` but is not recommended for production.

To replace hashing entirely, provide `onHashPassword` in `AuthSettings`. The default `onHashPassword` is `async (password) => Hash.make(password)`.

Sources: [packages/auth/src/Hash.ts:1-31](), [packages/auth/src/auth.ts:50](), [packages/auth/test/Auth.test.ts:155-163]()

---

## Configuration and Setup

### Initializing Authentication Routes

The `auth.routes()` function returns an Express Router that must be mounted on the server. The function accepts an `AuthSettings` object containing callback implementations.

**Basic Setup Example:**

```typescript
import express from 'express';
import { auth } from '@colyseus/auth';

const app = express();

app.use(auth.prefix, auth.routes({
  onFindUserByEmail: async (email) => {
    // Query database
    return userDatabase.findByEmail(email);
  },
  
  onRegisterWithEmailAndPassword: async (email, password, options) => {
    // Create user
    await userDatabase.create({ email, password });
    return userDatabase.findByEmail(email);
  },
  
  // Optional callbacks
  onRegisterAnonymously: async (options) => {
    return userDatabase.createAnonymous(options);
  },
  
  onForgotPassword: async (email, html, resetLink) => {
    await emailService.send(email, 'Password Reset', html);
    return true;
  },
  
  onResetPassword: async (email, newPassword) => {
    await userDatabase.updatePassword(email, newPassword);
  }
}));
```

**Sources:** [packages/auth/src/auth.ts:131-410](), [packages/auth/test/Auth.test.ts:32-49]()

### Route Prefix Configuration

By default, all authentication endpoints are prefixed with `/auth`. This can be customized:

```typescript
auth.prefix = "/api/auth";  // Changes prefix before mounting router
```

**Default Endpoint Paths:**

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/auth/login` | POST | Email/password login |
| `/auth/register` | POST | Email/password registration |
| `/auth/anonymous` | POST | Anonymous sign-in |
| `/auth/forgot-password` | POST | Request password reset |
| `/auth/reset-password` | GET | Render reset form |
| `/auth/reset-password` | POST | Submit new password |
| `/auth/confirm-email` | GET | Verify email address |
| `/auth/userdata` | GET | Get user from token (protected) |

**Sources:** [packages/auth/src/auth.ts:128](), [packages/auth/src/auth.ts:180]()

### Backend URL Configuration

The `auth.backend_url` property is auto-detected from the first incoming request. This URL is used to construct callback URLs for email confirmation and OAuth flows. For security in production, explicitly set this value:

```typescript
auth.backend_url = "https://api.example.com";
```

**Sources:** [packages/auth/src/auth.ts:69](), [packages/auth/src/auth.ts:143-151]()

### HTML Templates

The system loads HTML templates from two possible locations:
1. `{cwd}/html/` - Project directory
2. `{package}/html/` - Package installation directory

**Required Templates:**

| Template | Purpose |
|----------|---------|
| `address-confirmation-email.html` | Email verification message |
| `reset-password-email.html` | Password reset request message |
| `reset-password-form.html` | Password entry form |

Templates use `[LINK]` placeholders that are replaced with actual URLs. Templates also support `[ACTION]` and `[TOKEN]` placeholders for form rendering.

**Sources:** [packages/auth/src/auth.ts:54-61](), [packages/auth/src/auth.ts:271](), [packages/auth/src/auth.ts:346](), [packages/auth/src/auth.ts:363]()

---

# Page: JWT and Token Management

# JWT and Token Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/auth/CHANGELOG.md
- packages/auth/package.json
- packages/auth/src/Hash.ts
- packages/auth/src/JWT.ts
- packages/auth/src/auth.ts
- packages/auth/src/index.ts
- packages/auth/src/oauth.ts
- packages/auth/test/Auth.test.ts
- packages/auth/test/Authentication.test.ts
- packages/auth/test/Middleware.test.ts

</details>



This page documents the JWT signing/verification utilities, the `JWTAuthMiddleware`, and the `Hash` password utility provided by the `@colyseus/auth` package ([packages/auth/package.json:1-70]()). It covers how tokens are created, verified, and invalidated across the lifecycle of authentication flows.

For the higher-level authentication flows that consume these utilities (email/password registration, anonymous sign-in, OAuth), see [Authentication Methods](#7.1) and [OAuth Integration](#7.3). For how authenticated data flows into room joins via `onAuth`, see [Room-Level Authentication](#7.4).

---

## The `JWT` Object

The `JWT` object is the central API for all token operations. It is defined in [packages/auth/src/JWT.ts:17-118]() and exported from [packages/auth/src/index.ts:30]().

### Settings

[packages/auth/src/JWT.ts:18-30]()

| Property | Type | Default | Description |
|---|---|---|---|
| `JWT.settings.secret` | `jsonwebtoken.Secret` | `undefined` | The HMAC secret used to sign and verify tokens. Falls back to `process.env.JWT_SECRET`. |
| `JWT.settings.verify.algorithms` | `string[]` | `['HS256']` | List of accepted algorithms. The **first** entry is used when signing new tokens. |

The secret is resolved lazily by `getJWTSecret()` [packages/auth/src/JWT.ts:120-128](). If `JWT.settings.secret` is not set and `JWT_SECRET` is not in the environment, an error is printed to the console.

---

### Methods

**Token diagram: `JWT` object method signatures**

```mermaid
classDiagram
    class JWT {
        +settings: JWTSettings
        +sign(payload, options?) Promise~string~
        +verify~T~(token, options?) Promise~T~
        +decode(token) JwtPayload|null
        +middleware~T~(options?) JWTAuthMiddleware~T~
    }
    class JWTSettings {
        +secret: jsonwebtoken.Secret
        +verify: VerifyOptions
    }
    JWT --> JWTSettings
```

Sources: [packages/auth/src/JWT.ts:17-118]()

#### `JWT.sign(payload, options?)`

[packages/auth/src/JWT.ts:32-43]()

Wraps `jsonwebtoken.sign` as a `Promise<string>`. Uses `JWT.settings.verify.algorithms[0]` as the signing algorithm unless overridden in `options`.

```
JWT.sign({ id: 1, email: "user@example.com" })
// returns Promise<string> — a signed JWT
```

#### `JWT.verify<T>(token, options?)`

[packages/auth/src/JWT.ts:45-52]()

Wraps `jsonwebtoken.verify` as a `Promise<T>`. Rejects if the token is expired, tampered with, or signed with an unacceptable algorithm. Uses `JWT.settings.verify` as the default options.

#### `JWT.decode(token)`

[packages/auth/src/JWT.ts:57]()

A direct re-export of `jsonwebtoken.decode`. Returns the decoded payload **without** verifying the signature. Use only when you need to inspect a token without trusted verification (e.g., to extract an expiry for UI display).

---

## `JWTAuthMiddleware` — Dual-Framework Middleware

The `JWT.middleware()` factory function [packages/auth/src/JWT.ts:74-117]() produces a single callable that works as both an **Express** middleware and a **better-call** middleware. It is exposed on `auth.middleware` [packages/auth/src/auth.ts:137]().

**How the dispatch works:**

```mermaid
flowchart TD
    caller["caller invokes middleware(...)"]
    check{"arguments.length === 3?"}
    express["Express path\n(req, res, next)\nuses expressjwt()"]
    bettercall["better-call path\n(ctx)\nuses createMiddleware()"]
    expressResult["sets req.auth = decoded payload"]
    bettercallResult["returns { auth: decoded payload }\ninto ctx.context.auth"]

    caller --> check
    check -- "yes" --> express --> expressResult
    check -- "no" --> bettercall --> bettercallResult
```

Sources: [packages/auth/src/JWT.ts:74-117]()

### Express Usage

```
app.get("/protected_route", auth.middleware(), (req, res) => {
  // req.auth contains the decoded JWT payload
});
```

The decoded payload is written to `req.auth` by the underlying `express-jwt` library.

### better-call Usage

```
const protectedRoute = createEndpoint("/protected-route", {
  method: "GET",
  use: [auth.middleware()],
}, async (ctx) => {
  // ctx.context.auth contains the decoded JWT payload
});
```

The middleware calls `JWT.verify()` directly, reads the `Authorization: Bearer <token>` header, and injects `{ auth: decoded }` into the better-call context. An `APIError(401, ...)` is thrown on failure.

### Type Safety

The `JWTAuthMiddleware<T>` type [packages/auth/src/JWT.ts:12-15]() is generic over `T` (defaults to `JwtPayload`), so you can parameterize the shape of the decoded token:

```
auth.middleware<{ id: number; email: string }>()
```

---

## Token Lifecycle in Auth Flows

The diagram below maps each HTTP route in `auth.routes()` to the JWT operations it performs.

**Auth route → JWT operations map**

```mermaid
flowchart LR
    subgraph "POST /auth/login"
        login_find["onFindUserByEmail()"]
        login_hash["Hash.make(password)"]
        login_sign["JWT.sign(user) via onGenerateToken"]
        login_find --> login_hash --> login_sign
    end

    subgraph "POST /auth/register"
        reg_verify["JWT.verify(upgradingToken)\n(optional Bearer header)"]
        reg_register["onRegisterWithEmailAndPassword()"]
        reg_sign["JWT.sign(user) via onGenerateToken"]
        reg_verify --> reg_register --> reg_sign
    end

    subgraph "POST /auth/anonymous"
        anon_register["onRegisterAnonymously()\nor generate anonymousId"]
        anon_sign["JWT.sign(user) via onGenerateToken"]
        anon_register --> anon_sign
    end

    subgraph "POST /auth/forgot-password"
        forgot_sign["JWT.sign({ email })\nexpiresIn: 30m"]
    end

    subgraph "POST /auth/reset-password"
        reset_verify["JWT.verify(token)"]
        reset_presence["Presence.get('reset-password:' + token)\nblacklist check"]
        reset_setex["Presence.setex('reset-password:' + token)\nblacklist for 30m"]
        reset_verify --> reset_presence --> reset_setex
    end

    subgraph "GET /auth/confirm-email"
        confirm_verify["JWT.verify(token)"]
        confirm_callback["onEmailConfirmed(email)"]
        confirm_verify --> confirm_callback
    end
```

Sources: [packages/auth/src/auth.ts:213-426]()

### Token Upgrading (Anonymous → Registered)

When a client with an existing anonymous JWT registers a full account, the `POST /auth/register` endpoint checks for a `Authorization: Bearer <token>` header [packages/auth/src/auth.ts:268-272](). If present, it calls `JWT.verify()` and attaches the decoded payload as `options.upgradingToken` before calling `onRegisterWithEmailAndPassword`. This lets the application merge anonymous session data into the new account.

### Password Reset Token Blacklisting

Password reset uses a short-lived JWT (30-minute expiry) and a Presence-backed blacklist to guarantee single-use [packages/auth/src/auth.ts:397-426]():

1. `POST /auth/forgot-password`: calls `JWT.sign({ email }, { expiresIn: "30m" })` and emails the reset link.
2. `POST /auth/reset-password`: calls `JWT.verify(token)` to validate it, then checks `matchMaker.presence?.get("reset-password:" + token)` for prior use.
3. On success, calls `matchMaker.presence?.setex("reset-password:" + token, "1", 60 * 30)` to blacklist the token for 30 minutes.

This relies on the `Presence` interface (see [Presence System](#6.1)). In a multi-process deployment, `RedisPresence` ensures the blacklist is shared across all processes.

---

## `Hash` — Password Hashing Utility

The `Hash` class [packages/auth/src/Hash.ts:6-30]() provides pluggable password hashing used throughout the login and registration flows.

| Property | Type | Default | Description |
|---|---|---|---|
| `Hash.algorithm` | `string` | `"scrypt"` | Active algorithm key. |
| `Hash.algorithms` | `object` | `{ sha1, scrypt }` | Map of algorithm name → hash function. |

### `Hash.make(password, salt?)`

[packages/auth/src/Hash.ts:26-28]()

Hashes a password using the active algorithm. The default salt is `process.env.AUTH_SALT ?? "## SALT ##"`. Always set `AUTH_SALT` in production via environment variable.

**Algorithm comparison:**

| Algorithm | Implementation | Notes |
|---|---|---|
| `"scrypt"` | `crypto.scrypt` (64-byte key) | Default. Memory-hard, resistant to GPU attacks. |
| `"sha1"` | `crypto.createHash("sha1")` | Legacy. Suitable for testing only. |
| custom | any `(password, salt) => Promise<string>` | Add to `Hash.algorithms` map. |

To override the algorithm at runtime:

```
Hash.algorithm = "sha1";  // switch to SHA1 (testing only)
```

Custom algorithms can be added by inserting a function into `Hash.algorithms`:

```
Hash.algorithms["argon2"] = async (password, salt) => { ... };
Hash.algorithm = "argon2";
```

Sources: [packages/auth/src/Hash.ts:1-30]()

---

## Environment Variables

| Variable | Used by | Purpose |
|---|---|---|
| `JWT_SECRET` | `getJWTSecret()` in `JWT.ts` | HMAC secret for signing/verifying tokens. Required in production. |
| `AUTH_SALT` | `Hash.make()` in `Hash.ts` | Salt appended to passwords before hashing. Defaults to a placeholder string. |

Both variables should be set before any auth routes are mounted. See [Environment Configuration](#8.5) for the full environment loading pipeline.

---

## Package Exports

The following are exported from `@colyseus/auth` [packages/auth/src/index.ts:1-31]():

| Export | Type | Source file |
|---|---|---|
| `JWT` | object | `src/JWT.ts` |
| `JwtPayload` | type | `jsonwebtoken` (re-exported) |
| `Jwt` | type | `jsonwebtoken` (re-exported) |
| `Hash` | class | `src/Hash.ts` |
| `auth` | object | `src/auth.ts` |
| `AuthSettings` | type | `src/auth.ts` |
| `ParseTokenCallback` | type | `src/auth.ts` |
| `GenerateTokenCallback` | type | `src/auth.ts` |
| `HashPasswordCallback` | type | `src/auth.ts` |

Sources: [packages/auth/src/index.ts:1-31]()

---

# Page: OAuth Integration

# OAuth Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/auth/CHANGELOG.md
- packages/auth/package.json
- packages/auth/src/Hash.ts
- packages/auth/src/JWT.ts
- packages/auth/src/auth.ts
- packages/auth/src/index.ts
- packages/auth/src/oauth.ts
- packages/auth/test/Auth.test.ts
- packages/auth/test/Authentication.test.ts
- packages/auth/test/Middleware.test.ts

</details>



This page covers the OAuth integration subsystem within the `@colyseus/auth` package: the `oauth` object, how to register providers, the session storage mechanism, the `grant` library integration, and the end-to-end OAuth callback flow. For JWT token management and the `auth.middleware()` function see [7.2](#7.2). For how the authenticated user is exposed inside a room see [7.4](#7.4). For general auth setup including email/password flows see [7.1](#7.1).

---

## Overview

OAuth support in `@colyseus/auth` is built on top of the [`grant`](https://github.com/simov/grant) library, which handles the OAuth 1.0 / OAuth 2.0 / OpenID Connect handshake for hundreds of providers. The `oauth` object (defined in [packages/auth/src/oauth.ts:57-244]()) acts as a thin configuration layer over `grant`, exposes an Express router, and produces a JWT token on successful authentication.

**Key design points:**

- Sessions required by the OAuth handshake are stored in `express-session`, backed by Redis (via `connect-redis`) when a Redis `Presence` instance is detected, or in memory otherwise.
- The final response is delivered to the client browser via `window.opener.postMessage`, making it suitable for popup-based OAuth flows.
- The `oauth` object is exposed as `auth.oauth` so it can be configured alongside other auth settings.

---

## The `oauth` Object

Defined in [packages/auth/src/oauth.ts:57-244](), the `oauth` object is the single point of configuration for all OAuth functionality.

| Property / Method | Type | Description |
|---|---|---|
| `oauth.defaults` | `GrantProvider` | Default configuration passed to `grant`. Sets `transport: "session"`, `state: true`, `response: ["tokens", "raw", "profile"]`, and `dynamic: ['origin']`. |
| `oauth.prefix` | `string` | Route prefix for OAuth routes. Default: `"/provider"`. Combined with `auth.prefix` at mount time. |
| `oauth.providers` | `Record<OAuthProviderName, OAuthProviderConfig>` | Map of registered providers. Populated via `addProvider()`. |
| `oauth.addProvider(id, config)` | `function` | Register a provider. See [packages/auth/src/oauth.ts:81-83](). |
| `oauth.onCallback(fn)` | `function` | Set the callback invoked after successful OAuth. See [packages/auth/src/oauth.ts:88-90](). |
| `oauth.routes(callback?)` | `function` → `Router` | Build and return the Express `Router`. See [packages/auth/src/oauth.ts:97-224](). |
| `oauth.transformProfileData(raw)` | `function` | Normalizes profile payloads from providers that return arrays (e.g. Twitch). See [packages/auth/src/oauth.ts:231-244](). |

Sources: [packages/auth/src/oauth.ts:57-244]()

---

## Adding Providers

`oauth.addProvider()` registers a provider by its canonical name (a value from the `OAuthProviderName` union type defined at [packages/auth/src/oauth.ts:13]()) and an `OAuthProviderConfig` object.

**`OAuthProviderConfig` fields:**

| Field | Required | Description |
|---|---|---|
| `key` | Yes | `consumer_key` or `client_id` of your OAuth app. |
| `secret` | Yes | `consumer_secret` or `client_secret` of your OAuth app. |
| `scope` | No | Array of OAuth scopes to request. |
| `nonce` | No | Generate a random nonce string (OpenID Connect only). |
| `custom_params` | No | Additional authorization parameters. |
| `callback` | No | Override redirect URI (relative or absolute). |
| `response` | No | Array of `'tokens' \| 'raw' \| 'jwt' \| 'profile'` to include in the grant session response. |

Providers are stored in `oauth.providers` and the router validates each incoming `/:providerId` against this map before handing off to `grant`.

Sources: [packages/auth/src/oauth.ts:14-49](), [packages/auth/src/oauth.ts:81-83]()

---

## The `OAuthProviderCallback`

The callback registered via `oauth.onCallback()` is the application's integration point. It receives the OAuth provider response and must return a user object that will be encoded into a JWT.

```
OAuthProviderCallback = (data: GrantSession['response'] & MayHaveUpgradeToken, provider: OAuthProviderName) => Promise<unknown>
```

`data` contains:

- `data.profile` — normalized profile data from the provider (after `transformProfileData`)
- `data.raw` — raw provider response
- `data.tokens` — access/refresh tokens
- `data.upgradingToken` — decoded JWT of a previously authenticated user, present when the OAuth flow was initiated with an existing token (anonymous-to-registered upgrade)

The return value of this callback is passed to `auth.settings.onGenerateToken()` to produce the final JWT token sent to the client.

Sources: [packages/auth/src/oauth.ts:51-55](), [packages/auth/src/oauth.ts:183-220]()

---

## Session Storage

OAuth requires server-side sessions to store the OAuth state across the redirect. The `oauth.routes()` function waits for `matchMaker.onReady` and then auto-detects whether a Redis `Presence` instance is available.

**Session storage decision:**

```mermaid
flowchart TD
    A["oauth.routes() called"] --> B["matchMaker.onReady resolves"]
    B --> C{"matchMaker.presence['pub'] exists?"}
    C -- "Yes (RedisPresence)" --> D["new RedisStore({ client: presence.pub })"]
    C -- "No (LocalPresence)" --> E["undefined store (in-memory)"]
    D --> F["session({ store: RedisStore, ... })"]
    E --> G["session({ store: undefined, ... })"]
    F --> H["router.use(sessionMiddleware)"]
    G --> H
```

The `SESSION_SECRET` environment variable is used as the session secret passed to `express-session`.

Sources: [packages/auth/src/oauth.ts:102-116]()

---

## Route Structure

`oauth.routes()` returns an Express `Router` that handles the full OAuth handshake. When mounted via `auth.routes()`, the prefix is `{auth.prefix}{oauth.prefix}` (e.g. `/auth/provider`).

**Routes registered inside `oauth.routes()`:**

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/:providerId` | Validates that the provider is configured; passes to `grant` middleware or returns a helpful error message in development. |
| `GET` | `/:providerId/callback` | Reads `session.grant.response`, calls `oAuthProviderCallback`, generates JWT, and sends `postMessage` response to the opener window. |

**`grant` middleware** is mounted via `router.use(grant.default.express(config))` where `config` is assembled from `oauth.defaults` and `oauth.providers`. The prefix from `oauth.prefix` is embedded in this config.

**Dynamic origin injection** is handled by a middleware that sets `res.locals.grant.dynamic.origin` from `oauth.defaults.origin` or `auth.backend_url` on each request. This supports environments where the origin is auto-detected from the first request rather than being statically configured.

Sources: [packages/auth/src/oauth.ts:122-182]()

---

## End-to-End OAuth Callback Flow

**OAuth Flow Sequence Diagram:**

```mermaid
sequenceDiagram
    participant "Client Browser" as Client
    participant "Express Router (oauth.routes)" as Router
    participant "grant middleware" as Grant
    participant "OAuth Provider" as Provider
    participant "oAuthProviderCallback" as AppCallback
    participant "auth.settings.onGenerateToken" as TokenGen

    Client->>Router: "GET /:providerId"
    Router->>Router: "Validate provider in oauth.providers"
    Router->>Grant: "next() - hand off to grant"
    Grant->>Provider: "Redirect to provider auth URL"
    Provider->>Grant: "Redirect to /:providerId/callback"
    Grant->>Router: "Populate session.grant.response"
    Router->>Router: "Check session.grant.response.error"
    Router->>Router: "JWT.verify(session.grant.dynamic.token) if upgradingToken"
    Router->>Router: "oauth.transformProfileData(data.profile)"
    Router->>AppCallback: "oAuthProviderCallback(data, provider)"
    AppCallback-->>Router: "user object"
    Router->>TokenGen: "auth.settings.onGenerateToken(user)"
    TokenGen-->>Router: "JWT token string"
    Router->>Client: "window.opener.postMessage({ user, token }, '*')"
```

Sources: [packages/auth/src/oauth.ts:183-220]()

---

## Integration with `auth.routes()`

`auth.routes()` in [packages/auth/src/auth.ts:139-429]() acts as the outer router that optionally mounts the OAuth sub-router. The mounting condition and prefix composition are:

```mermaid
flowchart LR
    A["auth.routes(settings)"] --> B{"settings.onOAuthProviderCallback set?"}
    B -- "Yes" --> C["oauth.onCallback(settings.onOAuthProviderCallback)"]
    B -- "No" --> D["Skip OAuth mount"]
    C --> E["oauth.prefix = auth.prefix + oauth.prefix"]
    E --> F["router.use(oauth.prefix, oauth.routes())"]
```

- If `settings.onOAuthProviderCallback` is provided to `auth.routes()`, it is passed to `oauth.onCallback()` and the OAuth sub-router is mounted automatically.
- If OAuth providers have been registered via `oauth.addProvider()` without going through `auth.routes()`, you can call `oauth.routes()` independently and mount it yourself.

Sources: [packages/auth/src/auth.ts:186-197]()

---

## Supported Providers

The `OAuthProviderName` type at [packages/auth/src/oauth.ts:13]() is a union of all provider identifiers supported by the `grant` library. This includes (non-exhaustive):

| Category | Providers |
|---|---|
| Social | `facebook`, `twitter`, `instagram`, `tiktok`, `snapchat`, `discord`, `slack`, `reddit` |
| Developer | `github`, `gitlab`, `bitbucket`, `google`, `microsoft`, `apple` |
| Gaming | `twitch`, `battlenet`, `osu` |
| Cloud | `digitalocean`, `heroku`, `vercel`, `netlify`, `aws` |
| Enterprise | `okta`, `auth0`, `keycloak`, `onelogin`, `workos`, `cognito` |
| Music/Media | `spotify`, `soundcloud`, `deezer`, `vimeo`, `youtube` |

The full list is the `OAuthProviderName` union type which contains over 150 provider names.

Sources: [packages/auth/src/oauth.ts:13]()

---

## Component Relationships

**Module and dependency diagram:**

```mermaid
graph TD
    subgraph "@colyseus/auth"
        auth_ts["auth.ts\n(auth object)"]
        oauth_ts["oauth.ts\n(oauth object)"]
        JWT_ts["JWT.ts\n(JWT.sign / JWT.verify)"]
    end

    subgraph "npm dependencies"
        grant_lib["grant\n(OAuth handshake)"]
        express_session["express-session\n(session middleware)"]
        connect_redis["connect-redis\n(RedisStore)"]
    end

    subgraph "@colyseus/core"
        matchMaker["matchMaker\n(.presence, .onReady)"]
    end

    auth_ts -- "exposes oauth" --> oauth_ts
    auth_ts -- "mounts oauth.routes()" --> oauth_ts
    oauth_ts -- "grant.default.express(config)" --> grant_lib
    oauth_ts -- "session()" --> express_session
    oauth_ts -- "new RedisStore()" --> connect_redis
    oauth_ts -- "matchMaker.onReady\nmatchMaker.presence['pub']" --> matchMaker
    oauth_ts -- "JWT.verify(upgradingToken)" --> JWT_ts
    auth_ts -- "auth.settings.onGenerateToken" --> JWT_ts
```

Sources: [packages/auth/src/oauth.ts:1-12](), [packages/auth/src/auth.ts:1-10](), [packages/auth/package.json:50-57]()

---

## Environment Variables

| Variable | Used By | Purpose |
|---|---|---|
| `SESSION_SECRET` | `oauth.routes()` | Secret for `express-session`. |
| `JWT_SECRET` | `JWT.sign()` / `JWT.verify()` | Secret for signing tokens produced after OAuth success. |

Sources: [packages/auth/src/oauth.ts:111](), [packages/auth/src/JWT.ts:120-127]()

---

## Development vs. Production Behavior

When a request arrives for an unconfigured `/:providerId`:

- **Development** (`NODE_ENV !== "production"`): the router reads `oauth_help_urls.json` and renders an HTML page with a link to the provider's OAuth app registration page.
- **Production**: a plain text error message is returned.

Sources: [packages/auth/src/oauth.ts:124-163]()

---

# Page: Room-Level Authentication

# Room-Level Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/test/Integration.test.ts
- bundles/colyseus/test/Room.test.ts
- bundles/colyseus/test/RoomIntegration.test.ts
- bundles/colyseus/test/Server.test.ts
- bundles/colyseus/test/Stats.test.ts
- packages/auth/CHANGELOG.md
- packages/auth/package.json
- packages/auth/src/Hash.ts
- packages/auth/src/JWT.ts
- packages/auth/src/auth.ts
- packages/auth/src/index.ts
- packages/auth/src/oauth.ts
- packages/auth/test/Auth.test.ts
- packages/auth/test/Authentication.test.ts
- packages/auth/test/Middleware.test.ts
- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Protocol.ts
- packages/core/src/Room.ts
- packages/core/src/utils/Utils.ts

</details>



Room-level authentication provides fine-grained access control for individual room instances. This document covers the `Room.onAuth()` method (both static and instance variants), the `AuthContext` object, and authorization patterns for controlling client access to rooms.

For general authentication methods (email/password, anonymous, OAuth), see [Authentication Methods](#7.1). For JWT token generation and verification, see [JWT and Token Management](#7.2).

---

## Purpose and Scope

Room-level authentication allows you to implement custom authorization logic before clients join rooms. There are two authentication points in the connection lifecycle:

1. **Static `onAuth()` (Recommended)**: Called during HTTP matchmaking *before* WebSocket connection establishment
2. **Instance `onAuth()` (Legacy)**: Called after WebSocket connection *during* the join handshake

The static method is preferred because it validates credentials before allocating resources, while the instance method runs after the seat is reserved.

Sources: [packages/core/src/Room.ts:353-367](), [packages/core/src/MatchMaker.ts:767-776]()

---

## Authentication Flow Comparison

```mermaid
sequenceDiagram
    participant Client
    participant HTTP["HTTP Matchmaking"]
    participant Static["Room.onAuth() static"]
    participant WS["WebSocket Upgrade"]
    participant Instance["Room.onAuth() instance"]
    participant OnJoin["Room.onJoin()"]

    Note over Client,OnJoin: Static onAuth Flow (Recommended)
    Client->>HTTP: POST /matchmake/joinOrCreate
    HTTP->>Static: onAuth(token, options, context)
    alt Auth Success
        Static-->>HTTP: authData
        HTTP-->>Client: seat reservation
        Client->>WS: Connect with sessionId
        WS->>OnJoin: onJoin(client, options, authData)
    else Auth Failure
        Static-->>HTTP: throw Error / return false
        HTTP-->>Client: 401 Unauthorized
    end

    Note over Client,OnJoin: Instance onAuth Flow (Legacy)
    Client->>HTTP: POST /matchmake/joinOrCreate
    HTTP-->>Client: seat reservation
    Client->>WS: Connect with sessionId
    WS->>Instance: onAuth(client, options, context)
    alt Auth Success
        Instance-->>WS: authData
        WS->>OnJoin: onJoin(client, options, authData)
    else Auth Failure
        Instance-->>WS: throw Error / return false
        WS-->>Client: Close connection (401)
    end
```

**Static onAuth Advantages**:
- Rejects unauthorized clients before seat reservation
- Reduces server load from failed connections
- Cleaner error handling via HTTP responses

**Instance onAuth Limitations**:
- Seat is already reserved when auth runs
- WebSocket connection already established
- Room resources partially allocated

Sources: [packages/core/src/Room.ts:697-842](), [packages/core/src/MatchMaker.ts:171-211]()

---

## AuthContext Structure

The `AuthContext` object provides request metadata to authentication methods:

| Property | Type | Description |
|----------|------|-------------|
| `token` | `string` | JWT token from `Authorization: Bearer` header or `token` query parameter |
| `req` | `http.IncomingMessage` | Raw HTTP request object (for static onAuth) |
| `headers` | `object` | HTTP request headers |
| `ip` | `string` | Client IP address |

**Token Extraction**:
The token is automatically extracted from:
1. HTTP header: `Authorization: Bearer <token>`
2. Query parameter: `?token=<token>`

Sources: [packages/core/src/Transport.ts:21]()

---

## Static onAuth (Recommended)

### Method Signature

```typescript
static async onAuth(
  token: string,
  options: any,
  context: AuthContext
): Promise<unknown>
```

The static `onAuth()` method is called during HTTP matchmaking, *before* WebSocket connection establishment.

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `token` | `string` | JWT token extracted from request (may be undefined) |
| `options` | `any` | Client options passed to matchmaking methods |
| `context` | `AuthContext` | Request metadata (headers, IP, raw request) |

### Return Value

- **Success**: Return an object containing user data. This becomes `client.auth` in `onJoin()`
- **Failure**: Throw an error or return `false`/`null`/`undefined`

### Implementation Location

```mermaid
graph LR
    MatchMaker["MatchMaker"] --> callOnAuth["callOnAuth()"]
    callOnAuth --> RoomClass["Room Class"]
    RoomClass --> staticOnAuth["static onAuth()"]
    
    joinOrCreate["joinOrCreate()"] --> callOnAuth
    create["create()"] --> callOnAuth
    join["join()"] --> callOnAuth
    joinById["joinById()"] --> callOnAuth
```

The static `onAuth()` is invoked by `callOnAuth()` in the MatchMaker before seat reservation.

Sources: [packages/core/src/MatchMaker.ts:767-776](), [packages/core/src/MatchMaker.ts:171-221]()

### Example Pattern (Reference Only)

The integration tests demonstrate static authentication at [bundles/colyseus/test/Integration.test.ts:221-229]():

```typescript
// Test shows onAuth error rejection
matchMaker.defineRoomType('onauth', class _ extends Room {
  async onAuth(client: Client, options: any) {
    throw new Error("not_allowed");
  }
});
// Result: client.joinOrCreate('onauth') rejects with error
```

IP address validation example at [bundles/colyseus/test/Integration.test.ts:231-250]():

```typescript
// Access IP address from context
async onAuth(client: Client, options: any, context: AuthContext) {
  const ipAddress = context.ip;
  // Perform IP-based validation
  return true;
}
```

---

## Instance onAuth (Legacy)

### Method Signature

```typescript
public onAuth(
  client: Client<UserData, AuthData>,
  options: any,
  context: AuthContext
): any | Promise<any>
```

The instance `onAuth()` is called after WebSocket connection, during the join handshake.

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `client` | `Client` | Client instance with `sessionId` and connection reference |
| `options` | `any` | Client options passed to matchmaking methods |
| `context` | `AuthContext` | Request metadata (headers, IP, raw WebSocket upgrade request) |

### Return Value

- **Success**: Return user data object. This becomes `client.auth`
- **Failure**: Throw an error or return falsy value

### Execution Flow

```mermaid
graph TB
    subgraph "Room._onJoin()"
        A["Check seat reservation"] --> B["Clear reservation timeout"]
        B --> C{"onAuth != Room.prototype.onAuth?"}
        C -->|Yes| D["Execute onAuth()"]
        C -->|No| E["Skip authentication"]
        D -->|Success| F["client.auth = result"]
        D -->|Failure| G["Remove reservation<br/>Throw error"]
        F --> H["Add client to clients array"]
        E --> H
        H --> I["Execute onJoin()"]
    end
```

Sources: [packages/core/src/Room.ts:756-773]()

### Important: Priority Rules

When both static and instance `onAuth()` are defined:

1. **Static takes precedence**: Only static `onAuth()` executes
2. **Instance is ignored**: A warning is logged at room registration

This is enforced at [packages/core/src/MatchMaker.ts:389-396]():

```typescript
if (klass.prototype['onAuth'] !== Room.prototype['onAuth']) {
  if (klass['onAuth'] !== Room['onAuth']) {
    logger.info(`❌ "${roomName}"'s onAuth() defined at the instance level will be ignored.`);
  }
}
```

**Best Practice**: Use static `onAuth()` exclusively. The instance method exists for backward compatibility only.

---

## Authorization Patterns

### JWT Token Validation

When using `@colyseus/auth`, tokens are automatically included in `context.token`. Validate them in static `onAuth()`:

```typescript
import { JWT } from '@colyseus/auth';

static async onAuth(token: string, options: any, context: AuthContext) {
  if (!token) {
    throw new Error("missing_token");
  }
  
  // Verify JWT (see packages/auth/src/JWT.ts)
  const userData = await JWT.verify(token);
  
  // Perform additional checks
  if (userData.banned) {
    throw new Error("user_banned");
  }
  
  return userData;
}
```

Sources: [packages/auth/src/JWT.ts](), [packages/auth/src/auth.ts:188-194]()

### Role-Based Access Control

Filter room access by user roles:

```typescript
static async onAuth(token: string, options: any, context: AuthContext) {
  const userData = await JWT.verify(token);
  
  // Check user role for specific room types
  if (options.roomType === 'admin' && !userData.isAdmin) {
    throw new Error("insufficient_permissions");
  }
  
  return userData;
}
```

### IP-Based Restrictions

The `AuthContext.ip` field provides the client's IP address (demonstrated at [bundles/colyseus/test/Integration.test.ts:231-250]()):

```typescript
static async onAuth(token: string, options: any, context: AuthContext) {
  const clientIP = context.ip;
  
  // Implement IP whitelist/blacklist
  if (bannedIPs.includes(clientIP)) {
    throw new Error("ip_banned");
  }
  
  return { userId: "guest", ip: clientIP };
}
```

### Session ID Validation

For reconnection scenarios, validate the session:

```typescript
static async onAuth(token: string, options: any, context: AuthContext) {
  const userData = await JWT.verify(token);
  
  // For reconnection, validate sessionId matches
  if (options.sessionId) {
    if (!isValidSession(userData.userId, options.sessionId)) {
      throw new Error("invalid_session");
    }
  }
  
  return { ...userData, sessionId: options.sessionId };
}
```

Sources: [packages/core/src/Room.ts:426-459]()

---

## Error Handling

### Error Codes

Authentication errors use standard error codes from [packages/core/src/Protocol.ts:14]():

| Code | Constant | When Used |
|------|----------|-----------|
| 4212 | `AUTH_FAILED` | Authentication check failed |
| 4401 | `MATCHMAKE_EXPIRED` | Seat reservation expired |
| 4402 | `MATCHMAKE_UNHANDLED` | Unexpected matchmaking error |

### Static onAuth Errors

Errors thrown in static `onAuth()` are caught by the MatchMaker and returned as HTTP errors:

```mermaid
graph LR
    A["static onAuth()"] -->|throw Error| B["callOnAuth()"]
    B --> C["HTTP 401 Response"]
    C --> D["Client rejects promise"]
```

The error flow is handled at [packages/core/src/MatchMaker.ts:770-775]():

```typescript
const result = await roomClass['onAuth'](authContext.token, clientOptions, authContext)
if (!result) {
  throw new ServerError(ErrorCode.AUTH_FAILED, 'onAuth failed');
}
```

Sources: [packages/core/src/MatchMaker.ts:767-776]()

### Instance onAuth Errors

Errors in instance `onAuth()` close the WebSocket connection and clean up the seat reservation:

```mermaid
graph TB
    A["instance onAuth()"] -->|throw Error| B["_onJoin catch block"]
    B --> C["Remove seat reservation"]
    C --> D["_decrementClientCount()"]
    D --> E["Close WebSocket (401)"]
    E --> F["Client onLeave callback"]
```

The cleanup logic is at [packages/core/src/Room.ts:767-821]():

```typescript
try {
  client.auth = await this.onAuth(client, joinOptions, authContext);
  if (!client.auth) {
    throw new ServerError(ErrorCode.AUTH_FAILED, 'onAuth failed');
  }
} catch (e) {
  // remove seat reservation
  delete this.reservedSeats[sessionId];
  await this._decrementClientCount();
  throw e;
}
```

---

## Testing Authentication

The integration tests at [bundles/colyseus/test/Integration.test.ts:221-306]() demonstrate key authentication scenarios:

### Test: Error Rejection

```typescript
matchMaker.defineRoomType('onauth', class _ extends Room {
  async onAuth(client: Client, options: any) {
    throw new Error("not_allowed");
  }
});

await assert.rejects(async () => await client.joinOrCreate('onauth'));
```

### Test: Async onAuth with Early Disconnect

Validates that `onJoin()` is *not* called if the client disconnects during `onAuth()`:

```typescript
matchMaker.defineRoomType('async_onauth', class _ extends Room {
  async onAuth() {
    // Simulate slow auth (100ms)
    await new Promise(resolve => setTimeout(resolve, 100));
    return true;
  }
  onJoin() { onJoinCalled = true; }
  onLeave() { onLeaveCalled = true; }
});

// Client connects then immediately disconnects
const seat = await matchMaker.joinOrCreate('async_onauth', {});
const ws = new WebSocket(url);
ws.on("open", () => ws.close());

// Result: onJoinCalled === false, onLeaveCalled === false
```

### Test: maxClients Enforcement

Verifies that `maxClients` is respected even with async `onAuth()`:

```typescript
matchMaker.defineRoomType('async_onauth_maxclients', class _ extends Room {
  maxClients = 2;
  async onAuth() {
    return new Promise(resolve => setTimeout(() => resolve(true), 500));
  }
});

// Attempt to join 4 clients concurrently
await Promise.allSettled([
  client.joinOrCreate('async_onauth_maxclients', {}),
  client.joinOrCreate('async_onauth_maxclients', {}),
  client.joinOrCreate('async_onauth_maxclients', {}),
  client.joinOrCreate('async_onauth_maxclients', {}),
]);

// Result: room.clients.length === 2, roomsCreated === 2
```

Sources: [bundles/colyseus/test/Integration.test.ts:221-306]()

---

## Best Practices

### 1. Use Static onAuth

Always prefer static `onAuth()` over instance-level authentication:

```typescript
class GameRoom extends Room {
  // ✅ Good: Static authentication
  static async onAuth(token: string, options: any, context: AuthContext) {
    return await validateToken(token);
  }
  
  // ❌ Avoid: Instance authentication (legacy)
  async onAuth(client: Client, options: any, context: AuthContext) {
    return await validateToken(context.token);
  }
}
```

### 2. Fail Fast

Throw descriptive errors immediately for invalid credentials:

```typescript
static async onAuth(token: string, options: any, context: AuthContext) {
  if (!token) {
    throw new Error("authentication_required");
  }
  
  const user = await validateToken(token);
  if (!user) {
    throw new Error("invalid_token");
  }
  
  if (user.banned) {
    throw new Error("account_suspended");
  }
  
  return user;
}
```

### 3. Return Minimal Data

Only return data needed in the room lifecycle:

```typescript
static async onAuth(token: string, options: any, context: AuthContext) {
  const user = await getUserFromToken(token);
  
  // ✅ Return only essential fields
  return {
    userId: user.id,
    username: user.name,
    role: user.role
  };
  
  // ❌ Don't return sensitive data
  // password, email, private keys, etc.
}
```

### 4. Store Auth Data in client.auth

The return value from `onAuth()` becomes `client.auth` in `onJoin()` and other lifecycle methods:

```typescript
static async onAuth(token: string, options: any, context: AuthContext) {
  return { userId: 123, role: 'player' };
}

onJoin(client: Client, options: any, auth: any) {
  // auth parameter === client.auth === return value from onAuth()
  console.log(auth.userId);  // 123
  console.log(auth.role);     // 'player'
}
```

Sources: [packages/core/src/Room.ts:794-806]()

### 5. Handle Async Properly

Always use `async`/`await` for asynchronous operations:

```typescript
// ✅ Good: Properly awaited
static async onAuth(token: string, options: any, context: AuthContext) {
  const userData = await JWT.verify(token);
  const permissions = await checkPermissions(userData.userId);
  return { ...userData, permissions };
}

// ❌ Bad: Missing await
static async onAuth(token: string, options: any, context: AuthContext) {
  const userData = JWT.verify(token);  // Returns Promise, not data!
  return userData;
}
```

---

## Relationship to @colyseus/auth Package

The `@colyseus/auth` package ([packages/auth]()) provides HTTP routes for user registration and login, generating JWT tokens that can be validated in room-level authentication:

```mermaid
graph TB
    subgraph "Client Flow"
        A["POST /auth/register<br/>or /auth/login"] --> B["Receive JWT token"]
        B --> C["joinOrCreate with token"]
    end
    
    subgraph "@colyseus/auth"
        D["auth.routes()"] --> E["Generate JWT"]
        E --> F["Return token to client"]
    end
    
    subgraph "Room Authentication"
        G["Room.onAuth static"] --> H["JWT.verify(token)"]
        H --> I["Return user data"]
    end
    
    A --> D
    C --> G
```

**Integration Example**:

```typescript
// 1. Setup auth routes (packages/auth/src/auth.ts)
app.use('/auth', auth.routes({
  onRegisterWithEmailAndPassword: async (email, password) => {
    return await createUser(email, password);
  }
}));

// 2. Define room with authentication
server.define('game', class GameRoom extends Room {
  static async onAuth(token: string, options: any, context: AuthContext) {
    // Verify token generated by @colyseus/auth
    return await JWT.verify(token);
  }
});
```

Sources: [packages/auth/src/auth.ts:131-410](), [packages/auth/src/JWT.ts]()

---

## Summary

| Feature | Static onAuth | Instance onAuth |
|---------|---------------|-----------------|
| **Timing** | HTTP matchmaking (before WebSocket) | WebSocket join (after connection) |
| **Parameters** | `(token, options, context)` | `(client, options, context)` |
| **Resource Efficiency** | High (rejects before allocation) | Low (resources already allocated) |
| **Recommendation** | ✅ Preferred | ❌ Legacy only |
| **Client Access** | No `client` object | Has `client` object |
| **Error Handling** | HTTP 401 response | WebSocket close |

**Key Takeaway**: Use static `onAuth()` for all new implementations. It provides better performance, cleaner error handling, and prevents resource waste from unauthorized connection attempts.

Sources: [packages/core/src/Room.ts:353-367](), [packages/core/src/MatchMaker.ts:767-776](), [packages/core/src/Room.ts:697-842]()

---

# Page: Deployment and Operations

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/tools/package.json
- packages/tools/src/index.ts
- packages/tools/src/loadenv.ts

</details>



This page provides an operational overview of running a Colyseus server in production: how the server starts, how processes are managed, how configuration is loaded, and what tools are available for monitoring. The content here describes the top-level architecture of the `@colyseus/tools` package and how its components work together.

For implementation details of specific subsystems, see:
- [Server Initialization with listen()](#8.1) — the `listen()` function and `ConfigOptions`
- [PM2 and Process Management](#8.2) — zero-downtime reloads, `colyseus-system-boot`, `colyseus-post-deploy`
- [System Configuration and Tuning](#8.3) — `patchRate`, `maxClients`, `autoDispose`, etc.
- [Monitoring and Statistics](#8.4) — the `@colyseus/monitor` package
- [Environment Configuration](#8.5) — `.env` file loading order, `REDIS_URI`, `PORT`, etc.

For distributed architecture (Redis driver and presence setup), see [Distributed Architecture](#6).

---

## Role of `@colyseus/tools`

The `@colyseus/tools` package ([packages/tools/package.json]()) is the recommended entry point for production deployments. It handles:

| Concern | Mechanism |
|---|---|
| Environment variable loading | `loadenv.ts` runs at import time, before any server code |
| Server construction | `listen()` calls `buildServerFromOptions()` and `defineServer()` |
| Transport selection | `getTransport()` auto-detects Bun or uses `WebSocketTransport` |
| Multi-process port offsets | `NODE_APP_INSTANCE` added to base `PORT` |
| Unix socket (Colyseus Cloud) | `COLYSEUS_CLOUD` env triggers socket path instead of TCP port |
| Redis auto-configuration | `getColyseusCloudConfig()` adds `RedisDriver` + `RedisPresence` on multi-CPU hosts |
| Process manager notification | `process.send('ready')` after bind succeeds |

---

## Component Map

The diagram below maps the high-level operational concerns to the code entities that implement them.

**Startup and Configuration Component Map**

```mermaid
graph TD
  A["listen()
  packages/tools/src/index.ts"] --> B["buildServerFromOptions()"]
  A --> C["getTransport()"]
  A --> D["process.send('ready')"]

  B --> E["defineServer()
  @colyseus/core"]
  B --> F["getColyseusCloudConfig()"]

  F --> G["RedisDriver
  @colyseus/redis-driver"]
  F --> H["RedisPresence
  @colyseus/redis-presence"]

  C --> I["WebSocketTransport
  @colyseus/ws-transport"]
  C --> J["BunWebSockets
  @colyseus/bun-websockets"]

  K["loadenv.ts
  runs at import time"] --> L["/etc/environment"]
  K --> M[".env.NODE_ENV / .env"]
  K --> N[".env.cloud
  (COLYSEUS_CLOUD only)"]
  K --> O[".env.REGION.NODE_ENV
  (REGION only)"]

  P["ConfigOptions interface"] --> A
  P --> Q["initializeTransport callback"]
  P --> R["initializeExpress callback"]
  P --> S["initializeGameServer callback"]
  P --> T["beforeListen callback"]
```

Sources: [packages/tools/src/index.ts:1-283](), [packages/tools/src/loadenv.ts:1-69]()

---

## Startup Sequence

The following diagram shows the order in which things happen from process start to the server accepting connections.

**listen() Startup Sequence**

```mermaid
sequenceDiagram
  participant E as "loadenv.ts"
  participant L as "listen()"
  participant B as "buildServerFromOptions()"
  participant G as "getTransport()"
  participant D as "defineServer()"
  participant S as "Server.listen()"
  participant PM as "process.send('ready')"

  E->>E: "Load /etc/environment"
  E->>E: "Load .env.NODE_ENV / .env"
  E->>E: "Load .env.cloud (if COLYSEUS_CLOUD)"
  E->>E: "Load .env.REGION.NODE_ENV (if REGION)"
  L->>L: "Resolve port (PORT + NODE_APP_INSTANCE)"
  L->>B: "buildServerFromOptions(options, port)"
  B->>B: "getColyseusCloudConfig() if COLYSEUS_CLOUD"
  B->>G: "getTransport(options)"
  G->>G: "Select BunWebSockets or WebSocketTransport"
  B->>D: "defineServer({rooms, routes, transport, ...})"
  L->>L: "options.initializeGameServer(server)"
  L->>L: "matchMaker.onReady"
  L->>L: "options.beforeListen()"
  L->>S: "server.listen(socketPath or port)"
  S->>PM: "process.send('ready')"
```

Sources: [packages/tools/src/index.ts:97-164]()

---

## Deployment Environments

Colyseus supports three deployment configurations, each handled differently by `listen()`:

| Environment | Port / Socket | Redis Auto-Config | Process Notification |
|---|---|---|---|
| Local development | `PORT` env (default `2567`) | No | No |
| PM2 multi-process | `PORT + NODE_APP_INSTANCE` | No (configure manually) | `process.send('ready')` |
| Colyseus Cloud | Unix socket `/run/colyseus/<port>.sock` | Yes, if `cpus > 1` or `REDIS_URI` set | `process.send('ready')` |

When `COLYSEUS_CLOUD` is set, `listen()` forces port `2567` regardless of `PORT`, then converts it to a Unix socket path [packages/tools/src/index.ts:105-152]().

When `NODE_APP_INSTANCE` is non-zero (i.e., running under PM2 with `instances > 1`), the base port is incremented by the instance number so each process binds a unique TCP port [packages/tools/src/index.ts:113-114]().

---

## Key Environment Variables

| Variable | Default | Effect |
|---|---|---|
| `PORT` | `2567` | Base TCP port for the server |
| `NODE_APP_INSTANCE` | `0` | Added to `PORT` for multi-process offset |
| `NODE_ENV` | `development` | Controls which `.env` file is loaded |
| `COLYSEUS_CLOUD` | unset | Switches to Unix socket, enables Redis auto-config |
| `REDIS_URI` | unset | Redis connection string used by `RedisDriver` and `RedisPresence` |
| `REGION` | unset | Loads region-specific `.env.REGION.NODE_ENV` file |
| `APP_ROOT_PATH` | unset | Prefix path for locating `.env.cloud` on Colyseus Cloud |
| `SUBDOMAIN` / `SERVER_NAME` | unset | Used to construct `publicAddress` on Colyseus Cloud |
| `JWT_SECRET` | unset | Required by `@colyseus/auth` JWT signing |
| `AUTH_SALT` | unset | Required by `@colyseus/auth` password hashing |

Sources: [packages/tools/src/index.ts:102-113](), [packages/tools/src/loadenv.ts:1-69]()

---

## `ConfigOptions` Interface

The `ConfigOptions` interface is the primary configuration surface for `listen()`. Each field is optional.

```
ConfigOptions (packages/tools/src/index.ts:25-41)
├── options          → ServerOptions  (passed to defineServer)
├── rooms            → Record<string, RegisteredHandler>
├── routes           → Router
├── displayLogs      → boolean  (default: true)
├── initializeTransport → (options) => Transport
├── initializeExpress   → (app: express.Application) => void
├── initializeGameServer → (app: Server) => void
└── beforeListen        → () => void
```

The four callback hooks run in this order: `initializeTransport` (during `getTransport`), `initializeExpress` (via `defineServer`), `initializeGameServer` (after server construction), `beforeListen` (after `matchMaker.onReady`). See [Server Initialization with listen()](#8.1) for full details.

Sources: [packages/tools/src/index.ts:25-68]()

---

## Operational Binaries

`@colyseus/tools` ships three CLI scripts via the `bin` field in `package.json`:

| Binary | Script | Purpose |
|---|---|---|
| `colyseus-system-boot` | `system-boot.cjs` | Bootstrap system before PM2 app processes start |
| `colyseus-post-deploy` | `post-deploy.cjs` | Post-deploy agent for zero-downtime reloads under PM2 |
| `colyseus-report-stats` | `report-stats.cjs` | Report server statistics to Colyseus Cloud |

See [PM2 and Process Management](#8.2) for how these binaries integrate with `ecosystem.json` and PM2's reload mechanism.

Sources: [packages/tools/package.json:28-32]()

---

## Redis Auto-Configuration Logic

When `COLYSEUS_CLOUD` is set and either multiple CPU cores are available or `REDIS_URI` is defined, `getColyseusCloudConfig()` automatically initializes `RedisDriver` and `RedisPresence` without requiring manual configuration [packages/tools/src/index.ts:226-264]().

**Redis auto-configuration decision**

```mermaid
flowchart TD
  A["COLYSEUS_CLOUD set?"] -->|"No"| B["Use LocalDriver + LocalPresence"]
  A -->|"Yes"| C["cpus().length > 1 OR REDIS_URI set?"]
  C -->|"No"| D["No Redis config applied"]
  C -->|"Yes"| E["getColyseusCloudConfig()"]
  E --> F["new RedisDriver(REDIS_URI)"]
  E --> G["new RedisPresence(REDIS_URI)"]
  E --> H["publicAddress = SUBDOMAIN.SERVER_NAME/port"]
```

Sources: [packages/tools/src/index.ts:173-189](), [packages/tools/src/index.ts:226-264]()

---

# Page: Server Initialization with listen()

# Server Initialization with listen()

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/tools/package.json
- packages/tools/src/index.ts
- packages/tools/src/loadenv.ts

</details>



## Purpose and Scope

This document explains the `listen()` function from the `@colyseus/tools` package, which provides a simplified interface for initializing and starting a Colyseus server. The function handles server configuration, transport initialization, Express setup, and automatic environment detection for both development and production deployments (including Colyseus Cloud).

For information about the underlying Server class and its internal initialization, see [Server Initialization and Configuration](#2.1). For PM2 process management and deployment, see [PM2 and Process Management](#8.2). For environment variable configuration, see [Environment Configuration](#8.5).

---

## ConfigOptions Interface

The `listen()` function accepts a `ConfigOptions` object that defines how the server should be configured and initialized.

**`ConfigOptions` fields and their roles:**

```mermaid
graph TB
    ConfigOptions["ConfigOptions<br/>(packages/tools/src/index.ts)"]

    ConfigOptions --> options["options?: ServerOptions<br/>Driver, Presence, serializer, etc."]
    ConfigOptions --> displayLogs["displayLogs?: boolean<br/>default: true"]
    ConfigOptions --> rooms["rooms?: RoomTypes<br/>Room handler map"]
    ConfigOptions --> routes["routes?: Router<br/>HTTP route definitions"]
    ConfigOptions --> initTransport["initializeTransport?: (opts) => Transport<br/>Custom transport factory"]
    ConfigOptions --> initExpress["initializeExpress?: (app) => void<br/>Express middleware/routes"]
    ConfigOptions --> initGameServer["initializeGameServer?: (server) => void<br/>Room registration callback"]
    ConfigOptions --> beforeListen["beforeListen?: () => void<br/>Pre-listen hook"]
    ConfigOptions --> getId["getId?: () => string<br/>(deprecated, no effect)"]
```

**ConfigOptions Properties**

| Property | Type | Description |
|----------|------|-------------|
| `options` | `ServerOptions` | Core server options passed to `defineServer()` (driver, presence, serializer, etc.) |
| `displayLogs` | `boolean` | Whether to display startup log lines (default: `true`) |
| `rooms` | `RoomTypes` | Map of room name → `RegisteredHandler`; passed to `defineServer()` |
| `routes` | `Router` | HTTP route definitions; passed to `defineServer()` |
| `initializeTransport` | `(options) => Transport` | Factory for the transport instance. Defaults to `WebSocketTransport` (Node.js) or `BunWebSockets` (Bun runtime) |
| `initializeExpress` | `(app: express.Application) => void` | Callback to attach middleware and routes to the Express app; forwarded as `express` to `defineServer()` |
| `initializeGameServer` | `(server: Server) => void` | Called after server construction; use to register room types |
| `beforeListen` | `() => void` | Called after `matchMaker.onReady` resolves, immediately before `server.listen()` |
| `getId` | `() => string` | **Deprecated.** Has no effect. |

**Sources:** [packages/tools/src/index.ts:25-54]()

---

## Server Startup Flow

The `listen()` function orchestrates the entire server initialization process:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant listen as "listen()"
    participant loadenv as "loadenv.ts"
    participant build as "buildServerFromOptions()"
    participant getTransport as "getTransport()"
    participant Server as "Server"
    participant PM2 as "PM2 Process Manager"
    
    Note over App,PM2: Environment & Configuration Phase
    App->>listen: listen(configOptions, port)
    loadenv->>loadenv: Load .env files
    listen->>listen: Calculate port = basePort + NODE_APP_INSTANCE
    
    alt COLYSEUS_CLOUD defined
        listen->>listen: Force port = 2567
    end
    
    Note over App,PM2: Server Construction Phase
    alt ConfigOptions provided
        listen->>build: buildServerFromOptions(options, port)
        build->>build: Check COLYSEUS_CLOUD environment
        
        alt Multi-process or REDIS_URI defined
            build->>build: Initialize RedisDriver
            build->>build: Initialize RedisPresence
            build->>build: Set publicAddress with subdomain
        end
        
        build->>getTransport: getTransport(options)
        
        alt Bun runtime detected
            getTransport->>getTransport: Use BunWebSockets
        else
            getTransport->>getTransport: Use WebSocketTransport (default)
        end
        
        getTransport->>getTransport: Create Express app + HTTP server
        getTransport->>getTransport: Call initializeExpress(app)
        getTransport->>getTransport: Add CORS middleware
        getTransport->>getTransport: Add /__healthcheck endpoint
        getTransport-->>build: Transport instance
        
        build->>Server: new Server({ transport, ...options })
        build-->>listen: Server instance
        
        listen->>App: initializeGameServer(gameServer)
        App->>Server: defineRoomType(...)
        listen->>listen: await matchMaker.onReady
        listen->>App: beforeListen()
        
    else Server instance provided
        App->>listen: listen(serverInstance, port)
    end
    
    Note over App,PM2: Listening Phase
    alt COLYSEUS_CLOUD defined
        listen->>listen: Check & remove inactive socket file
        listen->>Server: listen(/run/colyseus/{port}.sock)
    else
        listen->>Server: listen(port)
    end
    
    Server-->>listen: Server listening
    
    alt process.send exists
        listen->>PM2: process.send('ready')
    end
    
    listen->>listen: Log "Listening on http://localhost:{port}"
    listen-->>App: Return Server instance
```

**Sources:** [packages/tools/src/index.ts:53-109](), [packages/tools/src/index.ts:111-161](), [packages/tools/src/index.ts:163-217]()

---

## Port Management and Multi-Process Support

The `listen()` function automatically calculates the correct port for each process instance using the `NODE_APP_INSTANCE` environment variable:

```mermaid
graph LR
    subgraph "Port Calculation"
        BasePort["Base Port<br/>(default: 2567)"]
        EnvPort["process.env.PORT<br/>|| 2567"]
        NodeInstance["NODE_APP_INSTANCE<br/>(PM2: 0, 1, 2, ...)"]
        
        FinalPort["Final Port<br/>= basePort + instance"]
    end
    
    subgraph "Examples"
        Ex1["Instance 0<br/>Port 2567"]
        Ex2["Instance 1<br/>Port 2568"]
        Ex3["Instance 2<br/>Port 2569"]
    end
    
    EnvPort --> BasePort
    BasePort --> FinalPort
    NodeInstance --> FinalPort
    
    FinalPort --> Ex1
    FinalPort --> Ex2
    FinalPort --> Ex3
    
    style BasePort fill:#f9f9f9
    style FinalPort fill:#f9f9f9
```

The port is computed at [packages/tools/src/index.ts:102-114]():

- Base port: `Number(process.env.PORT || 2567)`
- Instance offset: `Number(process.env.NODE_APP_INSTANCE || "0")`
- Final port: `base + instanceOffset`

**Colyseus Cloud override:** When `COLYSEUS_CLOUD` is defined, the port is forced to `2567` regardless of `PORT` or `NODE_APP_INSTANCE`, because the Cloud runtime uses Unix socket files rather than TCP ports.

**Sources:** [packages/tools/src/index.ts:102-114]()

---

## Automatic Cloud Configuration

When the `COLYSEUS_CLOUD` environment variable is detected, `listen()` automatically configures the server for production deployment:

```mermaid
graph TB
    DetectCloud["COLYSEUS_CLOUD !== undefined"]
    
    DetectCloud --> CheckCPU["Check CPU count<br/>os.cpus().length > 1"]
    DetectCloud --> CheckRedis["Check REDIS_URI<br/>process.env.REDIS_URI"]
    
    CheckCPU -->|Yes| UseRedis["Use Redis configuration"]
    CheckRedis -->|Defined| UseRedis
    
    UseRedis --> InitDriver["Initialize RedisDriver<br/>new RedisDriver(REDIS_URI)"]
    UseRedis --> InitPresence["Initialize RedisPresence<br/>new RedisPresence(REDIS_URI)"]
    UseRedis --> SetAddress["Set publicAddress<br/>SUBDOMAIN.SERVER_NAME/port"]
    
    CheckCPU -->|No| LocalOnly["Use local configuration"]
    CheckRedis -->|Undefined| LocalOnly
    
    LocalOnly --> LocalDriver["Use LocalDriver (default)"]
    LocalOnly --> LocalPresence["Use LocalPresence (default)"]
    
    SetAddress --> SocketMode["Socket file mode<br/>/run/colyseus/{port}.sock"]
    LocalDriver --> PortMode["Standard port mode<br/>TCP port {port}"]
    
    style DetectCloud fill:#f9f9f9
    style UseRedis fill:#f9f9f9
    style LocalOnly fill:#f9f9f9
```

**Automatic Configuration Steps:**

1. **Redis Driver Initialization** (if `os.cpus().length > 1` OR `REDIS_URI` is defined):
   - Dynamically imports `@colyseus/redis-driver`
   - Creates `RedisDriver` instance with `process.env.REDIS_URI`
   - Falls back to `LocalDriver` if import fails

2. **Redis Presence Initialization** (same conditions):
   - Dynamically imports `@colyseus/redis-presence`
   - Creates `RedisPresence` instance with `process.env.REDIS_URI`
   - Falls back to `LocalPresence` if import fails

3. **Public Address Configuration** (multi-process only):
   - Sets `publicAddress` to `{SUBDOMAIN}.{SERVER_NAME}/{port}`
   - NGINX forwards `/{port}/` requests to the appropriate process socket

**Sources:** [packages/tools/src/index.ts:116-154]()

---

## Socket File vs Port Binding

Colyseus Cloud uses Unix socket files for NGINX inter-process communication. Local/development mode uses TCP ports directly.

```mermaid
graph TB
    subgraph "COLYSEUS_CLOUD defined"
        Cloud["listen()"]
        CheckSock["checkInactiveSocketFile()\n/run/colyseus/{port}.sock"]
        SocketBind["server.listen('/run/colyseus/{port}.sock')"]
        NGINX["NGINX reverse proxy"]

        Cloud --> CheckSock
        CheckSock -->|"stale file removed"| SocketBind
        CheckSock -->|"active socket"| Throw["throw EADDRINUSE"]
        SocketBind --> NGINX
    end

    subgraph "Local / development"
        Local["listen()"]
        TCPBind["server.listen(port)"]
        Client["Client"]

        Local --> TCPBind
        TCPBind --> Client
    end
```

`checkInactiveSocketFile()` ([packages/tools/src/index.ts:269-282]()) attempts a `net.createConnection` to the socket path. If the connection fails (nobody listening), it calls `fs.unlink()` to delete the stale file before binding. If the connection succeeds, the socket is still active and an error is thrown.

**Sources:** [packages/tools/src/index.ts:135-152](), [packages/tools/src/index.ts:269-282]()

---

## Transport Initialization

The `getTransport()` function handles automatic transport selection and initialization:

**`getTransport()` decision flow** (defined at [packages/tools/src/index.ts:192-220]()):

```mermaid
graph TB
    Start["getTransport(options: ConfigOptions)"]

    Start --> CheckCustom{"options.initializeTransport\ndefined?"}

    CheckCustom -->|"No"| CheckRuntime{"typeof Bun\n!== 'undefined'?"}
    CheckRuntime -->|"Yes (Bun runtime)"| UseBun["import('@colyseus/bun-websockets')\nset initializeTransport = new BunWebSockets(opts)"]
    CheckRuntime -->|"No (Node.js)"| UseWS["set initializeTransport =\nnew WebSocketTransport(opts)"]
    CheckCustom -->|"Yes"| UseCustom["use provided factory"]

    UseBun --> CreateHTTP["http.createServer()"]
    UseWS --> CreateHTTP
    UseCustom --> CreateHTTP

    CreateHTTP --> Call["transport = initializeTransport({ server })"]
    Call --> Return["return transport"]
```

> **Note:** `getTransport()` only creates the `Transport` instance. It does **not** configure Express middleware, CORS, or health-check routes. The `initializeExpress` callback is forwarded separately as the `express` field to `defineServer()` inside `buildServerFromOptions()`.

**Default Transport Selection:**

| Runtime | Default Transport | Package |
|---------|------------------|---------|
| Bun | `BunWebSockets` | `@colyseus/bun-websockets` |
| Node.js | `WebSocketTransport` | `@colyseus/ws-transport` |

**Sources:** [packages/tools/src/index.ts:192-220]()

---

## Express Integration

The `initializeExpress` callback in `ConfigOptions` receives the `express.Application` instance and is the correct place to add custom routes, middleware (auth, body parsing, CORS policy, etc.), and static file serving. It is forwarded as the `express` property to `defineServer()`, which passes it into the transport's Express setup.

**Callback execution flow:**

```mermaid
graph LR
    ConfigOptions["ConfigOptions\n.initializeExpress"]
    buildServerFromOptions["buildServerFromOptions()"]
    defineServer["defineServer()\n(express: initializeExpress)"]
    Transport["Transport\n(Express app configuration)"]

    ConfigOptions --> buildServerFromOptions
    buildServerFromOptions -->|"express: options.initializeExpress"| defineServer
    defineServer --> Transport
```

The `initializeGameServer` callback receives the fully constructed `Server` instance and is the intended place to call `server.define()` for room types.

**Sources:** [packages/tools/src/index.ts:183-189]()

---

## PM2 Integration

After `server.listen()` resolves, `listen()` checks whether `process.send` is a function. If it is, it calls `process.send('ready')` to signal the PM2 process manager that this instance is fully initialized and ready to receive traffic. This is the mechanism that enables zero-downtime reloads under PM2.

```mermaid
sequenceDiagram
    participant PM2 as "PM2 Process Manager"
    participant listen as "listen()"
    participant Server as "Server"

    PM2->>listen: "start process"
    listen->>Server: "server.listen(port or socket)"
    Server-->>listen: "bound"
    alt "typeof process.send === 'function'"
        listen->>PM2: "process.send('ready')"
        Note over PM2: "marks process ready; begins routing traffic"
    end
    listen->>listen: "logger.info('Listening on ...')"
```

For full PM2 ecosystem configuration and zero-downtime deployment details, see page 8.2.

**Sources:** [packages/tools/src/index.ts:154-161]()

---

## Overloads

`listen()` has two overloads ([packages/tools/src/index.ts:76-95]()):

| Signature | Behavior |
|-----------|----------|
| `listen(options: ConfigOptions, port?)` | Builds a `Server` internally via `buildServerFromOptions()`, then calls `initializeGameServer`, `matchMaker.onReady`, and `beforeListen` before binding. |
| `listen(server: Server, port?)` | Accepts an already-constructed `Server` instance and binds it directly, skipping all `ConfigOptions` hooks. Automatic Colyseus Cloud configuration is **not** applied in this path. |

**Sources:** [packages/tools/src/index.ts:76-95](), [packages/tools/src/index.ts:119-133]()

---

## Environment Variable Reference

The `listen()` function responds to several environment variables:

| Variable | Purpose | Default |
|----------|---------|---------|
| `PORT` | Base port number | `2567` |
| `NODE_APP_INSTANCE` | Process instance number (set by PM2) | `0` |
| `COLYSEUS_CLOUD` | Enables cloud mode (socket files, auto-config) | undefined |
| `REDIS_URI` | Redis connection string for cloud mode | undefined |
| `SUBDOMAIN` | Subdomain for public address (cloud only) | undefined |
| `SERVER_NAME` | Server domain name (cloud only) | undefined |
| `NODE_ENV` | Environment name for .env file selection | `development` |

**Environment Loading Order** (from `loadenv.ts`, applied in this sequence):

| Priority | File | Condition | Overrides previous? |
|----------|------|-----------|---------------------|
| 1 | `/etc/environment` | File exists | Yes |
| 2 | `.env.{NODE_ENV}` or `.env` | Always | No |
| 3 | `.env.cloud` | `COLYSEUS_CLOUD` defined | Yes |
| 4 | `.env.{REGION}.{NODE_ENV}` | `REGION` env var defined | No |

`NODE_ENV` defaults to `"development"` if not set. `.env.cloud` is loaded from `APP_ROOT_PATH` if that variable is set, otherwise from the current working directory.

**Sources:** [packages/tools/src/loadenv.ts:46-68]()

---

## Error Handling

The default export function (the `ConfigOptions` validator, [packages/tools/src/index.ts:56-69]()) validates all option keys against `ALLOWED_KEYS` and checks that each value has the correct `typeof` before `listen()` is called. Unknown keys or wrong types throw immediately with a descriptive message.

| Scenario | Behavior |
|----------|----------|
| Unknown key in `ConfigOptions` | Throws: `❌ Invalid option '{key}'` |
| Wrong type for a known key | Throws: `❌ Invalid type for {key}` |
| `@colyseus/redis-driver` unavailable in Cloud mode | Logs warning; no driver configured |
| `@colyseus/redis-presence` unavailable in Cloud mode | Logs warning; no presence configured |
| `@colyseus/bun-websockets` unavailable on Bun | Logs warning; transport initialization fails |
| Stale socket file (`COLYSEUS_CLOUD` mode) | File removed; server starts normally |
| Active socket file (`COLYSEUS_CLOUD` mode) | Throws: `EADDRINUSE` |
| TCP port already in use | Throws native `EADDRINUSE` from `server.listen()` |

**Sources:** [packages/tools/src/index.ts:43-68](), [packages/tools/src/index.ts:226-264](), [packages/tools/src/index.ts:269-282]()

---

## Summary

The `listen()` function provides a comprehensive server initialization system that:

1. **Simplifies configuration** through the `ConfigOptions` interface
2. **Automatically detects environments** (development vs Colyseus Cloud)
3. **Manages multi-process deployments** via `NODE_APP_INSTANCE`
4. **Initializes transport layers** with automatic runtime detection
5. **Configures Express** with CORS and health checks
6. **Integrates with PM2** for production deployments
7. **Handles Unix sockets** for cloud environments

This abstraction allows developers to focus on game logic while the framework handles deployment complexity.

**Sources:** [packages/tools/src/index.ts:1-235](), [packages/tools/src/loadenv.ts:1-67]()

---

# Page: PM2 and Process Management

# PM2 and Process Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/tools/package.json
- packages/tools/pm2/ActionMethods.js
- packages/tools/src/index.ts
- packages/tools/src/loadenv.ts
- packages/tools/test/.colyseus-ecosystem.json

</details>



## Purpose and Scope

This document explains how Colyseus integrates with PM2 process manager for production deployments, covering the `post-deploy.js` script, multi-process coordination, zero-downtime updates, and process scaling. For initial server setup, see [Server Initialization with listen()](#8.1). For system-level configuration and NGINX integration, see [System Configuration and Tuning](#8.3). For statistics collection and monitoring, see [Monitoring and Statistics](#8.4).

The `@colyseus/tools` package provides three executable scripts for production operations:
- `colyseus-post-deploy` - Orchestrates PM2 deployments and updates
- `colyseus-system-boot` - Configures OS limits (covered in [8.3](#8.3))
- `colyseus-report-stats` - Reports metrics to Colyseus Cloud (covered in [8.4](#8.4))

Sources: [packages/tools/package.json:19-23]()

## PM2 Process Manager Integration

Colyseus uses PM2 as its process manager in production environments. PM2 provides process clustering, automatic restarts, zero-downtime reloads, and process monitoring capabilities.

### Process Instance Numbering

Each PM2 process instance receives a unique `NODE_APP_INSTANCE` environment variable (0-indexed). Colyseus uses this to assign unique ports to each process:

```mermaid
graph LR
    PM2["PM2 Process Manager"]
    
    Proc0["Process 0<br/>NODE_APP_INSTANCE=0<br/>Port: 2567"]
    Proc1["Process 1<br/>NODE_APP_INSTANCE=1<br/>Port: 2568"]
    Proc2["Process 2<br/>NODE_APP_INSTANCE=2<br/>Port: 2569"]
    ProcN["Process N<br/>NODE_APP_INSTANCE=N<br/>Port: 2567+N"]
    
    PM2 --> Proc0
    PM2 --> Proc1
    PM2 --> Proc2
    PM2 --> ProcN
    
    Proc0 --> Sock0["Unix Socket<br/>/run/colyseus/2567.sock"]
    Proc1 --> Sock1["Unix Socket<br/>/run/colyseus/2568.sock"]
    Proc2 --> Sock2["Unix Socket<br/>/run/colyseus/2569.sock"]
    ProcN --> SockN["Unix Socket<br/>/run/colyseus/256X.sock"]
```

The `listen()` function automatically calculates the port offset:

```typescript
// From packages/tools/src/index.ts:66-67
const processNumber = Number(process.env.NODE_APP_INSTANCE || "0");
port += processNumber;
```

On Colyseus Cloud, processes bind to Unix sockets instead of TCP ports for better NGINX integration:

```typescript
// From packages/tools/src/index.ts:84-92
if (process.env.COLYSEUS_CLOUD !== undefined) {
    // listening on socket
    const socketPath: any = `/run/colyseus/${port}.sock`;
    
    // check if .sock file is active
    await checkInactiveSocketFile(socketPath);
    
    await gameServer.listen(socketPath);
}
```

Sources: [packages/tools/src/index.ts:63-97]()

### Process Ready Notification

After successful startup, each process notifies PM2 that it's ready to receive traffic:

```typescript
// From packages/tools/src/index.ts:99-102
// notify process manager (production)
if (typeof(process.send) === "function") {
    process.send('ready');
}
```

This `ready` signal is critical for PM2's reload mechanism to know when the new process is operational before killing the old one.

Sources: [packages/tools/src/index.ts:99-102]()

## Deployment Workflow

The `post-deploy.js` script orchestrates the entire deployment process, handling both initial deployments and updates.

### Deployment State Machine

```mermaid
stateDiagram-v2
    [*] --> CheckPM2Module
    
    CheckPM2Module --> PM2ModuleDeployment: "@colyseus/tools module installed"
    CheckPM2Module --> LegacyDeployment: "Module not installed"
    
    PM2ModuleDeployment --> CheckResult
    CheckResult --> Success: "result.success === true"
    CheckResult --> Failure: "result.success === false"
    
    LegacyDeployment --> CheckExistingApps
    CheckExistingApps --> FirstDeploy: "apps.length === 0"
    CheckExistingApps --> CheckCwd: "apps.length > 0"
    
    FirstDeploy --> StartApps
    StartApps --> UpdateNginx
    
    CheckCwd --> RestartAll: "pm2_env.pm_cwd !== pm2.cwd"
    CheckCwd --> ReloadAll: "pm2_env.pm_cwd === pm2.cwd"
    
    RestartAll --> DeleteAll
    DeleteAll --> KillPM2
    KillPM2 --> StartApps
    
    ReloadAll --> PM2Reload
    PM2Reload --> CheckScaling: "Reload success"
    PM2Reload --> RetryReload: "Reload in progress"
    
    RetryReload --> PM2Reload: "retry < 5"
    RetryReload --> Failure: "retry >= 5"
    
    CheckScaling --> ScaleProcesses: "apps.length !== MAX_ACTIVE_PROCESSES"
    CheckScaling --> ResetStats: "apps.length === MAX_ACTIVE_PROCESSES"
    
    ScaleProcesses --> ResetStats
    ResetStats --> UpdateNginx
    
    UpdateNginx --> ListApps
    ListApps --> GenerateNginxConfig
    GenerateNginxConfig --> WriteConfig
    WriteConfig --> PM2Save
    PM2Save --> Success
    
    Success --> [*]
    Failure --> [*]
```

The script first attempts to use the PM2 module agent (`@colyseus/tools` as a PM2 module) for enhanced deployment capabilities. If unavailable, it falls back to the legacy post-deploy flow.

Sources: [packages/tools/post-deploy.js:26-43]()

### Ecosystem Configuration File

PM2 requires an ecosystem configuration file to define application settings. The script searches for these files in order:

```javascript
// From packages/tools/post-deploy.js:9-14
const CONFIG_FILE = [
  'ecosystem.config.cjs',
  'ecosystem.config.js',
  'pm2.config.cjs',
  'pm2.config.js',
].find((filename) => fs.existsSync(path.resolve(pm2.cwd, filename)));
```

A typical ecosystem configuration specifies the entry point, instance variables, and resource limits:

```javascript
// From packages/tools/package.json:70-77
"apps": [
  {
    "merge_logs": true,
    "max_memory_restart": "256M",
    "script": "./pm2/post-deploy-agent.js",
    "instance_var": "INSTANCE_ID"
  }
]
```

The `instance_var` field tells PM2 to set `INSTANCE_ID` environment variable with the process number.

Sources: [packages/tools/post-deploy.js:9-21](), [packages/tools/package.json:70-77]()

### Deployment Scenarios

#### First Deployment

When no apps are running (`apps.length === 0`), the script starts the application fresh:

```javascript
// From packages/tools/post-deploy.js:49-53
if (apps.length === 0) {
  //
  // first deploy
  //
  pm2.start(CONFIG_FILE_PATH, { ...opts }, () => onAppRunning());
}
```

#### Working Directory Change

If the working directory has changed (e.g., deployment to a different path), PM2 must be completely restarted:

```javascript
// From packages/tools/post-deploy.js:58-64
if (apps[0].pm2_env.pm_cwd !== pm2.cwd) {
  //
  // remove all and start again with new cwd
  //
  restartAll();
}
```

The `restartAll()` function deletes all apps and kills PM2:

```javascript
// From packages/tools/post-deploy.js:84-90
function restartAll () {
  pm2.delete('all', function (err) {
    // kill & start again
    pm2.kill(function () {
      pm2.start(CONFIG_FILE_PATH, { ...opts }, () => onAppRunning());
    });
  });
}
```

#### Zero-Downtime Update

For standard updates, the script uses PM2's `reload` command:

```javascript
// From packages/tools/post-deploy.js:66-71
else {
  //
  // reload existing apps
  //
  reloadAll();
}
```

Sources: [packages/tools/post-deploy.js:45-73](), [packages/tools/post-deploy.js:84-121]()

## Zero-Downtime Updates

PM2's reload mechanism enables zero-downtime deployments by starting new processes before terminating old ones.

### Reload Process Flow

```mermaid
sequenceDiagram
    participant Deploy as "post-deploy.js"
    participant PM2
    participant OldProc as "Old Process"
    participant NewProc as "New Process"
    participant NGINX
    
    Deploy->>PM2: pm2.reload(CONFIG_FILE_PATH)
    PM2->>NewProc: Start new process
    NewProc->>NewProc: Initialize server
    NewProc->>NewProc: Listen on socket
    NewProc->>PM2: process.send('ready')
    PM2->>OldProc: SIGINT signal
    OldProc->>OldProc: Graceful shutdown
    OldProc->>PM2: Process exits
    
    Note over Deploy,PM2: After all processes reloaded
    
    Deploy->>Deploy: Check process count
    alt "apps.length !== MAX_ACTIVE_PROCESSES"
        Deploy->>PM2: pm2.scale(name, MAX_ACTIVE_PROCESSES)
        PM2->>PM2: Add/remove processes
    end
    
    Deploy->>Deploy: resetAppStats(reloadedAppIds)
    Deploy->>PM2: pm2.reset(pm_id) for each app
    
    Deploy->>Deploy: updateAndReloadNginx()
    Deploy->>Deploy: Generate nginx config
    Deploy->>NGINX: Write colyseus_servers.conf
    Deploy->>PM2: pm2.dump()
```

### Reload Retry Logic

The reload operation may encounter "Reload in progress" errors if multiple deployments happen simultaneously. The script implements retry logic:

```javascript
// From packages/tools/post-deploy.js:93-121
function reloadAll(retry = 0) {
  pm2.reload(CONFIG_FILE_PATH, { ...opts }, function (err, apps) {
    if (err) {
      //
      // Retry in case of "Reload in progress" error.
      //
      if (err.message === 'Reload in progress' && retry < 5) {
        console.warn(err.message, ", retrying...");
        setTimeout(() => reloadAll(retry + 1), 1000);

      } else {
        bailOnErr(err);
      }

      return;
    }

    const name = apps[0].name;
    const reloadedAppIds = apps.map(app => app.pm_id);

    // scale app to use all CPUs available
    if (apps.length !== shared.MAX_ACTIVE_PROCESSES) {
      pm2.scale(name, shared.MAX_ACTIVE_PROCESSES, () => onAppRunning(reloadedAppIds));

    } else {
      onAppRunning(reloadedAppIds);
    }
  });
}
```

Sources: [packages/tools/post-deploy.js:93-121]()

### Stats Reset After Reload

After reloading processes, the script resets PM2 statistics to start fresh metrics:

```javascript
// From packages/tools/post-deploy.js:123-133
function resetAppStats (reloadedAppIds) {
  reloadedAppIds.forEach((pm_id) => {
    pm2.reset(pm_id, (err, _) => {
      if (err) {
        console.error(err);
      } else {
        console.log(`metrics re-set for app_id: ${pm_id}`);
      }
    });
  });
};
```

Sources: [packages/tools/post-deploy.js:123-133]()

## Process Scaling

The post-deploy script automatically scales the application to use all available CPU cores.

### Process Count Calculation

```mermaid
graph TB
    CPUCount["os.cpus().length"]
    MaxProc["MAX_ACTIVE_PROCESSES"]
    
    CPUCount --> MaxProc
    
    MaxProc --> Deploy["post-deploy.js<br/>Scale to MAX_ACTIVE_PROCESSES"]
    MaxProc --> SharedModule["pm2/shared.js<br/>Shared constant"]
    
    Deploy --> PM2Scale["pm2.scale(name, count)"]
    PM2Scale --> AddProc["Add processes<br/>if apps.length < MAX_ACTIVE_PROCESSES"]
    PM2Scale --> RemoveProc["Remove processes<br/>if apps.length > MAX_ACTIVE_PROCESSES"]
```

The script checks if the current process count matches the desired count and scales accordingly:

```javascript
// From packages/tools/post-deploy.js:113-119
// scale app to use all CPUs available
if (apps.length !== shared.MAX_ACTIVE_PROCESSES) {
  pm2.scale(name, shared.MAX_ACTIVE_PROCESSES, () => onAppRunning(reloadedAppIds));

} else {
  onAppRunning(reloadedAppIds);
}
```

Sources: [packages/tools/post-deploy.js:113-119]()

### NGINX Configuration Update

After scaling, the script generates an NGINX configuration file that lists all active process sockets:

```javascript
// From packages/tools/post-deploy.js:148-162
shared.listApps(function(err, apps) {
  if (apps.length === 0) {
    err = "no apps running.";
  }
  bailOnErr(err);

  const port = 2567;
  const addresses = [];

  apps.forEach(function(app) {
    addresses.push(`unix:${shared.PROCESS_UNIX_SOCK_PATH}${port + app.pm2_env.NODE_APP_INSTANCE}.sock`);
  });

  // write NGINX config
  fs.writeFileSync(shared.NGINX_SERVERS_CONFIG_FILE, addresses.map(address => `server ${address};`).join("\n"), bailOnErr);
```

The generated configuration file (`/etc/nginx/colyseus_servers.conf`) contains lines like:

```
server unix:/run/colyseus/2567.sock;
server unix:/run/colyseus/2568.sock;
server unix:/run/colyseus/2569.sock;
```

NGINX uses this for load balancing across all process instances.

Sources: [packages/tools/post-deploy.js:135-172]()

## PM2 Stats Integration

Colyseus integrates with PM2's `@pm2/io` module to expose metrics that PM2 can monitor and display.

### Metric Registration

The `Stats.reset()` function registers metrics with PM2:

```typescript
// From packages/core/src/Stats.ts:67-72
//
// Attach local metrics to PM2 (if available)
//
import('@pm2/io').then((io) => {
  io.default.metric({ id: 'app/stats/ccu', name: 'ccu', value: () => local.ccu });
  io.default.metric({ id: 'app/stats/roomcount', name: 'roomcount', value: () => local.roomCount });
}).catch(() => { });
```

These metrics are lazily loaded - if `@pm2/io` is not installed, the import fails silently.

Sources: [packages/core/src/Stats.ts:67-72]()

### Metrics Architecture

```mermaid
graph TB
    subgraph "Process A"
        StatsA["Stats.local<br/>{ccu: 10, roomCount: 5}"]
        PM2IOA["@pm2/io<br/>Metric Provider"]
        StatsA --> PM2IOA
    end
    
    subgraph "Process B"
        StatsB["Stats.local<br/>{ccu: 15, roomCount: 7}"]
        PM2IOB["@pm2/io<br/>Metric Provider"]
        StatsB --> PM2IOB
    end
    
    subgraph "Process N"
        StatsN["Stats.local<br/>{ccu: 8, roomCount: 4}"]
        PM2ION["@pm2/io<br/>Metric Provider"]
        StatsN --> PM2ION
    end
    
    PM2IOA --> PM2Agent["PM2 Agent<br/>Aggregates metrics"]
    PM2IOB --> PM2Agent
    PM2ION --> PM2Agent
    
    PM2Agent --> ReportStats["report-stats.js<br/>Reads via getMonitorData"]
    
    subgraph "Redis Presence"
        RedisStats["Redis Hash<br/>roomcount:processId → 'roomCount,ccu'"]
    end
    
    StatsA --> RedisStats
    StatsB --> RedisStats
    StatsN --> RedisStats
    
    ReportStats --> ColyseusCloud["Colyseus Cloud API<br/>Monitoring dashboard"]
```

Each process maintains its own `Stats.local` object and persists it to Redis for cross-process aggregation. The `@pm2/io` metrics are process-local and used by PM2's monitoring tools.

Sources: [packages/core/src/Stats.ts:1-107](), [packages/tools/package.json:46-47]()

### Stats Persistence Flow

```mermaid
sequenceDiagram
    participant Room
    participant StatsModule as "Stats Module"
    participant Redis as "Redis Presence"
    participant PM2IO as "@pm2/io"
    
    Note over Room,StatsModule: When room created/disposed
    Room->>StatsModule: local.roomCount++
    Room->>StatsModule: local.ccu += clients.length
    
    StatsModule->>StatsModule: persist(forceNow=false)
    
    alt "Time since lastPersisted > 1000ms"
        StatsModule->>Redis: hset('roomcount', processId, 'roomCount,ccu')
    else "Too soon"
        StatsModule->>StatsModule: Schedule persist() in 1000ms
    end
    
    Note over PM2IO: Continuous polling by PM2
    PM2IO->>StatsModule: Read local.ccu
    PM2IO->>StatsModule: Read local.roomCount
    PM2IO->>PM2IO: Store in PM2 metrics
    
    Note over Redis: Auto-persist every 60 seconds
    StatsModule->>Redis: hset('roomcount', processId, 'roomCount,ccu')
```

The persistence logic prevents excessive Redis writes by throttling updates to once per second:

```typescript
// From packages/core/src/Stats.ts:35-54
export function persist(forceNow: boolean = false) {
  // skip if shutting down
  if (state === MatchMakerState.SHUTTING_DOWN) {
    return;
  }

  /**
   * Avoid persisting more than once per second.
   */
  const now = Date.now();

  if (forceNow || (now - lastPersisted > persistInterval)) {
    lastPersisted = now;
    return presence.hset(getRoomCountKey(), processId, `${local.roomCount},${local.ccu}`);

  } else {
    clearTimeout(persistTimeout);
    persistTimeout = setTimeout(persist, persistInterval);
  }
}
```

Additionally, auto-persist runs every 60 seconds to ensure stats are eventually persisted even without activity:

```typescript
// From packages/core/src/Stats.ts:89-99
export function setAutoPersistInterval() {
  const interval = 60 * 1000;// 1 minute

  autoPersistInterval = setInterval(() => {
    const now = Date.now();

    if (now - lastPersisted > interval) {
      persist();
    }
  }, interval);
}
```

Sources: [packages/core/src/Stats.ts:31-103]()

## Process Communication via Presence

In multi-process deployments, processes communicate through the Redis Presence system. Each process discovers other active processes via Redis pub/sub channels.

### Process Discovery

```mermaid
graph TB
    subgraph "Process Registration"
        ProcA["Process A<br/>processId: abc123"]
        ProcB["Process B<br/>processId: def456"]
        ProcN["Process N<br/>processId: xyz789"]
    end
    
    subgraph "Redis Presence"
        PubSub["Pub/Sub Channels"]
        ProcessHash["Process Hash<br/>presence:{processId}"]
        RoomCountHash["Stats Hash<br/>roomcount"]
    end
    
    ProcA --> ProcessHash
    ProcB --> ProcessHash
    ProcN --> ProcessHash
    
    ProcA --> RoomCountHash
    ProcB --> RoomCountHash
    ProcN --> RoomCountHash
    
    ProcA --> PubSub
    ProcB --> PubSub
    ProcN --> PubSub
    
    PubSub --> ProcA
    PubSub --> ProcB
    PubSub --> ProcN
    
    subgraph "MatchMaker Operations"
        SelectProcess["selectProcessIdToCreateRoom()<br/>Choose least loaded process"]
        RemoteCall["remoteRoomCall()<br/>Invoke method on remote room"]
    end
    
    RoomCountHash --> SelectProcess
    PubSub --> RemoteCall
```

The Presence system enables:
- Process health checks
- Cross-process room discovery
- Remote room method invocation
- Process selection for load balancing

For details on Presence implementation, see [Presence System](#6.1).

Sources: [packages/core/src/Stats.ts:13-29]()

## PM2 Module Agent

The `@colyseus/tools` package can also be installed as a PM2 module (`pm2 install @colyseus/tools`) to provide enhanced deployment capabilities through a persistent agent process.

### Module vs Legacy Deployment

```mermaid
graph TB
    PostDeploy["post-deploy.js"]
    
    PostDeploy --> TriggerCheck["pm2.trigger('@colyseus/tools', 'post-deploy')"]
    
    TriggerCheck --> ModuleSuccess["Module responds<br/>with success"]
    TriggerCheck --> ModuleError["Module not installed<br/>or error"]
    
    ModuleSuccess --> Exit["Process exits<br/>Deployment complete"]
    
    ModuleError --> LegacyFlow["Execute legacy<br/>post-deploy script"]
    LegacyFlow --> LegacyOps["pm2.start/reload/scale<br/>Direct PM2 operations"]
    LegacyOps --> Exit
```

The module agent approach provides better coordination for concurrent deployments and can maintain state between deployments.

```javascript
// From packages/tools/post-deploy.js:29-42
pm2.trigger('@colyseus/tools', 'post-deploy', `${pm2.cwd}:${CONFIG_FILE_PATH}`, async function (err, result) {
  if (err) {
    console.log("Proceeding with legacy post-deploy script...");
    postDeploy();

  } else {
    if (result[0].data?.return?.success === false) {
      console.error(result[0].data?.return?.message || "Post-deploy failed. Check application logs for more details.");
      process.exit(1);
    } else {
      console.log("Post-deploy success.");
      process.exit();
    }
  }
});
```

Sources: [packages/tools/post-deploy.js:26-43](), [packages/tools/package.json:70-77]()

## Environment Variables for PM2

Key environment variables used in PM2 deployments:

| Variable | Purpose | Set By | Example |
|----------|---------|--------|---------|
| `NODE_APP_INSTANCE` | Process instance number (0-indexed) | PM2 | `0`, `1`, `2` |
| `NODE_ENV` | Environment mode | Deployment config | `production`, `staging` |
| `COLYSEUS_CLOUD` | Enables Colyseus Cloud mode | Cloud environment | `true` |
| `REDIS_URI` | Redis connection for distributed mode | Configuration | `redis://localhost:6379` |
| `APP_ROOT_PATH` | Application root for config files | Cloud environment | `/app/user/project` |

The `NODE_APP_INSTANCE` is particularly important as it determines:
- Port offset for the process
- Unix socket path
- Process identification in logs

Sources: [packages/tools/src/index.ts:66](), [packages/tools/post-deploy.js:7]()

---

# Page: System Configuration and Tuning

# System Configuration and Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/test/Integration.test.ts
- bundles/colyseus/test/Room.test.ts
- bundles/colyseus/test/RoomIntegration.test.ts
- bundles/colyseus/test/Server.test.ts
- bundles/colyseus/test/Stats.test.ts
- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Protocol.ts
- packages/core/src/Room.ts
- packages/core/src/utils/Utils.ts

</details>



This document explains the system-level configuration required for high-concurrency Colyseus deployments in production environments. It covers OS limit tuning, NGINX configuration, TCP optimization, and capacity planning calculations performed by the `system-boot.js` script.

For information about:
- Server startup and initialization, see [Server Initialization with listen()](#8.1)
- PM2 process management and deployment, see [PM2 and Process Management](#8.2)
- Runtime monitoring and statistics collection, see [Monitoring and Statistics](#8.4)

**Scope**: This page focuses specifically on pre-deployment system configuration that prepares the host environment for high concurrent user (CCU) loads. It does not cover application-level configuration or runtime adjustments.

---

## System Configuration Architecture

The `@colyseus/tools` package provides the `colyseus-system-boot` binary that automatically configures OS-level limits and NGINX settings based on available CPU cores. This script is designed to run once during system setup or when scaling capacity requirements change.

### Configuration Flow

```mermaid
graph TB
    SystemBoot["system-boot.js<br/>CLI execution"]
    
    subgraph "Capacity Calculation"
        CPUCount["os.cpus().length<br/>Detect CPU cores"]
        MaxCCU["maxCCU = numCPU × 5000<br/>Target capacity"]
        WorkerConn["workerConnections<br/>= min(maxCCU × 2, 65535)"]
        FileDesc["maxFileDescriptors<br/>= maxCCU × 6"]
        WorkerRlimit["workerRlimitNofile<br/>= ceil(workerConnections × 3.5)"]
    end
    
    subgraph "System Configuration Files"
        NginxLimits["/etc/nginx/colyseus_limits.conf<br/>Worker limits + event config"]
        LimitsConf["/etc/security/limits.d/colyseus.conf<br/>File descriptor limits"]
        SysctlConf["/etc/sysctl.d/local.conf<br/>Kernel parameters"]
    end
    
    subgraph "Apply Changes"
        SysctlApply["sysctl -p<br/>Load kernel parameters"]
        SystemdReload["systemctl daemon-reload<br/>Reload systemd"]
    end
    
    SystemBoot --> CPUCount
    CPUCount --> MaxCCU
    MaxCCU --> WorkerConn
    MaxCCU --> FileDesc
    WorkerConn --> WorkerRlimit
    
    WorkerConn --> NginxLimits
    WorkerRlimit --> NginxLimits
    FileDesc --> LimitsConf
    FileDesc --> SysctlConf
    
    NginxLimits --> SysctlApply
    LimitsConf --> SysctlApply
    SysctlConf --> SysctlApply
    
    SysctlApply --> SystemdReload
```

**Sources**: [packages/tools/system-boot.js:1-120]()

---

## System Limits Configuration

The `configureSystemLimits()` function in `system-boot.js` calculates and applies optimal system limits based on the formula `MAX_CCU_PER_CPU = 5000`, meaning a 4-core machine targets 20,000 concurrent users.

### File Descriptor Limits

File descriptors are consumed by:
- WebSocket connections (1 per connection)
- Unix sockets for backend communication
- Open files (logs, state files, Redis connections)

The script calculates file descriptor requirements with a safety margin:

| Metric | Formula | Purpose |
|--------|---------|---------|
| `maxFileDescriptors` | `maxCCU × 6` | Base system-wide limit |
| `workerRlimitNofile` | `⌈workerConnections × 3.5⌉` | Per-worker NGINX limit |
| `totalFileDescriptors` | `workerRlimitNofile × numCPU` | Total needed across workers |
| `fs.file-max` | `maxFileDescriptors × 2` | Kernel-level maximum |

**Configuration Applied**:

```
/etc/security/limits.d/colyseus.conf:
* - nofile ${maxFileDescriptors}
nginx soft nofile ${maxFileDescriptors}
nginx hard nofile ${maxFileDescriptors}

/etc/sysctl.d/local.conf:
fs.file-max = ${maxFileDescriptors × 2}
```

**Sources**: [packages/tools/system-boot.js:29-40](), [packages/tools/system-boot.js:75-80](), [packages/tools/system-boot.js:84-85]()

### TCP Buffer Optimization

The script configures kernel TCP buffer sizes to handle high-throughput WebSocket connections efficiently:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `net.core.rmem_max` | 16777216 (16 MB) | Maximum receive buffer size |
| `net.core.wmem_max` | 16777216 (16 MB) | Maximum send buffer size |
| `net.ipv4.tcp_rmem` | 4096 87380 16777216 | TCP receive buffer (min, default, max) |
| `net.ipv4.tcp_wmem` | 4096 87380 16777216 | TCP send buffer (min, default, max) |

These values allow the kernel to allocate up to 16 MB per TCP connection for buffering, which is critical for handling WebSocket frame bursts during state synchronization.

**Sources**: [packages/tools/system-boot.js:87-91]()

### Connection Handling Optimization

Additional kernel parameters optimize connection establishment and cleanup:

```
net.core.netdev_max_backlog = 50000       # RX queue size
net.core.somaxconn = 65535                # Listen queue size
net.ipv4.tcp_tw_reuse = 1                 # Reuse TIME_WAIT sockets
net.ipv4.ip_local_port_range = 1024 65535 # Ephemeral port range

net.ipv4.tcp_fin_timeout = 30             # FIN_WAIT_2 timeout
net.ipv4.tcp_keepalive_time = 30          # Keepalive interval
net.ipv4.tcp_keepalive_intvl = 10         # Keepalive probe interval
net.ipv4.tcp_keepalive_probes = 3         # Keepalive probe count
```

The `tcp_tw_reuse` setting is particularly important for high-connection-rate scenarios, allowing the system to reuse sockets in TIME_WAIT state for new outbound connections.

**Sources**: [packages/tools/system-boot.js:93-103]()

---

## NGINX Configuration

NGINX acts as a reverse proxy and load balancer, distributing incoming connections across multiple Colyseus processes. The system generates two configuration files:

### Worker Process Configuration

The `colyseus_limits.conf` file configures NGINX worker processes and event handling:

```
/etc/nginx/colyseus_limits.conf:
worker_rlimit_nofile ${workerRlimitNofile};
events {
    use epoll;
    worker_connections ${workerConnections};
    multi_accept on;
}
```

| Directive | Purpose |
|-----------|---------|
| `worker_rlimit_nofile` | Maximum file descriptors per NGINX worker |
| `use epoll` | Use Linux epoll for efficient event polling |
| `worker_connections` | Maximum simultaneous connections per worker |
| `multi_accept on` | Accept multiple connections in a single event loop iteration |

The `workerConnections` value is capped at 65535 (the maximum value for `net.core.somaxconn`) but typically set to `maxCCU × 2` to account for both client connections and backend connections.

**Sources**: [packages/tools/system-boot.js:65-72]()

### Upstream Backend Configuration

```mermaid
graph LR
    subgraph "NGINX Load Balancer"
        WorkerA["Worker Process A"]
        WorkerB["Worker Process B"]
        WorkerN["Worker Process N"]
    end
    
    subgraph "Backend Configuration"
        UpstreamConf["/etc/nginx/colyseus_servers.conf<br/>Generated by post-deploy.js"]
    end
    
    subgraph "Colyseus Processes"
        Sock2567["unix:/run/colyseus/2567.sock<br/>Process 0"]
        Sock2568["unix:/run/colyseus/2568.sock<br/>Process 1"]
        SockN["unix:/run/colyseus/256X.sock<br/>Process N"]
    end
    
    WorkerA --> UpstreamConf
    WorkerB --> UpstreamConf
    WorkerN --> UpstreamConf
    
    UpstreamConf --> Sock2567
    UpstreamConf --> Sock2568
    UpstreamConf --> SockN
```

The `post-deploy.js` script generates the backend server list dynamically:

```
/etc/nginx/colyseus_servers.conf:
server unix:/run/colyseus/2567.sock;
server unix:/run/colyseus/2568.sock;
server unix:/run/colyseus/2569.sock;
...
```

Each Colyseus process listens on a Unix domain socket at `/run/colyseus/{port}.sock`, where `port = 2567 + NODE_APP_INSTANCE`. This approach provides:
- **Lower overhead** than TCP sockets (no TCP/IP stack traversal)
- **Better performance** for local process communication
- **Automatic routing** based on URL path (NGINX forwards `/{port}/` to the correct socket)

**Sources**: [packages/tools/post-deploy.js:154-162](), [packages/tools/src/index.ts:84-92]()

---

## Capacity Planning

The system-boot script performs automatic capacity validation and provides warnings when configuration may be insufficient.

### CCU Calculation Breakdown

```mermaid
graph TB
    NumCPU["Input: Number of CPU Cores<br/>(from os.cpus().length)"]
    
    subgraph "Capacity Calculations"
        MaxCCU["maxCCU = numCPU × 5000<br/>Example: 4 cores = 20,000 CCU"]
        WorkerConn["workerConnections = min(maxCCU × 2, 65535)<br/>Example: min(40,000, 65535) = 40,000"]
        FD["maxFileDescriptors = maxCCU × 6<br/>Example: 120,000"]
        WorkerRlimit["workerRlimitNofile = ⌈workerConnections × 3.5⌉<br/>Example: ⌈40,000 × 3.5⌉ = 140,000"]
    end
    
    subgraph "Validation Checks"
        TotalFD["totalFileDescriptors<br/>= workerRlimitNofile × numCPU<br/>Example: 140,000 × 4 = 560,000"]
        FDCheck{"totalFileDescriptors<br/>> maxFileDescriptors?"}
        MemCheck{"estimatedMemoryMB<br/>> 80% of RAM?"}
    end
    
    NumCPU --> MaxCCU
    MaxCCU --> WorkerConn
    MaxCCU --> FD
    WorkerConn --> WorkerRlimit
    
    WorkerRlimit --> TotalFD
    TotalFD --> FDCheck
    FDCheck -->|Yes| AdjustFD["Increase maxFileDescriptors<br/>to totalFileDescriptors × 1.5"]
    FDCheck -->|No| MemCheck
    
    WorkerConn --> MemEstimate["estimatedMemoryMB<br/>= (workerConnections × numCPU × 150) / 1024"]
    MemEstimate --> MemCheck
    MemCheck -->|Yes| Warning["Console warning:<br/>Consider reducing MAX_CCU_PER_CPU"]
```

**Sources**: [packages/tools/system-boot.js:26-47]()

### Memory Estimation

The script estimates memory requirements based on 150 KB per connection:

```javascript
const estimatedMemoryMB = (workerConnections * numCPU * 150) / 1024;
const totalMemoryMB = Number(execSync('free -m | awk \'/Mem:/ {print $2}\''));

if (estimatedMemoryMB > totalMemoryMB * 0.8) {
  console.warn(`Warning: Estimated memory usage (${estimatedMemoryMB} MB) exceeds 80%...`);
}
```

This 150 KB estimate accounts for:
- NGINX connection overhead (~30 KB)
- Node.js WebSocket object (~50 KB)
- Client state data (~50 KB)
- Buffer allocations (~20 KB)

**Sources**: [packages/tools/system-boot.js:42-47]()

### Configuration Multipliers

The script accepts optional multipliers for fine-tuning:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `connectionsMultiplier` | 2 | Ratio of worker connections to CCU |
| `fileDescriptorMultiplier` | 6 | File descriptors per concurrent user |

These can be adjusted by modifying the `configureSystemLimits()` call in the script.

**Sources**: [packages/tools/system-boot.js:20-24]()

---

## Configuration File Locations

### System Configuration Files

```mermaid
graph TB
    subgraph "Generated Configurations"
        NginxLimits["/etc/nginx/colyseus_limits.conf<br/>Worker + event config<br/>Written by: system-boot.js"]
        NginxServers["/etc/nginx/colyseus_servers.conf<br/>Upstream server list<br/>Written by: post-deploy.js"]
        LimitsConf["/etc/security/limits.d/colyseus.conf<br/>User file descriptor limits<br/>Written by: system-boot.js"]
        SysctlConf["/etc/sysctl.d/local.conf<br/>Kernel parameters<br/>Written by: system-boot.js"]
    end
    
    subgraph "Runtime Socket Files"
        Sockets["/run/colyseus/*.sock<br/>Unix domain sockets<br/>Created by: Colyseus processes"]
    end
    
    subgraph "NGINX Main Config"
        MainConf["nginx.conf<br/>Must include:<br/>colyseus_limits.conf<br/>colyseus_servers.conf"]
    end
    
    MainConf -.->|includes| NginxLimits
    MainConf -.->|includes| NginxServers
    
    NginxServers -.->|references| Sockets
```

**Sources**: [packages/tools/system-boot.js:7-9](), [packages/tools/pm2/shared.js]()

### Expected NGINX Integration

The main NGINX configuration must include the generated files. Example structure:

```
# /etc/nginx/nginx.conf
user nginx;
worker_processes auto;

include /etc/nginx/colyseus_limits.conf;

http {
    upstream colyseus {
        include /etc/nginx/colyseus_servers.conf;
    }
    
    server {
        listen 443 ssl http2;
        
        location / {
            proxy_pass http://colyseus;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
        }
    }
}
```

---

## Running System Configuration

### Initial Setup

Execute the system-boot script with root privileges:

```bash
sudo colyseus-system-boot
```

This command:
1. Detects CPU core count via `os.cpus().length`
2. Calculates optimal limits based on `MAX_CCU_PER_CPU = 5000`
3. Writes configuration files to `/etc/nginx/`, `/etc/security/limits.d/`, and `/etc/sysctl.d/`
4. Applies changes using `sysctl -p` and `systemctl daemon-reload`

**Sources**: [packages/tools/system-boot.js:120](), [packages/tools/package.json:20]()

### Dry Run Mode

To preview calculated values without applying changes:

```bash
sudo colyseus-system-boot --dry-run
```

Output example:
```json
{
  "numCPU": 4,
  "maxCCU": 20000,
  "workerConnections": 40000,
  "maxFileDescriptors": 120000,
  "workerRlimitNofile": 140000,
  "totalFileDescriptors": 560000,
  "estimatedMemoryMB": 5859
}
```

**Sources**: [packages/tools/system-boot.js:49-60]()

### Integration with Colyseus Cloud

When `process.env.COLYSEUS_CLOUD` is defined, the `listen()` function automatically uses Unix sockets:

```typescript
if (process.env.COLYSEUS_CLOUD !== undefined) {
    const socketPath = `/run/colyseus/${port}.sock`;
    await checkInactiveSocketFile(socketPath);
    await gameServer.listen(socketPath);
}
```

The `checkInactiveSocketFile()` function prevents `EADDRINUSE` errors by detecting and removing stale socket files.

**Sources**: [packages/tools/src/index.ts:84-92](), [packages/tools/src/index.ts:222-234]()

---

## NGINX Reload Automation

The `post-deploy.js` script includes instructions for automatic NGINX reloading when the backend configuration changes:

```bash
#!/bin/bash
# Requires fswatch (`apt install fswatch`)
# Reload NGINX when colyseus_servers.conf changes
fswatch /etc/nginx/colyseus_servers.conf -m poll_monitor --event=Updated | while read event
do
    service nginx reload
done
```

This background process monitors the configuration file and triggers a graceful NGINX reload whenever `post-deploy.js` updates the upstream server list.

**Sources**: [packages/tools/post-deploy.js:135-146]()

---

## Validation and Troubleshooting

### Verifying Configuration

**Check applied kernel parameters**:
```bash
sysctl -a | grep -E 'fs.file-max|net.core|net.ipv4.tcp'
```

**Check NGINX worker limits**:
```bash
nginx -T | grep -A 5 'worker_rlimit_nofile\|worker_connections'
```

**Check file descriptor limits for NGINX**:
```bash
cat /proc/$(pgrep nginx | head -1)/limits | grep 'Max open files'
```

**Verify Unix socket creation**:
```bash
ls -la /run/colyseus/
# Should show .sock files for each process
```

### Common Issues

| Symptom | Cause | Solution |
|---------|-------|----------|
| "too many open files" errors | File descriptor limit too low | Re-run `system-boot.js` or increase `fileDescriptorMultiplier` |
| NGINX "worker_connections exceed" | `worker_connections` too low for load | Increase `connectionsMultiplier` or CPU cores |
| High memory usage warnings | Memory estimation exceeded | Reduce `MAX_CCU_PER_CPU` or add RAM |
| Socket binding errors on restart | Stale socket files | `checkInactiveSocketFile()` handles this automatically |
| Backend connection failures | NGINX config not reloaded | Manually run `service nginx reload` |

**Sources**: [packages/tools/system-boot.js:36-47](), [packages/tools/src/index.ts:222-234]()

### Socket Health Monitoring

The `report-stats.js` script validates socket availability as part of health checks:

```typescript
async function checkSocketIsActive(sockFilePath) {
  return new Promise((resolve, _) => {
    const client = net.createConnection({ path: sockFilePath, timeout: 5000 })
      .on('connect', () => {
        client.end();
        resolve(true);
      })
      .on('error', () => resolve(false))
      .on('timeout', () => resolve(false));
  });
}
```

This check verifies that each process's Unix socket is accepting connections and reports the status to monitoring systems.

**Sources**: [packages/tools/report-stats.js:182-192](), [packages/tools/report-stats.js:113-125]()

---

## Configuration in Multi-Region Deployments

For distributed deployments across regions, each host runs its own `system-boot.js` configuration. The `listen()` function handles region-specific addressing:

```typescript
if (process.env.COLYSEUS_CLOUD !== undefined) {
    if (useRedisConfig) {
        // Set publicAddress for cross-region matchmaking
        serverOptions.publicAddress = process.env.SUBDOMAIN + "." + process.env.SERVER_NAME;
        serverOptions.publicAddress += "/" + port;
    }
}
```

This ensures Redis-based matchmaking can route clients to the correct regional backend via the public address.

**Sources**: [packages/tools/src/index.ts:147-153]()

---

# Page: Monitoring and Statistics

# Monitoring and Statistics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/package.json
- bundles/colyseus/test/Integration.test.ts
- bundles/colyseus/test/Room.test.ts
- bundles/colyseus/test/RoomIntegration.test.ts
- bundles/colyseus/test/Server.test.ts
- bundles/colyseus/test/Stats.test.ts
- packages/core/src/Protocol.ts
- packages/example/package.json
- packages/serializer/legacy-schema-serializer/package.json
- packages/testing/package.json
- pnpm-lock.yaml

</details>



This page covers how Colyseus collects and exposes server runtime statistics (room counts, CCU, CPU/memory) and how the `@colyseus/monitor` web dashboard integrates into a Colyseus server. For PM2 process management configuration, see [8.2](#8.2). For environment variable setup, see [8.5](#8.5). For the playground development UI, see [9.4](#9.4).

---

## Overview

Colyseus exposes two complementary monitoring surfaces:

1. **`matchMaker.stats`** — a lightweight in-process statistics object embedded in `@colyseus/core`, tracking room count and CCU on the current Node.js process.
2. **`@colyseus/monitor`** — an optional package that mounts a React-based web dashboard as an Express middleware, providing a browser UI for inspecting rooms, clients, and host resource usage.

---

## `matchMaker.stats` — In-Process Statistics

The `matchMaker` singleton exposes a `stats` property that is automatically updated as rooms are created and destroyed and as clients join and leave.

### Structure

| Property | Type | Description |
|---|---|---|
| `matchMaker.stats.local.roomCount` | `number` | Number of active rooms on this process |
| `matchMaker.stats.local.ccu` | `number` | Concurrent connected users on this process |
| `matchMaker.stats.reset()` | `() => Promise<void>` | Resets all counters to zero |

Sources: [bundles/colyseus/test/Stats.test.ts:73-75](), [bundles/colyseus/test/Stats.test.ts:38-42]()

### When Stats Are Updated

Stats are updated automatically through the room and client lifecycle, not via any explicit API call from application code. The test suite exercises all the edge cases:

| Scenario | Effect on stats |
|---|---|
| Room created | `roomCount` increments |
| Client completes `onJoin` | `ccu` increments |
| Client leaves (consented or not) | `ccu` decrements |
| Room disposed | `roomCount` decrements |
| Error in `onAuth` | Client never counted in `ccu` |
| Error in `onLeave` | Still decrements `ccu` correctly |
| Client reconnects | `ccu` stays at 1 (not double-counted) |
| `room.disconnect()` mid-join | Both `roomCount` and `ccu` settle at 0 |

Sources: [bundles/colyseus/test/Stats.test.ts:50-305]()

### Stats Across Room Lifecycle

**Stats object state machine** (per room/client event):

```mermaid
stateDiagram-v2
    direction LR
    [*] --> "roomCount++"
    "roomCount++" --> "ccu++" : "onJoin completes"
    "ccu++" --> "ccu--" : "onLeave"
    "ccu--" --> "roomCount--" : "onDispose"
    "roomCount--" --> [*]
    "roomCount++" --> "roomCount--" : "disconnect() before onJoin"
```

Sources: [bundles/colyseus/test/Stats.test.ts:51-305]()

### Resetting Stats

`matchMaker.stats.reset()` is an async method used primarily in tests to ensure a clean baseline between test runs:

```typescript
beforeEach(async () => {
  await matchMaker.setup(presence, driver);
  await matchMaker.stats.reset();
  await driver.clear();
});
```

Sources: [bundles/colyseus/test/Stats.test.ts:38-42](), [bundles/colyseus/test/Integration.test.ts:60-63]()

---

## `@colyseus/monitor` — Web Dashboard

The `@colyseus/monitor` package (`packages/monitor/`) provides a browser-accessible monitoring dashboard implemented as a React single-page application served through an Express middleware.

### Package Dependencies

| Dependency | Role |
|---|---|
| `@colyseus/core` | Access to `matchMaker` for room queries |
| `express` | Router/middleware mounting |
| `node-os-utils` | Host CPU and memory usage reporting |
| React / MUI | Dashboard UI (built with Vite, served as static files) |
| `@mui/x-data-grid` | Room listing table |
| `react-router-dom` | Client-side navigation within the dashboard |

Sources: [packages/monitor/package.json:441-515]()

### Architecture

**Monitor package integration diagram:**

```mermaid
flowchart LR
    subgraph "Application Server"
        ExpressApp["Express app"]
        MonitorMiddleware["monitor() middleware\n(packages/monitor/src/)"]
        StaticUI["Built React UI\n(Vite output)"]
        MatchMakerCore["matchMaker\n(@colyseus/core)"]
        NodeOsUtils["node-os-utils\n(CPU / memory)"]
    end

    Browser["Browser"] -->|"GET /colyseus/*"| ExpressApp
    ExpressApp --> MonitorMiddleware
    MonitorMiddleware --> StaticUI
    MonitorMiddleware -->|"room queries"| MatchMakerCore
    MonitorMiddleware -->|"host metrics"| NodeOsUtils
```

Sources: [packages/monitor/package.json:441-515]()

### Mounting the Monitor

The `@colyseus/monitor` package is included as a direct dependency in the `colyseus` bundle:

```json
"dependencies": {
  "@colyseus/monitor": "workspace:^",
  ...
}
```

Sources: [bundles/colyseus/package.json:47-47]()

It is also available as a standalone package in the example application:

Sources: [packages/example/package.json:20-20]()

The conventional mount pattern is to attach the monitor's exported router to an Express application at a path like `/colyseus`, typically inside the `initializeExpress` hook provided by `@colyseus/tools`. See [8.1](#8.1) for details on the `listen()` configuration hooks.

### Dashboard Sections

Based on the UI dependencies, the dashboard provides the following views:

| Section | Data Source | UI Component |
|---|---|---|
| Room list | `matchMaker.query({})` | `@mui/x-data-grid` table |
| Room detail / client list | `matchMaker` room introspection | MUI panels |
| Host CPU usage | `node-os-utils` | Chart/metric display |
| Host memory usage | `node-os-utils` | Chart/metric display |

Sources: [packages/monitor/package.json:441-515]()

---

## PM2 Integration via `@pm2/io`

Both `@colyseus/core` and `@colyseus/tools` declare a dependency on `@pm2/io`:

| Package | Dependency |
|---|---|
| `@colyseus/core` | `@pm2/io: ^6.1.0` |
| `@colyseus/tools` | `@pm2/io: ^6.0.1` |

Sources: [packages/core/package.json (pnpm-lock.yaml:293-296)](), [packages/tools/package.json (pnpm-lock.yaml:795-798)]()

`@pm2/io` connects the process to the PM2 Agent, enabling metrics (such as CCU and room count) to be reported to PM2's monitoring dashboard. This is most relevant in multi-process deployments. See [8.2](#8.2) for PM2 process management details and [6.3](#6.3) for multi-process deployment architecture.

---

## Data Flow Summary

**End-to-end statistics pipeline:**

```mermaid
flowchart TD
    ClientJoin["Client joins room"] --> RoomLifecycle["Room.onJoin() completes"]
    RoomLifecycle --> StatsUpdate["matchMaker.stats.local.ccu++\nmatchMaker.stats.local.roomCount (if new room)"]
    StatsUpdate --> LocalStats["matchMaker.stats.local\n(in-process, per Node.js instance)"]

    LocalStats --> PM2IO["@pm2/io metrics\n(exported to PM2 agent)"]
    LocalStats --> MonitorAPI["@colyseus/monitor API routes\n(served via Express)"]

    MonitorAPI --> ReactUI["React dashboard\n(browser)"]
    PM2IO --> PM2Dashboard["PM2 / Colyseus Cloud dashboard"]

    NodeOsUtils["node-os-utils"] --> MonitorAPI
```

Sources: [bundles/colyseus/test/Stats.test.ts:1-428](), [packages/monitor/package.json:441-515](), [pnpm-lock.yaml:293-296]()

---

## Key Code Entities Reference

| Symbol | Location | Role |
|---|---|---|
| `matchMaker.stats` | `@colyseus/core` / `matchMaker` singleton | Container for live statistics |
| `matchMaker.stats.local.roomCount` | `@colyseus/core` | Active room count on this process |
| `matchMaker.stats.local.ccu` | `@colyseus/core` | Active client count on this process |
| `matchMaker.stats.reset()` | `@colyseus/core` | Resets all counters |
| `monitor()` | `packages/monitor/src/` | Express router factory for the dashboard |
| `node-os-utils` | `packages/monitor/` | Host CPU/memory data source |
| `@pm2/io` | `packages/core/`, `packages/tools/` | PM2 agent metrics integration |

Sources: [bundles/colyseus/test/Stats.test.ts:1-50](), [packages/monitor/package.json:441-451](), [pnpm-lock.yaml:293-298]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/tools/package.json
- packages/tools/src/index.ts
- packages/tools/src/loadenv.ts

</details>



This page documents how `@colyseus/tools` loads environment variables at startup, the `.env` file loading pipeline implemented in `loadenv.ts`, and the environment variables recognized by the framework. For the broader `listen()` startup sequence that *consumes* these variables, see [Server Initialization with listen()](#8.1). For how `NODE_APP_INSTANCE` interacts with PM2, see [PM2 and Process Management](#8.2). For Redis-specific infrastructure variables, see [Distributed Architecture](#6).

---

## Overview

`@colyseus/tools` automatically loads `.env` files before any application code runs. This is achieved by `packages/tools/src/loadenv.ts`, which is imported as the very first side-effect in `packages/tools/src/index.ts`:

[packages/tools/src/index.ts:1-1]()

The loading is unconditional — any project that imports `@colyseus/tools` will execute the env-loading pipeline immediately.

The pipeline resolves multiple `.env` files in a defined priority order, applying later files as overrides over earlier ones.

---

## .env File Loading Pipeline

**The env loading pipeline (`loadenv.ts`)**

```mermaid
flowchart TD
    A["process start (import @colyseus/tools)"] --> B{"fs.existsSync\n/etc/environment"}
    B -- "yes (override: true)" --> C["dotenv.config /etc/environment"]
    B -- "no" --> D
    C --> D[" loadEnvFile\n[.env.NODE_ENV, .env]\n(log: both)"]
    D --> E{"COLYSEUS_CLOUD\ndefined?"}
    E -- "yes (override: true)" --> F{"APP_ROOT_PATH\ndefined?"}
    F -- "yes" --> G["loadEnvFile\n[$APP_ROOT_PATH/.env.cloud, .env.cloud]"]
    F -- "no" --> H["loadEnvFile\n[.env.cloud]"]
    G --> I
    H --> I{"REGION\ndefined?"}
    E -- "no" --> I
    I -- "yes" --> J["loadEnvFile\n[.env.REGION.NODE_ENV]\n(log: success)"]
    I -- "no" --> K["done"]
    J --> K
```

Sources: [packages/tools/src/loadenv.ts:1-69]()

### Step-by-step details

| Step | File(s) attempted | Condition | `override` | Log behavior |
|------|-------------------|-----------|-----------|--------------|
| 1 | `/etc/environment` | File must exist | `true` | Silent |
| 2 | `.env.${NODE_ENV}`, `.env` | Always; first found wins | `false` | Reports found or missing |
| 3 | `$APP_ROOT_PATH/.env.cloud`, `.env.cloud` | `COLYSEUS_CLOUD` must be set | `true` | Silent |
| 4 | `.env.${REGION}.${NODE_ENV}` | `REGION` must be set | `false` | Reports if found |

The `loadEnvFile` helper searches two paths for each candidate filename: one relative to the entry-point script's parent directory, and one relative to `process.cwd()`. The first path that exists is used.

[packages/tools/src/loadenv.ts:19-43]()

---

## Environment Variable Resolution

**How `NODE_ENV` and `REGION` are resolved**

```mermaid
flowchart LR
    subgraph "getNodeEnv()"
        n1["process.env.NODE_ENV"] -- "set?" --> nR["use it"]
        n1 -- "not set" --> n2["--env argv flag"]
        n2 -- "set?" --> nR
        n2 -- "not set" --> n3["default: development"]
        n3 --> nR
    end

    subgraph "getRegion()"
        r1["process.env.REGION"] -- "set?" --> rR["lowercased value"]
        r1 -- "not set" --> r2["default: unknown"]
        r2 --> rR
    end
```

Sources: [packages/tools/src/loadenv.ts:5-17]()

`NODE_ENV` can be supplied via the `--env` CLI argument as a fallback, making it possible to switch environments without modifying the OS environment:

```
node app.js --env production
```

---

## Recognized Environment Variables

The table below covers every environment variable that `@colyseus/tools` reads at runtime.

| Variable | Default | Consuming location | Purpose |
|---|---|---|---|
| `NODE_ENV` | `"development"` | `loadenv.ts:getNodeEnv()` | Selects `.env.NODE_ENV` file; `"development"` / `"production"` / custom |
| `REGION` | `"unknown"` | `loadenv.ts:getRegion()` | Selects `.env.REGION.NODE_ENV` file; values: `eu`, `na`, `as`, `af`, `au`, `sa` |
| `PORT` | `2567` | `index.ts:listen()` | TCP port the server binds to |
| `NODE_APP_INSTANCE` | `"0"` | `index.ts:listen()` | PM2 process index; added to `PORT` for per-process port offset |
| `COLYSEUS_CLOUD` | *(unset)* | `index.ts:listen()` | When set, forces port `2567`, enables Unix socket mode, and triggers Redis auto-configuration |
| `REDIS_URI` | *(unset)* | `index.ts:getColyseusCloudConfig()` | Redis connection URI used to create `RedisDriver` and `RedisPresence` |
| `SUBDOMAIN` | *(unset)* | `index.ts:getColyseusCloudConfig()` | Colyseus Cloud subdomain; used to build `publicAddress` |
| `SERVER_NAME` | *(unset)* | `index.ts:getColyseusCloudConfig()` | Colyseus Cloud server hostname; used to build `publicAddress` |
| `APP_ROOT_PATH` | *(unset)* | `loadenv.ts` | Prepends an absolute path when searching for `.env.cloud` |
| `JWT_SECRET` | *(unset)* | `@colyseus/auth` | Signing key for JWT tokens; see [JWT and Token Management](#7.2) |
| `AUTH_SALT` | *(unset)* | `@colyseus/auth` | Salt used for password hashing; see [Authentication Methods](#7.1) |

Sources: [packages/tools/src/loadenv.ts:46-68](), [packages/tools/src/index.ts:102-113](), [packages/tools/src/index.ts:135-147](), [packages/tools/src/index.ts:226-263]()

---

## Port Calculation

**How the final listening port is determined**

```mermaid
flowchart LR
    A["process.env.PORT\n(default 2567)"] --> B["base port"]
    C["process.env.NODE_APP_INSTANCE\n(default 0)"] --> D["processNumber"]
    B --> E["port = base + processNumber"]
    F{"COLYSEUS_CLOUD\ndefined?"} -- "yes" --> G["port forced to 2567\nUnix socket: /run/colyseus/PORT.sock"]
    F -- "no" --> H["TCP: listen(port)"]
    E --> F
```

Sources: [packages/tools/src/index.ts:102-152]()

When running under PM2 with multiple instances, each process receives a unique `NODE_APP_INSTANCE` value (0, 1, 2, …). Adding it to the base port ensures no two processes compete for the same TCP port.

---

## Colyseus Cloud Automatic Configuration

When the `COLYSEUS_CLOUD` variable is set (any value), `@colyseus/tools` applies two additional behaviours beyond the `.env.cloud` file load:

1. **Unix socket listening** — binds to `/run/colyseus/<port>.sock` instead of a TCP port. The `checkInactiveSocketFile()` helper removes a stale socket file before binding.

2. **Redis auto-configuration** — if the server has more than one CPU *or* `REDIS_URI` is set, `@colyseus/tools` automatically instantiates `RedisDriver` and `RedisPresence` from `REDIS_URI`. This wires up horizontal scaling without any manual configuration in `app.config.ts`.

[packages/tools/src/index.ts:174-263]()

The `publicAddress` value is assembled as `${SUBDOMAIN}.${SERVER_NAME}/${port}` and injected into `ServerOptions` so the matchmaker can route remote room calls correctly.

---

## File Search Strategy

`loadEnvFile` does not restrict lookups to `process.cwd()`. For each candidate filename it checks two locations and uses the first that exists on disk:

1. `path.resolve(path.dirname(require.main.filename), "..", filename)` — the parent of the compiled entry point (useful for `build/` output directories).
2. `path.resolve(process.cwd(), filename)` — the current working directory.

If neither path exists and the log mode is `'both'`, an informational message is printed. No error is thrown for missing optional `.env` files.

[packages/tools/src/loadenv.ts:19-43]()

---

## Dependency

The loading pipeline depends on the `dotenv` package (`>=14.1.0`), declared as a runtime dependency of `@colyseus/tools`.

[packages/tools/package.json:54-57]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/package.json
- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Room.ts
- packages/core/src/utils/Utils.ts
- packages/example/package.json
- packages/serializer/legacy-schema-serializer/package.json
- packages/testing/package.json
- pnpm-lock.yaml

</details>



This page provides an overview of the development workflow tools and testing approaches available in the Colyseus ecosystem. It covers four distinct tool categories: the in-process `devMode` feature for faster iteration loops, the `@colyseus/testing` unit testing package, the `@colyseus/loadtest` load testing CLI, and the visual debugging tools (`@colyseus/playground` and the SDK debug overlay).

For details on server startup configuration (including the `devMode` option itself), see [Server Initialization and Configuration](#2.1). For monitoring and statistics in production, see [Monitoring and Statistics](#8.4).

---

## Tool Ecosystem Overview

The four development and testing tools occupy different positions in the development lifecycle:

**Development and Testing Tool Map**

```mermaid
flowchart TD
    Dev["Developer Workstation"]

    subgraph "Inner Loop"
        DM["devMode\n(packages/core/src/utils/DevMode.ts)"]
        PG["@colyseus/playground\n(packages/playground)"]
    end

    subgraph "Automated Testing"
        UT["@colyseus/testing\n(packages/testing)"]
        MM["matchMaker.setup()\nmatchMaker.gracefullyShutdown()"]
    end

    subgraph "Performance Validation"
        LT["@colyseus/loadtest\n(packages/loadtest)"]
        SDK["@colyseus/sdk\n(packages/sdk)"]
    end

    subgraph "Runtime Observation"
        MON["@colyseus/monitor\n(packages/monitor)"]
        SDKDBG["SDK Debug Overlay\n(packages/sdk)"]
    end

    Dev --> DM
    Dev --> PG
    Dev --> UT
    Dev --> LT
    Dev --> MON

    UT --> MM
    LT --> SDK
    PG --> SDK
    SDKDBG --> SDK
```

Sources: [packages/testing/package.json:1-61](), [packages/core/src/MatchMaker.ts:84-125](), [pnpm-lock.yaml:419-437]()

---

## Development Mode (`devMode`)

`devMode` is a feature built directly into `@colyseus/core` that preserves room state and client seat reservations across server restarts. This eliminates the need to manually reconnect clients every time the server process is restarted during development.

### How devMode Works

When `devMode` is active, the shutdown sequence serializes room state to a local cache. On the next startup, the cached data is used to restore room instances with their previous IDs and state.

**devMode Lifecycle: Shutdown and Restore**

```mermaid
sequenceDiagram
    participant Server as "Server Process"
    participant MM as "matchMaker\n(MatchMaker.ts)"
    participant DM as "DevMode.ts\n(cacheRoomHistory)"
    participant Cache as "Presence Cache\n(LocalPresence / Redis)"
    participant Room as "Room instance"

    Note over Server: Process receives SIGTERM/restart
    Server->>MM: "gracefullyShutdown()"
    MM->>DM: "cacheRoomHistory(rooms)"
    DM->>Room: "onCacheRoom()"
    Room-->>DM: "custom cached data"
    DM->>Cache: "hset(getRoomRestoreListKey(), ...)"
    Note over Cache: Room IDs, clientOptions, processId stored

    Note over Server: Process restarts
    Server->>MM: "setup()"
    MM->>DM: "getPreviousProcessId()"
    DM-->>MM: "previous processId"
    Server->>MM: "accept()"
    MM->>DM: "reloadFromCache()"
    DM->>Cache: "hgetall(getRoomRestoreListKey())"
    Cache-->>DM: "room restore list"
    DM->>MM: "handleCreateRoom(roomName, opts, restoringRoomId)"
    MM->>Room: "new Room()"
    MM->>Room: "onRestoreRoom(cached)"
```

Sources: [packages/core/src/MatchMaker.ts:84-125](), [packages/core/src/MatchMaker.ts:132-173](), [packages/core/src/MatchMaker.ts:703-735](), [packages/core/src/MatchMaker.ts:510-520]()

### Key devMode Functions and Hooks

| Symbol | Location | Role |
|--------|----------|------|
| `isDevMode` | `packages/core/src/utils/DevMode.ts` | Boolean flag checked throughout the codebase |
| `cacheRoomHistory(rooms)` | `packages/core/src/utils/DevMode.ts` | Serializes all room states to cache during shutdown |
| `reloadFromCache()` | `packages/core/src/utils/DevMode.ts` | Restores rooms from cache on startup |
| `getPreviousProcessId()` | `packages/core/src/utils/DevMode.ts` | Retrieves the processId from the previous run |
| `getRoomRestoreListKey()` | `packages/core/src/utils/DevMode.ts` | Returns the Presence key storing the room restore list |
| `onCacheRoom()` | `packages/core/src/Room.ts` | Optional Room hook; return custom data to persist |
| `onRestoreRoom(cached?)` | `packages/core/src/Room.ts` | Optional Room hook; receives the data from `onCacheRoom` |

Sources: [packages/core/src/Room.ts:558-570](), [packages/core/src/MatchMaker.ts:6-6]()

### devMode Behavior Differences

Several code paths branch explicitly on `isDevMode`:

- `onBeforeShutdown()` sends `CloseCode.MAY_TRY_RECONNECT` instead of `CloseCode.SERVER_SHUTDOWN`, so the client SDK can attempt reconnection after the restart. [packages/core/src/Room.ts:549-555]()
- `roomId` assignment is allowed during room restoration (bypassing the normal "onCreate only" restriction). [packages/core/src/MatchMaker.ts:527-531]()
- The `matchMaker.processId` is re-used from the previous run, keeping seat reservations valid. [packages/core/src/MatchMaker.ts:107-110]()
- Health checks skip cleanup of stale room IDs so that restored rooms are not removed. [packages/core/src/MatchMaker.ts:929-932]()
- In-room error handling sends the error payload to the client instead of forcibly closing the connection. [packages/core/src/Room.ts:265-272]()

For full documentation of devMode internals, see [Development Mode](#9.1).

---

## Testing Framework (`@colyseus/testing`)

`@colyseus/testing` provides utilities for writing automated unit and integration tests against Colyseus room classes without starting a real WebSocket server.

**Package:** `packages/testing/` — `@colyseus/testing` v0.17.11  
**Peer dependencies:** `@colyseus/core`, `@colyseus/sdk`, `@colyseus/tools`

### Test Architecture

```mermaid
flowchart LR
    Test["Test file\n(mocha / jest / vitest)"]
    Setup["matchMaker.setup()\n(MatchMaker.ts)"]
    Teardown["matchMaker.gracefullyShutdown()\n(MatchMaker.ts)"]
    Define["matchMaker.defineRoomType()\nor server.define()"]
    WS["WebSocketClient mock\n(@colyseus/testing)"]
    DC["createDummyClient()\ncreateEmptyClient()"]
    Room["Room instance\n(Room.ts)"]

    Test -->|"beforeEach"| Setup
    Test -->|"afterEach"| Teardown
    Test -->|"register rooms"| Define
    Define --> Room
    Test -->|"simulate clients"| WS
    Test -->|"low-level"| DC
    WS -->|"joins room"| Room
    DC -->|"injected directly"| Room
```

Sources: [packages/testing/package.json:1-61](), [packages/core/src/MatchMaker.ts:84-125]()

### Test Setup Pattern

Every test suite follows this structure:

1. **`matchMaker.setup()`** — Called in `beforeEach` / `before`. Initializes the in-process matchmaker with `LocalPresence` and `LocalDriver` (no external dependencies required).
2. **Room registration** — Room types are registered with `matchMaker.defineRoomType()` or the full `Server` + `server.define()` pair.
3. **`WebSocketClient`** — The primary mock client. Wraps the real client SDK join flow, exercising seat reservation, handshake, and message delivery against the in-process room.
4. **`createDummyClient()` / `createEmptyClient()`** — Lower-level helpers that inject a client directly into a room, bypassing the matchmaker. Useful for testing edge cases in lifecycle hooks.
5. **`timeout(ms)`** — Utility to produce a `Promise` that resolves after a delay, used to advance time within async tests.
6. **`matchMaker.gracefullyShutdown()`** — Called in `afterEach` / `after`. Disposes all rooms and resets matchmaker state.

### Testing Room Lifecycle Hooks

Because the `WebSocketClient` mock drives the same code paths as a real client, all lifecycle hooks (`onCreate`, `onAuth`, `onJoin`, `onLeave`, `onDispose`) execute in the normal order during tests. Verifying state mutations, message handling, and broadcast behavior requires no special mocking.

For complete API documentation, see [Testing Framework](#9.2).

---

## Load Testing (`@colyseus/loadtest`)

`@colyseus/loadtest` is a CLI tool for simulating large numbers of concurrent WebSocket clients against a running Colyseus server.

**Package:** `packages/loadtest/`  
**Key runtime dependencies:** `@colyseus/sdk`, `blessed`, `minimist`, `ws`

### CLI Entry Point and Bot Script Format

The package exports a single `cli()` function as its public API. Bot scripts are plain TypeScript/JavaScript modules that export a `MainCallback` function:

```
cli(options: Options, mainCallback: MainCallback): void
```

The `MainCallback` receives a connected `Room` instance (from `@colyseus/sdk`) and the current client index. The function is called once per simulated client as connections are established.

### Terminal UI Layout

`@colyseus/loadtest` uses the `blessed` library to render a real-time dashboard in the terminal:

```mermaid
block-beta
    columns 1
    A["Clients Panel\n(connected / target count)"]
    B["Processing Panel\n(messages/sec sent and received)"]
    C["Networking Panel\n(bytes/sec in and out)"]
    D["Log Panel\n(errors and lifecycle events)"]
```

Sources: [pnpm-lock.yaml:419-437]()

### Connection Lifecycle

The load test runner connects clients sequentially (or in configurable batches). Each connection goes through the standard SDK matchmaking flow: `joinOrCreate` → seat reservation → WebSocket handshake → `onJoin`. The `MainCallback` is invoked after `onJoin` completes, giving the bot script access to the live `Room` object for sending messages and handling state changes.

For complete API documentation, see [Load Testing](#9.3).

---

## Debugging Tools

### `@colyseus/playground`

`@colyseus/playground` is a web UI that mounts as Express middleware and provides a browser-based interface for inspecting and interacting with a running Colyseus server.

**Package:** `packages/playground/`  
**Dependencies:** `@colyseus/core`, `@colyseus/auth`, `@colyseus/better-call`, `express`

**UI Sections**

| Section | Purpose |
|---------|---------|
| `RealtimeRooms` | Live list of active room instances; reflects `matchMaker.driver.query()` results |
| `APIEndpoints` | Lists registered HTTP routes from the server's Express app |
| `InspectConnection` | Opens a test WebSocket connection to a selected room; shows sent/received messages |
| `StateView` | Renders the current room state as a live JSON tree |

The playground is intended solely for local development. It exposes internal server state without authentication and should not be enabled in production.

### `@colyseus/sdk` Debug Overlay

The `@colyseus/sdk` client includes a browser-side debug overlay that can be enabled during development. It provides:

| Panel | Contents |
|-------|----------|
| Latency Simulation | Artificially delays messages to test behavior under high-latency conditions |
| State Inspector | Renders the live `room.state` schema tree in the browser |
| Send Message Panel | UI for constructing and sending arbitrary messages to the server |
| Preferences Storage | Persists overlay configuration across page reloads |

**Relationship Between Playground and SDK Debug Overlay**

```mermaid
flowchart LR
    Browser["Browser"]
    SDK["@colyseus/sdk\n(packages/sdk)"]
    PG["@colyseus/playground\n(packages/playground)"]
    Server["Colyseus Server\n(@colyseus/core)"]
    Express["Express app"]

    Browser -->|"WebSocket"| SDK
    SDK -->|"connects to"| Server
    Browser -->|"HTTP"| PG
    PG -->|"mounts on"| Express
    Express -->|"part of"| Server
    SDK -->|"debug overlay rendered in"| Browser
```

Sources: [pnpm-lock.yaml:517-625](), [packages/testing/package.json:46-55]()

For complete documentation of both tools, see [Debugging Tools](#9.4).

---

## Summary: Which Tool for Which Task

| Task | Tool | Package |
|------|------|---------|
| Rapid server restart without re-joining rooms | `devMode` | `@colyseus/core` (built-in) |
| Unit / integration tests for room logic | `@colyseus/testing` | `packages/testing` |
| Performance and concurrency testing | `@colyseus/loadtest` | `packages/loadtest` |
| Manual inspection of running server state | `@colyseus/playground` | `packages/playground` |
| Client-side real-time state visualization | SDK debug overlay | `packages/sdk` |
| Server metrics and room counts (production) | `@colyseus/monitor` | `packages/monitor` |

---

# Page: Development Mode

# Development Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG_0.17.md
- bundles/colyseus/test/RoomReconnection.test.ts
- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Room.ts
- packages/core/src/utils/DevMode.ts
- packages/core/src/utils/Utils.ts
- packages/sdk/src/Room.ts
- packages/shared-types/src/Protocol.ts
- packages/transport/bun-websockets/tsconfig.json

</details>



Development Mode (`devMode`) is a server-side feature that preserves room state and client session data across server restarts. When enabled, it allows developers to iterate on their code without clients losing their room connections — the server caches room state and seat reservations to the presence store on shutdown, then restores them when the process comes back up.

This page covers the mechanics of how room state and client reservations are stored and reloaded. For general server configuration options including how to enable `devMode`, see [8.3 System Configuration and Tuning](#8.3). For the reconnection token mechanism used by clients to rejoin restored rooms, see [3.5 Room Reconnection](#3.5).

---

## Overview

Normal server restarts disconnect all clients with `CloseCode.SERVER_SHUTDOWN`, destroying all room state. With `devMode` enabled, the shutdown sequence instead:

1. Serializes each room's state and connected client list to the presence store.
2. Sends `CloseCode.MAY_TRY_RECONNECT` to clients, signaling them to attempt reconnection.
3. On the next startup, recreates each room with the same `roomId` and restores its state before reserving seats for the previous clients.

This is implemented entirely in `packages/core/src/utils/DevMode.ts`, with integration hooks in `packages/core/src/MatchMaker.ts` and `packages/core/src/Room.ts`.

---

## Enabling devMode

`devMode` is activated by calling `setDevMode(true)` from `packages/core/src/utils/DevMode.ts`, which sets the module-level `isDevMode` flag. In practice this is triggered by setting `devMode: true` in `ServerOptions` when constructing the `Server`. Once set, all conditional branches in `MatchMaker.ts` and `Room.ts` that check `isDevMode` will take the dev-mode path.

---

## Shutdown: Caching Room State

**Diagram: `gracefullyShutdown` → `cacheRoomHistory` flow**

```mermaid
sequenceDiagram
    participant MM as "MatchMaker.gracefullyShutdown()"
    participant DM as "DevMode.cacheRoomHistory(rooms)"
    participant R as "Room instance"
    participant P as "Presence (hset)"

    MM->>DM: "await cacheRoomHistory(rooms)"
    loop "for each room"
        DM->>P: "hget('roomhistory', roomId)"
        P-->>DM: "existing roomHistory entry"
        DM->>R: "room.onCacheRoom?.()"
        R-->>DM: "custom cache payload"
        DM->>R: "JSON.stringify(room.state)"
        R-->>DM: "serialized state string"
        DM->>R: "room.clients.map(sessionId, reconnectionToken)"
        R-->>DM: "active client list"
        DM->>R: "Object.keys(room._reservedSeats)"
        R-->>DM: "reserved seat sessionIds"
        DM->>P: "hset('roomhistory', roomId, JSON.stringify(roomHistory))"
    end
    MM->>MM: "lockAndDisposeAll()"
    MM->>R: "Room.prototype.onBeforeShutdown.call(room)"
    R-->>MM: "disconnect(CloseCode.MAY_TRY_RECONNECT)"
```

Sources: [packages/core/src/utils/DevMode.ts:74-122](), [packages/core/src/MatchMaker.ts:703-735]()

`cacheRoomHistory` iterates over all local room instances and writes a JSON record to the presence store under the hash key `"roomhistory"`. Each entry stores:

| Field | Source | Description |
|---|---|---|
| `state` | `JSON.stringify(room.state)` | Full serialized room state |
| `cache` | `room.onCacheRoom?.()` | Custom developer-defined cache data |
| `clients` | `room.clients.map(...)` | Active clients: `sessionId` + `reconnectionToken` |
| `clients` (reserved) | `Object.keys(room._reservedSeats)` | Clients with reserved but unused seats |

The initial room creation metadata (`roomName`, `clientOptions`, `processId`) is stored earlier — when a room is first created — via `presence.hset(getRoomRestoreListKey(), room.roomId, ...)` inside `createRoom()`.

Sources: [packages/core/src/MatchMaker.ts:511-518](), [packages/core/src/utils/DevMode.ts:74-122]()

### Shutdown Close Code

In dev mode, `lockAndDisposeAll()` calls the *default* `Room.prototype.onBeforeShutdown` implementation rather than any user override. This sends `CloseCode.MAY_TRY_RECONNECT` (`4010`) to all clients, which the client SDK interprets as a signal to attempt automatic reconnection.

```
// packages/core/src/MatchMaker.ts (lockAndDisposeAll)
if (isDevMode) {
  Room.prototype.onBeforeShutdown.call(room);  // sends MAY_TRY_RECONNECT
} else {
  room.onBeforeShutdown();                     // sends SERVER_SHUTDOWN
}
```

Sources: [packages/core/src/MatchMaker.ts:690-698](), [packages/core/src/Room.ts:549-555]()

---

## Startup: Restoring Rooms from Cache

**Diagram: `accept` → `reloadFromCache` flow**

```mermaid
sequenceDiagram
    participant MM as "MatchMaker.accept()"
    participant DM as "DevMode.reloadFromCache()"
    participant P as "Presence (hgetall)"
    participant F as "handleCreateRoom()"
    participant R as "Room instance"

    MM->>MM: "healthCheckAllProcesses()"
    MM->>DM: "await reloadFromCache()"
    DM->>P: "hgetall('roomhistory')"
    P-->>DM: "{ roomId: roomHistoryJSON, ... }"
    loop "for each [roomId, roomHistory]"
        DM->>F: "handleCreateRoom(roomName, clientOptions, roomId)"
        F-->>DM: "recreatedRoomListing"
        DM->>R: "(room.state as Schema).restore(rawState)"
        loop "for each client in roomHistory.clients"
            DM->>R: "remoteRoomCall(_reserveSeat, [sessionId, {}, {}, 20, false, reconnectionToken])"
        end
        DM->>R: "room.onRestoreRoom?.(roomHistory['cache'])"
    end
```

Sources: [packages/core/src/utils/DevMode.ts:29-72](), [packages/core/src/MatchMaker.ts:132-173]()

`reloadFromCache()` is called from `accept()` after the health check phase completes. It reads all entries from the `"roomhistory"` presence hash and, for each one:

1. **Recreates the room** by calling `handleCreateRoom(roomName, clientOptions, roomId)` with the original `roomId` as the third argument. `handleCreateRoom` uses this to set `room.roomId = restoringRoomId` directly, preserving the identity of the room across restarts.

2. **Restores state** by calling `(room.state as Schema).restore(rawState)` with the JSON-parsed state. This is a `@colyseus/schema` operation.

3. **Reserves seats** for each cached client via `remoteRoomCall(_reserveSeat, ...)`, passing the original `sessionId` and `reconnectionToken`. Seats are reserved for 20 seconds, giving clients time to reconnect.

4. **Calls `onRestoreRoom`** on the room instance with the developer-defined custom cache data returned by `onCacheRoom` at shutdown.

### ProcessId Preservation

A stable `processId` is important for distributed setups. In dev mode, `setup()` calls `getPreviousProcessId()` before generating a new ID:

```
// packages/core/src/MatchMaker.ts (setup)
if (isDevMode) { processId = await getPreviousProcessId(); }
if (!processId) { processId = generateId(); }
```

`getPreviousProcessId()` reads from the `"processhistory"` presence hash key via `presence.hget(getProcessRestoreKey(), hostname)`.

Sources: [packages/core/src/MatchMaker.ts:106-110](), [packages/core/src/utils/DevMode.ts:124-134]()

---

## Room Hooks

Two optional lifecycle hooks on the `Room` class are exclusively called by the dev mode system.

**Diagram: devMode-specific Room hooks**

```mermaid
flowchart LR
    subgraph "Shutdown (cacheRoomHistory)"
        A["room.onCacheRoom()"]
        B["returns any serializable value"]
        A --> B
    end
    subgraph "Startup (reloadFromCache)"
        C["room.onRestoreRoom(cached)"]
        D["receives value from onCacheRoom"]
        D --> C
    end
    B -.->|"stored in presence roomhistory"| D
```

Sources: [packages/core/src/Room.ts:558-570](), [packages/core/src/utils/DevMode.ts:74-122]()

| Hook | When called | Argument | Return value |
|---|---|---|---|
| `onCacheRoom()` | Shutdown, inside `cacheRoomHistory` | none | Any JSON-serializable value |
| `onRestoreRoom(cached?)` | Startup, inside `reloadFromCache` | Value returned by `onCacheRoom` | void |

Both are optional. If neither is defined, only the schema `state` and client seat reservations are persisted.

---

## Other devMode Behavioral Differences

Beyond caching, `isDevMode` changes several behaviors throughout the codebase:

| Location | Production behavior | Dev mode behavior |
|---|---|---|
| `Room.onMessageFallbacks` ([Room.ts:261-274]()) | Close client connection on unregistered message type | Send `ErrorCode.INVALID_PAYLOAD` error to client instead |
| `Room.roomId` setter ([Room.ts:441-447]()) | Throws after `onCreate` completes | Allows setting `roomId` at any time |
| `gracefullyShutdown` disconnect code ([MatchMaker.ts:730-734]()) | `CloseCode.SERVER_SHUTDOWN` | `CloseCode.MAY_TRY_RECONNECT` |
| `healthCheckProcessId` cleanup ([MatchMaker.ts:930-932]()) | Removes stale rooms from the driver | Skips removal (preserves room cache) |
| `buildSeatReservation` ([MatchMaker.ts:850-852]()) | No extra fields | Adds `devMode: true` to the seat reservation object |
| `createRoom` WORKAROUND ([MatchMaker.ts:458-467]()) | Throws if no processId | Awaits `onReady` before proceeding |

Sources: [packages/core/src/MatchMaker.ts:458-519](), [packages/core/src/MatchMaker.ts:842-859](), [packages/core/src/Room.ts:261-274](), [packages/core/src/Room.ts:441-447]()

---

## Presence Storage Keys

The dev mode cache is stored entirely within the presence backend (by default, `LocalPresence`). No file I/O occurs during the main cache/restore cycle.

| Presence key | Type | Content |
|---|---|---|
| `"roomhistory"` (via `getRoomRestoreListKey()`) | Hash | Maps `roomId → JSON roomHistory` objects |
| `"processhistory"` (via `getProcessRestoreKey()`) | Hash | Maps `hostname → processId` |

The helper functions `hasDevModeCache()`, `getDevModeCache()`, and `writeDevModeCache()` in `DevMode.ts` reference a `.devmode.json` file at the working directory, but the primary cache/restore path for rooms uses presence store hashes, not the filesystem.

Sources: [packages/core/src/utils/DevMode.ts:1-134]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/package.json
- bundles/colyseus/test/Driver.test.ts
- bundles/colyseus/test/Integration.test.ts
- bundles/colyseus/test/MatchMaker.test.ts
- bundles/colyseus/test/Room.test.ts
- bundles/colyseus/test/RoomIntegration.test.ts
- bundles/colyseus/test/Server.test.ts
- bundles/colyseus/test/Stats.test.ts
- bundles/colyseus/test/utils/index.ts
- packages/core/src/Protocol.ts
- packages/drivers/drizzle-driver/package.json
- packages/drivers/drizzle-driver/src/PostgresDriver.ts
- packages/drivers/drizzle-driver/src/utils.ts
- packages/example/package.json
- packages/serializer/legacy-schema-serializer/package.json
- packages/testing/package.json
- pnpm-lock.yaml

</details>



This page covers the `@colyseus/testing` package and the patterns used across the Colyseus test suite for testing rooms, matchmaking, and lifecycle hooks without requiring a live deployment. For information on load testing running bots against a live server, see [9.3](#9.3). For the development-mode hot-reload system, see [9.1](#9.1).

---

## Package Overview

`@colyseus/testing` ([packages/testing/package.json]()) is a small utility package that provides in-process mocks for WebSocket clients, seat reservation helpers, and timing utilities. It is designed to be used alongside any Node.js test runner (mocha is used throughout the monorepo).

| Property | Value |
|---|---|
| Package name | `@colyseus/testing` |
| Source entry | `packages/testing/src/index.ts` |
| Peer dependencies | `@colyseus/core`, `@colyseus/sdk`, `@colyseus/tools` |
| Runtime dependency | `httpie` |
| Node.js requirement | `>= 22.x` |

The utilities remove the need to spin up a real WebSocket server for unit-level and matchmaker-level tests. Integration tests that do require a real transport are also covered in the patterns below.

---

## Two Testing Approaches

Colyseus tests split into two distinct strategies depending on what is being verified.

**Testing Approach Comparison**

```mermaid
flowchart LR
  subgraph "Unit / Matchmaker Tests"
    direction TB
    A["matchMaker.setup()"]
    B["createDummyClient()"]
    C["WebSocketClient (mock)"]
    D["confirmJoinRoom()"]
    A --> B --> C --> D
  end

  subgraph "Integration Tests"
    direction TB
    E["Server + WebSocketTransport"]
    F["matchMaker.setup(presence, driver)"]
    G["server.listen(PORT)"]
    H["SDKClient.joinOrCreate()"]
    E --> F --> G --> H
  end
```

Sources: [bundles/colyseus/test/utils/index.ts:1-160](), [bundles/colyseus/test/MatchMaker.test.ts:14-68](), [bundles/colyseus/test/Integration.test.ts:29-68]()

| Approach | Transport | Suitable for |
|---|---|---|
| Mock (unit) | None — in-process only | Room lifecycle, matchmaking logic, reconnection |
| Integration | `WebSocketTransport` + real TCP port | Protocol correctness, state sync, SDK interop |

---

## Core Utilities

### `WebSocketClient`

[bundles/colyseus/test/utils/index.ts:52-145]()

`WebSocketClient` is a mock that implements both the `Client` and `ClientPrivate` interfaces from `@colyseus/core`. It stores sent messages and errors in plain arrays and uses an `EventEmitter` (`RawClient`) as its underlying transport ref. No actual network I/O occurs.

**`WebSocketClient` structure**

```mermaid
classDiagram
  class WebSocketClient {
    +id: string
    +sessionId: string
    +state: ClientState
    +messages: any[]
    +errors: any[]
    +reconnectionToken: any
    -ref: RawClient
    -_enqueuedMessages: any[]
    +send(message)
    +sendBytes(type, bytes, options)
    +receive(message)
    +getMessageAt(index) any
    +confirmJoinRoom(room, reconnectionToken?)
    +error(code, message)
    +leave(code?)
    +close(code?)
    +terminate(code?)
  }

  class RawClient {
    +readyState: number
    <<EventEmitter>>
  }

  WebSocketClient --> RawClient : "ref"
```

Sources: [bundles/colyseus/test/utils/index.ts:48-145]()

Key members:

| Member | Purpose |
|---|---|
| `messages: any[]` | Accumulates every value passed to `send()` or `sendBytes()` |
| `errors: any[]` | Accumulates every `[code, message]` pair passed to `error()` |
| `_enqueuedMessages: any[]` | Holds messages sent while `state === ClientState.JOINING`; cleared by `confirmJoinRoom()` |
| `getMessageAt(index)` | Returns the message at `messages[index]` after running it through `unpack()` (msgpackr) |
| `receive(message)` | Emits a `"message"` event on the inner `RawClient`, simulating an incoming message from the client |

#### `confirmJoinRoom(room, reconnectionToken?)`

[bundles/colyseus/test/utils/index.ts:106-118]()

This is the core method that simulates a client completing the WebSocket join handshake. It:

1. Calls the internal `room['_onJoin'](this, context, opts)` with a localhost `AuthContext`.
2. Sets `client.state` to `ClientState.JOINED`.
3. Deletes `_enqueuedMessages`, releasing any enqueued messages.

```
await client.confirmJoinRoom(room);
// room.clients now contains this client
```

When testing reconnection scenarios, pass the original client's `reconnectionToken` as the second argument:

```
await reconnectingClient.confirmJoinRoom(room, originalClient.reconnectionToken);
```

---

### `createEmptyClient()`

[bundles/colyseus/test/utils/index.ts:147-149]()

Returns a new `WebSocketClient` with no `id` or `sessionId` set. Useful when a client reference is needed but seat reservation details are irrelevant to the test.

```
const client = createEmptyClient();
// client.id  → undefined
// client.sessionId → undefined
```

---

### `createDummyClient(seatReservation, options?)`

[bundles/colyseus/test/utils/index.ts:151-155]()

Creates a `WebSocketClient` initialized with the `sessionId` from an `ISeatReservation`. This ties the mock client to a specific reservation produced by `matchMaker.joinOrCreate()` or `matchMaker.create()`.

```
const reservation = await matchMaker.joinOrCreate("myRoom");
const client = createDummyClient(reservation);
// client.sessionId === reservation.sessionId
```

The optional `options` object is attached directly to the client instance and is available inside `onAuth` and `onJoin` hooks as the `options` argument.

---

### `timeout(ms?)`

[bundles/colyseus/test/utils/index.ts:157-159]()

Returns a `Promise<void>` that resolves after `ms` milliseconds (default: `200`). Used throughout the test suite to yield to the event loop, wait for async hooks, or let timers fire before making assertions.

```
await timeout(50);   // wait 50ms
await timeout();     // wait 200ms (default)
```

---

## Test Setup and Teardown

### Matchmaker Initialization

`matchMaker.setup(presence?, driver?)` must be called before any matchmaking operations. In unit tests it is called without a real transport; in integration tests it receives a `Presence` and a `Driver` instance.

`matchMaker.gracefullyShutdown()` disposes all active rooms and clears internal state. It is called in `afterEach` to ensure test isolation.

**Lifecycle for mock-based tests:**

```mermaid
sequenceDiagram
  participant T as "Test Suite (before)"
  participant MM as "matchMaker"
  participant D as "Driver"

  T->>MM: "setup(undefined, driver)"
  T->>MM: "defineRoomType(...)"
  T->>D: "boot() (if implemented)"

  loop "Each test"
    T->>D: "clear()"
    T->>MM: "setup(undefined, driver)"
    T->>MM: "accept()"
    Note over T: "run test"
    T->>MM: "gracefullyShutdown()"
  end

  T->>D: "clear()"
  T->>D: "shutdown()"
```

Sources: [bundles/colyseus/test/MatchMaker.test.ts:14-67]()

The `beforeEach` call to `matchMaker.setup()` re-initializes the shutdown guard, which is required after `gracefullyShutdown()` marks the matchmaker as shutting down. `matchMaker.accept()` re-enables new room creation.

### Integration Server Setup

Integration tests that exercise the full transport layer follow this pattern:

```mermaid
sequenceDiagram
  participant T as "Test Suite (before)"
  participant S as "Server"
  participant MM as "matchMaker"
  participant TR as "WebSocketTransport"

  T->>TR: "new WebSocketTransport({...})"
  T->>S: "new Server({ presence, driver, transport })"
  T->>MM: "setup(presence, driver)"
  T->>S: "define('room', RoomClass)"
  T->>S: "listen(PORT)"

  loop "Each test"
    T->>MM: "stats.reset()"
    T->>D: "clear()"
    Note over T: "run test using SDKClient"
  end

  T->>S: "gracefullyShutdown(false)"
  T->>D: "clear()"
```

Sources: [bundles/colyseus/test/Integration.test.ts:29-68]()

The `gracefullyShutdown(false)` call with `false` skips a `process.exit()` that would otherwise terminate the test process.

---

## Testing Room Lifecycle Hooks

### `onCreate` and `onJoin`

For hooks that require no client interaction, define the room inline and assert on side effects after the seat reservation is made. `confirmJoinRoom` triggers both `onAuth` and `onJoin`.

```
matchMaker.defineRoomType('myroom', class _ extends Room {
  onCreate(options) { /* ... */ }
  onJoin(client, options) { /* ... */ }
});

const reservation = await matchMaker.joinOrCreate("myroom", { key: "value" });
const room = matchMaker.getLocalRoomById(reservation.roomId);
const client = createDummyClient(reservation);
await client.confirmJoinRoom(room);
// now assert on room.clients, room state, etc.
```

Sources: [bundles/colyseus/test/MatchMaker.test.ts:270-295]()

### `onLeave` and Reconnection

`client.close()` triggers the `"close"` event on the inner `RawClient`, which causes the room to invoke `onLeave`. `client.terminate()` emits `"close"` with a numeric code.

```
client.close();         // clean disconnect (no code)
client.terminate(1001); // disconnect with code 1001
```

For reconnection tests, `client.reconnectionToken` is set by `confirmJoinRoom` and can be passed to `matchMaker.reconnect()`:

```
await matchMaker.reconnect(room.roomId, { reconnectionToken: client.reconnectionToken });
const reconnectingClient = createDummyClient(reservation);
await reconnectingClient.confirmJoinRoom(room, client.reconnectionToken);
```

Sources: [bundles/colyseus/test/MatchMaker.test.ts:270-401]()

### `onMessage`

The mock client's `receive(message)` method injects a message into the room as if it arrived over WebSocket. The message is serialized through `pack()` (msgpackr) before being emitted, matching the real transport behavior.

To inspect messages sent *back* to the client by the room, read from `client.messages`. Use `client.getMessageAt(index)` to get a decoded message.

```
// inject message from client
client.receive({ type: "ping", payload: 42 });

// read response from room
const response = client.getMessageAt(0);
```

Sources: [bundles/colyseus/test/utils/index.ts:86-104]()

---

## Shared Test Room Fixtures

The test utilities file exports several ready-made room classes for common scenarios.

| Class | `maxClients` | Notable behavior |
|---|---|---|
| `DummyRoom` | unlimited | Broadcasts all messages via wildcard `"*"` handler |
| `Room2Clients` | 2 | Same as `DummyRoom`; useful for lock tests |
| `Room2ClientsExplicitLock` | 2 | Responds to `"lock"` message by calling `this.lock()` |
| `Room3Clients` | 3 | Same as `DummyRoom` |
| `ReconnectRoom` | 4 | `onLeave` calls `allowReconnection(client, 0.2)` (200 ms window) |
| `ReconnectTokenRoom` | 4 | `onLeave` calls `allowReconnection(client, 10)` with manual token; exposes `token: Deferred` |
| `RoomWithAsync` | 1 | All hooks (`onAuth`, `onLeave`, `onDispose`) have configurable async delays |

Sources: [bundles/colyseus/test/utils/index.ts:161-286]()

---

## Relationship Between Mock and Real Clients

The diagram below maps the mock objects to their real-world counterparts in the codebase.

**Mock vs Real Client Correspondence**

```mermaid
flowchart LR
  subgraph "Test Code"
    WC["WebSocketClient\n(mock)"]
    RC["RawClient\n(EventEmitter)"]
    WC --> RC
  end

  subgraph "@colyseus/core"
    CI["Client interface"]
    CPI["ClientPrivate interface"]
    CS["ClientState enum"]
  end

  subgraph "@colyseus/ws-transport"
    WsClient["Real ws.WebSocket\nclient"]
  end

  WC -- "implements" --> CI
  WC -- "implements" --> CPI
  WC -- "uses" --> CS
  WsClient -- "also implements" --> CI
```

Sources: [bundles/colyseus/test/utils/index.ts:52-60]()

`WebSocketClient.confirmJoinRoom()` reproduces the sequence that `WebSocketTransport` performs when a real client connects: it calls `room['_onJoin']` with an `AuthContext` and a `skipHandshake` flag set to `true` when a `reconnectionToken` is supplied.

---

## Presence and Driver Variants

Integration test suites iterate over multiple `Presence` and `Driver` implementations to ensure the same behavior across backends. The `DRIVERS` and `PRESENCE_IMPLEMENTATIONS` arrays in the test utilities control which combinations are tested.

```
export const DRIVERS = [
  LocalDriver,
  // RedisDriver,
  // PostgresDriver,
];

export const PRESENCE_IMPLEMENTATIONS = [
  LocalPresence,
  // RedisPresence
];
```

[bundles/colyseus/test/utils/index.ts:36-46]()

Redis and Postgres variants are commented out in the default configuration and are enabled when the corresponding infrastructure is available. The test loop in `MatchMaker.test.ts` and `Integration.test.ts` iterates over these arrays, running the full test suite once per combination.

Sources: [bundles/colyseus/test/MatchMaker.test.ts:7-10](), [bundles/colyseus/test/Integration.test.ts:21-26]()

---

# Page: Load Testing

# Load Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/loadtest/package.json
- packages/loadtest/src/index.ts

</details>



The `@colyseus/loadtest` package provides a CLI tool and runtime harness for simulating multiple simultaneous Colyseus clients against a running server. It is intended for stress-testing room behavior, measuring network throughput, and observing server stability under load. This page covers the tool's CLI interface, the `Options` and `MainCallback` types, the terminal UI panels, and the expected bot script format.

For unit testing individual room lifecycle hooks in isolation, see [9.2](#9.2). For monitoring a live server's room counts and CCU, see [8.4](#8.4).

---

## Package Overview

| Field | Value |
|---|---|
| Package name | `@colyseus/loadtest` |
| Version | `0.17.8` |
| Binary | `colyseus-loadtest` (via `bin.cjs`) |
| Key dependencies | `@colyseus/sdk`, `blessed`, `minimist`, `ws` |
| Entry point | `packages/loadtest/src/index.ts` |

Sources: [packages/loadtest/package.json:1-63]()

---

## CLI Usage

The `colyseus-loadtest` binary is invoked with a bot script and a set of flags:

```
colyseus-loadtest <bot-script.ts> --endpoint ws://localhost:2567 --room my_room
```

### CLI Flags

| Flag | Default | Description |
|---|---|---|
| `--endpoint` | `ws://localhost:2567` | WebSocket server endpoint |
| `--room` | _(required if no `--roomId`)_ | Room handler name |
| `--roomId` | _(required if no `--room`)_ | Join a specific room by ID |
| `--numClients` | `1` | Number of simulated clients |
| `--delay` | `0` | Milliseconds between each client connection attempt |
| `--reestablishAllDelay` | `0` | Milliseconds between full reconnection cycles; `0` disables cycling |
| `--retryFailed` | `0` | Milliseconds before retrying a failed connection |
| `--project` | — | Path to a `tsconfig.json` for TypeScript compilation |
| `--output` | — | File path for persisting log output |

Sources: [packages/loadtest/src/index.ts:65-83](), [packages/loadtest/src/index.ts:87-98]()

---

## Public API

The package exports three types and one function.

### `cli(main: MainCallback)`

The single exported function that bootstraps the entire load test. It parses CLI arguments, constructs the `Options` object, initializes the blessed terminal UI, monkey-patches the `@colyseus/sdk` `Client` prototype methods, and then calls the user-supplied `main` callback once per simulated client.

[packages/loadtest/src/index.ts:31-510]()

### `MainCallback`

```typescript
type MainCallback = (options: Options) => Promise<void>
```

The function the bot script must export as its default or named export. It is called once per simulated client. The `options.clientId` field is the zero-based index of the current client within the run, which can be used to vary bot behavior per client.

### `Options`

```typescript
type Options = {
    endpoint: string,
    roomName: string,
    roomId: string,
    numClients: number,
    delay: number,
    logLevel: string,
    reestablishAllDelay: number,
    retryFailed: number,
    output: string,
    requestJoinOptions?: RequestJoinOperations,
    clientId: number,
}
```

`Options` is populated from CLI flags and passed verbatim into each `MainCallback` invocation. `clientId` is injected at call time and is not a CLI flag.

### `RequestJoinOperations`

```typescript
type RequestJoinOperations = {
    requestNumber?: number,
}
```

An optional field on `Options` that can be set by the bot script to tag requests.

Sources: [packages/loadtest/src/index.ts:11-29]()

---

## Connection Lifecycle

**Connection flow diagram:**

```mermaid
sequenceDiagram
    participant "cli()" as cli
    participant "connectAll()" as connectAll
    participant "connect()" as connect
    participant "MainCallback" as bot
    participant "Client (SDK)" as sdk
    participant "handleClientJoin()" as tracker

    cli->>connectAll: "start loop (numClients)"
    loop "for i = 0 to numClients"
        connectAll->>connect: "connect(main, i)"
        connect->>bot: "await main({ ...options, clientId: i })"
        bot->>sdk: "client.joinOrCreate / join / create / joinById"
        sdk-->>tracker: "intercepted by monkey-patch"
        tracker->>tracker: "track bytes, update stats"
        tracker-->>bot: "Room returned"
        bot-->>connect: "resolved"
        connect-->>connectAll: "next iteration (+ delay)"
    end
    alt "reestablishAllDelay > 0"
        cli->>cli: "await timer.setTimeout(reestablishAllDelay)"
        cli->>connectAll: "reestablishAll(): close all, reconnect"
    end
```

Sources: [packages/loadtest/src/index.ts:400-428](), [packages/loadtest/src/index.ts:493-509]()

**Client prototype interception diagram:**

```mermaid
flowchart TD
    A["cli()"] --> B["Save original Client.prototype methods"]
    B --> C["Patch joinOrCreate"]
    B --> D["Patch create"]
    B --> E["Patch join"]
    B --> F["Patch joinById"]
    C & D & E & F --> G["handleClientJoin(room)"]
    G --> H["Track bytesReceived via ws message listener"]
    G --> I["Wrap ws.send to count bytesSent"]
    G --> J["Increment currentStats.connected / totalStats.connected"]
    G --> K["Register room.onLeave to increment disconnected"]
    G --> L["Push room to connections[]"]
```

Sources: [packages/loadtest/src/index.ts:430-463](), [packages/loadtest/src/index.ts:465-490]()

---

## Terminal UI Panels

The UI is built with the `blessed` library and renders a multi-panel terminal interface. The panels update every second.

**Panel layout:**

```mermaid
block-beta
    columns 3
    header["headerBox\n(70% wide)"]:2 clients["clientsBox\n(30% wide)"]:1
    log["logBox\n(70% wide, scrollable)"]:2 stats["processingBox + networkingBox\n(30% wide)"]:1
```

### `headerBox`

Located at the top-left (70% width). Displays:

| Field | Source |
|---|---|
| `endpoint` | `options.endpoint` from CLI |
| `room` | `options.roomName` or `options.roomId` |
| `serialization method` | `room.serializerId` (set on first join) |
| `time elapsed` | Computed from `loadTestStartTime` |

Sources: [packages/loadtest/src/index.ts:123-140](), [packages/loadtest/src/index.ts:430-434]()

### `clientsBox`

Located at the top-right (30% width). Displays live client counts drawn from `currentStats`:

| Field | Meaning |
|---|---|
| `numClients` | Target number of clients (from CLI) |
| `connected` | Currently connected rooms |
| `disconnected` | Rooms that have left since last cycle |
| `failed` | Connection attempts that threw an error |

Sources: [packages/loadtest/src/index.ts:142-176]()

### `processingBox`

Located below `clientsBox`. Updated every 1 second:

- **memory** — `process.memoryUsage().heapUsed` in MB
- **cpu** — Percentage computed from `process.cpuUsage()` delta

Sources: [packages/loadtest/src/index.ts:178-195](), [packages/loadtest/src/index.ts:355-375]()

### `networkingBox`

Located below `processingBox`. Tracks cumulative WebSocket traffic across all clients:

- **bytes received** — Sum of `Uint8Array(event.data).length` for all `message` events
- **bytes sent** — Sum of `data.byteLength` for all intercepted `ws.send` calls

Sources: [packages/loadtest/src/index.ts:197-213](), [packages/loadtest/src/index.ts:379-384](), [packages/loadtest/src/index.ts:436-447]()

### `logBox`

Located below `headerBox` (70% width, scrollable). All `console.log`, `console.warn`, `console.info`, `console.debug`, and `console.error` calls are redirected here with color-coded prefixes:

| Method | Color tag |
|---|---|
| `console.debug` | `{grey-fg}` |
| `console.log` | _(plain)_ |
| `console.warn` | `{yellow-fg}` |
| `console.info` | `{blue-fg}` |
| `console.error` | `{red-fg}` |

`console.error` also increments `totalStats.errors`.

Sources: [packages/loadtest/src/index.ts:215-241](), [packages/loadtest/src/index.ts:252-278]()

---

## Statistics Tracking

Two stat objects are maintained in parallel:

| Object | Resets on | Purpose |
|---|---|---|
| `currentStats` | Each `reestablishAll()` cycle | Reflects live state of current connection batch |
| `totalStats` | Never | Accumulated over entire run; written to output file on exit |

`totalStats` additionally tracks `errors` (incremented on every `console.error` call).

Sources: [packages/loadtest/src/index.ts:142-153]()

---

## Log File Output

When `--output <path>` is provided:

1. If a file already exists at that path, it is renamed to `<basename>.bkp` before a new file is created.
2. Options are written as a header section.
3. All `console.error` messages are written via `logWriter.write()`.
4. On process exit, a summary section is appended containing total connected, failed, and error counts followed by the full log panel contents.

Sources: [packages/loadtest/src/index.ts:32-58](), [packages/loadtest/src/index.ts:114-119](), [packages/loadtest/src/index.ts:285-305]()

---

## Bot Script Format

A bot script is a TypeScript (or JavaScript) module that calls `cli()` with a `MainCallback`. The callback is invoked once per client. The `Client` class is imported from `@colyseus/sdk`.

**Minimal example structure:**

```typescript
// bot.ts
import { cli, Options } from "@colyseus/loadtest";
import { Client } from "@colyseus/sdk";

async function main(options: Options) {
    const client = new Client(options.endpoint);
    const room = await client.joinOrCreate(options.roomName);

    room.onMessage("*", (type, message) => {
        // handle messages
    });

    room.onLeave(() => {
        // handle disconnect
    });
}

cli(main);
```

Key points:
- `options.clientId` is the zero-based index of this particular simulated client; useful for staggering behavior.
- The `Client` prototype methods (`joinOrCreate`, `join`, `create`, `joinById`) are monkey-patched by `cli()` before `main` is called, so stats collection is automatic — the bot script does not need to manage it.
- The bot script should not exit `main` before the intended session duration ends, since `cli` awaits the promise.

Sources: [packages/loadtest/src/index.ts:400-406](), [packages/loadtest/src/index.ts:465-490]()

---

## Reconnection Cycling

When `--reestablishAllDelay <ms>` is set to a nonzero value, after the initial `connectAll()` completes, the harness enters an infinite loop:

1. Wait `reestablishAllDelay` milliseconds.
2. Call `reestablishAll()`: close all `connections[]` entries via `room.connection.close()`, splice the array to empty, then run `connectAll()` again.

This is useful for simulating client churn or testing room disposal and recreation behavior.

Sources: [packages/loadtest/src/index.ts:418-428](), [packages/loadtest/src/index.ts:496-504]()

---

## Signal Handling and Shutdown

The harness registers handlers for `SIGINT`, `SIGTERM`, `SIGUSR2`, and the `exit` event. All paths lead to `beforeExit()`, which:

1. Writes the final log summary to the output file (if configured).
2. Calls `process.exit(1)` if the process exited with a nonzero code, otherwise `process.exit(0)`.

The terminal can also be exited interactively with `Escape`, `q`, or `Ctrl+C`.

Sources: [packages/loadtest/src/index.ts:243](), [packages/loadtest/src/index.ts:284-310]()

---

# Page: Debugging Tools

# Debugging Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/playground/package.json
- packages/playground/src/components/AuthTokenSection.tsx
- packages/playground/src/components/InspectConnection.tsx
- packages/playground/src/components/JoinRoomForm.tsx
- packages/playground/src/components/StateView.tsx
- packages/playground/src/sections/APIEndpoints.tsx
- packages/playground/src/sections/Playground.tsx
- packages/playground/src/sections/RealtimeRooms.tsx
- packages/sdk/CHANGELOG.md
- packages/sdk/package.json
- packages/sdk/rollup.config.mjs
- packages/sdk/src/debug.ts

</details>



**Purpose**: This page documents the debugging utilities available in Colyseus for diagnosing issues during development and testing. These tools help developers inspect message flow, state synchronization, matchmaking processes, and connection behavior.

For general development mode features like room caching and hot-reloading, see [Development Mode](#9.1). For performance testing tools, see [Load Testing](#9.3).

---

## Debug Functions

Colyseus provides a set of namespaced debug loggers built on the `debug` npm package. These loggers allow granular control over which subsystems produce diagnostic output, helping developers trace issues without being overwhelmed by irrelevant logs.

### Available Debug Functions

The following debug functions are exported from `@colyseus/core`:

| Function | Purpose | Subsystem |
|----------|---------|-----------|
| `debugMatchMaking` | Logs room creation, client matchmaking, and seat reservations | MatchMaker |
| `debugMessage` | Logs incoming and outgoing custom messages between clients and rooms | Message handling |
| `debugPatch` | Logs state synchronization patches, byte sizes, and change details | State sync |
| `debugError` | Logs errors that occur during room lifecycle and message processing | Error handling |
| `debugConnection` | Logs client connections, disconnections, and WebSocket events | Transport layer |
| `debugDriver` | Logs Driver operations (room metadata queries, storage) | Driver |
| `debugPresence` | Logs Presence pub/sub events and process discovery | Presence |
| `debugAndPrintError` | Enhanced error logging with stack traces | Error handling |

**Sources**: [packages/core/src/index.ts:51-60]()

### Enabling Debug Output

Debug functions are controlled via the `DEBUG` environment variable. Each function corresponds to a namespace that can be enabled individually or in groups:

```bash
# Enable all Colyseus debug output
DEBUG=colyseus:* npm start

# Enable specific subsystems
DEBUG=colyseus:matchmaking,colyseus:patch npm start

# Enable all except specific subsystems
DEBUG=colyseus:*,-colyseus:connection npm start

# Enable all debug output from all packages
DEBUG=* npm start
```

The namespace hierarchy follows the pattern `colyseus:<subsystem>`, allowing wildcard matching for flexible control.

**Sources**: [pnpm-lock.yaml:180-182]()

### Debug Usage in State Synchronization

```mermaid
sequenceDiagram
    participant Room as "Room Instance"
    participant Serializer as "SchemaSerializer"
    participant debugPatch as "debugPatch Logger"
    participant Client1 as "Client 1"
    participant Client2 as "Client 2"

    Note over Room,Serializer: Simulation tick occurs
    Room->>Serializer: applyPatches(clients)
    
    alt debugPatch.enabled
        Serializer->>Serializer: dumpChanges(encoder.state)
        Serializer->>debugPatch: Store changes metadata
    end
    
    Serializer->>Serializer: encoder.encode(iterator)
    Serializer->>Client1: send patch bytes
    Serializer->>Client2: send patch bytes
    
    alt debugPatch.enabled
        Serializer->>debugPatch: Log("%d bytes sent to %d clients, %j")
        debugPatch-->>Console: "42 bytes sent to 2 clients, {...}"
    end
```

**Sources**: [packages/core/src/serializer/SchemaSerializer.ts:110-112](), [packages/core/src/serializer/SchemaSerializer.ts:173-180]()

### debugPatch Usage Pattern

The `debugPatch` logger is particularly useful for diagnosing state synchronization issues. It tracks the binary patch size and detailed change information:

```typescript
// From SchemaSerializer.applyPatches()
if (debugPatch.enabled) {
  (debugPatch as any).dumpChanges = dumpChanges(this.encoder.state);
}

// ... encode and send patches ...

if (debugPatch.enabled) {
  debugPatch(
    '%d bytes sent to %d clients, %j',
    encodedChanges.length,
    clients.length,
    (debugPatch as any).dumpChanges,
  );
}
```

When enabled, this produces output like:
```
colyseus:patch 42 bytes sent to 2 clients, {"Player": {"x": 100, "y": 200}}
```

**Sources**: [packages/core/src/serializer/SchemaSerializer.ts:110-180]()

---

## SchemaSerializerDebug

`SchemaSerializerDebug` is an alternative serializer that extends `SchemaSerializer` to write comprehensive debugging information to a file. While currently commented out in the codebase, it serves as a reference implementation for deep state synchronization debugging.

### Architecture

```mermaid
graph TB
    SchemaSerializer["SchemaSerializer<br/>(packages/core/src/serializer/SchemaSerializer.ts)"]
    SchemaSerializerDebug["SchemaSerializerDebug<br/>(packages/core/src/serializer/SchemaSerializerDebug.ts)<br/>COMMENTED OUT"]
    DebugFile["schema-debug.txt<br/>Debug output file"]
    
    SchemaSerializerDebug -->|"extends"| SchemaSerializer
    SchemaSerializerDebug -->|"writes to"| DebugFile
    
    subgraph "Logged Information"
        Handshake["handshake:<br/>byte array"]
        FullState["state:{sessionId}:<br/>byte array"]
        Patch["patch:{sessionId}:<br/>byte array"]
        Changes["#{sessionId}:<br/>debugChangesDeep output"]
    end
    
    DebugFile --- Handshake
    DebugFile --- FullState
    DebugFile --- Patch
    DebugFile --- Changes
```

**Sources**: [packages/core/src/serializer/SchemaSerializerDebug.ts:1-148]()

### Output Format

The `SchemaSerializerDebug` writes four types of entries to the debug file:

1. **Handshake**: Initial state schema definition sent to clients
   ```
   handshake:1,2,3,4,5,6,...
   ```

2. **Full State**: Complete state snapshot for a specific client
   ```
   state:abc123:10,20,30,40,...
   ```

3. **State Patches**: Incremental updates sent to each client
   ```
   patch:abc123:5,10,15,20,...
   ```

4. **Deep Change Analysis**: Human-readable change descriptions
   ```
   #abc123:Player.x changed from 50 to 100
   #abc123:Player.y changed from 75 to 150
   ```

Each entry includes the `sessionId` to correlate events across multiple clients, making it possible to debug client-specific state visibility issues (especially when using `@view()` filters).

**Sources**: [packages/core/src/serializer/SchemaSerializerDebug.ts:28-145]()

### Implementation Details

The debug serializer overrides three key methods:

| Method | Purpose | Debug Output |
|--------|---------|--------------|
| `getFullState(client)` | Generate initial state snapshot | `state:{sessionId}:{bytes}` |
| `applyPatches(clients)` | Generate and send state patches | `#{sessionId}:{changes}`<br/>`patch:{sessionId}:{bytes}` |
| `handshake()` | Generate schema definition | `handshake:{bytes}` |

The implementation uses `Schema.debugChangesDeep()` from `@colyseus/schema` to produce detailed change descriptions before encoding to binary format.

**Sources**: [packages/core/src/serializer/SchemaSerializerDebug.ts:28-145]()

---

## Latency Simulation

The `simulateLatency()` method on the `Transport` class allows developers to artificially introduce network latency during testing. This helps identify race conditions, timing bugs, and synchronization issues that only manifest under poor network conditions.

### Transport Interface

```mermaid
classDiagram
    class Transport {
        <<abstract>>
        +protocol?: string
        +server?: Server
        +listen(port, hostname, backlog, listener) Transport
        +shutdown() void
        +simulateLatency(milliseconds: number) void*
    }
    
    class WSTransport {
        +simulateLatency(milliseconds: number)
    }
    
    class UWebSocketsTransport {
        +simulateLatency(milliseconds: number)
    }
    
    class TCPTransport {
        +simulateLatency(milliseconds: number)
    }
    
    class H3Transport {
        +simulateLatency(milliseconds: number)
    }
    
    Transport <|-- WSTransport
    Transport <|-- UWebSocketsTransport
    Transport <|-- TCPTransport
    Transport <|-- H3Transport
    
    note for Transport "Abstract method - each<br/>transport implements<br/>message delay logic"
```

**Sources**: [packages/core/src/Transport.ts:16]()

### Usage

```typescript
import { Server } from '@colyseus/core';
import { WebSocketTransport } from '@colyseus/ws-transport';

const gameServer = new Server({
  transport: new WebSocketTransport(),
});

// Simulate 150ms network latency
gameServer.transport.simulateLatency(150);

gameServer.listen(2567);
```

Each transport implementation handles latency simulation differently:
- **WebSocket transports**: Delay message sending using `setTimeout()`
- **TCP transport**: Buffer messages and flush after delay
- **HTTP/3 transport**: Delay packet transmission

The simulated latency applies to **all outgoing messages** from the server to clients, including:
- Initial state snapshots (`Protocol.ROOM_STATE`)
- State patches (`Protocol.ROOM_STATE_PATCH`)
- Custom messages (`Protocol.ROOM_DATA`)
- Error messages (`Protocol.ROOM_DATA_SCHEMA`)

**Sources**: [packages/core/src/Transport.ts:9-17]()

### Testing Strategy

```mermaid
graph LR
    Dev["Development<br/>simulateLatency(0)"]
    Test["Testing<br/>simulateLatency(50-150)"]
    Prod["Production<br/>No simulation"]
    
    Dev -->|"Add latency for testing"| Test
    Test -->|"Remove for deployment"| Prod
    
    subgraph "Latency Profiles"
        Good["Good: 50ms<br/>Local network"]
        Fair["Fair: 150ms<br/>Regional"]
        Poor["Poor: 300ms<br/>Intercontinental"]
    end
```

Recommended testing approach:
1. **0ms**: Development testing with instant feedback
2. **50-100ms**: Typical good network conditions
3. **150-250ms**: Average real-world latency
4. **300ms+**: Stress testing for poor connections

**Sources**: [packages/core/src/Transport.ts:16]()

---

## Integration with Development Mode

Debug tools integrate seamlessly with development mode features (see [Development Mode](#9.1)). When `isDevMode()` returns `true`, additional debugging capabilities are automatically enabled:

| Feature | Purpose | Related Debug Tool |
|---------|---------|-------------------|
| Room state caching | Preserve state across hot-reloads | Uses state serialization |
| LocalPresence persistence | Save presence data to `.devmode.json` | `debugPresence` |
| Enhanced error reporting | Detailed stack traces | `debugAndPrintError` |
| Schema debug logging | Automatic `schema-debug.txt` generation | `SchemaSerializerDebug` pattern |

**Sources**: [packages/core/src/index.ts:45]()

---

## Summary

Colyseus debugging tools provide multiple layers of diagnostic capability:

1. **Debug Functions**: Granular logging controlled via `DEBUG` environment variable
2. **SchemaSerializerDebug**: Deep state synchronization analysis with file-based logging
3. **Latency Simulation**: Artificial network delay for testing under realistic conditions
4. **Development Mode Integration**: Enhanced debugging in local development environments

These tools enable developers to diagnose issues efficiently without modifying production code or adding temporary logging statements.

**Sources**: [packages/core/src/index.ts:51-60](), [packages/core/src/serializer/SchemaSerializerDebug.ts:1-148](), [packages/core/src/Transport.ts:16]()

---

# Page: Client SDK

# Client SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/test/sdk/HTTP.test.ts
- packages/sdk/CHANGELOG.md
- packages/sdk/package.json
- packages/sdk/rollup.config.mjs
- packages/sdk/src/Client.ts
- packages/sdk/src/HTTP.ts
- packages/sdk/src/core/utils.ts
- packages/sdk/src/debug.ts
- packages/sdk/src/errors/Errors.ts
- packages/sdk/src/index.ts
- packages/sdk/test/client.test.ts
- packages/sdk/test/http.test.ts
- packages/sdk/test/util.ts

</details>



This page covers the `@colyseus/sdk` package: its purpose, supported environments, distribution targets, package structure, and the top-level exports of the `ColyseusSDK` class. Detailed treatment of individual subsystems is in the child pages:

- **Room connection and matchmaking methods** → see [ColyseusSDK and Room Connection](#10.1)
- **HTTP client** → see [HTTP Client](#10.2)
- **Automatic reconnection** → see [Client Reconnection](#10.3)

For the server-side counterparts (Room lifecycle, MatchMaker, state sync) see [Room System](#3) and [MatchMaker System](#4).

---

## Purpose

`@colyseus/sdk` is the official JavaScript/TypeScript client library for Colyseus servers. It is responsible for:

- Initiating and completing the matchmaking HTTP handshake with the server.
- Opening and maintaining the WebSocket (or WebTransport) connection to a specific room process.
- Decoding and applying server-side state patches on the client using `@colyseus/schema`.
- Providing a typed `HTTP` client for calling server-defined REST endpoints.
- Exposing an `Auth` module for authentication flows.

The package ships multiple build artifacts targeting different JavaScript environments and is the only official client for connecting to a Colyseus server from JavaScript/TypeScript applications.

Sources: [packages/sdk/package.json:1-112]()

---

## Supported Environments

| Environment | Build artifact | Notes |
|---|---|---|
| Browser (modern bundlers) | `build/index.mjs` / `build/index.cjs` | ESM and CJS with external deps |
| Browser (standalone embed) | `dist/colyseus.js` | UMD with all deps bundled; uses `fetch` |
| Cocos Creator | `dist/colyseus-cocos-creator.js` | UMD, uses `XMLHttpRequest` instead of `fetch` |
| Construct 3 | `dist/colyseus.js` | Same as browser embed |
| Decentraland | `dist/colyseus.js` (via `decentralandLibrary`) | Referenced by `decentralandLibrary.main` field |
| Node.js (≥ 12) | `build/index.mjs` / `build/index.cjs` | Uses the `ws` package for WebSocket |
| Discord Embedded SDK | Any of the above | Auto-detected; activates `discordURLBuilder` |

The difference between the Cocos Creator bundle and the standard browser bundle is the HTTP transport layer: the browser bundle uses the native `fetch` API, while the Cocos Creator bundle uses `XMLHttpRequest` for compatibility with the Cocos runtime. This is configured at build time via Rollup's `alias` plugin in [packages/sdk/rollup.config.mjs:80-114]().

Sources: [packages/sdk/package.json:28-51](), [packages/sdk/rollup.config.mjs:45-114]()

---

## Package Structure

**Distribution layout:**

```
packages/sdk/
├── src/
│   ├── index.ts           # Public exports
│   ├── Client.ts          # ColyseusSDK class
│   ├── Room.ts            # Client-side Room class
│   ├── HTTP.ts            # HTTP client
│   ├── Auth.ts            # Auth module
│   ├── Connection.ts      # Low-level connection wrapper
│   ├── debug.ts           # In-browser debug overlay
│   ├── errors/
│   │   └── Errors.ts      # ServerError, AbortError, MatchMakeError
│   ├── serializer/
│   │   ├── SchemaSerializer.ts
│   │   └── NoneSerializer.ts
│   └── 3rd_party/
│       └── discord.ts     # Discord Embedded SDK URL builder
├── build/                 # ESM + CJS output (tree-shakeable)
└── dist/                  # Bundled UMD outputs
```

Sources: [packages/sdk/src/index.ts:1-20](), [packages/sdk/rollup.config.mjs:1-152]()

---

## Key Exports

The public API surface is defined in [packages/sdk/src/index.ts:1-20]():

| Export | Type | Source file |
|---|---|---|
| `ColyseusSDK` | class | `Client.ts` |
| `Client` | alias for `ColyseusSDK` | `Client.ts` |
| `Room` | class | `Room.ts` |
| `RoomAvailable` | type | `Room.ts` |
| `Auth` | class | `Auth.ts` |
| `ServerError` | class | `errors/Errors.ts` |
| `AbortError` | class | `errors/Errors.ts` |
| `MatchMakeError` | class | `errors/Errors.ts` |
| `CloseCode` | enum | `@colyseus/shared-types` (re-exported) |
| `ErrorCode` | enum | `@colyseus/shared-types` (re-exported) |
| `Protocol` | enum | `@colyseus/shared-types` (re-exported) |
| `SchemaSerializer` | class | `serializer/SchemaSerializer.ts` |
| `getStateCallbacks` | function | `serializer/SchemaSerializer.ts` |
| `registerSerializer` | function | `serializer/Serializer.ts` |
| `InferRoomConstructor` | type | `core/utils.ts` |
| `Callbacks` | class | `@colyseus/schema` (re-exported) |

Serializers are registered at module load time:

```ts
registerSerializer('schema', SchemaSerializer);
registerSerializer('none', NoneSerializer);
```

[packages/sdk/src/index.ts:19-20]()

Sources: [packages/sdk/src/index.ts:1-20]()

---

## Runtime Dependencies

| Package | Role |
|---|---|
| `@colyseus/shared-types` | `Protocol`, `CloseCode`, `ErrorCode` enums; shared interface types |
| `@colyseus/better-call` | Type utilities for typed HTTP route inference |
| `@colyseus/msgpackr` | MessagePack encoding/decoding for binary state patches |
| `@colyseus/schema` | State schema decoding on the client |
| `ws` | WebSocket implementation for Node.js (browsers use native WebSocket) |
| `tslib` | TypeScript runtime helpers |

`@colyseus/core` is listed as an optional peer dependency; it is only needed if you use the SDK within a server-side test environment (e.g., `@colyseus/testing`).

Sources: [packages/sdk/package.json:67-111]()

---

## The `ColyseusSDK` Class

`ColyseusSDK` (exported also as `Client`) is the main entry point. It is defined in [packages/sdk/src/Client.ts:42-452]().

**Architecture: How `ColyseusSDK` relates to other SDK components**

```mermaid
classDiagram
    class ColyseusSDK {
        +http: HTTP
        +auth: Auth
        +settings: EndpointSettings
        +joinOrCreate(roomName, options, rootSchema)
        +join(roomName, options, rootSchema)
        +create(roomName, options, rootSchema)
        +joinById(roomId, options, rootSchema)
        +reconnect(reconnectionToken, rootSchema)
        +consumeSeatReservation(response, rootSchema)
        +getLatency(options)
        +selectByLatency(endpoints, options, latencyOptions)
    }
    class HTTP {
        +authToken: string
        +get(path, options)
        +post(path, options)
        +put(path, options)
        +patch(path, options)
        +delete(path, options)
    }
    class Auth {
        +login()
        +logout()
        +onChange()
    }
    class Room {
        +roomId: string
        +sessionId: string
        +state: T
        +reconnectionToken: string
        +onJoin
        +onLeave
        +onError
        +onStateChange
        +send(type, message)
        +leave(consented)
    }
    class Connection {
        +connect(endpoint)
        +send(data)
        +close()
    }
    ColyseusSDK --> HTTP : "owns"
    ColyseusSDK --> Auth : "owns"
    ColyseusSDK --> Room : "creates via consumeSeatReservation"
    Room --> Connection : "owns"
```

Sources: [packages/sdk/src/Client.ts:42-127]()

---

## Constructor and Endpoint Configuration

`ColyseusSDK` accepts either a URL string or an `EndpointSettings` object.

**`EndpointSettings` interface** ([packages/sdk/src/Client.ts:20-27]()):

| Field | Type | Description |
|---|---|---|
| `hostname` | `string` | Server hostname |
| `secure` | `boolean` | Whether to use `wss://` / `https://` |
| `port` | `number` (optional) | Defaults to 80 or 443 based on `secure` |
| `pathname` | `string` (optional) | URL path prefix |
| `searchParams` | `string` (optional) | Query string appended to all requests |
| `protocol` | `"ws" \| "h3"` (optional) | Connection protocol |

**`ClientOptions` interface** ([packages/sdk/src/Client.ts:29-33]()):

| Field | Type | Description |
|---|---|---|
| `headers` | `object` (optional) | Extra HTTP headers for all requests |
| `urlBuilder` | `(url: URL) => string` (optional) | Custom URL transformation (e.g. Discord proxy) |
| `protocol` | `"ws" \| "h3"` (optional) | Override WebSocket protocol |

When a URL string is provided, the constructor parses it into `EndpointSettings`. When the hostname is `discordsays.com`, the Discord URL builder is applied automatically.

Sources: [packages/sdk/src/Client.ts:62-127]()

---

## Matchmaking Flow

All matchmaking methods (`joinOrCreate`, `join`, `create`, `joinById`, `reconnect`) follow the same internal flow:

**Matchmaking request flow**

```mermaid
sequenceDiagram
    participant "App Code" as app
    participant "ColyseusSDK" as sdk
    participant "HTTP" as http
    participant "Colyseus Server /matchmake/*" as server
    participant "Room (WebSocket)" as room

    app->>sdk: "joinOrCreate(roomName, options)"
    sdk->>http: "POST /matchmake/joinOrCreate/:roomName"
    http->>server: "HTTP request"
    server-->>http: "ISeatReservation { roomId, sessionId, processId, ... }"
    http-->>sdk: "ISeatReservation"
    sdk->>room: "consumeSeatReservation(reservation)"
    room->>server: "WebSocket connect ws://.../processId/roomId?sessionId=..."
    server-->>room: "onJoin acknowledged"
    room-->>sdk: "Room instance resolved"
    sdk-->>app: "Promise<Room>"
```

The `consumeSeatReservation` method is also public, allowing server-side seat reservations to be consumed directly without a client-initiated matchmaking request.

Sources: [packages/sdk/src/Client.ts:177-386]()

---

## Type Inference with Server Types

`ColyseusSDK` accepts a `ServerType` generic parameter derived from `defineServer()`. When provided, the TypeScript compiler infers room state types and valid message types directly from the server definition, without manual type annotations.

**Type inference chain**

```mermaid
flowchart LR
    A["defineServer({rooms, routes})"] --> B["ServerType extends SDKTypes"]
    B --> C["ColyseusSDK&lt;ServerType&gt;"]
    C --> D["joinOrCreate(\"chat\")"]
    D --> E["Room&lt;MyRoom, MyState&gt;"]
    E --> F["room.state.myField (typed)"]
    E --> G["room.send(\"chat\", { text }) (typed)"]
```

This is implemented through overloaded method signatures in [packages/sdk/src/Client.ts:158-248]() and the `SDKTypes`, `InferState`, and `ServerRoomLike` types from `@colyseus/shared-types`.

Sources: [packages/sdk/src/Client.ts:42-248](), [packages/sdk/test/client.test.ts:136-285]()

---

## Error Classes

Three error types are exported from `@colyseus/sdk`:

**Defined in [packages/sdk/src/errors/Errors.ts:1-40]()**

| Class | When thrown | Key properties |
|---|---|---|
| `MatchMakeError` | Matchmaking HTTP call returns an error | `code: number`, `message: string` |
| `ServerError` | Any non-2xx HTTP response from `HTTP` client | `code`, `message`, `status`, `headers`, `response`, `data` |
| `AbortError` | `fetch()` is aborted via `AbortController` | `name: "AbortError"` |

`MatchMakeError` wraps `ServerError`: the `createMatchMakeRequest` method catches `ServerError` from the HTTP layer and re-throws it as `MatchMakeError` [packages/sdk/src/Client.ts:381-386]().

Sources: [packages/sdk/src/errors/Errors.ts:1-40](), [packages/sdk/src/Client.ts:354-387]()

---

## Static `selectByLatency`

`ColyseusSDK.selectByLatency` pings multiple endpoints in parallel and returns the `ColyseusSDK` instance connected to the lowest-latency server.

It creates one `ColyseusSDK` per endpoint, calls `getLatency()` on each (which opens a WebSocket, sends a `Protocol.PING` byte, and measures round-trip time), then returns the client whose average latency was lowest.

```mermaid
flowchart TD
    A["selectByLatency(endpoints[])"] --> B["Create ColyseusSDK per endpoint"]
    B --> C["Promise.allSettled(getLatency each)"]
    C --> D["Filter fulfilled results"]
    D --> E["Sort by latency ascending"]
    E --> F["Return ColyseusSDK at index[0]"]
```

The `getLatency` method uses the `Connection` class directly (bypassing matchmaking) and sends a single `Protocol.PING` byte, measured end-to-end [packages/sdk/src/Client.ts:317-352]().

Sources: [packages/sdk/src/Client.ts:136-156](), [packages/sdk/src/Client.ts:317-352]()

---

## Debug Overlay (`debug.ts`)

The package ships a separate build artifact `dist/debug.js` that patches the global `Colyseus` object in browser environments. It provides an in-page floating panel with:

- Latency simulation slider (0–350ms by default, persisted to `localStorage`)
- State inspector (tree view of current room state)
- Message inspector (send and receive log)
- Connection status indicator
- Preferences panel (position, hidden state)

The debug build is compiled as an IIFE and is designed to be loaded via CDN (e.g., `unpkg.com/@colyseus/sdk/dist/debug.js`). Preferences are stored under the `localStorage` key `colyseus-debug-preferences`.

See also the related server-side playground tool documented in [Development and Testing](#9).

Sources: [packages/sdk/src/debug.ts:26-93](), [packages/sdk/rollup.config.mjs:119-134]()

---

# Page: ColyseusSDK and Room Connection

# ColyseusSDK and Room Connection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG_0.17.md
- bundles/colyseus/test/RoomReconnection.test.ts
- bundles/colyseus/test/sdk/HTTP.test.ts
- packages/core/src/utils/DevMode.ts
- packages/sdk/src/Client.ts
- packages/sdk/src/HTTP.ts
- packages/sdk/src/Room.ts
- packages/sdk/src/core/utils.ts
- packages/sdk/src/errors/Errors.ts
- packages/sdk/src/index.ts
- packages/sdk/test/client.test.ts
- packages/sdk/test/http.test.ts
- packages/sdk/test/util.ts
- packages/shared-types/src/Protocol.ts
- packages/transport/bun-websockets/tsconfig.json

</details>



This page documents the client-side `ColyseusSDK` class (also exported as `Client`), the `Room` class, and how room connections are established and managed. It covers the matchmaking request flow, seat reservation consumption, latency selection, and the full set of `Room` signals and messaging methods.

For HTTP request utilities exposed on the SDK, see [10.2](#10.2). For automatic reconnection options and configuration, see [10.3](#10.3). For the server-side room lifecycle that the client connects to, see [3](#3).

---

## Package Overview

The SDK lives in `packages/sdk/`. Its public API is exported from [packages/sdk/src/index.ts]().

| Export | Source | Role |
|---|---|---|
| `ColyseusSDK` / `Client` | `Client.ts` | Entry point; manages matchmaking and connection |
| `Room` | `Room.ts` | Represents an active room connection |
| `HTTP` | `HTTP.ts` | Fetch-based HTTP client, attached as `sdk.http` |
| `Auth` | `Auth.ts` | Authentication helpers, attached as `sdk.auth` |
| `MatchMakeError` | `errors/Errors.ts` | Thrown on matchmaking failure |
| `ServerError` | `errors/Errors.ts` | Thrown on HTTP error responses |
| `CloseCode`, `Protocol`, `ErrorCode` | `@colyseus/shared-types` | Re-exported for convenience |

Sources: [packages/sdk/src/index.ts](), [packages/sdk/src/Client.ts:1-10]()

---

## ColyseusSDK Class

Defined in [packages/sdk/src/Client.ts:42-452](), the `ColyseusSDK` class is the primary entry point for all client-server interactions. It is also exported under the alias `Client`.

```
export const Client = ColyseusSDK;
```

### Constructor

```
ColyseusSDK(settings: string | EndpointSettings, options?: ClientOptions)
```

The first argument is either a URL string or an `EndpointSettings` object.

**`EndpointSettings` interface** ([packages/sdk/src/Client.ts:20-27]()):

| Field | Type | Default | Description |
|---|---|---|---|
| `hostname` | `string` | — | Server hostname |
| `secure` | `boolean` | — | Use `wss://` / `https://` |
| `port` | `number` | 443 or 80 | Port number |
| `pathname` | `string` | `""` | URL path prefix |
| `searchParams` | `string` | — | Extra query string appended to all requests |
| `protocol` | `"ws" \| "h3"` | `"ws"` | Transport protocol |

When a URL string is provided, the constructor parses it with `new URL()` to populate `EndpointSettings` automatically. Relative paths (e.g. `"/api"`) are resolved against the page's `window.location` in browser environments.

**`ClientOptions` interface** ([packages/sdk/src/Client.ts:29-33]()):

| Field | Type | Description |
|---|---|---|
| `headers` | `Record<string, string>` | Default headers added to all HTTP requests |
| `urlBuilder` | `(url: URL) => string` | Custom URL transformation (used for Discord Embedded SDK) |
| `protocol` | `"ws" \| "h3"` | Override the connection protocol |

After construction, the SDK exposes two sub-objects:
- `sdk.http` — an `HTTP` instance for typed REST requests
- `sdk.auth` — an `Auth` instance for login/token flows

Sources: [packages/sdk/src/Client.ts:62-127]()

---

## Matchmaking Methods

All matchmaking methods follow the same pattern:

1. POST to `/matchmake/<method>/<roomName>` via `sdk.http`
2. Receive an `ISeatReservation` from the server
3. Call `consumeSeatReservation()` to open a WebSocket and resolve the promise

**Room connection method overview:**

```mermaid
sequenceDiagram
    participant "App" as App
    participant "ColyseusSDK" as SDK
    participant "HTTP" as HTTP
    participant "MatchMaker (server)" as MM
    participant "Room (server)" as Room
    participant "Room (client)" as ClientRoom

    App->>SDK: "joinOrCreate(roomName, options)"
    SDK->>HTTP: "POST /matchmake/joinOrCreate/{roomName}"
    HTTP->>MM: "HTTP request"
    MM-->>HTTP: "ISeatReservation"
    SDK->>ClientRoom: "consumeSeatReservation(reservation)"
    ClientRoom->>Room: "WebSocket connect"
    Room-->>ClientRoom: "Protocol.JOIN_ROOM"
    ClientRoom-->>App: "resolve(Room)"
```

Sources: [packages/sdk/src/Client.ts:354-387]()

### `joinOrCreate(roomName, options?, rootSchema?)`

Attempts to join an existing room matching the name and options. If no suitable room exists, creates one. Resolves with a connected `Room`.

### `join(roomName, options?, rootSchema?)`

Joins an existing room only. Throws `MatchMakeError` if no matching room is available.

### `create(roomName, options?, rootSchema?)`

Always creates a new room. Does not attempt to join an existing one.

### `joinById(roomId, options?, rootSchema?)`

Joins a room by its unique `roomId` rather than its registered name. Useful when a client already knows the exact room.

### `reconnect(reconnectionToken, rootSchema?)`

Re-establishes a connection using a `reconnectionToken` string obtained from a previously connected `Room` instance via `room.reconnectionToken`. The token format is `roomId:token`.

The `reconnect` method parses the token, posts to `/matchmake/reconnect/{roomId}`, and forwards the raw token in the request body. See [10.3](#10.3) for full reconnection documentation.

Sources: [packages/sdk/src/Client.ts:159-279]()

### TypeScript Type Inference

All five methods support three TypeScript overload patterns to infer state and message types:

| Usage pattern | Example |
|---|---|
| Infer from `ServerType` generic on `ColyseusSDK` | `new ColyseusSDK<typeof server>(...)` |
| Pass room class directly as generic | `client.joinOrCreate<MyRoom>(...)` |
| Pass a `Schema` subclass as `rootSchema` | `client.joinOrCreate("room", {}, MyState)` |

The `ServerType` generic parameter accepts the return type of `defineServer()` from `@colyseus/core`. When provided, room names, message types, and state types are all checked at compile time.

Sources: [packages/sdk/src/Client.ts:158-226]()

---

## `consumeSeatReservation()`

```
consumeSeatReservation(response: ISeatReservation, rootSchema?): Promise<Room>
```

This is the lower-level method called internally by all matchmaking methods. It can also be called directly when a seat reservation is obtained externally (e.g., from a game server's REST API).

**`ISeatReservation` fields** (from `@colyseus/shared-types`):

| Field | Description |
|---|---|
| `roomId` | Unique ID of the target room |
| `sessionId` | Client session ID assigned by the server |
| `name` | Room type name |
| `processId` | Server process holding the room |
| `publicAddress` | (Optional) Override hostname for the WebSocket URL |
| `reconnectionToken` | (Optional) Token for reconnection flows |

The method:
1. Creates a `Room` instance via `createRoom()`
2. Assigns `roomId` and `sessionId` to the room
3. Calls `room.connect()` with the built WebSocket endpoint
4. Returns a promise that resolves on `onJoin` or rejects on `onError`

Sources: [packages/sdk/src/Client.ts:281-311]()

---

## Endpoint URL Building

The private `buildEndpoint()` method constructs the WebSocket URL for a room connection. The URL format is:

```
{protocol}://{hostname}:{port}{pathname}/{processId}/{roomId}?{searchParams}&sessionId={sessionId}
```

If `seatReservation.publicAddress` is set, it replaces `{hostname}:{port}{pathname}`.

The authentication token (`sdk.http.authToken`) is appended as `_authToken` if set.

Sources: [packages/sdk/src/Client.ts:393-429]()

---

## Latency Selection

### `ColyseusSDK.selectByLatency(endpoints, options?, latencyOptions?)`

A static method that takes an array of endpoints, measures the latency to each, and returns the `ColyseusSDK` instance pointing to the fastest one.

```
const sdk = await ColyseusSDK.selectByLatency([
    "wss://us-east.example.com",
    "wss://eu-west.example.com",
]);
```

**`LatencyOptions`** ([packages/sdk/src/Client.ts:35-40]()):

| Field | Default | Description |
|---|---|---|
| `protocol` | `"ws"` | Transport to use for ping measurement |
| `pingCount` | `1` | Number of pings to average |

### `sdk.getLatency(options?)`

Measures round-trip latency to the current server endpoint by opening a raw WebSocket connection and exchanging a `Protocol.PING` frame. Returns a `Promise<number>` of average milliseconds.

**Implementation detail:** Opens a `Connection` directly (not through the matchmaker), sends `Protocol.PING` (`0x12`), receives the pong, then closes the connection.

Sources: [packages/sdk/src/Client.ts:136-156](), [packages/sdk/src/Client.ts:317-352]()

---

## Room Class

The client-side `Room` class ([packages/sdk/src/Room.ts:87-517]()) represents an active connection to a server room. It is not constructed directly by application code; it is returned by the matchmaking methods.

**Key properties:**

| Property | Type | Description |
|---|---|---|
| `roomId` | `string` | Unique room identifier |
| `sessionId` | `string` | This client's session ID |
| `reconnectionToken` | `string` | Token for reconnection, format `roomId:token` |
| `name` | `string` | Room type name |
| `state` | `State` | Current synchronized room state |
| `connection` | `Connection` | The underlying WebSocket connection object |
| `serializer` | `Serializer` | Active state deserializer (`SchemaSerializer` or `NoneSerializer`) |
| `reconnection` | `ReconnectionOptions` | Configuration and state for automatic reconnection |

Sources: [packages/sdk/src/Room.ts:87-155]()

---

## Room Signals

The `Room` class uses a lightweight signal system (`createSignal`) for event callbacks. Each signal supports multiple subscribers and a `.once()` variant.

**Signal overview diagram:**

```mermaid
flowchart TD
    WS["WebSocket (Connection)"]
    MSG["onMessageCallback()"]
    WS -->|"message event"| MSG

    MSG -->|"Protocol.JOIN_ROOM"| onJoin["onJoin (protected)"]
    MSG -->|"Protocol.ERROR"| onError["onError"]
    MSG -->|"Protocol.LEAVE_ROOM"| onLeave["onLeave"]
    MSG -->|"Protocol.ROOM_STATE"| onStateChange["onStateChange"]
    MSG -->|"Protocol.ROOM_STATE_PATCH"| onStateChange
    MSG -->|"Protocol.ROOM_DATA"| onMessageHandlers["onMessageHandlers (NanoEvents)"]
    MSG -->|"Protocol.ROOM_DATA_BYTES"| onMessageHandlers

    WS -->|"close (abnormal codes)"| onDrop["onDrop"]
    onDrop -->|"handleReconnection()"| retryReconnection["retryReconnection()"]
    retryReconnection -->|"success"| onReconnect["onReconnect"]
    retryReconnection -->|"maxRetries exceeded"| onLeave
```

Sources: [packages/sdk/src/Room.ts:98-155](), [packages/sdk/src/Room.ts:355-440]()

### Signal Reference

| Signal | Callback signature | When fired |
|---|---|---|
| `onStateChange` | `(state: State) => void` | Full state received or patch applied |
| `onError` | `(code: number, message?: string) => void` | Server sends `Protocol.ERROR`, or WebSocket error |
| `onLeave` | `(code: number, reason?: string) => void` | Clean disconnect or unrecoverable closure |
| `onDrop` | `(code: number, reason?: string) => void` | Unexpected closure that triggers reconnection attempt |
| `onReconnect` | `() => void` | Successful automatic reconnection |
| `onJoin` | `() => void` (protected) | First successful `Protocol.JOIN_ROOM` handshake |

`onLeave` is also called when automatic reconnection exhausts all retries (with `CloseCode.FAILED_TO_RECONNECT`).

**Close codes that trigger `onDrop` (and attempt reconnection):**

| `CloseCode` value | Numeric | Meaning |
|---|---|---|
| `NO_STATUS_RECEIVED` | 1005 | Connection closed without a code |
| `ABNORMAL_CLOSURE` | 1006 | Abnormal transport closure |
| `GOING_AWAY` | 1001 | Browser/tab closing |
| `MAY_TRY_RECONNECT` | 4010 | Server explicitly signals reconnection is allowed |

Sources: [packages/sdk/src/Room.ts:160-178](), [packages/shared-types/src/Protocol.ts:39-51]()

---

## Sending and Receiving Messages

### Sending

| Method | Protocol byte | Use case |
|---|---|---|
| `room.send(type, payload?)` | `ROOM_DATA` (13) | Typed message with msgpack payload |
| `room.sendBytes(type, bytes)` | `ROOM_DATA_BYTES` (17) | Raw binary payload |
| `room.sendUnreliable(type, payload?)` | `ROOM_DATA` (13) | Same as `send`, but skipped if not connected |

`send()` serializes `payload` using `msgpackr`. If the connection is not currently open (during reconnection), the message is buffered in `room.reconnection.enqueuedMessages` and flushed on reconnection. The buffer is capped at `maxEnqueuedMessages` (default: 10); older messages are dropped when it overflows.

`sendUnreliable()` does not buffer — it is silently dropped if the connection is not open.

Sources: [packages/sdk/src/Room.ts:247-334]()

### Receiving

```
room.onMessage(type, callback)
```

Registers a handler for a specific message type (string or number). Returns an unsubscribe function.

The wildcard `"*"` handler receives all unmatched messages:
```
room.onMessage("*", (messageType, payload) => { ... })
```

Message dispatch uses `NanoEvents` keyed by message type. Numeric types are prefixed with `"i"` internally to avoid collisions with string types.

Sources: [packages/sdk/src/Room.ts:221-233](), [packages/sdk/src/Room.ts:442-453]()

### Ping

```
room.ping(callback: (ms: number) => void)
```

Sends a `Protocol.PING` frame and invokes the callback with the round-trip milliseconds when the server responds. Only one ping can be in-flight at a time.

Sources: [packages/sdk/src/Room.ts:235-245]()

---

## Room Disconnect

```
room.leave(consented?: boolean): Promise<number>
```

- `consented = true` (default): sends a `Protocol.LEAVE_ROOM` frame to the server before closing. The server will call `onLeave` with `CloseCode.CONSENTED` (4000).
- `consented = false`: closes the WebSocket without notification. The close code received will depend on network behavior — typically `CloseCode.NO_STATUS_RECEIVED` (1005) or `CloseCode.ABNORMAL_CLOSURE` (1006).

The method returns a promise that resolves with the numeric close code once `onLeave` fires.

`removeAllListeners()` is called automatically when `onLeave` fires, clearing all registered signals and message handlers.

Sources: [packages/sdk/src/Room.ts:202-219](), [packages/sdk/src/Room.ts:340-353]()

---

## Connection Lifecycle and State Machine

```mermaid
stateDiagram-v2
    [*] --> "Connecting": "consumeSeatReservation()"
    "Connecting" --> "Joined": "Protocol.JOIN_ROOM received → onJoin fires"
    "Connecting" --> "Error": "Protocol.ERROR or WebSocket error"
    "Joined" --> "Left": "room.leave() or Protocol.LEAVE_ROOM"
    "Joined" --> "Dropped": "Abnormal close (onDrop fires)"
    "Dropped" --> "Reconnecting": "minUptime satisfied"
    "Dropped" --> "Left": "minUptime not satisfied → CloseCode.ABNORMAL_CLOSURE"
    "Reconnecting" --> "Joined": "Protocol.JOIN_ROOM → onReconnect fires"
    "Reconnecting" --> "Reconnecting": "retry (exponential backoff)"
    "Reconnecting" --> "Left": "maxRetries exceeded → CloseCode.FAILED_TO_RECONNECT"
    "Left" --> [*]: "removeAllListeners() + serializer teardown"
```

Sources: [packages/sdk/src/Room.ts:474-516](), [packages/sdk/src/Room.ts:157-199]()

---

## JOIN_ROOM Handshake Detail

When the server sends `Protocol.JOIN_ROOM`, the client performs the following:

1. Reads the `reconnectionToken` string from the binary frame
2. Reads the `serializerId` string (e.g., `"schema"` or `"none"`)
3. Instantiates the appropriate `Serializer` via `getSerializer(serializerId)` if not already present
4. If handshake bytes remain in the frame and the serializer has a `handshake()` method, calls it (passes schema reflection data)
5. If `joinedAtTime === 0` (first join): records the join time, fires `onJoin`
6. If `joinedAtTime > 0` (reconnection): fires `onReconnect`, flushes enqueued messages
7. Sets `room.reconnectionToken = "${roomId}:${reconnectionToken}"`
8. Sends back a single-byte `Protocol.JOIN_ROOM` acknowledgment

When `skipHandshake=1` is appended to the WebSocket URL (reconnection case where schema state is already known), the server skips sending handshake bytes, and the client skips applying them.

Sources: [packages/sdk/src/Room.ts:360-399]()

---

## Error Types

Defined in [packages/sdk/src/errors/Errors.ts]():

| Class | `code` type | Thrown when |
|---|---|---|
| `MatchMakeError` | `ErrorCode` (number) | Matchmaking HTTP call fails (wraps `ServerError`) |
| `ServerError` | HTTP status or system error code | Non-2xx HTTP response, or network failure |
| `AbortError` | — | `AbortController` cancels an in-flight request |

`MatchMakeError` is always thrown by `joinOrCreate`, `join`, `create`, `joinById`, `reconnect` on failure. `ServerError` is thrown by `sdk.http.*` methods directly.

Sources: [packages/sdk/src/errors/Errors.ts](), [packages/sdk/src/Client.ts:381-386]()

---

## Code Entity Map

```mermaid
flowchart LR
    subgraph "packages/sdk/src/"
        ColyseusSDK["ColyseusSDK\n(Client.ts)"]
        Room["Room\n(Room.ts)"]
        HTTP["HTTP\n(HTTP.ts)"]
        Auth["Auth\n(Auth.ts)"]
        Connection["Connection\n(Connection.ts)"]
        SchemaSerializer["SchemaSerializer\n(serializer/SchemaSerializer.ts)"]
        NoneSerializer["NoneSerializer\n(serializer/NoneSerializer.ts)"]
        Errors["MatchMakeError / ServerError\n(errors/Errors.ts)"]
    end

    subgraph "packages/shared-types/src/"
        Protocol["Protocol\n(Protocol.ts)"]
        CloseCode["CloseCode\n(Protocol.ts)"]
        ISeatReservation["ISeatReservation\n(shared-types)"]
    end

    ColyseusSDK -->|"creates"| Room
    ColyseusSDK -->|"owns"| HTTP
    ColyseusSDK -->|"owns"| Auth
    ColyseusSDK -->|"calls"| ISeatReservation
    Room -->|"owns"| Connection
    Room -->|"owns"| SchemaSerializer
    Room -->|"owns"| NoneSerializer
    Room -->|"uses"| Protocol
    Room -->|"uses"| CloseCode
    ColyseusSDK -->|"throws"| Errors
    HTTP -->|"throws"| Errors
```

Sources: [packages/sdk/src/index.ts](), [packages/sdk/src/Client.ts](), [packages/sdk/src/Room.ts]()

---

# Page: HTTP Client

# HTTP Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/test/sdk/HTTP.test.ts
- packages/sdk/src/Client.ts
- packages/sdk/src/HTTP.ts
- packages/sdk/src/core/utils.ts
- packages/sdk/src/errors/Errors.ts
- packages/sdk/src/index.ts
- packages/sdk/test/client.test.ts
- packages/sdk/test/http.test.ts
- packages/sdk/test/util.ts

</details>



This page documents the `HTTP` class in `packages/sdk/src/HTTP.ts`, which is the built-in HTTP client used by the Colyseus JavaScript/TypeScript SDK. It handles all REST communication between the client application and the Colyseus server, including matchmaking requests and custom application routes.

For WebSocket room connection and matchmaking methods (`joinOrCreate`, `join`, etc.), see [ColyseusSDK and Room Connection](#10.1). For authentication flows built on top of `HTTP`, see the `Auth` class referenced there. For server-side error representations, see [Client Error Handling](#12.2).

---

## Overview

`HTTP` is a typed fetch wrapper that:

- Issues `GET`, `POST`, `PUT`, `PATCH`, `DELETE` requests against the Colyseus server base URL.
- Optionally enforces type-safe route definitions when the `ColyseusSDK` is parameterized with a server type.
- Automatically injects a `Bearer` authorization token when `authToken` is set.
- Throws `ServerError` on non-2xx responses and on network-level failures.

The `HTTP` instance is created internally by `ColyseusSDK` and exposed as `client.http` [packages/sdk/src/Client.ts:48-48]().

---

## Relationship to ColyseusSDK

**Diagram: HTTP class instantiation and access**

```mermaid
classDiagram
    class ColyseusSDK {
        +http: HTTP
        +auth: Auth
        +settings: EndpointSettings
        #getHttpEndpoint(segments) string
    }
    class HTTP {
        +authToken: string
        +options: FetchRequestOptions
        +get(path, options)
        +post(path, options)
        +put(path, options)
        +patch(path, options)
        +delete(path, options)
        +del(path, options)
        -executeRequest(method, path, options)
        -sdk: ColyseusSDK
    }
    class Auth {
        +http: HTTP
    }
    ColyseusSDK --> HTTP : "creates in constructor"
    ColyseusSDK --> Auth : "creates in constructor"
    Auth --> HTTP : "uses for requests"
```

Sources: [packages/sdk/src/Client.ts:109-112](), [packages/sdk/src/HTTP.ts:252-264]()

The constructor of `ColyseusSDK` instantiates `HTTP` with a reference to itself and any caller-supplied base headers [packages/sdk/src/Client.ts:109-112](). `HTTP` calls back into `ColyseusSDK`'s protected `getHttpEndpoint()` method to resolve the full URL for each request [packages/sdk/src/HTTP.ts:508-508]().

---

## Type Parameters and Type Safety

`HTTP` is parameterized by `R extends Router | Router["endpoints"]`, which comes from the `@colyseus/better-call` package. When `ColyseusSDK` is constructed with a typed server definition, the HTTP methods narrow the allowed paths and enforce the correct request/response shapes at compile time.

**Diagram: Type flow from server definition to HTTP methods**

```mermaid
flowchart TD
    ServerDef["defineServer(...)"]
    ServerType["typeof server (SDKTypes)"]
    SDK["ColyseusSDK&lt;ServerType&gt;"]
    HTTPTyped["HTTP&lt;ServerType['~routes']&gt;"]
    InferredAPI["InferredAPI&lt;R&gt;\n(WithoutServerOnly endpoints)"]
    MethodOpts["MethodOptions&lt;API, M&gt;\n(filter by HTTP method)"]
    TypedPath["Typed path autocomplete\n(keyof OPT)"]
    TypedReturn["Typed FetchResponse\n(InferReturnType)"]

    ServerDef --> ServerType
    ServerType --> SDK
    SDK --> HTTPTyped
    HTTPTyped --> InferredAPI
    InferredAPI --> MethodOpts
    MethodOpts --> TypedPath
    MethodOpts --> TypedReturn
```

Sources: [packages/sdk/src/HTTP.ts:242-280](), [packages/sdk/src/Client.ts:42-48]()

When `R` is `any` (untyped client), all paths accept `string` and responses resolve as `any`. This maintains backwards compatibility [packages/sdk/src/HTTP.ts:9-24]().

Endpoints marked with `{ metadata: { SERVER_ONLY: true } }` are stripped from the client-visible type via `WithoutServerOnly<T>` [packages/sdk/src/HTTP.ts:66-72]().

---

## Methods

All public methods share the same overload pattern: one overload for endpoints where body/query/params have required fields, and one for optional-only endpoints. They all delegate to the private `request()` method, which calls `executeRequest()`.

| Method | HTTP Verb | Alias |
|--------|-----------|-------|
| `get(path, options?)` | `GET` | — |
| `post(path, options?)` | `POST` | — |
| `put(path, options?)` | `PUT` | — |
| `patch(path, options?)` | `PATCH` | — |
| `delete(path, options?)` | `DELETE` | — |
| `del(path, options?)` | `DELETE` | alias for `delete` |

`del` is declared as a property pointing to `this.delete` [packages/sdk/src/HTTP.ts:259-259]().

Sources: [packages/sdk/src/HTTP.ts:282-450]()

---

## FetchRequestOptions

`FetchRequestOptions` extends the browser's `RequestInit` (omitting `body`) and adds Colyseus-specific fields:

| Field | Type | Description |
|-------|------|-------------|
| `headers` | `CommonHeaders \| Headers \| HeadersInit` | Request headers |
| `body` | `Body` | Request body (JSON-serializable objects are stringified automatically) |
| `query` | `Record<string, any>` | Query string parameters, merged into the URL |
| `params` | `Record<string, any> \| Array<string>` | Path parameter substitutions (e.g., `:id` → value) |
| `signal` | `AbortSignal` | From `AbortController`, passed through to `fetch()` |

Sources: [packages/sdk/src/HTTP.ts:118-147]()

`params` can be an object (`{ id: "123" }` replaces `:id`) or an array (values are substituted positionally for each `:param` segment in the path) [packages/sdk/src/HTTP.ts:204-225]().

---

## FetchResponse Structure

All methods return `Promise<FetchResponse<T>>` where:

```
FetchResponse<T> = {
  raw: Response;        // the raw browser Response object
  data: T;              // parsed response body
  headers: Headers;     // response headers
  status: number;       // HTTP status code
  statusText: string;   // HTTP status text
}
```

Sources: [packages/sdk/src/HTTP.ts:149-155]()

---

## Request Execution Pipeline

**Diagram: executeRequest flow**

```mermaid
flowchart TD
    Call["get/post/put/patch/delete called"]
    Merge["Merge base options.body, query, params, headers\nwith per-request options"]
    AuthHdr["authToken set?\nAdd Authorization: Bearer {authToken}"]
    JSONCheck["body is JSON-serializable?\nStringify + set content-type: application/json"]
    BuildURL["getURLWithQueryParams()\n+ sdk.getHttpEndpoint(path)"]
    Fetch["fetch(url, mergedOptions)\ncredentials: include by default"]
    ParseCT["Detect content-type:\n→ json / text / blob"]
    OkCheck{"raw.ok?"}
    Return["Return FetchResponse"]
    ThrowSE["throw ServerError(status, message, {headers, response, data})"]
    NetErr{"network error?"}
    ThrowNet["throw ServerError(err.cause.code, err.message)"]
    Abort{"AbortError?"}
    Rethrow["re-throw as-is"]

    Call --> Merge
    Merge --> AuthHdr
    AuthHdr --> JSONCheck
    JSONCheck --> BuildURL
    BuildURL --> Fetch
    Fetch --> NetErr
    NetErr -- "yes" --> Abort
    Abort -- "AbortError" --> Rethrow
    Abort -- "other" --> ThrowNet
    NetErr -- "no" --> ParseCT
    ParseCT --> OkCheck
    OkCheck -- "yes" --> Return
    OkCheck -- "no" --> ThrowSE
```

Sources: [packages/sdk/src/HTTP.ts:452-555]()

Key behaviors of `executeRequest`:

- **Credentials default**: `credentials: "include"` is always set unless overridden, enabling cross-origin cookie forwarding [packages/sdk/src/HTTP.ts:497-506]().
- **Header merging**: Base `options.headers` (from `ColyseusSDK` constructor) are merged with per-request headers. The `authorization` header is not overwritten if already set [packages/sdk/src/HTTP.ts:473-483]().
- **Body serialization**: If the body passes `isJSONSerializable()`, it is `JSON.stringify`'d and `content-type: application/json` is added automatically [packages/sdk/src/HTTP.ts:485-495]().
- **Date serialization**: `Date` values in a JSON body are converted to ISO strings before stringification [packages/sdk/src/HTTP.ts:489-493]().

---

## authToken

`HTTP.authToken` is a string property. When set, every request automatically includes the header:

```
Authorization: Bearer <authToken>
```

The header is only injected if no `authorization` header is already present in the merged request headers [packages/sdk/src/HTTP.ts:480-482]().

`authToken` is also read by `ColyseusSDK.buildEndpoint()` to forward the token as a `_authToken` query parameter when establishing WebSocket connections [packages/sdk/src/Client.ts:398-399]().

The `Auth` class (accessible via `client.auth`) sets and clears `authToken` on behalf of the user as part of login/logout flows.

---

## Error Handling

**Diagram: Error types thrown by HTTP**

```mermaid
classDiagram
    class ServerError {
        +name: "ServerError"
        +code: number
        +message: string
        +status: number
        +headers: Headers
        +response: Response
        +data: any
    }
    class AbortError {
        +name: "AbortError"
        +message: string
    }
    class MatchMakeError {
        +name: "MatchMakeError"
        +code: number
        +message: string
    }
    HTTP --> ServerError : "throws on non-ok\nor network error"
    HTTP --> AbortError : "re-throws on\nAbortController.abort()"
    ColyseusSDK --> MatchMakeError : "wraps ServerError\nfrom matchmake routes"
```

Sources: [packages/sdk/src/errors/Errors.ts:1-40](), [packages/sdk/src/HTTP.ts:511-546](), [packages/sdk/src/Client.ts:381-386]()

| Scenario | Thrown type | `code` value |
|----------|-------------|--------------|
| HTTP 4xx/5xx response | `ServerError` | HTTP status code (e.g. `400`, `500`) |
| Network failure (e.g. `ECONNREFUSED`) | `ServerError` | Node.js error code string (e.g. `"ECONNREFUSED"`) |
| `AbortController` cancellation | `AbortError` (native) | — |
| Matchmaking failure (via `ColyseusSDK`) | `MatchMakeError` | Colyseus `ErrorCode` enum value |

`ServerError` fields [packages/sdk/src/errors/Errors.ts:2-23]():
- `code` – HTTP status code or Node error code
- `message` – extracted from `data.message ?? data.error ?? raw.statusText`
- `status` – HTTP status integer
- `headers` – `Headers` object from the response
- `response` – the raw `Response` object
- `data` – the parsed response body

---

## Usage Without Server Types

When the client is not parameterized, all paths are plain strings and responses are `any`:

```typescript
// untyped
const client = new Client("ws://localhost:2567");
const response = await client.http.get("/my-route");
// response.data is 'any'
```

Sources: [packages/sdk/test/http.test.ts:60-63]()

---

## Usage With Server Types

When the server type is provided, paths are narrowed to valid endpoint paths for the given method, and the return type is inferred from the endpoint handler's return type:

```typescript
// typed
const client = new ColyseusSDK<typeof server>(TEST_ENDPOINT);
// Path and response type are inferred from the server definition
const response = await client.http.get("/forbidden");
```

Sources: [bundles/colyseus/test/sdk/HTTP.test.ts:33-33](), [bundles/colyseus/test/sdk/HTTP.test.ts:56-69]()

Endpoints not accessible from the client side (marked `SERVER_ONLY` in metadata) are excluded from the inferred type, so they do not appear as valid path options [packages/sdk/src/HTTP.ts:66-72]().

---

## AbortController Support

The native `AbortController` signal can be passed through `options.signal`. If the request is aborted, the native `AbortError` is re-thrown without wrapping [packages/sdk/src/HTTP.ts:514-516](), [packages/sdk/test/http.test.ts:125-141]().

```typescript
const controller = new AbortController();
setTimeout(() => controller.abort(), 5);

try {
    await client.http.get("/slow-route", { signal: controller.signal });
} catch (e) {
    // e.name === 'AbortError'
}
```

---

## Internal Helpers

| Function | Location | Purpose |
|----------|----------|---------|
| `isJSONSerializable(value)` | [packages/sdk/src/HTTP.ts:157-178]() | Determines whether a value should be JSON-stringified |
| `detectResponseType(request)` | [packages/sdk/src/HTTP.ts:183-202]() | Returns `"json"`, `"text"`, or `"blob"` based on `content-type` header |
| `getURLWithQueryParams(url, option)` | [packages/sdk/src/HTTP.ts:204-240]() | Substitutes `:param` placeholders and appends query parameters |

These are module-level functions, not exposed as part of the public API.

---

# Page: Client Reconnection

# Client Reconnection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG_0.17.md
- bundles/colyseus/test/RoomReconnection.test.ts
- bundles/colyseus/test/sdk/HTTP.test.ts
- packages/core/src/utils/DevMode.ts
- packages/sdk/src/Client.ts
- packages/sdk/src/HTTP.ts
- packages/sdk/src/Room.ts
- packages/sdk/src/core/utils.ts
- packages/sdk/src/errors/Errors.ts
- packages/sdk/src/index.ts
- packages/sdk/test/client.test.ts
- packages/sdk/test/http.test.ts
- packages/sdk/test/util.ts
- packages/shared-types/src/Protocol.ts
- packages/transport/bun-websockets/tsconfig.json

</details>



This page documents the **client-side** reconnection system in the `@colyseus/sdk` package: the `ReconnectionOptions` interface, the automatic reconnection loop, the `onDrop` and `onReconnect` signals, message buffering during disconnection, and the `reconnectionToken` handshake. For the **server-side** counterpart (`allowReconnection()`, `onDrop`, `onReconnect` hooks, and seat reservation), see [Room Reconnection](#3.5). For the `ColyseusSDK.reconnect()` method signature and seat reservation flow, see [ColyseusSDK and Room Connection](#10.1).

---

## Overview

The SDK's `Room` class manages two distinct reconnection scenarios:

| Scenario | Trigger | Entry point |
|---|---|---|
| **Automatic** | Abnormal WebSocket closure (network drop, Wi-Fi switch) | `handleReconnection()` inside the `onclose` handler |
| **Manual** | Application code calls `sdk.reconnect(token)` | `ColyseusSDK.reconnect()` → `createMatchMakeRequest('reconnect', ...)` |

In both cases, the same `reconnectionToken` string (`roomId:token`) is used to authenticate the returning client with the server.

Sources: [packages/sdk/src/Room.ts:157-199](), [packages/sdk/src/Client.ts:270-279]()

---

## ReconnectionOptions

The `reconnection` field on every `Room` instance exposes a mutable configuration object of type `ReconnectionOptions`.

[packages/sdk/src/Room.ts:31-85]()

| Property | Type | Default | Description |
|---|---|---|---|
| `maxRetries` | `number` | `15` | Maximum number of reconnection attempts before giving up |
| `minDelay` | `number` | `100` | Minimum delay (ms) between attempts |
| `maxDelay` | `number` | `5000` | Maximum delay (ms) between attempts |
| `delay` | `number` | `100` | Initial delay fed to the backoff function |
| `minUptime` | `number` | `5000` | Room must have been connected for at least this long (ms) before auto-reconnection is attempted |
| `backoff` | `(attempt, delay) => number` | Exponential | Function that computes the next delay given the attempt count and base delay |
| `maxEnqueuedMessages` | `number` | `10` | Maximum number of messages buffered while disconnected |
| `enqueuedMessages` | `Array<{data: Uint8Array}>` | `[]` | Live buffer of pending messages |
| `isReconnecting` | `boolean` | `false` | Whether the SDK is currently in a reconnection loop |
| `retryCount` | `number` | `0` | Current attempt index (reset at start of each drop event) |

All fields are **mutable at runtime**. The test suite sets `minDelay`, `minUptime`, and `backoff` to zero/no-op to make reconnection deterministic:

[bundles/colyseus/test/RoomReconnection.test.ts:25-29]()

---

## Signals

The `Room` class exposes two signals specific to reconnection alongside the standard connection signals:

**Diagram: Room signals and their lifecycle relationship**

```mermaid
stateDiagram-v2
    [*] --> "Connected": "JOIN_ROOM received"
    "Connected" --> "Dropped": "CloseCode: NO_STATUS_RECEIVED / ABNORMAL_CLOSURE / GOING_AWAY / MAY_TRY_RECONNECT"
    "Connected" --> "Left": "CloseCode: CONSENTED / SERVER_SHUTDOWN / WITH_ERROR"
    "Dropped" --> "Reconnecting": "minUptime satisfied && retryCount < maxRetries"
    "Dropped" --> "Left": "minUptime NOT satisfied → ABNORMAL_CLOSURE"
    "Reconnecting" --> "Connected": "JOIN_ROOM received → onReconnect fired"
    "Reconnecting" --> "Reconnecting": "Retry with backoff"
    "Reconnecting" --> "Left": "retryCount >= maxRetries → FAILED_TO_RECONNECT"
    "Left" --> [*]: "onLeave fired, listeners cleared"
```

Sources: [packages/sdk/src/Room.ts:99-124](), [packages/sdk/src/Room.ts:157-179](), [packages/sdk/src/Room.ts:474-516]()

| Signal | Type | Fired when |
|---|---|---|
| `onDrop` | `Signal<(code, reason?) => void>` | Connection closes with an abnormal code; reconnection may follow |
| `onReconnect` | `Signal<() => void>` | Server acknowledges reconnection via `Protocol.JOIN_ROOM` |
| `onLeave` | `Signal<(code, reason?) => void>` | Connection permanently ends (consented leave, or all retries exhausted) |
| `onError` | `Signal<(code, message?) => void>` | Protocol error or pre-join closure |

`onDrop` and `onLeave` are mutually exclusive for a single disconnect event. `onLeave` is always the final event.

Sources: [packages/sdk/src/Room.ts:99-106]()

---

## Automatic Reconnection Flow

**Diagram: Automatic reconnection code path**

```mermaid
sequenceDiagram
    participant "WebSocket" as WS
    participant "Room.onclose" as onclose
    participant "handleReconnection()" as handleRecon
    participant "retryReconnection()" as retry
    participant "connection.reconnect()" as connRecon
    participant "Server" as Server

    WS->>onclose: "close event (code=1006)"
    onclose->>onclose: "onDrop.invoke(code, reason)"
    onclose->>handleRecon: "handleReconnection()"
    handleRecon->>handleRecon: "check: Date.now() - joinedAtTime >= minUptime?"
    alt "minUptime NOT satisfied"
        handleRecon->>onclose: "onLeave.invoke(ABNORMAL_CLOSURE)"
    else "minUptime satisfied"
        handleRecon->>retry: "retryReconnection()"
        retry->>retry: "check: retryCount >= maxRetries?"
        alt "maxRetries exceeded"
            retry->>onclose: "onLeave.invoke(FAILED_TO_RECONNECT)"
        else "retry allowed"
            retry->>retry: "delay = min(maxDelay, max(minDelay, backoff(retryCount, delay)))"
            retry->>connRecon: "setTimeout → connection.reconnect({reconnectionToken, skipHandshake: true})"
            connRecon->>Server: "WebSocket connect with reconnectionToken"
            alt "Server accepts"
                Server->>onclose: "Protocol.JOIN_ROOM message"
                onclose->>onclose: "isReconnecting=false, onReconnect.invoke()"
                onclose->>onclose: "flush enqueuedMessages"
            else "Server rejects / error"
                connRecon->>retry: "catch → retryReconnection()"
            end
        end
    end
```

Sources: [packages/sdk/src/Room.ts:474-516](), [packages/sdk/src/Room.ts:355-399]()

### Close Codes That Trigger Automatic Reconnection

Only specific WebSocket close codes cause `onDrop` and enter the reconnection loop. All other codes cause `onLeave` directly.

[packages/sdk/src/Room.ts:166-178]()

| `CloseCode` constant | Value | Meaning |
|---|---|---|
| `NO_STATUS_RECEIVED` | `1005` | Connection closed without a status code |
| `ABNORMAL_CLOSURE` | `1006` | Unexpected TCP teardown (network drop) |
| `GOING_AWAY` | `1001` | Browser navigating away or tab closing |
| `MAY_TRY_RECONNECT` | `4010` | Server explicitly signals reconnect is acceptable |

Sources: [packages/shared-types/src/Protocol.ts:39-51]()

### Backoff Calculation

The default backoff is exponential:

```
delay_n = min(maxDelay, max(minDelay, floor(2^attempt * delay)))
```

Implemented in `exponentialBackoff` at [packages/sdk/src/Room.ts:519-521]().

To use linear or fixed-interval retries, assign a replacement function to `room.reconnection.backoff` before the connection drops.

---

## Message Buffering During Reconnection

When `room.send()` or `room.sendBytes()` is called while `connection.isOpen` is `false`, the encoded message is pushed into `reconnection.enqueuedMessages` via the module-level `enqueueMessage()` function. The buffer is capped at `maxEnqueuedMessages` (default `10`); older messages are dropped when the cap is reached (`shift()`).

[packages/sdk/src/Room.ts:523-527]()

Once `Protocol.JOIN_ROOM` is received after reconnection, all buffered messages are sent in order and the buffer is cleared.

[packages/sdk/src/Room.ts:392-399]()

> **Note:** `sendUnreliable()` does **not** buffer messages; it silently drops them when the connection is not open.

Sources: [packages/sdk/src/Room.ts:274-280](), [packages/sdk/src/Room.ts:306-334]()

Test coverage demonstrating the cap behavior (20 sent, 10 received, last 10 only):

[bundles/colyseus/test/RoomReconnection.test.ts:244-299]()

---

## The reconnectionToken Handshake

**Diagram: reconnectionToken flow between SDK Room and server**

```mermaid
sequenceDiagram
    participant "ColyseusSDK" as SDK
    participant "Room (SDK)" as Room
    participant "Server Room" as SrvRoom

    SDK->>SrvRoom: "POST /matchmake/joinOrCreate"
    SrvRoom->>Room: "Protocol.JOIN_ROOM (includes token bytes)"
    Room->>Room: "reconnectionToken = roomId + ':' + token"
    Room->>SrvRoom: "Protocol.JOIN_ROOM ack"

    Note over Room: "Client holds room.reconnectionToken"

    Room->>SrvRoom: "Disconnect (abnormal)"
    Room->>Room: "handleReconnection()"
    Room->>SrvRoom: "connection.reconnect({reconnectionToken: token, skipHandshake: true})"
    SrvRoom->>Room: "Protocol.JOIN_ROOM (fresh token)"
    Room->>Room: "reconnectionToken updated, onReconnect.invoke()"
```

Sources: [packages/sdk/src/Room.ts:361-399](), [packages/sdk/src/Room.ts:92-93]()

### Token Structure

`room.reconnectionToken` is a string with format: `{roomId}:{token}`

- `roomId` is the server-assigned room identifier.
- `token` is the opaque server-generated reconnection secret.

The `reconnect()` entry point on the SDK splits on `:` to extract both parts:

[packages/sdk/src/Client.ts:274-278]()

The `skipHandshake: true` flag tells the SDK not to re-run the Schema handshake on reconnect, since the serializer state is already initialized from the first connection.

[packages/sdk/src/Room.ts:186-198](), [packages/sdk/src/Room.ts:505-515]()

---

## Manual Reconnection via `sdk.reconnect()`

For explicit reconnection (e.g., after a page refresh where the token was persisted), call:

```ts
const room = await sdk.reconnect(room.reconnectionToken);
```

This routes through `ColyseusSDK.createMatchMakeRequest('reconnect', roomId, { reconnectionToken: token })`, which:

1. POSTs to `/matchmake/reconnect/{roomId}` with the token.
2. Calls `consumeSeatReservation()` with the server response.
3. Resolves the returned `Room` instance once `JOIN_ROOM` is received.

[packages/sdk/src/Client.ts:270-279](), [packages/sdk/src/Client.ts:354-387]()

The `reconnectionToken` field on `ISeatReservation` is forwarded through `buildEndpoint()` as a query parameter so the server can validate it on the WebSocket upgrade.

[packages/sdk/src/Client.ts:376-380](), [packages/sdk/src/Client.ts:393-429]()

### Reconnect While Still Connected

If a client calls `sdk.reconnect()` while the original connection is still alive (e.g., after a network switch where the new path connects before the server detects the old drop), the server closes the stale connection and transfers the session. The test at [bundles/colyseus/test/RoomReconnection.test.ts:367-423]() covers this scenario.

---

## Leave Close Codes Reference

The final `onLeave` code communicates the reason for permanent disconnection:

| `CloseCode` | Value | When emitted |
|---|---|---|
| `CONSENTED` | `4000` | `room.leave(true)` called explicitly |
| `ABNORMAL_CLOSURE` | `1006` | `minUptime` not met at time of drop |
| `FAILED_TO_RECONNECT` | `4003` | All `maxRetries` exhausted, or server rejected reconnect |
| `SERVER_SHUTDOWN` | `4001` | Server closed the connection for maintenance |

Sources: [packages/shared-types/src/Protocol.ts:39-51](), [bundles/colyseus/test/RoomReconnection.test.ts:586-631]()

---

## Backwards Compatibility: `onLeave` + `allowReconnection`

Server rooms that use the pre-0.17 pattern of calling `allowReconnection()` inside `onLeave()` (rather than in the dedicated `onDrop` hook) still work correctly. The SDK handles both patterns transparently because it triggers auto-reconnection based solely on the WebSocket close code, not on server hook selection.

[bundles/colyseus/test/RoomReconnection.test.ts:502-583]()

---

## Key Code Entities

**Diagram: SDK reconnection system — code entity map**

```mermaid
graph TD
    Room["Room\npackages/sdk/src/Room.ts"]
    ReconnectionOptions["ReconnectionOptions\n(interface)"]
    handleReconnection["handleReconnection()\n(private)"]
    retryReconnection["retryReconnection()\n(private)"]
    exponentialBackoff["exponentialBackoff()\n(module-level fn)"]
    enqueueMessage["enqueueMessage()\n(module-level fn)"]
    onDrop["onDrop\n(Signal)"]
    onReconnect["onReconnect\n(Signal)"]
    onLeave["onLeave\n(Signal)"]
    Connection["Connection\npackages/sdk/src/Connection.ts"]
    ColyseusSDK["ColyseusSDK\npackages/sdk/src/Client.ts"]
    reconnectMethod["reconnect()\n(ColyseusSDK method)"]
    CloseCode["CloseCode\npackages/shared-types/src/Protocol.ts"]

    Room --> ReconnectionOptions
    Room --> handleReconnection
    Room --> retryReconnection
    Room --> enqueueMessage
    Room --> onDrop
    Room --> onReconnect
    Room --> onLeave
    handleReconnection --> retryReconnection
    retryReconnection --> exponentialBackoff
    retryReconnection --> Connection
    ColyseusSDK --> reconnectMethod
    reconnectMethod --> Room
    CloseCode --> handleReconnection
```

Sources: [packages/sdk/src/Room.ts:87-517](), [packages/sdk/src/Client.ts:270-279](), [packages/shared-types/src/Protocol.ts:39-51]()

---

# Page: Package Reference

# Package Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/package.json
- package.json
- packages/example/package.json
- packages/serializer/legacy-schema-serializer/package.json
- packages/testing/package.json
- pnpm-lock.yaml

</details>



This page is a concise reference for every package in the Colyseus monorepo. It covers npm names, directory paths, versions, key exported symbols, and peer dependency requirements.

For architectural context on how packages compose at runtime, see [Server Architecture](#2) and [Core Concepts](#1.2). For workspace build system details, see [Monorepo Structure](#1.1). Detailed per-group documentation is in the subsections:
- [Core Packages](#11.1)
- [Transport Packages](#11.2)
- [Infrastructure Packages](#11.3)
- [Utility Packages](#11.4)

---

## Monorepo Layout

The repository is a pnpm workspace managed by Lerna. Every published package lives under `packages/` or `bundles/`. The `packages/example` workspace is private.

| Directory Path | npm Package | Category |
|---|---|---|
| `bundles/colyseus` | `colyseus` | Bundle |
| `packages/core` | `@colyseus/core` | Core |
| `packages/shared-types` | `@colyseus/shared-types` | Core |
| `packages/better-call` | `@colyseus/better-call` | Core (internal) |
| `packages/greeting-banner` | `@colyseus/greeting-banner` | Core (internal) |
| `packages/transport/ws-transport` | `@colyseus/ws-transport` | Transport |
| `packages/transport/uwebsockets-transport` | `@colyseus/uwebsockets-transport` | Transport |
| `packages/transport/bun-websockets` | `@colyseus/bun-websockets` | Transport |
| `packages/transport/h3-transport` | `@colyseus/h3-transport` | Transport |
| `packages/transport/tcp-transport` | `@colyseus/tcp-transport` | Transport (experimental) |
| `packages/presence/redis-presence` | `@colyseus/redis-presence` | Infrastructure |
| `packages/drivers/redis-driver` | `@colyseus/redis-driver` | Infrastructure |
| `packages/drivers/mongoose-driver` | `@colyseus/mongoose-driver` | Infrastructure |
| `packages/drivers/drizzle-driver` | `@colyseus/drizzle-driver` | Infrastructure |
| `packages/serializer/fossil-delta-serializer` | `@colyseus/fossil-delta-serializer` | Serializer |
| `packages/serializer/legacy-schema-serializer` | `@colyseus/legacy-schema-serializer` | Serializer (private) |
| `packages/tools` | `@colyseus/tools` | Utility |
| `packages/auth` | `@colyseus/auth` | Utility |
| `packages/sdk` | `@colyseus/sdk` | Utility |
| `packages/testing` | `@colyseus/testing` | Utility |
| `packages/loadtest` | `@colyseus/loadtest` | Utility |
| `packages/monitor` | `@colyseus/monitor` | Utility |
| `packages/playground` | `@colyseus/playground` | Utility |
| `packages/traefik` | `@colyseus/traefik` | Utility |

Sources: [pnpm-lock.yaml:1-916](), [package.json:1-71]()

---

## Concept-to-Package-to-Symbol Mapping

The diagram below bridges system-level concepts to the packages and exported symbols that implement them.

**Diagram: System Concept → Implementing Package → Key Exported Symbol**

```mermaid
graph LR
  server["Server startup"]
  room["Game Room"]
  matchmaking["MatchMaking"]
  transport_concept["Transport layer"]
  presence_concept["Presence (pub/sub/kv)"]
  driver_concept["Driver (room storage)"]
  auth_concept["Authentication"]
  client_concept["Client SDK"]
  devtools_concept["Dev Tools"]
  testing_concept["Testing"]

  server -->|"Server class"| core["@colyseus/core"]
  room -->|"Room class, LobbyRoom, QueueRoom"| core
  matchmaking -->|"matchMaker singleton"| core

  transport_concept -->|"WebSocketTransport"| ws["@colyseus/ws-transport"]
  transport_concept -->|"uWebSocketsTransport"| uws["@colyseus/uwebsockets-transport"]
  transport_concept -->|"BunWebSockets"| bunws["@colyseus/bun-websockets"]
  transport_concept -->|"H3Transport"| h3["@colyseus/h3-transport"]

  presence_concept -->|"LocalPresence"| core
  presence_concept -->|"RedisPresence"| redisp["@colyseus/redis-presence"]

  driver_concept -->|"LocalDriver"| core
  driver_concept -->|"RedisDriver"| redisd["@colyseus/redis-driver"]
  driver_concept -->|"MongooseDriver"| mongoosed["@colyseus/mongoose-driver"]
  driver_concept -->|"DrizzleDriver"| drizzled["@colyseus/drizzle-driver"]

  auth_concept -->|"auth, JWT, oauth, Hash"| auth["@colyseus/auth"]
  client_concept -->|"Client, Room"| sdk["@colyseus/sdk"]

  devtools_concept -->|"listen(), defineServer()"| tools["@colyseus/tools"]
  devtools_concept -->|"monitor() middleware"| monitor["@colyseus/monitor"]
  devtools_concept -->|"playground() middleware"| playground["@colyseus/playground"]
  devtools_concept -->|"cli()"| loadtest["@colyseus/loadtest"]

  testing_concept -->|"WebSocketClient, createDummyClient()"| testing["@colyseus/testing"]
```

Sources: [pnpm-lock.yaml:99-916](), [bundles/colyseus/package.json:42-73]()

---

## Runtime Dependency Graph

The diagram below shows primary runtime and peer dependencies between packages. Dashed arrows indicate peer dependencies.

**Diagram: Package-to-Package Runtime Dependencies**

```mermaid
graph TD
  colyseus["colyseus"]
  core["@colyseus/core"]
  shared["@colyseus/shared-types"]
  bettercall["@colyseus/better-call"]
  auth["@colyseus/auth"]
  tools["@colyseus/tools"]
  monitor["@colyseus/monitor"]
  playground["@colyseus/playground"]
  sdk["@colyseus/sdk"]
  testing["@colyseus/testing"]
  loadtest["@colyseus/loadtest"]
  ws["@colyseus/ws-transport"]
  uws["@colyseus/uwebsockets-transport"]
  bunws["@colyseus/bun-websockets"]
  h3["@colyseus/h3-transport"]
  redisp["@colyseus/redis-presence"]
  redisd["@colyseus/redis-driver"]
  mongoosed["@colyseus/mongoose-driver"]
  drizzled["@colyseus/drizzle-driver"]
  traefik["@colyseus/traefik"]
  fossil["@colyseus/fossil-delta-serializer"]

  colyseus --> core
  colyseus --> auth
  colyseus --> monitor
  colyseus --> playground
  colyseus --> tools
  colyseus --> ws
  colyseus --> redisp
  colyseus --> redisd

  core --> shared
  core --> bettercall
  core --> ws

  playground --> core
  playground --> auth
  playground --> bettercall
  monitor --> core
  auth --> bettercall
  tools -.-> core

  sdk --> shared
  sdk --> bettercall

  testing -.-> core
  testing -.-> sdk
  testing -.-> tools
  loadtest --> sdk

  redisp --> core
  redisd --> core
  mongoosed --> core
  drizzled --> core
  bunws --> core
  h3 --> core
  traefik --> core
  traefik --> redisp
  fossil --> core
```

> Dashed arrows (`-.->`) indicate peer dependencies. Solid arrows indicate direct runtime dependencies.

Sources: [pnpm-lock.yaml:99-916](), [bundles/colyseus/package.json:42-73](), [packages/testing/package.json:53-57]()

---

## Package Reference Tables

### Core Packages

| npm Package | Version | Key Exports | Notes |
|---|---|---|---|
| `colyseus` | 0.17.8 | Re-exports from all bundled packages | Convenience bundle; see details in [Core Packages](#11.1) |
| `@colyseus/core` | 0.17.x | `Server`, `Room`, `matchMaker`, `Transport`, `Presence`, `LocalPresence`, `LocalDriver`, `LobbyRoom`, `QueueRoom`, `SchemaSerializer`, `defineRoomType` | Primary server-side package |
| `@colyseus/shared-types` | 0.17.x | `Protocol`, `CloseCode` | Shared enums used by server and client |
| `@colyseus/better-call` | 0.17.x | HTTP endpoint builder (internal) | Internal; not intended for direct consumer use |
| `@colyseus/greeting-banner` | 0.17.x | Startup greeting ASCII banner | Internal; no public API |

Sources: [bundles/colyseus/package.json:1-75](), [pnpm-lock.yaml:273-323]()

### Transport Packages

| npm Package | Version | Key Export | Runtime Requirement | Peer Deps |
|---|---|---|---|---|
| `@colyseus/ws-transport` | 0.17.x | `WebSocketTransport` | Node.js, `ws`, `express` | `@colyseus/core` |
| `@colyseus/uwebsockets-transport` | 0.17.x | `uWebSocketsTransport` | `uWebSockets.js` v20.57.0 | `@colyseus/core` |
| `@colyseus/bun-websockets` | 0.17.x | `BunWebSockets` | Bun runtime | `@colyseus/core` |
| `@colyseus/h3-transport` | 0.17.x | `H3Transport` | `@fails-components/webtransport` | `@colyseus/core` |
| `@colyseus/tcp-transport` | 0.17.x | (experimental) | Node.js | `@colyseus/core` |

See [Transport Packages](#11.2) for selection guidance and configuration.

Sources: [pnpm-lock.yaml:887-914](), [pnpm-lock.yaml:847-861](), [pnpm-lock.yaml:863-879]()

### Infrastructure Packages

| npm Package | Version | Key Export | External Dependency |
|---|---|---|---|
| `@colyseus/redis-presence` | 0.17.x | `RedisPresence` | `ioredis` ^5.3 |
| `@colyseus/redis-driver` | 0.17.x | `RedisDriver` | `ioredis` ^5.3 |
| `@colyseus/mongoose-driver` | 0.17.x | `MongooseDriver` | `mongoose` ^8.4 |
| `@colyseus/drizzle-driver` | 0.17.x | `DrizzleDriver` | `drizzle-orm` ^0.38, `postgres` ^3.4 |

All infrastructure packages require `@colyseus/core` as a peer dependency. See [Infrastructure Packages](#11.3) for multi-process deployment guidance.

Sources: [pnpm-lock.yaml:626-633](), [pnpm-lock.yaml:350-357](), [pnpm-lock.yaml:341-348](), [pnpm-lock.yaml:325-339]()

### Serializer Packages

| npm Package | Version | Key Export | Published | External Dependencies |
|---|---|---|---|---|
| `@colyseus/fossil-delta-serializer` | 0.17.x | `FossilDeltaSerializer` | Yes | `fossil-delta`, `msgpackr`, `fast-json-patch` |
| `@colyseus/legacy-schema-serializer` | 0.17.1 | `LegacySchemaSerializer` | No (private) | `@colyseus/schema` |

See [Alternative Serializers](#5.3) for when to use each serializer.

Sources: [packages/serializer/legacy-schema-serializer/package.json:1-43](), [pnpm-lock.yaml:729-752]()

### Utility Packages

| npm Package | Version | Key Exports | Purpose |
|---|---|---|---|
| `@colyseus/tools` | 0.17.x | `listen`, `defineServer`, `ConfigOptions` | Server startup helper, environment loading, PM2 integration |
| `@colyseus/auth` | 0.17.x | `auth`, `JWT`, `oauth`, `Hash`, `AuthSettings` | JWT authentication, OAuth providers, email/password flows |
| `@colyseus/sdk` | 0.17.x | `Client`, `Room` | JavaScript/TypeScript client SDK (browser + Node.js) |
| `@colyseus/testing` | 0.17.11 | `WebSocketClient`, `createEmptyClient`, `createDummyClient`, `timeout` | Test utilities and mock client |
| `@colyseus/loadtest` | 0.17.x | `cli`, `Options`, `MainCallback` | Load testing CLI with `blessed` terminal UI |
| `@colyseus/monitor` | 0.17.x | `monitor` | Server statistics dashboard as Express middleware |
| `@colyseus/playground` | 0.17.x | `playground` | Development UI as Express middleware |
| `@colyseus/traefik` | 0.17.x | — | Traefik reverse-proxy integration using `RedisPresence` |

Sources: [packages/testing/package.json:1-61](), [pnpm-lock.yaml:419-436](), [pnpm-lock.yaml:441-515](), [pnpm-lock.yaml:517-624](), [pnpm-lock.yaml:794-833]()

---

## Peer Dependency Requirements

Packages that impose peer dependencies on the consuming application:

| Package | Peer Dependencies |
|---|---|
| `colyseus` | `@colyseus/core 0.17.x`, `@colyseus/auth 0.17.x`, `@colyseus/redis-driver 0.17.x`, `@colyseus/redis-presence 0.17.x`, `@colyseus/schema ^4.0.7`, `@colyseus/uwebsockets-transport 0.17.x`, `@colyseus/ws-transport 0.17.x` |
| `@colyseus/testing` | `@colyseus/core 0.17.x`, `@colyseus/sdk 0.17.x`, `@colyseus/tools 0.17.x` |

Sources: [bundles/colyseus/package.json:65-73](), [packages/testing/package.json:53-57]()

---

## Node.js and Runtime Requirements

| Package Group | Minimum Node.js | Notes |
|---|---|---|
| All packages | 20.0.0 | Root workspace engine constraint |
| `@colyseus/testing` | 22.x | Stricter engine field in its own `package.json` |
| `@colyseus/bun-websockets` | — | Requires Bun runtime, not Node.js |
| `@colyseus/uwebsockets-transport` | — | Requires native `uWebSockets.js` binaries (via GitHub tarball) |

Sources: [package.json:67-70](), [packages/testing/package.json:38-41](), [pnpm-lock.yaml:887-898]()

---

# Page: Core Packages

# Core Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/package.json
- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Room.ts
- packages/core/src/utils/Utils.ts
- packages/example/package.json
- packages/serializer/legacy-schema-serializer/package.json
- packages/testing/package.json
- pnpm-lock.yaml

</details>



This page is a concise reference for the three packages that form the foundation of every Colyseus server: `@colyseus/core`, the `colyseus` convenience bundle, and `@colyseus/shared-types`. It covers package metadata, module exports, type constants, and inter-package dependency relationships.

For behavioral documentation of the classes these packages export, see the relevant subsections: Room lifecycle ([3.1](#3.1)), MatchMaker ([4](#4)), Server initialization ([2.1](#2.1)), and the binary Protocol ([2.2.2](#2.2.2)).

---

## `@colyseus/core`

`@colyseus/core` is the mandatory base package for any Colyseus server. It contains the `Room` class, the `matchMaker` module, the `Server` class, serializers, presence abstractions, and all supporting utilities.

### Package Metadata

| Field | Value |
|---|---|
| npm name | `@colyseus/core` |
| Version | `0.17.38` |
| Source | [packages/core/package.json]() |
| Module type | ESM (`"type": "module"`) |
| CJS entry | `./build/index.cjs` |
| ESM entry | `./build/index.mjs` |
| Type declarations | `./build/index.d.ts` |
| Minimum Node | `>= 22.x` |
| License | MIT |

The `exports` field in [packages/core/package.json:10-24]() exposes both the root entry point and a wildcard sub-path (`"./*"`) so internal modules (e.g. `@colyseus/core/presence`) can be imported directly where needed.

### Runtime Dependencies

| Dependency | Role |
|---|---|
| `@colyseus/shared-types` | `Protocol`, `CloseCode`, `ErrorCode` enums; shared message types |
| `@colyseus/better-call` | HTTP handler / routing abstraction used by the matchmaking controller |
| `@colyseus/msgpackr` | MessagePack encoding/decoding for client messages |
| `@colyseus/timer` | `ClockTimer` used as `room.clock` |
| `@standard-schema/spec` | Standard schema validation interface (`StandardSchemaV1`) |
| `nanoid` | Generates room IDs and session IDs via `generateId()` |
| `debug` | Debug-namespace logging (`debugMatchMaking`, `debugMessage`, etc.) |

Sources: [packages/core/package.json:48-57]()

### Peer Dependencies

| Peer | Optional | Purpose |
|---|---|---|
| `@colyseus/schema` | No | State serialization (required for `SchemaSerializer`) |
| `@colyseus/ws-transport` | Yes | Default WebSocket transport |
| `express` | Yes | HTTP routing integration |
| `@pm2/io` | Yes | PM2 metrics integration |
| `zod` | Yes | Zod schema validation in `onMessage()` |
| `@colyseus/better-call` | No | Included as both dep and peer |

Sources: [packages/core/package.json:65-91]()

### Key Exported Symbols

The following diagram maps exported names to their source files inside `packages/core/src/`.

**Diagram: `@colyseus/core` exports mapped to source files**

```mermaid
graph TD
    index["src/index.ts"]

    index --> Room["Room\n(Room.ts)"]
    index --> Server["Server\n(Server.ts)"]
    index --> matchMaker["matchMaker namespace\n(MatchMaker.ts)"]
    index --> Transport["Transport\n(Transport.ts)"]
    index --> Client["Client interface\n(Transport.ts)"]
    index --> ClientArray["ClientArray\n(Transport.ts)"]
    index --> Presence["Presence interface\n(presence/Presence.ts)"]
    index --> LocalPresence["LocalPresence\n(presence/LocalPresence.ts)"]
    index --> LocalDriver["LocalDriver\n(matchmaker/LocalDriver/LocalDriver.ts)"]
    index --> RegisteredHandler["RegisteredHandler\n(matchmaker/RegisteredHandler.ts)"]
    index --> ServerError["ServerError\n(errors/ServerError.ts)"]
    index --> Deferred["Deferred\n(utils/Utils.ts)"]
    index --> generateId["generateId\n(utils/Utils.ts)"]
    index --> LobbyRoom["LobbyRoom\n(rooms/LobbyRoom.ts)"]
    index --> QueueRoom["QueueRoom\n(rooms/QueueRoom.ts)"]
    index --> SchemaSerializer["SchemaSerializer\n(serializer/SchemaSerializer.ts)"]
```

Sources: [packages/core/src/Room.ts:1-36](), [packages/core/src/MatchMaker.ts:1-30](), [packages/core/src/utils/Utils.ts:1-35]()

---

#### `Room<T>`

Defined in [packages/core/src/Room.ts:121]().

The base class for all game sessions. Generic parameter `T` extends `RoomOptions`:

```typescript
// RoomOptions shape (packages/core/src/Room.ts:45-49)
interface RoomOptions {
  state?: object;
  metadata?: any;
  client?: Client;
}
```

Helper types `ExtractRoomState<T>`, `ExtractRoomMetadata<T>`, and `ExtractRoomClient<T>` resolve `state`, `metadata`, and `client` from the generic parameter respectively.

Key public members:

| Member | Type | Default | Description |
|---|---|---|---|
| `roomId` | `string` | auto-generated 9-char nanoid | Unique room identifier |
| `roomName` | `string` | set by `define()` | Room type name |
| `clients` | `ClientArray<C>` | `new ClientArray()` | Connected clients |
| `state` | `S` | `undefined` | Game state; assigning triggers serializer init |
| `clock` | `ClockTimer` | `new Clock()` | Timing events tied to room lifetime |
| `presence` | `Presence` | scoped presence | Pub/sub and key-value store |
| `patchRate` | `number \| null` | `50` (20 fps) | State broadcast interval in ms |
| `maxClients` | `number` | `Infinity` | Locks room when reached |
| `autoDispose` | `boolean` | `true` | Dispose when last client leaves |
| `seatReservationTimeout` | `number` | `15` (seconds) | Seat hold time before client connects |
| `maxMessagesPerSecond` | `number` | `Infinity` | Rate-limit per client |
| `messages` | `Messages<this>` | `undefined` | Declarative message handler map |

Lifecycle hooks (all optional): `onCreate`, `onAuth`, `onJoin`, `onLeave`, `onDrop`, `onReconnect`, `onDispose`, `onBeforePatch`, `onBeforeShutdown`, `onCacheRoom`, `onRestoreRoom`, `onUncaughtException`.

Sources: [packages/core/src/Room.ts:121-260]()

---

#### `matchMaker` module

Defined in [packages/core/src/MatchMaker.ts]().

The `matchMaker` module is a singleton namespace — it exports module-level functions and mutable state variables rather than a class instance.

| Export | Kind | Description |
|---|---|---|
| `setup()` | function | Initialize presence, driver, processId |
| `accept()` | function | Start receiving IPC room-creation requests |
| `joinOrCreate()` | function | Find or create a room; return seat reservation |
| `join()` | function | Find an existing room |
| `create()` | function | Force-create a new room |
| `joinById()` | function | Join a specific room by roomId |
| `reconnect()` | function | Reconnect using a reconnection token |
| `remoteRoomCall()` | function | Invoke a method on a room in any process |
| `defineRoomType()` | function | Register a room class under a name |
| `query()` | function | Query the driver for room caches |
| `gracefullyShutdown()` | function | Lock rooms and drain all clients |
| `healthCheckAllProcesses()` | function | Ping all known processIds via IPC |
| `healthCheckProcessId()` | function | Ping a single processId |
| `presence` | `Presence` | Active presence instance |
| `driver` | `MatchMakerDriver` | Active driver instance |
| `processId` | `string` | This process's unique identifier |
| `publicAddress` | `string` | Externally reachable address for this process |
| `state` | `MatchMakerState` | `INITIALIZING \| READY \| SHUTTING_DOWN` |
| `selectProcessIdToCreateRoom` | callback | Overridable load-balancing hook |

Sources: [packages/core/src/MatchMaker.ts:39-52](), [packages/core/src/MatchMaker.ts:69-80](), [packages/core/src/MatchMaker.ts:178-310]()

---

#### `Deferred<T>`

Defined in [packages/core/src/utils/Utils.ts:99-128]().

A promise wrapper that exposes `resolve` and `reject` as public methods. Used extensively by the matchmaker for IPC coordination and reconnection logic.

```
Deferred<T>
  .promise   – underlying Promise<T>
  .resolve() – fulfill the promise
  .reject()  – reject the promise
  .then()    – passthrough to .promise.then()
  .catch()   – passthrough to .promise.catch()
```

Static helpers: `Deferred.resolve<T>(value?)` and `Deferred.reject(reason?)`.

---

#### `generateId(length?)`

Defined in [packages/core/src/utils/Utils.ts:29-31]().

Wraps `nanoid` to produce URL-safe random IDs. Default length is 9 characters (used for `roomId` and `sessionId`).

---

#### `validate(format, handler)`

Defined in [packages/core/src/Room.ts:87-92]().

Helper for the declarative `messages` map. Wraps a handler with a `StandardSchemaV1`-compatible schema (Zod, Valibot, etc.) so the message type is inferred automatically.

---

### Internal State Machine

`RoomInternalState` ([packages/core/src/Room.ts:94-99]()) controls what operations are valid at each phase:

| Value | Numeric | Meaning |
|---|---|---|
| `CREATING` | `0` | Inside `onCreate()`; some setters are restricted |
| `CREATED` | `1` | Room is active and accepting clients |
| `DISPOSING` | `2` | `disconnect()` has been called; entering teardown |

---

## `colyseus` (bundle)

The `colyseus` package at `bundles/colyseus/` is a convenience wrapper that pulls in the most common Colyseus packages as a single install. It does not add code of its own.

### Package Metadata

| Field | Value |
|---|---|
| npm name | `colyseus` |
| Version | `0.17.8` |
| Source | [bundles/colyseus/package.json]() |
| Minimum Node | `>= 20.x` |

### Bundled Dependencies

**Diagram: `colyseus` bundle composition**

```mermaid
graph TD
    bundle["colyseus\n(bundle)"]

    bundle --> core["@colyseus/core"]
    bundle --> auth["@colyseus/auth"]
    bundle --> tools["@colyseus/tools"]
    bundle --> ws["@colyseus/ws-transport"]
    bundle --> monitor["@colyseus/monitor"]
    bundle --> playground["@colyseus/playground"]
    bundle --> rpresence["@colyseus/redis-presence"]
    bundle --> rdriver["@colyseus/redis-driver"]

    core --> sharedtypes["@colyseus/shared-types"]
    core --> bettercall["@colyseus/better-call"]
    core --> msgpackr["@colyseus/msgpackr"]
    core --> timer["@colyseus/timer"]
```

Sources: [bundles/colyseus/package.json:42-51]()

| Included Package | Purpose |
|---|---|
| `@colyseus/core` | Core framework |
| `@colyseus/auth` | JWT + OAuth authentication |
| `@colyseus/tools` | `listen()` server bootstrap, environment loading |
| `@colyseus/ws-transport` | Default WebSocket transport |
| `@colyseus/monitor` | Admin statistics dashboard |
| `@colyseus/playground` | In-browser room testing UI |
| `@colyseus/redis-presence` | Redis-backed pub/sub presence |
| `@colyseus/redis-driver` | Redis-backed room cache driver |

The bundle is suitable for getting started quickly. In production it is common to install `@colyseus/core` plus only the specific transport and infrastructure packages required (see [11.2](#11.2) and [11.3](#11.3)).

---

## `@colyseus/shared-types`

A small, zero-dependency package that defines the wire-protocol constants and shared TypeScript types used by both server (`@colyseus/core`) and client (`@colyseus/sdk`).

### Package Metadata

| Field | Value |
|---|---|
| npm name | `@colyseus/shared-types` |
| Source | `packages/shared-types/` |
| Dependencies | `@standard-schema/spec` only |

Sources: [pnpm-lock.yaml:753-758]()

---

### `Protocol` enum

Message type codes sent on the WebSocket wire. Used in [packages/core/src/Room.ts:29]() and throughout the transport layer. For detailed framing, see [2.2.2](#2.2.2).

| Constant | Description |
|---|---|
| `ROOM_DATA` | Encoded room message payload |
| `ROOM_STATE` | Full state snapshot |
| `ROOM_STATE_PATCH` | Delta state patch |
| `JOIN_REQUEST` | Client join handshake |
| `JOIN_ERROR` | Server-side join rejection |
| `JOIN_ROOM` | Successful join confirmation |
| `ERROR` | Application-level error message |
| `LEAVE_ROOM` | Consented leave signal |
| `ROOM_DATA_BYTES` | Raw binary room message |
| `ROOM_DATA_SCHEMA` | Schema-typed room message |
| `SERVER_HELLO` | Initial server greeting |

---

### `CloseCode` enum

WebSocket close codes used by `Room.disconnect()`, `client.leave()`, and transport implementations.

| Constant | Numeric Range | Meaning |
|---|---|---|
| `CONSENTED` | 4000 | Client or server agreed to close |
| `SERVER_SHUTDOWN` | — | Process is shutting down gracefully |
| `WITH_ERROR` | — | Connection closed due to an error |
| `MAY_TRY_RECONNECT` | — | Dev mode: client may attempt reconnect |

Usage examples: [packages/core/src/Room.ts:549-555](), [packages/core/src/Room.ts:1051]()

---

### `ErrorCode` enum

Numeric error codes carried in `ServerError` and transmitted in `JOIN_ERROR` messages.

| Constant | Meaning |
|---|---|
| `APPLICATION_ERROR` | Generic server-side application error |
| `INVALID_PAYLOAD` | Message failed schema validation |
| `AUTH_FAILED` | `onAuth()` returned falsy |
| `MATCHMAKE_NO_HANDLER` | Room name not registered via `define()` |
| `MATCHMAKE_INVALID_CRITERIA` | No room matched client filter options |
| `MATCHMAKE_INVALID_ROOM_ID` | `joinById` / `reconnect` room not found |
| `MATCHMAKE_UNHANDLED` | Unclassified matchmaking failure |
| `MATCHMAKE_EXPIRED` | Reconnection token expired |

Usage: [packages/core/src/MatchMaker.ts:237-295](), [packages/core/src/Room.ts:159-161]()

---

### `ISeatReservation` interface

Returned by all matchmaking entry points (`joinOrCreate`, `join`, `create`, `joinById`, `reconnect`) and consumed by `client.consumeSeatReservation()` in `@colyseus/sdk`.

| Field | Type | Description |
|---|---|---|
| `name` | `string` | Room type name |
| `sessionId` | `string` | Unique session ID for the joining client |
| `roomId` | `string` | Target room's ID |
| `processId` | `string` | Process hosting the room |
| `publicAddress?` | `string` | Optional externally reachable address |
| `devMode?` | `boolean` | Set to `true` in development mode |

Sources: [packages/core/src/MatchMaker.ts:843-859]()

---

### Shared Message Types

`@colyseus/shared-types` also exports the TypeScript types used to define typed message handlers in both `Room` (server) and `Room` client (SDK):

| Type | Description |
|---|---|
| `MessageHandler<C>` | `(client: C, message: any) => void` handler signature |
| `MessageHandlerWithFormat<T, C>` | Handler paired with a `StandardSchemaV1` schema `{ format, handler }` |
| `Messages<This, C>` | Map of message type strings to `MessageHandler` or `MessageHandlerWithFormat` |

These are re-exported from `@colyseus/core` as `Room.Messages`, `Room.MessageHandler`, etc., with `Client` pre-bound as the client type.

Sources: [packages/core/src/Room.ts:63-72]()

---

# Page: Transport Packages

# Transport Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/transport/bun-websockets/package.json
- packages/transport/h3-transport/package.json
- packages/transport/uwebsockets-transport/package.json
- packages/transport/ws-transport/package.json

</details>



Transport packages provide the network communication layer between Colyseus servers and game clients. Each transport implements the abstract `Transport` class defined in `@colyseus/core`, allowing different network protocols and runtimes to be used interchangeably.

For details on how the `Server` class consumes a transport, see page 2.2. For the binary protocol and message framing, see page 2.2.2.

## Transport Class Hierarchy

**Transport class hierarchy and package locations**

```mermaid
classDiagram
    class Transport["Transport (packages/core/src/Transport.ts)"] {
        <<abstract>>
        +server Server
        +listen(port, hostname, backlog, listener) void
        +shutdown() void
        +simulateLatency(milliseconds) void
    }
    class WebSocketTransport["WebSocketTransport (@colyseus/ws-transport)"]
    class uWebSocketsTransport["uWebSocketsTransport (@colyseus/uwebsockets-transport)"]
    class H3Transport["H3Transport (@colyseus/h3-transport)"]
    class BunWebSockets["BunWebSockets (@colyseus/bun-websockets)"]

    Transport <|-- WebSocketTransport
    Transport <|-- uWebSocketsTransport
    Transport <|-- H3Transport
    Transport <|-- BunWebSockets
```

Sources:
- [packages/core/src/Transport.ts:9-17]()

## Available Transport Packages

| Package | Version | Protocol | Underlying Library | Runtime | Stability |
|---------|---------|----------|-------------------|---------|-----------|
| `@colyseus/ws-transport` | 0.17.9 | WebSocket (TCP) | `ws` | Node.js | Stable |
| `@colyseus/uwebsockets-transport` | 0.17.16 | WebSocket (TCP) | `uWebSockets.js` (native C++) | Node.js | Stable |
| `@colyseus/bun-websockets` | 0.17.8 | WebSocket (TCP) | Bun native WS | Bun | Experimental |
| `@colyseus/h3-transport` | 0.17.7 | HTTP/3 (QUIC) | `@fails-components/webtransport` | Node.js | Experimental |

Sources:
- [packages/transport/ws-transport/package.json:1-59]()
- [packages/transport/uwebsockets-transport/package.json:1-60]()
- [packages/transport/bun-websockets/package.json:1-52]()
- [packages/transport/h3-transport/package.json:1-46]()

## @colyseus/ws-transport

**Package:** `@colyseus/ws-transport` · **Version:** `0.17.9`

### Dependencies and Peer Dependencies

| Type | Package | Version |
|------|---------|---------|
| dependency | `ws` | `^8.19.0` |
| dependency | `@types/ws` | `^8.5.14` |
| peer | `@colyseus/core` | `0.17.x` |
| peer (optional) | `express` | `^4.16.0 \|\| ^5.0.0` |

### Key Characteristics

- **Protocol:** WebSocket over TCP
- **Runtime:** Node.js
- **Use Cases:** Development environments; production where Node.js compatibility is required
- **Exported class:** `WebSocketTransport`

The `WebSocketTransport` class wraps the `ws` library's `WebSocketServer`, handling HTTP upgrade requests and managing client connections. It integrates with Express (optional) to provide HTTP matchmaking endpoints alongside the WebSocket server.

Sources:
- [packages/transport/ws-transport/package.json:1-59]()

---

## @colyseus/uwebsockets-transport

**Package:** `@colyseus/uwebsockets-transport` · **Version:** `0.17.16`

### Dependencies and Peer Dependencies

| Type | Package | Version |
|------|---------|---------|
| dependency | `uWebSockets.js` | `github:uNetworking/uWebSockets.js#v20.57.0` |
| peer | `@colyseus/core` | `0.17.x` |
| peer (optional) | `uwebsockets-express` | `^1.4.1 \|\| ^2.0.1` |

`uwebsockets-express` is an optional peer that provides an Express.js compatibility layer on top of µWebSockets.js. Install it when you need to attach Express middleware or routes.

### Key Characteristics

- **Protocol:** WebSocket over TCP
- **Runtime:** Node.js (requires native binary; Linux, macOS, Windows are supported)
- **Use Cases:** High-CCU production deployments; resource-constrained servers
- **Exported class:** `uWebSocketsTransport`

`uWebSocketsTransport` wraps the `uWebSockets.js` native C++ library, delivering lower CPU and memory usage per connection compared to the `ws`-based transport. It maintains the same `Transport` interface so it can be swapped in without changing room or server code.

Sources:
- [packages/transport/uwebsockets-transport/package.json:1-60]()

---

## @colyseus/bun-websockets

**Package:** `@colyseus/bun-websockets` · **Version:** `0.17.8`

### Dependencies

| Type | Package | Version |
|------|---------|---------|
| dependency | `@colyseus/core` | `workspace:^` |
| dependency | `bun-serve-express` | `^2.0.0` |

### Key Characteristics

- **Protocol:** WebSocket over TCP
- **Runtime:** Bun only — not compatible with Node.js
- **Use Cases:** Deployments running on the Bun runtime
- **Exported class:** `BunWebSockets`

`BunWebSockets` uses Bun's built-in WebSocket server and the `bun-serve-express` adapter for Express compatibility. It cannot be installed or run in a standard Node.js environment.

Sources:
- [packages/transport/bun-websockets/package.json:1-52]()

---

## @colyseus/h3-transport

**Package:** `@colyseus/h3-transport` · **Version:** `0.17.7`

### Dependencies and Peer Dependencies

| Type | Package | Version |
|------|---------|---------|
| dependency | `@colyseus/core` | `workspace:^` |
| dependency | `@fails-components/webtransport` | `^1.3.1` |
| dependency | `@fails-components/webtransport-transport-http3-quiche` | `^1.3.1` |
| dependency | `node-forge` | `^1.3.1` |
| peer | `@colyseus/schema` | `^4.0.7` |

### Key Characteristics

- **Protocol:** HTTP/3 (QUIC, UDP-based) via the WebTransport API
- **Runtime:** Node.js
- **Browser Support:** Browsers with WebTransport support (Chrome, Edge)
- **Use Cases:** Low-latency games; scenarios requiring both reliable and unreliable messaging; mobile games benefiting from connection migration
- **Limitations:** Requires TLS certificates; UDP may be blocked by some networks; limited browser support compared to WebSocket transports
- **Exported class:** `H3Transport`

### Dual Communication Channels

`H3Transport` surfaces two send paths through its companion `H3Client` class:

| Mode | Delivery | Use Case |
|------|----------|----------|
| Reliable (bidirectional streams) | Ordered, guaranteed | Game state, critical events |
| Unreliable (datagrams) | Best-effort | Position updates, time-sensitive data |

### Certificate Management

HTTP/3 mandates TLS. The constructor options accept `cert` and `key` (PEM strings). If omitted, the transport auto-generates a self-signed certificate (valid 10 days) via `node-forge`. Self-signed certificate fingerprints are forwarded in matchmaking responses so the client can validate the connection.

Sources:
- [packages/transport/h3-transport/package.json:1-46]()

## Transport Selection Guide

### Performance Comparison

The following diagram illustrates the relative performance characteristics and trade-offs between transports:

```mermaid
graph TB
    subgraph "Performance Hierarchy"
        Highest["Highest Performance"]
        High["High Performance"]
        Good["Good Performance"]
    end
    
    subgraph "Transport Options"
        BunWS["BunWebSockets<br/>Bun-native"]
        UWS["uWebSocketsTransport<br/>Native C++ bindings"]
        H3["H3Transport<br/>QUIC protocol"]
        WS["WebSocketTransport<br/>Standard ws library"]
    end
    
    subgraph "Considerations"
        Compat["Maximum Compatibility"]
        Perf["Maximum Performance"]
        Special["Special Features"]
    end
    
    Highest --> BunWS
    Highest --> UWS
    High --> H3
    Good --> WS
    
    WS --> Compat
    UWS --> Perf
    H3 --> Special
    BunWS --> Perf
```

Sources:
- [packages/transport/ws-transport/package.json:1-46]()
- [packages/transport/uwebsockets-transport/package.json:1-48]()
- [packages/transport/h3-transport/package.json:1-40]()
- [packages/transport/bun-websockets/src/BunWebSockets.ts:21-224]()

### Transport Comparison Table

| Transport | Protocol | Reliability | Unreliable Messaging | Multiplexing | Connection Migration | Browser Support |
|-----------|----------|-------------|---------------------|--------------|---------------------|----------------|
| WebSocketTransport | TCP | Guaranteed | No | Limited | No | Excellent |
| uWebSocketsTransport | TCP | Guaranteed | No | Limited | No | Excellent |
| H3Transport | QUIC | Configurable | Yes | Advanced | Yes | Growing |
| BunWebSockets | TCP | Guaranteed | No | Limited | No | Excellent |

Sources:
- [packages/transport/h3-transport/package.json:1-40]()
- [packages/transport/ws-transport/src/WebSocketTransport.ts:18-156]()
- [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:17-345]()
- [packages/transport/bun-websockets/src/BunWebSockets.ts:21-224]()

## Dependencies

The HTTP/3 Transport relies on the following key dependencies:

| Dependency | Purpose |
|------------|---------|
| `@fails-components/webtransport` | Core WebTransport functionality |
| `@fails-components/webtransport-transport-http3-quiche` | HTTP/3 implementation |
| `node-forge` | Certificate generation |
| `@colyseus/core` | Core Colyseus functionality |
| `@colyseus/schema` | State synchronization |

Sources:
- [packages/transport/h3-transport/package.json:15-22]()

## Limitations and Considerations

When using the HTTP/3 Transport, keep these considerations in mind:

1. **Browser Support**: HTTP/3 and WebTransport are newer technologies with varying browser support
2. **Certificate Requirements**: Valid certificates are required; self-signed certificates need client configuration
3. **Firewall Considerations**: HTTP/3 uses UDP which may be blocked by some network configurations
4. **Development Complexity**: More complex to set up compared to WebSocket-based transports

## Conclusion

The HTTP/3 Transport provides a modern, high-performance connectivity option for Colyseus servers, particularly beneficial for:

- Games requiring low-latency connections
- Applications that need both reliable and unreliable data transmission
- Scenarios where connection stability across network changes is important

By leveraging the QUIC protocol via WebTransport, this transport option offers capabilities not available in traditional WebSocket-based transports, making it a valuable choice for certain game types and challenging network environments.

Sources:
- [packages/transport/h3-transport/src/H3Transport.ts:1-276]()
- [packages/transport/h3-transport/src/H3Client.ts:1-243]()

---

# Page: Infrastructure Packages

# Infrastructure Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/test/Driver.test.ts
- bundles/colyseus/test/MatchMaker.test.ts
- bundles/colyseus/test/utils/index.ts
- packages/drivers/drizzle-driver/package.json
- packages/drivers/drizzle-driver/src/PostgresDriver.ts
- packages/drivers/drizzle-driver/src/utils.ts
- packages/drivers/mongoose-driver/package.json
- packages/drivers/redis-driver/package.json
- packages/presence/redis-presence/package.json
- packages/serializer/fossil-delta-serializer/package.json
- packages/transport/tcp-transport/package.json

</details>



This page is a reference for the four packages that provide pluggable backends for Colyseus's distributed coordination layer: `@colyseus/redis-presence`, `@colyseus/redis-driver`, `@colyseus/mongoose-driver`, and `@colyseus/drizzle-driver`. Each package implements one of two core interfaces (`Presence` or `MatchMakerDriver`) defined in `@colyseus/core`.

For conceptual explanations of the `Presence` and `MatchMakerDriver` abstractions see [Presence System](#6.1) and [Driver System](#6.2). For how these are wired together in a multi-process deployment, see [Multi-Process Deployment](#6.3).

---

## Package Overview

| Package | Version | Implements | Backing Technology |
|---|---|---|---|
| `@colyseus/redis-presence` | 0.17.6 | `Presence` | Redis via `ioredis` |
| `@colyseus/redis-driver` | 0.17.6 | `MatchMakerDriver` | Redis via `ioredis` |
| `@colyseus/mongoose-driver` | 0.17.6 | `MatchMakerDriver` | MongoDB via `mongoose` |
| `@colyseus/drizzle-driver` | 0.17.7 | `MatchMakerDriver` | PostgreSQL via `drizzle-orm` + `postgres` |

All packages list `@colyseus/core` as a workspace dependency. None are bundled into the default `colyseus` bundle; they must be installed explicitly.

**Diagram: Infrastructure package roles in the system**

```mermaid
graph TD
  core["@colyseus/core"]

  subgraph "Presence Interface"
    lp["LocalPresence"]
    rp["RedisPresence\n(@colyseus/redis-presence)"]
  end

  subgraph "MatchMakerDriver Interface"
    ld["LocalDriver"]
    rd["RedisDriver\n(@colyseus/redis-driver)"]
    mgd["MongooseDriver\n(@colyseus/mongoose-driver)"]
    pgd["PostgresDriver\n(@colyseus/drizzle-driver)"]
  end

  matchmaker["matchMaker singleton"]
  server["Server"]

  core --> lp
  core --> ld
  rp --> core
  rd --> core
  mgd --> core
  pgd --> core

  server --> matchmaker
  matchmaker --> rp
  matchmaker --> rd
  matchmaker --> mgd
  matchmaker --> pgd
```

Sources: [packages/presence/redis-presence/package.json:1-42](), [packages/drivers/redis-driver/package.json:1-48](), [packages/drivers/mongoose-driver/package.json:1-49](), [packages/drivers/drizzle-driver/package.json:1-55]()

---

## @colyseus/redis-presence

**Package path:** `packages/presence/redis-presence/`

### Metadata

| Field | Value |
|---|---|
| Package name | `@colyseus/redis-presence` |
| Version | 0.17.6 |
| Entry (ESM) | `build/index.mjs` |
| Entry (CJS) | `build/index.cjs` |

### Dependencies

| Dependency | Version |
|---|---|
| `@colyseus/core` | workspace |
| `ioredis` | `^5.3.2` |

### Purpose

`RedisPresence` implements the `Presence` interface using Redis as the backing store. It replaces `LocalPresence` (which uses an in-memory `EventEmitter`) when multiple Colyseus processes need to share pub/sub state, key-value data, and distributed locks.

Use `RedisPresence` any time `@colyseus/redis-driver` or another distributed driver is used — the two are typically configured together.

### Usage

```ts
import { RedisPresence } from "@colyseus/redis-presence";

// Configured via REDIS_URI environment variable, or passed directly to matchMaker.setup()
const presence = new RedisPresence();
```

Sources: [packages/presence/redis-presence/package.json:1-42](), [bundles/colyseus/test/utils/index.ts:21-21]()

---

## @colyseus/redis-driver

**Package path:** `packages/drivers/redis-driver/`

### Metadata

| Field | Value |
|---|---|
| Package name | `@colyseus/redis-driver` |
| Version | 0.17.6 |
| Entry (ESM) | `build/index.mjs` |
| Entry (CJS) | `build/index.cjs` |

### Dependencies

| Dependency | Version |
|---|---|
| `@colyseus/core` | workspace |
| `ioredis` | `^5.3.2` |

### Purpose

`RedisDriver` implements `MatchMakerDriver` and stores room cache entries in Redis. This makes room state visible to all Colyseus processes sharing the same Redis instance, enabling cross-process matchmaking queries and seat reservations.

### Key Characteristics

- Room cache entries are stored as Redis hashes or sorted sets.
- Querying and sorting are done entirely in Redis, so performance depends on the number of active rooms and Redis latency.
- Stale room cleanup by `processId` is handled via `cleanup(processId)`.
- Does **not** rely on insertion order when querying — this is documented in the test suite as a behavioral distinction from `LocalDriver`.

### Usage

```ts
import { RedisDriver } from "@colyseus/redis-driver";
import { RedisPresence } from "@colyseus/redis-presence";

matchMaker.setup(new RedisPresence(), new RedisDriver());
```

Sources: [packages/drivers/redis-driver/package.json:1-48](), [bundles/colyseus/test/utils/index.ts:22-22](), [bundles/colyseus/test/MatchMaker.test.ts:167-167]()

---

## @colyseus/mongoose-driver

**Package path:** `packages/drivers/mongoose-driver/`

### Metadata

| Field | Value |
|---|---|
| Package name | `@colyseus/mongoose-driver` |
| Version | 0.17.6 |
| Entry (ESM) | `build/index.mjs` |
| Entry (CJS) | `build/index.cjs` |

### Dependencies

| Dependency | Version |
|---|---|
| `@colyseus/core` | workspace |
| `mongoose` | `^8.4.4` |

### Purpose

`MongooseDriver` implements `MatchMakerDriver` and stores room cache entries in a MongoDB collection via `mongoose`. It is suitable for deployments where MongoDB is already part of the infrastructure and Redis is not available or preferred.

### Key Characteristics

- Room cache entries are stored as MongoDB documents.
- Queries use standard Mongoose model operations.
- Connection URI is expected via environment variable or direct configuration.
- Must call `driver.boot()` before use to initialize the Mongoose model and indexes.

### Usage

```ts
import { MongooseDriver } from "@colyseus/mongoose-driver";

const driver = new MongooseDriver();
await driver.boot();
matchMaker.setup(presence, driver);
```

Sources: [packages/drivers/mongoose-driver/package.json:1-49](), [bundles/colyseus/test/utils/index.ts:24-24]()

---

## @colyseus/drizzle-driver

**Package path:** `packages/drivers/drizzle-driver/`

### Metadata

| Field | Value |
|---|---|
| Package name | `@colyseus/drizzle-driver` |
| Version | 0.17.7 |
| Entry (ESM) | `build/index.mjs` |
| Entry (CJS) | `build/index.cjs` |

### Dependencies

| Dependency | Version | Type |
|---|---|---|
| `@colyseus/core` | workspace | dependency |
| `drizzle-orm` | `^0.38.4` | dependency + peer |
| `postgres` | `^3.4.7` | dependency |
| `drizzle-kit` | `^0.30.6` | devDependency + peer |

### Purpose

`PostgresDriver` (exported from `@colyseus/drizzle-driver`) implements `MatchMakerDriver` using PostgreSQL via `drizzle-orm` and the `postgres` driver. It is the recommended SQL-backed driver.

### Default Schema: `roomcaches_v1`

The default table is defined by the `roomcaches` constant in [packages/drivers/drizzle-driver/src/PostgresDriver.ts:21-33]() using Drizzle's `pgTable`. Its columns are:

| Column | Type | Notes |
|---|---|---|
| `roomId` | `varchar(9)` | Primary key |
| `processId` | `varchar(9)` | Owning process |
| `name` | `varchar(64)` | Room type name |
| `clients` | `integer` | Current client count |
| `maxClients` | `integer` | Capacity limit |
| `locked` | `boolean` | Lock state |
| `private` | `boolean` | Visibility flag |
| `metadata` | `jsonb` | Custom filter fields |
| `publicAddress` | `varchar(255)` | Optional public address |
| `createdAt` | `timestamp` | Default `now()` |
| `unlisted` | `boolean` | Unlisted flag |

Custom fields declared via `filterBy()` that do not have a corresponding column are stored inside the `metadata` JSONB column and queried with `metadata->>'fieldName'` expressions.

**Diagram: PostgresDriver method to SQL operation mapping**

```mermaid
flowchart LR
  subgraph "PostgresDriver methods"
    boot["boot()"]
    has["has(roomId)"]
    query["query(conditions, sortOptions)"]
    findOne["findOne(conditions, sortOptions)"]
    update["update(room, operations)"]
    persist["persist(room, create)"]
    remove["remove(roomId)"]
    cleanup["cleanup(processId)"]
    shutdown["shutdown()"]
    clear["clear()"]
  end

  subgraph "SQL Operations"
    createtable["CREATE TABLE IF NOT EXISTS roomcaches_v1"]
    select["SELECT ... WHERE ..."]
    insert["INSERT INTO roomcaches_v1"]
    updaterow["UPDATE roomcaches_v1 SET ..."]
    deleterow["DELETE FROM roomcaches_v1"]
    droptable["DROP TABLE ... / RECREATE"]
    endconn["sql.end()"]
  end

  boot --> createtable
  has --> select
  query --> select
  findOne --> select
  persist --> insert
  persist --> updaterow
  update --> updaterow
  remove --> deleterow
  cleanup --> deleterow
  shutdown --> endconn
  clear --> droptable
```

Sources: [packages/drivers/drizzle-driver/src/PostgresDriver.ts:37-262]()

### Constructor Options

`PostgresDriver` can be instantiated in two ways:

**Managed connection** (default): creates its own `postgres` connection from `DATABASE_URL` or `postgresql://postgres:postgres@localhost:5432/postgres`.

```ts
import { PostgresDriver } from "@colyseus/drizzle-driver";

const driver = new PostgresDriver();
await driver.boot(); // creates table if not exists
```

**External connection**: supply your own `drizzle-orm` database instance (and optionally a custom schema). In this case, `boot()` must not be called and schema initialization is the caller's responsibility.

```ts
import { PostgresDriver } from "@colyseus/drizzle-driver";
import { drizzle } from "drizzle-orm/postgres-js";

const driver = new PostgresDriver({ db: drizzle(myPostgresClient) });
```

Sources: [packages/drivers/drizzle-driver/src/PostgresDriver.ts:42-58]()

### Custom Schema

The `roomcaches` schema exported from `PostgresDriver.ts` can be replaced with a user-defined Drizzle table:

```ts
const driver = new PostgresDriver({ schema: myCustomSchema });
```

This is useful when integrating into an existing database with a different table name or additional columns.

Sources: [packages/drivers/drizzle-driver/src/PostgresDriver.ts:46-47]()

### Atomic Locked Computation

The `update()` method handles a concurrency edge case when incrementing `clients`: rather than writing a locally-computed `locked` boolean, it generates SQL that computes `locked` atomically based on the new client count:

```sql
locked = locked OR ((clients + increment) >= maxClients)
```

This prevents a race condition where two processes both read an unlocked state and both write back different `locked` values, with the later write overriding the correct one.

Sources: [packages/drivers/drizzle-driver/src/PostgresDriver.ts:186-211]()

### Metadata Field Handling

The `sanitizeRoomData` utility in [packages/drivers/drizzle-driver/src/utils.ts:8-44]() separates `IRoomCache` fields into two buckets:

- **Schema columns**: written directly to their respective columns.
- **Unknown fields** (from `filterBy()` definitions): merged into the `metadata` JSONB column.

`buildWhereClause` and `buildOrderBy` in [packages/drivers/drizzle-driver/src/utils.ts:46-98]() check whether a query field exists in the schema. If not, they generate `metadata->>'fieldName'` JSONB expressions, including numeric-aware `CAST` for sort operations.

Sources: [packages/drivers/drizzle-driver/src/utils.ts:1-98]()

---

## Choosing an Infrastructure Package

**Diagram: Decision tree for selecting Presence and Driver implementations**

```mermaid
flowchart TD
  Q1{"Single process\nor multi-process?"}
  Q1 -->|"Single process"| A1["LocalPresence + LocalDriver\n(built into @colyseus/core)"]
  Q1 -->|"Multi-process"| Q2{"Existing DB infrastructure?"}
  Q2 -->|"Redis available"| A2["RedisPresence + RedisDriver\n(@colyseus/redis-presence\n+ @colyseus/redis-driver)"]
  Q2 -->|"PostgreSQL available"| A3["RedisPresence + PostgresDriver\n(@colyseus/redis-presence\n+ @colyseus/drizzle-driver)"]
  Q2 -->|"MongoDB available"| A4["RedisPresence + MongooseDriver\n(@colyseus/redis-presence\n+ @colyseus/mongoose-driver)"]
```

Key rules:
- `LocalPresence` and `LocalDriver` require no external services and are suitable for development and single-process production.
- **All distributed drivers require a Presence implementation that spans processes.** `RedisPresence` is the standard choice — there is no MongoDB-backed or Postgres-backed Presence implementation.
- `PostgresDriver` is the only driver with atomic concurrent seat-locking logic in SQL, making it well-suited for high-concurrency matchmaking against a PostgreSQL backend.
- `MongooseDriver` is appropriate when the application already maintains a MongoDB connection and avoids adding a Redis dependency.

Sources: [bundles/colyseus/test/utils/index.ts:36-46](), [packages/drivers/drizzle-driver/src/PostgresDriver.ts:186-211]()

---

# Page: Utility Packages

# Utility Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/package.json
- packages/auth/CHANGELOG.md
- packages/auth/package.json
- packages/auth/src/Hash.ts
- packages/auth/src/JWT.ts
- packages/auth/src/auth.ts
- packages/auth/src/index.ts
- packages/auth/src/oauth.ts
- packages/auth/test/Auth.test.ts
- packages/auth/test/Authentication.test.ts
- packages/auth/test/Middleware.test.ts
- packages/example/package.json
- packages/serializer/legacy-schema-serializer/package.json
- packages/testing/package.json
- packages/tools/package.json
- packages/tools/src/index.ts
- packages/tools/src/loadenv.ts
- pnpm-lock.yaml

</details>



This document provides comprehensive reference for the utility packages in the Colyseus ecosystem: `@colyseus/tools`, `@colyseus/auth`, `@colyseus/loadtest`, and `@colyseus/testing`. These packages provide essential functionality for server initialization, authentication, performance testing, and unit testing.

For detailed information about authentication patterns and room-level authorization, see [Authentication and Authorization](#7). For operational deployment strategies using these tools, see [Deployment and Operations](#8).

---

## Package Overview

The utility packages serve distinct but complementary roles in the Colyseus development lifecycle:

| Package | Primary Purpose | Key Features | CLI Tools |
|---------|----------------|--------------|-----------|
| `@colyseus/tools` | Server initialization and operations | `listen()`, auto-configuration, PM2 integration | `colyseus-system-boot`, `colyseus-post-deploy`, `colyseus-report-stats` |
| `@colyseus/auth` | Authentication and user management | Email/password, OAuth, JWT, anonymous auth | None (Express routes) |
| `@colyseus/loadtest` | Performance testing | Blessed TUI, concurrent connections, metrics | `colyseus-loadtest` |
| `@colyseus/testing` | Unit/integration testing | HTTP utilities, test helpers | None (test library) |

Sources: [packages/tools/package.json:1-78](), [packages/auth/package.json:1-62](), [packages/loadtest/package.json:1-54](), [packages/testing/package.json:1-52]()

---

## @colyseus/tools Package

### Package Configuration

The `@colyseus/tools` package simplifies development and production deployment. It automatically configures Redis-based drivers and presence when running on Colyseus Cloud or multi-process environments.

**Package Metadata:**
- **Version**: 0.16.16
- **Main exports**: `listen()`, `getTransport()`, `ConfigOptions`
- **Dependencies**: `@pm2/io`, `cors`, `dotenv`, `express`
- **Peer Dependencies**: `@colyseus/core`, `@colyseus/ws-transport`

The package exposes three CLI executables via binaries:

```
bin: {
  "colyseus-system-boot": "system-boot.js",
  "colyseus-post-deploy": "post-deploy.js",
  "colyseus-report-stats": "report-stats.js"
}
```

Sources: [packages/tools/package.json:1-78]()

### listen() Function Architecture

```mermaid
graph TB
    subgraph "Application Entry Point"
        App["Developer Application<br/>app.config.ts"]
    end
    
    subgraph "listen() Function Flow"
        Listen["listen(options, port)"]
        ValidateOpts["Validate ConfigOptions<br/>ALLOWED_KEYS"]
        CloudDetect["Detect COLYSEUS_CLOUD env"]
        
        subgraph "Auto-Configuration"
            RedisDriverInit["RedisDriver initialization"]
            RedisPresenceInit["RedisPresence initialization"]
            PublicAddr["Set publicAddress<br/>{subdomain}.{server_name}/{port}"]
        end
        
        BuildServer["buildServerFromOptions()"]
        GetTransport["getTransport()"]
        
        subgraph "Transport Selection"
            BunCheck["Check for Bun runtime"]
            BunWS["BunWebSockets"]
            DefaultWS["WebSocketTransport"]
        end
        
        InitExpress["initializeExpress callback"]
        InitGameServer["initializeGameServer callback"]
        
        subgraph "Listen Target"
            UnixSock[".sock file<br/>/run/colyseus/{port}.sock"]
            TCPPort["TCP port<br/>2567 + processNumber"]
        end
        
        Ready["Send 'ready' to PM2<br/>process.send('ready')"]
    end
    
    App --> Listen
    Listen --> ValidateOpts
    ValidateOpts --> CloudDetect
    
    CloudDetect -->|"COLYSEUS_CLOUD set"| RedisDriverInit
    CloudDetect -->|"COLYSEUS_CLOUD set"| RedisPresenceInit
    CloudDetect -->|"COLYSEUS_CLOUD set"| PublicAddr
    
    CloudDetect --> BuildServer
    BuildServer --> GetTransport
    
    GetTransport --> BunCheck
    BunCheck -->|"Bun runtime"| BunWS
    BunCheck -->|"Node.js"| DefaultWS
    
    BunWS --> InitExpress
    DefaultWS --> InitExpress
    InitExpress --> InitGameServer
    
    InitGameServer --> CloudDetect
    CloudDetect -->|"COLYSEUS_CLOUD"| UnixSock
    CloudDetect -->|"local"| TCPPort
    
    UnixSock --> Ready
    TCPPort --> Ready
    
    style Listen fill:#e1f5ff
    style CloudDetect fill:#ffe1e1
    style BunCheck fill:#fff4e1
```

**Diagram: listen() Function Control Flow and Auto-Configuration Logic**

The `listen()` function is the primary entry point for initializing a Colyseus server. It accepts a `ConfigOptions` object or a pre-configured `Server` instance.

Sources: [packages/tools/src/index.ts:48-109](), [packages/tools/src/index.ts:111-161]()

### ConfigOptions Interface

The `ConfigOptions` interface defines the configuration structure for `listen()`:

| Property | Type | Description |
|----------|------|-------------|
| `options` | `ServerOptions` | Server configuration passed to `Server` constructor |
| `displayLogs` | `boolean` | Enable/disable startup logs (default: `true`) |
| `getId` | `() => string` | Custom process ID generator |
| `initializeTransport` | `(options: any) => Transport` | Custom transport factory function |
| `initializeExpress` | `(app: express.Express) => void` | Express middleware configuration callback |
| `initializeGameServer` | `(app: Server) => void` | Game server configuration callback (room definitions) |
| `beforeListen` | `() => void` | Hook executed before server starts listening |

**Type Validation:**
The function validates all provided options against `ALLOWED_KEYS` and their expected types, throwing errors for invalid configurations.

Sources: [packages/tools/src/index.ts:15-46]()

### Automatic Cloud Configuration

When `process.env.COLYSEUS_CLOUD` is defined, `listen()` performs automatic configuration:

```typescript
// Detect multi-process environment
const useRedisConfig = (os.cpus().length > 1) || (process.env.REDIS_URI !== undefined);

if (!serverOptions.driver && useRedisConfig) {
  serverOptions.driver = new RedisDriver(process.env.REDIS_URI);
}

if (!serverOptions.presence && useRedisConfig) {
  serverOptions.presence = new RedisPresence(process.env.REDIS_URI);
}

// Configure public address for NGINX routing
serverOptions.publicAddress = process.env.SUBDOMAIN + "." + process.env.SERVER_NAME;
serverOptions.publicAddress += "/" + port;
```

**Port Calculation:**
```typescript
const processNumber = Number(process.env.NODE_APP_INSTANCE || "0");
port += processNumber;  // Base port: 2567
```

Sources: [packages/tools/src/index.ts:114-154]()

### Environment Loading System

```mermaid
graph LR
    subgraph "Environment File Loading Order"
        EtcEnv["/etc/environment"]
        AppRoot["APP_ROOT_PATH/.env.cloud"]
        CloudEnv[".env.cloud"]
        NodeEnv[".env.{NODE_ENV}"]
        DefaultEnv[".env"]
        RegionEnv[".env.{region}.{env}"]
    end
    
    subgraph "loadenv.ts Execution"
        CheckEtc["Check /etc/environment"]
        CheckCloud["Check COLYSEUS_CLOUD"]
        LoadCloud["Load cloud env files"]
        LoadEnv["Load .env files"]
        LoadRegion["Load region-specific"]
    end
    
    EtcEnv -->|"override: true"| CheckEtc
    CheckEtc --> CheckCloud
    CheckCloud -->|"if defined"| LoadCloud
    LoadCloud --> CloudEnv
    LoadCloud --> AppRoot
    LoadCloud --> LoadEnv
    LoadEnv --> NodeEnv
    LoadEnv --> DefaultEnv
    LoadEnv --> LoadRegion
    LoadRegion --> RegionEnv
    
    style EtcEnv fill:#e1f5ff
    style CloudEnv fill:#ffe1e1
    style DefaultEnv fill:#fff4e1
```

**Diagram: Environment Variable Loading Precedence in loadenv.ts**

The environment loading system follows a specific precedence order:

1. **System-wide**: `/etc/environment` (override mode)
2. **Cloud config**: `.env.cloud` (Colyseus Cloud environments)
3. **Environment-specific**: `.env.{NODE_ENV}` (e.g., `.env.production`)
4. **Default**: `.env`
5. **Region-specific**: `.env.{region}.{environment}` (e.g., `.env.eu.production`)

**Automatic Detection:**
```typescript
function getNodeEnv() {
  return process.env.NODE_ENV || getEnvFromArgv() || "development";
}

function getRegion() {
  // EU, NA, AS, AF, AU, SA, UNKNOWN
  return (process.env.REGION || "unknown").toLowerCase();
}
```

Sources: [packages/tools/src/loadenv.ts:1-67]()

### CLI Tools

#### colyseus-system-boot

Configures OS-level limits for high-CCU deployments. This script must be run with root privileges.

**Configuration Calculations:**
```
maxCCU = numCPU × MAX_CCU_PER_CPU (default: 5000)
workerConnections = min(maxCCU × 2, 65535)
maxFileDescriptors = maxCCU × 6
workerRlimitNofile = ceil(workerConnections × 3.5)
```

**Files Modified:**
- `/etc/nginx/colyseus_limits.conf` - NGINX worker limits
- `/etc/security/limits.d/colyseus.conf` - System file descriptors
- `/etc/sysctl.d/local.conf` - TCP buffer optimization

**Key Configurations:**

| Setting | Value | Purpose |
|---------|-------|---------|
| `worker_rlimit_nofile` | `workerRlimitNofile` | NGINX file descriptor limit per worker |
| `worker_connections` | `workerConnections` | Max concurrent connections per NGINX worker |
| `fs.file-max` | `maxFileDescriptors × 2` | System-wide file descriptor limit |
| `net.core.somaxconn` | `65535` | Socket backlog size |
| `net.ipv4.tcp_tw_reuse` | `1` | Enable TIME_WAIT socket reuse |

Sources: [packages/tools/system-boot.js:1-120]()

#### colyseus-post-deploy

Orchestrates zero-downtime deployments using PM2. Supports both PM2 module mode and legacy direct execution.

```mermaid
graph TB
    subgraph "Post-Deploy Workflow"
        Start["post-deploy.js"]
        TriggerPM2["Try PM2 module trigger<br/>@colyseus/tools"]
        CheckResult["Check trigger result"]
        
        subgraph "Legacy Mode"
            ListApps["pm2.listApps()"]
            CheckApps{"Apps exist?"}
            FirstDeploy["pm2.start()<br/>First deployment"]
            CheckCwd{"CWD changed?"}
            RestartAll["pm2.delete() + pm2.kill()<br/>+ pm2.start()"]
            ReloadAll["pm2.reload()<br/>Zero-downtime"]
            Scale["pm2.scale()<br/>Match CPU count"]
        end
        
        subgraph "NGINX Update"
            ResetStats["pm2.reset()<br/>App metrics"]
            UpdateNginx["Write colyseus_servers.conf"]
            PM2Save["pm2.dump()<br/>Save state"]
        end
    end
    
    Start --> TriggerPM2
    TriggerPM2 -->|"Module available"| CheckResult
    TriggerPM2 -->|"Module not available"| ListApps
    
    ListApps --> CheckApps
    CheckApps -->|"No apps"| FirstDeploy
    CheckApps -->|"Apps exist"| CheckCwd
    
    CheckCwd -->|"CWD changed"| RestartAll
    CheckCwd -->|"Same CWD"| ReloadAll
    
    ReloadAll --> Scale
    Scale --> ResetStats
    
    RestartAll --> UpdateNginx
    FirstDeploy --> UpdateNginx
    ResetStats --> UpdateNginx
    
    UpdateNginx --> PM2Save
    
    style TriggerPM2 fill:#e1f5ff
    style ReloadAll fill:#ffe1e1
    style UpdateNginx fill:#fff4e1
```

**Diagram: Post-Deploy Execution Flow with PM2 Integration**

**NGINX Configuration Generation:**
```javascript
// Generate upstream server list
addresses.push(`unix:${PROCESS_UNIX_SOCK_PATH}${port + app.pm2_env.NODE_APP_INSTANCE}.sock`);

// Write to /etc/nginx/colyseus_servers.conf
fs.writeFileSync(NGINX_SERVERS_CONFIG_FILE, 
  addresses.map(address => `server ${address};`).join("\n")
);
```

Sources: [packages/tools/post-deploy.js:1-183]()

#### colyseus-report-stats

Collects and reports server metrics to Colyseus Cloud. Runs periodically via cron or PM2.

**Metrics Collected:**

```mermaid
graph TB
    subgraph "PM2 Process Metrics"
        GetMonitor["pm2.Client.executeRemote<br/>('getMonitorData')"]
        FilterProcs["Filter processes<br/>(exclude @colyseus/tools)"]
        
        subgraph "Per-Process Data"
            PID["pid"]
            Uptime["uptime"]
            Status["status"]
            CPU["cpu (%)"]
            Memory["memory (MB)"]
            RestartTime["restart_time"]
            NodeVer["node_version"]
            CCU["ccu<br/>(from axm_monitor)"]
            RoomCount["roomcount<br/>(from axm_monitor)"]
            SocketActive["socket_is_active<br/>(check .sock file)"]
        end
        
        Aggregate["Aggregate Stats<br/>{ccu, roomcount}"]
    end
    
    subgraph "System Checks"
        CheckDriver["checkDriverIsAccessible()<br/>Redis connectivity"]
        FetchIP["Fetch IPv4 address<br/>169.254.169.254"]
    end
    
    subgraph "Cloud Reporting"
        BuildPayload["Build JSON payload"]
        SendCloud["POST to Colyseus Cloud<br/>COLYSEUS_CLOUD_URL"]
        RetryFailed["Retry failed attempts<br/>from cache file"]
        CacheFailed["Cache to<br/>/var/tmp/pm2-stats-attempts.txt"]
    end
    
    GetMonitor --> FilterProcs
    FilterProcs --> PID
    FilterProcs --> Uptime
    FilterProcs --> Status
    FilterProcs --> CPU
    FilterProcs --> Memory
    FilterProcs --> CCU
    FilterProcs --> RoomCount
    FilterProcs --> SocketActive
    
    CCU --> Aggregate
    RoomCount --> Aggregate
    
    Aggregate --> CheckDriver
    CheckDriver --> FetchIP
    FetchIP --> BuildPayload
    BuildPayload --> SendCloud
    SendCloud -->|"Success"| RetryFailed
    SendCloud -->|"Failure"| CacheFailed
    
    style GetMonitor fill:#e1f5ff
    style CCU fill:#ffe1e1
    style SendCloud fill:#fff4e1
```

**Diagram: Stats Collection and Cloud Reporting Pipeline**

**Payload Structure:**
```typescript
{
  version: 1,
  ip: string,
  time: Date,
  statuses: {
    driver: boolean | string  // Redis accessibility
  },
  aggregate: {
    ccu: number,
    roomcount: number
  },
  apps: {
    [app_id]: {
      pid: number,
      uptime: Date,
      app_id: number,
      status: string,
      restart_time: number,
      cpu: number,
      memory: number,
      ccu: number,
      roomcount: number,
      version: { revision, comment, branch, update_time },
      node_version: string,
      socket_is_active: boolean
    }
  }
}
```

Sources: [packages/tools/report-stats.js:1-234]()

---

## @colyseus/auth Package

### Package Configuration

The `@colyseus/auth` package provides comprehensive authentication utilities including email/password, anonymous, and OAuth flows.

**Package Metadata:**
- **Version**: 0.16.6
- **Main exports**: `auth`, `JWT`, `Hash`
- **Key Dependencies**: `jsonwebtoken`, `grant`, `express-session`, `connect-redis`
- **Peer Dependencies**: `@colyseus/core`, `express`

Sources: [packages/auth/package.json:1-62]()

### Auth System Architecture

```mermaid
graph TB
    subgraph "Authentication Entry Points"
        Register["POST /auth/register<br/>Email + Password"]
        Login["POST /auth/login<br/>Email + Password"]
        Anonymous["POST /auth/anonymous<br/>Anonymous Sign-In"]
        OAuth["GET /auth/provider/:id<br/>OAuth Flow Start"]
    end
    
    subgraph "auth.routes() Router"
        AuthRouter["express.Router()"]
        
        subgraph "Developer Callbacks"
            OnFindUser["onFindUserByEmail"]
            OnRegister["onRegisterWithEmailAndPassword"]
            OnRegisterAnon["onRegisterAnonymously"]
            OnOAuth["onOAuthProviderCallback"]
            OnParseToken["onParseToken"]
            OnGenToken["onGenerateToken"]
            OnHashPwd["onHashPassword"]
        end
        
        subgraph "Core Components"
            JWTSign["JWT.sign()"]
            JWTVerify["JWT.verify()"]
            HashMake["Hash.make()"]
            OAuthRoutes["oauth.routes()"]
        end
    end
    
    subgraph "Password Reset Flow"
        ForgotPwd["POST /auth/forgot-password"]
        ResetForm["GET /auth/reset-password"]
        ResetAction["POST /auth/reset-password"]
        OnForgotPwd["onForgotPassword"]
        OnResetPwd["onResetPassword"]
    end
    
    subgraph "Token Management"
        Middleware["auth.middleware()<br/>JWT verification"]
        GetUserData["GET /auth/userdata<br/>Protected route"]
    end
    
    Register --> AuthRouter
    Login --> AuthRouter
    Anonymous --> AuthRouter
    OAuth --> AuthRouter
    
    AuthRouter --> OnFindUser
    AuthRouter --> OnRegister
    AuthRouter --> OnRegisterAnon
    AuthRouter --> OnOAuth
    
    OnRegister --> HashMake
    OnRegister --> OnGenToken
    OnGenToken --> JWTSign
    
    Login --> OnFindUser
    Login --> HashMake
    Login --> JWTSign
    
    Anonymous --> OnRegisterAnon
    Anonymous --> JWTSign
    
    OAuth --> OAuthRoutes
    OAuthRoutes --> OnOAuth
    OnOAuth --> JWTSign
    
    ForgotPwd --> OnForgotPwd
    ResetForm --> ResetAction
    ResetAction --> OnResetPwd
    ResetAction --> HashMake
    
    Middleware --> JWTVerify
    GetUserData --> Middleware
    GetUserData --> OnParseToken
    
    style AuthRouter fill:#e1f5ff
    style JWTSign fill:#ffe1e1
    style OnRegister fill:#fff4e1
```

**Diagram: Authentication System Component Integration**

Sources: [packages/auth/src/auth.ts:1-420](), [packages/auth/src/index.ts:1-23]()

### AuthSettings Interface

Developer-provided callbacks customize authentication behavior:

| Callback | Type | Required | Description |
|----------|------|----------|-------------|
| `onFindUserByEmail` | `(email: string) => Promise<{password: string}>` | ✓ | Retrieve user by email address |
| `onRegisterWithEmailAndPassword` | `(email, password, options) => Promise<unknown>` | ✓ | Create new user account |
| `onRegisterAnonymously` | `(options) => Promise<unknown>` | ✗ | Create anonymous user |
| `onSendEmailConfirmation` | `(email, html, link) => Promise<unknown>` | ✗ | Send email verification |
| `onEmailConfirmed` | `(email) => Promise<unknown>` | ✗ | Handle email confirmation |
| `onForgotPassword` | `(email, html, link) => Promise<boolean>` | ✗ | Send password reset email |
| `onResetPassword` | `(email, password) => Promise<unknown>` | ✗ | Update user password |
| `onOAuthProviderCallback` | `(data, provider) => Promise<unknown>` | ✗ | Handle OAuth callback |
| `onParseToken` | `(token: JwtPayload) => unknown` | ✗ | Transform JWT payload to user data |
| `onGenerateToken` | `(userdata) => Promise<unknown>` | ✗ | Generate JWT from user data |
| `onHashPassword` | `(password) => Promise<string>` | ✗ | Custom password hashing |

**Default Implementations:**
```typescript
// Default onParseToken - returns JWT payload as-is
onParseToken = (jwt: JwtPayload) => jwt;

// Default onGenerateToken - signs full userdata
onGenerateToken = async (userdata: unknown) => await JWT.sign(userdata);

// Default onHashPassword - uses Hash.make with scrypt
onHashPassword = async (password: string) => Hash.make(password);
```

Sources: [packages/auth/src/auth.ts:28-43](), [packages/auth/src/auth.ts:45-51]()

### JWT Utilities

The `JWT` class provides token signing and verification:

```typescript
// JWT configuration
JWT.settings.secret = process.env.JWT_SECRET;

// Sign a token
const token = await JWT.sign({ userId: 123, email: "user@example.com" });

// Verify a token
const payload = await JWT.verify<{ userId: number }>(token);

// Middleware for Express routes
app.get("/protected", JWT.middleware(), (req: Request, res) => {
  console.log(req.auth); // JWT payload
});
```

**Token Generation with Expiration:**
```typescript
const resetToken = await JWT.sign(
  { email }, 
  { expiresIn: '30m' }
);
```

Sources: [packages/auth/src/auth.ts:344](), [packages/auth/test/Auth.test.ts:144-152]()

### Hash Utilities

The `Hash` class supports multiple hashing algorithms:

**Algorithm Configuration:**

| Algorithm | Method | Default |
|-----------|--------|---------|
| `scrypt` | Async cryptographic hashing | ✓ Yes |
| `sha1` | Synchronous SHA-1 + salt | ✗ No |

```typescript
// Default: scrypt
const hashed = await Hash.make("password123");

// Switch to SHA-1 (legacy)
Hash.algorithm = "sha1";
const hashed = await Hash.make("password123");

// Custom salt
const hashed = await Hash.make("password123", "custom_salt");
```

**Environment Variable:**
The default salt is read from `process.env.AUTH_SALT`, falling back to `"## SALT ##"`.

Sources: [packages/auth/src/Hash.ts:1-31](), [packages/auth/test/Auth.test.ts:176-184]()

### OAuth Integration

```mermaid
graph TB
    subgraph "OAuth Configuration"
        AddProvider["oauth.addProvider()<br/>Configure provider"]
        ProviderConfig["OAuthProviderConfig<br/>{key, secret, scope}"]
        Defaults["oauth.defaults<br/>{origin, transport, state}"]
    end
    
    subgraph "OAuth Flow"
        StartFlow["GET /auth/provider/:id"]
        CheckConfig{"Provider<br/>configured?"}
        ShowHelp["Development: Show help URL<br/>Production: Error message"]
        GrantMiddleware["grant.express()<br/>OAuth handshake"]
        Callback["GET /auth/provider/:id/callback"]
        
        subgraph "Session Management"
            SessionMiddleware["express-session<br/>Redis-backed"]
            GrantSession["session.grant<br/>{response, provider}"]
        end
        
        ParseProfile["oauth.transformProfileData()"]
        OnCallback["onOAuthProviderCallback()"]
        GenToken["auth.settings.onGenerateToken()"]
        PostMessage["window.opener.postMessage()<br/>{user, token}"]
    end
    
    subgraph "Token Upgrade Support"
        CheckToken["Check session.grant.dynamic?.token"]
        VerifyExisting["JWT.verify()<br/>upgradingToken"]
        AttachToken["data.upgradingToken = payload"]
    end
    
    AddProvider --> ProviderConfig
    ProviderConfig --> StartFlow
    Defaults --> StartFlow
    
    StartFlow --> CheckConfig
    CheckConfig -->|"Not configured"| ShowHelp
    CheckConfig -->|"Configured"| GrantMiddleware
    
    GrantMiddleware --> SessionMiddleware
    SessionMiddleware --> Callback
    Callback --> GrantSession
    
    GrantSession --> CheckToken
    CheckToken -->|"Token present"| VerifyExisting
    VerifyExisting --> AttachToken
    AttachToken --> ParseProfile
    CheckToken -->|"No token"| ParseProfile
    
    ParseProfile --> OnCallback
    OnCallback --> GenToken
    GenToken --> PostMessage
    
    style AddProvider fill:#e1f5ff
    style GrantMiddleware fill:#ffe1e1
    style OnCallback fill:#fff4e1
```

**Diagram: OAuth Provider Integration and Callback Flow**

**Supported Providers:**
The package supports 200+ OAuth providers via the `grant` library. Common providers include:

- Google, Facebook, GitHub, Discord
- Apple, Microsoft, Twitter
- Twitch, Spotify, LinkedIn
- And many more...

**Provider Configuration Example:**
```typescript
import { auth } from '@colyseus/auth';

auth.oauth.addProvider('google', {
  key: process.env.GOOGLE_CLIENT_ID,
  secret: process.env.GOOGLE_CLIENT_SECRET,
  scope: ['profile', 'email'],
  callback: '/auth/google/success'
});

auth.oauth.addProvider('github', {
  key: process.env.GITHUB_CLIENT_ID,
  secret: process.env.GITHUB_CLIENT_SECRET,
  scope: ['user:email']
});
```

**Help URLs:**
In development mode, missing provider configurations display helpful documentation links stored in [packages/auth/oauth_help_urls.json:1-217]().

Sources: [packages/auth/src/oauth.ts:1-239](), [packages/auth/oauth_help_urls.json:1-217]()

### Authentication Routes

The complete route structure provided by `auth.routes()`:

| Method | Route | Description | Protected |
|--------|-------|-------------|-----------|
| POST | `/auth/register` | Register with email/password | ✗ |
| POST | `/auth/login` | Login with email/password | ✗ |
| POST | `/auth/anonymous` | Anonymous sign-in | ✗ |
| GET | `/auth/userdata` | Get current user data | ✓ |
| POST | `/auth/forgot-password` | Request password reset | ✗ |
| GET | `/auth/reset-password` | Display reset form | ✗ |
| POST | `/auth/reset-password` | Submit new password | ✗ |
| GET | `/auth/confirm-email` | Confirm email address | ✗ |
| GET | `/auth/provider/:id` | Start OAuth flow | ✗ |
| GET | `/auth/provider/:id/callback` | OAuth callback | ✗ |

**Middleware Integration:**
```typescript
import express from 'express';
import { auth } from '@colyseus/auth';

const app = express();

// Configure callbacks
app.use(auth.prefix, auth.routes({
  onFindUserByEmail: async (email) => { /* ... */ },
  onRegisterWithEmailAndPassword: async (email, password, options) => { /* ... */ },
  onOAuthProviderCallback: async (data, provider) => { /* ... */ }
}));

// Protected route example
app.get('/api/profile', auth.middleware(), (req: Request, res) => {
  res.json({ user: req.auth });
});
```

Sources: [packages/auth/src/auth.ts:131-410]()

### Token Upgrade Mechanism

The package supports upgrading anonymous users to authenticated accounts:

**Registration with Existing Token:**
```typescript
// Client includes token in Authorization header
Authorization: Bearer <anonymous_token>

// Server extracts and verifies token
if (req.headers.authorization) {
  const authToken = authHeader.substring(7, authHeader.length);
  options.upgradingToken = await JWT.verify(authToken);
}

// Developer callback receives upgradingToken
onRegisterWithEmailAndPassword(email, password, options: MayHaveUpgradeToken)
```

**OAuth Token Upgrade:**
```typescript
// Client includes token in OAuth dynamic state
oauth.authorize('google', { token: existingToken });

// Server verifies and attaches to callback data
if (session.grant.dynamic?.token) {
  data.upgradingToken = await JWT.verify(session.grant.dynamic?.token);
}
```

Sources: [packages/auth/src/auth.ts:254-258](), [packages/auth/src/oauth.ts:194-196](), [packages/auth/test/Auth.test.ts:90-111]()

---

## @colyseus/loadtest Package

### Package Configuration

The `@colyseus/loadtest` package provides a CLI tool for performance testing Colyseus servers with real-time metrics visualization.

**Package Metadata:**
- **Version**: 0.16.1
- **CLI Binary**: `colyseus-loadtest`
- **Dependencies**: `blessed` (TUI), `colyseus.js`, `minimist`, `ws`
- **Module Type**: ES Module

Sources: [packages/loadtest/package.json:1-54]()

### Load Testing Architecture

```mermaid
graph TB
    subgraph "CLI Entry Point"
        BinJS["bin.js / bin.mjs"]
        ParseArgs["minimist<br/>Parse arguments"]
    end
    
    subgraph "Test Script Execution"
        LoadScript["Load test script<br/>(TypeScript/JavaScript)"]
        ExportedFunc["Exported function<br/>(client: Client) => void"]
    end
    
    subgraph "Client Connection Pool"
        CreateClients["Create N clients"]
        ColyseusClient["colyseus.js Client<br/>WebSocket connections"]
        JoinRoom["client.joinOrCreate()"]
        RoomHandlers["Room event handlers"]
    end
    
    subgraph "Blessed TUI"
        Screen["blessed.screen()<br/>Terminal UI"]
        
        subgraph "Metrics Display"
            CCU["Connected Clients"]
            RoomCount["Active Rooms"]
            MsgRate["Messages/sec"]
            ErrorRate["Errors/sec"]
            Latency["Avg Latency"]
        end
        
        UpdateLoop["Real-time updates<br/>setInterval()"]
    end
    
    subgraph "Performance Monitoring"
        WS["ws library"]
        MsgCounter["Message counter"]
        ErrorCounter["Error counter"]
        LatencyTracker["Latency tracker"]
    end
    
    BinJS --> ParseArgs
    ParseArgs --> LoadScript
    LoadScript --> ExportedFunc
    
    ExportedFunc --> CreateClients
    CreateClients --> ColyseusClient
    ColyseusClient --> WS
    ColyseusClient --> JoinRoom
    JoinRoom --> RoomHandlers
    
    RoomHandlers --> MsgCounter
    RoomHandlers --> ErrorCounter
    RoomHandlers --> LatencyTracker
    
    MsgCounter --> Screen
    ErrorCounter --> Screen
    LatencyTracker --> Screen
    
    Screen --> CCU
    Screen --> RoomCount
    Screen --> MsgRate
    Screen --> ErrorRate
    Screen --> Latency
    
    UpdateLoop --> Screen
    
    style BinJS fill:#e1f5ff
    style ColyseusClient fill:#ffe1e1
    style Screen fill:#fff4e1
```

**Diagram: Load Testing CLI Architecture and Metrics Collection**

### Usage Pattern

**Command Syntax:**
```bash
colyseus-loadtest <script.ts> \
  --endpoint ws://localhost:2567 \
  --room my_room \
  --numClients 100 \
  --requestJoinOptions '{"mode":"ranked"}'
```

**Test Script Structure:**
```typescript
import { Client, Room } from "colyseus.js";

export default function(client: Client) {
  let room: Room;

  // Initial connection
  room = await client.joinOrCreate("battle_room", {
    mode: "ranked"
  });

  // Event handlers
  room.onStateChange((state) => {
    console.log("State updated");
  });

  room.onMessage("action", (message) => {
    // Respond to server messages
    room.send("input", { x: Math.random(), y: Math.random() });
  });

  room.onLeave((code) => {
    console.log("Left room", code);
  });
}
```

### Metrics Visualization

The Blessed-based TUI displays real-time metrics:

**Display Panels:**
- **Connection Status**: Current CCU vs. target CCU
- **Room Distribution**: Number of active rooms
- **Message Throughput**: Messages sent/received per second
- **Error Rate**: Connection failures and exceptions
- **Network Latency**: Average round-trip time
- **Memory Usage**: Client-side memory consumption

Sources: [packages/loadtest/package.json:43-48]()

---

## @colyseus/testing Package

### Package Configuration

The `@colyseus/testing` package provides utilities for unit and integration testing of Colyseus applications.

**Package Metadata:**
- **Version**: 0.16.3
- **Main exports**: Test utilities and helpers
- **Dependencies**: `httpie` (HTTP client)
- **Peer Dependencies**: `@colyseus/tools`, `@colyseus/core`, `colyseus.js`

Sources: [packages/testing/package.json:1-52]()

### Testing Integration Pattern

```mermaid
graph TB
    subgraph "Test Setup"
        TestFile["test/MyRoom.test.ts"]
        Mocha["Mocha Test Runner"]
        TSX["tsx Runtime<br/>(TypeScript execution)"]
    end
    
    subgraph "Server Initialization"
        ColyseusTools["@colyseus/tools<br/>listen()"]
        GameServer["Server instance<br/>Room definitions"]
        LocalPresence["LocalPresence<br/>Single-process mode"]
        LocalDriver["LocalDriver<br/>In-memory storage"]
    end
    
    subgraph "HTTP Client"
        Httpie["httpie library"]
        HttpGet["GET requests"]
        HttpPost["POST /matchmake/*"]
    end
    
    subgraph "WebSocket Client"
        ColyseusJS["colyseus.js Client"]
        ClientJoin["client.joinOrCreate()"]
        RoomConnection["Room connection"]
    end
    
    subgraph "Test Utilities"
        Helpers["Testing helpers<br/>Assertions"]
        MockData["Mock state data"]
        Cleanup["Server cleanup"]
    end
    
    TestFile --> Mocha
    Mocha --> TSX
    TSX --> ColyseusTools
    
    ColyseusTools --> GameServer
    GameServer --> LocalPresence
    GameServer --> LocalDriver
    
    TestFile --> Httpie
    Httpie --> HttpGet
    Httpie --> HttpPost
    HttpPost --> GameServer
    
    TestFile --> ColyseusJS
    ColyseusJS --> ClientJoin
    ClientJoin --> RoomConnection
    RoomConnection --> GameServer
    
    TestFile --> Helpers
    Helpers --> MockData
    Helpers --> Cleanup
    
    style TestFile fill:#e1f5ff
    style GameServer fill:#ffe1e1
    style ColyseusJS fill:#fff4e1
```

**Diagram: Testing Framework Integration with Colyseus Components**

### Testing Example Structure

**Basic Test Setup:**
```typescript
import assert from "assert";
import { listen } from "@colyseus/tools";
import { Client } from "colyseus.js";
import { get, post } from "httpie";

describe("MyRoom Tests", () => {
  let server;
  let client: Client;

  beforeEach(async () => {
    // Start test server
    server = await listen({
      initializeGameServer: (gameServer) => {
        gameServer.define("my_room", MyRoom);
      }
    }, 8888);

    // Initialize client
    client = new Client("ws://localhost:8888");
  });

  afterEach(async () => {
    await client.close();
    await server.gracefullyShutdown();
  });

  it("should join room successfully", async () => {
    const room = await client.joinOrCreate("my_room");
    assert.ok(room.sessionId);
  });

  it("should handle messages", async () => {
    const room = await client.joinOrCreate("my_room");
    
    return new Promise((resolve) => {
      room.onMessage("welcome", (message) => {
        assert.equal(message.text, "Hello!");
        resolve();
      });
    });
  });
});
```

### HTTP Test Utilities

The package leverages `httpie` for HTTP testing:

```typescript
import { get, post } from "httpie";

// Test matchmaking endpoint
const response = await post("http://localhost:8888/matchmake/joinOrCreate/my_room", {
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ name: "Player1" })
});

assert.equal(response.statusCode, 200);
assert.ok(response.data.roomId);
```

**Test Configuration:**
The package uses Mocha with tsx for TypeScript execution:
```json
{
  "scripts": {
    "test": "TS_NODE_PROJECT=../../tsconfig/tsconfig.test.json mocha --require tsx test/**Test.ts --exit --timeout 15000"
  }
}
```

Sources: [packages/testing/package.json:16-18](), [packages/testing/package.json:35-36]()

---

## Package Dependencies and Interoperability

### Dependency Matrix

| Package | Depends On | Used By |
|---------|-----------|---------|
| `@colyseus/tools` | `@colyseus/core`, `@colyseus/ws-transport` | Application entry point |
| `@colyseus/auth` | `@colyseus/core`, `express` | Application middleware |
| `@colyseus/loadtest` | `colyseus.js`, `ws` | Development/staging testing |
| `@colyseus/testing` | `@colyseus/tools`, `@colyseus/core`, `colyseus.js` | Test suites |

### Integration Points

**@colyseus/tools ↔ @colyseus/core:**
- Initializes `Server` instance via constructor
- Configures `Transport`, `Presence`, `Driver`
- Invokes `matchMaker.onReady` promise

**@colyseus/auth ↔ @colyseus/core:**
- Uses `matchMaker.presence` for token invalidation
- Integrates with `Room.onAuth()` via `AuthContext`
- Provides JWT middleware for Express routes

**@colyseus/testing ↔ @colyseus/tools:**
- Uses `listen()` for test server initialization
- Leverages `LocalPresence` and `LocalDriver` for single-process testing

**@colyseus/loadtest ↔ colyseus.js:**
- Creates multiple `Client` instances
- Establishes WebSocket connections via `ws` library
- Monitors message throughput and connection stability

Sources: [packages/tools/package.json:64-66](), [packages/auth/package.json:55-58](), [packages/testing/package.json:44-48]()

---

## Best Practices

### Development Workflow

1. **Use @colyseus/tools for initialization:**
   ```typescript
   import config from "@colyseus/tools";
   import { listen } from "@colyseus/tools";
   
   export default config({
     initializeGameServer: (gameServer) => {
       gameServer.define("game", GameRoom);
     }
   });
   ```

2. **Implement authentication with @colyseus/auth:**
   ```typescript
   import { auth } from "@colyseus/auth";
   
   app.use(auth.prefix, auth.routes({
     onFindUserByEmail: async (email) => db.users.findOne({ email }),
     onRegisterWithEmailAndPassword: async (email, password) => {
       return db.users.create({ email, password });
     }
   }));
   ```

3. **Test with @colyseus/testing:**
   ```typescript
   import { listen } from "@colyseus/tools";
   
   beforeEach(async () => {
     server = await listen({ /* config */ }, TEST_PORT);
   });
   ```

4. **Load test with @colyseus/loadtest:**
   ```bash
   colyseus-loadtest load-test.ts --numClients 1000
   ```

### Production Deployment

1. **Configure system limits:**
   ```bash
   sudo colyseus-system-boot
   ```

2. **Deploy with PM2:**
   ```bash
   pm2 start ecosystem.config.js
   colyseus-post-deploy
   ```

3. **Monitor metrics:**
   ```bash
   # Add to crontab
   */5 * * * * colyseus-report-stats
   ```

### Security Considerations

**JWT Secret Management:**
```bash
# Set in .env file
JWT_SECRET=<strong_random_secret>
AUTH_SALT=<random_salt>
```

**OAuth Callback URLs:**
- Always validate `origin` in production
- Use HTTPS for OAuth redirects
- Configure CORS appropriately

**Rate Limiting:**
Implement rate limiting on authentication endpoints:
```typescript
import rateLimit from 'express-rate-limit';

const authLimiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes
  max: 5 // 5 requests per window
});

app.use('/auth/login', authLimiter);
app.use('/auth/register', authLimiter);
```

Sources: [packages/tools/src/index.ts:1-235](), [packages/auth/src/auth.ts:1-420]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/test/Integration.test.ts
- bundles/colyseus/test/Room.test.ts
- bundles/colyseus/test/RoomIntegration.test.ts
- bundles/colyseus/test/Server.test.ts
- bundles/colyseus/test/Stats.test.ts
- bundles/colyseus/test/sdk/HTTP.test.ts
- packages/core/src/Protocol.ts
- packages/sdk/src/Client.ts
- packages/sdk/src/HTTP.ts
- packages/sdk/src/core/utils.ts
- packages/sdk/src/errors/Errors.ts
- packages/sdk/src/index.ts
- packages/sdk/test/client.test.ts
- packages/sdk/test/http.test.ts
- packages/sdk/test/util.ts

</details>



This page documents the error handling mechanisms in Colyseus, explaining how exceptions are caught, processed, and reported in various parts of the system. Error handling in Colyseus is designed to prevent crashes and provide developers with detailed information about what went wrong.

## Overview

Colyseus provides a comprehensive error handling system that catches exceptions in all Room lifecycle methods and provides structured information about these errors. This allows developers to handle errors gracefully without having to wrap every callback in try/catch blocks.

```mermaid
flowchart TD
    subgraph "Room Lifecycle Methods"
        onCreate["onCreate()"]
        onAuth["onAuth()"]
        onJoin["onJoin()"]
        onLeave["onLeave()"]
        onDispose["onDispose()"]
        onMessage["onMessage()"]
        timedEvents["Timed Events (setTimeout, setInterval)"]
        simulationInterval["Simulation Interval"]
    end

    subgraph "Error Handling System"
        wrapTryCatch["wrapTryCatch()"]
        exceptionTypes["Specialized Exception Types"]
        onUncaughtException["onUncaughtException()"]
    end

    onCreate -->|"Errors"| wrapTryCatch
    onAuth -->|"Errors"| wrapTryCatch
    onJoin -->|"Errors"| wrapTryCatch
    onLeave -->|"Errors"| wrapTryCatch
    onDispose -->|"Errors"| wrapTryCatch
    onMessage -->|"Errors"| wrapTryCatch
    timedEvents -->|"Errors"| wrapTryCatch
    simulationInterval -->|"Errors"| wrapTryCatch

    wrapTryCatch -->|"Creates"| exceptionTypes
    exceptionTypes -->|"Passed to"| onUncaughtException
```

Sources: [packages/core/src/utils/Utils.ts:125-148](), [packages/core/src/errors/RoomExceptions.ts:1-106](), [bundles/colyseus/test/ExceptionHandling.test.ts:1-473]()

## Exception Types

Colyseus defines specialized exception types for different parts of the Room lifecycle. Each exception type contains relevant context data to help diagnose the issue.

```mermaid
classDiagram
    class RoomException {
        <<interface>>
    }
    
    class OnCreateException {
        +Error cause
        +string message
        +object options
    }
    
    class OnAuthException {
        +Error cause
        +string message
        +Client client
        +object options
    }
    
    class OnJoinException {
        +Error cause
        +string message
        +Client client
        +object options
        +object auth
    }
    
    class OnLeaveException {
        +Error cause
        +string message
        +Client client
        +boolean consented
    }
    
    class OnDisposeException {
        +Error cause
        +string message
    }
    
    class OnMessageException {
        +Error cause
        +string message
        +Client client
        +any payload
        +string type
    }
    
    class SimulationIntervalException {
        +Error cause
        +string message
    }
    
    class TimedEventException {
        +Error cause
        +string message
        +any[] args
    }
    
    RoomException <|-- OnCreateException
    RoomException <|-- OnAuthException
    RoomException <|-- OnJoinException
    RoomException <|-- OnLeaveException
    RoomException <|-- OnDisposeException
    RoomException <|-- OnMessageException
    RoomException <|-- SimulationIntervalException
    RoomException <|-- TimedEventException
```

Sources: [packages/core/src/errors/RoomExceptions.ts:1-106]()

### Detail of Exception Types

| Exception Type | Purpose | Contextual Information |
|----------------|---------|------------------------|
| `OnCreateException` | Errors during room creation | Creation options |
| `OnAuthException` | Errors during client authentication | Client reference, auth options |
| `OnJoinException` | Errors during client joining | Client reference, join options, auth data |
| `OnLeaveException` | Errors during client leaving | Client reference, consented flag |
| `OnDisposeException` | Errors during room disposal | None |
| `OnMessageException` | Errors in message handlers | Client reference, message type, message payload |
| `SimulationIntervalException` | Errors in simulation loop | None |
| `TimedEventException` | Errors in timed events | Original function arguments |

Sources: [packages/core/src/errors/RoomExceptions.ts:1-106]()

## Error Handling Mechanism

Colyseus uses a `wrapTryCatch` utility function to wrap all Room lifecycle methods and catch any errors that occur. This function handles both synchronous and asynchronous errors.

```mermaid
sequenceDiagram
    participant Room as Room Instance
    participant wrapTryCatch as wrapTryCatch Function
    participant Exception as Exception Classes
    participant Handler as onUncaughtException
    
    Note over Room,Handler: Synchronous error flow
    Room->>wrapTryCatch: Call lifecycle method
    activate wrapTryCatch
    wrapTryCatch->>wrapTryCatch: try { method() }
    wrapTryCatch-->>Exception: Create specialized exception
    wrapTryCatch->>Handler: Call onUncaughtException
    deactivate wrapTryCatch
    
    Note over Room,Handler: Asynchronous error flow
    Room->>wrapTryCatch: Call async lifecycle method
    activate wrapTryCatch
    wrapTryCatch->>wrapTryCatch: Promise from method()
    wrapTryCatch->>wrapTryCatch: .catch()
    wrapTryCatch-->>Exception: Create specialized exception
    wrapTryCatch->>Handler: Call onUncaughtException
    deactivate wrapTryCatch
```

Sources: [packages/core/src/utils/Utils.ts:125-148]()

### The `wrapTryCatch` Function

The `wrapTryCatch` function is the core of the error handling system. It:

1. Wraps a method in a try/catch block
2. Detects if the method returns a Promise (for async methods)
3. Catches any errors (sync or async)
4. Creates a specialized exception with context data
5. Calls a provided error handler
6. Optionally rethrows the error

The function signature is:

```typescript
function wrapTryCatch(
  method: Function,
  onError: (error: RoomException, methodName: string) => void,
  exceptionClass: Type<RoomException>,
  methodName: string,
  rethrow: boolean = false,
  ...additionalErrorArgs: any[]
)
```

Sources: [packages/core/src/utils/Utils.ts:125-148]()

## Room Lifecycle Error Handling

Errors are caught in all phases of the Room lifecycle:

### Room Creation and Setup

* `onCreate`: Errors during room initialization
* `onAuth`: Errors during client authentication
* `onJoin`: Errors when a client joins the room

### During Room Operation

* `onMessage`: Errors in message handlers
* Timed events: Errors in `setTimeout` and `setInterval` callbacks
* Simulation interval: Errors in the simulation loop

### Room Shutdown

* `onLeave`: Errors when a client leaves the room
* `onDispose`: Errors when a room is being disposed

Sources: [bundles/colyseus/test/ExceptionHandling.test.ts:29-278]()

## Custom Error Handling

Rooms can implement the `onUncaughtException` method to customize error handling. This method receives the specialized exception object and the name of the method where the error occurred.

```typescript
onUncaughtException(error: RoomException, methodName: string): void {
  // Custom error handling code here
  console.error(`Error in ${methodName}:`, error.message);
  
  // You might want to:
  // - Log the error to a monitoring service
  // - Notify clients about the error
  // - Take corrective actions based on the error type
}
```

Sources: [bundles/colyseus/test/ExceptionHandling.test.ts:36-39]()

## Error Handling in Asynchronous Methods

Colyseus handles errors in both synchronous and asynchronous methods. For asynchronous methods (those that return Promises), errors are caught from the Promise's reject path.

```mermaid
flowchart TB
    subgraph "Async Method Execution"
        async["Async Method"]
        promise["Promise"]
        resolved["Resolved Value"]
        rejected["Rejected/Error"]
    end
    
    subgraph "Error Handling"
        catch["wrapTryCatch .catch()"]
        exception["Create Exception"]
        handler["Call onUncaughtException"]
    end
    
    async -->|"returns"| promise
    promise -->|"success"| resolved
    promise -->|"error"| rejected
    rejected -->|"triggers"| catch
    catch --> exception
    exception --> handler
```

Sources: [packages/core/src/utils/Utils.ts:136-142](), [bundles/colyseus/test/ExceptionHandling.test.ts:157-182]()

## Error Handling in Timed Events

Errors in timed events (`setTimeout` and `setInterval` callbacks) are also caught and wrapped in a `TimedEventException`. The exception includes the original arguments passed to the timed event function.

Sources: [bundles/colyseus/test/ExceptionHandling.test.ts:280-388]()

## Graceful Shutdown and Error Handling

During graceful shutdown, Colyseus ensures that errors in `onLeave` and `onDispose` methods are properly caught and don't interfere with the shutdown process. This ensures that all cleanup operations can complete even if some encounter errors.

Sources: [bundles/colyseus/test/GracefulShutdown.test.ts:1-114]()

## Best Practices

1. **Implement `onUncaughtException`**: Always implement this method in your rooms to handle errors appropriately.

2. **Use Specific Error Types**: When throwing errors, use descriptive error types to make debugging easier.

3. **Provide Error Context**: Include relevant context information when throwing errors.

4. **Handle Async Errors**: Remember that asynchronous errors in Promises need proper error handling.

5. **Graceful Degradation**: Design your rooms to continue functioning even if some operations fail.

6. **Log All Errors**: Ensure errors are logged for monitoring and debugging purposes.

7. **Notify Clients When Appropriate**: Consider notifying clients of errors that impact their experience.

Sources: [bundles/colyseus/test/ExceptionHandling.test.ts:1-473]()

## Global Error Handling

Besides the Room-specific error handling, Colyseus also provides a global error handling mechanism through the `registerGracefulShutdown` utility. This handles uncaught exceptions at the process level and ensures a clean shutdown.

```typescript
registerGracefulShutdown(callback: (err?: Error) => void)
```

This function:
1. Registers a handler for uncaught exceptions
2. Registers handlers for process signals (SIGINT, SIGTERM, SIGUSR2)
3. Calls the provided callback when these events occur

Sources: [packages/core/src/utils/Utils.ts:26-37]()

## Error Retry Mechanism

Colyseus provides a `retry` utility function that allows operations to be retried a specified number of times if they fail with certain types of errors.

```typescript
retry<T>(
  cb: Function,
  maxRetries: number = 3,
  errorWhiteList: any[] = [],
  retries: number = 0
): Promise<T>
```

This is useful for operations that might fail temporarily due to network issues or other transient errors.

Sources: [packages/core/src/utils/Utils.ts:39-64]()

---

# Page: Room Exceptions

# Room Exceptions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/test/Integration.test.ts
- bundles/colyseus/test/Room.test.ts
- bundles/colyseus/test/RoomIntegration.test.ts
- bundles/colyseus/test/Server.test.ts
- bundles/colyseus/test/Stats.test.ts
- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Protocol.ts
- packages/core/src/Room.ts
- packages/core/src/utils/Utils.ts

</details>



This document details the exception types available in Colyseus for handling errors during room lifecycle operations. It covers the `RoomException` family of exceptions, the `onUncaughtException` handler for custom error handling, and how errors propagate through the room lifecycle.

For information about room lifecycle hooks themselves, see [Room Lifecycle](#3.1). For client-side error handling and the `client.error()` method, see [Client Error Handling](#11.2).

## Overview

Colyseus provides specialized exception classes for each major room lifecycle method. These exceptions allow the framework to distinguish between expected operational errors (e.g., authentication failures) and unexpected runtime errors, enabling appropriate error handling and client notification.

## RoomException Types

The framework exports the following exception types from [packages/core/src/errors/RoomExceptions.js]():

| Exception Type | Associated Lifecycle Method | Thrown When |
|----------------|----------------------------|-------------|
| `OnCreateException` | `onCreate()` | Room initialization fails |
| `OnAuthException` | `onAuth()` | Client authentication fails |
| `OnJoinException` | `onJoin()` | Client join logic fails |
| `OnLeaveException` | `onLeave()` | Client leave logic fails |
| `OnDisposeException` | `onDispose()` | Room disposal fails |
| `OnMessageException` | `onMessage()` | Message handler fails |
| `SimulationIntervalException` | `setSimulationInterval()` callback | Simulation step fails |
| `TimedEventException` | Timed event callbacks | Scheduled event fails |

All exception types implement the `RoomException` interface and are exported from [packages/core/src/index.ts:11-20]().

**Sources:** [packages/core/src/index.ts:10-20]()

### Exception Structure and Lifecycle Mapping

```mermaid
graph TB
    subgraph "Room Lifecycle Methods"
        OnCreate["onCreate(options)"]
        OnAuth["onAuth(client, options, authContext)"]
        OnJoin["onJoin(client, options, auth)"]
        OnMessage["onMessage(client, type, message)"]
        OnLeave["onLeave(client, consented)"]
        OnDispose["onDispose()"]
        SimulationInterval["setSimulationInterval callback"]
        TimedEvents["Clock.setTimeout/setInterval callbacks"]
    end
    
    subgraph "Exception Types"
        OnCreateEx["OnCreateException"]
        OnAuthEx["OnAuthException"]
        OnJoinEx["OnJoinException"]
        OnMessageEx["OnMessageException"]
        OnLeaveEx["OnLeaveException"]
        OnDisposeEx["OnDisposeException"]
        SimIntervalEx["SimulationIntervalException"]
        TimedEventEx["TimedEventException"]
    end
    
    subgraph "Error Handler"
        UncaughtHandler["room.onUncaughtException(error, methodName)"]
    end
    
    OnCreate -->|"throws"| OnCreateEx
    OnAuth -->|"throws"| OnAuthEx
    OnJoin -->|"throws"| OnJoinEx
    OnMessage -->|"throws"| OnMessageEx
    OnLeave -->|"throws"| OnLeaveEx
    OnDispose -->|"throws"| OnDisposeEx
    SimulationInterval -->|"throws"| SimIntervalEx
    TimedEvents -->|"throws"| TimedEventEx
    
    OnCreateEx --> UncaughtHandler
    OnAuthEx --> UncaughtHandler
    OnJoinEx --> UncaughtHandler
    OnMessageEx --> UncaughtHandler
    OnLeaveEx --> UncaughtHandler
    OnDisposeEx --> UncaughtHandler
    SimIntervalEx --> UncaughtHandler
    TimedEventEx --> UncaughtHandler
```

**Sources:** [packages/core/src/index.ts:10-20]()

## Exception Handling in Room Lifecycle

When an exception occurs during a room lifecycle method, Colyseus wraps it in the appropriate `RoomException` type and invokes the room's `onUncaughtException` handler. The framework provides default handling behavior for each lifecycle phase:

### onCreate Exception Handling

When `onCreate()` throws an exception:
1. The exception is wrapped in `OnCreateException`
2. `onUncaughtException()` is called
3. The room creation fails
4. The client receives an error response during matchmaking
5. The room instance is not registered with the `MatchMaker`

### onAuth Exception Handling

When `onAuth()` throws an exception:
1. The exception is wrapped in `OnAuthException`
2. `onUncaughtException()` is called
3. The client connection is rejected before `onJoin()` is called
4. The client receives a 401 (unauthorized) error code
5. The seat reservation is released

For static `onAuth()` (pre-connection authentication during matchmaking):
- Exceptions prevent the seat reservation from being created
- The client receives an error during the HTTP matchmaking request

**Sources:** [packages/core/src/index.ts:10-20]()

### onJoin Exception Handling

When `onJoin()` throws an exception:
1. The exception is wrapped in `OnJoinException`
2. `onUncaughtException()` is called
3. The client connection is closed
4. The client is removed from `room.clients`
5. `onLeave()` is **not** called for this client

### onMessage Exception Handling

When an `onMessage()` handler throws an exception:
1. The exception is wrapped in `OnMessageException`
2. `onUncaughtException()` is called
3. The client connection remains active (error does not disconnect client)
4. Subsequent messages continue to be processed normally

### onLeave Exception Handling

When `onLeave()` throws an exception:
1. The exception is wrapped in `OnLeaveException`
2. `onUncaughtException()` is called
3. The client is still removed from the room
4. The disconnection process completes normally

### onDispose Exception Handling

When `onDispose()` throws an exception:
1. The exception is wrapped in `OnDisposeException`
2. `onUncaughtException()` is called
3. The room disposal continues
4. Room metadata is still removed from the `Driver`
5. The room is unregistered from `Presence`

**Sources:** [packages/core/src/index.ts:10-20]()

## Exception Flow Sequence

```mermaid
sequenceDiagram
    participant LC as "Lifecycle Method"
    participant RF as "Room Framework"
    participant EH as "onUncaughtException"
    participant Client
    participant MM as "MatchMaker"
    
    Note over LC,MM: Normal Exception Flow
    LC->>LC: Execute lifecycle logic
    LC->>LC: Error occurs
    LC->>RF: throw Error
    RF->>RF: Wrap in RoomException
    RF->>EH: onUncaughtException(error, methodName)
    
    alt Critical Lifecycle Method (onCreate, onAuth, onJoin)
        EH->>Client: Send error to client
        EH->>Client: Close connection
        EH->>MM: Clean up room/seat reservation
    else Non-Critical Method (onMessage)
        EH->>RF: Log error
        Note over Client: Connection remains active
    else Disposal Method (onLeave, onDispose)
        EH->>RF: Log error
        RF->>RF: Continue cleanup process
    end
```

**Sources:** [packages/core/src/index.ts:10-20]()

## The onUncaughtException Handler

Rooms can implement the `onUncaughtException` method to customize error handling behavior. This method is called whenever an exception occurs within the room's lifecycle methods or timed callbacks.

### Method Signature

```typescript
onUncaughtException(error: Error, methodName: string): void
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `error` | `Error` | The wrapped exception (e.g., `OnCreateException`, `OnJoinException`) |
| `methodName` | `string` | Name of the lifecycle method where the error occurred |

### Default Behavior

If `onUncaughtException` is not implemented, the framework:
1. Logs the error using the `debugError` utility
2. Applies lifecycle-specific handling (connection closure, cleanup, etc.)
3. Reports the error to monitoring systems (if configured)

### Custom Implementation Example

```typescript
class GameRoom extends Room {
  onUncaughtException(error: Error, methodName: string) {
    // Log to external monitoring service
    errorLogger.log({
      room: this.roomId,
      method: methodName,
      error: error.message,
      stack: error.stack,
      timestamp: Date.now()
    });
    
    // Different handling based on lifecycle method
    if (methodName === 'onJoin') {
      // Notify other clients that a player failed to join
      this.broadcast('player-join-failed', { reason: error.message });
    }
    
    // Always call debugError for local logging
    debugError(error);
  }
}
```

**Sources:** [packages/core/src/index.ts:51-60]()

## SimulationIntervalException and TimedEventException

These exceptions handle errors occurring in asynchronous callbacks rather than direct lifecycle methods.

### SimulationIntervalException

Thrown when an error occurs within a `setSimulationInterval()` callback:

```typescript
class GameRoom extends Room {
  onCreate(options: any) {
    this.setSimulationInterval((deltaTime) => {
      // If this throws, it's wrapped in SimulationIntervalException
      this.updateGameLogic(deltaTime);
    });
  }
  
  onUncaughtException(error: Error, methodName: string) {
    if (methodName === 'setSimulationInterval') {
      // Handle simulation errors
      // The interval continues to run unless explicitly cleared
    }
  }
}
```

### TimedEventException

Thrown when an error occurs in `Clock.setTimeout()` or `Clock.setInterval()` callbacks:

```typescript
class GameRoom extends Room {
  onCreate(options: any) {
    this.clock.setTimeout(() => {
      // If this throws, it's wrapped in TimedEventException
      this.startRound();
    }, 5000);
  }
  
  onUncaughtException(error: Error, methodName: string) {
    if (methodName.startsWith('clock.')) {
      // Handle timer errors
      // The specific timer is cleared automatically
    }
  }
}
```

**Sources:** [packages/core/src/index.ts:10-20]()

## Error Propagation to Clients

The framework provides the `client.error()` method to send error codes and messages to specific clients. This is defined in [packages/core/src/Transport.ts:129]().

### Client Error Method

```typescript
client.error(code: number, message?: string): void
```

The `error()` method:
1. Sends an error message to the client
2. Does not automatically disconnect the client
3. Triggers the `onError` callback on the client-side SDK

For more information on error codes and client-side error handling, see [Client Error Handling](#11.2).

### Integration with Room Exceptions

```typescript
class GameRoom extends Room {
  async onAuth(client: Client, options: any, authContext: AuthContext) {
    const user = await this.validateUser(authContext.token);
    
    if (!user) {
      // This will be wrapped in OnAuthException
      // Framework automatically closes connection with 401
      throw new Error('Invalid authentication token');
    }
    
    return user;
  }
  
  onJoin(client: Client, options: any, auth: any) {
    if (this.clients.length >= this.maxClients) {
      // This will be wrapped in OnJoinException
      // Framework automatically closes connection
      throw new Error('Room is full');
    }
    
    // Successfully joined
  }
  
  onMessage(client: Client, type: string, message: any) {
    try {
      this.handleMessage(type, message);
    } catch (error) {
      // Send error without disconnecting
      client.error(4000, error.message);
      
      // Don't re-throw - prevents OnMessageException
    }
  }
}
```

**Sources:** [packages/core/src/Transport.ts:124-129]()

## Exception Handling Best Practices

### Critical vs Non-Critical Exceptions

```mermaid
graph TB
    subgraph "Critical Exceptions - Disconnect Client"
        CE1["OnCreateException"]
        CE2["OnAuthException"]
        CE3["OnJoinException"]
    end
    
    subgraph "Non-Critical Exceptions - Client Stays Connected"
        NCE1["OnMessageException"]
        NCE2["SimulationIntervalException"]
        NCE3["TimedEventException"]
    end
    
    subgraph "Cleanup Exceptions - Continue Disposal"
        CLE1["OnLeaveException"]
        CLE2["OnDisposeException"]
    end
    
    Critical["Critical Lifecycle Phase"] --> CE1
    Critical --> CE2
    Critical --> CE3
    
    Runtime["Runtime Operation"] --> NCE1
    Runtime --> NCE2
    Runtime --> NCE3
    
    Cleanup["Cleanup Phase"] --> CLE1
    Cleanup --> CLE2
```

### Recommended Patterns

| Scenario | Pattern | Rationale |
|----------|---------|-----------|
| Authentication failures | Throw in `onAuth()` | Automatically handled with proper error code |
| Room capacity checks | Throw in `onJoin()` | Prevents client from joining |
| Invalid message data | Use `client.error()` in `onMessage()` | Keep client connected for retry |
| Temporary errors | Use `client.error()` | Allow recovery without reconnection |
| Resource initialization | Throw in `onCreate()` | Prevent invalid room state |
| Cleanup failures | Log in `onUncaughtException()` | Cleanup must complete |

**Sources:** [packages/core/src/index.ts:10-20](), [packages/core/src/Transport.ts:124-129]()

## Debugging Room Exceptions

The framework provides debug utilities that can be enabled to trace exception handling:

- `debugError`: Logs all exceptions with stack traces
- `debugAndPrintError`: Enhanced error logging with context

These are exported from [packages/core/src/index.ts:51-60]() and can be enabled using the `DEBUG` environment variable:

```bash
DEBUG=colyseus:error npm start
```

For detailed information on debugging tools, see [Debugging Tools](#9.4).

**Sources:** [packages/core/src/index.ts:51-60]()

## Summary Table

| Exception Type | Lifecycle Method | Client Impact | Room Impact |
|----------------|------------------|---------------|-------------|
| `OnCreateException` | `onCreate()` | Receives error during matchmaking | Room creation fails, not registered |
| `OnAuthException` | `onAuth()` | Connection closed with 401 | Seat reservation released |
| `OnJoinException` | `onJoin()` | Connection closed | Client removed, `onLeave()` not called |
| `OnMessageException` | `onMessage()` | Stays connected | No impact, message processing continues |
| `OnLeaveException` | `onLeave()` | Already disconnected | Client removed, room cleanup continues |
| `OnDisposeException` | `onDispose()` | N/A (room disposing) | Disposal completes, metadata cleaned up |
| `SimulationIntervalException` | Simulation callback | No immediate impact | Interval continues unless cleared |
| `TimedEventException` | Clock callback | No immediate impact | Specific timer is cleared |

**Sources:** [packages/core/src/index.ts:10-20]()

---

# Page: Client Error Handling

# Client Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG_0.17.md
- bundles/colyseus/test/RoomReconnection.test.ts
- bundles/colyseus/test/sdk/HTTP.test.ts
- packages/core/src/utils/DevMode.ts
- packages/sdk/src/Client.ts
- packages/sdk/src/HTTP.ts
- packages/sdk/src/Room.ts
- packages/sdk/src/core/utils.ts
- packages/sdk/src/errors/Errors.ts
- packages/sdk/src/index.ts
- packages/sdk/test/client.test.ts
- packages/sdk/test/http.test.ts
- packages/sdk/test/util.ts
- packages/shared-types/src/Protocol.ts
- packages/transport/bun-websockets/tsconfig.json

</details>



## Purpose and Scope

This page explains how the Colyseus server sends error notifications to connected clients using the `client.error()` method and the `ErrorCode` enum. Client error handling allows rooms to notify clients of exceptional conditions without disconnecting them. This mechanism is distinct from exceptions thrown during room lifecycle hooks, which are covered in [Room Exceptions](#11.1).

**Key Topics:**
- The `client.error()` method for sending error notifications to specific clients
- The `ErrorCode` enum for standardized error codes
- Error propagation from server to client
- When to use `client.error()` versus `client.leave()`

---

## Overview

Client error handling in Colyseus provides a mechanism for notifying individual clients of errors without terminating their connection. This is implemented through the `Client` interface's `error()` method, which sends error notifications that trigger the client-side `onError` callback.

**Key Characteristics:**
- **Non-terminal**: Errors do not automatically disconnect the client
- **Client-specific**: Errors are sent to individual clients, not broadcast
- **Standardized codes**: The `ErrorCode` enum provides consistent error identification
- **Optional messages**: Error codes can be accompanied by descriptive messages

Sources: [packages/core/src/Transport.ts:124-129]()

---

## The Client.error() Method

The `error()` method is part of the `Client` interface and allows rooms to send error notifications to specific connected clients.

### Method Signature

```typescript
error(code: number, message?: string): void;
```

**Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `code` | `number` | Yes | Numeric error code (typically from `ErrorCode` enum) |
| `message` | `string` | No | Optional human-readable error description |

### Behavior

When `client.error()` is called:

1. The server constructs an error message packet using the Protocol layer
2. The error is sent to the specific client's WebSocket connection
3. The client-side SDK triggers its `onError` callback with the code and message
4. The connection remains open unless the client or server explicitly closes it

Sources: [packages/core/src/Transport.ts:124-129]()

---

## Error Propagation Flow

The following diagram illustrates how errors flow from server-side room logic to the client-side SDK:

```mermaid
sequenceDiagram
    participant Room as "Room Instance"
    participant Client as "Client (server-side)"
    participant Protocol as "Protocol Layer"
    participant Transport as "Transport"
    participant WS as "WebSocket"
    participant ClientSDK as "Client SDK"
    participant App as "Client Application"

    Note over Room,App: Error Notification Flow
    
    Room->>Client: client.error(code, message)
    Client->>Protocol: Encode error message
    Protocol->>Protocol: Create error packet
    Protocol->>Transport: Send error packet
    Transport->>WS: Transmit over network
    WS->>ClientSDK: Receive error packet
    ClientSDK->>ClientSDK: Parse error code & message
    ClientSDK->>App: Trigger onError(code, message)
    
    Note over ClientSDK,App: Connection remains open
```

**Error Propagation Flow**

Sources: [packages/core/src/Transport.ts:124-129](), [packages/core/src/index.ts:6]()

---

## ErrorCode Enum

The `ErrorCode` enum, exported from `@colyseus/core`, provides standardized error codes used throughout the framework. While the complete enum definition is in the Protocol module, it is used as the standard vocabulary for error communication.

### Common Error Codes

The framework uses various error codes for different scenarios:

| Category | Usage | Examples |
|----------|-------|----------|
| **Matchmaking Errors** | Room discovery and joining failures | Room not found, room full, invalid options |
| **Authentication Errors** | Authentication and authorization failures | Invalid token, unauthorized access |
| **Application Errors** | Custom game logic errors | Invalid move, insufficient resources, state violation |

### Usage Pattern

```typescript
// Example: Using ErrorCode for standardized errors
import { ErrorCode } from '@colyseus/core';

// In Room class
onMessage(client, type, message) {
  if (!this.validateMove(message)) {
    client.error(ErrorCode.INVALID_MOVE, "Invalid move attempted");
    return;
  }
  // Process valid move
}
```

**Note**: The specific numeric values in `ErrorCode` are defined in [packages/core/src/Protocol.ts]() alongside other protocol constants.

Sources: [packages/core/src/index.ts:6]()

---

## Client.error() vs Client.leave()

Understanding when to use `client.error()` versus `client.leave()` is important for proper error handling:

```mermaid
graph TB
    Error["Error Condition Detected"]
    
    Error --> Question{"Should client<br/>be disconnected?"}
    
    Question -->|Yes| Leave["Use client.leave()"]
    Question -->|No| ClientError["Use client.error()"]
    
    Leave --> LeaveCode["Specify close code"]
    Leave --> LeaveData["Optional close reason"]
    Leave --> Disconnect["Client disconnected"]
    Disconnect --> OnLeave["Room.onLeave() called"]
    
    ClientError --> ErrorCode["Specify error code"]
    ClientError --> ErrorMessage["Optional error message"]
    ClientError --> Connected["Client remains connected"]
    Connected --> Recovery["Client can recover/retry"]
    
    style Leave fill:#ffcccc
    style ClientError fill:#ccffcc
```

**Choosing Between error() and leave()**

### When to Use client.error()

- **Recoverable errors**: Client can correct the issue and retry
- **Validation failures**: Invalid input that doesn't warrant disconnection
- **Rate limiting**: Client exceeded limits but can continue after cooldown
- **State mismatches**: Client attempted invalid operation but can resynchronize
- **Warnings**: Non-critical issues that client should be aware of

**Example Use Cases:**
```typescript
// Validation error - client can retry with valid data
client.error(ErrorCode.INVALID_INPUT, "Player name must be 3-20 characters");

// Rate limiting - client should wait before retrying
client.error(ErrorCode.RATE_LIMIT_EXCEEDED, "Too many requests, try again in 5s");

// Invalid game action - client can attempt different action
client.error(ErrorCode.INVALID_MOVE, "Cannot move that piece");
```

### When to Use client.leave()

- **Authentication failures**: Client failed authentication/authorization
- **Protocol violations**: Client sent malformed or unexpected messages
- **Unrecoverable errors**: Server-side state corruption involving the client
- **Intentional disconnection**: Client requested to leave
- **Timeout/Inactivity**: Client failed to respond within required timeframe

**Example Use Cases:**
```typescript
// Authentication failure - must reconnect with valid credentials
client.leave(4001, "Invalid authentication token");

// Protocol violation - client behavior is incompatible
client.leave(4002, "Unexpected message format");

// Graceful disconnect requested by client
client.leave(1000, "Client requested disconnect");
```

Sources: [packages/core/src/Transport.ts:116-121](), [packages/core/src/Transport.ts:124-129]()

---

## Common Use Cases

### Validation Errors

Send validation errors when client input fails validation but the connection should remain open:

```typescript
class GameRoom extends Room {
  onMessage(client, type, message) {
    if (type === "move") {
      // Validate move
      if (!this.isValidMove(client, message)) {
        client.error(ErrorCode.INVALID_MOVE, "That move is not allowed");
        return;
      }
      this.processMove(client, message);
    }
  }
  
  isValidMove(client, move) {
    // Validation logic
    return true;
  }
}
```

### Rate Limiting

Notify clients when they exceed rate limits:

```typescript
class GameRoom extends Room {
  private rateLimits = new Map<string, number>();
  
  onMessage(client, type, message) {
    // Check rate limit
    const lastMessageTime = this.rateLimits.get(client.sessionId) || 0;
    const now = Date.now();
    
    if (now - lastMessageTime < 100) { // 100ms minimum between messages
      client.error(ErrorCode.RATE_LIMIT_EXCEEDED, "Sending messages too quickly");
      return;
    }
    
    this.rateLimits.set(client.sessionId, now);
    // Process message
  }
}
```

### State Validation

Notify clients when their local state appears out of sync:

```typescript
class GameRoom extends Room {
  onMessage(client, type, message) {
    if (type === "action") {
      const player = this.state.players.get(client.sessionId);
      
      if (message.playerStateHash !== player.stateHash) {
        client.error(
          ErrorCode.STATE_MISMATCH,
          "Local state out of sync, full state will be sent"
        );
        // Optionally force full state resync
        return;
      }
      
      this.processAction(client, message);
    }
  }
}
```

### Permission Errors

Send errors when clients attempt unauthorized actions:

```typescript
class GameRoom extends Room {
  onMessage(client, type, message) {
    if (type === "admin_command") {
      if (!this.isAdmin(client)) {
        client.error(
          ErrorCode.UNAUTHORIZED,
          "Admin privileges required for this action"
        );
        return;
      }
      this.processAdminCommand(client, message);
    }
  }
  
  isAdmin(client): boolean {
    return client.auth?.role === 'admin';
  }
}
```

Sources: [packages/core/src/Transport.ts:124-129]()

---

## Multiple Errors and Error Queuing

The `client.error()` method can be called multiple times for the same client. Each error is sent independently and triggers a separate `onError` callback on the client side.

**Considerations:**
- **No automatic throttling**: Multiple rapid errors will all be sent
- **Client-side handling**: Client applications should handle multiple errors appropriately
- **Network efficiency**: Consider batching related errors or using custom messages for bulk feedback

**Example Pattern:**
```typescript
// Multiple validation errors
class GameRoom extends Room {
  validateAndProcessBatch(client, actions) {
    const errors = [];
    
    for (const action of actions) {
      const validation = this.validateAction(action);
      if (!validation.valid) {
        // Send individual errors
        client.error(ErrorCode.INVALID_INPUT, validation.error);
      } else {
        this.processAction(client, action);
      }
    }
  }
}
```

Sources: [packages/core/src/Transport.ts:124-129]()

---

## Integration with Room Lifecycle

Client errors can be sent during any room lifecycle phase where the client connection is active:

```mermaid
graph TB
    subgraph "Room Lifecycle"
        onCreate["onCreate()"]
        onAuth["onAuth()"]
        onJoin["onJoin()"]
        Active["Active Session"]
        onMessage["onMessage()"]
        onLeave["onLeave()"]
    end
    
    subgraph "Error Capabilities"
        NoError["❌ client.error()<br/>not available"]
        CanError["✅ client.error()<br/>available"]
    end
    
    onCreate --> NoError
    onAuth --> NoError
    onJoin --> CanError
    Active --> CanError
    onMessage --> CanError
    onLeave --> NoError
    
    CanError -.->|"Send validation errors"| Validation["Validation Errors"]
    CanError -.->|"Send warnings"| Warnings["Non-critical Warnings"]
    CanError -.->|"Send rate limits"| RateLimit["Rate Limit Notices"]
```

**Client Error Availability in Room Lifecycle**

### Lifecycle Constraints

| Lifecycle Hook | `client.error()` Available | Notes |
|----------------|---------------------------|-------|
| `onCreate()` | ❌ No | No clients connected yet |
| `onAuth()` (static) | ❌ No | Authentication occurs before connection |
| `onJoin()` | ✅ Yes | Client connection established |
| Active session | ✅ Yes | Standard use case |
| `onMessage()` | ✅ Yes | Most common location for errors |
| `onLeave()` | ⚠️ No | Client already disconnecting |

**Important**: For authentication failures in `onAuth()`, throw an exception instead of using `client.error()`. The framework will handle converting the exception to an appropriate client-side error.

Sources: [packages/core/src/Transport.ts:124-129]()

---

## Best Practices

### 1. Use Standardized Error Codes

Always use the `ErrorCode` enum or define your own consistent error code constants:

```typescript
// Good: Using standardized codes
client.error(ErrorCode.INVALID_INPUT, "Invalid player name");

// Avoid: Magic numbers
client.error(4200, "Invalid player name"); // What does 4200 mean?
```

### 2. Provide Descriptive Messages

Include helpful error messages that guide users toward resolution:

```typescript
// Good: Descriptive message
client.error(
  ErrorCode.INVALID_MOVE,
  "Cannot move piece to occupied square"
);

// Less helpful: Vague message
client.error(ErrorCode.INVALID_MOVE, "Invalid");
```

### 3. Consider Disconnection Timing

If an error indicates the client should disconnect, use `client.leave()` immediately:

```typescript
// Good: Immediate disconnection for critical errors
if (criticalSecurityViolation) {
  client.leave(4003, "Security violation detected");
  return;
}

// Avoid: Error then leave separately
client.error(ErrorCode.SECURITY_VIOLATION, "...");
client.leave(); // Unnecessary - just use leave() with appropriate code
```

### 4. Log Server-Side Errors

Always log errors server-side for debugging and monitoring:

```typescript
import { debugError } from '@colyseus/core';

onMessage(client, type, message) {
  if (!this.validate(message)) {
    debugError(`Validation failed for ${client.sessionId}: ${message}`);
    client.error(ErrorCode.INVALID_INPUT, "Validation failed");
    return;
  }
}
```

### 5. Document Custom Error Codes

If defining custom error codes, document them clearly:

```typescript
// Define custom error codes as constants with documentation
export const CustomErrorCode = {
  /** Player attempted to perform action while stunned */
  PLAYER_STUNNED: 5001,
  
  /** Insufficient in-game currency for purchase */
  INSUFFICIENT_FUNDS: 5002,
  
  /** Action not available during current game phase */
  INVALID_PHASE: 5003,
} as const;
```

### 6. Handle Transient vs Permanent Errors

Distinguish between temporary issues and permanent restrictions:

```typescript
// Temporary issue - may succeed if retried
if (serverOverloaded) {
  client.error(ErrorCode.SERVER_BUSY, "Server busy, please retry");
  return;
}

// Permanent restriction - will never succeed in current state
if (!hasRequiredLevel) {
  client.error(ErrorCode.UNAUTHORIZED, "Level 10 required for this feature");
  return;
}
```

Sources: [packages/core/src/Transport.ts:124-129](), [packages/core/src/index.ts:6]()

---

## Client-Side Error Handling

While this page focuses on server-side error mechanisms, understanding how clients receive errors helps design better error handling:

### Client SDK Integration

When the server calls `client.error()`, the client-side SDK receives the error through its `onError` callback:

```typescript
// Client-side example (not server code)
room.onError((code, message) => {
  console.error(`Server error ${code}: ${message}`);
  
  // Handle specific error codes
  switch (code) {
    case ErrorCode.INVALID_MOVE:
      // Show validation message to user
      break;
    case ErrorCode.RATE_LIMIT_EXCEEDED:
      // Disable input temporarily
      break;
    // ... handle other codes
  }
});
```

### Error vs Leave Events

Clients can distinguish between:
- **Errors**: Received via `onError`, connection remains open
- **Disconnections**: Received via `onLeave`, connection closed

This allows clients to implement appropriate recovery strategies for each scenario.

Sources: [packages/core/src/Transport.ts:124-129]()

---

## Debugging Client Errors

### Enable Error Debugging

Use the `debugError` function to log error-related activity:

```typescript
import { debugError } from '@colyseus/core';

// Errors are automatically logged when debug is enabled
// Set DEBUG=colyseus:errors environment variable
```

### Track Error Frequency

Monitor error patterns to identify issues:

```typescript
class GameRoom extends Room {
  private errorStats = new Map<number, number>();
  
  trackError(code: number) {
    this.errorStats.set(code, (this.errorStats.get(code) || 0) + 1);
  }
  
  sendError(client: Client, code: number, message: string) {
    this.trackError(code);
    debugError(`Error ${code} for ${client.sessionId}: ${message}`);
    client.error(code, message);
  }
  
  onDispose() {
    // Log error statistics on room disposal
    debugError('Error statistics:', Object.fromEntries(this.errorStats));
  }
}
```

### Connection State Verification

Always verify the client's connection state before sending errors:

```typescript
import { ClientState } from '@colyseus/core';

sendErrorSafely(client: Client, code: number, message: string) {
  // Only send errors to joined clients
  if (client.state === ClientState.JOINED) {
    client.error(code, message);
  } else {
    debugError(`Attempted to send error to client in state ${client.state}`);
  }
}
```

Sources: [packages/core/src/Transport.ts:32](), [packages/core/src/Transport.ts:124-129](), [packages/core/src/index.ts:55]()

---

## Summary

Client error handling in Colyseus provides a non-terminal mechanism for communicating errors to connected clients:

**Key Points:**
- Use `client.error(code, message)` to send error notifications without disconnecting
- The `ErrorCode` enum provides standardized error codes
- Errors trigger the client-side `onError` callback while keeping the connection open
- Use `client.leave()` for errors requiring disconnection
- Errors are most commonly sent from `onMessage()` handlers
- Always include descriptive error messages for better client-side error handling

**Related Documentation:**
- For exceptions during room lifecycle, see [Room Exceptions](#11.1)
- For client disconnection methods, see [Client Management](#3.3)
- For message validation patterns, see [Message Handling](#3.4)

Sources: [packages/core/src/Transport.ts:124-129](), [packages/core/src/index.ts:6]()

---

# Page: Utility Functions and Helpers

# Utility Functions and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Room.ts
- packages/core/src/utils/Utils.ts
- tsconfig.json
- tslint.json

</details>



This page documents the shared low-level utilities found in `@colyseus/core` that support the broader server infrastructure. These include the `Deferred` promise wrapper, the `generateId` ID generator, graceful shutdown registration, retry logic, the `wrapTryCatch` error boundary helper, and the `ClockTimer` integration exposed on each `Room` instance. For higher-level error handling patterns that build on these, see [Room Exceptions](#12.1) and [Client Error Handling](#12.2). For the `Room` clock in the context of state management, see [State Management](#3.2).

---

## Source Module

All utilities described here (except `ClockTimer`) live in a single file:

[packages/core/src/utils/Utils.ts]()

The `ClockTimer` is provided by the external `@colyseus/timer` package and is accessed through `room.clock` as described in [packages/core/src/Room.ts:177]().

---

## Utility Map

The following diagram maps the utility names as they appear in source to their roles within the system.

**Utility function origins and consumers**

```mermaid
graph TD
  Utils["packages/core/src/utils/Utils.ts"]

  Utils --> Deferred["Deferred<T>"]
  Utils --> generateId["generateId()"]
  Utils --> registerGracefulShutdown["registerGracefulShutdown()"]
  Utils --> retry["retry()"]
  Utils --> wrapTryCatch["wrapTryCatch()"]
  Utils --> merge["merge()"]
  Utils --> spliceOne["spliceOne()"]
  Utils --> dynamicImport["dynamicImport()"]
  Utils --> getBearerToken["getBearerToken()"]

  Deferred --> MatchMaker["MatchMaker.ts\nonReady: Deferred"]
  Deferred --> Room["Room.ts\n_reconnections"]

  generateId --> MatchMaker
  generateId --> Room

  retry --> MatchMaker
  wrapTryCatch --> Room

  registerGracefulShutdown --> Server["Server.ts\ngracefullyShutdown()"]

  nanoid["nanoid@^3.3.11\n(npm)"] --> generateId
  ClockTimer["@colyseus/timer\nClockTimer"] --> RoomClock["room.clock"]
```

Sources: [packages/core/src/utils/Utils.ts](), [packages/core/package.json:53-56](), [packages/core/src/Room.ts:1-17]()

---

## `Deferred<T>`

`Deferred` is a promise wrapper that exposes `resolve` and `reject` as public methods. This allows a promise to be created and fulfilled from outside its constructor — a common pattern in the matchmaker and reconnection logic.

[packages/core/src/utils/Utils.ts:99-128]()

### Interface

| Member | Type | Description |
|---|---|---|
| `promise` | `Promise<T>` | The underlying promise |
| `resolve` | `Function` | Fulfills the promise |
| `reject` | `Function` | Rejects the promise |
| `then(onFulfilled, onRejected)` | `Promise` | Forwards to `this.promise.then()` |
| `catch(func)` | `Promise` | Forwards to `this.promise.catch()` |
| `Deferred.resolve<T>(value?)` | `Deferred<T>` | Static: wraps an already-resolved value |
| `Deferred.reject(reason?)` | `Deferred` | Static: wraps an already-rejected value |

### Key usages

| Location | Variable | Purpose |
|---|---|---|
| `MatchMaker.ts` | `onReady` | Signals when the matchmaker has finished setup |
| `MatchMaker.ts` | `noActiveRooms` | Signals when all rooms have been disposed during shutdown |
| `Room.ts` | `_reconnections` | Tracks pending reconnection attempts per token |

Sources: [packages/core/src/utils/Utils.ts:99-128](), [packages/core/src/MatchMaker.ts:67](), [packages/core/src/MatchMaker.ts:669-677](), [packages/core/src/Room.ts:252-253]()

---

## `generateId()` and nanoid

```
generateId(length?: number): string
```

Wraps [`nanoid`](https://github.com/ai/nanoid) (version `^3.3.11`) to produce URL-safe unique IDs. The default length is **9 characters**.

[packages/core/src/utils/Utils.ts:29-31]()

`generateId` is called in two primary contexts:

| Caller | Purpose |
|---|---|
| `MatchMaker.ts` — `setup()` | Assigns a unique `processId` to each server process |
| `MatchMaker.ts` — `handleCreateRoom()` | Assigns `room.roomId` to each new room |
| `MatchMaker.ts` — `reserveSeatFor()` | Generates a unique `sessionId` per client seat reservation |

The alphabet and collision probability follow nanoid defaults. Length can be increased for applications requiring lower collision probability over large room counts.

Sources: [packages/core/src/utils/Utils.ts:1,29-31](), [packages/core/src/MatchMaker.ts:110,531,741](), [packages/core/package.json:56]()

---

## `registerGracefulShutdown()`

```
registerGracefulShutdown(callback: (err?: Error) => void): void
```

Registers `callback` to be called on process termination. Intercepts three signal types:

| Signal | Source |
|---|---|
| `SIGINT` | Ctrl+C in terminal |
| `SIGTERM` | System/process manager termination |
| `SIGUSR2` | nodemon reload signal |

Also attaches a handler to `process.on('uncaughtException', ...)` that logs the error and then calls `callback(err)`.

[packages/core/src/utils/Utils.ts:37-53]()

**Usage flow:**

```mermaid
sequenceDiagram
  participant Process as "Node.js process"
  participant Utils as "registerGracefulShutdown()"
  participant Server as "Server.ts\ngracefullyShutdown()"
  participant MatchMaker as "MatchMaker.ts\ngracefullyShutdown()"

  Process->>Utils: "SIGTERM / SIGINT / SIGUSR2"
  Utils->>Server: "callback()"
  Server->>MatchMaker: "matchMaker.gracefullyShutdown()"
  MatchMaker->>MatchMaker: "lockAndDisposeAll()"
  MatchMaker->>MatchMaker: "disconnectAll()"
```

Sources: [packages/core/src/utils/Utils.ts:37-53](), [packages/core/src/MatchMaker.ts:703-735]()

---

## `retry()`

```
retry<T>(cb, maxRetries?, errorWhiteList?, retries?): Promise<T>
```

Retries an async callback with exponential backoff. Only retries when the thrown error's constructor appears in `errorWhiteList`.

[packages/core/src/utils/Utils.ts:55-81]()

### Parameters

| Parameter | Default | Description |
|---|---|---|
| `cb` | — | Async function to retry |
| `maxRetries` | `3` | Maximum number of retry attempts |
| `errorWhiteList` | `[]` | Error classes that trigger a retry |
| `retries` | `0` | Internal recursion counter |

### Backoff formula

```
delay = Math.floor(Math.random() * Math.pow(2, retries) * 400) ms
```

### Usage in matchmaking

`retry` is used in `joinOrCreate` and `join` with `SeatReservationError` in the whitelist, allowing the matchmaker to recover from concurrent room-full race conditions without surfacing errors to the client.

[packages/core/src/MatchMaker.ts:179-218]()

---

## `wrapTryCatch()`

```
wrapTryCatch(
  method, onError, exceptionClass, methodName,
  rethrow?, ...additionalErrorArgs
): (...args) => any
```

Returns a new function that wraps `method` in a try/catch. If the method returns a `Promise`, the `.catch()` branch is also handled. Caught errors are wrapped in `exceptionClass` and forwarded to `onError`.

[packages/core/src/utils/Utils.ts:142-165]()

This is the mechanism behind the `onUncaughtException` room hook. When a `Room` subclass defines `onUncaughtException`, lifecycle callbacks are wrapped automatically:

**Methods wrapped when `onUncaughtException` is defined**

| Wrapped site | Exception class used |
|---|---|
| `onMessage` handler | `OnMessageException` |
| `setSimulationInterval` callback | `SimulationIntervalException` |
| `clock.setTimeout` / `clock.setInterval` | `TimedEventException` |
| `onJoin`, `onLeave`, `onCreate`, etc. | Respective exception classes |

[packages/core/src/Room.ts:644-653](), [packages/core/src/Room.ts:995-997]()

---

## `merge()` and `spliceOne()`

### `merge(a, ...objs)`

A shallow, in-place object merge. Copies own-enumerable properties from each object in `objs` onto `a`. Returns `a`.

[packages/core/src/utils/Utils.ts:130-140]()

Used in `handleCreateRoom` to combine client options with registered handler defaults before calling `onCreate`:

[packages/core/src/MatchMaker.ts:559]()

### `spliceOne(arr, index)`

A performance-optimized single-element splice. Shifts elements left manually rather than calling `Array.prototype.splice`, which has overhead for large arrays.

[packages/core/src/utils/Utils.ts:83-97]()

Returns `false` if the index is out of bounds, `true` otherwise.

---

## `dynamicImport()`

```
dynamicImport<T>(moduleName: string): Promise<T>
```

Loads a module in a way that is compatible with both CommonJS and ESM environments. In CJS contexts (`__dirname` is defined, not Bun), uses synchronous `require()`. In ESM contexts, uses async `import()`.

[packages/core/src/utils/Utils.ts:174-197]()

This is used to load optional peer dependencies (e.g., Redis clients, transport packages) at runtime without requiring them to be statically imported.

---

## `getBearerToken()`

```
getBearerToken(authHeader: string): string | undefined
```

Extracts the token from an HTTP `Authorization` header of the form `Bearer <token>`. Returns `undefined` if the header is absent or not a Bearer token.

[packages/core/src/utils/Utils.ts:33-35]()

---

## `ClockTimer` (`room.clock`)

Each `Room` instance has a `clock` property of type `ClockTimer`, provided by the `@colyseus/timer` package.

[packages/core/src/Room.ts:177]()

The clock is started in `room['__init']()`:

[packages/core/src/Room.ts:405]()

### Lifecycle

```mermaid
sequenceDiagram
  participant MatchMaker as "MatchMaker.ts\nhandleCreateRoom()"
  participant Room as "Room instance"
  participant Clock as "room.clock\n(ClockTimer)"

  MatchMaker->>Room: "__init()"
  Room->>Clock: "clock.start()"
  Room->>Room: "setSimulationInterval(cb, delay)"
  loop "Every simulation tick"
    Room->>Clock: "clock.tick()"
    Clock->>Room: "deltaTime available"
  end
  Room->>Room: "onDispose()"
  Room->>Clock: "clock.clear() (implicit)"
```

### `clock` API summary

| Method / Property | Description |
|---|---|
| `clock.start()` | Starts the internal tick tracking |
| `clock.tick()` | Advances elapsed time; called each simulation interval or patch interval |
| `clock.deltaTime` | Milliseconds since the last `tick()` call |
| `clock.elapsedTime` | Total milliseconds since `start()` |
| `clock.setTimeout(fn, delay)` | Like `setTimeout`, but tied to the room lifecycle |
| `clock.setInterval(fn, delay)` | Like `setInterval`, but tied to the room lifecycle |
| `clock.clear()` | Cancels all pending timers |

When `patchRate` is set to `null` or `0` but no simulation interval is running, the patch interval falls back to ticking the clock at 60fps to keep clock-based timers functional:

[packages/core/src/Room.ts:362-370]()

Sources: [packages/core/src/Room.ts:3,177,362-370,405,649-653](), [packages/core/package.json:53]()

---

## TypeScript Utility Types

`Utils.ts` also exports several TypeScript-only utility types used throughout the codebase:

[packages/core/src/utils/Utils.ts:6-23]()

| Type | Definition | Usage |
|---|---|---|
| `Type<T>` | `new (...args: any[]) => T` | Represents a class constructor; used for room class references |
| `MethodName<T>` | String union of all method keys of `T` | Constrains IPC method names to valid room methods |
| `ExtractMethodOrPropertyType<TClass, TKey>` | Awaited return type if method, property type if not | Used in `remoteRoomCall` return type inference |

Example usage in `remoteRoomCall`:

[packages/core/src/MatchMaker.ts:350-356]()

---

## Environment-Derived Constants

Two timeout constants in `Utils.ts` are configurable via environment variables:

[packages/core/src/utils/Utils.ts:26-27]()

| Constant | Environment Variable | Default |
|---|---|---|
| `REMOTE_ROOM_SHORT_TIMEOUT` | `COLYSEUS_PRESENCE_SHORT_TIMEOUT` | `2000` ms |
| `MAX_CONCURRENT_CREATE_ROOM_WAIT_TIME` | `COLYSEUS_MAX_CONCURRENT_CREATE_ROOM_WAIT_TIME` | `0.5` s |

`REMOTE_ROOM_SHORT_TIMEOUT` governs how long `remoteRoomCall` and seat reservation requests wait for a response from another process before timing out. `MAX_CONCURRENT_CREATE_ROOM_WAIT_TIME` controls how long a concurrent `joinOrCreate` request waits for a room being created by a sibling request.

For a full listing of all environment variables used by the system, see [Environment Configuration](#8.5).

---

## TypeScript Configuration Conventions

The repository root defines a base TypeScript configuration:

[tsconfig.json]()

| Compiler option | Value | Effect |
|---|---|---|
| `module` | `NodeNext` | Enables native ESM with Node.js resolution |
| `target` | `ESNext` | Outputs modern JS without downleveling |
| `customConditions` | `["@source"]` | Resolves `@source` package export condition for monorepo source-level imports |

The `@source` condition in `package.json` exports for `@colyseus/core` maps to the raw TypeScript source files:

[packages/core/package.json:10-16]()

This allows other packages in the workspace to depend directly on TypeScript source during development without requiring a build step, while production consumers receive the compiled `build/index.mjs` or `build/index.cjs` output.

Sources: [tsconfig.json](), [packages/core/package.json:7-16]()