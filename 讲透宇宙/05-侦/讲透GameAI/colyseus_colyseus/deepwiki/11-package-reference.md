<!-- source: DeepWiki mcp.deepwiki.com · repo colyseus/colyseus · page 11 Package Reference · fetched 2026-11-12 -->

# Package Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/package.json
- package.json
- packages/example/package.json
- packages/serializer/legacy-schema-serializer/package.json
- packages/testing/package.json
- pnpm-lock.yaml

</details>



This page is a concise reference for every package in the Colyseus monorepo. It covers npm names, directory paths, versions, key exported symbols, and peer dependency requirements.

For architectural context on how packages compose at runtime, see [Server Architecture](#2) and [Core Concepts](#1.2). For workspace build system details, see [Monorepo Structure](#1.1). Detailed per-group documentation is in the subsections:
- [Core Packages](#11.1)
- [Transport Packages](#11.2)
- [Infrastructure Packages](#11.3)
- [Utility Packages](#11.4)

---

## Monorepo Layout

The repository is a pnpm workspace managed by Lerna. Every published package lives under `packages/` or `bundles/`. The `packages/example` workspace is private.

| Directory Path | npm Package | Category |
|---|---|---|
| `bundles/colyseus` | `colyseus` | Bundle |
| `packages/core` | `@colyseus/core` | Core |
| `packages/shared-types` | `@colyseus/shared-types` | Core |
| `packages/better-call` | `@colyseus/better-call` | Core (internal) |
| `packages/greeting-banner` | `@colyseus/greeting-banner` | Core (internal) |
| `packages/transport/ws-transport` | `@colyseus/ws-transport` | Transport |
| `packages/transport/uwebsockets-transport` | `@colyseus/uwebsockets-transport` | Transport |
| `packages/transport/bun-websockets` | `@colyseus/bun-websockets` | Transport |
| `packages/transport/h3-transport` | `@colyseus/h3-transport` | Transport |
| `packages/transport/tcp-transport` | `@colyseus/tcp-transport` | Transport (experimental) |
| `packages/presence/redis-presence` | `@colyseus/redis-presence` | Infrastructure |
| `packages/drivers/redis-driver` | `@colyseus/redis-driver` | Infrastructure |
| `packages/drivers/mongoose-driver` | `@colyseus/mongoose-driver` | Infrastructure |
| `packages/drivers/drizzle-driver` | `@colyseus/drizzle-driver` | Infrastructure |
| `packages/serializer/fossil-delta-serializer` | `@colyseus/fossil-delta-serializer` | Serializer |
| `packages/serializer/legacy-schema-serializer` | `@colyseus/legacy-schema-serializer` | Serializer (private) |
| `packages/tools` | `@colyseus/tools` | Utility |
| `packages/auth` | `@colyseus/auth` | Utility |
| `packages/sdk` | `@colyseus/sdk` | Utility |
| `packages/testing` | `@colyseus/testing` | Utility |
| `packages/loadtest` | `@colyseus/loadtest` | Utility |
| `packages/monitor` | `@colyseus/monitor` | Utility |
| `packages/playground` | `@colyseus/playground` | Utility |
| `packages/traefik` | `@colyseus/traefik` | Utility |

Sources: [pnpm-lock.yaml:1-916](), [package.json:1-71]()

---

## Concept-to-Package-to-Symbol Mapping

The diagram below bridges system-level concepts to the packages and exported symbols that implement them.

**Diagram: System Concept → Implementing Package → Key Exported Symbol**

```mermaid
graph LR
  server["Server startup"]
  room["Game Room"]
  matchmaking["MatchMaking"]
  transport_concept["Transport layer"]
  presence_concept["Presence (pub/sub/kv)"]
  driver_concept["Driver (room storage)"]
  auth_concept["Authentication"]
  client_concept["Client SDK"]
  devtools_concept["Dev Tools"]
  testing_concept["Testing"]

  server -->|"Server class"| core["@colyseus/core"]
  room -->|"Room class, LobbyRoom, QueueRoom"| core
  matchmaking -->|"matchMaker singleton"| core

  transport_concept -->|"WebSocketTransport"| ws["@colyseus/ws-transport"]
  transport_concept -->|"uWebSocketsTransport"| uws["@colyseus/uwebsockets-transport"]
  transport_concept -->|"BunWebSockets"| bunws["@colyseus/bun-websockets"]
  transport_concept -->|"H3Transport"| h3["@colyseus/h3-transport"]

  presence_concept -->|"LocalPresence"| core
  presence_concept -->|"RedisPresence"| redisp["@colyseus/redis-presence"]

  driver_concept -->|"LocalDriver"| core
  driver_concept -->|"RedisDriver"| redisd["@colyseus/redis-driver"]
  driver_concept -->|"MongooseDriver"| mongoosed["@colyseus/mongoose-driver"]
  driver_concept -->|"DrizzleDriver"| drizzled["@colyseus/drizzle-driver"]

  auth_concept -->|"auth, JWT, oauth, Hash"| auth["@colyseus/auth"]
  client_concept -->|"Client, Room"| sdk["@colyseus/sdk"]

  devtools_concept -->|"listen(), defineServer()"| tools["@colyseus/tools"]
  devtools_concept -->|"monitor() middleware"| monitor["@colyseus/monitor"]
  devtools_concept -->|"playground() middleware"| playground["@colyseus/playground"]
  devtools_concept -->|"cli()"| loadtest["@colyseus/loadtest"]

  testing_concept -->|"WebSocketClient, createDummyClient()"| testing["@colyseus/testing"]
```

Sources: [pnpm-lock.yaml:99-916](), [bundles/colyseus/package.json:42-73]()

---

## Runtime Dependency Graph

The diagram below shows primary runtime and peer dependencies between packages. Dashed arrows indicate peer dependencies.

**Diagram: Package-to-Package Runtime Dependencies**

```mermaid
graph TD
  colyseus["colyseus"]
  core["@colyseus/core"]
  shared["@colyseus/shared-types"]
  bettercall["@colyseus/better-call"]
  auth["@colyseus/auth"]
  tools["@colyseus/tools"]
  monitor["@colyseus/monitor"]
  playground["@colyseus/playground"]
  sdk["@colyseus/sdk"]
  testing["@colyseus/testing"]
  loadtest["@colyseus/loadtest"]
  ws["@colyseus/ws-transport"]
  uws["@colyseus/uwebsockets-transport"]
  bunws["@colyseus/bun-websockets"]
  h3["@colyseus/h3-transport"]
  redisp["@colyseus/redis-presence"]
  redisd["@colyseus/redis-driver"]
  mongoosed["@colyseus/mongoose-driver"]
  drizzled["@colyseus/drizzle-driver"]
  traefik["@colyseus/traefik"]
  fossil["@colyseus/fossil-delta-serializer"]

  colyseus --> core
  colyseus --> auth
  colyseus --> monitor
  colyseus --> playground
  colyseus --> tools
  colyseus --> ws
  colyseus --> redisp
  colyseus --> redisd

  core --> shared
  core --> bettercall
  core --> ws

  playground --> core
  playground --> auth
  playground --> bettercall
  monitor --> core
  auth --> bettercall
  tools -.-> core

  sdk --> shared
  sdk --> bettercall

  testing -.-> core
  testing -.-> sdk
  testing -.-> tools
  loadtest --> sdk

  redisp --> core
  redisd --> core
  mongoosed --> core
  drizzled --> core
  bunws --> core
  h3 --> core
  traefik --> core
  traefik --> redisp
  fossil --> core
```

> Dashed arrows (`-.->`) indicate peer dependencies. Solid arrows indicate direct runtime dependencies.

Sources: [pnpm-lock.yaml:99-916](), [bundles/colyseus/package.json:42-73](), [packages/testing/package.json:53-57]()

---

## Package Reference Tables

### Core Packages

| npm Package | Version | Key Exports | Notes |
|---|---|---|---|
| `colyseus` | 0.17.8 | Re-exports from all bundled packages | Convenience bundle; see details in [Core Packages](#11.1) |
| `@colyseus/core` | 0.17.x | `Server`, `Room`, `matchMaker`, `Transport`, `Presence`, `LocalPresence`, `LocalDriver`, `LobbyRoom`, `QueueRoom`, `SchemaSerializer`, `defineRoomType` | Primary server-side package |
| `@colyseus/shared-types` | 0.17.x | `Protocol`, `CloseCode` | Shared enums used by server and client |
| `@colyseus/better-call` | 0.17.x | HTTP endpoint builder (internal) | Internal; not intended for direct consumer use |
| `@colyseus/greeting-banner` | 0.17.x | Startup greeting ASCII banner | Internal; no public API |

Sources: [bundles/colyseus/package.json:1-75](), [pnpm-lock.yaml:273-323]()

### Transport Packages

| npm Package | Version | Key Export | Runtime Requirement | Peer Deps |
|---|---|---|---|---|
| `@colyseus/ws-transport` | 0.17.x | `WebSocketTransport` | Node.js, `ws`, `express` | `@colyseus/core` |
| `@colyseus/uwebsockets-transport` | 0.17.x | `uWebSocketsTransport` | `uWebSockets.js` v20.57.0 | `@colyseus/core` |
| `@colyseus/bun-websockets` | 0.17.x | `BunWebSockets` | Bun runtime | `@colyseus/core` |
| `@colyseus/h3-transport` | 0.17.x | `H3Transport` | `@fails-components/webtransport` | `@colyseus/core` |
| `@colyseus/tcp-transport` | 0.17.x | (experimental) | Node.js | `@colyseus/core` |

See [Transport Packages](#11.2) for selection guidance and configuration.

Sources: [pnpm-lock.yaml:887-914](), [pnpm-lock.yaml:847-861](), [pnpm-lock.yaml:863-879]()

### Infrastructure Packages

| npm Package | Version | Key Export | External Dependency |
|---|---|---|---|
| `@colyseus/redis-presence` | 0.17.x | `RedisPresence` | `ioredis` ^5.3 |
| `@colyseus/redis-driver` | 0.17.x | `RedisDriver` | `ioredis` ^5.3 |
| `@colyseus/mongoose-driver` | 0.17.x | `MongooseDriver` | `mongoose` ^8.4 |
| `@colyseus/drizzle-driver` | 0.17.x | `DrizzleDriver` | `drizzle-orm` ^0.38, `postgres` ^3.4 |

All infrastructure packages require `@colyseus/core` as a peer dependency. See [Infrastructure Packages](#11.3) for multi-process deployment guidance.

Sources: [pnpm-lock.yaml:626-633](), [pnpm-lock.yaml:350-357](), [pnpm-lock.yaml:341-348](), [pnpm-lock.yaml:325-339]()

### Serializer Packages

| npm Package | Version | Key Export | Published | External Dependencies |
|---|---|---|---|---|
| `@colyseus/fossil-delta-serializer` | 0.17.x | `FossilDeltaSerializer` | Yes | `fossil-delta`, `msgpackr`, `fast-json-patch` |
| `@colyseus/legacy-schema-serializer` | 0.17.1 | `LegacySchemaSerializer` | No (private) | `@colyseus/schema` |

See [Alternative Serializers](#5.3) for when to use each serializer.

Sources: [packages/serializer/legacy-schema-serializer/package.json:1-43](), [pnpm-lock.yaml:729-752]()

### Utility Packages

| npm Package | Version | Key Exports | Purpose |
|---|---|---|---|
| `@colyseus/tools` | 0.17.x | `listen`, `defineServer`, `ConfigOptions` | Server startup helper, environment loading, PM2 integration |
| `@colyseus/auth` | 0.17.x | `auth`, `JWT`, `oauth`, `Hash`, `AuthSettings` | JWT authentication, OAuth providers, email/password flows |
| `@colyseus/sdk` | 0.17.x | `Client`, `Room` | JavaScript/TypeScript client SDK (browser + Node.js) |
| `@colyseus/testing` | 0.17.11 | `WebSocketClient`, `createEmptyClient`, `createDummyClient`, `timeout` | Test utilities and mock client |
| `@colyseus/loadtest` | 0.17.x | `cli`, `Options`, `MainCallback` | Load testing CLI with `blessed` terminal UI |
| `@colyseus/monitor` | 0.17.x | `monitor` | Server statistics dashboard as Express middleware |
| `@colyseus/playground` | 0.17.x | `playground` | Development UI as Express middleware |
| `@colyseus/traefik` | 0.17.x | — | Traefik reverse-proxy integration using `RedisPresence` |

Sources: [packages/testing/package.json:1-61](), [pnpm-lock.yaml:419-436](), [pnpm-lock.yaml:441-515](), [pnpm-lock.yaml:517-624](), [pnpm-lock.yaml:794-833]()

---

## Peer Dependency Requirements

Packages that impose peer dependencies on the consuming application:

| Package | Peer Dependencies |
|---|---|
| `colyseus` | `@colyseus/core 0.17.x`, `@colyseus/auth 0.17.x`, `@colyseus/redis-driver 0.17.x`, `@colyseus/redis-presence 0.17.x`, `@colyseus/schema ^4.0.7`, `@colyseus/uwebsockets-transport 0.17.x`, `@colyseus/ws-transport 0.17.x` |
| `@colyseus/testing` | `@colyseus/core 0.17.x`, `@colyseus/sdk 0.17.x`, `@colyseus/tools 0.17.x` |

Sources: [bundles/colyseus/package.json:65-73](), [packages/testing/package.json:53-57]()

---

## Node.js and Runtime Requirements

| Package Group | Minimum Node.js | Notes |
|---|---|---|
| All packages | 20.0.0 | Root workspace engine constraint |
| `@colyseus/testing` | 22.x | Stricter engine field in its own `package.json` |
| `@colyseus/bun-websockets` | — | Requires Bun runtime, not Node.js |
| `@colyseus/uwebsockets-transport` | — | Requires native `uWebSockets.js` binaries (via GitHub tarball) |

Sources: [package.json:67-70](), [packages/testing/package.json:38-41](), [pnpm-lock.yaml:887-898]()

---

