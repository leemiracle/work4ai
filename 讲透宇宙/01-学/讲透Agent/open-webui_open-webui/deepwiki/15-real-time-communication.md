<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/open-webui · page 15 Real-time Communication · fetched 2026-11-13 -->

# Real-time Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/open_webui/models/folders.py](backend/open_webui/models/folders.py)
- [backend/open_webui/routers/folders.py](backend/open_webui/routers/folders.py)
- [backend/open_webui/socket/main.py](backend/open_webui/socket/main.py)
- [backend/open_webui/socket/utils.py](backend/open_webui/socket/utils.py)
- [backend/open_webui/utils/access_control/folders.py](backend/open_webui/utils/access_control/folders.py)
- [backend/open_webui/utils/rate_limit.py](backend/open_webui/utils/rate_limit.py)
- [backend/open_webui/utils/redis.py](backend/open_webui/utils/redis.py)
- [src/lib/components/common/ChatParticipants.svelte](src/lib/components/common/ChatParticipants.svelte)
- [src/lib/components/common/RichTextInput/Collaboration.ts](src/lib/components/common/RichTextInput/Collaboration.ts)
- [src/lib/components/common/RichTextInput/FileAttachment.ts](src/lib/components/common/RichTextInput/FileAttachment.ts)
- [src/lib/components/layout/Sidebar/SharedFolderItem.svelte](src/lib/components/layout/Sidebar/SharedFolderItem.svelte)

</details>



## Purpose and Scope

Open WebUI’s real-time communication layer uses Socket.IO for client–server event exchange. The backend configures an ASGI `socketio.AsyncServer`; depending on configuration, its client manager can use Redis to support coordination across server instances [backend/open_webui/socket/main.py:14-16,101-147](). The client-side collaboration provider uses Yjs over Socket.IO for shared document editing [src/lib/components/common/RichTextInput/Collaboration.ts:1-18,41-58]().

This page introduces the subsystem and links to its detailed child pages:

- [WebSocket Architecture](#15.1) — Socket.IO server configuration, connections, rate limiting, and event routing.
- [Event Handling System](#15.2) — Chat, channel, Yjs, and task event types and their handlers.
- [Multi-node Synchronization](#15.3) — Redis-backed synchronization across instances.

Sources: [backend/open_webui/socket/main.py:14-16,101-147](), [src/lib/components/common/RichTextInput/Collaboration.ts:1-18,41-58]()

## Architecture Overview

The real-time subsystem connects Socket.IO clients to the backend’s `sio` server. Server configuration includes allowed origins, transport options, ping settings, JSON handling, and maximum HTTP buffer size [backend/open_webui/socket/main.py:78-82,101-147](). When `WEBSOCKET_MANAGER` is set to `'redis'`, the server is configured with a Redis client manager; it also initializes Redis-backed dictionaries for model, session, and usage state [backend/open_webui/socket/main.py:101-147,156-184]().

The overview below connects user-facing collaboration and shared state to the code entities that implement them. It does not enumerate all event handlers or connection lifecycle details; see [WebSocket Architecture](#15.1) and [Event Handling System](#15.2) [backend/open_webui/socket/main.py:101-147](), [src/lib/components/common/RichTextInput/Collaboration.ts:41-58]().

**Diagram: Real-time subsystem and code entities**

```mermaid
graph LR
  Editor["CollaborativeEditor"]
  Provider["SocketIOCollaborationProvider"]
  ClientEvents["ydoc:document:join and ydoc:document:update"]
  Server["sio"]
  Manager["AsyncRedisRoomChannelManager or socketio.AsyncRedisManager"]
  State["SESSION_POOL and USAGE_POOL"]
  Redis["Redis"]

  Editor -->|"uses"| Provider
  Provider -->|"emits and receives"| ClientEvents
  ClientEvents -->|"Socket.IO transport"| Server
  Server -->|"client_manager"| Manager
  Manager -->|"distributed message coordination"| Redis
  State -->|"RedisDict when configured"| Redis
```

Sources: [backend/open_webui/socket/main.py:101-147,156-184](), [src/lib/components/common/RichTextInput/Collaboration.ts:41-58,119-169](), [backend/open_webui/socket/utils.py:77-105]()

### System Components and Data Flow

The backend creates `sio` as an ASGI Socket.IO server [backend/open_webui/socket/main.py:119-133](). In Redis-manager mode, it chooses between `AsyncRedisRoomChannelManager` and `socketio.AsyncRedisManager` according to `WEBSOCKET_REDIS_ROOM_CHANNELS`; otherwise, it constructs the server without a Redis client manager [backend/open_webui/socket/main.py:102-148](). The client-side `SocketIOCollaborationProvider` emits Yjs document events and listens for document updates and state from the server [src/lib/components/common/RichTextInput/Collaboration.ts:119-169,171-224]().

**Diagram: Client-to-server collaboration path**

```mermaid
sequenceDiagram
  participant Editor as "RichTextEditor"
  participant Provider as "SocketIOCollaborationProvider"
  participant Socket as "Socket.IO client"
  participant Server as "sio (AsyncServer)"
  participant RedisManager as "AsyncRedisRoomChannelManager or AsyncRedisManager"

  Editor->>Provider: "Yjs document changes"
  Provider->>Socket: "emit ydoc:document:update"
  Socket->>Server: "Socket.IO event"
  Server->>RedisManager: "manager-backed coordination when configured"
  Server-->>Socket: "ydoc:document:update or ydoc:document:state"
  Socket-->>Provider: "event listener"
  Provider-->>Editor: "apply Yjs update or state"
```

Sources: [backend/open_webui/socket/main.py:101-147](), [src/lib/components/common/RichTextInput/Collaboration.ts:119-169,171-224]()

### Deployment Modes

The Socket.IO setup has two broad configurations: a server without a Redis client manager, and a Redis-manager configuration selected by `WEBSOCKET_MANAGER == 'redis'` [backend/open_webui/socket/main.py:101-147](). Redis-manager mode can use the room-channel manager or the standard `socketio.AsyncRedisManager` [backend/open_webui/socket/main.py:117-118](). The backend also constructs Redis-backed state structures in that mode [backend/open_webui/socket/main.py:156-184]().

| Configuration | Socket.IO manager | Related state |
|---|---|---|
| Redis manager disabled | No Redis client manager is passed to `sio` | The server setup does not configure Redis-backed socket state. |
| `WEBSOCKET_MANAGER == 'redis'` | `AsyncRedisRoomChannelManager` or `socketio.AsyncRedisManager` | `MODELS`, `SESSION_POOL`, and `USAGE_POOL` are initialized as Redis-backed structures. |

Sources: [backend/open_webui/socket/main.py:101-147,156-184]()

For server configuration and connection details, see [WebSocket Architecture](#15.1). For cross-instance coordination, see [Multi-node Synchronization](#15.3).

## WebSocket Connection Lifecycle

The available code shows the Socket.IO server configuration and client-side collaboration provider, but not the backend connection-handler definitions [backend/open_webui/socket/main.py:78-82,118-147](), [src/lib/components/common/RichTextInput/Collaboration.ts:95-105,131-169](). The server’s transport, CORS, heartbeat, and payload-size settings are configured when `sio` is constructed [backend/open_webui/socket/main.py:118-147](). The collaboration provider registers event listeners and joins a document when its editor is ready and the socket is connected [src/lib/components/common/RichTextInput/Collaboration.ts:95-105,131-169]().

For the full connection lifecycle, including authentication and event routing, see [WebSocket Architecture](#15.1) [backend/open_webui/socket/main.py:101-147]().

### Connection Establishment

The backend creates `sio` in ASGI mode and configures its transport options from `ENABLE_WEBSOCKET_SUPPORT`: WebSocket transport is enabled when the setting is true; otherwise the configured transport is polling [backend/open_webui/socket/main.py:118-148](). On the client side, `SocketIOCollaborationProvider.setEditor` checks the socket connection state and invokes `joinDocument` when connected [src/lib/components/common/RichTextInput/Collaboration.ts:95-105,190-200]().

Sources: [backend/open_webui/socket/main.py:118-148](), [src/lib/components/common/RichTextInput/Collaboration.ts:95-105,190-200]()

### Room Management

The supplied excerpts show that the Redis manager can be configured for Socket.IO room channels, but do not include the backend’s room-join handlers or room naming conventions [backend/open_webui/socket/main.py:46,101-117](). The client collaboration provider emits `ydoc:document:join` with a document ID and user information; see [Event Handling System](#15.2) for the event-level overview and [WebSocket Architecture](#15.1) for routing details [src/lib/components/common/RichTextInput/Collaboration.ts:212-222]().

Sources: [backend/open_webui/socket/main.py:46,101-117](), [src/lib/components/common/RichTextInput/Collaboration.ts:212-222]()

## Event Handling System

The frontend collaboration provider emits `ydoc:document:join` and `ydoc:document:update`, and listens for `ydoc:document:update`, `ydoc:document:state`, and `ydoc:awareness:update` [src/lib/components/common/RichTextInput/Collaboration.ts:212-222](). These events carry document updates, initial or synchronized document state, and awareness updates for collaborative editing [src/lib/components/common/RichTextInput/Collaboration.ts:212-222]().

The backend Socket.IO module imports application models and task utilities, indicating that its broader event system spans more than document collaboration [backend/open_webui/socket/main.py:38-60](). This parent page does not detail individual event handlers; see [Event Handling System](#15.2).

Sources: [backend/open_webui/socket/main.py:38-60](), [src/lib/components/common/RichTextInput/Collaboration.ts:212-222]()

## Multi-node Synchronization

When Redis manager mode is enabled, the Socket.IO server uses a Redis-backed manager [backend/open_webui/socket/main.py:101-117](). The backend also initializes `MODELS`, `SESSION_POOL`, and `USAGE_POOL` using `CachedRedisDict` and `RedisDict` [backend/open_webui/socket/main.py:156-184](). These structures are backed by Redis connection settings that can include Sentinel and Cluster options [backend/open_webui/socket/main.py:156-184]().

`RedisDict` serializes values with `JSONCodec` and stores them in Redis hashes [backend/open_webui/socket/utils.py:77-96](). `RedisLock` uses Redis `SET` with `NX` and an expiry to acquire a lock [backend/open_webui/socket/utils.py:27-65](). These are supporting primitives for shared state and coordination; details of their use across server instances belong in [Multi-node Synchronization](#15.3) [backend/open_webui/socket/utils.py:27-105]().

**Diagram: Redis-backed state and coordination entities**

```mermaid
graph TD
  Server["sio"]
  Manager["AsyncRedisRoomChannelManager or socketio.AsyncRedisManager"]
  Models["MODELS (CachedRedisDict)"]
  Sessions["SESSION_POOL (RedisDict)"]
  Usage["USAGE_POOL (RedisDict)"]
  Lock["RedisLock"]
  RedisConnection["get_redis_connection"]
  Redis["Redis"]

  Server -->|"client_manager"| Manager
  Models -->|"Redis-backed data"| Redis
  Sessions -->|"Redis-backed data"| Redis
  Usage -->|"Redis-backed data"| Redis
  Lock -->|"acquire with SET NX EX"| Redis
  Models --> RedisConnection
  Sessions --> RedisConnection
  Usage --> RedisConnection
  Lock --> RedisConnection
  Manager -->|"cross-instance message coordination"| Redis
```

Sources: [backend/open_webui/socket/main.py:101-117,156-188](), [backend/open_webui/socket/utils.py:27-76,77-105]()

### Shared State with RedisDict

`RedisDict` provides dictionary-like access backed by Redis hashes, including JSON serialization for values [backend/open_webui/socket/utils.py:77-96](). In Redis manager mode, `SESSION_POOL` and `USAGE_POOL` are created as `RedisDict` instances, while `MODELS` uses `CachedRedisDict` [backend/open_webui/socket/main.py:156-184]().

Sources: [backend/open_webui/socket/main.py:156-184](), [backend/open_webui/socket/utils.py:77-96]()

### Distributed Locking

`RedisLock` acquires a lock with Redis `SET` using `NX` and an expiry, and provides renewal and release operations [backend/open_webui/socket/utils.py:27-75](). The Socket.IO module creates a `RedisLock` for usage cleanup when Redis manager mode is enabled [backend/open_webui/socket/main.py:187-188]().

Sources: [backend/open_webui/socket/utils.py:27-75](), [backend/open_webui/socket/main.py:187-188]()

For details on shared state and synchronization behavior, see [Multi-node Synchronization](#15.3).

---

For full technical details, see the child pages:

- [WebSocket Architecture](#15.1)
- [Event Handling System](#15.2)
- [Multi-node Synchronization](#15.3)

Sources: [backend/open_webui/socket/main.py:101-147,156-189](), [backend/open_webui/socket/utils.py:27-105](), [src/lib/components/common/RichTextInput/Collaboration.ts:119-233]()

---

