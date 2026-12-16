<!-- source: DeepWiki mcp.deepwiki.com · repo colyseus/colyseus · page 3 Room System · fetched 2026-11-12 -->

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

