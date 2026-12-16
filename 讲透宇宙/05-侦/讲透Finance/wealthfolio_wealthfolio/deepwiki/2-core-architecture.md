<!-- source: DeepWiki mcp.deepwiki.com · repo wealthfolio/wealthfolio · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [apps/frontend/package.json](apps/frontend/package.json)
- [apps/frontend/src/adapters/adapter-command-parity.test.ts](apps/frontend/src/adapters/adapter-command-parity.test.ts)
- [apps/frontend/src/adapters/web/core.ts](apps/frontend/src/adapters/web/core.ts)
- [apps/frontend/src/adapters/web/index.ts](apps/frontend/src/adapters/web/index.ts)
- [apps/frontend/src/lib/query-keys.ts](apps/frontend/src/lib/query-keys.ts)
- [apps/server/src/api/spending.rs](apps/server/src/api/spending.rs)
- [apps/server/src/main_lib.rs](apps/server/src/main_lib.rs)
- [apps/tauri/gen/apple/project.yml](apps/tauri/gen/apple/project.yml)
- [apps/tauri/gen/apple/wealthfolio-app_iOS/Info.plist](apps/tauri/gen/apple/wealthfolio-app_iOS/Info.plist)
- [apps/tauri/src/commands/spending.rs](apps/tauri/src/commands/spending.rs)
- [apps/tauri/src/context/providers.rs](apps/tauri/src/context/providers.rs)
- [apps/tauri/src/context/registry.rs](apps/tauri/src/context/registry.rs)
- [apps/tauri/src/lib.rs](apps/tauri/src/lib.rs)
- [apps/tauri/tauri.conf.json](apps/tauri/tauri.conf.json)
- [package.json](package.json)
- [packages/addon-dev-tools/package.json](packages/addon-dev-tools/package.json)
- [packages/addon-sdk/package.json](packages/addon-sdk/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



Wealthfolio utilizes a layered architecture designed for platform parity, allowing the same React frontend to operate seamlessly across desktop (Tauri), mobile (Tauri/iOS/Android), and web (Axum) environments. The system is built on a shared Rust core that manages the portfolio engine, market data, and storage.

## System Overview

The architecture is divided into four primary layers:

1.  **Frontend (React):** A single-page application (SPA) that uses a build-time adapter pattern to communicate with the backend.
2.  **Bridge Layer:**
    *   **Tauri IPC:** Used for desktop and mobile builds to call Rust functions directly.
    *   **Axum REST:** Used for the self-hosted web version to expose the same functionality over HTTP.
3.  **Service Layer (Rust Core):** The "brain" of the application, containing business logic for portfolio calculations, market data orchestration, and background workers.
4.  **Storage Layer (SQLite):** A local-first persistence layer using Diesel ORM and a serialized write actor pattern.

### High-Level Component Interaction

This diagram illustrates how the frontend interacts with different backend shells using the adapter pattern.

```mermaid
graph TD
    subgraph "Frontend Layer"
        UI["React UI (apps/frontend)"]
        Adapter["Frontend Adapter System"]
    end

    subgraph "Bridge Layer"
        TauriIPC["Tauri IPC Bridge"]
        AxumREST["Axum REST Server (apps/server)"]
    end

    subgraph "Rust Backend (Shared Core)"
        SC["ServiceContext"]
        PE["Portfolio Engine"]
        MD["Market Data System"]
        DE["Domain Event Sink"]
    end

    subgraph "Persistence"
        DB[("SQLite DB")]
        WA["Write Actor"]
    end

    UI --> Adapter
    Adapter -- "BUILD_TARGET=tauri" --> TauriIPC
    Adapter -- "BUILD_TARGET=web" --> AxumREST
    
    TauriIPC --> SC
    AxumREST --> SC
    
    SC --> PE
    SC --> MD
    SC --> DE
    
    PE --> WA
    WA --> DB
```
**Sources:** [apps/frontend/package.json:16-20](), [apps/frontend/src/adapters/web/core.ts:7-15](), [apps/tauri/src/context/registry.rs:1-10]()

---

## Frontend Adapter System

The frontend abstracts backend communication through an adapter system. At build time, the `BUILD_TARGET` environment variable determines whether the app uses `invoke` (Tauri) or `fetch` (Web) [apps/frontend/package.json:16-20](). 

The `COMMANDS` registry [apps/frontend/src/adapters/web/core.ts:29-124]() maps internal command names to their respective REST endpoints or Tauri commands, ensuring that adding a new feature requires minimal platform-specific code.

For details, see [Frontend Adapter System & Platform Parity](#2.1).

## Tauri Desktop & Mobile Shell

The Tauri shell (`apps/tauri`) serves as the entry point for desktop and mobile applications. It initializes the `ServiceContext` [apps/tauri/src/context/providers.rs:66-68](), which acts as a dependency injection container for all Rust services. 

The shell also manages platform-specific features like the system menu [apps/tauri/src/lib.rs:118-134](), the auto-updater [apps/tauri/src/lib.rs:138](), and background workers for market data synchronization [apps/tauri/src/lib.rs:188-197]().

For details, see [Tauri Desktop & Mobile Shell](#2.2).

## Axum Web Server

For self-hosting and web access, the Axum server (`apps/server`) wraps the shared Rust core in a RESTful API. It mirrors the Tauri command structure, providing endpoints for all portfolio operations [apps/frontend/src/adapters/web/core.ts:29-124](). It includes a robust authentication system and handles the application lifecycle in a standard server environment.

For details, see [Axum Web Server & Self-Hosting](#2.3).

## Service Context & Dependency Injection

Central to the Rust backend is the `ServiceContext` (in Tauri) or `AppState` (in Server). This structure holds `Arc` (atomic reference counted) handles to every service in the system, ensuring thread-safe access to business logic.

| Entity | Role | Code Location |
| :--- | :--- | :--- |
| `ServiceContext` | Container for all core services in Tauri | [apps/tauri/src/context/registry.rs:1-10]() |
| `AppState` | Axum state container mirroring ServiceContext | [apps/server/src/main_lib.rs:65-132]() |
| `initialize_context` | Orchestrates DB migrations and service instantiation | [apps/tauri/src/context/providers.rs:66-200]() |

**Sources:** [apps/tauri/src/context/providers.rs:66-113](), [apps/server/src/main_lib.rs:65-132]()

## Background Workers & Domain Events

Wealthfolio uses an asynchronous event-driven model for side effects. When a mutation occurs (e.g., an activity is recorded), a `DomainEvent` is emitted to a `DomainEventSink` [apps/tauri/src/context/providers.rs:111-113](). 

A background `queue_worker` [apps/tauri/src/lib.rs:161-167]() processes these events to trigger portfolio recalculations, sync outbox updates, or market data refreshes without blocking the main UI thread.

For details, see [Domain Events & Background Workers](#2.4).

## Storage Layer

Data persistence is handled by the `wealthfolio-storage-sqlite` crate. It uses **Diesel ORM** for type-safe queries and a **Write Actor** pattern (`write_actor`) [apps/tauri/src/context/providers.rs:74-79]() to serialize all database writes. This prevents SQLite locking issues in highly concurrent environments like the multi-threaded Tauri or Axum runtimes.

For details, see [SQLite Storage Layer & Migrations](#2.5).

### Code Entity Mapping: Data Flow

```mermaid
graph LR
    subgraph "Frontend"
        A["useQuery / useMutation"] --> B["Adapter (shared/portfolio.ts)"]
    end

    subgraph "Bridge (Tauri Example)"
        B --> C["commands::portfolio::recalculate_portfolio"]
    end

    subgraph "Core Services"
        C --> D["PortfolioService"]
        D --> E["SnapshotService"]
    end

    subgraph "Persistence"
        E --> F["write_actor::spawn_writer"]
        F --> G[("SQLite: snapshots table")]
    end
```
**Sources:** [apps/frontend/src/adapters/shared/portfolio.ts:176](), [apps/tauri/src/context/providers.rs:74-79](), [apps/server/src/main_lib.rs:79]()

---

