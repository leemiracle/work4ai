<!-- source: DeepWiki mcp.deepwiki.com · repo PrismarineJS/bedrock-protocol · page 4 Client API · fetched 2026-11-16 -->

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

