<!-- source: DeepWiki mcp.deepwiki.com · repo ChiChou/grapefruit · page 4 Backend Server · fetched 2026-11-16 -->

# Backend Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [drizzle.config.ts](drizzle.config.ts)
- [gui/src/lib/rpc.ts](gui/src/lib/rpc.ts)
- [src/app.ts](src/app.ts)
- [src/index.ts](src/index.ts)
- [src/lib/cli.ts](src/lib/cli.ts)
- [src/lib/reset.ts](src/lib/reset.ts)
- [src/lib/serializer.ts](src/lib/serializer.ts)
- [src/tests/ws.test.ts](src/tests/ws.test.ts)
- [src/ws.ts](src/ws.ts)

</details>



This page describes the backend server subsystem: its entry point, HTTP middleware stack, routing structure, WebSocket layer, and how it connects to the storage and session subsystems. For details on individual REST endpoints see [HTTP API](#4.1). For the Socket.IO event model and RPC protocol see [WebSocket & RPC Layer](#4.2). For the database and log stores see [Data Storage](#4.3).

---

## Purpose

The backend server is the central coordinator of Grapefruit. It:

- Serves the React SPA (the compiled GUI) as static files.
- Exposes a REST API for device management, file transfer, and log history.
- Hosts a Socket.IO server that relays real-time events between Frida agents and the GUI.
- Persists captured data (hooks, network traffic, crypto calls, etc.) to a local SQLite database via Drizzle ORM.

It is implemented in TypeScript and runs under Bun (or Node.js). The two primary source files are `src/index.ts` (startup) and `src/app.ts` (Hono application factory).

---

## Entry Point and Startup

`src/index.ts` is the server entry point. Its startup sequence is:

1. Validate the `--frida` CLI flag (must be `16` or `17`); exit with an error if invalid.
2. When running as a Bun SEA binary (`env.bunSEA`) or in non-development mode, register `serveStatic` handlers on the Hono app so the compiled GUI is served from `gui/dist`.
3. Call `serve()` from `@hono/node-server`, passing the Hono `app.fetch` handler, the configured `port` and `hostname`.
4. Inside the `serve()` callback, call `attach(server)` from `src/ws.ts` to bind the Socket.IO server to the same HTTP server instance.
5. Register process signal handlers (`SIGINT`, `SIGTERM`, `SIGBEAK`) that call `server.close()` and exit.

**Startup sequence diagram**

```mermaid
sequenceDiagram
    participant CLI as "CLI / process"
    participant index as "src/index.ts"
    participant app as "src/app.ts"
    participant ws as "src/ws.ts"
    participant env as "src/lib/env.ts"

    CLI->>index: "launch"
    index->>env: "read frida, port, host, bunSEA, dev"
    index->>app: "import app (Hono instance)"
    index->>app: "conditionally register serveStatic"
    index->>index: "serve(app.fetch, port, hostname)"
    index->>ws: "attach(server)"
    ws->>ws: "new Server(server) → /devices + /session"
```

Sources: [src/index.ts:1-62](), [src/ws.ts:1-39]()

---

## HTTP Layer

The Hono application is constructed in `src/app.ts`. A root `app` instance wraps a nested `api` router mounted at `/api`.

**Hono middleware and routing structure**

```mermaid
graph TD
    appInstance["app\n(Hono root)"]
    loggerMW["logger()\nmiddleware"]
    prettyMW["prettyJSON()\non /api/*"]
    apiRouter["api\n(Hono sub-router → /api)"]

    versionRoute["GET /api/version\n→ frida + igf versions"]
    dtsRoute["GET /api/d.ts/pack\n→ agent type definitions JSON"]

    deviceRoutes["src/routes/devices.ts\n/devices, /device/:udid/*"]
    transferRoutes["src/routes/transfer.ts\n/download, /upload, /dump"]
    dataRoutes["src/routes/data.ts\n/hooks, /history/*, /logs/*"]
    llmRoutes["src/routes/llm.ts\n/llm/*"]

    staticAssets["serveStatic\n/assets/*, /*\n(GUI SPA)"]

    appInstance --> loggerMW
    appInstance --> prettyMW
    appInstance --> apiRouter
    appInstance --> staticAssets
    apiRouter --> versionRoute
    apiRouter --> dtsRoute
    apiRouter --> deviceRoutes
    apiRouter --> transferRoutes
    apiRouter --> dataRoutes
    apiRouter --> llmRoutes
```

Sources: [src/app.ts:1-53](), [src/index.ts:19-29]()

### Middleware

| Middleware | Scope | Purpose |
|---|---|---|
| `logger()` | All routes | Logs each HTTP request/response to stdout |
| `prettyJSON()` | `/api/*` | Pretty-prints JSON responses when `?pretty` is in the query |
| `serveStatic` | `/assets/*`, `/*` | Serves compiled GUI from `gui/dist` (production / SEA mode) |

### Built-in API Routes

Two small routes are defined directly in `src/app.ts` rather than in route files:

- `GET /api/version` — Returns the Frida runtime version (resolved via `getVersion()`) and the `igf` package version from `package.json`.
- `GET /api/d.ts/pack` — Reads the bundled TypeScript type definitions for the agent (`frida16.json` or `frida17.json`) from the assets archive and returns them as JSON. Used by the Monaco editor in the GUI for autocompletion.

Sources: [src/app.ts:23-49]()

---

## Socket.IO Layer

The Socket.IO server is attached to the same underlying HTTP server in `src/ws.ts`. It exposes two named namespaces.

**Socket.IO namespaces**

```mermaid
graph LR
    ioServer["Server\n(socket.io)"]
    devicesNS["/devices namespace"]
    sessionNS["/session namespace"]
    deviceMgr["manager\n(frida DeviceManager)\nsrc/session.ts"]
    sessionMgr["connect(socket, params)\nsrc/session.ts"]

    ioServer --> devicesNS
    ioServer --> sessionNS
    devicesNS -->|"emit change"| deviceMgr
    sessionNS -->|"on connection"| sessionMgr
```

### `/devices` Namespace

- Stateless namespace; no per-socket logic.
- Listens to `manager.changed` (a Frida signal from `src/session.ts`).
- On any device change, broadcasts `emit("change")` to all connected clients.
- Clients use this to refresh the device and app list in the GUI.

### `/session` Namespace

- Handles one socket per analysis session (one Frida agent attachment).
- On `connection`, calls `parse(socket.handshake.query)` to extract connection parameters (device ID, bundle/PID).
- If parameters are valid, calls `connect(socket, params)` which manages the Frida agent lifecycle.
- If parameters are missing or invalid, emits `"invalid"` and disconnects the socket after 100 ms.

Sources: [src/ws.ts:1-39]()

---

## Session Lifecycle

Session creation and teardown are managed by `src/session.ts`. The `connect` function:

1. Resolves the Frida device by UDID.
2. Spawns or attaches to the target process.
3. Loads the appropriate agent script (`fruity.js` or `droid.js`).
4. Wires agent messages to Socket.IO events emitted on the session socket.
5. Forwards `rpc` and `eval` events from the client to the agent.
6. Cleans up when the socket disconnects.

The `parse` function validates that the handshake query contains either a `bundle` (spawn mode) or `pid` (attach mode) and a `device` UDID.

For full RPC event type definitions, see [WebSocket & RPC Layer](#4.2).

---

## Data Serialization

`src/lib/serializer.ts` provides three serialization helpers used by device routes to convert Frida internal types to plain JSON-safe objects:

| Function | Input Type | Output Shape |
|---|---|---|
| `device(dev)` | `frida.Device` | `{ id, name, type, removable }` |
| `app(app)` | `frida.Application` | `{ name, identifier, pid }` |
| `process(proc)` | `frida.Process` | `{ name, pid, path, user, ppid, started }` |

`removable` is `true` only for remote devices that are not the `"Local Socket"` device.

Sources: [src/lib/serializer.ts:1-64]()

---

## CLI and Environment

The server reads configuration from command-line arguments (parsed via `src/lib/cli.ts`) and environment variables (resolved in `src/lib/env.ts`).

| Option | Type | Description |
|---|---|---|
| `--frida` | string | Frida major version to use: `16` or `17` |
| `--host` | string | Bind hostname |
| `--port` | string | Bind port |
| `--help` / `-h` | boolean | Print help and exit |
| `--dry-run` | boolean | Used with the reset command; no files deleted |

Sources: [src/lib/cli.ts:1-14]()

### Data Reset

`src/lib/reset.ts` exports the `reset(dryRun: boolean)` function. It uses `env-paths` to locate the application's data, cache, config, and log directories under the `ist.codecolor.grapefruit` namespace, then removes them. Invoked via the CLI when the user wants to uninstall or clear all stored data.

Sources: [src/lib/reset.ts:1-43]()

---

## Subsystem Map

The following diagram shows how the four major subsystems of the backend relate to each other in terms of code files.

```mermaid
graph TD
    subgraph Entry ["Entry"]
        indexts["src/index.ts\nserve + attach"]
    end

    subgraph HTTP ["HTTP (Hono)"]
        appts["src/app.ts\napp + api router"]
        devR["src/routes/devices.ts"]
        xferR["src/routes/transfer.ts"]
        dataR["src/routes/data.ts"]
        llmR["src/routes/llm.ts"]
    end

    subgraph WS ["WebSocket (Socket.IO)"]
        wsts["src/ws.ts\nattach(server)"]
        sessionts["src/session.ts\nparse + connect"]
    end

    subgraph Storage ["Storage (Drizzle + SQLite)"]
        schema["src/lib/schema.ts\ntable definitions"]
        base["src/lib/store/base.ts\nBaseLogStore"]
        stores["HookStore\nCryptoStore\nNSURLStore\nXPCStore\nFlutterStore\nJNIStore\nPrivacyStore\nTapStore"]
    end

    indexts --> appts
    indexts --> wsts
    appts --> devR
    appts --> xferR
    appts --> dataR
    appts --> llmR
    wsts --> sessionts
    dataR --> stores
    base --> stores
    schema --> base
```

Sources: [src/index.ts:1-62](), [src/app.ts:1-53](), [src/ws.ts:1-39](), [drizzle.config.ts:1-7]()

---

