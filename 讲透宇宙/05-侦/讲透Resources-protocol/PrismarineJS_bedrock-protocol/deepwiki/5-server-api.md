<!-- source: DeepWiki mcp.deepwiki.com · repo PrismarineJS/bedrock-protocol · page 5 Server API · fetched 2026-11-16 -->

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

