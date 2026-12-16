<!-- source: DeepWiki mcp.deepwiki.com · repo ChiChou/grapefruit · page 3 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/bun.lock](agent/bun.lock)
- [agent/package.json](agent/package.json)
- [agent/patches/frida-compile@19.0.4.patch](agent/patches/frida-compile@19.0.4.patch)
- [bun.lock](bun.lock)
- [gui/bun.lock](gui/bun.lock)
- [gui/package.json](gui/package.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/build-bun.ts](scripts/build-bun.ts)
- [src/index.ts](src/index.ts)
- [src/lib/assets.ts](src/lib/assets.ts)
- [src/lib/cli.ts](src/lib/cli.ts)
- [src/lib/env.ts](src/lib/env.ts)
- [src/lib/reset.ts](src/lib/reset.ts)
- [src/lib/xvii.ts](src/lib/xvii.ts)
- [src/tests/ws.test.ts](src/tests/ws.test.ts)

</details>



This page covers the prerequisites, installation steps, configuration options (CLI flags and environment variables), and build procedures for all three components of Grapefruit: the backend server, the web GUI, and the Frida agents. It also explains the Bun Single Executable Application (SEA) deployment model.

For a conceptual introduction to what Grapefruit does and its overall design, see [Architecture](#2). For information on the backend server subsystems themselves, see [Backend Server](#4).

---

## Prerequisites

| Requirement | Notes |
|---|---|
| **Bun** runtime | Required to run and build the server |
| **Node.js** >= 22.18.0 | Required for npm-packaged usage |
| **Frida 16 or 17** | Selected at runtime via `--frida` flag or `FRIDA_VERSION` env |
| **frida-server** on device | Must be running on the target iOS or Android device |
| **ADB** (Android) | Required for Android device connectivity |

The server depends on both `frida` (v17) and `frida16` (v16 alias) as direct npm dependencies, allowing runtime selection between the two. See [src/lib/xvii.ts]() for the compatibility shim.

---

## Repository Layout

The repository contains three independently buildable subprojects:

```
/
├── src/           # Backend server (Bun/Node.js, Hono, Socket.IO)
├── gui/           # Web frontend (React, Vite)
├── agent/         # Frida agents (iOS: fruity.js, Android: droid.js)
├── drizzle/       # DB migration files (included in SEA bundle)
└── scripts/       # Build and dev tooling
```

Each subproject has its own `package.json`. Dependencies must be installed separately for `gui/` and `agent/`.

Sources: [package.json:1-84](), [gui/package.json:1-66](), [agent/package.json:1-47]()

---

## Development Setup

### 1. Install Dependencies

```sh
# Root (server)
bun i

# GUI
bun run install:gui   # equivalent to: cd gui && npm i

# Agent
bun run install:agent # equivalent to: cd agent && npm i
```

### 2. Build the Agents

The agents must be built before the server can inject them.

```sh
cd agent
bun run build         # builds fruity.js and droid.js into agent/dist/
```

Individual targets:

```sh
bun run build:fruity     # agent/dist/fruity.js
bun run build:droid      # agent/dist/droid.js
bun run build:transport  # agent/dist/transport.js
```

Agent builds use `frida-compile` to bundle TypeScript source into a single JS file.

Sources: [agent/package.json:11-24]()

### 3. Build the GUI

```sh
cd gui
bun run build   # runs: tsgo -b && vite build → output: gui/dist/
```

For GUI development with hot-reload:

```sh
cd gui
bun run dev     # starts Vite dev server (default port 5173)
```

Sources: [gui/package.json:9-14]()

### 4. Start the Server

```sh
# Start server (development mode, with file watching)
bun run dev

# Or start without watching
bun run start
```

In development mode (`NODE_ENV=development`), the server does **not** serve the GUI static files, expecting the Vite dev server to handle them instead. In production or SEA mode, it serves `gui/dist/` directly.

To start both the backend and GUI dev servers together:

```sh
bun run dev:both   # runs: node scripts/dev.ts
```

Sources: [src/index.ts:19-30](), [package.json:17-31]()

---

## CLI Options

CLI arguments are parsed by `parseArgs` using the schema defined in [src/lib/cli.ts]().

| Flag | Type | Description |
|---|---|---|
| `--frida <16\|17>` | string | Frida major version to use |
| `--host <address>` | string | Hostname or IP to bind the HTTP server to |
| `--port <number>` | string | TCP port for the HTTP server |
| `--help`, `-h` | boolean | Show help |
| `--dry-run` | boolean | Simulate reset without deleting files |

Example:

```sh
bun src/index.ts --frida 16 --host 0.0.0.0 --port 8080
```

Sources: [src/lib/cli.ts:1-14]()

---

## Environment Variables

When both a CLI flag and its corresponding environment variable are set, the CLI flag takes precedence. A warning is printed to stderr.

| Variable | CLI Flag Equivalent | Default | Description |
|---|---|---|---|
| `FRIDA_VERSION` | `--frida` | `17` | Frida major version: `16` or `17` |
| `HOST` | `--host` | `hostname()` (dev) / `localhost` (prod) | Server bind address |
| `PORT` | `--port` | `31337` | Server HTTP port |
| `BACKEND_PORT` | — | `31337` | Overrides `PORT` in dev mode only |
| `WEB_PORT` | — | Same as `PORT` in prod | Frontend port (used for CORS/proxying in dev) |
| `FRIDA_TIMEOUT` | — | `1000` | Frida connection timeout in milliseconds |
| `NODE_ENV` | — | — | `development` or `production` |

The `env` object is the central config export from [src/lib/env.ts](). It exposes:

- `env.bunSEA` — `true` when running as a compiled Bun SEA binary
- `env.frida` — resolved Frida version integer
- `env.dev` / `env.production` — mode flags
- `env.host`, `env.port`, `env.frontend`, `env.timeout`

Sources: [src/lib/env.ts:1-50]()

---

## Configuration Resolution Diagram

**Diagram: env.ts configuration resolution**

```mermaid
flowchart TD
  A["process.argv"] --> P["parseArgs(schema)\nsrc/lib/cli.ts"]
  E["process.env"] --> P
  P --> V["argv.frida / argv.host / argv.port"]
  E --> EV["process.env.FRIDA_VERSION\nprocess.env.HOST\nprocess.env.PORT\nprocess.env.FRIDA_TIMEOUT\nprocess.env.BACKEND_PORT\nprocess.env.WEB_PORT"]
  V --> ENV["env object\nsrc/lib/env.ts"]
  EV --> ENV
  ENV --> S["src/index.ts\nserve(port, host)"]
  ENV --> FR["src/lib/xvii.ts\nimport frida | frida16"]
```

Sources: [src/lib/env.ts:1-50](), [src/lib/cli.ts:1-14](), [src/index.ts:1-43]()

---

## Production Builds

### npm Package

The npm package distributes the server as ES modules alongside pre-built GUI and agent assets.

```sh
bun run build:npm   # runs: node scripts/build-npm.ts && tsdown
```

Published files (defined in `package.json` `files` field):

| Path | Contents |
|---|---|
| `dist/` | Compiled server (CommonJS/ESM via tsdown) |
| `gui/dist/` | Built React SPA |
| `agent/dist/` | Compiled Frida agents |
| `agent/types/` | TypeScript type declarations |
| `drizzle/` | Database migration files |

The package exposes `igf` as a CLI binary mapping to `dist/bin.mjs`.

Sources: [package.json:1-84]()

### Bun Single Executable Application (SEA)

The SEA build produces a standalone binary that includes the server, GUI, agents, and database migrations, with no external runtime dependencies.

**Build for current platform:**

```sh
bun run build:cli   # output: build/Release/igf
```

**Cross-compile for all supported targets:**

```sh
bun run build:all   # output: build/Release/igf-{platform}-{arch}
```

Supported targets:

| Bun Target | OS | Arch |
|---|---|---|
| `bun-linux-x64` | Linux | x64 |
| `bun-windows-x64` | Windows | x64 |
| `bun-darwin-x64` | macOS | x64 |
| `bun-darwin-arm64` | macOS | ARM64 |

Sources: [scripts/build-bun.ts:7-15]()

---

## SEA Build Pipeline Diagram

**Diagram: scripts/build-bun.ts SEA compilation flow**

```mermaid
flowchart LR
  GD["gui/dist/"] --> TAR["assets.tgz\ntar cvf"]
  AD["agent/dist/"] --> TAR
  DR["drizzle/"] --> TAR
  TAR --> BC["bun build --compile\nsrc/index.ts + assets.tgz"]
  FP["node_modules/frida\nprebuild-install (napi)"] --> BC
  F16["node_modules/frida16\nprebuild-install (napi)"] --> BC
  BC --> BIN["build/Release/igf\n(or igf-{target})"]
```

Sources: [scripts/build-bun.ts:31-85]()

---

## SEA Asset Extraction at Runtime

When the server starts as a Bun SEA binary, it cannot access the filesystem paths that existed at build time. The `asset()` function in [src/lib/assets.ts]() handles this transparently.

**Diagram: asset() resolution at runtime**

```mermaid
flowchart TD
  START["asset(...components)\nsrc/lib/assets.ts"] --> CHECK["env.bunSEA ?"]
  CHECK -- "yes" --> IMPORT["import assets.tgz\n(embedded file)"]
  IMPORT --> STAT["stat(paths.cache / name)\ncheck if extracted"]
  STAT -- "not found" --> EXTRACT["Bun.Archive.extract()\nto paths.cache"]
  EXTRACT --> RETURN["path.join(assetsRoot, ...components)"]
  STAT -- "found" --> RETURN
  CHECK -- "no (dev/npm)" --> BASEPATH["URL(../../, import.meta.url)\nor URL(../ in production)"]
  BASEPATH --> RETURN
```

- `paths.cache` resolves to a platform-specific user cache directory via `env-paths` with the app identifier `ist.codecolor.grapefruit`.
- The tarball name includes a content hash, so re-extraction only happens if the file is absent.

Sources: [src/lib/assets.ts:1-58](), [src/lib/env.ts:36-39]()

---

## Resetting Application Data

To remove all stored data (SQLite database, cached assets, config files, logs):

```sh
igf --dry-run   # preview what would be removed
igf             # actually remove (when reset logic is triggered)
```

The `reset()` function in [src/lib/reset.ts]() removes the following directories managed by `env-paths`:

| Directory type | Purpose |
|---|---|
| `paths.data` | SQLite database and persistent storage |
| `paths.cache` | Extracted SEA assets |
| `paths.config` | Configuration files |
| `paths.log` | Log files |

This does not remove browser-side data such as localStorage used by the Web UI.

Sources: [src/lib/reset.ts:1-43]()

---

## Quick Reference

**Start in development:**

```sh
bun i && bun run install:gui && bun run install:agent
cd agent && bun run build && cd ..
cd gui && bun run build && cd ..
bun run dev
```

**Build standalone binary:**

```sh
bun run build:cli
./build/Release/igf --frida 17 --host 0.0.0.0 --port 31337
```

**Select Frida version:**

```sh
# CLI flag
bun run start --frida 16

# Or environment variable
FRIDA_VERSION=16 bun run start
```

The server prints its address to stdout on startup:

```
Server is running on http://localhost:31337
```

Sources: [src/index.ts:38-42](), [src/lib/env.ts:24]()

---

