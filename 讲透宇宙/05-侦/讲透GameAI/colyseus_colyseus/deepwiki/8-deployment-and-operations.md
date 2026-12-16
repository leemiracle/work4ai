<!-- source: DeepWiki mcp.deepwiki.com · repo colyseus/colyseus · page 8 Deployment and Operations · fetched 2026-11-12 -->

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/tools/package.json
- packages/tools/src/index.ts
- packages/tools/src/loadenv.ts

</details>



This page provides an operational overview of running a Colyseus server in production: how the server starts, how processes are managed, how configuration is loaded, and what tools are available for monitoring. The content here describes the top-level architecture of the `@colyseus/tools` package and how its components work together.

For implementation details of specific subsystems, see:
- [Server Initialization with listen()](#8.1) — the `listen()` function and `ConfigOptions`
- [PM2 and Process Management](#8.2) — zero-downtime reloads, `colyseus-system-boot`, `colyseus-post-deploy`
- [System Configuration and Tuning](#8.3) — `patchRate`, `maxClients`, `autoDispose`, etc.
- [Monitoring and Statistics](#8.4) — the `@colyseus/monitor` package
- [Environment Configuration](#8.5) — `.env` file loading order, `REDIS_URI`, `PORT`, etc.

For distributed architecture (Redis driver and presence setup), see [Distributed Architecture](#6).

---

## Role of `@colyseus/tools`

The `@colyseus/tools` package ([packages/tools/package.json]()) is the recommended entry point for production deployments. It handles:

| Concern | Mechanism |
|---|---|
| Environment variable loading | `loadenv.ts` runs at import time, before any server code |
| Server construction | `listen()` calls `buildServerFromOptions()` and `defineServer()` |
| Transport selection | `getTransport()` auto-detects Bun or uses `WebSocketTransport` |
| Multi-process port offsets | `NODE_APP_INSTANCE` added to base `PORT` |
| Unix socket (Colyseus Cloud) | `COLYSEUS_CLOUD` env triggers socket path instead of TCP port |
| Redis auto-configuration | `getColyseusCloudConfig()` adds `RedisDriver` + `RedisPresence` on multi-CPU hosts |
| Process manager notification | `process.send('ready')` after bind succeeds |

---

## Component Map

The diagram below maps the high-level operational concerns to the code entities that implement them.

**Startup and Configuration Component Map**

```mermaid
graph TD
  A["listen()
  packages/tools/src/index.ts"] --> B["buildServerFromOptions()"]
  A --> C["getTransport()"]
  A --> D["process.send('ready')"]

  B --> E["defineServer()
  @colyseus/core"]
  B --> F["getColyseusCloudConfig()"]

  F --> G["RedisDriver
  @colyseus/redis-driver"]
  F --> H["RedisPresence
  @colyseus/redis-presence"]

  C --> I["WebSocketTransport
  @colyseus/ws-transport"]
  C --> J["BunWebSockets
  @colyseus/bun-websockets"]

  K["loadenv.ts
  runs at import time"] --> L["/etc/environment"]
  K --> M[".env.NODE_ENV / .env"]
  K --> N[".env.cloud
  (COLYSEUS_CLOUD only)"]
  K --> O[".env.REGION.NODE_ENV
  (REGION only)"]

  P["ConfigOptions interface"] --> A
  P --> Q["initializeTransport callback"]
  P --> R["initializeExpress callback"]
  P --> S["initializeGameServer callback"]
  P --> T["beforeListen callback"]
```

Sources: [packages/tools/src/index.ts:1-283](), [packages/tools/src/loadenv.ts:1-69]()

---

## Startup Sequence

The following diagram shows the order in which things happen from process start to the server accepting connections.

**listen() Startup Sequence**

```mermaid
sequenceDiagram
  participant E as "loadenv.ts"
  participant L as "listen()"
  participant B as "buildServerFromOptions()"
  participant G as "getTransport()"
  participant D as "defineServer()"
  participant S as "Server.listen()"
  participant PM as "process.send('ready')"

  E->>E: "Load /etc/environment"
  E->>E: "Load .env.NODE_ENV / .env"
  E->>E: "Load .env.cloud (if COLYSEUS_CLOUD)"
  E->>E: "Load .env.REGION.NODE_ENV (if REGION)"
  L->>L: "Resolve port (PORT + NODE_APP_INSTANCE)"
  L->>B: "buildServerFromOptions(options, port)"
  B->>B: "getColyseusCloudConfig() if COLYSEUS_CLOUD"
  B->>G: "getTransport(options)"
  G->>G: "Select BunWebSockets or WebSocketTransport"
  B->>D: "defineServer({rooms, routes, transport, ...})"
  L->>L: "options.initializeGameServer(server)"
  L->>L: "matchMaker.onReady"
  L->>L: "options.beforeListen()"
  L->>S: "server.listen(socketPath or port)"
  S->>PM: "process.send('ready')"
```

Sources: [packages/tools/src/index.ts:97-164]()

---

## Deployment Environments

Colyseus supports three deployment configurations, each handled differently by `listen()`:

| Environment | Port / Socket | Redis Auto-Config | Process Notification |
|---|---|---|---|
| Local development | `PORT` env (default `2567`) | No | No |
| PM2 multi-process | `PORT + NODE_APP_INSTANCE` | No (configure manually) | `process.send('ready')` |
| Colyseus Cloud | Unix socket `/run/colyseus/<port>.sock` | Yes, if `cpus > 1` or `REDIS_URI` set | `process.send('ready')` |

When `COLYSEUS_CLOUD` is set, `listen()` forces port `2567` regardless of `PORT`, then converts it to a Unix socket path [packages/tools/src/index.ts:105-152]().

When `NODE_APP_INSTANCE` is non-zero (i.e., running under PM2 with `instances > 1`), the base port is incremented by the instance number so each process binds a unique TCP port [packages/tools/src/index.ts:113-114]().

---

## Key Environment Variables

| Variable | Default | Effect |
|---|---|---|
| `PORT` | `2567` | Base TCP port for the server |
| `NODE_APP_INSTANCE` | `0` | Added to `PORT` for multi-process offset |
| `NODE_ENV` | `development` | Controls which `.env` file is loaded |
| `COLYSEUS_CLOUD` | unset | Switches to Unix socket, enables Redis auto-config |
| `REDIS_URI` | unset | Redis connection string used by `RedisDriver` and `RedisPresence` |
| `REGION` | unset | Loads region-specific `.env.REGION.NODE_ENV` file |
| `APP_ROOT_PATH` | unset | Prefix path for locating `.env.cloud` on Colyseus Cloud |
| `SUBDOMAIN` / `SERVER_NAME` | unset | Used to construct `publicAddress` on Colyseus Cloud |
| `JWT_SECRET` | unset | Required by `@colyseus/auth` JWT signing |
| `AUTH_SALT` | unset | Required by `@colyseus/auth` password hashing |

Sources: [packages/tools/src/index.ts:102-113](), [packages/tools/src/loadenv.ts:1-69]()

---

## `ConfigOptions` Interface

The `ConfigOptions` interface is the primary configuration surface for `listen()`. Each field is optional.

```
ConfigOptions (packages/tools/src/index.ts:25-41)
├── options          → ServerOptions  (passed to defineServer)
├── rooms            → Record<string, RegisteredHandler>
├── routes           → Router
├── displayLogs      → boolean  (default: true)
├── initializeTransport → (options) => Transport
├── initializeExpress   → (app: express.Application) => void
├── initializeGameServer → (app: Server) => void
└── beforeListen        → () => void
```

The four callback hooks run in this order: `initializeTransport` (during `getTransport`), `initializeExpress` (via `defineServer`), `initializeGameServer` (after server construction), `beforeListen` (after `matchMaker.onReady`). See [Server Initialization with listen()](#8.1) for full details.

Sources: [packages/tools/src/index.ts:25-68]()

---

## Operational Binaries

`@colyseus/tools` ships three CLI scripts via the `bin` field in `package.json`:

| Binary | Script | Purpose |
|---|---|---|
| `colyseus-system-boot` | `system-boot.cjs` | Bootstrap system before PM2 app processes start |
| `colyseus-post-deploy` | `post-deploy.cjs` | Post-deploy agent for zero-downtime reloads under PM2 |
| `colyseus-report-stats` | `report-stats.cjs` | Report server statistics to Colyseus Cloud |

See [PM2 and Process Management](#8.2) for how these binaries integrate with `ecosystem.json` and PM2's reload mechanism.

Sources: [packages/tools/package.json:28-32]()

---

## Redis Auto-Configuration Logic

When `COLYSEUS_CLOUD` is set and either multiple CPU cores are available or `REDIS_URI` is defined, `getColyseusCloudConfig()` automatically initializes `RedisDriver` and `RedisPresence` without requiring manual configuration [packages/tools/src/index.ts:226-264]().

**Redis auto-configuration decision**

```mermaid
flowchart TD
  A["COLYSEUS_CLOUD set?"] -->|"No"| B["Use LocalDriver + LocalPresence"]
  A -->|"Yes"| C["cpus().length > 1 OR REDIS_URI set?"]
  C -->|"No"| D["No Redis config applied"]
  C -->|"Yes"| E["getColyseusCloudConfig()"]
  E --> F["new RedisDriver(REDIS_URI)"]
  E --> G["new RedisPresence(REDIS_URI)"]
  E --> H["publicAddress = SUBDOMAIN.SERVER_NAME/port"]
```

Sources: [packages/tools/src/index.ts:173-189](), [packages/tools/src/index.ts:226-264]()

---

