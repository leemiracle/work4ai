# Page: Overview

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

# Page: Project Structure & Packages

# Project Structure & Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.nano-staged.json](.nano-staged.json)
- [.yarnrc.yml](.yarnrc.yml)
- [bin/__tests__/validate-publish-imports.test.ts](bin/__tests__/validate-publish-imports.test.ts)
- [bin/release-note-generator.mts](bin/release-note-generator.mts)
- [bin/validate-publish-imports.mts](bin/validate-publish-imports.mts)
- [knip.json](knip.json)
- [package.json](package.json)
- [packages/api/package.json](packages/api/package.json)
- [packages/ci-actions/package.json](packages/ci-actions/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/component-library/package.json](packages/component-library/package.json)
- [packages/crdt/package.json](packages/crdt/package.json)
- [packages/desktop-client/package.json](packages/desktop-client/package.json)
- [packages/desktop-electron/package.json](packages/desktop-electron/package.json)
- [packages/docs/blog/2026-08-08-release-26-8-1.md](packages/docs/blog/2026-08-08-release-26-8-1.md)
- [packages/docs/docs/releases.md](packages/docs/docs/releases.md)
- [packages/eslint-plugin-actual/package.json](packages/eslint-plugin-actual/package.json)
- [packages/loot-core/package.json](packages/loot-core/package.json)
- [packages/mobile-client/android/app/build.gradle](packages/mobile-client/android/app/build.gradle)
- [packages/mobile-client/android/app/capacitor.build.gradle](packages/mobile-client/android/app/capacitor.build.gradle)
- [packages/mobile-client/android/app/src/main/res/xml/file_paths.xml](packages/mobile-client/android/app/src/main/res/xml/file_paths.xml)
- [packages/mobile-client/android/build.gradle](packages/mobile-client/android/build.gradle)
- [packages/mobile-client/android/capacitor.settings.gradle](packages/mobile-client/android/capacitor.settings.gradle)
- [packages/mobile-client/android/gradle/wrapper/gradle-wrapper.properties](packages/mobile-client/android/gradle/wrapper/gradle-wrapper.properties)
- [packages/mobile-client/capacitor.config.ts](packages/mobile-client/capacitor.config.ts)
- [packages/mobile-client/ios/App/Podfile](packages/mobile-client/ios/App/Podfile)
- [packages/mobile-client/ios/App/Podfile.lock](packages/mobile-client/ios/App/Podfile.lock)
- [packages/mobile-client/package.json](packages/mobile-client/package.json)
- [packages/plugins-service/package.json](packages/plugins-service/package.json)
- [packages/sync-server/package.json](packages/sync-server/package.json)
- [tsconfig.json](tsconfig.json)
- [tsconfig.root.json](tsconfig.root.json)
- [yarn.lock](yarn.lock)

</details>



This document outlines the organization of the Actual Budget codebase, detailing the monorepo structure, core packages, and their technical inter-dependencies. Actual Budget is a local-first personal finance system, and its architecture reflects this by separating business logic from the UI and platform-specific implementations.

## Monorepo Overview

Actual Budget is managed as a monorepo using Yarn Workspaces [package.json:15-18](). The repository contains several specialized packages that are orchestrated to build the web, desktop, and API versions of the application. The project uses `lage` for task running and `yarn` (v4) for dependency management [package.json:36, 132]().

```mermaid
graph TD
    subgraph "Monorepo Root [actual]"
        root["/"]
        root --> packages["packages/"]
        
        packages --> loot_core["@actual-app/core (loot-core)"]
        packages --> desktop_client["@actual-app/web (desktop-client)"]
        packages --> desktop_electron["desktop-electron"]
        packages --> api["@actual-app/api (api)"]
        packages --> crdt["@actual-app/crdt (crdt)"]
        packages --> sync_server["@actual-app/sync-server (sync-server)"]
        packages --> component_lib["@actual-app/components (component-library)"]
        packages --> cli["@actual-app/cli"]
        packages --> ci_actions["@actual-app/ci-actions"]
    end
```

Sources: [package.json:15-18](), [tsconfig.json:2-11](), [yarn.lock:27-184]()

## Package Architecture & Dependencies

The system follows a strict dependency hierarchy. `@actual-app/core` (internally known as `loot-core`) acts as the central engine, while `@actual-app/web` (internally `desktop-client`) provides the primary interface.

| Package | Purpose | Key Dependencies |
|---------|---------|------------------|
| `@actual-app/core` | Business logic, SQLite management, and sync protocol. | `@actual-app/crdt` [yarn.lock:118]() |
| `@actual-app/web` | React-based frontend UI. | `@actual-app/core`, `@actual-app/components` [yarn.lock:184](), [packages/desktop-client/package.json:134]() |
| `@actual-app/crdt` | Merkle clocks and Protobuf-based sync messages. | `@bufbuild/protobuf` [yarn.lock:168]() |
| `@actual-app/sync-server` | Node.js Express server for budget file storage and bank sync. | `@actual-app/crdt`, `@actual-app/web` [yarn.lock:183-184]() |
| `desktop-electron` | Electron wrapper for native desktop features. | `@actual-app/sync-server`, `@actual-app/core`, `@actual-app/web` [packages/desktop-electron/package.json:17-23]() |
| `@actual-app/api` | Programmatic Node.js/Browser interface to budget data. | `@actual-app/core`, `@actual-app/crdt` [yarn.lock:31-32]() |
| `@actual-app/cli` | Command-line interface for interacting with budgets. | `@actual-app/api` [yarn.lock:64]() |

### Package Dependency Flow

The following diagram maps the flow of dependencies, illustrating how core logic is consumed by the various distribution targets.

```mermaid
graph TD
    subgraph "UI Layer"
        WEB["@actual-app/web"]
        COMP["@actual-app/components"]
    end

    subgraph "Logic Layer"
        CORE["@actual-app/core"]
        CRDT["@actual-app/crdt"]
    end

    subgraph "Distribution"
        ELEC["desktop-electron"]
        SERVER["@actual-app/sync-server"]
        API["@actual-app/api"]
        CLI["@actual-app/cli"]
    end

    WEB --> CORE
    WEB --> COMP
    ELEC --> WEB
    ELEC --> CORE
    ELEC --> SERVER
    API --> CORE
    API --> CRDT
    CLI --> API
    SERVER --> CRDT
    CORE --> CRDT
```

Sources: [yarn.lock:27-203](), [packages/desktop-electron/package.json:17-23]()

## Core Package Details

### @actual-app/core (loot-core)

This package contains the "backend" logic that runs either in a Web Worker (browser) or a background process (Electron/Node). It uses a platform abstraction layer to handle differences in filesystem and database access across environments.

*   **Platform Shims:** Uses `#platform/server/*` and `#platform/client/*` subpath imports to swap implementations for Electron, API, or Browser environments [packages/loot-core/package.json:29-67]().
*   **Database:** Manages the SQLite connection using `better-sqlite3` for Node/Electron and `sql.js` (with `absurd-sql`) for the browser [yarn.lock:120, 127, 129](), [packages/loot-core/package.json:84]().
*   **Sync Logic:** Implements the CRDT-based synchronization protocol [packages/loot-core/package.json:88]().
*   **Internal Imports:** Heavily utilizes subpath imports for modules like `#server/rules`, `#server/sync`, and `#shared/platform` [packages/loot-core/package.json:73-100]().

Sources: [packages/loot-core/package.json:1-105](), [yarn.lock:114-162]()

### @actual-app/web (desktop-client)

The React frontend. It is structured around features (accounts, budget, reports) and utilizes a spreadsheet-like calculation engine.

*   **Sub-modules:** Organized into directories like `#budget`, `#reports`, and `#transactions` using TypeScript subpath imports [packages/desktop-client/package.json:18-27]().
*   **Component Organization:** UI components are categorized into `#components/forms`, `#components/banksync`, and `#components/modals` [packages/desktop-client/package.json:35-109]().
*   **Worker Communication:** Communicates with `loot-core` via a worker interface, referred to as the `backend-worker` in exports [packages/loot-core/package.json:129]().

Sources: [packages/desktop-client/package.json:13-134]()

### @actual-app/components (component-library)

A shared library of UI primitives and design tokens used by the web and mobile clients.

*   **Atomic Components:** Provides base elements like `#Button`, `#Popover`, `#Text`, and `#View` [packages/component-library/package.json:7-13]().
*   **Theming:** Contains the theme definitions and CSS variables for light, dark, and midnight modes [packages/component-library/package.json:44-48]().
*   **Icons:** Manages a collection of SVG icons organized by version [packages/component-library/package.json:19-22]().

Sources: [packages/component-library/package.json:1-55]()

### desktop-electron

The Electron entry point. It orchestrates the lifecycle of the desktop application.

*   **Main Process:** Managed by the entry point defined in `main` [packages/desktop-electron/package.json:6]().
*   **Internal Server:** Launches an internal instance of `@actual-app/sync-server` to facilitate syncing even in local-only setups [packages/desktop-electron/package.json:18]().

Sources: [packages/desktop-electron/package.json:1-134]()

## Runtime Process & Data Flow

The architecture is designed to keep the UI responsive by offloading heavy computations (like spreadsheet updates and database writes) to a separate process or worker.

```mermaid
graph TD
    subgraph "Frontend Process (Renderer/Main Thread)"
        UI["React UI (@actual-app/web)"]
        REDUX["Redux State (#redux)"]
        SPREADSHEET_UI["Spreadsheet Provider (#spreadsheet)"]
    end

    subgraph "Backend Process (Worker/Node Process)"
        CORE["Core Logic (@actual-app/core)"]
        SQL["SQLite (better-sqlite3 / sql.js)"]
        SYNC["Sync Engine (#server/sync)"]
        RULES["Rules Engine (#server/rules)"]
    end

    UI <-->|"Message Passing (IPC / PostMessage)"| CORE
    CORE <--> SQL
    CORE <--> SYNC
    CORE <--> RULES
    SYNC <-->|"HTTPS / CRDT Messages"| REMOTE["Sync Server (@actual-app/sync-server)"]
```

Sources: [packages/desktop-client/package.json:18-27](), [packages/loot-core/package.json:84-89](), [yarn.lock:114-162]()

## Build & Development Scripts

The monorepo uses `lage` for task orchestration and `vite` for bundling [package.json:36, 79]().

| Task | Command | Description |
|------|---------|-------------|
| **Start Browser** | `yarn start` | Launches the web frontend and a development sync server [package.json:21, 32](). |
| **Start Desktop** | `yarn start:desktop` | Launches Electron with hot-reloading for core and UI [package.json:25-31](). |
| **Build All** | `yarn build` | Runs the full production build pipeline using `lage` [package.json:36](). |
| **Typecheck** | `yarn typecheck` | Runs `tsc` across all packages using project references [package.json:65](). |
| **Lint** | `yarn lint` | Uses `oxlint` and `oxfmt` for fast static analysis and formatting [package.json:60](). |

Sources: [package.json:20-68]()

---

# Page: Installation & Deployment Options

# Installation & Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/actions/setup/action.yml](.github/actions/setup/action.yml)
- [.github/workflows/ai-generated-label.yml](.github/workflows/ai-generated-label.yml)
- [.github/workflows/docker-nightly.yml](.github/workflows/docker-nightly.yml)
- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [.github/workflows/fork-pr-welcome.yml](.github/workflows/fork-pr-welcome.yml)
- [.github/workflows/issues-feature-implemented.yml](.github/workflows/issues-feature-implemented.yml)
- [.nvmrc](.nvmrc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [packages/docs/docs/backup-restore/restore.md](packages/docs/docs/backup-restore/restore.md)
- [packages/docs/docs/contributing/ai-usage-policy.md](packages/docs/docs/contributing/ai-usage-policy.md)
- [packages/docs/docs/contributing/preview-builds.md](packages/docs/docs/contributing/preview-builds.md)
- [packages/docs/docs/install/build-from-source.md](packages/docs/docs/install/build-from-source.md)
- [packages/docs/docs/install/desktop-app.md](packages/docs/docs/install/desktop-app.md)
- [packages/docs/docs/install/docker.md](packages/docs/docs/install/docker.md)
- [packages/docs/docs/install/fly.md](packages/docs/docs/install/fly.md)
- [packages/docs/docs/install/index.md](packages/docs/docs/install/index.md)
- [packages/docs/src/components/DownloadCard.tsx](packages/docs/src/components/DownloadCard.tsx)
- [packages/docs/src/pages/download.md](packages/docs/src/pages/download.md)
- [packages/docs/static/img/backup-restore/restore-close-budget.webp](packages/docs/static/img/backup-restore/restore-close-budget.webp)
- [packages/sync-server/docker/alpine.Dockerfile](packages/sync-server/docker/alpine.Dockerfile)
- [packages/sync-server/docker/ubuntu.Dockerfile](packages/sync-server/docker/ubuntu.Dockerfile)
- [sync-server.Dockerfile](sync-server.Dockerfile)
- [upcoming-release-notes/8597.md](upcoming-release-notes/8597.md)
- [upcoming-release-notes/README.md](upcoming-release-notes/README.md)
- [upcoming-release-notes/docker-depot-size.md](upcoming-release-notes/docker-depot-size.md)

</details>



## Purpose and Scope

This document covers the various methods for installing and deploying Actual Budget. It explains the four primary deployment options (local-only, Docker self-hosted, PikaPods, and Fly.io), the Docker build pipeline, and the development environment setup. Actual is a local-first personal finance tool written in Node.js with a synchronization element to move changes between devices [README.md:7-8]().

## Overview

Actual Budget can be deployed in four distinct configurations, each suited for different use cases and technical expertise levels. The deployment architecture determines which packages from the monorepo are utilized. While a server is not required for core budgeting, it is strongly recommended for features like multi-device sync, mobile access, and bank synchronization.

```mermaid
graph TB
    subgraph "Deployment Options"
        LOCAL["Local-Only App<br/>'desktop-electron'"]
        DOCKER["Docker Self-Hosted<br/>'sync-server' + 'web'"]
        PIKA["PikaPods<br/>Managed Container"]
        FLY["Fly.io<br/>Managed Cloud"]
    end
    
    subgraph "Package Components"
        ELECTRON["'desktop-electron'<br/>Electron wrapper"]
        WEB["'@actual-app/web'<br/>React client"]
        CORE["'loot-core'<br/>Core business logic"]
        SYNC["'@actual-app/sync-server'<br/>Express server"]
    end
    
    subgraph "Data Storage"
        LOCAL_DB["Local SQLite<br/>User's filesystem"]
        SERVER_DB["Server SQLite<br/>'/data' volume"]
        CLOUD["Cloud Storage<br/>Encrypted uploads"]
    end
    
    LOCAL --> ELECTRON
    LOCAL --> WEB
    LOCAL --> CORE
    LOCAL --> LOCAL_DB
    
    DOCKER --> SYNC
    DOCKER --> WEB
    DOCKER --> CORE
    DOCKER --> SERVER_DB
    DOCKER --> CLOUD
    
    PIKA --> SYNC
    PIKA --> WEB
    PIKA --> CORE
    PIKA --> SERVER_DB
    PIKA --> CLOUD
    
    FLY --> SYNC
    FLY --> WEB
    FLY --> CORE
    FLY --> SERVER_DB
    FLY --> CLOUD
```

**Deployment Architecture Overview**

Sources: [README.md:19-28](), [README.md:52-58](), [packages/sync-server/docker/alpine.Dockerfile:39-42]()

## Deployment Options Comparison

| Feature | Local-Only | Docker Self-Hosted | PikaPods | Fly.io |
|---------|-----------|-------------------|----------|---------|
| **Technical Skill Required** | Low | Medium | Low | Medium |
| **Approx. Monthly Cost** | Free | Free (own hardware) | ~$2.00 | ~$1.50 |
| **Multi-Device Sync** | No | Yes | Yes | Yes |
| **Server Required** | No | Yes | Yes (managed) | Yes (managed) |
| **Bank Sync** | No | Yes | Yes | Yes |
| **Automatic Updates** | Manual | Manual | Automatic | Manual |
| **Data Location** | Local filesystem | Your server | PikaPods infrastructure | Fly.io infrastructure |

Sources: [README.md:19-28]()

## Local-Only Deployment

The local-only deployment uses the `desktop-electron` package to provide native desktop applications for Windows, macOS, and Linux. This configuration does not require a server and stores all data locally on the user's filesystem [README.md:26]().

### Architecture

```mermaid
graph LR
    USER["User"]
    APP["'desktop-electron'<br/>Electron App"]
    RENDERER["'@actual-app/web'<br/>React Renderer"]
    MAIN["Electron Main Process"]
    CORE["'loot-core'<br/>Platform layer"]
    DB["SQLite Database<br/>Local filesystem"]
    
    USER --> APP
    APP --> MAIN
    APP --> RENDERER
    RENDERER --> CORE
    MAIN --> CORE
    CORE --> DB
```

**Local-Only App Architecture**

### Package Structure

The local-only deployment packages three core components [README.md:52-58]():
1. **`desktop-electron`**: The Electron wrapper for native integration.
2. **`desktop-client`** (published as `@actual-app/web`): The React UI.
3. **`loot-core`**: The core logic that runs on any platform.

Sources: [README.md:52-58]()

## Docker Self-Hosted Deployment

The Docker deployment provides a self-hosted server that includes the `sync-server`, pre-built web client, and bank integration capabilities.

### Docker Image Variants

Actual Budget maintains several Dockerfile configurations for different environments, primarily using Node 24 [Dockerfile:8](), [sync-server.Dockerfile:1](), [.nvmrc:1]().

| Dockerfile | Base Image | Purpose |
|------------|------------|---------|
| `sync-server.Dockerfile` | `node:24-bookworm` | Standard production build including `tini` [sync-server.Dockerfile:1-76]() |
| `packages/sync-server/docker/alpine.Dockerfile` | `alpine:3.23` | Lightweight Alpine-based production build using `nodejs` and `tini` [packages/sync-server/docker/alpine.Dockerfile:1-55]() |
| `packages/sync-server/docker/ubuntu.Dockerfile` | `node:24-bookworm` | Debian-based production build [packages/sync-server/docker/ubuntu.Dockerfile:1-55]() |
| `Dockerfile` | `node:24-bookworm` | Used for the development container [Dockerfile:8-12]() |

### Docker Build Pipeline

The production Docker build (specifically `sync-server.Dockerfile`) uses a multi-stage process:
1. **`deps` stage**: Installs system dependencies like `openssl` and runs `yarn install` [sync-server.Dockerfile:1-23]().
2. **`builder` stage**: Copies all packages, seeds a throwaway git repo for `lage` task hashing, and runs `yarn build:server` [sync-server.Dockerfile:25-41]().
3. **`prod` stage**: Copies only the built `node_modules`, the `sync-server` build artifacts, and the `desktop-client` build into the final image [sync-server.Dockerfile:53-76]().

```mermaid
graph TD
    subgraph "sync-server.Dockerfile Pipeline"
        STAGE1["'deps' Stage<br/>yarn install"]
        STAGE2["'builder' Stage<br/>yarn build:server"]
        STAGE3["'prod' Stage<br/>node build/app.js"]
        
        STAGE1 --> STAGE2
        STAGE2 --> STAGE3
    end
    
    subgraph "Runtime Entities"
        APP_JS["'build/app.js'<br/>Entry point"]
        DATA_VOL["'/data'<br/>Persistent Volume"]
        TINI["'/usr/bin/tini'<br/>Init process"]
    end
    
    STAGE3 --> TINI
    TINI --> APP_JS
    APP_JS --> DATA_VOL
```

**Docker Production Build Flow**

Sources: [sync-server.Dockerfile:1-76](), [packages/sync-server/docker/alpine.Dockerfile:29-55](), [.github/workflows/docker-release.yml:87-88]()

## Managed Cloud Hosting

### PikaPods
Recommended for non-technical users. It provides one-click deployment for approximately $2.00/month [README.md:23]().

### Fly.io
Managed hosting for approximately $1.50/month [README.md:24](). It offers cloud hosting for users willing to manage their own Fly application instances.

Sources: [README.md:23-24]()

## Development Environment

The development environment is containerized to ensure consistency across contributors.

### Container Configuration
- **Base Image**: `node:24-bookworm` [Dockerfile:8]().
- **Service**: `actual-development` defined in `docker-compose.yml` [docker-compose.yml:8]().
- **Ports**: Maps `3001:3001` for the development server [docker-compose.yml:14]().
- **Volumes**: Mounts the local directory to `/app` in the container [docker-compose.yml:16]().
- **Entrypoint**: Runs `sh ./bin/docker-start` [Dockerfile:11]().

```mermaid
graph LR
    HOST["Host Machine"]
    DOCKER_C["'actual-development'<br/>Container"]
    BIN_START["'./bin/docker-start'<br/>Startup Script"]
    PORT_MAP["Port 3001"]
    
    HOST -- "Mounts ." --> DOCKER_C
    DOCKER_C -- "Executes" --> BIN_START
    DOCKER_C -- "Exposes" --> PORT_MAP
```

**Development Container Setup**

Sources: [Dockerfile:1-12](), [docker-compose.yml:1-18]()

## Automated Build Streams

Actual uses GitHub Actions to automate various build and deployment tasks:
- **Nightly Docker**: Images are built for every push to `master` and tagged as `nightly` or `edge` [.github/workflows/docker-nightly.yml:3-31](). These are built for both `ubuntu` and `alpine` variants [.github/workflows/docker-nightly.yml:40]().
- **Stable Docker**: Built for every new version tag (e.g., `v*.*.*`) and pushed to Docker Hub and GHCR [.github/workflows/docker-release.yml:4-25]().
- **CI Setup**: A shared composite action handles Node 24 installation, Yarn caching, and translation downloads [.github/actions/setup/action.yml:1-79]().

Sources: [.github/workflows/docker-nightly.yml:1-118](), [.github/workflows/docker-release.yml:1-145](), [.github/actions/setup/action.yml:1-79]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/api/methods.test.ts](packages/api/methods.test.ts)
- [packages/api/methods.ts](packages/api/methods.ts)
- [packages/api/models.ts](packages/api/models.ts)
- [packages/desktop-client/e2e/data/ynab5-demo-budget.json](packages/desktop-client/e2e/data/ynab5-demo-budget.json)
- [packages/desktop-client/src/components/banksync/EditSyncAccount.tsx](packages/desktop-client/src/components/banksync/EditSyncAccount.tsx)
- [packages/desktop-client/src/components/banksync/FieldMapping.tsx](packages/desktop-client/src/components/banksync/FieldMapping.tsx)
- [packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.test.ts](packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.test.ts)
- [packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.tsx](packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.tsx)
- [packages/docs/docs/api/reference.md](packages/docs/docs/api/reference.md)
- [packages/loot-core/src/server/accounts/link.ts](packages/loot-core/src/server/accounts/link.ts)
- [packages/loot-core/src/server/accounts/sync.test.ts](packages/loot-core/src/server/accounts/sync.test.ts)
- [packages/loot-core/src/server/accounts/sync.ts](packages/loot-core/src/server/accounts/sync.ts)
- [packages/loot-core/src/server/api-models.ts](packages/loot-core/src/server/api-models.ts)
- [packages/loot-core/src/server/api.test.ts](packages/loot-core/src/server/api.test.ts)
- [packages/loot-core/src/server/api.ts](packages/loot-core/src/server/api.ts)
- [packages/loot-core/src/server/budgetfiles/app.ts](packages/loot-core/src/server/budgetfiles/app.ts)
- [packages/loot-core/src/server/budgetfiles/backups.ts](packages/loot-core/src/server/budgetfiles/backups.ts)
- [packages/loot-core/src/server/importers/ynab4.ts](packages/loot-core/src/server/importers/ynab4.ts)
- [packages/loot-core/src/server/importers/ynab5-types.ts](packages/loot-core/src/server/importers/ynab5-types.ts)
- [packages/loot-core/src/server/importers/ynab5.test.ts](packages/loot-core/src/server/importers/ynab5.test.ts)
- [packages/loot-core/src/server/importers/ynab5.ts](packages/loot-core/src/server/importers/ynab5.ts)
- [packages/loot-core/src/server/main.ts](packages/loot-core/src/server/main.ts)
- [packages/loot-core/src/server/server-config.ts](packages/loot-core/src/server/server-config.ts)
- [packages/loot-core/src/types/api-handlers.ts](packages/loot-core/src/types/api-handlers.ts)
- [packages/sync-server/src/app-pluggyai/app-pluggyai.js](packages/sync-server/src/app-pluggyai/app-pluggyai.js)
- [packages/sync-server/src/app-pluggyai/pluggyai-service.js](packages/sync-server/src/app-pluggyai/pluggyai-service.js)

</details>



This document explains the overall system architecture of Actual, including its local-first design philosophy, package organization, and core communication patterns. It provides a high-level view of how the major components interact and how data flows through the system.

For detailed information about specific subsystems, see:
- Handler registry and application initialization: [Server Core & Handler System](#2.1)
- API communication patterns and mutation handling: [API Layer & Client Communication](#2.2)
- CRDT-based synchronization: [Synchronization & Cloud Storage](#2.3)
- Database abstraction and operations: [Database Layer & Operations](#2.5)
- Message-based undo/redo: [Undo/Redo System](#2.6)

## Monorepo Package Structure

Actual uses a Yarn workspaces monorepo containing several primary packages. The `loot-core` package serves as the central business logic layer, consumed by all client applications and the sync server.

**Package Organization**

```mermaid
graph TB
    subgraph "Client Applications"
        Web["@actual-app/web<br/>React UI"]
        Desktop["desktop-electron<br/>Electron wrapper"]
        API_PKG["@actual-app/api<br/>Node.js API package"]
    end
    
    subgraph "Core Business Logic"
        LootCore["loot-core<br/>Platform-agnostic logic<br/>src/server/main.ts"]
        CRDT["@actual-app/crdt<br/>Merkle clock + protocol buffers"]
    end
    
    subgraph "Backend Services"
        SyncServer["@actual-app/sync-server<br/>Sync + bank integration"]
    end
    
    Web --> LootCore
    Desktop --> Web
    Desktop --> SyncServer
    API_PKG --> LootCore
    LootCore --> CRDT
    SyncServer --> CRDT
    
    style LootCore fill:none
    style CRDT fill:none
```

**Sources:** [packages/loot-core/src/server/main.ts:1-43](), [packages/api/methods.ts:1-21]()

## Local-First Architecture

Actual implements a **local-first architecture** where the complete application logic and data reside on the client. The optional sync server exists solely for multi-device synchronization and bank integration, not as a required backend service.

**Core Architectural Principles**

```mermaid
graph LR
    subgraph "Client-Side (loot-core)"
        DB["SQLite Database<br/>packages/loot-core/src/server/db.ts"]
        Logic["Business Logic<br/>src/server/main.ts"]
        API_Layer["API Layer<br/>src/server/api.ts"]
    end
    
    subgraph "Sync Server"
        SyncDB["Server SQLite"]
        BankAPI["Bank Integration<br/>GoCardless/SimpleFin"]
    end
    
    Logic --> DB
    API_Layer --> Logic
    
    DB -.Sync via CRDT.-> SyncDB
    Logic -.Bank sync.-> BankAPI
    
    style DB fill:none
    style Logic fill:none
```

**Sources:** [packages/loot-core/src/server/main.ts:11-43](), [packages/loot-core/src/server/accounts/sync.ts:105-213]()

### Database Implementation Strategy

The system uses different SQLite implementations based on the execution environment. The database abstraction layer provides a unified interface across these implementations:

- **Browser:** `sql.js` with `absurd-sql` for IndexedDB persistence.
- **Node.js/Electron/API:** `better-sqlite3` for native SQLite.

**Sources:** [packages/loot-core/src/server/main.ts:6-6](), [packages/loot-core/src/server/main.ts:188-188]()

## Handler-Based Communication Pattern

All operations in Actual flow through a **handler registry pattern**. Handlers are asynchronous functions registered in a central `handlers` object, invoked via the `runHandler()` function.

**Handler System Architecture**

```mermaid
graph TB
    subgraph "Client Layer"
        ClientCall["send('api/load-budget', args)"]
    end
    
    subgraph "Connection Layer"
        Connection["#platform/server/connection<br/>init()"]
    end
    
    subgraph "Handler Registry (main.ts)"
        HandlersObj["handlers: Handlers<br/>Line 50"]
        RunHandler["runHandler(handler, args)"]
    end
    
    subgraph "Implementation Apps"
        AccountsApp["accounts/app.ts"]
        BudgetApp["budget/app.ts"]
        SyncApp["sync/app.ts"]
    end
    
    ClientCall --> Connection
    Connection --> HandlersObj
    HandlersObj --> RunHandler
    RunHandler --> AccountsApp
    RunHandler --> BudgetApp
    RunHandler --> SyncApp
    
    style HandlersObj fill:none
    style RunHandler fill:none
```

**Sources:** [packages/loot-core/src/server/main.ts:50-153](), [packages/loot-core/src/server/mutators.ts:27-27]()

### Handler Registration Process

Handlers are registered through a modular app composition pattern:

1. **Core handlers** (undo, redo, query) are defined directly in `main.ts` [packages/loot-core/src/server/main.ts:52-95]().
2. **API handlers** are installed via `installAPI(handlers)` [packages/loot-core/src/server/main.ts:127-127]().
3. **Module handlers** are combined from specialized sub-apps (e.g., `authApp`, `budgetApp`, `transactionsApp`) using `app.combine(...)` [packages/loot-core/src/server/main.ts:131-153]().

**Sources:** [packages/loot-core/src/server/main.ts:50-153](), [packages/loot-core/src/server/api.ts:86-86]()

## Data Flow Architecture

All data modifications flow through a mutation context that ensures consistency and triggers synchronization.

### Mutation Context System

Two wrapper patterns control database modifications:

1.  **`mutator()` wrapper**: Used for core operations that support undo/redo. It wraps functions to track changes and manage the undo history [packages/loot-core/src/server/main.ts:52-58]().
2.  **`withMutation()` wrapper**: Used specifically in API handlers. It disables undo (`undoDisabled: true`) and triggers a `sync-event` to notify other connected clients (like the UI) when data changes [packages/loot-core/src/server/api.ts:57-84]().

**Sources:** [packages/loot-core/src/server/api.ts:57-84](), [packages/loot-core/src/server/main.ts:52-58]()

## Application Initialization

The system provides two initialization paths for different use cases.

### `initApp()` - Client Mode
Used by browser and Electron applications to initialize with full UI and connection support. It initializes SQLite, sets up document directories, loads encryption keys, and starts the connection listener [packages/loot-core/src/server/main.ts:187-228]().

### `init()` - Headless/API Mode
Used by the programmatic API. It allows configuring the data directory and server URL directly via an `InitConfig` object [packages/loot-core/src/server/main.ts:255-279]().

**Sources:** [packages/loot-core/src/server/main.ts:187-279](), [packages/api/methods.ts:38-40]()

## Programmatic API Surface

The `@actual-app/api` package provides a high-level wrapper around the handler system, allowing Node.js and browser scripts to interact with Actual budgets.

| Method | Description | Source |
|--------|-------------|--------|
| `loadBudget` | Opens a local budget file by ID | [packages/api/methods.ts:38-40]() |
| `downloadBudget` | Downloads a budget from the sync server | [packages/api/methods.ts:42-47]() |
| `aqlQuery` | Runs an Actual Query Language (AQL) query | [packages/api/methods.ts:135-137]() |
| `addTransactions` | Adds transactions to a specific account | [packages/api/methods.ts:163-177]() |
| `batchBudgetUpdates` | Batches multiple budget operations for performance | [packages/api/methods.ts:118-125]() |

**Sources:** [packages/api/methods.ts:1-260](), [packages/loot-core/src/server/api.ts:129-242]()

---

# Page: Server Core & Handler System

# Server Core & Handler System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/api/browser-worker.ts](packages/api/browser-worker.ts)
- [packages/api/e2e/browser.test.ts](packages/api/e2e/browser.test.ts)
- [packages/desktop-client/src/components/banksync/EditSyncAccount.tsx](packages/desktop-client/src/components/banksync/EditSyncAccount.tsx)
- [packages/desktop-client/src/components/banksync/FieldMapping.tsx](packages/desktop-client/src/components/banksync/FieldMapping.tsx)
- [packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.test.ts](packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.test.ts)
- [packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.tsx](packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.tsx)
- [packages/loot-core/src/platform/client/connection/index-types.ts](packages/loot-core/src/platform/client/connection/index-types.ts)
- [packages/loot-core/src/platform/server/connection/errors.ts](packages/loot-core/src/platform/server/connection/errors.ts)
- [packages/loot-core/src/platform/server/connection/index.electron.ts](packages/loot-core/src/platform/server/connection/index.electron.ts)
- [packages/loot-core/src/platform/server/connection/index.ts](packages/loot-core/src/platform/server/connection/index.ts)
- [packages/loot-core/src/platform/server/connection/shared.test.ts](packages/loot-core/src/platform/server/connection/shared.test.ts)
- [packages/loot-core/src/platform/server/connection/shared.ts](packages/loot-core/src/platform/server/connection/shared.ts)
- [packages/loot-core/src/platform/server/fs/index.test.ts](packages/loot-core/src/platform/server/fs/index.test.ts)
- [packages/loot-core/src/platform/server/fs/index.ts](packages/loot-core/src/platform/server/fs/index.ts)
- [packages/loot-core/src/server/accounts/link.ts](packages/loot-core/src/server/accounts/link.ts)
- [packages/loot-core/src/server/accounts/sync.test.ts](packages/loot-core/src/server/accounts/sync.test.ts)
- [packages/loot-core/src/server/accounts/sync.ts](packages/loot-core/src/server/accounts/sync.ts)
- [packages/loot-core/src/server/errors.ts](packages/loot-core/src/server/errors.ts)
- [packages/loot-core/src/server/main.ts](packages/loot-core/src/server/main.ts)
- [packages/loot-core/src/server/post.test.ts](packages/loot-core/src/server/post.test.ts)
- [packages/loot-core/src/server/post.ts](packages/loot-core/src/server/post.ts)
- [packages/loot-core/src/server/server-config.ts](packages/loot-core/src/server/server-config.ts)
- [packages/sync-server/src/app-pluggyai/app-pluggyai.js](packages/sync-server/src/app-pluggyai/app-pluggyai.js)
- [packages/sync-server/src/app-pluggyai/pluggyai-service.js](packages/sync-server/src/app-pluggyai/pluggyai-service.js)

</details>



The Server Core & Handler System is the orchestration layer of Actual Budget, primarily implemented in `main.ts`. It provides a handler registry pattern that routes all requests, manages application initialization, and bridges communication between the frontend and backend processes. This system serves as the entry point for both the desktop Electron application and the API-based usage.

## Overview

The Server Core & Handler System is centered around `packages/loot-core/src/server/main.ts` and performs three primary functions:

1.  **Handler Registry** - Combines handlers from multiple modules into a unified `handlers` object.
2.  **Application Initialization** - Provides `initApp()` for desktop and `init()` for API usage.
3.  **Connection Management** - Sets up the communication channel (IPC or WebWorker) between the client and server.

### System Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        Desktop["Desktop App\n(Electron)"] -->|calls| InitApp["initApp()"]
        APIUsage["API Usage\n(@actual-app/api)"] -->|calls| Init["init()"]
    end
    
    subgraph "main.ts Orchestration"
        InitApp -->|initializes| Core["Core Systems\n(sqlite, asyncStorage, fs)"]
        Init -->|initializes| Core
        
        Core -->|sets up| HandlerRegistry["Handler Registry\n(handlers object)"]
        
        HandlerRegistry -->|combines| BuiltIn["Built-in Handlers\nundo, redo, query"]
        HandlerRegistry -->|installs| APIHandlers["API Handlers\ninstallAPI()"]
        HandlerRegistry -->|merges| ModuleApps["Module Apps\napp.combine()"]
        
        ModuleApps -.->|includes| AccountsApp["accountsApp"]
        ModuleApps -.->|includes| BudgetApp["budgetApp"]
        ModuleApps -.->|includes| TransactionsApp["transactionsApp"]
        ModuleApps -.->|includes| SyncApp["syncApp"]
    end
    
    subgraph "Communication Layer"
        InitApp -->|calls| ConnInit["connection.init()"]
        ConnInit -->|listens on| ParentPort["process.parentPort\n(Electron IPC)"]
        ParentPort -->|dispatches to| HandlerRegistry
    end
```

Sources: [packages/loot-core/src/server/main.ts:187-228](), [packages/loot-core/src/platform/server/connection/index.electron.ts:10-15](), [packages/loot-core/src/server/main.ts:131-153]()

## Handler Registry Pattern

The handler registry pattern in `main.ts` provides a centralized routing mechanism for all backend operations. Handlers are functions registered by name in the `handlers` object, which acts as a unified interface to the entire backend.

### Handler Object Structure

The `handlers` object is progressively populated through built-in definitions, the API installation layer, and modular sub-apps.

```mermaid
flowchart LR
    subgraph "Handler Sources"
        BuiltIn["Built-in Handlers\n(main.ts:52-125)"]
        APILayer["API Handlers\n(installAPI)"]
        ModuleApps["Module Apps\n(app.combine)"]
    end
    
    BuiltIn -->|define| HandlersObj["handlers object\n(export let handlers)"]
    APILayer -->|installAPI\n(line 127)| HandlersObj
    ModuleApps -->|app.combine\n(lines 131-153)| AppHandlers["app.handlers"]
    
    AppHandlers -->|assigned to\n(line 130)| HandlersObj
    
    HandlersObj -->|exported as| Handlers["Handlers type\n(typed interface)"]
```

The registry initialization sequence:
1.  **Declaration**: Initialized as an empty object typed with the `Handlers` interface [packages/loot-core/src/server/main.ts:50]().
2.  **Built-in Handlers**: Direct registration of core functions like `undo`, `redo`, and `query` [packages/loot-core/src/server/main.ts:52-73]().
3.  **API Installation**: `installAPI` wraps the handlers to provide external-facing endpoints [packages/loot-core/src/server/main.ts:127]().
4.  **Module Integration**: Modular sub-applications are combined into the main app [packages/loot-core/src/server/main.ts:131-153]().

### Module App Combination

The `app.combine()` method merges handlers from separate modules into the unified registry. This modularity allows different domains to maintain their own logic while sharing a common dispatch system.

| Module App | Purpose | Source |
| :--- | :--- | :--- |
| `accountsApp` | Account management and bank sync | [packages/loot-core/src/server/accounts/app.ts]() |
| `budgetApp` | Budgeting, categories, and cleanup | [packages/loot-core/src/server/budget/app.ts]() |
| `syncApp` | CRDT synchronization and server comms | [packages/loot-core/src/server/sync/app.ts]() |
| `transactionsApp` | Transaction CRUD and reconciliation | [packages/loot-core/src/server/transactions/app.ts]() |
| `encryptionApp` | Key management and file encryption | [packages/loot-core/src/server/encryption/app.ts]() |

Sources: [packages/loot-core/src/server/main.ts:11-42](), [packages/loot-core/src/server/main.ts:131-153]()

## Handler Execution and Wrappers

Handlers are rarely raw functions; they are typically wrapped to provide database transaction safety and undo/redo capabilities.

### The mutator() Wrapper

The `mutator()` wrapper marks a handler as a "mutating" operation. This informs the `runHandler` system to execute the function within a sequential queue.

```mermaid
sequenceDiagram
    participant Conn as "connection/index.ts"
    participant Run as "runHandler()"
    participant Mut as "mutator() wrapper"
    participant Func as "Actual Handler Function"
    
    Conn->>Run: invoke handler 'undo'
    Run->>Mut: check isMutating(handler)
    Mut->>Func: execute undo()
    Func-->>Mut: return result
    Mut-->>Run: return result
    Run-->>Conn: postMessage({type: 'reply', mutated: true})
```

Key behaviors of `runHandler`:
*   **Mutation Detection**: Uses `isMutating()` to flag responses so the client knows if state has changed [packages/loot-core/src/platform/server/connection/index.electron.ts:25-26]().
*   **Error Handling**: Catches native errors and transforms them into serialized error replies via `postErrorReply` [packages/loot-core/src/platform/server/connection/index.electron.ts:31-35]().

Sources: [packages/loot-core/src/server/mutators.ts:1-118](), [packages/loot-core/src/platform/server/connection/index.electron.ts:15-46]()

## Application Initialization

### initApp() - Desktop Initialization

Used by the Electron main process to prepare the environment for the desktop client.

1.  **Platform Abstraction**: Initializes `sqlite`, `asyncStorage`, and `fs` [packages/loot-core/src/server/main.ts:188-190]().
2.  **Filesystem**: Sets up the documents directory (defaulting to `ACTUAL_DOCUMENT_DIR/Actual`) [packages/loot-core/src/server/main.ts:155-185]().
3.  **Encryption**: Loads encryption keys from storage into the server's memory via `encryption.loadKey` [packages/loot-core/src/server/main.ts:193-208]().
4.  **Connection**: Establishes the IPC socket connection for the frontend [packages/loot-core/src/server/main.ts:217]().

### Server Configuration

The core manages server URLs for various services (Sync, GoCardless, SimpleFin, etc.) through `server-config.ts`.

| Service | Config Property |
| :--- | :--- |
| Main Server | `BASE_SERVER` |
| Sync Service | `SYNC_SERVER` |
| GoCardless | `GOCARDLESS_SERVER` |
| SimpleFin | `SIMPLEFIN_SERVER` |

Sources: [packages/loot-core/src/server/server-config.ts:4-13](), [packages/loot-core/src/server/main.ts:210-215]()

## Bank Synchronization Logic

The server core manages the complex workflow of downloading and reconciling transactions from various aggregators.

### Reconciliation Workflow

The `reconcileTransactions` function in `sync.ts` is responsible for matching imported data against existing database records.

*   **Duplicate Prevention**: It checks `imported_id` and existing transaction hashes to avoid double-entry [packages/loot-core/src/server/accounts/sync.ts:141-156]().
*   **Field Mapping**: Users can customize how bank fields map to Actual's internal fields (e.g., mapping `payeeName` to the `payee` field) [packages/desktop-client/src/components/banksync/EditSyncAccount.tsx:52-76]().

### Aggregator Integration

Aggregator-specific logic is modularized. For example, `pluggyai-service.js` handles communication with the Pluggy.ai service, while `sync.ts` manages the high-level flow for GoCardless and SimpleFin.

```mermaid
graph LR
    Sync["sync.ts\ndownloadTransactions"] -->|POST /transactions| GC["GOCARDLESS_SERVER"]
    Sync -->|POST /transactions| SF["SIMPLEFIN_SERVER"]
    Sync -->|POST /transactions| PL["PLUGGYAI_SERVER"]
    
    PL -->|invokes| PluggySvc["pluggyai-service.js"]
```

Sources: [packages/loot-core/src/server/accounts/sync.ts:105-187](), [packages/sync-server/src/app-pluggyai/app-pluggyai.js:128-168](), [packages/desktop-client/src/components/banksync/EditSyncAccount.tsx:36-105]()

---

# Page: API Layer & Client Communication

# API Layer & Client Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/api/methods.test.ts](packages/api/methods.test.ts)
- [packages/api/methods.ts](packages/api/methods.ts)
- [packages/api/models.ts](packages/api/models.ts)
- [packages/desktop-client/e2e/data/ynab5-demo-budget.json](packages/desktop-client/e2e/data/ynab5-demo-budget.json)
- [packages/desktop-client/src/browser-preload.js](packages/desktop-client/src/browser-preload.js)
- [packages/desktop-client/src/components/manager/subscribe/OpenIdCallback.ts](packages/desktop-client/src/components/manager/subscribe/OpenIdCallback.ts)
- [packages/desktop-client/src/shared-browser-server.ts](packages/desktop-client/src/shared-browser-server.ts)
- [packages/docs/docs/api/reference.md](packages/docs/docs/api/reference.md)
- [packages/loot-core/src/platform/client/browser-preload/index.ts](packages/loot-core/src/platform/client/browser-preload/index.ts)
- [packages/loot-core/src/platform/client/browser-preload/start.ts](packages/loot-core/src/platform/client/browser-preload/start.ts)
- [packages/loot-core/src/platform/client/browser-preload/worker-bridge.ts](packages/loot-core/src/platform/client/browser-preload/worker-bridge.ts)
- [packages/loot-core/src/platform/client/browser-server/coordinator.test.ts](packages/loot-core/src/platform/client/browser-server/coordinator.test.ts)
- [packages/loot-core/src/platform/client/browser-server/coordinator.ts](packages/loot-core/src/platform/client/browser-server/coordinator.ts)
- [packages/loot-core/src/server/accounts/payees.ts](packages/loot-core/src/server/accounts/payees.ts)
- [packages/loot-core/src/server/api-models.ts](packages/loot-core/src/server/api-models.ts)
- [packages/loot-core/src/server/api.test.ts](packages/loot-core/src/server/api.test.ts)
- [packages/loot-core/src/server/api.ts](packages/loot-core/src/server/api.ts)
- [packages/loot-core/src/server/budgetfiles/app.ts](packages/loot-core/src/server/budgetfiles/app.ts)
- [packages/loot-core/src/server/budgetfiles/backups.ts](packages/loot-core/src/server/budgetfiles/backups.ts)
- [packages/loot-core/src/server/importers/ynab4.ts](packages/loot-core/src/server/importers/ynab4.ts)
- [packages/loot-core/src/server/importers/ynab5-types.ts](packages/loot-core/src/server/importers/ynab5-types.ts)
- [packages/loot-core/src/server/importers/ynab5.test.ts](packages/loot-core/src/server/importers/ynab5.test.ts)
- [packages/loot-core/src/server/importers/ynab5.ts](packages/loot-core/src/server/importers/ynab5.ts)
- [packages/loot-core/src/shared/environment.ts](packages/loot-core/src/shared/environment.ts)
- [packages/loot-core/src/shared/platform.api.ts](packages/loot-core/src/shared/platform.api.ts)
- [packages/loot-core/src/shared/platform.electron.ts](packages/loot-core/src/shared/platform.electron.ts)
- [packages/loot-core/src/shared/platform.ts](packages/loot-core/src/shared/platform.ts)
- [packages/loot-core/src/types/api-handlers.ts](packages/loot-core/src/types/api-handlers.ts)
- [packages/loot-core/typings/absurd-sql.ts](packages/loot-core/typings/absurd-sql.ts)

</details>



## Purpose and Scope

This document explains how clients communicate with the core business logic in Actual Budget through the API layer. It covers the handler system that routes operations, the `withMutation` wrapper that manages change tracking and notifications, the public `@actual-app/api` package interface, and data transformation between internal and external representations.

For information about the underlying handler registry and modular app architecture, see [Server Core & Handler System (2.1)](). For details on how changes propagate through the CRDT system, see [CRDT System & Conflict Resolution (2.4)](). For synchronization workflows, see [Synchronization & Cloud Storage (2.3)]().

---

## Handler System and API Layer Overview

The API layer sits between client code and the internal handler system, providing mutation tracking, undo capabilities, and sync event notifications. All operations flow through a central handler registry that dispatches to specialized app modules.

### Handler Registry Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        UI["UI Components"]
        API_PKG["@actual-app/api Package<br/>methods.ts"]
    end
    
    subgraph "Communication Bridge"
        SEND["send(name, args)<br/>connection.send"]
        INJECTED["injected.send<br/>override"]
    end
    
    subgraph "Core Handler System"
        MAIN_HANDLERS["handlers object<br/>api.ts:86"]
        API_LAYER["installAPI()<br/>api.ts:998"]
        MUTATOR["runMutator()<br/>mutators.ts"]
    end
    
    subgraph "Handler Categories"
        API_H["API Handlers<br/>api/api-*"]
        SERVER_H["Server Handlers<br/>undo, redo, query"]
        APP_H["App Handlers<br/>budgetApp, accountsApp<br/>transactionsApp, etc."]
    end
    
    UI --> API_PKG
    API_PKG --> SEND
    SEND --> INJECTED
    INJECTED --> MAIN_HANDLERS
    MAIN_HANDLERS --> API_LAYER
    API_LAYER --> MUTATOR
    
    MUTATOR --> API_H
    MUTATOR --> SERVER_H
    MUTATOR --> APP_H
```

**Diagram: Handler System Communication Flow**

Sources: [packages/loot-core/src/server/api.ts:86-1002](), [packages/api/methods.ts:1-267]()

The handler system uses a flat object where keys are handler names and values are handler functions. Handlers are registered from multiple sources:

| Handler Source | Example Handlers | Registration |
|---|---|---|
| **API Handlers** | `api/budget-set-amount`, `api/transactions-add`, `api/accounts-get` | Installed via `installAPI` in [packages/loot-core/src/server/api.ts:86-1002]() |
| **Server Handlers** | `load-budget`, `close-budget`, `sync-budget`, `key-test` | Consumed by API layer in [packages/loot-core/src/server/api.ts:161-240]() |

---

## The `withMutation` Wrapper

The API layer wraps handlers with the `withMutation` function to enable change tracking and sync notifications while typically disabling the undo system for API-driven changes. This ensures that programmatic operations properly notify connected UIs.

### Mutation Wrapper Implementation

```mermaid
graph LR
    subgraph "API Handler Call"
        CALL["handler(...args)"]
    end
    
    subgraph "withMutation Wrapper"
        RUN_MUT["runMutator()"]
        GET_TS["getClock().timestamp"]
        EXEC["Execute handler"]
        QUERY_MSGS["Query messages_crdt<br/>WHERE timestamp > latest"]
        CHECK_CLIENTS["getNumClients() > 1"]
        SEND_SYNC["connection.send('sync-event')"]
    end
    
    CALL --> RUN_MUT
    RUN_MUT --> GET_TS
    GET_TS --> EXEC
    EXEC --> QUERY_MSGS
    QUERY_MSGS --> CHECK_CLIENTS
    CHECK_CLIENTS -->|"Yes"| SEND_SYNC
    CHECK_CLIENTS -->|"No"| RETURN["Return result"]
    SEND_SYNC --> RETURN
```

**Diagram: withMutation Execution Flow**

Sources: [packages/loot-core/src/server/api.ts:57-84]()

The `withMutation` wrapper performs the following operations:

1. **Capture Timestamp**: Records the current CRDT clock timestamp before execution [packages/loot-core/src/server/api.ts:63]().
2. **Execute Handler**: Runs the handler function via `runMutator` with `undoDisabled: true` [packages/loot-core/src/server/api.ts:61-82]().
3. **Query Changes**: Queries the `messages_crdt` table for all datasets (tables) modified during execution [packages/loot-core/src/server/api.ts:66-69]().
4. **Notify Clients**: If multiple clients are connected (e.g., an API script and the Desktop UI), it sends a `sync-event` with the list of modified tables [packages/loot-core/src/server/api.ts:72-77]().

---

## Public API Package

The `@actual-app/api` package provides a type-safe interface for external consumers. It abstracts the underlying IPC or WebSocket communication behind standard async functions.

### API Method Structure

```mermaid
graph TB
    subgraph "Public API (@actual-app/api)"
        METHOD["API Method<br/>e.g., addTransactions()"]
        SEND_CALL["send('api/transactions-add', args)"]
    end
    
    subgraph "API Handlers (loot-core)"
        API_HANDLER["handlers['api/transactions-add']"]
        WITH_MUT["withMutation wrapper"]
        INTERNAL["Internal Handler<br/>addTransactions()"]
    end
    
    METHOD --> SEND_CALL
    SEND_CALL --> API_HANDLER
    API_HANDLER --> WITH_MUT
    WITH_MUT --> INTERNAL
```

**Diagram: Public API to Internal Handler Flow**

Sources: [packages/api/methods.ts:163-177](), [packages/loot-core/src/server/api.ts:504-516]()

### API Categories

The public API is organized into functional categories:

| Category | Key Methods | Purpose |
|---|---|---|
| **Budgets** | `getBudgetMonths`, `getBudgetMonth`, `setBudgetAmount` | Access monthly budget figures and settings [packages/api/methods.ts:139-153]() |
| **Transactions** | `addTransactions`, `importTransactions`, `updateTransaction` | Manage transaction data and imports [packages/api/methods.ts:163-212]() |
| **Accounts** | `getAccounts`, `createAccount`, `closeAccount` | Manage account lifecycle [packages/api/methods.ts:214-254]() |
| **Categories** | `getCategoryGroups`, `createCategoryGroup`, `updateCategory` | Manage budget categories and groups [packages/api/methods.ts:256-267]() |

Sources: [packages/api/methods.ts:1-267](), [packages/loot-core/src/types/api-handlers.ts:36-267]()

---

## Client Communication Patterns

Actual Budget utilizes different communication shims depending on the platform (Electron vs. Browser).

### Browser Communication (Workers)
In a browser environment, the frontend communicates with a backend running in a Web Worker or SharedWorker.

1. **Preload**: The `browser-preload.js` script initializes the backend using `startBrowserBackend` [packages/desktop-client/src/browser-preload.js:44-59]().
2. **Worker Bridge**: A bridge handles the communication between the main thread and the `SharedBrowserServerWorker` [packages/desktop-client/src/browser-preload.js:8-53]().
3. **Platform Shims**: The `send` function is platform-specific, using `postMessage` to communicate with the worker in the browser [packages/api/methods.ts:1]().

### Sync Notification
When data changes on the server (via the API or internal sync), the server pushes events to the client using `connection.send(name, args)` [packages/loot-core/src/server/api.ts:73-76]().

---

## Data Models and Transformations

The API layer acts as a translation boundary, converting internal database entities (which use numeric booleans and specific naming conventions) to cleaner external entities.

### Model Transformation Pattern

```mermaid
graph LR
    subgraph "External API Types"
        API_ACCOUNT["APIAccountEntity<br/>{ offbudget: boolean }"]
        API_CATEGORY["APICategoryEntity<br/>{ group_id: string }"]
    end
    
    subgraph "Model Transformers"
        TO_EXT["toExternal(entity)"]
        FROM_EXT["fromExternal(apiEntity)"]
    end
    
    subgraph "Internal DB Types"
        DB_ACCOUNT["AccountEntity<br/>{ offbudget: 0 | 1 }"]
        DB_CATEGORY["CategoryEntity<br/>{ group: string }"]
    end
    
    DB_ACCOUNT --> TO_EXT
    TO_EXT --> API_ACCOUNT
    API_ACCOUNT --> FROM_EXT
    FROM_EXT --> DB_ACCOUNT
```

**Diagram: Model Transformation Flow**

Sources: [packages/loot-core/src/server/api-models.ts:20-73]()

### Model Definitions

| Model | Transformation Detail | Source |
|---|---|---|
| **accountModel** | Converts internal `0/1` integers to `boolean` for `offbudget` and `closed` | [packages/loot-core/src/server/api-models.ts:23-42]() |
| **categoryModel** | Maps internal `group` field to external `group_id` | [packages/loot-core/src/server/api-models.ts:55-72]() |
| **scheduleModel** | Maps complex internal `_conditions` to flat external fields like `payee`, `account`, and `amount` | [packages/loot-core/src/server/api-models.ts:201-243]() |
| **tagModel** | Handles nullability for `color` and `description` | [packages/loot-core/src/server/api-models.ts:132-144]() |

---

## Import Mode and Batching

For bulk operations, the API provides specialized handlers to manage performance and data integrity.

### Import Mode
The `api/start-import` handler sets a global `IMPORT_MODE` flag and configures the system for bulk ingestion [packages/loot-core/src/server/api.ts:302-316]().
- **Syncing**: Syncing mode is set to `'import'` to prevent partial syncs during the process [packages/loot-core/src/server/api.ts:311]().
- **Finalization**: `api/finish-import` clears caches and reloads the budget to ensure the UI reflects the new data [packages/loot-core/src/server/api.ts:318-333]().

### Batch Budgeting
The `api/batch-budget-start` and `api/batch-budget-end` handlers allow grouping multiple budget changes into a single atomic operation [packages/loot-core/src/server/api.ts:129-159]().
- If in `IMPORT_MODE`, it starts a raw database transaction [packages/loot-core/src/server/api.ts:138]().
- Otherwise, it uses `batchMessages` from the sync layer to group CRDT changes [packages/loot-core/src/server/api.ts:144]().

Sources: [packages/loot-core/src/server/api.ts:128-160](), [packages/loot-core/src/server/api.ts:299-352]()

---

# Page: Synchronization & Cloud Storage

# Synchronization & Cloud Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.oxlintrc.json](.oxlintrc.json)
- [packages/crdt/src/crdt/index.ts](packages/crdt/src/crdt/index.ts)
- [packages/crdt/src/crdt/merkle.test.ts](packages/crdt/src/crdt/merkle.test.ts)
- [packages/crdt/src/crdt/merkle.ts](packages/crdt/src/crdt/merkle.ts)
- [packages/crdt/src/crdt/timestamp.test.ts](packages/crdt/src/crdt/timestamp.test.ts)
- [packages/crdt/src/crdt/timestamp.ts](packages/crdt/src/crdt/timestamp.ts)
- [packages/desktop-client/src/components/reports/index.tsx](packages/desktop-client/src/components/reports/index.tsx)
- [packages/desktop-client/src/components/responsive/index.tsx](packages/desktop-client/src/components/responsive/index.tsx)
- [packages/desktop-client/src/components/util/LoadComponent.tsx](packages/desktop-client/src/components/util/LoadComponent.tsx)
- [packages/eslint-plugin-actual/lib/index.js](packages/eslint-plugin-actual/lib/index.js)
- [packages/eslint-plugin-actual/lib/rules/__tests__/no-extraneous-dependencies.test.js](packages/eslint-plugin-actual/lib/rules/__tests__/no-extraneous-dependencies.test.js)
- [packages/eslint-plugin-actual/lib/rules/no-extraneous-dependencies.js](packages/eslint-plugin-actual/lib/rules/no-extraneous-dependencies.js)
- [packages/loot-core/src/server/budget/statements.ts](packages/loot-core/src/server/budget/statements.ts)
- [packages/loot-core/src/server/cloud-storage.ts](packages/loot-core/src/server/cloud-storage.ts)
- [packages/loot-core/src/server/db/mappings.ts](packages/loot-core/src/server/db/mappings.ts)
- [packages/loot-core/src/server/main.test.ts](packages/loot-core/src/server/main.test.ts)
- [packages/loot-core/src/server/schedules/find-schedules.ts](packages/loot-core/src/server/schedules/find-schedules.ts)
- [packages/loot-core/src/server/sync/encoder.ts](packages/loot-core/src/server/sync/encoder.ts)
- [packages/loot-core/src/server/sync/index.ts](packages/loot-core/src/server/sync/index.ts)
- [packages/loot-core/src/server/sync/make-test-message.ts](packages/loot-core/src/server/sync/make-test-message.ts)
- [packages/loot-core/src/server/sync/migrate.test.ts](packages/loot-core/src/server/sync/migrate.test.ts)
- [packages/loot-core/src/server/sync/migrate.ts](packages/loot-core/src/server/sync/migrate.ts)
- [packages/loot-core/src/server/sync/repair.ts](packages/loot-core/src/server/sync/repair.ts)
- [packages/loot-core/src/server/sync/sync.property.test.ts](packages/loot-core/src/server/sync/sync.property.test.ts)
- [packages/loot-core/src/server/sync/sync.test.ts](packages/loot-core/src/server/sync/sync.test.ts)
- [packages/loot-core/src/server/tests/mockSyncServer.ts](packages/loot-core/src/server/tests/mockSyncServer.ts)
- [packages/loot-core/src/shared/errors.test.ts](packages/loot-core/src/shared/errors.test.ts)
- [packages/loot-core/src/shared/errors.ts](packages/loot-core/src/shared/errors.ts)

</details>



This document details the cloud storage operations, file packaging, encryption, and upload/download workflows used for budget synchronization. For information about the underlying CRDT synchronization mechanism and conflict resolution, see [2.4 CRDT System & Conflict Resolution](). For details on budget file lifecycle and metadata structure, see [7.1 Budget File Operations]().

## Overview

Actual's cloud storage system manages the packaging, encryption, and transmission of budget files to a remote server. The system operates independently of the CRDT sync layer, handling the physical transfer of SQLite databases and metadata while maintaining end-to-end encryption. Budget files are automatically uploaded on a configurable schedule (default: 7 days) and can be manually triggered through the application.

Sources: [packages/loot-core/src/server/cloud-storage.ts:1-30]()

## Cloud Storage Architecture

```mermaid
graph TB
    subgraph "Local Budget File"
        SQLITE["db.sqlite<br/>SQLite Database"]
        META["metadata.json<br/>Budget Metadata"]
        DIR["Budget Directory<br/>fs.getBudgetDir(id)"]
    end
    
    subgraph "Cloud Storage Package"
        ZIP["Budget.zip<br/>safeZip()"]
        ZIP_DB["db.sqlite<br/>(kvcache cleared)"]
        ZIP_META["metadata.json<br/>(resetClock: true)"]
        ENC["Encrypted Package<br/>encryption.encrypt()"]
    end
    
    subgraph "Remote Server"
        SYNC_EP["/upload-user-file<br/>Upload Endpoint"]
        DOWN_EP["/download-user-file<br/>Download Endpoint"]
        FILE_EP["/list-user-files<br/>List Endpoint"]
        KEY_EP["/user-get-key<br/>Key Validation"]
        STORAGE["Cloud File Storage<br/>groupId-based"]
    end
    
    SQLITE --> ZIP_DB
    META --> ZIP_META
    ZIP_DB --> ZIP
    ZIP_META --> ZIP
    ZIP --> ENC
    ENC --> SYNC_EP
    SYNC_EP --> STORAGE
    
    STORAGE --> DOWN_EP
    DOWN_EP --> ENC
    FILE_EP --> STORAGE
    KEY_EP --> STORAGE
```

The cloud storage architecture separates local budget files from their cloud representations through a packaging and encryption layer. Budget files are compressed into zip archives before transmission using `safeZip`, with optional end-to-end encryption applied at the client level via the `encryption` module.

Sources: [packages/loot-core/src/server/cloud-storage.ts:146-211](), [packages/loot-core/src/server/cloud-storage.ts:213-249](), [packages/loot-core/src/server/cloud-storage.ts:281-377]()

## File Format and Packaging

```mermaid
graph LR
    subgraph "exportBuffer Process"
        READ["Read db.sqlite<br/>fs.readFile()"]
        MEMDB["Open in Memory<br/>sqlite.openDatabase()"]
        CLEAR["Clear Cache Tables<br/>DELETE FROM kvcache"]
        EXPORT["Export Binary<br/>sqlite.exportDatabase()"]
        CREATE["Create Zip<br/>safeZip(entries)"]
        ADD_DB["'db.sqlite' entry"]
        ADD_META["'metadata.json' entry"]
        BUFFER["Return Buffer<br/>Buffer.from(zipped)"]
    end
    
    READ --> MEMDB
    MEMDB --> CLEAR
    CLEAR --> EXPORT
    EXPORT --> CREATE
    CREATE --> ADD_DB
    ADD_DB --> ADD_META
    ADD_META --> BUFFER
```

Budget files are packaged into zip archives using the `safeZip` utility. The `exportBuffer()` function performs critical post-processing on the SQLite database before packaging:

1. **Cache Clearing**: The `kvcache` and `kvcache_key` tables are deleted using `sqlite.execQuery` to force new downloads to recalculate all spreadsheet values. This reduces file size and ensures data consistency across clients. [packages/loot-core/src/server/cloud-storage.ts:168-174]()
2. **Clock Marking**: The database is marked as requiring a new Merkle clock by setting `meta.resetClock = true` in `metadata.json`. This ensures that when a new client downloads the file, it establishes a unique node identifier in the CRDT system to prevent timestamp collisions. [packages/loot-core/src/server/cloud-storage.ts:186-187]()
3. **Metadata Inclusion**: The `metadata.json` file contains budget name, currency format, and other preferences that must be preserved across devices.

Sources: [packages/loot-core/src/server/cloud-storage.ts:146-211]()

### Budget File Structure

| Component | Location | Purpose | Cleared on Export |
|-----------|----------|---------|-------------------|
| `db.sqlite` | `{budgetDir}/db.sqlite` | Main SQLite database with transactions, accounts, rules | No |
| `kvcache` table | Inside `db.sqlite` | Spreadsheet calculation cache | **Yes** [packages/loot-core/src/server/cloud-storage.ts:171]() |
| `kvcache_key` table | Inside `db.sqlite` | Cache key mappings | **Yes** [packages/loot-core/src/server/cloud-storage.ts:172]() |
| `metadata.json` | `{budgetDir}/metadata.json` | Budget metadata and preferences | No |

## Encryption & Sync Message Encoding

Actual Budget uses end-to-end encryption for both full budget file backups and individual sync messages (CRDT updates).

### Key Management Flow

1. **Key Creation**: When a user enables encryption, `encryption.createKey(password)` generates a key using PBKDF2 derivation.
2. **Key Storage**: 
   - **Server**: Stores `keyId`, `keySalt`, and `testContent` (encrypted test string) for validation via the `/user-create-key` endpoint. [packages/loot-core/src/server/cloud-storage.ts:128-134]()
   - **Client**: Stores the full key material in `asyncStorage`.
3. **Key Validation**: The `checkKey()` function verifies that the local key matches the server's `encryptKeyId` and can decrypt the `testContent`. [packages/loot-core/src/server/cloud-storage.ts:77-103]()

### Sync Message Encoding

Sync messages are encoded into binary format and optionally encrypted before being sent to the sync server.

```mermaid
graph TD
    subgraph "encoder.encode()"
        MSG["Message Object"]
        PB_MSG["Protobuf Encoding<br/>encoder.encode()"]
        ENC["encryption.encrypt()"]
        ENV["Envelope Wrapper"]
        REQ["Sync Request"]
    end
    
    MSG --> PB_MSG
    PB_MSG -->|If encryptKeyId set| ENC
    ENC --> ENV
    PB_MSG -->|Else| ENV
    ENV --> REQ
    REQ --> RESULT["Binary Payload"]
```

The `encode` function in `encoder.ts` wraps individual CRDT messages. If encryption is enabled, the message content is encrypted using AES-256-GCM before transmission.

Sources: [packages/loot-core/src/server/sync/encoder.ts:1-100]()

## Upload Workflow

The `upload()` function (referenced in `cloud-storage.ts` logic) handles the transfer of local data to the sync server.

### Upload Process Steps

1. **Check cloudFileId**: If the budget is not yet linked to the cloud, it calls `/user-create-file` to obtain a `fileId` and `groupId`. [packages/loot-core/src/server/cloud-storage.ts:251-280]()
2. **Package Data**: Calls `exportBuffer()` to create the zip archive with a cleared cache. [packages/loot-core/src/server/cloud-storage.ts:146-211]()
3. **Encrypt**: If an `encryptKeyId` is present in preferences, the buffer is encrypted via `encryption.encrypt()`.
4. **Post Binary**: The final buffer is sent to the server's `/upload-user-file` endpoint. [packages/loot-core/src/server/cloud-storage.ts:281-377]()

### Upload Triggers

1. **Manual Sync**: User-initiated via the UI.
2. **Automatic Upload**: Triggered every 7 days by default, defined by `UPLOAD_FREQUENCY_IN_DAYS`. [packages/loot-core/src/server/cloud-storage.ts:30]()

## Download Workflow

The `importBuffer` function handles the extraction of downloaded budget files. It verifies the zip integrity, parses `metadata.json`, and writes the files to the local filesystem.

### Download Process Steps

1. **File Retrieval**: Fetch the buffer from the server's `/download-user-file` endpoint.
2. **Unzip**: `importBuffer` uses `safeUnzip` to extract `db.sqlite` and `metadata.json`. [packages/loot-core/src/server/cloud-storage.ts:216]()
3. **Integrity Check**: The function ensures both `db.sqlite` and `metadata.json` are present in the same directory within the archive. [packages/loot-core/src/server/cloud-storage.ts:233-242]()
4. **FileSystem Write**: Extracted files are written to the budget directory. [packages/loot-core/src/server/cloud-storage.ts:244-249]()
5. **Clock Reset**: Because `exportBuffer` sets `resetClock: true`, the first time the downloaded budget is opened, it will generate a new CRDT node ID to prevent clock collisions. [packages/loot-core/src/server/cloud-storage.ts:186-187]()

Sources: [packages/loot-core/src/server/cloud-storage.ts:213-249]()

## Error Handling

Actual uses specialized error classes and formatters to communicate sync and storage issues.

| Error Class / Function | Purpose | Key Reasons |
|------------------------|---------|-------------|
| `SyncError` | Database/Schema failures | `invalid-schema` [packages/loot-core/src/server/sync/index.ts:101-106]() |
| `getDownloadError` | Formatting download failures | `network`, `invalid-zip-file`, `decrypt-failure`, `clock-drift` [packages/loot-core/src/shared/errors.ts:76-126]() |
| `getSyncError` | Formatting sync failures | `out-of-sync-migrations`, `budget-not-found`, `clock-drift` [packages/loot-core/src/shared/errors.ts:141-153]() |
| `checkHTTPStatus` | Handling HTTP status codes | `403` (token-expired) triggers token removal [packages/loot-core/src/server/cloud-storage.ts:49-69]() |

### Clock Drift
If the device time differs significantly from the server time, sync will fail with a `clock-drift` error. This is critical because the CRDT system relies on monotonically increasing timestamps for conflict resolution. [packages/loot-core/src/shared/errors.ts:115-116](), [packages/loot-core/src/shared/errors.ts:148-149]()

Sources: [packages/loot-core/src/server/cloud-storage.ts:1-377](), [packages/loot-core/src/server/sync/index.ts:1-150](), [packages/loot-core/src/shared/errors.ts:1-169]()

---

# Page: CRDT System & Conflict Resolution

# CRDT System & Conflict Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.oxlintrc.json](.oxlintrc.json)
- [packages/crdt/src/crdt/index.ts](packages/crdt/src/crdt/index.ts)
- [packages/crdt/src/crdt/merkle.test.ts](packages/crdt/src/crdt/merkle.test.ts)
- [packages/crdt/src/crdt/merkle.ts](packages/crdt/src/crdt/merkle.ts)
- [packages/crdt/src/crdt/timestamp.test.ts](packages/crdt/src/crdt/timestamp.test.ts)
- [packages/crdt/src/crdt/timestamp.ts](packages/crdt/src/crdt/timestamp.ts)
- [packages/desktop-client/src/components/reports/index.tsx](packages/desktop-client/src/components/reports/index.tsx)
- [packages/desktop-client/src/components/responsive/index.tsx](packages/desktop-client/src/components/responsive/index.tsx)
- [packages/desktop-client/src/components/util/LoadComponent.tsx](packages/desktop-client/src/components/util/LoadComponent.tsx)
- [packages/eslint-plugin-actual/lib/index.js](packages/eslint-plugin-actual/lib/index.js)
- [packages/eslint-plugin-actual/lib/rules/__tests__/no-extraneous-dependencies.test.js](packages/eslint-plugin-actual/lib/rules/__tests__/no-extraneous-dependencies.test.js)
- [packages/eslint-plugin-actual/lib/rules/no-extraneous-dependencies.js](packages/eslint-plugin-actual/lib/rules/no-extraneous-dependencies.js)
- [packages/loot-core/src/server/budget/statements.ts](packages/loot-core/src/server/budget/statements.ts)
- [packages/loot-core/src/server/cloud-storage.ts](packages/loot-core/src/server/cloud-storage.ts)
- [packages/loot-core/src/server/db/mappings.ts](packages/loot-core/src/server/db/mappings.ts)
- [packages/loot-core/src/server/main.test.ts](packages/loot-core/src/server/main.test.ts)
- [packages/loot-core/src/server/schedules/find-schedules.ts](packages/loot-core/src/server/schedules/find-schedules.ts)
- [packages/loot-core/src/server/sync/encoder.ts](packages/loot-core/src/server/sync/encoder.ts)
- [packages/loot-core/src/server/sync/index.ts](packages/loot-core/src/server/sync/index.ts)
- [packages/loot-core/src/server/sync/make-test-message.ts](packages/loot-core/src/server/sync/make-test-message.ts)
- [packages/loot-core/src/server/sync/migrate.test.ts](packages/loot-core/src/server/sync/migrate.test.ts)
- [packages/loot-core/src/server/sync/migrate.ts](packages/loot-core/src/server/sync/migrate.ts)
- [packages/loot-core/src/server/sync/repair.ts](packages/loot-core/src/server/sync/repair.ts)
- [packages/loot-core/src/server/sync/sync.property.test.ts](packages/loot-core/src/server/sync/sync.property.test.ts)
- [packages/loot-core/src/server/sync/sync.test.ts](packages/loot-core/src/server/sync/sync.test.ts)
- [packages/loot-core/src/server/tests/mockSyncServer.ts](packages/loot-core/src/server/tests/mockSyncServer.ts)
- [packages/loot-core/src/shared/errors.test.ts](packages/loot-core/src/shared/errors.test.ts)
- [packages/loot-core/src/shared/errors.ts](packages/loot-core/src/shared/errors.ts)

</details>



## Purpose
This document explains the Conflict-free Replicated Data Type (CRDT) system that enables Actual Budget's local-first synchronization architecture. The CRDT layer sits between the database and synchronization system, generating and processing change messages that can be safely merged across multiple clients without coordination.

---

## CRDT Architecture Overview

Actual Budget uses a message-based CRDT implementation where database mutations generate timestamped messages. The system uses a **Merkle Clock** (hybrid logical clock) to establish causal ordering and a **Last-Write-Wins** strategy to resolve conflicts.

```mermaid
graph TB
    subgraph "Application Layer"
        MUT["Database Mutations<br/>runMutator()"]
    end
    
    subgraph "@actual-app/crdt Package"
        CLK["Merkle Clock<br/>getClock()"]
        CID["Client ID<br/>makeClientId()"]
        TMR["Merkle Tree<br/>merkle.insert() / merkle.diff()"]
        TS["Timestamp Class<br/>Timestamp.send() / Timestamp.recv()"]
    end
    
    subgraph "Storage Layer"
        MSGS_TBL["messages_crdt table<br/>Metadata & Timestamps"]
        CLK_TBL["messages_clock table<br/>Serialized clock state"]
    end
    
    subgraph "Sync System"
        ENCODER["encoder.ts<br/>Protobuf Encoding"]
        APPLY["applyMessages()<br/>Conflict Resolution"]
        FSYNC["fullSync()<br/>Incremental Sync Loop"]
    end
    
    MUT --> GEN["Message Generation"]
    GEN --> CLK
    CLK --> TS
    TS --> MSGS_TBL
    
    MSGS_TBL --> ENCODER
    ENCODER --> FSYNC
    FSYNC --> APPLY
    APPLY --> MUT
```

**Architecture Diagram: CRDT System Components and Data Flow**

The CRDT package `@actual-app/crdt` provides the core primitives for timestamps and Merkle trees used to detect drift between clients.

Sources: [packages/crdt/src/crdt/timestamp.ts:7-27](), [packages/loot-core/src/server/sync/index.ts:197-223](), [packages/loot-core/src/server/mutators.ts:1-20]()

---

## Merkle Clock & Timestamp System

The CRDT system uses a **Hybrid Unique Logical Clock (HULC)** to assign timestamps to mutations. These timestamps are globally unique and monotonic, accommodating clock drift and regression within a 5-minute threshold [packages/crdt/src/crdt/timestamp.ts:83-86]().

### Timestamp Structure
A timestamp serializes into a 46-character collatable string [packages/crdt/src/crdt/timestamp.ts:21-24]():
`2015-04-24T22:23:42.123Z-1000-0123456789ABCDEF`

| Component | Description | Implementation |
|-----------|-------------|----------------|
| **ISO Date** | System wall time | `new Date().toISOString()` |
| **Counter** | Increments if wall time stutters | 4-digit hex [packages/crdt/src/crdt/timestamp.ts:112]() |
| **Node ID** | Unique identifier for the device | 16-digit hex [packages/crdt/src/crdt/timestamp.ts:113]() |

### Merkle Tree for Drift Detection
The system uses a trinary radix trie (Merkle tree) to represent the set of all timestamps seen by a client [packages/crdt/src/crdt/merkle.ts:15-20]().
- **`merkle.insert`**: Mutates the trie to include a new timestamp hash [packages/crdt/src/crdt/merkle.ts:48-54]().
- **`merkle.diff`**: Finds the exact timestamp where two tries diverge, allowing the sync system to request only missing messages [packages/crdt/src/crdt/merkle.ts:78-135]().

Sources: [packages/crdt/src/crdt/timestamp.ts:94-115](), [packages/crdt/src/crdt/merkle.ts:12-20]()

---

## Message Generation & Conflict Resolution

### Data Serialization
Before being stored or sent, values are serialized into a typed string format:
- `null` -> `0:`
- `number` -> `N:123.45`
- `string` -> `S:text`

Sources: [packages/loot-core/src/server/sync/index.ts:157-167]()

### Last-Write-Wins (LWW)
Actual Budget resolves conflicts at the field level using the `compareMessages` function.

```mermaid
flowchart TD
    MSG_IN["Incoming Message<br/>(dataset, row, column, timestamp)"]
    DB_LOOKUP["Query messages_crdt<br/>WHERE timestamp >= incoming"]
    
    EXIST["Existing message later?"]
    
    WIN["Push to newMessages"]
    OLD["Mark as 'old: true'"]
    
    MSG_IN --> DB_LOOKUP
    DB_LOOKUP --> EXIST
    EXIST -->|No| WIN
    EXIST -->|Yes| OLD
```

**Conflict Resolution Logic in `compareMessages`**

The algorithm checks if a message already exists for that specific `dataset/row/column` with a timestamp greater than or equal to the incoming one [packages/loot-core/src/server/sync/index.ts:205-211](). If the incoming message is older, it is marked as `old` and typically ignored by the database update layer.

Sources: [packages/loot-core/src/server/sync/index.ts:197-223](), [packages/loot-core/src/server/sync/index.ts:80-108]()

---

## Synchronization Workflow

### Message Encoding
Messages are bundled into a `SyncRequest` using Protocol Buffers. If an `encryptKeyId` is present in preferences, the content is encrypted using AES-256-GCM before being sent [packages/loot-core/src/server/sync/encoder.ts:59-77]().

### The Sync Loop (`fullSync`)
The `fullSync` process is a sequential operation that coordinates local and remote changes:
1. **Fetch**: Download messages from the server since the last known timestamp [packages/loot-core/src/server/sync/encoder.ts:43]().
2. **Apply**: Resolve conflicts and update the local SQLite database.
3. **Upload**: Send locally generated messages to the server.
4. **Merkle Check**: Compare the local Merkle trie hash with the server's trie hash [packages/loot-core/src/server/sync/encoder.ts:101](). If they differ, the loop repeats to fetch missing data.

### Schema Mismatch Handling
The system detects if a budget uses a newer database schema than the current client supports by catching `no such column` or `no such table` errors during message application [packages/loot-core/src/shared/errors.ts:57-70](). It returns a clear `invalid-schema` error to prevent data corruption [packages/loot-core/src/shared/errors.ts:141-145]().

Sources: [packages/loot-core/src/server/sync/encoder.ts:32-93](), [packages/loot-core/src/shared/errors.ts:57-70](), [packages/loot-core/src/shared/errors.ts:141-145]()

---

## Technical Integration Table

| Function | File | Purpose |
|----------|------|---------|
| `Timestamp.send()` | `timestamp.ts` | Generates a new monotonic timestamp for local mutations |
| `merkle.diff()` | `merkle.ts` | Identifies the time of divergence between two clients |
| `compareMessages()` | `index.ts` | Core LWW logic comparing incoming timestamps against DB |
| `encode()` | `encoder.ts` | Serializes and optionally encrypts messages for sync |
| `apply()` | `index.ts` | Executes the SQL UPDATE/INSERT for a CRDT message |

Sources: [packages/crdt/src/crdt/timestamp.ts:195-230](), [packages/crdt/src/crdt/merkle.ts:78-135](), [packages/loot-core/src/server/sync/index.ts:197-223](), [packages/loot-core/src/server/sync/encoder.ts:32-93](), [packages/loot-core/src/server/sync/index.ts:80-108]()

---

# Page: Database Layer & Operations

# Database Layer & Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/hooks/usePreviewTransactions.test.ts](packages/desktop-client/src/hooks/usePreviewTransactions.test.ts)
- [packages/desktop-client/src/hooks/usePreviewTransactions.ts](packages/desktop-client/src/hooks/usePreviewTransactions.ts)
- [packages/loot-core/migrations/1783004650757_schedule_sort_order.sql](packages/loot-core/migrations/1783004650757_schedule_sort_order.sql)
- [packages/loot-core/src/platform/server/sqlite/index.electron.ts](packages/loot-core/src/platform/server/sqlite/index.electron.ts)
- [packages/loot-core/src/platform/server/sqlite/index.ts](packages/loot-core/src/platform/server/sqlite/index.ts)
- [packages/loot-core/src/platform/server/sqlite/types.ts](packages/loot-core/src/platform/server/sqlite/types.ts)
- [packages/loot-core/src/server/aql/compiler.test.ts](packages/loot-core/src/server/aql/compiler.test.ts)
- [packages/loot-core/src/server/aql/compiler.ts](packages/loot-core/src/server/aql/compiler.ts)
- [packages/loot-core/src/server/aql/exec.test.ts](packages/loot-core/src/server/aql/exec.test.ts)
- [packages/loot-core/src/server/aql/schema/executors.ts](packages/loot-core/src/server/aql/schema/executors.ts)
- [packages/loot-core/src/server/aql/schema/index.ts](packages/loot-core/src/server/aql/schema/index.ts)
- [packages/loot-core/src/server/db/index.test.ts](packages/loot-core/src/server/db/index.test.ts)
- [packages/loot-core/src/server/db/index.ts](packages/loot-core/src/server/db/index.ts)
- [packages/loot-core/src/server/db/types/index.ts](packages/loot-core/src/server/db/types/index.ts)
- [packages/loot-core/src/server/schedules/app.test.ts](packages/loot-core/src/server/schedules/app.test.ts)
- [packages/loot-core/src/server/schedules/app.ts](packages/loot-core/src/server/schedules/app.ts)
- [packages/loot-core/src/server/update.ts](packages/loot-core/src/server/update.ts)
- [packages/loot-core/src/types/models/schedule.ts](packages/loot-core/src/types/models/schedule.ts)
- [upcoming-release-notes/aql-omit-empty-where.md](upcoming-release-notes/aql-omit-empty-where.md)

</details>



## Purpose and Scope

This document covers the database abstraction layer in Actual's architecture, which provides a unified interface for database operations across different environments. The database layer sits between application logic and SQLite, handling all CRUD operations through CRDT messages to enable synchronization.

For information about CRDT synchronization mechanisms, see [Conflict Resolution (CRDT)](2.4). For server-level orchestration and initialization, see [Server Core & Handler System](2.1).

---

## Database Abstraction Architecture

The database layer provides a platform-agnostic interface to SQLite databases, with different underlying implementations based on the execution environment.

### Platform Mapping Diagram

```mermaid
graph TB
    AppLogic["Application Logic<br/>(budget actions, handlers)"]
    DbInterface["Database Interface<br/>#server/db/index.ts"]
    
    subgraph "Platform Abstraction"
        SqlitePlatform["#platform/server/sqlite"]
    end
    
    subgraph "SQLite Implementations"
        SqlJs["sql.js<br/>(Browser - WASM)"]
        BetterSqlite["better-sqlite3<br/>(Node.js/Electron)"]
    end
    
    subgraph "Storage"
        BrowserStorage["Browser Storage<br/>(absurd-sql)"]
        FileSystem["File System<br/>(db.sqlite)"]
    end
    
    AppLogic --> DbInterface
    DbInterface --> SqlitePlatform
    
    SqlitePlatform -.Browser.-> SqlJs
    SqlitePlatform -.Node/Electron.-> BetterSqlite
    
    SqlJs --> BrowserStorage
    BetterSqlite --> FileSystem
```
**Sources:** [packages/loot-core/src/server/db/index.ts:14-15](), [packages/loot-core/src/platform/server/sqlite/index.electron.ts:1-124]()

The `loot-core` package uses a shimming system (`#platform/server/sqlite`) to swap between `better-sqlite3` in Electron/Node.js and `sql.js` in the browser. In Electron, the system also injects custom SQLite functions like `UNICODE_LOWER`, `UNICODE_UPPER`, and `REGEXP` to ensure consistent behavior across platforms [packages/loot-core/src/platform/server/sqlite/index.electron.ts:114-121]().

---

## Database Lifecycle Management

### Opening and Closing Databases

The lifecycle is managed by `openDatabase` and `closeDatabase` functions which interact with the platform-specific filesystem.

| Function | Purpose | Returns |
|----------|---------|---------|
| `openDatabase(id?)` | Opens database for a specific budget | `Promise<void>` |
| `closeDatabase()` | Closes current database connection | `Promise<void>` |
| `setDatabase(db)` | Sets active database and resets cache | `void` |
| `getDatabase()` | Returns current database instance | `Database \| null` |
| `getDatabasePath()` | Returns path to current database file | `string \| null` |

**Sources:** [packages/loot-core/src/server/db/index.ts:66-95]()

The database path is constructed by joining the budget directory with `db.sqlite` [packages/loot-core/src/server/db/index.ts:75]().

---

## Query Execution & Cache

The database layer provides multiple query execution functions optimized for different use cases.

### Core Query Functions

| Function | Synchronous | Returns Multiple Rows | Typical Use Case |
|----------|-------------|----------------------|------------------|
| `runQuery()` | Yes | Configurable | Low-level query execution [packages/loot-core/src/server/db/index.ts:117-139]() |
| `all<T>()` | Async wrapper | Yes | Fetch multiple rows [packages/loot-core/src/server/db/index.ts:174-176]() |
| `first<T>()` | Async wrapper | No | Fetch single row (nullable) [packages/loot-core/src/server/db/index.ts:178-181]() |
| `firstSync<T>()` | Yes | No | Synchronous single row fetch [packages/loot-core/src/server/db/index.ts:185-188]() |
| `run()` | Async wrapper | N/A | Execute INSERT/UPDATE/DELETE [packages/loot-core/src/server/db/index.ts:193-195]() |
| `execQuery()` | Yes | N/A | Execute raw SQL (no params) [packages/loot-core/src/server/db/index.ts:141-143]() |

### Prepared Statement Cache

For performance, `cache(sql)` manages an `LRUCache` of up to 100 prepared statements [packages/loot-core/src/server/db/index.ts:147-157](). This is reset whenever the database is changed [packages/loot-core/src/server/db/index.ts:159-161]().

---

## CRUD Operations Through CRDT Messages

All write operations in Actual's database layer generate CRDT messages rather than directly modifying the database via raw SQL. This ensures synchronization across devices.

### Message-Based Write Workflow

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant DbLayer as "db/index.ts"
    participant Timestamp as "CRDT Timestamp"
    participant SyncLayer as "sync/index.ts"
    participant Sqlite as "SQLite Database"
    
    App->>DbLayer: insert(table, row)
    DbLayer->>Timestamp: Timestamp.send()
    Timestamp-->>DbLayer: timestamp
    DbLayer->>SyncLayer: sendMessages([messages])
    SyncLayer->>SyncLayer: Apply messages locally
    SyncLayer->>Sqlite: INSERT INTO messages_crdt
    SyncLayer->>Sqlite: INSERT/UPDATE table
    SyncLayer-->>DbLayer: Success
```
**Sources:** [packages/loot-core/src/server/db/index.ts:238-256](), [packages/loot-core/src/server/sync/index.ts:30]()

### Basic CRUD Functions

| Function | Operation | Generates Messages |
|----------|-----------|-------------------|
| `insert(table, row)` | Insert row with required id | One message per field [packages/loot-core/src/server/db/index.ts:238-256]() |
| `update(table, params)` | Update existing row | One message per changed field [packages/loot-core/src/server/db/index.ts:205-223]() |
| `delete_(table, id)` | Soft delete | Single message with `tombstone: 1` [packages/loot-core/src/server/db/index.ts:258-268]() |

---

## AQL (Actual Query Language) Compiler

AQL is a high-level query language that compiles down to SQLite. It handles:
- **Tombstone filtering**: Automatically adds `tombstone = 0` to queries unless specified [packages/loot-core/src/server/aql/compiler.ts:26-29]().
- **Path Resolution**: Resolves nested paths like `transactions.account.name` into SQL joins [packages/loot-core/src/server/aql/compiler.ts:71-116]().
- **Type Casting**: Converts ISO date strings to integer representations (`YYYYMMDD`) for SQLite storage [packages/loot-core/src/server/aql/compiler.ts:17-24]().

### AQL Compilation Workflow
1. **`resolvePath`**: Determines the tables and join fields required [packages/loot-core/src/server/aql/compiler.ts:118-140]().
2. **`transformField`**: Maps application field names to physical database column names [packages/loot-core/src/server/aql/compiler.ts:142-192]().
3. **`castInput`**: Ensures parameters match the expected column types (e.g., casting a string to a date-integer) [packages/loot-core/src/server/aql/compiler.ts:246-270]().

**Sources:** [packages/loot-core/src/server/aql/compiler.ts:1-300]()

---

## Schema & Specialized Executors

The database schema is defined in `packages/loot-core/src/server/aql/schema/index.ts`. It maps application-level entities to their underlying SQLite storage and defines relationships between tables [packages/loot-core/src/server/aql/schema/index.ts:34-219]().

### Transaction Grouping Executor

The `transactions` table uses a specialized executor to handle split transactions. When querying with `splits: 'grouped'`, the executor performs a multi-step process to fetch parents and their children while maintaining correct ordering and filtering [packages/loot-core/src/server/aql/schema/executors.ts:97-213]().

```mermaid
graph TD
    AQL["AQL Query (splits: 'grouped')"] --> HappyPath{"Happy Path?<br/>(Date/Account only)"}
    HappyPath -- Yes --> FastQuery["Select parent IDs directly"]
    HappyPath -- No --> ComplexQuery["GROUP_CONCAT child IDs<br/>Filter by group match"]
    FastQuery --> FinalFetch["Fetch all parents & children<br/>in group_id set"]
    ComplexQuery --> FinalFetch
    FinalFetch --> Grouping["Reduce rows into<br/>parent.subtransactions"]
```
**Sources:** [packages/loot-core/src/server/aql/schema/executors.ts:134-212]()

---

## KV Cache System

Actual utilizes a Key-Value cache in SQLite (`kv_cache`) to store spreadsheet results and other computed data.

- **`DbKvCache`**: Represents the schema for the cache table, storing string keys and values [packages/loot-core/src/server/db/types/index.ts:80-83]().
- **Spreadsheet Integration**: The cache is used to persist the results of complex spreadsheet calculations across sessions, reducing the need to recompute the entire graph on every load.

---

## Migration System

Database migrations are handled by the server core to evolve the SQLite schema. Migrations are typically named with a timestamp and a descriptive suffix (e.g., `1783004650757_schedule_sort_order.sql`).

| Feature | Implementation |
|---------|----------------|
| **Execution** | Managed during app initialization [packages/loot-core/src/server/update.ts:1-50]() |
| **Example** | Adding `sort_order` to `schedules` [packages/loot-core/migrations/1783004650757_schedule_sort_order.sql:1-5]() |

**Sources:** [packages/loot-core/src/server/update.ts](), [packages/loot-core/migrations/1783004650757_schedule_sort_order.sql]()

---

# Page: Undo/Redo System

# Undo/Redo System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/api/methods.test.ts](packages/api/methods.test.ts)
- [packages/api/methods.ts](packages/api/methods.ts)
- [packages/api/models.ts](packages/api/models.ts)
- [packages/desktop-client/e2e/data/ynab5-demo-budget.json](packages/desktop-client/e2e/data/ynab5-demo-budget.json)
- [packages/desktop-client/src/components/banksync/EditSyncAccount.tsx](packages/desktop-client/src/components/banksync/EditSyncAccount.tsx)
- [packages/desktop-client/src/components/banksync/FieldMapping.tsx](packages/desktop-client/src/components/banksync/FieldMapping.tsx)
- [packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.test.ts](packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.test.ts)
- [packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.tsx](packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.tsx)
- [packages/docs/docs/api/reference.md](packages/docs/docs/api/reference.md)
- [packages/loot-core/src/server/accounts/link.ts](packages/loot-core/src/server/accounts/link.ts)
- [packages/loot-core/src/server/accounts/sync.test.ts](packages/loot-core/src/server/accounts/sync.test.ts)
- [packages/loot-core/src/server/accounts/sync.ts](packages/loot-core/src/server/accounts/sync.ts)
- [packages/loot-core/src/server/api-models.ts](packages/loot-core/src/server/api-models.ts)
- [packages/loot-core/src/server/api.test.ts](packages/loot-core/src/server/api.test.ts)
- [packages/loot-core/src/server/api.ts](packages/loot-core/src/server/api.ts)
- [packages/loot-core/src/server/budgetfiles/app.ts](packages/loot-core/src/server/budgetfiles/app.ts)
- [packages/loot-core/src/server/budgetfiles/backups.ts](packages/loot-core/src/server/budgetfiles/backups.ts)
- [packages/loot-core/src/server/importers/ynab4.ts](packages/loot-core/src/server/importers/ynab4.ts)
- [packages/loot-core/src/server/importers/ynab5-types.ts](packages/loot-core/src/server/importers/ynab5-types.ts)
- [packages/loot-core/src/server/importers/ynab5.test.ts](packages/loot-core/src/server/importers/ynab5.test.ts)
- [packages/loot-core/src/server/importers/ynab5.ts](packages/loot-core/src/server/importers/ynab5.ts)
- [packages/loot-core/src/server/main.ts](packages/loot-core/src/server/main.ts)
- [packages/loot-core/src/server/server-config.ts](packages/loot-core/src/server/server-config.ts)
- [packages/loot-core/src/types/api-handlers.ts](packages/loot-core/src/types/api-handlers.ts)
- [packages/sync-server/src/app-pluggyai/app-pluggyai.js](packages/sync-server/src/app-pluggyai/app-pluggyai.js)
- [packages/sync-server/src/app-pluggyai/pluggyai-service.js](packages/sync-server/src/app-pluggyai/pluggyai-service.js)

</details>



The undo/redo system provides user-facing operation reversal capabilities by tracking CRDT message history and applying inverse operations. This system is tightly integrated with the mutation system and CRDT layer to enable reliable state rollback. For information about the underlying CRDT message system, see [CRDT System & Conflict Resolution](#2.4). For mutation handling, see [Server Core & Handler System](#2.1).

## Architecture Overview

The undo/redo system operates by intercepting CRDT messages generated during mutations and storing them in an in-memory history buffer. When undo is requested, it constructs inverse messages that reverse the original operations.

**Undo/Redo System Architecture**

```mermaid
graph TB
    subgraph "desktop-client (UI Layer)"
        GLOBAL_KEYS["GlobalKeys.tsx"]
        FINANCES_APP["FinancesApp.tsx"]
        CLIENT_UNDO["client/undo.ts"]
    end
    
    subgraph "loot-core (Server Layer)"
        UNDO_SERVER["server/undo.ts"]
        MUTATORS["server/mutators.ts"]
        SYNC["server/sync.ts"]
        MAIN_HANDLERS["server/main.ts"]
    end
    
    GLOBAL_KEYS -- "Keyboard Events" --> CLIENT_UNDO
    FINANCES_APP -- "setUndoState" --> CLIENT_UNDO
    CLIENT_UNDO -- "send('undo')" --> MAIN_HANDLERS
    MAIN_HANDLERS -- "mutator(undo())" --> UNDO_SERVER
    
    UNDO_SERVER -- "withUndo()" --> MUTATORS
    MUTATORS -- "runMutator()" --> SYNC
    SYNC -- "appendMessages()" --> UNDO_SERVER
    
    UNDO_SERVER -- "undo-event" --> CLIENT_UNDO
```

Sources: [packages/loot-core/src/server/main.ts:52-58](), [packages/loot-core/src/server/mutators.ts:27-30](), [packages/loot-core/src/server/undo.ts:1-20]()

## Core Data Structures

### Message History Storage

The system maintains an in-memory circular buffer. The history consists of two message types:

| Type | Structure | Purpose |
|------|-----------|---------|
| `MarkerMessage` | `{ type: 'marker', meta?: unknown }` | Separates logical undo operations |
| `MessagesMessage` | `{ type: 'messages', messages: Message[], oldData, undoTag, meta?: unknown }` | Contains CRDT messages and their previous state |

**Message History Pointer Diagram**

```mermaid
graph LR
    subgraph "MESSAGE_HISTORY Array"
        M0["Marker 0"]
        G1["Messages G1"]
        M1["Marker 1"]
        G2["Messages G2"]
        M2["Marker 2"]
    end
    
    CURSOR["CURSOR (Integer Index)"]
    
    CURSOR -. "Points to current state" .-> M2
    G1 -. "Undo G1" .-> M0
    G2 -. "Undo G2" .-> M1
```

The `CURSOR` variable tracks the current position, with operations between adjacent markers forming a single undoable action.

Sources: [packages/loot-core/src/server/undo.ts:12-25]()

### CRDT Message Structure

Each CRDT message represents a single field change intercepted by the undo system. The `oldData` field in `MessagesMessage` stores the previous values in a nested structure: `oldData[dataset][row][column]`.

Sources: [packages/loot-core/src/server/undo.ts:14-20]()

## History Management

### Appending Operations

When mutations execute with undo listening enabled, messages are automatically appended to the history. The `appendMessages()` function checks the mutator context's `undoListening` flag. If true, it appends messages to `MESSAGE_HISTORY` and increments `CURSOR`.

Sources: [packages/loot-core/src/server/undo.ts:69-93]()

### History Trimming

The `trimHistory()` function maintains the maximum history size by truncating history after the current `CURSOR` (removing redo branches) and slicing the array to keep only the most recent markers.

Sources: [packages/loot-core/src/server/undo.ts:34-44]()

## Undo/Redo Logic

### Undo Operation

The undo process walks backward through the history and applies inverse messages. The `undoMessage()` function creates the inverse of a message based on the dataset.

| Scenario | Action |
|----------|--------|
| Old value exists | Return message with `value` = old value |
| `spreadsheet_cells` | Read from `cachedValue` column in `oldData` |
| `notes` table | Set `value` to `null` if no old data |
| Other tables | Set `column` to `tombstone`, `value` to `1` (soft delete) |

Sources: [packages/loot-core/src/server/undo.ts:131-159](), [packages/loot-core/src/server/undo.ts:161-204]()

### Redo Operation

Redo reapplies the original messages. It uses `redoResurrections()` to identify records that didn't exist before the operation and generates tombstone reset messages (setting `tombstone` to `0`).

Sources: [packages/loot-core/src/server/undo.ts:206-237](), [packages/loot-core/src/server/undo.ts:239-271]()

## Integration with Mutations

### Mutator Context

The mutation system (via `runMutator`) maintains a `currentContext` that controls undo behavior. The `mutator` wrapper in `main.ts` ensures that operations like `undo` and `redo` themselves are executed within the mutation layer.

| Context Property | Role |
|------|---------|
| `undoListening` | When `true`, messages are captured for undo |
| `undoDisabled` | When `true`, capture is suppressed (used in API calls) |
| `undoTag` | A unique ID for the current undoable operation |

Sources: [packages/loot-core/src/server/main.ts:52-58](), [packages/loot-core/src/server/mutators.ts:27-30](), [packages/loot-core/src/server/api.ts:57-84]()

### Public API and Undo

The public API explicitly disables undo for its operations to prevent programmatic scripts from polluting the user's undo history. This is achieved via the `withMutation` wrapper which sets `undoDisabled: true` when calling `runMutator`.

Sources: [packages/loot-core/src/server/api.ts:57-84]()

## Specialized Undo Handling

### Transaction Reconcile & Import
During bank synchronization or manual imports, multiple transactions are often modified. The `batchMessages` utility is used in `packages/loot-core/src/server/accounts/sync.ts` to ensure that a large set of synced transactions are treated as a single atomic unit for sync and undo purposes.

Sources: [packages/loot-core/src/server/accounts/sync.ts:14-16](), [packages/loot-core/src/server/api.ts:129-159]()

### Batch Budget Updates
The API provides `batch-budget-start` and `batch-budget-end` handlers. These use `batchMessages` to group multiple budget adjustments into a single logical operation, which the undo system treats as one step.

Sources: [packages/loot-core/src/server/api.ts:129-159](), [packages/api/methods.ts:118-125]()

---

# Page: Application Lifecycle

# Application Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/accounts/accountsSlice.ts](packages/desktop-client/src/accounts/accountsSlice.ts)
- [packages/desktop-client/src/app/appSlice.ts](packages/desktop-client/src/app/appSlice.ts)
- [packages/desktop-client/src/browser-server.js](packages/desktop-client/src/browser-server.js)
- [packages/desktop-client/src/components/App.tsx](packages/desktop-client/src/components/App.tsx)
- [packages/desktop-client/src/components/FatalError.tsx](packages/desktop-client/src/components/FatalError.tsx)
- [packages/desktop-client/src/components/FinancesApp.tsx](packages/desktop-client/src/components/FinancesApp.tsx)
- [packages/desktop-client/src/components/budget/BudgetSummaries.tsx](packages/desktop-client/src/components/budget/BudgetSummaries.tsx)
- [packages/desktop-client/src/components/gocardless/GoCardlessLink.tsx](packages/desktop-client/src/components/gocardless/GoCardlessLink.tsx)
- [packages/desktop-client/src/components/mobile/ActionableGridListItem.tsx](packages/desktop-client/src/components/mobile/ActionableGridListItem.tsx)
- [packages/desktop-client/src/components/mobile/MobileNavTabs.tsx](packages/desktop-client/src/components/mobile/MobileNavTabs.tsx)
- [packages/desktop-client/src/components/mobile/payees/MobilePayeesPage.tsx](packages/desktop-client/src/components/mobile/payees/MobilePayeesPage.tsx)
- [packages/desktop-client/src/components/mobile/payees/PayeesList.tsx](packages/desktop-client/src/components/mobile/payees/PayeesList.tsx)
- [packages/desktop-client/src/components/mobile/payees/PayeesListItem.tsx](packages/desktop-client/src/components/mobile/payees/PayeesListItem.tsx)
- [packages/desktop-client/src/components/modals/EditRuleModal.tsx](packages/desktop-client/src/components/modals/EditRuleModal.tsx)
- [packages/desktop-client/src/components/payees/PayeeRuleCountLabel.tsx](packages/desktop-client/src/components/payees/PayeeRuleCountLabel.tsx)
- [packages/desktop-client/src/components/responsive/narrow.ts](packages/desktop-client/src/components/responsive/narrow.ts)
- [packages/desktop-client/src/components/responsive/wide.ts](packages/desktop-client/src/components/responsive/wide.ts)
- [packages/desktop-client/src/components/sidebar/BudgetName.tsx](packages/desktop-client/src/components/sidebar/BudgetName.tsx)
- [packages/desktop-client/src/components/sidebar/Sidebar.tsx](packages/desktop-client/src/components/sidebar/Sidebar.tsx)
- [packages/desktop-client/src/components/sidebar/index.tsx](packages/desktop-client/src/components/sidebar/index.tsx)
- [packages/desktop-client/src/global-events.ts](packages/desktop-client/src/global-events.ts)
- [packages/desktop-client/src/hooks/usePayeeRuleCounts.ts](packages/desktop-client/src/hooks/usePayeeRuleCounts.ts)
- [packages/desktop-client/src/hooks/useResizeObserver.ts](packages/desktop-client/src/hooks/useResizeObserver.ts)
- [packages/desktop-client/src/hooks/useSyncServerStatus.ts](packages/desktop-client/src/hooks/useSyncServerStatus.ts)
- [packages/desktop-client/src/hooks/useUrlParam.ts](packages/desktop-client/src/hooks/useUrlParam.ts)
- [packages/desktop-client/src/index.tsx](packages/desktop-client/src/index.tsx)
- [packages/desktop-client/src/redux/store.ts](packages/desktop-client/src/redux/store.ts)
- [packages/desktop-client/src/sync-events.ts](packages/desktop-client/src/sync-events.ts)
- [upcoming-release-notes/complete-mobile-error-boundaries.md](upcoming-release-notes/complete-mobile-error-boundaries.md)

</details>



This document covers the complete lifecycle of the Actual Budget desktop client, from initial bootstrap to runtime event handling. It explains how the application initializes, establishes database connections, loads user data, handles routing between different views, processes events, and manages errors.

For details on the server-side handler system and API layer, see [Server Core & Handler System](#2.1). For information about synchronization processes, see [Synchronization & Cloud Storage](#2.3).

---

## Application Entry Point

The desktop client application begins at [packages/desktop-client/src/index.tsx](). This file serves as the entry point that initializes the React application in a browser environment.

**Key Initialization Steps:**

| Step | Component | Purpose |
|------|-----------|---------|
| 1 | `QueryClient` | Initializes TanStack Query for server state caching [packages/desktop-client/src/index.tsx:31-32]() |
| 2 | Redux `store` | Configures application state management via `configureAppStore` [packages/desktop-client/src/index.tsx:34]() |
| 3 | Action Binding | Binds Redux actions to store dispatch for menu access [packages/desktop-client/src/index.tsx:36-48]() |
| 4 | Global Exposure | Exposes utilities (`$send`, `$query`, `$q`) for debugging [packages/desktop-client/src/index.tsx:79-82]() |
| 5 | Root Rendering | Creates React root and renders provider hierarchy [packages/desktop-client/src/index.tsx:84-99]() |

Actual Budget Application Entry Point
```mermaid
graph TB
    Entry["index.tsx<br/>Entry Point"]
    QC["QueryClient<br/>Created"]
    Store["Redux Store<br/>configureAppStore()"]
    Actions["Bound Actions<br/>window.__actionsForMenu"]
    Root["React Root<br/>createRoot()"]
    Providers["Provider Hierarchy<br/>QueryClientProvider<br/>Redux Provider<br/>ServerProvider<br/>AuthProvider"]
    App["&lt;App /&gt;<br/>Main Component"]
    
    Entry --> QC
    Entry --> Store
    Store --> Actions
    Entry --> Root
    Root --> Providers
    Providers --> App
    
    Actions -.Exposed for.-> Menu["Electron Menu Items"]
```

**Sources:** [packages/desktop-client/src/index.tsx:1-118]()

---

## Provider Hierarchy

The application uses a nested provider structure to manage different aspects of application state and context. Each provider wraps its children with specific functionality.

Actual Budget Provider Hierarchy
```mermaid
graph TB
    subgraph "Provider Stack (Outer to Inner)"
        QCP["QueryClientProvider<br/>TanStack Query state"]
        RP["Provider (Redux)<br/>Application state"]
        SP["ServerProvider<br/>Server connection context"]
        AP["AuthProvider<br/>Authentication state"]
        BR["BrowserRouter<br/>Routing context"]
        HP["HotkeysProvider<br/>Keyboard shortcuts"]
        SPR["SpreadsheetProvider<br/>Budget calculations"]
        SBP["SidebarProvider<br/>Sidebar state"]
        BMCP["BudgetMonthCountProvider<br/>Month display count"]
        DND["DndProvider<br/>Drag & drop"]
        AppComp["App Component<br/>Main rendering"]
    end
    
    QCP --> RP
    RP --> SP
    SP --> AP
    AP --> BR
    BR --> HP
    HP --> SPR
    SPR --> SBP
    SBP --> BMCP
    BMCP --> DND
    DND --> AppComp
```

**Provider Responsibilities:**

| Provider | Source | Purpose |
|----------|--------|---------|
| `QueryClientProvider` | `@tanstack/react-query` | Manages server state cache and query invalidation |
| `Provider` (Redux) | `react-redux` | Provides Redux store to all components |
| `ServerProvider` | [packages/desktop-client/src/components/ServerContext.tsx]() | Manages server connection metadata and multiuser state |
| `AuthProvider` | [packages/desktop-client/src/auth/AuthProvider.tsx]() | Handles user authentication state |
| `BrowserRouter` | `react-router` | Enables client-side routing |
| `HotkeysProvider` | `react-hotkeys-hook` | Manages global keyboard shortcuts |
| `SpreadsheetProvider` | [packages/desktop-client/src/hooks/useSpreadsheet.ts]() | Provides spreadsheet calculation context |
| `SidebarProvider` | [packages/desktop-client/src/components/sidebar/SidebarProvider.tsx]() | Manages sidebar visibility state |
| `BudgetMonthCountProvider` | [packages/desktop-client/src/components/budget/BudgetMonthCountContext.tsx]() | Controls number of months displayed |
| `DndProvider` | `react-dnd` | Enables drag-and-drop functionality |

**Sources:** [packages/desktop-client/src/index.tsx:90-99](), [packages/desktop-client/src/components/App.tsx:197-228]()

---

## Initialization Sequence

The `App` component contains an `AppInner` component that orchestrates the initialization sequence. This process occurs once when the application first loads.

App Initialization Sequence
```mermaid
sequenceDiagram
    participant User
    participant AppInner
    participant Connection as "initConnection()"
    participant LoadPrefs as "loadGlobalPrefs()"
    participant Backend as "Backend Handler"
    participant LoadBudget as "loadBudget()"
    participant RemoteFiles as "Remote File Check"
    
    User->>AppInner: Load Application
    
    AppInner->>AppInner: Check for pending update
    alt Update Ready
        AppInner->>AppInner: applyAppUpdate()
    end
    
    AppInner->>Connection: Initialize backend connection
    Connection-->>AppInner: Connection established
    
    AppInner->>LoadPrefs: Load global preferences
    LoadPrefs->>Backend: send('prefs-get-global')
    Backend-->>LoadPrefs: Global prefs
    LoadPrefs-->>AppInner: Preferences loaded
    
    AppInner->>Backend: send('get-last-opened-backup')
    Backend-->>AppInner: budgetId
    
    opt Budget ID exists
        AppInner->>LoadBudget: dispatch(loadBudget)
        LoadBudget->>Backend: Open budget file
        Backend-->>LoadBudget: Budget loaded
        
        AppInner->>RemoteFiles: send('get-remote-files')
        RemoteFiles-->>AppInner: Check if deleted
        
        alt Remote file deleted
            AppInner->>AppInner: closeBudget()
        end
    end
    
    AppInner->>AppInner: Clear loading state
    AppInner->>User: Show UI
```

**Initialization Steps in Detail:**

1. **Update Check** [packages/desktop-client/src/components/App.tsx:61-71]()
   - Checks if an update is ready for download via `global.Actual.isUpdateReadyForDownload()`
   - If ready, displays loading message and applies update via `global.Actual.applyAppUpdate()`

2. **Connection Initialization** [packages/desktop-client/src/components/App.tsx:82]()
   - Calls `initConnection()` from `@actual-app/core/platform/client/connection`
   - Establishes connection to the backend worker (kcab)

3. **Global Preferences** [packages/desktop-client/src/components/App.tsx:90]()
   - Dispatches `loadGlobalPrefs()` action to retrieve user settings

4. **Last Opened Budget** [packages/desktop-client/src/components/App.tsx:98-119]()
   - Retrieves last opened budget ID via `send('get-last-opened-backup')`
   - If exists, dispatches `loadBudget({ id: budgetId })` action
   - Checks remote files via `send('get-remote-files')` to verify the budget hasn't been deleted remotely

5. **Cleanup** [packages/desktop-client/src/components/App.tsx:124]()
   - Clears loading text from Redux state via `setAppState({ loadingText: null })`

**Sources:** [packages/desktop-client/src/components/App.tsx:48-155]()

---

## Routing Architecture

Once initialized, the application renders either `FinancesApp` or `ManagementApp` based on whether a budget is currently loaded.

```mermaid
graph LR
    AppInner["AppInner Component"]
    BudgetCheck{"budgetId exists?"}
    FinancesApp["FinancesApp<br/>Budget UI"]
    ManagementApp["ManagementApp<br/>Budget Selection"]
    
    AppInner --> BudgetCheck
    BudgetCheck -->|Yes| FinancesApp
    BudgetCheck -->|No| ManagementApp
```

### FinancesApp Routing Structure

The `FinancesApp` component provides the main routing for budget operations. It uses `react-router` to define routes for different features.

**Primary Routes:**

| Route | Component | Purpose | Responsive Behavior |
|-------|-----------|---------|---------------------|
| `/` | Redirect | Redirects to `/budget` or `/accounts` | Based on account existence |
| `/budget` | `NarrowAlternate` | Budget table view | Different component for mobile |
| `/accounts` | `NarrowAlternate` | All accounts list | Different component for mobile |
| `/accounts/:id` | `NarrowAlternate` | Account detail with transactions | Different component for mobile |
| `/schedules` | `NarrowAlternate` | Scheduled transactions | Different component for mobile |
| `/payees` | `NarrowAlternate` | Payee management | Different component for mobile |
| `/rules` | `NarrowAlternate` | Transaction rules | Different component for mobile |
| `/reports/*` | `Reports` | Financial reports | Nested routing |
| `/settings` | `Settings` | Application settings | Same for all widths |
| `/bank-sync` | `NarrowAlternate` | Bank sync management | Different component for mobile |
| `/tags` | `ManageTagsPage` | Tag management | Same for all widths |

**Sources:** [packages/desktop-client/src/components/FinancesApp.tsx:219-374]()

---

## Event Handling System

The application uses a comprehensive event handling system that processes various types of events from the backend. The `handleGlobalEvents` function sets up listeners that respond to backend events and update the UI accordingly.

Global Event Flow
```mermaid
graph TB
    Backend["Backend Events<br/>(loot-core)"]
    GlobalEvents["handleGlobalEvents()<br/>global-events.ts"]
    SyncEvents["listenForSyncEvent()<br/>sync-events.ts"]
    
    subgraph "Event Types"
        ServerError["server-error"]
        OrphanedPayees["orphaned-payees"]
        SchedulesOffline["schedules-offline"]
        SyncEvent["sync-event"]
        UndoEvent["undo-event"]
        FallbackError["fallback-write-error"]
        LoadEvents["start-load<br/>finish-load<br/>start-import<br/>finish-import"]
        ShowBudgets["show-budgets"]
        ApiFetch["api-fetch-redirected"]
    end
    
    subgraph "Actions"
        Notification["addNotification()"]
        Modal["pushModal()<br/>closeModal()"]
        Invalidate["queryClient.invalidateQueries()"]
        Reload["window.Actual.reload()"]
        Navigate["window.__navigate()"]
    end
    
    Backend --> GlobalEvents
    Backend --> SyncEvents
    
    ServerError --> Notification
    OrphanedPayees --> Modal
    SchedulesOffline --> Modal
    SyncEvent --> SyncEvents
    UndoEvent --> Invalidate
    UndoEvent --> Modal
    UndoEvent --> Navigate
    FallbackError --> Notification
    LoadEvents --> Modal
    ShowBudgets --> Modal
    ApiFetch --> Reload
```

### Global Event Listeners

The following table describes each global event listener and its purpose:

| Event | Handler | Action | Purpose |
|-------|---------|--------|---------|
| `server-error` | `handleGlobalEvents` | Display generic error notification | Notify user of backend errors [packages/desktop-client/src/global-events.ts:23-25]() |
| `orphaned-payees` | `handleGlobalEvents` | Open `merge-unused-payees` modal | Prompt user to merge duplicate payees [packages/desktop-client/src/global-events.ts:27-43]() |
| `schedules-offline` | `handleGlobalEvents` | Show offline notification modal | Inform user schedules posted while offline [packages/desktop-client/src/global-events.ts:45-49]() |
| `sync-event` | `listenForSyncEvent` | Handle sync errors/success | Process synchronization events [packages/desktop-client/src/global-events.ts:51]() |
| `undo-event` | `handleGlobalEvents` | Invalidate queries, navigate | Update UI after undo/redo [packages/desktop-client/src/global-events.ts:53-125]() |
| `fallback-write-error` | `handleGlobalEvents` | Show multi-tab warning | Warn user about multiple tabs [packages/desktop-client/src/global-events.ts:127-141]() |
| `start-load` | `handleGlobalEvents` | Close budget UI, show loading | Prepare UI for budget load [packages/desktop-client/src/global-events.ts:151-154]() |
| `finish-load` | `handleGlobalEvents` | Close modals, load prefs | Complete budget loading process [packages/desktop-client/src/global-events.ts:156-160]() |
| `api-fetch-redirected` | `handleGlobalEvents` | Reload application | Handle redirect responses [packages/desktop-client/src/global-events.ts:177-179]() |

**Sources:** [packages/desktop-client/src/global-events.ts:22-196]()

### Sync Event Processing

Sync events are handled through `listenForSyncEvent` in `sync-events.ts`, which processes synchronization-related events and errors. For details, see [Event Handling & Sync Events](#3.2).

---

## Notification System

The notification system displays messages to users about various application events, errors, and actions that require attention.

**Notification Configuration:**

| Property | Purpose |
|----------|---------|
| `type` | Determines color scheme (`message`, `error`, `warning`) |
| `title` | Bold header text |
| `message` | Main notification content |
| `sticky` | If `true`, requires manual dismissal [packages/desktop-client/src/components/FinancesApp.tsx:127]() |
| `button` | Optional action button (e.g., "Update now") [packages/desktop-client/src/components/FinancesApp.tsx:129-134]() |

**Sources:** [packages/desktop-client/src/notifications/notificationsSlice.ts](), [packages/desktop-client/src/components/FinancesApp.tsx:118-140]()

---

## Error Handling

The application implements multiple layers of error handling to provide a robust user experience.

### Error Boundary Architecture

The application uses `react-error-boundary` to catch fatal errors in the component tree.

1. **Root Error Boundary** [packages/desktop-client/src/components/App.tsx:220]()
   - Wraps the main application content
   - Catches fatal errors and renders the `ErrorFallback` component
   - `ErrorFallback` displays the `FatalError` component [packages/desktop-client/src/components/App.tsx:157-164]()

2. **FatalError Component** [packages/desktop-client/src/components/FatalError.tsx:194-236]()
   - Detects specific failure types like `IDBFailure` (IndexedDB) or `SharedArrayBufferMissing` [packages/desktop-client/src/components/FatalError.tsx:37-71]()
   - Provides an "Advanced options" link to override `SharedArrayBuffer` requirements [packages/desktop-client/src/components/FatalError.tsx:147-192]()
   - Offers a "Restart app" button via `window.Actual.relaunch()` [packages/desktop-client/src/components/FatalError.tsx:230-232]()

**Sources:** [packages/desktop-client/src/components/App.tsx:157-164](), [packages/desktop-client/src/components/FatalError.tsx:1-236]()

---

## Lifecycle Events and Cleanup

The application registers and cleans up various lifecycle event listeners to maintain proper resource management.

### Browser-Level Events

**Window Focus Events** [packages/desktop-client/src/components/App.tsx:183-192]():
- `focus` event: Checks for scrollbar visibility changes via `hasHiddenScrollbars()`
- `visibilitychange` (via `useOnVisible`): Triggers sync when app becomes visible [packages/desktop-client/src/components/App.tsx:178-181]()

### Update Management

The application monitors for updates in two ways:

1. **Service Worker Update**: Uses `virtual:pwa-register` to monitor for new versions.
2. **UI Notification** [packages/desktop-client/src/components/FinancesApp.tsx:116-140]()
   - Waits for update via `global.Actual.waitForUpdateReadyForDownload()`
   - Adds a sticky notification with an "Update now" button that calls `global.Actual.applyAppUpdate()`

**Sources:** [packages/desktop-client/src/components/App.tsx:178-192](), [packages/desktop-client/src/components/FinancesApp.tsx:109-192]()

---

## Summary

The Actual Budget application lifecycle follows a structured initialization process:

1. **Bootstrap**: Entry point creates QueryClient and Redux store.
2. **Providers**: Nested provider hierarchy establishes contexts.
3. **Initialization**: Connection, preferences, and budget loading.
4. **Routing**: Dynamic routing based on budget state.
5. **Event Handling**: Global listeners for sync, undo, and system events.
6. **Error Handling**: Fatal error detection and recovery options.

For detailed information about initialization and routing specifics, see [App Initialization & Routing](#3.1). For event handling details, see [Event Handling & Sync Events](#3.2). For notification system details, see [Notifications & Error Handling](#3.3).

---

# Page: App Initialization & Routing

# App Initialization & Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/e2e/onboarding.test.ts](packages/desktop-client/e2e/onboarding.test.ts)
- [packages/desktop-client/e2e/onboarding.test.ts-snapshots/Onboarding-checks-the-page-visuals-1-chromium-linux.png](packages/desktop-client/e2e/onboarding.test.ts-snapshots/Onboarding-checks-the-page-visuals-1-chromium-linux.png)
- [packages/desktop-client/e2e/onboarding.test.ts-snapshots/Onboarding-checks-the-page-visuals-2-chromium-linux.png](packages/desktop-client/e2e/onboarding.test.ts-snapshots/Onboarding-checks-the-page-visuals-2-chromium-linux.png)
- [packages/desktop-client/e2e/onboarding.test.ts-snapshots/Onboarding-checks-the-page-visuals-3-chromium-linux.png](packages/desktop-client/e2e/onboarding.test.ts-snapshots/Onboarding-checks-the-page-visuals-3-chromium-linux.png)
- [packages/desktop-client/e2e/onboarding.test.ts-snapshots/Onboarding-checks-the-page-visuals-4-chromium-linux.png](packages/desktop-client/e2e/onboarding.test.ts-snapshots/Onboarding-checks-the-page-visuals-4-chromium-linux.png)
- [packages/desktop-client/e2e/onboarding.test.ts-snapshots/Onboarding-checks-the-page-visuals-5-chromium-linux.png](packages/desktop-client/e2e/onboarding.test.ts-snapshots/Onboarding-checks-the-page-visuals-5-chromium-linux.png)
- [packages/desktop-client/e2e/onboarding.test.ts-snapshots/Onboarding-checks-the-page-visuals-6-chromium-linux.png](packages/desktop-client/e2e/onboarding.test.ts-snapshots/Onboarding-checks-the-page-visuals-6-chromium-linux.png)
- [packages/desktop-client/e2e/page-models/configuration-page.ts](packages/desktop-client/e2e/page-models/configuration-page.ts)
- [packages/desktop-client/src/accounts/accountsSlice.ts](packages/desktop-client/src/accounts/accountsSlice.ts)
- [packages/desktop-client/src/app/appSlice.ts](packages/desktop-client/src/app/appSlice.ts)
- [packages/desktop-client/src/browser-server.js](packages/desktop-client/src/browser-server.js)
- [packages/desktop-client/src/components/App.tsx](packages/desktop-client/src/components/App.tsx)
- [packages/desktop-client/src/components/FatalError.tsx](packages/desktop-client/src/components/FatalError.tsx)
- [packages/desktop-client/src/components/gocardless/GoCardlessLink.tsx](packages/desktop-client/src/components/gocardless/GoCardlessLink.tsx)
- [packages/desktop-client/src/components/manager/BudgetFileSelection.tsx](packages/desktop-client/src/components/manager/BudgetFileSelection.tsx)
- [packages/desktop-client/src/components/manager/ConfigServer.tsx](packages/desktop-client/src/components/manager/ConfigServer.tsx)
- [packages/desktop-client/src/components/manager/ManagementApp.tsx](packages/desktop-client/src/components/manager/ManagementApp.tsx)
- [packages/desktop-client/src/components/manager/ServerURL.tsx](packages/desktop-client/src/components/manager/ServerURL.tsx)
- [packages/desktop-client/src/components/manager/WelcomeScreen.tsx](packages/desktop-client/src/components/manager/WelcomeScreen.tsx)
- [packages/desktop-client/src/components/manager/subscribe/Bootstrap.tsx](packages/desktop-client/src/components/manager/subscribe/Bootstrap.tsx)
- [packages/desktop-client/src/components/manager/subscribe/ChangePassword.tsx](packages/desktop-client/src/components/manager/subscribe/ChangePassword.tsx)
- [packages/desktop-client/src/components/manager/subscribe/ConfirmPasswordForm.tsx](packages/desktop-client/src/components/manager/subscribe/ConfirmPasswordForm.tsx)
- [packages/desktop-client/src/components/manager/subscribe/Error.tsx](packages/desktop-client/src/components/manager/subscribe/Error.tsx)
- [packages/desktop-client/src/components/manager/subscribe/Login.tsx](packages/desktop-client/src/components/manager/subscribe/Login.tsx)
- [packages/desktop-client/src/components/manager/subscribe/OpenIdForm.tsx](packages/desktop-client/src/components/manager/subscribe/OpenIdForm.tsx)
- [packages/desktop-client/src/components/manager/subscribe/common.tsx](packages/desktop-client/src/components/manager/subscribe/common.tsx)
- [packages/desktop-client/src/global-events.ts](packages/desktop-client/src/global-events.ts)
- [packages/desktop-client/src/index.tsx](packages/desktop-client/src/index.tsx)
- [packages/desktop-client/src/redux/store.ts](packages/desktop-client/src/redux/store.ts)
- [packages/desktop-client/src/sync-events.ts](packages/desktop-client/src/sync-events.ts)
- [packages/desktop-electron/e2e/__screenshots__/onboarding.test.ts/Onboarding-checks-the-page-visuals-2-linux.png](packages/desktop-electron/e2e/__screenshots__/onboarding.test.ts/Onboarding-checks-the-page-visuals-2-linux.png)

</details>



## Purpose and Scope

This document describes how the Actual Budget desktop client application bootstraps, initializes its core systems, sets up provider hierarchy, and manages routing between different application states. It covers the initialization sequence from entry point to fully loaded application, the nested provider structure, and the routing logic that determines which UI components are displayed.

For information about event handling and notifications after initialization, see [Event Handling & Sync Events](#3.2). For state management patterns used by the application, see [State Management (Redux & React Query)](#4.5).

---

## Application Entry Point

The application entry point is defined in `index.tsx`, which sets up the foundational infrastructure before rendering the root component.

**Sources:** [packages/desktop-client/src/index.tsx:1-143]()

### Store and Query Client Setup

The entry point creates the Redux store and React Query client that will be used throughout the application:

```typescript
const queryClient = new QueryClient();
window.__TANSTACK_QUERY_CLIENT__ = queryClient;

const store = configureAppStore({ queryClient });
```

The `queryClient` is exposed globally for debugging purposes and passed to the Redux store configuration to enable integration between Redux and React Query.

**Sources:** [packages/desktop-client/src/index.tsx:31-34]()

### Provider Hierarchy at Entry

The root component is wrapped in multiple providers that establish the application's context:

Title: Entry Point Provider Hierarchy
```mermaid
graph TB
    Root["createRoot(container)"]
    QCP["QueryClientProvider"]
    RP["Redux Provider"]
    SP["ServerProvider"]
    AP["AuthProvider"]
    APP["App Component"]
    
    Root --> QCP
    QCP --> RP
    RP --> SP
    SP --> AP
    AP --> APP
    
    QCP -.provides.-> QC["queryClient"]
    RP -.provides.-> ST["store"]
    SP -.provides.-> SC["server context"]
    AP -.provides.-> AU["auth context"]
```
**Sources:** [packages/desktop-client/src/index.tsx:88-99]()

### Global Window Bindings

The entry point exposes several objects on the `window` for menu integration and debugging:

| Window Property | Purpose |
|-----------------|---------|
| `__actionsForMenu` | Bound Redux actions accessible from native menu |
| `$send` | Direct access to `send` function for IPC communication |
| `$query` | AQL query execution function |
| `$q` | Query builder utility |
| `__TANSTACK_QUERY_CLIENT__` | React Query client instance |
| `__navigate` | Navigation function exposed by `ExposeNavigate` |

**Sources:** [packages/desktop-client/src/index.tsx:71-82](), [packages/desktop-client/src/index.tsx:103-118]()

### Keyboard Shortcuts

The entry point also sets up global keyboard shortcuts for common operations:

- `Cmd/Ctrl+O`: Close current budget
- `Cmd/Ctrl+Z`: Undo
- `Cmd/Ctrl+Shift+Z`: Redo

**Sources:** [packages/desktop-client/src/index.tsx:120-142]()

---

## App Component Structure

The `App` component establishes the core provider hierarchy and error boundaries for the entire application.

**Sources:** [packages/desktop-client/src/components/App.tsx:166-257]()

### Provider Nesting in App

The `App` component wraps the application in additional providers for routing, keyboard shortcuts, and application-specific context:

Title: App Component Provider Nesting
```mermaid
graph TB
    App["App Component"]
    BR["BrowserRouter"]
    EN["ExposeNavigate"]
    HP["HotkeysProvider"]
    SPP["SpreadsheetProvider"]
    SIP["SidebarProvider"]
    BMCP["BudgetMonthCountProvider"]
    DND["DndProvider"]
    EB1["ErrorBoundary (AppInner)"]
    EB2["ErrorBoundary (Modals)"]
    AI["AppInner"]
    MOD["Modals"]
    
    App --> BR
    BR --> EN
    BR --> HP
    HP --> SPP
    SPP --> SIP
    SIP --> BMCP
    BMCP --> DND
    DND --> EB1
    DND --> EB2
    EB1 --> AI
    EB2 --> MOD
    
    EN -.exposes.-> NAV["window.__navigate"]
    HP -.provides.-> HK["hotkey scopes"]
    SPP -.provides.-> SS["spreadsheet context"]
    SIP -.provides.-> SIC["sidebar context"]
    BMCP -.provides.-> BMC["budget month count"]
    DND -.provides.-> DD["drag and drop backend"]
```
**Sources:** [packages/desktop-client/src/components/App.tsx:197-256]()

### Theme Application

The `App` component applies the selected theme through a `data-theme` attribute and injects theme styles:

- `ThemeStyle`: Injects CSS custom properties for the selected theme
- `CustomThemeStyle`: Applies any custom theme overrides
- Theme attribute set on root `View`: `data-theme={theme}`

**Sources:** [packages/desktop-client/src/components/App.tsx:194-211]()

### Global Event Registration

The `App` component registers global event handlers during initialization:

```typescript
useEffect(() => handleGlobalEvents(store, queryClient), [store, queryClient]);
```

This sets up listeners for:
- Server errors (`server-error`)
- Orphaned payees notifications (`orphaned-payees`)
- Offline schedule notifications (`schedules-offline`)
- Sync events via `syncEvents.listenForSyncEvent`
- Undo events (`undo-event`)
- Budget load events (`start-load`, `finish-load`)

**Sources:** [packages/desktop-client/src/components/App.tsx:171](), [packages/desktop-client/src/global-events.ts:22-196]()

### Visibility Change Handling

The `App` component triggers sync operations when the window regains focus or visibility:

```typescript
useOnVisible(async () => {
  console.debug('triggering sync because of visibility change');
  await dispatch(sync());
});
```

**Sources:** [packages/desktop-client/src/components/App.tsx:178-181]()

---

## Initialization Sequence

The `AppInner` component orchestrates the application initialization process, which determines whether to show the `ManagementApp` or `FinancesApp`.

**Sources:** [packages/desktop-client/src/components/App.tsx:48-155]()

### Initialization Flow Diagram

Title: Initialization Flow Sequence
```mermaid
sequenceDiagram
    participant UI as AppInner
    participant Update as global.Actual.applyAppUpdate
    participant Conn as initConnection()
    participant Prefs as loadGlobalPrefs()
    participant Budget as loot-core (send)
    participant Remote as get-remote-files
    
    UI->>Update: Check for update
    Update-->>UI: Apply if ready
    
    UI->>Conn: Initialize connection
    Conn-->>UI: Connection established
    
    UI->>Prefs: Load global preferences
    Prefs-->>UI: Preferences loaded
    
    UI->>Budget: send('get-last-opened-backup')
    Budget-->>UI: budgetId or null
    
    alt Budget exists
        UI->>Budget: loadBudget({id})
        Budget-->>UI: Budget loaded
        UI->>Remote: send('get-remote-files')
        Remote-->>UI: Remote file list
        
        alt Remote file deleted
            UI->>Budget: closeBudget()
        end
        
        UI->>Update: Check for update again
    end
    
    UI->>UI: Set loadingText to null
    UI->>UI: Render ManagementApp or FinancesApp
```
**Sources:** [packages/desktop-client/src/components/App.tsx:60-126]()

### Initialization Steps

The initialization process follows these steps:

1. **Update Check**: Check if an update is ready for download and apply it via `global.Actual.applyAppUpdate()`. [packages/desktop-client/src/components/App.tsx:61-71]()
2. **Connection Initialization**: Call `initConnection()` to establish IPC communication with the backend worker. [packages/desktop-client/src/components/App.tsx:82]()
3. **Global Preferences**: Load global preferences from storage using `loadGlobalPrefs()`. [packages/desktop-client/src/components/App.tsx:90]()
4. **Last Budget**: Retrieve the last opened budget ID via `send('get-last-opened-backup')`. [packages/desktop-client/src/components/App.tsx:98]()
5. **Budget Loading**: If a budget ID exists, load it via `loadBudget({ id })`. [packages/desktop-client/src/components/App.tsx:100]()
6. **Remote File Check**: Verify the budget hasn't been deleted remotely using `send('get-remote-files')`. [packages/desktop-client/src/components/App.tsx:110-112]()
7. **Budget Closure**: If the remote file is marked as deleted, call `closeBudget()`. [packages/desktop-client/src/components/App.tsx:114]()

### Loading States

During initialization, the application displays loading text that updates as each step completes:

| Loading Text | Step |
|--------------|------|
| "Downloading and applying update..." | Applying app update |
| "Initializing the connection to the local database..." | Establishing IPC connection |
| "Loading global preferences..." | Loading global prefs |
| "Opening last budget..." | Loading last budget |
| "Retrieving remote files..." | Checking remote status |
| `null` | Initialization complete |

The loading text is stored in Redux state via `setAppState` and displayed by the application.

**Sources:** [packages/desktop-client/src/components/App.tsx:64-124]()

### Token Expiration Handling

After initialization, `AppInner` checks for expired authentication tokens and displays a notification:

```typescript
useEffect(() => {
  if (userData?.tokenExpired) {
    dispatch(
      addNotification({
        notification: {
          type: 'error',
          id: 'login-expired',
          title: t('Login expired'),
          sticky: true,
          message: t('Login expired, please log in again.'),
          button: {
            title: t('Go to login'),
            action: () => {
              void dispatch(signOut());
            },
          },
        },
      }),
    );
  }
}, [dispatch, t, userData?.tokenExpired]);
```

**Sources:** [packages/desktop-client/src/components/App.tsx:132-152]()

---

## Root-Level Routing

The `AppInner` component determines which top-level application to render based on whether a budget is loaded.

**Sources:** [packages/desktop-client/src/components/App.tsx:48-155]()

### Budget State Routing

Title: Root-Level Routing Logic
```mermaid
graph LR
    AI["AppInner"]
    Check{budgetId exists?}
    MA["ManagementApp"]
    FA["FinancesApp"]
    
    AI --> Check
    Check -->|"budgetId is set"| FA
    Check -->|"budgetId is null"| MA
    
    FA -.displays.-> Routes["Budget, Accounts, Reports, Settings"]
    MA -.displays.-> Mgmt["Budget List, Create, Import"]
```
**Sources:** [packages/desktop-client/src/components/App.tsx:154]()

The routing logic is determined by the presence of a `budgetId` metadata preference:

```typescript
const [budgetId] = useMetadataPref('id');
return budgetId ? <FinancesApp /> : <ManagementApp />;
```

- **FinancesApp**: Rendered when a budget is loaded. [packages/desktop-client/src/components/App.tsx:42]()
- **ManagementApp**: Rendered when no budget is loaded (file manager). [packages/desktop-client/src/components/App.tsx:43]()

**Sources:** [packages/desktop-client/src/components/App.tsx:49-154]()

---

## ManagementApp Routing

The `ManagementApp` handles user authentication, server configuration, and budget file selection. It uses a conditional routing structure based on the user's login status and initialization state.

**Sources:** [packages/desktop-client/src/components/manager/ManagementApp.tsx:66-221]()

### Manager Initialization

On mount, `ManagementApp` dispatches `loggedIn()` to verify authentication status and sets `managerHasInitialized` to true.

**Sources:** [packages/desktop-client/src/components/manager/ManagementApp.tsx:81-88]()

### Manager Route Definitions

| State | Route | Component |
|-------|-------|-----------|
| **Logged In** | `/config-server` | `ConfigServer` |
| | `/change-password` | `ChangePassword` |
| | `/` (with files) | `BudgetFileSelection` |
| | `/` (no files) | `WelcomeScreen` |
| | `/user-directory` | `UserDirectoryPage` (Admin) |
| **Logged Out** | `/login` | `Login` |
| | `/openid-cb` | `OpenIdCallback` |
| | `/error` | `Error` |
| | `/config-server` | `ConfigServer` |
| | `/bootstrap` | `Bootstrap` |

**Sources:** [packages/desktop-client/src/components/manager/ManagementApp.tsx:132-208]()

---

## Error Boundaries

The application uses multiple `ErrorBoundary` components to catch and display errors at different levels.

**Sources:** [packages/desktop-client/src/components/App.tsx:220-245](), [packages/desktop-client/src/components/FatalError.tsx:1-240]()

### ErrorFallback Component

When an error occurs in the main application flow, the `ErrorFallback` component renders:

```typescript
function ErrorFallback({ error }: FallbackProps) {
  return (
    <>
      <AppBackground />
      <FatalError error={error} />
    </>
  );
}
```

**Sources:** [packages/desktop-client/src/components/App.tsx:157-164]()

### FatalError Logic

The `FatalError` component handles specific failure types:
- **IDBFailure**: IndexedDB not supported (e.g., private browsing). [packages/desktop-client/src/components/FatalError.tsx:37-48]()
- **SharedArrayBufferMissing**: Browser security requirements not met. [packages/desktop-client/src/components/FatalError.tsx:49-71]()
- **BackendInitFailure**: Failure to load the backend worker. [packages/desktop-client/src/components/FatalError.tsx:72-81]()
- **LazyLoadFailedError**: Failure to load code chunks. [packages/desktop-client/src/components/FatalError.tsx:106-126]()

**Sources:** [packages/desktop-client/src/components/FatalError.tsx:34-126]()

---

# Page: Event Handling & Sync Events

# Event Handling & Sync Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/accounts/accountsSlice.ts](packages/desktop-client/src/accounts/accountsSlice.ts)
- [packages/desktop-client/src/app/appSlice.ts](packages/desktop-client/src/app/appSlice.ts)
- [packages/desktop-client/src/browser-server.js](packages/desktop-client/src/browser-server.js)
- [packages/desktop-client/src/components/App.tsx](packages/desktop-client/src/components/App.tsx)
- [packages/desktop-client/src/components/FatalError.tsx](packages/desktop-client/src/components/FatalError.tsx)
- [packages/desktop-client/src/components/gocardless/GoCardlessLink.tsx](packages/desktop-client/src/components/gocardless/GoCardlessLink.tsx)
- [packages/desktop-client/src/components/reports/index.tsx](packages/desktop-client/src/components/reports/index.tsx)
- [packages/desktop-client/src/components/responsive/index.tsx](packages/desktop-client/src/components/responsive/index.tsx)
- [packages/desktop-client/src/components/util/LoadComponent.tsx](packages/desktop-client/src/components/util/LoadComponent.tsx)
- [packages/desktop-client/src/global-events.ts](packages/desktop-client/src/global-events.ts)
- [packages/desktop-client/src/index.tsx](packages/desktop-client/src/index.tsx)
- [packages/desktop-client/src/redux/store.ts](packages/desktop-client/src/redux/store.ts)
- [packages/desktop-client/src/sync-events.ts](packages/desktop-client/src/sync-events.ts)
- [packages/loot-core/src/server/budget/statements.ts](packages/loot-core/src/server/budget/statements.ts)
- [packages/loot-core/src/server/db/mappings.ts](packages/loot-core/src/server/db/mappings.ts)
- [packages/loot-core/src/server/sync/encoder.ts](packages/loot-core/src/server/sync/encoder.ts)
- [packages/loot-core/src/server/sync/index.ts](packages/loot-core/src/server/sync/index.ts)
- [packages/loot-core/src/server/sync/make-test-message.ts](packages/loot-core/src/server/sync/make-test-message.ts)
- [packages/loot-core/src/server/sync/migrate.test.ts](packages/loot-core/src/server/sync/migrate.test.ts)
- [packages/loot-core/src/server/sync/migrate.ts](packages/loot-core/src/server/sync/migrate.ts)
- [packages/loot-core/src/server/sync/repair.ts](packages/loot-core/src/server/sync/repair.ts)
- [packages/loot-core/src/server/sync/sync.property.test.ts](packages/loot-core/src/server/sync/sync.property.test.ts)
- [packages/loot-core/src/server/sync/sync.test.ts](packages/loot-core/src/server/sync/sync.test.ts)
- [packages/loot-core/src/server/tests/mockSyncServer.ts](packages/loot-core/src/server/tests/mockSyncServer.ts)
- [packages/loot-core/src/shared/errors.test.ts](packages/loot-core/src/shared/errors.test.ts)
- [packages/loot-core/src/shared/errors.ts](packages/loot-core/src/shared/errors.ts)

</details>



This document describes the event-driven architecture that coordinates synchronization, error handling, and state updates across the desktop client. The event system bridges server-side operations with client-side state management through two primary subsystems: global application events and synchronization events.

## Event System Architecture

The event handling system operates through a centralized listener architecture that connects server messages to client state updates, cache invalidation, and user notifications.

Title: Event Handling Data Flow
```mermaid
graph TB
    subgraph "Server / loot-core"
        SERVER["Server Events<br/>connection.ts listen()"]
    end
    
    subgraph "Event Registration (App.tsx)"
        HANDLER["handleGlobalEvents()<br/>global-events.ts"]
        SYNC_HANDLER["listenForSyncEvent()<br/>sync-events.ts"]
    end
    
    subgraph "Event Types"
        GLOBAL["Global Events<br/>server-error<br/>undo-event<br/>orphaned-payees<br/>start-load/finish-load"]
        SYNC["Sync Events<br/>success/applied<br/>error subtypes<br/>unauthorized"]
    end
    
    subgraph "State Management"
        REDUX["Redux Store<br/>notificationsSlice<br/>modalsSlice<br/>appSlice"]
        QUERY["React Query Cache<br/>accountQueries<br/>categoryQueries<br/>payeeQueries"]
    end
    
    subgraph "UI Updates"
        NOTIF["Notifications Component"]
        MODAL["Modals Component"]
    end
    
    SERVER --> HANDLER
    HANDLER --> SYNC_HANDLER
    HANDLER --> GLOBAL
    SYNC_HANDLER --> SYNC
    
    GLOBAL --> REDUX
    SYNC --> REDUX
    GLOBAL --> QUERY
    SYNC --> QUERY
    
    REDUX --> NOTIF
    REDUX --> MODAL
```
**Sources:** [packages/desktop-client/src/components/App.tsx:171-171](), [packages/desktop-client/src/global-events.ts:22-22](), [packages/desktop-client/src/sync-events.ts:20-20]()

## Global Event Listener Initialization

The `App` component initializes all event listeners during the application bootstrap process through the `handleGlobalEvents` function. This occurs in a `useEffect` hook that passes the Redux `store` and React Query `queryClient` to the handlers.

Title: Initialization Sequence
```mermaid
graph LR
    APP["App Component<br/>App.tsx"]
    EFFECT["useEffect Hook<br/>App.tsx:171"]
    HANDLE["handleGlobalEvents()<br/>global-events.ts:22"]
    LISTENERS["Event Listeners<br/>Registered via listen()"]
    CLEANUP["Cleanup Function<br/>global-events.ts:181-196"]
    
    APP --> EFFECT
    EFFECT --> HANDLE
    HANDLE --> LISTENERS
    EFFECT -.on unmount.-> CLEANUP
```
**Sources:** [packages/desktop-client/src/components/App.tsx:171-171](), [packages/desktop-client/src/global-events.ts:22-197]()

## Global Event Types

The `handleGlobalEvents` function registers listeners for multiple server-side events that coordinate application state.

| Event Name | Source | Purpose | Action |
|------------|--------|---------|--------|
| `server-error` | [packages/desktop-client/src/global-events.ts:23-25]() | Generic backend errors | Dispatches `addGenericErrorNotification` |
| `orphaned-payees` | [packages/desktop-client/src/global-events.ts:27-43]() | Unused payees after merge | Pushes `merge-unused-payees` modal |
| `schedules-offline` | [packages/desktop-client/src/global-events.ts:45-49]() | Offline schedule processing | Pushes offline notification modal |
| `undo-event` | [packages/desktop-client/src/global-events.ts:53-125]() | Undo/Redo triggered | Invalidates caches and handles URL/modal restoration |
| `fallback-write-error` | [packages/desktop-client/src/global-events.ts:127-141]() | Multiple tab conflict | Shows "Unable to save changes" notification |
| `indexeddb-quota-error` | [packages/desktop-client/src/global-events.ts:143-149]() | Storage limit reached | Native alert to user |
| `start-load` / `finish-load` | [packages/desktop-client/src/global-events.ts:151-160]() | Budget file loading | Toggles `loadingText` and closes budget UI |
| `api-fetch-redirected` | [packages/desktop-client/src/global-events.ts:177-179]() | API auth redirect | Calls `window.Actual.reload()` |

**Sources:** [packages/desktop-client/src/global-events.ts:22-196]()

## Sync Event System

The sync event system handles cloud synchronization, encryption, and conflict resolution. The `listenForSyncEvent` function monitors the `sync-event` channel.

Title: Sync Event Processing
```mermaid
graph TB
    SYNC["listenForSyncEvent()<br/>sync-events.ts:20"]
    
    subgraph "Unauthorized Handler"
        UNAUTH["type: 'unauthorized'"]
        UNAUTH_NOTIF["addNotification<br/>'Unable to authenticate'"]
    end
    
    subgraph "Success Handler"
        SUCCESS["type: 'success' / 'applied'"]
        SUCCESS_ACTIONS["Invalidate Queries:<br/>- categoryQueries<br/>- payeeQueries<br/>- accountQueries"]
    end
    
    subgraph "Error Handler"
        ERROR["type: 'error'"]
        ERROR_SUBTYPES["Subtypes:<br/>- out-of-sync<br/>- file-old-version<br/>- file-key-mismatch<br/>- encrypt-failure"]
    end
    
    SYNC --> UNAUTH
    SYNC --> SUCCESS
    SYNC --> ERROR
    
    UNAUTH --> UNAUTH_NOTIF
    SUCCESS --> SUCCESS_ACTIONS
    ERROR --> ERROR_SUBTYPES
```
**Sources:** [packages/desktop-client/src/sync-events.ts:20-220]()

### Successful Sync Cache Invalidation
When sync succeeds, targeted cache invalidation occurs based on the `event.tables` property:
- **`prefs`**: Dispatches `loadPrefs()` [packages/desktop-client/src/sync-events.ts:63-65]().
- **`categories` / `category_groups` / `category_mapping`**: Invalidates `categoryQueries.lists()` [packages/desktop-client/src/sync-events.ts:67-75]().
- **`accounts` / `payees` / `payee_mapping`**: Invalidates `payeeQueries.lists()` and `accountQueries.lists()` [packages/desktop-client/src/sync-events.ts:77-92]().

### Sync Error Recovery Workflows
| Subtype | Recovery Action | File Reference |
|---------|-----------------|----------------|
| `out-of-sync` | Offers "Repair" (calls `sync-repair`) or "Reset sync" | [packages/desktop-client/src/sync-events.ts:100-143]() |
| `file-old-version` | Forces "Reset sync" for format migration | [packages/desktop-client/src/sync-events.ts:145-175]() |
| `file-key-mismatch` | Prompts "Reset key" to fix encryption state | [packages/desktop-client/src/sync-events.ts:177-201]() |
| `encrypt-failure` | Prompts for password via `create-encryption-key` modal | [packages/desktop-client/src/sync-events.ts:283-331]() |
| `clock-drift` | Notifies user to check device system time | [packages/desktop-client/src/sync-events.ts:355-364]() |

**Sources:** [packages/desktop-client/src/sync-events.ts:93-384]()

## Undo Event Logic

The `undo-event` handler is critical for maintaining UI consistency when the underlying CRDT data is reverted. It performs two main tasks:
1. **Cache Invalidation**: Checks `undoState.tables` to determine which React Query keys to invalidate (e.g., categories, accounts, payees) [packages/desktop-client/src/global-events.ts:57-85]().
2. **UI Restoration**: Uses `undo.getTaggedState(undoTag)` to restore the previous URL or reopen a modal that was active during the original change [packages/desktop-client/src/global-events.ts:87-124]().

**Sources:** [packages/desktop-client/src/global-events.ts:53-125]()

## Application Lifecycle Events

### Focus and Visibility
The application automatically triggers synchronization based on browser visibility changes.
- **Visibility Change**: When the app becomes visible, it dispatches `sync()` via the `useOnVisible` hook [packages/desktop-client/src/components/App.tsx:178-181]().
- **Focus**: The `App` component listens for window `focus` to re-check scrollbar availability via `checkScrollbars` [packages/desktop-client/src/components/App.tsx:183-192]().

### Software Updates
During initialization in `AppInner`, the app checks if an update is ready for download using `global.Actual.isUpdateReadyForDownload()`. If so, it applies the update immediately [packages/desktop-client/src/components/App.tsx:61-71]().

**Sources:** [packages/desktop-client/src/components/App.tsx:61-192]()

## Error Recovery UI (FatalError)

When an unrecoverable error occurs during initialization or within the React component tree, the `ErrorBoundary` renders the `FatalError` component. This component handles specific technical failures:
- **`IDBFailure`**: IndexedDB storage is unavailable (e.g., Private Browsing) [packages/desktop-client/src/components/FatalError.tsx:37-48]().
- **`SharedArrayBufferMissing`**: Browser environment lacks necessary headers for cross-origin isolation or HTTPS [packages/desktop-client/src/components/FatalError.tsx:49-71]().
- **`BackendInitFailure`**: The worker (`kcab.worker`) failed to load or initialize [packages/desktop-client/src/components/FatalError.tsx:72-81]().
- **`LazyLoadFailedError`**: A failure occurred while dynamically importing a code chunk [packages/desktop-client/src/components/FatalError.tsx:221-222]().

**Sources:** [packages/desktop-client/src/components/FatalError.tsx:34-227](), [packages/desktop-client/src/browser-server.js:72-109]()

---

# Page: Notifications & Error Handling

# Notifications & Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/LoggedInUser.tsx](packages/desktop-client/src/components/LoggedInUser.tsx)
- [packages/desktop-client/src/components/NotesButton.tsx](packages/desktop-client/src/components/NotesButton.tsx)
- [packages/desktop-client/src/components/Notifications.tsx](packages/desktop-client/src/components/Notifications.tsx)
- [packages/desktop-client/src/components/SharedArrayBufferWarning.tsx](packages/desktop-client/src/components/SharedArrayBufferWarning.tsx)
- [packages/desktop-client/src/components/ThemeSelector.tsx](packages/desktop-client/src/components/ThemeSelector.tsx)
- [packages/desktop-client/src/components/Titlebar.tsx](packages/desktop-client/src/components/Titlebar.tsx)
- [packages/desktop-client/src/components/UpdateNotification.tsx](packages/desktop-client/src/components/UpdateNotification.tsx)
- [packages/desktop-client/src/components/common/Link.tsx](packages/desktop-client/src/components/common/Link.tsx)
- [packages/desktop-client/src/components/common/Modal.tsx](packages/desktop-client/src/components/common/Modal.tsx)
- [packages/desktop-client/src/components/modals/AccountAutocompleteModal.tsx](packages/desktop-client/src/components/modals/AccountAutocompleteModal.tsx)
- [packages/desktop-client/src/components/modals/CategoryAutocompleteModal.tsx](packages/desktop-client/src/components/modals/CategoryAutocompleteModal.tsx)
- [packages/desktop-client/src/components/modals/CloseAccountModal.tsx](packages/desktop-client/src/components/modals/CloseAccountModal.tsx)
- [packages/desktop-client/src/components/modals/CreateEncryptionKeyModal.tsx](packages/desktop-client/src/components/modals/CreateEncryptionKeyModal.tsx)
- [packages/desktop-client/src/components/modals/EditFieldModal.tsx](packages/desktop-client/src/components/modals/EditFieldModal.tsx)
- [packages/desktop-client/src/components/modals/FixEncryptionKeyModal.tsx](packages/desktop-client/src/components/modals/FixEncryptionKeyModal.tsx)
- [packages/desktop-client/src/components/modals/PayeeAutocompleteModal.tsx](packages/desktop-client/src/components/modals/PayeeAutocompleteModal.tsx)

</details>



The notification and error handling system provides visual feedback to users when errors occur, actions complete, or user attention is required. This system manages both recoverable errors (displayed as dismissible notifications) and fatal errors (displayed via error boundaries).

---

## System Architecture

```mermaid
graph TB
    subgraph "Error/Event Sources"
        SYNC_ERR["sync-event listen()<br/>(Titlebar.tsx)"]
        GLOBAL_ERR["Global Events<br/>(global-events.ts)"]
        APP_ERR["Application Hooks<br/>(App.tsx, FinancesApp.tsx)"]
        FATAL_ERR["Unhandled Exceptions<br/>(JavaScript errors)"]
    end
    
    subgraph "Notification Management"
        NOTIF_SLICE["Redux Store<br/>notificationsSlice"]
        ADD_NOTIF["addNotification()"]
        GEN_ERR["addGenericErrorNotification()"]
    end
    
    subgraph "Display Layer"
        NOTIF_UI["Notifications Component<br/>(Notifications.tsx)"]
        MODAL_UI["Modal Component<br/>(Modal.tsx)"]
        ERROR_BOUNDARY["ErrorBoundary<br/>(react-error-boundary)"]
        FATAL_UI["FatalError Component<br/>(FatalError.tsx)"]
    end
    
    subgraph "User Actions"
        BUTTON_ACT["Button Actions<br/>(notification.button)"]
        MSG_ACT["Message Actions<br/>(notification.messageActions)"]
        SWIPE["Swipe/Click Dismiss"]
    end
    
    SYNC_ERR --> ADD_NOTIF
    GLOBAL_ERR --> ADD_NOTIF
    APP_ERR --> ADD_NOTIF
    
    ADD_NOTIF --> NOTIF_SLICE
    GEN_ERR --> NOTIF_SLICE
    
    NOTIF_SLICE --> NOTIF_UI
    FATAL_ERR --> ERROR_BOUNDARY
    ERROR_BOUNDARY --> FATAL_UI
    
    NOTIF_UI --> SWIPE
    NOTIF_UI --> BUTTON_ACT
    NOTIF_UI --> MSG_ACT
    
    SWIPE --> REMOVE_NOTIF["removeNotification()"]
    BUTTON_ACT --> REMOVE_NOTIF
    
    style NOTIF_SLICE fill:none
    style NOTIF_UI fill:none
    style ERROR_BOUNDARY fill:none
```

**Sources:** [packages/desktop-client/src/components/Notifications.tsx:1-224](), [packages/desktop-client/src/components/Titlebar.tsx:137-164](), [packages/desktop-client/src/components/common/Modal.tsx:80-85]()

---

## Notification State Management

Notifications are managed through Redux using the `notificationsSlice` reducer. The state structure maintains an array of notifications and optional display insets.

### Redux Actions

| Action | Description | File Reference |
|--------|-------------|---------------|
| `addNotification` | Adds a new notification to the stack | [packages/desktop-client/src/notifications/notificationsSlice:1-50]() |
| `removeNotification` | Removes a notification by ID | [packages/desktop-client/src/notifications/notificationsSlice:18-18]() |
| `addGenericErrorNotification` | Adds a standard server error notification | [packages/desktop-client/src/notifications/notificationsSlice:1-50]() |

### Notification Data Structure

The `NotificationWithId` type defines the shape of a notification object stored in Redux.

| Property | Type | Description |
|----------|------|-------------|
| `id` | `string` | Unique identifier for the notification |
| `type` | `'message' \| 'error' \| 'warning'` | Visual style and severity [packages/desktop-client/src/components/Notifications.tsx:104]() |
| `title` | `string?` | Bold heading text [packages/desktop-client/src/components/Notifications.tsx:105]() |
| `message` | `string` | Main message, supports markdown-style links [packages/desktop-client/src/components/Notifications.tsx:106]() |
| `sticky` | `boolean?` | If true, notification won't auto-dismiss [packages/desktop-client/src/components/Notifications.tsx:109]() |
| `internal` | `string?` | Internal error details logged to console [packages/desktop-client/src/components/Notifications.tsx:110]() |
| `timeout` | `number?` | Custom dismiss timeout in ms (default: 6500) [packages/desktop-client/src/components/Notifications.tsx:112-124]() |
| `button` | `object?` | Primary action button with title and callback [packages/desktop-client/src/components/Notifications.tsx:111]() |
| `messageActions` | `Record?` | Actions callable from inline message links [packages/desktop-client/src/components/Notifications.tsx:108]() |

**Sources:** [packages/desktop-client/src/components/Notifications.tsx:91-113](), [packages/desktop-client/src/notifications/notificationsSlice:19-19]()

---

## Notification Display System

The `Notifications` component renders a stack of up to 3 visible notifications with visual depth effects using `react-spring`.

### Visual Stacking Configuration

| Constant | Value | Description |
|----------|-------|-------------|
| `MAX_VISIBLE_NOTIFICATIONS` | 3 | Max notifications visible in stack [packages/desktop-client/src/components/Notifications.tsx:26]() |
| `SCALE_MULTIPLIER` | 0.05 | Scale reduction per stacked item [packages/desktop-client/src/components/Notifications.tsx:27]() |
| `OPACITY_MULTIPLIER` | 0.2 | Opacity reduction per stacked item [packages/desktop-client/src/components/Notifications.tsx:28]() |
| `Y_OFFSET_PER_LEVEL` | -20 | Vertical offset in pixels per level [packages/desktop-client/src/components/Notifications.tsx:30]() |

**Sources:** [packages/desktop-client/src/components/Notifications.tsx:25-31](), [packages/desktop-client/src/components/Notifications.tsx:149-153]()

### Swipe-to-Dismiss

The system uses `useSwipeable` to handle touch and mouse drag interactions. A threshold of 100px or a velocity of 0.5 triggers the dismissal animation, which eventually calls `onRemove` to purge the item from Redux.

**Sources:** [packages/desktop-client/src/components/Notifications.tsx:173-197]()

### Message Parsing (`compileMessage`)

The `compileMessage` function parses strings for markdown links. It distinguishes between:
- **External Links**: `[Text](http://...)` renders an `<a>` tag via the `Link` component with `variant="external"` [packages/desktop-client/src/components/Notifications.tsx:72-80]().
- **Action Links**: `[Text](#actionName)` triggers a callback from the `messageActions` object [packages/desktop-client/src/components/Notifications.tsx:51-69]().

**Sources:** [packages/desktop-client/src/components/Notifications.tsx:33-89](), [packages/desktop-client/src/components/common/Link.tsx:53-73]()

---

## Sync & Connectivity Feedback

The `Titlebar` and `LoggedInUser` components listen for `sync-event` messages to update UI state and notify users of connectivity issues.

### Titlebar Sync Status
The `ServerSyncButton` tracks the sync state and displays specific tooltips/colors for errors:
- **Offline**: Network error detected [packages/desktop-client/src/components/Titlebar.tsx:154-155]().
- **Local**: File is not a cloud file [packages/desktop-client/src/components/Titlebar.tsx:156-157]().
- **Error**: General sync failure [packages/desktop-client/src/components/Titlebar.tsx:158-159]().

### User Data Initialization
The `LoggedInUser` component attempts to re-initialize user data if a sync event indicates a transition between offline and online states [packages/desktop-client/src/components/LoggedInUser.tsx:77-87]().

**Sources:** [packages/desktop-client/src/components/Titlebar.tsx:137-164](), [packages/desktop-client/src/components/LoggedInUser.tsx:69-88]()

---

## Recoverable Error Modals

Specific user actions trigger dedicated modals for error resolution or sensitive data handling.

| Modal Component | Trigger | Purpose |
|-----------------|---------|---------|
| `FixEncryptionKeyModal` | `key-test` failure | Prompt for budget password to decrypt file [packages/desktop-client/src/components/modals/FixEncryptionKeyModal.tsx:44-62]() |
| `CreateEncryptionKeyModal` | Enabling E2E | Warn about sync resets and password importance [packages/desktop-client/src/components/modals/CreateEncryptionKeyModal.tsx:89-145]() |
| `CloseAccountModal` | Closing account | Handle remaining balances and transfer validation [packages/desktop-client/src/components/modals/CloseAccountModal.tsx:97-120]() |
| `SharedArrayBufferWarning` | Missing browser support | Tooltip warning about potential data loss in non-Electron environments [packages/desktop-client/src/components/SharedArrayBufferWarning.tsx:12-55]() |

**Sources:** [packages/desktop-client/src/components/modals/FixEncryptionKeyModal.tsx:32-186](), [packages/desktop-client/src/components/modals/CreateEncryptionKeyModal.tsx:37-172](), [packages/desktop-client/src/components/SharedArrayBufferWarning.tsx:12-55]()

---

## Fatal Error Handling

For unrecoverable failures that crash the React component tree, the application employs `ErrorBoundary` components and a specialized `FatalError` display.

### Error Boundaries
The `Modal` component wraps its content in an `ErrorBoundary` using `FeatureErrorFallback` as a fallback component to ensure a single modal crash doesn't bring down the entire application [packages/desktop-client/src/components/common/Modal.tsx:80-85](), [packages/desktop-client/src/components/common/Modal.tsx:149-154]().

```mermaid
graph TD
    subgraph "Modal Error Handling"
        M["Modal (Modal.tsx)"]
        EB["ErrorBoundary"]
        MC["ModalContentContainer"]
        FEF["FeatureErrorFallback"]
    end
    
    M --> EB
    EB --> MC
    EB -- "on error" --> FEF
```

**Sources:** [packages/desktop-client/src/components/common/Modal.tsx:80-154]()

### Initialization Failures
The browser worker bridge includes a retry mechanism for loading the backend script. If it fails after the maximum number of retries, it posts an `app-init-failure` message back to the client.

**Sources:** [packages/desktop-client/src/browser-server.js:12-38](), [packages/desktop-client/src/browser-server.js:82-109]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/FinancesApp.tsx](packages/desktop-client/src/components/FinancesApp.tsx)
- [packages/desktop-client/src/components/LoggedInUser.tsx](packages/desktop-client/src/components/LoggedInUser.tsx)
- [packages/desktop-client/src/components/NotesButton.tsx](packages/desktop-client/src/components/NotesButton.tsx)
- [packages/desktop-client/src/components/SharedArrayBufferWarning.tsx](packages/desktop-client/src/components/SharedArrayBufferWarning.tsx)
- [packages/desktop-client/src/components/ThemeSelector.tsx](packages/desktop-client/src/components/ThemeSelector.tsx)
- [packages/desktop-client/src/components/Titlebar.tsx](packages/desktop-client/src/components/Titlebar.tsx)
- [packages/desktop-client/src/components/UpdateNotification.tsx](packages/desktop-client/src/components/UpdateNotification.tsx)
- [packages/desktop-client/src/components/budget/BudgetSummaries.tsx](packages/desktop-client/src/components/budget/BudgetSummaries.tsx)
- [packages/desktop-client/src/components/common/Link.tsx](packages/desktop-client/src/components/common/Link.tsx)
- [packages/desktop-client/src/components/mobile/ActionableGridListItem.tsx](packages/desktop-client/src/components/mobile/ActionableGridListItem.tsx)
- [packages/desktop-client/src/components/mobile/MobileNavTabs.tsx](packages/desktop-client/src/components/mobile/MobileNavTabs.tsx)
- [packages/desktop-client/src/components/mobile/payees/MobilePayeesPage.tsx](packages/desktop-client/src/components/mobile/payees/MobilePayeesPage.tsx)
- [packages/desktop-client/src/components/mobile/payees/PayeesList.tsx](packages/desktop-client/src/components/mobile/payees/PayeesList.tsx)
- [packages/desktop-client/src/components/mobile/payees/PayeesListItem.tsx](packages/desktop-client/src/components/mobile/payees/PayeesListItem.tsx)
- [packages/desktop-client/src/components/modals/EditRuleModal.tsx](packages/desktop-client/src/components/modals/EditRuleModal.tsx)
- [packages/desktop-client/src/components/payees/PayeeRuleCountLabel.tsx](packages/desktop-client/src/components/payees/PayeeRuleCountLabel.tsx)
- [packages/desktop-client/src/components/responsive/narrow.ts](packages/desktop-client/src/components/responsive/narrow.ts)
- [packages/desktop-client/src/components/responsive/wide.ts](packages/desktop-client/src/components/responsive/wide.ts)
- [packages/desktop-client/src/components/sidebar/BudgetName.tsx](packages/desktop-client/src/components/sidebar/BudgetName.tsx)
- [packages/desktop-client/src/components/sidebar/Sidebar.tsx](packages/desktop-client/src/components/sidebar/Sidebar.tsx)
- [packages/desktop-client/src/components/sidebar/index.tsx](packages/desktop-client/src/components/sidebar/index.tsx)
- [packages/desktop-client/src/hooks/usePayeeRuleCounts.ts](packages/desktop-client/src/hooks/usePayeeRuleCounts.ts)
- [packages/desktop-client/src/hooks/useResizeObserver.ts](packages/desktop-client/src/hooks/useResizeObserver.ts)
- [packages/desktop-client/src/hooks/useSyncServerStatus.ts](packages/desktop-client/src/hooks/useSyncServerStatus.ts)
- [packages/desktop-client/src/hooks/useUrlParam.ts](packages/desktop-client/src/hooks/useUrlParam.ts)
- [upcoming-release-notes/complete-mobile-error-boundaries.md](upcoming-release-notes/complete-mobile-error-boundaries.md)

</details>



The User Interface layer provides the visual presentation and interaction layer for Actual Budget's desktop and mobile clients. This document covers the theming system, modal management, table components, shared component library, and UI state management patterns. The UI is built with React and uses `emotion` for CSS-in-JS styling with comprehensive theme support.

For application initialization and routing structure, see [App Initialization & Routing](#3.1). For specific feature UIs like budgeting and transactions, see [Budgeting System](#5) and [Transaction Management](#6).

## UI Architecture Overview

The desktop client UI is structured around several key subsystems that work together to provide a consistent, themeable interface across different platforms (Electron, Web, Mobile).

Actual uses a responsive design approach where `FinancesApp` detects width via `useResponsive` [packages/desktop-client/src/components/FinancesApp.tsx:91]() to switch between desktop-specific components like `FloatableSidebar` [packages/desktop-client/src/components/FinancesApp.tsx:210]() and mobile-specific components like `MobileNavTabs` [packages/desktop-client/src/components/FinancesApp.tsx:33]().

### UI Component Relationships

```mermaid
graph TB
    subgraph "UI Foundation"
        Theme["Theme System<br/>@actual-app/components/theme<br/>CSS Custom Properties"]
        Styles["Style Definitions<br/>@actual-app/components/styles<br/>Common Patterns"]
    end
    
    subgraph "Component Layer"
        ComponentLib["Component Library<br/>@actual-app/components<br/>UI Primitives (View, Text, Button)"]
        Modals["Modal System<br/>modalsSlice.ts<br/>Stack-based Management"]
        Tables["Table System<br/>Virtualized Lists<br/>Keyboard Navigation"]
    end
    
    subgraph "Main Application Layout"
        FinancesApp["FinancesApp.tsx<br/>Main Layout Container"]
        Titlebar["Titlebar.tsx<br/>Global Actions & Sync Status"]
        Sidebar["Sidebar.tsx<br/>Desktop Navigation"]
        MobileNav["MobileNavTabs.tsx<br/>Mobile Swipe Navigation"]
    end
    
    Theme --> Styles
    Styles --> ComponentLib
    
    ComponentLib --> Modals
    ComponentLib --> Tables
    
    FinancesApp --> Titlebar
    FinancesApp --> Sidebar
    FinancesApp --> MobileNav
    
    Modals -.-> FinancesApp
```

**Sources:** [packages/desktop-client/src/components/FinancesApp.tsx:198-230](), [packages/desktop-client/src/components/sidebar/Sidebar.tsx:29-143](), [packages/desktop-client/src/components/mobile/MobileNavTabs.tsx:38-258]()

## Theming System

Actual Budget supports multiple themes (Light, Dark, Midnight, Auto) implemented through CSS custom properties. The `ThemeSelector` component allows users to switch themes at runtime [packages/desktop-client/src/components/ThemeSelector.tsx:23-82](). Themes affect not just colors but also system-level attributes like the `meta-theme-color` for mobile browser chrome [packages/desktop-client/src/components/FinancesApp.tsx:92]().

For details, see [Theming System](#4.1).

**Sources:** [packages/desktop-client/src/components/ThemeSelector.tsx:31-36](), [packages/desktop-client/src/components/FinancesApp.tsx:92]()

## Modal System

The modal system manages a stack-based architecture. Modals are triggered by dispatching actions like `pushModal` or `replaceModal` to the Redux store [packages/desktop-client/src/components/sidebar/Sidebar.tsx:64]().

For details, see [Modal System](#4.2).

### Common Modal Interactions
| Trigger Source | Modal Name | File Reference |
|----------------|------------|----------------|
| Sidebar "Add Account" | `add-account` | [packages/desktop-client/src/components/sidebar/Sidebar.tsx:64]() |
| Budget Name Context Menu | `load-backup` | [packages/desktop-client/src/components/sidebar/BudgetName.tsx:80]() |
| Payee List Item | `edit-rule` | [packages/desktop-client/src/components/mobile/payees/PayeesListItem.tsx]() |

**Sources:** [packages/desktop-client/src/components/sidebar/Sidebar.tsx:63-65](), [packages/desktop-client/src/components/sidebar/BudgetName.tsx:76-81]()

## Table Components

The system utilizes specialized table implementations for desktop and mobile. While desktop uses virtualized grids, mobile often uses `react-aria-components` for accessible, touch-friendly lists.

For details, see [Table Components](#4.3).

### Specialized Mobile List Pattern
Mobile lists often implement swipe-to-action behaviors using `react-spring` and `@use-gesture/react`. The `ActionableGridListItem` provides a reusable wrapper for these swipeable interactions [packages/desktop-client/src/components/mobile/ActionableGridListItem.tsx:20-29]().

```mermaid
classDiagram
    class ActionableGridListItem {
        +actions: ReactNode
        +actionsWidth: number
        +onAction()
        +bind() useDrag
    }
    class PayeesList {
        +payees: PayeeEntity[]
        +onPayeeDelete()
    }
    PayeesList --> ActionableGridListItem : uses
```

**Sources:** [packages/desktop-client/src/components/mobile/ActionableGridListItem.tsx:45-79](), [packages/desktop-client/src/components/mobile/payees/PayeesList.tsx:75-98]()

## Component Library & Storybook

The shared library `@actual-app/components` contains UI primitives. These are designed to be composable and platform-agnostic where possible.

For details, see [Component Library & Storybook](#4.4).

### Key Reusable Components
- **View / Text / Button**: The atomic building blocks of the UI [packages/desktop-client/src/components/common/Link.tsx:5-9]().
- **Link**: A polymorphic component supporting `internal` (React Router), `external`, `button`, and `text` variants [packages/desktop-client/src/components/common/Link.tsx:154-179]().
- **NotesButton**: A standardized trigger for viewing and editing notes attached to various entities (transactions, categories, etc.) [packages/desktop-client/src/components/NotesButton.tsx:28-106]().

**Sources:** [packages/desktop-client/src/components/common/Link.tsx:154-179](), [packages/desktop-client/src/components/NotesButton.tsx:28-36]()

## State Management (Redux & React Query)

Actual uses Redux for global UI state and React Query for data fetching and caching.

For details, see [State Management (Redux & React Query)](#4.5).

### Hybrid State Usage
- **Redux**: Manages `modalStack`, `notifications`, and global preferences like `floatingSidebar` [packages/desktop-client/src/components/sidebar/Sidebar.tsx:37]().
- **React Query**: Manages entity data like `accounts` [packages/desktop-client/src/components/FinancesApp.tsx:98]().
- **Spreadsheet bindings**: Components like `UncategorizedButton` reactively update based on spreadsheet cell values via `useSheetValue` [packages/desktop-client/src/components/Titlebar.tsx:49]().

**Sources:** [packages/desktop-client/src/components/FinancesApp.tsx:98](), [packages/desktop-client/src/components/Titlebar.tsx:49](), [packages/desktop-client/src/components/sidebar/Sidebar.tsx:36-37]()

## Command Bar & Navigation

Navigation is split between the `Sidebar` (desktop) and `MobileNavTabs` (mobile). The `Command Bar` provides a global "Spotlight-style" search for navigation and actions.

For details, see [Command Bar & Navigation](#4.6).

### Navigation Components
- **Titlebar**: Contains sync status (`ServerSyncButton`), privacy toggle (`PrivacyButton`), and theme switching [packages/desktop-client/src/components/Titlebar.tsx:127-134]().
- **MobileNavTabs**: A bottom navigation bar that can be hidden/shown based on scroll direction [packages/desktop-client/src/components/mobile/MobileNavTabs.tsx:163-174]().
- **Sidebar**: A resizable, floatable navigation container for desktop [packages/desktop-client/src/components/sidebar/Sidebar.tsx:73-91]().

**Sources:** [packages/desktop-client/src/components/Titlebar.tsx:72-121](), [packages/desktop-client/src/components/mobile/MobileNavTabs.tsx:95-156](), [packages/desktop-client/src/components/sidebar/Sidebar.tsx:73-91]()

---

# Page: Theming System

# Theming System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/component-library/src/theme.ts](packages/component-library/src/theme.ts)
- [packages/component-library/src/themes/dark.css](packages/component-library/src/themes/dark.css)
- [packages/component-library/src/themes/light.css](packages/component-library/src/themes/light.css)
- [packages/component-library/src/themes/midnight.css](packages/component-library/src/themes/midnight.css)
- [packages/desktop-client/src/build-shims.js](packages/desktop-client/src/build-shims.js)
- [packages/desktop-client/src/components/DevelopmentTopBar.tsx](packages/desktop-client/src/components/DevelopmentTopBar.tsx)
- [packages/desktop-client/src/components/settings/ColorPalette.tsx](packages/desktop-client/src/components/settings/ColorPalette.tsx)
- [packages/desktop-client/src/components/settings/Encryption.tsx](packages/desktop-client/src/components/settings/Encryption.tsx)
- [packages/desktop-client/src/components/settings/Export.tsx](packages/desktop-client/src/components/settings/Export.tsx)
- [packages/desktop-client/src/components/settings/Format.tsx](packages/desktop-client/src/components/settings/Format.tsx)
- [packages/desktop-client/src/components/settings/Reset.tsx](packages/desktop-client/src/components/settings/Reset.tsx)
- [packages/desktop-client/src/components/settings/ThemeInstaller.test.tsx](packages/desktop-client/src/components/settings/ThemeInstaller.test.tsx)
- [packages/desktop-client/src/components/settings/ThemeInstaller.tsx](packages/desktop-client/src/components/settings/ThemeInstaller.tsx)
- [packages/desktop-client/src/components/settings/Themes.tsx](packages/desktop-client/src/components/settings/Themes.tsx)
- [packages/desktop-client/src/components/settings/UI.tsx](packages/desktop-client/src/components/settings/UI.tsx)
- [packages/desktop-client/src/components/settings/index.tsx](packages/desktop-client/src/components/settings/index.tsx)
- [packages/desktop-client/src/components/transactions/SimpleTransactionsTable.tsx](packages/desktop-client/src/components/transactions/SimpleTransactionsTable.tsx)
- [packages/desktop-client/src/data/customThemeCatalog.json](packages/desktop-client/src/data/customThemeCatalog.json)
- [packages/desktop-client/src/hooks/useThemeCatalog.ts](packages/desktop-client/src/hooks/useThemeCatalog.ts)
- [packages/desktop-client/src/style/customThemes.test.ts](packages/desktop-client/src/style/customThemes.test.ts)
- [packages/desktop-client/src/style/customThemes.ts](packages/desktop-client/src/style/customThemes.ts)
- [packages/desktop-client/src/style/theme.tsx](packages/desktop-client/src/style/theme.tsx)
- [packages/desktop-client/src/util/versions.ts](packages/desktop-client/src/util/versions.ts)
- [packages/loot-core/src/shared/environment.browser.ts](packages/loot-core/src/shared/environment.browser.ts)
- [upcoming-release-notes/fix-butterfly-theme-mode.md](upcoming-release-notes/fix-butterfly-theme-mode.md)

</details>



The theming system provides a comprehensive color and styling framework that supports multiple visual themes across the application. It uses CSS custom properties (CSS variables) to enable dynamic theme switching without page reloads, and supports user-installed custom themes via a specialized CSS injection system.

## Architecture Overview

The theming system operates through a multi-layered architecture that bridges user preferences, CSS variables, and React components.

Title: Theming System Data Flow
```mermaid
graph TB
    subgraph "Layer 1: Definitions"
        PALETTE_CSS["palette.css<br/>Base color palette<br/>(hsl/hex)"]
        BUILTIN_CSS["light.css / dark.css<br/>/ midnight.css<br/>Mapping palette to --color-*"]
        CATALOG["customThemeCatalog.json<br/>Pre-defined community themes"]
    end
    
    subgraph "Layer 2: Management"
        PREFS["Global Prefs<br/>theme, preferredDarkTheme,<br/>installedCustomLightTheme"]
        THEME_STYLE["ThemeStyle Component<br/>Injects base CSS"]
        CUSTOM_THEME_STYLE["CustomThemeStyle Component<br/>Injects user CSS & Overrides"]
    end
    
    subgraph "Layer 3: Consumption"
        THEME_OBJ["theme.ts (JS Object)<br/>Maps keys to var(--color-*)"]
        UI_COMPONENTS["React Components<br/>Use theme.pageBackground"]
    end
    
    PALETTE_CSS --> THEME_STYLE
    BUILTIN_CSS --> THEME_STYLE
    PREFS --> THEME_STYLE
    PREFS --> CUSTOM_THEME_STYLE
    CATALOG --> UI_COMPONENTS
    
    THEME_STYLE --> THEME_OBJ
    CUSTOM_THEME_STYLE --> THEME_OBJ
    THEME_OBJ --> UI_COMPONENTS
```

**Sources:** [packages/desktop-client/src/style/theme.tsx:18-23](), [packages/component-library/src/theme.ts:1-126](), [packages/desktop-client/src/data/customThemeCatalog.json:1-10]()

## Theme Definitions and Tokens

Actual Budget uses CSS custom properties (variables) as the source of truth for all colors. These are mapped to a JavaScript `theme` object for use in component styles.

### The `theme` Object
The `theme` object in the component library serves as a proxy to CSS variables. This allows components to remain theme-agnostic.

| Token Category | Example Tokens | Code Reference |
| :--- | :--- | :--- |
| **Page** | `pageBackground`, `pageText`, `pageTextPositive` | [packages/component-library/src/theme.ts:2-15]() |
| **Tables** | `tableBackground`, `tableRowBackgroundHover`, `tableBorder` | [packages/component-library/src/theme.ts:22-37]() |
| **Buttons** | `buttonPrimaryBackground`, `buttonNormalText`, `buttonBareBackgroundHover` | [packages/component-library/src/theme.ts:90-126]() |
| **Semantic** | `numberPositive`, `numberNegative`, `noticeBackground` | [packages/component-library/src/theme.ts:16-18]() |

### Built-in Themes
The application ships with several core themes defined as CSS files:
- **Light**: Default bright theme [packages/desktop-client/src/style/theme.tsx:19]().
- **Dark**: Standard dark theme [packages/desktop-client/src/style/theme.tsx:20]().
- **Midnight**: A high-contrast dark theme [packages/desktop-client/src/style/theme.tsx:21]().
- **Auto**: Follows the system `prefers-color-scheme` [packages/desktop-client/src/style/theme.tsx:22]().

**Sources:** [packages/desktop-client/src/style/theme.tsx:18-23](), [packages/component-library/src/theme.ts:1-126]()

## Theme Switching and Injection

The `ThemeStyle` and `CustomThemeStyle` components are responsible for injecting the correct CSS into the document head based on global preferences.

### The `ThemeStyle` Component
This component monitors the `theme` and `preferredDarkTheme` global preferences. If the theme is set to `auto`, it uses a `MediaQueryList` listener to toggle between light and dark modes dynamically [packages/desktop-client/src/style/theme.tsx:120-134]().

Title: Theme Preference Resolution
```mermaid
sequenceDiagram
    participant U as User
    participant TS as ThemeSettings
    participant P as Preferences (Global)
    participant TStyle as ThemeStyle Component
    participant DOM as Document Head

    U->>TS: Select "Midnight"
    TS->>P: switchTheme('midnight') via useTheme
    P-->>TStyle: Pref Update (Trigger Re-render)
    TStyle->>TStyle: Load midnightThemeCss
    TStyle->>DOM: Update <style> block
```

**Sources:** [packages/desktop-client/src/style/theme.tsx:95-174](), [packages/desktop-client/src/components/settings/Themes.tsx:119-136](), [packages/desktop-client/src/style/theme.tsx:36-39]()

## Custom Themes and Installer

Actual Budget supports installing community themes hosted on GitHub or pasting custom CSS directly.

### Theme Installation Workflow
1. **Catalog Fetching**: The `ThemeInstaller` fetches a curated list of themes using the `useThemeCatalog` hook [packages/desktop-client/src/components/settings/ThemeInstaller.tsx:61-66]().
2. **CSS Validation**: All custom CSS is passed through `validateThemeCss` to prevent unsafe constructs. Only simple values like colors, lengths, and `var()` are permitted [packages/desktop-client/src/style/customThemes.ts:153-209]().
3. **Persistence**: Installed themes are serialized via `serializeInstalledTheme` and stored in the `installedCustomLightTheme` or `installedCustomDarkTheme` global preferences [packages/desktop-client/src/components/settings/Themes.tsx:165-181]().

### Custom CSS Overrides
Users can provide a `customCssOverride` which is injected after all other theme styles in `CustomThemeStyle`, allowing for granular UI tweaks without creating a full theme [packages/desktop-client/src/style/theme.tsx:192-230]().

**Sources:** [packages/desktop-client/src/components/settings/ThemeInstaller.tsx:101-148](), [packages/desktop-client/src/style/customThemes.ts:15-21](), [packages/desktop-client/src/style/theme.tsx:183-200]()

## Implementation Details

### Theme Hooks
- `useTheme()`: Returns the current active theme key and a setter function [packages/desktop-client/src/style/theme.tsx:36-39]().
- `usePreferredDarkTheme()`: Manages which dark variant (`dark` vs `midnight`) is used when the system is in dark mode [packages/desktop-client/src/style/theme.tsx:41-45]().

### Usage in Components
Components consume the theme via the `theme` object, often combined with Emotion's `css` function for styling.

```typescript
// packages/desktop-client/src/components/transactions/SimpleTransactionsTable.tsx
<Row
  style={{
    color: theme.tableText,
    backgroundColor: selected
      ? theme.tableRowBackgroundHighlight
      : index % 2 === 0
        ? theme.tableBackground
        : theme.tableRowBackgroundAlternate,
  }}
>
```

**Sources:** [packages/desktop-client/src/components/transactions/SimpleTransactionsTable.tsx:64-72]()

### Custom Theme Catalog
The catalog provides a list of community-created themes with their repository URLs and primary color previews.

| Theme Name | Repository | Mode |
| :--- | :--- | :--- |
| Demo Theme | `actualbudget/demo-theme` | Light |
| Matrix | `MatissJanis/actualbudget-matrix-theme` | Dark |
| Catppuccin Mocha | `noahjalex/catppuccin-mocha-actual` | Dark |
| Rosé Pine | `PencilKnot/rose-pine-actual` | Dark |
| YNA Theme Dark | `Juulz/YNA-Theme-Dark` | Dark |

**Sources:** [packages/desktop-client/src/data/customThemeCatalog.json:1-326]()

---

# Page: Modal System

# Modal System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/Modals.tsx](packages/desktop-client/src/components/Modals.tsx)
- [packages/desktop-client/src/components/Notifications.tsx](packages/desktop-client/src/components/Notifications.tsx)
- [packages/desktop-client/src/components/common/Modal.tsx](packages/desktop-client/src/components/common/Modal.tsx)
- [packages/desktop-client/src/components/mobile/accounts/AccountTransactions.tsx](packages/desktop-client/src/components/mobile/accounts/AccountTransactions.tsx)
- [packages/desktop-client/src/components/mobile/budget/CategoryTransactions.tsx](packages/desktop-client/src/components/mobile/budget/CategoryTransactions.tsx)
- [packages/desktop-client/src/components/mobile/transactions/TransactionList.tsx](packages/desktop-client/src/components/mobile/transactions/TransactionList.tsx)
- [packages/desktop-client/src/components/mobile/transactions/TransactionListItem.tsx](packages/desktop-client/src/components/mobile/transactions/TransactionListItem.tsx)
- [packages/desktop-client/src/components/mobile/transactions/TransactionListWithBalances.tsx](packages/desktop-client/src/components/mobile/transactions/TransactionListWithBalances.tsx)
- [packages/desktop-client/src/components/modals/AccountAutocompleteModal.tsx](packages/desktop-client/src/components/modals/AccountAutocompleteModal.tsx)
- [packages/desktop-client/src/components/modals/AccountMenuModal.tsx](packages/desktop-client/src/components/modals/AccountMenuModal.tsx)
- [packages/desktop-client/src/components/modals/BudgetPageMenuModal.tsx](packages/desktop-client/src/components/modals/BudgetPageMenuModal.tsx)
- [packages/desktop-client/src/components/modals/CategoryAutocompleteModal.tsx](packages/desktop-client/src/components/modals/CategoryAutocompleteModal.tsx)
- [packages/desktop-client/src/components/modals/CloseAccountModal.tsx](packages/desktop-client/src/components/modals/CloseAccountModal.tsx)
- [packages/desktop-client/src/components/modals/CoverModal.tsx](packages/desktop-client/src/components/modals/CoverModal.tsx)
- [packages/desktop-client/src/components/modals/CreateEncryptionKeyModal.tsx](packages/desktop-client/src/components/modals/CreateEncryptionKeyModal.tsx)
- [packages/desktop-client/src/components/modals/EditFieldModal.tsx](packages/desktop-client/src/components/modals/EditFieldModal.tsx)
- [packages/desktop-client/src/components/modals/FixEncryptionKeyModal.tsx](packages/desktop-client/src/components/modals/FixEncryptionKeyModal.tsx)
- [packages/desktop-client/src/components/modals/HoldBufferModal.tsx](packages/desktop-client/src/components/modals/HoldBufferModal.tsx)
- [packages/desktop-client/src/components/modals/PayeeAutocompleteModal.tsx](packages/desktop-client/src/components/modals/PayeeAutocompleteModal.tsx)
- [packages/desktop-client/src/components/modals/TransferModal.tsx](packages/desktop-client/src/components/modals/TransferModal.tsx)
- [packages/desktop-client/src/hooks/useAccountPreviewTransactions.ts](packages/desktop-client/src/hooks/useAccountPreviewTransactions.ts)
- [packages/desktop-client/src/hooks/useCategoryPreviewTransactions.ts](packages/desktop-client/src/hooks/useCategoryPreviewTransactions.ts)
- [packages/desktop-client/src/modals/modalsSlice.ts](packages/desktop-client/src/modals/modalsSlice.ts)

</details>



The Modal System in Actual Budget provides a centralized mechanism for managing and displaying modal dialogs throughout the application. It handles the rendering, stacking, and lifecycle of modals that present forms, confirmations, menus, and other overlay UI components.

## Architecture Overview

The Modal System consists of four main components:

1.  **Modal State Management**: Redux-based state management for the modal stack [packages/desktop-client/src/modals/modalsSlice.ts:22-30]().
2.  **Modals Component**: Central React component that renders the active modals [packages/desktop-client/src/components/Modals.tsx:93-111]().
3.  **Individual Modal Components**: Specialized components for specific modal types (e.g., `TransferModal`, `CoverModal`) [packages/desktop-client/src/components/modals/TransferModal.tsx:25-145]().
4.  **Modal Actions**: Redux actions (`pushModal`, `closeModal`, `collapseModals`) for controlling the modal lifecycle [packages/desktop-client/src/modals/modalsSlice.ts:314-340]().

### Modal System Architecture Diagram

```mermaid
graph TD
    UIComp["UI Components (e.g., AccountTransactions)"] -->|"dispatch(pushModal)"| ModSlice["modalsSlice.ts"]
    ModSlice -->|"updates"| ModalState["Redux Modal State"]
    ModalState -->|"modalStack"| ModalsComp["Modals.tsx"]
    ModalsComp -->|"renders"| SpecificModal["Specific Modal Components (e.g., TransferModal)"]
    SpecificModal -->|"dispatch(closeModal)"| ModSlice
    
    User([User]) -->|"interacts with"| UIComp
    SpecificModal -->|"displayed to"| User
    
    Location["useLocation()"] -->|"onChange"| AutoClose["Auto closeModal Effect"]
    AutoClose -->|"dispatch"| ModSlice
```

Sources:
- [packages/desktop-client/src/components/Modals.tsx:93-107]()
- [packages/desktop-client/src/modals/modalsSlice.ts:314-340]()
- [packages/desktop-client/src/components/mobile/accounts/AccountTransactions.tsx:181-211]()

## Modal State Management

The modal state is managed through Redux in `modalsSlice.ts`. The state consists of a `modalStack` array, where each entry contains a modal's `name` and `options` [packages/desktop-client/src/modals/modalsSlice.ts:43-312]().

```mermaid
graph TD
    ModalsSlice["modalsSlice.ts"] -->|"provides"| State["Modal State"]
    State -->|"contains"| Stack["modalStack: Modal[]"]
    Stack -->|"contains"| Modal1["Modal: {name: 'transfer', options: {...}}"]
    Stack -->|"contains"| Modal2["Modal: {name: 'category-autocomplete', options: {...}}"]
    
    ModalsSlice -->|"actions"| PushModal["pushModal()"]
    ModalsSlice -->|"actions"| CloseModal["closeModal()"]
    ModalsSlice -->|"actions"| CollapseModals["collapseModals()"]
    
    PushModal -->|"adds to"| Stack
    CloseModal -->|"removes top from"| Stack
    CollapseModals -->|"pops until rootModalName"| Stack
```

The stack structure allows multiple modals to be open simultaneously, with the most recently added modal appearing on top. Components access the modal state using the `useModalState` hook [packages/desktop-client/src/components/Modals.tsx:96]().

Sources:
- [packages/desktop-client/src/modals/modalsSlice.ts:43-340]()
- [packages/desktop-client/src/components/Modals.tsx:96]()

## Modal Rendering System

The `Modals` component in `Modals.tsx` is responsible for rendering all active modals by mapping the `modalStack` to specific React components [packages/desktop-client/src/components/Modals.tsx:109-113]().

The switch statement handles over 50 different modal types, passing `modal.options` as props to the respective components [packages/desktop-client/src/components/Modals.tsx:113-408]().

### Modal Registration Mapping (Selection)

| Modal Name | Component | Purpose |
| :--- | :--- | :--- |
| `transfer` | `TransferModal` | Moving money between categories [packages/desktop-client/src/components/modals/TransferModal.tsx:25]() |
| `cover` | `CoverModal` | Covering overspending from another category [packages/desktop-client/src/components/modals/CoverModal.tsx:26]() |
| `import-transactions` | `ImportTransactionsModal` | Handling file imports for transactions [packages/desktop-client/src/components/Modals.tsx:131]() |
| `add-account` | `CreateAccountModal` | Creating new financial accounts [packages/desktop-client/src/components/Modals.tsx:134]() |
| `scheduled-transaction-menu`| `ScheduledTransactionMenuModal` | Actions for upcoming transactions [packages/desktop-client/src/components/Modals.tsx:327]() |

Sources:
- [packages/desktop-client/src/components/Modals.tsx:113-408]()
- [packages/desktop-client/src/modals/modalsSlice.ts:43-312]()

## Modal Component Structure

Individual modal components use the base `Modal` component from `packages/desktop-client/src/components/common/Modal.tsx`. This base component utilizes `react-aria-components` for accessibility and provides a `ModalHeader` and `ModalCloseButton` [packages/desktop-client/src/components/common/Modal.tsx:51-183]().

### Modal Content Lifecycle

1.  **Mounting**: The `Modal` component deactivates global app hotkeys and enables a specific modal scope [packages/desktop-client/src/components/common/Modal.tsx:67-70]().
2.  **Animation**: Modals use a `ModalContentContainer` that handles entry/exit transforms and opacity [packages/desktop-client/src/components/common/Modal.tsx:192-216]().
3.  **Context**: Modals often wrap content in a `SheetNameProvider` when spreadsheet data access is required [packages/desktop-client/src/components/Modals.tsx:216-218]().
4.  **Z-Index**: Modals are rendered with a fixed z-index of 3000 to ensure they appear above all other UI elements [packages/desktop-client/src/components/common/Modal.tsx:35]().

Sources:
- [packages/desktop-client/src/components/common/Modal.tsx:35-216]()
- [packages/desktop-client/src/components/Modals.tsx:216-218]()

## Integration with Transactions and Budgeting

The modal system is heavily integrated with transaction management and budgeting workflows.

### Scheduled Transactions
When a user clicks a preview (scheduled) transaction in the mobile view, the system dispatches a `pushModal` for the `scheduled-transaction-menu` [packages/desktop-client/src/components/mobile/accounts/AccountTransactions.tsx:181-189](). This modal provides options to post, skip, or complete the schedule via the `send()` platform connection to the `loot-core` worker [packages/desktop-client/src/components/mobile/accounts/AccountTransactions.tsx:194-216]().

### Budget Transfers
The `TransferModal` and `CoverModal` provide UI for reallocating funds. They use `AmountInput` for value entry and often trigger a second modal (`category-autocomplete`) to select the destination or source category [packages/desktop-client/src/components/modals/TransferModal.tsx:57-72](), [packages/desktop-client/src/components/modals/CoverModal.tsx:56-71]().

Sources:
- [packages/desktop-client/src/components/mobile/accounts/AccountTransactions.tsx:181-220]()
- [packages/desktop-client/src/components/modals/TransferModal.tsx:57-72]()
- [packages/desktop-client/src/components/modals/CoverModal.tsx:56-71]()

## Global Lifecycle Management

### Navigation Auto-Close
To prevent stale modals from persisting across different views, the `Modals` component listens for route changes using `useLocation`. If the location changes, it dispatches `closeModal()` to clear the stack [packages/desktop-client/src/components/Modals.tsx:94-107]().

### Hotkey Scoping
The `Modal` component uses `react-hotkeys-hook` to manage keyboard shortcuts. When a modal is opened, it enables a hotkey scope matching the modal's name and disables the "app" scope to prevent background actions [packages/desktop-client/src/components/common/Modal.tsx:64-70]().

### Notification Stacking
While not technically modals, Actual Budget's notifications share similar overlay logic. Notifications are stacked with decreasing opacity and scale using `react-spring` animations [packages/desktop-client/src/components/Notifications.tsx:25-31](). They appear at the same z-index level as modals to ensure visibility [packages/desktop-client/src/components/Notifications.tsx:23]().

Sources:
- [packages/desktop-client/src/components/Modals.tsx:94-107]()
- [packages/desktop-client/src/components/common/Modal.tsx:64-70]()
- [packages/desktop-client/src/components/Notifications.tsx:23-31]()

---

# Page: Table Components

# Table Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/accounts/Account.tsx](packages/desktop-client/src/components/accounts/Account.tsx)
- [packages/desktop-client/src/components/accounts/Header.tsx](packages/desktop-client/src/components/accounts/Header.tsx)
- [packages/desktop-client/src/components/payees/ManagePayees.tsx](packages/desktop-client/src/components/payees/ManagePayees.tsx)
- [packages/desktop-client/src/components/payees/PayeeMenu.tsx](packages/desktop-client/src/components/payees/PayeeMenu.tsx)
- [packages/desktop-client/src/components/payees/PayeeTable.tsx](packages/desktop-client/src/components/payees/PayeeTable.tsx)
- [packages/desktop-client/src/components/payees/PayeeTableRow.tsx](packages/desktop-client/src/components/payees/PayeeTableRow.tsx)
- [packages/desktop-client/src/components/schedules/DiscoverSchedules.tsx](packages/desktop-client/src/components/schedules/DiscoverSchedules.tsx)
- [packages/desktop-client/src/components/schedules/ScheduleLink.tsx](packages/desktop-client/src/components/schedules/ScheduleLink.tsx)
- [packages/desktop-client/src/components/schedules/SchedulesTable.tsx](packages/desktop-client/src/components/schedules/SchedulesTable.tsx)
- [packages/desktop-client/src/components/schedules/StatusBadge.tsx](packages/desktop-client/src/components/schedules/StatusBadge.tsx)
- [packages/desktop-client/src/components/schedules/index.tsx](packages/desktop-client/src/components/schedules/index.tsx)
- [packages/desktop-client/src/components/table.tsx](packages/desktop-client/src/components/table.tsx)
- [packages/desktop-client/src/components/transactions/TransactionList.tsx](packages/desktop-client/src/components/transactions/TransactionList.tsx)
- [packages/desktop-client/src/components/transactions/TransactionsTable.test.tsx](packages/desktop-client/src/components/transactions/TransactionsTable.test.tsx)
- [packages/desktop-client/src/components/transactions/TransactionsTable.tsx](packages/desktop-client/src/components/transactions/TransactionsTable.tsx)
- [packages/desktop-client/src/hooks/useDisplayPayee.tsx](packages/desktop-client/src/hooks/useDisplayPayee.tsx)
- [packages/loot-core/src/mocks/budget.ts](packages/loot-core/src/mocks/budget.ts)
- [packages/loot-core/src/mocks/index.ts](packages/loot-core/src/mocks/index.ts)
- [packages/loot-core/src/shared/transactions.test.ts](packages/loot-core/src/shared/transactions.test.ts)
- [packages/loot-core/src/shared/transactions.ts](packages/loot-core/src/shared/transactions.ts)
- [upcoming-release-notes/fix-schedule-preview-split-payee.md](upcoming-release-notes/fix-schedule-preview-split-payee.md)
- [upcoming-release-notes/search-transfer-prefix-payees.md](upcoming-release-notes/search-transfer-prefix-payees.md)
- [upcoming-release-notes/show-group-column.md](upcoming-release-notes/show-group-column.md)

</details>



The Actual Budget application utilizes a custom virtualized table system designed for high-performance data management and robust keyboard navigation. This system provides the foundation for critical interfaces like the Transactions Table, Payees Table, and Schedules Table.

## Core Table Architecture

The table system is built on a set of composable React components that manage layout, virtualization, and interaction states.

### Component Relationship

```mermaid
classDiagram
    class Table {
        <<Component>>
        +items: Array
        +renderItem: Function
        +navigator: TableNavigator
        +rowHeight: number
        +scrollTo(id)
        +edit(id, field)
    }
    class Row {
        <<Component>>
        +height: number
        +inset: number
        +collapsed: boolean
    }
    class Cell {
        <<Component>>
        +width: string|number
        +name: string
        +exposed: boolean
        +focused: boolean
        +formatter: Function
    }
    class InputCell {
        <<Component>>
        +value: string
        +onUpdate: Function
    }
    class CustomCell {
        <<Component>>
        +children: Function
    }
    class TableNavigator {
        <<Hook>>
        +focusedField: string
        +editingId: string
        +onKeyDown(e)
    }

    Table "1" *-- "many" Row : contains
    Row "1" *-- "many" Cell : contains
    Cell <|-- InputCell : specializes
    Cell <|-- CustomCell : specializes
    Table ..> TableNavigator : uses
```
Sources: [packages/desktop-client/src/components/table.tsx:81-1121](), [packages/desktop-client/src/components/transactions/TransactionsTable.tsx:91-103]()

## Virtualization and Performance

To handle thousands of records (e.g., years of transactions) without performance degradation, Actual uses `react-virtualized-auto-sizer` and a custom `FixedSizeList`.

- **AutoSizer**: Calculates the available dimensions for the table [packages/desktop-client/src/components/table.tsx:1122-1130]().
- **FixedSizeList**: Only renders rows currently within the viewport [packages/desktop-client/src/components/table.tsx:1133-1150]().
- **ROW_HEIGHT**: A constant used to calculate scroll offsets, typically `32` for standard tables [packages/desktop-client/src/components/table.tsx:61-61]() or `43` for schedules [packages/desktop-client/src/components/schedules/SchedulesTable.tsx:64-64]().

## Keyboard Navigation

Keyboard navigation is managed by the `useTableNavigator` hook. It tracks which cell is currently focused and which record is being edited.

| Key | Action | Implementation |
|-----|--------|----------------|
| `ArrowUp` / `ArrowDown` | Move focus between rows | `useTableNavigator` internal state |
| `Tab` / `Shift+Tab` | Move focus between cells | `onKeyDown` handler in `table.tsx` |
| `Enter` | Enter edit mode for a cell | `onExpose` trigger |
| `Escape` | Exit edit mode / Cancel | `fireBlur` or `onKeyDown` logic |

Sources: [packages/desktop-client/src/components/table.tsx:63-73](), [packages/desktop-client/src/components/table.tsx:898-905](), [packages/desktop-client/src/components/transactions/TransactionsTable.tsx:102-102]()

## Specialized Table Implementations

### Transactions Table
The `TransactionsTable` is the most feature-rich implementation, handling complex logic for split transactions and inline editing with autocompletes for accounts, categories, and payees.

```mermaid
flowchart TD
    TT["TransactionsTable"] --> TH["TransactionHeader"]
    TT --> T["Table"]
    T --> TR["Row (Transaction)"]
    TR --> AC["AmountCell (InputCell)"]
    TR --> CC["CategoryCell (CategoryAutocomplete)"]
    TR --> PC["PayeeCell (PayeeAutocomplete)"]
    TR --> DC["DateCell (DateSelect)"]
    
    subgraph "Logic Helpers"
        ST["serializeTransaction"]
        DT["deserializeTransaction"]
        RT["recalculateSplit"]
    end
    
    TT -.-> ST
    TT -.-> DT
    RT -.-> TT
```
Sources: [packages/desktop-client/src/components/transactions/TransactionsTable.tsx:173-182](), [packages/desktop-client/src/components/transactions/table/utils.ts:150-155](), [packages/loot-core/src/shared/transactions.ts:97-111]()

**Split Transactions Logic:**
- `splitTransaction`: Splits a single transaction into a parent and subtransactions [packages/loot-core/src/shared/transactions.ts:249-270]().
- `recalculateSplit`: Ensures the sum of subtransactions matches the parent amount, flagging errors if they differ [packages/loot-core/src/shared/transactions.ts:97-111]().
- `makeChild`: Utility to create a subtransaction linked to a parent, inheriting date and account [packages/loot-core/src/shared/transactions.ts:33-59]().

### Schedules Table
Used for managing recurring transactions. It utilizes `ScheduleAmountCell` to handle approximate (`~`) or between (`±`) amount operators.
- **Operators**: Handles `isapprox` and `isbetween` for flexible scheduled amounts [packages/desktop-client/src/components/schedules/SchedulesTable.tsx:78-92]().
- **Context Menu**: Provides actions like "Post transaction", "Skip", and "Complete" [packages/desktop-client/src/components/schedules/SchedulesTable.tsx:169-208]().

### Payee Table
Manages payees and their associated rules.
- **PayeeTableRow**: Includes a `RuleButton` showing the count of rules associated with that payee [packages/desktop-client/src/components/payees/PayeeTableRow.tsx:36-64]().
- **Merge Logic**: `onMerge` allows combining multiple selected payees into one, prompting for confirmation via `confirm-payees-merge` modal [packages/desktop-client/src/components/payees/ManagePayees.tsx:189-210]().

## Selection System

The selection system uses a provider-pattern to manage checkboxes across virtualized rows.

1. **SelectedProvider**: Wraps the table to provide selection state [packages/desktop-client/src/components/payees/ManagePayees.tsx:20-24]().
2. **SelectCell**: A specialized cell rendering a checkbox or a "subtract" icon for range selection [packages/desktop-client/src/components/table.tsx:629-673]().
3. **useSelectedDispatch**: Hook used to toggle selection of specific IDs or "select all" (often bound to `Cmd+A` / `Ctrl+A`) [packages/desktop-client/src/components/transactions/TransactionsTable.tsx:187-195]().

Sources: [packages/desktop-client/src/components/payees/ManagePayees.tsx:36-50](), [packages/desktop-client/src/components/transactions/TransactionsTable.tsx:205-222]()

## Cell Types Reference

| Component | Description | Source |
|-----------|-------------|--------|
| `Cell` | Base display component with privacy filter support. | [packages/desktop-client/src/components/table.tsx:168]() |
| `InputCell` | Standard text input cell for inline editing. | [packages/desktop-client/src/components/table.tsx:389]() |
| `SelectCell` | Checkbox for row selection with shift-click support. | [packages/desktop-client/src/components/table.tsx:629]() |
| `DeleteCell` | Cell containing a delete icon/button. | [packages/desktop-client/src/components/table.tsx:752]() |
| `Field` | A non-editable cell used for headers or read-only data. | [packages/desktop-client/src/components/table.tsx:81]() |
| `CustomCell` | Allows custom rendering within the standard cell layout. | [packages/desktop-client/src/components/table.tsx:327]() |

Sources: [packages/desktop-client/src/components/table.tsx:81-766]()

---

# Page: Component Library & Storybook

# Component Library & Storybook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/extensions.json](.vscode/extensions.json)
- [packages/api/vite.config.mts](packages/api/vite.config.mts)
- [packages/ci-actions/vitest.config.mts](packages/ci-actions/vitest.config.mts)
- [packages/component-library/.storybook/main.ts](packages/component-library/.storybook/main.ts)
- [packages/component-library/src/Input.tsx](packages/component-library/src/Input.tsx)
- [packages/component-library/vitest.web.config.ts](packages/component-library/vitest.web.config.ts)
- [packages/desktop-client/src/components/common/CalculatorButtons.test.tsx](packages/desktop-client/src/components/common/CalculatorButtons.test.tsx)
- [packages/desktop-client/src/components/common/CalculatorButtons.tsx](packages/desktop-client/src/components/common/CalculatorButtons.tsx)
- [packages/desktop-client/src/components/common/Search.tsx](packages/desktop-client/src/components/common/Search.tsx)
- [packages/desktop-client/src/components/mobile/transactions/AmountInput.tsx](packages/desktop-client/src/components/mobile/transactions/AmountInput.tsx)
- [packages/desktop-client/src/components/mobile/transactions/CalculatorAmountInput.tsx](packages/desktop-client/src/components/mobile/transactions/CalculatorAmountInput.tsx)
- [packages/desktop-client/src/components/mobile/transactions/CalculatorKeyboard.tsx](packages/desktop-client/src/components/mobile/transactions/CalculatorKeyboard.tsx)
- [packages/desktop-client/src/components/mobile/transactions/FocusableAmountInput.tsx](packages/desktop-client/src/components/mobile/transactions/FocusableAmountInput.tsx)
- [packages/desktop-client/src/components/mobile/transactions/SplitAmountInput.tsx](packages/desktop-client/src/components/mobile/transactions/SplitAmountInput.tsx)
- [packages/desktop-client/src/components/sort.tsx](packages/desktop-client/src/components/sort.tsx)
- [packages/desktop-client/src/components/util/AmountInput.tsx](packages/desktop-client/src/components/util/AmountInput.tsx)
- [packages/desktop-client/src/hooks/useMergedRefs.ts](packages/desktop-client/src/hooks/useMergedRefs.ts)
- [packages/desktop-client/src/hooks/usePrevious.ts](packages/desktop-client/src/hooks/usePrevious.ts)
- [packages/desktop-client/src/hooks/useProperFocus.tsx](packages/desktop-client/src/hooks/useProperFocus.tsx)
- [packages/desktop-client/vite.config.mts](packages/desktop-client/vite.config.mts)
- [packages/loot-core/vite.config.mts](packages/loot-core/vite.config.mts)
- [packages/loot-core/vite.desktop.config.mts](packages/loot-core/vite.desktop.config.mts)
- [packages/loot-core/vitest.config.ts](packages/loot-core/vitest.config.ts)
- [packages/loot-core/vitest.web.config.ts](packages/loot-core/vitest.web.config.ts)
- [packages/sync-server/vitest.config.ts](packages/sync-server/vitest.config.ts)
- [upcoming-release-notes/react-compiler-js-ts.md](upcoming-release-notes/react-compiler-js-ts.md)

</details>



This document covers the `@actual-app/components` package, which contains reusable UI primitives, and the Storybook setup used to develop and document these components in isolation. This page focuses on the infrastructure, configuration, and specific implementation of key UI components like Autocompletes, Amount Inputs, and Date Selectors.

For information about the modal system architecture, see [Modal System](#4.2). For the theming system that provides color variables, see [Theming System](#4.1).

---

## Package Structure

The component library is located in the `packages/component-library` directory and provides reusable UI primitives consumed by the desktop client. The package is part of the monorepo structure and depends on the desktop client's theme definitions for color variables.

```mermaid
graph TB
    subgraph "packages/component-library"
        COMP["Component Library<br/>UI Primitives"]
        SB_DIR[".storybook/<br/>Configuration"]
        PREVIEW["main.ts<br/>Storybook Config"]
        VITEST_WEB["vitest.web.config.ts<br/>Web Testing"]
    end
    
    subgraph "packages/desktop-client"
        THEMES["src/style/themes/<br/>light.ts, dark.ts,<br/>midnight.ts"]
        DC_APP["Desktop Client<br/>React Application"]
        AUTO["src/components/autocomplete/<br/>Specialized Autocompletes"]
        VITE_CFG["vite.config.mts<br/>Build Config"]
    end
    
    subgraph "Build Artifacts"
        STATIC["storybook-static/<br/>Static Site"]
        LOGS["storybook.log<br/>Build Logs"]
    end
    
    SB_DIR --> PREVIEW
    PREVIEW --> THEMES
    COMP --> THEMES
    DC_APP --> COMP
    DC_APP --> AUTO
    AUTO --> COMP
    
    SB_DIR --> STATIC
    SB_DIR --> LOGS
    VITE_CFG --> COMP
```

**Sources:** [packages/component-library/.storybook/main.ts:20-36](), [packages/desktop-client/vite.config.mts:25-31](), [.gitignore:102-103]()

---

## UI Primitive Components

The application relies on several complex primitive components that handle user input with specific financial and accounting constraints.

### Autocomplete System
The `Autocomplete` component is a highly customizable wrapper around `Downshift`. It provides the base logic for filtering, keyboard navigation, and popover management.

Key specialized implementations include:
*   **`CategoryAutocomplete`**: Handles nested category groups, split transaction options, and displays budget balances.
*   **`PayeeAutocomplete`**: Manages favorite payees, transfer accounts, and nearby payees using geolocation.
*   **`AccountAutocomplete`**: Groups accounts by status (On budget, Off budget, Closed).

### AmountInput
The `AmountInput` [packages/desktop-client/src/components/util/AmountInput.tsx:45-62]() is a specialized field for currency entry.
*   **Sign Toggle**: It includes a button to switch between positive and negative values using `onSwitch` [packages/desktop-client/src/components/util/AmountInput.tsx:119-129](). It renders `SvgSubtract` or `SvgAdd` based on the current `symbol` state [packages/desktop-client/src/components/util/AmountInput.tsx:192-198]().
*   **Auto-Decimals**: Can automatically format input as decimals (e.g., typing "100" becomes "1.00") if the `autoDecimals` prop is enabled [packages/desktop-client/src/components/util/AmountInput.tsx:133-141]().
*   **Financial Formatting**: Uses the `useFormat` hook to toggle between edit mode (plain numbers via `format.forEdit`) and display mode (formatted currency via `format(value, 'financial')`) [packages/desktop-client/src/components/util/AmountInput.tsx:72-80]().
*   **Focus Management**: Automatically selects the input text on focus [packages/desktop-client/src/components/util/AmountInput.tsx:220-225]().

### Mobile Amount Inputs
For mobile interfaces, Actual uses specialized components:
*   **`FocusableAmountInput`**: A wrapper that handles negative/positive toggling specifically for touch interfaces [packages/desktop-client/src/components/mobile/transactions/FocusableAmountInput.tsx:182-196]().
*   **`AmountInput` (Mobile)**: Uses a hidden text input synchronized with a visual `Text` element to provide a custom typing experience [packages/desktop-client/src/components/mobile/transactions/FocusableAmountInput.tsx:41-56]().

---

## Data Flow: Autocomplete Selection

This diagram illustrates how a user interaction in a specialized Autocomplete (like `CategoryAutocomplete`) flows through the system to update the application state.

```mermaid
sequenceDiagram
    participant User
    participant CA as CategoryAutocomplete
    participant AC as Autocomplete (Base)
    participant DS as Downshift
    participant CB as onSelect Callback

    User->>CA: Types "Groceries"
    CA->>AC: filterSuggestions()
    AC->>DS: Render items
    User->>DS: Clicks "Food: Groceries"
    DS->>AC: onSelect(item)
    AC->>CA: onSelect(id, name)
    CA->>CB: onSubmit(field, value)
```

**Sources:** [packages/desktop-client/src/components/util/AmountInput.tsx:230-236](), [packages/desktop-client/src/components/common/Search.tsx:73-79]()

---

## Styling and Layout Utilities

The UI uses a combination of Emotion for CSS-in-JS and shared style objects.

### Search Component
The `Search` component [packages/desktop-client/src/components/common/Search.tsx:24-33]() provides a standardized search bar with a clear button. It utilizes `baseInputStyle` for consistency and dynamically adjusts its border and background based on whether it is rendered within a modal (`isInModal`) [packages/desktop-client/src/components/common/Search.tsx:41-60]().

### Drag and Drop
Sorting and reordering (e.g., categories or accounts) is handled via `react-dnd`.
*   **`useDraggable`**: Initializes the drag source and handles state changes (`start`, `preview`, `end`) via the `onDragChange` callback [packages/desktop-client/src/components/sort.tsx:38-43]().
*   **`useDroppable`**: Manages the drop target, calculating the `dropPos` (`top` or `bottom`) based on the mouse position relative to the target's bounding rectangle [packages/desktop-client/src/components/sort.tsx:90-95]().
*   **`DropHighlight`**: A visual indicator component that renders a line between items during a drag operation, utilizing `DropHighlightPosContext` to adjust offsets for the first or last items in a list [packages/desktop-client/src/components/sort.tsx:162-174]().

**Sources:** [packages/desktop-client/src/components/sort.tsx:109-117](), [packages/desktop-client/src/components/sort.tsx:178-192]()

---

## Storybook Configuration

Storybook is configured to mirror the application's runtime environment as closely as possible.

### Build and Plugin Setup
Storybook uses Vite as the core framework [packages/component-library/.storybook/main.ts:32](). The configuration includes:
*   **React Compiler**: Integration of the React compiler via `@rolldown/plugin-babel` and `reactCompilerPreset` [packages/component-library/.storybook/main.ts:43-47]().
*   **Addons**: Includes `@storybook/addon-a11y` for accessibility testing and `@storybook/addon-docs` for documentation [packages/component-library/.storybook/main.ts:27-31]().
*   **Static Assets**: Static files are served from the `./public` directory [packages/component-library/.storybook/main.ts:36]().

### Testing Infrastructure
The component library uses Vitest for web-based testing with `jsdom` [packages/component-library/vitest.web.config.ts:10-12]().
*   **Environment**: Tests are configured to run in a browser-like environment using `jsdom`.
*   **Coverage**: The test suite includes all files matching `src/**/*.web.test.(js|jsx|ts|tsx)` [packages/component-library/vitest.web.config.ts:14]().

**Sources:** [packages/component-library/.storybook/main.ts:4-6](), [packages/component-library/vitest.web.config.ts:1-8]()

---

# Page: State Management (Redux & React Query)

# State Management (Redux & React Query)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/accounts/accountsSlice.ts](packages/desktop-client/src/accounts/accountsSlice.ts)
- [packages/desktop-client/src/app/appSlice.ts](packages/desktop-client/src/app/appSlice.ts)
- [packages/desktop-client/src/browser-server.js](packages/desktop-client/src/browser-server.js)
- [packages/desktop-client/src/components/App.tsx](packages/desktop-client/src/components/App.tsx)
- [packages/desktop-client/src/components/FatalError.tsx](packages/desktop-client/src/components/FatalError.tsx)
- [packages/desktop-client/src/components/gocardless/GoCardlessLink.tsx](packages/desktop-client/src/components/gocardless/GoCardlessLink.tsx)
- [packages/desktop-client/src/global-events.ts](packages/desktop-client/src/global-events.ts)
- [packages/desktop-client/src/hooks/useGlobalPref.ts](packages/desktop-client/src/hooks/useGlobalPref.ts)
- [packages/desktop-client/src/hooks/useMetadataPref.ts](packages/desktop-client/src/hooks/useMetadataPref.ts)
- [packages/desktop-client/src/hooks/useSyncedPref.ts](packages/desktop-client/src/hooks/useSyncedPref.ts)
- [packages/desktop-client/src/hooks/useSyncedPrefs.ts](packages/desktop-client/src/hooks/useSyncedPrefs.ts)
- [packages/desktop-client/src/index.tsx](packages/desktop-client/src/index.tsx)
- [packages/desktop-client/src/prefs/prefsSlice.ts](packages/desktop-client/src/prefs/prefsSlice.ts)
- [packages/desktop-client/src/redux/store.ts](packages/desktop-client/src/redux/store.ts)
- [packages/desktop-client/src/sync-events.ts](packages/desktop-client/src/sync-events.ts)
- [packages/loot-core/migrations/1759842823172_add_isGlobal_to_preferences.sql](packages/loot-core/migrations/1759842823172_add_isGlobal_to_preferences.sql)
- [packages/loot-core/src/server/preferences/app.ts](packages/loot-core/src/server/preferences/app.ts)

</details>



Actual uses a hybrid state management approach that leverages both Redux and React Query. Redux manages application state (modals, notifications, UI preferences), while React Query manages server state (accounts, categories, payees). This separation aligns with the "local-first" architecture where server state is cached and automatically synchronized.

For information about the synchronization system that triggers cache invalidation, see [2.3 Synchronization & Cloud Storage](). For information about preferences storage, see [7.2 Preferences System]().

## Hybrid State Architecture

The desktop client separates concerns between two state management systems:

**React Query** handles server state:
- Accounts list [packages/desktop-client/src/accounts/index.ts:1-20]()
- Categories and category groups [packages/desktop-client/src/budget/index.ts:1-20]()
- Payees [packages/desktop-client/src/payees/index.ts:1-20]()
- Any data fetched from `loot-core` handlers via `send()` or custom AQL queries [packages/desktop-client/src/index.tsx:80-82]()

**Redux** handles application state:
- Modal stack [packages/desktop-client/src/modals/modalsSlice.ts:1-50]()
- Notifications [packages/desktop-client/src/notifications/notificationsSlice.ts:1-50]()
- UI preferences (Local, Global, and Synced) [packages/desktop-client/src/prefs/prefsSlice.ts:1-50]()
- Sync status and application loading states [packages/desktop-client/src/app/appSlice.ts:14-35]()
- Account syncing status and failed sync states [packages/desktop-client/src/accounts/accountsSlice.ts:11-23]()

### System Data Flow

The following diagram illustrates how global events bridge the gap between the backend and the two state management systems.

```mermaid
graph TB
    subgraph "React Query - Server State"
        QC["QueryClient<br/>(window.__TANSTACK_QUERY_CLIENT__)"]
        AQ["accountQueries.lists()"]
        CQ["categoryQueries.lists()"]
        PQ["payeeQueries.lists()"]
        
        QC --> AQ
        QC --> CQ
        QC --> PQ
    end
    
    subgraph "Redux - Application State"
        Store["Redux Store<br/>(configureAppStore)"]
        Modals["modalsSlice"]
        Notifs["notificationsSlice"]
        Prefs["prefsSlice"]
        App["appSlice"]
        AccS["accountsSlice"]
        
        Store --> Modals
        Store --> Notifs
        Store --> Prefs
        Store --> App
        Store --> AccS
    end
    
    subgraph "Event System (global-events.ts)"
        SyncEv["listen('sync-event')"]
        UndoEv["listen('undo-event')"]
        LoadEv["listen('start-load' / 'finish-load')"]
    end
    
    SyncEv -->|"invalidateQueries"| QC
    SyncEv -->|"dispatch(loadPrefs)"| Store
    UndoEv -->|"invalidateQueries"| QC
    UndoEv -->|"dispatch(replaceModal)"| Store
    LoadEv -->|"dispatch(setAppState)"| Store
    
    Server["loot-core handlers"] -->|"send()"| QC
    Server -->|"listen()"| SyncEv
    Server -->|"listen()"| UndoEv
    Server -->|"listen()"| LoadEv
```

Sources: [packages/desktop-client/src/index.tsx:31-34](), [packages/desktop-client/src/redux/store.ts:47-57](), [packages/desktop-client/src/global-events.ts:22-196](), [packages/desktop-client/src/sync-events.ts:20-93](), [packages/desktop-client/src/app/appSlice.ts:131-149]()

## React Query for Server State

### QueryClient Configuration

The `QueryClient` is initialized in the entry point and provided to the entire React tree. It is also attached to the `window` object to allow programmatic access from the main process or developer console.

```typescript
const queryClient = new QueryClient();
window.__TANSTACK_QUERY_CLIENT__ = queryClient; // [packages/desktop-client/src/index.tsx:32]()

const store = configureAppStore({ queryClient }); // [packages/desktop-client/src/index.tsx:34]()
```

Sources: [packages/desktop-client/src/index.tsx:31-34](), [packages/desktop-client/src/index.tsx:90-99]()

### Cache Invalidation Patterns

React Query caches are invalidated primarily through global listeners that react to backend changes.

**1. Sync Events**
When the `loot-core` backend emits a `sync-event`, the client identifies which tables changed and invalidates the corresponding queries [packages/desktop-client/src/sync-events.ts:46-92]().

```typescript
// [packages/desktop-client/src/sync-events.ts:67-92]()
if (tables.includes('categories')) {
  void queryClient.invalidateQueries({ queryKey: categoryQueries.lists() });
}
if (tables.includes('accounts')) {
  void queryClient.invalidateQueries({ queryKey: accountQueries.lists() });
}
```

**2. Undo/Redo Events**
Undo operations provide a list of affected tables, allowing precise cache invalidation.

```typescript
// [packages/desktop-client/src/global-events.ts:53-85]()
const unlistenUndo = listen('undo-event', undoState => {
  const { tables } = undoState;
  if (tables.includes('categories')) {
    promises.push(queryClient.invalidateQueries({ queryKey: categoryQueries.lists() }));
  }
  if (tables.includes('accounts')) {
    promises.push(queryClient.invalidateQueries({ queryKey: accountQueries.lists() }));
  }
});
```

Sources: [packages/desktop-client/src/sync-events.ts:61-92](), [packages/desktop-client/src/global-events.ts:53-125]()

## Redux for Application State

The Redux store is the source of truth for UI orchestration. It is configured using Redux Toolkit and includes a specialized middleware to catch and notify on rejected asynchronous actions [packages/desktop-client/src/redux/store.ts:59-74]().

### Store Composition

| Slice Name | Purpose | Key File |
| :--- | :--- | :--- |
| `modals` | Manages the stack of open dialogs. | [packages/desktop-client/src/modals/modalsSlice.ts]() |
| `notifications` | Handles global toast messages and error alerts. | [packages/desktop-client/src/notifications/notificationsSlice.ts]() |
| `prefs` | Stores local, global, and synced user preferences. | [packages/desktop-client/src/prefs/prefsSlice.ts]() |
| `app` | Application lifecycle, sync status, and version info. | [packages/desktop-client/src/app/appSlice.ts]() |
| `account` | Tracks bank sync progress and errors per account. | [packages/desktop-client/src/accounts/accountsSlice.ts]() |
| `transactions` | UI highlights for new/matched transactions. | [packages/desktop-client/src/transactions/transactionsSlice.ts]() |
| `budgetfiles` | Managing local and remote budget files. | [packages/desktop-client/src/budgetfiles/budgetfilesSlice.ts]() |

Sources: [packages/desktop-client/src/redux/store.ts:47-57](), [packages/desktop-client/src/index.tsx:16-29](), [packages/desktop-client/src/accounts/accountsSlice.ts:47-86]()

### Preference Hooks

Actual provides specialized hooks for interacting with the `prefs` slice, abstracting the dispatch and selector logic:
- `useSyncedPref`: Accesses and updates preferences synchronized across devices via CRDTs [packages/desktop-client/src/hooks/useSyncedPref.ts:12-29]().
- `useGlobalPref`: Accesses preferences stored in the local environment (e.g., theme, language).
- `useMetadataPref`: Accesses file-specific metadata (e.g., budget ID).

Sources: [packages/desktop-client/src/hooks/useSyncedPref.ts:12-29](), [packages/desktop-client/src/hooks/useSyncedPrefs.ts:11-22]()

## Lifecycle and Error Management

### Global Event Initialization
The `handleGlobalEvents` function is called during the main `App` component's mount phase. It establishes the listeners that sync Redux and React Query with the backend, such as `server-error`, `sync-event`, and `undo-event` [packages/desktop-client/src/global-events.ts:22-196]().

### Fatal Error Handling
If an unrecoverable error occurs in the state or UI (such as IndexedDB failure or missing `SharedArrayBuffer`), the `ErrorBoundary` in `App.tsx` catches it and renders the `FatalError` component [packages/desktop-client/src/components/App.tsx:220](). 

The `FatalError` component provides specific messaging based on the error type [packages/desktop-client/src/components/FatalError.tsx:34-90]() and offers a "Restart app" button which triggers `window.Actual.relaunch()` [packages/desktop-client/src/components/FatalError.tsx:230-233]().

Sources: [packages/desktop-client/src/components/App.tsx:171-220](), [packages/desktop-client/src/global-events.ts:22-196](), [packages/desktop-client/src/components/FatalError.tsx:34-104](), [packages/desktop-client/src/components/FatalError.tsx:194-235]()

---

# Page: Command Bar & Navigation

# Command Bar & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/e2e/help-menu.test.ts](packages/desktop-client/e2e/help-menu.test.ts)
- [packages/desktop-client/e2e/help-menu.test.ts-snapshots/Help-menu-Check-the-help-menu-visuals-1-chromium-linux.png](packages/desktop-client/e2e/help-menu.test.ts-snapshots/Help-menu-Check-the-help-menu-visuals-1-chromium-linux.png)
- [packages/desktop-client/e2e/help-menu.test.ts-snapshots/Help-menu-Check-the-help-menu-visuals-2-chromium-linux.png](packages/desktop-client/e2e/help-menu.test.ts-snapshots/Help-menu-Check-the-help-menu-visuals-2-chromium-linux.png)
- [packages/desktop-client/e2e/help-menu.test.ts-snapshots/Help-menu-Check-the-help-menu-visuals-3-chromium-linux.png](packages/desktop-client/e2e/help-menu.test.ts-snapshots/Help-menu-Check-the-help-menu-visuals-3-chromium-linux.png)
- [packages/desktop-client/e2e/help-menu.test.ts-snapshots/Help-menu-Check-the-keyboard-shortcuts-modal-visuals-1-chromium-linux.png](packages/desktop-client/e2e/help-menu.test.ts-snapshots/Help-menu-Check-the-keyboard-shortcuts-modal-visuals-1-chromium-linux.png)
- [packages/desktop-client/e2e/help-menu.test.ts-snapshots/Help-menu-Check-the-keyboard-shortcuts-modal-visuals-2-chromium-linux.png](packages/desktop-client/e2e/help-menu.test.ts-snapshots/Help-menu-Check-the-keyboard-shortcuts-modal-visuals-2-chromium-linux.png)
- [packages/desktop-client/e2e/help-menu.test.ts-snapshots/Help-menu-Check-the-keyboard-shortcuts-modal-visuals-3-chromium-linux.png](packages/desktop-client/e2e/help-menu.test.ts-snapshots/Help-menu-Check-the-keyboard-shortcuts-modal-visuals-3-chromium-linux.png)
- [packages/desktop-client/e2e/help-menu.test.ts-snapshots/Help-menu-Check-the-keyboard-shortcuts-modal-visuals-4-chromium-linux.png](packages/desktop-client/e2e/help-menu.test.ts-snapshots/Help-menu-Check-the-keyboard-shortcuts-modal-visuals-4-chromium-linux.png)
- [packages/desktop-client/e2e/help-menu.test.ts-snapshots/Help-menu-Check-the-keyboard-shortcuts-modal-visuals-5-chromium-linux.png](packages/desktop-client/e2e/help-menu.test.ts-snapshots/Help-menu-Check-the-keyboard-shortcuts-modal-visuals-5-chromium-linux.png)
- [packages/desktop-client/e2e/help-menu.test.ts-snapshots/Help-menu-Check-the-keyboard-shortcuts-modal-visuals-6-chromium-linux.png](packages/desktop-client/e2e/help-menu.test.ts-snapshots/Help-menu-Check-the-keyboard-shortcuts-modal-visuals-6-chromium-linux.png)
- [packages/desktop-client/e2e/help-menu.test.ts-snapshots/Help-menu-Check-the-keyboard-shortcuts-modal-visuals-7-chromium-linux.png](packages/desktop-client/e2e/help-menu.test.ts-snapshots/Help-menu-Check-the-keyboard-shortcuts-modal-visuals-7-chromium-linux.png)
- [packages/desktop-client/e2e/help-menu.test.ts-snapshots/Help-menu-Check-the-keyboard-shortcuts-modal-visuals-8-chromium-linux.png](packages/desktop-client/e2e/help-menu.test.ts-snapshots/Help-menu-Check-the-keyboard-shortcuts-modal-visuals-8-chromium-linux.png)
- [packages/desktop-client/e2e/help-menu.test.ts-snapshots/Help-menu-Check-the-keyboard-shortcuts-modal-visuals-9-chromium-linux.png](packages/desktop-client/e2e/help-menu.test.ts-snapshots/Help-menu-Check-the-keyboard-shortcuts-modal-visuals-9-chromium-linux.png)
- [packages/desktop-client/e2e/transactions.mobile.test.ts-snapshots/Mobile-Transactions-creates-a-transaction-via-footer-button-7-chromium-linux.png](packages/desktop-client/e2e/transactions.mobile.test.ts-snapshots/Mobile-Transactions-creates-a-transaction-via-footer-button-7-chromium-linux.png)
- [packages/desktop-client/e2e/transactions.mobile.test.ts-snapshots/Mobile-Transactions-creates-a-transaction-via-footer-button-8-chromium-linux.png](packages/desktop-client/e2e/transactions.mobile.test.ts-snapshots/Mobile-Transactions-creates-a-transaction-via-footer-button-8-chromium-linux.png)
- [packages/desktop-client/src/components/FinancesApp.tsx](packages/desktop-client/src/components/FinancesApp.tsx)
- [packages/desktop-client/src/components/budget/BudgetSummaries.tsx](packages/desktop-client/src/components/budget/BudgetSummaries.tsx)
- [packages/desktop-client/src/components/mobile/ActionableGridListItem.tsx](packages/desktop-client/src/components/mobile/ActionableGridListItem.tsx)
- [packages/desktop-client/src/components/mobile/MobileNavTabs.tsx](packages/desktop-client/src/components/mobile/MobileNavTabs.tsx)
- [packages/desktop-client/src/components/mobile/accounts/AccountPage.tsx](packages/desktop-client/src/components/mobile/accounts/AccountPage.tsx)
- [packages/desktop-client/src/components/mobile/payees/MobilePayeesPage.tsx](packages/desktop-client/src/components/mobile/payees/MobilePayeesPage.tsx)
- [packages/desktop-client/src/components/mobile/payees/PayeesList.tsx](packages/desktop-client/src/components/mobile/payees/PayeesList.tsx)
- [packages/desktop-client/src/components/mobile/payees/PayeesListItem.tsx](packages/desktop-client/src/components/mobile/payees/PayeesListItem.tsx)
- [packages/desktop-client/src/components/modals/EditRuleModal.tsx](packages/desktop-client/src/components/modals/EditRuleModal.tsx)
- [packages/desktop-client/src/components/modals/KeyboardShortcutModal.tsx](packages/desktop-client/src/components/modals/KeyboardShortcutModal.tsx)
- [packages/desktop-client/src/components/payees/PayeeRuleCountLabel.tsx](packages/desktop-client/src/components/payees/PayeeRuleCountLabel.tsx)
- [packages/desktop-client/src/components/responsive/narrow.ts](packages/desktop-client/src/components/responsive/narrow.ts)
- [packages/desktop-client/src/components/responsive/wide.ts](packages/desktop-client/src/components/responsive/wide.ts)
- [packages/desktop-client/src/components/sidebar/Account.test.tsx](packages/desktop-client/src/components/sidebar/Account.test.tsx)
- [packages/desktop-client/src/components/sidebar/Account.tsx](packages/desktop-client/src/components/sidebar/Account.tsx)
- [packages/desktop-client/src/components/sidebar/Accounts.tsx](packages/desktop-client/src/components/sidebar/Accounts.tsx)
- [packages/desktop-client/src/components/sidebar/BudgetName.tsx](packages/desktop-client/src/components/sidebar/BudgetName.tsx)
- [packages/desktop-client/src/components/sidebar/Sidebar.tsx](packages/desktop-client/src/components/sidebar/Sidebar.tsx)
- [packages/desktop-client/src/components/sidebar/index.tsx](packages/desktop-client/src/components/sidebar/index.tsx)
- [packages/desktop-client/src/hooks/usePayeeRuleCounts.ts](packages/desktop-client/src/hooks/usePayeeRuleCounts.ts)
- [packages/desktop-client/src/hooks/useResizeObserver.ts](packages/desktop-client/src/hooks/useResizeObserver.ts)
- [packages/desktop-client/src/hooks/useSyncServerStatus.ts](packages/desktop-client/src/hooks/useSyncServerStatus.ts)
- [packages/desktop-client/src/hooks/useUrlParam.ts](packages/desktop-client/src/hooks/useUrlParam.ts)
- [upcoming-release-notes/complete-mobile-error-boundaries.md](upcoming-release-notes/complete-mobile-error-boundaries.md)

</details>



The navigation system in Actual Budget provides a unified interface for traversing the application across desktop and mobile platforms. It centers around a `cmdk`-based global command bar for rapid search and execution, a responsive sidebar for desktop users, and a gesture-based tab system for mobile users.

## Command Bar

The `CommandBar` component serves as a global search and navigation utility, allowing users to quickly access pages, search accounts, or execute commands [packages/desktop-client/src/components/FinancesApp.tsx:201-201](). It is globally registered within the `FinancesApp` layout to ensure availability across all routes [packages/desktop-client/src/components/FinancesApp.tsx:197-210]().

### Keyboard Shortcuts Modal
The `KeyboardShortcutModal` provides a searchable directory of all available keybindings within the application [packages/desktop-client/src/components/modals/KeyboardShortcutModal.tsx:148-154](). Shortcuts are categorized into Global, Budget Page, and Account Page groups [packages/desktop-client/src/components/modals/KeyboardShortcutModal.tsx:160-270]().

**Key Global Shortcuts:**
*   `Ctrl/Cmd + K`: Open Command Palette [packages/desktop-client/src/components/modals/KeyboardShortcutModal.tsx:171-175]().
*   `Ctrl/Cmd + Z`: Undo last change [packages/desktop-client/src/components/modals/KeyboardShortcutModal.tsx:190-194]().
*   `Shift + Ctrl/Cmd + Z`: Redo last change [packages/desktop-client/src/components/modals/KeyboardShortcutModal.tsx:196-201]().
*   `?`: Open Help menu [packages/desktop-client/src/components/modals/KeyboardShortcutModal.tsx:166-169]().

**Sources:**
* [packages/desktop-client/src/components/FinancesApp.tsx]()
* [packages/desktop-client/src/components/modals/KeyboardShortcutModal.tsx]()

## Desktop Sidebar Navigation

The `Sidebar` component provides the primary navigation structure for desktop users. It supports resizing, floating modes, and contextual management of accounts [packages/desktop-client/src/components/sidebar/Sidebar.tsx:29-53]().

### Account Navigation & Management
The `Accounts` component dynamically lists accounts based on their status: On-budget, Off-budget, or Closed [packages/desktop-client/src/components/sidebar/Accounts.tsx:24-31]().

*   **Data Binding:** Each account item uses `CellValue` and `bindings` to display real-time balances from the spreadsheet engine [packages/desktop-client/src/components/sidebar/Account.tsx:129-129](), [packages/desktop-client/src/components/sidebar/Accounts.tsx:127-127]().
*   **Drag and Drop:** Accounts can be reordered within the sidebar using `useDraggable` and `useDroppable` hooks, triggering the `useMoveAccountMutation` [packages/desktop-client/src/components/sidebar/Account.tsx:99-111](), [packages/desktop-client/src/components/sidebar/Accounts.tsx:44-68]().
*   **Context Menus:** Right-clicking an account provides options to Rename, Close, or Reopen [packages/desktop-client/src/components/sidebar/Account.tsx:137-159]().

### Layout and Resizing
The sidebar width is persisted via `localPref` and can be adjusted by the user [packages/desktop-client/src/components/sidebar/Sidebar.tsx:39-57](). It uses `re-resizable` to handle the interaction and `useResizeObserver` to sync the internal `View` components [packages/desktop-client/src/components/sidebar/Sidebar.tsx:67-73]().

**Sidebar Data Flow**
```mermaid
graph TD
    subgraph "Sidebar UI Components"
        A["Sidebar.tsx"] --> B["BudgetName.tsx"]
        A --> C["Accounts.tsx"]
        C --> D["Account.tsx"]
    end

    subgraph "State & Hooks"
        E["useAccounts()"] --> C
        F["useLocalPref('sidebarWidth')"] --> A
        G["useMoveAccountMutation()"] --> C
    end

    subgraph "Spreadsheet Integration"
        H["bindings.accountBalance(id)"] --> D
        I["CellValue"] --> D
    end

    D -- "onDrop" --> G
    B -- "setBudgetNamePref" --> J["MetadataPref"]
```

**Sources:**
* [packages/desktop-client/src/components/sidebar/Sidebar.tsx]()
* [packages/desktop-client/src/components/sidebar/Accounts.tsx]()
* [packages/desktop-client/src/components/sidebar/Account.tsx]()
* [packages/desktop-client/src/components/sidebar/BudgetName.tsx]()

## Mobile Navigation

On narrow screens, the application replaces the sidebar with `MobileNavTabs` [packages/desktop-client/src/components/FinancesApp.tsx:227-227]().

### Tab System
The mobile navigation uses a spring-animated sheet (`react-spring`) that responds to scroll and drag gestures [packages/desktop-client/src/components/mobile/MobileNavTabs.tsx:55-57]().
*   **Automatic Hiding:** The `useScrollListener` hook detects downward scrolling to hide the navigation bar and upward scrolling to reveal it [packages/desktop-client/src/components/mobile/MobileNavTabs.tsx:163-174]().
*   **Gesture Control:** `useDrag` allows users to pull the navigation sheet up to reveal more options (like Schedules, Payees, and Rules) or snap it back to the default height [packages/desktop-client/src/components/mobile/MobileNavTabs.tsx:176-212]().

### Swipe Actions
Mobile lists (like `PayeesList`) utilize `ActionableGridListItem` to provide swipe-to-action functionality [packages/desktop-client/src/components/mobile/payees/PayeesListItem.tsx:38-43](). This component uses `react-aria-components` for accessibility and `react-spring` for the swipe animation [packages/desktop-client/src/components/mobile/ActionableGridListItem.tsx:20-42]().

**Mobile Navigation Interaction**
```mermaid
graph LR
    subgraph "Gesture Layer"
        A["useDrag"] -- "oy < 0" --> B["openFull()"]
        A -- "oy > threshold" --> C["openDefault()"]
        D["useScrollListener"] -- "scroll down" --> E["hide()"]
    end

    subgraph "Visual States"
        F["OPEN_FULL_Y (1)"]
        G["OPEN_DEFAULT_Y (TOTAL-ROW)"]
        H["HIDDEN_Y (TOTAL)"]
    end

    B --> F
    C --> G
    E --> H
    
    subgraph "Components"
        I["MobileNavTabs"]
        J["ActionableGridListItem"]
    end
    
    F --> I
    G --> I
    H --> I
```

**Sources:**
* [packages/desktop-client/src/components/mobile/MobileNavTabs.tsx]()
* [packages/desktop-client/src/components/mobile/ActionableGridListItem.tsx]()
* [packages/desktop-client/src/components/mobile/payees/PayeesList.tsx]()

## Navigation Logic and Routing

Navigation is handled via `react-router`. The `FinancesApp` component defines the primary route structure, wrapping features in `ProtectedRoute` and `ErrorBoundary` [packages/desktop-client/src/components/FinancesApp.tsx:197-210]().

### Router Behaviors
The `RouterBehaviors` component synchronizes the current URL with the `undo` system, ensuring that performing an "Undo" operation can correctly restore the navigation state if needed [packages/desktop-client/src/components/FinancesApp.tsx:80-88]().

### Responsive Switching
The application uses the `useResponsive` hook to determine which navigation interface to mount.
*   **Wide Screens:** Renders `FloatableSidebar` [packages/desktop-client/src/components/FinancesApp.tsx:210-210]().
*   **Narrow Screens:** Renders `MobileNavTabs` [packages/desktop-client/src/components/FinancesApp.tsx:227-227]().

**Sources:**
* [packages/desktop-client/src/components/FinancesApp.tsx]()
* [packages/desktop-client/src/hooks/useNavigate.ts]()

---

# Page: Budgeting System

# Budgeting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/budget/BudgetCategories.tsx](packages/desktop-client/src/components/budget/BudgetCategories.tsx)
- [packages/desktop-client/src/components/budget/BudgetPageHeader.tsx](packages/desktop-client/src/components/budget/BudgetPageHeader.tsx)
- [packages/desktop-client/src/components/budget/BudgetTable.tsx](packages/desktop-client/src/components/budget/BudgetTable.tsx)
- [packages/desktop-client/src/components/budget/BudgetTotals.tsx](packages/desktop-client/src/components/budget/BudgetTotals.tsx)
- [packages/desktop-client/src/components/budget/DynamicBudgetTable.tsx](packages/desktop-client/src/components/budget/DynamicBudgetTable.tsx)
- [packages/desktop-client/src/components/budget/ExpenseCategory.tsx](packages/desktop-client/src/components/budget/ExpenseCategory.tsx)
- [packages/desktop-client/src/components/budget/ExpenseGroup.tsx](packages/desktop-client/src/components/budget/ExpenseGroup.tsx)
- [packages/desktop-client/src/components/budget/IncomeCategory.tsx](packages/desktop-client/src/components/budget/IncomeCategory.tsx)
- [packages/desktop-client/src/components/budget/IncomeGroup.tsx](packages/desktop-client/src/components/budget/IncomeGroup.tsx)
- [packages/desktop-client/src/components/budget/IncomeHeader.tsx](packages/desktop-client/src/components/budget/IncomeHeader.tsx)
- [packages/desktop-client/src/components/budget/RenderMonths.tsx](packages/desktop-client/src/components/budget/RenderMonths.tsx)
- [packages/desktop-client/src/components/budget/SidebarCategory.tsx](packages/desktop-client/src/components/budget/SidebarCategory.tsx)
- [packages/desktop-client/src/components/budget/SidebarGroup.tsx](packages/desktop-client/src/components/budget/SidebarGroup.tsx)
- [packages/desktop-client/src/components/budget/index.tsx](packages/desktop-client/src/components/budget/index.tsx)
- [packages/desktop-client/src/components/budget/util.ts](packages/desktop-client/src/components/budget/util.ts)
- [packages/desktop-client/src/components/settings/BudgetTypeSettings.tsx](packages/desktop-client/src/components/settings/BudgetTypeSettings.tsx)
- [packages/loot-core/migrations/1723665565000_prefs.js](packages/loot-core/migrations/1723665565000_prefs.js)
- [packages/loot-core/src/server/budget/actions.test.ts](packages/loot-core/src/server/budget/actions.test.ts)
- [packages/loot-core/src/server/budget/actions.ts](packages/loot-core/src/server/budget/actions.ts)
- [packages/loot-core/src/server/budget/app.ts](packages/loot-core/src/server/budget/app.ts)
- [packages/loot-core/src/server/budget/base.test.ts](packages/loot-core/src/server/budget/base.test.ts)
- [packages/loot-core/src/server/budget/base.ts](packages/loot-core/src/server/budget/base.ts)
- [packages/loot-core/src/server/prefs.ts](packages/loot-core/src/server/prefs.ts)
- [packages/loot-core/src/server/sheet.ts](packages/loot-core/src/server/sheet.ts)
- [packages/loot-core/src/server/spreadsheet/spreadsheet.ts](packages/loot-core/src/server/spreadsheet/spreadsheet.ts)

</details>



**Purpose**: This document covers Actual Budget's budgeting system, including the two budget methodologies (envelope and tracking), the template-based budget automation system, and the UI layer for budget management. For information about transaction management and rules, see [Transaction Management](#6). For details on categories and category groups, see [Categories & Category Groups](#5.4).

## Overview

The budgeting system allows users to allocate funds to categories either manually or through automated templates. It supports two distinct methodologies: **envelope budgeting** (allocating available funds) and **tracking budgeting** (forecasting future spending). The system relies on a hybrid architecture where persistent data is stored in SQLite, while reactive calculations are handled by a custom spreadsheet engine.

**Sources**: [packages/desktop-client/src/components/budget/index.tsx:39-257](), [packages/loot-core/src/server/budget/actions.ts:45-56](), [packages/desktop-client/src/components/settings/BudgetTypeSettings.tsx:13-74]()

## Budget Types

Actual Budget supports two distinct budgeting methodologies, controlled by the `budgetType` preference stored in the database.

| Budget Type | Description | Balance Behavior | Persistence Table |
|------------|-------------|------------------|-----------------|
| `envelope` | Default methodology. Allocates available funds to categories like physical envelopes. | Balances carry over month-to-month | `zero_budgets` |
| `tracking` | Alternative methodology. Forecasts spending without envelope constraints. | Balances reset each month | `reflect_budgets` |

Users can switch between types via Settings → Budget Type. Switching triggers a `reset-budget-cache` command to ensure the server-side budget system is recalculated. For implementation details, see [Budget Types & Settings](#5.1).

**Sources**: [packages/loot-core/src/server/budget/actions.ts:45-56](), [packages/desktop-client/src/components/settings/BudgetTypeSettings.tsx:14-30](), [packages/loot-core/src/server/budget/actions.ts:43-47]()

## Architecture Overview

The budgeting system bridges the UI (React), the logic engine (Budget Actions), and the persistent data layer (SQLite and Spreadsheet).

### Code Entity Relationship

```mermaid
graph TB
    subgraph "UI Layer (React)"
        Budget["Budget Component<br/>index.tsx"]
        DynamicTable["AutoSizingBudgetTable<br/>DynamicBudgetTable.tsx"]
        EnvelopeUI["EnvelopeBudgetProvider<br/>EnvelopeBudgetContext.tsx"]
        TrackingUI["TrackingBudgetProvider<br/>TrackingBudgetContext.tsx"]
    end
    
    subgraph "Server Logic (loot-core)"
        Handlers["BudgetHandlers<br/>app.ts"]
        Actions["Budget Actions<br/>actions.ts"]
        GoalTemplates["Goal Automation<br/>goal-template.ts"]
    end
    
    subgraph "Data Layer"
        Sheet["Spreadsheet Engine<br/>sheet.ts"]
        DB["SQLite Database<br/>db.ts"]
    end
    
    Budget --> Handlers
    Handlers --> Actions
    Handlers --> GoalTemplates
    Actions --> Sheet
    Actions --> DB
    GoalTemplates --> Actions
```

**Sources**: [packages/loot-core/src/server/budget/app.ts:24-70](), [packages/loot-core/src/server/budget/actions.ts:111-177](), [packages/desktop-client/src/components/budget/index.tsx:39-256]()

### Data Flow: Setting a Budget Amount

When a user modifies a budget cell, the mutation flows through the following path:

```mermaid
graph LR
    UI["User enters amount"] --> Mut["useBudgetActions()"]
    Mut --> Send["send('budget/budget-amount')"]
    Send --> App["app.method('budget/budget-amount')"]
    App --> Action["actions.setBudget()"]
    Action --> SQLite["db.update('zero_budgets' OR 'reflect_budgets')"]
    Action --> Spreadsheet["sheet.set()"]
```

**Sources**: [packages/loot-core/src/server/budget/app.ts:74-74](), [packages/loot-core/src/server/budget/actions.ts:126-153](), [packages/desktop-client/src/components/budget/index.tsx:174-176](), [packages/loot-core/src/server/budget/base.ts:161-178]()

## Budget Templates & Goal Automation

Actual Budget includes a powerful template system that allows for automated budgeting based on goals, averages, or schedules. 

- **Parsing**: Templates are traditionally defined in category notes using a specific `#template` syntax.
- **Automation Actions**: The system supports multiple batch operations such as `apply-multiple-templates`, `copy-previous-month`, and `set-n-month-avg`.
- **Note-based Templates**: The `goalNoteActions` and `storeNoteCleanups` functions manage the persistence of these templates within category notes.

For a full list of template types and technical implementation, see [Budget Templates & Goal Automation](#5.2).

**Sources**: [packages/loot-core/src/server/budget/app.ts:24-47](), [packages/loot-core/src/server/budget/app.ts:161-173](), [packages/loot-core/src/server/budget/actions.ts:218-242]()

## Budget UI & Dynamic Table

The Budget UI is a responsive table that adjusts the number of displayed months based on available screen width.

- **Responsive Logic**: `getNumPossibleMonths` calculates the display capacity based on window width and the `categoryExpandedState` preference.
- **Prewarming**: To ensure a zero-latency UI, the client "prewarms" the spreadsheet cache for visible and adjacent months using `prewarmMonth` and `prewarmAllMonths`.
- **Month Navigation**: Hotkeys (Left/Right arrows) and UI controls trigger `onMonthSelect`, which manages the sliding window of visible budget data.

For details on UI components and responsive logic, see [Budget UI & Dynamic Table](#5.3).

**Sources**: [packages/desktop-client/src/components/budget/DynamicBudgetTable.tsx:19-35](), [packages/desktop-client/src/components/budget/util.ts:181-216](), [packages/desktop-client/src/components/budget/index.tsx:87-117]()

## Categories & Category Groups

Categories are the primary organizational unit of the budget, managed via the `SidebarGroup` and `SidebarCategory` components.

- **Visibility**: Categories and groups can be hidden. The `hidden` status is reflected in the UI with reduced opacity and can be toggled via the `budget.showHiddenCategories` preference.
- **Income Groups**: Designated via `is_income`. Income categories are handled differently in budget calculations and are often excluded from standard expense copy-over actions.
- **Reordering**: Drag-and-drop reordering is implemented via `onReorderCategory` and `onReorderGroup`, which update the underlying sort order in the database.

For details on category management, see [Categories & Category Groups](#5.4).

**Sources**: [packages/desktop-client/src/components/budget/SidebarGroup.tsx:73-113](), [packages/desktop-client/src/components/budget/SidebarCategory.tsx:67-86](), [packages/desktop-client/src/components/budget/BudgetTable.tsx:113-164]()

## Schedules & Recurring Transactions

The budgeting system integrates with the scheduling engine to help users plan for recurring expenses.

- **Integration**: Budget templates can link to specific schedules (e.g., `#template schedule "Rent"`).
- **Spreadsheet Sync**: Changes to transactions or account types trigger spreadsheet recomputations via `handleTransactionChange` and `handleAccountChange` to update category `sum-amount` cells.

For details on how schedules drive budget requirements, see [Schedules & Recurring Transactions](#5.5).

**Sources**: [packages/loot-core/src/server/budget/base.ts:99-140](), [packages/desktop-client/src/components/budget/BudgetTable.tsx:14-14]()

---

# Page: Budget Types & Settings

# Budget Types & Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/budget/BalanceWithCarryover.tsx](packages/desktop-client/src/components/budget/BalanceWithCarryover.tsx)
- [packages/desktop-client/src/components/budget/envelope/EnvelopeBudgetComponents.tsx](packages/desktop-client/src/components/budget/envelope/EnvelopeBudgetComponents.tsx)
- [packages/desktop-client/src/components/budget/tracking/TrackingBudgetComponents.tsx](packages/desktop-client/src/components/budget/tracking/TrackingBudgetComponents.tsx)
- [packages/desktop-client/src/components/budget/util.ts](packages/desktop-client/src/components/budget/util.ts)
- [packages/desktop-client/src/components/mobile/budget/BudgetCell.tsx](packages/desktop-client/src/components/mobile/budget/BudgetCell.tsx)
- [packages/desktop-client/src/components/modals/EnvelopeBalanceMenuModal.tsx](packages/desktop-client/src/components/modals/EnvelopeBalanceMenuModal.tsx)
- [packages/desktop-client/src/components/modals/EnvelopeBudgetMenuModal.tsx](packages/desktop-client/src/components/modals/EnvelopeBudgetMenuModal.tsx)
- [packages/desktop-client/src/components/modals/EnvelopeBudgetMonthMenuModal.tsx](packages/desktop-client/src/components/modals/EnvelopeBudgetMonthMenuModal.tsx)
- [packages/desktop-client/src/components/modals/TrackingBalanceMenuModal.tsx](packages/desktop-client/src/components/modals/TrackingBalanceMenuModal.tsx)
- [packages/desktop-client/src/components/modals/TrackingBudgetMenuModal.tsx](packages/desktop-client/src/components/modals/TrackingBudgetMenuModal.tsx)
- [packages/desktop-client/src/components/modals/TrackingBudgetMonthMenuModal.tsx](packages/desktop-client/src/components/modals/TrackingBudgetMonthMenuModal.tsx)
- [packages/desktop-client/src/components/modals/TrackingBudgetSummaryModal.tsx](packages/desktop-client/src/components/modals/TrackingBudgetSummaryModal.tsx)
- [packages/desktop-client/src/components/settings/BudgetTypeSettings.tsx](packages/desktop-client/src/components/settings/BudgetTypeSettings.tsx)
- [packages/desktop-client/src/components/spreadsheet/CellValue.tsx](packages/desktop-client/src/components/spreadsheet/CellValue.tsx)
- [packages/loot-core/migrations/1723665565000_prefs.js](packages/loot-core/migrations/1723665565000_prefs.js)
- [packages/loot-core/src/server/budget/actions.test.ts](packages/loot-core/src/server/budget/actions.test.ts)
- [packages/loot-core/src/server/budget/actions.ts](packages/loot-core/src/server/budget/actions.ts)
- [packages/loot-core/src/server/budget/app.ts](packages/loot-core/src/server/budget/app.ts)
- [packages/loot-core/src/server/budget/base.test.ts](packages/loot-core/src/server/budget/base.test.ts)
- [packages/loot-core/src/server/budget/base.ts](packages/loot-core/src/server/budget/base.ts)
- [packages/loot-core/src/server/prefs.ts](packages/loot-core/src/server/prefs.ts)
- [packages/loot-core/src/server/sheet.ts](packages/loot-core/src/server/sheet.ts)
- [packages/loot-core/src/server/spreadsheet/spreadsheet.ts](packages/loot-core/src/server/spreadsheet/spreadsheet.ts)

</details>



## Purpose and Scope

This document explains Actual's two budgeting methodologies: **envelope budgeting** and **tracking budgeting**. It covers the conceptual differences between these approaches, how they are implemented in the codebase, and how users can switch between them. For information about budget templates and goal automation, see page 5.2. For details on the budget UI and table components, see page 5.3. For category management, see page 5.4.

## Conceptual Overview

Actual supports two distinct budgeting philosophies that fundamentally change how users interact with their budget:

| Aspect | Envelope Budgeting | Tracking Budgeting |
|--------|-------------------|-------------------|
| **Philosophy** | Zero-based budgeting | Report-based budgeting |
| **Key Metric** | "To Budget" | "Saved" |
| **Category Balances** | Carry forward month-to-month | Reset each month |
| **Income Handling** | Allocate available funds | Forecast future income |
| **Overspending** | Affects "To Budget" | Tracked as "Overspent" |
| **Database Table** | `zero_budgets` | `reflect_budgets` |

**Sources:** [packages/desktop-client/src/components/settings/BudgetTypeSettings.tsx:44-72]()

### Envelope Budgeting

Envelope budgeting digitally mimics the physical envelope system where users allocate money into virtual envelopes (categories). The core concept is the **"To Budget"** amount, which represents unallocated funds. When income arrives, it increases "To Budget". When users assign money to categories, it decreases "To Budget". Category balances carry forward month-to-month, creating true zero-based budgeting.

**Sources:** [packages/desktop-client/src/components/settings/BudgetTypeSettings.tsx:44-56]()

### Tracking Budgeting

Tracking budgeting focuses on planning and reporting. Category balances reset each month, and the system tracks a **"Saved"** metric instead of "To Budget". This approach forecasts income to plan future spending rather than relying only on current available funds. It is similar to traditional budget reports where you compare actual spending against planned budgets.

**Sources:** [packages/desktop-client/src/components/settings/BudgetTypeSettings.tsx:58-72]()

## Preference Storage

The budget type is stored as a synced preference named `budgetType` with two valid values: `envelope` and `tracking`.

**Sources:** [packages/loot-core/src/server/budget/actions.ts:49-56](), [packages/desktop-client/src/components/settings/BudgetTypeSettings.tsx:14-14]()

The `budgetType` preference is stored in the `preferences` table and syncs across devices. It was added to the database schema in migration `1723665565000_prefs.js`.

**Sources:** [packages/loot-core/migrations/1723665565000_prefs.js:1-17]()

## Architecture: Provider Pattern

```mermaid
graph TB
    Budget["Budget Component"]
    
    subgraph "Budget Type Decision"
        BudgetTypePref["useSyncedPref('budgetType')"]
    end
    
    subgraph "Envelope Path"
        EnvProvider["EnvelopeBudgetProvider"]
        EnvComponents["envelopeComponents:<br/>- BudgetSummary<br/>- ExpenseCategoryMonth<br/>- ExpenseGroupMonth<br/>- IncomeCategoryMonth<br/>- IncomeGroupMonth<br/>- BudgetTotalsMonth<br/>- IncomeHeaderMonth"]
        EnvTable["AutoSizingBudgetTable<br/>type='envelope'"]
    end
    
    subgraph "Tracking Path"
        TrackProvider["TrackingBudgetProvider"]
        TrackComponents["trackingComponents:<br/>- BudgetSummary<br/>- ExpenseCategoryMonth<br/>- ExpenseGroupMonth<br/>- IncomeCategoryMonth<br/>- IncomeGroupMonth<br/>- BudgetTotalsMonth<br/>- IncomeHeaderMonth"]
        TrackTable["AutoSizingBudgetTable<br/>type='tracking'"]
    end
    
    Budget --> BudgetTypePref
    BudgetTypePref -->|"budgetType === 'envelope'"| EnvProvider
    BudgetTypePref -->|"budgetType === 'tracking'"| TrackProvider
    
    EnvProvider --> EnvComponents
    EnvComponents --> EnvTable
    
    TrackProvider --> TrackComponents
    TrackComponents --> TrackTable
```

**Diagram: Budget Type Provider Architecture**

The budget system uses a provider pattern to render budget-type-specific components. The `Budget` component reads the `budgetType` synced preference and conditionally wraps the `AutoSizingBudgetTable` in either `EnvelopeBudgetProvider` or `TrackingBudgetProvider`.

**Sources:** [packages/desktop-client/src/components/budget/envelope/EnvelopeBudgetComponents.tsx:36-38](), [packages/desktop-client/src/components/budget/tracking/TrackingBudgetComponents.tsx:36-37]()

## Database Tables and Handlers

```mermaid
graph TB
    subgraph "Client Layer"
        PrewarmMonth["prewarmMonth()"]
        BudgetTypePref["budgetType pref"]
    end
    
    subgraph "Handler Selection"
        EnvHandler["envelope-budget-month"]
        TrackHandler["tracking-budget-month"]
    end
    
    subgraph "Database Tables"
        ZeroBudgets["zero_budgets table<br/>Envelope budgeting<br/>Balances carry forward"]
        ReflectBudgets["reflect_budgets table<br/>Tracking budgeting<br/>Balances reset monthly"]
    end
    
    subgraph "Spreadsheet Cache"
        SpreadsheetCache["spreadsheet.prewarmCache()<br/>Budget cell values"]
    end
    
    PrewarmMonth --> BudgetTypePref
    BudgetTypePref -->|"budgetType === 'tracking'"| TrackHandler
    BudgetTypePref -->|"budgetType === 'envelope'"| EnvHandler
    
    EnvHandler --> ZeroBudgets
    TrackHandler --> ReflectBudgets
    
    ZeroBudgets --> SpreadsheetCache
    ReflectBudgets --> SpreadsheetCache
```

**Diagram: Database Tables and Handler Selection**

The budget type determines which server-side handler processes budget data and which database table stores the budget amounts. The client utility `prewarmMonth` dispatches to the correct handler based on the `budgetType` preference.

**Sources:** [packages/desktop-client/src/components/budget/util.ts:181-196](), [packages/loot-core/src/server/budget/app.ts:147-148]()

### Database Table Differences

- **`zero_budgets` table**: Used for envelope budgeting. Stores the budgeted amount for each category in each month. Category balances accumulate over time.
- **`reflect_budgets` table**: Used for tracking budgeting. Stores budget plans for each category in each month. Balances are calculated fresh each month based on activity.

The function `getBudgetTable()` in `loot-core` dynamically selects the table based on the current `budgetType` preference by querying the `preferences` table.

**Sources:** [packages/loot-core/src/server/budget/actions.ts:45-56]()

## Spreadsheet Bindings

Each budget type uses different spreadsheet cell bindings. The mobile budget table and desktop components demonstrate this conditional binding:

### Envelope Budget Bindings
Envelope bindings are defined in `packages/loot-core/src/server/spreadsheet/bindings.ts` (referenced as `envelopeBudget`).

- **Total Budgeted**: `envelopeBudget.totalBudgeted` [packages/desktop-client/src/components/budget/envelope/EnvelopeBudgetComponents.tsx:93-93]()
- **Total Spent**: `envelopeBudget.totalSpent` [packages/desktop-client/src/components/budget/envelope/EnvelopeBudgetComponents.tsx:105-105]()
- **Total Balance**: `envelopeBudget.totalBalance` [packages/desktop-client/src/components/budget/envelope/EnvelopeBudgetComponents.tsx:114-114]()
- **Category Budgeted**: `envelopeBudget.catBudgeted(id)` [packages/desktop-client/src/components/modals/EnvelopeBudgetMenuModal.tsx:64-64]()

### Tracking Budget Bindings
Tracking bindings are defined in `packages/loot-core/src/server/spreadsheet/bindings.ts` (referenced as `trackingBudget`).

- **Total Budgeted Expense**: `trackingBudget.totalBudgetedExpense` [packages/desktop-client/src/components/budget/tracking/TrackingBudgetComponents.tsx:86-86]()
- **Total Spent**: `trackingBudget.totalSpent` [packages/desktop-client/src/components/budget/tracking/TrackingBudgetComponents.tsx:96-96]()
- **Total Leftover**: `trackingBudget.totalLeftover` [packages/desktop-client/src/components/budget/tracking/TrackingBudgetComponents.tsx:105-105]()
- **Category Budgeted**: `trackingBudget.catBudgeted(id)` [packages/desktop-client/src/components/modals/TrackingBudgetMenuModal.tsx:64-64]()

## Modal Components

Different modal components are registered for each budget type to handle budget-specific interactions.

```mermaid
graph LR
    subgraph "Envelope Budget Modals"
        EnvMenu["envelope-budget-menu<br/>EnvelopeBudgetMenuModal"]
        EnvBalance["envelope-balance-menu<br/>EnvelopeBalanceMenuModal"]
    end
    
    subgraph "Tracking Budget Modals"
        TrackMenu["tracking-budget-menu<br/>TrackingBudgetMenuModal"]
        TrackBalance["tracking-balance-menu<br/>TrackingBalanceMenuModal"]
    end
```

**Diagram: Budget Type Modal Components**

The mobile and desktop budget interfaces conditionally push different summary and menu modals based on the `budgetType`. For example, `EnvelopeBudgetMenuModal` and `TrackingBudgetMenuModal` provide different action sets and display logic.

**Sources:** [packages/desktop-client/src/components/modals/EnvelopeBudgetMenuModal.tsx:39-47](), [packages/desktop-client/src/components/modals/TrackingBudgetMenuModal.tsx:39-48]()

## Switching Budget Types

```mermaid
sequenceDiagram
    participant User
    participant Settings as "BudgetTypeSettings"
    participant Pref as "useSyncedPref('budgetType')"
    participant Server as "send('reset-budget-cache')"
    participant Database as "preferences table"
    participant UI as "Budget UI Components"
    
    User->>Settings: Click switch button
    Settings->>Settings: setIsLoading(true)
    Settings->>Pref: setBudgetType(newBudgetType)
    Pref->>Database: Update budgetType preference
    Database-->>Pref: Preference saved
    Pref-->>Settings: Preference updated
    Settings->>Server: send('reset-budget-cache')
    Server->>Server: Clear server-side budget calculations
    Server-->>Settings: Cache reset complete
    Settings->>Settings: setIsLoading(false)
    Settings-->>UI: Re-render with new budget type
```

**Diagram: Budget Type Switching Flow**

Users switch budget types through the Settings interface:

```typescript
  async function onSwitchType() {
    setIsLoading(true);
    try {
      const newBudgetType = budgetType === 'envelope' ? 'tracking' : 'envelope';
      setBudgetType(newBudgetType);

      // Reset the budget cache to ensure the server-side budget system is recalculated
      await send('reset-budget-cache');
    } finally {
      setIsLoading(false);
    }
  }
```

**Sources:** [packages/desktop-client/src/components/settings/BudgetTypeSettings.tsx:17-28]()

### What Happens During a Switch

1. **Preference Update**: The `budgetType` synced preference is updated.
2. **Cache Reset**: The `reset-budget-cache` handler is called to clear spreadsheet results and force recalculation. [packages/desktop-client/src/components/settings/BudgetTypeSettings.tsx:24-24]()
3. **UI Re-render**: Components using `useSyncedPref('budgetType')` re-render with new logic.
4. **Data Handling**: The server switches between `zero_budgets` and `reflect_budgets` for all `setBudget` and `getBudget` operations. [packages/loot-core/src/server/budget/actions.ts:45-47]()

### Data Preservation

- **Tables**: `zero_budgets` and `reflect_budgets` are separate tables; data in one is not deleted when switching to the other. [packages/loot-core/src/server/budget/actions.ts:118-124]()
- **Income Categories**: In envelope mode, income is handled via `to-budget` logic; in tracking mode, income is budgeted directly. [packages/loot-core/src/server/budget/actions.ts:229-231]()
- **Carryover**: Carryover flags are stored per-table, meaning a category can have carryover enabled in envelope mode but not in tracking mode. [packages/loot-core/src/server/budget/actions.ts:193-214]()

**Sources:** [packages/loot-core/src/server/budget/actions.ts:43-56](), [packages/loot-core/src/server/budget/actions.ts:118-124]()

---

# Page: Budget Templates & Goal Automation

# Budget Templates & Goal Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/component-library/src/MonthPicker.stories.tsx](packages/component-library/src/MonthPicker.stories.tsx)
- [packages/component-library/src/MonthPicker.tsx](packages/component-library/src/MonthPicker.tsx)
- [packages/desktop-client/src/budget/mutations.test.ts](packages/desktop-client/src/budget/mutations.test.ts)
- [packages/desktop-client/src/budget/mutations.ts](packages/desktop-client/src/budget/mutations.ts)
- [packages/desktop-client/src/components/budget/goals/ActiveEditor.tsx](packages/desktop-client/src/components/budget/goals/ActiveEditor.tsx)
- [packages/desktop-client/src/components/budget/goals/CategoryAutomationButton.tsx](packages/desktop-client/src/components/budget/goals/CategoryAutomationButton.tsx)
- [packages/desktop-client/src/components/budget/goals/TemplateSentence.tsx](packages/desktop-client/src/components/budget/goals/TemplateSentence.tsx)
- [packages/desktop-client/src/components/budget/goals/actions.ts](packages/desktop-client/src/components/budget/goals/actions.ts)
- [packages/desktop-client/src/components/budget/goals/automationMessages.tsx](packages/desktop-client/src/components/budget/goals/automationMessages.tsx)
- [packages/desktop-client/src/components/budget/goals/constants.ts](packages/desktop-client/src/components/budget/goals/constants.ts)
- [packages/desktop-client/src/components/budget/goals/displayTemplateMeta.ts](packages/desktop-client/src/components/budget/goals/displayTemplateMeta.ts)
- [packages/desktop-client/src/components/budget/goals/editor/AmountAdjustment.tsx](packages/desktop-client/src/components/budget/goals/editor/AmountAdjustment.tsx)
- [packages/desktop-client/src/components/budget/goals/editor/AmountAdjustmentSummary.tsx](packages/desktop-client/src/components/budget/goals/editor/AmountAdjustmentSummary.tsx)
- [packages/desktop-client/src/components/budget/goals/editor/BySaveAutomation.tsx](packages/desktop-client/src/components/budget/goals/editor/BySaveAutomation.tsx)
- [packages/desktop-client/src/components/budget/goals/editor/BySaveAutomationReadOnly.tsx](packages/desktop-client/src/components/budget/goals/editor/BySaveAutomationReadOnly.tsx)
- [packages/desktop-client/src/components/budget/goals/editor/CleanupAutomation.tsx](packages/desktop-client/src/components/budget/goals/editor/CleanupAutomation.tsx)
- [packages/desktop-client/src/components/budget/goals/editor/FixedAutomation.tsx](packages/desktop-client/src/components/budget/goals/editor/FixedAutomation.tsx)
- [packages/desktop-client/src/components/budget/goals/editor/HistoricalAutomation.tsx](packages/desktop-client/src/components/budget/goals/editor/HistoricalAutomation.tsx)
- [packages/desktop-client/src/components/budget/goals/editor/LimitAutomation.tsx](packages/desktop-client/src/components/budget/goals/editor/LimitAutomation.tsx)
- [packages/desktop-client/src/components/budget/goals/editor/RemainderAutomation.tsx](packages/desktop-client/src/components/budget/goals/editor/RemainderAutomation.tsx)
- [packages/desktop-client/src/components/budget/goals/editor/ScheduleAutomation.tsx](packages/desktop-client/src/components/budget/goals/editor/ScheduleAutomation.tsx)
- [packages/desktop-client/src/components/budget/goals/editor/ScheduleAutomationReadOnly.tsx](packages/desktop-client/src/components/budget/goals/editor/ScheduleAutomationReadOnly.tsx)
- [packages/desktop-client/src/components/budget/goals/reducer.ts](packages/desktop-client/src/components/budget/goals/reducer.ts)
- [packages/desktop-client/src/components/budget/goals/validateAutomation.test.ts](packages/desktop-client/src/components/budget/goals/validateAutomation.test.ts)
- [packages/desktop-client/src/components/budget/goals/validateAutomation.ts](packages/desktop-client/src/components/budget/goals/validateAutomation.ts)
- [packages/desktop-client/src/components/modals/BudgetAutomationsModal/AutomationEditorPane.tsx](packages/desktop-client/src/components/modals/BudgetAutomationsModal/AutomationEditorPane.tsx)
- [packages/desktop-client/src/components/modals/BudgetAutomationsModal/AutomationListRow.tsx](packages/desktop-client/src/components/modals/BudgetAutomationsModal/AutomationListRow.tsx)
- [packages/desktop-client/src/components/modals/BudgetAutomationsModal/BudgetAutomationsBody.tsx](packages/desktop-client/src/components/modals/BudgetAutomationsModal/BudgetAutomationsBody.tsx)
- [packages/desktop-client/src/components/modals/BudgetAutomationsModal/BudgetAutomationsModal.test.ts](packages/desktop-client/src/components/modals/BudgetAutomationsModal/BudgetAutomationsModal.test.ts)
- [packages/desktop-client/src/components/modals/BudgetAutomationsModal/BudgetAutomationsModal.tsx](packages/desktop-client/src/components/modals/BudgetAutomationsModal/BudgetAutomationsModal.tsx)
- [packages/desktop-client/src/components/modals/BudgetAutomationsModal/CleanupListRow.tsx](packages/desktop-client/src/components/modals/BudgetAutomationsModal/CleanupListRow.tsx)
- [packages/desktop-client/src/components/modals/BudgetAutomationsModal/EmptyState.tsx](packages/desktop-client/src/components/modals/BudgetAutomationsModal/EmptyState.tsx)
- [packages/desktop-client/src/components/modals/BudgetAutomationsModal/TypePicker.tsx](packages/desktop-client/src/components/modals/BudgetAutomationsModal/TypePicker.tsx)
- [packages/desktop-client/src/components/modals/BudgetAutomationsModal/UnsupportedDirectivesNotice.tsx](packages/desktop-client/src/components/modals/BudgetAutomationsModal/UnsupportedDirectivesNotice.tsx)
- [packages/desktop-client/src/components/modals/BudgetAutomationsModal/migrateTemplatesToAutomations.ts](packages/desktop-client/src/components/modals/BudgetAutomationsModal/migrateTemplatesToAutomations.ts)
- [packages/desktop-client/src/components/util/GenericInput.tsx](packages/desktop-client/src/components/util/GenericInput.tsx)
- [packages/desktop-client/src/components/util/MonthInput.tsx](packages/desktop-client/src/components/util/MonthInput.tsx)
- [packages/desktop-client/src/components/util/PercentInput.tsx](packages/desktop-client/src/components/util/PercentInput.tsx)
- [packages/loot-core/migrations/1754611200000_add_category_template_settings.sql](packages/loot-core/migrations/1754611200000_add_category_template_settings.sql)
- [packages/loot-core/src/server/budget/category-template-context.test.ts](packages/loot-core/src/server/budget/category-template-context.test.ts)
- [packages/loot-core/src/server/budget/category-template-context.ts](packages/loot-core/src/server/budget/category-template-context.ts)
- [packages/loot-core/src/server/budget/cleanup-template.ts](packages/loot-core/src/server/budget/cleanup-template.ts)
- [packages/loot-core/src/server/budget/goal-template.pegjs](packages/loot-core/src/server/budget/goal-template.pegjs)
- [packages/loot-core/src/server/budget/goal-template.test.ts](packages/loot-core/src/server/budget/goal-template.test.ts)
- [packages/loot-core/src/server/budget/goal-template.ts](packages/loot-core/src/server/budget/goal-template.ts)
- [packages/loot-core/src/server/budget/schedule-template.test.ts](packages/loot-core/src/server/budget/schedule-template.test.ts)
- [packages/loot-core/src/server/budget/schedule-template.ts](packages/loot-core/src/server/budget/schedule-template.ts)
- [packages/loot-core/src/server/budget/template-notes.test.ts](packages/loot-core/src/server/budget/template-notes.test.ts)
- [packages/loot-core/src/server/budget/template-notes.ts](packages/loot-core/src/server/budget/template-notes.ts)
- [packages/loot-core/src/server/budget/template-notification.ts](packages/loot-core/src/server/budget/template-notification.ts)
- [packages/loot-core/src/types/models/templates.ts](packages/loot-core/src/types/models/templates.ts)

</details>



This document covers the budget template and goal automation system in Actual Budget. The template system automates budget calculations by applying rules to categories, including fixed amounts, schedule-based budgeting, percentage allocations, and historical spending averages. Templates execute in priority order and can distribute remaining funds across categories.

For basic budget operations and category management, see page 5.3 (Budget UI & Dynamic Table). For the overall budgeting architecture, see page 5 (Budgeting System).

## Overview

The template system supports two storage mechanisms:
- **Notes-based templates**: Templates written as text directives (e.g., `#template 100`) in category notes.
- **UI-based templates**: Templates configured through the `BudgetAutomationsModal` visual editor and stored as structured JSON.

Both mechanisms use the same underlying template engine and produce the same results. The system is transitioning from notes-based to UI-based, with migration support for existing users via the `BudgetAutomationsModal`.

**Sources:** [packages/loot-core/src/server/budget/template-notes.ts:17-25](), [packages/desktop-client/src/components/modals/BudgetAutomationsModal/BudgetAutomationsBody.tsx:120-171]()

## Template Types

The system supports several distinct template types, each addressing different budgeting scenarios. These are defined in the PEG grammar and processed by the `CategoryTemplateContext`.

| Type | Description | Example Syntax |
|------|-------------|----------------|
| `simple` | Fixed monthly amount with optional spending limits | `#template 100` |
| `refill` | Refill up to limit amount (must be paired with limit) | `#template up to 500` |
| `schedule` | Budget based on scheduled transaction amounts | `#template schedule Rent` |
| `percentage` | Percentage of another category's budget or spending | `#template 50% of Groceries` |
| `periodic` | Repeat amount every N days/weeks/months/years | `#template 200 repeat every 3 months starting 2025-01-01` |
| `by` | Accumulate to reach goal amount by target month | `#template 1200 by 2025-12` |
| `spend` | Spend from accumulated amount starting specific month | `#template 600 by 2025-06 spend from 2025-01` |
| `remainder` | Distribute remaining "to budget" funds | `#template remainder` |
| `average` | Average spending over N previous months | `#template average 6 months` |
| `copy` | Copy budget from N months ago | `#template copy from 3 months ago` |
| `goal` | Set goal amount without budgeting | `#goal 500` |

**Sources:** [packages/loot-core/src/server/budget/goal-template.pegjs:3-30](), [packages/loot-core/src/types/models/templates.ts:9-22]()

## Storage Architecture

### Template Storage: Notes vs UI

```mermaid
graph TB
    User["User Input"]
    
    subgraph "Notes-Based Path"
        CategoryNote["categories.notes table<br/>Text: '#template 100'"]
        NotesParser["template-notes.ts<br/>parse() from goal-template.pegjs"]
        NotesStore["storeNoteTemplates()"]
    end
    
    subgraph "UI-Based Path (Visual Editor)"
        UIModal["BudgetAutomationsModal"]
        UIState["ReducerState<br/>(reducer.ts)"]
        UIStore["storeTemplates()"]
    end
    
    subgraph "Unified Persistence"
        GoalDef["categories.goal_def<br/>JSON: Template[]"]
        TemplateSettings["categories.template_settings<br/>JSON: {source: 'notes'|'ui'}"]
    end
    
    subgraph "Execution Engine"
        Apply["applyTemplate()"]
        Ctx["CategoryTemplateContext"]
        SetBudget["setBudget()"]
    end
    
    User -->|Edit notes| CategoryNote
    User -->|Visual Editor| UIModal
    
    CategoryNote --> NotesParser
    NotesParser --> NotesStore
    NotesStore --> GoalDef
    NotesStore --> TemplateSettings
    
    UIModal --> UIState
    UIState --> UIStore
    UIStore --> GoalDef
    UIStore --> TemplateSettings
    
    GoalDef --> Apply
    Apply --> Ctx
    Ctx --> SetBudget
```

**Diagram: Template Storage Dual-Path Architecture**

The `template_settings.source` field determines which system "owns" the category. Categories with `source: 'ui'` are ignored by the notes parser to prevent overwriting structured data with potentially outdated note text.

**Sources:** [packages/loot-core/src/server/budget/template-notes.ts:17-25](), [packages/loot-core/src/server/budget/goal-template.ts:38-69](), [packages/desktop-client/src/components/modals/BudgetAutomationsModal/BudgetAutomationsBody.tsx:134-171]()

## PEG Grammar and Parsing

The template syntax is defined using a Parsing Expression Grammar (PEG) in `goal-template.pegjs`. The parser converts text directives into structured `Template` objects.

### Key Grammar Rules
- **Templates**: Match `#template` followed by an optional priority (e.g., `#template-1`). [packages/loot-core/src/server/budget/goal-template.pegjs:81-81]()
- **Amounts**: Support currency symbols and decimals. [packages/loot-core/src/server/budget/goal-template.pegjs:90-90]()
- **Schedules**: Match `schedule` followed by the schedule name and optional percentage modifiers (e.g., `[increase 10%]`). [packages/loot-core/src/server/budget/goal-template.pegjs:21-22]()
- **Limits**: Define "up to" amounts with daily, weekly, or monthly periods. [packages/loot-core/src/server/budget/goal-template.pegjs:49-54]()

**Sources:** [packages/loot-core/src/server/budget/goal-template.pegjs:1-111]()

### Parsing and Validation Flow

```mermaid
sequenceDiagram
    participant Notes as "Category Note"
    participant Parser as "pegjs.parse()"
    participant Validator as "checkTemplateNotes()"
    participant DB as "categories.goal_def"
    
    Notes->>Parser: "#template schedule Rent [increase 10%]"
    Parser->>Parser: Apply grammar rules
    Parser->>Parser: Generate Template object
    Parser->>Validator: Validate Schedule Existence & Adjustments
    
    alt Invalid adjustment
        Validator-->>Notes: Error: Invalid adjustment percentage
    else Valid
        Validator->>DB: storeTemplates() as JSON
    end
```

**Diagram: Template Parsing and Semantic Validation**

Validation in `template-notes.ts` ensures that referenced schedules exist and that percentage adjustments are within the allowed range of -100% to 1000%.

**Sources:** [packages/loot-core/src/server/budget/template-notes.ts:33-70](), [packages/loot-core/src/server/budget/template-notes.ts:117-135]()

## Template Execution System

### CategoryTemplateContext Class

The `CategoryTemplateContext` class is the primary engine for template evaluation. It encapsulates the state for a single category during a budget application run.

| Method | Purpose |
|--------|---------|
| `init()` | Static factory that fetches previous month balances and carryover status. |
| `runTemplatesForPriority()` | Executes all templates for a specific priority level (e.g., priority 1). |
| `runRemainder()` | Distributes remaining funds based on configured weights. |
| `runAll()` | Orchestrates the entire execution for a category across all priorities. |

**Sources:** [packages/loot-core/src/server/budget/category-template-context.ts:53-108](), [packages/loot-core/src/server/budget/category-template-context.ts:132-142](), [packages/loot-core/src/server/budget/category-template-context.ts:146-256]()

### Priority Processing and Remainder Distribution

Templates are processed in a specific sequence to ensure deterministic budgeting.

```mermaid
graph TB
    Start["applyTemplate(month)"]
    
    subgraph "Step 1: Preparation"
        GetTemplates["getTemplates() from goal_def"]
        InitCtx["CategoryTemplateContext.init()"]
    end
    
    subgraph "Step 2: Priority Loop"
        SortPrio["Sort Priorities (Ascending)"]
        LoopPrio["For each Priority Level"]
        RunPrio["runTemplatesForPriority()"]
        UpdateAvail["Deduct from available budget"]
    end
    
    subgraph "Step 3: Remainder"
        CheckRem["Has Remainder Templates?"]
        DistRem["distributeRemainder()"]
    end
    
    subgraph "Step 4: Persistence"
        SetBudgets["setBudgets(month, results)"]
        SetGoals["setGoals(month, goals)"]
    end
    
    Start --> GetTemplates
    GetTemplates --> InitCtx
    InitCtx --> SortPrio
    SortPrio --> LoopPrio
    LoopPrio --> RunPrio
    RunPrio --> UpdateAvail
    UpdateAvail --> LoopPrio
    LoopPrio --> CheckRem
    CheckRem --> DistRem
    DistRem --> SetBudgets
    SetBudgets --> SetGoals
```

**Diagram: Budget Template Application Pipeline**

**Execution Rules:**
1. **Priorities**: Lower numbers (e.g., `-1`) execute before higher numbers (`1`). [packages/loot-core/src/server/budget/category-template-context.ts:134-136]()
2. **Deterministic Order**: Within a priority, templates execute in the order they are defined. [packages/loot-core/src/server/budget/category-template-context.ts:166-255]()
3. **Remainder**: Executed only after all priority levels are processed. If multiple categories have remainder templates, funds are distributed proportionally by weight. [packages/loot-core/src/server/budget/goal-template.ts:17-36]()

**Sources:** [packages/loot-core/src/server/budget/goal-template.ts:17-36](), [packages/loot-core/src/server/budget/goal-template.ts:71-80](), [packages/loot-core/src/server/budget/goal-template.ts:217-309]()

## Schedule Template Evaluation

The `runSchedule` function in `schedule-template.ts` handles the complex logic of calculating sinking funds and recurring payments based on transaction schedules.

- **Rule Execution**: It retrieves the `Rule` associated with a schedule and executes its actions to determine the expected transaction amount. [packages/loot-core/src/server/budget/schedule-template.ts:58-121]()
- **Sinking Funds**: For non-monthly schedules (e.g., annual insurance), it calculates the monthly amount needed to reach the target by the next occurrence. [packages/loot-core/src/server/budget/schedule-template.ts:164-219]()
- **Adjustments**: Applies `increase` or `decrease` modifiers (fixed or percentage) to the base schedule amount. [packages/loot-core/src/server/budget/schedule-template.ts:68-85]()

**Sources:** [packages/loot-core/src/server/budget/schedule-template.ts:33-219](), [packages/loot-core/src/server/budget/schedule-template.ts:221-267]()

## Budget Automations Modal

The `BudgetAutomationsModal` provides a visual editor for managing templates without writing PEG syntax.

### Migration and Reducer Logic
When a category with notes-based templates is opened in the modal, `migrateTemplatesToAutomations` converts the PEG-parsed objects into a format suitable for the visual editor. The `templateReducer` handles state transitions within the editor (e.g., changing an automation from "Fixed" to "Percentage").

**Sources:** [packages/desktop-client/src/components/modals/BudgetAutomationsModal/migrateTemplatesToAutomations.ts:69-183](), [packages/desktop-client/src/components/budget/goals/reducer.ts:94-239]()

### Editor Components
- **AutomationEditorPane**: The main configuration panel for the selected automation. [packages/desktop-client/src/components/modals/BudgetAutomationsModal/AutomationEditorPane.tsx:105-208]()
- **TypePicker**: Allows users to select between different automation categories (Fixed, Percentage, Schedule, Historical, etc.). [packages/desktop-client/src/components/modals/BudgetAutomationsModal/TypePicker.tsx:33-40]()
- **ActiveEditor**: Renders the specific configuration fields for the chosen template type. [packages/desktop-client/src/components/budget/goals/ActiveEditor.tsx:10-50]()

**Sources:** [packages/desktop-client/src/components/modals/BudgetAutomationsModal/AutomationEditorPane.tsx:93-156](), [packages/desktop-client/src/components/modals/BudgetAutomationsModal/TypePicker.tsx:33-40]()

## Data Flow for UI-Based Automations

```mermaid
graph LR
    UI["BudgetAutomationsBody.tsx"]
    Hook["useBudgetAutomationsEditor.tsx"]
    Store["storeTemplates() (goal-template.ts)"]
    DB["db.updateWithSchema('categories')"]
    
    UI -->|"onSave"| Hook
    Hook -->|"batchMessages"| Store
    Store -->|"JSON.stringify(templates)"| DB
```

**Diagram: UI-to-Database Persistence Flow**

When a user saves changes in the Budget Automations modal, the structured template array is serialized to JSON and stored in the `goal_def` column of the `categories` table.

**Sources:** [packages/desktop-client/src/components/modals/BudgetAutomationsModal/BudgetAutomationsBody.tsx:134-171](), [packages/loot-core/src/server/budget/goal-template.ts:38-69]()

---

# Page: Budget UI & Dynamic Table

# Budget UI & Dynamic Table

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/component-library/src/InitialFocus.ts](packages/component-library/src/InitialFocus.ts)
- [packages/component-library/src/icons/v2/ArrowButtonSingleLeft1.tsx](packages/component-library/src/icons/v2/ArrowButtonSingleLeft1.tsx)
- [packages/component-library/src/icons/v2/arrow-button-single-left-1.svg](packages/component-library/src/icons/v2/arrow-button-single-left-1.svg)
- [packages/component-library/src/icons/v2/index.ts](packages/component-library/src/icons/v2/index.ts)
- [packages/desktop-client/e2e/budget.test.ts-snapshots/Budget-renders-the-summary-information-available-funds-overspent-budgeted-and-for-next-month-1-chromium-linux.png](packages/desktop-client/e2e/budget.test.ts-snapshots/Budget-renders-the-summary-information-available-funds-overspent-budgeted-and-for-next-month-1-chromium-linux.png)
- [packages/desktop-client/e2e/budget.test.ts-snapshots/Budget-renders-the-summary-information-available-funds-overspent-budgeted-and-for-next-month-2-chromium-linux.png](packages/desktop-client/e2e/budget.test.ts-snapshots/Budget-renders-the-summary-information-available-funds-overspent-budgeted-and-for-next-month-2-chromium-linux.png)
- [packages/desktop-client/e2e/budget.test.ts-snapshots/Budget-renders-the-summary-information-available-funds-overspent-budgeted-and-for-next-month-3-chromium-linux.png](packages/desktop-client/e2e/budget.test.ts-snapshots/Budget-renders-the-summary-information-available-funds-overspent-budgeted-and-for-next-month-3-chromium-linux.png)
- [packages/desktop-client/e2e/budget.test.ts-snapshots/Budget-transfer-funds-to-another-category-1-chromium-linux.png](packages/desktop-client/e2e/budget.test.ts-snapshots/Budget-transfer-funds-to-another-category-1-chromium-linux.png)
- [packages/desktop-client/e2e/budget.test.ts-snapshots/Budget-transfer-funds-to-another-category-2-chromium-linux.png](packages/desktop-client/e2e/budget.test.ts-snapshots/Budget-transfer-funds-to-another-category-2-chromium-linux.png)
- [packages/desktop-client/e2e/budget.test.ts-snapshots/Budget-transfer-funds-to-another-category-3-chromium-linux.png](packages/desktop-client/e2e/budget.test.ts-snapshots/Budget-transfer-funds-to-another-category-3-chromium-linux.png)
- [packages/desktop-client/src/components/budget/BudgetCategories.tsx](packages/desktop-client/src/components/budget/BudgetCategories.tsx)
- [packages/desktop-client/src/components/budget/BudgetPageHeader.tsx](packages/desktop-client/src/components/budget/BudgetPageHeader.tsx)
- [packages/desktop-client/src/components/budget/BudgetTable.tsx](packages/desktop-client/src/components/budget/BudgetTable.tsx)
- [packages/desktop-client/src/components/budget/BudgetTotals.tsx](packages/desktop-client/src/components/budget/BudgetTotals.tsx)
- [packages/desktop-client/src/components/budget/DynamicBudgetTable.tsx](packages/desktop-client/src/components/budget/DynamicBudgetTable.tsx)
- [packages/desktop-client/src/components/budget/ExpenseCategory.tsx](packages/desktop-client/src/components/budget/ExpenseCategory.tsx)
- [packages/desktop-client/src/components/budget/ExpenseGroup.tsx](packages/desktop-client/src/components/budget/ExpenseGroup.tsx)
- [packages/desktop-client/src/components/budget/IncomeCategory.tsx](packages/desktop-client/src/components/budget/IncomeCategory.tsx)
- [packages/desktop-client/src/components/budget/IncomeGroup.tsx](packages/desktop-client/src/components/budget/IncomeGroup.tsx)
- [packages/desktop-client/src/components/budget/IncomeHeader.tsx](packages/desktop-client/src/components/budget/IncomeHeader.tsx)
- [packages/desktop-client/src/components/budget/MonthPicker.tsx](packages/desktop-client/src/components/budget/MonthPicker.tsx)
- [packages/desktop-client/src/components/budget/MonthsContext.tsx](packages/desktop-client/src/components/budget/MonthsContext.tsx)
- [packages/desktop-client/src/components/budget/RenderMonths.tsx](packages/desktop-client/src/components/budget/RenderMonths.tsx)
- [packages/desktop-client/src/components/budget/SidebarCategory.tsx](packages/desktop-client/src/components/budget/SidebarCategory.tsx)
- [packages/desktop-client/src/components/budget/SidebarGroup.tsx](packages/desktop-client/src/components/budget/SidebarGroup.tsx)
- [packages/desktop-client/src/components/budget/envelope/BalanceMovementMenu.tsx](packages/desktop-client/src/components/budget/envelope/BalanceMovementMenu.tsx)
- [packages/desktop-client/src/components/budget/envelope/CoverMenu.tsx](packages/desktop-client/src/components/budget/envelope/CoverMenu.tsx)
- [packages/desktop-client/src/components/budget/envelope/TransferMenu.tsx](packages/desktop-client/src/components/budget/envelope/TransferMenu.tsx)
- [packages/desktop-client/src/components/budget/envelope/budgetsummary/ToBudget.tsx](packages/desktop-client/src/components/budget/envelope/budgetsummary/ToBudget.tsx)
- [packages/desktop-client/src/components/budget/index.tsx](packages/desktop-client/src/components/budget/index.tsx)
- [packages/desktop-client/src/components/mobile/budget/BudgetTable.tsx](packages/desktop-client/src/components/mobile/budget/BudgetTable.tsx)
- [packages/desktop-client/src/components/mobile/budget/ExpenseCategoryList.tsx](packages/desktop-client/src/components/mobile/budget/ExpenseCategoryList.tsx)
- [packages/desktop-client/src/components/mobile/budget/ExpenseCategoryListItem.tsx](packages/desktop-client/src/components/mobile/budget/ExpenseCategoryListItem.tsx)
- [packages/desktop-client/src/components/mobile/budget/ExpenseGroupList.tsx](packages/desktop-client/src/components/mobile/budget/ExpenseGroupList.tsx)
- [packages/desktop-client/src/components/mobile/budget/ExpenseGroupListItem.tsx](packages/desktop-client/src/components/mobile/budget/ExpenseGroupListItem.tsx)
- [packages/desktop-client/src/components/mobile/budget/IncomeGroup.tsx](packages/desktop-client/src/components/mobile/budget/IncomeGroup.tsx)
- [packages/desktop-client/src/components/modals/EnvelopeBudgetSummaryModal.tsx](packages/desktop-client/src/components/modals/EnvelopeBudgetSummaryModal.tsx)

</details>



This page documents the Budget UI architecture, focusing on the dynamic table implementation, responsive month display, and the data flow between the spreadsheet layer and the user interface.

## Overview

The Budget UI is a complex, virtualized grid that displays budget data across multiple months. It dynamically adapts its layout based on available screen width, budget type (Envelope or Tracking), and user preferences. The interface is backed by the spreadsheet engine, which provides reactive updates for all calculated values.

**Budget UI Component Hierarchy**

```mermaid
graph TD
    subgraph "Core Budget View"
        B["Budget [index.tsx]"] --> AT["AutoSizingBudgetTable"]
        AT --> BT["BudgetTable"]
    end

    subgraph "Table Structure"
        BT --> BPH["BudgetPageHeader"]
        BT --> BTO["BudgetTotals"]
        BT --> BC["BudgetCategories"]
        BT --> BS["BudgetSummaries"]
    end

    subgraph "Dynamic Layout Entities"
        BPH --> MP["MonthPicker"]
        BC --> EG["ExpenseGroup"]
        BC --> EC["ExpenseCategory"]
        BC --> IG["IncomeGroup"]
        BC --> IC["IncomeCategory"]
    end

    subgraph "Context Providers"
        B --> EBP["EnvelopeBudgetProvider"]
        B --> TBP["TrackingBudgetProvider"]
        BT --> MCP["MonthsProvider"]
        BT --> SCP["SchedulesProvider"]
    end
```

Sources:
- [packages/desktop-client/src/components/budget/index.tsx:39-238]()
- [packages/desktop-client/src/components/budget/BudgetTable.tsx:61-267]()
- [packages/desktop-client/src/components/budget/DynamicBudgetTable.tsx:42-171]()

## Dynamic Layout & Responsive Month Display

The `AutoSizingBudgetTable` uses a responsive calculation to determine how many months can fit on the screen simultaneously. This is driven by the `getNumPossibleMonths` utility.

### Month Calculation Logic

The number of displayed months is calculated by subtracting the category sidebar width from the total available width and dividing the remainder into month columns.

| Available Width (Table Area) | Months Displayed |
| :--- | :--- |
| < 500px | 1 |
| 500px - 749px | 2 |
| 750px - 999px | 3 |
| 1000px - 1249px | 4 |
| 1250px - 1499px | 5 |
| > 1500px | 6 |

The sidebar width itself is dynamic, controlled by the `categoryExpandedState` preference (0, 1, or 2), which adds 100px increments to the base 200px width [packages/desktop-client/src/components/budget/DynamicBudgetTable.tsx:59-64]().

### Month Navigation & Hotkeys

Navigation between months is handled via the `MonthPicker` and global hotkeys.

- **Left/Right Arrow**: Move one month back or forward [packages/desktop-client/src/components/budget/DynamicBudgetTable.tsx:86-107]().
- **'0' Key**: Snap to the current month, centering it based on the number of displayed months [packages/desktop-client/src/components/budget/DynamicBudgetTable.tsx:108-127]().
- **'Shift+T'**: Overwrite with budget templates (if enabled) [packages/desktop-client/src/components/budget/DynamicBudgetTable.tsx:128-139]().

Sources:
- [packages/desktop-client/src/components/budget/DynamicBudgetTable.tsx:19-35]()
- [packages/desktop-client/src/components/budget/MonthPicker.tsx:30-217]()

## Budget Table Components

The `BudgetTable` serves as the primary coordinator for rendering the budget grid. It manages category grouping, collapsing/expanding logic, and drag-and-drop reordering.

### Component Breakdown

| Component | File | Role |
| :--- | :--- | :--- |
| `BudgetTotals` | [packages/desktop-client/src/components/budget/BudgetTotals.tsx]() | Renders the top header with "Category" label and global month totals. |
| `BudgetCategories` | [packages/desktop-client/src/components/budget/BudgetCategories.tsx]() | The main body of the table, iterating through groups and categories. |
| `SidebarGroup` | [packages/desktop-client/src/components/budget/SidebarGroup.tsx]() | The left-hand portion of a group row (Name, Add Category, Menu). |
| `SidebarCategory` | [packages/desktop-client/src/components/budget/SidebarCategory.tsx]() | The left-hand portion of a category row (Name, Drag handle, Menu). |

### Data Flow for Cell Editing

Editing a budget cell (e.g., "Budgeted" amount) follows this flow:
1. `BudgetTable` maintains `editing` state: `{ id: string, cell: string }` [packages/desktop-client/src/components/budget/BudgetTable.tsx:89-91]().
2. Components like `SidebarCategory` or `SidebarGroup` use `InputCell` to handle the transition from display to edit mode [packages/desktop-client/src/components/budget/SidebarCategory.tsx:157-180]().
3. Keyboard navigation (`Enter`, `Tab`) triggers `moveVertically` in `BudgetTable` to shift focus to the next/previous category [packages/desktop-client/src/components/budget/BudgetTable.tsx:166-203]().

Sources:
- [packages/desktop-client/src/components/budget/BudgetTable.tsx:89-203]()
- [packages/desktop-client/src/components/budget/SidebarCategory.tsx:157-180]()
- [packages/desktop-client/src/components/budget/SidebarGroup.tsx:228-245]()

## Drag and Drop Implementation

Actual Budget uses a custom sorting utility for reordering categories and groups within the budget table.

**Drag and Drop Logic Space**

```mermaid
sequenceDiagram
    participant UI as SidebarCategory
    participant Drag as useDraggable
    participant Drop as useDroppable
    participant Logic as BudgetTable._onReorderCategory

    UI->>Drag: User starts dragging category ID:123
    Drag-->>UI: Update dragState (preview)
    UI->>Drop: Hover over Category ID:456
    Drop-->>UI: Show DropHighlight
    UI->>Drop: Release mouse
    Drop->>Logic: onReorder(id: 123, dropPos: 'bottom', targetId: 456)
    Logic->>Logic: findSortDown(categories, 'bottom', 456)
    Logic->>Server: onReorderCategory({ id, groupId, targetId })
```

The table distinguishes between:
- **Group Reordering**: Handled by `_onReorderGroup` which excludes the Income group from sortable targets to prevent off-by-one errors [packages/desktop-client/src/components/budget/BudgetTable.tsx:154-164]().
- **Category Reordering**: Handled by `_onReorderCategory`. If a category is dropped onto a group header, it is moved to the top of that group [packages/desktop-client/src/components/budget/BudgetTable.tsx:113-152]().

Sources:
- [packages/desktop-client/src/components/budget/BudgetTable.tsx:113-164]()
- [packages/desktop-client/src/components/budget/SidebarCategory.tsx:125-149]()
- [packages/desktop-client/src/components/budget/SidebarGroup.tsx:199-227]()

## Prewarming & Spreadsheet Integration

To maintain a performant UI, the Budget component "prewarms" the spreadsheet cache. This ensures that when a user switches months, the data is already available locally in the client-side spreadsheet.

### Initialization Sequence

1. `Budget` component calls `get-budget-bounds` to find the range of months containing data [packages/desktop-client/src/components/budget/index.tsx:61-62]().
2. `prewarmAllMonths` is called with the current `budgetType` and `bounds` [packages/desktop-client/src/components/budget/index.tsx:64-69]().
3. As the user navigates, `onMonthSelect` triggers `prewarmMonth` for the adjacent month in the direction of travel (Left/Right) to anticipate the next move [packages/desktop-client/src/components/budget/index.tsx:87-117]().

Sources:
- [packages/desktop-client/src/components/budget/index.tsx:59-75]()
- [packages/desktop-client/src/components/budget/index.tsx:87-117]()
- [packages/desktop-client/src/components/budget/util.ts:37-37]()

## Budget Summary & Funds Management

The summary area provides high-level metrics and access to fund management actions.

### Envelope Budget Summary
The `EnvelopeBudgetSummaryModal` provides detailed breakdown of funds and allows users to:
- **Transfer Available**: Move funds from "To Budget" to a specific category [packages/desktop-client/src/components/modals/EnvelopeBudgetSummaryModal.tsx:54-81]().
- **Cover Overbudgeted**: Use available funds to zero out negative category balances [packages/desktop-client/src/components/modals/EnvelopeBudgetSummaryModal.tsx:83-110]().
- **Hold Buffer**: Set aside a specific amount in the current month [packages/desktop-client/src/components/modals/EnvelopeBudgetSummaryModal.tsx:112-127]().

### Budget Actions
Budget actions are dispatched via `onBudgetAction` and processed by the core budget logic. Common actions include:
- `transfer-available`: Moves money from the available pool to a category [packages/desktop-client/src/components/budget/envelope/budgetsummary/ToBudget.tsx:124-130]().
- `cover-overbudgeted`: Uses funds from one category to cover spending in another [packages/desktop-client/src/components/budget/envelope/CoverMenu.tsx:59-65]().
- `hold`: Reserves funds in the "To Budget" pool [packages/desktop-client/src/components/budget/envelope/budgetsummary/ToBudget.tsx:115-117]().

Sources:
- [packages/desktop-client/src/components/modals/EnvelopeBudgetSummaryModal.tsx:31-186]()
- [packages/desktop-client/src/components/budget/envelope/budgetsummary/ToBudget.tsx:25-150]()
- [packages/desktop-client/src/components/budget/envelope/CoverMenu.tsx:32-122]()

---

# Page: Categories & Category Groups

# Categories & Category Groups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/autocomplete/AccountAutocomplete.tsx](packages/desktop-client/src/components/autocomplete/AccountAutocomplete.tsx)
- [packages/desktop-client/src/components/autocomplete/Autocomplete.tsx](packages/desktop-client/src/components/autocomplete/Autocomplete.tsx)
- [packages/desktop-client/src/components/autocomplete/CategoryAutocomplete.tsx](packages/desktop-client/src/components/autocomplete/CategoryAutocomplete.tsx)
- [packages/desktop-client/src/components/autocomplete/ItemHeader.tsx](packages/desktop-client/src/components/autocomplete/ItemHeader.tsx)
- [packages/desktop-client/src/components/autocomplete/PayeeAutocomplete.test.tsx](packages/desktop-client/src/components/autocomplete/PayeeAutocomplete.test.tsx)
- [packages/desktop-client/src/components/autocomplete/PayeeAutocomplete.tsx](packages/desktop-client/src/components/autocomplete/PayeeAutocomplete.tsx)
- [packages/desktop-client/src/components/modals/CategoryGroupMenuModal.tsx](packages/desktop-client/src/components/modals/CategoryGroupMenuModal.tsx)
- [packages/desktop-client/src/components/modals/CategoryMenuModal.tsx](packages/desktop-client/src/components/modals/CategoryMenuModal.tsx)
- [packages/desktop-client/src/components/modals/ScheduledTransactionMenuModal.tsx](packages/desktop-client/src/components/modals/ScheduledTransactionMenuModal.tsx)
- [packages/desktop-client/src/components/transactions/SelectedTransactionsButton.tsx](packages/desktop-client/src/components/transactions/SelectedTransactionsButton.tsx)
- [packages/desktop-client/src/hooks/useNearbyPayees.ts](packages/desktop-client/src/hooks/useNearbyPayees.ts)
- [packages/desktop-client/src/payees/location-adapters.ts](packages/desktop-client/src/payees/location-adapters.ts)
- [packages/desktop-client/src/payees/location-integration.test.ts](packages/desktop-client/src/payees/location-integration.test.ts)
- [packages/desktop-client/src/payees/location-service.ts](packages/desktop-client/src/payees/location-service.ts)
- [packages/loot-core/src/server/transactions/merge.test.ts](packages/loot-core/src/server/transactions/merge.test.ts)
- [packages/loot-core/src/server/transactions/merge.ts](packages/loot-core/src/server/transactions/merge.ts)
- [packages/loot-core/src/shared/merge.test.ts](packages/loot-core/src/shared/merge.test.ts)
- [packages/loot-core/src/shared/merge.ts](packages/loot-core/src/shared/merge.ts)

</details>



Categories and category groups form the hierarchical structure for organizing and budgeting transactions in Actual Budget. Categories represent individual budget line items (e.g., "Groceries", "Rent"), while category groups provide a higher-level organizational structure (e.g., "Bills", "Daily Expenses"). This system enables envelope budgeting methodologies where each category receives a budgeted amount.

For information about budget allocation and goal templates, see [Budget Templates & Goal Automation](#5.2). For transaction categorization through rules, see [Transaction Rules & Automation](#6.2).

## Data Model Architecture

Categories and category groups are stored as separate entities in the SQLite database with a hierarchical relationship. Both entities participate in the CRDT synchronization system.

```mermaid
erDiagram
    "CategoryGroupEntity" ||--o{ "CategoryEntity" : "contains (cat_group)"
    "CategoryEntity" ||--o{ "TransactionEntity" : "categorizes"
    
    "CategoryGroupEntity" {
        text id PK
        text name
        integer is_income
        real sort_order
        integer tombstone
        integer hidden
    }
    
    "CategoryEntity" {
        text id PK
        text name
        integer is_income
        text cat_group FK
        real sort_order
        integer tombstone
        integer hidden
    }
```

**Sources:** [packages/loot-core/src/types/models.d.ts:71-89](), [packages/loot-core/src/server/budget/actions.ts:88-91]()

### Data Entity Definitions

The core models for these entities are defined in the shared types:

| Entity | Type Definition | Key Fields |
|-------|-------|------|
| Category Group | `CategoryGroupEntity` | `id`, `name`, `is_income`, `hidden`, `categories` (nested array in UI) |
| Category | `CategoryEntity` | `id`, `name`, `cat_group`, `is_income`, `hidden` |

**Sources:** [packages/loot-core/src/types/models.d.ts:71-89]()

## Category Management

Category management is handled through a specialized handler system in the backend, which wraps operations in `mutator` and `undoable` decorators to ensure data integrity and support the undo/redo system.

### Core Handlers and Data Flow

The backend exposes several methods for category and group manipulation via the `BudgetHandlers` type.

```mermaid
sequenceDiagram
    participant UI as "FinancesApp (React)"
    participant API as "loot-core/src/client/api"
    participant H as "BudgetHandlers (server/budget/app.ts)"
    participant DB as "SQLite (server/db/index.ts)"

    UI->>API: send('category-create', { name, groupId })
    API->>H: createCategory({ name, groupId, ... })
    H->>H: mutator(undoable(createCategory))
    H->>DB: insert('categories', ...)
    DB-->>H: category_id
    H-->>UI: category_id
```

**Sources:** [packages/loot-core/src/server/budget/app.ts:52-61](), [packages/loot-core/src/server/budget/app.ts:149-158]()

### Key Management Functions

| Function | File | Description |
|----------|------|-------------|
| `createCategory` | [packages/loot-core/src/server/budget/app.ts:52]() | Creates a new category within a group. |
| `deleteCategory` | [packages/loot-core/src/server/budget/app.ts:56]() | Removes a category. If it has transactions, a transfer is required. |
| `moveCategory` | [packages/loot-core/src/server/budget/app.ts:54]() | Moves a category to a different group or position. |
| `sortCategories` | [packages/desktop-client/src/components/modals/CategoryGroupMenuModal.tsx:103-104]() | Triggered via `onSortCategories` to reorder items alphabetically. |

**Sources:** [packages/loot-core/src/server/budget/app.ts:52-61](), [packages/desktop-client/src/components/modals/CategoryGroupMenuModal.tsx:103-104]()

## Visibility and Hidden Categories

Actual supports "hiding" categories and groups. This is distinct from deletion (`tombstone`); hidden categories remain in the database and are used for historical reports but are filtered out of the main budget view.

### Hidden Logic
- **Group Hidden**: If a `category_group` is marked `hidden`, all child categories are effectively hidden in the UI [packages/desktop-client/src/components/autocomplete/CategoryAutocomplete.tsx:156-174]().
- **Category Hidden**: Individual categories can be hidden independently.
- **UI Interaction**: The `CategoryMenuModal` provides a `toggleVisibility` action which calls `onToggleVisibility` [packages/desktop-client/src/components/modals/CategoryMenuModal.tsx:222-243]().

**Sources:** [packages/loot-core/src/server/budget/actions.ts:88-91](), [packages/desktop-client/src/components/modals/CategoryMenuModal.tsx:222-227](), [packages/desktop-client/src/components/autocomplete/CategoryAutocomplete.tsx:156-174]()

## Budgeting Integration

Categories are the primary targets for budget amounts. Depending on the `budgetType` preference (`envelope` vs `tracking`), different tables and logic are used.

### Budget Tables
- `zero_budgets`: Used for Envelope (Zero-based) budgeting.
- `reflect_budgets`: Used for Tracking budgeting.

**Sources:** [packages/loot-core/src/server/budget/actions.ts:43-47]()

### Budgeting Actions
The system provides complex actions to manipulate category budgets based on historical data:
- `copyPreviousMonth`: Copies all non-income, non-hidden category budget amounts from the previous month. [packages/loot-core/src/server/budget/actions.ts:218-242]()
- `set3MonthAvg` / `setNMonthAvg`: Calculates the average spending for a category over N months and sets the budget to that value. [packages/loot-core/src/server/budget/actions.ts:29-32]()
- `coverOverspending`: Transfers funds from one category to another to cover a negative balance. [packages/loot-core/src/server/budget/app.ts:118-120]()

## Category Selection and Autocomplete

The UI uses a specialized `CategoryAutocomplete` component to handle category selection in transaction editing and rules.

### Features
- **Grouping**: Items are grouped by their `CategoryGroupEntity` [packages/desktop-client/src/components/autocomplete/CategoryAutocomplete.tsx:76-121]().
- **Split Transactions**: A special "Split" option can be injected for transaction categorization [packages/desktop-client/src/components/autocomplete/CategoryAutocomplete.tsx:79-82]().
- **Filtering**: Suggestions are filtered using `filterCategorySuggestions` which matches against both category and group names [packages/desktop-client/src/components/autocomplete/CategoryAutocomplete.tsx:36]().

**Sources:** [packages/desktop-client/src/components/autocomplete/CategoryAutocomplete.tsx:76-121](), [packages/desktop-client/src/components/autocomplete/Autocomplete.tsx:93-108]()

## Category-Schedule Integration

Categories are linked to Schedules through Goal Templates. This allows the budget to automatically calculate how much money is needed for upcoming recurring transactions.

### Schedule Goal Indicators
The UI provides indicators for categories that have a "schedule" type goal.
- **Logic**: The system looks for schedules matching the name defined in the category's template.
- **Actions**: The `SelectedTransactionsButton` allows linking/unlinking transactions to schedules, which indirectly affects category budgeting through the template system [packages/desktop-client/src/components/transactions/SelectedTransactionsButton.tsx:59-60]().

**Sources:** [packages/desktop-client/src/components/transactions/SelectedTransactionsButton.tsx:59-60](), [packages/desktop-client/src/components/modals/ScheduledTransactionMenuModal.tsx:59-62]()

## Transaction Categorization and Merging

When transactions are merged, the category of the "kept" transaction is preserved, or if one is null, the category from the "dropped" transaction is inherited.

### Merge Logic
- **Category Inheritance**: During `mergeTransactionsNoTransfer`, the system updates the `keep` transaction with `keep.category || drop.category` [packages/loot-core/src/server/transactions/merge.ts:172]().
- **Transfer Handling**: If a transaction is a transfer to an on-budget account, the category is cleared out as transfers between on-budget accounts do not affect category balances [packages/loot-core/src/server/transactions/merge.ts:54-60]().

**Sources:** [packages/loot-core/src/server/transactions/merge.ts:54-60](), [packages/loot-core/src/server/transactions/merge.ts:172]()

---

# Page: Schedules & Recurring Transactions

# Schedules & Recurring Transactions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/payees/ManagePayees.tsx](packages/desktop-client/src/components/payees/ManagePayees.tsx)
- [packages/desktop-client/src/components/payees/PayeeMenu.tsx](packages/desktop-client/src/components/payees/PayeeMenu.tsx)
- [packages/desktop-client/src/components/payees/PayeeTable.tsx](packages/desktop-client/src/components/payees/PayeeTable.tsx)
- [packages/desktop-client/src/components/payees/PayeeTableRow.tsx](packages/desktop-client/src/components/payees/PayeeTableRow.tsx)
- [packages/desktop-client/src/components/schedules/DiscoverSchedules.tsx](packages/desktop-client/src/components/schedules/DiscoverSchedules.tsx)
- [packages/desktop-client/src/components/schedules/ScheduleLink.tsx](packages/desktop-client/src/components/schedules/ScheduleLink.tsx)
- [packages/desktop-client/src/components/schedules/SchedulesTable.tsx](packages/desktop-client/src/components/schedules/SchedulesTable.tsx)
- [packages/desktop-client/src/components/schedules/StatusBadge.tsx](packages/desktop-client/src/components/schedules/StatusBadge.tsx)
- [packages/desktop-client/src/components/schedules/index.tsx](packages/desktop-client/src/components/schedules/index.tsx)
- [packages/desktop-client/src/components/table.tsx](packages/desktop-client/src/components/table.tsx)
- [packages/desktop-client/src/components/transactions/useTransactionRowContextActions.ts](packages/desktop-client/src/components/transactions/useTransactionRowContextActions.ts)
- [packages/desktop-client/src/hooks/usePreviewTransactions.test.ts](packages/desktop-client/src/hooks/usePreviewTransactions.test.ts)
- [packages/desktop-client/src/hooks/usePreviewTransactions.ts](packages/desktop-client/src/hooks/usePreviewTransactions.ts)
- [packages/desktop-client/src/hooks/useSchedules.test.ts](packages/desktop-client/src/hooks/useSchedules.test.ts)
- [packages/desktop-client/src/hooks/useSchedules.ts](packages/desktop-client/src/hooks/useSchedules.ts)
- [packages/loot-core/migrations/1783004650757_schedule_sort_order.sql](packages/loot-core/migrations/1783004650757_schedule_sort_order.sql)
- [packages/loot-core/src/server/aql/schema/index.ts](packages/loot-core/src/server/aql/schema/index.ts)
- [packages/loot-core/src/server/db/index.test.ts](packages/loot-core/src/server/db/index.test.ts)
- [packages/loot-core/src/server/db/index.ts](packages/loot-core/src/server/db/index.ts)
- [packages/loot-core/src/server/db/types/index.ts](packages/loot-core/src/server/db/types/index.ts)
- [packages/loot-core/src/server/schedules/app.test.ts](packages/loot-core/src/server/schedules/app.test.ts)
- [packages/loot-core/src/server/schedules/app.ts](packages/loot-core/src/server/schedules/app.ts)
- [packages/loot-core/src/shared/schedules.test.ts](packages/loot-core/src/shared/schedules.test.ts)
- [packages/loot-core/src/shared/schedules.ts](packages/loot-core/src/shared/schedules.ts)
- [packages/loot-core/src/types/models/schedule.ts](packages/loot-core/src/types/models/schedule.ts)
- [upcoming-release-notes/search-transfer-prefix-payees.md](upcoming-release-notes/search-transfer-prefix-payees.md)

</details>



This document covers the schedules and recurring transactions system in Actual Budget. Schedules represent expected future transactions that can occur once or repeat on a regular pattern. The system automatically calculates upcoming transaction dates, tracks their status (due, missed, paid, etc.), and generates preview transactions that can be used for forecasting and budget planning.

For information about transaction rules that can be linked to schedules, see [Transaction Rules & Automation](#6.2). For budget goal templates that can reference schedules, see [Budget Templates & Goal Automation](#5.2).

## System Architecture

The schedules system consists of three primary layers: a core calculation engine that handles recurring date logic and status computation, a preview transaction generator that creates future transaction records, and UI components for display and management.

Actual Budget uses a local-first approach where schedule state is stored in SQLite and synchronized via CRDT messages [packages/loot-core/src/server/db/index.ts:212-223]().

### Diagram: System Architecture

Title: Schedule Management Architecture
```mermaid
graph TB
    subgraph "UI Layer"
        ST["SchedulesTable.tsx<br/>(desktop-client)"]
        SL["SchedulesList.tsx<br/>(mobile)"]
        SB["StatusBadge.tsx"]
    end
    
    subgraph "Hooks & State"
        US["useSchedules"]
        CS["useCachedSchedules"]
        PT["usePreviewTransactions"]
    end
    
    subgraph "Core Logic"
        SC["schedules.ts<br/>getStatus()<br/>getNextDate()<br/>computeSchedulePreviewTransactions()"]
        RC["RecurConfig<br/>recurConfigToRSchedule()"]
        APP["schedules/app.ts<br/>createSchedule()<br/>setNextDate()"]
    end
    
    subgraph "Database Space"
        DB[("SQLite: schedules")]
        TX[("SQLite: transactions")]
        RULES_DB[("SQLite: rules")]
    end
    
    subgraph "External Integration"
        RULES["Rule.ts<br/>link-schedule action"]
        TMPL["Budget Templates<br/>schedule goal type"]
    end
    
    ST --> US
    SL --> US
    US --> SC
    US --> DB
    PT --> SC
    PT --> CS
    SC --> RC
    SC --> DB
    SC --> TX
    ST --> PT
    APP --> DB
    APP --> RULES_DB
    RULES -.links to.-> DB
    TMPL -.references.-> DB
```

**Sources:**
- [packages/loot-core/src/shared/schedules.ts:1-35]()
- [packages/loot-core/src/server/schedules/app.ts:9-40]()
- [packages/desktop-client/src/components/schedules/SchedulesTable.tsx:21-29]()

## Data Model

### ScheduleEntity Structure

A schedule represents a planned transaction with optional recurrence rules. The core entity contains transaction template data (payee, account, amount) and scheduling information. Schedules are intrinsically linked to a Rule.

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique identifier |
| `rule` | string | Associated rule ID [packages/loot-core/src/server/schedules/app.ts:173-182]() |
| `name` | string | Display name (trimmed on save) [packages/loot-core/src/server/schedules/app.ts:165-178]() |
| `next_date` | string | Next occurrence date (YYYY-MM-DD) [packages/loot-core/src/shared/schedules.ts:11-12]() |
| `completed` | boolean | Whether schedule is marked complete [packages/loot-core/src/shared/schedules.ts:19-20]() |
| `posts_transaction` | boolean | Whether to auto-create transactions [packages/loot-core/src/shared/schedules.ts:57-59]() |
| `tombstone` | boolean | Soft-delete flag |
| `_payee` | string | Extracted payee ID from conditions [packages/loot-core/src/shared/schedules.ts:214-221]() |
| `_account` | string | Extracted account ID from conditions [packages/loot-core/src/shared/schedules.ts:222-225]() |
| `_amount` | number \| object | Amount or range (`{num1, num2}`) [packages/loot-core/src/shared/schedules.ts:226-233]() |
| `_amountOp` | string | Amount operator: 'is', 'isapprox', 'isbetween' [packages/loot-core/src/shared/schedules.ts:229-232]() |
| `_date` | string \| RecurConfig | Simple date or recurring configuration [packages/loot-core/src/shared/schedules.ts:234-239]() |
| `_conditions` | array | Rule conditions defining schedule criteria [packages/loot-core/src/types/models/schedule.ts:6-6]() |

**Sources:**
- [packages/loot-core/src/shared/schedules.ts:11-35]()
- [packages/loot-core/src/server/schedules/app.ts:173-208]()
- [packages/loot-core/src/server/aql/schema/index.ts:107-127]()

### RecurConfig Structure

Recurring schedules use a configuration object that defines the recurrence pattern:

```typescript
{
  start: string,              // Start date (YYYY-MM-DD)
  frequency: 'daily' | 'weekly' | 'monthly' | 'yearly',
  interval?: number,          // Every N periods (default: 1)
  endMode?: 'never' | 'after_n_occurrences' | 'on_date',
  endOccurrences?: number,    // Number of times to occur
  endDate?: string,           // End date for recurrence
  skipWeekend?: boolean,      // Skip weekend dates
  weekendSolveMode?: 'before' | 'after', // Move to Friday/Monday
  patterns?: Array<{          // For monthly schedules
    type: 'day' | 'SU' | 'MO' | 'TU' | 'WE' | 'TH' | 'FR' | 'SA',
    value: number             // Day of month or week number (-1 for last)
  }>
}
```

**Sources:**
- [packages/loot-core/src/shared/schedules.ts:160-212]()
- [packages/loot-core/src/server/schedules/app.ts:237-240]()

## Schedule Status System

### Status Calculation Flow

The status of a schedule is computed based on the next occurrence date, completion state, and whether matching transactions exist in the database.

Title: getStatus() Logic Flow
```mermaid
flowchart TD
    START["getStatus(nextDate, completed, hasTrans, upcomingLength)"]
    
    CHK_COMP{"completed<br/>== true?"}
    CHK_TRANS{"hasTrans<br/>== true?"}
    CHK_TODAY{"nextDate<br/>== today?"}
    CHK_UPCOMING{"nextDate within<br/>upcoming period?"}
    CHK_PAST{"nextDate<br/>< today?"}
    
    COMP["'completed'"]
    PAID["'paid'"]
    DUE["'due'"]
    UPCOMING["'upcoming'"]
    MISSED["'missed'"]
    SCHEDULED["'scheduled'"]
    
    START --> CHK_COMP
    CHK_COMP -->|yes| COMP
    CHK_COMP -->|no| CHK_TRANS
    CHK_TRANS -->|yes| PAID
    CHK_TRANS -->|no| CHK_TODAY
    CHK_TODAY -->|yes| DUE
    CHK_TODAY -->|no| CHK_UPCOMING
    CHK_UPCOMING -->|yes| UPCOMING
    CHK_UPCOMING -->|no| CHK_PAST
    CHK_PAST -->|yes| MISSED
    CHK_PAST -->|no| SCHEDULED
```

**Sources:**
- [packages/loot-core/src/shared/schedules.ts:11-35]()

### Status Types

| Status | Description |
|--------|-------------|
| `completed` | Schedule marked as complete [packages/loot-core/src/shared/schedules.ts:20-20]() |
| `paid` | Transaction exists for this occurrence [packages/loot-core/src/shared/schedules.ts:22-22]() |
| `due` | Due today [packages/loot-core/src/shared/schedules.ts:23-24]() |
| `upcoming` | Due within upcoming period [packages/loot-core/src/shared/schedules.ts:25-29]() |
| `missed` | Past due with no transaction [packages/loot-core/src/shared/schedules.ts:30-31]() |
| `scheduled` | Future date beyond upcoming period [packages/loot-core/src/shared/schedules.ts:33-33]() |

**Sources:**
- [packages/loot-core/src/shared/schedules.ts:11-35]()
- [packages/loot-core/src/shared/schedules.test.ts:30-73]()

### Transaction Detection

The system determines if a schedule has been paid by matching it to posted transactions within a specific date window.

Title: getHasTransactionsQuery Data Flow
```mermaid
graph LR
    SCH["Schedule Entity"]
    
    QUERY["getHasTransactionsQuery()"]
    
    FILTER["Filter:<br/>schedule == id AND<br/>date >= getScheduleOccurrenceMatchStartDate()"]
    
    TX[("DbTransaction table")]
    
    RESULT["hasTrans: boolean"]
    
    SCH --> QUERY
    QUERY --> FILTER
    FILTER --> TX
    TX --> RESULT
```

The date lower-bound for matching varies:
- For exact matches (`op: 'is'`) or auto-posted transactions (`posts_transaction`), it uses the exact occurrence date [packages/loot-core/src/shared/schedules.ts:54-59]().
- Otherwise, it applies a 2-day lookback window to catch early payments [packages/loot-core/src/shared/schedules.ts:60-60]().

**Sources:**
- [packages/loot-core/src/shared/schedules.ts:49-61]()
- [packages/loot-core/src/shared/schedules.ts:124-152]()

## Recurring Date Calculation

### RSchedule Integration

Actual Budget uses the `rschedule` library to calculate recurring dates. The `recurConfigToRSchedule()` function converts the application's configuration format to the engine's rule format.

Title: RSchedule Integration Flow
```mermaid
graph TB
    subgraph "Application Space"
        RC["RecurConfig"]
    end
    
    subgraph "Logic Space"
        CONV["recurConfigToRSchedule()"]
    end
    
    subgraph "Library Space"
        RS["IRuleOptions<br/>(byDayOfMonth, byDayOfWeek)"]
    end
    
    subgraph "Calculation Space"
        ENG["getNextDate()"]
    end
    
    RC --> CONV
    CONV --> RS
    RS --> ENG
```

**Sources:**
- [packages/loot-core/src/shared/schedules.ts:160-212]()
- [packages/loot-core/src/shared/schedules.ts:242-260]()

### Monthly Pattern Handling

Monthly schedules support complex patterns including specific days and day-of-week positions. The system splits patterns into two RSchedule rules: one for day-of-month patterns and one for day-of-week patterns [packages/loot-core/src/shared/schedules.ts:192-202]().

**Sources:**
- [packages/loot-core/src/shared/schedules.ts:191-206]()
- [packages/loot-core/src/shared/schedules.test.ts:87-114]()

## Preview Transaction Generation

### forceUpcoming Flag

The `forceUpcoming` flag indicates whether a preview transaction should be treated as upcoming regardless of its date. This is critical for forecasting and budget planning.

1. **Past Dates**: For missed recurring schedules, past entries have `forceUpcoming: false` [packages/loot-core/src/shared/schedules.test.ts:147-147]().
2. **Future Dates**: Future dates that differ from `next_date` are forced upcoming [packages/loot-core/src/shared/schedules.test.ts:172-172]().
3. **Paid Schedules**: If a schedule is paid, the system shifts the `next_date` and forces it upcoming [packages/loot-core/src/shared/schedules.test.ts:212-214]().

**Sources:**
- [packages/loot-core/src/shared/schedules.test.ts:104-214]()
- [packages/desktop-client/src/hooks/usePreviewTransactions.ts:76-87]()

## Schedule UI Components

### SchedulesTable Component

The `SchedulesTable` renders the list of schedules with status badges and action menus. It supports "minimal" mode for selection contexts and a full mode for the main schedules view [packages/desktop-client/src/components/schedules/SchedulesTable.tsx:30-51]().

**Sources:**
- [packages/desktop-client/src/components/schedules/SchedulesTable.tsx:149-241]()

### Schedule Amount Display

The `ScheduleAmountCell` handles formatting for different operator types. It uses `getScheduledAmount` to resolve the numeric value [packages/desktop-client/src/components/schedules/SchedulesTable.tsx:76-76]().

| Operator | Symbol | Display Logic |
|----------|--------|---------------|
| `isapprox` | `~` | Approximately {{currencyAmount}} [packages/desktop-client/src/components/schedules/SchedulesTable.tsx:81-84]() |
| `isbetween` | `±` | {{currency1}} to {{currency2}} [packages/desktop-client/src/components/schedules/SchedulesTable.tsx:85-89]() |

**Sources:**
- [packages/desktop-client/src/components/schedules/SchedulesTable.tsx:66-147]()

## Schedule Management Logic

### Rule and Condition Syncing

Schedules are backed by rules. When conditions of a schedule are updated, the system must keep the rule actions (like `set amount`) in sync with the conditions to avoid stale data when posting transactions [packages/loot-core/src/server/schedules/app.ts:141-144]().

- **updateConditions**: Merges new conditions into existing rule conditions [packages/loot-core/src/server/schedules/app.ts:105-124]().
- **updateActions**: Rewrites plain `set amount` actions to match the current amount condition value [packages/loot-core/src/server/schedules/app.ts:156-170]().

**Sources:**
- [packages/loot-core/src/server/schedules/app.ts:105-171]()

### Advancing Schedules

The `setNextDate` function is responsible for calculating the subsequent date after a transaction is posted or skipped.

Title: setNextDate Execution Sequence
```mermaid
sequenceDiagram
    participant UI as SchedulesTable.tsx
    participant App as schedules/app.ts
    participant Shared as shared/schedules.ts
    participant RS as RSchedule

    UI->>App: skipNextDate(id)
    App->>App: setNextDate({ id, skipRequested: true })
    App->>Shared: getNextDate(dateCond, currentNextDate)
    Shared->>RS: occurrences({ start, take: 1 })
    RS-->>Shared: nextOccurrence
    Shared-->>App: nextDateString
    App->>App: db.updateWithSchema('schedules', { next_date })
```

**Sources:**
- [packages/loot-core/src/server/schedules/app.ts:210-250]()
- [packages/loot-core/src/shared/schedules.ts:242-260]()

---

# Page: Transaction Management

# Transaction Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/accounts/Account.tsx](packages/desktop-client/src/components/accounts/Account.tsx)
- [packages/desktop-client/src/components/accounts/Header.tsx](packages/desktop-client/src/components/accounts/Header.tsx)
- [packages/desktop-client/src/components/formula/QueryManager.tsx](packages/desktop-client/src/components/formula/QueryManager.tsx)
- [packages/desktop-client/src/components/rules/ActionExpression.tsx](packages/desktop-client/src/components/rules/ActionExpression.tsx)
- [packages/desktop-client/src/components/rules/ConditionExpression.tsx](packages/desktop-client/src/components/rules/ConditionExpression.tsx)
- [packages/desktop-client/src/components/rules/RuleEditor.tsx](packages/desktop-client/src/components/rules/RuleEditor.tsx)
- [packages/desktop-client/src/components/rules/RuleRow.tsx](packages/desktop-client/src/components/rules/RuleRow.tsx)
- [packages/desktop-client/src/components/rules/Value.tsx](packages/desktop-client/src/components/rules/Value.tsx)
- [packages/desktop-client/src/components/transactions/TransactionList.tsx](packages/desktop-client/src/components/transactions/TransactionList.tsx)
- [packages/desktop-client/src/components/transactions/TransactionsTable.test.tsx](packages/desktop-client/src/components/transactions/TransactionsTable.test.tsx)
- [packages/desktop-client/src/components/transactions/TransactionsTable.tsx](packages/desktop-client/src/components/transactions/TransactionsTable.tsx)
- [packages/desktop-client/src/hooks/useDisplayPayee.tsx](packages/desktop-client/src/hooks/useDisplayPayee.tsx)
- [packages/desktop-client/src/hooks/useFormulaExecution.test.ts](packages/desktop-client/src/hooks/useFormulaExecution.test.ts)
- [packages/desktop-client/src/hooks/useFormulaExecution.ts](packages/desktop-client/src/hooks/useFormulaExecution.ts)
- [packages/loot-core/src/mocks/budget.ts](packages/loot-core/src/mocks/budget.ts)
- [packages/loot-core/src/mocks/index.ts](packages/loot-core/src/mocks/index.ts)
- [packages/loot-core/src/server/rules/action.ts](packages/loot-core/src/server/rules/action.ts)
- [packages/loot-core/src/server/rules/app.ts](packages/loot-core/src/server/rules/app.ts)
- [packages/loot-core/src/server/rules/formula-action.test.ts](packages/loot-core/src/server/rules/formula-action.test.ts)
- [packages/loot-core/src/server/rules/index.test.ts](packages/loot-core/src/server/rules/index.test.ts)
- [packages/loot-core/src/server/rules/rule.ts](packages/loot-core/src/server/rules/rule.ts)
- [packages/loot-core/src/server/transactions/transaction-rules.test.ts](packages/loot-core/src/server/transactions/transaction-rules.test.ts)
- [packages/loot-core/src/server/transactions/transaction-rules.ts](packages/loot-core/src/server/transactions/transaction-rules.ts)
- [packages/loot-core/src/shared/rules.test.ts](packages/loot-core/src/shared/rules.test.ts)
- [packages/loot-core/src/shared/rules.ts](packages/loot-core/src/shared/rules.ts)
- [packages/loot-core/src/shared/transactions.test.ts](packages/loot-core/src/shared/transactions.test.ts)
- [packages/loot-core/src/shared/transactions.ts](packages/loot-core/src/shared/transactions.ts)
- [packages/loot-core/src/types/models/rule.ts](packages/loot-core/src/types/models/rule.ts)
- [upcoming-release-notes/fix-schedule-preview-split-payee.md](upcoming-release-notes/fix-schedule-preview-split-payee.md)
- [upcoming-release-notes/show-group-column.md](upcoming-release-notes/show-group-column.md)

</details>



This document provides a high-level overview of the transaction management system in Actual Budget, focusing on how transaction data is edited, automated via rules, synchronized with banks, and reconciled. Transactions flow through a multi-stage pipeline: input/import → normalization → rule processing → matching/reconciliation → persistence.

## Transaction Data Flow

Transactions in Actual Budget move through a processing pipeline that ensures data integrity and consistency across the local-first architecture.

**Transaction Processing Pipeline**

```mermaid
flowchart TD
    subgraph "Input Layer"
        Manual["Manual Entry
        TransactionsTable.tsx"]
        Sync["Bank Sync
        syncAccount()"]
        Import["File Import
        OFX/CSV/QFX"]
    end
    
    subgraph "Logic Layer"
        Normalize["Normalization
        normalizeTransactions()"]
        Rules["Rule Engine
        runRules()"]
        Match["Matching Algorithm
        matchTransactions()"]
        Reconcile["Reconciliation
        reconcileTransactions()"]
    end
    
    subgraph "Persistence Layer"
        Batch["Batch Update
        batchUpdateTransactions()"]
        SQLite["SQLite DB
        db.insertTransaction()"]
        CRDT["CRDT Sync
        withMutation()"]
    end
    
    Manual --> Normalize
    Sync --> Normalize
    Import --> Normalize
    
    Normalize --> Rules
    Rules --> Match
    Match --> Reconcile
    
    Reconcile --> Batch
    Batch --> SQLite
    SQLite --> CRDT
```

Sources: [packages/desktop-client/src/components/transactions/TransactionList.tsx:67-88](), [packages/loot-core/src/server/transactions/transaction-rules.ts:224-234]()

## Transaction UI & Editing

The primary interface for managing transactions is a virtualized table that supports inline editing, keyboard navigation, and bulk operations. The system uses "optimistic updates," where the UI reflects changes immediately while the background worker processes the persistence.

*   **Inline Editing**: Handled via specialized cell components like `InputCell`, `CategoryAutocomplete`, and `PayeeAutocomplete` [packages/desktop-client/src/components/transactions/TransactionsTable.tsx:91-103]().
*   **Split Transactions**: Managed via a parent-child relationship where the sum of child amounts must equal the parent amount. Sub-transactions are assigned distinct descending `sort_order` values [packages/loot-core/src/shared/transactions.ts:61-68](), [packages/loot-core/src/shared/transactions.ts:97-111]().
*   **Batch Operations**: Supports bulk editing, duplicating, and deleting transactions via the `SelectedTransactionsButton` and associated batch handlers [packages/desktop-client/src/components/accounts/Header.tsx:99-121]().

For details, see [Transaction UI & Editing](#6.1).

## Transaction Rules & Automation

Actual Budget features a powerful rules engine that automates categorization and cleanup. Rules consist of conditions (IF) and actions (THEN).

**Rule Entity Structure**

| Entity | Code Identifier | Role |
| --- | --- | --- |
| **Condition** | `RuleConditionEntity` | Defines matching criteria (e.g., `payee is 'Amazon'`) |
| **Action** | `RuleActionEntity` | Defines transformations (e.g., `set category to 'Shopping'`) |
| **Stage** | `rule.stage` | Determines if rule runs before (`pre`) or after (`post`) processing |

Rules are ranked and applied in a specific order to ensure predictable outcomes. The system supports advanced features like Handlebars templates for notes and formula-based actions for complex amount calculations [packages/loot-core/src/server/rules/action.ts:59-69](), [packages/loot-core/src/server/rules/action.ts:94-118]().

For details, see [Transaction Rules & Automation](#6.2).

## Bank Synchronization & Import

Transactions can be fetched automatically via third-party aggregators or imported manually from files.

*   **Aggregators**: Support for GoCardless, SimpleFin, Pluggy, Akahu, and Enable Banking integrations.
*   **Normalization**: Raw data from various sources is converted into a standard `TransactionEntity` format. The system allows users to "learn" categories based on payee history during the import process [packages/desktop-client/src/components/transactions/TransactionList.tsx:67-77]().

For details, see [Bank Synchronization & Import](#6.3).

## Transaction Reconciliation & Matching

To prevent duplicates during import, the system employs a multi-pass matching algorithm and a reconciliation workflow to ensure the local ledger matches the bank balance.

**Matching Logic Space**

```mermaid
graph TD
    subgraph "Code Entity Space"
        RECON["reconciliation.ts"]
        MATCH["matchTransactions()"]
        UPDATE["updateTransaction()"]
        DIFF["diffItems()"]
    end

    subgraph "Natural Language Space"
        Dups["Prevent Duplicates"]
        Sync["Sync Balances"]
        Recon["Reconcile Statement"]
    end

    Dups --- MATCH
    Sync --- RECON
    Recon --- RECON
    MATCH --- UPDATE
    UPDATE --- DIFF
```

The system calculates running balances and provides a specific "Reconciling" mode to resolve differences between the current budget balance and the actual bank balance [packages/desktop-client/src/components/accounts/Account.tsx:147-169](), [packages/desktop-client/src/components/accounts/Header.tsx:56-56]().

For details, see [Transaction Reconciliation & Matching](#6.4).

## Payee Management

Payees are central to transaction organization. The system manages unique payee records, handles transfer relationships between accounts, and learns category preferences over time.

*   **Transfer Accounts**: Special payees that represent movement between accounts. Linking a transaction to a transfer payee automatically creates the corresponding transaction in the destination account [packages/desktop-client/src/components/transactions/TransactionList.tsx:87-110]().
*   **Rules Integration**: Payees are often the primary trigger for transaction rules, with an indexer optimized for matching `imported_payee` strings [packages/loot-core/src/server/transactions/transaction-rules.ts:62-72]().

For details, see [Payee Management](#6.5).

Sources: [packages/loot-core/src/shared/transactions.ts:8-68](), [packages/loot-core/src/server/rules/action.ts:37-89](), [packages/desktop-client/src/components/transactions/TransactionsTable.tsx:53-69](), [packages/loot-core/src/server/transactions/transaction-rules.ts:123-168]()

---

# Page: Transaction UI & Editing

# Transaction UI & Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/accounts/Account.tsx](packages/desktop-client/src/components/accounts/Account.tsx)
- [packages/desktop-client/src/components/accounts/Header.tsx](packages/desktop-client/src/components/accounts/Header.tsx)
- [packages/desktop-client/src/components/autocomplete/AccountAutocomplete.tsx](packages/desktop-client/src/components/autocomplete/AccountAutocomplete.tsx)
- [packages/desktop-client/src/components/autocomplete/Autocomplete.tsx](packages/desktop-client/src/components/autocomplete/Autocomplete.tsx)
- [packages/desktop-client/src/components/autocomplete/CategoryAutocomplete.tsx](packages/desktop-client/src/components/autocomplete/CategoryAutocomplete.tsx)
- [packages/desktop-client/src/components/autocomplete/ItemHeader.tsx](packages/desktop-client/src/components/autocomplete/ItemHeader.tsx)
- [packages/desktop-client/src/components/autocomplete/PayeeAutocomplete.test.tsx](packages/desktop-client/src/components/autocomplete/PayeeAutocomplete.test.tsx)
- [packages/desktop-client/src/components/autocomplete/PayeeAutocomplete.tsx](packages/desktop-client/src/components/autocomplete/PayeeAutocomplete.tsx)
- [packages/desktop-client/src/components/filters/AppliedFilters.tsx](packages/desktop-client/src/components/filters/AppliedFilters.tsx)
- [packages/desktop-client/src/components/filters/CompactFiltersButton.tsx](packages/desktop-client/src/components/filters/CompactFiltersButton.tsx)
- [packages/desktop-client/src/components/filters/ConditionsOpMenu.tsx](packages/desktop-client/src/components/filters/ConditionsOpMenu.tsx)
- [packages/desktop-client/src/components/filters/FilterExpression.tsx](packages/desktop-client/src/components/filters/FilterExpression.tsx)
- [packages/desktop-client/src/components/filters/FilterMenu.tsx](packages/desktop-client/src/components/filters/FilterMenu.tsx)
- [packages/desktop-client/src/components/filters/FiltersButton.tsx](packages/desktop-client/src/components/filters/FiltersButton.tsx)
- [packages/desktop-client/src/components/filters/FiltersMenu.tsx](packages/desktop-client/src/components/filters/FiltersMenu.tsx)
- [packages/desktop-client/src/components/filters/FiltersStack.tsx](packages/desktop-client/src/components/filters/FiltersStack.tsx)
- [packages/desktop-client/src/components/filters/NameFilter.tsx](packages/desktop-client/src/components/filters/NameFilter.tsx)
- [packages/desktop-client/src/components/filters/OpButton.tsx](packages/desktop-client/src/components/filters/OpButton.tsx)
- [packages/desktop-client/src/components/filters/SavedFilterMenuButton.tsx](packages/desktop-client/src/components/filters/SavedFilterMenuButton.tsx)
- [packages/desktop-client/src/components/filters/subfieldFromFilter.ts](packages/desktop-client/src/components/filters/subfieldFromFilter.ts)
- [packages/desktop-client/src/components/filters/updateFilterReducer.ts](packages/desktop-client/src/components/filters/updateFilterReducer.ts)
- [packages/desktop-client/src/components/transactions/TransactionList.tsx](packages/desktop-client/src/components/transactions/TransactionList.tsx)
- [packages/desktop-client/src/components/transactions/TransactionsTable.test.tsx](packages/desktop-client/src/components/transactions/TransactionsTable.test.tsx)
- [packages/desktop-client/src/components/transactions/TransactionsTable.tsx](packages/desktop-client/src/components/transactions/TransactionsTable.tsx)
- [packages/desktop-client/src/hooks/useDisplayPayee.tsx](packages/desktop-client/src/hooks/useDisplayPayee.tsx)
- [packages/desktop-client/src/hooks/useNearbyPayees.ts](packages/desktop-client/src/hooks/useNearbyPayees.ts)
- [packages/desktop-client/src/payees/location-adapters.ts](packages/desktop-client/src/payees/location-adapters.ts)
- [packages/desktop-client/src/payees/location-integration.test.ts](packages/desktop-client/src/payees/location-integration.test.ts)
- [packages/desktop-client/src/payees/location-service.ts](packages/desktop-client/src/payees/location-service.ts)
- [packages/loot-core/src/mocks/budget.ts](packages/loot-core/src/mocks/budget.ts)
- [packages/loot-core/src/mocks/index.ts](packages/loot-core/src/mocks/index.ts)
- [packages/loot-core/src/shared/transactions.test.ts](packages/loot-core/src/shared/transactions.test.ts)
- [packages/loot-core/src/shared/transactions.ts](packages/loot-core/src/shared/transactions.ts)
- [upcoming-release-notes/fix-schedule-preview-split-payee.md](upcoming-release-notes/fix-schedule-preview-split-payee.md)
- [upcoming-release-notes/show-group-column.md](upcoming-release-notes/show-group-column.md)

</details>



This document describes the transaction table user interface and inline editing system. It covers the table structure, cell editing behavior, keyboard navigation, split transaction UI, status indicators, and new transaction entry. For transaction rules and automation, see [Transaction Rules & Automation](#6.2). For bank synchronization and import, see [Bank Synchronization & Import](#6.3).

## Component Architecture

The transaction UI is built around a virtualized table component with inline editing capabilities. The main component is `TransactionTable`, which renders individual `Transaction` rows with specialized cell components for each field.

```mermaid
graph TB
    TT["TransactionTable<br/>(TransactionsTable.tsx)"]
    TH["TransactionHeader<br/>(TransactionsTable.tsx)"]
    TR["Transaction<br/>(TransactionsTable.tsx)"]
    
    PC["PayeeCell<br/>(TransactionsTable.tsx)"]
    SC["StatusCell<br/>(TransactionsTable.tsx)"]
    CC["CategoryCell<br/>(TransactionsTable.tsx)"]
    NC["NotesCell<br/>(TransactionsTable.tsx)"]
    AC["AmountCells<br/>(TransactionsTable.tsx)"]
    
    PAC["PayeeAutocomplete<br/>(PayeeAutocomplete.tsx)"]
    CAC["CategoryAutocomplete<br/>(CategoryAutocomplete.tsx)"]
    AAC["AccountAutocomplete<br/>(AccountAutocomplete.tsx)"]
    DS["DateSelect<br/>(DateSelect.tsx)"]
    
    TT --> TH
    TT --> TR
    TR --> PC
    TR --> SC
    TR --> CC
    TR --> NC
    TR --> AC
    
    PC --> PAC
    CC --> CAC
    TR --> AAC
    TR --> DS
```
**Sources:** [packages/desktop-client/src/components/transactions/TransactionsTable.tsx:887-1694](), [packages/desktop-client/src/components/autocomplete/PayeeAutocomplete.tsx:329-530](), [packages/desktop-client/src/components/autocomplete/CategoryAutocomplete.tsx:225-337](), [packages/desktop-client/src/components/autocomplete/AccountAutocomplete.tsx:165-219]()

## Transaction Table Structure

The `TransactionTable` component displays transactions in a virtualized table with configurable columns. The table header provides sorting functionality via `onSort` callbacks. Clicking a column header toggles between ascending/descending order.

| Column | Width | Description | Editable |
|--------|-------|-------------|----------|
| Select | 20px | Selection checkbox | No |
| Date | 110px | Transaction date | Yes |
| Account | flex | Account name (optional) | Yes |
| Payee | flex | Payee name | Yes |
| Notes | flex | Transaction notes | Yes |
| Category | flex | Category name (optional) | Yes |
| Payment | 100px | Debit amount | Yes |
| Deposit | 100px | Credit amount | Yes |
| Balance | 103px | Running balance (optional) | No |
| Cleared | 38px | Cleared/reconciled status | Yes |

```mermaid
graph LR
    Header["TransactionHeader<br/>(TransactionsTable.tsx)"]
    DateCol["Date Column"]
    PayeeCol["Payee Column"]
    CategoryCol["Category Column"]
    AmountCols["Amount Columns"]
    ClearedCol["Cleared Column"]
    
    Header --> DateCol
    Header --> PayeeCol
    Header --> CategoryCol
    Header --> AmountCols
    Header --> ClearedCol
    
    DateCol --> Sort["Sort Handler<br/>selectAscDesc"]
    PayeeCol --> Sort
    CategoryCol --> Sort
    AmountCols --> Sort
    ClearedCol --> Sort
```
**Sources:** [packages/desktop-client/src/components/transactions/TransactionsTable.tsx:157-336](), [packages/desktop-client/src/components/transactions/table/utils.ts:143-145](), [packages/desktop-client/src/components/transactions/table/columns.ts:1-100]()

## Inline Editing System

Each cell in the transaction table supports inline editing through a consistent interface. Cells transition between "unexposed" (display) and "exposed" (editing) states.

### Cell Types
The table uses specialized cell components defined in the table library:
- `CustomCell`: Generic cell with custom rendering for both states [packages/desktop-client/src/components/table.tsx:94]().
- `InputCell`: Standard text input cell [packages/desktop-client/src/components/table.tsx:97]().
- `SelectCell`: Selection checkbox cell [packages/desktop-client/src/components/table.tsx:99]().
- `DeleteCell`: Delete button cell [packages/desktop-client/src/components/table.tsx:95]().

### Editing Workflow
When a cell is edited, the flow is:
1. **Expose**: Cell switches to input mode via `onEdit(id, fieldName)` [packages/desktop-client/src/components/transactions/TransactionsTable.tsx:960-1075]().
2. **Update**: Local state updates via `onUpdate(name, value)` [packages/desktop-client/src/components/transactions/TransactionsTable.tsx:960-1018]().
3. **Serialize**: Transaction is serialized for display via `serializeTransaction()` [packages/desktop-client/src/components/transactions/table/utils.ts:154]().
4. **Save**: Deserialized transaction saved via `onSave()` [packages/desktop-client/src/components/transactions/TransactionsTable.tsx:1062-1074]().

### Reconciliation Protection
Reconciled transactions display a confirmation modal before allowing edits to critical fields (date, amount, payee, account). This is handled in `onUpdateAfterConfirm` [packages/desktop-client/src/components/transactions/TransactionsTable.tsx:968-1018]().

**Sources:** [packages/desktop-client/src/components/transactions/TransactionsTable.tsx:960-1075](), [packages/desktop-client/src/components/table.tsx:89-100](), [packages/desktop-client/src/components/transactions/table/utils.ts:150-155]()

## Keyboard Navigation

The transaction table uses the `useTableNavigator` hook to provide keyboard navigation across cells [packages/desktop-client/src/components/table.tsx:102]().

| Key Combination | Action |
|----------------|--------|
| **Enter** | Move down one row (same column) |
| **Shift+Enter** | Move up one row (same column) |
| **Tab** | Move right one column |
| **Shift+Tab** | Move left one column |
| **Escape** | Revert changes and close input |
| **Ctrl+A / Cmd+A** | Select all transactions [packages/desktop-client/src/components/transactions/TransactionsTable.tsx:187-195]() |

**Sources:** [packages/desktop-client/src/components/table.tsx:102](), [packages/desktop-client/src/components/transactions/TransactionsTable.tsx:187-195]()

## Autocomplete System

Editing payee, category, and account fields triggers autocomplete dropdowns.

### Category Autocomplete
The `CategoryAutocomplete` component displays categories grouped by category groups. It includes a button to split the transaction [packages/desktop-client/src/components/autocomplete/CategoryAutocomplete.tsx:206-217]().

### Payee Autocomplete
The `PayeeAutocomplete` component displays payees in three sections: Suggested (favorites/common), All Payees, and Transfer accounts [packages/desktop-client/src/components/autocomplete/PayeeAutocomplete.tsx:57-97](). It also integrates with location services to suggest nearby payees [packages/desktop-client/src/components/autocomplete/PayeeAutocomplete.tsx:189-214]().

### Account Autocomplete
The `AccountAutocomplete` component groups accounts by On Budget, Off Budget, and Closed [packages/desktop-client/src/components/autocomplete/AccountAutocomplete.tsx:164-192]().

**Sources:** [packages/desktop-client/src/components/autocomplete/CategoryAutocomplete.tsx:206-217](), [packages/desktop-client/src/components/autocomplete/PayeeAutocomplete.tsx:57-214](), [packages/desktop-client/src/components/autocomplete/AccountAutocomplete.tsx:164-192]()

## Split Transaction UI

Split transactions display a parent transaction with multiple child transactions. The parent shows a split icon (`SvgSplit`) and aggregate information.

### Split Operations
- **Split**: Convert a normal transaction to a split using `splitTransaction` [packages/loot-core/src/shared/transactions.ts:250]().
- **Add Split**: Add another child to an existing split using `addSplitTransaction` [packages/loot-core/src/shared/transactions.ts:314]().
- **Recalculate**: Ensures child amounts sum to the parent amount via `recalculateSplit` [packages/loot-core/src/shared/transactions.ts:97]().
- **Ungroup**: Flatten a split transaction for processing via `ungroupTransactions` [packages/loot-core/src/shared/transactions.ts:143]().

### Split Error Handling
When split amounts don't balance, the parent transaction is marked with a `SplitTransactionError` [packages/loot-core/src/shared/transactions.ts:21](). A popover in the UI allows the user to distribute the difference or add a new split to fix the imbalance [packages/desktop-client/src/components/transactions/TransactionsTable.tsx:1131-1141]().

**Sources:** [packages/loot-core/src/shared/transactions.ts:1-350](), [packages/desktop-client/src/components/transactions/TransactionsTable.tsx:584-592]()

## Status and Cleared UI

The `StatusCell` component displays transaction cleared/reconciled status with visual indicators.

| Status | Icon | Color | Description |
|--------|------|-------|-------------|
| `cleared` | Checkmark | `theme.noticeText` | User marked as cleared |
| `reconciled` | Lock | `theme.noticeText` | Locked after reconciliation |
| `due` | Calendar | `theme.warningText` | Scheduled transaction due |
| `missed` | Alert | `theme.errorText` | Scheduled transaction missed |

**Sources:** [packages/desktop-client/src/components/transactions/TransactionsTable.tsx:349-425](), [packages/desktop-client/src/components/schedules/StatusBadge.tsx:85]()

## New Transaction Entry

New transactions are added through temporary transaction rows. The system uses `makeTemporaryTransactions()` to create placeholder transactions with the id prefix `'temp'` [packages/loot-core/src/shared/transactions.ts:8]().

- **Realization**: Temporary transactions are converted to permanent ones via `realizeTempTransactions()` [packages/desktop-client/src/components/transactions/TransactionList.tsx:18]().
- **Initialization**: `makeEmptySplitSubtransactions()` creates the initial two children for a new split [packages/loot-core/src/shared/transactions.ts:61]().

**Sources:** [packages/loot-core/src/shared/transactions.ts:8-68](), [packages/desktop-client/src/components/transactions/TransactionList.tsx:18]()

## Payee Icons and Indicators

The `PayeeIcons` component displays indicators for scheduled and transfer transactions:
- **Schedules**: Shows `SvgArrowsSynchronize` for recurring or `SvgCalendar3` for one-time schedules [packages/desktop-client/src/components/transactions/TransactionsTable.tsx:758-829]().
- **Transfers**: Shows `SvgLeftArrow2` or `SvgRightArrow2` based on the direction of funds [packages/desktop-client/src/components/transactions/TransactionsTable.tsx:784-802]().

**Sources:** [packages/desktop-client/src/components/transactions/TransactionsTable.tsx:758-829]()

## Batch Operations & Context Menu

The `SelectedTransactionsButton` and `TransactionMenu` components provide operations for multiple transactions.

### Available Operations
- **Duplicate**: Clones transactions [packages/desktop-client/src/components/accounts/Header.tsx:166]().
- **Delete**: Removes transactions [packages/desktop-client/src/components/accounts/Header.tsx:165]().
- **Merge**: Combines two transactions if they are valid for merge [packages/desktop-client/src/components/accounts/Header.tsx:182]().
- **Set Transfer**: Links two transactions as a transfer [packages/desktop-client/src/components/accounts/Header.tsx:178]().
- **Schedule Actions**: Skip, Post, or Complete scheduled transactions [packages/desktop-client/src/components/accounts/Header.tsx:177]().

**Sources:** [packages/desktop-client/src/components/accounts/Header.tsx:130-183](), [packages/desktop-client/src/components/transactions/TransactionsTable.tsx:1290-1316]()

---

# Page: Transaction Rules & Automation

# Transaction Rules & Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/ManageRules.tsx](packages/desktop-client/src/components/ManageRules.tsx)
- [packages/desktop-client/src/components/formula/FormulaEditor.tsx](packages/desktop-client/src/components/formula/FormulaEditor.tsx)
- [packages/desktop-client/src/components/formula/QueryManager.tsx](packages/desktop-client/src/components/formula/QueryManager.tsx)
- [packages/desktop-client/src/components/formula/codeMirror-excelLanguage.test.ts](packages/desktop-client/src/components/formula/codeMirror-excelLanguage.test.ts)
- [packages/desktop-client/src/components/formula/codeMirror-excelLanguage.tsx](packages/desktop-client/src/components/formula/codeMirror-excelLanguage.tsx)
- [packages/desktop-client/src/components/formula/formulaBadgeRanges.test.ts](packages/desktop-client/src/components/formula/formulaBadgeRanges.test.ts)
- [packages/desktop-client/src/components/formula/formulaBadgeRanges.ts](packages/desktop-client/src/components/formula/formulaBadgeRanges.ts)
- [packages/desktop-client/src/components/formula/formulaCatalog.test.ts](packages/desktop-client/src/components/formula/formulaCatalog.test.ts)
- [packages/desktop-client/src/components/formula/formulaCatalog.ts](packages/desktop-client/src/components/formula/formulaCatalog.ts)
- [packages/desktop-client/src/components/payees/ManagePayeesWithData.tsx](packages/desktop-client/src/components/payees/ManagePayeesWithData.tsx)
- [packages/desktop-client/src/components/reports/reports/Formula.tsx](packages/desktop-client/src/components/reports/reports/Formula.tsx)
- [packages/desktop-client/src/components/rules/ActionExpression.tsx](packages/desktop-client/src/components/rules/ActionExpression.tsx)
- [packages/desktop-client/src/components/rules/ConditionExpression.tsx](packages/desktop-client/src/components/rules/ConditionExpression.tsx)
- [packages/desktop-client/src/components/rules/RuleEditor.tsx](packages/desktop-client/src/components/rules/RuleEditor.tsx)
- [packages/desktop-client/src/components/rules/RuleRow.tsx](packages/desktop-client/src/components/rules/RuleRow.tsx)
- [packages/desktop-client/src/components/rules/ScheduleValue.tsx](packages/desktop-client/src/components/rules/ScheduleValue.tsx)
- [packages/desktop-client/src/components/rules/Value.tsx](packages/desktop-client/src/components/rules/Value.tsx)
- [packages/desktop-client/src/components/schedules/schedule-edit-utils.ts](packages/desktop-client/src/components/schedules/schedule-edit-utils.ts)
- [packages/desktop-client/src/hooks/useFormulaExecution.test.ts](packages/desktop-client/src/hooks/useFormulaExecution.test.ts)
- [packages/desktop-client/src/hooks/useFormulaExecution.ts](packages/desktop-client/src/hooks/useFormulaExecution.ts)
- [packages/loot-core/src/server/payees/app.test.ts](packages/loot-core/src/server/payees/app.test.ts)
- [packages/loot-core/src/server/payees/app.ts](packages/loot-core/src/server/payees/app.ts)
- [packages/loot-core/src/server/rules/action.ts](packages/loot-core/src/server/rules/action.ts)
- [packages/loot-core/src/server/rules/app.ts](packages/loot-core/src/server/rules/app.ts)
- [packages/loot-core/src/server/rules/customFunctions.test.ts](packages/loot-core/src/server/rules/customFunctions.test.ts)
- [packages/loot-core/src/server/rules/formula-action.test.ts](packages/loot-core/src/server/rules/formula-action.test.ts)
- [packages/loot-core/src/server/rules/index.test.ts](packages/loot-core/src/server/rules/index.test.ts)
- [packages/loot-core/src/server/rules/rule.ts](packages/loot-core/src/server/rules/rule.ts)
- [packages/loot-core/src/server/transactions/transaction-rules.test.ts](packages/loot-core/src/server/transactions/transaction-rules.test.ts)
- [packages/loot-core/src/server/transactions/transaction-rules.ts](packages/loot-core/src/server/transactions/transaction-rules.ts)
- [packages/loot-core/src/shared/formulas/customFunctions.ts](packages/loot-core/src/shared/formulas/customFunctions.ts)
- [packages/loot-core/src/shared/rules.test.ts](packages/loot-core/src/shared/rules.test.ts)
- [packages/loot-core/src/shared/rules.ts](packages/loot-core/src/shared/rules.ts)
- [packages/loot-core/src/types/models/rule.ts](packages/loot-core/src/types/models/rule.ts)

</details>



This document describes the transaction rule engine and automation system. Rules allow users to automatically categorize, modify, and manage transactions based on defined conditions. Rules consist of conditions (criteria for matching transactions) and actions (modifications to apply, including advanced formula-based logic).

---

## Rule Data Model

Rules in Actual consist of three primary components: conditions, actions, and metadata. Each rule is stored in the `rules` table and follows a specific structure defined by the `RuleEntity`.

### Rule Structure Diagram
This diagram bridges the conceptual "Rule" to the specific code entities used in `loot-core`.

```mermaid
graph TB
    subgraph "Code Entity: RuleEntity"
        RuleID["id: string"]
        Stage["stage: 'pre' | 'post' | null"]
        ConditionsOp["conditionsOp: 'and' | 'or'"]
        Conditions["conditions: RuleConditionEntity[]"]
        Actions["actions: RuleActionEntity[]"]
    end
    
    subgraph "Code Entity: RuleConditionEntity"
        CondField["field: keyof FieldValueTypes"]
        CondOp["op: RuleConditionOp"]
        CondValue["value: any"]
        CondOptions["options?: object"]
    end
    
    subgraph "Code Entity: RuleActionEntity"
        ActionOp["op: 'set' | 'set-split-amount' | 'link-schedule' | ..."]
        ActionField["field?: string"]
        ActionValue["value: any"]
        ActionOptions["options?: object"]
    end
    
    RuleEntity --> Conditions
    RuleEntity --> Actions
    Conditions --> RuleConditionEntity
    Actions --> RuleActionEntity
```
**Sources:** [packages/loot-core/src/server/transactions/transaction-rules.ts:123-168](), [packages/loot-core/src/server/rules/app.ts:17-64](), [packages/loot-core/src/types/models/rule.ts:3-13]()

---

## Field Types and Operators

The rule system defines valid field types and their allowed operators through `FIELD_INFO` and `TYPE_INFO` constants. This type system ensures rules are validated before execution.

### Field Information Table

| Field | Type | Disallowed Ops | Internal Ops | Description |
|-------|------|----------------|--------------|-------------|
| `imported_payee` | `string` | `hasTags`, `hasAnyTag` | - | Original payee from import |
| `payee` | `id` | `onBudget`, `offBudget` | - | Payee reference |
| `payee_name` | `string` | - | - | Payee name as text |
| `date` | `date` | - | - | Transaction date |
| `notes` | `string` | `oneOf`, `notOneOf` | - | Transaction notes |
| `amount` | `number` | - | - | Transaction amount |
| `category` | `id` | `onBudget`, `offBudget` | `and` | Category reference |
| `account` | `id` | - | - | Account reference |
| `cleared` | `boolean` | - | - | Cleared status |
| `reconciled` | `boolean` | - | - | Reconciled status |
| `saved` | `saved` | - | - | Saved filter reference |
| `transfer` | `boolean` | - | - | Transfer indicator |
| `parent` | `boolean` | - | - | Split parent indicator |

**Sources:** [packages/loot-core/src/shared/rules.ts:62-88]()

### Type-Operator Mapping

```mermaid
graph LR
    subgraph "Type: date"
        DateOps["is, isapprox, gt, gte, lt, lte"]
    end
    
    subgraph "Type: id"
        IDOps["is, contains, matches, oneOf, isNot, doesNotContain, notOneOf, onBudget, offBudget"]
    end
    
    subgraph "Type: string"
        StringOps["is, contains, matches, oneOf, isNot, doesNotContain, notOneOf, hasTags, hasAnyTag"]
    end
    
    subgraph "Type: number"
        NumberOps["is, isapprox, isbetween, gt, gte, lt, lte"]
    end
    
    subgraph "Type: boolean"
        BoolOps["is"]
    end
```
**Sources:** [packages/loot-core/src/shared/rules.ts:6-51]()

---

## Formula Action System

Actual includes a powerful formula system based on `HyperFormula`. This allows actions to dynamically calculate values rather than using static inputs. The system supports complex budget queries and arithmetic via custom plugins.

### Formula Execution Flow
This diagram shows how the `Action` class in `loot-core` handles formula-based modifications and how the frontend `useFormulaExecution` hook prepares the context.

```mermaid
graph TD
    subgraph "Action.exec(object)"
        Start["Action Triggered"]
        CheckFormula{"Has Formula?"}
        ExecFormula["executeFormulaSync()"]
        HF["HyperFormula Instance"]
        Result["Result Value"]
        Cast["Cast to Field Type"]
        Apply["Update Transaction Object"]
    end

    subgraph "Frontend: useFormulaExecution"
        Hook["useFormulaExecution hook"]
        Prefetch["prefetchFormulaQueries()"]
        Context["FormulaQueryContext"]
        Eval["evaluateFormulaWithContext()"]
    end

    Start --> CheckFormula
    CheckFormula -- Yes --> ExecFormula
    ExecFormula --> HF
    HF --> Result
    Result --> Cast
    Cast --> Apply
    CheckFormula -- No --> Static["Apply Static Value"]
    
    Hook --> Prefetch
    Prefetch --> Context
    Context --> Eval
```
**Sources:** [packages/loot-core/src/server/rules/action.ts:94-149](), [packages/desktop-client/src/hooks/useFormulaExecution.ts:77-126](), [packages/desktop-client/src/hooks/useFormulaExecution.ts:149-204]()

### Supported Formula Operations
- **Field Casting:** Results are automatically cast to the target field's type (`number`, `date`, `boolean`, `string`) [packages/loot-core/src/server/rules/action.ts:105-144]().
- **Handlebars Integration:** Rules can use Handlebars templates for string fields, including a `{{today}}` helper [packages/loot-core/src/server/rules/action.ts:150-184]().
- **Custom Functions:** Actual registers a `CustomFunctionsPlugin` to HyperFormula, providing budget-specific calculation logic [packages/loot-core/src/server/rules/action.ts:19-25]().
- **Query Manager:** Users can define named queries in the UI to reference filtered transaction data within formulas via `QUERY("name")` or `QUERY_COUNT("name")` [packages/desktop-client/src/components/formula/QueryManager.tsx:67-117]().

---

## Rule Execution & Priority

Rules are loaded into memory and indexed for performance. When a transaction is processed, rules are ranked and applied based on their stage.

### Rule Indexing and Ranking
- **Indexing:** The system uses `RuleIndexer` for fields like `imported_payee` (using `firstchar` method) and `payee` to quickly find candidate rules [packages/loot-core/src/server/transactions/transaction-rules.ts:65-72]().
- **Ranking:** Rules are ranked using `rankRules` to determine the order of application, ensuring specific rules take precedence over general ones [packages/loot-core/src/server/rules/app.ts:184]().
- **Stages:** Rules can be set to `pre` (before reconciliation), `post` (after reconciliation), or `null` [packages/loot-core/src/server/transactions/transaction-rules.ts:127-135]().

### Rule Application Pipeline

```mermaid
sequenceDiagram
    participant S as Server
    participant DB as SQLite (rules table)
    participant I as Indexers (firstcharIndexer)
    participant T as Transaction

    S->>DB: loadRules()
    DB-->>S: Rule rows
    loop Each Rule
        S->>I: index(rule)
    end
    
    Note over S, T: Transaction Processed
    S->>S: runRules(transaction)
    S->>S: rankRules(allRules)
    loop Ranked Rules
        S->>T: Condition.exec(transaction)
        alt Match
            S->>T: Action.exec(transaction)
        end
    end
```
**Sources:** [packages/loot-core/src/server/transactions/transaction-rules.ts:190-217](), [packages/loot-core/src/server/rules/app.ts:187-193]()

---

## UI Components & Editor

The frontend provides a sophisticated `RuleEditor` and `ManageRules` interface for users to build these complex logic chains.

### Key UI Components
- **`RuleEditor`**: The main modal for creating/editing rules. It handles state for conditions and actions [packages/desktop-client/src/components/rules/RuleEditor.tsx:106-210]().
- **`RuleRow`**: Displays an individual rule in the management list, showing `ConditionExpression` and `ActionExpression` components [packages/desktop-client/src/components/rules/RuleRow.tsx:75-202]().
- **`FormulaActionEditor`**: A specialized editor for writing HyperFormula expressions with syntax highlighting provided by CodeMirror [packages/desktop-client/src/components/formula/codeMirror-excelLanguage.tsx:174-247]().
- **`QueryManager`**: Interface for defining and managing saved queries that can be used inside formula actions [packages/desktop-client/src/components/formula/QueryManager.tsx:67-205]().

### Validation Logic
Before saving, the client calls the `rule-validate` handler. The backend runs `validateRule`, which attempts to instantiate `Condition` and `Action` classes. If the constructors throw a `RuleError` (e.g., `invalid-template`, `no-null`), the errors are returned to the UI to be displayed by the `FieldError` component [packages/loot-core/src/server/rules/app.ts:17-64](), [packages/desktop-client/src/components/rules/RuleEditor.tsx:240-252]().

**Sources:** [packages/desktop-client/src/components/ManageRules.tsx:117-233](), [packages/loot-core/src/shared/rules.ts:130-151](), [packages/loot-core/src/server/rules/action.ts:59-69]()

---

# Page: Bank Synchronization & Import

# Bank Synchronization & Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/e2e/bank-sync.test.ts-snapshots/Bank-Sync-checks-the-page-visuals-2-chromium-linux.png](packages/desktop-client/e2e/bank-sync.test.ts-snapshots/Bank-Sync-checks-the-page-visuals-2-chromium-linux.png)
- [packages/desktop-client/e2e/budget.mobile.test.ts-snapshots/Mobile-Budget-Tracking-copies-last-month-s-budget-2-chromium-linux.png](packages/desktop-client/e2e/budget.mobile.test.ts-snapshots/Mobile-Budget-Tracking-copies-last-month-s-budget-2-chromium-linux.png)
- [packages/desktop-client/src/components/banksync/AccountRow.tsx](packages/desktop-client/src/components/banksync/AccountRow.tsx)
- [packages/desktop-client/src/components/banksync/AccountsList.tsx](packages/desktop-client/src/components/banksync/AccountsList.tsx)
- [packages/desktop-client/src/components/banksync/BuiltInProviders.tsx](packages/desktop-client/src/components/banksync/BuiltInProviders.tsx)
- [packages/desktop-client/src/components/banksync/EditSyncAccount.tsx](packages/desktop-client/src/components/banksync/EditSyncAccount.tsx)
- [packages/desktop-client/src/components/banksync/FieldMapping.tsx](packages/desktop-client/src/components/banksync/FieldMapping.tsx)
- [packages/desktop-client/src/components/banksync/index.tsx](packages/desktop-client/src/components/banksync/index.tsx)
- [packages/desktop-client/src/components/banksync/useBuiltInBankSyncProviders.test.ts](packages/desktop-client/src/components/banksync/useBuiltInBankSyncProviders.test.ts)
- [packages/desktop-client/src/components/banksync/useBuiltInBankSyncProviders.ts](packages/desktop-client/src/components/banksync/useBuiltInBankSyncProviders.ts)
- [packages/desktop-client/src/components/mobile/banksync/MobileBankSyncPage.tsx](packages/desktop-client/src/components/mobile/banksync/MobileBankSyncPage.tsx)
- [packages/desktop-client/src/components/modals/ConfirmUnlinkAccountModal.tsx](packages/desktop-client/src/components/modals/ConfirmUnlinkAccountModal.tsx)
- [packages/desktop-client/src/components/modals/CreateAccountModal.tsx](packages/desktop-client/src/components/modals/CreateAccountModal.tsx)
- [packages/desktop-client/src/components/modals/GoCardlessExternalMsgModal.test.tsx](packages/desktop-client/src/components/modals/GoCardlessExternalMsgModal.test.tsx)
- [packages/desktop-client/src/components/modals/GoCardlessExternalMsgModal.tsx](packages/desktop-client/src/components/modals/GoCardlessExternalMsgModal.tsx)
- [packages/desktop-client/src/components/modals/GoCardlessInitialiseModal.tsx](packages/desktop-client/src/components/modals/GoCardlessInitialiseModal.tsx)
- [packages/desktop-client/src/components/modals/PluggyAiInitialiseModal.tsx](packages/desktop-client/src/components/modals/PluggyAiInitialiseModal.tsx)
- [packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.test.ts](packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.test.ts)
- [packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.tsx](packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.tsx)
- [packages/desktop-client/src/components/modals/SimpleFinInitialiseModal.tsx](packages/desktop-client/src/components/modals/SimpleFinInitialiseModal.tsx)
- [packages/desktop-client/src/components/util/localeToCountry.ts](packages/desktop-client/src/components/util/localeToCountry.ts)
- [packages/desktop-client/src/gocardless.ts](packages/desktop-client/src/gocardless.ts)
- [packages/desktop-client/src/hooks/useCurrentAccess.ts](packages/desktop-client/src/hooks/useCurrentAccess.ts)
- [packages/desktop-client/src/hooks/usePluggyAiStatus.ts](packages/desktop-client/src/hooks/usePluggyAiStatus.ts)
- [packages/loot-core/src/platform/server/fetch/index.test.ts](packages/loot-core/src/platform/server/fetch/index.test.ts)
- [packages/loot-core/src/server/accounts/link.ts](packages/loot-core/src/server/accounts/link.ts)
- [packages/loot-core/src/server/accounts/sync.test.ts](packages/loot-core/src/server/accounts/sync.test.ts)
- [packages/loot-core/src/server/accounts/sync.ts](packages/loot-core/src/server/accounts/sync.ts)
- [packages/loot-core/src/server/main.ts](packages/loot-core/src/server/main.ts)
- [packages/loot-core/src/server/server-config.ts](packages/loot-core/src/server/server-config.ts)
- [packages/sync-server/src/app-gocardless/app-gocardless.test.ts](packages/sync-server/src/app-gocardless/app-gocardless.test.ts)
- [packages/sync-server/src/app-gocardless/app-gocardless.ts](packages/sync-server/src/app-gocardless/app-gocardless.ts)
- [packages/sync-server/src/app-gocardless/errors.ts](packages/sync-server/src/app-gocardless/errors.ts)
- [packages/sync-server/src/app-gocardless/gocardless-node.types.ts](packages/sync-server/src/app-gocardless/gocardless-node.types.ts)
- [packages/sync-server/src/app-gocardless/gocardless.types.ts](packages/sync-server/src/app-gocardless/gocardless.types.ts)
- [packages/sync-server/src/app-gocardless/services/gocardless-api.ts](packages/sync-server/src/app-gocardless/services/gocardless-api.ts)
- [packages/sync-server/src/app-gocardless/services/gocardless-service.ts](packages/sync-server/src/app-gocardless/services/gocardless-service.ts)
- [packages/sync-server/src/app-gocardless/services/tests/gocardless-service.spec.ts](packages/sync-server/src/app-gocardless/services/tests/gocardless-service.spec.ts)
- [packages/sync-server/src/app-pluggyai/app-pluggyai.js](packages/sync-server/src/app-pluggyai/app-pluggyai.js)
- [packages/sync-server/src/app-pluggyai/pluggyai-service.js](packages/sync-server/src/app-pluggyai/pluggyai-service.js)
- [packages/sync-server/src/app-secrets.js](packages/sync-server/src/app-secrets.js)
- [packages/sync-server/src/app-simplefin/app-simplefin.js](packages/sync-server/src/app-simplefin/app-simplefin.js)
- [packages/sync-server/src/app-simplefin/app-simplefin.test.js](packages/sync-server/src/app-simplefin/app-simplefin.test.js)
- [packages/sync-server/src/secrets.test.js](packages/sync-server/src/secrets.test.js)
- [packages/sync-server/src/services/secrets-service.js](packages/sync-server/src/services/secrets-service.js)
- [upcoming-release-notes/fix-simplefin-claim-error-reporting.md](upcoming-release-notes/fix-simplefin-claim-error-reporting.md)

</details>



## Purpose and Scope

This document covers the bank synchronization and transaction import system in Actual Budget. It describes how transactions are downloaded from banking institutions through various integration providers (GoCardless, SimpleFin, Pluggy.ai, Akahu, and Enable Banking), normalized into Actual's data format, reconciled with existing transactions, and how payees are automatically created and matched.

For information about transaction rules and automation applied during import, see [Transaction Rules & Automation (6.2)](). For the reconciliation workflow in the UI, see [Transaction Reconciliation & Matching (6.4)]().

## System Architecture

The bank synchronization system operates as a multi-stage pipeline that downloads transactions from external banking APIs, normalizes the data, matches against existing transactions, and updates the local database.

```mermaid
graph TB
    subgraph "External Services"
        GC["GoCardless API<br/>/gocardless/transactions"]
        SF["SimpleFin API<br/>/simplefin/transactions"]
        PG["Pluggy.ai API<br/>/pluggyai/transactions"]
        AK["Akahu API<br/>/akahu/transactions"]
        EB["Enable Banking API<br/>/enablebanking/transactions"]
    end
    
    subgraph "Sync Server"
        SS["sync-server<br/>Express Routes"]
        SEC["Secrets Service<br/>(Global/Per-Budget)"]
    end
    
    subgraph "loot-core Sync Layer"
        DL["Download Functions<br/>downloadGoCardlessTransactions()<br/>downloadSimpleFinTransactions()<br/>downloadPluggyAiTransactions()"]
        NORM["Normalization<br/>normalizeBankSyncTransactions()"]
        REC["Reconciliation<br/>reconcileTransactions()<br/>matchTransactions()"]
    end
    
    subgraph "Data Processing"
        PAYEE["Payee Resolution<br/>resolvePayee()<br/>createNewPayees()"]
        RULES["Rule Engine<br/>runRules()"]
        DB["SQLite Database<br/>(v_transactions_internal)"]
    end
    
    GC --> SS
    SF --> SS
    PG --> SS
    AK --> SS
    EB --> SS
    SS --> DL
    SEC -.-> SS
    
    DL --> NORM
    NORM --> PAYEE
    PAYEE --> RULES
    RULES --> REC
    REC --> DB
```

**Sources:** [packages/loot-core/src/server/accounts/sync.ts:1-1109](), [packages/loot-core/src/server/server-config.ts:1-60](), [packages/sync-server/src/app-secrets.js:1-176]()

## Bank Integration Providers

Actual Budget supports five banking integration providers. The server configuration defines URL patterns for each provider based on the `BASE_SERVER` URL.

### Provider Configuration

```mermaid
graph LR
    subgraph "Server Config [server-config.ts]"
        BASE["BASE_SERVER"]
        GC_EP["GOCARDLESS_SERVER"]
        SF_EP["SIMPLEFIN_SERVER"]
        PG_EP["PLUGGYAI_SERVER"]
        AK_EP["AKAHU_SERVER"]
        EB_EP["ENABLEBANKING_SERVER"]
    end
    
    subgraph "Download Functions [sync.ts]"
        GC_DL["downloadGoCardlessTransactions"]
        SF_DL["downloadSimpleFinTransactions"]
        PG_DL["downloadPluggyAiTransactions"]
        AK_DL["downloadAkahuTransactions"]
        EB_DL["downloadEnableBankingTransactions"]
    end
    
    GC_EP --> GC_DL
    SF_EP --> SF_DL
    PG_EP --> PG_DL
    AK_EP --> AK_DL
    EB_EP --> EB_DL
```

**Sources:** [packages/loot-core/src/server/server-config.ts:4-59](), [packages/loot-core/src/server/accounts/sync.ts:106-335]()

### Supported Providers

| Provider | Target Region | Implementation Function |
| :--- | :--- | :--- |
| **GoCardless** | Europe | `downloadGoCardlessTransactions` [packages/loot-core/src/server/accounts/sync.ts:130-187]() |
| **SimpleFin** | North America | `downloadSimpleFinTransactions` [packages/loot-core/src/server/accounts/sync.ts:189-258]() |
| **Pluggy.ai** | Brazil | `downloadPluggyAiTransactions` [packages/loot-core/src/server/accounts/sync.ts:260-297]() |
| **Akahu** | New Zealand | `downloadAkahuTransactions` [packages/loot-core/src/server/accounts/sync.ts:299-316]() |
| **Enable Banking** | Europe | `downloadEnableBankingTransactions` [packages/loot-core/src/server/accounts/sync.ts:318-335]() |

## Transaction Download Process

The download process retrieves transactions from banking APIs and returns them in a standardized format.

### Sync Date Calculation
The system calculates the earliest date to fetch transactions. For GoCardless, it defaults to a 90-day lookback window or the date of the oldest transaction in the account, whichever is later.

**Sources:** [packages/loot-core/src/server/accounts/sync.ts:90-104]()

### Secrets Management
Bank sync providers require API keys or tokens. The `sync-server` manages these via the `secretsService`. Secrets can be **Global** (admin-managed) or **Per-Budget-File** (managed by budget owners) [packages/sync-server/src/app-secrets.js:19-34]().

- **Pluggy.ai:** Supports both global and per-budget credentials [packages/sync-server/src/app-pluggyai/app-pluggyai.js:49-57]().
- **SimpleFin:** Uses a `simplefin_token` to claim an `accessKey` [packages/sync-server/src/app-simplefin/app-simplefin.js:35-72]().

**Sources:** [packages/sync-server/src/app-secrets.js:36-81](), [packages/sync-server/src/app-simplefin/app-simplefin.js:35-72]()

## Transaction Normalization

Normalization converts raw transaction data from banking APIs into Actual's internal format. This process respects user-defined field mappings and account preferences.

### Normalization Logic
1. **Load Preferences:** Retrieves `sync-import-pending`, `sync-import-notes`, and `custom-sync-mappings` [packages/loot-core/src/server/accounts/sync.ts:376-397]().
2. **Apply Mappings:** Uses `custom-sync-mappings` to determine which fields from the bank (e.g., `creditorName`, `remittanceInformationUnstructured`) map to Actual's `payee`, `notes`, and `date` [packages/loot-core/src/server/accounts/sync.ts:413-427]().
3. **Handle Pending:** If `sync-import-pending` is false, transactions where `booked` is false are skipped [packages/loot-core/src/server/accounts/sync.ts:400-402]().
4. **Payee Resolution:** Calls `resolvePayee` to find an existing payee or queue a new one for creation [packages/loot-core/src/server/accounts/sync.ts:444-451]().

**Sources:** [packages/loot-core/src/server/accounts/sync.ts:373-458]()

### Field Mapping Configuration
Users can customize mappings via the UI. Mappable fields include:
- **Date:** `bookingDate`, `valueDate`, `postedDate`, `transactedDate`, etc.
- **Payee:** `payeeName`, `creditorName`, `merchant.name`, `meta.other_account`, etc.
- **Notes:** `remittanceInformationUnstructured`, `category`, `additionalInformation`, `entry_reference`, etc.

**Sources:** [packages/desktop-client/src/components/banksync/EditSyncAccount.tsx:36-104]()

## Payee Resolution and Creation

The payee resolution system automatically creates payees during import while avoiding duplicates.

```mermaid
graph TB
    RESOLVE["resolvePayee() [sync.ts]"]
    CHECK_DB["db.getPayeeByName()"]
    CHECK_REG["In payeesToCreate registry?"]
    CREATE["Create new payee entity"]
    RETURN["Return payee ID"]
    
    RESOLVE --> CHECK_DB
    CHECK_DB -->|Not Found| CHECK_REG
    CHECK_REG -->|Not Found| CREATE
    CREATE --> RETURN
```

### Title Normalization
Payee names are title-cased by default using the `title()` utility unless `rawPayeeName` is specified.

**Sources:** [packages/loot-core/src/server/accounts/sync.ts:338-346]()

## Transaction Reconciliation and Matching

Reconciliation matches imported transactions with existing ones to prevent duplicates.

### Matching Algorithm (Three Steps)
1. **Exact ID Match:** Matches by `imported_id` [packages/loot-core/src/server/accounts/sync.ts:686-698]().
2. **Fuzzy Payee Match:** Matches by same amount, date within ±7 days, and matching payee ID [packages/loot-core/src/server/accounts/sync.ts:801-813]().
3. **Fuzzy Date/Amount Match:** Matches by same amount and date within ±7 days, regardless of payee [packages/loot-core/src/server/accounts/sync.ts:820-829]().

### Re-importing Deleted Transactions
The preference `sync-reimport-deleted-${accountId}` controls whether transactions previously deleted by the user should be ignored or re-imported if they appear again in the bank feed. This can be overridden during manual reconciliation calls [packages/loot-core/src/server/accounts/sync.ts:650-655]().

**Sources:** [packages/loot-core/src/server/accounts/sync.ts:650-655](), [packages/loot-core/src/server/accounts/sync.test.ts:135-228]()

## Account Synchronization Workflow

The `syncAccount` function orchestrates the complete synchronization process.

### Workflow Steps
1. **Fetch Config:** Get account details and sync source [packages/loot-core/src/server/accounts/sync.ts:1019-1034]().
2. **Download:** Execute provider-specific download function [packages/loot-core/src/server/accounts/sync.ts:1036-1052]().
3. **Process Download:**
   - If initial sync: Create starting balance transaction [packages/loot-core/src/server/accounts/sync.ts:930-975]().
   - Normalize and Reconcile: Call `reconcileTransactions` [packages/loot-core/src/server/accounts/sync.ts:983-1008]().
   - Update Balance: Update `balance_current` in the `accounts` table [packages/loot-core/src/server/accounts/sync.ts:1011-1013]().

**Sources:** [packages/loot-core/src/server/accounts/sync.ts:900-1109]()

## User Interface

### Bank Sync Settings
The `EditSyncAccount` component allows users to:
- Toggle `importPending`, `importNotes`, `reimportDeleted`, and `updateDates`.
- Configure `FieldMapping` for payments and deposits separately [packages/desktop-client/src/components/banksync/EditSyncAccount.tsx:221-227]().
- Unlink the account from the provider [packages/desktop-client/src/components/banksync/EditSyncAccount.tsx:174-195]().

**Sources:** [packages/desktop-client/src/components/banksync/EditSyncAccount.tsx:145-243]()

### Linking Accounts
The `SelectLinkedAccountsModal` handles the mapping of external bank accounts to internal Actual Budget accounts.
- **Initial State:** Computes suggested links based on existing `account_id` matches [packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.tsx:122-162]().
- **Account Creation:** Offers options to "Create new account" (On-budget or Off-budget) if no existing account matches [packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.tsx:47-60]().

**Sources:** [packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.tsx:108-206]()

## Configuration Reference

### Per-Account Preferences
Stored in the `preferences` table, keyed by `sync-*-${accountId}`:
- `sync-import-pending`: Import transactions not yet cleared by the bank.
- `sync-import-notes`: Whether to populate the notes field.
- `sync-reimport-deleted`: Whether to re-import transactions the user has deleted.
- `sync-update-dates`: Whether to update the date of a matched transaction to the bank's date.

**Sources:** [packages/loot-core/src/server/accounts/sync.ts:376-392](), [packages/loot-core/src/server/accounts/sync.ts:650-655]()

---

# Page: Transaction Reconciliation & Matching

# Transaction Reconciliation & Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/accounts/Reconcile.test.tsx](packages/desktop-client/src/components/accounts/Reconcile.test.tsx)
- [packages/desktop-client/src/components/accounts/Reconcile.tsx](packages/desktop-client/src/components/accounts/Reconcile.tsx)
- [packages/desktop-client/src/components/modals/ConfirmTransactionEditModal.tsx](packages/desktop-client/src/components/modals/ConfirmTransactionEditModal.tsx)
- [packages/desktop-client/src/components/settings/Currency.tsx](packages/desktop-client/src/components/settings/Currency.tsx)
- [packages/desktop-client/src/hooks/useFormat.ts](packages/desktop-client/src/hooks/useFormat.ts)
- [packages/desktop-client/src/hooks/useTransactionBatchActions.ts](packages/desktop-client/src/hooks/useTransactionBatchActions.ts)
- [packages/loot-core/src/mocks/files/qif-category.qif](packages/loot-core/src/mocks/files/qif-category.qif)
- [packages/loot-core/src/server/transactions/app.ts](packages/loot-core/src/server/transactions/app.ts)
- [packages/loot-core/src/server/transactions/import/__snapshots__/parse-file.test.ts.snap](packages/loot-core/src/server/transactions/import/__snapshots__/parse-file.test.ts.snap)
- [packages/loot-core/src/server/transactions/import/ofx2json.test.ts](packages/loot-core/src/server/transactions/import/ofx2json.test.ts)
- [packages/loot-core/src/server/transactions/import/ofx2json.ts](packages/loot-core/src/server/transactions/import/ofx2json.ts)
- [packages/loot-core/src/server/transactions/import/parse-file.test.ts](packages/loot-core/src/server/transactions/import/parse-file.test.ts)
- [packages/loot-core/src/server/transactions/import/parse-file.ts](packages/loot-core/src/server/transactions/import/parse-file.ts)
- [packages/loot-core/src/shared/arithmetic.test.ts](packages/loot-core/src/shared/arithmetic.test.ts)
- [packages/loot-core/src/shared/arithmetic.ts](packages/loot-core/src/shared/arithmetic.ts)
- [packages/loot-core/src/shared/currencies.ts](packages/loot-core/src/shared/currencies.ts)
- [packages/loot-core/src/shared/util.test.ts](packages/loot-core/src/shared/util.test.ts)
- [packages/loot-core/src/shared/util.ts](packages/loot-core/src/shared/util.ts)
- [upcoming-release-notes/add-uyu-currency.md](upcoming-release-notes/add-uyu-currency.md)
- [upcoming-release-notes/ils-currency-added.md](upcoming-release-notes/ils-currency-added.md)

</details>



## Purpose and Scope

This document describes the transaction reconciliation and matching system, which determines whether imported transactions (from bank sync or file imports) match existing transactions in the database or should be added as new entries. The reconciliation process includes transaction normalization, payee resolution, and a sophisticated 3-pass matching algorithm to prevent duplicate transactions.

It also covers the UI-driven reconciliation workflow where users verify their cleared balance against bank statements and create adjustment transactions.

## Overview

The reconciliation system handles two primary scenarios:

1.  **Server-Side Reconciliation**: Import transactions that should be matched against existing transactions and either update them or add new ones.
2.  **Client-Side Reconciliation**: The user-facing workflow to "Lock" transactions and ensure the local balance matches the bank's balance.

### High-Level Reconciliation Flow

```mermaid
flowchart TD
    Input["Raw Transactions<br/>(Bank Sync / File Import)"]
    Normalize["normalizeTransactions()<br/>or normalizeBankSyncTransactions()"]
    ResolvePayees["resolvePayee()<br/>Match or create payee registry"]
    RunRules["runRules()<br/>Apply transaction rules"]
    Match["matchTransactions()<br/>3-pass matching algorithm"]
    Generate["Generate CRUD operations<br/>updated[] and added[] arrays"]
    CreatePayees["createNewPayees()<br/>Insert payees from registry"]
    BatchUpdate["batchUpdateTransactions()<br/>Commit to database"]
    
    Input --> Normalize
    Normalize --> ResolvePayees
    ResolvePayees --> RunRules
    RunRules --> Match
    Match --> Generate
    Generate --> CreatePayees
    CreatePayees --> BatchUpdate
```

**Sources:** [packages/loot-core/src/server/accounts/sync.ts:484-640]()

## Transaction Normalization

Transaction normalization converts raw transaction data from various sources into a standardized internal format.

### Normalization Process

```mermaid
flowchart LR
    Raw["Raw Transaction<br/>{date, payee_name, amount, ...}"]
    Validate["Validate required fields<br/>(date is mandatory)"]
    PayeeName["Process payee_name<br/>Trim, title case"]
    ImportedPayee["Set imported_payee<br/>(original payee name)"]
    Account["Set account ID"]
    Payee["Resolve payee ID<br/>resolvePayee()"]
    Category["Set category<br/>(default to null)"]
    Output["Normalized Transaction<br/>{trans, payee_name, subtransactions}"]
    
    Raw --> Validate
    Validate --> PayeeName
    PayeeName --> ImportedPayee
    ImportedPayee --> Account
    Account --> Payee
    Payee --> Category
    Category --> Output
```

**Sources:** [packages/loot-core/src/server/accounts/sync.ts:319-371](), [packages/loot-core/src/server/accounts/sync.ts:373-457]()

## The 3-Pass Matching Algorithm

The matching algorithm in `matchTransactions` ([packages/loot-core/src/server/accounts/sync.ts:642-837]()) uses three sequential passes to find matching transactions and prevent duplicates.

### Pass 1: Exact Imported ID Match
The highest-fidelity match uses the `imported_id` field provided by bank aggregators.

### Pass 2: Fuzzy Match by Payee
If no exact ID match is found, the algorithm builds a fuzzy dataset within a ±7-day window ([packages/loot-core/src/server/accounts/sync.ts:700-784]()) and attempts to match by payee.

### Pass 3: Fuzzy Match by Date and Amount Only
The final pass matches transactions using only date and amount if no payee match was found ([packages/loot-core/src/server/accounts/sync.ts:820-829]()).

## Client-Side Reconciliation Workflow

The UI provides a reconciliation mode via `ReconcileMenu` and `ReconcilingMessage` components. This allows users to input their current bank balance and verify it against Actual's "cleared" balance.

### Balance Calculation & Adjustment

The system calculates the difference between the user-provided `targetBalance` and the current `cleared` balance retrieved via spreadsheet queries.

```mermaid
flowchart TD
    User["User inputs targetBalance"]
    Query["useSheetValue('balance-query-cleared')"]
    Calc["targetDiff = targetBalance - cleared"]
    UI["Display difference in ReconcilingMessage"]
    Adjust["onCreateTransaction(targetDiff)"]
    
    User --> UI
    Query --> Calc
    Calc --> UI
    UI --> Adjust
```

**Sources:** [packages/desktop-client/src/components/accounts/Reconcile.tsx:40-54](), [packages/desktop-client/src/components/accounts/Reconcile.tsx:130-170]()

### Key Reconciliation Functions

| Function/Component | Role |
| :--- | :--- |
| `ReconcileMenu` | Handles the initial balance input and allows using `account.balance_current` (last synced balance). |
| `ReconcilingMessage` | Displays the live "cleared balance" vs "bank balance" and the resulting difference. |
| `evalArithmetic` | Used in the reconciliation input to allow users to type expressions like `100 + 50.25`. |
| `onBatchEdit` | Used to mark transactions as `reconciled` (locked) once the balance matches. |

**Sources:** [packages/desktop-client/src/components/accounts/Reconcile.tsx:34-122](), [packages/loot-core/src/shared/arithmetic.ts:151-170](), [packages/desktop-client/src/hooks/useTransactionBatchActions.ts:82-109]()

## Data Formatting & Arithmetic

Reconciliation relies heavily on accurate currency parsing and arithmetic evaluation to ensure that user inputs match the internal integer representation (cents).

*   **Integer Representation**: Actual stores all amounts as integers to avoid floating-point errors. Conversion happens via `amountToInteger` and `integerToAmount` ([packages/desktop-client/src/hooks/useFormat.ts:220-226]()).
*   **Arithmetic Evaluation**: The `evalArithmetic` function ([packages/loot-core/src/shared/arithmetic.ts:151-170]()) parses strings using a recursive descent parser to support `+`, `-`, `*`, `/`, and `^` operators, respecting the user's `numberFormat` (e.g., `comma-dot` vs `dot-comma`).
*   **Loose Parsing**: During file imports, `looselyParseAmount` is used to handle varied currency formats, stripping symbols and handling parentheses for negative values ([packages/loot-core/src/server/transactions/import/parse-file.ts:17-46]()).

**Sources:** [packages/loot-core/src/shared/arithmetic.ts:1-170](), [packages/loot-core/src/shared/util.ts:220-262](), [packages/desktop-client/src/hooks/useFormat.ts:166-218]()

## File Import Reconciliation

When importing files, the `parseFile` utility converts file content into a standard format.

*   **OFX/QFX**: Parsed via `ofx2json`. It maps `TRNAMT` to `amount`, `FITID` to `imported_id`, and `NAME` to `payee_name` ([packages/loot-core/src/server/transactions/import/ofx2json.ts:105-124]()).
*   **QIF**: Handles date and amount parsing using `looselyParseAmount` and allows swapping Payee and Memo fields ([packages/loot-core/src/server/transactions/import/parse-file.ts:159-200]()).
*   **CSV**: Uses `csv-parse/sync` and applies user-defined column mappings ([packages/loot-core/src/server/transactions/import/parse-file.ts:110-157]()).

**Sources:** [packages/loot-core/src/server/transactions/import/parse-file.ts:78-108](), [packages/loot-core/src/server/transactions/import/ofx2json.ts:126-157]()

---

# Page: Payee Management

# Payee Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/ManageRules.tsx](packages/desktop-client/src/components/ManageRules.tsx)
- [packages/desktop-client/src/components/autocomplete/AccountAutocomplete.tsx](packages/desktop-client/src/components/autocomplete/AccountAutocomplete.tsx)
- [packages/desktop-client/src/components/autocomplete/Autocomplete.tsx](packages/desktop-client/src/components/autocomplete/Autocomplete.tsx)
- [packages/desktop-client/src/components/autocomplete/CategoryAutocomplete.tsx](packages/desktop-client/src/components/autocomplete/CategoryAutocomplete.tsx)
- [packages/desktop-client/src/components/autocomplete/ItemHeader.tsx](packages/desktop-client/src/components/autocomplete/ItemHeader.tsx)
- [packages/desktop-client/src/components/autocomplete/PayeeAutocomplete.test.tsx](packages/desktop-client/src/components/autocomplete/PayeeAutocomplete.test.tsx)
- [packages/desktop-client/src/components/autocomplete/PayeeAutocomplete.tsx](packages/desktop-client/src/components/autocomplete/PayeeAutocomplete.tsx)
- [packages/desktop-client/src/components/payees/ManagePayeesWithData.tsx](packages/desktop-client/src/components/payees/ManagePayeesWithData.tsx)
- [packages/desktop-client/src/components/rules/ScheduleValue.tsx](packages/desktop-client/src/components/rules/ScheduleValue.tsx)
- [packages/desktop-client/src/components/schedules/schedule-edit-utils.ts](packages/desktop-client/src/components/schedules/schedule-edit-utils.ts)
- [packages/desktop-client/src/components/tags/ManageTags.tsx](packages/desktop-client/src/components/tags/ManageTags.tsx)
- [packages/desktop-client/src/components/tags/SelectedTagsButton.tsx](packages/desktop-client/src/components/tags/SelectedTagsButton.tsx)
- [packages/desktop-client/src/components/tags/TagCreationRow.tsx](packages/desktop-client/src/components/tags/TagCreationRow.tsx)
- [packages/desktop-client/src/components/tags/TagEditor.tsx](packages/desktop-client/src/components/tags/TagEditor.tsx)
- [packages/desktop-client/src/components/tags/TagRow.tsx](packages/desktop-client/src/components/tags/TagRow.tsx)
- [packages/desktop-client/src/components/tags/TagsMenuButton.tsx](packages/desktop-client/src/components/tags/TagsMenuButton.tsx)
- [packages/desktop-client/src/hooks/useNearbyPayees.ts](packages/desktop-client/src/hooks/useNearbyPayees.ts)
- [packages/desktop-client/src/hooks/useTagCSS.ts](packages/desktop-client/src/hooks/useTagCSS.ts)
- [packages/desktop-client/src/hooks/useTags.ts](packages/desktop-client/src/hooks/useTags.ts)
- [packages/desktop-client/src/payees/location-adapters.ts](packages/desktop-client/src/payees/location-adapters.ts)
- [packages/desktop-client/src/payees/location-integration.test.ts](packages/desktop-client/src/payees/location-integration.test.ts)
- [packages/desktop-client/src/payees/location-service.ts](packages/desktop-client/src/payees/location-service.ts)
- [packages/desktop-client/src/tags/mutations.ts](packages/desktop-client/src/tags/mutations.ts)
- [packages/desktop-client/src/tags/queries.ts](packages/desktop-client/src/tags/queries.ts)
- [packages/docs/docs/api/types.jsx](packages/docs/docs/api/types.jsx)
- [packages/loot-core/migrations/1780327681000_add_tags_hidden.sql](packages/loot-core/migrations/1780327681000_add_tags_hidden.sql)
- [packages/loot-core/src/server/payees/app.test.ts](packages/loot-core/src/server/payees/app.test.ts)
- [packages/loot-core/src/server/payees/app.ts](packages/loot-core/src/server/payees/app.ts)
- [packages/loot-core/src/server/tags/app.ts](packages/loot-core/src/server/tags/app.ts)
- [packages/loot-core/src/types/models/tags.ts](packages/loot-core/src/types/models/tags.ts)

</details>



This document covers the management of payees in Actual Budget, including their data structure, operations, UI components, and integration with transactions and rules. For information about transaction-level payee assignment, see [Transaction Management](#6). For payee-based transaction rules, see [Transaction Rules & Automation](#6.2).

## Purpose and Scope

Payees represent the parties involved in transactions (merchants, employers, service providers, etc.) and serve as a key organizational dimension in Actual Budget. The system supports both regular payees and special "transfer account" payees that represent internal account transfers. Payees can have associated rules for automatic transaction categorization and support features like favorites, category learning, and a Tags system for annotation.

## Payee Entity Structure

The `PayeeEntity` data model includes the following key fields:

| Field | Type | Purpose |
|-------|------|---------|
| `id` | string | Unique identifier |
| `name` | string | Display name |
| `transfer_acct` | string \| null | If set, indicates this is a transfer payee linked to an account |
| `category` | string \| null | Default category for transactions |
| `favorite` | boolean | Marks payee as favorite for quick access |
| `learn_categories` | boolean | Whether to learn category assignments from transactions |
| `tombstone` | boolean | Soft-delete marker for sync purposes |

Sources: [packages/desktop-client/src/components/payees/ManagePayeesWithData.tsx:8](), [packages/loot-core/src/types/models/payee.ts]()

```mermaid
graph TB
    subgraph "PayeeEntity Structure"
        PE["PayeeEntity"]
        PE --> ID["id: string"]
        PE --> NAME["name: string"]
        PE --> XFER["transfer_acct: string | null"]
        PE --> CAT["category: string | null"]
        PE --> FAV["favorite: boolean"]
        PE --> LEARN["learn_categories: boolean"]
        PE --> TOMB["tombstone: boolean"]
    end
    
    subgraph "Payee Types"
        REGULAR["Regular Payee<br/>transfer_acct = null"]
        TRANSFER["Transfer Payee<br/>transfer_acct = account_id"]
    end
    
    subgraph "Related Entities"
        ACC["AccountEntity"]
        RULE["RuleEntity"]
        TXN["TransactionEntity"]
    end
    
    PE -.creates.-> REGULAR
    PE -.creates.-> TRANSFER
    TRANSFER -.links to.-> ACC
    REGULAR -.can have.-> RULE
    TXN -.references.-> PE
```

Sources: [packages/desktop-client/src/components/payees/ManagePayeesWithData.tsx:8](), [packages/desktop-client/src/components/ManageRules.tsx:16-20]()

## Payee Types

### Regular Payees

Regular payees (`transfer_acct === null`) represent external parties and support full CRUD operations. They can be edited, deleted, merged, and have rules associated with them. When the global `learn-categories` preference is enabled, transactions with these payees can automatically learn category assignments.

### Transfer Account Payees

Transfer payees (`transfer_acct !== null`) are automatically created when accounts are created and represent internal transfers between accounts. These payees are:
- **Read-only**: Cannot be renamed, deleted, or merged.
- **Non-selectable**: Cannot be batch-selected in the UI.
- **Visually distinct**: Grouped under "Transfer" or "Account" headers in Autocomplete components [packages/desktop-client/src/components/autocomplete/PayeeAutocomplete.tsx:200-201]().
- **Auto-managed**: Created/deleted with their associated accounts.

## Core UI Components

The Payee Management UI is built around a virtualized table system that handles large datasets efficiently.

```mermaid
graph TB
    subgraph "Payee Management UI Hierarchy"
        MPD["ManagePayeesWithData<br/>ManagePayeesWithData.tsx"]
        MP["ManagePayees<br/>ManagePayees.tsx"]
        PA["PayeeAutocomplete<br/>PayeeAutocomplete.tsx"]
        PL["PayeeList<br/>PayeeAutocomplete.tsx"]
    end
    
    subgraph "Data Fetching Hooks"
        UP["usePayees"]
        UOP["useOrphanedPayees"]
        UPRC["usePayeeRuleCounts"]
        UNP["useNearbyPayees"]
    end
    
    subgraph "Operations Handlers"
        MERGE["send('payees-merge')"]
        BATCH["send('payees-batch-change')"]
        CREATE["useCreatePayeeMutation"]
    end
    
    MPD --> UP
    MPD --> UOP
    MPD --> UPRC
    MPD --> MP
    MP --> MERGE
    MP --> BATCH
    PA --> UNP
    PA --> PL
    PA --> CREATE
```

Sources: [packages/desktop-client/src/components/payees/ManagePayeesWithData.tsx:24-153](), [packages/desktop-client/src/components/autocomplete/PayeeAutocomplete.tsx:189-214]()

### ManagePayeesWithData Component

This component serves as the data provider for the payee management interface [packages/desktop-client/src/components/payees/ManagePayeesWithData.tsx:24-153](). It orchestrates:
- **Data Loading**: Fetches payees, orphaned payees, and rule counts using React Query hooks [packages/desktop-client/src/components/payees/ManagePayeesWithData.tsx:28-33]().
- **Sync Listeners**: Listens for `sync-event` and `undo-event` to refresh rule counts when rules or schedules change [packages/desktop-client/src/components/payees/ManagePayeesWithData.tsx:36-78]().
- **Rule Creation**: Provides a helper `onCreateRule` to initialize a new rule for a specific payee [packages/desktop-client/src/components/payees/ManagePayeesWithData.tsx:86-108]().

### Payee Autocomplete & Suggestions

The `PayeeAutocomplete` component provides a sophisticated selection interface [packages/desktop-client/src/components/autocomplete/PayeeAutocomplete.tsx:285-334]():
- **Favorite & Common Payees**: Surfaces favorites and frequently used payees at the top of the list [packages/desktop-client/src/components/autocomplete/PayeeAutocomplete.tsx:61-97]().
- **Nearby Payees**: Integrates with geolocation to suggest payees based on the user's current physical location [packages/desktop-client/src/components/autocomplete/PayeeAutocomplete.tsx:202-204]().
- **Fuzzy Search**: Uses `fzf` for high-performance filtering of payee names [packages/desktop-client/src/components/autocomplete/PayeeAutocomplete.tsx:33-38]().

## Payee Operations

### Merge

Merging consolidates multiple payee entries into a single target payee. This is critical for cleaning up duplicates from imports.
- **Data Flow**: The client sends a `payees-merge` message containing a `targetId` and an array of `mergeIds` [packages/desktop-client/src/components/payees/ManagePayeesWithData.tsx:123-148]().
- **State Update**: After the backend operation, the UI manually updates the orphaned payees list and refetches rule counts [packages/desktop-client/src/components/payees/ManagePayeesWithData.tsx:133-147]().

### Batch Changes

Batch modifications (including deletions) are performed via the `payees-batch-change` handler [packages/desktop-client/src/components/payees/ManagePayeesWithData.tsx:116-122](). The UI uses `applyChanges` to optimistically update the local cache for orphaned payees [packages/desktop-client/src/components/payees/ManagePayeesWithData.tsx:120]().

## Tags System

Actual Budget includes a tagging system used to annotate transactions via the `notes` field.

### Tag Entity

| Field | Type | Purpose |
|-------|------|---------|
| `id` | string | UUID |
| `tag` | string | The tag name (e.g., "vacation") |
| `color` | string \| null | Hex color for UI display |
| `description` | string \| null | Metadata about the tag |
| `hidden` | boolean | Whether the tag is hidden from auto-complete |

Sources: [packages/loot-core/src/server/tags/app.ts:39-65](), [packages/loot-core/migrations/1780327681000_add_tags_hidden.sql]()

### Tag Operations and Discovery

Tags are managed through a dedicated handler system [packages/loot-core/src/server/tags/app.ts:19-27]().
- **Discovery**: The `tags-discover` method scans transaction notes using a regex `(?<!#)#([^#\s]+)` to find and create new tag entities from text annotations [packages/loot-core/src/server/tags/app.ts:112-133]().
- **Creation**: Tags are trimmed and validated; if a tag with the same name exists but was deleted, it is restored [packages/loot-core/src/server/tags/app.ts:44-56]().

### UI Integration

- **TagCreationRow**: A specialized UI component for creating tags with a `ColorPicker` [packages/desktop-client/src/components/tags/TagCreationRow.tsx:167-178](). It validates that tags do not contain spaces or '#' [packages/desktop-client/src/components/tags/TagCreationRow.tsx:56]().
- **useTags Hook**: Fetches tags and optionally filters out hidden ones based on the `show-hidden-tags` synced preference [packages/desktop-client/src/hooks/useTags.ts:11-19]().
- **Fuzzy Search**: Uses the `fzf` library to filter tags for auto-complete in transaction notes [packages/desktop-client/src/hooks/useTags.ts:21-55]().
- **useTagCSS**: A hook that generates Emotion CSS classes for tags, calculating contrasting text colors (black/white) based on the tag's background color brightness [packages/desktop-client/src/hooks/useTagCSS.ts:56-81]().

## Payee Locations

Payee Locations allow Actual to suggest payees based on GPS coordinates.
- **Nearby Detection**: `useNearbyPayees` fetches payees associated with coordinates near the user's current location [packages/desktop-client/src/hooks/useNearbyPayees.ts]().
- **Location Management**: Users can "forget" a location association via `useDeletePayeeLocationMutation` [packages/desktop-client/src/components/autocomplete/PayeeAutocomplete.tsx:43]().
- **Distance Formatting**: The distance to a payee is formatted using `formatDistance` for display in the autocomplete dropdown [packages/desktop-client/src/components/autocomplete/PayeeAutocomplete.tsx:25]().

## Category Learning

Category learning is a feature where the system learns to associate specific categories with payees based on user behavior.
- **Payee-Level Control**: Each payee has a `learn_categories` flag.
- **Rule Integration**: Payees can have rules that explicitly set a category. The `ManagePayeesWithData` component allows creating these rules directly [packages/desktop-client/src/components/payees/ManagePayeesWithData.tsx:86-108]().

## Integration with Schedules

Schedules are linked to payees through underlying transaction rules.
- **Link Action**: A rule associated with a schedule contains a `link-schedule` action [packages/desktop-client/src/components/ManageRules.tsx:86]().
- **Value Resolution**: The `ScheduleValue` component resolves a schedule ID to a human-readable description including the payee name [packages/desktop-client/src/components/rules/ScheduleValue.tsx:33-36]().

Sources: [packages/desktop-client/src/components/rules/ScheduleValue.tsx:19-39](), [packages/desktop-client/src/components/ManageRules.tsx:86-96]()

---

# Page: Data Management & Utilities

# Data Management & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/accounts/Reconcile.test.tsx](packages/desktop-client/src/components/accounts/Reconcile.test.tsx)
- [packages/desktop-client/src/components/accounts/Reconcile.tsx](packages/desktop-client/src/components/accounts/Reconcile.tsx)
- [packages/desktop-client/src/components/settings/Currency.tsx](packages/desktop-client/src/components/settings/Currency.tsx)
- [packages/desktop-client/src/hooks/useFormat.ts](packages/desktop-client/src/hooks/useFormat.ts)
- [packages/desktop-client/src/hooks/useGlobalPref.ts](packages/desktop-client/src/hooks/useGlobalPref.ts)
- [packages/desktop-client/src/hooks/useMetadataPref.ts](packages/desktop-client/src/hooks/useMetadataPref.ts)
- [packages/desktop-client/src/hooks/useSyncedPref.ts](packages/desktop-client/src/hooks/useSyncedPref.ts)
- [packages/desktop-client/src/hooks/useSyncedPrefs.ts](packages/desktop-client/src/hooks/useSyncedPrefs.ts)
- [packages/desktop-client/src/prefs/prefsSlice.ts](packages/desktop-client/src/prefs/prefsSlice.ts)
- [packages/loot-core/migrations/1759842823172_add_isGlobal_to_preferences.sql](packages/loot-core/migrations/1759842823172_add_isGlobal_to_preferences.sql)
- [packages/loot-core/src/server/preferences/app.ts](packages/loot-core/src/server/preferences/app.ts)
- [packages/loot-core/src/shared/arithmetic.test.ts](packages/loot-core/src/shared/arithmetic.test.ts)
- [packages/loot-core/src/shared/arithmetic.ts](packages/loot-core/src/shared/arithmetic.ts)
- [packages/loot-core/src/shared/currencies.ts](packages/loot-core/src/shared/currencies.ts)
- [packages/loot-core/src/shared/util.test.ts](packages/loot-core/src/shared/util.test.ts)
- [packages/loot-core/src/shared/util.ts](packages/loot-core/src/shared/util.ts)
- [upcoming-release-notes/add-uyu-currency.md](upcoming-release-notes/add-uyu-currency.md)
- [upcoming-release-notes/ils-currency-added.md](upcoming-release-notes/ils-currency-added.md)

</details>



This page documents Actual's data management layer, including budget file structure, preference systems, currency/number formatting, and data transformation utilities. For information about how data is synchronized across devices, see [Synchronization & Cloud Storage](#2.3). For database operations, see [Database Layer & Operations](#2.5).

## Overview

Actual manages several categories of data with distinct storage mechanisms and scopes:

- **Budget Files**: SQLite databases packaged with metadata.
- **Preferences**: Four-tier preference system (synced, local, global, metadata).
- **Formatting Utilities**: Currency, number display, and arithmetic evaluation logic.
- **Data Transformations**: Entity serialization/deserialization and importer mappings.
- **Internationalization (i18n)**: Localization of the UI and data formatting.

---

## Budget File Operations

Budget files in Actual consist of two core components packaged together: a SQLite database and a metadata file. The system provides operations for creating, importing, exporting, and managing these files.

For details, see [Budget File Operations](#7.1).

### File Structure

**Budget File Components**
```mermaid
graph LR
    BF["Budget File<br/>(zip archive)"]
    DB["db.sqlite<br/>(SQLite database)"]
    META["metadata.json<br/>(MetadataPrefs)"]
    
    BF --> DB
    BF --> META
    
    DB --> TABLES["Tables:<br/>transactions<br/>accounts<br/>categories<br/>..."]
    DB --> KV["kvcache tables<br/>(cleared on export)"]
    
    META --> PROPS["Properties:<br/>id<br/>budgetName<br/>cloudFileId<br/>groupId<br/>encryptKeyId<br/>resetClock"]
```

Sources: [packages/loot-core/src/server/preferences/app.ts:207-223](), [packages/loot-core/src/server/preferences/app.ts:145-205]()

---

## Preferences System

Actual uses a four-tier preference system with different storage locations and synchronization behaviors. This ensures that UI state remains local while critical budget settings are shared across devices.

For details, see [Preferences System](#7.2).

### Preference Types

| Type | Storage | Scope | Sync | Example Usage |
|------|---------|-------|------|---------------|
| **SyncedPrefs** | SQLite `preferences` table | Per budget | Yes (CRDT) | `numberFormat`, `defaultCurrencyCode` |
| **LocalPrefs** | Browser `localStorage` | Per device | No | `ui.showClosedAccounts`, sidebar width |
| **GlobalPrefs** | `asyncStorage` (indexedDB/JSON) | All budgets | No | `theme`, `language`, `documentDir` |
| **MetadataPrefs** | `metadata.json` | Per budget | File upload | `budgetName`, `cloudFileId`, `encryptKeyId` |

The `PreferencesHandlers` in `loot-core` manage the persistence of these settings across the client-server boundary [packages/loot-core/src/server/preferences/app.ts:19-27]().

Sources: [packages/loot-core/src/server/preferences/app.ts:47-77](), [packages/loot-core/src/server/preferences/app.ts:79-143](), [packages/loot-core/src/server/preferences/app.ts:145-205](), [packages/desktop-client/src/hooks/useSyncedPref.ts:12-29]()

---

## Currency & Number Formatting

Actual provides a flexible formatting system supporting multiple number formats and 40+ global currencies. It handles the conversion between human-readable strings and the internal integer representation.

For details, see [Currency & Number Formatting](#7.3).

### Arithmetic Evaluation
Actual includes an arithmetic parser that allows users to perform calculations directly in amount fields. The `evalArithmetic` function safely processes these strings [packages/loot-core/src/shared/arithmetic.ts:151-170]().

**Arithmetic Parser Flow**
```mermaid
graph TD
    IN["User Input String<br/>(e.g. '100 + 25.50')"]
    PARSE["parse()<br/>[arithmetic.ts:123]"]
    AST["AstNode<br/>(OperatorNode)"]
    EVAL["evaluate()<br/>[arithmetic.ts:128]"]
    UTIL["currencyToAmount()<br/>[util.ts:262]"]
    OUT["Internal Integer<br/>(e.g. 12550)"]

    IN --> PARSE
    PARSE --> AST
    AST --> EVAL
    EVAL --> UTIL
    UTIL --> OUT
```

Sources: [packages/loot-core/src/shared/arithmetic.ts:102-121](), [packages/loot-core/src/shared/arithmetic.ts:151-170](), [packages/loot-core/src/shared/util.ts:262-262]()

### Number & Currency Config
The system supports international standards including `comma-dot`, `dot-comma`, `space-comma`, and `apostrophe-dot` [packages/loot-core/src/shared/util.ts:264-271](). Currencies define their own `decimalPlaces` and `symbolFirst` properties [packages/loot-core/src/shared/currencies.ts:3-10]().

Sources: [packages/loot-core/src/shared/currencies.ts:22-72](), [packages/desktop-client/src/components/settings/Currency.tsx:107-116](), [packages/desktop-client/src/hooks/useFormat.ts:110-218]()

---

## Data Model Transformations

Data transformations are used to map internal SQLite entities to external API formats or to handle imports from other software.

For details, see [Data Model Transformations](#7.4).

### Entity Mapping
The `useFormat` hook bridges the gap between raw database integers and UI-ready strings, applying currency symbols and thousand separators based on user preferences [packages/desktop-client/src/hooks/useFormat.ts:166-218]().

Sources: [packages/desktop-client/src/hooks/useFormat.ts:42-108](), [packages/loot-core/src/shared/util.ts:220-244]()

---

## Utility Functions

Actual maintains a suite of shared utilities in `packages/loot-core/src/shared/util.ts` for common data operations like diffing, grouping, and array manipulation.

For details, see [Utility Functions](#7.5).

### Common Data Utilities

| Function | File Path | Purpose |
|----------|-----------|---------|
| `getChangedValues` | [packages/loot-core/src/shared/util.ts:11]() | Diffs two objects to find modified fields for DB updates. |
| `applyChanges` | [packages/loot-core/src/shared/util.ts:56]() | Applies a `Diff` (added/updated/deleted) to an array. |
| `groupById` | [packages/loot-core/src/shared/util.ts:156]() | Converts an array of entities into a keyed object. |
| `reapplyThousandSeparators` | [packages/loot-core/src/shared/util.ts:220]() | Formats a string with thousand separators based on preferences. |

Sources: [packages/loot-core/src/shared/util.ts:7-168](), [packages/loot-core/src/shared/util.ts:220-262]()

---

## Internationalization (i18n)

Actual uses `react-i18next` for UI localization. Translations are managed via Weblate and integrated into the application through the `useTranslation` hook and `<Trans>` component.

For details, see [Internationalization (i18n)](#7.6).

Sources: [packages/desktop-client/src/components/settings/Currency.tsx:17-73](), [packages/desktop-client/src/components/accounts/Reconcile.tsx:1-19]()

---

# Page: Budget File Operations

# Budget File Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/api/methods.test.ts](packages/api/methods.test.ts)
- [packages/api/methods.ts](packages/api/methods.ts)
- [packages/api/models.ts](packages/api/models.ts)
- [packages/desktop-client/e2e/data/ynab5-demo-budget.json](packages/desktop-client/e2e/data/ynab5-demo-budget.json)
- [packages/desktop-client/src/components/settings/Encryption.tsx](packages/desktop-client/src/components/settings/Encryption.tsx)
- [packages/desktop-client/src/components/settings/Export.tsx](packages/desktop-client/src/components/settings/Export.tsx)
- [packages/desktop-client/src/components/settings/Format.tsx](packages/desktop-client/src/components/settings/Format.tsx)
- [packages/desktop-client/src/components/settings/Reset.tsx](packages/desktop-client/src/components/settings/Reset.tsx)
- [packages/desktop-client/src/components/settings/Themes.tsx](packages/desktop-client/src/components/settings/Themes.tsx)
- [packages/desktop-client/src/components/settings/UI.tsx](packages/desktop-client/src/components/settings/UI.tsx)
- [packages/desktop-client/src/components/settings/index.tsx](packages/desktop-client/src/components/settings/index.tsx)
- [packages/desktop-client/src/style/theme.tsx](packages/desktop-client/src/style/theme.tsx)
- [packages/docs/docs/api/reference.md](packages/docs/docs/api/reference.md)
- [packages/loot-core/src/server/api-models.ts](packages/loot-core/src/server/api-models.ts)
- [packages/loot-core/src/server/api.test.ts](packages/loot-core/src/server/api.test.ts)
- [packages/loot-core/src/server/api.ts](packages/loot-core/src/server/api.ts)
- [packages/loot-core/src/server/budgetfiles/app.ts](packages/loot-core/src/server/budgetfiles/app.ts)
- [packages/loot-core/src/server/budgetfiles/backups.ts](packages/loot-core/src/server/budgetfiles/backups.ts)
- [packages/loot-core/src/server/importers/ynab4.ts](packages/loot-core/src/server/importers/ynab4.ts)
- [packages/loot-core/src/server/importers/ynab5-types.ts](packages/loot-core/src/server/importers/ynab5-types.ts)
- [packages/loot-core/src/server/importers/ynab5.test.ts](packages/loot-core/src/server/importers/ynab5.test.ts)
- [packages/loot-core/src/server/importers/ynab5.ts](packages/loot-core/src/server/importers/ynab5.ts)
- [packages/loot-core/src/types/api-handlers.ts](packages/loot-core/src/types/api-handlers.ts)

</details>



## Purpose and Scope

This document covers the lifecycle management of budget files in Actual, including creation, loading, closing, deletion, duplication, import, and export operations. It focuses on the local file structure, metadata management, and the packaging of budgets for transfer or backup.

For information about cloud synchronization workflows and encryption, see [Synchronization & Cloud Storage](2.3). For details on preference persistence and types, see [Preferences System](7.2). For database schema and migrations, see [Database Layer & Operations](2.5).

## Budget File Structure

Each budget is stored as a directory within the document directory. The directory name serves as the canonical budget ID, ensuring stability even if the directory is moved or renamed [packages/loot-core/src/server/budgetfiles/app.ts:120-123]().

### Directory Layout

```
<document-dir>/
  <budget-id>/
    db.sqlite          # SQLite database with all budget data
    metadata.json      # Budget preferences and configuration
```

**File: Budget Directory Structure**
```mermaid
graph TB
    DocumentDir["fs.getDocumentDir()"]
    BudgetDir["<budget-id>/"]
    SQLite["db.sqlite<br/>Transaction data<br/>Account data<br/>Categories<br/>Rules"]
    Metadata["metadata.json<br/>Budget name<br/>Cloud sync config<br/>Encryption keys"]
    
    DocumentDir --> BudgetDir
    BudgetDir --> SQLite
    BudgetDir --> Metadata
```

Sources: [packages/loot-core/src/server/budgetfiles/app.ts:107-111](), [packages/loot-core/src/server/cloud-storage.ts:146-159]()

### metadata.json Structure

The metadata file stores budget-level configuration and is used to identify the budget in the UI [packages/loot-core/src/server/budgetfiles/app.ts:110-132]().

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Budget identifier (matches directory name) |
| `budgetName` | string | User-visible budget name |
| `cloudFileId` | string? | Cloud file identifier for sync |
| `groupId` | string? | Sync ID used to access budget on server |
| `encryptKeyId` | string? | Encryption key identifier |
| `lastUploaded` | string? | ISO date of last cloud upload |
| `resetClock` | boolean? | Flag to regenerate CRDT clock on next load |

Sources: [packages/loot-core/src/server/cloud-storage.ts:220-226](), [packages/loot-core/src/server/budgetfiles/app.ts:124-132](), [packages/desktop-client/src/components/settings/index.tsx:140-156]()

## File Lifecycle Handlers

Budget file operations are exposed through handlers in the `BudgetFileHandlers` type and registered in the `app` instance [packages/loot-core/src/server/budgetfiles/app.ts:51-73]().

**Diagram: Budget File Handler Architecture**
```mermaid
graph LR
    Client["Client<br/>send()"]
    Handlers["BudgetFileHandlers"]
    
    CreateBudget["createBudget()"]
    LoadBudget["loadBudget()"]
    CloseBudget["closeBudget()"]
    DeleteBudget["deleteBudget()"]
    DuplicateBudget["duplicateBudget()"]
    ImportBudget["importBudget()"]
    ExportBudget["exportBudget()"]
    
    Client --> Handlers
    Handlers --> CreateBudget
    Handlers --> LoadBudget
    Handlers --> CloseBudget
    Handlers --> DeleteBudget
    Handlers --> DuplicateBudget
    Handlers --> ImportBudget
    Handlers --> ExportBudget
```

Sources: [packages/loot-core/src/server/budgetfiles/app.ts:75-96]()

### Creating Budgets

The `createBudget` handler initializes a new budget directory, copies a template database, and writes initial metadata [packages/loot-core/src/server/budgetfiles/app.ts:394-455]().

### Loading Budgets

The `loadBudget` handler opens an existing budget and initializes all subsystems, including the spreadsheet engine and sync mode [packages/loot-core/src/server/budgetfiles/app.ts:499-631]().

**Diagram: Budget Loading Process**
```mermaid
graph TB
    LoadBudget["loadBudget(id)"]
    CheckCurrent["Check if already loaded"]
    CloseExisting["closeBudget()"]
    LoadPrefs["prefs.loadPrefs(id)"]
    OpenDB["db.openDatabase(id)"]
    UpdateVersion["updateVersion()"]
    LoadClock["db.loadClock()"]
    ResetClock{"resetClock<br/>flag set?"}
    GenerateClientId["Generate new CRDT client ID"]
    StartBackup["startBackupService()"]
    LoadSheet["sheet.loadSpreadsheet()"]
    LoadMappings["mappings.loadMappings()"]
    LoadRules["rules.loadRules()"]
    StartServices["mainApp.startServices()"]
    EnableSync["setSyncingMode()"]
    
    LoadBudget --> CheckCurrent
    CheckCurrent -->|Same ID| Return
    CheckCurrent -->|Different| CloseExisting
    CloseExisting --> LoadPrefs
    LoadPrefs --> OpenDB
    OpenDB --> UpdateVersion
    UpdateVersion --> LoadClock
    LoadClock --> ResetClock
    ResetClock -->|Yes| GenerateClientId
    ResetClock -->|No| StartBackup
    GenerateClientId --> StartBackup
    StartBackup --> LoadSheet
    LoadSheet --> LoadMappings
    LoadMappings --> LoadRules
    LoadRules --> StartServices
    StartServices --> EnableSync
    EnableSync --> Return["Emit 'load-budget' event"]
```

Sources: [packages/loot-core/src/server/budgetfiles/app.ts:499-631]()

### Closing Budgets

The `closeBudget` handler performs graceful shutdown, ensuring the spreadsheet calculations are finalized and the database connection is closed [packages/loot-core/src/server/budgetfiles/app.ts:253-276]().

## Import and Export Operations

### Export Format

The `exportBudget` handler packages a budget into a zip archive. It uses `exportBuffer` to create the zip containing `db.sqlite` and `metadata.json` [packages/loot-core/src/server/cloud-storage.ts:140-191]().

**Diagram: Export Process**
```mermaid
graph TB
    Export["exportBuffer()"]
    ReadBudgetDir["Read budget directory"]
    Mutator["runMutator()"]
    ReadDB["Read db.sqlite"]
    OpenMemDB["Open in-memory SQLite"]
    ClearCache["DELETE FROM kvcache"]
    ExportDB["Export database buffer"]
    ReadMeta["Read metadata.json"]
    SetResetFlag["Set resetClock = true"]
    CreateZip["Create AdmZip"]
    AddDB["Add db.sqlite to zip"]
    AddMeta["Add metadata.json to zip"]
    ReturnBuffer["Return zip buffer"]
    
    Export --> ReadBudgetDir
    ReadBudgetDir --> Mutator
    Mutator --> ReadDB
    ReadDB --> OpenMemDB
    OpenMemDB --> ClearCache
    ClearCache --> ExportDB
    ExportDB --> ReadMeta
    ReadMeta --> SetResetFlag
    SetResetFlag --> CreateZip
    CreateZip --> AddDB
    CreateZip --> AddMeta
    AddMeta --> ReturnBuffer
```

Sources: [packages/loot-core/src/server/cloud-storage.ts:140-191]()

The cache clearing at [packages/loot-core/src/server/cloud-storage.ts:165-170]() is essential for data consistency and reducing file size:
```sql
DELETE FROM kvcache;
DELETE FROM kvcache_key;
```

### Import Process

Actual supports importing from multiple sources, including YNAB4, YNAB5, and other Actual budget files [packages/loot-core/src/server/budgetfiles/app.ts:457-477]().

**YNAB5 Import Logic:**
The YNAB5 importer (`ynab5.ts`) maps YNAB's internal structures to Actual's model:
- **Currency/Amounts:** YNAB amounts are divided by 10 to match Actual's integer format [packages/loot-core/src/server/importers/ynab5.ts:71-75]().
- **Schedules:** YNAB frequencies (daily, weekly, monthly, etc.) are mapped to Actual's `RecurConfig` [packages/loot-core/src/server/importers/ynab5.ts:108-168]().
- **Flags:** Transaction flags are converted into notes or tags using `getFlagTag` [packages/loot-core/src/server/importers/ynab5.ts:196-212]().

**YNAB4 Import Logic:**
The YNAB4 importer (`ynab4.ts`) handles:
- **Accounts:** Maps `onBudget` and `hidden` status [packages/loot-core/src/server/importers/ynab4.ts:22-31]().
- **Categories:** Reconstructs master and sub-category relationships, handling the "Hidden Categories" group specifically by stripping the entityId from the name [packages/loot-core/src/server/importers/ynab4.ts:42-109]().
- **Transactions:** Resolves transfers by matching `transferTransactionId` across account records in `transferProperties` [packages/loot-core/src/server/importers/ynab4.ts:191-212]().

## Encryption and Sync State

### Encryption Settings
Users can enable end-to-end encryption. This generates an `encryptKeyId` stored in metadata [packages/desktop-client/src/components/settings/Encryption.tsx](). When encryption is enabled, the zip export remains unencrypted to allow portability [packages/desktop-client/src/components/settings/Export.tsx:70-77]().

### Resetting Sync
If sync conflicts occur, the `ResetSync` component triggers `resetSyncState`, which clears the local sync ID and creates a fresh sync ID on the server [packages/desktop-client/src/components/settings/Reset.tsx:44-89](), [packages/loot-core/src/server/cloud-storage.ts:99-138]().

**Table: Sync Metadata IDs**

| ID Name | Code Identifier | Description |
|---------|-----------------|-------------|
| Budget ID | `id` | Identifies the local folder/file [packages/desktop-client/src/components/settings/index.tsx:149]() |
| Sync ID | `groupId` | Identifies the budget on the sync server [packages/desktop-client/src/components/settings/index.tsx:154]() |

Sources: [packages/desktop-client/src/components/settings/index.tsx:132-166]()

## Programmatic Access

The `@actual-app/api` package provides programmatic methods to interact with budget files. The `loadBudget` method dispatches the `api/load-budget` handler [packages/api/methods.ts:38-40](). The `importBudget` and `exportBudget` functions provide a high-level interface for budget portability [packages/api/methods.ts:59-95]().

```typescript
import { loadBudget, exportBudget } from '@actual-app/api';

await loadBudget('my-budget-id');
const buffer = await exportBudget();
```

Sources: [packages/api/methods.ts:1-125]()

---

# Page: Preferences System

# Preferences System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/reports/Overview.tsx](packages/desktop-client/src/components/reports/Overview.tsx)
- [packages/desktop-client/src/components/reports/ReportRouter.tsx](packages/desktop-client/src/components/reports/ReportRouter.tsx)
- [packages/desktop-client/src/components/settings/Experimental.tsx](packages/desktop-client/src/components/settings/Experimental.tsx)
- [packages/desktop-client/src/hooks/useFeatureFlag.ts](packages/desktop-client/src/hooks/useFeatureFlag.ts)
- [packages/desktop-client/src/hooks/useGlobalPref.ts](packages/desktop-client/src/hooks/useGlobalPref.ts)
- [packages/desktop-client/src/hooks/useMetadataPref.ts](packages/desktop-client/src/hooks/useMetadataPref.ts)
- [packages/desktop-client/src/hooks/useSyncedPref.ts](packages/desktop-client/src/hooks/useSyncedPref.ts)
- [packages/desktop-client/src/hooks/useSyncedPrefs.ts](packages/desktop-client/src/hooks/useSyncedPrefs.ts)
- [packages/desktop-client/src/prefs/prefsSlice.ts](packages/desktop-client/src/prefs/prefsSlice.ts)
- [packages/loot-core/migrations/1759842823172_add_isGlobal_to_preferences.sql](packages/loot-core/migrations/1759842823172_add_isGlobal_to_preferences.sql)
- [packages/loot-core/src/server/dashboard/app.test.ts](packages/loot-core/src/server/dashboard/app.test.ts)
- [packages/loot-core/src/server/dashboard/app.ts](packages/loot-core/src/server/dashboard/app.ts)
- [packages/loot-core/src/server/preferences/app.ts](packages/loot-core/src/server/preferences/app.ts)
- [packages/loot-core/src/types/models/dashboard.ts](packages/loot-core/src/types/models/dashboard.ts)
- [packages/loot-core/src/types/prefs.ts](packages/loot-core/src/types/prefs.ts)

</details>



The Preferences System in Actual Budget provides a comprehensive framework for managing user settings across different scopes, from application-wide configurations to device-specific preferences. This document explains how preferences are stored, accessed, and synchronized throughout the application.

## Overview

Actual Budget organizes preferences into several distinct categories, each with different storage mechanisms and synchronization behaviors. The system handles everything from UI customization settings to experimental feature flags.

## Preference Types

The codebase defines several types of preferences, each serving a different purpose:

### Data Flow Diagram

```mermaid
graph TD
    User["User Interface"] -->|"Triggers Actions"| Redux["Redux Slice (prefsSlice.ts)"]
    
    Redux -->|"send('preferences/save')"| SyncedPrefs["SyncedPrefs (DB Table: preferences)"]
    Redux -->|"send('save-prefs')"| MetadataPrefs["MetadataPrefs (metadata.json)"]
    Redux -->|"send('save-global-prefs')"| GlobalPrefs["GlobalPrefs (global-store.json)"]
    Redux -->|"send('save-server-prefs')"| ServerPrefs["ServerPrefs (Sync Server)"]
    
    SyncedPrefs -->|"Syncs via"| SyncSystem["Sync System (CRDT)"]
    MetadataPrefs -->|"Attached to"| BudgetFile["Budget File"]
    GlobalPrefs -->|"Platform Storage"| AsyncStorage["asyncStorage.ts"]
    
    subgraph "Logic Space (loot-core)"
        SyncedPrefs
        MetadataPrefs
        GlobalPrefs
        ServerPrefs
    end
```
Sources: [packages/loot-core/src/types/prefs.ts:1-179](), [packages/desktop-client/src/prefs/prefsSlice.ts:72-150]()

### Synced Preferences
Synced preferences are cross-device settings that synchronize automatically. They are stored in the SQLite `preferences` table [packages/loot-core/src/server/preferences/app.ts:68-77]().
- **Keys:** Defined in the `SyncedPrefs` type [packages/loot-core/src/types/prefs.ts:19-71]().
- **Examples:** `budgetType`, `dateFormat`, `numberFormat`, and feature flags prefixed with `flags.`.
- **Side Effects:** Updating formatting-related synced prefs triggers `resetFormulaPreferencesCache()` [packages/loot-core/src/server/preferences/app.ts:63-65]().

### Local Preferences
Local preferences are applicable to a single device and are stored in the browser's `localStorage` or equivalent platform storage [packages/loot-core/src/types/prefs.ts:93-108]().
- **Examples:** `sidebarWidth`, `ui.showClosedAccounts`, and `budget.collapsed` state.

### Metadata Preferences
Metadata preferences are stored in the `metadata.json` file along with the core database. These define budget-specific identity and sync state [packages/loot-core/src/types/prefs.ts:77-88]().
- **Examples:** `budgetName`, `cloudFileId`, `encryptKeyId`, and `lastSyncedTimestamp`.

### Global Preferences
Global preferences apply across all budgets and are stored in `global-store.json`. They are managed via `asyncStorage` [packages/loot-core/src/server/preferences/app.ts:79-143]().
- **Examples:** `theme`, `language`, `floatingSidebar`, and `documentDir` (Electron specific) [packages/loot-core/src/types/prefs.ts:114-144]().

### Server Preferences
Preferences stored on the sync server, typically for server-wide features like plugin enablement. These are updated via `save-server-prefs` [packages/loot-core/src/server/preferences/app.ts:26-26]().

## Feature Flag System

The Feature Flag system controls experimental features. Each flag is stored as a synced preference with the key `flags.${FeatureFlag}` [packages/loot-core/src/types/prefs.ts:66]().

### Feature Flag Architecture

```mermaid
flowchart TD
    subgraph "React Space"
        UI["ExperimentalFeatures.tsx"]
        Hook["useFeatureFlag.ts"]
        Toggle["FeatureToggle Component"]
    end

    subgraph "State & Storage"
        Redux["Redux (state.prefs.synced)"]
        DB["SQLite (preferences table)"]
    end

    UI -->|"Renders"| Toggle
    Toggle -->|"Calls"| setFlagPref["useSyncedPref setter"]
    setFlagPref -->|"Dispatch"| saveSyncedPrefs["saveSyncedPrefs (Redux Thunk)"]
    saveSyncedPrefs -->|"send('preferences/save')"| DB
    
    Hook -->|"useSyncedPref('flags.name')"| Redux
    Hook -->|"Fallback"| DEFAULT["DEFAULT_FEATURE_FLAG_STATE"]
```
Sources: [packages/desktop-client/src/hooks/useFeatureFlag.ts:1-27](), [packages/desktop-client/src/components/settings/Experimental.tsx:31-78]()

### Implementation
The `useFeatureFlag` hook reads from the synced preferences and falls back to a hardcoded `DEFAULT_FEATURE_FLAG_STATE` [packages/desktop-client/src/hooks/useFeatureFlag.ts:5-27]().

| Flag Name | Purpose | Source |
| :--- | :--- | :--- |
| `goalTemplatesEnabled` | Enables the goal templates engine | [packages/loot-core/src/types/prefs.ts:2]() |
| `formulaMode` | Enables Excel-style formula cards and rule formulas | [packages/loot-core/src/types/prefs.ts:5]() |
| `sankeyReport` | Enables the Sankey visualization report | [packages/loot-core/src/types/prefs.ts:11]() |
| `monteCarloReport` | Enables the Monte Carlo Analysis experimental report | [packages/loot-core/src/types/prefs.ts:14]() |

## Accessing and Saving Preferences

The application uses a handler system to bridge the UI (Client) and the Logic (Server/Backend) via the `prefsSlice` Redux module.

### Server-Side Handlers
The `PreferencesHandlers` in `loot-core` define the API for managing different preference types [packages/loot-core/src/server/preferences/app.ts:19-27]().

- `preferences/save`: Saves synced preferences to the database [packages/loot-core/src/server/preferences/app.ts:47-66]().
- `save-global-prefs`: Persists global settings to the platform's async storage [packages/loot-core/src/server/preferences/app.ts:79-143]().
- `load-global-prefs`: Retrieves all global settings from storage [packages/loot-core/src/server/preferences/app.ts:145-205]().

### Client-Side Hooks
Actual provides specific hooks for each preference scope:
- `useSyncedPref(prefName)`: Interacts with database-backed synced settings [packages/desktop-client/src/hooks/useSyncedPref.ts:12-29]().
- `useFeatureFlag(name)`: A wrapper around `useSyncedPref` for experimental toggles [packages/desktop-client/src/hooks/useFeatureFlag.ts:21-27]().
- `useServerPref(prefName)`: Interacts with server-side preferences [packages/desktop-client/src/components/settings/Experimental.tsx:95-95]().

## Preference Persistence Flow

When a user updates a synced preference (e.g., changing the number format):
1. The UI calls the setter provided by `useSyncedPref` [packages/desktop-client/src/hooks/useSyncedPref.ts:16-25]().
2. The hook dispatches the `saveSyncedPrefs` Redux thunk [packages/desktop-client/src/prefs/prefsSlice.ts:120-133]().
3. The thunk uses `send('preferences/save', ...)` to communicate with the backend [packages/desktop-client/src/prefs/prefsSlice.ts:125-128]().
4. The backend handler `saveSyncedPrefs` updates the SQLite `preferences` table [packages/loot-core/src/server/preferences/app.ts:58-61]().
5. If the preference is in `FORMULA_FORMAT_SYNCED_PREFS`, the formula cache is cleared [packages/loot-core/src/server/preferences/app.ts:63-65]().
6. The sync system eventually picks up the database change and propagates it to other devices via the CRDT layer.

Sources:
- [packages/loot-core/src/server/preferences/app.ts:31-66]()
- [packages/desktop-client/src/prefs/prefsSlice.ts:120-133]()
- [packages/desktop-client/src/hooks/useSyncedPref.ts:1-29]()

---

# Page: Currency & Number Formatting

# Currency & Number Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/accounts/Reconcile.test.tsx](packages/desktop-client/src/components/accounts/Reconcile.test.tsx)
- [packages/desktop-client/src/components/accounts/Reconcile.tsx](packages/desktop-client/src/components/accounts/Reconcile.tsx)
- [packages/desktop-client/src/components/settings/Currency.tsx](packages/desktop-client/src/components/settings/Currency.tsx)
- [packages/desktop-client/src/hooks/useFormat.ts](packages/desktop-client/src/hooks/useFormat.ts)
- [packages/loot-core/src/shared/arithmetic.test.ts](packages/loot-core/src/shared/arithmetic.test.ts)
- [packages/loot-core/src/shared/arithmetic.ts](packages/loot-core/src/shared/arithmetic.ts)
- [packages/loot-core/src/shared/currencies.ts](packages/loot-core/src/shared/currencies.ts)
- [packages/loot-core/src/shared/util.test.ts](packages/loot-core/src/shared/util.test.ts)
- [packages/loot-core/src/shared/util.ts](packages/loot-core/src/shared/util.ts)
- [upcoming-release-notes/add-uyu-currency.md](upcoming-release-notes/add-uyu-currency.md)
- [upcoming-release-notes/ils-currency-added.md](upcoming-release-notes/ils-currency-added.md)

</details>



This document covers the currency and number formatting system in Actual Budget, which handles the display and parsing of monetary amounts across 50 supported currencies with 6 distinct number formatting styles. The system provides bidirectional conversion between internal integer representations and user-facing formatted strings, arithmetic expression evaluation, and React hooks for reactive formatting.

For information about preference storage and synchronization of format settings, see [Preferences System](#7.2). For data model transformations involving currency values, see [Data Model Transformations](#7.4).

---

## Core Data Types

The system defines three distinct representations of monetary amounts, each serving a specific purpose in the data flow:

| Type | Description | Example | Usage |
|------|-------------|---------|-------|
| `Amount` | Floating-point number | `123.45` | Internal calculations, database storage as float |
| `IntegerAmount` | Integer with decimal removed | `12345` | Primary storage format, CRDT sync, prevents floating-point errors |
| `CurrencyAmount` | Formatted string | `"1,234.56"` or `"1.234,56"` | Display to user, respects locale settings |

**Sources:** [packages/loot-core/src/shared/util.ts:404-417]()

### Data Flow Diagram

The following diagram illustrates the relationship between these types and the functions that bridge them.

```mermaid
graph LR
    subgraph "Storage Layer"
        DB["DB[SQLite]<br/>IntegerAmount<br/>12345"]
    end
    
    subgraph "Processing Layer"
        AMT["Amount<br/>123.45<br/>float"]
    end
    
    subgraph "Presentation Layer"
        CURR["CurrencyAmount<br/>'123.45'<br/>string"]
        DISPLAY["Display<br/>'$123.45'<br/>with symbol"]
    end
    
    DB -->|"integerToAmount()"| AMT
    AMT -->|"amountToInteger()"| DB
    AMT -->|"amountToCurrency()"| CURR
    CURR -->|"currencyToAmount()"| AMT
    CURR -->|"currencyToInteger()"| DB
    CURR -->|"applyCurrencyStyling()"| DISPLAY
```

**Sources:** [packages/loot-core/src/shared/util.ts:525-539](), [packages/desktop-client/src/hooks/useFormat.ts:220-228]()

---

## Number Format System

Actual Budget supports six distinct number formats to accommodate international conventions for thousands separators and decimal markers:

| Format | Locale Reference | Thousands | Decimal | Example | Implementation |
|--------|------------------|-----------|---------|---------|----------------|
| `comma-dot` | en-US | `,` | `.` | `1,000.33` | `Intl.NumberFormat('en-US')` |
| `dot-comma` | de-DE | `.` | `,` | `1.000,33` | `Intl.NumberFormat('de-DE')` |
| `space-comma` | fr-FR | `\u202F` (NNBSP) | `,` | `1 000,33` | `Intl.NumberFormat('fr-FR')` |
| `apostrophe-dot` | de-CH | `'` / `\u2019` | `.` | `1'000.33` | `Intl.NumberFormat('de-CH')` |
| `comma-dot-in` | en-IN | `,` (lakhs/crores) | `.` | `12,34,567.89` | `Intl.NumberFormat('en-IN')` |

**Sources:** [packages/loot-core/src/shared/util.ts:264-283](), [packages/loot-core/src/shared/util.test.ts:96-104]()

### Format Configuration

The format system uses a global configuration object that is synchronized with user preferences:

```mermaid
graph TB
    subgraph "Configuration Flow"
        PREF["useSyncedPref<br/>'numberFormat'"]
        PARSE["parseNumberFormat()"]
        SET["setNumberFormat()"]
        GET["getNumberFormat()"]
    end
    
    subgraph "Global State"
        CONFIG["numberFormatConfig<br/>{format, hideFraction}"]
    end
    
    subgraph "Formatter"
        INTL["Intl.NumberFormat<br/>locale-based"]
        WRAPPER["formatter.format()<br/>handles -0 edge case"]
    end
    
    PREF --> PARSE
    PARSE --> SET
    SET --> CONFIG
    GET --> CONFIG
    CONFIG --> INTL
    INTL --> WRAPPER
```

**Sources:** [packages/loot-core/src/shared/util.ts:300-323](), [packages/loot-core/src/shared/util.ts:384-399]()

The `getNumberFormat()` function returns an object containing:
- `value`: The current format identifier.
- `thousandsSeparator`: Character for grouping digits.
- `decimalSeparator`: Character for decimal point.
- `formatter`: `Intl.NumberFormat` wrapper with `-0` handling.

**Sources:** [packages/loot-core/src/shared/util.ts:325-400]()

### Special Handling for Apostrophe Format
The Swiss apostrophe format requires special handling because users type a keyboard apostrophe (`U+0027`) but `Intl.NumberFormat` outputs a typographic right single quotation mark (`U+2019`). The parsing functions and `evalArithmetic` accept both characters.

**Sources:** [packages/loot-core/src/shared/util.test.ts:127-134](), [packages/loot-core/src/shared/arithmetic.ts:58](), [packages/loot-core/src/shared/arithmetic.test.ts:71-97]()

---

## Currency System

Actual Budget supports 50 currencies, including recent additions like Israeli New Shekel (ILS) and Uruguayan Peso (UYU). Each currency defines metadata for its display characteristics:

```typescript
type Currency = {
  code: string;           // ISO 4217 code (e.g., "USD", "EUR")
  symbol: string;         // Display symbol (e.g., "$", "€")
  name: string;           // Full name
  decimalPlaces: number;  // 0 for JPY/KRW/IRR, 2 for most others
  numberFormat: NumberFormats;  // Default format for this currency
  symbolFirst: boolean;   // Symbol before or after amount
};
```

**Sources:** [packages/loot-core/src/shared/currencies.ts:3-10](), [packages/desktop-client/src/components/settings/Currency.tsx:44-71]()

### Currency Examples

| Code | Name | Symbol | Decimal Places | Default Format | Symbol First |
|------|------|--------|----------------|---------------|--------------|
| USD | US Dollar | $ | 2 | comma-dot | true |
| EUR | Euro | € | 2 | dot-comma | false |
| JPY | Japanese Yen | ¥ | 0 | comma-dot | true |
| CHF | Swiss Franc | Fr. | 2 | apostrophe-dot | true |
| ILS | Israeli New Shekel | ₪ | 2 | comma-dot | true |
| UYU | Uruguayan Peso | $U | 2 | dot-comma | true |

**Sources:** [packages/loot-core/src/shared/currencies.ts:22-72]()

The currency list is stored as a constant array and accessed via `getCurrency(code)`, which returns the first currency (empty/"None") if the code is not found.

**Sources:** [packages/loot-core/src/shared/currencies.ts:74-76]()

---

## Conversion Function Reference

The following functions handle conversions between the data types:

```mermaid
graph TB
    subgraph "Type Universe"
        INT["IntegerAmount<br/>(12345)"]
        AMT["Amount<br/>(123.45)"]
        CURR["CurrencyAmount<br/>('123.45')"]
    end
    
    INT -->|"integerToAmount()<br/>/ 10^dp"| AMT
    INT -->|"integerToCurrency()<br/>format(n / 10^dp)"| CURR
    
    AMT -->|"amountToInteger()<br/>* 10^dp"| INT
    AMT -->|"amountToCurrency()<br/>format(n)"| CURR
    
    CURR -->|"currencyToAmount()<br/>parse string"| AMT
    CURR -->|"currencyToInteger()<br/>parse + * 10^dp"| INT
```

**Sources:** [packages/loot-core/src/shared/util.ts:443-539]()

### Primary Conversion Functions

- `integerToAmount(integerAmount, decimalPlaces=2)`: Divides by 10^decimalPlaces. [packages/loot-core/src/shared/util.ts:531-533]()
- `amountToInteger(amount, decimalPlaces=2)`: Multiplies and rounds to the nearest integer. [packages/loot-core/src/shared/util.ts:535-539]()
- `integerToCurrency(integerAmount, formatter, decimalPlaces=2)`: Formats an integer amount for display. [packages/loot-core/src/shared/util.ts:447-458]()
- `currencyToAmount(currencyAmount)`: Parses a formatted string to a floating-point number. [packages/loot-core/src/shared/util.ts:484-511]()

### Parsing Logic

The `currencyToAmount()` function implements intelligent parsing that:
1. Strips non-essential characters.
2. Identifies the decimal separator based on its position (last `.` or `,` that isn't a thousands separator).
3. Constructs a float from the integer and fractional parts.

**Sources:** [packages/loot-core/src/shared/util.ts:484-511]()

---

## Arithmetic Expression Evaluation

The system supports evaluating arithmetic expressions in amount fields, allowing users to enter calculations like `100+50-10`.

```mermaid
graph LR
    subgraph "Parser Pipeline"
        INPUT["User Input<br/>'100+50*2'"]
        PARSE["parse()"]
        AST["AST Node<br/>{op:'+',left:100,right:...}"]
        EVAL["evaluate()"]
        RESULT["Result<br/>200"]
    end
    
    INPUT --> PARSE
    PARSE --> AST
    AST --> EVAL
    EVAL --> RESULT
```

**Sources:** [packages/loot-core/src/shared/arithmetic.ts:123-149]()

### Parser Implementation

The parser is a recursive descent parser that handles operator precedence:
1. `parseAdditive`: Handles `+` and `-`. [packages/loot-core/src/shared/arithmetic.ts:111-118]()
2. `parseMultiplicative`: Handles `*` and `/`. [packages/loot-core/src/shared/arithmetic.ts:102-109]()
3. `parseExponent`: Handles `^` (right-associative). [packages/loot-core/src/shared/arithmetic.ts:94-100]()
4. `parseParens`: Handles grouping. [packages/loot-core/src/shared/arithmetic.ts:78-92]()
5. `parsePrimary`: Parses numeric values using `currencyToAmount`, making the evaluator aware of the current number format. [packages/loot-core/src/shared/arithmetic.ts:47-76]()

**Sources:** [packages/loot-core/src/shared/arithmetic.ts:120-121]()

---

## React Integration: useFormat Hook

The `useFormat()` hook provides reactive currency formatting tied to user preferences.

### Format Types

| Type | Description | Example |
|------|-------------|---------|
| `'financial'` | Standard currency display | `$1,234.56` |
| `'financial-with-sign'` | Always shows sign | `+$1,234.56` |
| `'financial-no-decimals'` | Hides decimal places | `$1,235` |
| `'number'` | Plain number | `1,234.56` |
| `'percentage'` | Adds % suffix | `12.5%` |

**Sources:** [packages/desktop-client/src/hooks/useFormat.ts:19-25](), [packages/desktop-client/src/hooks/useFormat.ts:42-108]()

### Currency Symbol Styling

The hook applies currency symbols with proper positioning and spacing using the `applyCurrencyStyling` function. It handles:
- Negative sign extraction.
- Symbol placement (before/after).
- Optional spacing using Narrow No-Break Space (`\u202F`).
- RTL support via Left-to-Right marks (`\u202A`, `\u202C`).

**Sources:** [packages/desktop-client/src/hooks/useFormat.ts:140-164]()

---

## UI Components

### Currency Settings

The `CurrencySettings` component allows users to configure:
- **Default Currency**: Changes the symbol and default number format. [packages/desktop-client/src/components/settings/Currency.tsx:147-155]()
- **Symbol Position**: Choose between "Before amount" and "After amount". [packages/desktop-client/src/components/settings/Currency.tsx:157-172]()
- **Spacing**: Toggle a space between the amount and the symbol. [packages/desktop-client/src/components/settings/Currency.tsx:174-197]()

**Sources:** [packages/desktop-client/src/components/settings/Currency.tsx:107-116]()

### Reconciliation Math

The reconciliation interface uses `useFormat` and `useSheetValue` to calculate and display differences. It allows users to input arithmetic expressions which are evaluated before being submitted to the reconciliation process.

**Sources:** [packages/desktop-client/src/components/accounts/Reconcile.tsx:40-54](), [packages/desktop-client/src/components/accounts/Reconcile.test.tsx:128-155]()

---

## Edge Cases

### Safe Number Bounds

To prevent floating-point precision errors during division, the system enforces bounds:
- `MAX_SAFE_NUMBER = 2^51 - 1`.
- `MIN_SAFE_NUMBER = -2^51 + 1`.

**Sources:** [packages/loot-core/src/shared/util.ts:419-441]()

### Negative Zero Handling

The formatter wrapper prevents `-0` display by checking the output of `Intl.NumberFormat` and converting it to `0`.

**Sources:** [packages/loot-core/src/shared/util.ts:387-392]()

---

# Page: Data Model Transformations

# Data Model Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/api/methods.test.ts](packages/api/methods.test.ts)
- [packages/api/methods.ts](packages/api/methods.ts)
- [packages/api/models.ts](packages/api/models.ts)
- [packages/desktop-client/e2e/data/ynab5-demo-budget.json](packages/desktop-client/e2e/data/ynab5-demo-budget.json)
- [packages/desktop-client/src/hooks/usePreviewTransactions.test.ts](packages/desktop-client/src/hooks/usePreviewTransactions.test.ts)
- [packages/desktop-client/src/hooks/usePreviewTransactions.ts](packages/desktop-client/src/hooks/usePreviewTransactions.ts)
- [packages/docs/docs/api/reference.md](packages/docs/docs/api/reference.md)
- [packages/loot-core/migrations/1783004650757_schedule_sort_order.sql](packages/loot-core/migrations/1783004650757_schedule_sort_order.sql)
- [packages/loot-core/src/server/api-models.ts](packages/loot-core/src/server/api-models.ts)
- [packages/loot-core/src/server/api.test.ts](packages/loot-core/src/server/api.test.ts)
- [packages/loot-core/src/server/api.ts](packages/loot-core/src/server/api.ts)
- [packages/loot-core/src/server/aql/schema/index.ts](packages/loot-core/src/server/aql/schema/index.ts)
- [packages/loot-core/src/server/budgetfiles/app.ts](packages/loot-core/src/server/budgetfiles/app.ts)
- [packages/loot-core/src/server/budgetfiles/backups.ts](packages/loot-core/src/server/budgetfiles/backups.ts)
- [packages/loot-core/src/server/db/index.test.ts](packages/loot-core/src/server/db/index.test.ts)
- [packages/loot-core/src/server/db/index.ts](packages/loot-core/src/server/db/index.ts)
- [packages/loot-core/src/server/db/types/index.ts](packages/loot-core/src/server/db/types/index.ts)
- [packages/loot-core/src/server/importers/ynab4.ts](packages/loot-core/src/server/importers/ynab4.ts)
- [packages/loot-core/src/server/importers/ynab5-types.ts](packages/loot-core/src/server/importers/ynab5-types.ts)
- [packages/loot-core/src/server/importers/ynab5.test.ts](packages/loot-core/src/server/importers/ynab5.test.ts)
- [packages/loot-core/src/server/importers/ynab5.ts](packages/loot-core/src/server/importers/ynab5.ts)
- [packages/loot-core/src/server/schedules/app.test.ts](packages/loot-core/src/server/schedules/app.test.ts)
- [packages/loot-core/src/server/schedules/app.ts](packages/loot-core/src/server/schedules/app.ts)
- [packages/loot-core/src/types/api-handlers.ts](packages/loot-core/src/types/api-handlers.ts)
- [packages/loot-core/src/types/models/schedule.ts](packages/loot-core/src/types/models/schedule.ts)

</details>



## Purpose and Scope

This document explains how Actual Budget transforms data between different representations as it flows through the system. The codebase maintains distinct internal (database) and external (API) representations of entities, with transformation functions that convert between these formats. This page covers:

- Entity model transformers (`toExternal`, `fromExternal`, `toDb`, `fromDb`)
- API model definitions and conversions
- Database model validation and serialization
- Bank sync data normalization
- Common transformation patterns

For information about the database schema and persistence layer, see [Database Layer & Operations](2.5). For API communication patterns, see [API Layer & Client Communication](2.2).

## System Architecture

The transformation layer sits between the database layer and the API/client layer, converting data representations as needed.

Title: Transformation Data Flow
```mermaid
graph TB
    subgraph "Client/API Layer"
        API["API Handlers<br/>(packages/loot-core/src/server/api.ts)"]
        APITypes["API Entity Types<br/>APIAccountEntity<br/>APICategoryEntity<br/>etc."]
    end
    
    subgraph "Transformation Layer"
        APIModels["API Models<br/>(packages/loot-core/src/server/api-models.ts)<br/>toExternal()<br/>fromExternal()"]
        ServerModels["Server Models<br/>(packages/loot-core/src/server/models.ts)<br/>toDb()<br/>fromDb()<br/>validate()"]
    end
    
    subgraph "Database Layer"
        DB["Database<br/>(packages/loot-core/src/server/db/index.ts)"]
        DBTypes["DB Entity Types<br/>DbAccount<br/>DbCategory<br/>etc."]
    end
    
    subgraph "External Sources"
        BankSync["Bank Sync<br/>(packages/loot-core/src/server/accounts/sync.ts)<br/>normalizeTransactions()"]
    end
    
    API --> APIModels
    APIModels --> ServerModels
    ServerModels --> DB
    BankSync --> ServerModels
    
    APITypes -.defines.-> API
    DBTypes -.defines.-> DB
```

**Sources:** [packages/loot-core/src/server/api-models.ts:1-242](), [packages/loot-core/src/server/api.ts:28-38](), [packages/loot-core/src/server/db/index.ts:1-55]()

## Core Transformation Pattern

All entity transformations follow a consistent bidirectional pattern with primary methods defined in `api-models.ts` [packages/loot-core/src/server/api-models.ts:20-43]().

| Method | Direction | Purpose |
|--------|-----------|---------|
| `toExternal()` | Internal → External | Converts database/internal format to API format for client consumption |
| `fromExternal()` | External → Internal | Converts API format to database/internal format for persistence |
| `toDb()` | Entity → Database | Converts entity objects to database row format using AQL schema |
| `fromDb()` | Database → Entity | Converts database rows to entity objects using AQL schema |

Title: Model Conversion Space Mapping
```mermaid
graph LR
    subgraph "External API Space"
        APIEntity["API Entity<br/>APIAccountEntity<br/>{ offbudget: true }"]
    end
    
    subgraph "Internal Entity Space"
        Entity["Entity Type<br/>AccountEntity<br/>{ offbudget: 1 }"]
    end
    
    subgraph "Database Space"
        DBRow["Database Row<br/>DbAccount<br/>{ offbudget: 1 }"]
    end
    
    APIEntity -->|"fromExternal()"| Entity
    Entity -->|"toExternal()"| APIEntity
    Entity -->|"toDb()"| DBRow
    DBRow -->|"fromDb()"| Entity
```

**Sources:** [packages/loot-core/src/server/api-models.ts:14-43](), [packages/loot-core/src/server/api-models.ts:52-73](), [packages/loot-core/src/server/db/index.ts:17-22]()

## Account Model Transformations

The account model demonstrates the primary transformation patterns, particularly boolean field conversions and balance handling.

### API Account Model

Title: Account Transformation Flow
```mermaid
graph TB
    subgraph "API Layer"
        APIAccount["APIAccountEntity<br/>id: string<br/>name: string<br/>offbudget?: boolean<br/>closed?: boolean<br/>balance_current?: number | null"]
    end
    
    subgraph "Model Layer"
        accountModel["accountModel<br/>(packages/loot-core/src/server/api-models.ts)"]
    end
    
    subgraph "Internal Layer"
        AccountEntity["AccountEntity<br/>id: string<br/>name: string<br/>offbudget: 0 | 1<br/>closed: 0 | 1<br/>balance_current?: number | null"]
    end
    
    APIAccount -->|"fromExternal()"| accountModel
    accountModel -->|"result"| AccountEntity
    AccountEntity -->|"toExternal()"| accountModel
    accountModel -->|"result"| APIAccount
```

**Key Transformations:**
- **Boolean Conversion**: External `boolean` values convert to internal `0` or `1` [packages/loot-core/src/server/api-models.ts:27-28]().
- **Field Preservation**: `id`, `name`, and `balance_current` pass through unchanged [packages/loot-core/src/server/api-models.ts:25-29]().
- **Optional Handling**: Only present fields are transformed in `fromExternal` [packages/loot-core/src/server/api-models.ts:35-40]().

**Sources:** [packages/loot-core/src/server/api-models.ts:14-43]()

## Category and Category Group Transformations

Category transformations include field name mapping in addition to boolean conversions.

### Field Name Mapping

| External API Field | Internal Database Field |
|-------------------|------------------------|
| `group_id` | `group` |
| `is_income` | `is_income` (boolean → 0/1) |
| `hidden` | `hidden` (boolean → 0/1) |

**Sources:** [packages/loot-core/src/server/api-models.ts:52-73]()

### Category Group with Nested Categories

The category group model recursively transforms nested category arrays [packages/loot-core/src/server/api-models.ts:91-92]().

```typescript
// packages/loot-core/src/server/api-models.ts:85-94
toExternal(group: CategoryGroupEntity): APICategoryGroupEntity {
  return {
    id: group.id,
    name: group.name,
    is_income: group.is_income ? true : false,
    hidden: group.hidden ? true : false,
    categories:
      group.categories?.map(cat => categoryModel.toExternal(cat)) || [],
  };
}
```

**Sources:** [packages/loot-core/src/server/api-models.ts:82-105]()

## Schedule Model Transformations

The schedule model is the most complex transformation, converting between a flattened API representation and an internal structure with a `_conditions` array [packages/loot-core/src/server/api-models.ts:218-243]().

### Condition Array Construction

The `fromExternal` method constructs the internal conditions array used by the rules engine:

```typescript
// packages/loot-core/src/server/api-models.ts:233-238
_conditions: [
  { op: 'is', field: 'payee', value: String(schedule.payee) },
  { op: 'is', field: 'account', value: String(schedule.account) },
  { op: 'isapprox', field: 'date', value: schedule.date },
  { op: schedule.amountOp, field: 'amount', value: amount },
],
```

**Sources:** [packages/loot-core/src/server/api-models.ts:186-244]()

## Schedule Condition Management

Schedules are backed by rules, and their transformation involves syncing conditions and actions. The function `updateActions` in `schedules/app.ts` ensures that if a schedule's amount condition is updated, any explicit "set amount" actions in the associated rule are also updated to match [packages/loot-core/src/server/schedules/app.ts:141-171]().

**Equality Checks:**
Complex conditions (like date recurrence patterns) are compared using `areConditionValuesEqual` to detect deep changes in objects or arrays [packages/loot-core/src/server/schedules/app.ts:54-89]().

**Sources:** [packages/loot-core/src/server/schedules/app.ts:54-171]()

## Importer Transformations

When importing data from external sources like YNAB, Actual performs specific normalization:

### YNAB5 Transformation
- **Amount Scaling**: YNAB uses a factor of 1000, while Actual uses 100. The `amountFromYnab` function divides YNAB amounts by 10 [packages/loot-core/src/server/importers/ynab5.ts:71-75]().
- **Frequency Mapping**: YNAB's string-based frequencies (e.g., `everyOtherWeek`) are mapped to Actual's `RecurConfig` structure [packages/loot-core/src/server/importers/ynab5.ts:108-168]().
- **Flag Mapping**: YNAB colors are mapped to specific hex codes or tag strings [packages/loot-core/src/server/importers/ynab5.ts:38-47]().

### YNAB4 Transformation
- **Master Category Mapping**: Maps YNAB4 "OUTFLOW" master categories to Actual category groups [packages/loot-core/src/server/importers/ynab4.ts:42-56]().
- **Transfer Resolution**: Generates UUIDs for transactions during the mapping phase to reliably resolve `transfer_id` links between accounts [packages/loot-core/src/server/importers/ynab4.ts:163-173]().

**Sources:** [packages/loot-core/src/server/importers/ynab5.ts:71-190](), [packages/loot-core/src/server/importers/ynab4.ts:14-225]()

## API Handler Usage Patterns

The API layer uses these models to ensure data sent from the `@actual-app/api` package is correctly prepared for the server core.

### withMutation Wrapper

All destructive API operations are wrapped in `withMutation` [packages/loot-core/src/server/api.ts:57-84](). This wrapper:
1. Disables undo tracking for the operation [packages/loot-core/src/server/api.ts:81]().
2. Captures the CRDT clock timestamp [packages/loot-core/src/server/api.ts:63]().
3. Executes the handler.
4. Detects which tables changed via `messages_crdt` [packages/loot-core/src/server/api.ts:66-69]().
5. Broadcasts a `sync-event` to other connected clients [packages/loot-core/src/server/api.ts:72-77]().

### Batching Transformations

The API supports batching budget updates to improve performance by grouping CRDT messages and database transactions [packages/loot-core/src/server/api.ts:129-150]().

```typescript
// packages/loot-core/src/server/api.ts:144-149
void batchMessages(() => {
  return new Promise((resolve, reject) => {
    batchPromise = { resolve, reject };
  });
});
```

**Sources:** [packages/loot-core/src/server/api.ts:57-84](), [packages/loot-core/src/server/api.ts:129-160](), [packages/api/methods.ts:118-125]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/accounts/Reconcile.test.tsx](packages/desktop-client/src/components/accounts/Reconcile.test.tsx)
- [packages/desktop-client/src/components/accounts/Reconcile.tsx](packages/desktop-client/src/components/accounts/Reconcile.tsx)
- [packages/desktop-client/src/components/common/TransferDirectionIcon.tsx](packages/desktop-client/src/components/common/TransferDirectionIcon.tsx)
- [packages/desktop-client/src/components/forms/LabeledCheckbox.tsx](packages/desktop-client/src/components/forms/LabeledCheckbox.tsx)
- [packages/desktop-client/src/components/select/DateSelect.tsx](packages/desktop-client/src/components/select/DateSelect.tsx)
- [packages/desktop-client/src/components/select/getFirstDayOfWeek.ts](packages/desktop-client/src/components/select/getFirstDayOfWeek.ts)
- [packages/desktop-client/src/components/settings/Currency.tsx](packages/desktop-client/src/components/settings/Currency.tsx)
- [packages/desktop-client/src/hooks/useFormat.ts](packages/desktop-client/src/hooks/useFormat.ts)
- [packages/docs/docs/transactions/transfers.md](packages/docs/docs/transactions/transfers.md)
- [packages/docs/static/img/transfers/transfers-sync-both-dates.png](packages/docs/static/img/transfers/transfers-sync-both-dates.png)
- [packages/loot-core/src/shared/arithmetic.test.ts](packages/loot-core/src/shared/arithmetic.test.ts)
- [packages/loot-core/src/shared/arithmetic.ts](packages/loot-core/src/shared/arithmetic.ts)
- [packages/loot-core/src/shared/currencies.ts](packages/loot-core/src/shared/currencies.ts)
- [packages/loot-core/src/shared/util.test.ts](packages/loot-core/src/shared/util.test.ts)
- [packages/loot-core/src/shared/util.ts](packages/loot-core/src/shared/util.ts)
- [upcoming-release-notes/add-uyu-currency.md](upcoming-release-notes/add-uyu-currency.md)
- [upcoming-release-notes/ils-currency-added.md](upcoming-release-notes/ils-currency-added.md)

</details>



This page documents the shared utility functions provided by the `loot-core` package. These functions handle common operations including currency formatting, number conversion, data manipulation, collection operations, and text processing. For information about currency configuration and preferences, see [Preferences System](#7.2). For data model conversions specific to entities, see [Data Model Transformations](#7.4).

## Number and Currency Type System

Actual Budget uses three distinct numeric representations to ensure precision and flexibility in financial calculations:

| Type | Description | Example | Usage Context |
|------|-------------|---------|---------------|
| `Amount` | Standard JavaScript number (floating point) | `123.45` | Internal calculations, display formatting |
| `IntegerAmount` | Amount multiplied by 10^decimalPlaces | `12345` | Database storage, CRDT messages, spreadsheet values |
| `CurrencyAmount` | Formatted string respecting number format | `"123.45"` or `"123,45"` | User input, display output |

**Sources:** [packages/loot-core/src/shared/util.ts:394-407]()

### Data Flow Diagram

The following diagram illustrates how values move between different numeric types through utility functions.

**Title: Numeric Data Flow**
```mermaid
graph TB
    subgraph "Type System"
        IA["IntegerAmount (e.g. 12345)"]
        A["Amount (e.g. 123.45)"]
        CA["CurrencyAmount (e.g. '123.45')"]
    end
    
    subgraph "Conversion Functions"
        ITA["integerToAmount()"]
        ATI["amountToInteger()"]
        ITC["integerToCurrency()"]
        CTA["currencyToAmount()"]
        CTI["currencyToInteger()"]
        ATC["amountToCurrency()"]
    end
    
    IA -->|"/ 10^dp"| ITA
    ITA --> A
    A -->|"* 10^dp"| ATI
    ATI --> IA
    
    IA -->|"format"| ITC
    ITC --> CA
    
    CA -->|"parse"| CTA
    CTA --> A
    
    CA -->|"parse + convert"| CTI
    CTI --> IA
    
    A -->|"format"| ATC
    ATC --> CA
```

**Sources:** [packages/loot-core/src/shared/util.ts:433-529](), [packages/desktop-client/src/hooks/useFormat.ts:220-280]()

### Number Format Configuration

The application supports several number format variants controlled by global configuration, primarily defined in `currencies.ts` and managed via `util.ts`.

**Title: Number Format Selection**
```mermaid
graph LR
    Config["numberFormatConfig<br/>{format, hideFraction}"]
    
    subgraph "Format Variants"
        CD["comma-dot (1,234.56)"]
        DC["dot-comma (1.234,56)"]
        SC["space-comma (1 234,56)"]
        AD["apostrophe-dot (1'234.56)"]
        CDI["comma-dot-in (1,23,456.78)"]
    end
    
    Config --> CD
    Config --> DC
    Config --> SC
    Config --> AD
    Config --> CDI
    
    GNF["getNumberFormat()"]
    SNF["setNumberFormat()"]
    PNF["parseNumberFormat()"]
    
    SNF -->|"updates"| Config
    Config -->|"reads"| GNF
    PNF -->|"validates and parses"| Config
    
    GNF -->|"returns"| Formatter["Intl.NumberFormat"]
    GNF -->|"returns"| Seps["thousandsSeparator / decimalSeparator"]
```

**Sources:** [packages/loot-core/src/shared/util.ts:259-390](), [packages/loot-core/src/shared/currencies.ts:22-70]()

The number format is configured globally using `setNumberFormat()` and retrieved via `getNumberFormat()`:

| Function | Parameters | Returns | Description |
|----------|------------|---------|-------------|
| `setNumberFormat()` | `{format, hideFraction}` | void | Updates global number format configuration [packages/loot-core/src/shared/util.ts:314-318]() |
| `getNumberFormat()` | `{format?, hideFraction?, decimalPlaces?}` | `{value, thousandsSeparator, decimalSeparator, formatter}` | Returns current format details and `Intl.NumberFormat` instance [packages/loot-core/src/shared/util.ts:320-390]() |
| `parseNumberFormat()` | `{format?, hideFraction?}` | `{format, hideFraction}` | Validates and normalizes format configuration [packages/loot-core/src/shared/util.ts:298-312]() |

## Currency Conversion Functions

### Core Conversion Operations

Utility functions handle the translation between raw strings and numeric types.

**Sources:** [packages/loot-core/src/shared/util.ts:433-573]()

#### `currencyToAmount(currencyAmount: string): Amount | null`
Parses a formatted currency string into a numeric amount, respecting the current number format configuration. It identifies the last decimal separator in the string and strips other non-numeric characters.
[packages/loot-core/src/shared/util.ts:474-496]()

#### `currencyToInteger(currencyAmount: CurrencyAmount): IntegerAmount | null`
Converts a formatted currency string directly to an integer amount by combining `currencyToAmount()` with `amountToInteger()`.
[packages/loot-core/src/shared/util.ts:498-503]()

#### `integerToCurrency(integerAmount: IntegerAmount, formatter?, decimalPlaces?): string`
Formats an integer amount as a currency string using the provided or default formatter. The `decimalPlaces` parameter determines the division factor (defaults to 2).
[packages/loot-core/src/shared/util.ts:437-446]()

#### `amountToInteger(amount: Amount, decimalPlaces?): IntegerAmount`
Converts an amount to an integer by multiplying by 10^decimalPlaces (default 2) and rounding.
[packages/loot-core/src/shared/util.ts:515-521]()

#### `looselyParseAmount(amount: string): number | null`
Parses currency amounts from external sources (bank imports) where the format is unknown. It ignores separators except for the final decimal marker, which must have 1-2 or 4-9 decimal places to avoid ambiguity.
[packages/loot-core/src/shared/util.ts:535-573]()

### Safe Number Validation
The `safeNumber()` function validates that a number is an integer and within the range `[-2^51+1, 2^51-1]`. This ensures that subsequent division operations for display remain accurate.
[packages/loot-core/src/shared/util.ts:409-431]()

## Arithmetic Expression Evaluation

The arithmetic module provides expression parsing and evaluation for calculator-like input in amount fields.

**Title: Arithmetic Parsing Architecture**
```mermaid
graph TB
    Input["User Input (e.g. '100 + 23.5 * 2')"]
    Parse["parse()"]
    AST["Abstract Syntax Tree"]
    Eval["evaluate()"]
    Result["Result (147)"]
    
    Input --> Parse
    Parse --> AST
    AST --> Eval
    Eval --> Result
    
    subgraph "Parser Precedence (High to Low)"
        PP["parsePrimary() - Numbers"]
        PPA["parseParens() - ()"]
        PE["parseExponent() - ^"]
        PM["parseMultiplicative() - * /"]
        PA["parseAdditive() - + -"]
        
        PP --> PPA
        PPA --> PE
        PE --> PM
        PM --> PA
    end
```

**Sources:** [packages/loot-core/src/shared/arithmetic.ts:1-171]()

### Expression Evaluation API

#### `evalArithmetic(expression: string, defaultValue?: number | null): number | null`
Evaluates an arithmetic expression string and returns the result. It strips whitespace, parses numbers according to the current format, and supports `+`, `-`, `*`, `/`, `^`.
[packages/loot-core/src/shared/arithmetic.ts:151-170]()

## Collection and Array Utilities

### Grouping and Partitioning

#### `groupBy<T>(data: T[], field: keyof T): Map<T[K], T[]>`
Groups array items by a field value into a `Map`.
[packages/loot-core/src/shared/util.ts:104-113]()

#### `groupById<T extends {id: string}>(data: T[]): Record<string, T>`
Creates a lookup object indexed by the `id` field.
[packages/loot-core/src/shared/util.ts:156-168]()

#### `partitionByField<T>(data: T[], field: keyof T): Map`
Partitions data by a field value into a `Map` of arrays.
[packages/loot-core/src/shared/util.ts:90-102]()

## Object Comparison and Diffing

### Change Detection Functions

#### `getChangedValues<T>(obj1: T, obj2: T): Partial<T> | null`
Compares two objects and returns an object containing only the fields that differ in `obj2`. It preserves the `id` field from `obj1` if present.
[packages/loot-core/src/shared/util.ts:11-32]()

#### `diffItems<T extends {id: string}>(items: T[], newItems: T[]): Diff<T>`
Compares two arrays of items and returns a structured diff containing `added`, `updated`, and `deleted` sets.
[packages/loot-core/src/shared/util.ts:128-154]()

#### `applyChanges<T extends {id: string}>(changes: Diff<T>, items: T[]): T[]`
Applies a diff to an array, returning a new array without mutating the input.
[packages/loot-core/src/shared/util.ts:56-88]()

## Map Utilities

#### `setIn(map: Map<string, unknown>, keys: string[], item: unknown): void`
Sets a value in a nested map structure, creating intermediate maps as needed.
[packages/loot-core/src/shared/util.ts:170-188]()

#### `getIn(map, keys): unknown`
Retrieves a value from a nested map structure by following a key path.
[packages/loot-core/src/shared/util.ts:190-200]()

## Usage Patterns

### Currency Formatting in UI Components

The `useFormat` hook wraps these utilities to provide reactive formatting based on user preferences and active currency settings.

**Sources:** [packages/desktop-client/src/hooks/useFormat.ts:110-287](), [packages/loot-core/src/shared/currencies.ts:74-80]()

#### Common Integration Pattern

**Title: UI Amount Editing Flow**
```mermaid
graph LR
    User["User Input '100+50'"]
    Input["Input Component"]
    FromEdit["UseFormatResult.fromEdit()"]
    Eval["evalArithmetic()"]
    Convert["amountToInteger()"]
    Reconcile["ReconcileMenu.onSubmit()"]
    
    User --> Input
    Input --> FromEdit
    FromEdit --> Eval
    Eval --> Convert
    Convert --> Reconcile
```

**Sources:** [packages/desktop-client/src/hooks/useFormat.ts:230-280](), [packages/desktop-client/src/components/accounts/Reconcile.tsx:155-169]()

---

# Page: Internationalization (i18n)

# Internationalization (i18n)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/workflows/autofix.yml](.github/workflows/autofix.yml)
- [.github/workflows/count-points.yml](.github/workflows/count-points.yml)
- [.github/workflows/crdt-version-check.yml](.github/workflows/crdt-version-check.yml)
- [.github/workflows/do-not-merge.yml](.github/workflows/do-not-merge.yml)
- [.github/workflows/i18n-string-extract-master.yml](.github/workflows/i18n-string-extract-master.yml)
- [.github/workflows/netlify-release.yml](.github/workflows/netlify-release.yml)
- [.github/workflows/publish-crdt.yml](.github/workflows/publish-crdt.yml)
- [.github/workflows/publish-npm-packages.yml](.github/workflows/publish-npm-packages.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [packages/desktop-client/src/i18n.test.ts](packages/desktop-client/src/i18n.test.ts)
- [packages/desktop-client/src/i18n.ts](packages/desktop-client/src/i18n.ts)
- [upcoming-release-notes/stale-time.md](upcoming-release-notes/stale-time.md)

</details>



Actual Budget implements internationalization using the `i18next` ecosystem, specifically leveraging `react-i18next` for UI integration and a community-driven translation workflow powered by Weblate. The system is designed to support natural language keys, where the English source text serves as the unique identifier for translation strings.

## i18n Core Implementation

The i18n system is initialized in the `desktop-client` package. It uses a dynamic backend to load translation files only when needed, reducing the initial bundle size.

### Initialization and Configuration

The system is configured in `packages/desktop-client/src/i18n.ts` [packages/desktop-client/src/i18n.ts:23-40](). Key configuration parameters include:
*   **`nsSeparator: false` and `keySeparator: false`**: These allow the use of natural language phrases (containing dots or colons) as keys [packages/desktop-client/src/i18n.ts:30-31]().
*   **`resourcesToBackend`**: A plugin that lazily loads locale JSON files from the `/locale/` directory [packages/desktop-client/src/i18n.ts:25]().
*   **`fallbackLng: false`**: The system does not use a standard i18next fallback because the keys themselves are the English strings, which are displayed if no translation exists [packages/desktop-client/src/i18n.ts:33]().

### Language Resolution Logic

The function `setI18NextLanguage` manages the active locale by attempting to match user preferences or system settings against `availableLanguages` [packages/desktop-client/src/i18n.ts:65-93]().

| Function | Responsibility |
| :--- | :--- |
| `resolveLanguage` | Recursively checks for language availability, handling region-code fallbacks (e.g., `uk-ZZ` to `uk`) and case sensitivity [packages/desktop-client/src/i18n.ts:42-63](). |
| `isLanguageAvailable` | Validates if a specific `.json` file exists in the `languages` manifest [packages/desktop-client/src/i18n.ts:13-14](). |
| `setI18NextLanguage` | Orchestrates the change by checking `navigator.languages` and calling `i18n.changeLanguage` [packages/desktop-client/src/i18n.ts:65-93](). |

### Translation Data Flow

This diagram illustrates how a request for a translated string flows from a React component through the i18n system to the localized JSON files.

**Code-to-Entity Mapping: i18n Resolution**
```mermaid
graph TD
    subgraph "React Space"
        Component["React Component"]
        UseTranslation["useTranslation Hook"]
    end

    subgraph "i18next Core"
        I18nInstance["i18n instance (i18n.ts)"]
        ResBackend["resourcesToBackend"]
    end

    subgraph "Filesystem / Data"
        LangManifest["languages.ts"]
        LocaleFiles["/locale/{lang}.json"]
    end

    Component -->|t('String')| UseTranslation
    UseTranslation --> I18nInstance
    I18nInstance -->|loadLanguage| ResBackend
    ResBackend -->|imports| LangManifest
    LangManifest -->|dynamic import| LocaleFiles
```
**Sources:** [packages/desktop-client/src/i18n.ts:1-25](), [packages/desktop-client/src/i18n.ts:42-63]()

---

## Translation Workflow & Weblate

Actual Budget utilizes a dedicated GitHub repository (`actualbudget/translations`) to manage locale files, which is synchronized with a Weblate instance.

### Automated String Extraction

The project uses a GitHub Action `i18n-string-extract-master.yml` to automatically extract new strings from the source code and push them to the translation repository.

**Extraction Workflow Steps:**
1.  **Lock Weblate**: The `wlc` (Weblate Command Line Client) locks the project to prevent concurrent edits [.github/workflows/i18n-string-extract-master.yml:48-53]().
2.  **Push Latest**: Any pending translations in Weblate are pushed to the VCS [.github/workflows/i18n-string-extract-master.yml:55-60]().
3.  **Generate Strings**: The command `yarn generate:i18n` is executed in the `actual` repository to scan the codebase and update `en.json` [.github/workflows/i18n-string-extract-master.yml:74]().
4.  **Sync to Translations Repo**: The updated `en.json` is committed to the `actualbudget/translations` repository [.github/workflows/i18n-string-extract-master.yml:82-88]().
5.  **Unlock Weblate**: The project is unlocked for community translators [.github/workflows/i18n-string-extract-master.yml:96-102]().

### Continuous Integration Diagram

The following diagram bridges the GitHub Actions workflow with the external Weblate service.

**System-to-Code Mapping: Weblate Sync Workflow**
```mermaid
sequenceDiagram
    participant GH as GitHub Action (i18n-string-extract-master.yml)
    participant Core as Actual Codebase (packages/desktop-client)
    participant TransRepo as Translations Repo (actualbudget/translations)
    participant WL as Weblate API (hosted.weblate.org)

    GH->>WL: wlc lock actualbudget/actual
    GH->>WL: wlc push (Sync WL -> VCS)
    GH->>Core: yarn generate:i18n
    Core-->>GH: Updated en.json (Source Strings)
    GH->>TransRepo: git commit & push en.json
    GH->>WL: wlc pull (Sync VCS -> WL)
    GH->>WL: wlc unlock
```
**Sources:** [.github/workflows/i18n-string-extract-master.yml:48-103]()

---

## Adding New Translatable Strings

Developers should not manually edit locale JSON files. Instead, they should wrap user-facing strings in the codebase using the provided i18n utilities.

### Usage in Components

The primary method for translating strings is the `useTranslation` hook from `react-i18next`.

```typescript
import { useTranslation } from 'react-i18next';

function MyComponent() {
  const { t } = useTranslation();
  return <div>{t('This is a translatable string')}</div>;
}
```

### Key Rules for Strings
1.  **Natural Language Keys**: Use the full English sentence as the key.
2.  **No Dynamic Keys**: Avoid `t(variable)`. The extraction tool cannot identify strings if the key is not a static literal.
3.  **Interpolation**: Use i18next interpolation for dynamic data: `t('Hello {{name}}', { name: 'User' })`.

### Testing i18n
The i18n logic is tested in `packages/desktop-client/src/i18n.test.ts`, ensuring that fallbacks to base languages and handling of region codes (like `pt-BR`) work as expected [packages/desktop-client/src/i18n.test.ts:26-89]().

**Sources:** [packages/desktop-client/src/i18n.ts:1-11](), [packages/desktop-client/src/i18n.test.ts:60-89](), [.github/workflows/i18n-string-extract-master.yml:69-78]()

---

# Page: Reports & Dashboard

# Reports & Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/index.html](packages/desktop-client/index.html)
- [packages/desktop-client/src/components/reports/ChooseGraph.tsx](packages/desktop-client/src/components/reports/ChooseGraph.tsx)
- [packages/desktop-client/src/components/reports/Overview.tsx](packages/desktop-client/src/components/reports/Overview.tsx)
- [packages/desktop-client/src/components/reports/ReportRouter.tsx](packages/desktop-client/src/components/reports/ReportRouter.tsx)
- [packages/desktop-client/src/components/reports/graphs/AreaGraph.tsx](packages/desktop-client/src/components/reports/graphs/AreaGraph.tsx)
- [packages/desktop-client/src/components/reports/graphs/BarGraph.tsx](packages/desktop-client/src/components/reports/graphs/BarGraph.tsx)
- [packages/desktop-client/src/components/reports/graphs/BarLineGraph.tsx](packages/desktop-client/src/components/reports/graphs/BarLineGraph.tsx)
- [packages/desktop-client/src/components/reports/graphs/DonutGraph.tsx](packages/desktop-client/src/components/reports/graphs/DonutGraph.tsx)
- [packages/desktop-client/src/components/reports/graphs/LineGraph.tsx](packages/desktop-client/src/components/reports/graphs/LineGraph.tsx)
- [packages/desktop-client/src/components/reports/graphs/NetWorthGraph.tsx](packages/desktop-client/src/components/reports/graphs/NetWorthGraph.tsx)
- [packages/desktop-client/src/components/reports/graphs/StackedBarGraph.tsx](packages/desktop-client/src/components/reports/graphs/StackedBarGraph.tsx)
- [packages/desktop-client/src/components/reports/graphs/showActivity.test.ts](packages/desktop-client/src/components/reports/graphs/showActivity.test.ts)
- [packages/desktop-client/src/components/reports/graphs/showActivity.ts](packages/desktop-client/src/components/reports/graphs/showActivity.ts)
- [packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTable.tsx](packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTable.tsx)
- [packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableHeader.tsx](packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableHeader.tsx)
- [packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableList.tsx](packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableList.tsx)
- [packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableRow.tsx](packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableRow.tsx)
- [packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableTotals.tsx](packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableTotals.tsx)
- [packages/desktop-client/src/components/reports/spreadsheets/calculateLegend.ts](packages/desktop-client/src/components/reports/spreadsheets/calculateLegend.ts)
- [packages/desktop-client/src/components/settings/Experimental.tsx](packages/desktop-client/src/components/settings/Experimental.tsx)
- [packages/desktop-client/src/hooks/useFeatureFlag.ts](packages/desktop-client/src/hooks/useFeatureFlag.ts)
- [packages/loot-core/src/server/dashboard/app.test.ts](packages/loot-core/src/server/dashboard/app.test.ts)
- [packages/loot-core/src/server/dashboard/app.ts](packages/loot-core/src/server/dashboard/app.ts)
- [packages/loot-core/src/types/models/dashboard.ts](packages/loot-core/src/types/models/dashboard.ts)
- [packages/loot-core/src/types/prefs.ts](packages/loot-core/src/types/prefs.ts)

</details>



Actual Budget provides a robust reporting and visualization system designed to give users deep insights into their financial health. This system is composed of a highly customizable dashboard and a flexible reporting engine that supports both standard financial statements and user-defined custom reports.

The reporting architecture relies on a specialized spreadsheet data layer that executes complex queries against the SQLite database using Actual Query Language (AQL) to generate time-series and grouped data for visualization.

## Dashboard & Widget System

The Dashboard is the primary entry point for financial overview, featuring a customizable grid layout. It uses `react-grid-layout` to allow users to arrange, resize, and configure various "cards" or widgets [packages/desktop-client/src/components/reports/Overview.tsx:4-5]().

*   **Customizable Layout**: Users can create multiple dashboard pages and arrange widgets in a responsive grid. The system calculates layouts for both `desktop` and `mobile` breakpoints [packages/desktop-client/src/components/reports/Overview.tsx:191-207]().
*   **Widget Types**: Supports standard report cards (Net Worth, Cash Flow), specialized cards (Age of Money, Balance Forecast), and utility cards like `MarkdownCard` or `FormulaCard` [packages/desktop-client/src/components/reports/Overview.tsx:57-71]().
*   **Data Persistence**: Dashboard configurations and widget positions are managed via specialized mutations such as `useUpdateDashboardWidgetsMutation` [packages/desktop-client/src/components/reports/Overview.tsx:44-50]().

For details, see [Dashboard & Widget System](#8.1).

## Built-in Reports

Actual includes a suite of standard financial reports that provide immediate value without configuration. These reports are often accessible as full-page views or as summarized cards on the dashboard.

| Report | Purpose |
| :--- | :--- |
| **Net Worth** | Tracks total assets vs. liabilities over time [packages/desktop-client/src/components/reports/graphs/NetWorthGraph.tsx:48-98](). |
| **Cash Flow** | Visualizes income vs. expenses [packages/desktop-client/src/components/reports/reports/CashFlowCard.tsx:1-10](). |
| **Spending** | Breaks down expenditures by category or group [packages/desktop-client/src/components/reports/reports/SpendingCard.tsx:1-10](). |
| **Age of Money** | Calculates how long money stays in your accounts before being spent [packages/desktop-client/src/components/reports/reports/AgeOfMoneyCard.tsx:1-10](). |
| **Balance Forecast** | Projects future account balances based on scheduled transactions [packages/desktop-client/src/components/reports/reports/BalanceForecastCard.tsx:1-10](). |
| **Sankey** | Visualizes the flow of money from income sources through categories [packages/desktop-client/src/components/reports/reports/SankeyCard.tsx:1-10](). |
| **Monte Carlo** | Experimental analysis for retirement and long-term projection [packages/desktop-client/src/components/reports/reports/monte-carlo/MonteCarloCard.tsx:1-10](). |

Many of these reports are currently governed by feature flags in `FeatureFlag` type [packages/loot-core/src/types/prefs.ts:1-15]() and managed via the `useFeatureFlag` hook [packages/desktop-client/src/hooks/useFeatureFlag.ts:21-27]().

For details, see [Built-in Reports](#8.2).

## Custom Reports & Data Visualization

The Custom Report builder allows users to create bespoke visualizations by selecting specific date ranges, filtering by categories/accounts, and choosing different grouping methods.

*   **Flexible Querying**: Reports can be grouped by Category, Group, Payee, Account, or Interval [packages/desktop-client/src/components/reports/ChooseGraph.tsx:25-26]().
*   **Visualization Engine**: The `ChooseGraph` component acts as a factory for various graph types including `BarGraph`, `LineGraph`, `DonutGraph`, `AreaGraph`, and `StackedBarGraph` [packages/desktop-client/src/components/reports/ChooseGraph.tsx:102-188]().
*   **Tabular Data**: Includes a `ReportTable` for detailed row-by-row analysis of report data [packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTable.tsx:1-20]().
*   **Interactive Drilldown**: Graphs support "show activity" functionality, allowing users to click a data point to see the underlying transactions [packages/desktop-client/src/components/reports/graphs/showActivity.ts:1-20]().

For details, see [Custom Reports & Data Visualization](#8.3).

## System Architecture Diagrams

### Data Flow: From Database to Visualization
The following diagram illustrates how the reporting system bridges the gap between raw SQLite data and the React UI components.

```mermaid
graph TD
    subgraph "Data Layer (loot-core)"
        [sqlite_db] --> [AQL_Engine]
        [dashboard_schema] --> [DashboardHandlers]
    end

    subgraph "Logic Layer (desktop-client)"
        [useReports_Hook] --> [CustomSpreadsheet]
        [useFeatureFlag] --> [ExperimentalFeatures]
    end

    subgraph "UI Layer (React)"
        [ReportRouter] --> [Overview_Dashboard]
        [Overview_Dashboard] --> [ChooseGraph_Factory]
        [ChooseGraph_Factory] --> [Recharts_Components]
    end

    [AQL_Engine] -- "Raw Data" --> [CustomSpreadsheet]
    [CustomSpreadsheet] -- "Transformed Data" --> [ChooseGraph_Factory]
    [DashboardHandlers] -- "Layout State" --> [Overview_Dashboard]
```
**Sources:** [packages/desktop-client/src/components/reports/ReportRouter.tsx:35-271](), [packages/desktop-client/src/components/reports/ChooseGraph.tsx:102-213](), [packages/loot-core/src/server/dashboard/app.ts:1-50]()

### Reporting State Management
This diagram shows how user configurations (filters, dates, graph types) and feature flags are managed.

```mermaid
graph LR
    subgraph "Persistence (loot-core)"
        [MetadataPrefs]
        [SyncedPrefs]
        [ServerPrefs]
    end

    subgraph "Hooks (desktop-client)"
        [useSyncedPref] --> [useFeatureFlag]
        [useReports] --> [ReportState]
    end

    subgraph "Components"
        [Experimental.tsx] -- "Toggle Flags" --> [useSyncedPref]
        [ReportRouter] -- "Route Params" --> [useReports]
        [Overview.tsx] -- "Widget Meta" --> [DashboardPageEntity]
    end
```
**Sources:** [packages/loot-core/src/types/prefs.ts:1-179](), [packages/desktop-client/src/hooks/useFeatureFlag.ts:21-27](), [packages/desktop-client/src/components/settings/Experimental.tsx:153-225]()

## Technical Components Reference

| Component/File | Role |
| :--- | :--- |
| `Overview.tsx` | Main dashboard controller; manages `react-grid-layout` and widget mapping [packages/desktop-client/src/components/reports/Overview.tsx:111-207](). |
| `ChooseGraph.tsx` | Component factory that renders the appropriate chart based on `graphType` [packages/desktop-client/src/components/reports/ChooseGraph.tsx:102-213](). |
| `ReportRouter.tsx` | Handles navigation between different report types and dashboard IDs [packages/desktop-client/src/components/reports/ReportRouter.tsx:35-271](). |
| `NetWorthGraph.tsx` | Specialized implementation for Net Worth visualization using Recharts `Area` [packages/desktop-client/src/components/reports/graphs/NetWorthGraph.tsx:238-255](). |
| `ReportTableRow.tsx` | Renders individual rows in the `ReportTable`, including average calculations and drilldown links [packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableRow.tsx:48-96](). |
| `prefs.ts` | Defines `FeatureFlag` and `SyncedPrefs` used to enable/disable specific reports [packages/loot-core/src/types/prefs.ts:1-71](). |

**Sources:**
- [packages/desktop-client/src/components/reports/Overview.tsx]()
- [packages/desktop-client/src/components/reports/ChooseGraph.tsx]()
- [packages/desktop-client/src/components/reports/ReportRouter.tsx]()
- [packages/desktop-client/src/components/reports/graphs/NetWorthGraph.tsx]()
- [packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableRow.tsx]()
- [packages/loot-core/src/types/prefs.ts]()

---

# Page: Dashboard & Widget System

# Dashboard & Widget System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/reports/FormulaResult.tsx](packages/desktop-client/src/components/reports/FormulaResult.tsx)
- [packages/desktop-client/src/components/reports/Overview.tsx](packages/desktop-client/src/components/reports/Overview.tsx)
- [packages/desktop-client/src/components/reports/ReportCard.tsx](packages/desktop-client/src/components/reports/ReportCard.tsx)
- [packages/desktop-client/src/components/reports/ReportRouter.tsx](packages/desktop-client/src/components/reports/ReportRouter.tsx)
- [packages/desktop-client/src/components/reports/SummaryNumber.tsx](packages/desktop-client/src/components/reports/SummaryNumber.tsx)
- [packages/desktop-client/src/components/reports/graphs/CalendarGraph.tsx](packages/desktop-client/src/components/reports/graphs/CalendarGraph.tsx)
- [packages/desktop-client/src/components/reports/graphs/CashFlowGraph.tsx](packages/desktop-client/src/components/reports/graphs/CashFlowGraph.tsx)
- [packages/desktop-client/src/components/reports/reports/CalendarCard.tsx](packages/desktop-client/src/components/reports/reports/CalendarCard.tsx)
- [packages/desktop-client/src/components/reports/reports/CashFlowCard.tsx](packages/desktop-client/src/components/reports/reports/CashFlowCard.tsx)
- [packages/desktop-client/src/components/reports/reports/FormulaCard.tsx](packages/desktop-client/src/components/reports/reports/FormulaCard.tsx)
- [packages/desktop-client/src/components/reports/reports/NetWorthCard.tsx](packages/desktop-client/src/components/reports/reports/NetWorthCard.tsx)
- [packages/desktop-client/src/components/reports/reports/SummaryCard.tsx](packages/desktop-client/src/components/reports/reports/SummaryCard.tsx)
- [packages/desktop-client/src/components/reports/spreadsheets/calendar-spreadsheet.ts](packages/desktop-client/src/components/reports/spreadsheets/calendar-spreadsheet.ts)
- [packages/desktop-client/src/components/reports/spreadsheets/cash-flow-spreadsheet.tsx](packages/desktop-client/src/components/reports/spreadsheets/cash-flow-spreadsheet.tsx)
- [packages/desktop-client/src/components/reports/spreadsheets/net-worth-spreadsheet.ts](packages/desktop-client/src/components/reports/spreadsheets/net-worth-spreadsheet.ts)
- [packages/desktop-client/src/components/reports/spreadsheets/summary-spreadsheet.ts](packages/desktop-client/src/components/reports/spreadsheets/summary-spreadsheet.ts)
- [packages/desktop-client/src/components/settings/Experimental.tsx](packages/desktop-client/src/components/settings/Experimental.tsx)
- [packages/desktop-client/src/hooks/useFeatureFlag.ts](packages/desktop-client/src/hooks/useFeatureFlag.ts)
- [packages/loot-core/src/server/dashboard/app.test.ts](packages/loot-core/src/server/dashboard/app.test.ts)
- [packages/loot-core/src/server/dashboard/app.ts](packages/loot-core/src/server/dashboard/app.ts)
- [packages/loot-core/src/types/models/dashboard.ts](packages/loot-core/src/types/models/dashboard.ts)
- [packages/loot-core/src/types/prefs.ts](packages/loot-core/src/types/prefs.ts)

</details>



The Dashboard & Widget System provides a customizable, grid-based interface for visualizing financial data. It allows users to create multiple dashboard pages, arrange various types of widgets (cards) in a flexible layout, and import/export dashboard configurations.

## System Architecture

The dashboard is built on a client-server architecture where the layout and widget configurations are persisted in the SQLite database, while the UI is rendered using a responsive grid system.

### Data Flow & Persistence

1.  **Storage**: Dashboard pages and widgets are stored in the `dashboard_pages` and `dashboard` tables respectively [packages/loot-core/src/server/dashboard/app.ts:110-111]().
2.  **API Layer**: The frontend communicates with the backend via handlers defined in the dashboard server app [packages/loot-core/src/server/dashboard/app.ts:6-6]().
3.  **State Management**: Dashboard data is fetched using custom hooks like `useDashboardPages` and `useDashboardPageWidgets` [packages/desktop-client/src/components/reports/Overview.tsx:29-31](), which interface with the underlying query system via Redux and React Query mutations [packages/desktop-client/src/components/reports/Overview.tsx:44-50]().

### Component Relationship

The following diagram illustrates the relationship between UI components and the underlying data entities.

**Dashboard Entity Mapping**
```mermaid
graph TD
    subgraph "UI Space (React Components)"
        Overview["Overview.tsx"]
        DashboardHeader["DashboardHeader.tsx"]
        ReportCard["ReportCard.tsx"]
        WidgetCard["e.g., NetWorthCard.tsx"]
    end

    subgraph "Code Entity Space (Models & Handlers)"
        DPE["DashboardPageEntity"]
        DWE["DashboardWidgetEntity"]
        Handler["dashboard/app.ts"]
        DB["SQLite: dashboard table"]
    end

    Overview -->|renders| DashboardHeader
    Overview -->|maps widgets to| ReportCard
    ReportCard -->|wraps| WidgetCard
    
    Overview -.->|uses| DPE
    Overview -.->|uses| DWE
    
    DWE -->|persisted via| Handler
    Handler -->|writes to| DB
```
Sources: [packages/desktop-client/src/components/reports/Overview.tsx:108-112](), [packages/loot-core/src/types/models/dashboard.ts:5-22](), [packages/loot-core/src/server/dashboard/app.ts:8-13]()

## Grid Layout System

The dashboard uses `react-grid-layout` to manage a 12-column grid [packages/desktop-client/src/components/reports/Overview.tsx:4-5]().

### Layout Logic
-   **Desktop**: Widgets have specific `x`, `y`, `width`, and `height` properties [packages/loot-core/src/types/models/dashboard.ts:31-34]().
-   **Mobile**: The layout is linearized. The system sorts widgets by their desktop coordinates (top-to-bottom, then left-to-right) and stacks them vertically with a fixed width of 1 [packages/desktop-client/src/components/reports/Overview.tsx:160-189]().
-   **Constraints**: Widgets have minimum dimensions defined by type. For example, `sankey-card` requires a minimum height of 3, while `formula-card` can be as small as 1x1 [packages/desktop-client/src/components/reports/Overview.tsx:80-106]().

## Widget Types

Widgets are defined as `AbstractWidget` entities with a `meta` field containing type-specific configuration [packages/loot-core/src/types/models/dashboard.ts:24-37]().

| Widget Type | Purpose | Key Meta Properties |
| :--- | :--- | :--- |
| `net-worth-card` | Visualizes net worth over time | `conditions`, `timeFrame`, `mode` (trend/stacked) |
| `cash-flow-card` | Tracks income vs expenses | `conditions`, `showBalance` |
| `spending-card` | Analyzes spending patterns | `compare`, `mode` (average/budget/month) |
| `budget-analysis-card` | Compares budgeted vs actual | `graphType`, `balanceOnly`, `showHiddenCategories` |
| `formula-card` | Displays custom spreadsheet results | `formula`, `queries` |
| `markdown-card` | Displays formatted text/notes | `content`, `text_align` |
| `custom-report` | Links to a user-defined report | `id` (reference to custom report entity) |
| `calendar-card` | Visualizes daily transaction volume | `conditions`, `timeFrame` |
| `monte-carlo-card` | Financial independence simulations | `pots`, `withdrawalStrategy`, `returnModel` |

Sources: [packages/loot-core/src/types/models/dashboard.ts:39-264](), [packages/loot-core/src/server/dashboard/app.ts:31-49]()

### Implementation Detail: Spreadsheet Integration
Widgets retrieve data by invoking specialized spreadsheet functions that perform AQL queries.
- **Cash Flow**: Uses `simpleCashFlow` or `cash-flow-by-date` to aggregate transactions filtered by `RuleConditionEntity` [packages/desktop-client/src/components/reports/spreadsheets/cash-flow-spreadsheet.tsx:18-30]().
- **Net Worth**: Uses `createSpreadsheet` to calculate historical balances per account, including a lookback period to establish a starting balance [packages/desktop-client/src/components/reports/spreadsheets/net-worth-spreadsheet.ts:22-44]().
- **Calendar**: Uses `calendarSpreadsheet` to group transaction amounts by day [packages/desktop-client/src/components/reports/reports/CalendarCard.tsx:87-93]().

## Dashboard Operations

### Mutations
The system uses several asynchronous mutations to modify the dashboard state:
-   `addDashboardWidget`: Calculates the next available `x`/`y` position if not provided by checking the `x + width` boundary of existing widgets [packages/loot-core/src/server/dashboard/app.ts:189-213]().
-   `updateDashboard`: Batch updates multiple widgets (typically used after a drag-and-drop operation) by comparing current DB state to avoid redundant writes [packages/loot-core/src/server/dashboard/app.ts:143-161]().
-   `resetDashboard`: Clears current widgets and restores the `DEFAULT_DASHBOARD_STATE` [packages/loot-core/src/server/dashboard/app.ts:169-187]().
-   `copyDashboardWidget`: Duplicates a widget to a different `dashboard_page_id` [packages/loot-core/src/server/dashboard/app.ts:227-236]().

### Import / Export
Dashboards can be exported as JSON objects.
-   **Structure**: An `ExportImportDashboard` contains a version number and an array of `ExportImportDashboardWidget` entities [packages/loot-core/src/types/models/dashboard.ts:273-277]().
-   **Validation**: The `exportModel.validate` function ensures that all required fields (`x`, `y`, `width`, `height`, `type`) are present and that coordinates are integers [packages/loot-core/src/server/dashboard/app.ts:52-105]().

## Experimental Features
Certain widget types or report views are guarded by feature flags defined in `FeatureFlag` [packages/loot-core/src/types/prefs.ts:1-14](). These are managed via `useFeatureFlag` [packages/desktop-client/src/hooks/useFeatureFlag.ts:21-27]() and can be toggled in the Experimental Settings [packages/desktop-client/src/components/settings/Experimental.tsx:153-225]().

**Feature Flag Integration**
```mermaid
graph LR
    subgraph "Settings UI"
        ET["Experimental.tsx"]
        Toggle["FeatureToggle"]
    end

    subgraph "Logic"
        UFF["useFeatureFlag.ts"]
        USP["useSyncedPref"]
    end

    subgraph "Dashboard"
        RR["ReportRouter.tsx"]
        OV["Overview.tsx"]
    end

    ET --> Toggle
    Toggle --> USP
    UFF --> USP
    RR --> UFF
    OV --> UFF
    
    RR -->|Conditional Route| Sankey["Sankey Report"]
    OV -->|Conditional Widget| AM["Age of Money Card"]
```
Sources: [packages/desktop-client/src/hooks/useFeatureFlag.ts:22-28](), [packages/desktop-client/src/components/reports/ReportRouter.tsx:36-40](), [packages/desktop-client/src/components/reports/Overview.tsx:117-121](), [packages/loot-core/src/types/prefs.ts:1-14]()

---

# Page: Built-in Reports

# Built-in Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/e2e/reports.test.ts-snapshots/Reports-balance-forecast-loads-balance-forecast-report-with-monthly-granularity-1-chromium-linux.png](packages/desktop-client/e2e/reports.test.ts-snapshots/Reports-balance-forecast-loads-balance-forecast-report-with-monthly-granularity-1-chromium-linux.png)
- [packages/desktop-client/e2e/reports.test.ts-snapshots/Reports-balance-forecast-loads-balance-forecast-report-with-monthly-granularity-2-chromium-linux.png](packages/desktop-client/e2e/reports.test.ts-snapshots/Reports-balance-forecast-loads-balance-forecast-report-with-monthly-granularity-2-chromium-linux.png)
- [packages/desktop-client/e2e/reports.test.ts-snapshots/Reports-balance-forecast-loads-balance-forecast-report-with-monthly-granularity-3-chromium-linux.png](packages/desktop-client/e2e/reports.test.ts-snapshots/Reports-balance-forecast-loads-balance-forecast-report-with-monthly-granularity-3-chromium-linux.png)
- [packages/desktop-client/e2e/reports.test.ts-snapshots/Reports-balance-forecast-switches-to-daily-granularity-1-chromium-linux.png](packages/desktop-client/e2e/reports.test.ts-snapshots/Reports-balance-forecast-switches-to-daily-granularity-1-chromium-linux.png)
- [packages/desktop-client/e2e/reports.test.ts-snapshots/Reports-balance-forecast-switches-to-daily-granularity-2-chromium-linux.png](packages/desktop-client/e2e/reports.test.ts-snapshots/Reports-balance-forecast-switches-to-daily-granularity-2-chromium-linux.png)
- [packages/desktop-client/e2e/reports.test.ts-snapshots/Reports-balance-forecast-switches-to-daily-granularity-3-chromium-linux.png](packages/desktop-client/e2e/reports.test.ts-snapshots/Reports-balance-forecast-switches-to-daily-granularity-3-chromium-linux.png)
- [packages/desktop-client/src/components/reports/DateRange.tsx](packages/desktop-client/src/components/reports/DateRange.tsx)
- [packages/desktop-client/src/components/reports/Header.tsx](packages/desktop-client/src/components/reports/Header.tsx)
- [packages/desktop-client/src/components/reports/chart-theme.ts](packages/desktop-client/src/components/reports/chart-theme.ts)
- [packages/desktop-client/src/components/reports/graphs/BudgetAnalysisGraph.test.tsx](packages/desktop-client/src/components/reports/graphs/BudgetAnalysisGraph.test.tsx)
- [packages/desktop-client/src/components/reports/graphs/BudgetAnalysisGraph.tsx](packages/desktop-client/src/components/reports/graphs/BudgetAnalysisGraph.tsx)
- [packages/desktop-client/src/components/reports/graphs/CrossoverGraph.tsx](packages/desktop-client/src/components/reports/graphs/CrossoverGraph.tsx)
- [packages/desktop-client/src/components/reports/graphs/SankeyGraph.tsx](packages/desktop-client/src/components/reports/graphs/SankeyGraph.tsx)
- [packages/desktop-client/src/components/reports/graphs/SpendingGraph.tsx](packages/desktop-client/src/components/reports/graphs/SpendingGraph.tsx)
- [packages/desktop-client/src/components/reports/reports/BalanceForecast.tsx](packages/desktop-client/src/components/reports/reports/BalanceForecast.tsx)
- [packages/desktop-client/src/components/reports/reports/BalanceForecastCard.tsx](packages/desktop-client/src/components/reports/reports/BalanceForecastCard.tsx)
- [packages/desktop-client/src/components/reports/reports/BudgetAnalysis.tsx](packages/desktop-client/src/components/reports/reports/BudgetAnalysis.tsx)
- [packages/desktop-client/src/components/reports/reports/BudgetAnalysisCard.tsx](packages/desktop-client/src/components/reports/reports/BudgetAnalysisCard.tsx)
- [packages/desktop-client/src/components/reports/reports/Calendar.tsx](packages/desktop-client/src/components/reports/reports/Calendar.tsx)
- [packages/desktop-client/src/components/reports/reports/CashFlow.tsx](packages/desktop-client/src/components/reports/reports/CashFlow.tsx)
- [packages/desktop-client/src/components/reports/reports/Crossover.tsx](packages/desktop-client/src/components/reports/reports/Crossover.tsx)
- [packages/desktop-client/src/components/reports/reports/CrossoverCard.tsx](packages/desktop-client/src/components/reports/reports/CrossoverCard.tsx)
- [packages/desktop-client/src/components/reports/reports/NetWorth.tsx](packages/desktop-client/src/components/reports/reports/NetWorth.tsx)
- [packages/desktop-client/src/components/reports/reports/Sankey.tsx](packages/desktop-client/src/components/reports/reports/Sankey.tsx)
- [packages/desktop-client/src/components/reports/reports/SankeyCard.tsx](packages/desktop-client/src/components/reports/reports/SankeyCard.tsx)
- [packages/desktop-client/src/components/reports/reports/Spending.tsx](packages/desktop-client/src/components/reports/reports/Spending.tsx)
- [packages/desktop-client/src/components/reports/reports/SpendingCard.tsx](packages/desktop-client/src/components/reports/reports/SpendingCard.tsx)
- [packages/desktop-client/src/components/reports/reports/Summary.tsx](packages/desktop-client/src/components/reports/reports/Summary.tsx)
- [packages/desktop-client/src/components/reports/reports/balanceForecastChartData.test.ts](packages/desktop-client/src/components/reports/reports/balanceForecastChartData.test.ts)
- [packages/desktop-client/src/components/reports/reports/balanceForecastChartData.ts](packages/desktop-client/src/components/reports/reports/balanceForecastChartData.ts)
- [packages/desktop-client/src/components/reports/spreadsheets/budget-analysis-export.test.ts](packages/desktop-client/src/components/reports/spreadsheets/budget-analysis-export.test.ts)
- [packages/desktop-client/src/components/reports/spreadsheets/budget-analysis-export.ts](packages/desktop-client/src/components/reports/spreadsheets/budget-analysis-export.ts)
- [packages/desktop-client/src/components/reports/spreadsheets/budget-analysis-spreadsheet.test.ts](packages/desktop-client/src/components/reports/spreadsheets/budget-analysis-spreadsheet.test.ts)
- [packages/desktop-client/src/components/reports/spreadsheets/budget-analysis-spreadsheet.ts](packages/desktop-client/src/components/reports/spreadsheets/budget-analysis-spreadsheet.ts)
- [packages/desktop-client/src/components/reports/spreadsheets/budgetDataQuery.test.ts](packages/desktop-client/src/components/reports/spreadsheets/budgetDataQuery.test.ts)
- [packages/desktop-client/src/components/reports/spreadsheets/budgetDataQuery.ts](packages/desktop-client/src/components/reports/spreadsheets/budgetDataQuery.ts)
- [packages/desktop-client/src/components/reports/spreadsheets/crossover-spreadsheet.ts](packages/desktop-client/src/components/reports/spreadsheets/crossover-spreadsheet.ts)
- [packages/desktop-client/src/components/reports/spreadsheets/sankey-spreadsheet.test.ts](packages/desktop-client/src/components/reports/spreadsheets/sankey-spreadsheet.test.ts)
- [packages/desktop-client/src/components/reports/spreadsheets/sankey-spreadsheet.ts](packages/desktop-client/src/components/reports/spreadsheets/sankey-spreadsheet.ts)
- [packages/desktop-client/src/components/reports/spreadsheets/spending-spreadsheet.test.ts](packages/desktop-client/src/components/reports/spreadsheets/spending-spreadsheet.test.ts)
- [packages/desktop-client/src/components/reports/spreadsheets/spending-spreadsheet.ts](packages/desktop-client/src/components/reports/spreadsheets/spending-spreadsheet.ts)
- [packages/desktop-client/src/components/reports/util.ts](packages/desktop-client/src/components/reports/util.ts)
- [upcoming-release-notes/8523.md](upcoming-release-notes/8523.md)

</details>



Actual Budget provides a suite of standard reports designed to visualize financial health, track spending patterns, and forecast future balances. These reports are integrated into the dashboard as widgets and available as full-page views.

The reporting system relies on a spreadsheet-like data layer where React components subscribe to asynchronous data fetchers (spreadsheets) that execute complex AQL (Actual Query Language) queries against the local SQLite database.

## Architecture Overview

Built-in reports follow a consistent structural pattern:
1.  **UI Component**: A page component (e.g., `Spending.tsx`) manages the state of filters and date ranges [packages/desktop-client/src/components/reports/reports/Spending.tsx:57-69]().
2.  **Spreadsheet Logic**: A specialized function (e.g., `createSpendingSpreadsheet`) defines how data is fetched and transformed [packages/desktop-client/src/components/reports/spreadsheets/spending-spreadsheet.ts:70-77]().
3.  **Data Hook**: The `useReport` hook executes the spreadsheet logic and provides the resulting data to the UI [packages/desktop-client/src/components/reports/useReport.ts]().
4.  **Visualization**: A graph component (e.g., `SpendingGraph.tsx`) renders the data using `recharts` [packages/desktop-client/src/components/reports/graphs/SpendingGraph.tsx:157-164]().

### Natural Language to Code Mapping

| Concept | Code Entity | File |
| :--- | :--- | :--- |
| Data Fetcher | `useReport` | [packages/desktop-client/src/components/reports/useReport.ts]() |
| Spending Logic | `createSpendingSpreadsheet` | [packages/desktop-client/src/components/reports/spreadsheets/spending-spreadsheet.ts:70-77]() |
| AQL Execution | `aqlQuery` | [packages/desktop-client/src/queries/aqlQuery.ts]() |
| Date Utils | `monthUtils` | [packages/core/src/shared/months.ts]() |

### Data Flow Diagram

```mermaid
graph TD
    subgraph "UI Layer"
        Component["Report Component (e.g. NetWorth.tsx)"]
        Hook["useReport Hook"]
    end

    subgraph "Data Transformation"
        Spreadsheet["Spreadsheet Logic (e.g. net-worth-spreadsheet.ts)"]
        AQL["AQL Query Builder (q)"]
    end

    subgraph "Core Process"
        Connection["Client Connection (send)"]
        SQLite[("SQLite DB (loot-core)")]
    end

    Component --> Hook
    Hook --> Spreadsheet
    Spreadsheet --> AQL
    AQL --> Connection
    Connection -- "get-earliest-transaction" --> SQLite
    SQLite -- "Data Rows" --> Spreadsheet
    Spreadsheet -- "Formatted Data" --> Component
```
**Sources:** [packages/desktop-client/src/components/reports/useReport.ts](), [packages/desktop-client/src/components/reports/spreadsheets/spending-spreadsheet.ts:89-92](), [packages/desktop-client/src/components/reports/reports/NetWorth.tsx:127-152](), [packages/desktop-client/src/components/reports/spreadsheets/spending-spreadsheet.ts:1-3]()

---

## Standard Report Types

### 1. Net Worth
Calculates the total value of assets minus liabilities over time.
-   **Implementation**: Uses `netWorthSpreadsheet` to query account balances at specific intervals (Daily, Weekly, Monthly, Yearly) [packages/desktop-client/src/components/reports/reports/NetWorth.tsx:105-107]().
-   **Data Flow**: Queries the `transactions` table, grouping by account and date to calculate cumulative balances [packages/desktop-client/src/components/reports/spreadsheets/net-worth-spreadsheet.ts]().
-   **Features**: Supports "Trend" (line) and "Stacked" (area) views [packages/desktop-client/src/components/reports/reports/NetWorth.tsx:108-110]().

### 2. Cash Flow
Visualizes income vs. expenses within a selected timeframe.
-   **Logic**: `cashFlowByDate` queries total inflows and outflows [packages/desktop-client/src/components/reports/reports/CashFlow.tsx:32-32]().
-   **Granularity**: Automatically switches to a "concise" view if the date range exceeds 3 months [packages/desktop-client/src/components/reports/reports/CashFlow.tsx:101-107]().

### 3. Spending
Analyzes spending patterns compared to previous periods, averages, or budgets.
-   **Spreadsheet**: `createSpendingSpreadsheet` calculates daily cumulative spending [packages/desktop-client/src/components/reports/spreadsheets/spending-spreadsheet.ts:70-83]().
-   **Budget Integration**: It can pull data from `zero_budgets` (Envelope) or `reflect_budgets` (Tracking) to show "Budgeted" lines [packages/desktop-client/src/components/reports/spreadsheets/spending-spreadsheet.ts:195-196]().
-   **Comparison Modes**: `single-month`, `average`, or `budget` [packages/desktop-client/src/components/reports/reports/Spending.tsx:110-110]().

### 4. Sankey
A flow diagram showing how money moves from income sources through categories to final expenses.
-   **Data Layers**: Organizes data into layers: `IncomePayee`, `IncomeCategory`, `Account`, `Budget`, `CategoryGroup`, and `Category` [packages/desktop-client/src/components/reports/spreadsheets/sankey-spreadsheet.ts:120-128]().
-   **Transformation**: Uses `buildSankeyData` to convert raw transaction/budget rows into nodes and links for the `SankeyGraph` [packages/desktop-client/src/components/reports/spreadsheets/sankey-spreadsheet.ts:208-215]().

### 5. Crossover (FIRE Report)
Calculates the point where investment income (based on Safe Withdrawal Rate) "crosses over" and covers expenses.
-   **Key Parameters**: `safeWithdrawalRate` (default 4%), `estimatedReturn`, and `expectedContribution` [packages/desktop-client/src/components/reports/reports/Crossover.tsx:108-113]().
-   **Projection**: Uses Hampel, Median, or Mean projection types to forecast future net worth and expenses [packages/desktop-client/src/components/reports/reports/Crossover.tsx:114-116]().
-   **Logic**: `createCrossoverSpreadsheet` performs mathematical modeling to determine years to retirement [packages/desktop-client/src/components/reports/spreadsheets/crossover-spreadsheet.ts]().

### 6. Calendar
Displays transactions and scheduled items in a traditional calendar grid.
-   **Implementation**: `calendarSpreadsheet` fetches transactions and schedules for a specific date range [packages/desktop-client/src/components/reports/reports/Calendar.tsx:181-188]().
-   **Interaction**: Selecting a day filters the transaction list shown below the calendar [packages/desktop-client/src/components/reports/reports/Calendar.tsx:139-155]().

### 7. Balance Forecast
Predicts future account balances based on current balances and upcoming scheduled transactions.
-   **Data Processing**: `balanceForecastChartData.ts` processes current balances and iterates through future dates, applying schedule occurrences to project the trend [packages/desktop-client/src/components/reports/reports/balanceForecastChartData.ts]().

### 8. Summary
Provides a high-level aggregate of financial data, supporting sum or percentage calculations.
-   **Implementation**: Uses `summarySpreadsheet` to calculate totals based on custom filters [packages/desktop-client/src/components/reports/reports/Summary.tsx:116-134]().
-   **Modes**: Supports simple sums or percentage-based comparisons (dividend/divisor) [packages/desktop-client/src/components/reports/reports/Summary.tsx:101-107]().

### 9. Age of Money (Experimental)
The "Monte Carlo Analysis" and related age of money concepts are typically found in experimental or specific analysis views like `BudgetAnalysis.tsx` [packages/desktop-client/src/components/reports/reports/BudgetAnalysis.tsx]().

---

## Technical Details

### Filter System
Most reports utilize `useRuleConditionFilters` to allow users to filter data by category, account, payee, or date [packages/desktop-client/src/hooks/useRuleConditionFilters.ts](). These filters are converted into AQL filters via the `make-filters-from-conditions` worker command [packages/desktop-client/src/components/reports/spreadsheets/spending-spreadsheet.ts:108-110]().

### Time Range Calculation
The `calculateTimeRange` utility handles various time frame modes:
-   `full`: All available history.
-   `sliding-window`: A fixed window (e.g., last 6 months) that moves with the current date.
-   `static`: A fixed start and end date.
-   `yearToDate` / `lastMonth`: Preset relative ranges.

**Sources:** [packages/desktop-client/src/components/reports/reportRanges.ts:22-29]()

### Report Logic Mapping

```mermaid
classDiagram
    class ReportComponent {
        +state conditions
        +state timeFrame
        +onSaveWidget()
    }
    class SpreadsheetLogic {
        +createSpreadsheet(params)
        +run(spreadsheet, setData)
    }
    class AQLQueryBuilder {
        +table: string
        +filter(conditions)
        +select(fields)
    }
    
    ReportComponent --> SpreadsheetLogic : initializes
    SpreadsheetLogic --> AQLQueryBuilder : executes via send()
    AQLQueryBuilder ..> SQLite : queries transactions/budgets
```
**Sources:** [packages/desktop-client/src/components/reports/reports/Spending.tsx:151-164](), [packages/desktop-client/src/components/reports/spreadsheets/spending-spreadsheet.ts:115-135](), [packages/desktop-client/src/queries/aqlQuery.ts]()

### Dashboard Integration
Reports are persisted as `DashboardWidget` entities. The `meta` field of the widget stores the report configuration, including filters, selected accounts, and visualization preferences [packages/desktop-client/src/components/reports/reports/Spending.tsx:177-188](). Components like `SpendingCard` and `CrossoverCard` provide a compact preview of these reports on the dashboard [packages/desktop-client/src/components/reports/reports/SpendingCard.tsx:35-40](), [packages/desktop-client/src/components/reports/reports/CrossoverCard.tsx:38-44]().

**Sources:**
- Spending: [packages/desktop-client/src/components/reports/reports/Spending.tsx]()
- Spending Spreadsheet: [packages/desktop-client/src/components/reports/spreadsheets/spending-spreadsheet.ts]()
- Net Worth: [packages/desktop-client/src/components/reports/reports/NetWorth.tsx]()
- Cash Flow: [packages/desktop-client/src/components/reports/reports/CashFlow.tsx]()
- Crossover: [packages/desktop-client/src/components/reports/reports/Crossover.tsx]()
- Sankey: [packages/desktop-client/src/components/reports/spreadsheets/sankey-spreadsheet.ts]()
- Calendar: [packages/desktop-client/src/components/reports/reports/Calendar.tsx]()
- Summary: [packages/desktop-client/src/components/reports/reports/Summary.tsx]()
- Report Ranges: [packages/desktop-client/src/components/reports/reportRanges.ts]()

---

# Page: Custom Reports & Data Visualization

# Custom Reports & Data Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/index.html](packages/desktop-client/index.html)
- [packages/desktop-client/src/components/reports/CategorySelector.tsx](packages/desktop-client/src/components/reports/CategorySelector.tsx)
- [packages/desktop-client/src/components/reports/ChooseGraph.tsx](packages/desktop-client/src/components/reports/ChooseGraph.tsx)
- [packages/desktop-client/src/components/reports/GraphButton.tsx](packages/desktop-client/src/components/reports/GraphButton.tsx)
- [packages/desktop-client/src/components/reports/ReportOptions.ts](packages/desktop-client/src/components/reports/ReportOptions.ts)
- [packages/desktop-client/src/components/reports/ReportSidebar.tsx](packages/desktop-client/src/components/reports/ReportSidebar.tsx)
- [packages/desktop-client/src/components/reports/ReportSummary.tsx](packages/desktop-client/src/components/reports/ReportSummary.tsx)
- [packages/desktop-client/src/components/reports/SaveReport.tsx](packages/desktop-client/src/components/reports/SaveReport.tsx)
- [packages/desktop-client/src/components/reports/SaveReportChoose.tsx](packages/desktop-client/src/components/reports/SaveReportChoose.tsx)
- [packages/desktop-client/src/components/reports/SaveReportDelete.tsx](packages/desktop-client/src/components/reports/SaveReportDelete.tsx)
- [packages/desktop-client/src/components/reports/SaveReportMenu.tsx](packages/desktop-client/src/components/reports/SaveReportMenu.tsx)
- [packages/desktop-client/src/components/reports/SaveReportName.tsx](packages/desktop-client/src/components/reports/SaveReportName.tsx)
- [packages/desktop-client/src/components/reports/disabledList.ts](packages/desktop-client/src/components/reports/disabledList.ts)
- [packages/desktop-client/src/components/reports/getLiveRange.ts](packages/desktop-client/src/components/reports/getLiveRange.ts)
- [packages/desktop-client/src/components/reports/graphs/AreaGraph.tsx](packages/desktop-client/src/components/reports/graphs/AreaGraph.tsx)
- [packages/desktop-client/src/components/reports/graphs/BarGraph.tsx](packages/desktop-client/src/components/reports/graphs/BarGraph.tsx)
- [packages/desktop-client/src/components/reports/graphs/BarLineGraph.tsx](packages/desktop-client/src/components/reports/graphs/BarLineGraph.tsx)
- [packages/desktop-client/src/components/reports/graphs/DonutGraph.tsx](packages/desktop-client/src/components/reports/graphs/DonutGraph.tsx)
- [packages/desktop-client/src/components/reports/graphs/LineGraph.tsx](packages/desktop-client/src/components/reports/graphs/LineGraph.tsx)
- [packages/desktop-client/src/components/reports/graphs/NetWorthGraph.tsx](packages/desktop-client/src/components/reports/graphs/NetWorthGraph.tsx)
- [packages/desktop-client/src/components/reports/graphs/StackedBarGraph.tsx](packages/desktop-client/src/components/reports/graphs/StackedBarGraph.tsx)
- [packages/desktop-client/src/components/reports/graphs/showActivity.test.ts](packages/desktop-client/src/components/reports/graphs/showActivity.test.ts)
- [packages/desktop-client/src/components/reports/graphs/showActivity.ts](packages/desktop-client/src/components/reports/graphs/showActivity.ts)
- [packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTable.tsx](packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTable.tsx)
- [packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableHeader.tsx](packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableHeader.tsx)
- [packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableList.tsx](packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableList.tsx)
- [packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableRow.tsx](packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableRow.tsx)
- [packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableTotals.tsx](packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTableTotals.tsx)
- [packages/desktop-client/src/components/reports/reportRanges.test.ts](packages/desktop-client/src/components/reports/reportRanges.test.ts)
- [packages/desktop-client/src/components/reports/reportRanges.ts](packages/desktop-client/src/components/reports/reportRanges.ts)
- [packages/desktop-client/src/components/reports/reports/CustomReport.tsx](packages/desktop-client/src/components/reports/reports/CustomReport.tsx)
- [packages/desktop-client/src/components/reports/reports/CustomReportListCards.tsx](packages/desktop-client/src/components/reports/reports/CustomReportListCards.tsx)
- [packages/desktop-client/src/components/reports/reports/GetCardData.tsx](packages/desktop-client/src/components/reports/reports/GetCardData.tsx)
- [packages/desktop-client/src/components/reports/spreadsheets/calculateLegend.ts](packages/desktop-client/src/components/reports/spreadsheets/calculateLegend.ts)
- [packages/desktop-client/src/components/reports/spreadsheets/custom-spreadsheet.ts](packages/desktop-client/src/components/reports/spreadsheets/custom-spreadsheet.ts)
- [packages/desktop-client/src/components/reports/spreadsheets/grouped-spreadsheet.ts](packages/desktop-client/src/components/reports/spreadsheets/grouped-spreadsheet.ts)
- [packages/desktop-client/src/components/reports/spreadsheets/makeQuery.ts](packages/desktop-client/src/components/reports/spreadsheets/makeQuery.ts)
- [packages/desktop-client/src/components/reports/spreadsheets/recalculate.ts](packages/desktop-client/src/components/reports/spreadsheets/recalculate.ts)
- [packages/loot-core/src/server/reports/app.ts](packages/loot-core/src/server/reports/app.ts)
- [packages/loot-core/src/shared/months.ts](packages/loot-core/src/shared/months.ts)
- [packages/loot-core/src/types/models/reports.ts](packages/loot-core/src/types/models/reports.ts)

</details>



Actual Budget provides a robust custom report builder that allows users to create, save, and visualize financial data through a flexible spreadsheet-like data layer and various graphical representations. The system is designed to handle complex filtering, multiple grouping levels, and various time-interval aggregations.

## Custom Report Architecture

The reporting system follows a unidirectional data flow where report configurations (stored in SQLite) drive the generation of specialized "spreadsheets." These spreadsheets execute Actual Query Language (AQL) queries to fetch and aggregate transaction data.

### Data Flow Diagram

The following diagram illustrates the flow from a user's configuration in the `CustomReport` UI to the rendered visualization.

```mermaid
graph TD
    subgraph "UI Layer (React)"
        CR["CustomReport.tsx"]
        RSB["ReportSidebar.tsx"]
        CG["ChooseGraph.tsx"]
    end

    subgraph "Data Layer"
        UR["useReport hook"]
        CS["custom-spreadsheet.ts"]
        GS["grouped-spreadsheet.ts"]
        FSQD["fetchSpreadsheetQueryData"]
    end

    subgraph "Core / Backend"
        AQL["AQL Executor"]
        DB[("SQLite: custom_reports")]
    end

    RSB -->|Updates State| CR
    CR -->|Config| UR
    UR -->|Params| CS
    CS -->|Calls| FSQD
    FSQD -->|Query| AQL
    AQL -->|Results| GS
    GS -->|Aggregated Data| CR
    CR -->|Data| CG
    CG -->|Render| Graphs["Bar, Line, Donut, etc."]
    
    CR -.->|Save/Load| DB
```

**Sources:** [packages/desktop-client/src/components/reports/reports/CustomReport.tsx:1-135](), [packages/desktop-client/src/components/reports/spreadsheets/custom-spreadsheet.ts:63-95](), [packages/desktop-client/src/components/reports/spreadsheets/fetchSpreadsheetQueryData.ts:1-50]()

## Report Configuration & Storage

Custom reports are persisted in the `custom_reports` table. The schema defines the visual and logical parameters of a report.

### Data Model: `CustomReportEntity`
The entity includes fields for both data selection and UI preferences:
- `graphType`: Determines the visualization (e.g., `BarGraph`, `LineGraph`, `DonutGraph`, `StackedBarGraph`, `AreaGraph`, `TableGraph`) [packages/desktop-client/src/components/reports/ReportOptions.ts:32-32]().
- `balanceType`: The financial metric (e.g., `Payment`, `Deposit`, `Net`, `Budgeted`) [packages/desktop-client/src/components/reports/ReportOptions.ts:37-56]().
- `groupBy`: Primary dimension (e.g., `Category`, `Group`, `Payee`, `Account`, `Interval`) [packages/desktop-client/src/components/reports/ReportOptions.ts:58-65]().
- `interval`: Time aggregation level (`Daily`, `Weekly`, `Monthly`, `Yearly`) [packages/desktop-client/src/components/reports/ReportOptions.ts:224-253]().
- `conditions`: A JSON array of filters following the standard Rules engine format [packages/desktop-client/src/components/reports/ReportOptions.ts:33-33]().

**Sources:** [packages/desktop-client/src/components/reports/ReportOptions.ts:13-35](), [packages/loot-core/src/types/models/reports.ts:1-50]()

## The Spreadsheet Data Layer

Actual uses a "spreadsheet" abstraction to manage report data. This layer handles the complexities of date ranges, category mappings, and empty interval padding.

### Key Functions
- `createCustomSpreadsheet`: The entry point for custom report data generation. It initializes the query process based on the `CustomReportEntity` [packages/desktop-client/src/components/reports/spreadsheets/custom-spreadsheet.ts:63-83]().
- `fetchSpreadsheetQueryData`: Orchestrates the fetching of asset and debt data from the backend using AQL [packages/desktop-client/src/components/reports/spreadsheets/custom-spreadsheet.ts:120-132]().
- `recalculate`: Performs final aggregations and calculations for totals (Net, Assets, Debts) across the dataset [packages/desktop-client/src/components/reports/spreadsheets/recalculate.ts:1-20]().

### Date Range Management
The system supports both "Static" (fixed dates) and "Live" (sliding window) ranges.
- `calculateTimeRange`: Determines the start and end strings based on modes like `full`, `sliding-window`, `lastMonth`, or `yearToDate` [packages/desktop-client/src/components/reports/reportRanges.ts:208-270]().
- `getLiveRange`: Resolves named ranges (e.g., "Last 6 months") into actual date strings at runtime [packages/desktop-client/src/components/reports/getLiveRange.ts:1-30]().
- `validateStart` / `validateEnd`: Ensures the selected dates are within the bounds of the budget's transaction history [packages/desktop-client/src/components/reports/reportRanges.ts:5-87]().

**Sources:** [packages/desktop-client/src/components/reports/reportRanges.ts:5-270](), [packages/desktop-client/src/components/reports/spreadsheets/custom-spreadsheet.ts:149-160]()

## Data Visualization Components

The `ChooseGraph` component acts as a router, selecting the appropriate Recharts-based component based on the `graphType` property [packages/desktop-client/src/components/reports/ChooseGraph.tsx:102-212]().

### Graph Types and Implementation

| Graph Type | Component | Key Features |
| :--- | :--- | :--- |
| **Bar** | `BarGraph` | Supports single-dimension comparisons with custom labels and drill-down navigation [packages/desktop-client/src/components/reports/graphs/BarGraph.tsx:209-245](). |
| **Stacked Bar** | `StackedBarGraph` | Visualizes components of a total over time intervals using `stackOffset="sign"` [packages/desktop-client/src/components/reports/graphs/StackedBarGraph.tsx:196-245](). |
| **Line** | `LineGraph` | Used for trend analysis; supports trend line overlays and privacy filtering [packages/desktop-client/src/components/reports/graphs/LineGraph.tsx:1-50](). |
| **Area** | `AreaGraph` | Visualizes cumulative totals or volume over time [packages/desktop-client/src/components/reports/graphs/AreaGraph.tsx:1-50](). |
| **Donut** | `DonutGraph` | Displays proportions; supports a "two-ring" mode for `CategoryGroup` grouping using `chartInnerRadius` and `chartOuterRadius` calculations [packages/desktop-client/src/components/reports/graphs/DonutGraph.tsx:48-61](). |
| **Table** | `ReportTable` | A spreadsheet-style view of the data with collapsible rows and interval columns [packages/desktop-client/src/components/reports/graphs/tableGraph/ReportTable.tsx:191-210](). |

### Entity Association Diagram

This diagram bridges the UI component names to the underlying data structures and query logic.

```mermaid
classDiagram
    class CustomReportUI {
        +CustomReport()
        +ReportSidebar()
        +ChooseGraph()
    }
    class SpreadsheetLayer {
        +createCustomSpreadsheet()
        +createGroupedSpreadsheet()
        +fetchSpreadsheetQueryData()
    }
    class BackendAPI {
        +send("make-filters-from-conditions")
        +send("get-earliest-transaction")
    }
    class SQLite_Schema {
        +custom_reports table
        +transactions table
    }

    CustomReportUI --> SpreadsheetLayer : uses
    SpreadsheetLayer --> BackendAPI : invokes via send()
    BackendAPI --> SQLite_Schema : queries
```

**Sources:** [packages/desktop-client/src/components/reports/reports/CustomReport.tsx:119-135](), [packages/desktop-client/src/components/reports/spreadsheets/custom-spreadsheet.ts:112-120](), [packages/desktop-client/src/components/reports/reports/CustomReportListCards.tsx:87-99]()

## Report Saving and Lifecycle

The `SaveReportMenu` provides the interface for persisting modifications to existing reports or creating new ones [packages/desktop-client/src/components/reports/SaveReportMenu.tsx:1-40]().

1. **Session State**: While editing, changes are temporarily stored in `sessionStorage` via `setSessionReport` to prevent data loss on accidental navigation [packages/desktop-client/src/components/reports/setSessionReport.ts:1-15](). The `CustomReportInner` component initializes state from session storage if available [packages/desktop-client/src/components/reports/reports/CustomReport.tsx:180-189]().
2. **Persistence**: When the user clicks "Save," the `useUpdateReportMutation` (via React Query) sends a request to the backend [packages/desktop-client/src/components/reports/reports/CustomReportListCards.tsx:101-130]().
3. **Backend Handler**: The server-side logic in `packages/loot-core/src/server/reports/app.ts` performs the SQLite operations on the `custom_reports` table.

**Sources:** [packages/desktop-client/src/components/reports/reports/CustomReport.tsx:173-189](), [packages/desktop-client/src/components/reports/SaveReportMenu.tsx:1-30](), [packages/loot-core/src/server/reports/app.ts:1-50]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/check.yml](.github/workflows/check.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/cut-release-branch.yml](.github/workflows/cut-release-branch.yml)
- [.github/workflows/release-notes.yml](.github/workflows/release-notes.yml)
- [.github/workflows/size-compare.yml](.github/workflows/size-compare.yml)
- [.gitignore](.gitignore)
- [.vscode/extensions.json](.vscode/extensions.json)
- [packages/api/vite.config.mts](packages/api/vite.config.mts)
- [packages/ci-actions/vitest.config.mts](packages/ci-actions/vitest.config.mts)
- [packages/component-library/.storybook/main.ts](packages/component-library/.storybook/main.ts)
- [packages/component-library/vitest.web.config.ts](packages/component-library/vitest.web.config.ts)
- [packages/desktop-client/vite.config.mts](packages/desktop-client/vite.config.mts)
- [packages/loot-core/vite.config.mts](packages/loot-core/vite.config.mts)
- [packages/loot-core/vite.desktop.config.mts](packages/loot-core/vite.desktop.config.mts)
- [packages/loot-core/vitest.config.ts](packages/loot-core/vitest.config.ts)
- [packages/loot-core/vitest.web.config.ts](packages/loot-core/vitest.web.config.ts)
- [packages/sync-server/vitest.config.ts](packages/sync-server/vitest.config.ts)
- [upcoming-release-notes/react-compiler-js-ts.md](upcoming-release-notes/react-compiler-js-ts.md)

</details>



This guide covers the development practices, tooling, and workflow for contributing to Actual Budget. It provides an overview of how to set up a development environment, work with the monorepo structure, and use the development scripts and tools.

## Child Pages

- **[Build System & Scripts](#9.1)** — Detailed documentation on Yarn workspaces, build scripts, package compilation, and the `kcab` worker lifecycle.
- **[Docker Deployment](#9.2)** — Cover Docker image builds, multi-platform support, edge vs stable builds, and container configuration.
- **[Code Quality & Testing](#9.3)** — Explain linting (`oxlint`), formatting, testing setup, CI/CD workflows, and AI agent configuration (`AGENTS.md`, `.claude/`).
- **[Development Container](#9.4)** — Document the devcontainer setup for consistent development environments.
- **[Release Process & CI/CD](#9.5)** — Document the release lifecycle, versioning, and GitHub Actions workflows for Electron and NPM.

## Development Environment Requirements

Actual requires specific versions of Node.js and Yarn to ensure consistent development and build processes:

| Tool | Required Version | Purpose |
|------|-----------------|---------|
| Node.js | >= 20 | Runtime environment for build and API packages |
| Yarn | ^4.x (Berry) | Package manager with workspace support |

**Sources:** [.github/workflows/check.yml:100](), [packages/api/vite.config.mts:50](), [.gitignore:51-58]()

### Initial Setup

Clone the repository and install dependencies using Yarn workspaces:

```bash
git clone https://github.com/actualbudget/actual.git
cd actual
yarn install
```

The installation process uses Yarn workspaces to link all packages in the monorepo, handling inter-package dependencies automatically.

## Monorepo Architecture

Actual uses Yarn workspaces to manage a monorepo. This architecture allows sharing code between different deployment targets while maintaining clear boundaries between concerns.

### System Map: Logic to Code Entities

The following diagram maps high-level system components to their corresponding package locations in the repository.

```mermaid
graph TB
    subgraph "Client Applications"
        Web["desktop-client<br/>(packages/desktop-client)"]
        Electron["desktop-electron<br/>(packages/desktop-electron)"]
        Mobile["mobile-client<br/>(packages/mobile-client)"]
    end
    
    subgraph "Core & Logic"
        LootCore["loot-core<br/>(packages/loot-core)"]
        CRDT["@actual-app/crdt<br/>(packages/crdt)"]
        Components["@actual-app/components<br/>(packages/component-library)"]
    end
    
    subgraph "Server & API"
        SyncServer["@actual-app/sync-server<br/>(packages/sync-server)"]
        API["@actual-app/api<br/>(packages/api)"]
        CLI["@actual-app/cli<br/>(packages/cli)"]
    end
    
    Web --> Components
    Web --> LootCore
    Electron --> Web
    LootCore --> CRDT
    SyncServer --> CRDT
    API --> LootCore
    CLI --> API
```

**Sources:** [packages/desktop-client/vite.config.mts:88-98](), [packages/api/vite.config.mts:13-14](), [packages/loot-core/vite.config.mts:11](), [.github/workflows/build.yml:38-182]()

## Development Workflow

### Build Pipeline

The build system relies on Vite and Vitest. The "backend" logic of the client (known as `kcab`, which is "back" backwards) is built as a separate worker in `loot-core`.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Vite as Vite (desktop-client)
    participant Worker as kcab.worker (loot-core)
    participant Dist as lib-dist/browser
    
    Dev->>Vite: Edits Source
    Vite->>Worker: Spawn "yarn vite build --watch"
    Worker->>Dist: Generate kcab.worker.[hash].js
    Dist-->>Vite: addWatchers() detects static-changed
    Vite-->>Dev: HMR / Static-Changed event
```

**Sources:** [packages/desktop-client/vite.config.mts:33-47](), [packages/desktop-client/vite.config.mts:160-188](), [packages/loot-core/vite.config.mts:20-26]()

### Key Build Artifacts

| Artifact | Source Package | Destination |
|----------|----------------|-------------|
| `kcab.worker.[hash].js` | `loot-core` | `desktop-client/public/kcab` |
| `sql-wasm.wasm` | `@actual-app/core` | `desktop-client/public/sql-wasm.wasm` |
| `migrations/` | `loot-core` | `desktop-client/public/data/migrations` |
| `actual-api.tgz` | `api` | `packages/api/actual-api.tgz` |

**Sources:** [packages/desktop-client/vite.config.mts:128-136](), [packages/desktop-client/vite.config.mts:189-203](), [.github/workflows/build.yml:51-52]()

## Testing Infrastructure

Actual uses a multi-layered testing strategy, primarily powered by Vitest and Playwright.

| Command | Scope | Tool |
|---------|-------|------|
| `yarn test` | Unit/Integration | Vitest |
| `yarn lint` | Static Analysis | oxlint |
| `yarn typecheck` | Type Safety | tsc |
| `yarn e2e` | End-to-End | Playwright |
| `yarn knip` | Unused Code | Knip |

Tests are configured with extended timeouts (e.g., 20s) to accommodate heavy database migrations during test setup, especially in the API and Core packages.

**Sources:** [.github/workflows/check.yml:45-116](), [packages/api/vite.config.mts:72-82](), [packages/component-library/vitest.web.config.ts:11-28]()

## CI/CD and Release Process

The project follows a monthly release cycle, automated via GitHub Actions.

1.  **Cut Release:** On the 25th of each month, a workflow cuts a `release` branch and increments versions across all packages.
2.  **Release Notes:** Automated generation of release notes from pull request labels and commit messages.
3.  **Build Verification:** The `build.yml` workflow ensures all targets (Web, API, CLI, Server, Mobile) compile correctly.

**Sources:** [.github/workflows/cut-release-branch.yml:4-16](), [.github/workflows/release-notes.yml:1-13](), [.github/workflows/build.yml:24-182]()

## Development Utilities

### CI Actions Package
The `packages/ci-actions` package contains specialized scripts for managing the repository lifecycle, such as migration validation and versioning logic.
- `check-migrations.ts`: Diffs migrations against the master branch to prevent conflicts.
- `get-next-package-version.ts`: Calculates the next version based on the monthly schedule or manual overrides.

**Sources:** [.github/workflows/check.yml:152](), [.github/workflows/cut-release-branch.yml:54](), [.github/workflows/cut-release-branch.yml:98]()

### Size Comparison
To prevent bundle bloat, every PR triggers a `size-compare.yml` workflow that downloads build stats (generated by `rollup-plugin-visualizer`) from both the base branch and the PR head to compare artifact sizes.

**Sources:** [.github/workflows/size-compare.yml:108-163](), [packages/api/vite.config.mts:67](), [packages/loot-core/vite.config.mts:93]()

---

# Page: Build System & Scripts

# Build System & Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.nano-staged.json](.nano-staged.json)
- [.vscode/extensions.json](.vscode/extensions.json)
- [bin/__tests__/validate-publish-imports.test.ts](bin/__tests__/validate-publish-imports.test.ts)
- [bin/package-browser](bin/package-browser)
- [bin/package-electron](bin/package-electron)
- [bin/release-note-generator.mts](bin/release-note-generator.mts)
- [bin/validate-publish-imports.mts](bin/validate-publish-imports.mts)
- [packages/api/vite.config.mts](packages/api/vite.config.mts)
- [packages/ci-actions/vitest.config.mts](packages/ci-actions/vitest.config.mts)
- [packages/component-library/.storybook/main.ts](packages/component-library/.storybook/main.ts)
- [packages/component-library/vitest.web.config.ts](packages/component-library/vitest.web.config.ts)
- [packages/desktop-client/bin/remove-untranslated-languages](packages/desktop-client/bin/remove-untranslated-languages)
- [packages/desktop-client/vite.config.mts](packages/desktop-client/vite.config.mts)
- [packages/loot-core/vite.config.mts](packages/loot-core/vite.config.mts)
- [packages/loot-core/vite.desktop.config.mts](packages/loot-core/vite.desktop.config.mts)
- [packages/loot-core/vitest.config.ts](packages/loot-core/vitest.config.ts)
- [packages/loot-core/vitest.web.config.ts](packages/loot-core/vitest.web.config.ts)
- [packages/sync-server/vitest.config.ts](packages/sync-server/vitest.config.ts)
- [tsconfig.json](tsconfig.json)
- [tsconfig.root.json](tsconfig.root.json)
- [upcoming-release-notes/react-compiler-js-ts.md](upcoming-release-notes/react-compiler-js-ts.md)

</details>



## Purpose and Scope

This document describes the build system architecture, build tools, and build scripts used across the Actual Budget monorepo. It covers the compilation process for each package, task orchestration, and the relationship between development and production builds. For deployment-specific information, see [9.2 Docker Deployment](). For testing and code quality tooling, see [9.3 Code Quality & Testing]().

---

## Monorepo Architecture

Actual Budget uses **Yarn Workspaces** to manage a monorepo containing multiple interdependent packages. The workspace configuration is defined in the root `tsconfig.json` which references the individual package paths.

### Workspace Structure

```mermaid
graph TB
    ROOT["Root Package<br/>(actual)"]
    
    subgraph "Core Packages"
        CORE["loot-core<br/>Business Logic"]
        CRDT["@actual-app/crdt<br/>CRDT Layer"]
        API["@actual-app/api<br/>Public API"]
    end
    
    subgraph "Client Packages"
        WEB["desktop-client<br/>React Frontend"]
        ELECTRON["desktop-electron<br/>Electron Wrapper"]
        COMPONENTS["@actual-app/components<br/>Component Library"]
    end
    
    subgraph "Server Package"
        SYNC["@actual-app/sync-server<br/>Sync Server"]
    end
    
    subgraph "Tooling"
        CLI["@actual-app/cli<br/>CLI Tool"]
        PLUGINS["plugins-service<br/>Service Worker"]
    end
    
    ROOT --> CORE
    ROOT --> CRDT
    ROOT --> API
    ROOT --> WEB
    ROOT --> ELECTRON
    ROOT --> COMPONENTS
    ROOT --> SYNC
    ROOT --> CLI
    ROOT --> PLUGINS
    
    WEB --> CORE
    WEB --> COMPONENTS
    ELECTRON --> WEB
    ELECTRON --> SYNC
    API --> CORE
    API --> CRDT
    SYNC --> CRDT
```

**Workspace Package Resolution**

The monorepo structure is defined in [tsconfig.json:1-12](), where `references` point to each package. This ensures that TypeScript understands the dependency graph between `crdt`, `component-library`, `loot-core`, `api`, `desktop-client`, `sync-server`, `desktop-electron`, and `cli`.

Sources: [tsconfig.json:1-12]()

---

## Build Tools

### Vite & Rolldown

Vite is the primary build tool for the **desktop-client** and **loot-core** packages. It utilizes `rolldown` (a Rust-based bundler) for high-performance builds.

**Desktop Client Vite Configuration**

The configuration for the frontend [packages/desktop-client/vite.config.mts:20-228]() manages several complex build tasks:

- **loot-core Backend Lifecycle**: During development, the client spawns a `loot-core` build process in watch mode using `spawn('yarn', ['vite', 'build', ...])` [packages/desktop-client/vite.config.mts:163-175]().
- **Kcab Worker Serving**: It provides a middleware to serve the `loot-core` worker (kcab) from `lib-dist/browser` with correct `Content-Type` headers for streaming compilation [packages/desktop-client/vite.config.mts:189-203]().
- **Static Data Staging**: The `stagePublicData` function [packages/desktop-client/vite.config.mts:128-158]() copies migrations, the default SQLite database, and the SQL WASM binary into the public directory and generates a `data-file-index.txt`.
- **React Compiler**: Integrates the React Compiler via `babel` for workspace packages [packages/desktop-client/vite.config.mts:30-31]().

**loot-core Worker Build**

The `loot-core` package builds a specialized worker file known as `kcab` (backend spelled backwards).

```mermaid
graph LR
    MAIN["packages/loot-core/src/server/main.ts"] --> VITE["Vite/Rolldown"]
    VITE --> IIFE["IIFE Bundle"]
    IIFE --> DEV["kcab.worker.dev.js"]
    IIFE --> PROD["kcab.worker.[hash].js"]
    
    subgraph "Polyfills"
        BUFF["buffer"]
        PROC["process"]
        FS["fs (nodePolyfills)"]
    end
    
    VITE -.-> Polyfills
```

Key `loot-core` build settings [packages/loot-core/vite.config.mts:16-65]():
- **Target**: `es2020` [packages/loot-core/vite.config.mts:17]().
- **Format**: `iife` (Immediately Invoked Function Expression) for worker compatibility [packages/loot-core/vite.config.mts:23]().
- **Minification**: Uses `oxc` for high-speed minification but disables identifier mangling to preserve stack trace readability [packages/loot-core/vite.config.mts:44-50]().

Sources: [packages/desktop-client/vite.config.mts:128-203](), [packages/loot-core/vite.config.mts:16-65]()

### API Package Build

The API package uses Vite with an SSR (Server-Side Rendering) target to produce Node.js compatible CommonJS modules.

**API Build Pipeline** [packages/api/vite.config.mts:48-62]():
- **Target**: `node20` [packages/api/vite.config.mts:50]().
- **Format**: `cjs` [packages/api/vite.config.mts:59]().
- **External**: `better-sqlite3` is kept external as it is a native binary [packages/api/vite.config.mts:45]().
- **Asset Copying**: A custom `copyNodeRuntimeAssets` plugin [packages/api/vite.config.mts:30-40]() ensures migrations and `default-db.sqlite` are available in the `dist` folder.

Sources: [packages/api/vite.config.mts:30-62]()

---

## Production Build Scripts

Production builds are orchestrated by shell scripts in the `bin/` directory.

### Browser Build (`bin/package-browser`)

This script [bin/package-browser:1-34]() handles the web-only distribution:
1. **Translations**: Clones or pulls the `translations` repository into `packages/desktop-client/locale` [bin/package-browser:23-31]().
2. **Lage Build**: Executes `lage build:browser --to=@actual-app/web` [bin/package-browser:33](). `lage` is a task runner that optimizes the build by respecting the dependency graph.

### Electron Build (`bin/package-electron`)

This script [bin/package-electron:1-85]() creates the desktop installers:
1. **Dependency Compilation**: Builds `crdt`, `plugins-service`, and `core` (Node.js version) [bin/package-electron:54-56]().
2. **Web Build**: Builds the frontend in desktop mode [bin/package-electron:57]().
3. **Sync Server**: Builds the local sync server embedded in the desktop app [bin/package-electron:61]().
4. **Type Generation**: Emits declarations for `core` using `tsgo` so the Electron wrapper can type-check its window shims [bin/package-electron:64]().
5. **Electron Packaging**: Runs `yarn build` or `yarn build:dist` inside `packages/desktop-electron` [bin/package-electron:72-84]().

Sources: [bin/package-browser:1-34](), [bin/package-electron:1-85]()

---

## The Kcab Worker Lifecycle

The `kcab` worker is the heart of Actual's local-first architecture, running the business logic and SQLite database in a separate thread.

```mermaid
graph TD
    CLIENT["packages/desktop-client/src/index.js"]
    WORKER["kcab.worker.js"]
    
    subgraph "Vite Dev Lifecycle"
        VITE_CLIENT["Vite Dev Server"]
        VITE_CORE["Vite Core Watcher"]
        VITE_CORE -- "Builds" --> KCAB_DEV["kcab.worker.dev.js"]
        VITE_CLIENT -- "Injects" --> ADD_WATCH["add-watchers plugin"]
        ADD_WATCH -- "Listens for" --> KCAB_DEV
        KCAB_DEV -- "Triggers" --> RELOAD["static-changed event"]
    end

    CLIENT -- "PostMessage" --> WORKER
    WORKER -- "SQLite Ops" --> DB["default-db.sqlite"]
```

**Worker Hashing & Extraction**

In production, the worker filename includes a content hash. The client build extracts this hash using `extractWorkerHash` [packages/desktop-client/vite.config.mts:103-112]() by reading the `loot-core/lib-dist/browser` directory and matching the `kcab.worker.(.+).js` pattern. This allows the client to dynamically reference the correct worker file.

**Development Hot Reloading**

The `add-watchers` plugin [packages/desktop-client/vite.config.mts:33-47]() monitors `loot-core/lib-dist` for changes. When the backend code is recompiled, it sends a `static-changed` message via WebSockets to all connected clients, forcing a refresh to load the new worker code.

Sources: [packages/desktop-client/vite.config.mts:33-47](), [packages/desktop-client/vite.config.mts:103-112]()

---

## Testing Build Configuration

Actual uses `vitest` for testing across all packages, with specialized configurations for different environments.

| Configuration File | Environment | Scope |
|--------------------|-------------|-------|
| `packages/api/vite.config.mts` | Node | API End-to-end and unit tests [packages/api/vite.config.mts:72-97]() |
| `packages/loot-core/vitest.config.ts` | Node/Electron | Core logic with Node.js polyfills [packages/loot-core/vitest.config.ts:4-38]() |
| `packages/loot-core/vitest.web.config.ts` | JSDOM | Core logic platform shims (FS/SQLite) [packages/loot-core/vitest.web.config.ts:4-27]() |
| `packages/component-library/vitest.web.config.ts` | JSDOM | React component unit tests [packages/component-library/vitest.web.config.ts:10-37]() |
| `packages/sync-server/vitest.config.ts` | Node | Server-side sync and auth logic [packages/sync-server/vitest.config.ts:1-27]() |

**Test Optimizations**:
- **Max Workers**: Most configurations limit `maxWorkers` to 2 to prevent resource exhaustion on CI [packages/api/vite.config.mts:86](), [packages/loot-core/vitest.config.ts:17]().
- **Timeouts**: The API tests have a high `testTimeout` of 20 seconds to account for database migrations during setup [packages/api/vite.config.mts:80]().
- **Parallelism**: The sync-server tests disable `fileParallelism` because they share a single `account.sqlite` database [packages/sync-server/vitest.config.ts:12]().

Sources: [packages/api/vite.config.mts:72-97](), [packages/loot-core/vitest.config.ts:4-38](), [packages/loot-core/vitest.web.config.ts:4-27](), [packages/component-library/vitest.web.config.ts:10-37](), [packages/sync-server/vitest.config.ts:1-27]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup/action.yml](.github/actions/setup/action.yml)
- [.github/workflows/docker-nightly.yml](.github/workflows/docker-nightly.yml)
- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [.github/workflows/issues-feature-implemented.yml](.github/workflows/issues-feature-implemented.yml)
- [.nvmrc](.nvmrc)
- [Dockerfile](Dockerfile)
- [packages/sync-server/docker/alpine.Dockerfile](packages/sync-server/docker/alpine.Dockerfile)
- [packages/sync-server/docker/ubuntu.Dockerfile](packages/sync-server/docker/ubuntu.Dockerfile)
- [sync-server.Dockerfile](sync-server.Dockerfile)
- [upcoming-release-notes/docker-depot-size.md](upcoming-release-notes/docker-depot-size.md)

</details>



This document covers the Docker containerization of Actual Budget's sync server, including image variants, multi-platform builds, CI/CD workflows, and container configuration. For general installation instructions including other deployment methods, see [Installation & Deployment Options](#1.2). For the sync server architecture and functionality, see [Synchronization & Cloud Storage](#2.3).

## Overview

Actual Budget provides Docker images for the `@actual-app/sync-server` package, which runs as an Express server handling synchronization, authentication, and bank integrations. Docker images are published to both Docker Hub (`actualbudget/actual-server`) and GitHub Container Registry (`ghcr.io/actualbudget/actual-server` and `ghcr.io/actualbudget/actual`).

Sources: [.github/workflows/docker-release.yml:12-16]()

## Docker Image Variants

### Base Images

Actual Budget provides two base image variants based on Node.js 24:

| Variant | Base Image | Platforms | Use Case |
|---------|-----------|-----------|----------|
| Ubuntu | `node:24-bookworm` | `linux/amd64`, `linux/arm64` | Default choice, broader compatibility |
| Alpine | `alpine:3.23` | `linux/amd64`, `linux/arm64`, `linux/arm/v7`, `linux/arm/v6` | Smaller image size, includes legacy ARM support |

The Ubuntu-based image is built from `packages/sync-server/docker/ubuntu.Dockerfile` [[packages/sync-server/docker/ubuntu.Dockerfile:1-55]]() and the Alpine-based image from `packages/sync-server/docker/alpine.Dockerfile` [[packages/sync-server/docker/alpine.Dockerfile:1-58]](). Alpine images are tagged with a `-alpine` suffix (e.g., `actualbudget/actual-server:latest-alpine`) [[.github/workflows/docker-release.yml:62-65]]().

Sources: [.github/workflows/docker-release.yml:96-140](), [packages/sync-server/docker/alpine.Dockerfile:1-58](), [packages/sync-server/docker/ubuntu.Dockerfile:1-55]()

### Version Tags

**Docker Image Tagging Strategy**

```mermaid
graph TB
    subgraph "Stable Releases"
        TAG["Git Tag<br/>v*.*.*"]
        SEMVER_FULL["type=semver,pattern={{version}}"]
        LATEST["flavor: latest=true"]
    end
    
    subgraph "Nightly / Edge Builds"
        MASTER["Push to master"]
        NIGHTLY["type=raw,value=nightly"]
        EDGE["type=raw,value=edge"]
        SHA["type=sha"]
    end
    
    TAG --> SEMVER_FULL
    TAG --> LATEST
    MASTER --> NIGHTLY
    MASTER --> EDGE
    MASTER --> SHA
```

Sources: [.github/workflows/docker-release.yml:18-25](), [.github/workflows/docker-nightly.yml:24-31]()

**Stable Tags** (created on version tags like `v*.*.*`) [[.github/workflows/docker-release.yml:4-7]]():
- `actualbudget/actual-server:latest` - Latest stable ubuntu release [[.github/workflows/docker-release.yml:53]]().
- `actualbudget/actual-server:latest-alpine` - Latest stable alpine release [[.github/workflows/docker-release.yml:64]]().

**Nightly/Edge Tags** (created on every push to master) [[.github/workflows/docker-nightly.yml:3-7]]():
- `actualbudget/actual-server:nightly` - Latest master build [[.github/workflows/docker-nightly.yml:28]]().
- `actualbudget/actual-server:edge` - Alias for nightly for backwards compatibility [[.github/workflows/docker-nightly.yml:29]]().

Sources: [.github/workflows/docker-release.yml:18-66](), [.github/workflows/docker-nightly.yml:18-31]()

## Multi-Platform Support

Actual Budget uses Docker Buildx with QEMU emulation to build images for multiple CPU architectures. The Alpine variant supports ARM v6 and v7, which are handled with specific concurrency settings to avoid memory issues during the build process [[packages/sync-server/docker/alpine.Dockerfile:16-17]]().

**Platform Architecture Mapping**

```mermaid
graph TB
    subgraph "CI Build Engine"
        BUILDX["docker/setup-buildx-action"]
        QEMU["docker/setup-qemu-action"]
    end
    
    subgraph "Target Architectures"
        AMD64["linux/amd64"]
        ARM64["linux/arm64"]
        ARMV7["linux/arm/v7 (Alpine)"]
        ARMV6["linux/arm/v6 (Alpine)"]
    end
    
    QEMU --> BUILDX
    BUILDX --> AMD64
    BUILDX --> ARM64
    BUILDX --> ARMV7
    BUILDX --> ARMV6
```

Sources: [.github/workflows/docker-release.yml:40-44](), [.github/workflows/docker-release.yml:113](), [.github/workflows/docker-release.yml:139](), [packages/sync-server/docker/alpine.Dockerfile:17]()

## Build Process

### CI/CD Workflows

The primary workflow for stable images is `docker-release.yml`. It triggers on new version tags [[.github/workflows/docker-release.yml:4-7]]().

**Docker Build Pipeline**

```mermaid
graph LR
    subgraph "Triggers"
        PUSH_TAG["Push version tag<br/>v*.*.*"]
    end
    
    subgraph "Setup Phase"
        CHECKOUT["actions/checkout"]
        SETUP_ACTION[".github/actions/setup"]
    end
    
    subgraph "Build Phase"
        BUILD_SERVER["yarn build:server"]
        META["docker/metadata-action"]
        SMOKE_TEST["Test that the image boots"]
    end
    
    subgraph "Push Phase"
        BUILD_PUSH["docker/build-push-action<br/>Multi-platform push"]
    end
    
    PUSH_TAG --> CHECKOUT
    CHECKOUT --> SETUP_ACTION
    SETUP_ACTION --> BUILD_SERVER
    BUILD_SERVER --> META
    META --> SMOKE_TEST
    SMOKE_TEST --> BUILD_PUSH
```

Sources: [.github/workflows/docker-release.yml:1-145](), [.github/actions/setup/action.yml:1-79]()

### Build Implementation Details

**Pre-build Step**
To ensure consistency and avoid memory issues inside Docker during multi-platform builds, the server and web assets are built on the GitHub Runner first using `yarn build:server` [[.github/workflows/docker-release.yml:80-88]]().

**Production Workspace Focusing**
The Dockerfiles use `yarn workspaces focus @actual-app/sync-server --production` to install only the necessary runtime dependencies [[packages/sync-server/docker/alpine.Dockerfile:20]]().

**Workspace Symlink Handling**
Because Yarn uses symlinks for internal workspace dependencies, the Dockerfile dereferences these symlinks into real directories using `cp -RL node_modules node_modules.real` before the final stage to ensure the production image is self-contained [[packages/sync-server/docker/alpine.Dockerfile:23-25]]().

Sources: [.github/workflows/docker-release.yml:87-88](), [packages/sync-server/docker/alpine.Dockerfile:20-25](), [packages/sync-server/docker/ubuntu.Dockerfile:16-21]()

## Image Configuration

### Runtime Environment

The production images utilize `tini` as an init process to handle signal forwarding and zombie process reaping [[packages/sync-server/docker/alpine.Dockerfile:55]]().

**Container Entity Relationship**

```mermaid
classDiagram
    class Container {
        +Port 5006
        +User actual (1001)
        +ENV NODE_ENV=production
        +Entrypoint tini
    }
    class SyncServer {
        +app.js
        +node_modules
        +package.json
    }
    class DataVolume {
        +/data (SQLite & Config)
    }
    Container --> SyncServer : runs node app.js
    SyncServer --> DataVolume : persists data
```

Sources: [packages/sync-server/docker/alpine.Dockerfile:32-58](), [packages/sync-server/docker/ubuntu.Dockerfile:28-55]()

### Development Container

A separate `Dockerfile` at the project root is maintained for the development environment, typically used with `docker-compose.yml` [[Dockerfile:1-6]]().

```dockerfile
FROM node:24-bookworm AS dev
RUN apt-get update -y && apt-get upgrade -y && apt-get install -y openssl
WORKDIR /app
CMD ["sh", "./bin/docker-start"]
```

Sources: [Dockerfile:1-12]()

---

# Page: Code Quality & Testing

# Code Quality & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.actrc](.actrc)
- [.claude/settings.json](.claude/settings.json)
- [.coderabbit.yaml](.coderabbit.yaml)
- [.codex/config.toml](.codex/config.toml)
- [.cursor/hooks.json](.cursor/hooks.json)
- [.cursor/hooks/after-file-edit.sh](.cursor/hooks/after-file-edit.sh)
- [.cursor/hooks/before-mcp-github.sh](.cursor/hooks/before-mcp-github.sh)
- [.cursor/hooks/guard-shell.sh](.cursor/hooks/guard-shell.sh)
- [.cursor/rules/pr-and-commit.mdc](.cursor/rules/pr-and-commit.mdc)
- [.github/agents/pr-and-commit-rules.md](.github/agents/pr-and-commit-rules.md)
- [.oxlintrc.json](.oxlintrc.json)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CODE_REVIEW_GUIDELINES.md](CODE_REVIEW_GUIDELINES.md)
- [bin/vitest.config.mts](bin/vitest.config.mts)
- [packages/crdt/src/crdt/index.ts](packages/crdt/src/crdt/index.ts)
- [packages/crdt/src/crdt/merkle.test.ts](packages/crdt/src/crdt/merkle.test.ts)
- [packages/crdt/src/crdt/merkle.ts](packages/crdt/src/crdt/merkle.ts)
- [packages/crdt/src/crdt/timestamp.test.ts](packages/crdt/src/crdt/timestamp.test.ts)
- [packages/crdt/src/crdt/timestamp.ts](packages/crdt/src/crdt/timestamp.ts)
- [packages/crdt/vitest.config.mts](packages/crdt/vitest.config.mts)
- [packages/desktop-client/playwright.config.ts](packages/desktop-client/playwright.config.ts)
- [packages/desktop-electron/playwright.config.ts](packages/desktop-electron/playwright.config.ts)
- [packages/eslint-plugin-actual/lib/index.js](packages/eslint-plugin-actual/lib/index.js)
- [packages/eslint-plugin-actual/lib/rules/__tests__/no-extraneous-dependencies.test.js](packages/eslint-plugin-actual/lib/rules/__tests__/no-extraneous-dependencies.test.js)
- [packages/eslint-plugin-actual/lib/rules/no-extraneous-dependencies.js](packages/eslint-plugin-actual/lib/rules/no-extraneous-dependencies.js)
- [packages/eslint-plugin-actual/vitest.config.mts](packages/eslint-plugin-actual/vitest.config.mts)
- [packages/loot-core/src/server/cloud-storage.ts](packages/loot-core/src/server/cloud-storage.ts)
- [packages/loot-core/src/server/main.test.ts](packages/loot-core/src/server/main.test.ts)
- [packages/loot-core/src/server/schedules/find-schedules.ts](packages/loot-core/src/server/schedules/find-schedules.ts)
- [scripts/agent-hooks/check-on-stop.sh](scripts/agent-hooks/check-on-stop.sh)
- [scripts/agent-hooks/common.sh](scripts/agent-hooks/common.sh)
- [scripts/agent-hooks/format-edited-file.sh](scripts/agent-hooks/format-edited-file.sh)
- [scripts/agent-hooks/git-guard.sh](scripts/agent-hooks/git-guard.sh)
- [scripts/agent-hooks/github-comment-style.sh](scripts/agent-hooks/github-comment-style.sh)
- [scripts/agent-hooks/no-strict-ignore-new-file.sh](scripts/agent-hooks/no-strict-ignore-new-file.sh)
- [scripts/agent-hooks/pr-template-blank.sh](scripts/agent-hooks/pr-template-blank.sh)
- [scripts/agent-hooks/prefer-one-component.sh](scripts/agent-hooks/prefer-one-component.sh)

</details>



This page documents the code quality and testing infrastructure used throughout the Actual Budget codebase. It covers linting tools, formatters, type checking, unit testing, end-to-end testing, and continuous integration workflows, including specialized AI agent configurations.

For build system configuration and scripts, see [Build System & Scripts](9.1). For deployment configuration, see [Docker Deployment](9.2).

---

## Overview

Actual Budget employs a comprehensive code quality strategy centered on:

- **Linting**: Oxlint (Rust-based linter) for fast, type-aware code analysis [[.oxlintrc.json:1-10]]().
- **Formatting**: Oxfmt for consistent code style [[package.json:57-58]]().
- **Type Checking**: TypeScript with strict mode enforcement via `typescript-strict-plugin` [[AGENTS.md:250-255]]().
- **Unit Testing**: Vitest with environment-specific configurations [[AGENTS.md:205-218]]().
- **E2E Testing**: Playwright for browser automation and visual regression testing (VRT) [[packages/desktop-client/playwright.config.ts:7-23]]().
- **AI Orchestration**: Specialized hooks and rules for AI agents (Cursor/Claude) to maintain standards [[.claude/settings.json:2-68]]().

The system is designed for a monorepo structure where different packages have specialized testing needs (browser vs. Node.js environments, component isolation via Storybook, etc.).

**Sources:** [package.json:48-63](), [.oxlintrc.json:1-10](), [AGENTS.md:7-13]()

---

## Linting System

### Oxlint Configuration

The project uses **Oxlint**, a fast Rust-based linter. Configuration is centralized in `.oxlintrc.json`, incorporating plugins for React, TypeScript, Import, and JSX A11y. It also includes `jsPlugins` for custom logic [[.oxlintrc.json:1-8]]().

**Diagram: Linting Tool Architecture**

```mermaid
graph TB
    subgraph "Command Line Interface"
        LINT["yarn lint<br/>oxfmt --check + oxlint"]
        LINTFIX["yarn lint:fix<br/>oxfmt + oxlint --fix"]
    end
    
    subgraph "Oxlint Core Engine"
        OXLINT["oxlint<br/>--type-aware"]
        OXFMT["oxfmt<br/>Code Formatter"]
        CONFIG[".oxlintrc.json<br/>Rule Configuration"]
    end
    
    subgraph "Rule Plugins"
        REACT["react plugin"]
        TS["typescript plugin"]
        IMPORT["import plugin"]
        JSX["jsx-a11y plugin"]
        ACTUAL["eslint-plugin-actual<br/>Custom Rules"]
    end
    
    subgraph "Source Entities"
        CODE["*.{js,jsx,ts,tsx}<br/>Source files"]
    end
    
    LINT --> OXFMT
    LINT --> OXLINT
    LINTFIX --> OXFMT
    LINTFIX --> OXLINT
    
    OXLINT --> CONFIG
    OXFMT --> CODE
    OXLINT --> CODE
    
    CONFIG --> REACT
    CONFIG --> TS
    CONFIG --> IMPORT
    CONFIG --> JSX
    CONFIG --> ACTUAL
```

**Sources:** [package.json:57-58](), [.oxlintrc.json:1-10]()

### Custom Actual Rules

The `eslint-plugin-actual` package provides project-specific linting rules defined in `packages/eslint-plugin-actual/lib/index.js` [[packages/eslint-plugin-actual/lib/index.js:3-22]]().

| Rule Name | Purpose |
|-----------|---------|
| `actual/typography` | Enforces project-specific typography standards. |
| `actual/no-untranslated-strings` | Prevents hardcoded strings; requires i18n usage. |
| `actual/prefer-trans-over-t` | Prefers the `<Trans>` component over the `t()` function. |
| `actual/prefer-logger-over-console` | Enforces using the internal `logger` utility in `loot-core`. |
| `actual/enforce-boundaries` | Prevents illegal cross-package imports. |

**Sources:** [.oxlintrc.json:29-42](), [packages/eslint-plugin-actual/lib/index.js:1-22](), [AGENTS.md:171-180]()

---

## Type Checking & Constraints

### TypeScript Configuration

Type checking is performed via `tsc` with strict mode enforcement. The project uses `typescript-strict-plugin` to gradually enforce strictness on new files [[AGENTS.md:250-255]]().

```bash
# Type check all packages
yarn typecheck
```

### Dependency & Reference Constraints

Actual uses `yarn constraints` to ensure dependency version consistency across the monorepo and `yarn check:tsconfig-references` to verify that `tsconfig.json` project references are in sync with `package.json` dependencies.

**Sources:** [package.json:60](), [AGENTS.md:250-255](), [.github/workflows/check.yml:41-44]()

---

## Testing Infrastructure

### Unit Testing with Vitest

The project uses **lage** to run tests in parallel across all workspaces [[AGENTS.md:50-58]](). Vitest is the primary runner for unit and integration tests, such as those for the CRDT system [[packages/crdt/src/crdt/merkle.test.ts:1-10]]().

**Diagram: Test Execution Space**

```mermaid
graph TB
    subgraph "Orchestrator"
        LAGE["lage test --continue"]
    end
    
    subgraph "Package Test Runners"
        WEB["@actual-app/web<br/>vitest --run"]
        CORE["@actual-app/core<br/>vitest --run"]
        API["@actual-app/api<br/>vitest --run"]
        CRDT["@actual-app/crdt<br/>vitest --run"]
    end
    
    subgraph "Environment Shims"
        JSDOM["jsdom<br/>Browser simulation"]
        SQLITE["sqlite-mock<br/>Database mocking"]
    end
    
    LAGE --> WEB
    LAGE --> CORE
    LAGE --> API
    LAGE --> CRDT
    
    WEB --> JSDOM
    CORE --> JSDOM
    CORE --> SQLITE
```

**Sources:** [AGENTS.md:50-69](), [AGENTS.md:205-218]()

### Visual Regression Testing (VRT)

VRT ensures UI stability by comparing screenshots against baselines. Playwright is configured with a `maxDiffPixels` threshold to catch subtle regressions [[packages/desktop-client/playwright.config.ts:37]]().

- **`yarn vrt`**: Runs visual tests locally.
- **`yarn vrt:docker`**: Runs tests in a standardized Docker container to prevent platform-specific rendering differences [[AGENTS.md:229-234]]().

**Sources:** [AGENTS.md:229-234](), [packages/desktop-client/playwright.config.ts:30-37]()

---

## CI/CD Workflows

The CI pipeline is split into several GitHub Actions workflows:

1.  **The Build Pipeline (`build.yml`)**: Builds major artifacts (API, CRDT, Web, CLI, Server) and generates bundle statistics.
2.  **The Test Pipeline (`check.yml`)**: Runs linting, type checking, unit tests, and specialized checks like `knip` (unused code) and database migration validation [[.github/workflows/check.yml:45-148]]().
3.  **Size Comparison (`size-compare.yml`)**: Compares bundle sizes against the `master` branch.

**Sources:** [.github/workflows/build.yml:1-162](), [.github/workflows/check.yml:45-148](), [.github/workflows/size-compare.yml:1-163]()

---

## AI Agent Configuration

Actual Budget includes specific configurations to assist AI agents (like Cursor or Claude) in maintaining code quality.

### Agent Rules & Hooks
- **`AGENTS.md`**: A comprehensive guide for AI agents covering project structure and architectural rules [[AGENTS.md:1-50]]().
- **`git-guard.sh`**: A shell hook that deterministically enforces git-safety, such as requiring `[AI]` prefixes in commit messages and preventing direct pushes to `main` [[scripts/agent-hooks/git-guard.sh:5-15]]().
- **`.claude/settings.json`**: Configures `PreToolUse` and `PostToolUse` hooks to run linting and formatting automatically after an agent edits a file [[.claude/settings.json:2-17]]().

**Diagram: AI Agent Tool Interaction**

```mermaid
sequenceDiagram
    participant Agent as "AI Agent (Claude/Cursor)"
    participant Hook as "scripts/agent-hooks/git-guard.sh"
    participant Git as "Git Binary"
    
    Agent->>Hook: Request "git commit -m 'feat: ...'"
    Note over Hook: Parse .tool_input.command
    Hook-->>Agent: Blocked: message must start with [AI]
    Agent->>Hook: Request "git commit -m '[AI] feat: ...'"
    Hook->>Git: Pass-through valid command
    Git-->>Agent: Success
```

**Sources:** [AGENTS.md:1-49](), [scripts/agent-hooks/git-guard.sh:1-134](), [.claude/settings.json:1-68]()

---

## Database Snapshotting for Tests

When exporting budget data for tests or cloud sync, the system ensures a clean state by stripping the key-value cache in `kvcache` and `kvcache_key` tables [[packages/loot-core/src/server/cloud-storage.ts:168-174]]().

**Diagram: Test Data Preparation**

```mermaid
sequenceDiagram
    participant FS as "fs.getBudgetDir"
    participant DB as "db.sqlite"
    participant MEM as "sqlite.openDatabase(rawContent)"
    participant ZIP as "safeZip"

    FS->>DB: Read raw binary
    DB->>MEM: Load into Memory
    Note over MEM: sqlite.execQuery("DELETE FROM kvcache")
    MEM->>ZIP: Export sanitized content
    Note over ZIP: Add metadata.json (resetClock=true)
    ZIP->>FS: Return Buffer
```

**Sources:** [packages/loot-core/src/server/cloud-storage.ts:146-194]()

---

# Page: Development Container

# Development Container

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/actions/setup/action.yml](.github/actions/setup/action.yml)
- [.github/workflows/ai-generated-label.yml](.github/workflows/ai-generated-label.yml)
- [.github/workflows/docker-nightly.yml](.github/workflows/docker-nightly.yml)
- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [.github/workflows/fork-pr-welcome.yml](.github/workflows/fork-pr-welcome.yml)
- [.github/workflows/issues-feature-implemented.yml](.github/workflows/issues-feature-implemented.yml)
- [.nvmrc](.nvmrc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [packages/docs/docs/contributing/ai-usage-policy.md](packages/docs/docs/contributing/ai-usage-policy.md)
- [packages/sync-server/docker/alpine.Dockerfile](packages/sync-server/docker/alpine.Dockerfile)
- [packages/sync-server/docker/ubuntu.Dockerfile](packages/sync-server/docker/ubuntu.Dockerfile)
- [sync-server.Dockerfile](sync-server.Dockerfile)
- [upcoming-release-notes/8597.md](upcoming-release-notes/8597.md)
- [upcoming-release-notes/README.md](upcoming-release-notes/README.md)
- [upcoming-release-notes/docker-depot-size.md](upcoming-release-notes/docker-depot-size.md)

</details>



This page documents the Visual Studio Code Dev Container configuration that provides a consistent, containerized development environment for Actual Budget. This setup enables developers to work in an isolated environment with all dependencies pre-configured, whether using VS Code locally or GitHub Codespaces. For information about production Docker deployment, see [Docker Deployment](#9.2). For general build system documentation, see [Build System & Scripts](#9.1).

## Configuration Architecture

The development container setup uses VS Code's Dev Container specification combined with Docker Compose to orchestrate a development environment. The configuration is split across files that work together to define the container environment.

Actual Budget uses a monorepo structure where the development container provides the necessary Node.js environment to manage all packages including `loot-core`, `desktop-client`, and `desktop-electron` [README.md:52-57]().

### Core Configuration Files

The development environment is defined by the interaction between the Docker configuration and the VS Code integration files.

| File | Purpose |
|----------|---------|
| `docker-compose.yml` | Main service definition for the `actual-development` service [docker-compose.yml:8-17](). |
| `Dockerfile` | Defines the base image, environment, and system dependencies for development [Dockerfile:1-12](). |
| `.nvmrc` | Specifies the exact Node.js version (`v24.18.1`) targeted by the project [.nvmrc:1-1](). |

Sources: [README.md:52-57](), [docker-compose.yml:1-18](), [Dockerfile:1-12](), [.nvmrc:1-1]()

## Base Container Image

The development container image is built from the root directory using the primary `Dockerfile`.

```mermaid
graph TB
    subgraph "Base Image Build [Dockerfile]"
        NODE["node:24-bookworm<br/>(Standard Node.js Image)"]
        UPDATE["apt-get update & upgrade"]
        OPENSSL["apt-get install -y openssl"]
        WD["WORKDIR /app"]
    end
    
    subgraph "Service Definition [docker-compose.yml]"
        SRV["actual-development service"]
        VOL["Volume: .:/app"]
        PORT["Port: 3001:3001"]
        ENV["Env: HTTPS"]
    end
    
    subgraph "Runtime Entrypoint"
        START["bin/docker-start script"]
    end
    
    NODE --> UPDATE
    UPDATE --> OPENSSL
    OPENSSL --> WD
    WD --> SRV
    SRV --> VOL
    SRV --> PORT
    SRV --> ENV
    SRV -- "CMD" --> START
```
**Diagram: Development Container Build Hierarchy**

The `Dockerfile` defines a development-specific environment based on `node:24-bookworm` [Dockerfile:8-8](). It installs `openssl`, which is required for the cryptographic functions used in the synchronization and cloud storage layers [Dockerfile:9-9](). The container defaults to executing the `bin/docker-start` script upon initialization [Dockerfile:11-11]().

Sources: [Dockerfile:1-12](), [docker-compose.yml:7-17]()

### Service Configuration Details

The `actual-development` service in `docker-compose.yml` is configured as follows:

*   **Build Context**: Uses the current directory (`.`) to build the image [docker-compose.yml:9-9]().
*   **Environment**: Passes the `HTTPS` environment variable to the container [docker-compose.yml:12-12]().
*   **Networking**: Maps port `3001` on the host to port `3001` in the container [docker-compose.yml:14-14]().
*   **Volumes**: Mounts the entire repository root to `/app` inside the container to allow real-time code editing [docker-compose.yml:16-16]().
*   **Restart Policy**: Set to `no` to prevent unexpected loops during development [docker-compose.yml:17-17]().

Sources: [docker-compose.yml:7-18]()

## Development Workflow Integration

The containerized environment supports the full monorepo lifecycle, utilizing `yarn` for dependency management and workspace orchestration.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Cont as Dev Container (/app)
    participant Yarn as Yarn (Workspace Manager)
    participant Setup as .github/actions/setup

    Dev->>Cont: Open VS Code / Codespaces
    Cont->>Yarn: yarn install (via docker-start)
    Note over Cont, Yarn: Packages: loot-core, desktop-client, sync-server
    Dev->>Cont: yarn build:server
    Cont->>Setup: Execute composite setup steps
    Setup->>Yarn: yarn --immutable
```
**Diagram: Monorepo Initialization Flow**

The environment is designed to mirror the CI/CD environment defined in GitHub Actions. The `setup` action ensures a consistent environment by installing `yarn`, caching `node_modules`, and managing translation files [ .github/actions/setup/action.yml:21-79]().

### Dependency Management

Within the container, `yarn` is the primary tool for managing the monorepo.
*   **Immutability**: The setup process uses `yarn --immutable` to ensure `yarn.lock` remains consistent with `package.json` [ .github/actions/setup/action.yml:65-65]().
*   **Production Focusing**: For production builds (like the `sync-server` Docker images), the system uses `yarn workspaces focus` to exclude development dependencies and minimize image size [packages/sync-server/docker/ubuntu.Dockerfile:16-16](), [sync-server.Dockerfile:44-44]().

Sources: [.github/actions/setup/action.yml:1-79](), [packages/sync-server/docker/ubuntu.Dockerfile:1-55](), [sync-server.Dockerfile:1-77]()

## Testing and CI Consistency

The development container environment is configured to run the same suite of tests used in the repository's CI/CD pipelines.

| Action | Purpose | Source |
|---------|---------|--------|
| `yarn build:server` | Compiles the server-side artifacts | [ .github/workflows/docker-release.yml:88-88]() |
| `docker run --network=host` | Tests if the built image boots correctly | [ .github/workflows/docker-release.yml:103-103]() |
| `HEALTHCMD` | Validates server readiness using `yq` to parse compose healthchecks | [ .github/workflows/docker-release.yml:104-105]() |

### Cross-Platform Development

The container configuration accounts for different architectures, particularly when building for ARMv7 (e.g., Raspberry Pi). The Dockerfiles include specific logic to limit concurrency to avoid memory issues on low-resource hardware [packages/sync-server/docker/alpine.Dockerfile:17-17]().

Sources: [.github/workflows/docker-release.yml:87-105](), [packages/sync-server/docker/alpine.Dockerfile:17-17]()

## Important Usage Notes

*   **Production Distinction**: The root `Dockerfile` is strictly for development [Dockerfile:1-6](). Production builds for the `sync-server` use specialized Dockerfiles located in `packages/sync-server/docker/` (supporting both `ubuntu` and `alpine` variants) [packages/sync-server/docker/ubuntu.Dockerfile:1-55](), [packages/sync-server/docker/alpine.Dockerfile:1-58]().
*   **Persistence**: Data generated during development is persisted via the volume mount mapping the host root to `/app` [docker-compose.yml:16-16]().
*   **Port Access**: The container exposes port `3001` [docker-compose.yml:14-14](), while the production `sync-server` typically exposes port `5006` [sync-server.Dockerfile:75-75]().

Sources: [Dockerfile:1-12](), [docker-compose.yml:1-18](), [packages/sync-server/docker/ubuntu.Dockerfile:1-55](), [sync-server.Dockerfile:75-75]()

---

# Page: Release Process & CI/CD

# Release Process & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/running-vrts/SKILL.md](.claude/skills/running-vrts/SKILL.md)
- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/actions/release-notes/check/action.yml](.github/actions/release-notes/check/action.yml)
- [.github/actions/release-notes/generate/action.yml](.github/actions/release-notes/generate/action.yml)
- [.github/workflows/api-browser-test.yml](.github/workflows/api-browser-test.yml)
- [.github/workflows/autofix.yml](.github/workflows/autofix.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/check.yml](.github/workflows/check.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/count-points.yml](.github/workflows/count-points.yml)
- [.github/workflows/crdt-version-check.yml](.github/workflows/crdt-version-check.yml)
- [.github/workflows/cut-release-branch.yml](.github/workflows/cut-release-branch.yml)
- [.github/workflows/do-not-merge.yml](.github/workflows/do-not-merge.yml)
- [.github/workflows/e2e-test.yml](.github/workflows/e2e-test.yml)
- [.github/workflows/e2e-vrt-comment.yml](.github/workflows/e2e-vrt-comment.yml)
- [.github/workflows/electron-master.yml](.github/workflows/electron-master.yml)
- [.github/workflows/electron-pr.yml](.github/workflows/electron-pr.yml)
- [.github/workflows/i18n-string-extract-master.yml](.github/workflows/i18n-string-extract-master.yml)
- [.github/workflows/netlify-release.yml](.github/workflows/netlify-release.yml)
- [.github/workflows/publish-crdt.yml](.github/workflows/publish-crdt.yml)
- [.github/workflows/publish-flathub.yml](.github/workflows/publish-flathub.yml)
- [.github/workflows/publish-microsoft-store.yml](.github/workflows/publish-microsoft-store.yml)
- [.github/workflows/publish-nightly-electron.yml](.github/workflows/publish-nightly-electron.yml)
- [.github/workflows/publish-npm-packages.yml](.github/workflows/publish-npm-packages.yml)
- [.github/workflows/release-notes.yml](.github/workflows/release-notes.yml)
- [.github/workflows/size-compare.yml](.github/workflows/size-compare.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/vrt-update-apply.yml](.github/workflows/vrt-update-apply.yml)
- [.github/workflows/vrt-update-generate.yml](.github/workflows/vrt-update-generate.yml)
- [bin/run-vrt](bin/run-vrt)
- [packages/ci-actions/bin/release-notes-check.mjs](packages/ci-actions/bin/release-notes-check.mjs)
- [packages/ci-actions/bin/release-notes-generate.mjs](packages/ci-actions/bin/release-notes-generate.mjs)
- [packages/ci-actions/src/release-notes/util.mjs](packages/ci-actions/src/release-notes/util.mjs)
- [packages/desktop-client/README.md](packages/desktop-client/README.md)
- [packages/docs/docs/contributing/releasing.md](packages/docs/docs/contributing/releasing.md)
- [packages/docs/docs/getting-started/envelope-budgeting.md](packages/docs/docs/getting-started/envelope-budgeting.md)
- [packages/docs/docusaurus.config.js](packages/docs/docusaurus.config.js)
- [packages/docs/scripts/generate-upcoming-release-notes.mjs](packages/docs/scripts/generate-upcoming-release-notes.mjs)
- [packages/docs/src/css/custom.css](packages/docs/src/css/custom.css)
- [packages/docs/src/pages/index.jsx](packages/docs/src/pages/index.jsx)
- [packages/docs/src/pages/index.module.css](packages/docs/src/pages/index.module.css)
- [upcoming-release-notes/stale-time.md](upcoming-release-notes/stale-time.md)
- [upcoming-release-notes/vrt-comment-time.md](upcoming-release-notes/vrt-comment-time.md)

</details>



The Actual Budget release process is a multi-stage lifecycle managed through GitHub Actions. It encompasses continuous integration (CI) for quality assurance, automated versioning, multi-platform desktop builds, Docker image publishing, and a specialized workflow for Visual Regression Testing (VRT).

## Release Lifecycle & Versioning

The project follows semantic versioning (SemVer). The release process is triggered by tagging or by specialized maintenance branches.

### Version Generation
Version numbers are calculated dynamically for nightly builds using a utility script `get-next-package-version.ts` [[.github/workflows/electron-pr.yml:70-70]](). For stable releases, the version is typically read from the `package.json` of the relevant package, such as `desktop-client` [[.github/workflows/release-notes.yml:91-92]]().

### Release Notes Workflow
Actual uses a structured system for generating release notes:
1.  **Validation**: PRs are checked to ensure they include necessary release note fragments unless they only modify documentation [[.github/workflows/release-notes.yml:54-73]]().
2.  **Generation**: When a push occurs to the `release` branch or a release branch is cut, the `release-notes/generate` action aggregates fragments into a comprehensive markdown file [[.github/workflows/release-notes.yml:102-108]](). This process uses `parseReleaseNotes` and `formatNotes` utilities to process files in the `upcoming-release-notes/` directory [[packages/ci-actions/bin/release-notes-generate.mjs:133-139]]().
3.  **Fragment Storage**: Pending notes are stored as individual markdown files in the `upcoming-release-notes/` directory [[packages/ci-actions/bin/release-notes-generate.mjs:134-134]]().

### Release Branching
A dedicated workflow handles cutting new release branches from `master`, which initiates the final verification phase before a version is tagged [[.github/workflows/release-notes.yml:8-12]]().

**Sources:**
- `[.github/workflows/release-notes.yml:1-108]()`
- `[.github/workflows/electron-pr.yml:70-70]()`
- `[packages/ci-actions/bin/release-notes-generate.mjs:1-251]()`

## CI/CD Pipeline Architecture

The CI/CD system is divided into functional workflows that run on every push and pull request to ensure stability.

### Core Build Pipeline (`build.yml`)
This workflow builds the primary artifacts of the monorepo in parallel jobs [[.github/workflows/build.yml:24-182]]():
*   **API**: Builds `@actual-app/api` via `yarn build:api` and exports it as a `.tgz` [[.github/workflows/build.yml:38-65]]().
*   **Web**: Compiles the `desktop-client` using `yarn build:browser` [[.github/workflows/build.yml:94-115]]().
*   **Server**: Builds the `@actual-app/sync-server` via `yarn workspace @actual-app/sync-server build` [[.github/workflows/build.yml:164-182]]().
*   **CRDT/CLI**: Compiles the shared CRDT logic and the command-line interface [[.github/workflows/build.yml:66-93]](), [[.github/workflows/build.yml:136-163]]().

### Verification Pipeline (`check.yml`)
Runs static analysis and unit tests:
*   **Linting**: Uses `yarn lint` to check code style [[.github/workflows/check.yml:45-57]]().
*   **Typechecking**: Validates TypeScript project references and types via `yarn typecheck` [[.github/workflows/check.yml:73-85]]().
*   **Tests**: Executes the Jest test suite via `yarn test` [[.github/workflows/check.yml:101-123]]().
*   **Migrations**: Uses `check-migrations.ts` to ensure database migrations are valid and don't conflict [[.github/workflows/check.yml:134-169]]().

### CI Data Flow Diagram
Title: CI Artifact Generation and Dependency Flow
```mermaid
graph TD
    subgraph "Source Code Space"
        SRC["GitHub Repository"]
    end

    subgraph "CI Build Space (build.yml)"
        SETUP["setup job"]
        B_API["api job"]
        B_WEB["web job"]
        B_SRV["server job"]
    end

    subgraph "Code Entities"
        Y_B_API["yarn build:api"]
        Y_B_WEB["yarn build:browser"]
        Y_B_SRV["yarn workspace @actual-app/sync-server build"]
    end

    SRC --> SETUP
    SETUP --> B_API
    SETUP --> B_WEB
    SETUP --> B_SRV

    B_API --> Y_B_API
    B_WEB --> Y_B_WEB
    B_SRV --> Y_B_SRV

    Y_B_API --> ART_API["actual-api.tgz"]
    Y_B_WEB --> ART_WEB["desktop-client-build"]
    Y_B_SRV --> ART_SRV["sync-server-build"]
```
**Sources:**
- `[.github/workflows/build.yml:1-182]()`
- `[.github/workflows/check.yml:1-169]()`

## Electron Desktop Build Process

The desktop application is built for Windows, macOS, and Linux using Electron.

### Build Triggers
*   **PR Testing**: `electron-pr.yml` verifies that the desktop app compiles correctly for all three OS platforms [[.github/workflows/electron-pr.yml:10-21]]().
*   **Nightly Builds**: `publish-nightly-electron.yml` runs daily at midnight to provide the latest features to testers [[.github/workflows/publish-nightly-electron.yml:3-6]]().
*   **Production Release**: `electron-master.yml` triggers on version tags (`v**`) to create official GitHub releases [[.github/workflows/electron-master.yml:10-14]]().

### Build Steps
The builds utilize the `./bin/package-electron` script [[.github/workflows/electron-master.yml:110-119]](). 
*   **macOS**: Includes code signing and notarization using `CSC_LINK` and `APPLE_ID` secrets [[.github/workflows/electron-master.yml:111-116]]().
*   **Linux**: Generates AppImage and Flatpak. It specifically updates the `metainfo.xml` with the current release version and date before building [[.github/workflows/electron-master.yml:96-100]]().
*   **Windows**: Produces `.exe` installers and `.appx` packages for the Microsoft Store [[.github/workflows/electron-master.yml:126-136]]().

**Sources:**
- `[.github/workflows/electron-master.yml:1-157]()`
- `[.github/workflows/electron-pr.yml:1-139]()`
- `[.github/workflows/publish-nightly-electron.yml:1-154]()`

## Visual Regression Testing (VRT) Update Process

VRT ensures that UI changes are intentional. When UI changes cause test failures, developers can update the baseline snapshots using a two-stage automated process.

### 1. Generation Phase (`vrt-update-generate.yml`)
Triggered by a comment `/update-vrt` on a Pull Request [[.github/workflows/vrt-update-generate.yml:5-7]]().
*   It builds the web bundle with `REACT_APP_NETLIFY=true` and `--skip-translations` to ensure the "Create test file" button is present and text is deterministic [[.github/workflows/vrt-update-generate.yml:87-89]]().
*   It runs the VRT tests with the `--update-snapshots` flag across multiple shards [[.github/workflows/vrt-update-generate.yml:131]]().
*   It identifies changed `.png` files and creates a `git format-patch` containing only these binary changes [[.github/workflows/vrt-update-generate.yml:138-149]]().
*   The patch is uploaded as an artifact for the application phase [[.github/workflows/vrt-update-generate.yml:159-166]]().

### 2. Application Phase (`vrt-update-apply.yml`)
This workflow runs in a trusted context to apply the generated patch back to the contributor's branch [[.github/workflows/vrt-update-apply.yml:2-4]]().
*   **Security Validation**: It strictly validates that the patch *only* contains `.png` files to prevent arbitrary code execution from untrusted forks [[.github/workflows/vrt-update-apply.yml:85-91]]().
*   **Git Application**: It uses `git apply` to update the branch and pushes the changes using a privileged token (`ACTIONS_UPDATE_TOKEN`) [[.github/workflows/vrt-update-apply.yml:103-139]]().

### VRT Workflow Diagram
Title: VRT Update Lifecycle and Security Gating
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Gen as VRT Update - Generate
    participant App as VRT Update - Apply
    participant Fork as Contributor Fork

    Dev->>Gen: Comment "/update-vrt"
    Note over Gen: yarn vrt --update-snapshots
    Gen->>Gen: git format-patch (PNG only)
    Gen-->>App: Upload vrt-update.patch
    Note over App: Manual Approval (pr-automation env)
    App->>App: Validate Patch (PNG Header Check)
    App->>Fork: git apply & git push
    Fork-->>Dev: PR Updated with new Snapshots
```

**Sources:**
- `[.github/workflows/vrt-update-generate.yml:1-167]()`
- `[.github/workflows/vrt-update-apply.yml:1-157]()`
- `[.github/workflows/e2e-test.yml:170-191]()`

---

# Page: Sync Server

# Sync Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/modals/manager/DeleteFileModal.tsx](packages/desktop-client/src/components/modals/manager/DeleteFileModal.tsx)
- [packages/desktop-electron/beforePackHook.ts](packages/desktop-electron/beforePackHook.ts)
- [packages/sync-server/migrations/1719409568000-multiuser.js](packages/sync-server/migrations/1719409568000-multiuser.js)
- [packages/sync-server/migrations/1763873600000-backfill-files-owner.js](packages/sync-server/migrations/1763873600000-backfill-files-owner.js)
- [packages/sync-server/src/account-db.js](packages/sync-server/src/account-db.js)
- [packages/sync-server/src/accounts/openid.ts](packages/sync-server/src/accounts/openid.ts)
- [packages/sync-server/src/accounts/password.js](packages/sync-server/src/accounts/password.js)
- [packages/sync-server/src/accounts/password.test.js](packages/sync-server/src/accounts/password.test.js)
- [packages/sync-server/src/app-account.js](packages/sync-server/src/app-account.js)
- [packages/sync-server/src/app-account.test.js](packages/sync-server/src/app-account.test.js)
- [packages/sync-server/src/app-admin.js](packages/sync-server/src/app-admin.js)
- [packages/sync-server/src/app-admin.test.js](packages/sync-server/src/app-admin.test.js)
- [packages/sync-server/src/app-openid.test.ts](packages/sync-server/src/app-openid.test.ts)
- [packages/sync-server/src/app-openid.ts](packages/sync-server/src/app-openid.ts)
- [packages/sync-server/src/app-sync.test.ts](packages/sync-server/src/app-sync.test.ts)
- [packages/sync-server/src/app-sync.ts](packages/sync-server/src/app-sync.ts)
- [packages/sync-server/src/app-sync/services/files-service.ts](packages/sync-server/src/app-sync/services/files-service.ts)
- [packages/sync-server/src/app.ts](packages/sync-server/src/app.ts)
- [packages/sync-server/src/db.js](packages/sync-server/src/db.js)
- [packages/sync-server/src/load-config.js](packages/sync-server/src/load-config.js)
- [packages/sync-server/src/load-config.test.js](packages/sync-server/src/load-config.test.js)
- [packages/sync-server/src/scripts/reset-password.js](packages/sync-server/src/scripts/reset-password.js)
- [packages/sync-server/src/services/user-service.ts](packages/sync-server/src/services/user-service.ts)
- [packages/sync-server/src/util/hash.ts](packages/sync-server/src/util/hash.ts)
- [packages/sync-server/src/util/middlewares.ts](packages/sync-server/src/util/middlewares.ts)
- [packages/sync-server/src/util/paths.ts](packages/sync-server/src/util/paths.ts)
- [packages/sync-server/src/util/payee-name.ts](packages/sync-server/src/util/payee-name.ts)
- [packages/sync-server/src/util/prompt.ts](packages/sync-server/src/util/prompt.ts)
- [packages/sync-server/src/util/types.ts](packages/sync-server/src/util/types.ts)

</details>



The Actual Sync Server is a Node.js application responsible for facilitating the synchronization of budget data between multiple clients, managing user authentication, and hosting bank aggregation services. It is designed to be self-hosted, typically via Docker, and provides the backend infrastructure that enables Actual's "local-first" synchronization model.

## System Overview

The server is built using the Express framework [packages/sync-server/src/app.ts:23-23]() and interacts with a central SQLite database (`account.sqlite`) to manage users, sessions, and file metadata. It does not store the full budget contents in a relational format; instead, it stores binary sync messages and encrypted file blobs.

### Code Entity Map

The following diagram maps the high-level server responsibilities to the specific code entities that implement them.

```mermaid
graph TD
    subgraph "RequestEntry[app.ts]"
        ["/sync"]
        ["/account"]
        ["/admin"]
    end

    subgraph "CoreLogic"
        ["/sync"] --> [app-sync.ts]
        ["/account"] --> [app-account.js]
        ["/admin"] --> [app-admin.js]
    end

    subgraph "DataLayer"
        [app-sync.ts] --> [FilesService]
        [app-account.js] --> [account-db.js]
        [app-admin.js] --> [UserService]
        [account-db.js] --> [account.sqlite]
    end

    subgraph "ExternalIntegrations"
        [app.ts] --> [app-gocardless]
        [app.ts] --> [app-simplefin]
        [app.ts] --> [app-pluggyai]
    end

    style [account.sqlite] stroke-dasharray: 5 5
```

**Sources:** [packages/sync-server/src/app.ts:59-73](), [packages/sync-server/src/account-db.js:17-24](), [packages/sync-server/src/app-sync.ts:164-164]()

## Server Configuration

The sync server uses the `convict` library to manage configuration through environment variables and configuration files [packages/sync-server/src/load-config.js:6-6](). This allows for flexible deployment across various environments (Docker, Fly.io, local).

Key configuration categories include:
*   **Server Settings:** Port, hostname, and data directory paths [packages/sync-server/src/load-config.js:85-114]().
*   **Authentication:** Selection of login methods (`password`, `header`, or `openid`) [packages/sync-server/src/load-config.js:121-132]().
*   **Upload Limits:** File size constraints for sync messages and full budget uploads [packages/sync-server/src/load-config.js:170-193]().
*   **Security:** HTTPS certificate paths and trusted proxy configurations [packages/sync-server/src/load-config.js:133-168]().

The configuration schema is defined and loaded in `load-config.js` [packages/sync-server/src/load-config.js:62-263]().

For detailed configuration options and setup instructions, see [Server Configuration & Authentication](#10.1).

**Sources:** [packages/sync-server/src/load-config.js:62-263](), [packages/sync-server/src/app.ts:31-57]()

## Authentication & User Management

Actual supports several authentication strategies to accommodate different hosting scenarios. User data and session tokens are persisted in the `account.sqlite` database.

| Method | Description | Target Use Case |
| :--- | :--- | :--- |
| **Password** | Standard Argon2 or BCrypt hashed password stored in the local DB [packages/sync-server/src/accounts/password.js:25-41](). | Single-user self-hosting. |
| **OpenID Connect** | Integration with external providers (Google, Authelia, etc.) [packages/sync-server/src/load-config.js:195-256](). | Multi-user setups and SSO. |
| **Header** | Trusts authentication headers provided by a reverse proxy [packages/sync-server/src/app-account.js:79-95](). | Advanced homelab setups with Authelia/Authentik. |

The server implements a role-based access control system with `ADMIN` and `BASIC` roles [packages/sync-server/src/services/user-service.ts:34-37](). Admins have the authority to manage other users, change server preferences, and reset files [packages/sync-server/src/app-admin.js:47-55](), [packages/sync-server/src/app-account.js:135-142]().

For details on setting up these methods, see [Server Configuration & Authentication](#10.1).

**Sources:** [packages/sync-server/src/account-db.js:61-84](), [packages/sync-server/src/app-account.js:74-129](), [packages/sync-server/src/services/user-service.ts:34-37](), [packages/sync-server/src/accounts/password.js:9-15]()

## Synchronization Architecture

The server acts as a consistency point for the CRDT (Conflict-free Replicated Data Type) messages generated by clients.

1.  **Sync Endpoint:** Clients POST binary messages to `/sync` [packages/sync-server/src/app-sync.ts:138-138]().
2.  **Message Merging:** The server uses `simpleSync.sync` to merge incoming messages and return new messages the client hasn't seen yet [packages/sync-server/src/app-sync.ts:191-191]().
3.  **Merkle Trie:** The server maintains a Merkle trie to efficiently determine differences between client and server states [packages/sync-server/src/app-sync.ts:193-196]().
4.  **File Ownership:** Access is strictly enforced; users can only sync files they own or have been explicitly granted access to [packages/sync-server/src/app-sync.ts:119-136]().

```mermaid
sequenceDiagram
    participant Client
    participant SyncApp as app-sync.ts
    participant SimpleSync as sync-simple.ts
    participant DB as account-db.js

    Client->>SyncApp: POST /sync (Binary Protobuf)
    SyncApp->>SyncApp: validateSessionMiddleware
    SyncApp->>DB: getAccountDb()
    SyncApp->>SyncApp: requireFileAccess(currentFile, userId)
    SyncApp->>SimpleSync: sync(messages, since, groupId)
    SimpleSync-->>SyncApp: { trie, newMessages }
    SyncApp-->>Client: 200 OK (SyncResponse Protobuf)
```

**Sources:** [packages/sync-server/src/app-sync.ts:138-201](), [packages/sync-server/src/app-sync.ts:128-136](), [packages/sync-server/src/account-db.js:221-230]()

## Bank Aggregation Integrations

The sync server hosts the backend components required for bank aggregation services. These services often require server-side secrets (API keys) and callback URLs that the client-side application cannot handle securely on its own.

The server provides specialized endpoints for:
*   **GoCardless:** European bank syncing [packages/sync-server/src/app.ts:61-61]().
*   **SimpleFin:** North American bank syncing [packages/sync-server/src/app.ts:62-62]().
*   **Pluggy / Akahu / Enable Banking:** Regional providers for Brazil, New Zealand, and others [packages/sync-server/src/app.ts:63-65]().
*   **CORS Proxy:** A utility to bypass browser CORS restrictions for manual file imports, enabled via config [packages/sync-server/src/app.ts:68-70]().

For details on configuring these services and managing their secrets, see [Bank Aggregation Services](#10.2).

**Sources:** [packages/sync-server/src/app.ts:61-66](), [packages/sync-server/src/app.ts:68-70]()

---

# Page: Server Configuration & Authentication

# Server Configuration & Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/ServerContext.tsx](packages/desktop-client/src/components/ServerContext.tsx)
- [packages/desktop-client/src/components/admin/UserAccess/UserAccess.tsx](packages/desktop-client/src/components/admin/UserAccess/UserAccess.tsx)
- [packages/desktop-client/src/components/admin/UserAccess/UserAccessRow.tsx](packages/desktop-client/src/components/admin/UserAccess/UserAccessRow.tsx)
- [packages/desktop-client/src/components/admin/UserDirectory/UserDirectory.tsx](packages/desktop-client/src/components/admin/UserDirectory/UserDirectory.tsx)
- [packages/desktop-client/src/components/modals/EditAccess.tsx](packages/desktop-client/src/components/modals/EditAccess.tsx)
- [packages/desktop-client/src/components/modals/EditUser.tsx](packages/desktop-client/src/components/modals/EditUser.tsx)
- [packages/desktop-client/src/components/modals/MergeUnusedPayeesModal.tsx](packages/desktop-client/src/components/modals/MergeUnusedPayeesModal.tsx)
- [packages/desktop-client/src/components/modals/TransferOwnership.tsx](packages/desktop-client/src/components/modals/TransferOwnership.tsx)
- [packages/desktop-client/src/components/settings/AuthSettings.test.tsx](packages/desktop-client/src/components/settings/AuthSettings.test.tsx)
- [packages/desktop-client/src/components/settings/AuthSettings.tsx](packages/desktop-client/src/components/settings/AuthSettings.tsx)
- [packages/desktop-electron/beforePackHook.ts](packages/desktop-electron/beforePackHook.ts)
- [packages/sync-server/migrations/1719409568000-multiuser.js](packages/sync-server/migrations/1719409568000-multiuser.js)
- [packages/sync-server/src/account-db.js](packages/sync-server/src/account-db.js)
- [packages/sync-server/src/accounts/openid.ts](packages/sync-server/src/accounts/openid.ts)
- [packages/sync-server/src/accounts/password.js](packages/sync-server/src/accounts/password.js)
- [packages/sync-server/src/accounts/password.test.js](packages/sync-server/src/accounts/password.test.js)
- [packages/sync-server/src/app-account.js](packages/sync-server/src/app-account.js)
- [packages/sync-server/src/app-account.test.js](packages/sync-server/src/app-account.test.js)
- [packages/sync-server/src/app-admin.js](packages/sync-server/src/app-admin.js)
- [packages/sync-server/src/app-admin.test.js](packages/sync-server/src/app-admin.test.js)
- [packages/sync-server/src/app-openid.test.ts](packages/sync-server/src/app-openid.test.ts)
- [packages/sync-server/src/app-openid.ts](packages/sync-server/src/app-openid.ts)
- [packages/sync-server/src/app.ts](packages/sync-server/src/app.ts)
- [packages/sync-server/src/load-config.js](packages/sync-server/src/load-config.js)
- [packages/sync-server/src/load-config.test.js](packages/sync-server/src/load-config.test.js)
- [packages/sync-server/src/scripts/reset-password.js](packages/sync-server/src/scripts/reset-password.js)
- [packages/sync-server/src/services/user-service.ts](packages/sync-server/src/services/user-service.ts)

</details>



The Actual Budget sync server handles the coordination of data between clients, persistence of encrypted budget files, and user authentication. It is designed to be self-hosted and supports multiple authentication strategies ranging from simple passwords to OpenID Connect (OIDC) for multi-user environments.

## Server Configuration (load-config.js)

The server uses `convict` to manage configuration through environment variables and default values. The configuration is centralized in `packages/sync-server/src/load-config.js`.

### Key Configuration Parameters

| Environment Variable | Description | Default |
| --- | --- | --- |
| `ACTUAL_DATA_DIR` | Base directory for server and user files | `/data` or project root |
| `ACTUAL_PORT` | Port the server listens on | `5006` |
| `ACTUAL_LOGIN_METHOD` | Primary auth method (`password`, `header`, `openid`) | `password` |
| `ACTUAL_SERVER_FILES` | Path to `account.sqlite` and other server data | `dataDir/server-files` |
| `ACTUAL_USER_FILES` | Path to uploaded budget files | `dataDir/user-files` |
| `ACTUAL_TOKEN_EXPIRATION` | Session duration (`never`, `openid-provider`, or seconds) | `never` |

The configuration system also handles file size limits for synchronization, ensuring that large budget files do not overwhelm the server resources [packages/sync-server/src/load-config.js:170-193](). It defines a custom `tokenExpiration` format to handle numeric seconds or special keywords like `openid-provider` [packages/sync-server/src/load-config.js:31-59]().

### Data Directory Structure
The server distinguishes between "server files" (metadata and accounts) and "user files" (the actual encrypted budget databases).
*   **account.sqlite**: Located in `ACTUAL_SERVER_FILES`, it stores user records, sessions, and server-wide preferences [packages/sync-server/src/account-db.js:18-21]().
*   **User Files**: Encrypted SQLite files uploaded by clients are stored in `ACTUAL_USER_FILES` [packages/sync-server/src/load-config.js:106-114]().

**Sources:**
* [packages/sync-server/src/load-config.js:62-150]()
* [packages/sync-server/src/account-db.js:17-24]()
* [packages/sync-server/src/load-config.js:31-59]()

---

## Authentication Architecture

Actual supports three main authentication flows. The active method is determined by `getLoginMethod`, which checks the request body, environment configuration, and the database `auth` table [packages/sync-server/src/account-db.js:61-84]().

### Authentication Flow Diagram
This diagram maps the natural language auth steps to the internal Express handlers and database functions.

```mermaid
graph TD
    subgraph "Client Space"
        C["POST /account/login"]
    end

    subgraph "Code Entity Space (app-account.js)"
        H["login handler"]
        GLM["getLoginMethod(req)"]
        VS["validateSession(req)"]
    end

    subgraph "Logic & Persistence (account-db.js)"
        LWP["loginWithPassword(pass)"]
        LWO["loginWithOpenIdSetup(url)"]
        ADB["getAccountDb()"]
        SDB[("account.sqlite")]
    end

    C --> H
    H --> GLM
    GLM --> ADB
    H -- "method: password" --> LWP
    H -- "method: openid" --> LWO
    LWP --> SDB
    LWO --> SDB
    VS --> ADB
```
**Sources:**
* [packages/sync-server/src/app-account.js:74-129]()
* [packages/sync-server/src/account-db.js:61-84]()

### Supported Methods

1.  **Password Auth**: The default method. It uses `bcrypt` or `argon2` for hashing [packages/desktop-electron/beforePackHook.ts:27-30](). The server is "bootstrapped" with a password on first run [packages/sync-server/src/account-db.js:86-147]().
2.  **OpenID Connect (OIDC)**: Enables multi-user support. Configuration requires `ACTUAL_OPENID_DISCOVERY_URL`, `CLIENT_ID`, and `CLIENT_SECRET` [packages/sync-server/src/load-config.js:195-256](). Multi-user mode is explicitly active when `loginMethod` is `openid` [packages/desktop-client/src/components/ServerContext.tsx:58-62]().
3.  **Header Auth**: Used primarily when the server is behind an authenticating proxy. It trusts the `x-actual-password` header if the proxy IP is in `ACTUAL_TRUSTED_PROXIES` [packages/sync-server/src/app-account.js:79-96]().

---

## Account Management & Multi-user

Actual's multi-user implementation relies on the `users` and `user_access` tables in `account.sqlite`.

### User Roles and Permissions
Users are assigned roles that determine their access to administrative features:
*   **ADMIN**: Can manage other users via `UserDirectory`, change server settings, and view all system-level information [packages/sync-server/src/account-db.js:149-151]().
*   **BASIC**: Standard user access; limited to their own budgets and those shared with them [packages/sync-server/src/app-account.test.js:8-9]().

### Data Model Entity Mapping
The following diagram bridges the UI components to the underlying models and server handlers.

```mermaid
graph LR
    subgraph "UI Space (React)"
        UD["UserDirectory.tsx"]
        EU["EditUser.tsx"]
        UA["UserAccess.tsx"]
    end

    subgraph "API Space (loot-core)"
        UG["send('users-get')"]
        UA_ADD["send('user-add')"]
        ACC_GET["send('access-get-available-users')"]
    end

    subgraph "Server Space (app-admin.js)"
        H_UG["app.get('/')"]
        H_UA["app.post('/add')"]
    end

    UD --> UG
    EU --> UA_ADD
    UA --> ACC_GET
    UG --> H_UG
    UA_ADD --> H_UA
```
**Sources:**
* [packages/desktop-client/src/components/admin/UserDirectory/UserDirectory.tsx:108-127]()
* [packages/desktop-client/src/components/modals/EditUser.tsx:70-108]()
* [packages/desktop-client/src/components/admin/UserAccess/UserAccess.tsx:67-102]()

### Session Management
Sessions are stored in the `sessions` table. Each session links a `token` to a `user_id` and tracks the `auth_method` used to create it [packages/sync-server/src/account-db.js:221-230](). This allows the server to enforce that certain actions (like changing a password) are only performed if the user logged in via the `password` method [packages/sync-server/src/app-account.js:144-151]().

---

## Server Initialization (Bootstrap)

When a server is first deployed, it is in an unbootstrapped state. The `/account/needs-bootstrap` endpoint returns whether an owner has been established [packages/sync-server/src/app-account.js:43-57]().

### Bootstrap Workflow
1.  **Initial State**: `needsBootstrap()` returns `true` if the `auth` table is empty [packages/sync-server/src/account-db.js:26-30]().
2.  **Execution**: The client calls `POST /account/bootstrap` with initial credentials [packages/sync-server/src/app-account.js:59-67]().
3.  **Persistence**: The `bootstrap` function initializes the database transaction, creates the owner user, and sets the default auth method [packages/sync-server/src/account-db.js:86-147]().

**Sources:**
* [packages/sync-server/src/app-account.js:43-67]()
* [packages/sync-server/src/account-db.js:86-147]()

---

## Security Implementation

### Rate Limiting
The server applies a rate limiter to sensitive endpoints like `/login` and `/bootstrap`. By default, it allows 5 attempts per 15-minute window and skips counting successful requests to avoid blocking valid users [packages/sync-server/src/app-account.js:26-33]().

### Content Security Policy (CSP)
The Express app dynamically generates a CSP based on the environment. In production, it restricts script sources to `'self'` and `'unsafe-eval'` (the latter required for the underlying spreadsheet engine). It also enforces `Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Embedder-Policy: require-corp` to support `SharedArrayBuffer` [packages/sync-server/src/app.ts:136-155]().

### HTTPS
The server can natively handle HTTPS if `ACTUAL_HTTPS_KEY` and `ACTUAL_HTTPS_CERT` are provided. It supports both file paths and direct string injection of certificates (identified by the `-----BEGIN` prefix) [packages/sync-server/src/app.ts:180-185]().

**Sources:**
* [packages/sync-server/src/app.ts:131-155]()
* [packages/sync-server/src/app-account.js:26-35]()
* [packages/sync-server/src/app.ts:180-185]()

---

# Page: Bank Aggregation Services

# Bank Aggregation Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/banksync/AccountRow.tsx](packages/desktop-client/src/components/banksync/AccountRow.tsx)
- [packages/desktop-client/src/components/banksync/EditSyncAccount.tsx](packages/desktop-client/src/components/banksync/EditSyncAccount.tsx)
- [packages/desktop-client/src/components/banksync/FieldMapping.tsx](packages/desktop-client/src/components/banksync/FieldMapping.tsx)
- [packages/desktop-client/src/components/modals/ConfirmUnlinkAccountModal.tsx](packages/desktop-client/src/components/modals/ConfirmUnlinkAccountModal.tsx)
- [packages/desktop-client/src/components/modals/GoCardlessExternalMsgModal.test.tsx](packages/desktop-client/src/components/modals/GoCardlessExternalMsgModal.test.tsx)
- [packages/desktop-client/src/components/modals/GoCardlessExternalMsgModal.tsx](packages/desktop-client/src/components/modals/GoCardlessExternalMsgModal.tsx)
- [packages/desktop-client/src/components/modals/GoCardlessInitialiseModal.tsx](packages/desktop-client/src/components/modals/GoCardlessInitialiseModal.tsx)
- [packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.test.ts](packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.test.ts)
- [packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.tsx](packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.tsx)
- [packages/desktop-client/src/components/modals/SimpleFinInitialiseModal.tsx](packages/desktop-client/src/components/modals/SimpleFinInitialiseModal.tsx)
- [packages/desktop-client/src/components/util/localeToCountry.ts](packages/desktop-client/src/components/util/localeToCountry.ts)
- [packages/desktop-client/src/gocardless.ts](packages/desktop-client/src/gocardless.ts)
- [packages/loot-core/src/platform/server/fetch/index.test.ts](packages/loot-core/src/platform/server/fetch/index.test.ts)
- [packages/loot-core/src/server/accounts/link.ts](packages/loot-core/src/server/accounts/link.ts)
- [packages/loot-core/src/server/accounts/sync.test.ts](packages/loot-core/src/server/accounts/sync.test.ts)
- [packages/loot-core/src/server/accounts/sync.ts](packages/loot-core/src/server/accounts/sync.ts)
- [packages/loot-core/src/server/main.ts](packages/loot-core/src/server/main.ts)
- [packages/loot-core/src/server/server-config.ts](packages/loot-core/src/server/server-config.ts)
- [packages/sync-server/src/app-gocardless/app-gocardless.test.ts](packages/sync-server/src/app-gocardless/app-gocardless.test.ts)
- [packages/sync-server/src/app-gocardless/app-gocardless.ts](packages/sync-server/src/app-gocardless/app-gocardless.ts)
- [packages/sync-server/src/app-gocardless/errors.ts](packages/sync-server/src/app-gocardless/errors.ts)
- [packages/sync-server/src/app-gocardless/gocardless-node.types.ts](packages/sync-server/src/app-gocardless/gocardless-node.types.ts)
- [packages/sync-server/src/app-gocardless/gocardless.types.ts](packages/sync-server/src/app-gocardless/gocardless.types.ts)
- [packages/sync-server/src/app-gocardless/services/gocardless-api.ts](packages/sync-server/src/app-gocardless/services/gocardless-api.ts)
- [packages/sync-server/src/app-gocardless/services/gocardless-service.ts](packages/sync-server/src/app-gocardless/services/gocardless-service.ts)
- [packages/sync-server/src/app-gocardless/services/tests/gocardless-service.spec.ts](packages/sync-server/src/app-gocardless/services/tests/gocardless-service.spec.ts)
- [packages/sync-server/src/app-pluggyai/app-pluggyai.js](packages/sync-server/src/app-pluggyai/app-pluggyai.js)
- [packages/sync-server/src/app-pluggyai/pluggyai-service.js](packages/sync-server/src/app-pluggyai/pluggyai-service.js)
- [packages/sync-server/src/app-secrets.js](packages/sync-server/src/app-secrets.js)
- [packages/sync-server/src/app-simplefin/app-simplefin.js](packages/sync-server/src/app-simplefin/app-simplefin.js)
- [packages/sync-server/src/app-simplefin/app-simplefin.test.js](packages/sync-server/src/app-simplefin/app-simplefin.test.js)
- [packages/sync-server/src/secrets.test.js](packages/sync-server/src/secrets.test.js)
- [packages/sync-server/src/services/secrets-service.js](packages/sync-server/src/services/secrets-service.js)
- [upcoming-release-notes/fix-simplefin-claim-error-reporting.md](upcoming-release-notes/fix-simplefin-claim-error-reporting.md)

</details>



Actual Budget utilizes several server-side integrations to provide automated bank synchronization. These services are managed by the sync-server, which handles secure credential storage, request proxying, and data normalization.

## Overview

Bank aggregation is implemented through a set of specialized handlers in the sync-server. The system supports multiple providers: **GoCardless**, **SimpleFin**, **Pluggy**, **Akahu**, and **Enable Banking**. Each integration follows a similar pattern:
1.  **Secret Management**: Sensitive API keys and tokens are stored in the server's database via the `secretsService`.
2.  **Request Handling**: Express routes receive client requests, attach necessary credentials, and communicate with the provider's API.
3.  **Data Normalization**: Provider-specific transaction formats are converted into Actual's standard internal format.

### System Interaction Diagram

This diagram illustrates how the client interacts with the sync-server to fetch bank data using the SimpleFin integration as an example.

**SimpleFin Data Flow**
```mermaid
sequenceDiagram
    participant C as "desktop-client"
    participant S as "sync-server (app-simplefin.js)"
    participant SEC as "secretsService"
    participant SF as "SimpleFin Bridge API"

    C->>S: POST /accounts
    S->>SEC: get(SecretName.simplefin_accessKey)
    alt No Access Key
        S->>SEC: get(SecretName.simplefin_token)
        S->>SF: POST /claim (with token)
        SF-->>S: accessKey
        S->>SEC: set(SecretName.simplefin_accessKey, key)
    end
    S->>SF: GET /accounts (with accessKey)
    SF-->>S: Raw JSON Accounts
    S-->>C: Normalized Account List
```

Sources: [packages/sync-server/src/app-simplefin/app-simplefin.js:32-82](), [packages/sync-server/src/app-secrets.js:36-81]()

---

## Secrets Management

Actual uses a dedicated `secretsService` to manage sensitive integration credentials. These are stored in the server's SQLite database (`account-db`).

### Implementation Details
*   **Storage**: Secrets are persisted in the `account-db` via the `secretsService` [packages/sync-server/src/services/secrets-service.js:1-10]().
*   **Two-Tier Credentials**: Secrets can be global (managed by admins) or per-budget-file (managed by file owners) [packages/sync-server/src/app-secrets.js:19-34]().
*   **Access Control**: The `canManagePerBudgetFileSecrets` function ensures that only the file owner or an admin can modify secrets associated with a specific `fileId` [packages/sync-server/src/app-secrets.js:32-34]().
*   **Retrieval**: When a `fileId` is provided to `secretsService.get`, it first looks for a budget-specific secret. If not found, it returns `null` rather than falling back to global credentials to ensure isolation [packages/sync-server/src/secrets.test.js:92-96]().

### Supported Secret Names
| Secret Name | Integration | Purpose |
| :--- | :--- | :--- |
| `simplefin_token` | SimpleFin | Initial setup token |
| `simplefin_accessKey` | SimpleFin | Cached bridge access key |
| `gocardless_secretId` | GoCardless | API Identifier |
| `gocardless_secretKey` | GoCardless | API Secret Key |
| `pluggyai_clientId` | Pluggy | API Client ID |
| `pluggyai_clientSecret`| Pluggy | API Client Secret |
| `pluggyai_itemIds` | Pluggy | Comma-separated list of linked items |

Sources: [packages/sync-server/src/app-secrets.js:36-56](), [packages/sync-server/src/app-pluggyai/app-pluggyai.js:96-102](), [packages/sync-server/src/secrets.test.js:15-39]()

---

## Provider Implementations

### GoCardless (formerly Nordigen)
The GoCardless integration focuses on European open banking. The client initiates a "requisition" which redirects the user to their bank's website.

*   **Token Management**: The client calls `gocardless-create-web-token` to generate a link [packages/desktop-client/src/gocardless.ts:26-29]().
*   **Polling**: After the user completes the external flow, the client polls `gocardless-poll-web-token` to retrieve the final access tokens [packages/desktop-client/src/gocardless.ts:38-40]().
*   **Account Discovery**: `getGoCardlessAccounts` fetches the list of accounts authorized by the user [packages/loot-core/src/server/accounts/sync.ts:105-128]().

### SimpleFin
The SimpleFin integration provides access to North American banks. It uses a "claim" process where a one-time token is exchanged for a persistent access key.

*   **Endpoint `/accounts`**: Retrieves the list of available accounts from the SimpleFin bridge [packages/sync-server/src/app-simplefin/app-simplefin.js:33-88]().
*   **Endpoint `/transactions`**: Fetches transactions for specific account IDs starting from a provided `startDate` [packages/sync-server/src/app-simplefin/app-simplefin.js:91-160]().
*   **Normalization**: The `getAccountResponse` function maps SimpleFin's `transactions` and `balance` fields to Actual's schema, handling pending vs. booked status and date conversions [packages/sync-server/src/app-simplefin/app-simplefin.js:169-260]().

### Pluggy.ai
Pluggy is used primarily for South American financial institutions.

*   **Credential Source**: Pluggy supports both global and per-budget-file credentials via `pluggyaiService.getCredentialSource(fileId)` [packages/sync-server/src/app-pluggyai/app-pluggyai.js:49-57]().
*   **Normalization**: Transactions are flattened and normalized in `app-pluggyai.js`. It handles currency conversion, payee name extraction, and status mapping (e.g., mapping `PENDING` to `booked: false`) [packages/sync-server/src/app-pluggyai/app-pluggyai.js:195-246]().

---

## Client-Side Configuration

The `EditSyncAccount` modal allows users to customize how data from these services is imported into their local budget.

*   **Field Mapping**: Users can map specific fields from the bank's JSON response (e.g., `remittanceInformationUnstructured`, `merchant.name`) to Actual's `date`, `payee`, or `notes` fields [packages/desktop-client/src/components/banksync/EditSyncAccount.tsx:36-105]().
*   **Sync Options**: Provides toggles for `importPending`, `reimportDeleted`, and `updateDates` [packages/desktop-client/src/components/banksync/EditSyncAccount.tsx:233-242]().
*   **Reconciliation**: The `reconcileTransactions` function in `loot-core` handles the logic of matching imported transactions against existing ones to prevent duplicates, respecting the `reimportDeleted` preference [packages/loot-core/src/server/accounts/sync.ts:335-375]().

Sources: [packages/desktop-client/src/components/banksync/EditSyncAccount.tsx:150-167](), [packages/loot-core/src/server/accounts/sync.test.ts:135-156]()

---

## Code Entity Mapping

This diagram maps the logical components of the bank sync system to their specific code entities and data flows.

**Bank Sync Entity Map**
```mermaid
graph TD
    subgraph "Request Handlers (sync-server)"
        SF["app-simplefin.js handlers"]
        GC["app-gocardless.ts handlers"]
        PL["app-pluggyai.js handlers"]
    end

    subgraph "Core Logic (loot-core)"
        SYNC["sync.ts: reconcileTransactions"]
        MAP["custom-sync-mapping.ts"]
        CONN["connection.ts: send()"]
    end

    subgraph "Infrastructure"
        SEC["secrets-service.js"]
        DB[("account-db.sqlite")]
    end

    SF --> SEC
    PL --> SEC
    SEC --> DB
    CONN --> GC
    GC --> SYNC
    SYNC --> MAP
```

Sources: [packages/sync-server/src/app-simplefin/app-simplefin.js:11-15](), [packages/sync-server/src/app-pluggyai/app-pluggyai.js:13-16](), [packages/loot-core/src/server/accounts/sync.ts:12-16](), [packages/desktop-client/src/gocardless.ts:1-5]()

## Security and Validation

The sync-server enforces strict ownership checks before allowing bank-related operations:
1.  **Session Validation**: All aggregation endpoints use `validateSessionMiddleware` to ensure the requester is authenticated [packages/sync-server/src/app-secrets.js:17]().
2.  **File Access**: The `canAccessFile` function checks if a user is an admin or has explicit permissions for a specific `fileId` before fetching accounts or transactions [packages/sync-server/src/app-pluggyai/app-pluggyai.js:21-23]().
3.  **SSRF Protection**: For SimpleFin and Enable Banking, the server uses `assertUrlAllowed` and `isBlockedIp` to prevent requests to internal or malicious network addresses [packages/sync-server/src/app-simplefin/app-simplefin.js:9]().

Sources: [packages/sync-server/src/app-pluggyai/app-pluggyai.js:25-59](), [packages/sync-server/src/app-secrets.js:20-34]()

---

# Page: Electron Desktop App

# Electron Desktop App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/e2e/page-models/bootstrap-page.ts](packages/desktop-client/e2e/page-models/bootstrap-page.ts)
- [packages/desktop-client/src/components/HelpMenu.tsx](packages/desktop-client/src/components/HelpMenu.tsx)
- [packages/desktop-electron/e2e/__screenshots__/onboarding.test.ts/Onboarding-checks-the-page-visuals-1-linux.png](packages/desktop-electron/e2e/__screenshots__/onboarding.test.ts/Onboarding-checks-the-page-visuals-1-linux.png)
- [packages/desktop-electron/e2e/__screenshots__/onboarding.test.ts/Onboarding-starts-the-sync-server-and-navigates-to-bootstrap-page-1-linux.png](packages/desktop-electron/e2e/__screenshots__/onboarding.test.ts/Onboarding-starts-the-sync-server-and-navigates-to-bootstrap-page-1-linux.png)
- [packages/desktop-electron/index.ts](packages/desktop-electron/index.ts)
- [packages/desktop-electron/menu.ts](packages/desktop-electron/menu.ts)
- [packages/desktop-electron/preload.ts](packages/desktop-electron/preload.ts)
- [packages/desktop-electron/security.ts](packages/desktop-electron/security.ts)
- [packages/desktop-electron/server.ts](packages/desktop-electron/server.ts)
- [packages/desktop-electron/window-state.ts](packages/desktop-electron/window-state.ts)
- [packages/loot-core/src/types/models/import-transaction.ts](packages/loot-core/src/types/models/import-transaction.ts)
- [packages/loot-core/typings/window.ts](packages/loot-core/typings/window.ts)

</details>



The Electron desktop application serves as a cross-platform wrapper for Actual, providing a native experience with local filesystem access, window management, and specialized background processes. It encapsulates the React frontend and the `loot-core` backend into a single executable, managing the lifecycle of both through Electron's multi-process architecture.

### High-Level Architecture

The desktop application consists of three primary process types:
1.  **Main Process**: Manages the application lifecycle, native menus, and window state [packages/desktop-electron/index.ts:69-71]().
2.  **Renderer Process**: The "Client" window which runs the React UI [packages/desktop-electron/index.ts:69]().
3.  **Utility Processes**: Background processes created via `utilityProcess.fork` to run the `loot-core` backend and an optional local sync server [packages/desktop-electron/index.ts:185-189]().

#### System Process Relationship
This diagram illustrates how the Electron Main process orchestrates the different components of the desktop suite.

```mermaid
graph TD
    subgraph "Electron_Main_Process"
        Main["index.ts (Main)"]
        Menu["menu.ts (Native Menu)"]
        WinState["window-state.ts"]
    end

    subgraph "Renderer_Process"
        UI["Desktop Client (React)"]
        Preload["preload.ts (Context Bridge)"]
    end

    subgraph "Utility_Processes"
        Backend["server.ts (loot-core)"]
        SyncServer["Sync Server (Local)"]
    end

    Main -->|Manages| UI
    Main -->|Forks| Backend
    Main -->|Forks| SyncServer
    Main -->|Loads/Saves| WinState
    Main -->|Sets| Menu
    UI -->|Invoke/Send| Preload
    Preload -->|IPC| Main
    Main -->|Message Passing| Backend
```
**Sources:** [packages/desktop-electron/index.ts:69-71](), [packages/desktop-electron/index.ts:185-189](), [packages/desktop-electron/menu.ts:4-10](), [packages/desktop-electron/preload.ts:14-111]()

---

### Electron Main Process

The entry point for the desktop application is `packages/desktop-electron/index.ts`. It is responsible for initializing the environment, setting up security protocols, and managing the `BrowserWindow` instance.

Key responsibilities include:
*   **Window Management**: Persisting and restoring window dimensions and positions using `window-state.ts` [packages/desktop-electron/window-state.ts:49-56]().
*   **Native Menus**: Constructing the system menu bar, including platform-specific logic for macOS [packages/desktop-electron/menu.ts:126-175]().
*   **IPC Communication**: Routing messages between the UI renderer and the background backend process. The main process listens for 'message' events and forwards them to the client window [packages/desktop-electron/index.ts:201-216]().
*   **Protocol Registration**: Registering the `app://` scheme to handle local asset loading [packages/desktop-electron/index.ts:47-49]().

For details, see [Electron Main Process](#11.1).

**Sources:** [packages/desktop-electron/index.ts:1-49](), [packages/desktop-electron/window-state.ts:1-12](), [packages/desktop-electron/menu.ts:126-175]()

---

### Desktop Platform Shims

Actual uses a platform abstraction layer to allow the same core logic to run in both web browsers and the Electron desktop app. The `loot-core` package is initialized within a utility process by `server.ts` [packages/desktop-electron/server.ts:34-46]().

In the Electron environment:
*   **Communication**: The `preload.ts` script exposes an `Actual` object to the renderer's global `window` scope using `contextBridge` [packages/desktop-electron/preload.ts:14-111](). This bridge maps high-level UI requests to `ipcRenderer.invoke` calls.
*   **Filesystem**: Directly accesses the local disk using Node.js `fs` APIs, unlike the browser version. Data is stored in directories defined by `ACTUAL_DATA_DIR` and `ACTUAL_DOCUMENT_DIR` [packages/desktop-electron/index.ts:58-64]().
*   **Security**: `security.ts` enforces strict policies, including disabling `nodeIntegration` and preventing navigation to untrusted origins [packages/desktop-electron/security.ts:3-19]().

#### Bridge Mapping: Code Entity to API
The following diagram maps how the `Actual` global object in the renderer communicates with the Main process.

```mermaid
graph LR
    subgraph "Renderer_Space"
        HelpMenu["HelpMenu.tsx"]
        WindowActual["window.Actual"]
    end

    subgraph "Preload_Bridge"
        Preload["preload.ts"]
    end

    subgraph "Main_Process_Space"
        IPCMain["ipcMain.handle"]
        Shell["shell.openExternal"]
    end

    HelpMenu -->|Calls| WindowActual
    WindowActual -->|"openURLInBrowser()"| Preload
    Preload -->|"ipcRenderer.invoke('open-external-url')"| IPCMain
    IPCMain -->|Executes| Shell
```

For details, see [Desktop Platform Shims](#11.2).

**Sources:** [packages/desktop-electron/preload.ts:14-111](), [packages/desktop-electron/index.ts:58-65](), [packages/desktop-electron/security.ts:1-33](), [packages/desktop-client/src/components/HelpMenu.tsx:37-39]()

---

### Desktop Specific Features

The desktop application includes features not available in the standard web deployment:
*   **Local Sync Server**: The ability to spin up a local instance of the sync server within the app [packages/desktop-electron/index.ts:219-250]().
*   **OAuth Callback Server**: A temporary local HTTP server (port 3010) to handle OpenID Connect authentication redirects [packages/desktop-electron/index.ts:93-140]().
*   **Native Dialogs**: Integration with system file pickers for importing and exporting data via `openFileDialog` and `saveFile` [packages/desktop-electron/preload.ts:50-64]().
*   **Keyboard Shortcuts**: Native menu accelerators for Undo/Redo that trigger JavaScript actions (`__actionsForMenu.undo()`) in the renderer [packages/desktop-electron/menu.ts:67-92]().

| Feature | Implementation Detail | Source |
| :--- | :--- | :--- |
| **Window State** | Persisted to `window.json` in user data dir | [packages/desktop-electron/window-state.ts:51-56]() |
| **Security** | Sandbox and context isolation configured in `security.ts` | [packages/desktop-electron/security.ts:3-19]() |
| **Logging** | Backend logs piped to Main and then to Renderer console | [packages/desktop-electron/index.ts:77-91]() |
| **Global Prefs** | Stored in `global-store.json` for app-wide settings | [packages/desktop-electron/index.ts:146-161]() |

**Sources:** [packages/desktop-electron/index.ts:93-140](), [packages/desktop-electron/index.ts:219-250](), [packages/desktop-electron/menu.ts:67-92](), [packages/desktop-client/src/components/HelpMenu.tsx:83-90]()

---

# Page: Electron Main Process

# Electron Main Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/e2e/page-models/bootstrap-page.ts](packages/desktop-client/e2e/page-models/bootstrap-page.ts)
- [packages/desktop-client/src/components/HelpMenu.tsx](packages/desktop-client/src/components/HelpMenu.tsx)
- [packages/desktop-electron/e2e/__screenshots__/onboarding.test.ts/Onboarding-checks-the-page-visuals-1-linux.png](packages/desktop-electron/e2e/__screenshots__/onboarding.test.ts/Onboarding-checks-the-page-visuals-1-linux.png)
- [packages/desktop-electron/e2e/__screenshots__/onboarding.test.ts/Onboarding-starts-the-sync-server-and-navigates-to-bootstrap-page-1-linux.png](packages/desktop-electron/e2e/__screenshots__/onboarding.test.ts/Onboarding-starts-the-sync-server-and-navigates-to-bootstrap-page-1-linux.png)
- [packages/desktop-electron/index.ts](packages/desktop-electron/index.ts)
- [packages/desktop-electron/menu.ts](packages/desktop-electron/menu.ts)
- [packages/desktop-electron/preload.ts](packages/desktop-electron/preload.ts)
- [packages/desktop-electron/security.ts](packages/desktop-electron/security.ts)
- [packages/desktop-electron/server.ts](packages/desktop-electron/server.ts)
- [packages/desktop-electron/window-state.ts](packages/desktop-electron/window-state.ts)
- [packages/loot-core/src/types/models/import-transaction.ts](packages/loot-core/src/types/models/import-transaction.ts)
- [packages/loot-core/typings/window.ts](packages/loot-core/typings/window.ts)

</details>



The Electron main process serves as the orchestration layer for the Actual desktop application. It is responsible for managing the application lifecycle, spawning background worker processes for the backend logic, handling window state persistence, and managing native operating system integrations such as menus and file dialogs.

## Application Initialization

The entry point for the desktop application is `packages/desktop-electron/index.ts`. Upon startup, the process configures the environment, registers custom protocols, and initializes the primary UI window.

### Environment Configuration
The main process determines if it is running in a development, production, or testing (Playwright) environment [packages/desktop-electron/index.ts:38-44](). It sets critical paths for data storage:
*   `ACTUAL_DOCUMENT_DIR`: Typically the user's Documents folder [packages/desktop-electron/index.ts:58-60]().
*   `ACTUAL_DATA_DIR`: The application data folder (userData) [packages/desktop-electron/index.ts:62-65]().

### Process Architecture
Actual uses a multi-process architecture to keep the UI responsive. The main process forks "Utility Processes" to handle heavy lifting:
1.  **Server Process**: Runs the core budgeting logic (`loot-core`). It is spawned via `utilityProcess.fork` [packages/desktop-electron/index.ts:185-189]().
2.  **Sync Server Process**: An optional local instance of the Actual sync server for users who want to keep data local to their machine but use the sync architecture [packages/desktop-electron/index.ts:219-227]().

### Data Flow: Process Initialization
The following diagram illustrates the startup sequence and process forking.

**Process Startup and Forking**
```mermaid
sequenceDiagram
    participant M as "Electron Main Process"
    participant C as "Client Window (Renderer)"
    participant S as "Server Process (Utility)"
    
    M->>M: "loadGlobalPrefs()"
    M->>S: "utilityProcess.fork('server.js')"
    S->>S: "lazyLoadBackend()"
    S->>S: "bundle.initApp()"
    M->>C: "new BrowserWindow()"
    C->>M: "IPC: 'get-bootstrap-data'"
    M-->>C: "Reply with version/isDev"
```
Sources: [packages/desktop-electron/index.ts:163-189](), [packages/desktop-electron/server.ts:5-46](), [packages/desktop-electron/preload.ts:11-12]().

## Window State Management

Actual persists the window dimensions, position, and zoom level across restarts. This logic is encapsulated in `packages/desktop-electron/window-state.ts`.

*   **Retrieval**: On startup, `get()` is called to load state from `window.json` in the data directory [packages/desktop-electron/window-state.ts:133-158]().
*   **Validation**: The `validateState` function ensures the window isn't placed outside the bounds of currently connected monitors (e.g., if a second monitor was disconnected) [packages/desktop-electron/window-state.ts:86-131]().
*   **Persistence**: The `listen` function attaches a listener to the `close` event of the `BrowserWindow` to save the current bounds, maximized state, and fullscreen state via `saveState` [packages/desktop-electron/window-state.ts:49-73]().

Sources: [packages/desktop-electron/window-state.ts:21-56](), [packages/desktop-electron/index.ts:30-33]().

## Native Menus and OS Integration

Native menus are constructed in `packages/desktop-electron/menu.ts`. While much of the Actual UI is rendered in HTML, certain OS-level features require native menu items to support global keyboard shortcuts.

### Menu Structure
The menu template includes standard "File", "Edit", "View", and "Window" menus [packages/desktop-electron/menu.ts:5-124](). 
*   **macOS Specifics**: On Darwin platforms, the menu is adjusted to include the application-name menu and standard macOS roles like `hide` and `quit` [packages/desktop-electron/menu.ts:126-175]().
*   **Undo/Redo Bridge**: The native Edit menu bridges to the React application's internal undo/redo system by executing JavaScript in the renderer window: `__actionsForMenu.undo()` and `__actionsForMenu.redo()` [packages/desktop-electron/menu.ts:68-91]().

### IPC Communication
The main process acts as a message broker between the `clientWin` (Renderer) and the `serverProcess` (Utility Process).

| Channel | Direction | Purpose |
| :--- | :--- | :--- |
| `message` | Server -> Main -> Client | Forwards backend replies, errors, and push notifications to the UI [packages/desktop-electron/index.ts:201-212](). |
| `open-external-url` | Client -> Main | Requests the OS to open a URL in the default browser via `shell.openExternal` [packages/desktop-electron/preload.ts:66-68](). |
| `save-file-dialog` | Client -> Main | Invokes the native OS save dialog [packages/desktop-electron/preload.ts:54-64](). |
| `set-theme` | Client -> Main | Updates the application theme preference [packages/desktop-electron/preload.ts:89-91](). |

Sources: [packages/desktop-electron/index.ts:12-19](), [packages/desktop-electron/menu.ts:4-178](), [packages/desktop-electron/preload.ts:14-111]().

## OAuth and OpenID Connect
The main process includes a lightweight HTTP server to handle OAuth/OIDC callbacks. This is necessary because some authentication providers require a `http://localhost` redirect URI which is not directly available to the `app://` protocol.

*   **Server Lifecycle**: `createOAuthServer` starts a server on port 3010 [packages/desktop-electron/index.ts:93-102]().
*   **Token Handling**: When a token is received via the `token` query parameter, the main process instructs the `clientWin` to load the callback URL (`/openid-cb?token=...`) and then shuts down the temporary server [packages/desktop-electron/index.ts:103-128]().

Sources: [packages/desktop-electron/index.ts:93-140]().

## Implementation Mapping

The following diagram maps natural language concepts to the specific code entities in the Electron package.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "Main Process Entities"
        INDEX["index.ts (Main Entry)"]
        WSTATE["window-state.ts (Persistence)"]
        MENU["menu.ts (Native UI)"]
        PRELOAD["preload.ts (Context Bridge)"]
    end

    subgraph "Lifecycle Functions"
        INIT["createBackgroundProcess()"]
        LOAD["loadGlobalPrefs()"]
        SAVE["saveState()"]
        OAUTH["createOAuthServer()"]
    end

    subgraph "Electron Classes"
        BW["BrowserWindow"]
        UP["UtilityProcess"]
        IPC["ipcMain"]
    end

    INDEX --> INIT
    INDEX --> LOAD
    INDEX --> OAUTH
    INIT --> UP
    WSTATE --> SAVE
    SAVE --> BW
    INDEX --> BW
    INDEX --> IPC
    INDEX --> MENU
    PRELOAD --> IPC
```
Sources: [packages/desktop-electron/index.ts:69-73](), [packages/desktop-electron/window-state.ts:34-47](), [packages/desktop-electron/index.ts:163-189](), [packages/desktop-electron/preload.ts:14-32]().

---

# Page: Desktop Platform Shims

# Desktop Platform Shims

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/browser-preload.js](packages/desktop-client/src/browser-preload.js)
- [packages/desktop-client/src/components/manager/subscribe/OpenIdCallback.ts](packages/desktop-client/src/components/manager/subscribe/OpenIdCallback.ts)
- [packages/desktop-client/src/shared-browser-server.ts](packages/desktop-client/src/shared-browser-server.ts)
- [packages/loot-core/src/platform/client/browser-preload/index.ts](packages/loot-core/src/platform/client/browser-preload/index.ts)
- [packages/loot-core/src/platform/client/browser-preload/start.ts](packages/loot-core/src/platform/client/browser-preload/start.ts)
- [packages/loot-core/src/platform/client/browser-preload/worker-bridge.ts](packages/loot-core/src/platform/client/browser-preload/worker-bridge.ts)
- [packages/loot-core/src/platform/client/browser-server/coordinator.test.ts](packages/loot-core/src/platform/client/browser-server/coordinator.test.ts)
- [packages/loot-core/src/platform/client/browser-server/coordinator.ts](packages/loot-core/src/platform/client/browser-server/coordinator.ts)
- [packages/loot-core/src/platform/server/sqlite/index.electron.ts](packages/loot-core/src/platform/server/sqlite/index.electron.ts)
- [packages/loot-core/src/platform/server/sqlite/index.ts](packages/loot-core/src/platform/server/sqlite/index.ts)
- [packages/loot-core/src/platform/server/sqlite/types.ts](packages/loot-core/src/platform/server/sqlite/types.ts)
- [packages/loot-core/src/server/accounts/payees.ts](packages/loot-core/src/server/accounts/payees.ts)
- [packages/loot-core/src/server/aql/compiler.test.ts](packages/loot-core/src/server/aql/compiler.test.ts)
- [packages/loot-core/src/server/aql/compiler.ts](packages/loot-core/src/server/aql/compiler.ts)
- [packages/loot-core/src/server/aql/exec.test.ts](packages/loot-core/src/server/aql/exec.test.ts)
- [packages/loot-core/src/server/aql/schema/executors.ts](packages/loot-core/src/server/aql/schema/executors.ts)
- [packages/loot-core/src/server/update.ts](packages/loot-core/src/server/update.ts)
- [packages/loot-core/src/shared/environment.ts](packages/loot-core/src/shared/environment.ts)
- [packages/loot-core/src/shared/platform.api.ts](packages/loot-core/src/shared/platform.api.ts)
- [packages/loot-core/src/shared/platform.electron.ts](packages/loot-core/src/shared/platform.electron.ts)
- [packages/loot-core/src/shared/platform.ts](packages/loot-core/src/shared/platform.ts)
- [packages/loot-core/typings/absurd-sql.ts](packages/loot-core/typings/absurd-sql.ts)
- [upcoming-release-notes/aql-omit-empty-where.md](upcoming-release-notes/aql-omit-empty-where.md)

</details>



The Desktop Platform Shims provide a unified interface for `loot-core` to interact with the underlying operating system, whether running in a web browser or as a standalone Electron application. This layer abstracts differences in file system access, database engines, and inter-process communication (IPC).

## Platform Abstraction Layer

Actual Budget utilizes a shim pattern to swap implementations at build time. While the browser environment relies on IndexedDB and WASM-based SQLite (via `absurd-sql`), the Electron environment leverages native Node.js capabilities and high-performance native modules like `better-sqlite3`.

### Browser vs. Desktop Initialization
The initialization process differs significantly based on the platform. In the browser, `startBrowserBackend` manages the complexity of multi-tab coordination using a `SharedWorker` or a fallback direct `Worker` [packages/loot-core/src/platform/client/browser-preload/start.ts:34-42](). In contrast, the Electron shim for SQLite requires no special initialization as the native binary is linked at runtime [packages/loot-core/src/platform/server/sqlite/index.electron.ts:23-25]().

**Entity Mapping: Platform Detection**

| Code Entity | Purpose | Implementation |
| :--- | :--- | :--- |
| `isBrowser` | Boolean flag for web env | `true` in shared platform [packages/loot-core/src/shared/platform.ts:21-21](), `false` in Electron [packages/loot-core/src/shared/platform.electron.ts:19-19]() |
| `OS` | Detects Host OS | Uses `navigator.platform` in web [packages/loot-core/src/shared/platform.ts:15-19]() and `os.platform()` in Electron [packages/loot-core/src/shared/platform.electron.ts:11-17]() |
| `WorkerBridge` | IPC abstraction | Wraps `MessagePort` for SharedWorker coordination [packages/loot-core/src/platform/client/browser-preload/worker-bridge.ts:26-38]() |

```mermaid
graph TD
    subgraph "Platform Entry Points"
        A["startBrowserBackend"] --> B{"SharedWorker available?"}
        B -- "Yes" --> C["WorkerBridge (Leader/Follower)"]
        B -- "No/Forced" --> D["Direct Web Worker"]
    end

    subgraph "Electron Shim Layer"
        E["index.electron.ts"] --> F["better-sqlite3"]
        E --> G["Native FS"]
    end

    C --> H["loot-core/server"]
    D --> H
    F --> H
```
Sources: [packages/loot-core/src/platform/client/browser-preload/start.ts:34-109](), [packages/loot-core/src/shared/platform.ts:1-37](), [packages/loot-core/src/shared/platform.electron.ts:1-24]()

## SQLite Implementation Differences

The primary distinction in the Desktop shim is the use of `better-sqlite3` instead of a WASM-based SQL engine. This allows for direct synchronous access to the filesystem and better performance for complex queries.

### Native SQLite Configuration
The `openDatabase` function initializes a new `SQL` instance from `better-sqlite3` [packages/loot-core/src/platform/server/sqlite/index.electron.ts:113-114](). Because the standard SQLite build often lacks full Unicode support, the shim manually registers custom functions to ensure consistency with the browser version:
*   `UNICODE_LOWER` and `UNICODE_UPPER`: Case-folding using JS `toLowerCase()`/`toUpperCase()` [packages/loot-core/src/platform/server/sqlite/index.electron.ts:117-122]().
*   `UNICODE_LIKE`: A custom implementation of the `LIKE` operator [packages/loot-core/src/platform/server/sqlite/index.electron.ts:123-123]().
*   `REGEXP`: Enables regex support within SQL queries [packages/loot-core/src/platform/server/sqlite/index.electron.ts:124-124]().
*   `NORMALISE`: Used for string normalization in search [packages/loot-core/src/platform/server/sqlite/index.electron.ts:125-125]().

### Transaction Management
The shim provides two types of transactions:
1.  **Synchronous**: Standard `db.transaction(fn)()` provided by `better-sqlite3` [packages/loot-core/src/platform/server/sqlite/index.electron.ts:74-76]().
2.  **Asynchronous**: A custom `asyncTransaction` implementation that manages `transactionDepth` to support nested transactions [packages/loot-core/src/platform/server/sqlite/index.electron.ts:83-93](). It explicitly uses `BEGIN TRANSACTION` and `COMMIT` via `db.exec` [packages/loot-core/src/platform/server/sqlite/index.electron.ts:91-106]().

**Data Flow: SQLite Operation**

```mermaid
graph TD
    subgraph "AQL Compiler Layer"
        A["q('table')"] --> B["generateSQLWithState"]
        B --> C["AQL Compiler"]
    end

    subgraph "Electron SQLite Shim"
        C --> D["runQuery"]
        D --> E["verifyParamTypes"]
        E --> F["stmt.all() / stmt.run()"]
    end

    subgraph "Native Layer"
        F --> G["better-sqlite3"]
        G --> H[".sqlite file on disk"]
    end

    style H stroke-dasharray: 5 5
```
Sources: [packages/loot-core/src/platform/server/sqlite/index.electron.ts:1-144](), [packages/loot-core/src/server/aql/compiler.ts:49-192]()

## Filesystem and Data Export

The Electron shim leverages the local filesystem for operations that would require complex blob handling in the browser.

### Database Export
When exporting a budget, the Electron shim:
1.  Generates a unique temporary filename in the data directory [packages/loot-core/src/platform/server/sqlite/index.electron.ts:136-136]().
2.  Uses the native SQLite `backup` API to save the database to that file [packages/loot-core/src/platform/server/sqlite/index.electron.ts:138-138]().
3.  Reads the file back as binary data [packages/loot-core/src/platform/server/sqlite/index.electron.ts:140-140]().
4.  Cleans up the temporary file before returning the data [packages/loot-core/src/platform/server/sqlite/index.electron.ts:141-143]().

### Parameter Verification
To prevent runtime crashes and ensure data integrity, `runQuery` calls `verifyParamTypes` [packages/loot-core/src/platform/server/sqlite/index.electron.ts:44-46](). This utility ensures that all parameters passed to a query are either `string`, `number`, or `null` [packages/loot-core/src/platform/server/sqlite/index.electron.ts:14-21]().

## Browser Preload & Workers
In the browser environment, the `browser-preload.js` file installs global variables expected by the app [packages/desktop-client/src/browser-preload.js:81-84](). It handles platform-specific overrides, such as forcing a direct worker for Playwright tests, iOS, or OpenID callbacks [packages/desktop-client/src/browser-preload.js:54-59]().

### File Dialogs
The browser shim implements `openFileDialog` by creating a hidden `<input type="file">` element [packages/desktop-client/src/browser-preload.js:147-154](). It handles specific MIME type overrides for Safari on iOS to ensure file extensions like `.qfx` are selectable [packages/desktop-client/src/browser-preload.js:128-140]().

Sources: [packages/loot-core/src/platform/server/sqlite/index.electron.ts:1-144](), [packages/desktop-client/src/browser-preload.js:1-218](), [packages/loot-core/src/platform/client/browser-preload/worker-bridge.ts:1-220]()

---

# Page: Programmatic API & CLI

# Programmatic API & CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/api/methods.test.ts](packages/api/methods.test.ts)
- [packages/api/methods.ts](packages/api/methods.ts)
- [packages/api/models.ts](packages/api/models.ts)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/src/commands/accounts.test.ts](packages/cli/src/commands/accounts.test.ts)
- [packages/cli/src/commands/accounts.ts](packages/cli/src/commands/accounts.ts)
- [packages/cli/src/commands/budgets.ts](packages/cli/src/commands/budgets.ts)
- [packages/cli/src/commands/query.test.ts](packages/cli/src/commands/query.test.ts)
- [packages/cli/src/commands/query.ts](packages/cli/src/commands/query.ts)
- [packages/cli/src/config.ts](packages/cli/src/config.ts)
- [packages/cli/src/output.test.ts](packages/cli/src/output.test.ts)
- [packages/cli/src/output.ts](packages/cli/src/output.ts)
- [packages/cli/src/utils.ts](packages/cli/src/utils.ts)
- [packages/desktop-client/e2e/data/ynab5-demo-budget.json](packages/desktop-client/e2e/data/ynab5-demo-budget.json)
- [packages/docs/docs/api/cli.md](packages/docs/docs/api/cli.md)
- [packages/docs/docs/api/reference.md](packages/docs/docs/api/reference.md)
- [packages/loot-core/src/server/api-models.ts](packages/loot-core/src/server/api-models.ts)
- [packages/loot-core/src/server/api.test.ts](packages/loot-core/src/server/api.test.ts)
- [packages/loot-core/src/server/api.ts](packages/loot-core/src/server/api.ts)
- [packages/loot-core/src/server/budgetfiles/app.ts](packages/loot-core/src/server/budgetfiles/app.ts)
- [packages/loot-core/src/server/budgetfiles/backups.ts](packages/loot-core/src/server/budgetfiles/backups.ts)
- [packages/loot-core/src/server/importers/ynab4.ts](packages/loot-core/src/server/importers/ynab4.ts)
- [packages/loot-core/src/server/importers/ynab5-types.ts](packages/loot-core/src/server/importers/ynab5-types.ts)
- [packages/loot-core/src/server/importers/ynab5.test.ts](packages/loot-core/src/server/importers/ynab5.test.ts)
- [packages/loot-core/src/server/importers/ynab5.ts](packages/loot-core/src/server/importers/ynab5.ts)
- [packages/loot-core/src/types/api-handlers.ts](packages/loot-core/src/types/api-handlers.ts)

</details>



The Actual Budget ecosystem provides powerful tools for programmatic interaction and terminal-based management. This is achieved through two primary packages: `@actual-app/api`, a Node.js library for automation, and `@actual-app/cli`, a command-line interface for manual or scripted budget operations.

### Architectural Relationship

The API and CLI act as clients to the `loot-core` server logic. While the standard web UI communicates with the server via a message-passing system, the API wraps these messages into convenient asynchronous functions. The CLI, in turn, consumes the API to provide terminal commands.

#### API Communication Flow
The following diagram illustrates how programmatic calls translate from high-level methods to the core system.

**Natural Language to Code Entity Space: API Execution**
```mermaid
graph TD
    subgraph "Consumer Space"
        UserScript["User Script"]
        CLI["@actual-app/cli"]
    end

    subgraph "API Layer (@actual-app/api)"
        Methods["methods.ts"]
        Connection["connection.ts"]
    end

    subgraph "Server Space (loot-core)"
        APIHandler["server/api.ts"]
        Mutator["withMutation wrapper"]
        Handlers["server/api-handlers.ts"]
    end

    UserScript -->|calls| Methods
    CLI -->|calls| Methods
    Methods -->|send()| Connection
    Connection -->|IPC/Message| APIHandler
    APIHandler -->|wrapped by| Mutator
    Mutator -->|dispatches to| Handlers
```
**Sources:** [packages/api/methods.ts:1-20](), [packages/loot-core/src/server/api.ts:57-84](), [packages/loot-core/src/types/api-handlers.ts:36-250]()

---

## Node.js API (`@actual-app/api`)

The `@actual-app/api` package is the official Node.js library for interacting with Actual Budget. It allows developers to automate transaction imports, adjust budget allocations, and query financial data using ActualQL.

### Core Features
- **Budget Management:** Load, download, and sync budget files programmatically [packages/api/methods.ts:38-51]().
- **Transaction Operations:** Add, update, delete, and import transactions with support for deduplication [packages/api/methods.ts:163-212]().
- **Budgeting:** Set category amounts and carryover flags for specific months [packages/api/methods.ts:147-161]().
- **Querying:** Execute complex data retrievals via `aqlQuery` [packages/api/methods.ts:135-137]().
- **Import/Export:** Support for Actual zip exports and YNAB4/YNAB5 migrations [packages/api/methods.ts:59-95](), [packages/loot-core/src/server/importers/ynab5.ts:1-30]().

### Safety and Transactions
Most API operations that modify data are wrapped in a `withMutation` helper. This ensures that:
1. The operation is atomic.
2. Undo history is disabled for programmatic changes to prevent cluttering the UI's undo stack [packages/loot-core/src/server/api.ts:57-82]().
3. Sync events are broadcast to other connected clients (e.g., if the web UI is open) [packages/loot-core/src/server/api.ts:72-77]().

For details on specific methods and data models, see [Node.js & Browser API](#12.1).

**Sources:** [packages/loot-core/src/server/api.ts:57-84](), [packages/api/methods.ts:1-272]()

---

## CLI Tool (`@actual-app/cli`)

The `@actual-app/cli` package provides a terminal interface for users who prefer the command line or need to integrate Actual into shell scripts. Unlike the internal Server CLI used for hosting, this tool is a client that connects to a running Actual sync server [packages/docs/docs/api/cli.md:5-11]().

### Configuration & Security
The CLI supports multiple configuration methods, resolved in the following priority:
1. **CLI Flags:** `--server-url`, `--sync-id`, `--password`, etc [packages/docs/docs/api/cli.md:42-53]().
2. **Environment Variables:** `ACTUAL_SERVER_URL`, `ACTUAL_PASSWORD`, `ACTUAL_SESSION_TOKEN` [packages/docs/docs/api/cli.md:33-38]().
3. **Config Files:** Supports `.actualrc` or `actual.config.json` via `cosmiconfig` [packages/docs/docs/api/cli.md:54-72]().

### Command Overview
| Category | Example Commands |
| :--- | :--- |
| **Accounts** | `list`, `create`, `balance`, `close`, `reopen` [packages/docs/docs/api/cli.md:97-120]() |
| **Budgets** | `list`, `download`, `sync`, `set-amount`, `hold-next-month` [packages/docs/docs/api/cli.md:122-151]() |
| **Transactions** | `list`, `add`, `import`, `update`, `delete` [packages/docs/docs/api/cli.md:185-205]() |
| **Metadata** | `categories list`, `payees merge`, `tags create`, `rules list` [packages/docs/docs/api/cli.md:153-238]() |

**Sources:** [packages/docs/docs/api/cli.md:95-238](), [packages/cli/README.md:105-121]()

### Data Handling
The CLI uses **integer cents** for all monetary inputs (e.g., `5000` for $50.00) to ensure precision [packages/cli/README.md:151-158](). It also implements a local caching layer for budget data to improve performance during rapid sequential requests [packages/cli/README.md:164-165]().

For details on installation and command syntax, see [CLI Tool](#12.2).

---

## Entity Mapping

The API and CLI interact with entities defined in the `loot-core` server models. The following diagram maps the high-level API concepts to the underlying code entities.

**Natural Language to Code Entity Space: Entity Models**
```mermaid
graph LR
    subgraph "API Entities (api-models.ts)"
        AA["APIAccountEntity"]
        AC["APICategoryEntity"]
        AS["APIScheduleEntity"]
        AF["APIFileEntity"]
    end

    subgraph "Core Models (types/models.ts)"
        RA["AccountEntity"]
        RC["CategoryEntity"]
        RS["ScheduleEntity"]
        RF["RemoteFile"]
    end

    AA -- "accountModel.toExternal" --> RA
    AC -- "categoryModel.toExternal" --> RC
    AS -- "scheduleModel.toExternal" --> RS
    AF -- "remoteFileModel.toExternal" --> RF
```
**Sources:** [packages/loot-core/src/server/api-models.ts:14-245](), [packages/loot-core/src/types/models.ts:1-28]()

### Comparison of Access Methods

| Feature | @actual-app/api | @actual-app/cli |
| :--- | :--- | :--- |
| **Primary Use** | Custom JS/TS scripts, integrations | Manual terminal use, shell scripts |
| **Environment** | Node.js, Browser | Terminal (via Node.js) |
| **Data Format** | JSON Objects / TypeScript Types | JSON, Table, or CSV [packages/docs/docs/api/cli.md:51]() |
| **Authentication** | API methods (`loadBudget`, `downloadBudget`) | Env vars, Flags, or Config file |
| **Querying** | `aqlQuery(query)` [packages/api/methods.ts:135]() | `actual query run --table ...` [packages/cli/README.md:144]() |

**Sources:** [packages/api/methods.ts:78-137](), [packages/docs/docs/api/cli.md:29-53](), [packages/cli/README.md:144-147]()

---

# Page: Node.js & Browser API

# Node.js & Browser API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/api/methods.test.ts](packages/api/methods.test.ts)
- [packages/api/methods.ts](packages/api/methods.ts)
- [packages/api/models.ts](packages/api/models.ts)
- [packages/desktop-client/e2e/data/ynab5-demo-budget.json](packages/desktop-client/e2e/data/ynab5-demo-budget.json)
- [packages/desktop-client/src/browser-preload.js](packages/desktop-client/src/browser-preload.js)
- [packages/desktop-client/src/components/manager/subscribe/OpenIdCallback.ts](packages/desktop-client/src/components/manager/subscribe/OpenIdCallback.ts)
- [packages/desktop-client/src/shared-browser-server.ts](packages/desktop-client/src/shared-browser-server.ts)
- [packages/docs/docs/api/reference.md](packages/docs/docs/api/reference.md)
- [packages/loot-core/src/platform/client/browser-preload/index.ts](packages/loot-core/src/platform/client/browser-preload/index.ts)
- [packages/loot-core/src/platform/client/browser-preload/start.ts](packages/loot-core/src/platform/client/browser-preload/start.ts)
- [packages/loot-core/src/platform/client/browser-preload/worker-bridge.ts](packages/loot-core/src/platform/client/browser-preload/worker-bridge.ts)
- [packages/loot-core/src/platform/client/browser-server/coordinator.test.ts](packages/loot-core/src/platform/client/browser-server/coordinator.test.ts)
- [packages/loot-core/src/platform/client/browser-server/coordinator.ts](packages/loot-core/src/platform/client/browser-server/coordinator.ts)
- [packages/loot-core/src/server/accounts/payees.ts](packages/loot-core/src/server/accounts/payees.ts)
- [packages/loot-core/src/server/api-models.ts](packages/loot-core/src/server/api-models.ts)
- [packages/loot-core/src/server/api.test.ts](packages/loot-core/src/server/api.test.ts)
- [packages/loot-core/src/server/api.ts](packages/loot-core/src/server/api.ts)
- [packages/loot-core/src/server/budgetfiles/app.ts](packages/loot-core/src/server/budgetfiles/app.ts)
- [packages/loot-core/src/server/budgetfiles/backups.ts](packages/loot-core/src/server/budgetfiles/backups.ts)
- [packages/loot-core/src/server/importers/ynab4.ts](packages/loot-core/src/server/importers/ynab4.ts)
- [packages/loot-core/src/server/importers/ynab5-types.ts](packages/loot-core/src/server/importers/ynab5-types.ts)
- [packages/loot-core/src/server/importers/ynab5.test.ts](packages/loot-core/src/server/importers/ynab5.test.ts)
- [packages/loot-core/src/server/importers/ynab5.ts](packages/loot-core/src/server/importers/ynab5.ts)
- [packages/loot-core/src/shared/environment.ts](packages/loot-core/src/shared/environment.ts)
- [packages/loot-core/src/shared/platform.api.ts](packages/loot-core/src/shared/platform.api.ts)
- [packages/loot-core/src/shared/platform.electron.ts](packages/loot-core/src/shared/platform.electron.ts)
- [packages/loot-core/src/shared/platform.ts](packages/loot-core/src/shared/platform.ts)
- [packages/loot-core/src/types/api-handlers.ts](packages/loot-core/src/types/api-handlers.ts)
- [packages/loot-core/typings/absurd-sql.ts](packages/loot-core/typings/absurd-sql.ts)

</details>



The `@actual-app/api` package provides full programmatic access to the Actual Budget engine. It allows developers to interact with budgets in a "headless" mode, enabling the automation of transaction imports, data exports, and custom budget manipulations `[packages/docs/docs/api/index.md:1-13]()`.

## Architecture & Data Flow

The API functions as a client that communicates with a local or remote backend engine. In Node.js, it typically connects to a running Actual Server, while in the browser, it initializes a Web Worker running the engine via WebAssembly `[packages/docs/docs/api/index.md:108-111]()`.

### Client-Server Communication
The API utilizes a `send` utility to dispatch commands to the backend handlers `[packages/api/methods.ts:1-10]()`. These handlers are defined in the core server logic and are wrapped in a `withMutation` decorator to ensure data consistency and trigger synchronization events across connected clients `[packages/loot-core/src/server/api.ts:57-84]()`.

### Browser-Based API Capability
In a browser context, the API is initialized via `browser-preload.js`, which starts the backend using `startBrowserBackend` `[packages/desktop-client/src/browser-preload.js:44-59]()`. This setup supports multi-tab coordination through a `SharedBrowserServerWorker` `[packages/desktop-client/src/browser-preload.js:52-53]()`.

**API Interaction Diagram**
This diagram shows the relationship between the public API methods and the internal server handlers.

```mermaid
graph TD
    subgraph "Public API (@actual-app/api)"
        [api.loadBudget] --> [send_load]
        [api.addTransactions] --> [send_add]
        [api.runImport] --> [send_import]
    end

    subgraph "Core Server (loot-core)"
        [send_load] -- "IPC/Message" --> [handlers_api/load-budget]
        [send_add] -- "IPC/Message" --> [handlers_api/transactions-add]
        
        [handlers_api/transactions-add] --> [withMutation]
        [withMutation] --> [runMutator]
        [runMutator] --> [db_operations]
        [db_operations] --> [SQLite_DB]
        
        [runMutator] -- "on success" --> [connection.send_sync-event]
    end

    [connection.send_sync-event] -- "Notify UI" --> [FinancesApp]
```
**Sources:** `[packages/api/methods.ts:38-40]()`, `[packages/loot-core/src/server/api.ts:57-84]()`, `[packages/loot-core/src/server/api.ts:161-176]()`, `[packages/desktop-client/src/browser-preload.js:44-59]()`.

## Data Models

The API uses "External" versions of internal entities to simplify interaction, often converting boolean flags (like `closed`) to/from the 1/0 integers used in the SQLite database `[packages/loot-core/src/server/api-models.ts:23-42]()`.

| Entity | Code Reference | Key Fields |
| :--- | :--- | :--- |
| **Account** | `APIAccountEntity` | `id`, `name`, `offbudget`, `closed`, `balance_current` |
| **Category** | `APICategoryEntity` | `id`, `name`, `group_id`, `is_income`, `hidden` |
| **Transaction** | `TransactionEntity` | `id`, `account`, `amount`, `date`, `payee`, `notes`, `imported_id` |
| **Schedule** | `APIScheduleEntity` | `name`, `payee`, `account`, `amount`, `amountOp`, `date` |
| **Tag** | `APITagEntity` | `id`, `tag`, `color`, `description` |

**Sources:** `[packages/loot-core/src/server/api-models.ts:14-18]()`, `[packages/loot-core/src/server/api-models.ts:45-50]()`, `[packages/loot-core/src/server/api-models.ts:126-129]()`, `[packages/loot-core/src/server/api-models.ts:186-198]()`.

## Key Functionality

### Initialization and Connection
To use the API in Node.js, you must first call `init` with server credentials and a local data directory `[packages/docs/docs/api/index.md:52-60]()`. In the browser, the global `Actual` object is exposed via `browser-preload.js` `[packages/desktop-client/src/browser-preload.js:81-91]()`.

### Budget Mutations
Mutations are wrapped in `withMutation` `[packages/loot-core/src/server/api.ts:57-60]()`. This wrapper:
1. Disables the Undo system for API calls to prevent cluttering the user's undo history `[packages/loot-core/src/server/api.ts:81-81]()`.
2. Checks for changes in the `messages_crdt` table `[packages/loot-core/src/server/api.ts:66-69]()`.
3. Dispatches a `sync-event` to other connected clients (like the Desktop or Web UI) so they refresh automatically `[packages/loot-core/src/server/api.ts:72-77]()`.

### Batch Processing
For high-volume updates, the API provides batching methods to group database operations into a single transaction, significantly improving performance `[packages/loot-core/src/server/api.ts:129-150]()`.

*   **`batchBudgetUpdates(func)`**: Groups standard budget changes `[packages/api/methods.ts:118-125]()`.
*   **`runImport(name, func)`**: Specifically for creating a new budget and performing a bulk import `[packages/api/methods.ts:24-36]()`.

### Transaction Management
Transactions can be added or imported. The `importTransactions` method includes logic for duplicate detection and handling `[packages/api/methods.ts:179-193]()`.

```mermaid
graph LR
    [Input_Data] --> [api.importTransactions]
    [api.importTransactions] --> [handlers_api/transactions-import]
    [handlers_api/transactions-import] --> [ImportTransactionsOpts]
    [ImportTransactionsOpts] --> [dryRun_Check]
    [dryRun_Check] --> [db.insertTransaction]
```
**Sources:** `[packages/api/methods.ts:179-193]()`, `[packages/loot-core/src/server/api.ts:28-28]()`, `[packages/loot-core/src/types/api-handlers.ts:105-110]()`.

## Advanced Usage Patterns

### Custom Querying (AQL)
The API supports Actual Query Language (AQL) through `aqlQuery` `[packages/api/methods.ts:135-137]()`. This allows complex filtering of transactions and categories directly from the engine using the `q` utility `[packages/api/methods.ts:22-22]()`.

### Budgeting Automation
The API allows setting budget amounts and carryover flags per month/category `[packages/api/methods.ts:147-161]()`.
*   **`setBudgetAmount(month, categoryId, value)`**: Updates the budgeted amount for a specific category in a specific month `[packages/api/methods.ts:147-153]()`.
*   **`setBudgetCarryover(month, categoryId, flag)`**: Toggles the "carryover overspending" feature for a category `[packages/api/methods.ts:155-161]()`.

### Importers
Actual includes specific logic for importing from other platforms like YNAB4 and YNAB5. These importers map external data structures to Actual's internal models, including handling of frequencies and patterns for schedules `[packages/loot-core/src/server/importers/ynab5.ts:108-168]()` and account/category mapping `[packages/loot-core/src/server/importers/ynab4.ts:14-110]()`.

**Sources:** `[packages/api/methods.ts:135-161]()`, `[packages/loot-core/src/server/importers/ynab5.ts:108-168]()`, `[packages/loot-core/src/server/importers/ynab4.ts:14-110]()`.

---

# Page: CLI Tool

# CLI Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/src/commands/accounts.test.ts](packages/cli/src/commands/accounts.test.ts)
- [packages/cli/src/commands/accounts.ts](packages/cli/src/commands/accounts.ts)
- [packages/cli/src/commands/budgets.ts](packages/cli/src/commands/budgets.ts)
- [packages/cli/src/commands/query.test.ts](packages/cli/src/commands/query.test.ts)
- [packages/cli/src/commands/query.ts](packages/cli/src/commands/query.ts)
- [packages/cli/src/config.ts](packages/cli/src/config.ts)
- [packages/cli/src/output.test.ts](packages/cli/src/output.test.ts)
- [packages/cli/src/output.ts](packages/cli/src/output.ts)
- [packages/cli/src/utils.ts](packages/cli/src/utils.ts)
- [packages/docs/docs/api/cli.md](packages/docs/docs/api/cli.md)

</details>



The `@actual-app/cli` package provides a command-line interface for interacting with Actual Budget data. It functions as a bridge between the terminal and a running Actual sync server, allowing users to query and modify budgets, accounts, transactions, and rules programmatically [packages/docs/docs/api/cli.md:5-7]().

## Overview and Configuration

The CLI does not operate on local budget files directly; it requires a connection to a sync server [packages/cli/README.md:5-6](). It utilizes `cosmiconfig` to resolve settings from multiple sources in a specific priority order [packages/cli/src/config.ts:110-129]().

### Configuration Priority
1.  **CLI Flags**: Highest priority (e.g., `--server-url`, `--sync-id`) [packages/cli/src/config.ts:152-167]().
2.  **Environment Variables**: Prefixed with `ACTUAL_` (e.g., `ACTUAL_SERVER_URL`) [packages/cli/src/config.ts:153-168]().
3.  **Config Files**: Searches for `.actualrc`, `actual.config.json`, or an `actual` key in `package.json` [packages/cli/src/config.ts:111-123]().
4.  **Global Config**: Searches in the system global configuration directory (e.g., `~/.config/actual/config.json`) [packages/docs/docs/api/cli.md:65-71]().

### Configuration Resolution Logic
The `resolveConfig` function consolidates these inputs into a `CliConfig` object used by the application lifecycle [packages/cli/src/config.ts:147-235]().

| Variable | CLI Flag | Config Key | Description |
| :--- | :--- | :--- | :--- |
| `ACTUAL_SERVER_URL` | `--server-url` | `serverUrl` | Sync server URL (Required) [packages/cli/src/config.ts:180-184]() |
| `ACTUAL_PASSWORD` | `--password` | `password` | Server password [packages/cli/src/config.ts:158-159]() |
| `ACTUAL_SESSION_TOKEN`| `--session-token`| `sessionToken` | Alternative to password [packages/cli/src/config.ts:161-164]() |
| `ACTUAL_SYNC_ID` | `--sync-id` | `syncId` | Budget Sync ID [packages/cli/src/config.ts:166-167]() |
| `ACTUAL_DATA_DIR` | `--data-dir` | `dataDir` | Local cache directory [packages/cli/src/config.ts:169-173]() |

Sources: [packages/cli/src/config.ts:8-37](), [packages/cli/src/config.ts:147-235](), [packages/docs/docs/api/cli.md:31-82]()

## System Architecture and Data Flow

The CLI is built on top of the `@actual-app/api` package. It manages a local cache of the budget to allow for rapid sequential requests without hitting the server for every operation [packages/cli/README.md:162-165]().

### Connection Lifecycle
Every command execution that interacts with budget data is wrapped in the `withConnection` utility. This ensures the API is initialized, the budget is downloaded or opened, and changes are synced back to the server [packages/cli/src/commands/accounts.ts:17-40]().

### Data Flow Diagram
This diagram illustrates the flow from a CLI command through the configuration layer to the API and Sync Server.

```mermaid
graph TD
    subgraph "CLI Execution Space"
        User["User Command"] -- "actual accounts list" --> Commander["Commander.js Registry"]
        Commander -- "Calls Action" --> Action["Command Action (e.g., registerAccountsCommand)"]
        Action -- "Wraps with" --> withConnection["withConnection (#connection)"]
    end

    subgraph "Configuration Layer"
        withConnection -- "resolveConfig" --> Config["resolveConfig (config.ts)"]
        Config -- "Search" --> Cosmiconfig["cosmiconfig"]
        Config -- "Read" --> Env["process.env"]
    end

    subgraph "Code Entity Space"
        withConnection -- "init API" --> ActualAPI["@actual-app/api"]
        ActualAPI -- "Sync/Download" --> SyncServer["Actual Sync Server"]
        ActualAPI -- "Local Storage" --> SQLite["Local SQLite Cache (dataDir)"]
    end

    Action -- "Call" --> API_Method["api.getAccounts()"]
    API_Method -- "Return Data" --> Formatter["formatOutput (output.ts)"]
    Formatter -- "Stdout" --> Console["Terminal Output"]
```
Sources: [packages/cli/src/commands/accounts.ts:8-20](), [packages/cli/src/config.ts:147-151](), [packages/cli/src/output.ts:28-42](), [packages/cli/README.md:162-165]()

## Commands and Implementation

The CLI organizes functionality into command groups. Most commands perform a transformation on the input (like converting decimal dollars to integer cents) before calling the underlying API.

### Account Management
Implemented in `packages/cli/src/commands/accounts.ts`, these commands handle account lifecycles.
*   **List**: Retrieves accounts via `api.getAccounts()`, filters by status, and fetches balances via `api.getAccountBalance()` [packages/cli/src/commands/accounts.ts:20-29]().
*   **Create**: Requires a name and balance. Note: All input amounts are treated as integer cents [packages/cli/src/commands/accounts.ts:54-62]().

### Budget Management
Implemented in `packages/cli/src/commands/budgets.ts`, providing month-level budget control.
*   **Month View**: Retrieves budget data for a specific `YYYY-MM` via `api.getBudgetMonth(month)` [packages/cli/src/commands/budgets.ts:64-74]().
*   **Set Amount**: Modifies category allocations using `api.setBudgetAmount` [packages/cli/src/commands/budgets.ts:76-96]().

### ActualQL Querying
The `query` command allows raw access to the database using ActualQL [packages/cli/src/commands/query.ts:1-217]().

| Flag | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `--table` | Target table | Validated against `TABLE_SCHEMA` [packages/cli/src/commands/query.ts:42-105]() |
| `--filter` | JSON filter | Parsed and passed to `api.q().filter()` [packages/cli/src/commands/query.ts:191]() |
| `--order-by` | Sorting | Parsed by `parseOrderBy` into AQL format [packages/cli/src/commands/query.ts:13-39]() |
| `--last` | Shortcut | Sets `limit`, `orderBy: date:desc`, and default fields [packages/cli/src/commands/query.ts:182-198]() |

### Output Formatting
The `formatOutput` function handles three formats: `json` (default), `table`, and `csv` [packages/cli/src/output.ts:28-42]().

*   **Amount Conversion**: Fields defined in `AMOUNT_FIELDS` (e.g., `amount`, `balance`, `budgeted`) are automatically converted from integer cents to decimal strings (divided by 100) for `table` and `csv` formats [packages/cli/src/output.ts:6-24]().
*   **CSV Safety**: To prevent CSV injection, values starting with formula triggers (`=`, `+`, `-`, `@`, `\t`, `\r`) are prefixed with a single quote [packages/cli/src/output.ts:96-104]().

Sources: [packages/cli/src/commands/accounts.ts:1-184](), [packages/cli/src/commands/query.ts:1-217](), [packages/cli/src/output.ts:1-123](), [packages/cli/src/commands/budgets.ts:1-153]()

## Technical Implementation Details

### Amount Convention
Internally, Actual Budget stores all currency as integers to avoid floating-point errors. The CLI maintains this for JSON output but abstracts it for human-readable formats.

```mermaid
graph LR
    Input["Input: --amount 5000"] --> Parse["parseIntFlag (utils.ts)"]
    Parse --> API["api.setBudgetAmount(5000)"]
    API --> DB["SQLite: 5000"]
    DB --> OutputJSON["JSON Output: 5000"]
    DB --> OutputTable["Table/CSV Output: 50.00"]
    
    subgraph "Logic in output.ts"
        OutputTable -- "value / 100" --> formatCellValue["formatCellValue()"]
    end
```
Sources: [packages/cli/src/output.ts:21-26](), [packages/cli/src/commands/accounts.ts:49-54](), [packages/cli/README.md:149-158](), [packages/cli/src/utils.ts:14-20]()

### Security and Formula Injection
The CLI implements protections against formula injection when exporting to CSV. This is handled by checking against `FORMULA_TRIGGERS` regex in the output layer [packages/cli/src/output.ts:96-106]().

Sources: [packages/cli/src/output.ts:96-118]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.yarnrc.yml](.yarnrc.yml)
- [package.json](package.json)
- [packages/api/methods.test.ts](packages/api/methods.test.ts)
- [packages/api/methods.ts](packages/api/methods.ts)
- [packages/api/models.ts](packages/api/models.ts)
- [packages/api/package.json](packages/api/package.json)
- [packages/ci-actions/package.json](packages/ci-actions/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/component-library/package.json](packages/component-library/package.json)
- [packages/crdt/package.json](packages/crdt/package.json)
- [packages/desktop-client/e2e/data/ynab5-demo-budget.json](packages/desktop-client/e2e/data/ynab5-demo-budget.json)
- [packages/desktop-client/package.json](packages/desktop-client/package.json)
- [packages/desktop-client/src/components/accounts/Reconcile.test.tsx](packages/desktop-client/src/components/accounts/Reconcile.test.tsx)
- [packages/desktop-client/src/components/accounts/Reconcile.tsx](packages/desktop-client/src/components/accounts/Reconcile.tsx)
- [packages/desktop-client/src/components/banksync/EditSyncAccount.tsx](packages/desktop-client/src/components/banksync/EditSyncAccount.tsx)
- [packages/desktop-client/src/components/banksync/FieldMapping.tsx](packages/desktop-client/src/components/banksync/FieldMapping.tsx)
- [packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.test.ts](packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.test.ts)
- [packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.tsx](packages/desktop-client/src/components/modals/SelectLinkedAccountsModal.tsx)
- [packages/desktop-client/src/components/reports/Overview.tsx](packages/desktop-client/src/components/reports/Overview.tsx)
- [packages/desktop-client/src/components/reports/ReportRouter.tsx](packages/desktop-client/src/components/reports/ReportRouter.tsx)
- [packages/desktop-client/src/components/settings/Currency.tsx](packages/desktop-client/src/components/settings/Currency.tsx)
- [packages/desktop-client/src/components/settings/Experimental.tsx](packages/desktop-client/src/components/settings/Experimental.tsx)
- [packages/desktop-client/src/hooks/useFeatureFlag.ts](packages/desktop-client/src/hooks/useFeatureFlag.ts)
- [packages/desktop-client/src/hooks/useFormat.ts](packages/desktop-client/src/hooks/useFormat.ts)
- [packages/desktop-client/src/hooks/usePreviewTransactions.test.ts](packages/desktop-client/src/hooks/usePreviewTransactions.test.ts)
- [packages/desktop-client/src/hooks/usePreviewTransactions.ts](packages/desktop-client/src/hooks/usePreviewTransactions.ts)
- [packages/desktop-electron/package.json](packages/desktop-electron/package.json)
- [packages/docs/blog/2026-08-08-release-26-8-1.md](packages/docs/blog/2026-08-08-release-26-8-1.md)
- [packages/docs/docs/api/reference.md](packages/docs/docs/api/reference.md)
- [packages/docs/docs/releases.md](packages/docs/docs/releases.md)
- [packages/eslint-plugin-actual/package.json](packages/eslint-plugin-actual/package.json)
- [packages/loot-core/migrations/1783004650757_schedule_sort_order.sql](packages/loot-core/migrations/1783004650757_schedule_sort_order.sql)
- [packages/loot-core/package.json](packages/loot-core/package.json)
- [packages/loot-core/src/server/accounts/link.ts](packages/loot-core/src/server/accounts/link.ts)
- [packages/loot-core/src/server/accounts/sync.test.ts](packages/loot-core/src/server/accounts/sync.test.ts)
- [packages/loot-core/src/server/accounts/sync.ts](packages/loot-core/src/server/accounts/sync.ts)
- [packages/loot-core/src/server/api-models.ts](packages/loot-core/src/server/api-models.ts)
- [packages/loot-core/src/server/api.test.ts](packages/loot-core/src/server/api.test.ts)
- [packages/loot-core/src/server/api.ts](packages/loot-core/src/server/api.ts)
- [packages/loot-core/src/server/aql/schema/index.ts](packages/loot-core/src/server/aql/schema/index.ts)
- [packages/loot-core/src/server/budgetfiles/app.ts](packages/loot-core/src/server/budgetfiles/app.ts)
- [packages/loot-core/src/server/budgetfiles/backups.ts](packages/loot-core/src/server/budgetfiles/backups.ts)
- [packages/loot-core/src/server/dashboard/app.test.ts](packages/loot-core/src/server/dashboard/app.test.ts)
- [packages/loot-core/src/server/dashboard/app.ts](packages/loot-core/src/server/dashboard/app.ts)
- [packages/loot-core/src/server/db/index.test.ts](packages/loot-core/src/server/db/index.test.ts)
- [packages/loot-core/src/server/db/index.ts](packages/loot-core/src/server/db/index.ts)
- [packages/loot-core/src/server/db/types/index.ts](packages/loot-core/src/server/db/types/index.ts)
- [packages/loot-core/src/server/importers/ynab4.ts](packages/loot-core/src/server/importers/ynab4.ts)
- [packages/loot-core/src/server/importers/ynab5-types.ts](packages/loot-core/src/server/importers/ynab5-types.ts)
- [packages/loot-core/src/server/importers/ynab5.test.ts](packages/loot-core/src/server/importers/ynab5.test.ts)
- [packages/loot-core/src/server/importers/ynab5.ts](packages/loot-core/src/server/importers/ynab5.ts)
- [packages/loot-core/src/server/main.ts](packages/loot-core/src/server/main.ts)
- [packages/loot-core/src/server/schedules/app.test.ts](packages/loot-core/src/server/schedules/app.test.ts)
- [packages/loot-core/src/server/schedules/app.ts](packages/loot-core/src/server/schedules/app.ts)
- [packages/loot-core/src/server/server-config.ts](packages/loot-core/src/server/server-config.ts)
- [packages/loot-core/src/shared/arithmetic.test.ts](packages/loot-core/src/shared/arithmetic.test.ts)
- [packages/loot-core/src/shared/arithmetic.ts](packages/loot-core/src/shared/arithmetic.ts)
- [packages/loot-core/src/shared/currencies.ts](packages/loot-core/src/shared/currencies.ts)
- [packages/loot-core/src/shared/util.test.ts](packages/loot-core/src/shared/util.test.ts)
- [packages/loot-core/src/shared/util.ts](packages/loot-core/src/shared/util.ts)
- [packages/loot-core/src/types/api-handlers.ts](packages/loot-core/src/types/api-handlers.ts)
- [packages/loot-core/src/types/models/dashboard.ts](packages/loot-core/src/types/models/dashboard.ts)
- [packages/loot-core/src/types/models/schedule.ts](packages/loot-core/src/types/models/schedule.ts)
- [packages/loot-core/src/types/prefs.ts](packages/loot-core/src/types/prefs.ts)
- [packages/mobile-client/package.json](packages/mobile-client/package.json)
- [packages/plugins-service/package.json](packages/plugins-service/package.json)
- [packages/sync-server/package.json](packages/sync-server/package.json)
- [packages/sync-server/src/app-pluggyai/app-pluggyai.js](packages/sync-server/src/app-pluggyai/app-pluggyai.js)
- [packages/sync-server/src/app-pluggyai/pluggyai-service.js](packages/sync-server/src/app-pluggyai/pluggyai-service.js)
- [upcoming-release-notes/add-uyu-currency.md](upcoming-release-notes/add-uyu-currency.md)
- [upcoming-release-notes/ils-currency-added.md](upcoming-release-notes/ils-currency-added.md)
- [yarn.lock](yarn.lock)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used throughout the Actual Budget project. It serves as a technical reference for engineers to understand the mapping between financial domain language and the underlying implementation.

## Core System Concepts

### CRDT (Conflict-free Replicated Data Type)
Actual uses a hybrid CRDT approach to manage data synchronization across multiple devices without a central "source of truth" that can resolve conflicts via locking. It relies on a Merkle tree to track the state of the dataset and detect differences between clients.
*   **Merkle Clock**: A combination of a Hybrid Logical Clock (HLC) and a Merkle tree used to track causal history and detect sync points. Implementation found in `packages/crdt/src/crdt/merkle.ts` and `packages/crdt/src/crdt/timestamp.ts`.
*   **Message Generation**: Every change in the system is converted into a message that is applied locally and then queued for synchronization [packages/loot-core/src/server/sync/index.ts]().

### Handlers
The primary pattern for communication between the frontend (Client) and the backend logic (Server/Worker). Handlers are registered in a central registry and invoked via a dispatch system.
*   **Implementation**: Defined in `packages/loot-core/src/types/handlers.ts` and registered in `packages/loot-core/src/server/main.ts`.
*   **Usage**: The frontend calls `send('handler-name', args)` which the `connection` layer routes to the appropriate function in the `loot-core` server [packages/loot-core/src/server/main.ts:216-223]().

### AQL (Actual Query Language)
A custom query abstraction used to interface with the underlying SQLite database. It allows for a chainable, functional API to build SQL queries.
*   **Implementation**: Logic resides in `packages/loot-core/src/server/aql/index.ts`.
*   **Usage**: Accessed via the `q` function [packages/loot-core/src/shared/query.ts]() and executed via `aqlQuery` [packages/loot-core/src/server/main.ts:71-72]().

---

## Domain Terms & Code Entities

| Term | Definition | Code Entity / Pointer |
| :--- | :--- | :--- |
| **Account** | A financial entity (Bank, Cash, Credit Card) containing transactions. | `AccountEntity` in [packages/loot-core/src/types/models/index.ts]() |
| **Payee** | The entity receiving or sending money in a transaction. | `PayeeEntity` in [packages/loot-core/src/types/models/index.ts]() |
| **Category** | A budget bucket where money is allocated. | `CategoryEntity` in [packages/loot-core/src/types/models/index.ts]() |
| **Rule** | Automation logic applied to transactions during import or manual entry. | `packages/loot-core/src/server/rules/` |
| **Schedule** | A template for recurring transactions or budget goals. | `packages/loot-core/src/server/schedules/` |
| **Budget File** | The collection of all data for a single user's financial state (SQLite DB + metadata). | `packages/loot-core/src/server/budgetfiles/` |

**Sources:** [packages/loot-core/src/server/main.ts:130-152](), [packages/loot-core/src/server/accounts/sync.ts:32-36]()

---

## Technical Architecture Mapping

### Data Flow: Natural Language to Code Entity
The following diagram illustrates how a user action (Natural Language Space) translates into specific code entities and data structures (Code Entity Space).

**Transaction Import Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
    A["User clicks 'Sync'"] --> B["Bank provides JSON data"]
    B --> C["Transactions appear in UI"]
    end

    subgraph "Code Entity Space"
    B --> D["downloadGoCardlessTransactions"]
    D --> E["runRules"]
    E --> F["batchUpdateTransactions"]
    F --> G["batchMessages (CRDT)"]
    G --> H["db.update ('transactions')"]
    end

    style D stroke-dasharray: 5 5
    style G stroke-width:2px
```
**Sources:** [packages/loot-core/src/server/accounts/sync.ts:130-187](), [packages/loot-core/src/server/accounts/sync.ts:14-16]()

---

## Formatting & Arithmetic

### Integer Amounts
To avoid floating-point errors, Actual stores all currency amounts as integers. 
*   **Conversion**: `amountToInteger` and `integerToAmount` utilities [packages/loot-core/src/shared/util.ts:8]().
*   **Precision**: Most currencies use 2 decimal places (stored as `amount * 100`), but this is configurable per currency [packages/loot-core/src/shared/currencies.ts:76-78]().

### Number Formats
The system supports multiple international number formats (e.g., `comma-dot` for `1,234.56` or `dot-comma` for `1.234,56`).
*   **Implementation**: `NUMBER_FORMATS` constant and `getNumberFormat` helper [packages/loot-core/src/shared/util.ts:264-276]().

---

## Feature Flags & Preferences

Actual uses a multi-tiered preference system to manage application state and experimental features.

*   **Synced Prefs**: Preferences that are synchronized across devices via CRDT (e.g., `flags.goalTemplatesEnabled`).
*   **Local Prefs**: Preferences stored only on the current device (e.g., `isSidebarExpanded`).
*   **Feature Flags**: Used to gate experimental features like `sankeyReport` or `formulaMode` [packages/desktop-client/src/components/settings/Experimental.tsx:168-223]().
*   **Server Prefs**: Preferences managed by the sync server, often for administrative or multi-user settings [packages/desktop-client/src/components/settings/Experimental.tsx:95-125]().

### System Lifecycle Diagram
This diagram maps the application initialization steps to the internal functions.

**Initialization Sequence**
```mermaid
sequenceDiagram
    participant U as "User/Browser"
    participant M as "initApp (main.ts)"
    participant S as "sqlite.init"
    participant FS as "fs.init"
    participant C as "connection.init"

    U->>M: "initApp(isDev, socketName)"
    activate M
    M->>S: "init()"
    M->>FS: "init()"
    M->>M: "setupDocumentsDir()"
    M->>M: "setServer(url)"
    M->>C: "init(socketName, app.handlers)"
    deactivate M
    Note over M,S: "System ready for Handlers"
```
**Sources:** [packages/loot-core/src/server/main.ts:187-228]()

---

## Abbreviations & Jargon

*   **kcab**: Backend (backwards spelling). Often refers to the background worker or core logic [package.json:28-31]().
*   **Loot**: The internal legacy name for the core library (`loot-core`) [packages/loot-core/package.json:2]().
*   **Sync Server**: The self-hosted component that facilitates message passing between clients [packages/sync-server/package.json]().
*   **Envelope Budgeting**: The methodology where money is allocated to categories (envelopes) before it is spent.
*   **Tracking Account**: An account that is not included in the budget "envelopes" but whose balance is tracked (e.g., investment accounts).
*   **HLC (Hybrid Logical Clock)**: A timestamp mechanism used by the CRDT system to order events without perfectly synchronized wall clocks.

**Sources:** [package.json:28-31](), [packages/loot-core/package.json:2](), [packages/sync-server/package.json:2-4]()