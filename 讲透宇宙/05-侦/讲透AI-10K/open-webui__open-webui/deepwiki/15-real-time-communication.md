<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/open-webui · page 15 Real-time Communication · fetched 2026-11-19 -->

# Real-time Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/open_webui/models/chats.py](backend/open_webui/models/chats.py)
- [backend/open_webui/routers/chats.py](backend/open_webui/routers/chats.py)
- [backend/open_webui/socket/main.py](backend/open_webui/socket/main.py)
- [backend/open_webui/socket/utils.py](backend/open_webui/socket/utils.py)
- [backend/open_webui/utils/rate_limit.py](backend/open_webui/utils/rate_limit.py)
- [backend/open_webui/utils/redis.py](backend/open_webui/utils/redis.py)
- [src/lib/apis/chats/index.ts](src/lib/apis/chats/index.ts)

</details>



## Purpose and Scope

Open WebUI’s real-time communication layer uses Socket.IO for client–server event exchange, handling chat streaming, collaborative editing, channels, and task status updates [backend/open_webui/socket/main.py:1-16,101-147](). The backend configures an ASGI `socketio.AsyncServer` (`sio`), which can integrate with Redis for multi-node event distribution [backend/open_webui/socket/main.py:101-147](). 

This page provides a high-level overview of the real-time subsystem and links to its detailed child pages:

- [WebSocket Architecture](#15.1) — Socket.IO server configuration (`sio`), connections, rate limiting, and event routing [backend/open_webui/socket/main.py:101-150]().
- [Event Handling System](#15.2) — Event types (chat, channel, Yjs, task) and handlers on frontend and backend [backend/open_webui/socket/main.py:38-60]().
- [Multi-node Synchronization](#15.3) — Redis-based synchronization across instances using `AsyncRedisRoomChannelManager` or `socketio.AsyncRedisManager`, along with distributed state structures (`RedisDict`, `CachedRedisDict`, `RedisLock`) [backend/open_webui/socket/main.py:104-120,159-185](), [backend/open_webui/socket/utils.py:27-105]().

Sources: [backend/open_webui/socket/main.py:1-16,38-60,101-150](), [backend/open_webui/socket/utils.py:27-105]()

## Architecture Overview

The real-time subsystem bridges Socket.IO clients to the backend FastAPI application and Socket.IO ASGI server. The server utilizes `JSONOnlyPacket` to optimize JSON-serializable payloads by skipping unnecessary binary scanning [backend/open_webui/socket/main.py:93-101](). When `WEBSOCKET_MANAGER` is set to `'redis'`, the server coordinates across multiple backend worker instances using Redis [backend/open_webui/socket/main.py:104-135]().

The overview below connects real-time components and distributed structures to the codebase entities implementing them. For deep dive details, consult [WebSocket Architecture](#15.1) and [Multi-node Synchronization](#15.3).

**Diagram: Real-time subsystem code entity mapping**

```mermaid
graph LR
  Client["Socket.IO Client"]
  Server["socketio.AsyncServer sio"]
  Packet["JSONOnlyPacket"]
  Manager["AsyncRedisRoomChannelManager"]
  Pool["SESSION_POOL / USAGE_POOL RedisDict"]
  Redis["redis.asyncio Redis"]

  Client -->|"WebSocket/Polling"| Server
  Server -->|"serializes via"| Packet
  Server -->|"client_manager"| Manager
  Manager -->|"pub/sub sync"| Redis
  Pool -->|"hash persistence"| Redis
```

Sources: [backend/open_webui/socket/main.py:93-135,159-185](), [backend/open_webui/socket/utils.py:77-105]()

### System Components and Data Flow

The backend instantiates `sio` as an ASGI server supporting configurable transport protocols (`websocket` or `polling`) based on `ENABLE_WEBSOCKET_SUPPORT` [backend/open_webui/socket/main.py:121-135](). Large payloads and notes are accommodated by setting `SOCKETIO_MAX_HTTP_BUFFER_SIZE` to 16 MiB [backend/open_webui/socket/main.py:84-85](). 

**Diagram: WebSocket event processing flow**

```mermaid
sequenceDiagram
  participant Client as "Client"
  participant Server as "socketio.AsyncServer sio"
  participant Manager as "AsyncRedisRoomChannelManager"
  participant Redis as "Redis Backend"

  Client->>Server: "Emit Socket.IO Event"
  Server->>Manager: "Route via channel manager"
  Manager->>Redis: "Publish / Sync cross-instance"
  Redis-->>Manager: "Broadcast message"
  Manager-->>Server: "Dispatch to room SIDs"
  Server-->>Client: "Stream / Response"
```

Sources: [backend/open_webui/socket/main.py:101-148](), [backend/open_webui/socket/redis_room_channels.py:1-](), [backend/open_webui/socket/utils.py:77-105]()

### Deployment Modes

Depending on the environment configuration, the real-time infrastructure operates in standalone mode or distributed Redis manager mode.

| Configuration Mode | Socket.IO Manager Class | State & Coordination Backend |
|---|---|---|
| Standalone / Default | None (Default in-memory manager) | In-memory rooms and session pools |
| Redis Mode (`WEBSOCKET_MANAGER == 'redis'`) | `AsyncRedisRoomChannelManager` or `socketio.AsyncRedisManager` | `REDIS`, `MODELS` (`CachedRedisDict`), `SESSION_POOL` (`RedisDict`), `USAGE_POOL` (`RedisDict`) [backend/open_webui/socket/main.py:104-120,159-185]() |

Sources: [backend/open_webui/socket/main.py:104-120,159-185]()

For complete server configuration parameters, transport settings, and rate-limiting strategies, see [WebSocket Architecture](#15.1).

## WebSocket Connection Lifecycle

The connection lifecycle encompasses client handshake, transport upgrading, room assignment, and heartbeat monitoring. Heartbeats and timeouts are governed by environment variables such as `WEBSOCKET_HEARTBEAT_INTERVAL`, `WEBSOCKET_SERVER_PING_INTERVAL`, and `WEBSOCKET_SERVER_PING_TIMEOUT` [backend/open_webui/socket/main.py:24,35-36]().

For detailed connection flows, authentication verification during handshake, and event routing implementation, see [WebSocket Architecture](#15.1).

Sources: [backend/open_webui/socket/main.py:24,35-36,131-132]()

## Event Handling System

Open WebUI dispatches various event categories across the WebSocket layer, including chat message streaming, channel activity, collaborative document updates (Yjs), and background task status notifications [backend/open_webui/socket/main.py:38-60](). The backend imports models such as `ChatMessages`, `Channels`, `Notes`, and `Users` to process these events appropriately [backend/open_webui/socket/main.py:38-45]().

For an exhaustive enumeration of event types, frontend event listeners, and backend event handlers, see [Event Handling System](#15.2).

Sources: [backend/open_webui/socket/main.py:38-60]()

## Multi-node Synchronization

When deploying Open WebUI across multiple replicas or server nodes, state synchronization is achieved through Redis. The backend provides robust distributed primitives in `backend/open_webui/socket/utils.py` and connection factory support in `backend/open_webui/utils/redis.py` [backend/open_webui/socket/utils.py:1-105](), [backend/open_webui/utils/redis.py:1-115]().

**Diagram: Multi-node state coordination classes**

```mermaid
graph TD
  Proxy["SentinelRedisProxy"] -->|wraps| RedisClient["redis.asyncio / sync Redis"]
  Dict["RedisDict"] -->|uses| RedisClient
  CacheDict["CachedRedisDict"] -->|extends| Dict
  Lock["RedisLock"] -->|uses SET NX EX| RedisClient
  Rate["RateLimiter"] -->|sliding window hits| RedisClient
```

Sources: [backend/open_webui/socket/utils.py:27-105](), [backend/open_webui/utils/redis.py:119-156](), [backend/open_webui/utils/rate_limit.py:8-114]()

### Distributed State & Synchronization Primitives

- **`RedisDict`**: Provides a dictionary-like interface backed by Redis hashes, handling JSON serialization via `JSONCodec` [backend/open_webui/socket/utils.py:77-96]().
- **`CachedRedisDict`**: Adds caching layers over Redis hash structures for high-read entities like models [backend/open_webui/socket/main.py:169-174]().
- **`RedisLock`**: Implements distributed locking using Redis `SET` with `NX` and `EX` semantics, complete with Lua scripts for safe renewal and release [backend/open_webui/socket/utils.py:27-75]().
- **`RateLimiter`**: Implements rolling window rate-limiting using Redis counters with automatic in-memory fallback [backend/open_webui/utils/rate_limit.py:8-114]().

Sources: [backend/open_webui/socket/main.py:169-174](), [backend/open_webui/socket/utils.py:27-96](), [backend/open_webui/utils/rate_limit.py:8-114]()

For detailed documentation on multi-instance pub/sub channel routing and state replication, see [Multi-node Synchronization](#15.3).

---

For full technical details, consult the child pages:

- [WebSocket Architecture](#15.1)
- [Event Handling System](#15.2)
- [Multi-node Synchronization](#15.3)

Sources: [backend/open_webui/socket/main.py:1-185](), [backend/open_webui/socket/utils.py:1-105](), [backend/open_webui/utils/redis.py:1-115](), [backend/open_webui/utils/rate_limit.py:8-114]()

---

