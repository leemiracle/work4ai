<!-- source: DeepWiki mcp.deepwiki.com · repo colyseus/colyseus · page 6 Distributed Architecture · fetched 2026-11-12 -->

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

