<!-- source: DeepWiki mcp.deepwiki.com · repo colyseus/colyseus · page 2 Server Architecture · fetched 2026-11-12 -->

# Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- package.json
- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Room.ts
- packages/core/src/Server.ts
- packages/core/src/Transport.ts
- packages/core/src/index.ts
- packages/core/src/matchmaker/controller.ts
- packages/core/src/router/index.ts
- packages/core/src/utils/Utils.ts
- packages/example/src/defineServer.ts

</details>



This page describes how all server-side components in Colyseus are composed and initialized. It covers the `Server` class as the top-level orchestrator, how `Transport`, `MatchMaker`, `Presence`, and `Driver` are wired together, and the full startup sequence from instantiation to accepting connections.

- For detail on `ServerOptions` and configuration, see [Server Initialization and Configuration](#2.1).
- For detail on the `Transport` abstraction and its implementations, see [Transport Layer](#2.2).
- For the `MatchMaker` subsystem, see [MatchMaker System](#4).
- For `Presence` and `Driver` implementations, see [Distributed Architecture](#6).

---

## Component Overview

Colyseus's server side is composed of five core abstractions that collaborate to accept WebSocket connections, route clients to rooms, and synchronize state.

| Abstraction | Primary Class / Module | Default Implementation | Provided By |
|---|---|---|---|
| Server | `Server` | — | `@colyseus/core` |
| Transport | `Transport` (abstract) | `WebSocketTransport` | `@colyseus/ws-transport` |
| MatchMaker | `matchMaker` (module) | — | `@colyseus/core` |
| Presence | `Presence` (interface) | `LocalPresence` | `@colyseus/core` |
| Driver | `MatchMakerDriver` (interface) | `LocalDriver` | `@colyseus/core` |

**Component Composition Diagram**

```mermaid
graph TD
  S["Server\n(Server.ts)"]
  T["Transport\n(Transport.ts, abstract)"]
  MM["matchMaker module\n(MatchMaker.ts)"]
  P["Presence\n(presence/Presence.ts)"]
  D["MatchMakerDriver\n(matchmaker/driver.ts)"]
  R["Router\n(router/index.ts)"]
  RH["RegisteredHandler\n(matchmaker/RegisteredHandler.ts)"]
  Room["Room instances\n(Room.ts)"]

  S -->|"owns"| T
  S -->|"calls setup()"| MM
  MM -->|"uses"| P
  MM -->|"uses"| D
  MM -->|"manages"| RH
  MM -->|"creates/tracks"| Room
  S -->|"binds"| R
  R -->|"bound to"| T
```

Sources: [packages/core/src/Server.ts:80-130](), [packages/core/src/MatchMaker.ts:39-53](), [packages/core/src/Transport.ts:19-41]()

---

## The `Server` Class

`Server` ([packages/core/src/Server.ts:80-365]()) is the entry point for all server-side configuration. It acts as a composition root that wires together the transport, matchmaker, presence, driver, and router.

### Key Properties

| Property | Type | Description |
|---|---|---|
| `transport` | `Transport` | Active transport layer |
| `router` | `Router` | HTTP/API route definitions |
| `options` | `ServerOptions` | Original constructor options |
| `presence` | `Presence` | Presence backend (protected) |
| `driver` | `MatchMakerDriver` | Room cache driver (protected) |

### `ServerOptions` Fields

| Option | Type | Default | Purpose |
|---|---|---|---|
| `transport` | `Transport` | `WebSocketTransport` | Override the transport layer |
| `presence` | `Presence` | `LocalPresence` | Override presence backend |
| `driver` | `MatchMakerDriver` | `LocalDriver` | Override room cache driver |
| `publicAddress` | `string` | — | Public URL reported in seat reservations |
| `gracefullyShutdown` | `boolean` | `true` | Register SIGINT/SIGTERM handlers |
| `devMode` | `boolean` | `false` | Enable hot-reload and room caching |
| `greet` | `boolean` | `true` | Print greeting banner on startup |
| `express` | `(app) => void` | — | Configure Express routes |
| `beforeListen` | `() => Promise<void>` | — | Pre-listen async hook |
| `selectProcessIdToCreateRoom` | `SelectProcessIdCallback` | load-balanced | Override process selection |
| `logger` | `any` | — | Custom logger |

Sources: [packages/core/src/Server.ts:22-69]()

### `defineServer()` Helper

`defineServer()` ([packages/core/src/Server.ts:375-392]()) is a declarative alternative to `new Server()` that accepts `rooms` and `routes` in a single options object:

```
defineServer({ presence, driver, rooms, routes, express, ... })
```

It creates a `Server` instance, assigns `routes` to `server.router`, and registers each room via `matchMaker.addRoomType()`. The example in [packages/example/src/defineServer.ts:16-48]() shows the pattern.

Sources: [packages/core/src/Server.ts:367-392](), [packages/example/src/defineServer.ts:1-51]()

---

## Startup Sequence

**Server Startup Flow**

```mermaid
sequenceDiagram
  participant App as "Application Code"
  participant S as "Server"
  participant MM as "matchMaker"
  participant T as "Transport"
  participant R as "Router / bindRouterToTransport"

  App->>S: "new Server(options) or defineServer(options)"
  S->>S: "setDevMode()"
  S->>S: "init presence (LocalPresence or custom)"
  S->>S: "init driver (LocalDriver or custom)"
  S->>S: "attach(options)"
  S->>T: "getDefaultTransport() or use options.transport"
  T-->>S: "Transport instance"
  S->>T: "getExpressApp() [if options.express provided]"
  S->>MM: "setup(presence, driver, publicAddress, selectProcessIdToCreateRoom)"
  MM->>MM: "generateId() → processId"
  MM->>MM: "driver.boot() [if driver has boot()]"
  MM-->>S: "onReady.resolve()"
  S->>S: "registerGracefulShutdown() [if gracefullyShutdown=true]"

  App->>S: "server.listen(port)"
  S->>S: "await beforeListen() [if provided]"
  S->>MM: "accept()"
  MM->>MM: "subscribeIPC(presence, processChannel)"
  MM->>MM: "healthCheckAllProcesses()"
  MM->>MM: "stats.persist()"
  MM->>MM: "reloadFromCache() [if devMode]"
  MM-->>S: "MatchMakerState.READY"
  S->>S: "greet() [if greet=true]"
  S->>T: "transport.listen(port, hostname, backlog, callback)"
  T-->>S: "(callback invoked)"
  S->>S: "setTransport(this.transport)"
  S->>S: "build/extend router"
  S->>R: "bindRouterToTransport(transport, router, useExpress)"
  R->>R: "add /__healthcheck endpoint"
  R->>R: "add / default route if missing"
  R->>T: "server.prependListener('request', corsHandler+routerHandler)"
```

Sources: [packages/core/src/Server.ts:101-234](), [packages/core/src/MatchMaker.ts:84-173](), [packages/core/src/router/index.ts:26-105]()

---

## `matchMaker` Module Internals

The `matchMaker` module ([packages/core/src/MatchMaker.ts]()) is not a class but a module with module-level state. All state is local to the module scope.

**Module-Level State Variables**

```mermaid
graph LR
  MM["matchMaker module\n(MatchMaker.ts)"]
  MM --> handlers["handlers: Record-string-RegisteredHandler\n(room type registry)"]
  MM --> rooms["rooms: Record-string-Room\n(local room instances)"]
  MM --> presence["presence: Presence"]
  MM --> driver["driver: MatchMakerDriver"]
  MM --> processId["processId: string\n(nanoid, per-process)"]
  MM --> publicAddress["publicAddress: string"]
  MM --> state["state: MatchMakerState\n(INITIALIZING|READY|SHUTTING_DOWN)"]
  MM --> selectFn["selectProcessIdToCreateRoom: SelectProcessIdCallback"]
```

Sources: [packages/core/src/MatchMaker.ts:35-52](), [packages/core/src/MatchMaker.ts:69-79]()

### `setup()` vs `accept()`

`matchMaker.setup()` and `matchMaker.accept()` are called separately because `setup()` must run before any room is defined (so it's called in the `Server` constructor), while `accept()` must run just before the transport starts listening.

| Function | When Called | What It Does |
|---|---|---|
| `setup()` | `Server` constructor | Assigns `presence`, `driver`, `processId`; calls `driver.boot()` |
| `accept()` | `server.listen()` | Subscribes to IPC, runs health checks, loads dev mode cache, sets state to `READY` |

Sources: [packages/core/src/MatchMaker.ts:84-173](), [packages/core/src/Server.ts:116-121](), [packages/core/src/Server.ts:188]()

---

## Transport Integration

The abstract `Transport` class ([packages/core/src/Transport.ts:19-41]()) defines the contract that each transport implementation must fulfill.

**Transport Abstract Interface**

```mermaid
classDiagram
  class Transport {
    +protocol: string
    +server: http.Server
    +listen(port, hostname, backlog, listeningListener) Transport
    +shutdown() void
    +simulateLatency(milliseconds) void
    +getExpressApp()* Promise~Application~
    +bindRouter(router)* void
  }
  class WebSocketTransport {
    <<ws package>>
  }
  class uWebSocketsTransport {
    <<uWebSockets.js>>
  }
  class BunWebSockets {
    <<Bun runtime>>
  }
  class H3Transport {
    <<h3 / WebTransport>>
  }
  Transport <|-- WebSocketTransport
  Transport <|-- uWebSocketsTransport
  Transport <|-- BunWebSockets
  Transport <|-- H3Transport
```

Sources: [packages/core/src/Transport.ts:19-41]()

If no `transport` option is provided, `Server.getDefaultTransport()` ([packages/core/src/Server.ts:348-358]()) dynamically imports `@colyseus/ws-transport` and instantiates `WebSocketTransport`.

---

## Router Binding

`bindRouterToTransport()` ([packages/core/src/router/index.ts:26-105]()) wires HTTP routes to the active transport after the transport starts listening. It:

1. Adds the `/__healthcheck` endpoint unconditionally.
2. Detects whether an Express app is attached to the transport or server.
3. Adds a default `GET /` route that returns the Colyseus version string if no root route exists.
4. If Express is present: removes Express from direct request listener, creates a combined handler that checks the router first and falls back to Express.
5. If Express is absent: uses `toNodeHandler(router.handler)` directly.
6. Prepends a CORS handler via `server.prependListener('request', ...)`.

The CORS headers are sourced from `controller.DEFAULT_CORS_HEADERS` and `controller.getCorsHeaders()` ([packages/core/src/matchmaker/controller.ts:13-44]()).

Sources: [packages/core/src/router/index.ts:26-105](), [packages/core/src/matchmaker/controller.ts:12-65]()

---

## Graceful Shutdown

`server.gracefullyShutdown()` ([packages/core/src/Server.ts:280-307]()) orchestrates a coordinated shutdown across all subsystems:

```mermaid
flowchart TD
  A["SIGINT / SIGTERM / uncaughtException"]
  B["onBeforeShutdownCallback()"]
  C["matchMaker.gracefullyShutdown()"]
  D["stats.excludeProcess(processId)"]
  E["lock all rooms + call onBeforeShutdown()"]
  F["wait for no-active-rooms event"]
  G["removeRoomsByProcessId(processId)"]
  H["presence.unsubscribe(processChannel)"]
  I["disconnectAll(SERVER_SHUTDOWN or MAY_TRY_RECONNECT)"]
  J["transport.shutdown()"]
  K["presence.shutdown()"]
  L["driver.shutdown()"]
  M["onShutdownCallback()"]
  N["process.exit()"]

  A --> B --> C
  C --> D --> E --> F --> G --> H --> I
  I --> J --> K --> L --> M --> N
```

Sources: [packages/core/src/Server.ts:280-307](), [packages/core/src/MatchMaker.ts:703-735](), [packages/core/src/MatchMaker.ts:659-701]()

---

## Room Definition and the `define()` API

`server.define()` ([packages/core/src/Server.ts:243-270]()) is the mechanism for registering room types with the matchmaker. It accepts either `(name, RoomClass, options)` or `(RoomClass, options)` (using the class name automatically).

Internally it delegates to `matchMaker.defineRoomType()` ([packages/core/src/MatchMaker.ts:389-409]()), which creates a `RegisteredHandler` and stores it in the module-level `handlers` map. At runtime, when a client requests a seat via any of the matchmaking endpoints (`joinOrCreate`, `join`, `create`, `joinById`), the matchmaker looks up the correct `RegisteredHandler` by name to instantiate a `Room`.

The `defineRoom()` helper ([packages/core/src/Server.ts:394-399]()) creates a `RegisteredHandler` without registering it, useful for the `defineServer()` pattern where rooms are declared inline.

Sources: [packages/core/src/Server.ts:243-270](), [packages/core/src/MatchMaker.ts:389-409](), [packages/core/src/Server.ts:394-399]()

---

## Latency Simulation

`server.simulateLatency(milliseconds)` ([packages/core/src/Server.ts:313-334]()) is a development utility. It:

- Calls `transport.simulateLatency(halfwayMS)` to add outbound delay.
- Monkey-patches `Room.prototype['_onMessage']` to add inbound delay (the other half of the round trip).
- Calling with `0` disables simulation and restores the original `_onMessage`.

Sources: [packages/core/src/Server.ts:313-334]()

---

## Relationship to Other Subsystems

```mermaid
graph LR
  Server["Server\n(Server.ts)"]
  MM["matchMaker module\n(MatchMaker.ts)"]
  Transport["Transport\n(Transport.ts)"]
  Router["Router + bindRouterToTransport\n(router/index.ts)"]
  RoomLifecycle["Room lifecycle\n(Room.ts)"]
  Presence["Presence\n(presence/)"]
  Driver["MatchMakerDriver\n(matchmaker/)"]
  Auth["@colyseus/auth"]
  Tools["@colyseus/tools\n(listen() helper)"]

  Server -->|"setup()"| MM
  Server -->|"owns"| Transport
  Server -->|"binds routes via"| Router
  MM -->|"creates/disposes"| RoomLifecycle
  MM -->|"pub/sub, IPC"| Presence
  MM -->|"query/persist rooms"| Driver
  Server -.->|"COLYSEUS_CLOUD delegates to"| Tools
  Auth -.->|"uses matchMaker.onReady"| MM
```

- For room lifecycle details see [Room System](#3) and [Room Lifecycle](#3.1).
- For multi-process scaling with Redis see [Distributed Architecture](#6).
- For the `@colyseus/tools` `listen()` entrypoint used in Colyseus Cloud see [Server Initialization with listen()](#8.1).

Sources: [packages/core/src/Server.ts:153-177](), [packages/core/src/MatchMaker.ts:67](), [packages/core/src/index.ts:1-97]()

---

