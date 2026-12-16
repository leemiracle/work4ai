<!-- source: DeepWiki mcp.deepwiki.com · repo colyseus/colyseus · page 10 Client SDK · fetched 2026-11-12 -->

# Client SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/test/sdk/HTTP.test.ts
- packages/sdk/CHANGELOG.md
- packages/sdk/package.json
- packages/sdk/rollup.config.mjs
- packages/sdk/src/Client.ts
- packages/sdk/src/HTTP.ts
- packages/sdk/src/core/utils.ts
- packages/sdk/src/debug.ts
- packages/sdk/src/errors/Errors.ts
- packages/sdk/src/index.ts
- packages/sdk/test/client.test.ts
- packages/sdk/test/http.test.ts
- packages/sdk/test/util.ts

</details>



This page covers the `@colyseus/sdk` package: its purpose, supported environments, distribution targets, package structure, and the top-level exports of the `ColyseusSDK` class. Detailed treatment of individual subsystems is in the child pages:

- **Room connection and matchmaking methods** → see [ColyseusSDK and Room Connection](#10.1)
- **HTTP client** → see [HTTP Client](#10.2)
- **Automatic reconnection** → see [Client Reconnection](#10.3)

For the server-side counterparts (Room lifecycle, MatchMaker, state sync) see [Room System](#3) and [MatchMaker System](#4).

---

## Purpose

`@colyseus/sdk` is the official JavaScript/TypeScript client library for Colyseus servers. It is responsible for:

- Initiating and completing the matchmaking HTTP handshake with the server.
- Opening and maintaining the WebSocket (or WebTransport) connection to a specific room process.
- Decoding and applying server-side state patches on the client using `@colyseus/schema`.
- Providing a typed `HTTP` client for calling server-defined REST endpoints.
- Exposing an `Auth` module for authentication flows.

The package ships multiple build artifacts targeting different JavaScript environments and is the only official client for connecting to a Colyseus server from JavaScript/TypeScript applications.

Sources: [packages/sdk/package.json:1-112]()

---

## Supported Environments

| Environment | Build artifact | Notes |
|---|---|---|
| Browser (modern bundlers) | `build/index.mjs` / `build/index.cjs` | ESM and CJS with external deps |
| Browser (standalone embed) | `dist/colyseus.js` | UMD with all deps bundled; uses `fetch` |
| Cocos Creator | `dist/colyseus-cocos-creator.js` | UMD, uses `XMLHttpRequest` instead of `fetch` |
| Construct 3 | `dist/colyseus.js` | Same as browser embed |
| Decentraland | `dist/colyseus.js` (via `decentralandLibrary`) | Referenced by `decentralandLibrary.main` field |
| Node.js (≥ 12) | `build/index.mjs` / `build/index.cjs` | Uses the `ws` package for WebSocket |
| Discord Embedded SDK | Any of the above | Auto-detected; activates `discordURLBuilder` |

The difference between the Cocos Creator bundle and the standard browser bundle is the HTTP transport layer: the browser bundle uses the native `fetch` API, while the Cocos Creator bundle uses `XMLHttpRequest` for compatibility with the Cocos runtime. This is configured at build time via Rollup's `alias` plugin in [packages/sdk/rollup.config.mjs:80-114]().

Sources: [packages/sdk/package.json:28-51](), [packages/sdk/rollup.config.mjs:45-114]()

---

## Package Structure

**Distribution layout:**

```
packages/sdk/
├── src/
│   ├── index.ts           # Public exports
│   ├── Client.ts          # ColyseusSDK class
│   ├── Room.ts            # Client-side Room class
│   ├── HTTP.ts            # HTTP client
│   ├── Auth.ts            # Auth module
│   ├── Connection.ts      # Low-level connection wrapper
│   ├── debug.ts           # In-browser debug overlay
│   ├── errors/
│   │   └── Errors.ts      # ServerError, AbortError, MatchMakeError
│   ├── serializer/
│   │   ├── SchemaSerializer.ts
│   │   └── NoneSerializer.ts
│   └── 3rd_party/
│       └── discord.ts     # Discord Embedded SDK URL builder
├── build/                 # ESM + CJS output (tree-shakeable)
└── dist/                  # Bundled UMD outputs
```

Sources: [packages/sdk/src/index.ts:1-20](), [packages/sdk/rollup.config.mjs:1-152]()

---

## Key Exports

The public API surface is defined in [packages/sdk/src/index.ts:1-20]():

| Export | Type | Source file |
|---|---|---|
| `ColyseusSDK` | class | `Client.ts` |
| `Client` | alias for `ColyseusSDK` | `Client.ts` |
| `Room` | class | `Room.ts` |
| `RoomAvailable` | type | `Room.ts` |
| `Auth` | class | `Auth.ts` |
| `ServerError` | class | `errors/Errors.ts` |
| `AbortError` | class | `errors/Errors.ts` |
| `MatchMakeError` | class | `errors/Errors.ts` |
| `CloseCode` | enum | `@colyseus/shared-types` (re-exported) |
| `ErrorCode` | enum | `@colyseus/shared-types` (re-exported) |
| `Protocol` | enum | `@colyseus/shared-types` (re-exported) |
| `SchemaSerializer` | class | `serializer/SchemaSerializer.ts` |
| `getStateCallbacks` | function | `serializer/SchemaSerializer.ts` |
| `registerSerializer` | function | `serializer/Serializer.ts` |
| `InferRoomConstructor` | type | `core/utils.ts` |
| `Callbacks` | class | `@colyseus/schema` (re-exported) |

Serializers are registered at module load time:

```ts
registerSerializer('schema', SchemaSerializer);
registerSerializer('none', NoneSerializer);
```

[packages/sdk/src/index.ts:19-20]()

Sources: [packages/sdk/src/index.ts:1-20]()

---

## Runtime Dependencies

| Package | Role |
|---|---|
| `@colyseus/shared-types` | `Protocol`, `CloseCode`, `ErrorCode` enums; shared interface types |
| `@colyseus/better-call` | Type utilities for typed HTTP route inference |
| `@colyseus/msgpackr` | MessagePack encoding/decoding for binary state patches |
| `@colyseus/schema` | State schema decoding on the client |
| `ws` | WebSocket implementation for Node.js (browsers use native WebSocket) |
| `tslib` | TypeScript runtime helpers |

`@colyseus/core` is listed as an optional peer dependency; it is only needed if you use the SDK within a server-side test environment (e.g., `@colyseus/testing`).

Sources: [packages/sdk/package.json:67-111]()

---

## The `ColyseusSDK` Class

`ColyseusSDK` (exported also as `Client`) is the main entry point. It is defined in [packages/sdk/src/Client.ts:42-452]().

**Architecture: How `ColyseusSDK` relates to other SDK components**

```mermaid
classDiagram
    class ColyseusSDK {
        +http: HTTP
        +auth: Auth
        +settings: EndpointSettings
        +joinOrCreate(roomName, options, rootSchema)
        +join(roomName, options, rootSchema)
        +create(roomName, options, rootSchema)
        +joinById(roomId, options, rootSchema)
        +reconnect(reconnectionToken, rootSchema)
        +consumeSeatReservation(response, rootSchema)
        +getLatency(options)
        +selectByLatency(endpoints, options, latencyOptions)
    }
    class HTTP {
        +authToken: string
        +get(path, options)
        +post(path, options)
        +put(path, options)
        +patch(path, options)
        +delete(path, options)
    }
    class Auth {
        +login()
        +logout()
        +onChange()
    }
    class Room {
        +roomId: string
        +sessionId: string
        +state: T
        +reconnectionToken: string
        +onJoin
        +onLeave
        +onError
        +onStateChange
        +send(type, message)
        +leave(consented)
    }
    class Connection {
        +connect(endpoint)
        +send(data)
        +close()
    }
    ColyseusSDK --> HTTP : "owns"
    ColyseusSDK --> Auth : "owns"
    ColyseusSDK --> Room : "creates via consumeSeatReservation"
    Room --> Connection : "owns"
```

Sources: [packages/sdk/src/Client.ts:42-127]()

---

## Constructor and Endpoint Configuration

`ColyseusSDK` accepts either a URL string or an `EndpointSettings` object.

**`EndpointSettings` interface** ([packages/sdk/src/Client.ts:20-27]()):

| Field | Type | Description |
|---|---|---|
| `hostname` | `string` | Server hostname |
| `secure` | `boolean` | Whether to use `wss://` / `https://` |
| `port` | `number` (optional) | Defaults to 80 or 443 based on `secure` |
| `pathname` | `string` (optional) | URL path prefix |
| `searchParams` | `string` (optional) | Query string appended to all requests |
| `protocol` | `"ws" \| "h3"` (optional) | Connection protocol |

**`ClientOptions` interface** ([packages/sdk/src/Client.ts:29-33]()):

| Field | Type | Description |
|---|---|---|
| `headers` | `object` (optional) | Extra HTTP headers for all requests |
| `urlBuilder` | `(url: URL) => string` (optional) | Custom URL transformation (e.g. Discord proxy) |
| `protocol` | `"ws" \| "h3"` (optional) | Override WebSocket protocol |

When a URL string is provided, the constructor parses it into `EndpointSettings`. When the hostname is `discordsays.com`, the Discord URL builder is applied automatically.

Sources: [packages/sdk/src/Client.ts:62-127]()

---

## Matchmaking Flow

All matchmaking methods (`joinOrCreate`, `join`, `create`, `joinById`, `reconnect`) follow the same internal flow:

**Matchmaking request flow**

```mermaid
sequenceDiagram
    participant "App Code" as app
    participant "ColyseusSDK" as sdk
    participant "HTTP" as http
    participant "Colyseus Server /matchmake/*" as server
    participant "Room (WebSocket)" as room

    app->>sdk: "joinOrCreate(roomName, options)"
    sdk->>http: "POST /matchmake/joinOrCreate/:roomName"
    http->>server: "HTTP request"
    server-->>http: "ISeatReservation { roomId, sessionId, processId, ... }"
    http-->>sdk: "ISeatReservation"
    sdk->>room: "consumeSeatReservation(reservation)"
    room->>server: "WebSocket connect ws://.../processId/roomId?sessionId=..."
    server-->>room: "onJoin acknowledged"
    room-->>sdk: "Room instance resolved"
    sdk-->>app: "Promise<Room>"
```

The `consumeSeatReservation` method is also public, allowing server-side seat reservations to be consumed directly without a client-initiated matchmaking request.

Sources: [packages/sdk/src/Client.ts:177-386]()

---

## Type Inference with Server Types

`ColyseusSDK` accepts a `ServerType` generic parameter derived from `defineServer()`. When provided, the TypeScript compiler infers room state types and valid message types directly from the server definition, without manual type annotations.

**Type inference chain**

```mermaid
flowchart LR
    A["defineServer({rooms, routes})"] --> B["ServerType extends SDKTypes"]
    B --> C["ColyseusSDK&lt;ServerType&gt;"]
    C --> D["joinOrCreate(\"chat\")"]
    D --> E["Room&lt;MyRoom, MyState&gt;"]
    E --> F["room.state.myField (typed)"]
    E --> G["room.send(\"chat\", { text }) (typed)"]
```

This is implemented through overloaded method signatures in [packages/sdk/src/Client.ts:158-248]() and the `SDKTypes`, `InferState`, and `ServerRoomLike` types from `@colyseus/shared-types`.

Sources: [packages/sdk/src/Client.ts:42-248](), [packages/sdk/test/client.test.ts:136-285]()

---

## Error Classes

Three error types are exported from `@colyseus/sdk`:

**Defined in [packages/sdk/src/errors/Errors.ts:1-40]()**

| Class | When thrown | Key properties |
|---|---|---|
| `MatchMakeError` | Matchmaking HTTP call returns an error | `code: number`, `message: string` |
| `ServerError` | Any non-2xx HTTP response from `HTTP` client | `code`, `message`, `status`, `headers`, `response`, `data` |
| `AbortError` | `fetch()` is aborted via `AbortController` | `name: "AbortError"` |

`MatchMakeError` wraps `ServerError`: the `createMatchMakeRequest` method catches `ServerError` from the HTTP layer and re-throws it as `MatchMakeError` [packages/sdk/src/Client.ts:381-386]().

Sources: [packages/sdk/src/errors/Errors.ts:1-40](), [packages/sdk/src/Client.ts:354-387]()

---

## Static `selectByLatency`

`ColyseusSDK.selectByLatency` pings multiple endpoints in parallel and returns the `ColyseusSDK` instance connected to the lowest-latency server.

It creates one `ColyseusSDK` per endpoint, calls `getLatency()` on each (which opens a WebSocket, sends a `Protocol.PING` byte, and measures round-trip time), then returns the client whose average latency was lowest.

```mermaid
flowchart TD
    A["selectByLatency(endpoints[])"] --> B["Create ColyseusSDK per endpoint"]
    B --> C["Promise.allSettled(getLatency each)"]
    C --> D["Filter fulfilled results"]
    D --> E["Sort by latency ascending"]
    E --> F["Return ColyseusSDK at index[0]"]
```

The `getLatency` method uses the `Connection` class directly (bypassing matchmaking) and sends a single `Protocol.PING` byte, measured end-to-end [packages/sdk/src/Client.ts:317-352]().

Sources: [packages/sdk/src/Client.ts:136-156](), [packages/sdk/src/Client.ts:317-352]()

---

## Debug Overlay (`debug.ts`)

The package ships a separate build artifact `dist/debug.js` that patches the global `Colyseus` object in browser environments. It provides an in-page floating panel with:

- Latency simulation slider (0–350ms by default, persisted to `localStorage`)
- State inspector (tree view of current room state)
- Message inspector (send and receive log)
- Connection status indicator
- Preferences panel (position, hidden state)

The debug build is compiled as an IIFE and is designed to be loaded via CDN (e.g., `unpkg.com/@colyseus/sdk/dist/debug.js`). Preferences are stored under the `localStorage` key `colyseus-debug-preferences`.

See also the related server-side playground tool documented in [Development and Testing](#9).

Sources: [packages/sdk/src/debug.ts:26-93](), [packages/sdk/rollup.config.mjs:119-134]()

---

