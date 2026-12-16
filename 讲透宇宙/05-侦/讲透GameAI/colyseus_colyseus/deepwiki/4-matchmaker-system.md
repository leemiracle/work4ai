<!-- source: DeepWiki mcp.deepwiki.com · repo colyseus/colyseus · page 4 MatchMaker System · fetched 2026-11-12 -->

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

