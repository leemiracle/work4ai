<!-- source: DeepWiki mcp.deepwiki.com · repo PrismarineJS/bedrock-protocol · page 6 Relay and Proxy · fetched 2026-11-16 -->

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

