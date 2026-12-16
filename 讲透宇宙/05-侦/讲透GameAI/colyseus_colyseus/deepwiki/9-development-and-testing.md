<!-- source: DeepWiki mcp.deepwiki.com · repo colyseus/colyseus · page 9 Development and Testing · fetched 2026-11-12 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/package.json
- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Room.ts
- packages/core/src/utils/Utils.ts
- packages/example/package.json
- packages/serializer/legacy-schema-serializer/package.json
- packages/testing/package.json
- pnpm-lock.yaml

</details>



This page provides an overview of the development workflow tools and testing approaches available in the Colyseus ecosystem. It covers four distinct tool categories: the in-process `devMode` feature for faster iteration loops, the `@colyseus/testing` unit testing package, the `@colyseus/loadtest` load testing CLI, and the visual debugging tools (`@colyseus/playground` and the SDK debug overlay).

For details on server startup configuration (including the `devMode` option itself), see [Server Initialization and Configuration](#2.1). For monitoring and statistics in production, see [Monitoring and Statistics](#8.4).

---

## Tool Ecosystem Overview

The four development and testing tools occupy different positions in the development lifecycle:

**Development and Testing Tool Map**

```mermaid
flowchart TD
    Dev["Developer Workstation"]

    subgraph "Inner Loop"
        DM["devMode\n(packages/core/src/utils/DevMode.ts)"]
        PG["@colyseus/playground\n(packages/playground)"]
    end

    subgraph "Automated Testing"
        UT["@colyseus/testing\n(packages/testing)"]
        MM["matchMaker.setup()\nmatchMaker.gracefullyShutdown()"]
    end

    subgraph "Performance Validation"
        LT["@colyseus/loadtest\n(packages/loadtest)"]
        SDK["@colyseus/sdk\n(packages/sdk)"]
    end

    subgraph "Runtime Observation"
        MON["@colyseus/monitor\n(packages/monitor)"]
        SDKDBG["SDK Debug Overlay\n(packages/sdk)"]
    end

    Dev --> DM
    Dev --> PG
    Dev --> UT
    Dev --> LT
    Dev --> MON

    UT --> MM
    LT --> SDK
    PG --> SDK
    SDKDBG --> SDK
```

Sources: [packages/testing/package.json:1-61](), [packages/core/src/MatchMaker.ts:84-125](), [pnpm-lock.yaml:419-437]()

---

## Development Mode (`devMode`)

`devMode` is a feature built directly into `@colyseus/core` that preserves room state and client seat reservations across server restarts. This eliminates the need to manually reconnect clients every time the server process is restarted during development.

### How devMode Works

When `devMode` is active, the shutdown sequence serializes room state to a local cache. On the next startup, the cached data is used to restore room instances with their previous IDs and state.

**devMode Lifecycle: Shutdown and Restore**

```mermaid
sequenceDiagram
    participant Server as "Server Process"
    participant MM as "matchMaker\n(MatchMaker.ts)"
    participant DM as "DevMode.ts\n(cacheRoomHistory)"
    participant Cache as "Presence Cache\n(LocalPresence / Redis)"
    participant Room as "Room instance"

    Note over Server: Process receives SIGTERM/restart
    Server->>MM: "gracefullyShutdown()"
    MM->>DM: "cacheRoomHistory(rooms)"
    DM->>Room: "onCacheRoom()"
    Room-->>DM: "custom cached data"
    DM->>Cache: "hset(getRoomRestoreListKey(), ...)"
    Note over Cache: Room IDs, clientOptions, processId stored

    Note over Server: Process restarts
    Server->>MM: "setup()"
    MM->>DM: "getPreviousProcessId()"
    DM-->>MM: "previous processId"
    Server->>MM: "accept()"
    MM->>DM: "reloadFromCache()"
    DM->>Cache: "hgetall(getRoomRestoreListKey())"
    Cache-->>DM: "room restore list"
    DM->>MM: "handleCreateRoom(roomName, opts, restoringRoomId)"
    MM->>Room: "new Room()"
    MM->>Room: "onRestoreRoom(cached)"
```

Sources: [packages/core/src/MatchMaker.ts:84-125](), [packages/core/src/MatchMaker.ts:132-173](), [packages/core/src/MatchMaker.ts:703-735](), [packages/core/src/MatchMaker.ts:510-520]()

### Key devMode Functions and Hooks

| Symbol | Location | Role |
|--------|----------|------|
| `isDevMode` | `packages/core/src/utils/DevMode.ts` | Boolean flag checked throughout the codebase |
| `cacheRoomHistory(rooms)` | `packages/core/src/utils/DevMode.ts` | Serializes all room states to cache during shutdown |
| `reloadFromCache()` | `packages/core/src/utils/DevMode.ts` | Restores rooms from cache on startup |
| `getPreviousProcessId()` | `packages/core/src/utils/DevMode.ts` | Retrieves the processId from the previous run |
| `getRoomRestoreListKey()` | `packages/core/src/utils/DevMode.ts` | Returns the Presence key storing the room restore list |
| `onCacheRoom()` | `packages/core/src/Room.ts` | Optional Room hook; return custom data to persist |
| `onRestoreRoom(cached?)` | `packages/core/src/Room.ts` | Optional Room hook; receives the data from `onCacheRoom` |

Sources: [packages/core/src/Room.ts:558-570](), [packages/core/src/MatchMaker.ts:6-6]()

### devMode Behavior Differences

Several code paths branch explicitly on `isDevMode`:

- `onBeforeShutdown()` sends `CloseCode.MAY_TRY_RECONNECT` instead of `CloseCode.SERVER_SHUTDOWN`, so the client SDK can attempt reconnection after the restart. [packages/core/src/Room.ts:549-555]()
- `roomId` assignment is allowed during room restoration (bypassing the normal "onCreate only" restriction). [packages/core/src/MatchMaker.ts:527-531]()
- The `matchMaker.processId` is re-used from the previous run, keeping seat reservations valid. [packages/core/src/MatchMaker.ts:107-110]()
- Health checks skip cleanup of stale room IDs so that restored rooms are not removed. [packages/core/src/MatchMaker.ts:929-932]()
- In-room error handling sends the error payload to the client instead of forcibly closing the connection. [packages/core/src/Room.ts:265-272]()

For full documentation of devMode internals, see [Development Mode](#9.1).

---

## Testing Framework (`@colyseus/testing`)

`@colyseus/testing` provides utilities for writing automated unit and integration tests against Colyseus room classes without starting a real WebSocket server.

**Package:** `packages/testing/` — `@colyseus/testing` v0.17.11  
**Peer dependencies:** `@colyseus/core`, `@colyseus/sdk`, `@colyseus/tools`

### Test Architecture

```mermaid
flowchart LR
    Test["Test file\n(mocha / jest / vitest)"]
    Setup["matchMaker.setup()\n(MatchMaker.ts)"]
    Teardown["matchMaker.gracefullyShutdown()\n(MatchMaker.ts)"]
    Define["matchMaker.defineRoomType()\nor server.define()"]
    WS["WebSocketClient mock\n(@colyseus/testing)"]
    DC["createDummyClient()\ncreateEmptyClient()"]
    Room["Room instance\n(Room.ts)"]

    Test -->|"beforeEach"| Setup
    Test -->|"afterEach"| Teardown
    Test -->|"register rooms"| Define
    Define --> Room
    Test -->|"simulate clients"| WS
    Test -->|"low-level"| DC
    WS -->|"joins room"| Room
    DC -->|"injected directly"| Room
```

Sources: [packages/testing/package.json:1-61](), [packages/core/src/MatchMaker.ts:84-125]()

### Test Setup Pattern

Every test suite follows this structure:

1. **`matchMaker.setup()`** — Called in `beforeEach` / `before`. Initializes the in-process matchmaker with `LocalPresence` and `LocalDriver` (no external dependencies required).
2. **Room registration** — Room types are registered with `matchMaker.defineRoomType()` or the full `Server` + `server.define()` pair.
3. **`WebSocketClient`** — The primary mock client. Wraps the real client SDK join flow, exercising seat reservation, handshake, and message delivery against the in-process room.
4. **`createDummyClient()` / `createEmptyClient()`** — Lower-level helpers that inject a client directly into a room, bypassing the matchmaker. Useful for testing edge cases in lifecycle hooks.
5. **`timeout(ms)`** — Utility to produce a `Promise` that resolves after a delay, used to advance time within async tests.
6. **`matchMaker.gracefullyShutdown()`** — Called in `afterEach` / `after`. Disposes all rooms and resets matchmaker state.

### Testing Room Lifecycle Hooks

Because the `WebSocketClient` mock drives the same code paths as a real client, all lifecycle hooks (`onCreate`, `onAuth`, `onJoin`, `onLeave`, `onDispose`) execute in the normal order during tests. Verifying state mutations, message handling, and broadcast behavior requires no special mocking.

For complete API documentation, see [Testing Framework](#9.2).

---

## Load Testing (`@colyseus/loadtest`)

`@colyseus/loadtest` is a CLI tool for simulating large numbers of concurrent WebSocket clients against a running Colyseus server.

**Package:** `packages/loadtest/`  
**Key runtime dependencies:** `@colyseus/sdk`, `blessed`, `minimist`, `ws`

### CLI Entry Point and Bot Script Format

The package exports a single `cli()` function as its public API. Bot scripts are plain TypeScript/JavaScript modules that export a `MainCallback` function:

```
cli(options: Options, mainCallback: MainCallback): void
```

The `MainCallback` receives a connected `Room` instance (from `@colyseus/sdk`) and the current client index. The function is called once per simulated client as connections are established.

### Terminal UI Layout

`@colyseus/loadtest` uses the `blessed` library to render a real-time dashboard in the terminal:

```mermaid
block-beta
    columns 1
    A["Clients Panel\n(connected / target count)"]
    B["Processing Panel\n(messages/sec sent and received)"]
    C["Networking Panel\n(bytes/sec in and out)"]
    D["Log Panel\n(errors and lifecycle events)"]
```

Sources: [pnpm-lock.yaml:419-437]()

### Connection Lifecycle

The load test runner connects clients sequentially (or in configurable batches). Each connection goes through the standard SDK matchmaking flow: `joinOrCreate` → seat reservation → WebSocket handshake → `onJoin`. The `MainCallback` is invoked after `onJoin` completes, giving the bot script access to the live `Room` object for sending messages and handling state changes.

For complete API documentation, see [Load Testing](#9.3).

---

## Debugging Tools

### `@colyseus/playground`

`@colyseus/playground` is a web UI that mounts as Express middleware and provides a browser-based interface for inspecting and interacting with a running Colyseus server.

**Package:** `packages/playground/`  
**Dependencies:** `@colyseus/core`, `@colyseus/auth`, `@colyseus/better-call`, `express`

**UI Sections**

| Section | Purpose |
|---------|---------|
| `RealtimeRooms` | Live list of active room instances; reflects `matchMaker.driver.query()` results |
| `APIEndpoints` | Lists registered HTTP routes from the server's Express app |
| `InspectConnection` | Opens a test WebSocket connection to a selected room; shows sent/received messages |
| `StateView` | Renders the current room state as a live JSON tree |

The playground is intended solely for local development. It exposes internal server state without authentication and should not be enabled in production.

### `@colyseus/sdk` Debug Overlay

The `@colyseus/sdk` client includes a browser-side debug overlay that can be enabled during development. It provides:

| Panel | Contents |
|-------|----------|
| Latency Simulation | Artificially delays messages to test behavior under high-latency conditions |
| State Inspector | Renders the live `room.state` schema tree in the browser |
| Send Message Panel | UI for constructing and sending arbitrary messages to the server |
| Preferences Storage | Persists overlay configuration across page reloads |

**Relationship Between Playground and SDK Debug Overlay**

```mermaid
flowchart LR
    Browser["Browser"]
    SDK["@colyseus/sdk\n(packages/sdk)"]
    PG["@colyseus/playground\n(packages/playground)"]
    Server["Colyseus Server\n(@colyseus/core)"]
    Express["Express app"]

    Browser -->|"WebSocket"| SDK
    SDK -->|"connects to"| Server
    Browser -->|"HTTP"| PG
    PG -->|"mounts on"| Express
    Express -->|"part of"| Server
    SDK -->|"debug overlay rendered in"| Browser
```

Sources: [pnpm-lock.yaml:517-625](), [packages/testing/package.json:46-55]()

For complete documentation of both tools, see [Debugging Tools](#9.4).

---

## Summary: Which Tool for Which Task

| Task | Tool | Package |
|------|------|---------|
| Rapid server restart without re-joining rooms | `devMode` | `@colyseus/core` (built-in) |
| Unit / integration tests for room logic | `@colyseus/testing` | `packages/testing` |
| Performance and concurrency testing | `@colyseus/loadtest` | `packages/loadtest` |
| Manual inspection of running server state | `@colyseus/playground` | `packages/playground` |
| Client-side real-time state visualization | SDK debug overlay | `packages/sdk` |
| Server metrics and room counts (production) | `@colyseus/monitor` | `packages/monitor` |

---

