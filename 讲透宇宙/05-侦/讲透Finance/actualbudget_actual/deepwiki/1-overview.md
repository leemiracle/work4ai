<!-- source: DeepWiki mcp.deepwiki.com · repo actualbudget/actual · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/ai-generated-label.yml](.github/workflows/ai-generated-label.yml)
- [.github/workflows/fork-pr-welcome.yml](.github/workflows/fork-pr-welcome.yml)
- [.yarnrc.yml](.yarnrc.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [package.json](package.json)
- [packages/api/package.json](packages/api/package.json)
- [packages/ci-actions/package.json](packages/ci-actions/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/component-library/package.json](packages/component-library/package.json)
- [packages/crdt/package.json](packages/crdt/package.json)
- [packages/desktop-client/package.json](packages/desktop-client/package.json)
- [packages/desktop-electron/package.json](packages/desktop-electron/package.json)
- [packages/docs/blog/2026-08-08-release-26-8-1.md](packages/docs/blog/2026-08-08-release-26-8-1.md)
- [packages/docs/docs/contributing/ai-usage-policy.md](packages/docs/docs/contributing/ai-usage-policy.md)
- [packages/docs/docs/releases.md](packages/docs/docs/releases.md)
- [packages/eslint-plugin-actual/package.json](packages/eslint-plugin-actual/package.json)
- [packages/loot-core/package.json](packages/loot-core/package.json)
- [packages/mobile-client/package.json](packages/mobile-client/package.json)
- [packages/plugins-service/package.json](packages/plugins-service/package.json)
- [packages/sync-server/package.json](packages/sync-server/package.json)
- [upcoming-release-notes/8597.md](upcoming-release-notes/8597.md)
- [upcoming-release-notes/README.md](upcoming-release-notes/README.md)
- [yarn.lock](yarn.lock)

</details>



Actual is a local-first personal finance system that runs entirely on the client with an optional synchronization server for multi-device support. The system uses a CRDT-based architecture to enable conflict-free data replication across devices while maintaining complete local autonomy.

## What is Actual?

Actual is a 100% free and open-source budgeting application that prioritizes privacy and offline-first operation. All data processing and storage occur locally in SQLite databases, with synchronization handled through CRDT messages when a sync server is configured.

**Core capabilities:**
- Envelope budgeting (zero-based) and tracking budgeting methodologies.
- Transaction management with automatic bank synchronization via providers like GoCardless, SimpleFin, and Akahu.
- Rule-based transaction automation.
- Budget templates and goal-setting.
- Multi-device synchronization via an optional sync server.

Sources: [README.md:7-8](), [package.json:5](), [packages/sync-server/package.json:93-108]()

## Local-First Architecture

The defining characteristic of Actual is its local-first design. Unlike traditional web applications that rely on server-side processing, Actual runs the complete business logic on the client device. The sync server exists solely for data exchange and bank aggregation proxying, not primary computation.

```mermaid
graph TB
    subgraph Client["Client Device"]
        UI["React UI<br/>(@actual-app/web)"]
        Core["Business Logic<br/>(@actual-app/core)"]
        ClientDB["SQLite Database<br/>(sql.js or better-sqlite3)"]
        UI --> Core
        Core --> ClientDB
    end
    
    subgraph Optional["Optional Sync Server"]
        SyncAPI["Express API<br/>(@actual-app/sync-server)"]
        ServerDB["Server SQLite<br/>(better-sqlite3)"]
        SyncAPI --> ServerDB
    end
    
    Core <-->|"CRDT Messages<br/>(@actual-app/crdt)"| SyncAPI
    
    style Optional stroke-dasharray: 5 5
```

**Key principle**: Clients maintain complete, independent copies of budget data. Synchronization occurs by exchanging CRDT messages that deterministically merge changes without conflicts.

Sources: [README.md:7](), [packages/loot-core/package.json:1-4](), [packages/sync-server/package.json:1-5]()

## System Architecture

The application is designed with a layered architecture that can run in different environments: as a desktop application via Electron, in a web browser, or with server synchronization. The core logic is isolated in `@actual-app/core` (internally referred to as `loot-core`).

```mermaid
graph TD
    User["User"] --> |"interacts with"| WebUI["@actual-app/web"]
    
    subgraph "Application Core (@actual-app/core)"
        WebUI --> |"RPC to"| BackendWorker["backend-worker.ts"]
        BackendWorker --> |"manages"| DB["server/db/index.ts"]
        BackendWorker --> |"executes"| Sync["server/sync/index.ts"]
        BackendWorker --> |"processes"| Rules["server/rules/index.ts"]
    end
    
    subgraph "Persistence Layers"
        DB --> |"Native"| BetterSqlite["better-sqlite3"]
        DB --> |"Web/WASM"| AbsurdSQL["absurd-sql / sql.js"]
    end
    
    subgraph "Remote Services"
        Sync <--> |"CRDT Sync"| SyncServer["@actual-app/sync-server"]
        SyncServer --> |"Bank Data"| Aggregators["GoCardless / SimpleFin"]
    end
```

Sources: [packages/loot-core/package.json:83-89](), [packages/loot-core/package.json:127-129](), [packages/loot-core/package.json:131-135]()

## Monorepo Structure

Actual uses Yarn workspaces to manage primary packages. The monorepo structure enables shared dependencies while maintaining clear boundaries between components.

```mermaid
graph TB
    subgraph Workspaces["Yarn Workspace Packages"]
        Web["@actual-app/web<br/>(packages/desktop-client)"]
        Components["@actual-app/components<br/>(packages/component-library)"]
        Core["@actual-app/core<br/>(packages/loot-core)"]
        Electron["desktop-electron<br/>(packages/desktop-electron)"]
        Server["@actual-app/sync-server<br/>(packages/sync-server)"]
        API["@actual-app/api<br/>(packages/api)"]
        CRDT["@actual-app/crdt<br/>(packages/crdt)"]
        CLI["@actual-app/cli<br/>(packages/cli)"]
    end
    
    Web --> Components
    Web --> Core
    Electron --> Web
    Electron --> Server
    Core --> CRDT
    Server --> CRDT
    API --> Core
    CLI --> API
```

Sources: [package.json:15-18](), [yarn.lock:27-184]()

### Package Responsibilities

| Package | Path | Primary Function |
|---------|------|------------------|
| `@actual-app/web` | `packages/desktop-client` | React UI, Redux state, and frontend routing. |
| `@actual-app/core` | `packages/loot-core` | Business logic, SQLite operations, and the backend worker. |
| `desktop-electron` | `packages/desktop-electron` | Electron wrapper and native desktop integration. |
| `@actual-app/sync-server` | `packages/sync-server` | Express server for file synchronization and bank aggregation. |
| `@actual-app/crdt` | `packages/crdt` | CRDT protocol, Merkle clock, and message serialization. |
| `@actual-app/api` | `packages/api` | Public API for programmatic budget access (Node and Browser). |
| `@actual-app/cli` | `packages/cli` | Command-line interface for interacting with budgets. |
| `@actual-app/components` | `packages/component-library` | Shared UI component library using React Aria. |

Sources: [packages/desktop-client/package.json:2](), [packages/loot-core/package.json:2](), [packages/desktop-electron/package.json:2](), [packages/sync-server/package.json:2](), [packages/crdt/package.json:2](), [packages/api/package.json:2](), [packages/cli/package.json:60-62](), [packages/component-library/package.json:2]()

## Runtime Environments

Actual supports multiple deployment targets, using platform shims to adapt `loot-core` to the environment.

### Desktop (Electron)
The desktop application embeds the UI and core logic, using `better-sqlite3` for native performance and direct filesystem access.
Sources: [packages/desktop-electron/package.json:6](), [packages/loot-core/package.json:60-62]()

### Browser (Web)
Browser deployments use `sql.js` with `absurd-sql` to persist SQLite data in IndexedDB. It connects to a remote `@actual-app/sync-server` for multi-device sync.
Sources: [packages/loot-core/package.json:120-127](), [packages/loot-core/package.json:131-135]()

### Programmatic (API/CLI)
The `@actual-app/api` allows scripts to interact with budget files directly. It can run in Node.js environments or be imported into other web applications.
Sources: [packages/api/package.json:19-34](), [packages/cli/package.json:75-77]()

## CRDT Synchronization

Synchronization uses the `@actual-app/crdt` package, which implements a hybrid logical clock with Merkle trees for efficient change detection. Messages are serialized using Protobuf for network efficiency.

**Key CRDT properties:**
- Messages are immutable and append-only.
- Merkle clock ensures causal ordering and detects drift.
- Conflicts are resolved deterministically using Last-Write-Wins (LWW).

Sources: [packages/crdt/package.json:4](), [packages/crdt/package.json:41-43]()

## Child Pages

For more detailed technical information, please refer to the following sub-pages:

- **[Project Structure & Packages](#1.1)** — Detail the monorepo structure, explaining each package's purpose and inter-package dependencies.
- **[Installation & Deployment Options](#1.2)** — Cover installation methods including Docker, PikaPods, Fly.io, and local-only applications.

---

