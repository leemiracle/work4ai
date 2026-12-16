<!-- source: DeepWiki mcp.deepwiki.com · repo colyseus/colyseus · page 13 Utility Functions and Helpers · fetched 2026-11-12 -->

# Utility Functions and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/core/package.json
- packages/core/src/MatchMaker.ts
- packages/core/src/Room.ts
- packages/core/src/utils/Utils.ts
- tsconfig.json
- tslint.json

</details>



This page documents the shared low-level utilities found in `@colyseus/core` that support the broader server infrastructure. These include the `Deferred` promise wrapper, the `generateId` ID generator, graceful shutdown registration, retry logic, the `wrapTryCatch` error boundary helper, and the `ClockTimer` integration exposed on each `Room` instance. For higher-level error handling patterns that build on these, see [Room Exceptions](#12.1) and [Client Error Handling](#12.2). For the `Room` clock in the context of state management, see [State Management](#3.2).

---

## Source Module

All utilities described here (except `ClockTimer`) live in a single file:

[packages/core/src/utils/Utils.ts]()

The `ClockTimer` is provided by the external `@colyseus/timer` package and is accessed through `room.clock` as described in [packages/core/src/Room.ts:177]().

---

## Utility Map

The following diagram maps the utility names as they appear in source to their roles within the system.

**Utility function origins and consumers**

```mermaid
graph TD
  Utils["packages/core/src/utils/Utils.ts"]

  Utils --> Deferred["Deferred<T>"]
  Utils --> generateId["generateId()"]
  Utils --> registerGracefulShutdown["registerGracefulShutdown()"]
  Utils --> retry["retry()"]
  Utils --> wrapTryCatch["wrapTryCatch()"]
  Utils --> merge["merge()"]
  Utils --> spliceOne["spliceOne()"]
  Utils --> dynamicImport["dynamicImport()"]
  Utils --> getBearerToken["getBearerToken()"]

  Deferred --> MatchMaker["MatchMaker.ts\nonReady: Deferred"]
  Deferred --> Room["Room.ts\n_reconnections"]

  generateId --> MatchMaker
  generateId --> Room

  retry --> MatchMaker
  wrapTryCatch --> Room

  registerGracefulShutdown --> Server["Server.ts\ngracefullyShutdown()"]

  nanoid["nanoid@^3.3.11\n(npm)"] --> generateId
  ClockTimer["@colyseus/timer\nClockTimer"] --> RoomClock["room.clock"]
```

Sources: [packages/core/src/utils/Utils.ts](), [packages/core/package.json:53-56](), [packages/core/src/Room.ts:1-17]()

---

## `Deferred<T>`

`Deferred` is a promise wrapper that exposes `resolve` and `reject` as public methods. This allows a promise to be created and fulfilled from outside its constructor — a common pattern in the matchmaker and reconnection logic.

[packages/core/src/utils/Utils.ts:99-128]()

### Interface

| Member | Type | Description |
|---|---|---|
| `promise` | `Promise<T>` | The underlying promise |
| `resolve` | `Function` | Fulfills the promise |
| `reject` | `Function` | Rejects the promise |
| `then(onFulfilled, onRejected)` | `Promise` | Forwards to `this.promise.then()` |
| `catch(func)` | `Promise` | Forwards to `this.promise.catch()` |
| `Deferred.resolve<T>(value?)` | `Deferred<T>` | Static: wraps an already-resolved value |
| `Deferred.reject(reason?)` | `Deferred` | Static: wraps an already-rejected value |

### Key usages

| Location | Variable | Purpose |
|---|---|---|
| `MatchMaker.ts` | `onReady` | Signals when the matchmaker has finished setup |
| `MatchMaker.ts` | `noActiveRooms` | Signals when all rooms have been disposed during shutdown |
| `Room.ts` | `_reconnections` | Tracks pending reconnection attempts per token |

Sources: [packages/core/src/utils/Utils.ts:99-128](), [packages/core/src/MatchMaker.ts:67](), [packages/core/src/MatchMaker.ts:669-677](), [packages/core/src/Room.ts:252-253]()

---

## `generateId()` and nanoid

```
generateId(length?: number): string
```

Wraps [`nanoid`](https://github.com/ai/nanoid) (version `^3.3.11`) to produce URL-safe unique IDs. The default length is **9 characters**.

[packages/core/src/utils/Utils.ts:29-31]()

`generateId` is called in two primary contexts:

| Caller | Purpose |
|---|---|
| `MatchMaker.ts` — `setup()` | Assigns a unique `processId` to each server process |
| `MatchMaker.ts` — `handleCreateRoom()` | Assigns `room.roomId` to each new room |
| `MatchMaker.ts` — `reserveSeatFor()` | Generates a unique `sessionId` per client seat reservation |

The alphabet and collision probability follow nanoid defaults. Length can be increased for applications requiring lower collision probability over large room counts.

Sources: [packages/core/src/utils/Utils.ts:1,29-31](), [packages/core/src/MatchMaker.ts:110,531,741](), [packages/core/package.json:56]()

---

## `registerGracefulShutdown()`

```
registerGracefulShutdown(callback: (err?: Error) => void): void
```

Registers `callback` to be called on process termination. Intercepts three signal types:

| Signal | Source |
|---|---|
| `SIGINT` | Ctrl+C in terminal |
| `SIGTERM` | System/process manager termination |
| `SIGUSR2` | nodemon reload signal |

Also attaches a handler to `process.on('uncaughtException', ...)` that logs the error and then calls `callback(err)`.

[packages/core/src/utils/Utils.ts:37-53]()

**Usage flow:**

```mermaid
sequenceDiagram
  participant Process as "Node.js process"
  participant Utils as "registerGracefulShutdown()"
  participant Server as "Server.ts\ngracefullyShutdown()"
  participant MatchMaker as "MatchMaker.ts\ngracefullyShutdown()"

  Process->>Utils: "SIGTERM / SIGINT / SIGUSR2"
  Utils->>Server: "callback()"
  Server->>MatchMaker: "matchMaker.gracefullyShutdown()"
  MatchMaker->>MatchMaker: "lockAndDisposeAll()"
  MatchMaker->>MatchMaker: "disconnectAll()"
```

Sources: [packages/core/src/utils/Utils.ts:37-53](), [packages/core/src/MatchMaker.ts:703-735]()

---

## `retry()`

```
retry<T>(cb, maxRetries?, errorWhiteList?, retries?): Promise<T>
```

Retries an async callback with exponential backoff. Only retries when the thrown error's constructor appears in `errorWhiteList`.

[packages/core/src/utils/Utils.ts:55-81]()

### Parameters

| Parameter | Default | Description |
|---|---|---|
| `cb` | — | Async function to retry |
| `maxRetries` | `3` | Maximum number of retry attempts |
| `errorWhiteList` | `[]` | Error classes that trigger a retry |
| `retries` | `0` | Internal recursion counter |

### Backoff formula

```
delay = Math.floor(Math.random() * Math.pow(2, retries) * 400) ms
```

### Usage in matchmaking

`retry` is used in `joinOrCreate` and `join` with `SeatReservationError` in the whitelist, allowing the matchmaker to recover from concurrent room-full race conditions without surfacing errors to the client.

[packages/core/src/MatchMaker.ts:179-218]()

---

## `wrapTryCatch()`

```
wrapTryCatch(
  method, onError, exceptionClass, methodName,
  rethrow?, ...additionalErrorArgs
): (...args) => any
```

Returns a new function that wraps `method` in a try/catch. If the method returns a `Promise`, the `.catch()` branch is also handled. Caught errors are wrapped in `exceptionClass` and forwarded to `onError`.

[packages/core/src/utils/Utils.ts:142-165]()

This is the mechanism behind the `onUncaughtException` room hook. When a `Room` subclass defines `onUncaughtException`, lifecycle callbacks are wrapped automatically:

**Methods wrapped when `onUncaughtException` is defined**

| Wrapped site | Exception class used |
|---|---|
| `onMessage` handler | `OnMessageException` |
| `setSimulationInterval` callback | `SimulationIntervalException` |
| `clock.setTimeout` / `clock.setInterval` | `TimedEventException` |
| `onJoin`, `onLeave`, `onCreate`, etc. | Respective exception classes |

[packages/core/src/Room.ts:644-653](), [packages/core/src/Room.ts:995-997]()

---

## `merge()` and `spliceOne()`

### `merge(a, ...objs)`

A shallow, in-place object merge. Copies own-enumerable properties from each object in `objs` onto `a`. Returns `a`.

[packages/core/src/utils/Utils.ts:130-140]()

Used in `handleCreateRoom` to combine client options with registered handler defaults before calling `onCreate`:

[packages/core/src/MatchMaker.ts:559]()

### `spliceOne(arr, index)`

A performance-optimized single-element splice. Shifts elements left manually rather than calling `Array.prototype.splice`, which has overhead for large arrays.

[packages/core/src/utils/Utils.ts:83-97]()

Returns `false` if the index is out of bounds, `true` otherwise.

---

## `dynamicImport()`

```
dynamicImport<T>(moduleName: string): Promise<T>
```

Loads a module in a way that is compatible with both CommonJS and ESM environments. In CJS contexts (`__dirname` is defined, not Bun), uses synchronous `require()`. In ESM contexts, uses async `import()`.

[packages/core/src/utils/Utils.ts:174-197]()

This is used to load optional peer dependencies (e.g., Redis clients, transport packages) at runtime without requiring them to be statically imported.

---

## `getBearerToken()`

```
getBearerToken(authHeader: string): string | undefined
```

Extracts the token from an HTTP `Authorization` header of the form `Bearer <token>`. Returns `undefined` if the header is absent or not a Bearer token.

[packages/core/src/utils/Utils.ts:33-35]()

---

## `ClockTimer` (`room.clock`)

Each `Room` instance has a `clock` property of type `ClockTimer`, provided by the `@colyseus/timer` package.

[packages/core/src/Room.ts:177]()

The clock is started in `room['__init']()`:

[packages/core/src/Room.ts:405]()

### Lifecycle

```mermaid
sequenceDiagram
  participant MatchMaker as "MatchMaker.ts\nhandleCreateRoom()"
  participant Room as "Room instance"
  participant Clock as "room.clock\n(ClockTimer)"

  MatchMaker->>Room: "__init()"
  Room->>Clock: "clock.start()"
  Room->>Room: "setSimulationInterval(cb, delay)"
  loop "Every simulation tick"
    Room->>Clock: "clock.tick()"
    Clock->>Room: "deltaTime available"
  end
  Room->>Room: "onDispose()"
  Room->>Clock: "clock.clear() (implicit)"
```

### `clock` API summary

| Method / Property | Description |
|---|---|
| `clock.start()` | Starts the internal tick tracking |
| `clock.tick()` | Advances elapsed time; called each simulation interval or patch interval |
| `clock.deltaTime` | Milliseconds since the last `tick()` call |
| `clock.elapsedTime` | Total milliseconds since `start()` |
| `clock.setTimeout(fn, delay)` | Like `setTimeout`, but tied to the room lifecycle |
| `clock.setInterval(fn, delay)` | Like `setInterval`, but tied to the room lifecycle |
| `clock.clear()` | Cancels all pending timers |

When `patchRate` is set to `null` or `0` but no simulation interval is running, the patch interval falls back to ticking the clock at 60fps to keep clock-based timers functional:

[packages/core/src/Room.ts:362-370]()

Sources: [packages/core/src/Room.ts:3,177,362-370,405,649-653](), [packages/core/package.json:53]()

---

## TypeScript Utility Types

`Utils.ts` also exports several TypeScript-only utility types used throughout the codebase:

[packages/core/src/utils/Utils.ts:6-23]()

| Type | Definition | Usage |
|---|---|---|
| `Type<T>` | `new (...args: any[]) => T` | Represents a class constructor; used for room class references |
| `MethodName<T>` | String union of all method keys of `T` | Constrains IPC method names to valid room methods |
| `ExtractMethodOrPropertyType<TClass, TKey>` | Awaited return type if method, property type if not | Used in `remoteRoomCall` return type inference |

Example usage in `remoteRoomCall`:

[packages/core/src/MatchMaker.ts:350-356]()

---

## Environment-Derived Constants

Two timeout constants in `Utils.ts` are configurable via environment variables:

[packages/core/src/utils/Utils.ts:26-27]()

| Constant | Environment Variable | Default |
|---|---|---|
| `REMOTE_ROOM_SHORT_TIMEOUT` | `COLYSEUS_PRESENCE_SHORT_TIMEOUT` | `2000` ms |
| `MAX_CONCURRENT_CREATE_ROOM_WAIT_TIME` | `COLYSEUS_MAX_CONCURRENT_CREATE_ROOM_WAIT_TIME` | `0.5` s |

`REMOTE_ROOM_SHORT_TIMEOUT` governs how long `remoteRoomCall` and seat reservation requests wait for a response from another process before timing out. `MAX_CONCURRENT_CREATE_ROOM_WAIT_TIME` controls how long a concurrent `joinOrCreate` request waits for a room being created by a sibling request.

For a full listing of all environment variables used by the system, see [Environment Configuration](#8.5).

---

## TypeScript Configuration Conventions

The repository root defines a base TypeScript configuration:

[tsconfig.json]()

| Compiler option | Value | Effect |
|---|---|---|
| `module` | `NodeNext` | Enables native ESM with Node.js resolution |
| `target` | `ESNext` | Outputs modern JS without downleveling |
| `customConditions` | `["@source"]` | Resolves `@source` package export condition for monorepo source-level imports |

The `@source` condition in `package.json` exports for `@colyseus/core` maps to the raw TypeScript source files:

[packages/core/package.json:10-16]()

This allows other packages in the workspace to depend directly on TypeScript source during development without requiring a build step, while production consumers receive the compiled `build/index.mjs` or `build/index.cjs` output.

Sources: [tsconfig.json](), [packages/core/package.json:7-16]()