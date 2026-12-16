<!-- source: DeepWiki mcp.deepwiki.com · repo PrismarineJS/bedrock-protocol · page 1 Introduction · fetched 2026-11-16 -->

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

