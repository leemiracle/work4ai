# Page: Introduction

# Introduction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.md](HISTORY.md)
- [README.md](README.md)
- [index.d.ts](index.d.ts)
- [package.json](package.json)
- [src/options.js](src/options.js)

</details>



The `bedrock-protocol` library is a Node.js implementation of the Minecraft Bedrock Edition network protocol. This library provides client, server, and proxy functionality for communicating with Minecraft Bedrock Edition (formerly Pocket Edition) servers and clients.

## PrismarineJS Ecosystem

`bedrock-protocol` is part of the [PrismarineJS](https://github.com/PrismarineJS) project, a collection of libraries for working with Minecraft protocols and data. Key related projects include:

| Project | Purpose | Integration with bedrock-protocol |
|---------|---------|-----------------------------------|
| `minecraft-data` | Protocol definitions and game data | Source of packet schemas and version mappings at build time and runtime [package.json:27]() |
| `prismarine-auth` | Xbox Live and Microsoft authentication | Used by Client for online authentication [package.json:29]() |
| `prismarine-realms` | Minecraft Realms API | Enables Client to connect to Realms via realm ID or invite code [package.json:31]() |
| `prismarine-nbt` | NBT (Named Binary Tag) encoding | Used for chunk data and item serialization in protocol packets [package.json:30]() |
| `protodef` | Protocol definition compiler | Core serialization engine used for packet handling [package.json:32]() |

The library is optimized for rapid updates when new Minecraft Bedrock versions are released, with automated tracking via GitHub Actions workflows that monitor the iTunes API for new releases.

Sources: [README.md:1-31](), [package.json:23-34]()

## Navigation

- For installation instructions, see [Installation](#1.1)
- For basic usage examples, see [Quick Start Examples](#1.2)
- For configuration options, see [Configuration and Options](#2)
- For architecture details, see [Core Architecture](#3)
- For client-specific functionality, see [Client API](#4)
- For server-specific functionality, see [Server API](#5)
- For proxy functionality, see [Relay and Proxy](#6)

## Purpose and Capabilities

The `bedrock-protocol` library enables JavaScript applications to:

- **Connect as clients** to Minecraft Bedrock servers with full authentication and encryption support [README.md:18-21]()
- **Host servers** that accept Minecraft Bedrock client connections [README.md:22-25]()
- **Create proxy/relay systems** for packet inspection, modification, and forwarding [README.md:17]()
- **Parse and serialize** Minecraft Bedrock protocol packets as JavaScript objects [README.md:15]()
- **Handle protocol versioning** across multiple Minecraft Bedrock releases (1.16.201 through 26.10) [src/options.js:4-6]()

Key features include:

- **Authentication**: Xbox Live and Microsoft authentication via `prismarine-auth`, offline mode, and Realms support [index.d.ts:16-18, 45-46]()
- **Encryption**: ECDH key exchange with AES-256 encryption support [README.md:20]()
- **Compression**: Deflate (zlib) and Snappy compression algorithms [src/options.js:30-31]()
- **Multiple RakNet backends**: Native C++ (`raknet-native`), JavaScript (`jsp-raknet`), and Rust (`raknet-node`) implementations [src/options.js:25-26, 48-49]()
- **Protocol compilation**: Pre-compiled protocol definitions for fast packet serialization/deserialization [package.json:8]()
- **Robust testing**: Automated testing against vanilla Minecraft servers across supported versions [package.json:12]()

Sources: [README.md:12-29](), [src/options.js:4-6](), [index.d.ts:5-51]()

## Core Components

The library is structured around three primary components accessible through the main API:

### Main Entry Points

**Public API Exports from index.js**

The library exports four primary functions from `index.js`:

```mermaid
graph TB
    subgraph "Main API"
        IndexJS["index.js"]
        CreateClientFn["createClient(options)"]
        CreateServerFn["createServer(options)"]
        RelayClass["Relay"]
        PingFn["ping(options)"]
    end
    
    subgraph "Client Implementation"
        ClientJS["src/client.js"]
        ClientCls["Client extends Connection"]
    end
    
    subgraph "Server Implementation"
        ServerJS["src/server.js"]
        ServerCls["Server"]
        ServerPlayerCls["src/serverPlayer.js<br/>ServerPlayer extends Connection"]
    end
    
    subgraph "Relay Implementation"
        RelayJS["src/relay.js"]
        RelayCls["Relay extends Server"]
    end
    
    IndexJS --> CreateClientFn
    IndexJS --> CreateServerFn
    IndexJS --> RelayClass
    IndexJS --> PingFn
    
    CreateClientFn --> ClientJS
    ClientJS --> ClientCls
    
    CreateServerFn --> ServerJS
    ServerJS --> ServerCls
    ServerCls --> ServerPlayerCls
    
    RelayClass --> RelayJS
    RelayJS --> RelayCls
```

**API Function Summary**

| Function | Return Type | Purpose | Implementation |
|----------|-------------|---------|----------------|
| `createClient(options)` | `Client` | Creates a client connection to a Bedrock server | [src/client.js]() |
| `createServer(options)` | `Server` | Creates a Bedrock server that accepts client connections | [src/server.js]() |
| `Relay` | Class | Proxy/MITM server for packet inspection and modification | [src/relay.js]() |
| `ping(options)` | `Promise<ServerAdvertisement>` | Pings a server for status information | [src/server/advertisement.js]() |

All connection types (`Client`, `Player`/`ServerPlayer`) extend the base `Connection` class, which provides shared packet handling functionality like `write`, `queue`, and `sendBuffer`.

Sources: [index.d.ts:72-119](), [index.d.ts:124-169](), [index.d.ts:171-182]()

### Protocol Architecture

**Layered Protocol Stack**

The library implements a layered protocol stack that handles the complete Minecraft Bedrock communication pipeline:

```mermaid
graph TB
    subgraph "Application Layer"
        Client["Client<br/>(src/client.js)"]
        Server["Server<br/>(src/server.js)"]
        Relay["Relay<br/>(src/relay.js)"]
    end
    
    subgraph "Connection Layer"
        ConnBase["Connection<br/>(index.d.ts:72)"]
        ConnWrite["write(), queue()"]
        ConnStatus["status, ClientStatus enum"]
    end
    
    subgraph "Protocol Processing"
        Serializer["Serializer<br/>(src/transforms/serializer.js)"]
        Framer["Framer<br/>(src/transforms/framer.js)"]
    end
    
    subgraph "Transport Layer"
        RakWrapper["src/rak.js<br/>RakNetConnector"]
        RakNetNative["raknet-native"]
        JSPRakNet["jsp-raknet"]
        RakNetNode["raknet-node"]
    end
    
    Client --> ConnBase
    Server --> ConnBase
    Relay --> ConnBase
    
    ConnBase --> ConnWrite
    ConnBase --> ConnStatus
    ConnBase --> Serializer
    
    Serializer --> Framer
    
    Framer --> RakWrapper
    RakWrapper --> RakNetNative
    RakWrapper --> JSPRakNet
    RakWrapper --> RakNetNode
```

Sources: [index.d.ts:65-86](), [src/options.js:25-26](), [package.json:23-38]()

## Version Support and Protocol Compatibility

The library maintains compatibility across multiple Minecraft Bedrock versions through a configurable version system:

| Component | Value | Source |
|-----------|-------|--------|
| Minimum Version | `MIN_VERSION = '1.16.201'` | [src/options.js:4]() |
| Current Version | `CURRENT_VERSION = '26.10'` | [src/options.js:6]() |
| Supported Versions | 1.16.201 through 26.10 | [README.md:14](), [index.d.ts:6]() |
| Version-Protocol Mapping | `Versions` object | [src/options.js:8]() from `minecraft-data` |
| Default Version | `defaultOptions.version = '26.10'` | [src/options.js:16]() |

**Version Selection and Validation**

The `validateOptions()` function ensures:
- The specified version exists in the `Versions` mapping from `minecraft-data` [src/options.js:39-42]()
- The protocol version is >= `MIN_VERSION` [src/options.js:45-47]()
- Legacy options are converted (e.g., `useNativeRaknet` → `raknetBackend`) [src/options.js:48-49]()

Sources: [src/options.js:1-52](), [README.md:14](), [index.d.ts:6]()

## Configuration System

The library uses a comprehensive options system that controls protocol behavior, authentication methods, and performance characteristics.

Key configuration categories include:

| Configuration Category | Options | Default Values |
|----------------------|---------|----------------|
| **Protocol versioning** | `version`, `protocolVersion` | `'26.10'`, auto-mapped |
| **Authentication** | `offline`, `autoInitPlayer` | `false`, `true` |
| **Network backend** | `raknetBackend`, `useRaknetWorkers` | `'raknet-native'`, `true` |
| **Compression** | `compressionAlgorithm`, `compressionLevel`, `compressionThreshold` | `'deflate'`, `7`, `512` |
| **Connection** | `connectTimeout` | `9000` ms |

Sources: [src/options.js:14-36]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.npmignore](.npmignore)
- [HISTORY.md](HISTORY.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [package.json](package.json)
- [src/options.js](src/options.js)
- [tools/installPMMP.sh](tools/installPMMP.sh)

</details>



This page covers the installation process for `bedrock-protocol`, including required dependencies, optional components, platform-specific requirements, and update procedures. For configuration options available after installation, see [Configuration and Options](). For version management and protocol compilation, see [Version Support]() and [Protocol Compilation]().

## Overview

The `bedrock-protocol` library requires Node.js and has several dependency layers that must be properly installed for full functionality. The library provides multiple RakNet backend options and has platform-specific requirements that must be satisfied.

## Basic Installation

Install `bedrock-protocol` via npm:

```bash
npm install bedrock-protocol
```

This command installs the core library and all dependencies defined in `package.json`.

**Sources:** [package.json:1-56](), [README.md:33-37]()

## Dependency Architecture

The following diagram maps the high-level system components to their respective packages and roles within the PrismarineJS ecosystem.

```mermaid
graph TB
    subgraph "Application Layer"
        App["Your Application"]
    end
    
    subgraph "bedrock-protocol Core"
        Core["bedrock-protocol<br/>package.json"]
        Index["index.js<br/>Public API"]
        Core --> Index
    end
    
    subgraph "Required Dependencies"
        JSPRaknet["jsp-raknet<br/>^2.1.3"]
        RaknetNative["raknet-native<br/>^1.0.3"]
        MinecraftData["minecraft-data<br/>^3.0.0"]
        Protodef["protodef<br/>^1.14.0"]
        PrismarineAuth["prismarine-auth<br/>^3.0.0"]
        PrismarineRealms["prismarine-realms<br/>^1.1.0"]
        PrismarineNBT["prismarine-nbt<br/>^2.0.0"]
        JWT["jsonwebtoken<br/>^9.0.0"]
        Debug["debug<br/>^4.3.1"]
        UUID["uuid-1345<br/>^1.0.2"]
        MCFolderPath["minecraft-folder-path<br/>^1.2.0"]
    end
    
    subgraph "Optional Dependencies"
        RaknetNode["raknet-node<br/>^0.5.0<br/>(optionalDependencies)"]
    end
    
    subgraph "Development Dependencies"
        BedrockProvider["bedrock-provider"]
        VanillaServer["minecraft-bedrock-server"]
        Mocha["mocha"]
        Standard["standard"]
        ProtodefYAML["protodef-yaml"]
    end
    
    App --> Core
    Core --> JSPRaknet
    Core --> RaknetNative
    Core --> MinecraftData
    Core --> Protodef
    Core --> PrismarineAuth
    Core --> PrismarineRealms
    Core --> PrismarineNBT
    Core --> JWT
    Core --> Debug
    Core --> UUID
    Core --> MCFolderPath
    Core -.optional.-> RaknetNode
    
    Core -.devDependencies.-> BedrockProvider
    Core -.devDependencies.-> VanillaServer
    Core -.devDependencies.-> Mocha
    Core -.devDependencies.-> Standard
    Core -.devDependencies.-> ProtodefYAML
```

### Dependency Categories

| Category | Packages | Purpose |
|----------|----------|---------|
| **RakNet Transport** | `jsp-raknet`, `raknet-native`, `raknet-node` | UDP transport layer backends (see RakNet Backend Options below) |
| **Protocol** | `minecraft-data`, `protodef`, `prismarine-nbt` | Protocol definitions, packet serialization, NBT encoding |
| **Authentication** | `prismarine-auth`, `prismarine-realms`, `jsonwebtoken` | Microsoft/Xbox Live authentication, Realms support, JWT handling |
| **Utilities** | `debug`, `uuid-1345`, `minecraft-folder-path` | Logging, UUID generation, profile storage paths |
| **Development** | `mocha`, `standard`, `protodef-yaml` | Testing, linting, protocol compilation |

**Sources:** [package.json:23-46]()

## RakNet Backend Options

The library supports three RakNet backend implementations, configured via the `raknetBackend` option in `src/options.js`.

```mermaid
graph LR
    subgraph "Backend Selection"
        Options["defaultOptions.raknetBackend<br/>src/options.js:26"]
        Validate["validateOptions<br/>src/options.js:38"]
    end
    
    subgraph "Available Backends"
        JSP["jsp-raknet<br/>Pure JavaScript<br/>Fallback"]
        Native["raknet-native<br/>C++ Binding<br/>Default"]
        Node["raknet-node<br/>Alternative native<br/>Optional"]
    end
    
    subgraph "Implementation Layer"
        RakJS["src/rak.js<br/>Backend abstraction"]
    end
    
    Options --> Validate
    Validate --> RakJS
    RakJS -.loads.-> JSP
    RakJS -.loads.-> Native
    RakJS -.loads.-> Node
```

### Backend Comparison

| Backend | Type | Installation | Platform Notes |
|---------|------|--------------|----------------|
| `raknet-native` | C++ native binding | Required dependency | Default backend [src/options.js:26](). Requires `libssl 1.1` on Linux. |
| `jsp-raknet` | Pure JavaScript | Required dependency | Fallback if native unavailable. Supports workers [src/options.js:28](). |
| `raknet-node` | C++ native binding | Optional dependency | Alternative native implementation [package.json:37](). |

**Configuration Examples:**

```javascript
// Default (uses raknet-native)
const client = bedrock.createClient({ host: 'localhost' })

// Force JavaScript implementation via validateOptions logic
const client = bedrock.createClient({ 
  host: 'localhost',
  raknetBackend: 'jsp-raknet' 
})
```

**Sources:** [src/options.js:25-50](), [package.json:23-38]()

## Platform-Specific Requirements

### Linux: libssl 1.1 Installation

The `raknet-native` backend requires `libssl 1.1` on Linux systems. If `libssl 1.1` is unavailable on your distribution, the library will automatically fall back to `jsp-raknet`.

**Manual Installation (Ubuntu/Debian):**

```bash
sudo apt-get update
sudo apt-get install libssl1.1
npm install bedrock-protocol
```

**Sources:** [README.md:33-37](), [src/options.js:48-50]()

### Windows and macOS

No platform-specific dependencies are required beyond a functional Node.js environment. Note that Windows users may face local connection issues, documented in the FAQ.

**Sources:** [README.md:79]()

## Verification

### Installation Check

Verify the installation by importing the library and checking version constants:

```javascript
const bedrock = require('bedrock-protocol')
console.log('Installed version:', require('bedrock-protocol/package.json').version)
console.log('Current Protocol Version:', bedrock.CURRENT_VERSION)
```

### Version Constants

The library exposes version information through `src/options.js`:

| Constant | Value | Purpose |
|----------|-------|---------|
| `MIN_VERSION` | `'1.16.201'` | Oldest supported Minecraft version [src/options.js:4]() |
| `CURRENT_VERSION` | `'26.10'` | Latest supported version [src/options.js:6]() |
| `Versions` | Object mapping | Maps Minecraft version strings to protocol numbers [src/options.js:8]() |

**Sources:** [src/options.js:3-9]()

## Running Tests

Verify the installation by running the test suite defined in `package.json`:

```bash
npm test
```

This executes:
1. `npm run lint`: Checks code style using `standard` [package.json:11]().
2. `mocha`: Runs the test suite with retries [package.json:9]().

**Sources:** [package.json:7-15]()

## Updating the Package

### Standard Update

To update `bedrock-protocol` and its deep dependency tree (like `minecraft-data` or `prismarine-auth`), use the following command:

```bash
npm update --depth 9999
```

**Sources:** [README.md:37]()

## Post-Installation Build (Development Only)

If you are contributing to the library or need to generate protocol data from `minecraft-data` schemas, run the build script:

```bash
npm run build
```

This executes `tools/compileProtocol.js` [package.json:8](). This is **not required** for normal users as pre-compiled protocols are included in the npm package.

**Sources:** [package.json:8]()

## Troubleshooting Installation Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `raknet-native` build fails | Missing build tools or libssl | Install `libssl1.1` or set `raknetBackend: 'jsp-raknet'` |
| Old protocol version after update | Cached dependencies | Use `npm update --depth 9999` |
| `optionalDependencies` warnings | `raknet-node` failed | Safe to ignore; `raknet-native` or `jsp-raknet` will be used |

**Sources:** [README.md:37](), [src/options.js:25-50](), [package.json:36-38]()

---

# Page: Quick Start Examples

# Quick Start Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AUTHORS.md](docs/AUTHORS.md)
- [examples/client/client.js](examples/client/client.js)
- [examples/client/clientInternal.js](examples/client/clientInternal.js)
- [examples/client/createClient.js](examples/client/createClient.js)
- [examples/ping.js](examples/ping.js)
- [examples/server/basicServer.js](examples/server/basicServer.js)
- [examples/server/server.js](examples/server/server.js)
- [examples/server/serverChunks.js](examples/server/serverChunks.js)

</details>



This document provides simple, working examples to get started with `bedrock-protocol`. These examples demonstrate the basic usage patterns for creating clients, servers, and pinging servers. Each example is designed to work immediately with minimal configuration.

For detailed configuration options, see [Configuration and Options](#2). For comprehensive API documentation, see [Client API](#4) and [Server API](#5). For authentication details, see [Authentication](#4.1).

---

## Overview of Usage Patterns

The library exposes three main factory functions through its public API: `createClient()`, `createServer()`, and `ping()`. These functions return instances of the `Client` class, `Server` class, and a promise resolving to server advertisement data, respectively.

**Diagram: Public API Entry Points**

```mermaid
graph TB
    Application["Application Code"]
    
    Application -->|"require('bedrock-protocol')"| Index["index.js"]
    
    Index -->|"createClient(options)"| CreateClient["src/client.js"]
    Index -->|"createServer(options)"| CreateServer["src/server.js"]
    Index -->|"ping(options)"| Ping["src/index.js:ping"]
    
    CreateClient -->|"returns"| ClientInstance["Client instance"]
    CreateServer -->|"returns"| ServerInstance["Server instance"]
    Ping -->|"returns Promise"| AdvertisementData["ServerAdvertisement"]
    
    ClientInstance -->|"emits events"| ClientEvents["'text', 'spawn', 'close'..."]
    ServerInstance -->|"emits events"| ServerEvents["'connect', 'close'..."]
    
    ClientInstance -->|"methods"| ClientMethods["write(), queue(), connect()"]
    ServerInstance -->|"methods"| ServerMethods["listen(), close()"]
    
    ServerInstance -->|"on 'connect'"| PlayerInstance["ServerPlayer instance"]
    PlayerInstance -->|"emits events"| PlayerEvents["'join', 'close'..."]
    PlayerInstance -->|"methods"| PlayerMethods["write(), queue(), disconnect()"]
```

Sources: [index.js:1-35](), [src/client.js:33-60](), [src/server.js:25-50]()

---

## Creating a Basic Client

The simplest way to create a client is using `createClient()` with minimal options. The client can operate in offline mode (no Xbox Live authentication) or online mode (requires Microsoft authentication).

### Offline Client Example

The following pattern creates a client that connects to a server without Xbox Live authentication. This is useful for local development and testing.

```javascript
const bedrock = require('bedrock-protocol')
const client = bedrock.createClient({
  host: 'localhost',   // optional
  port: 19132,         // optional, default 19132
  username: 'Notch',   // display name
  offline: true        // skip Xbox Live login
})
```

Key configuration properties:
- `host`: Server hostname or IP address (default: `'localhost'`) [examples/client/client.js:4-4]()
- `port`: Server port (default: `19132`) [examples/client/client.js:5-5]()
- `username`: Display name for the player [examples/client/client.js:6-6]()
- `offline`: Set to `true` to skip Xbox Live authentication. You will not be asked to sign-in [examples/client/client.js:7-7]()

Sources: [examples/client/client.js:2-8](), [examples/client/createClient.js:1-3]()

### Handling Client Events

The client instance emits events for incoming packets. The most common pattern is to listen for specific packet types using the packet name as the event name.

```javascript
client.on('text', (packet) => { // Listen for chat messages
  if (packet.source_name != client.username) {
    client.queue('text', {
      type: 'chat', 
      needs_translation: false, 
      source_name: client.username, 
      xuid: '', 
      platform_chat_id: '', 
      filtered_message: '',
      message: `${packet.source_name} said: ${packet.message}`
    })
  }
})
```

The `queue()` method adds packets to the send queue, which flushes periodically. For immediate sending, use `write()` instead.

Sources: [examples/client/client.js:10-17](), [examples/client/createClient.js:5-9]()

**Diagram: Client Connection and Event Flow**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "Client instance"
    participant Connection as "src/connection.js"
    participant RakNet as "RakNet transport"
    participant Server as "Remote Server"
    
    App->>Client: createClient(options)
    Client->>Client: connect()
    Client->>Connection: initialize
    Connection->>RakNet: createSocket()
    RakNet->>Server: RakNet handshake
    Server-->>RakNet: RakNet connected
    
    Note over Client,Server: Authentication & Encryption Handshake
    
    Server-->>Client: 'text' packet
    Client->>App: emit('text', packet)
    
    App->>Client: queue('text', data)
    Note over Client: Added to sendQ
    Client->>Connection: write batch
    Connection->>Server: Encrypted packet batch
```

Sources: [src/client.js:33-100](), [examples/client/client.js:10-17]()

---

## Creating a Basic Server

A server instance accepts incoming client connections and manages multiple players.

### Minimal Server Example

This example creates a server that binds to all interfaces and specifies a MOTD (Message of the Day).

```javascript
const bedrock = require('bedrock-protocol')
const server = bedrock.createServer({
  host: '0.0.0.0',        // bind to all interfaces
  port: 19132,            // default port
  version: '1.19.80',     // specific server version
  motd: {                 
    motd: 'Funtime Server',
    levelName: 'Wonderland'
  }
})
```

Sources: [examples/server/basicServer.js:2-11]()

### Handling Server Connections

The server emits a `'connect'` event when a client begins connecting. After authentication and encryption setup, the `client` object (a `ServerPlayer` instance) emits a `'join'` event.

```javascript
server.on('connect', client => {
  client.on('join', () => { // The client has joined the server.
    const date = new Date()
    // Send a colorful kick message
    client.disconnect(`Good afternoon!\n\nMy time is ${date.toLocaleString()} !`)
  })
})
```

Sources: [examples/server/basicServer.js:13-18]()

**Diagram: Server Connection Handling**

```mermaid
graph TB
    Server["Server instance"]
    
    Server -->|"listens"| RakNet["RakNet socket"]
    
    RakNet -->|"new connection"| EmitConnect["emit('connect', client)"]
    
    EmitConnect --> PlayerInstance["ServerPlayer instance"]
    
    PlayerInstance -->|"authentication"| LoginVerify["src/handshake/loginVerify.js"]
    
    LoginVerify -->|"JWT validation"| CheckOffline{"offline mode?"}
    
    CheckOffline -->|"No"| VerifyXbox["Verify Xbox signatures"]
    CheckOffline -->|"Yes"| AcceptSelf["Accept self-signed"]
    
    VerifyXbox --> Encryption["Encryption handshake"]
    AcceptSelf --> Encryption
    
    Encryption --> EmitJoin["emit('join')"]
    
    EmitJoin --> PlayerReady["Player ready for packets"]
```

Sources: [src/server.js:52-100](), [examples/server/basicServer.js:13-18]()

---

## Pinging a Server

The `ping()` function queries a server for status information using the RakNet Unconnected Pong mechanism. It returns a promise that resolves with server advertisement data.

### Basic Ping Example

```javascript
const { ping } = require('bedrock-protocol')

ping({ host: 'play.cubecraft.net', port: 19132 }).then(res => {
  console.log(res)
})
```

The response includes fields like `motd`, `levelName`, `playersOnline`, `playersMax`, `version`, and `protocolVersion`.

Sources: [examples/ping.js:1-6]()

---

## Advanced Client Configuration

For more control over the client connection process, such as handling resource packs manually or reading chunk data, you can use the `Client` class directly.

### Internal Client Example Pattern

This pattern allows intercepting the resource pack negotiation phase, which is required before the server will send world data.

```javascript
const { Client } = require('bedrock-protocol')

const client = new Client({
  host: '127.0.0.1',
  port: 19132
})
client.connect()

client.once('resource_packs_info', (packet) => {
  // Acknowledge resource packs to proceed
  client.write('resource_pack_client_response', {
    response_status: 'completed',
    resourcepackids: []
  })
})

client.on('level_chunk', async packet => {
  // Process chunk data (requires bedrock-provider)
  console.log(`Received chunk at ${packet.x}, ${packet.z}`)
})
```

Sources: [examples/client/clientInternal.js:5-35]()

---

## Server with World Data

A full server implementation requires sending several boilerplate packets to the client to initialize the game state (spawn position, inventory, chunks, etc.).

### Resource Pack and Spawn Flow

Servers must inform the client about resource packs and the "stack" (order) before the client will request chunks or spawn.

```javascript
client.on('join', () => {
  // Inform client of resource packs
  client.write('resource_packs_info', {
    must_accept: false,
    has_scripts: false,
    behaviour_packs: [],
    texture_packs: [],
    resource_pack_links: []
  })

  client.once('resource_pack_client_response', async rp => {
    // Send network settings
    client.write('network_settings', { compression_threshold: 1 })
    
    // Send game initialization (usually from dumped samples)
    client.queue('start_game', startGameData)
    client.queue('respawn', respawnData)
    
    // Send chunks
    for (const chunk of chunks) {
      client.queue('level_chunk', chunk)
    }

    // Allow the client to spawn after loading
    setTimeout(() => {
      client.write('play_status', { status: 'player_spawn' })
    }, 6000)
  })
})
```

Sources: [examples/server/server.js:47-120]()

### Tick Synchronization

Bedrock clients expect regular tick synchronization packets to maintain timing with the server.

```javascript
client.on('tick_sync', (packet) => {
  client.queue('tick_sync', {
    request_time: packet.request_time,
    response_time: BigInt(Date.now())
  })
})
```

Sources: [examples/server/server.js:123-128]()

---

## Packet Batching: queue() vs write()

The library provides two methods for sending packets on the `Connection` class (inherited by `Client` and `ServerPlayer`).

| Method | Behavior | Use Case |
| :--- | :--- | :--- |
| `write(name, params)` | Serializes and sends the packet immediately. | Time-critical packets (e.g., immediate disconnect). |
| `queue(name, params)` | Adds the packet to a batching queue. | Standard game packets (movement, chat, inventory) to save bandwidth. |

Sources: [examples/client/client.js:12-15](), [examples/server/server.js:76-101]()

---

# Page: Configuration and Options

# Configuration and Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/API.md](docs/API.md)
- [index.d.ts](index.d.ts)
- [src/createClient.js](src/createClient.js)
- [src/createServer.js](src/createServer.js)
- [src/options.js](src/options.js)

</details>



This page documents all configuration options available when creating clients, servers, and relay proxies in `bedrock-protocol`. It covers default values, validation rules, version management, and how options affect system behavior.

---

## Overview

Configuration options in `bedrock-protocol` control protocol versioning, network behavior, authentication, compression, and RakNet backend selection. Options are defined in `src/options.js` and merged with user-provided options during client/server creation.

**Sources:** [src/options.js:14-36](), [src/createClient.js:10-12](), [src/createServer.js:3-5]()

### Configuration Flow

The following diagram illustrates how user options are processed by `validateOptions` and applied to the connection lifecycle.

**Configuration Processing Pipeline**
```mermaid
graph TB
    UserCode["User Code<br/>createClient(options)"]
    UserCode --> Merge["Merge with defaultOptions"]
    
    Merge --> Validate["validateOptions()<br/>src/options.js"]
    
    Validate --> CheckVersion{"version in<br/>Versions?"}
    CheckVersion -->|No| ThrowError["Throw Error:<br/>Unsupported version"]
    CheckVersion -->|Yes| SetProtocolVersion["Set protocolVersion<br/>from Versions map"]
    
    SetProtocolVersion --> CheckMinVersion{"protocolVersion >=<br/>MIN_VERSION?"}
    CheckMinVersion -->|No| ThrowError2["Throw Error:<br/>Too old"]
    CheckMinVersion -->|Yes| ApplyBackend["Apply raknetBackend<br/>from useNativeRaknet"]
    
    ApplyBackend --> CreateInstance["Create Client/Server<br/>Instance"]
    CreateInstance --> UseOptions["Options used throughout<br/>connection lifecycle"]
    
    UseOptions --> LoadProtocol["createProtocol(version)"]
    UseOptions --> InitRakNet["Initialize RakNet backend"]
    UseOptions --> ConfigureCompression["Configure compression"]
    UseOptions --> SetupAuth["Setup authentication"]
```

**Sources:** [src/options.js:38-51](), [src/createClient.js:10-12]()

---

## Default Options

The `defaultOptions` object defines baseline configuration values. These are applied unless explicitly overridden by user-provided options.

**Default Options Structure**
```mermaid
graph LR
    subgraph "defaultOptions Object"
        Version["version:<br/>CURRENT_VERSION"]
        AutoInit["autoInitPlayer:<br/>true"]
        Offline["offline:<br/>false"]
        Timeout["connectTimeout:<br/>9000ms"]
        Backend["raknetBackend:<br/>'raknet-native'"]
        Workers["useRaknetWorkers:<br/>true"]
        CompAlg["compressionAlgorithm:<br/>'deflate'"]
        CompLevel["compressionLevel:<br/>7"]
        CompThreshold["compressionThreshold:<br/>512"]
    end
```

| Option | Default Value | Type | Applies To | Description |
|--------|--------------|------|------------|-------------|
| `version` | `CURRENT_VERSION` (26.10) | string | Client, Server, Relay | The Minecraft version string to use. |
| `autoInitPlayer` | `true` | boolean | Client | Automatically send `SetPlayerInitialized` after spawn. |
| `offline` | `false` | boolean | Client, Server | If true, disables Xbox Live authentication. |
| `connectTimeout` | `9000` | number | Client | Milliseconds to wait before aborting connection. |
| `raknetBackend` | `'raknet-native'` | string | Client, Server, Relay | The RakNet implementation to use. |
| `useRaknetWorkers` | `true` | boolean | Client (jsp-raknet) | Whether to use Web Workers for the JS RakNet implementation. |
| `compressionAlgorithm` | `'deflate'` | string | Server | Algorithm: `none`, `deflate`, or `snappy`. |
| `compressionLevel` | `7` | number | Client, Server | Zlib compression level (1-9). |
| `compressionThreshold` | `512` | number | Server | Minimum payload size to trigger compression. |

**Sources:** [src/options.js:14-36]()

---

## Client Options

Options specific to `createClient()` that control client connection behavior, authentication, and packet handling.

### Connection Options

| Option | Required | Type | Default | Description |
|--------|----------|------|---------|-------------|
| `host` | Conditional* | string | `127.0.0.1` | Server hostname or IP address. |
| `port` | Optional | number | `19132` | Server port to connect to. |
| `username` | Required | string | - | Profile name (online) or display name (offline). |
| `skipPing` | Optional | boolean | `false` | Skip pinging server for version/port before connecting. |
| `followPort` | Optional | boolean | `true`† | Update port from server advertisement data. |
| `connectTimeout` | Optional | number | `9000` | Milliseconds to wait before aborting connection. |

*Not required when using `realms` option.  
†Defaults to `true` unless `realms` is specified.

**Sources:** [docs/API.md:8-30](), [src/createClient.js:10-12](), [index.d.ts:30-51]()

### Authentication Options

| Option | Required | Type | Default | Description |
|--------|----------|------|---------|-------------|
| `offline` | Optional | boolean | `false` | Disable Microsoft/Xbox Live authentication. |
| `onMsaCode` | Optional | function | - | Callback for device code authentication flow. |
| `profilesFolder` | Optional | string | `.minecraft/` | Directory for cached authentication tokens. |
| `authTitle` | Optional | string | - | Game edition to sign in as (some servers verify this). |

**Sources:** [docs/API.md:14-18](), [index.d.ts:35-48]()

### Realms Options

The `realms` object enables connecting to Minecraft Realms without specifying host/port.

| Property | Type | Description |
|----------|------|-------------|
| `realmId` | string | The ID of the Realm to join. |
| `realmInvite` | string | Invite link or code for the Realm. |
| `pickRealm` | function | Callback receiving array of available Realms, must return one. |

**Sources:** [docs/API.md:26-29](), [src/createClient.js:33-34](), [index.d.ts:46]()

---

## Server Options

Options specific to `createServer()` that control server behavior and client handling.

| Option | Required | Type | Default | Description |
|--------|----------|------|---------|-------------|
| `host` | Required | string | `0.0.0.0` | Host to bind server to. |
| `port` | Optional | number | `19132` | Port to bind server to. |
| `version` | Optional | string | `CURRENT_VERSION` | Minimum client version; older clients are kicked. |
| `offline` | Optional | boolean | `false` | Disable Xbox Live authentication enforcement. |
| `maxPlayers` | Optional | number | `3` | Maximum number of concurrent players. |
| `motd` | Optional | object | - | Server message of the day configuration. |
| `advertisementFn` | Optional | function | - | Custom function returning `ServerAdvertisement` for pong. |

**Sources:** [docs/API.md:52-64](), [src/createServer.js:3-5](), [index.d.ts:53-63]()

### MOTD Configuration

The `motd` object configures server list appearance:

```javascript
{
  motd: 'Funtime Server',  // Top-level message in server list
  levelName: 'Wonderland'  // Sub-level header (level name)
}
```

**Sources:** [docs/API.md:80-84](), [index.d.ts:56-61]()

---

## Version Management

The library maintains version constants and mappings to support multiple Minecraft Bedrock versions.

**Version Resolution and Validation**
```mermaid
graph TB
    subgraph "Version Constants"
        MinVersion["MIN_VERSION<br/>'1.16.201'"]
        CurrentVersion["CURRENT_VERSION<br/>'26.10'"]
    end
    
    subgraph "Version Mapping"
        VersionsObj["Versions Object<br/>Map string → protocol number"]
        VersionsObj --> Example1["'1.16.201' → 431"]
        VersionsObj --> Example2["'26.10' → 766"]
    end
    
    subgraph "Test Configuration"
        TestedVersions["testedVersions Array"]
        TestedVersions --> CICheck{"CI Environment?"}
        CICheck -->|Yes| SkipVersions["Skip intermediate<br/>versions for speed"]
        CICheck -->|No| AllVersions["Test all versions"]
    end
    
    MinecraftData["minecraft-data<br/>bedrock versions"] --> VersionsObj
    
    ValidationFlow["validateOptions()"] --> CheckVersion["Check version in<br/>Versions object"]
    CheckVersion --> CheckMin["Check >= MIN_VERSION"]
```

**Sources:** [src/options.js:1-12]()

### Version Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `MIN_VERSION` | `'1.16.201'` | Oldest supported version; clients below are rejected. |
| `CURRENT_VERSION` | `'26.10'` | Latest supported version; default if not specified. |

### Versions Object

The `Versions` object maps Minecraft version strings to protocol version numbers. It is generated from `minecraft-data` release versions.

**Sources:** [src/options.js:3-8]()

---

## RakNet Backend Selection

The library supports multiple RakNet implementations via the `raknetBackend` option.

**Backend Implementation Architecture**
```mermaid
graph TB
    RaknetOption["raknetBackend Option"]
    
    RaknetOption --> Native["raknet-native<br/>(default)"]
    RaknetOption --> JSP["jsp-raknet<br/>(JavaScript port)"]
    RaknetOption --> Node["raknet-node<br/>(Rust implementation)"]
    
    Native --> NativeDesc["Original C++ implementation<br/>Requires C++ build tools<br/>Best performance"]
    JSP --> JSPDesc["Pure JavaScript<br/>No build dependencies<br/>useRaknetWorkers option"]
    Node --> NodeDesc["Rust-based native module<br/>Requires Rust toolchain<br/>Alternative native option"]
    
    LegacyOption["useNativeRaknet<br/>(deprecated)"] -->|true| Native
    LegacyOption -->|false| JSP
```

| Backend | Language | Performance | Worker Support |
|---------|----------|-------------|----------------|
| `raknet-native` | C++ | Excellent | N/A |
| `jsp-raknet` | JavaScript | Good | Yes (via `useRaknetWorkers`) |
| `raknet-node` | Rust | Excellent | N/A |

**Sources:** [src/options.js:25-28](), [docs/API.md:23-31](), [index.d.ts:21-23]()

---

## Option Validation

The `validateOptions()` function performs validation and normalization of configuration options before use.

### Validation Steps

1. **Existence Check**: The `version` must exist in the `Versions` object. If not, it throws `"Unsupported version {version}"`.
2. **Protocol Assignment**: Sets `options.protocolVersion` based on the version string.
3. **Minimum Version Check**: Ensures `options.protocolVersion` is not less than `MIN_VERSION`.
4. **Legacy Normalization**: Converts deprecated `useNativeRaknet` boolean to `raknetBackend` string.

**Sources:** [src/options.js:38-51]()

---

## Usage Examples

### Client Joining a Realm

```js
const bedrock = require('bedrock-protocol')
const client = bedrock.createClient({
  realms: {
    pickRealm: (realms) => realms[0] // Pick the first available Realm
  }
})
```
**Sources:** [README.md:69-75]()

### Server with Custom MOTD

```js
const bedrock = require('bedrock-protocol')
const server = bedrock.createServer({
  host: '0.0.0.0',
  port: 19132,
  motd: {
    motd: 'Prismarine Server',
    levelName: 'Survival'
  }
})
```
**Sources:** [docs/API.md:80-84]()

---

# Page: Core Architecture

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

# Page: Connection Base Class

# Connection Base Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/connection.js](src/connection.js)
- [src/datatypes/util.js](src/datatypes/util.js)
- [src/transforms/framer.js](src/transforms/framer.js)

</details>



The `Connection` class is the foundational abstraction that underpins all network communication in `bedrock-protocol`. It provides shared functionality for packet sending, receiving, queuing, encryption, status management, and version handling. This class is extended by `Client`, `Player` (ServerPlayer), and `RelayPlayer` to provide connection-specific behavior.

## Class Overview and Hierarchy

The `Connection` class extends Node.js `EventEmitter` to provide event-driven packet handling. It serves as the base class for all connection types in the library.

**Class Hierarchy Diagram**

```mermaid
classDiagram
    class EventEmitter {
        <<Node.js>>
        +on(event, callback)
        +emit(event, data)
    }
    
    class Connection {
        -#status: ClientStatus
        +sendQ: Buffer[]
        +sendIds: string[]
        +status: ClientStatus
        +encryptionEnabled: boolean
        +serializer: Serializer
        +deserializer: Deserializer
        +connection: RakNetConnection
        +options: Options
        +versionLessThan(version)
        +versionGreaterThan(version)
        +versionGreaterThanOrEqualTo(version)
        +write(name, params)
        +queue(name, params)
        +sendBuffer(buffer, immediate)
        +startQueue()
        +startEncryption(iv)
        +handle(buffer)
        -_tick()
        -_processOutbound(name, params)
    }
    
    class Client {
        +entityId: BigInt
    }
    
    class Player {
        +profile: Object
    }
    
    class RelayPlayer {
        +upstream: Client
    }
    
    EventEmitter <|-- Connection
    Connection <|-- Client
    Connection <|-- Player
    Connection <|-- RelayPlayer
```

Sources: [src/connection.js:15-193]()

## Connection Status Management

The `Connection` class maintains a connection status using the `ClientStatus` enum [src/connection.js:7-13](). The status is stored in a private field with a custom getter/setter that emits events when the status changes [src/connection.js:24-28]().

**ClientStatus Enum**

| Status Value | Numeric Value | Description |
|--------------|---------------|-------------|
| `Disconnected` | 0 | Initial state or disconnected |
| `Connecting` | 1 | Establishing RakNet connection |
| `Authenticating` | 2 | Performing handshake and authentication |
| `Initializing` | 3 | Authenticated, waiting for spawn |
| `Initialized` | 4 | Fully connected and spawned |

**Status State Machine**

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Connecting: "RakNet connect"
    Connecting --> Authenticating: "Connection established"
    Authenticating --> Initializing: "Login success"
    Initializing --> Initialized: "play_status spawn received,<br/>set_local_player_as_initialized sent"
    Initialized --> Disconnected: "Disconnect/error"
    Authenticating --> Disconnected: "Auth failure"
    Connecting --> Disconnected: "Connection timeout"
```

The status property implementation uses a private field `#status` with a getter and setter that emits a `status` event whenever the status changes:

```javascript
// Connection maintains status with event emission
#status = ClientStatus.Disconnected

get status () {
  return this.#status
}

set status (val) {
  debug('* new status', val)
  this.emit('status', val)
  this.#status = val
}
```

Sources: [src/connection.js:7-13](), [src/connection.js:16-28]()

## Packet Sending: write() vs queue()

The `Connection` class provides two primary methods for sending packets, each serving different use cases based on latency and throughput requirements.

**Packet Sending Methods Comparison**

| Method | Behavior | Batching | Use Case |
|--------|----------|----------|----------|
| `write(name, params)` | Sends immediately | No, creates single-packet batch | Time-sensitive packets (movement, inventory) |
| `queue(name, params)` | Adds to queue | Yes, flushed every 20ms | High-volume packets (entity updates, blocks) |
| `sendBuffer(buffer, immediate)` | Sends raw buffer | Controlled by `immediate` flag | Pre-serialized data |

**Packet Sending Flow Diagram**

```mermaid
flowchart TD
    App["Application Code"]
    
    App -->|"write(name, params)"| WriteMethod["write() [src/connection.js:81]"]
    App -->|"queue(name, params)"| QueueMethod["queue() [src/connection.js:95]"]
    App -->|"sendBuffer(buffer)"| SendBuffer["sendBuffer() [src/connection.js:132]"]
    
    WriteMethod --> Serialize1["serializer.createPacketBuffer()"]
    QueueMethod --> Serialize2["serializer.createPacketBuffer()"]
    
    Serialize1 --> CreateBatch1["new Framer(this) [src/transforms/framer.js:5]"]
    CreateBatch1 --> AddSingle["batch.addEncodedPacket() [src/transforms/framer.js:69]"]
    
    Serialize2 --> CheckChunk{"name === 'level_chunk'?"}
    CheckChunk -->|Yes| SendBufferCall["sendBuffer(packet)"]
    CheckChunk -->|No| AddToQueue["sendQ.push(packet)"]
    
    AddToQueue --> WaitTick["Wait for next tick<br/>(every 20ms)"]
    WaitTick --> TickMethod["_tick() [src/connection.js:108]"]
    TickMethod --> CreateBatch2["new Framer(this)"]
    CreateBatch2 --> AddMultiple["batch.addEncodedPackets(sendQ) [src/transforms/framer.js:77]"]
    
    AddSingle --> CheckEncryption1{"encryptionEnabled?"}
    AddMultiple --> CheckEncryption2{"encryptionEnabled?"}
    SendBufferCall --> CheckEncryption3{"encryptionEnabled?"}
    
    CheckEncryption1 -->|Yes| Encrypt1["sendEncryptedBatch() [src/connection.js:152]"]
    CheckEncryption1 -->|No| Decrypt1["sendDecryptedBatch() [src/connection.js:147]"]
    CheckEncryption2 -->|Yes| Encrypt2["sendEncryptedBatch()"]
    CheckEncryption2 -->|No| Decrypt2["sendDecryptedBatch()"]
    CheckEncryption3 -->|Yes| Encrypt3["sendEncryptedBatch()"]
    CheckEncryption3 -->|No| Decrypt3["sendDecryptedBatch()"]
    
    Encrypt1 --> RakNet1["sendMCPE() [src/connection.js:157]"]
    Decrypt1 --> RakNet1
    Encrypt2 --> RakNet1
    Decrypt2 --> RakNet1
    Encrypt3 --> RakNet1
    Decrypt3 --> RakNet1
```

The `write()` method immediately serializes and sends a packet [src/connection.js:81-93](). The `queue()` method adds packets to the send queue, with special handling for chunk packets which skip the queue to be sent as soon as possible [src/connection.js:95-106]().

Sources: [src/connection.js:81-106](), [src/connection.js:132-145]()

## Packet Queuing and Batching System

The batching system aggregates multiple queued packets and sends them together in a single RakNet message, reducing network overhead. The queue is flushed at regular intervals controlled by `options.batchingInterval` (default: 20ms) [src/connection.js:126]().

**Batching System Components**

```mermaid
flowchart LR
    subgraph "Connection State"
        SendQ["sendQ: Buffer[] [src/connection.js:17]"]
        SendIds["sendIds: string[] [src/connection.js:18]"]
    end
    
    subgraph "Tick System"
        SetInterval["setInterval(onTick, batchingInterval) [src/connection.js:126]"]
        OnTick["_tick() [src/connection.js:108]"]
    end
    
    subgraph "Batch Processing"
        CheckEmpty{"sendQ.length > 0?"}
        CreateFramer["new Framer(this)"]
        AddPackets["batch.addEncodedPackets(sendQ)"]
        ClearQueue["sendQ = []<br/>sendIds = []"]
        SendBatch["sendEncryptedBatch()"]
    end
    
    Queue["queue() calls"] --> SendQ
    SetInterval --> OnTick
    OnTick --> CheckEmpty
    CheckEmpty -->|Yes| CreateFramer
    CheckEmpty -->|No| End["Return"]
    CreateFramer --> AddPackets
    AddPackets --> ClearQueue
    ClearQueue --> SendBatch
```

The queue is initialized with `startQueue()` and processes packets on each tick using the `Framer` class to concatenate packets into a single buffer [src/connection.js:108-127]().

Sources: [src/connection.js:108-127](), [src/transforms/framer.js:5-15](), [src/transforms/framer.js:77-91]()

## Version Comparison Methods

The `Connection` class provides utility methods for comparing the current connection's protocol version against other versions [src/connection.js:30-48](). These methods accept either string version names or numeric protocol versions.

| Method | Returns true when... |
|--------|---------------------|
| `versionLessThan(version)` | Current version < specified version |
| `versionGreaterThan(version)` | Current version > specified version |
| `versionGreaterThanOrEqualTo(version)` | Current version >= specified version |
| `versionLessThanOrEqualTo(version)` | Current version <= specified version |

All methods validate that string versions exist in the `Versions` object and convert them to numeric protocol versions for comparison [src/connection.js:31-32]().

Sources: [src/connection.js:30-48]()

## Encryption Integration

The `Connection` class integrates with the encryption system to enable secure communication. The `startEncryption(iv)` method initializes the decryptor and encryptor using the provided initialization vector [src/connection.js:50-55]().

**Encryption Callbacks**

The Connection class provides callback methods that the encryption system invokes:

*   `onEncryptedPacket(buf)`: Prepends the `batchHeader` (if applicable) and sends the packet via RakNet [src/connection.js:167-170]().
*   `onDecryptedPacket(buf)`: Uses `Framer.getPackets(buf)` to split the decrypted batch into individual packets and processes them via `readPacket()` [src/connection.js:172-177]().

Sources: [src/connection.js:50-55](), [src/connection.js:167-177]()

## Packet Reception Flow

The `Connection` class handles incoming packets through the `handle()` method, which processes RakNet-encapsulated buffers [src/connection.js:179-192]().

1.  **Header Check**: Validates that the buffer starts with the expected `batchHeader` [src/connection.js:180]().
2.  **Decryption**: If `encryptionEnabled` is true, the buffer is passed to the `decrypt` function [src/connection.js:182]().
3.  **Decoding**: If not encrypted, `Framer.decode(this, buffer)` is used to decompress and split the batch into individual packets [src/connection.js:184]().
4.  **Reading**: Each extracted packet is passed to `readPacket()` for deserialization [src/connection.js:186]().

Sources: [src/connection.js:179-192](), [src/transforms/framer.js:41-59]()

## Special Packet Processing

The `Connection` class includes special handling for packets that affect the connection's internal state, specifically the item palette.

**Item Palette Updates**

The connection tracks the shield item runtime ID to update protocol variables used during serialization [src/connection.js:57-71]().

```javascript
_processOutbound (name, params) {
  if (name === 'item_registry') {
    this.updateItemPalette(params.itemstates)
  } else if (name === 'start_game' && params.itemstates) {
    this.updateItemPalette(params.itemstates)
  }
}
```

The `_processOutbound()` method is called by both `write()` and `queue()` before serialization [src/connection.js:83](), [src/connection.js:97]().

Sources: [src/connection.js:57-79]()

## Summary of Shared Methods

| Method | Purpose |
|--------|---------|
| `write(name, params)` | Immediately serialize and send a packet [src/connection.js:81](). |
| `queue(name, params)` | Add a packet to the 20ms batching queue [src/connection.js:95](). |
| `sendBuffer(buffer, immediate)` | Send a raw buffer, optionally skipping the queue [src/connection.js:132](). |
| `startEncryption(iv)` | Enable AES encryption for the connection [src/connection.js:50](). |
| `handle(buffer)` | Process an incoming RakNet encapsulated packet [src/connection.js:179](). |
| `updateItemPalette(palette)` | Update protocol variables based on item states [src/connection.js:57](). |

Sources: [src/connection.js:15-193]()

---

# Page: Protocol and Packets

# Protocol and Packets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/datatypes/compiler-minecraft.js](src/datatypes/compiler-minecraft.js)
- [src/datatypes/minecraft.js](src/datatypes/minecraft.js)
- [src/transforms/serializer.js](src/transforms/serializer.js)
- [tools/compileProtocol.js](tools/compileProtocol.js)

</details>



This document explains the packet serialization and deserialization system in `bedrock-protocol`, including how protocol definitions are compiled, how custom datatypes are implemented, and how packets are transformed between JavaScript objects and binary data.

For information about RakNet transport layer and UDP handling, see [Network and RakNet](3.3). For information about encryption applied to packet batches, see [Encryption](7). For information about sending and receiving packets through the Client and Server APIs, see [Packet Handling](4.3).

## Protocol Schema System

The `bedrock-protocol` library uses a schema-based approach to define packet structures. Protocol definitions are maintained in the `minecraft-data` package and compiled into optimized JavaScript code for performance.

### Protocol Definitions

Protocol definitions are stored as structured schemas in the `minecraft-data` npm package. Each Minecraft version has its own protocol definition that describes:

- Packet structures and their fields
- Data type definitions
- Version-specific variations

The library accesses these definitions by requesting the `bedrock_<version>` protocol from `minecraft-data`, which returns an object containing the `protocol.types` schema.

Sources: [src/transforms/serializer.js:32-42](), [tools/compileProtocol.js:14-26]()

### ProtoDefCompiler

The `ProtoDefCompiler` from the `protodef` library converts protocol schemas into executable JavaScript code. This compilation happens in two modes:

**Runtime Compilation**: When pre-compiled code is not available, the protocol is compiled on-the-fly when creating a serializer or deserializer. This provides flexibility but has a performance cost during initialization.

**Pre-compilation**: The `tools/compileProtocol.js` script generates three optimized JavaScript files for each supported version:
- `data/{version}/read.js` - Deserialization code
- `data/{version}/write.js` - Serialization code  
- `data/{version}/size.js` - Size calculation code

Pre-compilation significantly improves runtime performance by eliminating the compilation step and generating optimized code paths.

Sources: [src/transforms/serializer.js:32-43](), [src/transforms/serializer.js:45-58](), [tools/compileProtocol.js:14-26]()

### Protocol Loading Flow

```mermaid
flowchart TD
    subgraph "Protocol Creation"
        CREATE["createProtocol(version)"]
        TRY_LOAD["Try load<br/>data/{version}/size.js"]
        GET_PRECOMPILED["getProtocol(version)"]
        LOAD_MCDATA["Load minecraft-data<br/>bedrock_{version}"]
        NEW_COMPILER["new ProtoDefCompiler()"]
        ADD_TYPES["addTypes(compiler-minecraft)"]
        ADD_TO_COMPILE["addTypesToCompile(protocol.types)"]
        COMPILE_SYNC["compileProtoDefSync()"]
        LOAD_FILES["Load read.js, write.js, size.js"]
        COMPILED_PROTO["CompiledProtodef"]
    end
    
    CREATE --> TRY_LOAD
    TRY_LOAD -->|"exists"| GET_PRECOMPILED
    TRY_LOAD -->|"not found"| LOAD_MCDATA
    
    GET_PRECOMPILED --> NEW_COMPILER
    NEW_COMPILER --> ADD_TYPES
    ADD_TYPES --> LOAD_FILES
    LOAD_FILES --> COMPILED_PROTO
    
    LOAD_MCDATA --> NEW_COMPILER
    ADD_TO_COMPILE --> COMPILE_SYNC
    COMPILE_SYNC --> COMPILED_PROTO
```

**Diagram: Protocol Loading Strategy**

The system first attempts to load pre-compiled protocol files using `getProtocol`. If unavailable, `createProtocol` falls back to runtime compilation using `minecraft-data` schemas.

Sources: [src/transforms/serializer.js:32-58]()

## Custom Datatypes

`bedrock-protocol` extends the base `ProtoDefCompiler` with custom datatypes specific to Minecraft Bedrock Edition. These types handle complex data structures that don't map directly to primitive types.

### Core Custom Types

| Type | Purpose | Size |
|------|---------|------|
| `uuid` | 128-bit universally unique identifiers | 16 bytes fixed |
| `nbt` | NBT (Named Binary Tag) with little-endian varints | Variable |
| `lnbt` | NBT with little-endian fixed-size headers | Variable |
| `entityMetadataLoop` | Entity metadata entries until end marker | Variable |
| `ipAddress` | IPv4 address as 4 octets | 4 bytes fixed |
| `endOfArray` | Array that continues to end of buffer | Variable |

Sources: [src/datatypes/minecraft.js:153-160]()

### UUID Implementation

UUIDs are stored as 16-byte binary values. The implementation uses the `uuid-1345` library for parsing and stringifying.

```mermaid
flowchart LR
    subgraph "readUUID (src/datatypes/minecraft.js)"
        READ_START["buffer[offset:offset+16]"]
        PARSE["UUID.stringify()"]
        RETURN_UUID["Return {value, size: 16}"]
    end
    
    subgraph "writeUUID (src/datatypes/minecraft.js)"
        WRITE_START["UUID string"]
        UUID_PARSE["UUID.parse()"]
        COPY["buf.copy(buffer, offset)"]
        RETURN_OFFSET["Return offset + 16"]
    end
    
    READ_START --> PARSE --> RETURN_UUID
    WRITE_START --> UUID_PARSE --> COPY --> RETURN_OFFSET
```

**Diagram: UUID Serialization**

Sources: [src/datatypes/minecraft.js:7-19](), [src/datatypes/compiler-minecraft.js:9-20]()

### NBT Variants

The library supports two NBT (Named Binary Tag) encoding variants:

**Standard NBT (`nbt`)**: Uses little-endian encoding with varint length prefixes via the `prismarine-nbt` library's `littleVarint` proto.

**Little-Endian NBT (`lnbt`)**: Uses little-endian encoding with fixed-size length prefixes. Special case: end tags are serialized as a single byte (0x00) instead of the standard 3 bytes.

Sources: [src/datatypes/minecraft.js:23-55]()

### Entity Metadata Loop

Entity metadata is serialized as a sequence of metadata entries followed by an end marker. The loop continues reading entries until it encounters the `endVal` byte.

```mermaid
flowchart TD
    START["readEntityMetadata (src/datatypes/minecraft.js)"]
    READ_BYTE["Read byte at cursor"]
    CHECK["byte == endVal?"]
    READ_ENTRY["Read entry using type schema"]
    PUSH["Push entry to metadata array"]
    INCREMENT["cursor += entry.size"]
    RETURN["Return {value: metadata, size}"]
    
    START --> READ_BYTE
    READ_BYTE --> CHECK
    CHECK -->|"yes"| RETURN
    CHECK -->|"no"| READ_ENTRY
    READ_ENTRY --> PUSH
    PUSH --> INCREMENT
    INCREMENT --> READ_BYTE
```

**Diagram: Entity Metadata Loop Deserialization**

Sources: [src/datatypes/minecraft.js:57-99]()

### Compiler-Specific Custom Types

For pre-compiled protocols, custom types must be defined as compiler-compatible functions in `src/datatypes/compiler-minecraft.js`. These definitions fall into three categories:

- `Read` - Deserialization functions
- `Write` - Serialization functions  
- `SizeOf` - Size calculation functions

Each type is defined as a tuple: `[mode, implementation]` where mode is either:
- `'native'` - Direct function reference
- `'context'` - Function with access to other types via `ctx`
- `'parametrizable'` - Function that generates code based on parameters

Sources: [src/datatypes/compiler-minecraft.js:4-155]()

### Advanced Custom Types

**Encapsulated Data**: The `encapsulated` type handles length-prefixed payloads. It reads/writes a length value followed by the actual data.

**Byte Rotation**: The `byterot` type encodes rotation angles as bytes using the formula: `byte = angle / (360/256)`.

**NBT Loop**: The `nbtLoop` type reads NBT entries until encountering a null byte (0x00), used for certain packet structures that contain multiple NBT tags.

**Enum Size Calculation**: The `enum_size_based_on_values_len` type dynamically determines whether to use byte, short, or int for enum indices based on the number of possible values.

Sources: [src/datatypes/compiler-minecraft.js:42-145]()

## Serialization System

The serialization system transforms between JavaScript objects and binary packet data using the compiled protocol definitions.

### Serializer and Deserializer Creation

```mermaid
flowchart TB
    subgraph "createSerializer (src/transforms/serializer.js)"
        CREATE_SERIAL["createSerializer(version)"]
        PROTO_SERIAL["proto = createProtocol(version)"]
        NEW_SERIAL["new Serializer(proto, 'mcpe_packet')"]
        RETURN_SERIAL["Return Serializer instance"]
    end
    
    subgraph "createDeserializer (src/transforms/serializer.js)"
        CREATE_DESER["createDeserializer(version)"]
        PROTO_DESER["proto = createProtocol(version)"]
        NEW_PARSER["new Parser(proto, 'mcpe_packet')"]
        RETURN_PARSER["Return Parser instance"]
    end
    
    CREATE_SERIAL --> PROTO_SERIAL --> NEW_SERIAL --> RETURN_SERIAL
    CREATE_DESER --> PROTO_DESER --> NEW_PARSER --> RETURN_PARSER
```

**Diagram: Serializer and Deserializer Factory Functions**

Both factories use the `createProtocol()` function to obtain a compiled protocol definition, then instantiate the appropriate class with the `'mcpe_packet'` root type.

Sources: [src/transforms/serializer.js:60-68]()

### Parser Class Extensions

The `Parser` class extends the base `FullPacketParser` from `protodef` with additional debugging capabilities:

**Failure Dumping**: When deserialization fails, the `dumpFailedBuffer` method saves the problematic packet buffer to a file if it exceeds 1000 bytes, or logs it to console for smaller packets.

**Verification**: The `verify()` method re-serializes a deserialized packet and compares it byte-for-byte with the original buffer. Mismatches are saved to files (`new.bin`, `old.bin`, `failed.json`) for analysis.

Sources: [src/transforms/serializer.js:6-29]()

## Protocol Compilation Tool

The `tools/compileProtocol.js` script generates optimized JavaScript code for all supported Minecraft versions.

### Compilation Process

```mermaid
flowchart TD
    START["npm run build"]
    FILTER["Filter bedrock release versions"]
    LOOP["For each version"]
    CREATE_DIR["Create data/{version}/ directory"]
    NEW_COMPILER["Create ProtoDefCompiler"]
    LOAD_MCDATA["Load minecraft-data protocol.types"]
    ADD_TYPES["Add compiler-minecraft types"]
    ADD_TO_COMPILE["Add protocol types to compile"]
    GENERATE_READ["Generate read.js code"]
    GENERATE_WRITE["Generate write.js code"]
    GENERATE_SIZE["Generate size.js code"]
    WRITE_FILES["Write files to data/{version}/"]
    
    START --> FILTER
    FILTER --> LOOP
    LOOP --> CREATE_DIR
    CREATE_DIR --> NEW_COMPILER
    NEW_COMPILER --> LOAD_MCDATA
    LOAD_MCDATA --> ADD_TYPES
    ADD_TYPES --> ADD_TO_COMPILE
    ADD_TO_COMPILE --> GENERATE_READ
    GENERATE_READ --> GENERATE_WRITE
    GENERATE_WRITE --> GENERATE_SIZE
    GENERATE_SIZE --> WRITE_FILES
    WRITE_FILES --> LOOP
```

**Diagram: Protocol Build Script Execution**

### Generated Code Structure

Each generated file (`read.js`, `write.js`, `size.js`) exports a function that accepts the native types object and returns the compiled functions:

```javascript
// Example structure in tools/compileProtocol.js
module.exports = native => {
  // Generated optimized code
  return { /* compiled functions */ }
}
```

The generated code is optimized by the `ProtoDefCompiler` for minimal function call overhead and direct buffer access.

Sources: [tools/compileProtocol.js:1-47]()

### Build Script Integration

The compilation tool:
1. Loads all bedrock release versions from `minecraft-data`.
2. Generates the protocol conversion using `minecraft-data`'s `convert()` utility.
3. Creates the `data/{version}/` directory structure.
4. Writes `read.js`, `write.js`, and `size.js` files using `compiler.readCompiler.generate()`, etc.

Sources: [tools/compileProtocol.js:28-47]()

---

# Page: Network and RakNet

# Network and RakNet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/rak.js](src/rak.js)
- [src/rakWorker.js](src/rakWorker.js)
- [src/relay.js](src/relay.js)
- [src/transforms/encryption.js](src/transforms/encryption.js)

</details>



## Purpose and Scope

This document explains the network layer abstraction in `bedrock-protocol`, which provides a unified interface over multiple RakNet implementations. It covers backend selection, packet framing, batching mechanisms, and compression. For information about packet serialization and protocol definitions, see [3.2 Protocol and Packets](). For encryption applied on top of the network layer, see [7 Encryption]().

---

## RakNet Protocol Overview

RakNet is a UDP-based networking library that provides reliable, ordered packet delivery on top of UDP. Minecraft Bedrock Edition uses RakNet as its transport protocol. The key features `bedrock-protocol` uses from RakNet are:

| Feature | Description |
|---------|-------------|
| **Reliable Ordered Delivery** | Packets are guaranteed to arrive in order without duplicates |
| **Connection Management** | Automatic handling of connection state, timeouts, and disconnections |
| **Ping/Pong** | Built-in latency measurement and server advertisement |
| **Encapsulation** | Game packets are wrapped in RakNet frames for transmission |

The library supports three different RakNet backend implementations, allowing flexibility based on platform requirements and performance needs.

---

## Backend Abstraction Architecture

The network layer uses an abstraction pattern that allows seamless switching between RakNet backends. The abstraction is implemented in `src/rak.js` and provides a unified interface regardless of the underlying implementation.

### Network Entity Mapping

The following diagram bridges the natural language concepts to the specific code entities responsible for network abstraction.

```mermaid
graph TB
    subgraph "Application Layer"
        CLIENT["Client (src/client.js)"]
        SERVER["Server (src/server.js)"]
        RELAY["Relay (src/relay.js)"]
    end
    
    subgraph "Abstraction Layer (src/rak.js)"
        SETBACKEND["setBackend(backend)"]
        RAKCLIENT["RakClient (Interface)"]
        RAKSERVER["RakServer (Interface)"]
    end
    
    subgraph "Backend Implementations"
        NATIVE["RakNativeClient / RakNativeServer"]
        JS["RakJsClient / RakJsServer"]
        WORKER["RakWorker (src/rakWorker.js)"]
    end
    
    CLIENT --> RAKCLIENT
    SERVER --> RAKSERVER
    RELAY --> RAKCLIENT
    RELAY --> RAKSERVER
    
    SETBACKEND --> NATIVE
    SETBACKEND --> JS
    
    RAKCLIENT -.-> NATIVE
    RAKCLIENT -.-> JS
    JS -.-> WORKER
```

**Sources:** [src/rak.js:8-34](), [src/relay.js:166-178](), [src/rakWorker.js:1-11]()

### Backend Options

| Backend | Language | Performance | Platform Support | Implementation Class |
|---------|----------|-------------|------------------|----------------------|
| **raknet-native** | C++ (N-API) | Highest | Windows, Linux, macOS | `RakNativeClient`/`Server` |
| **raknet-node** | Rust (N-API) | High | Windows, Linux, macOS | `RakNativeClient`/`Server` |
| **jsp-raknet** | JavaScript | Lower | All platforms | `RakJsClient`/`Server` |

**Sources:** [src/rak.js:10-21]()

---

## Backend Selection Process

The backend selection follows a fallback mechanism implemented in the `setBackend()` function:

```mermaid
flowchart TD
    START["Backend Selection (src/rak.js)"]
    CHECK_EXPLICIT{"Backend option<br/>specified?"}
    TRY_NATIVE["Try raknet-native"]
    NATIVE_SUCCESS{"raknet-native<br/>available?"}
    USE_NATIVE["Use RakNativeClient/Server"]
    WARN["Log warning:<br/>library not found"]
    USE_JS["Use RakJsClient/Server"]
    USE_SPECIFIED["Use specified backend"]
    
    START --> CHECK_EXPLICIT
    CHECK_EXPLICIT -->|Yes| USE_SPECIFIED
    CHECK_EXPLICIT -->|No| TRY_NATIVE
    TRY_NATIVE --> NATIVE_SUCCESS
    NATIVE_SUCCESS -->|Yes| USE_NATIVE
    NATIVE_SUCCESS -->|No| WARN
    WARN --> USE_JS
```

**Sources:** [src/rak.js:23-34]()

The selection logic in `src/rak.js:23-34`:

1. If `backend` parameter is provided, use `setBackend(backend)` directly [src/rak.js:24-26]().
2. Otherwise, attempt to load `raknet-native` [src/rak.js:28]().
3. If `raknet-native` fails to load, log a warning and fall back to `jsp-raknet` [src/rak.js:30-32]().

---

## RakNet Client Interface

Both native and JavaScript implementations provide a common interface through wrapper classes.

### RakNativeClient Implementation

The native client `src/rak.js:36-95` wraps both `raknet-native` and `raknet-node` backends:

- **Protocol Version Selection**: Automatically selects RakNet protocol version 11 for Minecraft 1.19.30+ (protocol 11) and version 10 for earlier versions [src/rak.js:44-45]().
- **Event Mapping**: Translates native events to the common interface:
  - `'encapsulated'` → `onEncapsulated(buffer, address)` [src/rak.js:46-50]().
  - `'connect'` → `onConnected()` [src/rak.js:52-55]().
  - `'disconnect'` → `onCloseConnection(reason)` [src/rak.js:57-60]().
- **Reliable Sending**: Uses `sendReliable(buffer, immediate)` which maps to `PacketReliability.RELIABLE_ORDERED` [src/rak.js:90-94]().

### RakJsClient Implementation

The JavaScript client `src/rak.js:142-226` has two operational modes:

1. **Plain Mode**: Direct in-process RakNet connection using `plainConnect` [src/rak.js:185-196]().
2. **Worker Mode**: RakNet runs in a `Worker` thread via `src/rakWorker.js` for better concurrency [src/rak.js:161-183]().

**Sources:** [src/rak.js:142-226](), [src/rakWorker.js:1-11]()

---

## RakNet Server Interface

Server implementations manage connection lifecycle and server advertisements (Pongs).

- **RakNativeServer**: Wraps native implementations. It sets the RakNet "offline message" (Pong) using `server.getAdvertisement().toBuffer()` [src/rak.js:106, 110-112]().
- **Connection Handling**: When a client connects, a `sendReliable` function is attached to the client object to provide a consistent API [src/rak.js:115-118]().

**Sources:** [src/rak.js:97-140](), [src/rak.js:228-270]()

---

## Packet Framing and Batching

Bedrock Edition wraps multiple game packets into a single RakNet "Batch". This is handled by the `Framer` (documented in [3.2 Protocol and Packets]()).

### Data Flow: Application to Wire

```mermaid
sequenceDiagram
    participant App as "Relay/Client/Server"
    participant Conn as "Connection (src/connection.js)"
    participant Enc as "Encryption (src/transforms/encryption.js)"
    participant Rak as "RakNet (src/rak.js)"
    
    App->>Conn: queue(name, params)
    Note over Conn: Packets accumulate in sendQ
    Conn->>Conn: _tick() [every 20ms]
    Conn->>Enc: createEncryptor()
    Enc->>Enc: computeCheckSum()
    Enc->>Rak: sendReliable(encryptedBuffer)
    Rak->>Rak: raknet.send()
```

**Sources:** [src/connection.js:95-106](), [src/transforms/encryption.js:27-53](), [src/rak.js:90-94]()

---

## Encryption and Checksums

Encryption is applied to the batched packets before they are passed to RakNet.

- **Algorithms**: Uses `aes-256-cfb8` for versions older than `1.16.220` and `aes-256-gcm` for newer versions [src/transforms/encryption.js:28-32]().
- **Checksums**: A SHA256-based checksum is appended to every encrypted packet. The checksum is calculated using a `sendCounter` (or `receiveCounter`), the plaintext buffer, and the `secretKeyBytes` [src/transforms/encryption.js:16-25]().
- **Counter**: The `sendCounter` is a 64-bit BigInt that increments after every packet sent [src/transforms/encryption.js:43-44]().

**Sources:** [src/transforms/encryption.js:16-46](), [src/transforms/encryption.js:55-74]()

---

## Relay and Upstream Management

The `Relay` class manages two network connections: one "downstream" (to the actual Minecraft client) and one "upstream" (to the destination server).

### Relay Packet Routing

| Direction | Logic | Code Reference |
|-----------|-------|----------------|
| **Backend -> Proxy -> Client** | `readUpstream(packet)` | [src/relay.js:40-90]() |
| **Client -> Proxy -> Backend** | `readPacket(packet)` | [src/relay.js:117-158]() |

- **Queueing**: If the upstream connection is not yet ready, packets from the client are stored in `upQ` [src/relay.js:124]().
- **Flushing**: Once connected, `flushUpQueue()` and `flushDownQueue()` ensure all pending data is transmitted [src/relay.js:93-114]().

**Sources:** [src/relay.js:40-158]()

---

## Error Handling and Timeouts

### Ping Timeout
The `ping()` method uses a `waitFor` utility to handle RakNet pongs. It throws a `RakTimeout` if the server does not respond within the specified limit [src/rak.js:63-77]().

### Checksum Mismatch
During decryption, if `computedCheckSum` does not match the received checksum, the client emits an error and disconnects with `disconnectionScreen.badPacket` [src/transforms/encryption.js:70-74]().

**Sources:** [src/rak.js:6-7, 63-77](), [src/transforms/encryption.js:70-74]()

---

# Page: Client API

# Client API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/API.md](docs/API.md)
- [index.d.ts](index.d.ts)
- [src/client.js](src/client.js)
- [src/createClient.js](src/createClient.js)
- [src/serverPlayer.js](src/serverPlayer.js)

</details>



This document provides a comprehensive guide to the Client API in `bedrock-protocol`. The Client API enables programmatic connection to Minecraft Bedrock Edition servers, handling authentication, encryption, packet serialization, and connection lifecycle management.

For authentication flows (Xbox Live, Microsoft, offline sessions), see [Authentication](#4.1). For detailed connection state management and lifecycle events, see [Connection Lifecycle](#4.2). For packet transmission and reception patterns, see [Packet Handling](#4.3). For configuration options, see [Configuration and Options](#2).

## Client Creation

The primary entry point for creating a client is the `createClient()` factory function, which returns a `Client` instance and initiates the connection process.

```mermaid
flowchart TD
    UserCode["User Code"] --> createClient["createClient(options)"]
    createClient --> Client["new Client(options)"]
    
    Client --> realmCheck{{"realms option?"}}
    realmCheck -->|Yes| realmAuth["auth.realmAuthenticate()"]
    realmCheck -->|No| skipPingCheck{{"skipPing?"}}
    
    realmAuth --> initClient["client.init()"]
    
    skipPingCheck -->|Yes| initClient
    skipPingCheck -->|No| pingServer["ping(options)"]
    
    pingServer --> versionSelect["Select version from advertisement"]
    versionSelect --> initClient
    
    initClient --> validateOpts["client.validateOptions()"]
    validateOpts --> createSerial["createSerializer/Deserializer"]
    createSerial --> loadFeatures["client._loadFeatures()"]
    loadFeatures --> initHandshake["KeyExchange + Login + LoginVerify"]
    initHandshake --> raknetInit["new RakClient()"]
    raknetInit --> connectAllowed["emit('connect_allowed')"]
    
    connectAllowed --> connect["client.connect()"]
    connect --> authFlow["Authentication Flow"]
    authFlow --> raknetConnect["connection.connect()"]
```

**Diagram: Client Creation and Initialization Flow**

The factory function orchestrates several initialization steps:

1.  **Realm Resolution** (optional): If `options.realms` is provided, resolves Realm connection details before initialization [src/createClient.js:33-35]().
2.  **Server Ping** (optional): Queries server for version and port information unless `skipPing` is true [src/createClient.js:16-30]().
3.  **Client Initialization**: Creates serializer/deserializer, loads protocol features, and initializes handshake modules [src/client.js:42-58]().
4.  **RakNet Setup**: Establishes UDP connection handler using the specified backend [src/client.js:52-55]().
5.  **Authentication**: Triggers Xbox Live/Microsoft authentication or offline session creation [src/client.js:77-82]().
6.  **Connection**: Initiates RakNet connection [src/client.js:110-125]().

Sources: [src/createClient.js:10-39](), [src/client.js:42-58](), [src/client.js:73-85]()

### Factory Function Signature

```javascript
createClient(options: ClientOptions): Client
```

| Option | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `host` | string | Conditional | Server hostname or IP. Not required if `realms` is set [index.d.ts:13]() |
| `port` | number | Optional | Server port (default: 19132) [index.d.ts:15]() |
| `username` | string | Required | Profile name for authentication/display [index.d.ts:32]() |
| `version` | Version | Optional | Protocol version to use. Auto-detected from server if not specified [index.d.ts:10]() |
| `offline` | boolean | Optional | Disable Xbox Live authentication (default: false) [index.d.ts:18]() |
| `connectTimeout` | number | Optional | Connection timeout in milliseconds (default: 9000) [index.d.ts:38]() |
| `skipPing` | boolean | Optional | Skip initial server ping (default: false) [index.d.ts:40]() |
| `followPort` | boolean | Optional | Use port from server advertisement (default: true if no realms) [index.d.ts:42]() |
| `realms` | RealmsOptions | Optional | Realm connection configuration [index.d.ts:46]() |
| `viewDistance` | number | Optional | Client render distance in chunks [index.d.ts:34]() |
| `profilesFolder` | string/false | Optional | Auth cache directory (default: .minecraft) [index.d.ts:48]() |
| `onMsaCode` | Function | Optional | Callback for Microsoft device code authentication [index.d.ts:50]() |

Sources: [index.d.ts:30-51](), [docs/API.md:3-30]()

## Client Class Structure

```mermaid
classDiagram
    class Connection {
        <<abstract>>
        +ClientStatus status
        +serializer
        +deserializer
        +write(name, params)
        +queue(name, params)
        +sendBuffer(buffer, immediate)
        +versionLessThan(version)
        +versionGreaterThan(version)
        +versionGreaterThanOrEqualTo(version)
    }
    
    class Client {
        +connection RakClient
        +options ClientOptions
        +startGameData object
        +entityId BigInt
        +compressionAlgorithm string
        +compressionThreshold number
        +compressionLevel number
        +accessToken array
        +clientIdentityChain string
        +clientUserChain string
        +init()
        +connect()
        +ping() Promise~ServerAdvertisement~
        +sendLogin()
        +disconnect(reason, hide)
        +close()
        +onEncapsulated(buffer, inetAddr)
        +readPacket(packet)
        +updateCompressorSettings(packet)
        +onPlayStatus(packet)
        +onDisconnectRequest(packet)
    }
    
    class EventEmitter {
        +on(event, handler)
        +emit(event, data)
        +removeAllListeners()
    }
    
    class RakClient {
        +connect()
        +close()
        +ping(timeout)
        +send(buffer)
        +onConnected callback
        +onCloseConnection callback
        +onEncapsulated callback
    }
    
    EventEmitter <|-- Connection
    Connection <|-- Client
    Client --> RakClient : uses
```

**Diagram: Client Class Hierarchy and Core Components**

The `Client` class extends `Connection`, which extends Node.js `EventEmitter`. This hierarchy provides:

*   **EventEmitter**: Base event system for packet and lifecycle events [index.d.ts:1]().
*   **Connection**: Abstract base providing serialization, packet queuing, and version checking utilities [index.d.ts:72-86]().
*   **Client**: Client-specific implementation with authentication, connection management, and game initialization [src/client.js:14-203]().

Sources: [src/client.js:14-203](), [index.d.ts:72-119]()

### Core Properties

| Property | Type | Description |
| :--- | :--- | :--- |
| `status` | ClientStatus | Current connection state [index.d.ts:73]() |
| `connection` | RakClient | RakNet UDP connection handler [src/client.js:16]() |
| `options` | ClientOptions | Configuration options passed to constructor [src/client.js:21]() |
| `entityId` | BigInt | Client's runtime entity ID assigned by server [src/client.js:92-94]() |
| `startGameData` | object | Data from `start_game` packet [src/client.js:23]() |
| `serializer` | Serializer | Packet encoder for protocol version [src/client.js:44]() |
| `deserializer` | Deserializer | Packet decoder for protocol version [src/client.js:45]() |
| `compressionAlgorithm` | string | Active compression algorithm [src/client.js:26]() |
| `compressionThreshold` | number | Minimum packet size for compression [src/client.js:27]() |
| `compressionLevel` | number | Zlib compression level [src/client.js:28]() |

Sources: [src/client.js:14-40](), [index.d.ts:105-109]()

## Core Methods

### Connection Methods

#### `connect()`

Initiates the connection sequence after client initialization. This method triggers authentication and starts the packet queue processing loop [src/client.js:73-85]().

Sources: [src/client.js:73-85]()

#### `close()`

Immediately terminates the connection without sending a disconnect packet. It cleans up resources, clears packet queues, and closes the RakNet connection [src/client.js:204-216]().

Sources: [src/client.js:204-216]()

#### `disconnect(reason, hide)`

Gracefully disconnects from the server by sending a `disconnect` packet before closing the connection [src/client.js:194-202]().

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `reason` | string | 'Client leaving' | Disconnect message shown to server [src/client.js:194]() |
| `hide` | boolean | false | If true, suppress disconnect screen on client [src/client.js:194]() |

Sources: [src/client.js:194-202](), [index.d.ts:113-118]()

#### `ping()`

Pings the server and returns connection information without establishing a full session [src/client.js:101-108]().

Sources: [src/client.js:101-108](), [index.d.ts:208-222]()

### Packet Transmission Methods

#### `write(name, params)`

Immediately serializes and sends a packet without batching [index.d.ts:81]().

#### `queue(name, params)`

Adds a packet to the outgoing queue for batch transmission. This is the preferred method for most game packets [index.d.ts:83]().

#### `sendBuffer(buffer, immediate)`

Sends a raw buffer directly to the connection, bypassing protocol serialization [index.d.ts:85]().

Sources: [index.d.ts:81-85]()

## Event System

The Client class emits events throughout the connection lifecycle and for each received packet.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Client as "Client"
    participant Auth as "Auth Module"
    participant RakNet as "RakNet"
    participant Server as "Server"
    
    User->>Client: createClient(options)
    Client->>Client: init()
    Client->>User: emit('connect_allowed')
    
    User->>Client: client.connect()
    Client->>Auth: authenticate() or createOfflineSession()
    Auth->>Client: emit('session', sessionData)
    
    Client->>RakNet: connection.connect()
    RakNet->>Server: RakNet handshake
    Server->>RakNet: Connection established
    RakNet->>Client: onConnected()
    
    Note over Client: status = Connecting
    
    alt Version >= 1.19.30
        Client->>Server: request_network_settings
        Server->>Client: network_settings
        Client->>Client: updateCompressorSettings()
    end
    
    Note over Client: status = Authenticating
    Client->>Client: emit('loggingIn')
    Client->>Server: login (JWT chains)
    Server->>Client: server_to_client_handshake
    Client->>Server: client_to_server_handshake
    Server->>Client: play_status(login_success)
    
    Note over Client: status = Initializing
    Client->>User: emit('join')
    
    Server->>Client: start_game, resource_packs, etc.
    Client->>Server: resource_pack_client_response
    Server->>Client: level_chunk (world data)
    Server->>Client: play_status(player_spawn)
    Client->>Server: set_local_player_as_initialized
    
    Note over Client: status = Initialized
    Client->>User: emit('spawn')
    
    loop Game packets
        Server->>Client: Game packets
        Client->>User: emit(packet_name, params)
        Client->>User: emit('packet', packet)
    end
```

**Diagram: Client Event Emission Sequence During Connection**

Sources: [src/client.js:73-192](), [src/createClient.js:41-89]()

### Lifecycle Events

| Event | Parameters | Description |
| :--- | :--- | :--- |
| `connect_allowed` | none | Emitted after initialization, before `connect()` [src/client.js:57]() |
| `session` | sessionData | Authentication completed, session tokens available [src/client.js:75]() |
| `loggingIn` | none | Login packet about to be sent [src/client.js:170]() |
| `join` | none | Successfully authenticated and encrypted [docs/API.md:35]() |
| `spawn` | none | Player has spawned in the world [src/client.js:189]() |
| `close` | none | Connection terminated [src/client.js:206]() |
| `kick` | packet | Server sent disconnect packet [src/client.js:175]() |
| `error` | error | A recoverable exception has happened [docs/API.md:39]() |

Sources: [docs/API.md:33-43](), [index.d.ts:152-156]()

### Automatic Client Behavior

The `createClient()` factory and `Client` class handle several protocol requirements automatically:

*   **Resource Pack Negotiation**: Automatically responds to `resource_packs_info` and `resource_pack_stack` packets with a "completed" status [src/createClient.js:45-56]().
*   **Keepalive**: For versions ≤ 1.20.80, the client automatically sends `tick_sync` packets every 500ms to maintain the connection [src/createClient.js:65-88]().
*   **Chunk Radius**: Automatically requests a chunk radius (default 10) after joining [src/createClient.js:62]().
*   **Initialization**: Sends `set_local_player_as_initialized` upon receiving the `player_spawn` status [src/client.js:179-192]().

Sources: [src/createClient.js:45-88](), [src/client.js:179-192]()

### Special Packet Handling

The client class includes built-in handlers for protocol-level packets:

*   **`onPlayStatus`**: Manages transitions between `Initializing` and `Initialized` states [src/client.js:179-192]().
*   **`onDisconnectRequest`**: Logs the reason and emits the `kick` event [src/client.js:173-177]().
*   **`updateCompressorSettings`**: Updates the internal `compressionAlgorithm` and `compressionThreshold` based on the server's `network_settings` [src/client.js:135-139]().

Sources: [src/client.js:135-192]()

## Error Handling

The client handles errors during packet processing and connection:

*   **Deserialization Errors**: If a packet fails to parse, the client emits an `error` event. If no listeners are attached, it dumps the failed buffer for debugging [src/client.js:218-226]().
*   **Connection Timeouts**: A timer (default 9s) ensures the client doesn't hang if the server doesn't respond [src/client.js:127-133]().
*   **Protocol Versioning**: Validates that the server's version is supported by checking against `minecraft-data` [src/client.js:60-71]().

Sources: [src/client.js:60-71](), [src/client.js:127-133](), [src/client.js:218-226]()

---

# Page: Authentication

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.js](index.js)
- [src/client/auth.js](src/client/auth.js)
- [src/handshake/login.js](src/handshake/login.js)
- [src/handshake/loginVerify.js](src/handshake/loginVerify.js)

</details>



This page explains the client authentication system in bedrock-protocol, covering online Xbox Live/Microsoft authentication, offline sessions, and Realms authentication. Authentication occurs before a client connects to a server and produces JWT chains that identify the player.

## Overview

The authentication system supports three modes:

| Mode | Description | Use Case | Authentication Provider |
|------|-------------|----------|------------------------|
| **Online** | Microsoft/Xbox Live authentication | Production servers requiring verified identities | `prismarine-auth` library |
| **Offline** | Self-signed JWT tokens | Local testing, LAN servers | Client generates own tokens |
| **Realms** | Xbox Live auth + Realm address resolution | Connecting to Minecraft Realms | `prismarine-realms` API |

Authentication is handled by [src/client/auth.js]() and integrated into the client creation process.

**Sources:** [src/client/auth.js:1-122](), [index.js:10-22]()

## Authentication Architecture

The following diagram maps the logical authentication flow to the specific code entities responsible for each step.

```mermaid
graph TB
    subgraph "Entry Point (index.js / src/createClient.js)"
        CREATE["createClient(options)"]
    end
    
    subgraph "Auth Logic (src/client/auth.js)"
        VAL["validateOptions(options)"]
        REALM_AUTH["realmAuthenticate(options)"]
        AUTH["authenticate(client, options)"]
        OFFLINE["createOfflineSession(client, options)"]
        POST["postAuthenticate(client, profile, auth)"]
    end
    
    subgraph "External Integration"
        PAUTH["PrismarineAuth (prismarine-auth)"]
        PREALMS["RealmAPI (prismarine-realms)"]
    end
    
    subgraph "JWT Generation (src/handshake/login.js)"
        GEN_ID["client.createClientChain(mojangKey, offline)"]
        GEN_USER["client.createClientUserChain(privateKey)"]
    end
    
    CREATE --> VAL
    VAL --> AUTH_TYPE{Mode?}
    
    AUTH_TYPE -- "Realms" --> REALM_AUTH
    AUTH_TYPE -- "Online" --> AUTH
    AUTH_TYPE -- "Offline" --> OFFLINE
    
    REALM_AUTH --> PREALMS
    PREALMS --> PAUTH
    
    AUTH --> PAUTH
    PAUTH -- "getMinecraftBedrockToken" --> POST
    OFFLINE --> POST
    
    POST -- "client.profile" --> GEN_ID
    GEN_ID --> GEN_USER
```

**Diagram: Authentication Logic to Code Entity Mapping**

**Sources:** [src/client/auth.js:8-115](), [src/handshake/login.js:12-92](), [index.js:10-22]()

## Authentication Functions

The authentication module exposes three primary functions:

### authenticate()
**Function:** `authenticate(client, options)` at [src/client/auth.js:64-94]()

Performs online Microsoft/Xbox Live authentication using device code flow. It uses `prismarine-auth` to obtain a Bedrock token which contains the Mojang/Xbox JWT chain [src/client/auth.js:68-72](). It then extracts the Xbox profile (XUID, displayName, identity) from the second JWT in the chain [src/client/auth.js:77-87]().

### createOfflineSession()
**Function:** `createOfflineSession(client, options)` at [src/client/auth.js:99-107]()

Creates a session for local use. It generates a UUID from the username using `uuidFrom` [src/client/auth.js:103]() and sets the XUID to "0" [src/client/auth.js:104]().

### realmAuthenticate()
**Function:** `realmAuthenticate(options)` at [src/client/auth.js:19-54]()

Uses `prismarine-realms` to resolve a Realm's IP and port. It supports joining via `realmId`, `realmInvite` code, or a `pickRealm` callback function [src/client/auth.js:35-44](). Once resolved, it overwrites `options.host` and `options.port` with the Realm's address [src/client/auth.js:52-53]().

**Sources:** [src/client/auth.js:19-107]()

## JWT Chain Generation

Once authenticated, the client must generate a "Chain" and "User Data" to send in the `Login` packet. This is handled by functions injected into the client by [src/handshake/login.js]().

### Identity Chain Generation
**Function:** `client.createClientChain(mojangKey, offline)` at [src/handshake/login.js:12-47]()

This function signs a JWT using the client's ECDH private key [src/handshake/login.js:13]().
- **Online:** Signs a payload containing the `identityPublicKey` provided by Mojang [src/handshake/login.js:39-42]().
- **Offline (OIDC):** If the protocol version is >= 944, it generates an OIDC-compatible token including the `clientX509` (public key), `xid` (XUID), and `identity` (UUID) [src/handshake/login.js:17-24]().
- **Offline (Legacy):** For older versions, it creates a payload with `extraData` containing the display name and XUID "0" [src/handshake/login.js:26-36]().

### User Chain Generation
**Function:** `client.createClientUserChain(privateKey)` at [src/handshake/login.js:49-92]()

Generates the second part of the login data, containing environmental and skin information.
- **Default Data:** Includes `DeviceOS`, `GameVersion`, `LanguageCode`, and `ServerAddress` [src/handshake/login.js:50-72]().
- **Skin Data:** Merges default skin data from `minecraft-data` with any `options.skinData` provided by the user [src/handshake/login.js:87-88]().
- **Version Checks:** Uses `client.versionGreaterThanOrEqualTo` to conditionally include fields like `TrustedSkin`, `OverrideSkin`, and `MemoryTier` required by newer protocol versions [src/handshake/login.js:79-85]().

**Sources:** [src/handshake/login.js:6-92]()

## Server-Side Verification

When a server receives these JWTs, it must verify them using `loginVerify.js`.

```mermaid
sequenceDiagram
    participant S as Server
    participant V as loginVerify.js
    participant J as jsonwebtoken

    S->>V: decodeLoginJWT(authChain, skinChain, token)
    V->>V: verifyAuth(authChain, token)
    
    alt Offline Mode
        V->>V: parseTokenData(token)
        V->>J: verify(token, clientPubKey)
    else Online Mode
        loop Each Token in Chain
            V->>J: verify(token, prevKey)
            Note right of V: Check if signed by Mojang PUBLIC_KEY
        end
    end
    
    V->>V: verifySkin(key, skinChain)
    V-->>S: { key, userData, skinData }
```

**Diagram: JWT Verification Sequence**

- **Identity Verification:** The server iterates through the chain. At least one token must be signed by the hardcoded Mojang `PUBLIC_KEY` [src/handshake/loginVerify.js:63-66]().
- **Key Extraction:** The server extracts the `identityPublicKey` from the chain to verify the subsequent Skin JWT [src/handshake/loginVerify.js:68-83]().
- **Offline Exception:** If `options.offline` is true, the server skips the Mojang signature requirement but still parses the token data [src/handshake/loginVerify.js:41-43]().

**Sources:** [src/handshake/loginVerify.js:13-100](), [src/handshake/constants.js]()

## Configuration Options

| Option | Type | Description |
| :--- | :--- | :--- |
| `username` | `string` | Microsoft email or offline display name. [src/client/auth.js:100]() |
| `offline` | `boolean` | If true, skips Microsoft auth and uses self-signed tokens. [src/handshake/login.js:16]() |
| `profilesFolder` | `string` | Path to store cached session tokens. Defaults to `nmp-cache`. [src/client/auth.js:9-11]() |
| `authTitle` | `string` | The Xbox Title ID to impersonate (default: Minecraft for Nintendo Switch). [src/client/auth.js:13]() |
| `onMsaCode` | `function` | Callback receiving device code info for user login. [src/client/auth.js:22]() |
| `realms` | `object` | Contains `realmId`, `realmInvite`, or `pickRealm`. [src/client/auth.js:35-40]() |
| `skinData` | `object` | Custom skin geometry and texture data. [src/handshake/login.js:87]() |

**Sources:** [src/client/auth.js:8-17](), [src/handshake/login.js:87]()

---

# Page: Connection Lifecycle

# Connection Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/API.md](docs/API.md)
- [src/client.js](src/client.js)
- [src/createClient.js](src/createClient.js)
- [src/handshake/constants.js](src/handshake/constants.js)
- [src/handshake/keyExchange.js](src/handshake/keyExchange.js)
- [src/serverPlayer.js](src/serverPlayer.js)

</details>



This document details the complete lifecycle of a client connection in the `bedrock-protocol` library. It covers the flow from initial instantiation through authentication, protocol handshaking, world spawning, and finally disconnection.

## Overview

The connection lifecycle is managed by the `Client` class, which extends the base `Connection` class. The state of the connection is tracked using the `ClientStatus` enum, ensuring that packets are only processed or sent when the connection is in the appropriate phase.

### Connection States

The lifecycle is governed by five distinct states:

| State | Value | Description |
|-------|-------|-------------|
| `Disconnected` | 0 | Initial state; no active network connection. |
| `Connecting` | 1 | RakNet transport is connecting or has just connected. |
| `Authenticating` | 2 | Exchanging login tokens and performing ECDH key exchange. |
| `Initializing` | 3 | Authenticated; waiting for world data (`start_game`) and resource packs. |
| `Initialized` | 4 | Fully spawned in-world and ready for gameplay. |

Sources: [src/connection.js:7-13]()

## Connection State Machine

The following diagram illustrates the transitions between code entities and the internal `ClientStatus`.

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Connecting : "Client.connect() calls RakClient.connect()"
    Connecting --> Authenticating : "sendLogin() or request_network_settings"
    Authenticating --> Initializing : "onHandshake() / server_to_client_handshake"
    Initializing --> Initialized : "onPlayStatus() with 'player_spawn'"
    Initialized --> Disconnected : "Client.close() or Client.disconnect()"
    
    note right of Disconnected
      State: ClientStatus.Disconnected
    end note
    note right of Connecting
      State: ClientStatus.Connecting
    end note
    note right of Authenticating
      State: ClientStatus.Authenticating
    end note
```

Sources: [src/client.js:14-133](), [src/connection.js:7-13](), [src/serverPlayer.js:141-146]()

## Connection Flow Architecture

This diagram maps the natural language flow to specific function calls and events within the codebase.

```mermaid
graph TD
    subgraph "Initialization Phase"
        Create["createClient()"] --> NewClient["new Client()"]
        NewClient --> Init["Client.init()"]
        Init --> RakInit["initRaknet()"]
    end

    subgraph "Authentication Phase"
        Init --> Connect["Client.connect()"]
        Connect --> Auth["auth.authenticate()"]
        Auth --> Session["emit('session')"]
        Session --> InternalConnect["Client._connect()"]
    end

    subgraph "Handshake Phase"
        InternalConnect --> RakConnect["RakClient.connect()"]
        RakConnect --> NetSettings["request_network_settings (1.19.30+)"]
        NetSettings --> Login["Client.sendLogin()"]
        Login --> KeyEx["KeyExchange()"]
    end

    subgraph "Spawn Phase"
        KeyEx --> Join["emit('join')"]
        Join --> ResPack["resource_packs_info handler"]
        ResPack --> PlayStatus["onPlayStatus()"]
        PlayStatus --> Spawn["emit('spawn')"]
    end

    style Create stroke-width:2px
    style Spawn stroke-width:2px
```

Sources: [src/createClient.js:10-43](), [src/client.js:42-58](), [src/client.js:109-133](), [src/handshake/keyExchange.js:11-87]()

## Detailed Connection Phases

### Phase 1: Initialization and Version Detection
When `createClient` is called, it defaults to `delayedInit: true` [src/createClient.js:12](). This allows the library to perform an unauthenticated RakNet ping to the server to retrieve the `ServerAdvertisement`. This data is used to automatically match the server's protocol version and port if not explicitly provided [src/createClient.js:19-28]().

Once the version is determined, `client.init()` is called to:
1. Initialize the `ProtoDef` serializer and deserializer for the specific version [src/client.js:44-45]().
2. Load version-specific features (e.g., `newLoginIdentityFields`) [src/client.js:46]().
3. Initialize the RakNet backend (native, worker, or JS) [src/client.js:52-55]().

### Phase 2: Authentication and Session
The `client.connect()` method triggers the authentication flow [src/client.js:73]().
- **Online Mode**: Calls `auth.authenticate()` to interact with Microsoft/Xbox Live services [src/client.js:81]().
- **Offline Mode**: Calls `auth.createOfflineSession()` to generate a local UUID and identity [src/client.js:79]().
- Both paths eventually emit a `session` event, which triggers the actual UDP connection via `_connect` [src/client.js:75]().

### Phase 3: The Protocol Handshake
The handshake sequence differs by version:
- **1.19.30 and newer**: The client first sends `request_network_settings` [src/client.js:114-115](). The server responds with compression algorithms and thresholds. The client then updates its `compressionAlgorithm` and sends the `login` packet [src/client.js:135-141]().
- **Older Versions**: The client sends the `login` packet immediately upon connection [src/client.js:117]().

The `login` packet contains two JWT chains: the `identity` chain (XBL tokens) and the `client` chain (skin and device data) [src/client.js:163-171]().

### Phase 4: Encryption and Joining
Upon receiving the `login` packet, the server initiates a `KeyExchange` [src/handshake/keyExchange.js:11]().
1. The server sends a `server_to_client_handshake` containing a JWT with its public key and a salt [src/handshake/keyExchange.js:42]().
2. The client derives a shared secret using ECDH and its own private key [src/handshake/keyExchange.js:67]().
3. The client enables AES-256 CFB8 encryption and sends a `client_to_server_handshake` [src/handshake/keyExchange.js:76-80]().
4. The client state moves to `Initializing` and emits the `join` event [src/handshake/keyExchange.js:81-82]().

### Phase 5: Resource Packs and Spawning
In `createClient.js`, logic is attached to handle the mandatory resource pack flow:
1. **Resource Packs**: The client responds to `resource_packs_info` and `resource_pack_stack` with a "completed" status [src/createClient.js:45-56]().
2. **Initialization**: The client sends `client_cache_status` and `request_chunk_radius` [src/createClient.js:58-62]().
3. **Spawning**: When the server sends a `play_status` packet with the value `player_spawn`, the client transitions to `Initialized` [src/client.js:181-182]().
4. **Final Step**: If `autoInitPlayer` is true, the client sends `set_local_player_as_initialized` to the server [src/client.js:185-188](). This triggers the `spawn` event [src/client.js:189]().

## Disconnection and Termination

Connections can be closed gracefully or terminated by the remote peer.

| Method/Event | Description | Code Reference |
|--------------|-------------|----------------|
| `client.disconnect()` | Sends a `disconnect` packet to the server before closing the socket. | [src/client.js:194-202]() |
| `client.close()` | Immediately destroys the RakNet connection and clears intervals (like keep-alives). | [src/client.js:204-214]() |
| `onDisconnectRequest` | Triggered when the server sends a `disconnect` packet. Emits `kick`. | [src/client.js:173-177]() |
| `onCloseConnection` | Triggered when the underlying RakNet transport is lost. | [src/client.js:120-123]() |

Sources: [src/client.js:173-214](), [src/createClient.js:85-88]()

---

# Page: Packet Handling

# Packet Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client.js](src/client.js)
- [src/serverPlayer.js](src/serverPlayer.js)

</details>



This page explains how to send and receive Minecraft Bedrock protocol packets using the `bedrock-protocol` library. It covers the `write()` and `queue()` methods for sending packets, the event system for receiving packets, and the internal batching and framing mechanisms that optimize network performance.

Both `Client` and `Player` (server-side) classes inherit from the `Connection` base class, which provides the core packet handling methods. This document focuses on client usage, but the same principles apply to server-side packet handling.

Sources: [src/connection.js:1-5](), [src/client.js:14-20](), [src/serverPlayer.js:9-11]()

## Receiving Packets

Incoming packets flow through several transformation layers before being emitted as events that application code can listen for.

### Packet Reception Pipeline

**Diagram: Packet Reception Pipeline**

```mermaid
graph TB
    RakNet["RakClient / RakServer<br/>onEncapsulated()"] --> handle["Connection.handle(buffer)"]
    handle --> CheckHeader{"Check batch header<br/>(0xFE)"}
    CheckHeader -->|Valid| CheckEncryption{"encryptionEnabled?"}
    CheckHeader -->|Invalid| Error["Throw Error"]
    
    CheckEncryption -->|Yes| decrypt["decrypt(buffer)"]
    CheckEncryption -->|No| FramerDecode["Framer.decode(buffer)"]
    
    decrypt --> onDecryptedPacket["onDecryptedPacket(buffer)"]
    onDecryptedPacket --> FramerGetPackets["Framer.getPackets(buffer)"]
    FramerDecode --> MultiplePackets["Array of packet buffers"]
    FramerGetPackets --> MultiplePackets
    
    MultiplePackets --> readPacket["readPacket(buffer)"]
    readPacket --> parsePacketBuffer["deserializer.parsePacketBuffer(buffer)"]
    parsePacketBuffer --> PacketObject["{ name, params }"]
    
    PacketObject --> EmitGeneric["emit('packet', des)"]
    PacketObject --> EmitSpecific["emit(name, params)"]
```

The `Connection.handle()` method is the entry point for incoming data from the RakNet layer. It validates the batch header, handles optional decryption, and utilizes the `Framer` to decompress and split the batch into individual packet buffers. These buffers are then passed to `readPacket()` for deserialization into JavaScript objects.

Sources: [src/connection.js:179-196](), [src/client.js:96-99](), [src/serverPlayer.js:161-163]()

### Listening for Packets

Application code listens for packets using standard Node.js `EventEmitter` patterns. Each packet type is emitted with both a generic `'packet'` event and a specific event named after the packet.

**Event Types**

| Event Name | Emitted When | Parameters |
|------------|--------------|------------|
| `'packet'` | Any packet is successfully received | `des` (The deserialized packet object) |
| `<packet_name>` | A specific packet type is received | `params` (The packet's payload data) |
| `'error'` | Deserialization fails | `Error` object |

**Example: Listening for Chat Messages**

```javascript
// Listen for specific packet type
client.on('text', (packet) => {
  console.log(`${packet.source_name}: ${packet.message}`)
})

// Listen for all packets
client.on('packet', (des) => {
  console.log('Received:', des.data.name, des.data.params)
})
```

Sources: [src/serverPlayer.js:201-202](), [src/client.js:279-281]()

### Internal Packet Processing

The `Client.readPacket()` and `Player.readPacket()` methods process certain packets internally to manage the connection state machine before emitting them to application code.

**Diagram: Special Packet Handling in Client.readPacket()**

```mermaid
graph TD
    readPacket["Client.readPacket(buffer)"] --> TryCatch{"Try deserialize"}
    TryCatch -->|Error| DumpBuffer["deserializer.dumpFailedBuffer()"]
    TryCatch -->|Success| Switch{"switch(des.data.name)"}
    DumpBuffer --> EmitError["emit('error')"]
    
    Switch -->|"server_to_client_handshake"| EmitHandshake["emit('client.server_handshake')"]
    Switch -->|"network_settings"| UpdateCompressor["updateCompressorSettings(packet)"]
    Switch -->|"disconnect"| OnDisconnect["onDisconnectRequest(packet)"]
    Switch -->|"start_game"| StoreGameData["Store startGameData"]
    Switch -->|"play_status"| OnPlayStatus["onPlayStatus(packet)"]
    Switch -->|Other| CheckStatus{"status >= Initializing?"}
    
    UpdateCompressor --> CheckIfConnecting{"status == Connecting?"}
    CheckIfConnecting -->|Yes| SendLogin["sendLogin()"]
    CheckIfConnecting -->|No| EmitPacket
    
    OnDisconnect --> Close["close()"]
    OnPlayStatus --> MaybeSpawn{"autoInitPlayer &&<br/>status == Initializing?"}
    MaybeSpawn -->|Yes| WriteInit["write('set_local_player_as_initialized')"]
    MaybeSpawn -->|No| EmitPacket
    WriteInit --> EmitSpawn["emit('spawn')"]
    
    CheckStatus -->|No| LogIgnore["Log and return"]
    CheckStatus -->|Yes| EmitPacket["emit(name, params)<br/>emit('packet', des)"]
```

**Key Internal Packets (Client)**

| Packet Name | Internal Action |
|-------------|-----------------|
| `server_to_client_handshake` | Emits internal event to trigger ECDH key exchange. |
| `network_settings` | Updates `compressionAlgorithm` and `compressionThreshold`. Triggers `sendLogin()` if status is `Connecting`. |
| `disconnect` | Calls `onDisconnectRequest()`, logs reason, and closes the connection. |
| `start_game` | Stores `runtime_entity_id` and other world data in `this.startGameData`. |
| `play_status` | If `status` is `player_spawn`, sets status to `Initialized` and emits `'spawn'`. |

Sources: [src/client.js:218-281](), [src/client.js:135-139](), [src/client.js:173-177](), [src/client.js:179-192]()

## Sending Packets

The `Connection` class provides two primary methods for sending packets: `write()` for immediate delivery and `queue()` for batched delivery.

### write() vs queue()

**Diagram: Packet Sending Logic**

```mermaid
graph TB
    subgraph "write(name, params)"
        write["Connection.write(name, params)"] --> ProcessOutbound1["_processOutbound(name, params)"]
        ProcessOutbound1 --> CreateBuffer1["serializer.createPacketBuffer()"]
        CreateBuffer1 --> SendImmediate["sendBuffer(buffer, true)"]
    end
    
    subgraph "queue(name, params)"
        queue["Connection.queue(name, params)"] --> ProcessOutbound2["_processOutbound(name, params)"]
        ProcessOutbound2 --> CreateBuffer2["serializer.createPacketBuffer()"]
        CreateBuffer2 --> CheckLevelChunk{"name == 'level_chunk'?"}
        CheckLevelChunk -->|Yes| SendBuffer["sendBuffer(buffer, true)"]
        CheckLevelChunk -->|No| AddToQueue["sendQ.push(buffer)"]
    end
    
    SendImmediate --> FramerEncode["Framer.encode()"]
    SendBuffer --> FramerEncode
    AddToQueue --> TickInterval["_tick() every 20ms"]
    TickInterval --> FramerEncode
    FramerEncode --> EncryptAndSend["Encrypt and RakNet.sendReliable()"]
```

**Method Comparison**

| Method | Use Case | Network Efficiency | Latency |
|--------|----------|-------------------|---------|
| `write(name, params)` | Critical packets (handshake, disconnect) | Lower (one batch per packet) | Minimal |
| `queue(name, params)` | Regular game packets (movement, chat) | Higher (multiple packets per batch) | Up to 20ms |
| `sendBuffer(buffer, immediate)` | Sending raw buffers or pre-serialized data | Depends on `immediate` flag | Variable |

Sources: [src/connection.js:81-93](), [src/connection.js:95-106](), [src/connection.js:132-145]()

### Packet Queue and Batching

The `queue()` method populates an internal array (`sendQ`) that is flushed periodically. This significantly reduces CPU and network overhead by compressing multiple packets together.

**Queue System Components**

| Property | Type | Purpose |
|----------|------|---------|
| `sendQ` | `Array<Buffer>` | Buffers of serialized packets waiting to be sent. |
| `sendIds` | `Array<string>` | Names of queued packets (used for debug logging). |
| `loop` | `Interval` | A timer that executes `_tick()` every 20ms. |
| `_tick()` | Method | Combines all buffers in `sendQ` into a single batch and sends it. |

**Special Case: level_chunk Packets**
The `queue()` method explicitly checks for `level_chunk` packets. These are sent immediately via `sendBuffer(buffer, true)` because they are usually very large and would bloat a standard batch, potentially exceeding RakNet's MTU or causing lag spikes.

Sources: [src/connection.js:95-106](), [src/connection.js:108-127]()

### Encryption and Compression

The `Connection` class manages the transition from unencrypted/uncompressed communication to the secure state required after login.

**Compression Settings**

| Setting | Default | Description |
|---------|---------|-------------|
| `compressionAlgorithm` | `'deflate'` | Algorithm used for batching (e.g., `'zlib'`, `'snappy'`, `'none'`). |
| `compressionThreshold` | `512` | Minimum batch size in bytes before compression is applied. |
| `compressionReady` | `false` | Set to `true` once `network_settings` are negotiated. |

On version 1.19.30 and above, the client starts with `compressionAlgorithm` set to `'none'`. It only enables compression after receiving the `network_settings` packet from the server.

Sources: [src/client.js:25-27](), [src/client.js:135-139](), [src/serverPlayer.js:45-55]()

## Connection Status

The `status` property (from `ClientStatus`) dictates which packets are allowed to be processed. This prevents "state-jumping" attacks or errors where game packets are handled before authentication is complete.

| Status | Value | Role |
|--------|-------|------|
| `Disconnected` | `0` | Initial state or after connection loss. |
| `Connecting` | `1` | TCP/UDP connection established; waiting for network settings. |
| `Authenticating` | `2` | Login/Identity exchange in progress. |
| `Initializing` | `3` | Encryption enabled; waiting for world data/spawn. |
| `Initialized` | `4` | Player is spawned and active in the world. |

Sources: [src/connection.js:7-13](), [src/client.js:113-118](), [src/serverPlayer.js:190-194]()

## Error Handling

If the `deserializer` fails to parse a packet buffer, the `readPacket` method attempts to provide debugging information.

1.  **Catch Error**: The parsing logic is wrapped in a try-catch block.
2.  **Check Listeners**: If there are listeners for the `'error'` event, the error is emitted.
3.  **Buffer Dump**: If no listeners exist or if `isDebug` is enabled, `deserializer.dumpFailedBuffer(packet)` is called to print a hex dump of the problematic data to the console.
4.  **Disconnect**: On the server-side (`Player`), a deserialization error results in an immediate `this.disconnect('Server error')`.

Sources: [src/client.js:218-226](), [src/serverPlayer.js:161-168]()

---

# Page: Server API

# Server API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.d.ts](index.d.ts)
- [src/createServer.js](src/createServer.js)
- [src/server.js](src/server.js)

</details>



The Server API provides the core functionality for creating and managing Minecraft Bedrock Edition servers. This system handles client connections, manages player sessions, and provides the foundational infrastructure for hosting multiplayer experiences. The server manages the entire lifecycle from startup to shutdown, including network configuration, client authentication coordination, and packet distribution.

For information about managing individual connected players, see [Player Management](#5.1). For details about authentication verification processes, see [Authentication Verification](#5.2). For server discovery and advertisement configuration, see [Server Advertisement](#5.3).

## Server Creation and Configuration

The primary entry point for creating servers is the `createServer` function, which instantiates and starts a `Server` object with the provided configuration options.

Title: Server Creation Architecture
```mermaid
graph TB
    subgraph "Entry Point"
        createServer["createServer()"]
    end

    subgraph "Core Entity Space"
        ServerClass["class Server"]
        ServerOptions["interface ServerOptions"]
        RakServer["class RakServer"]
        ServerAdvertisement["class ServerAdvertisement"]
    end
    
    createServer --> ServerClass
    ServerOptions --> ServerClass
    ServerClass --> RakServer
    
    ServerOptions --> motd["motd configuration"]
    ServerOptions --> maxPlayers["maxPlayers limit"]
    ServerOptions --> advertisementFn["advertisementFn callback"]
    
    ServerClass --> serializer["createSerializer()"]
    ServerClass --> deserializer["createDeserializer()"] 
    ServerClass --> ServerAdvertisement
```

**Server Creation Flow**

Sources: [src/createServer.js:3-8](), [src/server.js:9-30](), [index.d.ts:53-63]()

### Configuration Options

The `ServerOptions` interface extends the base `Options` with server-specific parameters:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `maxPlayers` | `number` | 3 | Maximum concurrent players |
| `motd.motd` | `string` | - | Message of the day header |
| `motd.levelName` | `string` | - | World/level name displayed |
| `advertisementFn` | `function` | - | Custom advertisement generator |

The server inherits all base networking options including `host`, `port`, `version`, `offline`, and `raknetBackend` configuration.

Sources: [index.d.ts:53-63](), [src/server.js:13-14]()

## Server Lifecycle Management

The server lifecycle consists of initialization, listening, and shutdown phases managed through key methods.

Title: Server Lifecycle State Transitions
```mermaid
graph LR
    constructor["Server()"] --> validateOptions["validateOptions()"]
    validateOptions --> loadFeatures["_loadFeatures()"]
    loadFeatures --> listen["listen()"]
    
    listen --> raknetListen["raknet.listen()"]
    raknetListen --> bindHandlers["Bind event handlers"]
    bindHandlers --> startTimer["setInterval(updateAdvertisement)"]
    
    close["close()"] --> disconnectClients["Player.disconnect()"]
    disconnectClients --> clearTimer["clearInterval(serverTimer)"]
    clearTimer --> raknetClose["raknet.close()"]
```

**Server Lifecycle State Transitions**

Sources: [src/server.js:119-141](), [src/server.js:143-156]()

### Initialization Process

During construction, the server performs several setup operations:

1. **Options Validation**: Validates configuration parameters against supported values via `validateOptions`.
2. **Feature Loading**: Loads version-specific protocol features from `minecraft-data` in `_loadFeatures`.
3. **Protocol Setup**: Creates `serializer` and `deserializer` for the target version.
4. **Compression Configuration**: Sets up packet compression algorithm and parameters via `setCompressor`.
5. **RakNet Backend**: Initializes the appropriate `RakServer` implementation.

Sources: [src/server.js:10-30](), [src/server.js:32-41](), [src/server.js:43-65]()

### Network Binding

The `listen()` method binds the server to the configured network address:

```javascript
// Simplified flow from src/server.js
await server.listen() // Binds to host:port
```

This process includes:
- Creating and configuring the `RakServer` instance.
- Binding event handlers (`onOpenConnection`, `onCloseConnection`, `onEncapsulated`) for connection management.
- Starting a 1-second interval timer for `updateAdvertisement`.
- Error handling for port binding failures.

Sources: [src/server.js:119-141]()

## Client Connection Management

The server maintains active client connections through a comprehensive management system that tracks player states and handles connection lifecycle events.

Title: Connection Routing Architecture
```mermaid
graph TB
    subgraph "RakNet Events"
        onOpenConnection["onOpenConnection(conn)"]
        onCloseConnection["onCloseConnection(conn)"]  
        onEncapsulated["onEncapsulated(buffer, address)"]
    end
    
    subgraph "Server State"
        clients["this.clients: Map<string, Player>"]
        clientCount["this.clientCount: number"]
    end
    
    subgraph "Player Entities"
        Player["class Player (serverPlayer.js)"]
        playerHandle["player.handle(buffer)"]
        playerClose["player.close()"]
    end
    
    onOpenConnection --> Player
    Player --> clients
    onOpenConnection --> clientCount
    
    onCloseConnection --> playerClose
    onCloseConnection --> clients
    
    onEncapsulated --> playerHandle
    clients --> playerHandle
```

**Client Connection Management Architecture**

Sources: [src/server.js:84-109](), [src/server.js:23-26]()

### Connection Tracking

The server maintains client state through several mechanisms:

- **this.clients**: An object mapping network addresses to `Player` instances.
- **this.clientCount**: Tracks active connection count for advertisement.
- **Address-based Indexing**: Uses the RakNet connection address as the unique client identifier.

Each new connection triggers the `onOpenConnection` handler which:
1. Creates a new `Player` instance (from `src/serverPlayer.js`).
2. Stores the player in `this.clients`.
3. Increments `this.clientCount`.
4. Emits a `connect` event with the player object.

Sources: [src/server.js:84-91](), [src/server.js:3]()

### Packet Distribution

Incoming packets are routed to the appropriate client through the `onEncapsulated` handler:

```javascript
// Simplified packet routing from src/server.js:100-109
onEncapsulated = (buffer, address) => {
  const client = this.clients[address]
  if (client) {
    process.nextTick(() => client.handle(buffer))
  }
}
```

This ensures packets are processed asynchronously and only by identified clients.

Sources: [src/server.js:99-108]()

## Network Configuration

The server provides extensive network configuration options for compression, batching, and protocol handling.

### Compression Management

The server supports multiple compression algorithms configured through `setCompressor()`:

| Algorithm | Header Value | Use Case |
|-----------|--------------|----------|
| `none` | 255 | Development/debugging |
| `deflate` | 0 | Standard compression |
| `snappy` | 1 | High-performance compression |

Compression settings are applied server-wide and synchronized to all connected clients through network settings packets during the handshake.

Sources: [src/server.js:43-65]()

### Protocol Version Handling

The server includes version comparison utilities for protocol compatibility:

```mermaid
graph LR
    versionCheck["Version Comparison"]
    versionCheck --> versionLessThan["versionLessThan()"]
    versionCheck --> versionGreaterThan["versionGreaterThan()"] 
    versionCheck --> versionGreaterThanOrEqualTo["versionGreaterThanOrEqualTo()"]
    
    protocolVersion["options.protocolVersion"]
    Versions["Options.Versions"]
    
    protocolVersion --> versionCheck
    Versions --> versionCheck
```

**Version Comparison System**

These methods enable version-specific feature detection and compatibility handling throughout the server implementation.

Sources: [src/server.js:72-82]()

## Event System

The server extends `EventEmitter` to provide a comprehensive event-driven architecture for handling client lifecycle and custom logic integration.

### Core Events

| Event | Parameters | Description |
|-------|------------|-------------|
| `connect` | `(player: Player)` | New client connected and a `Player` instance created |

The `connect` event is emitted in `onOpenConnection` as soon as the RakNet handshake is complete and a `Player` instance is initialized.

Sources: [src/server.js:90](), [index.d.ts:168-169]()

## Server Advertisement Integration

The server integrates with the advertisement system to provide server discovery and status information to clients.

Title: Advertisement Update Logic
```mermaid
graph TB
    getAdvertisement["getAdvertisement()"]
    advertisementFn["options.advertisementFn"]
    defaultAdvertisement["this.advertisement"]
    
    getAdvertisement --> advertisementFn
    getAdvertisement --> defaultAdvertisement
    
    defaultAdvertisement --> playersOnline["Update playersOnline"]
    playersOnline --> clientCount["this.clientCount"]
    
    serverTimer["this.serverTimer"]
    updateAdvertisement["raknet.updateAdvertisement()"]
    
    serverTimer --> updateAdvertisement
    updateAdvertisement --> getAdvertisement
```

**Advertisement Update Cycle**

The server automatically triggers RakNet to update its pong data every second via `this.serverTimer`.

Sources: [src/server.js:111-118](), [src/server.js:137-139]()

### Advertisement Customization

The server supports custom advertisement generation through the `advertisementFn` option in `ServerOptions`. When no custom function is provided, the server uses the internal `ServerAdvertisement` instance with automatic player count updates.

Sources: [src/server.js:111-118](), [index.d.ts:62]()

---

# Page: Player Management

# Player Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client.js](src/client.js)
- [src/server.js](src/server.js)
- [src/serverPlayer.js](src/serverPlayer.js)

</details>



## Purpose and Scope

This document covers the management of individual client connections on the server side of `bedrock-protocol`. It focuses on the `Player` class (defined in `src/serverPlayer.js`), which represents a connected client from the server's perspective, and how the `Server` class manages multiple player instances and their lifecycle.

---

## The Player Class

The `Player` class extends the `Connection` base class and represents a single client connection managed by a server. Each client that connects to the server is assigned its own `Player` instance to manage its unique state, such as authentication data, encryption keys, and packet queues.

### Class Structure

```mermaid
classDiagram
    class Connection {
        +ClientStatus status
        +queue(name, params)
        +write(name, params)
        +handle(buffer)
        +startQueue()
        +close()
    }
    
    class Server {
        +Object~string,Player~ clients
        +int clientCount
        +serializer
        +deserializer
        +options
        +onOpenConnection(conn)
        +onCloseConnection(conn, reason)
        +onEncapsulated(buffer, address)
    }
    
    class Player {
        +Server server
        +connection raknetConnection
        +Object userData
        +Object skinData
        +Object profile
        +int version
        +getUserData()
        +sendNetworkSettings()
        +handleClientProtocolVersion(clientVersion)
        +onLogin(packet)
        +sendDisconnectStatus(playStatus)
        +disconnect(reason, hide)
        +onHandshake()
        +readPacket(packet)
    }
    
    Connection <|-- Player
    Server "1" --> "*" Player : manages
    Server ..> Player : creates via onOpenConnection
```

**Sources:** [src/serverPlayer.js:9-11](), [src/server.js:23-25](), [src/server.js:84-91](), [src/connection.js:14-20]()

### Inheritance from Connection

The `Player` class inherits core protocol logic from the `Connection` base class [src/serverPlayer.js:9](). This provides:
- **Packet Handling:** Methods like `write()` and `handle()` for processing raw buffers [src/connection.js:106-120]().
- **Queuing:** A batched queuing system via `queue()` and `startQueue()` to optimize network usage [src/connection.js:63-95]().
- **Status Management:** Tracking the connection state via the `ClientStatus` enum [src/connection.js:1-12]().

### Player Initialization

When a new client connects, the `Server` triggers `onOpenConnection` [src/server.js:84-91](). It instantiates a new `Player`, passing the server instance and the RakNet connection object.

```mermaid
sequenceDiagram
    participant RakNet as "RakNet Server"
    participant Server as "Server"
    participant Player as "Player Instance"
    
    RakNet->>Server: onOpenConnection(conn)
    Server->>Player: new Player(server, conn)
    Note over Player: Inherits Serializer/Features from Server
    Player->>Player: KeyExchange(this, server, options)
    Player->>Player: Login(this, server, options)
    Player->>Player: LoginVerify(this, server, options)
    Player->>Player: startQueue()
    Player->>Player: status = Authenticating
    Server->>Server: clients[conn.address] = player
    Server->>Server: clientCount++
    Server->>Server: emit('connect', player)
```

**Sources:** [src/server.js:84-91](), [src/serverPlayer.js:10-39]()

The `Player` instance copies several properties from the `Server` to ensure consistency across all connections:

| Property | Source | Purpose |
|---------|--------|---------|
| `features` | `server.features` | Version-specific protocol features [src/serverPlayer.js:13]() |
| `serializer` | `server.serializer` | Protocol-specific packet encoder [src/serverPlayer.js:14]() |
| `deserializer` | `server.deserializer` | Protocol-specific packet decoder [src/serverPlayer.js:15]() |
| `compressionAlgorithm` | `server.compressionAlgorithm` | Algorithm used for batching (deflate/snappy) [src/serverPlayer.js:33]() |

---

## Player Lifecycle

### Status Transitions

Players move through states defined in `ClientStatus` [src/connection.js:1-12]().

```mermaid
stateDiagram-v2
    [*] --> Authenticating: Player created
    Authenticating --> Initializing: onHandshake() (login_success)
    Initializing --> Initialized: set_local_player_as_initialized
    Authenticating --> Disconnected: Auth failure / disconnect()
    Initializing --> Disconnected: Kick / close()
    Initialized --> Disconnected: disconnect()
    Disconnected --> [*]
```

**Sources:** [src/serverPlayer.js:24](), [src/serverPlayer.js:144](), [src/serverPlayer.js:190](), [src/serverPlayer.js:158]()

### Initial Connection (Authenticating)

Upon connection, the player enters the `Authenticating` state [src/serverPlayer.js:24]().

#### Modern Flow (1.19.30+)
1. Client sends `request_network_settings` [src/serverPlayer.js:174]().
2. Server validates protocol version via `handleClientProtocolVersion()` [src/serverPlayer.js:175]().
3. Server sends `network_settings` packet [src/serverPlayer.js:45-55]().
4. Compression is enabled (`compressionReady = true`) [src/serverPlayer.js:54]().

#### Login Processing
The `onLogin()` method processes the `login` packet [src/serverPlayer.js:70](). It parses the identity and client tokens:
- **JWT Decoding:** Extracts `userData`, `skinData`, and the client's public `key` [src/serverPlayer.js:80-95]().
- **Profile Mapping:** Populates `this.profile` with `name`, `uuid`, and `xuid` [src/serverPlayer.js:106-110]().
- **Encryption Start:** Emits `server.client_handshake` to trigger the ECDH key exchange [src/serverPlayer.js:102]().

**Sources:** [src/serverPlayer.js:70-113](), [src/serverPlayer.js:172-184]()

### Join and Spawn

Once encryption is established and the `client_to_server_handshake` is received:
1. **Join:** `onHandshake()` is called, sending a `play_status` of `login_success` [src/serverPlayer.js:141-146](). Status becomes `Initializing`.
2. **Spawn:** When the client is ready, it sends `set_local_player_as_initialized` [src/serverPlayer.js:189](). Status becomes `Initialized`, and the server emits `spawn` [src/serverPlayer.js:193]().

---

## Server Player Management

The `Server` class (in `src/server.js`) acts as a container and router for all `Player` instances.

### Player Registry
The server maintains a map of active connections:
- `this.clients`: A dictionary where the key is the remote address (IP:Port) and the value is the `Player` instance [src/server.js:24]().
- `this.clientCount`: An integer tracking the total number of connected clients [src/server.js:25]().

### Packet Routing
When RakNet receives a packet, the server routes it to the correct player in `onEncapsulated` [src/server.js:100-109]():
1. Look up the client by address [src/server.js:101]().
2. Call `client.handle(buffer)` on the next tick [src/server.js:108]().

### Server-Wide Disconnection
When `server.close()` is called, it iterates through all clients and calls `client.disconnect()` [src/server.js:144-148](). It waits 60ms before closing the RakNet socket to allow disconnect packets to be sent [src/server.js:155-156]().

---

## Player Methods and Properties

### Key Properties

| Property | Description |
|----------|-------------|
| `userData` | Contains `extraData` from the identity JWT (XUID, displayName) [src/serverPlayer.js:104](). |
| `skinData` | Contains the player's skin geometry and texture data [src/serverPlayer.js:105](). |
| `profile` | A simplified object: `{ name, uuid, xuid }` [src/serverPlayer.js:106-110](). |
| `status` | Current `ClientStatus` (Authenticating, Initializing, Initialized, Disconnected) [src/serverPlayer.js:24](). |

### Key Methods

- **`getUserData()`**: Returns the player's identity information [src/serverPlayer.js:41-43]().
- **`sendNetworkSettings()`**: Sends compression and throttling configuration to the client [src/serverPlayer.js:45-55]().
- **`disconnect(reason, hide)`**: Sends a `disconnect` packet and closes the connection after 100ms [src/serverPlayer.js:128-137]().
- **`sendDisconnectStatus(playStatus)`**: Kicks a player during the login phase with a specific status code [src/serverPlayer.js:119-123]().

---

## Cleanup and Disconnection

Player cleanup is handled in `close(reason)` [src/serverPlayer.js:148]():
1. Emits the `close` event [src/serverPlayer.js:150]().
2. Clears internal packet queues (`q`, `q2`) [src/serverPlayer.js:153-154]().
3. Clears the queue loop interval [src/serverPlayer.js:155]().
4. Closes the underlying RakNet connection [src/serverPlayer.js:156]().
5. Removes all event listeners to prevent memory leaks [src/serverPlayer.js:157]().
6. Sets status to `Disconnected` [src/serverPlayer.js:158]().

**Sources:** [src/serverPlayer.js:148-160](), [src/server.js:93-98]()

---

# Page: Authentication Verification

# Authentication Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/auth.js](src/client/auth.js)
- [src/handshake/constants.js](src/handshake/constants.js)
- [src/handshake/login.js](src/handshake/login.js)
- [src/handshake/loginVerify.js](src/handshake/loginVerify.js)

</details>



Server-side authentication verification processes incoming client login requests, validates JWT certificate chains, and establishes authenticated player sessions. The verification is performed by the `Player` class in [src/serverPlayer.js]() using methods provided by the `LoginVerify` module from [src/handshake/loginVerify.js]().

For client-side authentication (Xbox Live login and token generation), see page 4.1. For encryption setup after authentication, see page 7.

## Overview

The authentication verification system validates client identity through JWT token verification. The `LoginVerify` module is initialized during `Player` construction at [src/serverPlayer.js:21]() and provides the `decodeLoginJWT` method used to verify the client's certificate chain. The system supports both Xbox Live online authentication and offline mode verification, including the newer OIDC-style offline login for protocol versions 944 and above [src/handshake/login.js:10]().

**Key Components:**
- **Player class**: Server-side representation of connected clients [src/serverPlayer.js:9-201]()
- **LoginVerify module**: Provides JWT verification methods [src/handshake/loginVerify.js:6-100]()
- **decodeLoginJWT method**: Core verification function called at [src/serverPlayer.js:92]()

Sources: [src/serverPlayer.js:1-21](), [src/handshake/loginVerify.js:1-6]()

## Authentication Flow

The authentication verification process spans multiple packet exchanges from initial connection to player spawn. The `Player` instance processes packets in `readPacket` method [src/serverPlayer.js:158-200]() and routes them to specific handlers.

### Connection to Authentication Sequence

```mermaid
sequenceDiagram
    participant Client as "Minecraft Client"
    participant Server as "Server"
    participant Player as "Player"
    participant LoginVerify as "LoginVerify"
    
    Server->>Player: "new Player(server, conn)"
    Note over Player: "status = ClientStatus.Authenticating"
    Player->>Player: "LoginVerify(this, server, options)"
    Note over Player: "Adds decodeLoginJWT method"
    
    alt Protocol >= 1.19.30
        Client->>Player: "request_network_settings"
        Player->>Player: "handleClientProtocolVersion()"
        alt Version Compatible
            Player->>Player: "sendNetworkSettings()"
            Player->>Client: "network_settings"
        else Version Incompatible
            Player->>Client: "play_status(failed_*)"
        end
    end
    
    Client->>Player: "login"
    Player->>Player: "onLogin(packet)"
    Player->>Player: "JSON.parse(tokens.identity)"
    Player->>Player: "this.decodeLoginJWT(chain, skinChain, authToken)"
    LoginVerify-->>Player: "{key, userData, skinData}"
    Player->>Player: "emit('server.client_handshake', {key})"
    Note over Player: "Triggers encryption start"
    Player->>Client: "server_to_client_handshake"
    
    Client->>Player: "client_to_server_handshake"
    Player->>Player: "onHandshake()"
    Player->>Client: "play_status(login_success)"
    Note over Player: "status = ClientStatus.Initializing"
    Player->>Player: "emit('join')"
```

Sources: [src/serverPlayer.js:10-24](), [src/serverPlayer.js:70-110](), [src/serverPlayer.js:138-143](), [src/serverPlayer.js:158-185](), [src/handshake/loginVerify.js:86-90]()

### JWT Token Structure and Parsing

The `login` packet contains two JWT token fields that are parsed in the `onLogin` method [src/serverPlayer.js:70-110]().

**JWT Token Processing in onLogin**

```mermaid
graph TB
    subgraph "Login Packet Structure"
        LoginPkt["packet.data.params"]
        Tokens["tokens object"]
        IdentityStr["tokens.identity<br/>(JSON string)"]
        ClientStr["tokens.client<br/>(JWT string)"]
    end
    
    subgraph "Identity Chain Parsing"
        ParseJSON["JSON.parse(tokens.identity)"]
        AuthChainObj["authChain object"]
        CheckCert{"authChain.Certificate?"}
        NewFormat["JSON.parse(authChain.Certificate).chain<br/>(1.21.90+)"]
        OldFormat["authChain.chain<br/>(< 1.21.90)"]
        ChainArray["chain array of JWTs"]
    end
    
    subgraph "decodeLoginJWT Invocation"
        CallDecode["this.decodeLoginJWT(chain, skinChain, tokens.token)"]
        ReturnData["{key, userData, skinData}"]
    end
    
    subgraph "Player State Update"
        SetUserData["this.userData = userData.extraData"]
        SetSkinData["this.skinData = skinData"]
        SetProfile["this.profile = {name, uuid, xuid}"]
        EmitEvent["emit('server.client_handshake', {key})"]
    end
    
    LoginPkt --> Tokens
    Tokens --> IdentityStr
    Tokens --> ClientStr
    IdentityStr --> ParseJSON
    ParseJSON --> AuthChainObj
    AuthChainObj --> CheckCert
    CheckCert -->|"Yes"| NewFormat
    CheckCert -->|"No"| OldFormat
    NewFormat --> ChainArray
    OldFormat --> ChainArray
    ChainArray --> CallDecode
    ClientStr --> CallDecode
    CallDecode --> ReturnData
    ReturnData --> SetUserData
    ReturnData --> SetSkinData
    ReturnData --> SetProfile
    ReturnData --> EmitEvent
```

**Token Structure by Protocol Version:**

| Version | Identity Format | Chain Location |
|---------|----------------|----------------|
| >= 1.21.90 | `{Certificate: JSON, AuthenticationType, Token}` | `JSON.parse(authChain.Certificate).chain` |
| < 1.21.90 | `{chain: [...]}` | `authChain.chain` |

The format change is detected at [src/serverPlayer.js:85-91]() where the code checks for the presence of `authChain.Certificate` field.

Sources: [src/serverPlayer.js:70-97](), [src/serverPlayer.js:79-91]()

## JWT Token Verification

The `LoginVerify` module [src/handshake/loginVerify.js:6-100]() exports a function that adds JWT verification methods to the `Player` instance during construction [src/serverPlayer.js:21]().

### decodeLoginJWT Method

The `decodeLoginJWT` method is defined at [src/handshake/loginVerify.js:86-90]() and added to each `Player` instance:

```javascript
client.decodeLoginJWT = (authTokens, skinTokens, authToken = '') => {
  const { key, data } = verifyAuth(authTokens, authToken)
  const skinData = verifySkin(key, skinTokens)
  return { key, userData: data, skinData }
}
```

This method is called within a try-catch block in the `onLogin` method [src/serverPlayer.js:92-96]().

**Method Signature:**
- **Input**: `authTokens` (array of JWT strings), `skinTokens` (single JWT string), `authToken` (optional single JWT string for newer offline modes)
- **Output**: `{ key, userData, skinData }`
  - `key`: Client's identityPublicKey (non-PEM format) for encryption handshake
  - `userData`: Merged JWT payload data containing `extraData` with player info
  - `skinData`: Decoded skin and device information from client JWT

Sources: [src/handshake/loginVerify.js:86-90](), [src/serverPlayer.js:92-96]()

### Certificate Chain Validation Logic

The `verifyAuth` function [src/handshake/loginVerify.js:39-78]() implements the public key chain verification algorithm. It also handles the newer self-signed token format for offline logins [src/handshake/loginVerify.js:41-44]().

**Certificate Chain Validation in verifyAuth**

```mermaid
graph TB
    subgraph "Input"
        ChainArray["chain: JWT[] array"]
        AuthToken["token: string"]
    end
    
    subgraph "Offline Self-Signed Check"
        CheckEmptyChain{"chain empty?"}
        HasToken{"token exists?"}
        ParseTokenData["parseTokenData(token)"]
    end
    
    subgraph "Chain Initialization"
        InitData["data = {}"]
        InitVerify["didVerify = false"]
        GetFirstX5U["Extract x5u from chain[0] header"]
        CreatePubKey1["pubKey = getDER(x5u)"]
        InitFinalKey["finalKey = null"]
    end
    
    subgraph "Chain Iteration Loop"
        ForEachToken["for (const token of chain)"]
        VerifyToken["JWT.verify(token, pubKey, ES384)"]
        ExtractX5U["x5u = getX5U(token)"]
        CheckMojang{"x5u === PUBLIC_KEY<br/>&&<br/>!data.extraData?.XUID?"}
        SetVerified["didVerify = true"]
        ExtractIdentityKey{"decoded.identityPublicKey<br/>exists?"}
        UpdatePubKey["pubKey = getDER(decoded.identityPublicKey)"]
        UsePrevX5U["pubKey = x5u (from prev token)"]
        UpdateFinalKey["finalKey = decoded.identityPublicKey"]
        MergeData["data = {...data, ...decoded}"]
    end
    
    subgraph "Verification Result"
        CheckOffline{"!didVerify &&<br/>!options.offline?"}
        DisconnectAuth["client.disconnect('disconnectionScreen.notAuthenticated')"]
    end
    
    ChainArray --> CheckEmptyChain
    AuthToken --> HasToken
    CheckEmptyChain -->|"Yes"| HasToken
    HasToken -->|"Yes"| ParseTokenData
    ParseTokenData --> ReturnData["return {key, data}"]
    
    CheckEmptyChain -->|"No"| InitData
    InitData --> InitVerify
    InitVerify --> GetFirstX5U
    GetFirstX5U --> CreatePubKey1
    CreatePubKey1 --> InitFinalKey
    InitFinalKey --> ForEachToken
    
    ForEachToken --> VerifyToken
    VerifyToken --> ExtractX5U
    ExtractX5U --> CheckMojang
    CheckMojang -->|"Yes"| SetVerified
    CheckMojang -->|"No"| ExtractIdentityKey
    SetVerified --> ExtractIdentityKey
    
    ExtractIdentityKey -->|"Yes"| UpdatePubKey
    ExtractIdentityKey -->|"No"| UsePrevX5U
    UpdatePubKey --> UpdateFinalKey
    UsePrevX5U --> UpdateFinalKey
    UpdateFinalKey --> MergeData
    MergeData --> ForEachToken
    
    ForEachToken -->|"Done"| CheckOffline
    CheckOffline -->|"Yes"| DisconnectAuth
    CheckOffline -->|"No"| ReturnData
```

**Key Verification Algorithm Steps:**

1. **Self-Signed Token Check** [src/handshake/loginVerify.js:41-44](): If the chain is empty but a token exists, the server uses `parseTokenData` to verify a self-signed login (used in offline mode for protocol 944+).
2. **Initialize with first token's public key** [src/handshake/loginVerify.js:55](): Extract x5u from first JWT header and convert to DER format using `getDER`.
3. **Iterate through chain** [src/handshake/loginVerify.js:58-71](): For each JWT token:
   - Verify signature with `JWT.verify(token, pubKey, {algorithms: ['ES384']})` [src/handshake/loginVerify.js:59]().
   - Check if signed by Mojang's PUBLIC_KEY [src/handshake/loginVerify.js:63-66]().
   - Extract next public key from `decoded.identityPublicKey` [src/handshake/loginVerify.js:68]().
   - Update `finalKey` to the client's public key [src/handshake/loginVerify.js:69]().
   - Merge decoded JWT payload data [src/handshake/loginVerify.js:70]().
4. **Verify Mojang signature** [src/handshake/loginVerify.js:73-75](): If no token was signed by Mojang and not in offline mode, disconnect client.

**Helper Functions:**
- **`getDER(b64)`** [src/handshake/loginVerify.js:10](): Converts base64-encoded public key to DER format using `crypto.createPublicKey`.
- **`getX5U(token)`** [src/handshake/loginVerify.js:102-107](): Extracts x5u field from JWT header by decoding base64.
- **`parseTokenData(token)`** [src/handshake/loginVerify.js:13-37](): Normalizes and verifies a single self-signed JWT using its own x5u header.

Sources: [src/handshake/loginVerify.js:10-78](), [src/handshake/loginVerify.js:102-107]()

### Online vs Offline Mode Verification

The verification behavior differs based on the `options.offline` server configuration:

| Mode | `options.offline` | Mojang Signature Required | Behavior |
|------|-------------------|---------------------------|----------|
| **Online Mode** | `false` | Yes | Must have at least one JWT signed by Mojang's PUBLIC_KEY [src/handshake/loginVerify.js:63-66]() |
| **Offline Mode** | `true` | No | Self-signed certificates accepted [src/handshake/loginVerify.js:41-44]() |

**Online Mode Verification:**
- Checks each JWT's x5u header against `constants.PUBLIC_KEY` [src/handshake/loginVerify.js:63]()
- Requires at least one token where `x5u === PUBLIC_KEY && !data.extraData?.XUID` [src/handshake/loginVerify.js:63]()
- If verification fails, disconnects with `'disconnectionScreen.notAuthenticated'` [src/handshake/loginVerify.js:74]()

**Offline Mode Verification:**
- Skips Mojang signature check [src/handshake/loginVerify.js:73]()
- For newer versions (944+), accepts an empty chain with a self-signed `authToken` [src/handshake/loginVerify.js:41-44]()
- For older versions, accepts a chain that doesn't terminate at the Mojang root key

The `PUBLIC_KEY` constant is imported from [src/handshake/constants.js]() and contains Mojang's official public key for Xbox Live authentication.

Sources: [src/handshake/loginVerify.js:39-78](), [src/handshake/constants.js:1-3](), [src/handshake/login.js:10]()

## Player Profile Creation

After successful JWT verification, the `onLogin` method stores authentication data in the `Player` instance and emits events.

### Profile Data Assignment

```javascript
// From src/serverPlayer.js:101-109
this.userData = userData.extraData
this.skinData = skinData
this.profile = {
  name: userData.extraData?.displayName,
  uuid: userData.extraData?.identity,
  xuid: userData.extraData?.xuid || userData.extraData?.XUID
}
this.version = clientVer
this.emit('login', { user: userData.extraData })
```

**Player Instance Fields:**
- **`this.userData`**: Complete `extraData` object from JWT containing player identity [src/serverPlayer.js:101]()
- **`this.skinData`**: Parsed skin and device data from client JWT [src/serverPlayer.js:102]()
- **`this.profile`**: Normalized profile object [src/serverPlayer.js:103-107]()
  - `name`: Display name (from `displayName` field in extraData)
  - `uuid`: Player UUID (from `identity` field in extraData)
  - `xuid`: Xbox User ID (from `xuid` or `XUID` field in extraData)

**Event Emission:**
- **`server.client_handshake`**: Internal event with encryption key [src/serverPlayer.js:99]()
  - Consumed by `KeyExchange` module to initiate encryption handshake
  - Passes `{key: key}` where key is the client's identityPublicKey
- **`login`**: Public event with user data [src/serverPlayer.js:109]()
  - Emitted after profile creation
  - Passes `{user: userData.extraData}` to application handlers

Sources: [src/serverPlayer.js:99-109](), [src/handshake/loginVerify.js:25-36]()

## Error Handling

The authentication system handles errors at multiple stages with specific disconnect messages and status codes.

| Error Condition | Method | Disconnect Message | Status Code |
|----------------|--------|-------------------|-------------|
| Packet parse failure | `readPacket` [src/serverPlayer.js:159-165]() | "Server error" | N/A |
| JWT decode failure | `onLogin` [src/serverPlayer.js:93-96]() | "Server authentication error" | N/A |
| Client too new | `handleClientProtocolVersion` [src/serverPlayer.js:59-62]() | N/A | `failed_spawn` |
| Client too old | `handleClientProtocolVersion` [src/serverPlayer.js:63-66]() | N/A | `failed_client` |
| Missing cert chain | `verifyAuth` [src/handshake/loginVerify.js:42]() | N/A | throws Error |

Sources: [src/serverPlayer.js:158-165](), [src/serverPlayer.js:93-96](), [src/serverPlayer.js:57-68](), [src/handshake/loginVerify.js:42]()

---

# Page: Server Advertisement

# Server Advertisement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.d.ts](index.d.ts)
- [src/createServer.js](src/createServer.js)
- [src/server/advertisement.js](src/server/advertisement.js)

</details>



This document covers the server advertisement system in `bedrock-protocol`, which handles server discovery via RakNet pong packets, the `ServerAdvertisement` class, and MOTD configuration for Minecraft Bedrock Edition.

## Overview

The server advertisement system allows a server to broadcast its metadata (MOTD, player counts, version) so that clients can discover it on a local network or via a "ping" request. This is primarily handled by the `ServerAdvertisement` class and integrated into the `Server` lifecycle.

```mermaid
graph TD
    subgraph "Code Entity Space"
        S["Server (src/server.js)"]
        SA["ServerAdvertisement (src/server/advertisement.js)"]
        RS["RakServer (RakNet Backend)"]
    end

    subgraph "Logic Flow"
        S -- "instantiates" --> SA
        S -- "registers callback" --> RS
        RS -- "triggers every 1s" --> GetAd["getAdvertisement()"]
        GetAd -- "updates playersOnline" --> SA
        SA -- "toString() / toBuffer()" --> Data["Advertisement Buffer"]
        Data -- "Unconnected Pong" --> Client["Minecraft Client"]
    end
```
Sources: [src/server.js:21-22](), [src/server.js:111-118](), [src/server/advertisement.js:3-13]()

## The ServerAdvertisement Class

The `ServerAdvertisement` class is the central data structure for server metadata. It manages the conversion between internal JavaScript objects and the semicolon-delimited string format required by the Bedrock protocol.

### Class Properties and Defaults
The class initializes with several default values that define a standard "Bedrock Protocol Server".

| Property | Type | Default | Source |
| :--- | :--- | :--- | :--- |
| `motd` | `string` | `'Bedrock Protocol Server'` | [src/server/advertisement.js:4]() |
| `levelName` | `string` | `'bedrock-protocol'` | [src/server/advertisement.js:5]() |
| `playersOnline`| `number` | `0` | [src/server/advertisement.js:6]() |
| `playersMax` | `number` | `5` | [src/server/advertisement.js:7]() |
| `gamemode` | `string` | `'Creative'` | [src/server/advertisement.js:8]() |
| `serverId` | `string` | `Date.now().toString()` | [src/server/advertisement.js:9]() |
| `protocol` | `number` | *From Versions map* | [src/server/advertisement.js:16]() |

### Serialization Logic
The Bedrock "Unconnected Pong" packet expects a specific string format. The class provides methods to handle this:

1.  **`toString()`**: Joins all properties into a string prefixed with `MCPE` and separated by `;`.
2.  **`toBuffer()`**: Prepends a 2-byte Big-Endian length header to the string.
3.  **`fromString(str)`**: Parses a received advertisement string back into an object, converting numeric fields (ports, player counts) to integers.

```mermaid
graph LR
    subgraph "Serialization (src/server/advertisement.js)"
        Prop["Class Properties"] --> TS["toString()"]
        TS --> Str["'MCPE;MOTD;Prot;Ver;...'"]
        Str --> TB["toBuffer()"]
        TB --> Buf["[Length (2b)][String Data]"]
    end
```
Sources: [src/server/advertisement.js:34-50](), [src/server/advertisement.js:52-59](), [src/server/advertisement.js:23-32]()

## Server Integration

When a `Server` instance is created via `createServer()`, it initializes a `ServerAdvertisement` instance.

### Initialization
The server constructor maps `options.motd` and `options.maxPlayers` directly to the advertisement object.

```javascript
// src/server.js
this.advertisement = new ServerAdvertisement(options.motd, options.port, options.version)
this.advertisement.playersMax = options.maxPlayers || 5
```
Sources: [src/server.js:21-22](), [index.d.ts:53-63]()

### The Update Loop
The server maintains a heartbeat for advertisements. By default, it updates the RakNet backend every 1000ms.

1.  **`getAdvertisement()`**: This method is called by the RakNet stack. It updates `this.advertisement.playersOnline` to match the current `this.clientCount`.
2.  **Custom Logic**: If `options.advertisementFn` is provided in the `ServerOptions`, the server will call that function instead of using the default logic. This allows developers to dynamically change the MOTD or player counts based on external state.

```mermaid
sequenceDiagram
    participant R as RakNet Backend
    participant S as Server Class
    participant A as ServerAdvertisement

    Note over R, A: Every 1000ms
    R->>S: getAdvertisement()
    alt options.advertisementFn exists
        S->>S: options.advertisementFn()
    else default behavior
        S->>S: Update this.advertisement.playersOnline
    end
    S->>A: toBuffer()
    A-->>S: buffer
    S-->>R: buffer
    R->>Client: Send Unconnected Pong
```
Sources: [src/server.js:111-118](), [src/server.js:137-139](), [index.d.ts:62]()

## Configuration Options

The advertisement behavior is controlled via `ServerOptions` passed to the constructor.

| Option | Description | Code Pointer |
| :--- | :--- | :--- |
| `motd` | Object containing `motd` (header) and `levelName` (sub-header). | [index.d.ts:56-61]() |
| `maxPlayers` | Sets the `playersMax` field in the advertisement. | [index.d.ts:55]() |
| `advertisementFn` | A function that returns a `ServerAdvertisement` instance, overriding default logic. | [index.d.ts:62]() |
| `version` | Determines the `protocol` and `version` strings in the pong. | [index.d.ts:10]() |

### Example Usage
```javascript
const { createServer } = require('bedrock-protocol')
const server = createServer({
  host: '0.0.0.0',
  port: 19132,
  motd: {
    motd: 'Custom Server Header',
    levelName: 'World Subtitle'
  },
  maxPlayers: 100
})
```
Sources: [src/createServer.js:3-8](), [index.d.ts:53-63]()

---

# Page: Relay and Proxy

# Relay and Proxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/createRelay.js](examples/createRelay.js)
- [examples/realmRelay.js](examples/realmRelay.js)
- [examples/relay.js](examples/relay.js)
- [src/rak.js](src/rak.js)
- [src/relay.js](src/relay.js)
- [src/transforms/encryption.js](src/transforms/encryption.js)

</details>



The `Relay` class provides man-in-the-middle proxy functionality for Minecraft Bedrock Edition. It creates an intermediary server that sits between clients and a destination server, enabling packet interception, modification, and monitoring. The relay supports multi-user connections, Realm proxying, and custom packet processing logic.

## Architecture Overview

The `Relay` class extends `Server` [src/relay.js:166]() to provide proxy functionality. It instantiates `RelayPlayer` objects for downstream client connections and `Client` objects for upstream backend connections. Each client-to-backend connection pair operates independently, enabling multi-user proxy scenarios.

### Class Hierarchy

**Relay Component Classes:**

```mermaid
graph TB
    Server["Server<br/>(src/server.js)"]
    Player["Player<br/>(src/serverPlayer.js)"]
    Client["Client<br/>(src/client.js)"]
    Connection["Connection<br/>(src/connection.js)"]
    
    Relay["Relay<br/>(src/relay.js:166-289)"]
    RelayPlayer["RelayPlayer<br/>(src/relay.js:9-164)"]
    
    Relay -->|"extends"| Server
    RelayPlayer -->|"extends"| Player
    Player -->|"extends"| Connection
    Client -->|"extends"| Connection
    
    Relay -->|"creates"| RelayPlayer
    Relay -->|"creates"| Client
    
    Relay -->|"this.upstreams"| UpstreamsMap["Map&lt;string, Client&gt;<br/>(src/relay.js:175)"]
    Relay -->|"this.clients"| ClientsObj["Object&lt;addr, RelayPlayer&gt;<br/>(src/relay.js:269)"]
```

Sources: [src/relay.js:9](), [src/relay.js:166](), [src/relay.js:175](), [src/relay.js:269]()

### Component Interaction

**Relay System Data Flow:**

```mermaid
graph TB
    MC["Minecraft Client"]
    RelayPlayerInst["RelayPlayer instance"]
    RelayInst["Relay instance"]
    ClientInst["Client instance"]
    DS["Destination Server"]
    
    MC -->|"RakNet packets"| RelayPlayerInst
    RelayPlayerInst -->|"readPacket(buffer)<br/>[src/relay.js:117]"| ProcessDown["Parse & emit<br/>'serverbound'"]
    ProcessDown -->|"upstream.queue()"| ClientInst
    ClientInst -->|"RakNet packets"| DS
    
    DS -->|"RakNet packets"| ClientInst
    ClientInst -->|"readUpstream(buffer)<br/>[src/relay.js:40]"| ProcessUp["Parse & emit<br/>'clientbound'"]
    ProcessUp -->|"this.queue()"| RelayPlayerInst
    RelayPlayerInst -->|"RakNet packets"| MC
    
    RelayInst -->|"onOpenConnection<br/>[src/relay.js:261]"| RelayPlayerInst
    RelayPlayerInst -->|"'login' event"| OpenUpstream["openUpstreamConnection()<br/>[src/relay.js:186]"]
    OpenUpstream -->|"new Client()"| ClientInst
    
    style RelayPlayerInst fill:#e8e8e8
    style ClientInst fill:#e8e8e8
```

Sources: [src/relay.js:40](), [src/relay.js:117](), [src/relay.js:186](), [src/relay.js:261]()

### Connection Lifecycle

**Relay Connection Establishment Sequence:**

```mermaid
sequenceDiagram
    participant MC as "Minecraft Client"
    participant RP as "RelayPlayer"
    participant R as "Relay"
    participant UC as "Client (upstream)"
    participant DS as "Destination Server"

    MC->>R: "RakNet connect"
    R->>RP: "onOpenConnection(conn)<br/>[src/relay.js:261]"
    R->>R: "emit('connect', player)"
    
    MC->>RP: "login packet"
    RP->>RP: "super.readPacket()<br/>Player login flow"
    RP->>R: "emit('login')"
    
    R->>UC: "openUpstreamConnection(ds)<br/>[src/relay.js:186]"
    UC->>UC: "new Client(options)"
    UC->>DS: "ping()"
    UC->>DS: "connect()"
    DS->>UC: "server_to_client_handshake"
    
    UC->>R: "emit('join')"
    R->>R: "ds.upstream = client<br/>[src/relay.js:230]"
    R->>RP: "flushUpQueue()<br/>[src/relay.js:103-114]"
    R->>R: "emit('join', ds, client)<br/>[src/relay.js:235]"
    
    Note over MC,DS: "startRelaying = true"
    
    MC->>RP: "game packet"
    RP->>RP: "readPacket(buffer)<br/>[src/relay.js:117]"
    RP->>UC: "upstream.queue(name, params)"
    UC->>DS: "serialized batch"
    
    DS->>UC: "game packet"
    UC->>RP: "readUpstream(buffer)<br/>[src/relay.js:40]"
    RP->>MC: "this.queue(name, params)"
```

Sources: [src/relay.js:40](), [src/relay.js:103-114](), [src/relay.js:117](), [src/relay.js:186-248](), [src/relay.js:261-280]()

## Creating a Relay

The `Relay` class requires both server binding configuration and destination server configuration in its options.

### RelayOptions Configuration

The `Relay` constructor [src/relay.js:171-178]() accepts an options object. Key fields include:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `host` | `string` | `'0.0.0.0'` | Address to bind the proxy server |
| `port` | `number` | `19132` | Port to listen on |
| `version` | `string` | Latest | Protocol version |
| `offline` | `boolean` | `false` | Skip authentication for connecting clients |
| `logging` | `boolean` | `false` | Enable packet logging to console [src/relay.js:25-30]() |
| `destination.host` | `string` | Required | Backend server hostname |
| `destination.port` | `number` | Required | Backend server port |
| `destination.offline` | `boolean` | Inherits `offline` | Skip authentication to backend [src/relay.js:191]() |
| `destination.realms` | `object` | `undefined` | Realm connection options [src/relay.js:194]() |
| `enableChunkCaching` | `boolean` | `false` | Enable chunk caching [src/relay.js:177]() |
| `forceSingle` | `boolean` | `false` | Allow only one client at a time [src/relay.js:174]() |

Sources: [src/relay.js:166-178](), [src/relay.js:186-208]()

### Basic Example

```javascript
const { Relay } = require('bedrock-protocol')

const relay = new Relay({
  host: '0.0.0.0',
  port: 19130,
  offline: false,
  destination: {
    host: '127.0.0.1',
    port: 19132,
    offline: false
  }
})

relay.listen()
```

Sources: [examples/createRelay.js:6-19]()

## Connection Management

The `Relay` class manages concurrent client-to-backend connection pairs.

### Connection Storage

**Data Structure:**

| Property | Type | Location | Purpose |
|----------|------|----------|---------|
| `this.clients` | `Object` | Inherited from `Server` | Downstream client connections |
| `this.upstreams` | `Map<string, Client>` | [src/relay.js:175]() | Upstream backend connections |

Sources: [src/relay.js:175]()

### Connection State Machine

**RelayPlayer Connection States:**

```mermaid
stateDiagram-v2
    [*] --> Created: "new RelayPlayer(server, conn)"
    Created --> Authenticating: "super.readPacket()"
    Authenticating --> LoginComplete: "emit('login')"
    
    LoginComplete --> UpstreamConnecting: "relay.openUpstreamConnection()"
    UpstreamConnecting --> UpstreamJoined: "upstream emit('join')"
    
    UpstreamJoined --> FlushQueues: "ds.upstream = client"
    FlushQueues --> StartRelaying: "flushUpQueue(), flushDownQueue()"
    StartRelaying --> Active: "startRelaying = true"
    
    Active --> Closed: "client.on('close')"
    Active --> UpstreamError: "upstream.on('error')"
    UpstreamError --> Closed: "ds.disconnect()"
    
    Closed --> [*]
    
    note right of Created
        downQ = []
        upQ = []
        startRelaying = false
    end note
```

Sources: [src/relay.js:9-37](), [src/relay.js:186-248](), [src/relay.js:261-280]()

### Multi-User Support

The relay supports multiple simultaneous client connections by default [src/relay.js:175](). When `forceSingle: true` is set, the relay drops new connections if a client is already connected [src/relay.js:262-265]().

Sources: [src/relay.js:174-175](), [src/relay.js:262-265]()

## Packet Processing

The `RelayPlayer` class implements bidirectional packet interception and forwarding.

### Packet Flow Paths

| Direction | Entry Method | Queue | Flush Method | Destination |
|-----------|--------------|-------|--------------|-------------|
| Client → Backend | `readPacket(buffer)` [src/relay.js:117]() | `upQ[]` [src/relay.js:19]() | `flushUpQueue()` [src/relay.js:103]() | `upstream.queue()` |
| Backend → Client | `readUpstream(buffer)` [src/relay.js:40]() | `downQ[]` [src/relay.js:18]() | `flushDownQueue()` [src/relay.js:93]() | `this.queue()` |

Sources: [src/relay.js:18-19](), [src/relay.js:40](), [src/relay.js:93](), [src/relay.js:103](), [src/relay.js:117]()

### readPacket(): Client → Backend

The `readPacket()` override [src/relay.js:117-158]() processes client packets. If `startRelaying` is true, it parses the buffer, emits `serverbound`, and forwards the packet to the `upstream` client [src/relay.js:153]().

**Special Packet Handling:**
- `client_cache_status`: Forces the chunk cache setting based on `enableChunkCaching` [src/relay.js:143-146]().
- `set_local_player_as_initialized`: Updates player status to `3` [src/relay.js:147-148]().

Sources: [src/relay.js:117-158]()

### readUpstream(): Backend → Client

The `readUpstream()` method [src/relay.js:40-90]() processes backend packets. It parses the buffer, emits `clientbound`, and forwards to the downstream client via `this.queue()` [src/relay.js:81]().

**Special Packet Handling:**
- `play_status` (login_success): Ignored to prevent duplicate success messages [src/relay.js:63]().
- `start_game`: Sets `sentStartGame` after a 500ms delay [src/relay.js:72-75]().
- `level_chunk`: Chunks are cached in `chunkSendCache` until `start_game` is sent [src/relay.js:76-79]().

Sources: [src/relay.js:40-90]()

## Authentication

The relay manages authentication independently for downstream and upstream connections.

### Authentication Modes

- **Client → Relay**: Controlled by `options.offline`.
- **Relay → Backend**: Controlled by `options.destination.offline` [src/relay.js:191]().

If the backend requires Microsoft authentication, the `onMsaCode` callback [src/relay.js:198-201]() is used to relay the verification code to the user. If not provided, the user is disconnected with instructions [src/relay.js:202]().

Sources: [src/relay.js:191-205]()

### Realm Proxying

The relay supports proxying to Minecraft Realms servers using the `destination.realms` option. The `realmAuthenticate` function [src/relay.js:4]() is used to resolve the Realm's connection details [src/relay.js:210-212]().

```javascript
const relay = new Relay({
  destination: {
    realms: {
      pickRealm: (realms) => realms.find(e => e.name === 'My Realm')
    }
  }
})
```

Sources: [src/relay.js:210-212](), [examples/realmRelay.js:12-17]()

## Events

### Relay Events

| Event | Parameters | Emitted When | Source |
|-------|------------|--------------|--------|
| `'connect'` | `player: RelayPlayer` | Client connects to relay | [src/relay.js:270]() |
| `'join'` | `ds: RelayPlayer, client: Client` | Both connections established | [src/relay.js:235]() |

### RelayPlayer Events

| Event | Parameters | Emitted By | Source |
|-------|------------|------------|--------|
| `'clientbound'` | `packet: object, des: object` | `readUpstream()` | [src/relay.js:69]() |
| `'serverbound'` | `packet: object, des: object` | `readPacket()` | [src/relay.js:139]() |

The `des` object contains a `canceled` property; setting this to `true` prevents the packet from being forwarded [src/relay.js:71, 140]().

Sources: [src/relay.js:69-71](), [src/relay.js:139-140](), [src/relay.js:235](), [src/relay.js:270]()

---

# Page: Encryption

# Encryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/handshake/keyExchange.js](src/handshake/keyExchange.js)
- [src/rak.js](src/rak.js)
- [src/relay.js](src/relay.js)
- [src/transforms/encryption.js](src/transforms/encryption.js)

</details>



This document describes the encryption system used to secure connections between Minecraft Bedrock clients and servers. It covers the key exchange protocol, encryption algorithms, packet format, and implementation details.

For information about the authentication process that precedes encryption setup, see [Authentication](#4.1). For details about the overall connection lifecycle, see [Connection Lifecycle](#4.2).

---

## Overview

The bedrock-protocol library implements end-to-end encryption for all Minecraft Bedrock connections after the initial authentication phase. The encryption system uses:

- **ECDH (Elliptic Curve Diffie-Hellman)** for key exchange using the `secp384r1` curve. [src/handshake/keyExchange.js:7-13]()
- **AES-256** for symmetric encryption with two supported modes:
  - **CFB8 mode** for protocol versions < 1.16.220. [src/transforms/encryption.js:29-30]()
  - **GCM mode** for protocol versions >= 1.16.220. [src/transforms/encryption.js:31-32]()
- **SHA256 checksums** for packet integrity verification. [src/transforms/encryption.js:16-25]()
- **Per-packet counters** to prevent replay attacks. [src/transforms/encryption.js:33-44]()

The encryption is enabled after successful JWT verification during the login handshake and remains active for the duration of the connection.

Sources: [src/transforms/encryption.js:1-104](), [src/handshake/keyExchange.js:1-93]()

---

## Encryption Algorithms

### Version-Based Algorithm Selection

The library automatically selects the appropriate encryption algorithm based on the protocol version:

| Protocol Version | Cipher Algorithm | IV Length | Notes |
|-----------------|------------------|-----------|-------|
| < 1.16.220 | `aes-256-cfb8` | Full IV (16 bytes) | Legacy cipher mode |
| >= 1.16.220 | `aes-256-gcm` | 12 bytes | Modern AEAD cipher |

**Algorithm Selection Logic:**

```javascript
if (client.versionLessThan('1.16.220')) {
  client.cipher = createCipher(client.secretKeyBytes, iv, 'aes-256-cfb8')
} else {
  client.cipher = createCipher(client.secretKeyBytes, iv.slice(0, 12), 'aes-256-gcm')
}
```

Sources: [src/transforms/encryption.js:27-32](), [src/transforms/encryption.js:55-60]()

---

## Encryption Handshake Flow

The encryption handshake occurs after authentication, with both client and server performing ECDH key exchange to establish a shared secret.

### Handshake Sequence Diagram

```mermaid
sequenceDiagram
    participant Client as "Client (src/client.js)"
    participant KeyEx as "KeyExchange (src/handshake/keyExchange.js)"
    participant Server as "ServerPlayer (src/serverPlayer.js)"
    
    Note over Client, KeyEx: Client generates ECDH Key Pair
    Client->>Server: login packet (with clientPublicKey in JWT)
    
    Note over Server: Server extracts clientPublicKey
    Note over Server, KeyEx: Server generates ECDH Key Pair
    Note over KeyEx: Compute sharedSecret = ECDH(serverPrivate, clientPublic)
    Note over KeyEx: Derive secretKeyBytes and IV from sharedSecret
    
    KeyEx->>Client: server_to_client_handshake (with serverPublicKey in JWT)
    Note over Server: startEncryption(iv)
    
    Note over KeyEx: Client extracts serverPublicKey
    Note over KeyEx: Compute sharedSecret = ECDH(clientPrivate, serverPublic)
    Note over KeyEx: Derive secretKeyBytes and IV from sharedSecret
    Note over Client: startEncryption(iv)
    
    Client->>Server: client_to_server_handshake
    
    Note over Client,Server: All subsequent packets are encrypted
```

Sources: [src/handshake/keyExchange.js:11-87](), [src/transforms/encryption.js:27-100]()

### Handshake Packet Types

The handshake involves three specific packet types managed by `KeyExchange`:

1. **`login`** - Handled during the initial connection phase.
2. **`server_to_client_handshake`** - Sent by the server containing a JWT with the server's public key and a salt. [src/handshake/keyExchange.js:42]()
3. **`client_to_server_handshake`** - Sent by the client to acknowledge that encryption is now active on its end. [src/handshake/keyExchange.js:80]()

Sources: [src/handshake/keyExchange.js:11-87]()

---

## Packet Encryption Format

### Encrypted Packet Structure

When encryption is enabled, each outbound packet batch follows this format:

```
┌──────────────────────────────────────────────────────────────┐
│  Batch Header (0xFE)                                         │ 1 byte
├──────────────────────────────────────────────────────────────┤
│  Encrypted Payload:                                          │
│    ┌─────────────────────────────────────────────────────┐  │
│    │ Compression Header (optional)                       │  │ 1 byte
│    ├─────────────────────────────────────────────────────┤  │
│    │ Compressed Packet Data                              │  │ Variable
│    └─────────────────────────────────────────────────────┘  │
│  + SHA256 Checksum (first 8 bytes)                          │ 8 bytes
└──────────────────────────────────────────────────────────────┘
```

### Encryption Process Flow

```mermaid
graph TB
    subgraph "Outbound Encryption (createEncryptor)"
        A["Packet Batch Data"] --> B["Zlib.deflateRawSync"]
        B --> C{"compressorInHeader?"}
        C -->|Yes| D["Prepend compression byte (0x00)"]
        C -->|No| E["Use compressed data"]
        D --> F["computeCheckSum"]
        E --> F
        F --> G["Append 8-byte checksum"]
        G --> H["Increment sendCounter"]
        H --> I["AES Encrypt (cipher.write)"]
        I --> J["onEncryptedPacket callback"]
    end
    
    subgraph "Inbound Decryption (createDecryptor)"
        L["Encrypted Data"] --> M["AES Decrypt (decipher.write)"]
        M --> N["Split: packet + checksum"]
        N --> O["computeCheckSum"]
        O --> P{"Checksum match?"}
        P -->|No| Q["Emit error + disconnect"]
        P -->|Yes| R["Increment receiveCounter"]
        R --> S{"compressorInHeader?"}
        S -->|Yes| T["Check compression byte"]
        S -->|No| U["Zlib.inflateRawSync"]
        T --> V{"Byte == 0?"}
        V -->|Yes| U
        V -->|No (255)| W["Uncompressed"]
        U --> X["onDecryptedPacket callback"]
        W --> X
    end
```

Sources: [src/transforms/encryption.js:27-53](), [src/transforms/encryption.js:55-100]()

---

## Checksum Computation

### SHA256 Checksum Algorithm

Each encrypted packet includes an 8-byte checksum computed via `computeCheckSum`. The digest is formed by updating a SHA256 hash with the counter, the packet plaintext, and the secret key bytes. [src/transforms/encryption.js:16-25]()

```
checksum = SHA256(
    counter (8 bytes, little-endian) +
    packet_data +
    secretKeyBytes
)[0:8]
```

The counter is a 64-bit little-endian integer that increments for each packet:
- **`sendCounter`** - Incremented after encrypting each outbound packet. [src/transforms/encryption.js:44]()
- **`receiveCounter`** - Incremented after decrypting each inbound packet. [src/transforms/encryption.js:68]()

Sources: [src/transforms/encryption.js:16-25](), [src/transforms/encryption.js:64-74]()

---

## ECDH Implementation

The `KeyExchange` function manages the generation and exchange of elliptic curve keys.

### Key Derivation Process

1. **Key Generation:** A `secp384r1` key pair is generated using `crypto.generateKeyPairSync`. [src/handshake/keyExchange.js:13]()
2. **Shared Secret:** Computed using `crypto.diffieHellman` with the local private key and the remote public key (extracted from JWT). [src/handshake/keyExchange.js:23](), [src/handshake/keyExchange.js:67]()
3. **Secret Key Bytes:** Derived by hashing a salt and the shared secret with SHA256. [src/handshake/keyExchange.js:31-35](), [src/handshake/keyExchange.js:70-74]()
4. **IV Generation:** The first 16 bytes of the `secretKeyBytes` are used as the initialization vector. [src/handshake/keyExchange.js:47](), [src/handshake/keyExchange.js:75]()

Sources: [src/handshake/keyExchange.js:11-87]()

---

## Cipher Initialization

### createEncryptor Function

The `createEncryptor` function sets up the encryption pipeline for outbound packets.

**Key Components:**

| Component | Purpose | Location |
|-----------|---------|----------|
| `client.cipher` | Node.js cipher stream | [src/transforms/encryption.js:29-31]() |
| `client.sendCounter` | Packet counter (BigInt) | [src/transforms/encryption.js:33]() |
| `client.secretKeyBytes` | AES key material | [src/handshake/keyExchange.js:35]() |
| `process(chunk)` | Compression + checksum + encryption | [src/transforms/encryption.js:38-46]() |

Sources: [src/transforms/encryption.js:27-53]()

### createDecryptor Function

The `createDecryptor` function sets up the decryption pipeline for inbound packets.

**Key Components:**

| Component | Purpose | Location |
|-----------|---------|----------|
| `client.decipher` | Node.js decipher stream | [src/transforms/encryption.js:57-59]() |
| `client.receiveCounter` | Packet counter (BigInt) | [src/transforms/encryption.js:62]() |
| `verify(chunk)` | Decryption + checksum verification + decompression | [src/transforms/encryption.js:64-93]() |

Sources: [src/transforms/encryption.js:55-100]()

---

## Compression Integration

### Compression Before Encryption

All encrypted packets are compressed with Zlib deflate before encryption.

**Compression Header:** For versions supporting `compressorInHeader` feature, a 1-byte header indicates compression type:
- `0x00` - Zlib deflate (compressed). [src/transforms/encryption.js:79-81]()
- `0xFF` - Uncompressed. [src/transforms/encryption.js:82-84]()

Sources: [src/transforms/encryption.js:38-42](), [src/transforms/encryption.js:76-90]()

---

## Relay and Proxy Considerations

When using the `Relay` class, encryption must be handled for both the downstream (Client to Proxy) and upstream (Proxy to Backend) connections.

- **RelayPlayer:** Inherits from `Player` and manages the downstream encryption state. [src/relay.js:9-11]()
- **Upstream Client:** Created via `openUpstreamConnection`, managing encryption with the backend server. [src/relay.js:186-210]()

Sources: [src/relay.js:1-210]()

---

## Error Handling

### Checksum Mismatch

When a checksum verification fails during decryption:

1. An `error` event is emitted: `Error('Checksum mismatch ...')`. [src/transforms/encryption.js:71]()
2. The connection is immediately disconnected with reason `disconnectionScreen.badPacket`. [src/transforms/encryption.js:72]()

### Unsupported Compression

If an unknown compression header byte is encountered, an error is emitted: `Error('Unsupported compressor: ...')`. [src/transforms/encryption.js:86]()

Sources: [src/transforms/encryption.js:70-74](), [src/transforms/encryption.js:85-87]()

---

# Page: Version Support

# Version Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/options.js](src/options.js)

</details>



This page documents the multi-version protocol support system in `bedrock-protocol`, including version validation, protocol loading mechanisms, and version lifecycle management. The library maintains compatibility with multiple Minecraft Bedrock versions simultaneously by mapping version strings to protocol version numbers and loading version-specific protocol implementations.

For information about the protocol compilation process that generates version-specific code, see [Protocol Compilation](#8.1). For details on authentication version requirements, see [Authentication](#4.1).

## Version Configuration System

The version support system is centralized in `src/options.js`, which defines version boundaries, maintains version mappings, and provides validation logic.

### Core Version Constants

The library enforces minimum and maximum supported versions through two key constants:

```javascript
const MIN_VERSION = '1.16.201'
const CURRENT_VERSION = '26.10'
```

[src/options.js:4-6]()

The `MIN_VERSION` acts as a hard floor—clients attempting to connect with protocol versions below this threshold are rejected during validation. The `CURRENT_VERSION` serves as the default when no version is explicitly specified in client or server options. Note that `CURRENT_VERSION` may sometimes use internal protocol naming (e.g., `26.10`) reflecting the latest supported data in `minecraft-data`.

### Versions Object Mapping

The `Versions` object provides a bidirectional mapping between Minecraft version strings (e.g., `'1.21.130'`) and numeric protocol versions (e.g., `748`):

**Bedrock Version Mapping Logic**
```mermaid
graph LR
    subgraph "Versions Object"
        V1["'1.16.201'"] --> P1["448"]
        V2["'1.17.0'"] --> P2["465"]
        V3["'1.19.50'"] --> P3["560"]
        V4["'1.21.130'"] --> P4["748"]
        Dots["..."] --> DotsP["..."]
    end
    
    subgraph "Source Data"
        McData["minecraft-data<br/>bedrock versions"] --> Filter["Filter releaseType<br/>= 'release'"]
        Filter --> Map["Map minecraftVersion<br/>to version"]
        Map --> V1
        Map --> V2
        Map --> V3
        Map --> V4
        Map --> Dots
    end
```
Sources: [src/options.js:8]()

This mapping is constructed at module load time by filtering `minecraft-data` entries to include only release versions.

### Version Validation Flow

When a client or server is created, the specified version undergoes validation through `validateOptions()`:

**validateOptions Logic Flow**
```mermaid
graph TB
    Start["validateOptions(options)"] --> CheckExists{"Versions[options.version]<br/>exists?"}
    CheckExists -->|No| LogVersions["console.warn<br/>supported versions"]
    LogVersions --> ThrowUnsupported["throw Error<br/>'Unsupported version'"]
    
    CheckExists -->|Yes| SetProtocolVersion["options.protocolVersion =<br/>Versions[options.version]"]
    SetProtocolVersion --> CheckMinVersion{"protocolVersion <<br/>MIN_VERSION?"}
    
    CheckMinVersion -->|Yes| ThrowTooOld["throw Error<br/>'Protocol version too old'"]
    CheckMinVersion -->|No| HandleRaknetOption["Handle useNativeRaknet<br/>option (backward compat)"]
    HandleRaknetOption --> Success["Validation complete"]
    
    ThrowUnsupported --> End["Connection rejected"]
    ThrowTooOld --> End
    Success --> ConnectionProceed["Connection proceeds"]
```
Sources: [src/options.js:38-50]()

The validation process:
1. Checks if the version string exists in the `Versions` mapping. [src/options.js:39-42]()
2. Maps the version string to its numeric protocol version. [src/options.js:44]()
3. Ensures the protocol version meets the `MIN_VERSION` requirement. [src/options.js:45-47]()
4. Handles backward compatibility for RakNet backend selection. [src/options.js:48-49]()

### Version Testing Matrix

The library maintains a `testedVersions` array that determines which versions are validated in CI/CD pipelines. To optimize CI speed, certain "middle" versions are skipped using `skippedVersionsOnGithubCI`.

[src/options.js:11-12]()

## Protocol Loading Mechanisms

The library supports two protocol loading strategies: pre-compiled protocols for faster startup, and runtime compilation for flexibility.

### Protocol Loading Decision Tree

```mermaid
graph TB
    CreateProto["createProtocol(version)"] --> TryCompiled{"Try require<br/>data/VERSION/size.js"}
    
    TryCompiled -->|Success| UseCompiled["getProtocol(version)"]
    TryCompiled -->|Fail| RuntimeCompile["Runtime compilation"]
    
    UseCompiled --> LoadSize["Load size.js"]
    UseCompiled --> LoadWrite["Load write.js"]
    UseCompiled --> LoadRead["Load read.js"]
    
    LoadSize --> CreateCompiled["new CompiledProtodef<br/>(sizeOf, write, read)"]
    LoadWrite --> CreateCompiled
    LoadRead --> CreateCompiled
    
    RuntimeCompile --> LoadMinecraftData["require('minecraft-data')<br/>('bedrock_' + version)"]
    LoadMinecraftData --> GetProtocol["protocol.types"]
    GetProtocol --> ProtoDefCompiler["new ProtoDefCompiler()"]
    
    CreateCompiled --> ReturnProto["Return protocol instance"]
    ProtoDefCompiler --> ReturnProto
```
Sources: [src/options.js:14-16](), [README.md:85-86]()

### Pre-Compiled Protocol Loading

When pre-compiled protocol files exist (typically in `data/VERSION/`), the library loads them directly. This approach provides optimal performance since the code is already generated. For details on how these files are generated, see [Protocol Compilation](#8.1).

### Runtime Protocol Compilation

If pre-compiled files are unavailable, the system falls back to runtime compilation by loading the protocol schema from `minecraft-data` for the specified version and compiling it using `ProtoDefCompiler`.

## Supported Versions List

The library currently supports a wide range of Minecraft Bedrock versions. As of the current release, supported versions include:

| Version String | Status |
|----------------|--------|
| 1.16.201 | Minimum supported |
| 1.17.x - 1.20.x | Supported |
| 1.21.0 - 1.21.130 | Supported |
| 1.26.0 - 1.26.10 | Supported |
| 26.10 | Current/Latest |

Sources: [README.md:14](), [src/options.js:4-6]()

The complete list is dynamically maintained through `minecraft-data` and includes approximately 50+ versions.

## Version Option Configuration

### Default Version Behavior

When creating a client or server without specifying a version, the library defaults to `CURRENT_VERSION`:

```javascript
const bedrock = require('bedrock-protocol')
const client = bedrock.createClient({
  host: 'localhost',
  // version: '26.10' is used by default
})
```
Sources: [src/options.js:14-16]()

### Explicit Version Selection

To connect to a server running a specific version, provide the `version` string in the options:

```javascript
const server = bedrock.createServer({
  host: '0.0.0.0',
  port: 19132,
  version: '1.17.10', // Explicitly set version
})
```
Sources: [README.md:82-86]()

### Backward Compatibility

The library maintains backward compatibility for certain configuration flags during the validation phase, such as mapping `useNativeRaknet` to the modern `raknetBackend` option.

Sources: [src/options.js:48-49]()

---

# Page: Protocol Compilation

# Protocol Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/datatypes/minecraft.js](src/datatypes/minecraft.js)
- [src/transforms/serializer.js](src/transforms/serializer.js)
- [tools/compileProtocol.js](tools/compileProtocol.js)

</details>



Protocol compilation is the build-time process that transforms protocol schema definitions from `minecraft-data` into optimized JavaScript code for packet serialization and deserialization. This pre-compilation significantly improves runtime performance by eliminating the need to compile protocol definitions on every application start.

For information about how versions are managed and selected at runtime, see [Version Support](#8). For details on how the compiled protocols are used during packet processing, see [Protocol and Packets](#3.2).

## Purpose and Architecture

The `bedrock-protocol` library supports multiple Minecraft Bedrock versions, each with its own protocol definition. Rather than interpreting JSON protocol schemas at runtime for every packet operation, the library pre-compiles these definitions into optimized JavaScript functions during the build phase.

This compilation process uses the `ProtoDefCompiler` from the `protodef` library to generate three specialized modules for each supported version:
- `read.js`: Packet deserialization functions [src/transforms/serializer.js:56]()
- `write.js`: Packet serialization functions [src/transforms/serializer.js:55]()
- `size.js`: Size calculation functions [src/transforms/serializer.js:54]()

When these pre-compiled files exist, the library loads them directly via `getProtocol` [src/transforms/serializer.js:46-58](). If they do not exist, the library falls back to compiling the protocol schema at runtime in `createProtocol` [src/transforms/serializer.js:32-43](), ensuring the system works even without a build step.

Sources: [src/transforms/serializer.js:1-75](), [tools/compileProtocol.js:1-48]()

## Build System Integration

The compilation process is triggered via the `build` npm script, which executes the `compileProtocol.js` tool. This command compiles protocols for all supported Minecraft Bedrock versions, storing the output in version-specific directories under `data/` [tools/compileProtocol.js:29-31]().

**Build Command Definition:**

| Script | Command | Description |
|--------|---------|-------------|
| `build` | `node tools/compileProtocol.js` | Compile all release protocols |
| `build [version]` | `node tools/compileProtocol.js [version]` | Compile specific version |

The build script can optionally take a version argument to compile only a specific version rather than all supported versions [tools/compileProtocol.js:40-47]().

Sources: [tools/compileProtocol.js:1-48]()

## Compilation Pipeline

```mermaid
graph TB
    Start["npm run build"]
    Start --> CompileScript["compileProtocol.js"]
    
    CompileScript --> GenData["minecraft-data/bin/generate_data"]
    GenData --> ConvertYAML["convert('bedrock', 'latest')"]
    
    CompileScript --> GetVersions["Load bedrock versions from mcData.versions.bedrock"]
    GetVersions --> FilterVersions["Filter releaseType === 'release'"]
    
    FilterVersions --> LoopVersions["For each version"]
    
    LoopVersions --> CreateDir["Create data/VERSION/ directory"]
    CreateDir --> ChangeDir["process.chdir(dir)"]
    
    ChangeDir --> LoadProtocol["mcData('bedrock_VERSION').protocol.types"]
    
    LoadProtocol --> CreateCompiler["new ProtoDefCompiler()"]
    CreateCompiler --> AddCustomTypes["compiler.addTypes(compiler-minecraft)"]
    AddCustomTypes --> AddSchemaTypes["compiler.addTypesToCompile(protocol)"]
    
    AddSchemaTypes --> GenRead["compiler.readCompiler.generate()"]
    AddSchemaTypes --> GenWrite["compiler.writeCompiler.generate()"]
    AddSchemaTypes --> GenSize["compiler.sizeOfCompiler.generate()"]
    
    GenRead --> WriteRead["fs.writeFileSync('./read.js')"]
    GenWrite --> WriteWrite["fs.writeFileSync('./write.js')"]
    GenSize --> WriteSize["fs.writeFileSync('./size.js')"]
    
    WriteRead --> OutputDir["data/VERSION/read.js"]
    WriteWrite --> OutputDir2["data/VERSION/write.js"]
    WriteSize --> OutputDir3["data/VERSION/size.js"]
    
    OutputDir --> NextVersion["Next version"]
    OutputDir2 --> NextVersion
    OutputDir3 --> NextVersion
    
    NextVersion --> LoopVersions
```

**Diagram: Protocol Compilation Build Pipeline**

This diagram shows the complete flow from `npm run build` to generated JavaScript files. The process iterates through all supported Bedrock versions, loading their protocol definitions from `minecraft-data`, adding custom datatypes, and generating optimized read/write/size functions.

Sources: [tools/compileProtocol.js:1-48]()

## Compiler Implementation

### Main Entry Point

The `compileProtocol.js` script serves as the entry point for the compilation process. It coordinates the generation of protocol files for all supported versions. The `main` function [tools/compileProtocol.js:28-35]() creates the output directory and changes the working directory before calling `createProtocol`.

### Protocol Compilation Function

The `createProtocol` function at [tools/compileProtocol.js:14-26]() orchestrates the actual compilation:

**Key Steps:**

| Step | Action | Purpose |
|------|--------|---------|
| 1. Initialize | `new ProtoDefCompiler()` | Set up compilation context |
| 2. Load Schema | Load from `mcData` for version | Get protocol type definitions |
| 3. Add Custom Types | `addTypes('../src/datatypes/compiler-minecraft')` | Register custom Bedrock datatypes |
| 4. Add Schema Types | `addTypesToCompile(protocol)` | Register protocol definitions |
| 5. Generate Code | `compiler.[type]Compiler.generate()` | Create serialization strings |
| 6. Write Files | `fs.writeFileSync` | Persist compiled output to disk |

Each generated file exports a function that accepts a `native` parameter (the native protodef types) and returns the compiled protocol functions [tools/compileProtocol.js:20-22]().

Sources: [tools/compileProtocol.js:14-35]()

## Custom Datatypes Integration

The compiler integrates custom Bedrock-specific datatypes through the `compiler-minecraft` module. These datatypes extend the base protodef types to handle Minecraft-specific data structures.

```javascript
compiler.addTypes(require('../src/datatypes/compiler-minecraft'))
```

These types include specialized logic for:
- `uuid`: 16-byte UUID strings [src/datatypes/minecraft.js:7-19]()
- `nbt`: Varint-prefixed Little Endian NBT [src/datatypes/minecraft.js:23-33]()
- `lnbt`: Standard Little Endian NBT [src/datatypes/minecraft.js:37-55]()
- `entityMetadataLoop`: Metadata arrays with end-markers [src/datatypes/minecraft.js:57-99]()
- `ipAddress`: 4-byte IPv4 addresses [src/datatypes/minecraft.js:101-118]()
- `endOfArray`: Arrays that consume the remainder of a buffer [src/datatypes/minecraft.js:120-151]()

Sources: [src/datatypes/minecraft.js:153-160](), [tools/compileProtocol.js:17]()

## Runtime Loading Mechanism

```mermaid
graph TB
    AppStart["createSerializer / createDeserializer"]
    AppStart --> CreateProtocol["createProtocol(version)"]
    
    CreateProtocol --> TryPrecompiled["try require(data/VERSION/size.js)"]
    
    TryPrecompiled -->|Success| GetProtocol["getProtocol(version)"]
    TryPrecompiled -->|FileNotFound| RuntimeCompile["Compile at runtime"]
    
    GetProtocol --> InitCompiler["new ProtoDefCompiler()"]
    InitCompiler --> AddCustomRT["addTypes(compiler-minecraft)"]
    AddCustomRT --> LoadRead["require('read.js')(compiler.native)"]
    AddCustomRT --> LoadWrite["require('write.js')(compiler.native)"]
    AddCustomRT --> LoadSize["require('size.js')(compiler.native)"]
    
    LoadRead --> CreateCompiled["new CompiledProtodef(size, write, read)"]
    LoadWrite --> CreateCompiled
    LoadSize --> CreateCompiled
    
    RuntimeCompile --> LoadMCData["require('minecraft-data')('bedrock_VERSION')"]
    LoadMCData --> RTCompiler["new ProtoDefCompiler()"]
    RTCompiler --> RTAddTypes["addTypes + addTypesToCompile"]
    RTAddTypes --> RTCompile["compileProtoDefSync()"]
    RTCompile --> RTProto["CompiledProtodef instance"]
    
    CreateCompiled --> ReturnProto["Return protocol instance"]
    RTProto --> ReturnProto
    
    ReturnProto --> CreateSerializer["new Serializer(proto, 'mcpe_packet')"]
    ReturnProto --> CreateParser["new Parser(proto, 'mcpe_packet')"]
```

**Diagram: Runtime Protocol Loading Decision Tree**

This diagram illustrates how the library decides between loading pre-compiled protocols and compiling at runtime. The `createProtocol` function [src/transforms/serializer.js:32-43]() first attempts to load pre-compiled files, falling back to runtime compilation if they don't exist.

Sources: [src/transforms/serializer.js:32-43](), [src/transforms/serializer.js:46-58]()

### Loading Pre-compiled Protocols

The `getProtocol` function at [src/transforms/serializer.js:46-58]() loads pre-compiled protocol files:

1. **Initialize Compiler Context**: Creates a `ProtoDefCompiler` instance and registers custom datatypes [src/transforms/serializer.js:47-48]().
2. **Set Up PartialReadError**: Defines the global error type used during deserialization [src/transforms/serializer.js:50]().
3. **Load Compiled Modules**: Requires the three generated JavaScript files and passes the `native` compiler context to them [src/transforms/serializer.js:51-56]().
4. **Return CompiledProtodef**: Creates a `CompiledProtodef` instance with the loaded functions [src/transforms/serializer.js:53]().

Sources: [src/transforms/serializer.js:46-58]()

### Runtime Compilation Fallback

When pre-compiled files don't exist, `createProtocol` [src/transforms/serializer.js:32-43]() compiles the protocol on-the-fly:

**Runtime Compilation Steps:**

| Step | Code Location | Purpose |
|------|--------------|---------|
| Load Protocol Schema | Line 36 | Get protocol types from `minecraft-data` |
| Create Compiler | Line 37 | Initialize `ProtoDefCompiler` |
| Add Custom Types | Line 39 | Register Bedrock-specific datatypes |
| Add Schema Types | Line 38 | Register protocol definitions |
| Compile Synchronously | Line 41 | Generate `CompiledProtodef` instance |

Sources: [src/transforms/serializer.js:32-43]()

## Version Support Iteration

```mermaid
graph LR
    MCData["minecraft-data"]
    MCData --> Versions["mcData.versions.bedrock"]
    
    Versions --> Filter["filter(e => e.releaseType === 'release')"]
    Filter --> Map["map(e => e.minecraftVersion)"]
    
    Map --> VersionList["['1.21.124', '1.21.120', ...]"]
    
    VersionList --> Build["npm run build"]
    Build --> Loop["For each version"]
    
    Loop --> V1["1.21.124"]
    Loop --> V2["1.21.120"]
    Loop --> Vn["..."]
    
    V1 --> Main1["main('1.21.124')"]
    V2 --> Main2["main('1.21.120')"]
    Vn --> MainN["main(...)"]
    
    Main1 --> Out1["data/1.21.124/"]
    Main2 --> Out2["data/1.21.120/"]
    MainN --> OutN["data/.../"]
```

**Diagram: Version Iteration and Output Generation**

The build process automatically discovers all supported versions from `minecraft-data` and generates compiled protocols for each. Only release versions are included, filtering out preview and beta builds [tools/compileProtocol.js:11]().

Sources: [tools/compileProtocol.js:11-47]()

## Integration with Serialization System

The compiled protocols integrate with the serialization system through factory functions `createSerializer` [src/transforms/serializer.js:60-63]() and `createDeserializer` [src/transforms/serializer.js:65-68]().

These functions:
1. Call `createProtocol(version)` to get the `CompiledProtodef` instance.
2. Initialize a `Serializer` or a custom `Parser` (which extends `FullPacketParser`).
3. Set the root packet type to `'mcpe_packet'`.

The custom `Parser` class [src/transforms/serializer.js:6-29]() adds debugging features such as `dumpFailedBuffer`, which saves malformed packet buffers to disk for analysis [src/transforms/serializer.js:7-15](), and a `verify` method to check if re-encoding a packet produces the original buffer [src/transforms/serializer.js:17-28]().

Sources: [src/transforms/serializer.js:6-75]()

---

# Page: Testing and Development

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [examples/relay.js](examples/relay.js)
- [test/internal.js](test/internal.js)
- [test/internal.test.js](test/internal.test.js)
- [test/proxy.js](test/proxy.js)
- [test/proxy.test.js](test/proxy.test.js)
- [test/util.js](test/util.js)
- [test/vanilla.js](test/vanilla.js)
- [test/vanilla.test.js](test/vanilla.test.js)
- [tools/genPacketDumps.js](tools/genPacketDumps.js)
- [tools/startVanillaServer.js](tools/startVanillaServer.js)
- [types/Item.js](types/Item.js)

</details>



This document provides an overview of the testing infrastructure, development tools, and workflows for the `bedrock-protocol` library. It covers the test framework architecture, different test suites, packet dump generation, and development practices for contributors.

For information about the protocol compilation process, see [Protocol Compilation](#8.1). For details on CI/CD automation and version tracking, see [CI and Automation](#9.3).

## Overview

The `bedrock-protocol` library employs a multi-layered testing strategy that validates functionality across three dimensions:

1.  **Internal Tests** - Self-contained server and client instances running in the same process, using pre-recorded packet dumps from vanilla servers.
2.  **Vanilla Tests** - Client connections to actual Minecraft Bedrock Server instances to validate real-world compatibility.
3.  **Proxy Tests** - Relay/proxy functionality tests that verify packet forwarding and interception capabilities.

All tests are executed via Jest and run against multiple protocol versions defined in the `testedVersions` array to ensure backward compatibility across Minecraft Bedrock releases.

## Test Framework Architecture

The testing infrastructure consists of coordinated components that share common utilities and data sources:

**Natural Language to Code Entity Space: Testing Components**

```mermaid
graph TB
    subgraph "Test Runners (Jest)"
        InternalTestRunner["test/internal.test.js"]
        VanillaTestRunner["test/vanilla.test.js"]
        ProxyTestRunner["test/proxy.test.js"]
    end
    
    subgraph "Test Implementation"
        InternalImpl["test/internal.js<br/>startTest(), timedTest()"]
        VanillaImpl["test/vanilla.js<br/>clientTest()"]
        ProxyImpl["test/proxy.js<br/>proxyTest()"]
    end
    
    subgraph "Test Data"
        PacketDumps["data/VERSION/sample/<br/>packets/*.json<br/>chunks/*.bin"]
        GenDumps["tools/genPacketDumps.js<br/>dumpPackets(), hasDumps()"]
    end
    
    subgraph "Utilities"
        TestUtil["test/util.js<br/>getPort()"]
        VanillaServer["tools/startVanillaServer.js<br/>startServerAndWait2()"]
        WaitFor["src/datatypes/util.js<br/>waitFor(), sleep()"]
    end
    
    subgraph "Library Components"
        ServerClass["Server (src/server.js)"]
        ClientClass["Client (src/client.js)"]
        RelayClass["Relay (src/relay.js)"]
    end
    
    subgraph "Version Config"
        TestedVersions["src/options.js<br/>testedVersions"]
        CurrentVersion["src/options.js<br/>CURRENT_VERSION"]
    end
    
    InternalTestRunner --> InternalImpl
    VanillaTestRunner --> VanillaImpl
    ProxyTestRunner --> ProxyImpl
    
    InternalImpl --> ServerClass
    InternalImpl --> ClientClass
    InternalImpl --> PacketDumps
    InternalImpl --> GenDumps
    
    VanillaImpl --> ClientClass
    VanillaImpl --> VanillaServer
    
    ProxyImpl --> ServerClass
    ProxyImpl --> ClientClass
    ProxyImpl --> RelayClass
    
    GenDumps --> VanillaServer
    GenDumps --> ClientClass
    GenDumps --> PacketDumps
    
    InternalImpl --> TestUtil
    VanillaImpl --> TestUtil
    ProxyImpl --> TestUtil
    
    InternalImpl --> WaitFor
    VanillaImpl --> WaitFor
    ProxyImpl --> WaitFor
    
    InternalTestRunner --> TestedVersions
    VanillaTestRunner --> TestedVersions
    ProxyTestRunner --> TestedVersions
    
    InternalImpl --> CurrentVersion
```

**Sources:** [test/internal.test.js:1-19](), [test/vanilla.test.js:1-17](), [test/proxy.test.js:1-18](), [test/internal.js:1-13](), [test/vanilla.js:1-6](), [test/proxy.js:1-3](), [src/options.js:4-5]()

### Version Test Matrix

Each test suite iterates over the `testedVersions` array to validate compatibility across multiple protocol versions. The test runners use Jest's `describe` and `it` blocks to create individual test cases for each version:

| Test Suite | File | Test Function | Purpose |
| :--- | :--- | :--- | :--- |
| Internal | `test/internal.test.js` | `timedTest(version)` | In-process server/client with packet dumps |
| Vanilla | `test/vanilla.test.js` | `clientTest(version)` | Client against real Minecraft server |
| Proxy | `test/proxy.test.js` | `proxyTest(version)` | Relay forwarding validation |

The test matrix is controlled by the `testedVersions` array in `src/options.js`, which can be filtered in CI environments to skip intermediate versions and optimize build times.

**Sources:** [test/internal.test.js:8-19](), [test/vanilla.test.js:7-17](), [test/proxy.test.js:6-18](), [src/options.js:4-5]()

## Internal Tests

Internal tests create both a `Server` and `Client` instance within the same process, using pre-recorded packet dumps from vanilla servers to simulate realistic server behavior without requiring an external Minecraft server.

### Internal Test Flow

```mermaid
sequenceDiagram
    participant Test as "test/internal.test.js"
    participant Prepare as "prepare(version)"
    participant Dumps as "tools/genPacketDumps.js"
    participant Server as "Server instance"
    participant Client as "Client instance"
    participant SampleData as "data/VERSION/sample/"
    
    Test->>Prepare: prepare(version)
    Prepare->>Dumps: dumpPackets(version)
    
    alt Dumps exist
        Dumps-->>Prepare: Skip generation
    else Dumps missing
        Dumps->>Dumps: Start vanilla server
        Dumps->>Dumps: Connect test client
        Dumps->>Dumps: Capture all packets
        Dumps->>SampleData: Write JSON/binary files
    end
    
    Test->>Server: new Server({offline: true})
    Test->>Server: server.listen()
    Test->>Client: new Client({offline: true})
    
    Client->>Server: connect()
    Server->>Server: on('connect', client)
    Client->>Server: login packets
    Server->>Client: on('join')
    
    loop Load packet dumps
        Server->>SampleData: require('packets/*.json')
        Server->>Client: client.queue(packet)
    end
    
    Server->>Client: play_status: 'player_spawn'
    Client->>Client: emit('spawn')
    Client->>Test: Close connections
    Test->>Test: ok()
```

**Sources:** [test/internal.js:11-163](), [tools/genPacketDumps.js:11-108]()

### Key Components

#### Test Preparation

The `prepare()` function ensures packet dumps exist before running tests:

*   Calls `dumpPackets(version)` from `tools/genPacketDumps.js`. [test/internal.js:11-13]()
*   Checks if dumps already exist using `hasDumps(version)`. [tools/genPacketDumps.js:11-19]()
*   Skips generation if sufficient packet dumps are present (>10 files). [tools/genPacketDumps.js:14-16]()

#### Server Implementation

The test server in `test/internal.js` [test/internal.js:19-119]():
*   Creates a `Server` instance with `offline: true` mode. [test/internal.js:19]()
*   Listens on a random available port using `getPort()`. [test/internal.js:18-30]()
*   Handles `'connect'` event when clients join. [test/internal.js:42]()
*   Loads pre-recorded packets from `data/VERSION/sample/packets/` directory. [test/internal.js:21-27]()
*   Uses `client.queue()` for batched packet sending to replicate real server behavior. [test/internal.js:64-96]()
*   Sends sequence: resource packs → network settings → start game → biomes → chunks → play status. [test/internal.js:46-108]()

#### Client Implementation

The test client in `test/internal.js` [test/internal.js:122-163]():
*   Creates a `Client` instance connecting to the local server. [test/internal.js:122-128]()
*   Handles `'resource_packs_info'` to complete resource pack negotiation. [test/internal.js:132-148]()
*   Queues `'client_cache_status'` and `'request_chunk_radius'` packets. [test/internal.js:145-146]()
*   Sends periodic `'tick_sync'` packets to maintain connection. [test/internal.js:147]()
*   Waits for `'spawn'` event indicating successful join. [test/internal.js:150]()

#### Chunk Generation

The `requestChunks()` function [test/internal.js:165-208]() generates synthetic chunk data using `bedrock-provider`:
*   Creates `ChunkColumn` instances for the requested radius. [test/internal.js:180]()
*   Encodes chunks using `networkEncodeNoCache()`. [test/internal.js:195]()
*   Returns an array of `level_chunk` packet payloads. [test/internal.js:196-203]()

**Sources:** [test/internal.js:15-163]()

## Vanilla Server Tests

Vanilla tests validate the library against actual Minecraft Bedrock Server instances, ensuring real-world compatibility and detecting protocol changes.

### Vanilla Test Architecture

**Natural Language to Code Entity Space: Vanilla Integration**

```mermaid
graph TB
    subgraph "Test Process"
        TestRunner["test/vanilla.test.js"]
        TestImpl["test/vanilla.js clientTest()"]
    end
    
    subgraph "Server Management"
        StartServer["tools/startVanillaServer.js"]
        BedrockServer["minecraft-bedrock-server (npm package)"]
        ServerProcess["Bedrock Server Process (spawned)"]
    end
    
    subgraph "Client Connection"
        Client["Client instance (src/client.js)"]
        ConnectionFlow["Connection lifecycle (src/client.js)"]
        SpawnEvent["'spawn' event"]
    end
    
    subgraph "Network"
        PortAlloc["test/util.js getPort()"]
        RakNet["RakNet layer (jsp-raknet/raknet-native)"]
    end
    
    TestRunner --> TestImpl
    TestImpl --> StartServer
    StartServer --> BedrockServer
    BedrockServer --> ServerProcess
    
    TestImpl --> PortAlloc
    PortAlloc --> RakNet
    
    TestImpl --> Client
    Client --> RakNet
    RakNet --> ServerProcess
    
    Client --> ConnectionFlow
    ConnectionFlow --> SpawnEvent
    SpawnEvent --> TestImpl
    
    TestImpl --> ServerProcess
    TestImpl -.kills.-> ServerProcess
```

**Sources:** [test/vanilla.js:1-74](), [tools/startVanillaServer.js:1-11]()

### Test Execution

The `clientTest()` function [test/vanilla.js:7-72]() performs the following steps:

1.  **Server Startup**: Uses `startServerAndWait2(version, timeout, options)` to launch a Minecraft Bedrock Server process. [test/vanilla.js:13]()
    *   Allocates random ports for IPv4 and IPv6 using `getPort()`. [test/vanilla.js:11]()
    *   Configures server properties: `'server-port'`, `'server-portv6'`. [test/vanilla.js:13]()
    *   Waits up to 220 seconds for the server to accept connections. [test/vanilla.js:13]()
2.  **Client Connection**: Creates a `Client` instance with `raknetBackend: 'raknet-native'` for compatibility. [test/vanilla.js:16-23]()
3.  **Resource Pack Negotiation**: Handles `'resource_packs_info'` and `'resource_pack_stack'` events. [test/vanilla.js:31-42]()
4.  **Tick Synchronization**: Establishes periodic tick sync at 200ms intervals. [test/vanilla.js:48-50]()
5.  **Spawn Detection**: Waits for `'spawn'` event indicating successful join, then kills the server process. [test/vanilla.js:59-64]()

**Sources:** [test/vanilla.js:7-74]()

## Proxy Tests

Proxy tests validate the `Relay` class functionality, ensuring correct packet forwarding and interception between clients and upstream servers.

### Proxy Test Topology

```mermaid
graph LR
    subgraph "Test Client"
        TestClient["createClient()<br/>port: CLIENT_PORT"]
    end
    
    subgraph "Relay Instance"
        RelayServer["Relay (src/relay.js)<br/>listen: CLIENT_PORT<br/>destination: SERVER_PORT"]
        RelayLogic["Packet forwarding<br/>downQ/upQ"]
    end
    
    subgraph "Backend Server"
        BackendServer["Server (src/server.js)<br/>listen: SERVER_PORT"]
        ServerLogic["on('connect')<br/>on('join')<br/>disconnect()"]
    end
    
    TestClient -->|"RakNet"| RelayServer
    RelayServer -->|"Intercept & Forward"| RelayLogic
    RelayLogic -->|"RakNet"| BackendServer
    BackendServer --> ServerLogic
    ServerLogic -.disconnect.-> RelayLogic
    RelayLogic -.disconnect.-> TestClient
```

**Sources:** [test/proxy.js:1-68]()

### Test Execution Flow

The `proxyTest()` function [test/proxy.js:5-64]() establishes a three-component setup:

1.  **Backend Server** [test/proxy.js:10-27](): Creates a `Server` instance that disconnects the client on `'join'`.
2.  **Relay/Proxy** [test/proxy.js:32-46](): Creates a `Relay` instance that forwards packets bidirectionally.
3.  **Test Client** [test/proxy.js:51-62](): Connects to the relay and validates the disconnect message received from the backend server. [test/proxy.js:55-56]()

**Sources:** [test/proxy.js:5-68]()

## Packet Dump Generation

The packet dump system captures real packets from vanilla Minecraft servers to provide authentic test data for internal tests.

### Dump Tool Implementation

**`hasDumps(version)`** [tools/genPacketDumps.js:11-19]():
*   Checks if `data/VERSION/sample/packets/` directory exists and has at least 10 files. [tools/genPacketDumps.js:14]()

**`dump(version, force=true)`** [tools/genPacketDumps.js:23-100]():
*   Starts a vanilla server using `startServerAndWait2()`. [tools/genPacketDumps.js:28]()
*   Creates a test client to capture all packets received. [tools/genPacketDumps.js:70]()
*   Writes binary files for `level_chunk` packets. [tools/genPacketDumps.js:73-76]()
*   Serializes all other packets to JSON files. [tools/genPacketDumps.js:79-82]()

**Sources:** [tools/genPacketDumps.js:11-108]()

## Running Tests

### Local Development

Execute all test suites:
```bash
npm test
```

### Manual Packet Dump Generation

Generate packet dumps manually for the current version:
```bash
node tools/genPacketDumps.js
```

**Sources:** [tools/genPacketDumps.js:102-106]()

---

For details on the specific test framework implementation, see [Test Framework](#9.1).
For details on the structure and usage of packet dumps, see [Packet Dumps](#9.2).
For details on automated testing and CI workflows, see [CI and Automation](#9.3).

---

# Page: Test Framework

# Test Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/internal.js](test/internal.js)
- [test/internal.test.js](test/internal.test.js)
- [test/proxy.js](test/proxy.js)
- [test/proxy.test.js](test/proxy.test.js)
- [test/util.js](test/util.js)
- [test/vanilla.js](test/vanilla.js)
- [test/vanilla.test.js](test/vanilla.test.js)
- [tools/genPacketDumps.js](tools/genPacketDumps.js)
- [tools/startVanillaServer.js](tools/startVanillaServer.js)
- [types/Item.js](types/Item.js)

</details>



The test framework validates `bedrock-protocol` functionality across multiple Minecraft versions and deployment scenarios. It consists of three primary test suites: internal tests that verify core client-server communication using recorded data, vanilla tests that validate compatibility with official Minecraft servers, and proxy tests that ensure relay functionality works correctly.

## Test Suite Architecture

The test framework is organized into three independent test suites, each serving a distinct validation purpose:

### Test Infrastructure Overview
```mermaid
graph TB
    subgraph "Test Runner Layer"
        JEST["Jest Test Framework"]
        INTERNAL_JEST["test/internal.test.js<br/>Jest wrapper"]
        VANILLA_JEST["test/vanilla.test.js<br/>Jest wrapper"]
        PROXY_JEST["test/proxy.test.js<br/>Jest wrapper"]
    end
    
    subgraph "Test Implementation Layer"
        INTERNAL["test/internal.js<br/>startTest(), timedTest()"]
        VANILLA["test/vanilla.js<br/>clientTest()"]
        PROXY["test/proxy.js<br/>proxyTest()"]
    end
    
    subgraph "Support Infrastructure"
        DUMPS["tools/genPacketDumps.js<br/>dumpPackets(), hasDumps()"]
        VANILLA_SERVER["tools/startVanillaServer.js<br/>startServerAndWait2()"]
        UTIL["test/util.js<br/>getPort()"]
    end
    
    subgraph "Test Data"
        SAMPLE["data/{version}/sample/<br/>Packet dumps"]
        PACKETS["packets/*.json<br/>Serialized packets"]
        CHUNKS["chunks/*.bin<br/>Level chunks"]
    end
    
    subgraph "Core Components Under Test"
        CLIENT["Client"]
        SERVER["Server"]
        RELAY["Relay"]
    end
    
    JEST --> INTERNAL_JEST
    JEST --> VANILLA_JEST
    JEST --> PROXY_JEST
    
    INTERNAL_JEST --> INTERNAL
    VANILLA_JEST --> VANILLA
    PROXY_JEST --> PROXY
    
    INTERNAL --> DUMPS
    INTERNAL --> UTIL
    VANILLA --> VANILLA_SERVER
    VANILLA --> UTIL
    PROXY --> UTIL
    
    DUMPS --> VANILLA_SERVER
    DUMPS --> SAMPLE
    SAMPLE --> PACKETS
    SAMPLE --> CHUNKS
    
    INTERNAL --> SERVER
    INTERNAL --> CLIENT
    VANILLA --> CLIENT
    VANILLA --> VANILLA_SERVER
    PROXY --> SERVER
    PROXY --> RELAY
    PROXY --> CLIENT
    
    INTERNAL --> PACKETS
```
**Sources:** [test/internal.test.js:1-19](), [test/vanilla.test.js:1-17](), [test/proxy.test.js:1-18](), [test/internal.js:1-218](), [test/vanilla.js:1-74](), [test/proxy.js:1-68]()

### Test Suite Comparison

| Test Suite | Purpose | Uses Vanilla Server | Tests Relay | Isolation Level |
|------------|---------|---------------------|-------------|-----------------|
| Internal | Core protocol validation | No (uses dumps) | No | High - self-contained |
| Vanilla | Official server compatibility | Yes | No | Medium - external dependency |
| Proxy | Relay/MITM functionality | No | Yes | High - self-contained |

**Sources:** [test/internal.js:1-218](), [test/vanilla.js:1-74](), [test/proxy.js:1-68]()

## Internal Test Suite

The internal test suite (`test/internal.js`) validates core client-server communication without requiring a vanilla Minecraft server. It uses pre-recorded packet dumps from vanilla servers to simulate realistic server behavior.

### Internal Test Sequence
```mermaid
sequenceDiagram
    participant TEST["timedTest()"]
    participant PREPARE["prepare()<br/>dumpPackets()"]
    participant SERVER["bedrock-protocol Server"]
    participant CLIENT["bedrock-protocol Client"]
    participant CHUNKS["requestChunks()"]
    
    TEST->>PREPARE: "Prepare packet dumps"
    PREPARE-->>TEST: "Dumps ready"
    
    TEST->>SERVER: "new Server()<br/>port, offline: true"
    SERVER-->>TEST: "server.listen()"
    
    TEST->>CLIENT: "new Client()<br/>username: 'Notch'"
    TEST->>SERVER: "ping()"
    SERVER-->>TEST: "pongData"
    
    TEST->>CHUNKS: "requestChunks()<br/>x, z, radius"
    CHUNKS-->>TEST: "Generated chunks"
    
    CLIENT->>SERVER: "connect()"
    SERVER->>CLIENT: "'connect' event"
    
    CLIENT->>SERVER: "resource_pack_client_response"
    SERVER->>CLIENT: "network_settings"
    
    SERVER->>CLIENT: "Queue packets:<br/>player_list, start_game,<br/>item_registry, chunks"
    
    loop "Every 6.5s"
        SERVER->>CLIENT: "network_chunk_publisher_update"
    end
    
    SERVER->>CLIENT: "play_status: player_spawn"
    CLIENT->>SERVER: "'spawn' event"
    
    CLIENT->>SERVER: "close()"
    SERVER->>TEST: "Test complete"
```
**Sources:** [test/internal.js:15-163]()

### Key Test Components

The `startTest()` function [test/internal.js:15-163]() orchestrates the internal test by:

1.  **Preparation Phase**: Calls `prepare()` [test/internal.js:11-13]() which invokes `dumpPackets()` to ensure packet samples exist for the target version.
2.  **Server Setup**: Creates a `Server` instance with `offline: true` mode [test/internal.js:19]().
3.  **Ping Validation**: Verifies server advertisement using `ping()` [test/internal.js:33-34]().
4.  **Chunk Generation**: Calls `requestChunks()` [test/internal.js:165-208]() to generate world data using `bedrock-provider`.
5.  **Packet Replay**: Loads pre-recorded packets from `data/{version}/sample/packets/` [test/internal.js:21-27]() and queues them to the client.
6.  **Spawn Verification**: Waits for client `spawn` event to confirm successful join [test/internal.js:150-160]().

**Sources:** [test/internal.js:15-163]()

### Packet Loading Mechanism

The test loads sample packets using a helper function pattern [test/internal.js:21-27]():
- `getPath(packetPath)`: Resolves path to version-specific data directory.
- `get(packetPath)`: Requires the JSON sample for a specific packet.

Loaded samples include `respawn.json` [test/internal.js:36](), `player_list.json` [test/internal.js:64](), and `start_game.json` [test/internal.js:65]().

**Sources:** [test/internal.js:21-27](), [test/internal.js:36](), [test/internal.js:64-65]()

## Vanilla Server Test Suite

The vanilla test suite (`test/vanilla.js`) validates compatibility with official Minecraft Bedrock servers by connecting a `bedrock-protocol` client to a real vanilla server instance.

### Vanilla Compatibility Flow
```mermaid
sequenceDiagram
    participant TEST["clientTest()"]
    participant VANILLA["minecraft-bedrock-server<br/>startServerAndWait2()"]
    participant CLIENT["bedrock-protocol Client"]
    
    TEST->>VANILLA: "Start server<br/>version, port, v6"
    VANILLA-->>TEST: "Server handle"
    
    TEST->>CLIENT: "new Client()<br/>raknetBackend: 'raknet-native'"
    CLIENT->>VANILLA: "connect()"
    
    VANILLA->>CLIENT: "resource_packs_info"
    CLIENT->>VANILLA: "resource_pack_client_response<br/>status: 'completed'"
    
    VANILLA->>CLIENT: "resource_pack_stack"
    CLIENT->>VANILLA: "resource_pack_client_response<br/>status: 'completed'"
    
    CLIENT->>VANILLA: "client_cache_status<br/>enabled: false"
    CLIENT->>VANILLA: "request_chunk_radius<br/>radius: 1"
    
    loop "Every 200ms"
        CLIENT->>VANILLA: "tick_sync"
    end
    
    VANILLA->>CLIENT: "Game initialization packets"
    VANILLA->>CLIENT: "'spawn' event"
    
    TEST->>CLIENT: "close()"
    TEST->>VANILLA: "handle.kill()"
    TEST-->>TEST: "Test complete"
```
**Sources:** [test/vanilla.js:7-72]()

### Server Lifecycle Management

The vanilla test uses `startServerAndWait2()` [test/vanilla.js:13]() from the `minecraft-bedrock-server` package wrapped by `tools/startVanillaServer.js` [tools/startVanillaServer.js:8-10](). It allocates two ports (IPv4 and IPv6) using `getPort()` [test/vanilla.js:11]() and ensures the server process is killed on test completion or timeout [test/vanilla.js:62](), [test/vanilla.js:68]().

**Sources:** [test/vanilla.js:11-14](), [tools/startVanillaServer.js:8-10]()

## Proxy Test Suite

The proxy test suite (`test/proxy.js`) validates the `Relay` component's ability to forward packets between clients and servers.

### Proxy Architecture Mapping
```mermaid
graph LR
    subgraph "proxyTest()"
        CLIENT["bedrock-protocol Client<br/>port: CLIENT_PORT"]
        RELAY["bedrock-protocol Relay<br/>listen: CLIENT_PORT<br/>upstream: SERVER_PORT"]
        SERVER["bedrock-protocol Server<br/>port: SERVER_PORT"]
    end
    
    CLIENT -->|"connect"| RELAY
    RELAY -->|"forward"| SERVER
    SERVER -->|"disconnect<br/>'Hello world !'"| RELAY
    RELAY -->|"forward"| CLIENT
    CLIENT -->|"verify message"| TEST["Test assertion"]
```
**Sources:** [test/proxy.js:5-64]()

### Implementation Details

The `proxyTest()` function [test/proxy.js:5-64]() initializes a `Server` [test/proxy.js:10](), a `Relay` [test/proxy.js:32](), and a `createClient` [test/proxy.js:51](). It verifies that a disconnect message sent from the upstream server correctly reaches the client through the relay [test/proxy.js:55-56]().

**Sources:** [test/proxy.js:5-64]()

## Packet Dump Generation

The `tools/genPacketDumps.js` utility is used to collect sample packets from a vanilla server for use in the internal test suite.

### Dump Generation Logic
```mermaid
flowchart TD
    START["dumpPackets(version)"] --> CHECK{"hasDumps(version)?"}
    CHECK -- "No" --> START_VANILLA["startServerAndWait2()"]
    START_VANILLA --> CONNECT["Client.connect()"]
    CONNECT --> ON_PACKET["client.on('packet')"]
    ON_PACKET --> SERIALIZE["serialize(params)"]
    SERIALIZE --> WRITE["fs.writeFileSync()<br/>data/{version}/sample/packets/"]
    WRITE --> SPAWN["client.on('spawn')"]
    SPAWN --> KILL["handle.kill()"]
    KILL --> END["Dumps Complete"]
    CHECK -- "Yes" --> END
```
**Sources:** [tools/genPacketDumps.js:23-100](), [tools/genPacketDumps.js:11-19]()

### Dump Storage Structure

Packet dumps are stored in the `data/` directory organized by version [tools/genPacketDumps.js:40-44]():
- `data/{version}/sample/packets/`: JSON files containing serialized packet parameters.
- `data/{version}/sample/chunks/`: Binary files containing raw `level_chunk` buffers [tools/genPacketDumps.js:73-76]().

**Sources:** [tools/genPacketDumps.js:40-44](), [tools/genPacketDumps.js:73-83]()

## Test Execution and Utilities

### Port Allocation
The `getPort()` utility [test/util.js:3-15]() ensures tests use available ports by briefly listening on port `0` and then closing the server, providing a 200ms delay to allow the OS to release the port [test/util.js:10-12]().

### Jest Integration
Tests are run using Jest and iterate over `testedVersions` [test/internal.test.js:12](), [test/vanilla.test.js:11](), [test/proxy.test.js:10](). Timeouts are adjusted based on the number of versions being tested [test/internal.test.js:10](), [test/vanilla.test.js:9]().

**Sources:** [test/util.js:3-15](), [test/internal.test.js:8-19](), [test/vanilla.test.js:7-17](), [test/proxy.test.js:6-18]()

---

# Page: Packet Dumps

# Packet Dumps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/util.js](test/util.js)
- [test/vanilla.js](test/vanilla.js)
- [test/vanilla.test.js](test/vanilla.test.js)
- [tools/dumpPackets.js](tools/dumpPackets.js)
- [tools/genPacketDumps.js](tools/genPacketDumps.js)
- [tools/startVanillaServer.js](tools/startVanillaServer.js)
- [types/Item.js](types/Item.js)

</details>



The packet dump system captures real packet data from vanilla Minecraft Bedrock servers for use as test fixtures. The `genPacketDumps.js` tool connects to a vanilla server, records all incoming packets, and saves them in version-specific directories under `data/{version}/sample/`. These dumps enable protocol testing without requiring live server connections during test execution.

For information about how the test suite uses these packet dumps, see [Test Framework](#9.1). For protocol structure details, see [Protocol and Packets](#3.2).

## Usage in Testing

The packet dumps serve as test fixtures for the internal test suite. While `vanilla.js` connects to live servers, the internal tests can use the saved packet data to validate serialization/deserialization without requiring server processes.

The dumps are particularly valuable for:
- **Protocol regression testing**: Verifying that protocol changes don't break parsing of real packets.
- **Version compatibility testing**: Ensuring the library correctly handles packets from different Minecraft versions.
- **Offline development**: Allowing protocol work without running vanilla servers.
- **Chunk decoding validation**: Testing chunk parsing logic against real binary chunk data.

The sample data directory structure (`data/{version}/sample/`) is recognized by the test framework, allowing tests to load and replay captured packets.

Sources: [tools/genPacketDumps.js:11-19](), [test/vanilla.js:1-74]()

## Command-Line Usage

The `genPacketDumps.js` file can be executed directly to regenerate packet dumps:

```bash
node tools/genPacketDumps.js
```

When run without a parent module (`!module.parent`), it executes `dump(null, true)`, which dumps packets for the `CURRENT_VERSION` and overwrites existing files. The script outputs "Successfully dumped packets" upon completion.

Additionally, `tools/dumpPackets.js` provides a more granular dumping tool that captures up to 5 samples per packet type and generates a markdown report of collected vs. missing packets.

```bash
node tools/dumpPackets.js <version> [outputPath]
```

Sources: [tools/genPacketDumps.js:102-107](), [tools/dumpPackets.js:151-165]()

## Dump Types and Storage

The system generates two primary types of packet dumps in `genPacketDumps.js`:

| Type | Format | Location | Purpose |
|------|--------|----------|---------|
| Packet JSON | Human-readable JSON | `data/{version}/sample/packets/{name}.json` | Stores deserialized packet parameters for most packet types |
| Chunk Binary | Raw binary buffer | `data/{version}/sample/chunks/level_chunk-{i}.bin` | Stores raw `level_chunk` packet buffers for chunk decoding tests |

The `level_chunk` packets are saved separately as binary because they contain complex encoded chunk data. All other packets are serialized to JSON using `serialize(params, 2)` from `src/datatypes/util.js`.

Sources: [tools/genPacketDumps.js:70-83](), [tools/dumpPackets.js:55-74]()

## Generation Process

Title: **Packet Dump Generation Flow (genPacketDumps.js)**

```mermaid
flowchart TD
    Start["dump(version, force)"] --> GetPort["getPort() x2<br/>for port and v6"]
    GetPort --> StartServer["vanillaServer.startServerAndWait2()<br/>timeout: 120s"]
    StartServer --> CreateClient["new Client({<br/>host, port, version,<br/>username, offline: true<br/>})"]
    CreateClient --> Connect["client.connect()"]
    Connect --> MkDirs["fs.mkdirSync()<br/>packets/ and chunks/"]
    MkDirs --> ResourcePacks["client.once('resource_packs_info')"]
    ResourcePacks --> SendResponse["client.write('resource_pack_client_response',<br/>response_status: 'completed')"]
    SendResponse --> StackEvent["client.once('resource_pack_stack')"]
    StackEvent --> ClientCache["client.queue('client_cache_status',<br/>enabled: false)"]
    ClientCache --> ChunkRadius["client.queue('request_chunk_radius',<br/>chunk_radius: 1)"] 
    ChunkRadius --> TickLoop["setInterval(() => {<br/>client.queue('tick_sync')<br/>}, 200)"]
    TickLoop --> PacketCapture["client.on('packet', handler)"]
    PacketCapture --> CheckPacketType{"packet.data.name === 'level_chunk'?"}
    CheckPacketType -->|Yes| SaveBinary["fs.writeFileSync()<br/>chunks/level_chunk-{i}.bin<br/>packet.buffer"]
    CheckPacketType -->|No| CheckForce{"!fs.existsSync() || force?"}
    CheckForce -->|Yes| SaveJSON["fs.writeFileSync()<br/>packets/{name}.json<br/>serialize(params, 2)"]
    CheckForce -->|No| Skip["Skip"]
    SaveBinary --> WaitSpawn["Wait for 'spawn' event"]
    SaveJSON --> WaitSpawn
    Skip --> WaitSpawn
    WaitSpawn --> Spawn["client.on('spawn')"]
    Spawn --> Cleanup["clearInterval(loop)<br/>client.close()<br/>handle.kill()"]
```

The `dump()` function in `genPacketDumps.js` orchestrates the process. It uses `waitFor()` with a 60-second timeout to ensure cleanup occurs even if the spawn event never fires.

Sources: [tools/genPacketDumps.js:23-100](), [test/vanilla.js:30-70]()

## Validating Dump Availability

Title: **hasDumps() Validation Logic**

```mermaid
flowchart LR
    Input["hasDumps(version)"] --> BuildPath["root = join(__dirname,<br/>'../data/${version}/sample/packets/')"]
    BuildPath --> CheckExists{"fs.existsSync(root)?"}
    CheckExists -->|No| ReturnFalse1["return false"]
    CheckExists -->|Yes| GetFiles["getFiles(root).length"]
    GetFiles --> CheckCount{"length < 10?"}
    CheckCount -->|Yes| ReturnFalse2["return false"]
    CheckCount -->|No| ReturnTrue["return true"]
```

The `hasDumps()` function validates that a version has adequate packet coverage by checking for at least 10 packet files. This threshold ensures the version has sufficient sample data for meaningful testing.

Sources: [tools/genPacketDumps.js:11-19]()

## Packet Event Handler

The `client.on('packet')` handler differentiates between `level_chunk` packets and all others:

- **level_chunk packets**: Written as raw binary using `packet.buffer` to preserve the encoded chunk data. Each chunk is saved with an incrementing index.
- **Other packets**: Deserialized parameters are saved as JSON. The `force` parameter controls whether to overwrite existing files.

In `tools/dumpPackets.js`, the handler also tracks a `kindCounter` to limit captures to a `MAX_PACKETS_PER_TYPE` (default 5), ensuring the output directory doesn't become bloated with redundant packets.

Sources: [tools/genPacketDumps.js:70-83](), [tools/dumpPackets.js:55-74]()

## Server Management Integration

Title: **Vanilla Server Management Module Relationships**

```mermaid
flowchart TB
    subgraph "tools/startVanillaServer.js"
        Module["module.exports"]
        Module --> Spread["...bedrockServer"]
        Module --> StartWait["startServerAndWait(version, timeout, options)"]
        Module --> StartWait2["startServerAndWait2(version, timeout, options)"]
    end
    
    subgraph "tools/genPacketDumps.js"
        DumpFunc["dump(version, force)"] --> UseStartWait2_1["vanillaServer.startServerAndWait2(<br/>version, 1000 * 120,<br/>{ 'server-port': port, 'server-portv6': v6 })"]
    end

    subgraph "tools/dumpPackets.js"
        DumpFunc2["dump(version)"] --> UseStartWait1["vanillaServer.startServerAndWait(<br/>version, 1000 * 120,<br/>{ 'server-port': port })"]
    end
    
    subgraph "test/vanilla.js"
        TestFunc["clientTest(version)"] --> UseStartWait2_2["vanillaServer.startServerAndWait2(<br/>version, 1000 * 220,<br/>{ 'server-port': port, 'server-portv6': v6 })"]
    end
```

The `startVanillaServer.js` module wraps the `minecraft-bedrock-server` package. `startServerAndWait2()` is the preferred method for modern tests and dump generation as it supports IPv6 port configuration.

Sources: [tools/startVanillaServer.js:1-11](), [tools/genPacketDumps.js:23-66](), [test/vanilla.js:7-72](), [tools/dumpPackets.js:15-21]()

## Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `version` | string | `CURRENT_VERSION` | Minecraft version to dump packets for |
| `force` | boolean | `true` | When `true`, overwrites existing JSON files |
| `port` | number | `await getPort()` | IPv4 port for vanilla server |
| `v6` | number | `await getPort()` | IPv6 port for vanilla server |
| `username` | string | `'Packet' + random` | Client username used for the dump connection |

Title: **getPort() Dynamic Port Allocation**

```mermaid
flowchart LR
    Start["getPort()"] --> Create["const server = net.createServer()"]
    Create --> Listen["server.listen(0, '127.0.0.1')"]
    Listen --> OnListening["server.on('listening', () => {...})"]
    OnListening --> GetAddr["const { port } = server.address()"]
    GetAddr --> Close["server.close(() => {...})"]
    Close --> Delay["setTimeout(() => {<br/>resolve(port)<br/>}, 200)"]
```

The `getPort()` utility function allocates an available port by creating a temporary TCP server, listening on port 0, capturing the assigned port, and waiting 200ms after closing to ensure the OS has fully released the resource.

Sources: [test/util.js:3-17](), [tools/genPacketDumps.js:24-37]()

## Error Handling and Timeouts

The packet dump system implements robust error handling with timeouts to prevent hanging operations:

- **Server startup timeout**: 120 seconds for vanilla server to become ready.
- **Client spawn timeout**: 60 seconds for client to spawn in the game world.
- **Cleanup on timeout**: Automatically kills server processes and closes client connections via the `waitFor()` utility.

Sources: [tools/genPacketDumps.js:95-99](), [test/vanilla.js:66-70](), [tools/dumpPackets.js:85-89]()

---

# Page: CI and Automation

# CI and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/helper-bot/index.js](.github/helper-bot/index.js)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/commands.yml](.github/workflows/commands.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/update-helper.yml](.github/workflows/update-helper.yml)
- [.gitpod](.gitpod)
- [.gitpod.DockerFile](.gitpod.DockerFile)
- [.npmrc](.npmrc)

</details>



This page documents the continuous integration pipeline and automated maintenance systems used in `bedrock-protocol`. It covers the GitHub Actions CI configuration, the automated version detection helper bot, automated release publishing, and the integration of npm scripts with the CI/CD pipeline.

## Overview

The `bedrock-protocol` project employs several primary automation systems:

1.  **GitHub Actions CI Pipeline**: Runs tests on every push/PR across multiple platforms to ensure stability.
2.  **Update Helper Bot**: Monitors for new Minecraft Bedrock versions and creates tracking issues with protocol details.
3.  **Automated Publishing**: Handles npm releases and GitHub release creation upon merging to the master branch.
4.  **Repo Commands**: Provides automated linting fixes and repo management via issue comments.

## GitHub Actions CI Pipeline

### Workflow Configuration

The main CI workflow is defined in [.github/workflows/ci.yml:1-37]() and executes on push events, pull requests, and manual workflow dispatches.

```mermaid
flowchart TD
    subgraph "Trigger Events"
        PUSH["Push to branch<br/>(except gh-pages)"]
        PR["Pull Request<br/>(except gh-pages)"]
        MANUAL["Manual Dispatch<br/>(workflow_dispatch)"]
    end
    
    subgraph "Build Matrix"
        UBUNTU["ubuntu-latest<br/>Node.js 24"]
        WINDOWS["windows-latest<br/>Node.js 24"]
    end
    
    subgraph "CI Steps"
        CHECKOUT["actions/checkout@v2"]
        SETUP["actions/setup-node@v1"]
        LIBSSL["Install libssl 1.1<br/>(Linux only)"]
        INSTALL["npm install"]
        TEST["npm test"]
    end
    
    PUSH --> UBUNTU
    PUSH --> WINDOWS
    PR --> UBUNTU
    PR --> WINDOWS
    MANUAL --> UBUNTU
    MANUAL --> WINDOWS
    
    UBUNTU --> CHECKOUT
    WINDOWS --> CHECKOUT
    CHECKOUT --> SETUP
    SETUP --> LIBSSL
    LIBSSL --> INSTALL
    SETUP --> INSTALL
    INSTALL --> TEST
```

**Sources:** [.github/workflows/ci.yml:1-37]()

### Matrix Strategy

The CI employs a matrix strategy to test across multiple environments:

| Dimension | Values |
|-----------|--------|
| Operating Systems | `ubuntu-latest`, `windows-latest` |
| Node.js Versions | `24` |
| Timeout | 14 minutes |
| Fail-fast | `false` (all jobs run even if one fails) |

**Sources:** [.github/workflows/ci.yml:16-22]()

### Platform-Specific Configuration

#### Linux-Specific Setup
Older Minecraft Bedrock versions require OpenSSL 1.1, which is no longer shipped with modern Ubuntu. The CI manually installs this dependency to support legacy protocol versions:

[.github/workflows/ci.yml:30-34]()

#### Windows Configuration
Windows jobs run without additional setup steps, relying on the base Node.js environment provided by the runner.

**Sources:** [.github/workflows/ci.yml:19-36]()

## Update Helper Bot

### Purpose and Scheduling
The Update Helper Bot monitors for new Minecraft Bedrock releases and automatically creates GitHub issues to track protocol update work. It runs on a scheduled basis every 2 hours.

```mermaid
flowchart LR
    subgraph "Triggers"
        SCHEDULE["Cron: 0 */2 * * *<br/>(Every 2 hours)"]
        MANUAL["Manual Dispatch"]
    end
    
    subgraph "helper-bot Job"
        CHECKOUT["Checkout repository"]
        NODEJS["Setup Node.js 22.0.0"]
        INSTALL["npm i gh-helpers"]
        RUN["node .github/helper-bot/index.js"]
    end
    
    subgraph "External Data Sources"
        APPLE["Apple App Store API<br/>iTunes lookup endpoint"]
        PMMP["pmmp/PocketMine-MP<br/>GitHub API"]
        GOPHER["Sandertv/gophertunnel<br/>GitHub API"]
        CLOUDBURST["CloudburstMC/Protocol<br/>GitHub API"]
    end
    
    SCHEDULE --> CHECKOUT
    MANUAL --> CHECKOUT
    CHECKOUT --> NODEJS
    NODEJS --> INSTALL
    INSTALL --> RUN
    
    RUN -.fetches.-> APPLE
    RUN -.fetches.-> PMMP
    RUN -.fetches.-> GOPHER
    RUN -.fetches.-> CLOUDBURST
```

**Sources:** [.github/workflows/update-helper.yml:1-25](), [.github/helper-bot/index.js:1-140]()

### Bot Implementation

The helper bot script [.github/helper-bot/index.js:1-140]() implements the following workflow:

#### Version Detection
The bot queries the Apple App Store API to check for the latest Minecraft Bedrock version using the `latestVesionEndpoint`:

[.github/helper-bot/index.js:5]()

#### Version Support Check
The bot downloads the current `index.d.ts` from the master branch and extracts supported versions using regex:

[.github/helper-bot/index.js:96-99]()

If the latest version is already in the `supportedVersions` list, the bot closes any open tracking issue for that version via `helper.close()`.

**Sources:** [.github/helper-bot/index.js:96-113]()

#### Third-Party Protocol Tracking
The bot monitors three external repositories for protocol-related commits using `getCommitsInRepo()`:

| Repository | Code Entity |
|------------|-------------|
| `pmmp/PocketMine-MP` | `PocketMine` |
| `Sandertv/gophertunnel` | `gophertunnel` |
| `CloudburstMC/Protocol` | `CloudburstMC` |

The bot retrieves the protocol version number by downloading PocketMine's `ProtocolInfo.php` and matching `CURRENT_PROTOCOL`:

[.github/helper-bot/index.js:83-88]()

**Sources:** [.github/helper-bot/index.js:59-88](), [.github/helper-bot/index.js:124-127]()

#### Issue Management
The bot uses `gh-helpers` to manage GitHub issues. The `buildFirstIssue()` function constructs the issue body, including:
- Official release notes from the App Store.
- Links to external protocol patches.
- The extracted Protocol ID.

**Sources:** [.github/helper-bot/index.js:13-57](), [.github/helper-bot/index.js:129-136]()

## Automated Release and Commands

### npm Publishing
The `npm-publish` workflow [.github/workflows/publish.yml:1-36]() automates the release process when changes are pushed to the `master` branch.

1.  **Publish**: Uses `JS-DevTools/npm-publish@v4` to publish to the npm registry.
2.  **GitHub Release**: If a new version is published, it triggers `actions/create-release@v1` to create a corresponding GitHub tag and release.

**Sources:** [.github/workflows/publish.yml:1-36]()

### Repo Commands
The `Repo Commands` workflow [.github/workflows/commands.yml:1-23]() allows maintainers to trigger repository actions via issue comments or PR edits. It uses `PrismarineJS/prismarine-repo-actions@master`.

-   **/fixlint**: Triggers `npm run fix` (which maps to `standard --fix`) and commits the changes back to the branch.

**Sources:** [.github/workflows/commands.yml:1-23]()

## npm Scripts Integration

The build and test pipeline relies on scripts defined in `package.json`.

| Script | Command | Purpose |
|--------|---------|---------|
| `test` | `mocha --retries 2 --bail --exit` | Main test suite execution |
| `lint` | `standard` | Code style enforcement |
| `fix` | `standard --fix` | Automated style correction |

**Sources:** [package.json:9-11]()

### CI Integration Flow

```mermaid
flowchart TD
    subgraph "Developer Workflow"
        DEV["Developer pushes code"]
        COMMENT["Issue Comment: /fixlint"]
    end
    
    subgraph "GitHub Actions"
        CI["CI Workflow<br/>(.github/workflows/ci.yml)"]
        PUBLISH["Publish Workflow<br/>(.github/workflows/publish.yml)"]
        CMD["Repo Commands<br/>(.github/workflows/commands.yml)"]
    end
    
    subgraph "Action Logic"
        RUN_TESTS["npm test<br/>(includes lint)"]
        NPM_PUB["npm-publish"]
        GH_REL["create-release"]
        STND_FIX["standard --fix"]
    end
    
    DEV --> CI
    DEV --> PUBLISH
    COMMENT --> CMD
    
    CI --> RUN_TESTS
    PUBLISH --> NPM_PUB
    NPM_PUB --> GH_REL
    CMD --> STND_FIX
```

**Sources:** [.github/workflows/ci.yml:36](), [.github/workflows/publish.yml:22-35](), [.github/workflows/commands.yml:22]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/FAQ.md](docs/FAQ.md)
- [src/options.js](src/options.js)

</details>



This document provides solutions to common issues encountered when using `bedrock-protocol`, including installation problems, connection failures, authentication errors, and debugging techniques.

## Installation and Dependencies

### npm Update Issues

When updating `bedrock-protocol` or its dependencies, a standard `npm update` may not be sufficient due to nested dependency trees involving `minecraft-data` and RakNet backends.

**Issue**: Outdated protocol definitions or backends after running `npm update`.

**Solution**: Use deep dependency updates as recommended in the documentation: [README.md:37]().
```bash
npm update --depth 9999
```

### RakNet Backend Selection

The library supports multiple RakNet implementations. By default, it attempts to use `raknet-native` [src/options.js:26]().

**Issue**: Native compilation failures (C++/Rust) during installation.

**Solution**: Switch to the pure JavaScript implementation `jsp-raknet`, which requires no compilation [src/options.js:49]().
```javascript
const client = bedrock.createClient({
  host: 'localhost',
  raknetBackend: 'jsp-raknet' // Options: 'raknet-native', 'jsp-raknet', 'raknet-node'
})
```

**Sources**: [src/options.js:25-26](), [src/options.js:48-50]()

## Connection Issues

### Windows Local Connection (Loopback)

**Issue**: Cannot connect to a server running on `localhost` from the Minecraft Windows 10/11 Edition client.

**Explanation**: UWP apps like Minecraft are restricted from making local network connections (loopback) by default [docs/FAQ.md:1-2]().

**Solution**: Run PowerShell as Administrator and exempt the Minecraft package [docs/FAQ.md:3-7]().
```powershell
CheckNetIsolation LoopbackExempt -a -n="Microsoft.MinecraftUWP_8wekyb3d8bbwe"
```

**Sources**: [docs/FAQ.md:1-22](), [README.md:79]()

### Replit Connectivity

**Issue**: Connections fail or timeout when hosted on Replit.

**Explanation**: Replit environment often restricts outbound UDP connections required for the RakNet protocol [docs/FAQ.md:23-25]().

**Solution**: Use alternative cloud environments like Gitpod or GitHub Codespaces [docs/FAQ.md:27-32]().

**Sources**: [docs/FAQ.md:23-34]()

### Connection Timeout

**Issue**: Client fails to connect with a timeout error.

**Configuration**: The default `connectTimeout` is 9000ms [src/options.js:24](). If you are on a slow network or connecting to a distant server, increase this value in the `createClient` options.

**Sources**: [src/options.js:23-24]()

## Authentication and JWT Errors

### "JWT Not Active" Error

**Issue**: Clients are kicked with the message "jwt not active" [docs/FAQ.md:40]().

**Cause**: This typically occurs when the system time on the server or client is incorrect, causing the "Not Before" (`nbf`) claim in the JWT to be in the "future" relative to the validator [docs/FAQ.md:42]().

**Solution**: Synchronize the system clock on the machine running the protocol library [docs/FAQ.md:42]().

**Sources**: [docs/FAQ.md:40-42]()

### Authentication Kicks

**Issue**: Being kicked immediately during the login sequence.

**Solution**: Some servers require a specific `authTitle`. Ensure this is set if the server expects a specific client ID (e.g., Nintendo Switch vs. PC) [docs/FAQ.md:38-39]().

**Sources**: [docs/FAQ.md:35-39]()

## Version Compatibility

### Unsupported Version Error

**Issue**: `Error: Unsupported version X`.

**Explanation**: `bedrock-protocol` validates the version string against `minecraft-data`. If the version is not found in the `Versions` object, it throws an error [src/options.js:39-42]().

**Solution**: 
1. Ensure the version is supported (Minimum: `1.16.201`) [src/options.js:4]().
2. Check the `Versions` map for valid strings [src/options.js:8]().

**Sources**: [src/options.js:3-9](), [src/options.js:38-47]()

### Version Testing Matrix

To ensure stability, only a subset of versions is tested in CI to speed up builds [src/options.js:10-12]().

#### Diagram: Version Validation Flow

```mermaid
flowchart TD
    Start["bedrock.createClient(options)"] --> Validate["validateOptions(options)"]
    Validate --> CheckExists{"options.version in Versions?"}
    CheckExists -- "No" --> Warn["Console Warn & Throw Error"]
    CheckExists -- "Yes" --> CheckMin{"Protocol Version < MIN_VERSION?"}
    CheckMin -- "Yes" --> ThrowOld["Throw 'Protocol version too old'"]
    CheckMin -- "No" --> Success["Proceed with Connection"]

    subgraph "Code Entities"
        Versions["Versions Map (src/options.js)"]
        MIN_VERSION["MIN_VERSION (1.16.201)"]
    end
```

**Sources**: [src/options.js:4-12](), [src/options.js:38-50]()

## Debugging Techniques

### Enabling Debug Logs

The library uses the `debug` utility. You can enable verbose logging to see packet flows and internal state changes.

**Method**: Set the `DEBUG` environment variable to `minecraft-protocol` [README.md:125-127]().

```javascript
// At the very top of your entry file
process.env.DEBUG = 'minecraft-protocol'
```

**Sources**: [README.md:123-128](), [docs/FAQ.md:36]()

### Analyzing Packet Flow

If a client or server is misbehaving, monitoring the packet events is the first step.

#### Diagram: Debugging Data Flow

```mermaid
sequenceDiagram
    participant Net["Network (UDP/RakNet)"]
    participant Framer["Framer (src/transforms/framer.js)"]
    participant Serializer["Serializer (ProtoDef)"]
    participant Client["Client (src/client.js)"]

    Net->>Framer: Encapsulated Data
    Framer->>Serializer: Decompressed Batch
    Note over Serializer: If DEBUG='minecraft-protocol'
    Serializer-->>Client: Emit Packet Event
    Client->>Client: client.on('packet_name', ...)
```

**Sources**: [README.md:123-128](), [src/options.js:30-35]()

### Common Configuration Defaults

When troubleshooting behavior, verify if the issue stems from default settings [src/options.js:14-36]().

| Option | Default | Purpose |
| :--- | :--- | :--- |
| `autoInitPlayer` | `true` | Sends `SetPlayerInitialized` automatically [src/options.js:20]() |
| `compressionAlgorithm` | `'deflate'` | Default algorithm for server packets [src/options.js:31]() |
| `compressionThreshold` | `512` | Minimum size before compression is applied [src/options.js:35]() |
| `useRaknetWorkers` | `true` | Offloads RakNet processing to worker threads (Client only) [src/options.js:28]() |

**Sources**: [src/options.js:14-36]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.md](HISTORY.md)
- [README.md](README.md)
- [index.d.ts](index.d.ts)
- [package.json](package.json)
- [src/client.js](src/client.js)
- [src/datatypes/minecraft.js](src/datatypes/minecraft.js)
- [src/options.js](src/options.js)
- [src/rak.js](src/rak.js)
- [src/relay.js](src/relay.js)
- [src/serverPlayer.js](src/serverPlayer.js)
- [src/transforms/encryption.js](src/transforms/encryption.js)
- [src/transforms/serializer.js](src/transforms/serializer.js)
- [tools/compileProtocol.js](tools/compileProtocol.js)

</details>



This glossary defines codebase-specific terms, jargon, and architectural components used within `bedrock-protocol`. It is intended to help onboarding engineers navigate the intersection of the Minecraft Bedrock protocol and the library's implementation.

## Core Concepts

### RakNet
The underlying UDP-based transport protocol used by Minecraft Bedrock. It provides reliability, ordering, and congestion control over UDP.
*   **Backends**: The library supports multiple RakNet implementations: `raknet-native` (C++ bindings), `jsp-raknet` (Pure JS), and `raknet-node`.
*   **Reliability**: Most Minecraft packets are sent as `RELIABLE_ORDERED` [src/rak.js:93-93]().
*   **Pong**: A heartbeat mechanism used for server discovery (pinging). The pong data contains the `ServerAdvertisement`.

### ProtoDef
A framework used to define and compile binary protocols using JSON/YAML schemas.
*   **Compiler**: The library compiles these schemas into optimized JavaScript functions (`read`, `write`, `sizeOf`) at runtime or build-time [src/transforms/serializer.js:31-43]().
*   **mcpe_packet**: The top-level ProtoDef type used to encapsulate all Bedrock packets [src/transforms/serializer.js:62-67]().

### XUID
**Xbox User ID**. A unique, permanent 64-bit integer (represented as a string in JS) assigned by Xbox Live to identify a player. It differs from the UUID, which can change if the player is in offline mode [src/serverPlayer.js:109-109]().

### ClientStatus
An internal state machine tracking the lifecycle of a connection [index.d.ts:65-70]().
*   `Disconnected`: No active connection.
*   `Authenticating`: Exchanging JWTs and performing ECDH key exchange.
*   `Initializing`: Logged in, but waiting for world data/spawn.
*   `Initialized`: Fully spawned in the world and ready for regular gameplay.

---

## Data Flow & Packaging

### BatchPacket (Framer)
Bedrock Edition does not send individual Minecraft packets over RakNet. Instead, it wraps one or more packets into a "Batch".
1.  **Queueing**: Packets are added to a queue via `client.queue()` [index.d.ts:83-83]().
2.  **Compression**: The batch is compressed (typically via `deflate` or `snappy`) [src/options.js:30-31]().
3.  **Encapsulation**: The compressed payload is prefixed with a `batchHeader` (usually `0xfe`) [src/client.js:29-29]().

### Compression Algorithms
*   **Deflate**: The standard Zlib compression used in older versions and as a default [src/options.js:31-33]().
*   **Snappy**: A high-performance compression algorithm supported in newer versions.
*   **None**: Used during the initial handshake (1.19.30+) before network settings are negotiated [src/client.js:26-26]().

### JWT Chains
Authentication is handled via a chain of **JSON Web Tokens**.
*   **Identity Chain**: Contains the player's Xbox Live profile, including XUID and Gamertag [src/client.js:146-159]().
*   **Client Chain**: Contains metadata about the client device (e.g., `DeviceModel`, `SkinData`) [src/client.js:167-167]().

---

## System Architecture Diagrams

### Connection Initialization Flow
The following diagram maps the natural language "Handshake" to specific code entities and packet names.

**Handshake Logic Flow**
```mermaid
graph TD
    subgraph "Client Space"
        C_Init["client.init() [src/client.js:42]"] --> C_Rak["RakClient.connect() [src/rak.js:79]"]
        C_Rak --> C_ReqNet["Packet: request_network_settings [src/client.js:115]"]
    end

    subgraph "Server Space"
        S_ReqNet["Player.readPacket() [src/serverPlayer.js:174]"] --> S_NetSet["Player.sendNetworkSettings() [src/serverPlayer.js:45]"]
        S_NetSet --> S_Login["Packet: login [src/serverPlayer.js:181]"]
    end

    C_ReqNet -- "UDP (RakNet)" --> S_ReqNet
    S_NetSet -- "UDP (RakNet)" --> C_Init
    S_Login --> S_Verify["LoginVerify() [src/handshake/loginVerify.js]"]
```
*Sources: [src/client.js:42-58](), [src/serverPlayer.js:45-55](), [src/serverPlayer.js:161-190]()*

### Relay Architecture
The Relay acts as both a `Server` (to the actual user) and a `Client` (to the destination server).

**Relay Entity Mapping**
```mermaid
graph LR
    subgraph "Downstream (Client to Proxy)"
        Client["External Game Client"] -- "readPacket()" --> RP["RelayPlayer [src/relay.js:9]"]
    end

    subgraph "Upstream (Proxy to Backend)"
        RP -- "upstream.queue()" --> UC["Upstream Client [src/relay.js:186]"]
        UC -- "readUpstream()" --> RP
    end

    subgraph "Logic"
        RP -- "emit('clientbound')" --> Interceptor["User Middleware"]
        RP -- "emit('serverbound')" --> Interceptor
    end

    UC -- "UDP" --> Remote["Vanilla Server"]
```
*Sources: [src/relay.js:9-37](), [src/relay.js:117-158](), [src/relay.js:186-210]()*

---

## Jargon Reference Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **MOTD** | Message of the Day; the text shown in the server browser. | `ServerOptions.motd` [index.d.ts:56-61]() |
| **ServerAdvertisement** | The structured object used to generate the RakNet pong string. | `Server.getAdvertisement()` [src/rak.js:106-106]() |
| **tick_sync** | A legacy packet used to synchronize client/server time; deprecated in 1.21+. | [HISTORY.md:80-80]() |
| **Framer** | Internal logic (often in `Connection`) that handles batching and compression. | `Connection.startQueue()` [src/client.js:84-84]() |
| **ECDH** | Elliptic-curve Diffie–Hellman; used to derive the `secretKeyBytes` for encryption. | `KeyExchange()` [src/handshake/keyExchange.js]() |
| **NBT** | Named Binary Tag; the format used for complex data like items and level chunks. | `readNbt` [src/datatypes/minecraft.js:23-25]() |

## Encryption Details
Bedrock uses **AES-256** for traffic encryption.
*   **AES-256-CFB8**: Used in versions prior to 1.16.220 [src/transforms/encryption.js:29-29]().
*   **AES-256-GCM**: Used in modern versions (1.16.220+) [src/transforms/encryption.js:31-31]().
*   **Checksum**: An 8-byte SHA-256 hash (truncated) appended to each packet before encryption [src/transforms/encryption.js:16-25]().

*Sources: [src/transforms/encryption.js:1-105](), [src/options.js:1-52](), [index.d.ts:1-170]()*