# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTICE](NOTICE)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)

</details>



ArtCraft is an open-source "IDE for artists" desktop application designed for interactive AI image, video, and audio creation [README.md:1-30](). It enables artists to compose in 2D, stage scenes in 3D, and interface with multiple AI models and providers with precise visual tooling [README.md:30]().

This repository houses the client-side ecosystem of ArtCraft, comprising a Tauri desktop application, a React/Nx frontend, a pure-Rust native `egui` application, and shared Rust API client and schema crates that communicate with the remote hosted ArtCraft backend services.

For detailed information on specific subsystems, refer to the child pages:
- **System Components**: [System Components](#1.1) — Major architectural components and remote service communication.
- **Monorepo Structure**: [Monorepo Structure](#1.2) — Cargo workspace layout and Nx/npm frontend workspace organization.
- **Technology Stack**: [Technology Stack](#1.3) — Core technologies including Rust, Tauri 2, React, Three.js, and SQLite.
- **Developer Setup & Local Tooling**: [Developer Setup & Local Tooling](#1.4) — Build prerequisites, local launchers, and environment configuration.

**Sources:** [README.md:1-30]()

---

## High-Level System Architecture

ArtCraft bridges creative user interfaces with external AI providers and hosted backend services. The client architecture divides into two primary desktop clients (the Tauri/React desktop app and the pure-Rust `artcraft-native` client) which share underlying API client and schema crates.

```mermaid
graph TB
    subgraph "Client Applications"
        TauriApp["Tauri Desktop App<br/>crates/desktop/artcraft"]
        ReactFrontend["React Frontend<br/>frontend/"]
        NativeApp["Pure-Rust Native App<br/>artcraft-native/"]
    end

    subgraph "Shared Foundation"
        ApiClients["API Client Crates<br/>crates/api_clients/"]
        SchemaLibs["Schema & Library Crates<br/>crates/schema/, crates/lib/"]
    end

    subgraph "Remote Services"
        ArtCraftBackend["Hosted ArtCraft Backend<br/>(Remote Service)"]
        AIProviders["External AI Providers<br/>(Grok, Midjourney, Sora, WorldLabs, FAL)"]
    end

    TauriApp --> ReactFrontend
    TauriApp --> ApiClients
    NativeApp --> ApiClients
    ApiClients --> ArtCraftBackend
    ApiClients --> AIProviders
    TauriApp --> SchemaLibs
    NativeApp --> SchemaLibs
```

**Sources:** [README.md:1-30](), [ROADMAP.md:1-47]()

---

## Summary of Subsystems

| Subsystem | Location | Description | Child Page Link |
|-----------|----------|-------------|-----------------|
| **System Components** | `crates/desktop/artcraft`, `frontend/`, `artcraft-native/` | Tauri desktop app, React shell, pure-Rust native client, and API clients | [System Components](#1.1) |
| **Monorepo Structure** | Workspace root, `frontend/` | Cargo workspace crates and Nx/npm frontend project layout | [Monorepo Structure](#1.2) |
| **Technology Stack** | Across workspace | Rust, Tauri 2, React, Vite, Nx, Zustand, Tailwind, Three.js, SQLite + sqlx | [Technology Stack](#1.3) |
| **Developer Setup** | `script/artcraft/unix_dev.sh`, `_docs/` | Build scripts, launchers, offline compilation, and developer tooling | [Developer Setup & Local Tooling](#1.4) |

**Sources:** [README.md:1-30](), [NOTICE:1-51]()

---

## Roadmap and Vision

ArtCraft is actively evolving toward robust, high-performance local and remote creative workflows, aiming to surpass model aggregation sites by providing tactile computing surfaces for video and image direction [ROADMAP.md:1-20](). For details on the architectural roadmap, see [ROADMAP.md:28-35]().

**Sources:** [ROADMAP.md:1-47]()

---

# Page: System Components

# System Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [artcraft-native/src/main.rs](artcraft-native/src/main.rs)

</details>



## Purpose and Scope

This document enumerates and describes the major components of the ArtCraft system architecture as implemented in the `storytold/artcraft` repository. ArtCraft is an open-source "IDE for artists" designed for interactive AI image, video, and audio creation [README.md:6-30](). This repository houses the client-side ecosystem—including the Tauri desktop application, React frontend, pure-Rust native application, shared API clients, and core schema libraries—which communicate with a remote, hosted ArtCraft backend service [AGENTS.md:5-9]().

---

## Component Architecture Overview

The repository is organized as a Cargo workspace monorepo combined with an Nx/npm frontend workspace [AGENTS.md:11-31](). The following diagram maps the high-level system components to their corresponding code entities and directories:

**System Component Organization**

```mermaid
graph TB
    subgraph "Client Applications"
        TauriDesktop["crates/desktop/artcraft<br/>(Tauri Desktop App)"]
        NativeApp["artcraft-native<br/>(Pure-Rust egui App)"]
        ReactFrontend["frontend/apps/artcraft<br/>(React/TypeScript UI)"]
    end
    
    subgraph "Shared Foundation & API Clients"
        APIClient["crates/api_clients/<br/>(Provider Clients & Wire Types)"]
        SchemaCrates["crates/schema/<br/>(sqlite_tasks & public enums)"]
        LibCrates["crates/lib/<br/>(Support & Utility Crates)"]
        VendorCrates["crates/vendor/tauri-plugin-http<br/>(Patched HTTP Plugin)"]
    end
    
    subgraph "Remote Service"
        RemoteBackend["artcraft-services<br/>(Hosted Backend & AI Workers)"]
    end
    
    TauriDesktop --> ReactFrontend
    TauriDesktop --> APIClient
    TauriDesktop --> SchemaCrates
    TauriDesktop --> VendorCrates
    NativeApp --> APIClient
    NativeApp --> SchemaCrates
    ReactFrontend --> TauriDesktop
    TauriDesktop -.-> RemoteBackend
    NativeApp -.-> RemoteBackend
    APIClient -.-> RemoteBackend
```

**Sources:** [AGENTS.md:11-31](), [artcraft-native/src/main.rs:1-28]()

---

## Tauri Desktop Application (`crates/desktop/artcraft`)

The Tauri desktop application is a hybrid desktop client combining a high-performance Rust backend with a React and TypeScript frontend [AGENTS.md:7-18]().

| Property | Value |
|----------|-------|
| **Crate Path** | `crates/desktop/artcraft` |
| **Framework** | Tauri 2 |
| **Frontend Shell** | `frontend/apps/artcraft` |
| **Local Persistence** | SQLite via `crates/schema/database/sqlite_tasks` |
| **Session State** | `cookie_store` and `crates/vendor/tauri-plugin-http` |

The desktop application manages local window lifecycles, exposes a robust command surface to the React frontend, coordinates local task queues, and interfaces directly with premium AI provider endpoints or the remote ArtCraft backend [AGENTS.md:17-24]().

**Sources:** [AGENTS.md:17-24](), [README.md:25-30]()

---

## React Frontend (`frontend/`)

Located under the `frontend/` directory, the frontend workspace provides the rich user interface shell, editors, and component libraries for the Tauri desktop app [AGENTS.md:25-27]().

| Subdirectory | Purpose |
|--------------|---------|
| `frontend/apps/artcraft/` | Tauri application frontend entrypoint and public static assets [AGENTS.md:26]() |
| `frontend/libs/` | Shared React component libraries, hooks, and state stores [AGENTS.md:27]() |

Built with React, Vite, Nx, Zustand, and Tailwind CSS, the frontend hosts specialized editing surfaces including a Three.js-based 3D scene editor, 2D canvas and moodboard editors, prompt generation decks, and media management galleries.

**Sources:** [AGENTS.md:25-27](), [README.md:30-46]()

---

## ArtCraft Native App (`artcraft-native/`)

ArtCraft Native is a pure-Rust desktop client implemented using `eframe` and `egui`, providing an alternative native interface without Tauri or JavaScript webviews [artcraft-native/src/main.rs:1-28]().

| Property | Value |
|----------|-------|
| **Source Root** | `artcraft-native/src/` |
| **Framework** | `eframe` / `egui` [artcraft-native/src/main.rs:18-27]() |
| **Application ID** | `ai.artcraft.native` [artcraft-native/src/main.rs:16]() |
| **Window Configuration** | 1440x900 default viewport, custom brutalist title bar handling [artcraft-native/src/main.rs:20-25]() |

The native application shares core API client crates and wire types with the Tauri desktop app while executing entirely within a native Rust Tokio runtime loop [artcraft-native/src/main.rs:1-35]().

**Sources:** [artcraft-native/src/main.rs:1-35]()

---

## API Clients and Shared Schema Crates

The monorepo separates network communication, provider integrations, and data schemas into dedicated shared crates located under `crates/` [AGENTS.md:17-24]().

| Crate Category | Path | Description |
|----------------|------|-------------|
| **API Clients** | `crates/api_clients/` | Desktop provider integration clients and shared API request/response definitions [AGENTS.md:19]() |
| **Support Libraries** | `crates/lib/` | Desktop support libraries, utility functions, and cryptographic helpers [AGENTS.md:20]() |
| **Task Persistence** | `crates/schema/database/sqlite_tasks/` | Embedded SQLite task queue database and local migrations [AGENTS.md:15](), [AGENTS.md:21]() |
| **Public Schemas** | `crates/schema/public/` | Shared wire-format enums, identifiers, and token structures [AGENTS.md:22]() |
| **Testing Helpers** | `crates/testing/` | Shared test utilities and fixtures [AGENTS.md:23]() |
| **Vendored Plugins** | `crates/vendor/tauri-plugin-http/` | Patched fork of the Tauri HTTP plugin providing direct cookie store access [AGENTS.md:24]() |

**Sources:** [AGENTS.md:17-24]()

---

## Remote ArtCraft Service

While this repository contains the client-side applications and shared libraries, prompt execution, user account billing, and heavy inference orchestration are handled by the remote hosted **ArtCraft Service** (`artcraft-services`) [AGENTS.md:8-9]().

```mermaid
graph LR
    subgraph "This Repository (artcraft)"
        TauriApp["crates/desktop/artcraft"]
        NativeClient["artcraft-native"]
        ApiClient["crates/api_clients/"]
    end
    
    subgraph "External Repository (artcraft-services)"
        RemoteAPI["storyteller-web API Gateway"]
        InferenceWorkers["AI Inference Worker Pools"]
    end
    
    TauriApp -.HTTPS / REST.-> RemoteAPI
    NativeClient -.HTTPS / REST.-> RemoteAPI
    ApiClient -.-> RemoteAPI
    RemoteAPI --> InferenceWorkers
```

**Sources:** [AGENTS.md:5-9]()

---

# Page: Monorepo Structure

# Monorepo Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)

</details>



## Purpose and Scope

This document details the physical layout and organization of the ArtCraft repository as a Cargo workspace and an Nx/npm frontend workspace. It covers the directory hierarchy defined in the root workspace configuration, the categorization of Rust crates (`crates/api_clients`, `crates/desktop`, `crates/lib`, `crates/schema`, `crates/testing`, `crates/vendor`, and `artcraft-native`), and the frontend workspace structure (`frontend/apps/`, `frontend/libs/`, and support scripts).

Sources: [Cargo.toml:1-46](), [CLAUDE.md:11-31]()

---

## Cargo Workspace Layout

The ArtCraft Rust workspace is defined in the root `Cargo.toml` [Cargo.toml:1-46](). It unifies the pure-Rust native app, Tauri desktop app, API client integrations, shared schema definitions, utility libraries, testing helpers, and vendored plugins under a single workspace resolver (`resolver = "2"`).

### Workspace Directory Structure

```
artcraft/
├── artcraft-native/                  # Pure-Rust egui desktop client
├── crates/
│   ├── api_clients/                  # Provider and backend API client crates
│   ├── desktop/                      # Tauri desktop app (crates/desktop/artcraft)
│   ├── lib/                          # Shared utility and support libraries
│   ├── schema/                       # Database tasks and public wire enums/tokens
│   ├── testing/                      # Shared testing data and utilities
│   └── vendor/                       # Vendored crates (e.g., tauri-plugin-http)
├── frontend/                         # Nx/React frontend application and libraries
├── script/                           # Build, launch, and dev scripts
└── Cargo.toml                        # Workspace root configuration
```

**Diagram: Cargo Workspace Organization**

```mermaid
graph TB
    Root["Cargo.toml<br/>(workspace root)"]
    
    Root --> Native["artcraft-native"]
    Root --> ApiClients["crates/api_clients/"]
    Root --> Desktop["crates/desktop/"]
    Root --> Lib["crates/lib/"]
    Root --> Schema["crates/schema/"]
    Root --> Testing["crates/testing/"]
    Root --> Vendor["crates/vendor/"]
    
    ApiClients --> ArtcraftApi["artcraft/<br/>(artcraft_api_defs, artcraft_client, artcraft_router)"]
    ApiClients --> Fal["fal_client"]
    ApiClients --> Grok["grok_client & grok_consumer_client"]
    ApiClients --> Midjourney["midjourney_client"]
    ApiClients --> Sora["openai_sora_client"]
    ApiClients --> Worldlabs["worldlabs_api_client & worldlabs_consumer_client"]
    
    Desktop --> ArtcraftApp["artcraft<br/>(Tauri desktop app)"]
    
    Lib --> Identity["artcraft_client_identity"]
    Lib --> Emulation["browser_emulation"]
    Lib --> CookieStore["cookie_store & cookie_store_wrapper"]
    Lib --> Files["files/ (filesys, images, mimetypes)"]
    Lib --> Http["http_headers & jwt_light"]
    
    Schema --> SqliteTasks["database/sqlite_tasks"]
    Schema --> PublicEnums["public/enums & public/tokens"]
    
    Testing --> TestData["test_data"]
    Testing --> TestUtils["test_utils"]
    
    Vendor --> TauriHttp["tauri-plugin-http"]
```

Sources: [Cargo.toml:1-46](), [CLAUDE.md:11-31]()

### Crate Categories Breakdown

| Category | Path | Purpose |
|----------|------|---------|
| **Native App** | `artcraft-native/` | Pure-Rust egui desktop client operating without Tauri or webview runtimes [Cargo.toml:6]() |
| **API Clients** | `crates/api_clients/` | Typed HTTP and wire clients for ArtCraft backend definitions (`artcraft_api_defs`, `artcraft_client`, `artcraft_router`) and third-party models (`fal_client`, `gmicloud_client`, `grok_api_client`, `grok_consumer_client`, `kinovi_web_client`, `midjourney_client`, `openai_sora_client`, `worldlabs_api_client`, `worldlabs_consumer_client`) [Cargo.toml:7-18]() |
| **Desktop App** | `crates/desktop/artcraft` | Primary Tauri-based desktop application integrating the React frontend and local Tauri commands [Cargo.toml:19]() |
| **Shared Libraries** | `crates/lib/` | Reusable foundational libraries covering client identity, browser emulation, cookies, caching, file utilities, JWT handling, and primitive data types [Cargo.toml:20-38]() |
| **Schema & Data** | `crates/schema/` | Database persistence definitions (`crates/schema/database/sqlite_tasks`) and strongly typed wire enums/tokens (`crates/schema/public/enums`, `crates/schema/public/tokens`) [Cargo.toml:39-41]() |
| **Testing Utilities** | `crates/testing/` | Shared test fixtures (`crates/testing/test_data`) and assertion helpers (`crates/testing/test_utils`) [Cargo.toml:42-43]() |
| **Vendored Code** | `crates/vendor/` | Customized external packages, specifically `tauri-plugin-http` providing cookie access [Cargo.toml:44](), [CLAUDE.md:24]() |

Sources: [Cargo.toml:6-44](), [CLAUDE.md:11-31]()

---

## Frontend Workspace Layout (`frontend/`)

The user interface layer is organized as an Nx/npm frontend workspace located under `frontend/`, containing shell applications, shared component libraries, and helper tooling.

### Frontend Directory Structure

```
frontend/
├── apps/
│   └── artcraft/                     # Tauri app frontend shell and public static assets
└── libs/                             # Shared React component libraries, state stores, and hooks
```

Sources: [CLAUDE.md:25-27]()

**Diagram: Frontend Workspace Architecture**

```mermaid
graph TB
    Frontend["frontend/<br/>(Nx/npm Workspace)"]
    
    Frontend --> Apps["apps/"]
    Frontend --> Libs["libs/"]
    
    Apps --> ArtcraftShell["artcraft/<br/>(Tauri React Shell & Public Assets)"]
    
    Libs --> ComponentLibs["Shared UI Components,<br/>Zustand Stores, Three.js Viewers,<br/>Canvas Editors, & API Bridges"]
    
    ArtcraftShell --> ComponentLibs
```

Sources: [CLAUDE.md:25-27]()

---

## Workspace Configuration & Centralized Dependencies

The root `Cargo.toml` centrally manages external dependency versions under `[workspace.dependencies]` to ensure version consistency across all member crates [Cargo.toml:48-129](). Crates reference these dependencies via `.workspace = true`.

**Diagram: Centralized Dependency Flow**

```mermaid
graph LR
    RootCargo["Cargo.toml<br/>[workspace.dependencies]"]
    
    RootCargo --> DepTokio["tokio = { version = '1.50.0', features = ['macros'] }"]
    RootCargo --> DepSerde["serde = { version = '1.0.228', features = ['derive'] }"]
    RootCargo --> DepReqwest["reqwest = { version = '0.12.23', ... }"]
    RootCargo --> DepTauri["tauri = { version = '2.11.2', ... }"]
    
    DepTokio --> DesktopCrate["crates/desktop/artcraft"]
    DepSerde --> DesktopCrate
    DepReqwest --> DesktopCrate
    DepTauri --> DesktopCrate
    
    DepTokio --> ApiClients["crates/api_clients/*"]
    DepSerde --> ApiClients
    DepReqwest --> ApiClients
```

Sources: [Cargo.toml:51-129]()

Sources: [Cargo.toml:1-129](), [CLAUDE.md:11-31]()

---

# Page: Technology Stack

# Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/code-style.md](.claude/rules/code-style.md)
- [Cargo.toml](Cargo.toml)

</details>



This page details the core technologies, frameworks, and foundational libraries used throughout the ArtCraft repository [https://github.com/storytold/artcraft](https://github.com/storytold/artcraft). ArtCraft is a hybrid desktop application featuring a Tauri 2 desktop shell with a React/Vite/Nx frontend, a pure-Rust native desktop client (`artcraft-native`) built with `egui`, a local SQLite database accessed via `sqlx`, and modular `reqwest`-based API client crates communicating with hosted AI provider endpoints.

For details on monorepo organization, see [Monorepo Structure](#1.2); for the Tauri core architecture, see [Desktop Application (Tauri)](#2).

---

## 1. Core Languages and Runtimes

ArtCraft divides its runtime environments between a high-performance native systems layer written in Rust and an interactive client layer built on TypeScript and React (or pure-Rust `egui`).

```mermaid
graph TB
    subgraph "LanguageSpace"
        RustCode["Rust (Backend & Native)"]
        TSCode["TypeScript/React (Frontend Shell)"]
    end
    
    subgraph "CodeEntitySpace"
        CargoWorkspace["Cargo.toml Workspace<br/>[Cargo.toml:1-46]()"]
        TauriDesktop["Tauri App Crate<br/>[crates/desktop/artcraft]()"]
        NativeApp["Pure-Rust Native App<br/>[artcraft-native]()"]
        FrontendWorkspace["Nx Frontend Workspace<br/>[frontend/]"]
    end
    
    RustCode --> CargoWorkspace
    CargoWorkspace --> TauriDesktop
    CargoWorkspace --> NativeApp
    TSCode --> FrontendWorkspace
```

- **Rust**: Powers the Tauri core backend, the `artcraft-native` egui client, and all specialized API clients and data schema crates. Workspace compilation is managed via Cargo with resolver version `2` [Cargo.toml:1-2]() and accelerated via workspace dependencies [Cargo.toml:51-129]().
- **TypeScript & React**: Powers the Nx-managed frontend application shell inside the Tauri webview, leveraging modern web standards, Vite, and Zustand for state management.

**Sources:**
- [Cargo.toml:1-46]()
- [.claude/rules/code-style.md:3-92]()

---

## 2. Desktop Clients: Tauri 2 and egui

ArtCraft provides two distinct desktop client implementations sharing the same underlying Rust API and schema crates:

1. **Tauri 2 Desktop App (`crates/desktop/artcraft`)**: Integrates a Rust core command surface with a React/Vite frontend hosted inside a native webview window. Tauri version `2.11.2` is configured with unstable features, devtools, and asset protocols [Cargo.toml:110]().
2. **ArtCraft Native App (`artcraft-native`)**: A pure-Rust desktop client implemented entirely using `egui` with zero JavaScript or webview overhead, providing a lightweight alternative while reusing the shared API client crates [Cargo.toml:6]().

```mermaid
graph TB
    subgraph "ClientChoices"
        TauriClient["Tauri 2 Desktop Shell<br/>crates/desktop/artcraft"]
        NativeClient["Pure-Rust Native Client<br/>artcraft-native"]
    end
    
    subgraph "SharedFoundations"
        ApiClients["API Client Crates<br/>crates/api_clients/"]
        SchemaCrates["Schema & Lib Crates<br/>crates/schema/crates/lib/"]
    end
    
    TauriClient --> ApiClients
    NativeClient --> ApiClients
    TauriClient --> SchemaCrates
    NativeClient --> SchemaCrates
```

**Sources:**
- [Cargo.toml:6-19]()
- [Cargo.toml:110]()

---

## 3. Frontend Stack: React, Vite, Nx, Zustand, Tailwind, Three.js & Konva

The Tauri webview frontend is architected as an Nx monorepo containing application shells and component libraries.

```mermaid
graph LR
    subgraph "FrontendStack"
        ViteBuild["Vite Bundler & HMR"]
        ReactUI["React 18 + TypeScript"]
        StateMgmt["Zustand State Stores"]
        Styling["Tailwind CSS + HeadlessUI"]
        Graphics["Three.js / Konva Renderers"]
    end
    
    ViteBuild --> ReactUI
    ReactUI --> StateMgmt
    ReactUI --> Styling
    ReactUI --> Graphics
```

- **React & Vite**: Fast component development and module replacement for UI views, prompt boxes, and workspaces.
- **Nx Monorepo**: Organizes applications (`apps/`) and reusable component libraries (`libs/`) under a unified build graph.
- **Zustand & Preact Signals**: Lightweight, reactive state stores managing prompt generation parameters, UI toggles, and modal states.
- **Tailwind CSS**: Utility-first styling framework combined with component primitives.
- **Three.js & Konva**: 
  - **Three.js**: Powers the 3D scene editor, 3D viewer, and camera settings modal for spatial asset generation.
  - **Konva (or canvas helpers)**: Powers 2D composition canvases, moodboards, and pagedraw editors.

**Sources:**
- [.claude/rules/code-style.md:87-92]()
- [Cargo.toml:1-46]()

---

## 4. Data Layer: SQLite and SQLx

Local persistence and task queuing within the desktop application rely on embedded SQLite databases managed via `sqlx`.

```mermaid
graph TB
    subgraph "DataLayer"
        SqliteDB["SQLite Local Database<br/>crates/schema/database/sqlite_tasks"]
        SqlxDriver["sqlx 0.7.4 / Async Runtime"]
        MigrationFiles["Migration Scripts<br/>_database/sql/artcraft_migrations"]
    end
    
    SqliteDB --> SqlxDriver
    SqlsqliteDB --> MigrationFiles
```

- **SQLite**: Embedded database instance storing generation tasks, local job queue states, and user preferences.
- **sqlx**: Provides compile-time checked queries (with `.sqlx` offline metadata support) and asynchronous connection handling.
- **sqlite_tasks crate**: Encapsulates database initialization, schema versioning, and task table access [Cargo.toml:39]().

**Sources:**
- [Cargo.toml:39]()
- [Cargo.toml:79]()

---

## 5. Networking & Reqwest-Based API Clients

All external HTTP communication with hosted ArtCraft backend services and third-party AI provider endpoints (such as Midjourney, Grok, FAL, Sora, and WorldLabs) is implemented through dedicated Rust crates built on top of `reqwest`.

```mermaid
graph TB
    subgraph "NetworkLayer"
        ReqwestClient["reqwest 0.12.23<br/>rustls-tls, cookies, json"]
        ApiClientCrates["API Client Crates<br/>crates/api_clients/"]
        RouterDefs["artcraft_router & artcraft_api_defs"]
    end
    
    ReqwestClient --> ApiClientCrates
    ApiClientCrates --> RouterDefs
```

- **reqwest 0.12.23**: Configured with `rustls-tls`, HTTP/2, system proxy support, cookie jars, and JSON serialization [Cargo.toml:103]().
- **API Client Crates**: Specialized crates (`artcraft_client`, `fal_client`, `grok_api_client`, `openai_sora_client`, `midjourney_client`, `worldlabs_api_client`, etc.) encapsulating authentication, request signing, endpoint routing, and resilient polling [Cargo.toml:7-18]().
- **artcraft_api_defs & artcraft_router**: Define shared wire contracts, request/response DTOs, and error models [Cargo.toml:7-9]().

**Sources:**
- [Cargo.toml:7-18]()
- [Cargo.toml:52-55]()
- [Cargo.toml:103]()

---

# Page: Developer Setup & Local Tooling

# Developer Setup & Local Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [_docs/artcraft_omni_api.md](_docs/artcraft_omni_api.md)
- [_docs/dev_setup.md](_docs/dev_setup.md)

</details>



This page documents the procedures for building and running ArtCraft from source across operating systems. It covers runtime prerequisites, the combined Unix launcher script (`./script/artcraft/unix_dev.sh`), Windows PowerShell scripts, port selection and hot reload semantics, offline database compilation via `SQLX_OFFLINE`, and internal documentation references located in `_docs/` and `docs/`.

---

## Prerequisites & Toolchain Requirements

To build and run ArtCraft locally, developer environments must satisfy the following toolchain dependencies:

1. **Rust Toolchain**: Managed via `rustup`, compiling the workspace crates and Tauri native backend.
2. **Node.js and npm/nvm**: Node.js `v24.13.0` (or Node 20+) is required for the React frontend workspace [_docs/dev_setup.md:10-11]().
3. **Tauri CLI**: Version `tauri-cli 2.10.0` or compatible v2 CLI [_docs/dev_setup.md:13]().
4. **Nx and Vite**: Local workspace dependencies managed via npm. A global Nx installation is optional [_docs/dev_setup.md:12]().

Sources: [_docs/dev_setup.md:1-14]()

---

## Mac and Linux Development: The Unix Launcher

On macOS and Linux platforms, ArtCraft provides a combined launcher script that starts the Vite development server and the Rust/Tauri backend concurrently within a single terminal session [_docs/dev_setup.md:15-19]().

```bash
# Start the frontend and Rust/Tauri together in one terminal
./script/artcraft/unix_dev.sh

# Optionally start the free-port search at a custom base port
ARTCRAFT_DEV_PORT=6200 ./script/artcraft/unix_dev.sh
```

### Launcher Mechanics and Data Flow

The script `unix_dev.sh` executes the following steps:
1. Validates the presence of Node.js (version 20+) and automatically installs missing frontend dependencies if the local Vite environment is uninitialized [_docs/dev_setup.md:25-27]().
2. Binds Vite to `127.0.0.1`, starting at port **5193** (or `ARTCRAFT_DEV_PORT`) and probing successive ports until an available socket is found [_docs/dev_setup.md:29-30]().
3. Establishes shared HTTP and HMR WebSocket communication on the selected port [_docs/dev_setup.md:32-33]().
4. Invokes Tauri with the computed `devUrl` passed dynamically in memory without mutating the checked-in Tauri configuration file [_docs/dev_setup.md:31-34]().
5. Normalizes loopback development origins via a native HTTP bridge so dynamically selected ports do not invalidate authentication cookies or media loading [_docs/dev_setup.md:35-39]().

To verify the launcher mechanics without compiling Rust or spawning desktop UI windows, run the test suite:
```bash
node --test frontend/scripts/unix-dev.test.mjs
```
These tests simulate real Vite listeners, HMR, and fake Cargo process trees to validate occupied ports, concurrent launches, React edits, and shutdown propagation [_docs/dev_setup.md:60-68]().

```mermaid
graph TD
    subgraph "Unix Launcher Flow"
        A["./script/artcraft/unix_dev.sh"] --> B["Probe Ports (Start: 5193)"]
        B --> C["Bind Vite (127.0.0.1:PORT)"]
        C --> D["Inject devUrl into Tauri Runtime"]
        D --> E["cargo tauri dev"]
        E --> F["Spawn Desktop Window"]
    end

    style A fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
```
Title: Unix Launcher Startup & Lifecycle Flow
Sources: [_docs/dev_setup.md:15-71]()

---

## Windows Development Scripts

On Windows platforms, development separates the frontend web server and the Tauri Rust application into two distinct PowerShell scripts [_docs/dev_setup.md:73-81]().

```powershell
# Run the frontend dev server
.\script\artcraft\windows_frontend_dev.ps1

# Run the Tauri Rust application
.\script\artcraft\windows_rust_dev.ps1
```

Developers must run these scripts in separate PowerShell windows to maintain both the Vite development server and the Tauri host process.

Sources: [_docs/dev_setup.md:73-82]()

---

## Port Selection & Hot Reload Semantics

ArtCraft combines web frontend technologies with a native Rust process, resulting in distinct reloading behaviors:

* **Frontend Hot Reload (Vite / Fast Refresh)**: JavaScript, TypeScript, React component edits, and CSS updates trigger Vite HMR or Fast Refresh instantly inside the webview without dropping connection state or restarting the host app [_docs/dev_setup.md:41-43]().
* **Rust Backend Rebuild & Restart (`cargo tauri dev`)**: Changes to Rust files within workspace crates trigger an automatic recompilation and full process restart of the Tauri backend. This includes watching SQLx metadata and database migrations [_docs/dev_setup.md:43-46](). Because this is a process restart, unsaved in-memory application state is discarded [_docs/dev_setup.md:45-46]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["frontend/apps/artcraft (Vite/React)"] -->|HMR / Fast Refresh| B["Tauri Webview Window"]
        C["crates/desktop/artcraft (Rust Core)"] -->|cargo tauri dev Rebuild| D["Native Process Restart"]
    end

    style A fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
```
Title: Hot Reload vs Process Restart Architecture
Sources: [_docs/dev_setup.md:41-46]()

---

## SQLX_OFFLINE & Database Configuration

The desktop application manages task persistence and database structures via SQLite. 

* **Migrations**: Located under `_database/sql/artcraft_migrations/` [_docs/dev_setup.md:83-85]().
* **Offline Query Verification**: SQLx query metadata caching resides in `.sqlx/` [_docs/dev_setup.md:85-86](). To compile and check Rust code without requiring an active database server connection, developers use the offline flag:
  ```bash
  SQLX_OFFLINE=true cargo check -p artcraft
  ```
  Sources: [_docs/dev_setup.md:83-86]()

---

## Documentation References (`_docs/` and `docs/`)

The repository contains primary technical documentation guides:
* `_docs/dev_setup.md`: Local bootstrap and runner documentation.
* `_docs/artcraft_omni_api.md`: Programmatic API endpoints, authentication specs, and URL-based video generation payload contracts [_docs/artcraft_omni_api.md:1-118]().
* `docs/`: Additional architecture notes, desktop session regression checks [_docs/dev_setup.md:38-39](), and API references.

Sources: [_docs/artcraft_omni_api.md:1-118](), [_docs/dev_setup.md:83-86]()

---

# Page: Desktop Application (Tauri)

# Desktop Application (Tauri)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/artcraft-macos-publish.yml](.github/workflows/artcraft-macos-publish.yml)
- [_docs/dev_setup.md](_docs/dev_setup.md)

</details>



The Tauri desktop application located in `crates/desktop/artcraft` serves as the native shell and hybrid runtime for the ArtCraft desktop client [_docs/dev_setup.md:6](). It combines a high-performance Rust core with a React/TypeScript frontend via Tauri 2 IPC, providing local system integration, secure cookie and state persistence, local task queues, and direct or backend-routed integrations with AI providers.

As a parent page, this section provides a high-level summary of the Tauri application architecture. For detailed breakdowns, refer to the child pages:
- **Tauri Architecture**: [Tauri Architecture](#2.1)
- **Tauri Commands & Frontend IPC**: [Tauri Commands & Frontend IPC](#2.2)
- **Provider Service Integrations**: [Provider Service Integrations](#2.3)
- **Task Queue & Generation Pipeline**: [Task Queue & Generation Pipeline](#2.4)
- **Local State & Storage**: [Local State & Storage](#2.5)

---

## 1. Tauri Architecture

The Rust core bootstraps via `main.rs` and `lib.rs` inside `crates/desktop/artcraft/src/`, setting up application state, window configurations, thread pools, and native event listeners. Configuration variants such as `tauri.conf.json` and platform-specific overrides (`tauri-mac.conf.json`) govern window permissions, Tauri capabilities, and plugin bindings [.github/workflows/artcraft-macos-publish.yml:55]().

The application incorporates a vendored `tauri-plugin-http` bridge to handle loopback development origins, secure header injection, and cross-origin cookie syncing for first-party API requests [_docs/dev_setup.md:36]().

```mermaid
graph TB
    subgraph "Rust Core Entity Space"
        Main["main.rs<br/>crates/desktop/artcraft/src/main.rs"]
        Lib["lib.rs<br/>crates/desktop/artcraft/src/lib.rs"]
        CoreModule["core/ Module Layout<br/>(lifecycle, windows, threads, state)"]
        TauriConf["tauri.conf.json / tauri-mac.conf.json"]
        HttpPlugin["tauri-plugin-http bridge"]
    end

    Main -->|invokes| Lib
    Lib -->|initializes| CoreModule
    CoreModule -->|loads| TauriConf
    CoreModule -->|configures| HttpPlugin
```
Sources: [_docs/dev_setup.md:36](), [.github/workflows/artcraft-macos-publish.yml:55]()

For full details on bootstrap sequences, window management, thread layouts, and security capabilities, see [Tauri Architecture](#2.1).

---

## 2. Tauri Commands & Frontend IPC

The Rust backend exposes a rich command surface to the React frontend through Tauri IPC. These command modules handle preferences (`app_preferences`), runtime state (`app_state`), cost calculations (`cost_estimate`), file operations (`download`, `media_files`), job enqueuing (`enqueue`, `task_queue`), execution (`generate`), provider credentials (`providers`), and HTTP responses (`response`).

The frontend invokes these routines using typed wrappers in `frontend/libs/tauri-api` and listens for asynchronous backend events emitted through `frontend/libs/tauri-events`.

```mermaid
graph LR
    subgraph "Code Entity Space: Frontend IPC"
        TauriApi["libs/tauri-api"]
        TauriEvents["libs/tauri-events"]
    end

    subgraph "Code Entity Space: Rust Commands"
        CmdModules["Commands: app_preferences, enqueue, generate, task_queue"]
    end

    TauriApi -->|invokes IPC| CmdModules
    CmdModules -->|emits events| TauriEvents
```
Sources: [.github/workflows/artcraft-macos-publish.yml:1-60]()

For a complete catalogue of command handlers, module structures, and event channels, see [Tauri Commands & Frontend IPC](#2.2).

---

## 3. Provider Service Integrations

Located under `crates/desktop/artcraft/src/services`, the provider integration layer coordinates direct communication with external AI services including `storyteller`, `grok`, `midjourney`, `sora`, and `worldlabs`. This service layer manages provider-specific cookie jars, credential stores, custom request serialization, and polling strategies.

Notably, services like Midjourney incorporate specialized webview-based authentication flows to capture session cookies and authorization tokens directly from interactive sign-in windows.

```mermaid
graph TB
    subgraph "Code Entity Space: Provider Services"
        ServiceMod["crates/desktop/artcraft/src/services"]
        StorytellerSvc["storyteller service"]
        GrokSvc["grok service"]
        MidjourneySvc["midjourney service (webview sign-in)"]
        SoraSvc["sora service"]
        WorldlabsSvc["worldlabs service"]
    end

    ServiceMod --> StorytellerSvc
    ServiceMod --> GrokSvc
    ServiceMod --> MidjourneySvc
    ServiceMod --> SoraSvc
    ServiceMod --> WorldlabsSvc
```
Sources: [_docs/dev_setup.md:83](), [.github/workflows/artcraft-macos-publish.yml:1-30]()

For deep dives into request construction, cookie management, and provider workarounds, see [Provider Service Integrations](#2.3).

---

## 4. Task Queue & Generation Pipeline

Content generation requests originate from the React prompt interfaces, passing through `enqueue` and `generate` Tauri commands. The desktop core manages a local SQLite-backed task queue and background polling worker that evaluates estimated costs, submits jobs to the chosen provider or backend API, tracks execution status, and downloads completed artifacts into the local media library.

```mermaid
graph TB
    subgraph "Natural Language & Code Pipeline"
        UI["PromptBox UI / Generation Interface"]
        EnqueueCmd["enqueue & generate Tauri Commands"]
        TaskQueue["Local Task Queue & Polling Worker"]
        CostEstimate["Cost Estimation Module"]
        MediaLib["Media Library / Storage"]
    end

    UI -->|submits request| EnqueueCmd
    EnqueueCmd -->|estimates cost| CostEstimate
    EnqueueCmd -->|registers task| TaskQueue
    TaskQueue -->|downloads assets| MediaLib
```
Sources: [_docs/dev_setup.md:84](), [.github/workflows/artcraft-macos-publish.yml:1-40]()

For detailed specifications on the execution lifecycle, background workers, and progress reporting, see [Task Queue & Generation Pipeline](#2.4).

---

## 5. Local State & Storage

The desktop application relies on robust local persistence mechanisms managed by the Rust core. This includes a SQLite task database initialized via migration scripts under `_database/sql/artcraft_migrations`, `.sqlx` offline query compilation metadata, persistent cookie store crates, local media file caching layers, and user preference stores [_docs/dev_setup.md:84]().

```mermaid
graph TB
    subgraph "Code Entity Space: Local Storage"
        SqliteDB["SQLite Task Database"]
        Migrations["_database/sql/artcraft_migrations"]
        SqlxMeta[".sqlx Offline Query Metadata"]
        CookieStore["Cookie Store & Persistence"]
        MediaCache["Local Media Cache"]
    end

    SqliteDB --> Migrations
    SqliteDB --> SqlxMeta
    SqliteDB --> CookieStore
    SqliteDB --> MediaCache
```
Sources: [_docs/dev_setup.md:84](), [.github/workflows/artcraft-macos-publish.yml:1-25]()

For comprehensive details on database schemas, migration runners, `.sqlx` workflows, and cookie persistence, see [Local State & Storage](#2.5).

---

# Page: Tauri Architecture

# Tauri Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [_docs/dev_setup.md](_docs/dev_setup.md)

</details>



## Purpose & Scope

This page provides a comprehensive technical breakdown of the Tauri framework integration in the ArtCraft desktop application (`crates/desktop/artcraft`). It covers the application bootstrap sequence via `main.rs` and `lib.rs`, the internal organization of the `core/` module layout (lifecycle management, windowing, threads, application state, events, and utilities), Tauri configuration variants and capabilities, and the vendored `tauri-plugin-http` bridge. 

Sources: [Cargo.toml:1-46](), [Cargo.toml:110-114]()

---

## Tauri Bootstrap (`main.rs` & `lib.rs`)

The entry point of the desktop application separates native process launching from application logic. The binary target `main.rs` invokes the library's primary run routine, while `lib.rs` configures the Tauri builder, registers managed states, sets up command handlers, and attaches plugins.

### Diagram: Bootstrap and Initialization Flow (Code Entity Space)

```mermaid
graph TD
    Main["main() <br/> crates/desktop/artcraft/src/main.rs"] --> LibRun["run() <br/> crates/desktop/artcraft/src/lib.rs"]
    LibRun --> TauriBuilder["tauri::Builder::default()"]
    TauriBuilder --> PluginReg["tauri_plugin_log::Builder::build() <br/> tauri_plugin_dialog::init()"]
    PluginReg --> StateMgmt["app.manage(TaskDatabase) <br/> app.manage(CookieStore) <br/> app.manage(AppDataRoot)"]
    StateMgmt --> InvokeHandler["tauri::generate_handler![ <br/> enqueue_text_to_image_command, <br/> enqueue_image_to_video_command, <br/> ... <br/> ]"]
    InvokeHandler --> AppRun["app.run(tauri::generate_context!())"]
```

Sources: [Cargo.toml:1-46](), [Cargo.toml:110-114]()

---

## Core Module Layout (`core/`)

The backend architecture in `crates/desktop/artcraft/src/core/` is structured into specialized sub-modules handling discrete subsystem responsibilities:

| Submodule | Target Responsibility | Key Code Entities |
|---|---|---|
| `lifecycle/` | Application startup, shutdown hooks, and process lifecycle management | Initialization routines, cleanup handlers |
| `windows/` | Native window creation, focus management, and webview control | Window builders, view managers |
| `threads/` | Asynchronous worker spawning, background task pollers, and Tokio runtime configuration | `tokio::spawn`, async channels |
| `state/` | Shared thread-safe state containers injected via Tauri `State<'_, T>` | `TaskDatabase`, `CookieStore`, `AppDataRoot`, credential managers |
| `events/` | IPC event emission and shorthand helper utilities for frontend notification | `BasicSendableEvent`, `app_handle.emit()` |
| `utils/` | System information gathering, image manipulation helpers, and URI routing utilities | Platform inspectors, serialization helpers |

Sources: [Cargo.toml:1-46]()

---

## Tauri Configuration & Capabilities

ArtCraft relies on flexible Tauri configuration variants and capability files to govern asset protocols, security restrictions, and permissions across operating systems.

### Configuration Variants

- **`tauri.conf.json`**: The primary configuration file defining bundle identifiers, window dimensions, CSP policies, allowed Tauri IPC plugins, and dev server URLs.
- **`tauri-mac.conf.json`**: Platform-specific overrides for macOS, tailoring bundle metadata, entitlement settings, and security hardening for macOS distribution.

### Capabilities & Security

Tauri 2 capabilities restrict which IPC commands and plugins individual webview windows can invoke. The capability declarations enforce strict least-privilege access, ensuring that frontend scripts can only call authorized command scopes (such as task enqueueing, file dialogs, and logging).

Sources: [Cargo.toml:110-114](), [_docs/dev_setup.md:30-40]()

---

## Vendored HTTP Bridge (`tauri-plugin-http`)

To ensure robust loopback handling, cookie persistence, and custom proxy routing during local development and production execution, the workspace includes a vendored instance of `tauri-plugin-http`.

### Diagram: Native HTTP Bridge Architecture (Code Entity Space)

```mermaid
graph TB
    subgraph "Frontend Webview"
        Fetch["fetch() / Tauri IPC Request"]
    end
    
    subgraph "Vendored Bridge"
        PluginHttp["tauri_plugin_http <br/> crates/vendor/tauri-plugin-http"]
        CookieBridge["CookieStoreWrapper <br/> crates/lib/cookie_store_wrapper"]
        ReqwestClient["reqwest::Client <br/> Cargo.toml:103"]
    end
    
    subgraph "External Target"
        ProviderAPI["AI Provider API / Storyteller Backend"]
    end
    
    Fetch --> PluginHttp
    PluginHttp --> CookieBridge
    CookieBridge --> ReqwestClient
    ReqwestClient --> ProviderAPI
```

The vendored plugin incorporates `reqwest` features configured in [Cargo.toml:103](), supporting `http2`, `charset`, `system-proxy`, `json`, `cookies`, and `rustls-tls` to seamlessly bridge frontend requests through native network stacks while normalizing development loopback origins.

Sources: [Cargo.toml:44](), [Cargo.toml:103](), [_docs/dev_setup.md:36-40]()

---

# Page: Tauri Commands & Frontend IPC

# Tauri Commands & Frontend IPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/api-conventions.md](.claude/rules/api-conventions.md)
- [.claude/rules/code-style.md](.claude/rules/code-style.md)

</details>



## Purpose & Scope
This section details the Inter-Process Communication (IPC) architecture between the Tauri desktop application core (`crates/desktop/artcraft`) and the React frontend workspace (`frontend/libs/tauri-api` and `frontend/libs/tauri-events`). It catalogues the ten core Tauri command modules (`app_preferences`, `app_state`, `cost_estimate`, `download`, `enqueue`, `generate`, `media_files`, `providers`, `response`, and `task_queue`), explains how TypeScript clients invoke them, and describes how asynchronous events stream back to the UI.

Sources: [.claude/rules/code-style.md:87-92]()

---

## 1. Tauri Command Modules Catalogue
The Tauri backend exposes a set of modular asynchronous command handlers annotated with `#[tauri::command]`. These modules bridge frontend actions to native Rust services, database operations, and external provider clients.

```
+-----------------------------------------------------------------+
|                        Tauri Command Surface                    |
+-----------------------------------------------------------------+
| app_preferences | app_state    | cost_estimate | download       |
| enqueue         | generate     | media_files   | providers      |
| response        | task_queue   |               |                |
+-----------------------------------------------------------------+
```

### Module Responsibilities
- **`app_preferences`**: Manages persistent user settings, UI configurations, and editor preferences stored locally [.claude/rules/api-conventions.md:35-51]().
- **`app_state`**: Exposes global runtime state, application health, and session details to the React shell.
- **`cost_estimate`**: Calculates estimated token or credit expenditures prior to invoking external generation pipelines.
- **`download`**: Handles asynchronous downloading of generated media assets from remote provider endpoints into the local cache.
- **`enqueue`**: Inserts generation jobs into the local SQLite-backed task queue [ .claude/rules/api-conventions.md:41-52]().
- **`generate`**: Executes immediate or queued generation requests across supported providers (e.g., Fal, Grok, Midjourney, Sora, WorldLabs).
- **`media_files`**: Queries, updates, and organizes locally cached media files and metadata.
- **`providers`**: Manages BYO (Bring Your Own) provider credentials, API keys, and session cookies [.claude/rules/api-conventions.md:20-34]().
- **`response`**: Formats and sanitizes command results into structured payloads consumed by the frontend SDK.
- **`task_queue`**: Controls task queue lifecycles, including pausing, resuming, cancelling, and inspecting active jobs.

Sources: [.claude/rules/api-conventions.md:1-56](), [.claude/rules/code-style.md:1-92]()

---

## 2. Frontend Invocation via `libs/tauri-api`
The React frontend interacts with the Rust backend exclusively through typed wrapper functions defined in `frontend/libs/tauri-api`. These wrappers wrap Tauri's core `invoke` API, providing strict TypeScript typing and runtime error serialization.

```mermaid
graph TD
  subgraph "Frontend Code Space"
    UI["React Component"] --> TA["libs/tauri-api Client"]
  end
  subgraph "Tauri IPC Bridge"
    TA --> INV["tauri::core::invoke"]
  end
  subgraph "Rust Code Space"
    INV --> CMD["#[tauri::command] Handlers"]
  end

  classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Frontend-to-Backend IPC Invocation Flow*

### Invocation Mechanics
1. **Type Safety**: Request parameters and response structures share definitions between Rust structs (`#[derive(Serialize, Deserialize)]`) and TypeScript interfaces [.claude/rules/api-conventions.md:7-10]().
2. **Error Boundary**: Rust functions returning `Result<T, E>` where `E` implements `Serialize` are automatically caught by `libs/tauri-api` and surfaced as standard JavaScript errors.

Sources: [.claude/rules/api-conventions.md:1-19](), [.claude/rules/code-style.md:87-92]()

---

## 3. Event Streaming via `libs/tauri-events`
Asynchronous background tasks, task queue updates, and provider progress notifications stream data to the frontend using Tauri's event emission system, wrapped by `frontend/libs/tauri-events`.

```mermaid
graph TD
  subgraph "Rust Background Worker"
    W["TaskWorker / Provider Service"] --> EM["app.emit(event_name, payload)"]
  end
  subgraph "Tauri Event Bus"
    EM --> TB["Tauri Event Dispatcher"]
  end
  subgraph "Frontend Listener Space"
    TB --> EV["libs/tauri-events Listeners"]
    EV --> ST["Zustand State Stores"]
  end

  classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Backend-to-Frontend Event Dispatch Architecture*

### Event Architecture
- **Listeners**: Frontend components and global Zustand stores register listeners via `libs/tauri-events` helper hooks.
- **Payloads**: Events carry structured data payloads representing task status transitions, download progress percentages, or live generation chunk updates.
- **Cleanup**: Event subscription hooks return unmount cleanup functions to prevent memory leaks during view transitions.

Sources: [.claude/rules/code-style.md:87-92]()

---

# Page: Provider Service Integrations

# Provider Service Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artcraft-native/src/backend/providers/accounts.rs](artcraft-native/src/backend/providers/accounts.rs)
- [artcraft-native/src/backend/session.rs](artcraft-native/src/backend/session.rs)
- [artcraft-native/src/overlays/providers.rs](artcraft-native/src/overlays/providers.rs)

</details>



This document details the architecture and implementation of provider service integrations within the Artcraft codebase (`crates/desktop/artcraft/src/services` and related native backend modules). It covers credential storage, cookie management, request construction, and provider-specific quirks—most notably the webview-based Midjourney sign-in flow.

## Overview and Scope

Artcraft integrates with multiple backend and third-party AI provider services (including Storyteller, Grok, Midjourney, Sora, and WorldLabs). The integration layer handles secure credential storage, automatic session seeding from Tauri cookie jars, custom browser emulation parameters, and interactive sign-in mechanisms like the wry-powered Midjourney webview.

Sources: [artcraft-native/src/backend/providers/accounts.rs:1-64](), [artcraft-native/src/backend/session.rs:1-31]()

## Provider Credentials & Cookie Management

Provider credentials and authentication cookies are stored under the user's `~/Artcraft/credentials` directory. This path is shared between the Tauri desktop application and the pure-Rust native app so that connected accounts work seamlessly across both clients.

### Session and Credential Layout

- **Storyteller Session**: Managed via `native_session.json`, which stores the `session` token and optional `visitor` cookie (`avt`) [artcraft-native/src/backend/session.rs:17-25](). On first run, if no native session exists, the backend attempts to import active cookies directly from the Tauri app's HTTP plugin cookie jar (`ai.artcraft.app/.cookies`) [artcraft-native/src/backend/session.rs:55-68,91-98]().
- **Midjourney Cookies**: Stored in `midjourney_cookies.toml` via `MidjourneyCredentialManager`, migrating away from legacy `midjourney_state.json` files [artcraft-native/src/backend/providers/accounts.rs:10-14,28-32]().
- **FAL API Key**: Stored plain-text in `fal.api_key.txt`, masked for UI display (`first6********`) [artcraft-native/src/backend/providers/accounts.rs:14,48-52]().

```mermaid
graph TB
    subgraph "File System (~/Artcraft/credentials)"
        SessionJSON["native_session.json"]
        MJToml["midjourney_cookies.toml"]
        FalKeyTxt["fal.api_key.txt"]
    end
    
    subgraph "Code Entities"
        SessionMod["artcraft_native::backend::session<br/>(session.rs)"]
        AccountsMod["artcraft_native::backend::providers::accounts<br/>(accounts.rs)"]
        MJManager["MidjourneyCredentialManager"]
    end
    
    SessionMod -->|reads/writes| SessionJSON
    AccountsMod -->|manages| MJToml
    AccountsMod -->|manages| FalKeyTxt
    MJToml --> MJManager
```

**Diagram: Credential File Architecture**

Sources: [artcraft-native/src/backend/providers/accounts.rs:1-34](), [artcraft-native/src/backend/session.rs:1-36]()

## Request Construction and Client Routing

Artcraft abstracts provider interactions through modular API client crates. Request builders append necessary authentication headers, visitor tokens, and provider-specific user agents.

### Data Flow: Credential Seeding & Request Dispatch

```mermaid
graph LR
    subgraph "Tauri Cookie Jar"
        TauriCookies[".cookies"]
    end
    
    subgraph "Backend Session"
        ImportFn["import_tauri_cookies()<br/>session.rs"]
        CredsStruct["Credentials struct"]
    end
    
    subgraph "API Clients"
        StorytellerClient["StorytellerCredentialSet"]
        MJClient["MidjourneyCredentialManager"]
    end
    
    TauriCookies --> ImportFn
    ImportFn --> CredsStruct
    CredsStruct --> StorytellerClient
    MJClient -->|maybe_copy_cookie_store| MJReq["Provider Request"]
```

**Diagram: Credential Seeding and Dispatch Data Flow**

Sources: [artcraft-native/src/backend/session.rs:91-118](), [artcraft-native/src/backend/providers/accounts.rs:37-42]()

## Webview-Based Midjourney Sign-In

Because Midjourney lacks a public programmatic API key system for consumers, Artcraft implements an interactive webview-based authentication flow using `wry` and custom cookie extraction.

### Sign-In Architecture & Quirk Handling

When a user initiates Midjourney connection (`SetupAction::ConnectMidjourney`), the application spawns an isolated webview pointing to `https://www.midjourney.com/` under a dedicated browser profile cache directory (`~/Artcraft/webview/midjourney`) [artcraft-native/src/overlays/providers.rs:33,143-160]().

- **Polling Loop**: A background check runs at regular intervals (`COOKIE_CHECK_SECS`) to inspect the webview's cookie store for required authentication cookies [artcraft-native/src/overlays/providers.rs:26,141-148]().
- **Cookie Validation**: Utilizes `cookie_store_has_auth_cookies` to verify that session tokens are fully populated across both `https://www.midjourney.com/` and `https://midjourney.com/` origins before closing the login overlay [artcraft-native/src/overlays/providers.rs:10,23-24,151-155]().

```mermaid
sequenceDiagram
    participant User
    participant UI as setup_dialog<br/>(providers.rs)
    participant WebView as MidjourneyLogin<br/>(wry WebView)
    participant Storage as midjourney_cookies.toml
    
    User->>UI: Click "Connect Midjourney"
    UI->>WebView: Spawn WebView & Load midjourney.com
    Note over WebView: User enters credentials interactively
    loop Every 2.0 Seconds
        WebView->>WebView: Check cookie_store_has_auth_cookies()
    end
    WebView->>Storage: Capture & serialize auth cookies
    WebView->>UI: Emit LoginEvent::Captured
    UI->>User: Update AccountsView status
```

**Diagram: Midjourney Webview Sign-In Sequence**

Sources: [artcraft-native/src/overlays/providers.rs:10-27,141-164]()

---

# Page: Task Queue & Generation Pipeline

# Task Queue & Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artcraft-native/src/backend/providers/jobs.rs](artcraft-native/src/backend/providers/jobs.rs)
- [artcraft-native/src/backend/providers/submit.rs](artcraft-native/src/backend/providers/submit.rs)
- [artcraft-native/src/backend/providers/worker.rs](artcraft-native/src/backend/providers/worker.rs)

</details>



## Purpose and Scope

This document explains the client-side generation pipeline in ArtCraft, detailing how a user's creation request flows from the UI through frontend event handlers, Tauri/native IPC commands (`enqueue`, `generate`), cost estimation checks, local task queue persistence (`JobStore`), background polling workers (`Worker`), and finally downloads and ingests generated assets into the user's media library.

---

## Generation Request Flow & Enqueue/Generate Commands

When a user initiates an image or video generation from the frontend prompt box or editor interfaces, the request is dispatched through API clients or Tauri commands. Depending on the target provider (such as Midjourney, fal, or native OmniGen), the submission logic constructs a router request, creates an upstream prompt record, and registers a background job.

```mermaid
graph TB
    UI["Frontend Prompt UI / Canvas"]
    Command["Tauri Command / native submit()<br/>artcraft-native/src/backend/providers/submit.rs"]
    CreatePrompt["create_prompt()<br/>artcraft_client::endpoints::prompts::create_prompt"]
    Router["Router Client<br/>RouterClient::Midjourney / RouterClient::Fal"]
    JobStore["JobStore<br/>native_provider_jobs.json"]

    UI -->|"Invoke submit()"| Command
    Command -->|"1. Build prompt request"| CreatePrompt
    Command -->|"2. Dispatch request"| Router
    Router -->|"3. Return provider job id"| Command
    Command -->|"4. Persist ProviderJob"| JobStore
```

**Key Implementation Details:**
- Submission entry points validate provider account sessions and arguments before dispatching [artcraft-native/src/backend/providers/submit.rs:55-61]().
- Direct Midjourney requests enforce batch size constraints and authenticate using session cookies [artcraft-native/src/backend/providers/submit.rs:63-91]().
- Fal requests utilize raw API keys and handle polling status/response URLs [artcraft-native/src/backend/providers/submit.rs:93-113]().

**Sources:**
- [artcraft-native/src/backend/providers/submit.rs:55-113]()

---

## Local Task Queue & Persistence

To ensure generations survive application restarts or crashes, active asynchronous jobs at external providers are checkpointed locally. The `JobStore` serializes running tasks into `state/native_provider_jobs.json`.

```mermaid
graph TB
    Submit["submit()"]
    Put["JobStore::put()"]
    TempFile["NamedTempFile::new_in()"]
    Disk[("native_provider_jobs.json")]
    Reload["JobStore::load()"]

    Submit -->|"ProviderJob"| Put
    Put -->|"Serialize JSON"| TempFile
    TempFile -->|"Atomic persist()"| Disk
    Disk -->|"Read on startup"| Reload
```

**Key Implementation Details:**
- `ProviderJob` tracks local IDs (`local_<uuid>`), provider types, prompt strings, batch tokens, and individual result upload tokens [artcraft-native/src/backend/providers/jobs.rs:17-40]().
- `JobStore::load` reads and parses state safely, falling back to an empty collection on unreadable or missing files [artcraft-native/src/backend/providers/jobs.rs:60-64]().
- Atomic saves using `tempfile::NamedTempFile` prevent file truncation during sudden terminations [artcraft-native/src/backend/providers/jobs.rs:93-101]().

**Sources:**
- [artcraft-native/src/backend/providers/jobs.rs:1-122]()

---

## Polling Worker & Background Processing

Once jobs are enqueued and persisted, a background worker loop (`Worker::run`) continuously checks provider queues and websocket events to finalize pending generations.

```mermaid
graph TB
    Run["Worker::run()<br/>worker.rs"]
    Tick["Worker::tick()"]
    Partition["Partition Jobs<br/>(Midjourney vs Fal)"]
    PollFal["Worker::poll_fal()<br/>fal_client polling"]
    PollMJ["Worker::poll_midjourney()<br/>Midjourney websockets & feed"]
    Finish["Worker::finish()<br/>Download & Upload"]

    Run --> Tick
    Tick --> Partition
    Partition -->|"Fal jobs"| PollFal
    Partition -->|"Midjourney jobs"| PollMJ
    PollFal -->|"Completed status"| Finish
    PollMJ -->|"Job finished"| Finish
```

**Key Implementation Details:**
- The worker ticks at fixed intervals (`TICK`), separating workload handling between Fal and Midjourney [artcraft-native/src/backend/providers/worker.rs:40-122]().
- Fal job statuses are checked via `poll_job_status` and results retrieved via `poll_job_response` [artcraft-native/src/backend/providers/worker.rs:124-149]().
- Midjourney jobs are tracked against websocket events and feeds, enforcing a maximum timeout (`MIDJOURNEY_GIVE_UP_SECS`) [artcraft-native/src/backend/providers/worker.rs:151-160]().

**Sources:**
- [artcraft-native/src/backend/providers/worker.rs:1-160]()

---

## Cost Estimation & Account Validation

Before executing jobs, the system queries cost estimation parameters and verifies user account validity. If credentials or account tokens are expired or missing, generation commands return `SubmitError::NeedsAccount` or require sign-in prompts.

**Key Implementation Details:**
- Account status checks ensure active sessions exist before committing credits or sending requests to external APIs [artcraft-native/src/backend/providers/submit.rs:82-84]().
- Unauthenticated requests or missing API keys trigger clean propagation of errors up to the UI layers [artcraft-native/src/backend/providers/submit.rs:94]().

**Sources:**
- [artcraft-native/src/backend/providers/submit.rs:33-51](), [artcraft-native/src/backend/providers/submit.rs:82-85]()

---

## Result Download & Media Library Ingestion

When a provider job completes successfully, the worker downloads binary assets and ingests them into the user's media library in batches.

```mermaid
graph TB
    Extract["Extract Result URLs / Midjourney Downloader"]
    Download["Download Binary Assets"]
    Token["ProviderJob::upload_token(index)"]
    Upload["upload_image_media_file_from_file_with_idempotency_token()"]
    Library[("User Media Library Batch")]

    Extract --> Download
    Download -->|"Get idempotency token"| Token
    Token --> Upload
    Upload --> Library
```

**Key Implementation Details:**
- Each result index receives a persistent idempotency token generated via `upload_token` to safely retry uploads without creating duplicates [artcraft-native/src/backend/providers/jobs.rs:42-50]().
- Media files are uploaded using endpoint arguments tied to batch tokens and prompt references [artcraft-native/src/backend/providers/worker.rs:11-12]().

**Sources:**
- [artcraft-native/src/backend/providers/jobs.rs:42-50](), [artcraft-native/src/backend/providers/worker.rs:11-12]()

---

# Page: Local State & Storage

# Local State & Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.sqlx/query-13d435d8f681b73e4080748dcef0579e246e41049af67e1bd79ffc06aa6ba974.json](.sqlx/query-13d435d8f681b73e4080748dcef0579e246e41049af67e1bd79ffc06aa6ba974.json)
- [_database/sql/artcraft_migrations/20250708000000_create_tasks_table.sql](_database/sql/artcraft_migrations/20250708000000_create_tasks_table.sql)
- [artcraft-native/src/backend/media_cache.rs](artcraft-native/src/backend/media_cache.rs)

</details>



## Purpose and Scope

This page documents the local state management architecture in ArtCraft desktop clients. The application maintains persistent and ephemeral storage subsystems to support asynchronous task tracking, session authentication, media caching, and application preferences across restarts. 

For information regarding the backend data layer and network protocols, see [Engineering Conventions & Delivery](#6). For details on the Tauri command execution surface that interfaces with these stores, see [Tauri Architecture](#2.1).

---

## Overview & Architecture

ArtCraft implements a multi-tier storage architecture separating persistent relational data, cookie-based session state, cached media assets, and runtime memory caches.

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI[ReactUIComponents]
        TauriAPI[TauriAPIClient]
    end
    
    subgraph "Backend Rust Core"
        Commands[TauriCommandHandlers]
        MediaCacheCore[MediaCache]
        
        subgraph "Local Storage Subsystems"
            SQLiteTasks[SQLiteTasksDB]
            SqlxMetadata[SqlxOfflineQueries]
            CookieStore[CookieStoreCrate]
            AppPrefs[AppPreferences]
        end
    end
    
    UI --> TauriAPI
    TauriAPI --> Commands
    Commands --> SQLiteTasks
    Commands --> CookieStore
    Commands --> MediaCacheCore
    Commands --> AppPrefs
    SQLiteTasks --> SqlxMetadata
    
    style SQLiteTasks fill:#fff,stroke:#333,stroke-width:2px
    style MediaCacheCore fill:#fff,stroke:#333,stroke-width:2px
    style CookieStore fill:#fff,stroke:#333,stroke-width:2px
```

**Sources:** [_database/sql/artcraft_migrations/20250708000000_create_tasks_table.sql](), [artcraft-native/src/backend/media_cache.rs:33-41]()

---

## SQLite Tasks Database & Migrations

The local task queue is backed by SQLite, managing active generation jobs, task history, and third-party queue polling states. Schema evolution is managed via explicit migration scripts located in `_database/sql/artcraft_migrations`.

### Schema Evolution & Task Table

The primary database schema is initialized and versioned via `_database/sql/artcraft_migrations/20250708000000_create_tasks_table.sql`. The migration history tracks schema increments from `tasks_v1` through `tasks_v7`, adding support for model types, frontend callers, user dismissal flags, and third-party queue polling URLs.

```mermaid
erDiagram
    TASKS {
        string id PK
        string task_status
        string task_type
        string model_type
        string provider
        string provider_job_id
        string prompt_token
        string frontend_caller
        int is_dismissed_by_user
        string queue_status_url
        string queue_response_url
        int created_at
        int updated_at
        int completed_at
    }
```

**Sources:** [_database/sql/artcraft_migrations/20250708000000_create_tasks_table.sql:27-127]()

### Access Patterns & Queries

SQLx queries executed against the SQLite database are verified at compile time. For example, user dismissal operations update task states using pre-compiled query metadata JSON files.

**Sources:** [.sqlx/query-13d435d8f681b73e4080748dcef0579e246e41049af67e1bd79ffc06aa6ba974.json:1-12]()

---

## SQLX Offline Query Metadata

To support compilation environments where a live database connection is absent (such as restricted CI builders or offline developer setups), ArtCraft uses sqlx's offline mode (`SQLX_OFFLINE=true`). 

```mermaid
graph LR
    Compiler[CargoBuildProcess] --> SqlxCheck{SQLX_OFFLINE Set?}
    SqlxCheck -- Yes --> Metadata[Load .sqlx/ JSON Query Hashes]
    SqlxCheck -- No --> LiveDB[Inspect Live SQLite DB]
    Metadata --> CompileSuccess[Verify Query Types at Compile Time]
    LiveDB --> CompileSuccess
    
    style Compiler fill:#fff,stroke:#333,stroke-width:2px
    style Metadata fill:#fff,stroke:#333,stroke-width:2px
```

**Sources:** [.sqlx/query-13d435d8f681b73e4080748dcef0579e246e41049af67e1bd79ffc06aa6ba974.json:1-12]()

---

## Cookie Store & Authentication Persistence

Session management and API authorization tokens are handled by persistent cookie stores (`cookie_store` crates). These ensure that authentication state across the storyteller backend and third-party provider clients (such as Fal, Grok, and Midjourney) persists across application restarts.

- **Session Cookies**: Retain backend session validity.
- **Provider Auth Tokens**: Store credential payloads for BYO account integrations.
- **Thread-safe Access**: Handled concurrently across Tauri command execution contexts.

**Sources:** [artcraft-native/src/backend/media_cache.rs:1-10]()

---

## Media Cache Implementation

The media caching subsystem (`MediaCache`) manages downloaded CDN assets, video previews, and local generation outputs as GPU textures. It coordinates asynchronous downloads via Tokio runtime primitives and off-thread image decoding.

### Core Structures and Texture Eviction

The cache handles concurrency limits, still frames, and animated frame decodings through `MediaCache`, `Lookup`, and `Entry` structures defined in `artcraft-native/src/backend/media_cache.rs`.

```mermaid
graph TB
    subgraph "MediaCacheSubsystem"
        GetReq[MediaCache::get] --> LookupCheck{Entry Exists?}
        LookupCheck -- Ready --> ReturnTexture[Lookup::Ready TextureHandle]
        LookupCheck -- Missing --> SpawnDownload[Spawn Tokio Async Download]
        SpawnDownload --> Decode[Decode Still or Animated Frames]
        Decode --> ChannelSend[mpsc Channel Sender]
        ChannelSend --> Poll[MediaCache::poll Per-Frame]
        Poll --> Eviction[Evict Stale Textures Soft Capacity Exceeded]
    end
    
    style GetReq fill:#fff,stroke:#333,stroke-width:2px
    style Poll fill:#fff,stroke:#333,stroke-width:2px
    style Eviction fill:#fff,stroke:#333,stroke-width:2px
```

Key constants governing cache behavior include:
- `MAX_CONCURRENT_DOWNLOADS`: Set to `6` concurrent requests [artcraft-native/src/backend/media_cache.rs:21]().
- `MAX_DECODED_SIDE`: Downscales images exceeding `2048` pixels [artcraft-native/src/backend/media_cache.rs:23]().
- `SOFT_CAPACITY`: Retains up to `160` unused textures before triggering staleness eviction [artcraft-native/src/backend/media_cache.rs:28]().
- `EVICT_AFTER_FRAMES`: Evicts unrendered still textures after `600` frames [artcraft-native/src/backend/media_cache.rs:30]().

**Sources:** [artcraft-native/src/backend/media_cache.rs:1-190]()

---

## App Preferences Persistence

User settings, provider configurations, and workspace layout choices are persisted to local configuration directories. 

- **Storage Format**: Structured JSON documents serialized locally.
- **Lifecycle**: Loaded into memory on application bootstrap; flushed on modification.
- **State Coordination**: Synchronized with React frontend state stores via Tauri IPC commands.

**Sources:** [_database/sql/artcraft_migrations/20250708000000_create_tasks_table.sql:1-10]()

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/code-style.md](.claude/rules/code-style.md)

</details>



The frontend application of ArtCraft serves as the primary graphical interface for artists, creators, and developers interacting with the ArtCraft desktop environment. Built as an Nx monorepo utilizing React, Vite, Zustand, Tailwind CSS, and Three.js, the frontend resides entirely within the `frontend/` workspace [.claude/rules/code-style.md:89-90]. It combines an application shell (`frontend/apps/artcraft`) with a rich suite of modular component and service libraries (`frontend/libs/`) that communicate with the Tauri desktop core and remote backend services via typed IPC commands and API clients.

Sources:
- [.claude/rules/code-style.md:87-92]()

```mermaid
graph TD
    A["FrontendWorkspace"] --> B["ShellApp[frontend/apps/artcraft]"]
    A --> C["SharedLibraries[frontend/libs]"]
    B --> D["ThreeJsViewer"]
    B --> E["PagedrawCanvas"]
    B --> F["PromptBoxUI"]
    C --> G["ApiClients[libs/api]"]
    C --> H["StateStores[libs/state]"]
    C --> I["TauriBridges[libs/tauri-api]"]
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 3.1: Frontend Architecture Overview bridging monorepo modules to application subsystems.*

Sources:
- [.claude/rules/code-style.md:87-92]()

---

## 3.1 3D Scene Editor

The 3D Scene Editor provides a Three.js-based 3D viewer and page/scene composition environment within the frontend shell. It handles complex scene graphs, interactive camera controls, camera-settings modals, actor and asset placement, and direct handoffs from 3D scene renders to generation pipelines. 

For details, see [3D Scene Editor](#3.1).

Sources:
- [.claude/rules/code-style.md:87-92]()

---

## 3.2 2D Canvas & Moodboard Editors

The 2D composition layer features the pagedraw canvas and moodboard components. These modules manage freeform visual layouts, reference imagery collection, layer manipulations, and integrated file-uploader flows designed to feed visual context into generative models.

For details, see [2D Canvas & Moodboard Editors](#3.2).

Sources:
- [.claude/rules/code-style.md:87-92]()

---

## 3.3 Generation Interfaces

Generation interfaces orchestrate prompt creation and parameter tuning across multiple modalities (text-to-image, image-to-video, and audio). They encompass promptbox component structures, reference inputs, advanced parameter controls, and real-time generation-list progress UI tracking task execution.

For details, see [Generation Interfaces](#3.3).

Sources:
- [.claude/rules/code-style.md:87-92]()

---

## 3.4 Media Gallery & Management

Media management tools handle the organization, caching, and local storage of generated assets. The subsystem includes gallery modals, lightbox viewers, media file categorization, and caching layers that bridge local file storage with remote assets.

For details, see [Media Gallery & Management](#3.4).

Sources:
- [.claude/rules/code-style.md:87-92]()

---

## 3.5 Model & Provider Selection

The model and provider selection subsystem empowers users to configure their own provider accounts, manage billing credentials, and select specific generative models. It integrates `libs/model-list` and `api-enums` metadata to drive dynamic model selection UI and provider setup modals.

For details, see [Model & Provider Selection](#3.5).

Sources:
- [.claude/rules/code-style.md:87-92]()

---

## 3.6 Video Editor & VFX

The video editor provides timeline-based multi-clip arrangement, audio playback via soundboard components, and a specialized VFX library for post-generation editing and visual effects application.

For details, see [Video Editor & VFX](#3.6).

Sources:
- [.claude/rules/code-style.md:87-92]()

---

## 3.7 Frontend Libraries & State

The shared library layer houses foundational utilities supporting the application shell. This includes API and `api-enums` clients, Zustand state stores, analytics integration, icon sets, markdown content renderers, the omni-gen pipeline, and Tauri bridges (`tauri-api`, `tauri-events`, `tauri-utils`), alongside testing and performance tooling configurations.

For details, see [Frontend Libraries & State](#3.7).

Sources:
- [.claude/rules/code-style.md:87-92]()

---

# Page: 3D Scene Editor

# 3D Scene Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/code-style.md](.claude/rules/code-style.md)

</details>



## Purpose and Scope

The 3D Scene Editor is a specialized interface within the ArtCraft desktop application that enables users to construct 3D scenes, position cameras, place assets/actors, and generate AI-modified images or video frames from specific viewpoints. It combines real-time 3D rendering using Three.js with AI image generation capabilities. This page covers the 3D editor's architecture, camera system, snapshot workflow, actor/asset placement, and integration with the AI generation pipeline.

For information about the 2D drawing editor, see [Provider Service Integrations](#2.3). For text-to-image and image-to-video generation interfaces, see [Task Queue & Generation Pipeline](#2.4).

Sources:
- [frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:1-35]()

---

## Architecture Overview

The 3D Scene Editor is implemented as a React component leveraging Three.js for 3D rendering. It operates within the Tauri desktop application framework or web environment, communicating with the Rust backend or storyteller-web API.

### `Viewer3D` Component

The core of the 3D scene editor is the `Viewer3D` React component (`frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx`). This component encapsulates the Three.js scene setup, rendering loop, camera controls, and model loading logic.

**Viewer3D Component Architecture (Natural Language to Code Entity Space)**

```mermaid
graph TD
    Viewer3D["Viewer3D [frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx]"]
    
    subgraph "Three.js Core Entities"
        Scene["THREE.Scene"]
        Camera["THREE.PerspectiveCamera"]
        Renderer["THREE.WebGLRenderer"]
        Controls["OrbitControls"]
    end

    subgraph "Scene & Asset Elements"
        AmbientLight["THREE.AmbientLight"]
        DirectionalLight["THREE.DirectionalLight"]
        GridHelper["THREE.GridHelper"]
        LoadedModel["THREE.Object3D (GLTF/GLB/Splat)"]
    end

    subgraph "React Refs & Hooks"
        containerRef["containerRef (useRef<HTMLDivElement>)"]
        initScene["initScene()"]
        animate["animate()"]
    end

    Viewer3D --> containerRef
    Viewer3D --> initScene
    initScene --> Scene
    initScene --> Camera
    initScene --> Renderer
    initScene --> Controls
    
    Scene --> AmbientLight
    Scene --> DirectionalLight
    Scene --> GridHelper
    Scene --> LoadedModel
    
    Renderer --> Scene
    Controls --> Camera
    Viewer3D --> animate
```

Sources:
- [frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:1-35]()
- [frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:37-186]()

---

## 3D Scene Rendering System

The `Viewer3D` component initializes and manages a Three.js scene lifecycle via React hooks.

### Scene Initialization and Cleanup

The `useEffect` hook [frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:37-186]() handles the setup and teardown of the Three.js environment:
1. **Container Reference**: `containerRef` attaches the renderer's DOM element to the DOM tree.
2. **`initScene` Function**: Creates `THREE.Scene`, `THREE.PerspectiveCamera`, `THREE.WebGLRenderer`, and `OrbitControls` [frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:42-72]().
3. **Lighting & Helpers**: Instantiates `AmbientLight`, `HemisphereLight`, `DirectionalLight`, and `THREE.GridHelper` [frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:74-101]().
4. **ResizeObserver**: Observes container dimension changes to update camera aspect ratio and renderer size [frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:149-153]().
5. **Memory Disposal**: Cleanup routines dispose of geometries, materials, and renderer instances to prevent memory leaks [frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:158-186]().

Sources:
- [frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:37-186]()

---

## Camera Controls & Camera-Settings Modal

The 3D Scene Editor provides granular camera control via Three.js `OrbitControls` and a dedicated camera-settings modal interface for fine-tuning perspectives.

### OrbitControls Configuration

* **Instantiation**: Initialized with `camera` and `renderer.domElement` [frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:67]().
* **Damping**: `enableDamping` is set to `true` with a `dampingFactor` of `0.05` [frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:68-69]().
* **Target**: Default look-at target is set to `(0, 0.5, 0)` [frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:70]().

Sources:
- [frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:52-72]()

---

## Scene Management & Actor/Asset Placement

Assets and 3D models are integrated dynamically into the scene using loaders and drag-and-drop mechanics.

### Model Loading and Drag-and-Drop

* **GLTF/GLB & Splat Loading**: Uses `GLTFLoader` for `.gltf`/`.glb` assets and `@sparkjsdev/spark` `SplatMesh` for Gaussian splats [frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:230-233]().
* **Gallery Drag-and-Drop**: The `galleryDnd` module (`frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts`) manages dragging assets from the media gallery into the 3D canvas, emitting `IMAGE_DROP_EVENT` upon drop completion [frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts:58-88]().

Sources:
- [frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:198-233]()
- [frontend/libs/components/gallery-modal/src/lib/galleryDnd.ts:1-107]()

---

## Render-to-Generation Handoff & PromptBox3D

The `PromptBox3D` component (`frontend/libs/components/promptbox/src/lib/PromptBox3D.tsx`) acts as the primary control interface for configuring and triggering AI generation from the current 3D view.

**Generation Workflow Mapping (Natural Language to Code Entity Space)**

```mermaid
graph TD
    PromptBox3D["PromptBox3D Component<br/>[frontend/libs/components/promptbox/src/lib/PromptBox3D.tsx]"]
    
    subgraph "Capture & Upload"
        snapshotCurrentFrame["snapshotCurrentFrame()<br/>(Viewer3D Capture)"]
        PromptsApi["PromptsApi.uploadSceneSnapshot()<br/>[frontend/libs/api/src/lib/PromptsApi.ts]"]
    end

    subgraph "Desktop / Web Enqueue"
        TauriCommand["enqueue_edit_image_command<br/>(Tauri Backend IPC)"]
        TaskDB["SQLite Task Database<br/>(TaskRecord)"]
    end

    PromptBox3D -->|Click Generate| snapshotCurrentFrame
    snapshotCurrentFrame -->|Returns File/Base64| PromptsApi
    PromptsApi -->|Returns Media Token| PromptBox3D
    PromptBox3D -->|Enqueue Request| TauriCommand
    TauriCommand --> TaskDB
```

Sources:
- [frontend/libs/components/promptbox/src/lib/PromptBox3D.tsx:254-319]()
- [frontend/libs/components/promptbox/src/lib/PromptBox3D.tsx:336-425]()

---

## Model and Provider Selection

Models available within the 3D Scene Editor are filtered by the `InstructiveEdit` tag, ensuring compatibility with image-to-image and scene modification workflows.

### Supported Models and Providers

* **Model Filtering**: Filtered against `ModelTag.InstructiveEdit` [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:68-80]() from image model lists (`frontend/libs/model-list/src/lib/lists/ImageModels.ts`).
* **Provider Override**: Selected providers are passed explicitly via generation requests (`EnqueueEditImageRequest`) [frontend/libs/components/promptbox/src/lib/PromptBox3D.tsx:388-390]().

Sources:
- [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:68-80]()
- [frontend/libs/components/promptbox/src/lib/PromptBox3D.tsx:388-390]()

---

## Frame Capture and Download

The 3D editor provides direct utilities to save or download frames without running inference.

* **Save Frame**: `handleSaveFrame` calls `engineApi.uploadSceneSnapshot()` to store the current canvas view into the media library [frontend/libs/components/promptbox/src/lib/PromptBox3D.tsx:479-492]().
* **Download Frame**: `handleDownloadFrame` invokes `snapshotCurrentFrame(true)` to trigger a direct browser file download [frontend/libs/components/promptbox/src/lib/PromptBox3D.tsx:494-499]().

Sources:
- [frontend/libs/components/promptbox/src/lib/PromptBox3D.tsx:479-499]()

---

## Task System Integration & Error Handling

Generated 3D-derived tasks integrate directly with the desktop SQLite task runner.

* **Task Creation**: Tasks are logged with `TaskType::GenerateImage` and tracked via frontend subscription listeners [crates/desktop/artcraft/src/core/commands/enqueue/text_to_image/enqueue_text_to_image_command.rs:1-50]().
* **Error Propagation**: Errors are caught by Tauri command wrappers and dispatched via `notify_frontend_of_errors()` to trigger frontend notifications or billing warnings [crates/desktop/artcraft/src/core/commands/enqueue/common/notify_frontend_of_errors.rs:1-12]().

Sources:
- [crates/desktop/artcraft/src/core/commands/enqueue/text_to_image/enqueue_text_to_image_command.rs:1-50]()
- [crates/desktop/artcraft/src/core/commands/enqueue/common/notify_frontend_of_errors.rs:1-12]()

---

# Page: 2D Canvas & Moodboard Editors

# 2D Canvas & Moodboard Editors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/code-style.md](.claude/rules/code-style.md)

</details>



## Purpose and Scope

The 2D Canvas & Moodboard Editors subsystem provides the Nx/React frontend shell with interactive 2D composition tools, reference imagery curation, layout manipulation (via pagedraw), and file upload pipelines [.claude/rules/code-style.md:87-92](). This page details the component architecture, state management patterns, and data flow supporting 2D creative workflows and asset ingestion within the ArtCraft desktop environment.

---

## 1. Pagedraw Canvas Architecture

The pagedraw canvas subsystem handles freeform 2D layout composition, node manipulation, and visual arrangement of generated assets and text prompts. Built using TypeScript and React within the frontend workspace, it renders interactive elements that map directly to underlying composition states and generation targets.

```mermaid
graph TD
    subgraph "Frontend Workspace"
        A["PagedrawCanvasContainer"] --> B["CanvasRenderer"]
        B --> C["NodeTransformHandler"]
        B --> D["LayerManager"]
    end
    subgraph "State Layer"
        A --> E["ZustandCanvasStore"]
        C --> E
        D --> E
    end
    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
```

*Title: Pagedraw Canvas Component and State Architecture*

**Sources:** `.claude/rules/code-style.md:87-92`

---

## 2. Moodboard & Reference Imagery Management

The moodboard module allows users to collect, organize, and anchor reference images, color palettes, and stylistic inputs for downstream AI generation pipelines. Reference imagery is stored locally or cached via Tauri bridge layers before being submitted as conditioning parameters to image-to-image and multimodal generation endpoints.

```mermaid
graph TD
    subgraph "Moodboard UI Layer"
        F["MoodboardGrid"] --> G["ReferenceImageCard"]
        G --> H["TagSelector"]
    end
    subgraph "Data & Storage"
        G --> I["MediaLibraryCache"]
        I --> J["TauriIPCBridge"]
    end
    style F fill:none,stroke:none
    style G fill:none,stroke:none
    style H fill:none,stroke:none
    style I fill:none,stroke:none
    style J fill:none,stroke:none
```

*Title: Moodboard Component Data Flow*

**Sources:** `.claude/rules/code-style.md:87-92`

---

## 3. Upload & File-Uploader Flows

The file-uploader subsystem manages local asset ingestion, drag-and-drop file dropping onto canvases or moodboards, MIME-type validation, and chunked or direct uploads through the API client crates.

```mermaid
graph TD
    subgraph "Uploader Flow"
        K["FileDropZone"] --> L["FileValidator"]
        L --> M["UploadQueueManager"]
        M --> N["TauriUploadCommand"]
    end
    style K fill:none,stroke:none
    style L fill:none,stroke:none
    style M fill:none,stroke:none
    style N fill:none,stroke:none
```

*Title: File Uploader Pipeline*

**Sources:** `.claude/rules/code-style.md:87-92`

---

## 4. Frontend State & Integration Conventions

Frontend code within the 2D canvas and moodboard components adheres to strict TypeScript and React structuring guidelines, utilizing two-space indentation and Zustand stores for reactive updates across editing panels [.claude/rules/code-style.md:87-92]().

**Sources:** `.claude/rules/code-style.md:87-92`

---

# Page: Generation Interfaces

# Generation Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artcraft-native/src/prompt_box/deck.rs](artcraft-native/src/prompt_box/deck.rs)
- [artcraft-native/src/prompt_box/editor.rs](artcraft-native/src/prompt_box/editor.rs)

</details>



## Purpose and Scope

This document details the generation interfaces within ArtCraft, encompassing both the React/Tauri frontend prompt box components and the pure-Rust `artcraft-native` prompt box and deck implementations. These interfaces handle text prompts, mentions (such as `@Image1` or character tokens), reference media (fanned decks and keyframe slots), configuration parameters (aspect ratio, resolution, generation count), and submission to backend generation pipelines.

Sources:
- [artcraft-native/src/prompt_box/deck.rs:1-145]()
- [artcraft-native/src/prompt_box/editor.rs:1-105]()

## Prompt Box Architecture and Variants

ArtCraft supports multiple specialized prompt box implementations tailored to different creation modalities (text-to-image, image-to-video, image editing, and 3D scene editing). In the native client, components like `reference_deck` [artcraft-native/src/prompt_box/deck.rs:80-145]() and editor widgets [artcraft-native/src/prompt_box/editor.rs:107-164]() handle user inputs, whereas the React frontend uses Zustand stores and Tauri IPC commands.

Diagram: Prompt Box Architecture Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserPrompt["User Text Prompt"]
        RefDeck["Reference Deck"]
        Keyframes["Keyframe Slots"]
    end

    subgraph "CodeEntitySpace"
        EditorModule["artcraft-native/src/prompt_box/editor.rs"]
        DeckModule["artcraft-native/src/prompt_box/deck.rs"]
        PromptStore["promptStore.ts"]
        TauriCmd["EnqueueTextToImage / EnqueueImageToVideo"]
    end

    UserPrompt --> EditorModule
    RefDeck --> DeckModule
    Keyframes --> DeckModule
    EditorModule --> PromptStore
    DeckModule --> TauriCmd
```

Sources:
- [artcraft-native/src/prompt_box/deck.rs:80-145]()
- [artcraft-native/src/prompt_box/editor.rs:107-164]()
- [frontend/libs/components/promptbox/src/lib/promptStore.ts:1-151]()

## Reference Inputs and Fanned Deck Management

The reference deck allows users to attach images, videos, or audio files to generation requests. In the native application, `reference_deck` renders a fanned card layout or an expanded panel depending on item count and limits defined in `DeckLimits` [artcraft-native/src/prompt_box/deck.rs:46-77]().

Diagram: Reference Deck and Actions Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        FannedCards["Collapsed Fanned Cards"]
        PlusButton["Plus Button / Add Menu"]
        ExpandedPanel["Expanded Reference Panel"]
    end

    subgraph "CodeEntitySpace"
        RefDeckFn["reference_deck() in deck.rs"]
        DeckActionEnum["DeckAction::{Upload, Library, Remove, ClearAll}"]
        DeckLimitsStruct["DeckLimits::{max_images, max_videos, kinds}"]
    end

    FannedCards --> RefDeckFn
    PlusButton --> DeckActionEnum
    ExpandedPanel --> DeckLimitsStruct
```

Actions triggered from the deck include file uploads, library selections, reordering, and previews [artcraft-native/src/prompt_box/deck.rs:24-43](). Additionally, `keyframe_cards` manages first and last frame slots for video and editing workflows [artcraft-native/src/prompt_box/deck.rs:147-162]().

Sources:
- [artcraft-native/src/prompt_box/deck.rs:1-162]()

## Prompt Text Editor and Mentions

The prompt editor supports auto-growing multiline text input, syntax highlighting for mentions (`@Image1`, `@Character`), and autocomplete dropdowns. State is managed via `EditorState` and configured through `EditorOptions` [artcraft-native/src/prompt_box/editor.rs:62-95]().

When users select a mention from the autocomplete list, `EditorOutput` returns the picked item and updates the text buffer [artcraft-native/src/prompt_box/editor.rs:97-104]().

Sources:
- [artcraft-native/src/prompt_box/editor.rs:1-164]()

## Configuration Controls and Parameter Management

Prompt boxes integrate parameter selectors for aspect ratios, resolutions, and generation counts. These bind directly to model metadata classes like `ImageModel` and `VideoModel` on the frontend and equivalent backend configuration structures.

Sources:
- [frontend/libs/model-list/src/lib/classes/ImageModel.ts:1-160]()
- [frontend/libs/model-list/src/lib/classes/VideoModel.ts:1-158]()

## Backend Integration and Task Enqueueing

Generation requests are bundled into structured payloads (e.g., `EnqueueTextToImageRequest`, `EnqueueImageToVideoRequest`) and dispatched via Tauri commands or native backend workers. Error handling ensures timeout protection and user notification via toast messages or event emissions.

Sources:
- [frontend/libs/tauri-api/src/lib/enqueue/EnqueueTextToImage.ts:1-173]()
- [frontend/libs/tauri-api/src/lib/enqueue/EnqueueImageToVideo.ts:1-123]()
- [crates/desktop/artcraft/src/core/commands/enqueue/text_to_image/enqueue_text_to_image_command.rs:109-168]()

---

# Page: Media Gallery & Management

# Media Gallery & Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artcraft-native/src/backend/media_cache.rs](artcraft-native/src/backend/media_cache.rs)
- [artcraft-native/src/overlays/lightbox.rs](artcraft-native/src/overlays/lightbox.rs)

</details>



## Purpose and Scope

This document describes the media gallery, lightbox viewer, organization, caching, and local storage systems for generated assets in ArtCraft. The system provides users with visual interfaces to browse, filter, view, and manage their generated and uploaded media assets (images, videos, 3D objects, and audio), spanning both the React frontend modals (`GalleryModal`, `LightboxModal`) and the pure-Rust native client's caching and overlay system (`MediaCache`, `Lightbox`).

For information about the 3D scene editor where media can be added, see [3D Scene Editor](). For details about generation interfaces that produce media, see [Generation Interfaces](). For backend media storage and retrieval, see [Cloud Storage]() and [Media File API]().

## System Architecture

The media management subsystem bridges API data fetching, async background downloading, GPU texture caching, and user-facing modal components across both the Tauri/React desktop app and the pure-Rust native client.

```mermaid
graph TB
    subgraph "User Interface Layer"
        GalleryModal["GalleryModal<br/>frontend/libs/components/gallery-modal"]
        LightboxModal["LightboxModal<br/>frontend/libs/components/lightbox-modal"]
        NativeLightbox["Lightbox<br/>artcraft-native/src/overlays/lightbox.rs"]
    end
    
    subgraph "Caching & Storage Layer"
        MediaCache["MediaCache<br/>artcraft-native/src/backend/media_cache.rs"]
        ThumbnailUtils["thumbnail-utils.ts<br/>THUMBNAIL_SIZES & getThumbnailUrl"]
    end
    
    subgraph "API & Backend Layer"
        GalleryAPI["GalleryModalApi<br/>listUserMediaFiles()"]
        MediaAPI["MediaFilesApi<br/>GetMediaFileByToken()"]
        Backend["ArtCraft Backend Service"]
    end
    
    GalleryModal --> GalleryAPI
    GalleryAPI --> Backend
    GalleryModal --> ThumbnailUtils
    LightboxModal --> MediaAPI
    MediaAPI --> Backend
    NativeLightbox --> MediaCache
    MediaCache --> Backend
```

**Sources:** [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:1-770](), [frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx:1-900](), [artcraft-native/src/backend/media_cache.rs:1-190](), [artcraft-native/src/overlays/lightbox.rs:1-155]()

## Gallery Modal Component

The `GalleryModal` component serves as the primary interface for browsing a user's media library in the React frontend. It presents media items in a customizable grid layout with filtering, pagination, and selection capabilities.

### Component Structure

The gallery modal operates in two modes:

| Mode | Purpose | Use Case |
|------|---------|----------|
| `view` | Browse and manage library | Main gallery access, viewing all media |
| `select` | Choose media for operations | Selecting reference images, video frames, etc. |

**Sources:** [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:222-223]()

### Data Flow and API Integration

```mermaid
sequenceDiagram
    participant User
    participant GalleryModal
    participant GalleryModalApi
    participant Backend
    participant MySQL
    participant CloudStorage
    
    User->>GalleryModal: "Opens gallery"
    GalleryModal->>UsersApi: "GetSession()"
    UsersApi-->>GalleryModal: "username"
    
    GalleryModal->>GalleryModalApi: "listUserMediaFiles(query)"
    Note over GalleryModalApi: "Query includes:<br/>- filter_media_classes<br/>- username<br/>- page_index, page_size"
    
    GalleryModalApi->>Backend: "GET /api/media_files"
    Backend->>MySQL: "SELECT * FROM media_files WHERE user_id = ?"
    MySQL-->>Backend: "media_files rows"
    Backend->>CloudStorage: "Get CDN URLs"
    CloudStorage-->>Backend: "URLs"
    Backend-->>GalleryModalApi: "Media file list"
    
    GalleryModalApi-->>GalleryModal: "response.data[]"
    GalleryModal->>GalleryModal: "groupItemsByDate()"
    GalleryModal->>GalleryModal: "Render grid"
```

**Sources:** [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:259-325]()

### Media Filtering

The gallery supports multiple filter types that map to backend media classification:

```mermaid
graph LR
    AllFilter["all<br/>(no filter)"]
    ImageFilter["image<br/>FilterMediaClasses.IMAGE"]
    VideoFilter["video<br/>FilterMediaClasses.VIDEO"]
    ThreeDFilter["3d<br/>FilterMediaClasses.DIMENSIONAL"]
    UploadedFilter["uploaded<br/>user_uploads_only: true"]
    
    AllFilter --> Query["API Query<br/>include_user_uploads: true"]
    ImageFilter --> Query
    VideoFilter --> Query
    ThreeDFilter --> Query
    UploadedFilter --> QueryUploads["API Query<br/>user_uploads_only: true"]
```

**Sources:** [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:211-241](), [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:264-278]()

## Lightbox Viewer (React & Native)

ArtCraft features lightbox implementations in both the React frontend and the pure-Rust native client.

### React Lightbox Modal
The `LightboxModal` provides a detailed view of individual media items with metadata display, Embla carousel support for batch images, and context-aware action buttons (edit, make video, remove background, download, share, delete).

**Sources:** [frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx:400-882]()

### Native Lightbox Overlay
In `artcraft-native`, the `Lightbox` struct (`artcraft-native/src/overlays/lightbox.rs`) provides the media large on black view, arrow-key navigation through feed items (`LightboxAction::Navigate`), audio player integration, and a side panel with prompt details and actions.

```mermaid
graph TB
    subgraph "Native Lightbox Flow"
    LightboxOpen["Lightbox::show()"] --> CheckKind{"MediaKind Check"}
    CheckKind -->|"Audio"| AudioPanel["audio_panel()"]
    CheckKind -->|"Video"| VideoPlayer["VideoPlayer::ui()"]
    CheckKind -->|"Image"| ImageLookup["MediaCache::get()"]
    ImageLookup --> PaintTexture["egui::Image paint_at()"]
    end
```

**Sources:** [artcraft-native/src/overlays/lightbox.rs:21-143]()

## Media Caching & Local Storage

Generated assets and thumbnails are cached locally and managed across both environments.

### Rust Native `MediaCache`
The native application uses `MediaCache` (`artcraft-native/src/backend/media_cache.rs`) to load CDN thumbnails, animated video previews, and local previews as GPU textures. 

- **Concurrency Control**: Downloads run on the Tokio runtime using a semaphore limit of `MAX_CONCURRENT_DOWNLOADS = 6`.
- **Background Decoding**: Images are decoded off the UI thread via `tokio::runtime::Handle::spawn_blocking` and uploaded to the GPU in `MediaCache::poll`.
- **Eviction Policies**: Unused textures are evicted once `SOFT_CAPACITY` (160 entries) is exceeded, ensuring long feeds do not hold every image indefinitely (`EVICT_AFTER_FRAMES = 600`, `EVICT_ANIMATED_AFTER_FRAMES = 120`).

```mermaid
sequenceDiagram
    participant UI as egui UI Thread
    participant Cache as MediaCache
    participant Tokio as Tokio Runtime
    participant CDN as Remote CDN / Network
    
    UI->>Cache: get(ctx, url)
    Cache->>Cache: check entries HashMap
    alt Missing Entry
        Cache->>Cache: Insert Entry::Loading
        Cache->>Tokio: spawn_download()
        Tokio->>CDN: HTTP GET url
        CDN-->>Tokio: Image bytes
        Tokio->>Tokio: decode() off-thread
        Tokio-->>Cache: tx.send(Loaded)
    end
    UI->>Cache: poll(ctx)
    Cache->>Cache: rx.try_recv() -> Decoded
    Cache->>UI: ctx.load_texture() -> Entry::Ready
    UI->>Cache: get(ctx, url) -> Lookup::Ready(texture)
```

**Sources:** [artcraft-native/src/backend/media_cache.rs:33-180]()

### Thumbnail System & URL Templates
The frontend thumbnail system optimizes performance by using URL templates with `{WIDTH}` placeholders and appending `?cors=1` to prevent CORS caching issues when loading images into canvas/WebGL contexts.

```typescript
export const THUMBNAIL_SIZES = {
  SMALL: 128,
  MEDIUM: 250,
  LARGE: 512,
  EXTRA_LARGE: 1024,
} as const;
```

**Sources:** [frontend/libs/common/src/lib/utils/thumbnail-utils.ts:1-37]()

## User Interaction Patterns & Data Structures

### Gallery Item Interface
```typescript
export interface GalleryItem {
  id: string;                    // Media token
  label: string;                 // Display name
  thumbnail: string | null;      // Thumbnail URL
  thumbnailUrlTemplate?: string; // Template with {WIDTH}
  fullImage?: string | null;     // Full-size CDN URL
  createdAt: string;            // ISO timestamp
  mediaClass?: string;          // "image" | "video" | "dimensional"
  assetType?: string;           // "character" | "object" (for 3D)
  batchImageToken?: string;     // For batch generations
  mediaTokens?: string[];       // Multiple token support
  imageUrls?: string[];         // Multiple URL support
}
```

**Sources:** [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:203-216]()

Sources: [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:1-770](), [frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx:1-900](), [artcraft-native/src/backend/media_cache.rs:1-190](), [artcraft-native/src/overlays/lightbox.rs:1-155](), [frontend/libs/common/src/lib/utils/thumbnail-utils.ts:1-37]()

---

# Page: Model & Provider Selection

# Model & Provider Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artcraft-native/src/overlays/providers.rs](artcraft-native/src/overlays/providers.rs)
- [artcraft-native/src/prompt_box/model_selector.rs](artcraft-native/src/prompt_box/model_selector.rs)

</details>



## Purpose and Scope

This page documents the model and provider selection systems across the ArtCraft codebase. This encompasses the model-selector UI components (in both the React frontend and Rust native client), `libs/model-list` and `api-enums` metadata definitions, provider setup and billing modals, and how users bring their own provider accounts (BYO accounts such as Midjourney session cookies and Fal API keys).

For information on job enqueueing, see [Task Queue & Generation Pipeline](#2.4). For external API client integrations, see [External Provider API Clients](#5.2).

Sources:
- [artcraft-native/src/prompt_box/model_selector.rs:1-280]()
- [artcraft-native/src/overlays/providers.rs:1-261]()

---

## System Architecture & Model Selector UI

The model selector presents an interactive pill UI showing the creator's logo and the currently selected model's name. Clicking the pill opens a popover menu (`model_selector`) that groups models by family and supports provider flyouts for models available across multiple execution providers [artcraft-native/src/prompt_box/model_selector.rs:1-40]().

```mermaid
graph TB
    subgraph "UI Layer"
        ModelSelector["model_selector()<br/>(model_selector.rs)"]
        Popover["pickers::popover()"]
        FamilyFlyout["Rows::family_flyout()"]
        Row["Rows::row()"]
    end
    
    subgraph "Metadata & State"
        ModelInfo["ModelInfo<br/>(models.rs)"]
        GroupedModels["models::grouped()"]
        ProviderEnum["Provider<br/>(providers.rs)"]
    end
    
    ModelSelector --> Popover
    Popover --> GroupedModels
    GroupedModels --> FamilyFlyout
    FamilyFlyout --> Row
    Row --> ModelInfo
    Row --> ProviderEnum
```

**Key Components & Data Flow:**
- `model_selector()`: Entry point rendering the selector pill and popover [artcraft-native/src/prompt_box/model_selector.rs:28-96]().
- `models::grouped()`: Organizes flat model lists into families for flyout presentation [artcraft-native/src/prompt_box/model_selector.rs:48]().
- `Rows::family_flyout()`: Displays model variants in a floating panel adjacent to family rows [artcraft-native/src/prompt_box/model_selector.rs:108-122]().
- `provider_chip()`: Renders provider badges and handles hover delays (`PROVIDER_DELAY_SECS`) to trigger provider selection flyouts [artcraft-native/src/prompt_box/model_selector.rs:145-154]().

Sources:
- [artcraft-native/src/prompt_box/model_selector.rs:1-280]()

---

## Model Metadata (`libs/model-list` & `api-enums`)

Models are defined with rigorous metadata linking them to creators, capabilities, and allowed generation providers. 

- **Model Families & Variants**: Models are grouped into semantic families. If a model family has a single variant, it renders directly; otherwise, hovering exposes a flyout menu of variants [artcraft-native/src/prompt_box/model_selector.rs:57-76]().
- **Capabilities & Badges**: Video and advanced generation models attach capability badges (`capability_badges`) to communicate rendering parameters and constraints [artcraft-native/src/prompt_box/model_selector.rs:130]().
- **Provider Binding**: Each model defines its supported execution endpoints via `Provider::for_model(&m.id)`, returning one or more providers (e.g., ArtCraft, Fal, Midjourney, Grok, Sora, WorldLabs) [artcraft-native/src/prompt_box/model_selector.rs:137]().

Sources:
- [artcraft-native/src/prompt_box/model_selector.rs:108-151]()

---

## Provider Setup & BYO Accounts (Bring Your Own Accounts)

ArtCraft allows users to configure and bring their own provider accounts. The `setup_dialog` and `accounts_section` functions manage provider credentials, API keys, and authenticated session cookies [artcraft-native/src/overlays/providers.rs:39-126]().

```mermaid
graph LR
    User["User Action"] --> SetupDialog["setup_dialog()<br/>(providers.rs)"]
    SetupDialog --> FalAction["SetupAction::SaveFalKey<br/>(FAL API Key)"]
    SetupDialog --> MJAction["SetupAction::ConnectMidjourney<br/>(MidjourneyLogin)"]
    MJAction --> Webview["WebViewBuilder<br/>(MIDJOURNEY_URL)"]
    Webview --> CookieStore["cookie_store_has_auth_cookies()<br/>(CookieStore)"]
```

### Supported Setup Actions
- **Fal API Keys**: Users paste their Fal API key directly into `setup_dialog` or the accounts view, which is saved locally (`SetupAction::SaveFalKey`) [artcraft-native/src/overlays/providers.rs:34-65]().
- **Midjourney OAuth / Cookie Capture**: Midjourney authentication is handled via a dedicated system webview (`MidjourneyLogin`) initialized with `WebContext` under the local data directory [artcraft-native/src/overlays/providers.rs:143-160](). The webview monitors login origins (`MIDJOURNEY_ORIGINS`) and extracts session cookies once authentication completes successfully (`cookie_store_has_auth_cookies`) [artcraft-native/src/overlays/providers.rs:10-24]().

Sources:
- [artcraft-native/src/overlays/providers.rs:1-164]()

---

## Complete Data Flow

The sequence below illustrates how model and provider selection interacts with user inputs and state management:

```mermaid
sequenceDiagram
    participant User
    participant ModelSelector as model_selector()
    participant Flyout as family_flyout() / row()
    participant ProviderChip as provider_chip()
    participant Backend as Provider / Model Store
    
    User->>ModelSelector: Click Model Pill
    ModelSelector->>Flyout: Open Popover & Group Models
    Flyout-->>User: Display Model Families & Variants
    
    User->>Flyout: Hover Model with Multiple Providers
    Flyout->>ProviderChip: Trigger provider delay timer
    ProviderChip-->>User: Show Provider Flyout
    
    User->>ProviderChip: Select Provider & Model
    ProviderChip->>Backend: Update Selected Model & Provider State
    Backend-->>ModelSelector: Refresh UI Pill & Active Metadata
```

Sources:
- [artcraft-native/src/prompt_box/model_selector.rs:28-96]()
- [artcraft-native/src/overlays/providers.rs:39-126]()

---

# Page: Video Editor & VFX

# Video Editor & VFX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artcraft-native/src/backend/video.rs](artcraft-native/src/backend/video.rs)
- [artcraft-native/src/ui/waveform.rs](artcraft-native/src/ui/waveform.rs)

</details>



## Purpose and Scope
This section details the post-generation editing capabilities of ArtCraft, covering video timeline and clip management, audio soundboard playback, waveform visualization, and the video/visual effects (VFX) processing pipeline. The architecture relies on native helper tools (such as FFmpeg and `ffprobe`) integrated directly into the client runtimes to handle streaming video playback, real-time frame buffering, and multi-channel audio mixing [artcraft-native/src/backend/video.rs:1-12]().

---

## 1. Video Player and Timeline Architecture
Video playback and post-generation timeline inspection are driven by the `VideoPlayer` struct [artcraft-native/src/backend/video.rs:41-52](). When a generated video clip is selected for preview or timeline arrangement, the system verifies external dependencies through `ffmpeg_available()` [artcraft-native/src/backend/video.rs:28-31]() and spawns background processes to probe media specifications and stream decoded RGBA frames and PCM audio.

### Video Probing and Streaming Pipeline
The component spawns a background thread running `ffprobe` to extract metadata (`VideoInfo`), including width, height, framerate, and duration [artcraft-native/src/backend/video.rs:33-44, 76-83](). Once initialized, an `ffmpeg` child process streams raw RGBA frames into a synchronization channel, feeding a bounded frame queue (`FRAME_QUEUE = 4`) to prevent memory exhaustion while maintaining back-pressure [artcraft-native/src/backend/video.rs:23-24, 55-63]().

```mermaid
graph TD
    sub: "NaturalLanguageSpace"
    VideoSelection["User Selects Video Clip"] --> CheckFFmpeg["Check FFmpeg Availability"]
    
    sub: "CodeEntitySpace"
    CheckFFmpeg -->|Calls| FFmpegCheck["artcraft-native/src/backend/video.rs:ffmpeg_available"]
    FFmpegCheck -->|Spawns| ProbeThread["artcraft-native/src/backend/video.rs:VideoPlayer::new"]
    ProbeThread -->|Executes| FFprobe["ffprobe / ffmpeg Subprocesses"]
    FFprobe -->|Produces| VidInfo["VideoInfo Struct"]
    VidInfo -->|Streams Frames| StreamStruct["artcraft-native/src/backend/video.rs:Stream"]
    StreamStruct -->|Renders Texture| UI["VideoPlayer::ui"]

    style VideoSelection fill:#fff,stroke:#333,stroke-width:2px
    style FFmpegCheck fill:#fff,stroke:#333,stroke-width:2px
    style StreamStruct fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [artcraft-native/src/backend/video.rs:28-83]*

### Playback Control and Scrubbing
The `VideoPlayer::ui` method manages rendering within egui regions, falling back to static posters during initial buffering and displaying animated spinners [artcraft-native/src/backend/video.rs:91-112](). Scrubbing controls interact with the media timeline via `controls()`, allowing users to seek specific timestamps, toggle audio muting, and dynamically adjust sink volumes [artcraft-native/src/backend/video.rs:124-157]().

Sources: `[artcraft-native/src/backend/video.rs:1-157]()`

---

## 2. Audio Soundboard & Waveform Player
The soundboard and audio playback interface (`WaveformAudioPlayer`) provides interactive audio previewing, waveform visualization, and real-time volume management for generated sound effects, music tracks, and voiceovers [artcraft-native/src/ui/waveform.rs:1-11]().

### Waveform Rendering and State Management
Audio files are processed asynchronously to generate peak arrays that are subsequently resampled to fit the available UI width [artcraft-native/src/ui/waveform.rs:72-76](). Playback state is tracked via `AudioPlayer` structures, driving UI repaints at regular intervals (`FRAME = 33ms`) when active [artcraft-native/src/ui/waveform.rs:29-41]().

```mermaid
graph TD
    sub: "NaturalLanguageSpace"
    UserAudioClick["User Clicks Play on Audio Track"] --> FetchWaveform["Fetch / Decode Waveform Peaks"]
    
    sub: "CodeEntitySpace"
    FetchWaveform -->|Queries| WaveformLookupCall["artcraft-native/src/ui/waveform.rs:AudioPlayer::waveform"]
    WaveformLookupCall -->|Returns Enum| WaveLookupEnum["artcraft-native/src/backend/audio.rs:WaveformLookup"]
    WaveLookupEnum -->|Ready State| PaintBars["artcraft-native/src/ui/waveform.rs:paint_bars"]
    WaveLookupEnum -->|Loading State| PaintPlaceholder["artcraft-native/src/ui/waveform.rs:placeholder_bars"]
    WaveLookupEnum -->|Failed State| PaintLine["artcraft-native/src/ui/waveform.rs:paint_line"]
    UserAudioClick -->|Toggles Playback| ToggleTrack["artcraft-native/src/ui/waveform.rs:AudioPlayer::toggle_track"]

    style UserAudioClick fill:#fff,stroke:#333,stroke-width:2px
    style WaveformLookupCall fill:#fff,stroke:#333,stroke-width:2px
    style WaveLookupEnum fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [artcraft-native/src/ui/waveform.rs:24-81]*

### Volume Control and Popover Sliders
Volume adjustment is handled via an interactive flyout popover integrated directly into the track row. The slider maps linear scalar levels (`0.0` to `1.0`) to percentage values (`0` to `100`), updating the underlying audio sink volume instantly [artcraft-native/src/ui/waveform.rs:92-115]().

Sources: `[artcraft-native/src/ui/waveform.rs:1-140]()`

---

## 3. VFX Library and Post-Processing Pipeline
Post-generation visual effects and composition transformations are coordinated through shared frontend libraries and native backend handlers. 

### Key Component Integration Table

| Component Role | Target Module / File | Primary Functions & Structs | Description |
| --- | --- | --- | --- |
| **Video Playback & Sync** | `artcraft-native/src/backend/video.rs` | `VideoPlayer`, `Stream`, `ffmpeg_available()` | Handles subprocess execution of FFmpeg/ffprobe, frame queue buffering, and timeline UI rendering. |
| **Audio Waveform Analysis** | `artcraft-native/src/ui/waveform.rs` | `player()`, `paint_bars()`, `volume()` | Manages track playback state, waveform resampling, click-to-seek logic, and volume control popovers. |
| **Audio Backend Decoders** | `artcraft-native/src/backend/audio.rs` | `AudioPlayer`, `WaveformLookup` | Manages decoding workers, Rodio output streams, and cached peak extraction for waveform rendering. |

Sources: `[artcraft-native/src/backend/video.rs:1-83](), [artcraft-native/src/ui/waveform.rs:1-115]()`

---

# Page: Frontend Libraries & State

# Frontend Libraries & State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/code-style.md](.claude/rules/code-style.md)
- [_docs/artcraft_omni_api.md](_docs/artcraft_omni_api.md)

</details>



## Purpose & Scope

This page details the shared library ecosystem, state management patterns, and integration bridges within the ArtCraft React and TypeScript frontend. Housed within the Nx monorepo structure under `frontend/` (configured via `.claude/rules/code-style.md`), the application splits functionality into decoupled packages (`libs/`) and consumer shells (`apps/`). 

The primary components covered include typed API clients, schema-aligned enums, Zustand state stores, Tauri IPC bridges (`tauri-api`, `tauri-events`, `tauri-utils`), specialized rendering libraries (`omni-gen`, `markdown-content`, `icons`), analytics, and frontend testing/performance tooling.

Sources: [.claude/rules/code-style.md:87-92]()

---

## API Clients & Enums (`api` and `api-enums`)

The frontend relies on strongly-typed API clients and shared enumeration packages to synchronize contracts with the backend services (such as the ArtCraft backend and the Omni API documented in `_docs/artcraft_omni_api.md`).

- **`api` Client**: Encapsulates `fetch`-based or Axios-based transport layers, handling authentication headers (like Bearer tokens for `artcraft_api_` keys), request serialization, and error normalization.
- **`api-enums`**: Houses shared constants and string literal types matching backend schema definitions (e.g., aspect ratios like `wide_sixteen_by_nine`, models like `seedance_2p0`, and resolution profiles like `seven_twenty_p`).

```mermaid
graph TD
  sub5["FrontendApp"] --> sub6["ApiLibrary"]
  sub6 --> sub7["BackendRouter"]
  sub6 --> sub8["ApiEnums"]

  sub5[""apps/artcraft""]
  sub6[""libs/api""]
  sub7[""artcraft_router""]
  sub8[""libs/api-enums""]
```
*Figure 1: API Client to Backend Data Bridge.*

Sources: [.claude/rules/code-style.md:87-92](), [_docs/artcraft_omni_api.md:73-122]()

---

## State Management Stores (Zustand)

Global and feature-scoped state is managed using **Zustand** stores across the frontend libraries. Zustand provides lightweight, hook-based state containers without the boilerplate of traditional Redux implementations.

- **Store Organization**: Stores are segregated by domain (e.g., prompt generation parameters, media library cache, active model selections, and UI modal states).
- **Persistence & Hydration**: Critical user preferences and workspace states sync with local storage or Tauri backend storage through dedicated middleware bindings.

```mermaid
graph TD
  sub9["UserInteraction"] --> sub10["ZustandStore"]
  sub10 --> sub11["TauriApiBridge"]
  sub10 --> sub12["ReactComponentTree"]

  sub9[""UserAction""]
  sub10[""libs/state-stores""]
  sub11[""libs/tauri-api""]
  sub12[""apps/artcraft""]
```
*Figure 2: State Store Data Flow.*

Sources: [.claude/rules/code-style.md:87-92]()

---

## Tauri Communication Bridges (`tauri-api`, `tauri-events`, `tauri-utils`)

Because ArtCraft operates primarily as a desktop application built on Tauri 2, the web frontend communicates with native Rust code via specialized serialization bridges located in the frontend libs.

- **`tauri-api`**: Wraps `window.__TAURI__.invoke` calls into strongly-typed TypeScript functions corresponding to desktop commands like `enqueue`, `generate`, and `app_preferences`.
- **`tauri-events`**: Manages event listeners (`window.__TAURI__.event.listen`) for async background tasks, progress updates, and push notifications emitted by the Rust core.
- **`tauri-utils`**: Common helper routines for environment detection (running inside Tauri vs. browser web preview) and path sanitization.

Sources: [.claude/rules/code-style.md:87-92]()

---

## Specialized Libraries (`omni-gen`, `markdown-content`, `icons`, `analytics`)

Several utility libraries handle specialized rendering and telemetry duties across the workspace:

- **`omni-gen`**: Exposes form builders, parameter validators, and payload constructors mirroring the Omni API specifications (`POST /v1/omni_api/generate/video`), allowing seamless prompt construction for video, image, and audio pipelines.
- **`markdown-content`**: Renders rich text, release notes, and documentation markdown inside modal dialogs and help drawers.
- **`icons`**: Centralized icon repository wrapping SVG assets used across toolbars, timeline controls, and model selectors.
- **`analytics`**: Event-tracking interface collecting diagnostic telemetry and user interaction metrics.

Sources: [.claude/rules/code-style.md:87-92](), [_docs/artcraft_omni_api.md:73-122]()

---

## Testing & Performance Tooling

Frontend validation and performance monitoring are integrated directly into the Nx monorepo build pipeline.

- **Testing Frameworks**: Component and unit testing utilize Vitest and Jest configurations tailored for React Testing Library.
- **Performance Tooling**: Vite bundle analyzers and profilers track asset payload sizes for Three.js and heavy UI components, ensuring smooth 60fps rendering in the 3D scene editor and timeline views.

Sources: [.claude/rules/code-style.md:87-92]()

---

# Page: ArtCraft Native (egui App)

# ArtCraft Native (egui App)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artcraft-native/README.md](artcraft-native/README.md)
- [artcraft-native/src/app.rs](artcraft-native/src/app.rs)
- [artcraft-native/src/main.rs](artcraft-native/src/main.rs)

</details>



## Purpose and Scope

`artcraft-native` is a pure-Rust desktop client for ArtCraft built using the [`egui`](https://github.com/emilk/egui) immediate-mode UI framework [`artcraft-native/README.md:1-3`](). Unlike the primary desktop application in `crates/desktop/artcraft`, `artcraft-native` contains no Tauri runtime, no Node.js processes, and no JavaScript webviews, relying instead on direct HTTP calls through the shared `artcraft_client` API crates [`artcraft-native/README.md:3-6`](). The only embedded webview is reserved exclusively for the Midjourney sign-in workflow to capture login cookies [`artcraft-native/README.md:3-6`](). 

The visual design implements a brutalist webapp aesthetic featuring near-black surfaces, white/15 hairlines, and 3px corner radiuses on controls, matching the frontend web client [`artcraft-native/README.md:7-9`](). Typography uses Archivo for display headers, Inter for body copy, and Geist Mono for labels, with brand blue accenting primary actions [`artcraft-native/README.md:7-9`]().

```mermaid
graph TD
  subgraph "ArtCraft Native App"
    A[main.rs] --> B[app::ArtcraftApp]
    B --> C[backend::Backend]
    B --> D[shell::Shell]
    B --> E[pages::CreateImagePage]
    B --> F[pages::CreateVideoPage]
    B --> G[pages::CreateAudioPage]
  end
  subgraph "Shared Crates"
    C --> H[artcraft_client]
    C --> I[artcraft_router]
  end
  style A fill:none
  style B fill:none
  style C fill:none
  style D fill:none
  style E fill:none
  style F fill:none
  style G fill:none
  style H fill:none
  style I fill:none
```
Sources: `artcraft-native/src/main.rs:1-28`[], `artcraft-native/src/app.rs:73-118`[]

---

## 4.1. Native Backend Runtime & Wire Layer

The `backend` module manages asynchronous operations using a dedicated Tokio runtime, routing server responses back to the UI thread via event channels [`artcraft-native/README.md:30-34`](). It handles session persistence, token synchronization with the Tauri app's cookie jar (`<cache dir>/ai.artcraft.app/.cookies`), and local configuration management [`artcraft-native/README.md:22-27`]().

To prevent breaking changes when server enum definitions evolve, the wire layer (`backend::wire`) utilizes lenient decoding rules for batch prompts, audio model lists, and session jobs [`artcraft-native/README.md:32-54`](). Media assets are handled by an asynchronous `MediaCache` that downloads and decodes thumbnails and previews off-thread, while `backend::audio` manages single-clip playback, waveform rendering, and seek operations [`artcraft-native/README.md:35-36`](). Provider integrations for Midjourney and fal manage asynchronous jobs through a local worker module that resumes unfinished tasks across restarts [`artcraft-native/README.md:37-61`]().

For deep technical details on Tokio task scheduling, lenient wire deserialization structs, and media caching mechanics, see [Native Backend Runtime & Wire Layer](#4.1).

Sources: `artcraft-native/README.md:22-61`[], `artcraft-native/src/backend/mod.rs:1-15`[]

---

## 4.2. Native Pages, Prompt Box & Overlays

The UI layout is divided into primary creation interfaces (`CreateImagePage`, `CreateVideoPage`, and `CreateAudioPage`), auxiliary pages like Home and Library, and a customized window shell with a sidebar and custom title bar [`artcraft-native/README.md:40-43`](). 

```mermaid
graph TD
  subgraph "Page Dispatch"
  P[ArtcraftApp] -->|Page::CreateImage| CI[CreateImagePage]
  P -->|Page::CreateVideo| CV[CreateVideoPage]
  P -->|Page::CreateAudio| CA[CreateAudioPage]
  end
  subgraph "Prompt Framework"
  CI --> PB[PromptBox]
  CV --> PB
  CA --> PB
  PB --> REF[ReferencesDeck]
  PB --> SEL[ModelSelector]
  end
  style P fill:none
  style CI fill:none
  style CV fill:none
  style CA fill:none
  style PB fill:none
  style REF fill:none
  style SEL fill:none
```
Sources: `artcraft-native/src/app.rs:73-118`[], `artcraft-native/src/shell.rs:1-30`[]

The shared prompt box serves as the central control surface for generation requests, supporting auto-growing text inputs, focus mode, history counters, and markdown-style mentions like `@Character`, `@Image1`, or `@Video1` with inline autocomplete [`artcraft-native/README.md:63-88`](). Reference management allows dragging, dropping, pasting, and picking assets from the library or reference deck [artcraft-native/README.md:72-74](). Overlays handle complex interactions including account settings, character creation modals, library pickers, and lightbox media inspection [artcraft-native/README.md:42]().

For comprehensive documentation on prompt box state management, grid layouts, and overlay dialogs, see [Native Pages, Prompt Box & Overlays](#4.2).

Sources: `artcraft-native/README.md:63-97`[], `artcraft-native/src/app.rs:86-114`[]

---

## 4.3. Native UI Toolkit & Theme

`artcraft-native` implements a custom styling system atop `egui` to enforce the application's brutalist design tokens [artcraft-native/README.md:7-9, 44](). The theme configuration defines precise spacing rules, color palettes, and typography hierarchies loaded from application assets [artcraft-native/README.md:7-9](). 

The UI toolkit provides reusable widgets including custom window chrome with drag-and-resize regions, Lucide-styled vector icon renderers, toast notification managers, and specialized audio waveform visualizers [artcraft-native/README.md:43-44](). Visual regression and widget tests validate layout compliance across platforms [artcraft-native/README.md:44]().

For complete specifications on theme token definitions, custom widget implementations, and testing frameworks, see [Native UI Toolkit & Theme](#4.3).

Sources: `artcraft-native/README.md:7-9`[], `artcraft-native/src/theme.rs:1-20`[]

---

# Page: Native Backend Runtime & Wire Layer

# Native Backend Runtime & Wire Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artcraft-native/src/backend/audio.rs](artcraft-native/src/backend/audio.rs)
- [artcraft-native/src/backend/mod.rs](artcraft-native/src/backend/mod.rs)
- [artcraft-native/src/backend/providers/worker.rs](artcraft-native/src/backend/providers/worker.rs)
- [artcraft-native/src/backend/session.rs](artcraft-native/src/backend/session.rs)
- [artcraft-native/src/backend/wire.rs](artcraft-native/src/backend/wire.rs)

</details>



## Purpose and Scope
The `artcraft-native/src/backend` module serves as the core networking, state, and execution engine for `artcraft-native`. Running entirely on a dedicated Tokio runtime [artcraft-native/src/backend/mod.rs:1-2], it bypasses Tauri and JavaScript bridges to communicate directly with the ArtCraft API, handle local session credentials, synchronize asynchronous generation jobs via background workers, and manage local media caches alongside audio/video playback utilities.

---

## 1. Tokio Runtime & Event-Driven Architecture
The backend architecture centers around the `Backend` struct [artcraft-native/src/backend/mod.rs:189-197], which initializes a dedicated Tokio runtime, maintains a reqwest HTTP client, and communicates with the egui frontend via a standard multi-producer single-consumer channel (`std::sync::mpsc`). Asynchronous tasks execute off the UI thread and transmit results back using the `Event` enum [artcraft-native/src/backend/mod.rs:93-167]. The frontend drains this channel once per frame to update local state without blocking rendering.

```mermaid
graph TD
    UI["egui Frontend Frame"] -->|Drains Event Channel| RX["std::sync::mpsc::Receiver<Event>"]
    subgraph CodeEntitySpace["Backend Runtime Module"]
        RT["tokio::runtime::Runtime"] -->|Spawns Async Tasks| BE["Backend Struct"]
        BE -->|Sends Events| TX["std::sync::mpsc::Sender<Event>"]
        TX --> RX
    end
    BE -->|HTTP Requests| API["ArtCraft API / Providers"]

    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
```
*Sources: `artcraft-native/src/backend/mod.rs:1-197`*

---

## 2. Session Management & Credentials
Session persistence is handled in `artcraft-native/src/backend/session.rs`. The native backend stores credentials locally under the user's home directory within `~/Artcraft/credentials/native_session.json` [artcraft-native/src/backend/session.rs:17]. 

On initial startup, if no native session file exists, the system automatically imports the existing session cookies from the Tauri desktop app's cookie jar (`ai.artcraft.app/.cookies`) [artcraft-native/src/backend/session.rs:14-16, 64-67].

```mermaid
graph TD
    Start["Credentials::load"] --> CheckFile{Session File Exists?}
    CheckFile -->|Yes| ParseJSON["serde_json::from_str::<Credentials>"]
    CheckFile -->|No| ImportTauri["import_tauri_cookies"]
    ImportTauri --> SaveNative["session::save"]
    ParseJSON --> Valid{Valid Session?}
    Valid -->|Yes| ReturnCreds["Return Credentials"]
    Valid -->|No| ImportTauri

    style Start fill:none,stroke:#000,stroke-width:2px
```
*Sources: `artcraft-native/src/backend/session.rs:1-118`*

Key elements include:
* `Credentials`: Encapsulates session tokens and visitor IDs, convertible to `StorytellerCredentialSet` [artcraft-native/src/backend/session.rs:20-30].
* `api_host`: Resolves API routing targets (Localhost with dynamic port or production `ApiHost::Storyteller`) based on `~/Artcraft/settings/env_configs.json` [artcraft-native/src/backend/session.rs:40-52].

---

## 3. Lenient Wire Layer
The wire layer (`artcraft-native/src/backend/wire.rs`) defines lenient data transfer objects (DTOs) for deserializing API responses [artcraft-native/src/backend/wire.rs:1-5]. Unlike typed client SDKs that use strict or closed enums, wire structures utilize `#[serde(default)]` and string-backed enums to maintain forward compatibility against unexpected schema additions by the backend service.

```mermaid
graph TD
    RawJSON["JSON API Response"] --> WireStruct["wire::MediaFile / wire::Job"]
    WireStruct -->|Lenient Deserialization| DefaultFallbacks["#[serde(default)] String/Option Enums"]
    DefaultFallbacks --> UIHandler["egui UI State Rendering"]

    style RawJSON fill:none,stroke:#000,stroke-width:2px
```
*Sources: `artcraft-native/src/backend/wire.rs:1-12`*

Key structures implemented in `wire.rs`:
* `MediaFile` & `MediaLinks`: Represent gallery files, CDN URLs, and thumbnail templates with dynamic width injection (`MediaLinks::thumbnail`) [artcraft-native/src/backend/wire.rs:24-43].
* `Job` & `JobStatus`: Track remote generation lifecycles, progress percentages, and phase transitions (`JobStatus::phase`) [artcraft-native/src/backend/wire.rs:150-203].
* `AudioModels`: Unbound or leniently parsed audio generation model metadata and feature capability flags [artcraft-native/src/backend/wire.rs:101-132].

---

## 4. Provider Accounts, Jobs, Submit, & Background Workers
The `artcraft-native/src/backend/providers/worker.rs` module manages background synchronization for third-party generation providers like Fal and Midjourney [artcraft-native/src/backend/providers/worker.rs:1-5].

```mermaid
graph TD
    WorkerRun["Worker::run loop"] --> Tick["Worker::tick"]
    Tick --> Partition["Partition Jobs: Midjourney vs Fal"]
    Partition -->|Fal Jobs| PollFal["Worker::poll_fal"]
    Partition -->|Midjourney Jobs| PollMJ["Worker::poll_midjourney"]
    PollFal --> CheckStatus["fal_client::poll_job_status"]
    CheckStatus -->|Completed| FetchResult["fal_client::poll_job_response"]
    FetchResult --> UploadMedia["Upload to ArtCraft Library"]

    style WorkerRun fill:none,stroke:#000,stroke-width:2px
```
*Sources: `artcraft-native/src/backend/providers/worker.rs:94-149`*

Core components:
* `Worker`: Holds references to API hosts, credentials, provider accounts, job stores, and the event sender channel [artcraft-native/src/backend/providers/worker.rs:51-59].
* `Worker::tick`: Periodically evaluates pending tasks, polls Fal queues using `poll_job_status` / `poll_job_response`, and monitors Midjourney queues via websocket listeners and periodic feed checks [artcraft-native/src/backend/providers/worker.rs:102-122].

---

## 5. Media Cache & Audio/Video Helpers
Audio playback and waveform rendering are managed by `artcraft-native/src/backend/audio.rs` through the `AudioPlayer` struct, which integrates with the `rodio` audio library [artcraft-native/src/backend/audio.rs:1-39].

```mermaid
graph TD
    Init["AudioPlayer::new"] --> Toggle["AudioPlayer::toggle / toggle_track"]
    Toggle --> RodioSink["rodio::Sink / OutputStream"]
    RodioSink --> Playback["Audio Output Device"]
    AudioPlayer --> WaveformReq["AudioPlayer::waveform"]
    WaveformReq --> Download["Download Audio Bytes"]
    Download --> Decode["tokio::task::spawn_blocking decode_waveform"]
    Decode --> Peaks["Cache Waveform Peaks Vector"]

    style Init fill:none,stroke:#000,stroke-width:2px
```
*Sources: `artcraft-native/src/backend/audio.rs:25-183`*

Key features include:
* `AudioPlayer`: Controls single-clip playback, volume control, track seeking, and asynchronous waveform generation [artcraft-native/src/backend/audio.rs:25-39].
* Waveform Decoder: Offloads heavy audio file decoding and peak reduction (into `PEAK_COUNT` intervals) to blocking tasks to protect the main UI rendering rate [artcraft-native/src/backend/audio.rs:18-23, 167-181].

---

# Page: Native Pages, Prompt Box & Overlays

# Native Pages, Prompt Box & Overlays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artcraft-native/src/feed/grid.rs](artcraft-native/src/feed/grid.rs)
- [artcraft-native/src/overlays/mod.rs](artcraft-native/src/overlays/mod.rs)
- [artcraft-native/src/pages/create_audio.rs](artcraft-native/src/pages/create_audio.rs)
- [artcraft-native/src/pages/create_image.rs](artcraft-native/src/pages/create_image.rs)
- [artcraft-native/src/pages/create_video.rs](artcraft-native/src/pages/create_video.rs)
- [artcraft-native/src/prompt_box/mod.rs](artcraft-native/src/prompt_box/mod.rs)

</details>



This page documents the native desktop UI components of ArtCraft Native (`artcraft-native/`), focusing on the implementation of creation pages (`create_image`, `create_video`, `create_audio`), the shared prompt box architecture, the masonry feed grid, and application overlays.

---

## 1. Native Generation Pages

ArtCraft Native implements three modality-specific creation pages within `artcraft-native/src/pages/`. Each page coordinates a settings configuration struct, a prompt box layout with toolbars, reference management, and a modality-specific generation feed.

### Create Image Page (`create_image.rs`)
The image creation page is driven by `CreateImagePage` and `ImageSettings`. It configures text-to-image and image-to-image pipelines with model selection, aspect ratio, resolution, quality, and count parameters.

* **Settings Struct**: `ImageSettings` manages `prompt`, `model`, `aspect_ratio`, `resolution`, `quality`, `count`, and per-model `providers` mapping `[artcraft-native/src/pages/create_image.rs:27-38]()`.
* **Provider Resolution**: The active provider is resolved via `Provider::resolve` [artcraft-native/src/pages/create_image.rs:81-83](), and model capabilities are adapted through `provider.adapt(m)` [artcraft-native/src/pages/create_image.rs:63]().
* **Cost Estimation**: Estimates update reactively through `self.cost.update_with()` or backend provider estimations [artcraft-native/src/pages/create_image.rs:71]().

Sources: `[artcraft-native/src/pages/create_image.rs:1-323]()`

### Create Video Page (`create_video.rs`)
Managed by `CreateVideoPage` and `VideoSettings`, this page handles keyframe and reference-based video generation.

* **Input Modes**: `InputMode` switches between `Keyframe` (first/last frame slots) and `Reference` (multi-media omni-references) [artcraft-native/src/pages/create_video.rs:33-38]().
* **Settings**: `VideoSettings` holds `prompt`, `model`, `aspect_ratio`, `resolution`, `bitrate`, `output_format`, `duration`, `generate_audio`, `input_mode`, and `count` [artcraft-native/src/pages/create_video.rs:43-54]().
* **Mentions & Characters**: Integrates character tokens from `env.characters` into the editor autocomplete via `editor::character_mentions()` [artcraft-native/src/pages/create_video.rs:112-114]().

Sources: `[artcraft-native/src/pages/create_video.rs:1-640]()`

### Create Audio Page (`create_audio.rs`)
Implemented via `CreateAudioPage` and `AudioSettings`, this page generates songs, sound effects, and audio samples.

* **Settings**: `AudioSettings` includes `prompt`, `style_prompt`, `model`, `instrumental`, `keep_lyrics`, `loopable`, `bpm`, `musical_key`, `sample_rate_hz`, `speed`, `volume`, and `pitch` [artcraft-native/src/pages/create_audio.rs:46-62]().
* **Audio References**: Enforces duration caps (`MAX_REF_SECS`) and allows inline audio preview playback via `AudioPlayer` [artcraft-native/src/pages/create_audio.rs:31-32, 116]().

Sources: `[artcraft-native/src/pages/create_audio.rs:1-883]()`

### Diagram: Natural Language Space to Code Entity Space (Creation Pages)
```mermaid
graph TD
    UserQuery["User Natural Language Prompt & Settings"] --> ImagePage["CreateImagePage (create_image.rs)"]
    UserQuery --> VideoPage["CreateVideoPage (create_video.rs)"]
    UserQuery --> AudioPage["CreateAudioPage (create_audio.rs)"]
    
    ImagePage --> ImageSettings["ImageSettings Struct"]
    VideoPage --> VideoSettings["VideoSettings Struct"]
    AudioPage --> AudioSettings["AudioSettings Struct"]

    ImageSettings --> PromptBox["PromptBox UI (prompt_box/mod.rs)"]
    VideoSettings --> PromptBox
    AudioSettings --> PromptBox

    PromptBox --> Enqueue["Backend Enqueue Pipeline (backend/)"]
    Enqueue --> Feed["FeedStore & GridView (feed/grid.rs)"]
```
Sources: `[artcraft-native/src/pages/create_image.rs:1-50](), [artcraft-native/src/pages/create_video.rs:30-74](), [artcraft-native/src/pages/create_audio.rs:43-80](), [artcraft-native/src/prompt_box/mod.rs:1-100]()`

---

## 2. The Prompt Box & Modular Subcomponents

The prompt box is a shared compound component located in `artcraft-native/src/prompt_box/`. It aggregates the text editor, media reference decks, toolbars, model selectors, and generation controls.

### Architectural Layout
The prompt box container is rendered by `prompt_box::show()` [artcraft-native/src/prompt_box/mod.rs:102](), structured via `Slot` variants (`AbovePrompt`, `BelowPrompt`, `ToolbarLeft`, `ToolbarRight`) [artcraft-native/src/prompt_box/mod.rs:66-76]().

| Submodule | File Path | Role |
| :--- | :--- | :--- |
| **Deck** | `artcraft-native/src/prompt_box/deck.rs` | Fanned reference deck and keyframe thumbnail slots. |
| **Editor** | `artcraft-native/src/prompt_box/editor.rs` | Text input, cursor tracking, autocomplete mentions, and sizing. |
| **Model Selector** | `artcraft-native/src/prompt_box/model_selector.rs` | Dropdown picker for models and provider bindings. |
| **Pickers** | `artcraft-native/src/prompt_box/pickers.rs` | Parameter pickers (aspect ratio, resolution, quality, count). |
| **References** | `artcraft-native/src/prompt_box/refs.rs` | Data structures for image, video, and audio references (`References`). |

* **State Persistence**: `PromptBoxState` retains `editor` state, fullscreen expansion mode (`fullscreen`), and confirmation dialog toggles [artcraft-native/src/prompt_box/mod.rs:91-97]().
* **Actions**: Emits `PromptBoxAction` variants including `Generate`, `Deck`, `ClearAll`, `DroppedFiles`, `PastedImage`, and `MentionPicked` [artcraft-native/src/prompt_box/mod.rs:80-88]().

Sources: `[artcraft-native/src/prompt_box/mod.rs:1-154]()`

---

## 3. Generation Feed Grid & Store

The generation feed displays running jobs, failures, and completed media items in chronological order.

### Feed Views & Layouts
Implemented in `artcraft-native/src/feed/grid.rs`, the feed supports two distinct layout modes via `ViewMode`:
1. **Grid Mode (`ViewMode::Grid`)**: Implements a masonry column layout (`masonry()`) similar to `react-masonry-css`, placing incoming entries into the shortest column [artcraft-native/src/feed/grid.rs:26-30, 151-168]().
2. **List Mode (`ViewMode::List`)**: Arranges items in a single-column, centered list format (`list_layout()`) [artcraft-native/src/feed/grid.rs:171-176]().

* **Actions**: `FeedAction` handles user interactions such as `Open`, `Recreate`, `MakeVideo`, `Share`, `Download`, `CopyPrompt`, `DismissFailed`, `ToggleSelect`, and `LoadMore` [artcraft-native/src/feed/grid.rs:33-44]().
* **Audio Integration**: Audio items play inline accompanied by live waveform rendering from `AudioPlayer` and `waveform` utilities [artcraft-native/src/feed/grid.rs:1-3, 9-14]().

Sources: `[artcraft-native/src/feed/grid.rs:1-137]()`

### Diagram: Feed Grid Data Flow
```mermaid
graph TD
    FeedStore["FeedStore Data Layer"] --> FeedViewStruct["FeedView Struct (feed/grid.rs)"]
    FeedViewStruct --> ModeSelect{ViewMode Selection}
    
    ModeSelect -->|Grid| MasonryLayout["masonry() Column Algorithm"]
    ModeSelect -->|List| ListLayout["list_layout() Row Algorithm"]

    MasonryLayout --> RenderEntries["Viewport Culling & Entry Rendering"]
    ListLayout --> RenderEntries

    RenderEntries --> UserActions["User Interaction Emits FeedAction"]
    UserActions --> PageHandler["Page Event Dispatcher"]
```
Sources: `[artcraft-native/src/feed/grid.rs:52-137]()`

---

## 4. Application Overlays

Application overlays are modal windows and floating interfaces located in `artcraft-native/src/overlays/`. They provide auxiliary user flows outside the main creation canvas.

### Overlay Modules
* **Account (`account.rs`)**: Manages user authentication state, profile credentials, and session details.
* **Characters (`characters.rs`)**: Manages custom AI character definitions, avatars, and prompt token assignments.
* **Library Picker (`library_picker.rs`)**: Allows users to select existing assets from their media library to use as references.
* **Lightbox (`lightbox.rs`)**: Fullscreen media viewer for inspecting images, playing videos, and reviewing generation metadata.
* **Providers (`providers.rs`)**: Configuration interface for Bring-Your-Own (BYO) provider API keys, connection verification, and billing configurations.

Sources: `[artcraft-native/src/overlays/mod.rs:1-5]()`

---

# Page: Native UI Toolkit & Theme

# Native UI Toolkit & Theme

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artcraft-native/assets/fonts/Inter-Variable.ttf](artcraft-native/assets/fonts/Inter-Variable.ttf)
- [artcraft-native/src/prompt_box/ui_tests.rs](artcraft-native/src/prompt_box/ui_tests.rs)
- [artcraft-native/src/theme.rs](artcraft-native/src/theme.rs)
- [artcraft-native/src/ui/icons.rs](artcraft-native/src/ui/icons.rs)
- [artcraft-native/src/ui/widgets.rs](artcraft-native/src/ui/widgets.rs)
- [artcraft-native/src/ui/window.rs](artcraft-native/src/ui/window.rs)

</details>



This document details the native user interface toolkit, styling system, asset pipeline, window chrome management, and headless testing infrastructure implemented in the pure-Rust `artcraft-native` client (`artcraft-native/src/theme.rs`, `artcraft-native/src/ui/`). It establishes a brutalist design system mapped directly to egui primitives, achieving a feature parity with the web frontend without relying on Tauri or webviews.

---

## 1. Theme Tokens & Brutalist Styling

The visual language of `artcraft-native` mirrors the ArtCraft webapp's brutalist system: near-black surfaces, 1px white/15 hairlines (`LINE`), sharp 3px corner radii (`RADIUS`) on interactive elements, and strict typographic hierarchy.

Theme constants and visual styles are defined in `artcraft-native/src/theme.rs`. Key color tokens include:
- **Surfaces**: `BG` (`0x121316`), `PANEL` (`0x101014`), `CONTROLS` (`0x1e1f22`), `CHROME` (`0x0a0a0c`), and `SUNKEN` (`0x060607`) `[artcraft-native/src/theme.rs:21-30]()`.
- **Text & Ink**: `INK` (`0xf2f1ee`), `INK_STRONG` (`WHITE`), `MUTED` (`base-fg/60`), `DIM` (`base-fg/50`), and `FAINT` (`base-fg/40`) `[artcraft-native/src/theme.rs:32-40]()`.
- **Borders & Fills**: `LINE` (`white/15`), `LINE_STRONG` (`base-fg/40`), `WASH` (`white/5`), and `WASH_HOVER` (`white/10`) `[artcraft-native/src/theme.rs:44-55]()`.
- **Accents**: `ACCENT` (`0x2d81ff`), `ACCENT_400` (`0x59a7ff`), `BAD` (`0xf87171`), and `DANGER` (`0xd33242`) `[artcraft-native/src/theme.rs:57-71]()`.

The function `apply(ctx: &egui::Context)` sets up the dark theme visuals, scroll style, and global item spacing (`8.0` x `6.0`) `[artcraft-native/src/theme.rs:158-171]()`.

```mermaid
graph TD
    Ctx["egui::Context"] -->|apply| ThemeFn["theme::apply()"]
    ThemeFn -->|install_fonts| Fonts["Inter / Archivo / Geist Mono"]
    ThemeFn -->|set_visuals_of| Visuals["Visuals (Dark)"]
    Visuals -->|panel_fill| BG["BG (0x121316)"]
    Visuals -->|window_fill| Panel["PANEL (0x101014)"]
    Visuals -->|widgets| Controls["CONTROLS (0x1e1f22)"]
    Visuals -->|window_stroke| Hairline["LINE (white/15)"]
```
*Sources: `artcraft-native/src/theme.rs`*

---

## 2. Typography & Asset Pipeline

The native app embeds variable font assets to preserve crisp geometry across varied display scales. Fonts are installed via `install_fonts` in `artcraft-native/src/theme.rs`, binding custom font families:
- **Inter (Medium / Semibold)**: Used for body text and interactive button labels.
- **Archivo**: Display headings (`TextStyle::Heading`).
- **Geist Mono**: HUD labels (`theme::HUD_SIZE` = 11.0 px with 0.15em letter spacing) and section headers (`theme::mono_bold()`) `[artcraft-native/src/theme.rs:80-123]()`.

Font files such as `artcraft-native/assets/fonts/Inter-Variable.ttf` are linked at compile-time and parsed into egui's font definitions with custom `FontTweak` settings.

```mermaid
graph LR
    FontFile["Inter-Variable.ttf"] -->|embedded| FontDefs["FontDefinitions"]
    FontDefs -->|register| Families["FontFamily Names"]
    Families -->|Heading| Archivo["Archivo Display"]
    Families -->|Body| Inter["Inter 500/600"]
    Families -->|Monospace| Geist["Geist Mono"]
```
*Sources: `artcraft-native/assets/fonts/Inter-Variable.ttf`, `artcraft-native/src/theme.rs`*

---

## 3. Native Iconography System

To avoid dependency on external icon font binaries, `artcraft-native/src/ui/icons.rs` implements vector line icons modeled on Lucide's 24-unit grid `[artcraft-native/src/ui/icons.rs:1-62]()`.

The `Icon` enum contains over 50 variants (`AlertCircle`, `Box`, `Check`, `ChevronDown`, `Download`, `Sparkles`, `Trash`, `Wand`, etc.) `[artcraft-native/src/ui/icons.rs:6-62]().` 

The `Grid` helper maps the 24-unit coordinates onto an allocated egui `Rect`, scaling lines, closed paths, arcs, and circles with uniform stroke thickness `[artcraft-native/src/ui/icons.rs:64-118]()`:
```rust
struct Grid {
  origin: Pos2,
  scale: f32,
  stroke: Stroke,
}
```
Icons are rendered via `icons::paint(painter, rect, icon, color)`, which matches on the `Icon` variant and executes primitive drawing commands (`g.line`, `g.circle`, `g.rect`) `[artcraft-native/src/ui/icons.rs:121-204]()`.

```mermaid
graph TD
    Call["icons::paint()"] --> GridInit["Grid::new(rect, color)"]
    GridInit --> Scale["Scale 24x24 units to Rect"]
    Scale --> Match{"Icon Variant"}
    Match -->|Icon::Sparkles| DrawLines["Painter Vector Commands"]
    Match -->|Icon::Download| DrawLines
    Match -->|Icon::Trash| DrawLines
    DrawLines --> Canvas["egui::Painter Output"]
```
*Sources: `artcraft-native/src/ui/icons.rs`*

---

## 4. Widget Toolkit & Components

`artcraft-native/src/ui/widgets.rs` provides reusable components adhering to the brutalist design system `[artcraft-native/src/ui/widgets.rs:1-150]()`:

- **`caps` & `hud`**: Layout jobs for uppercase tracked monospace text (`theme::HUD_SIZE`) `[artcraft-native/src/ui/widgets.rs:12-24]()`.
- **`section_label`**: 32px tall header for sidebars and menus using `mono_bold()` `[artcraft-native/src/ui/widgets.rs:27-33]()`.
- **`badge`**: Small chips for "BETA" or "NEW" indicators with 2px corner radius `[artcraft-native/src/ui/widgets.rs:36-42]()`.
- **`pill`**: Toolbar buttons for model, aspect ratio, and resolution pickers (`CONTROL_H` = 34.0px, 3px radius, leading icons/aspect boxes/logos) `[artcraft-native/src/ui/widgets.rs:58-102]()`.
- **`ghost`**: Transparent icon buttons with optional trailing labels (`hover:bg-white/5`) `[artcraft-native/src/ui/widgets.rs:106-139]()`.
- **`overlay_icon`**: 28x28px square icon button for modal overlays `[artcraft-native/src/ui/widgets.rs:142-150]()`.

```mermaid
graph TD
    WidgetCall["widgets::pill()"] --> Alloc["Allocate Exact Size (CONTROL_H)"]
    Alloc --> StateCheck["Check Hover / Open State"]
    StateCheck --> Painter["Painter Draw Rect (RADIUS, Stroke)"]
    Painter --> Leading["Draw Leading Icon / Aspect / Logo"]
    Leading --> TextLayout["Layout Gallery Text"]
    TextLayout --> ReturnResp["Return Response (Sense::click)"]
```
*Sources: `artcraft-native/src/ui/widgets.rs`*

---

## 5. Window Chrome & Drag Dynamics

Window management for undecorated native windows is handled in `artcraft-native/src/ui/window.rs` `[artcraft-native/src/ui/window.rs:1-155]()`.

- **`title_bar_drag`**: Interacts with the title bar area (minus padding for edge resizing) to support primary-button window dragging and double-click maximize/restore `[artcraft-native/src/ui/window.rs:31-42]()`.
- **`caption_buttons`**: Renders standard Windows-style caption controls (`Minimize`, `Maximize`/`Restore`, `Close`) with system-native hover styling (such as `CLOSE_RED` `#c42b1c` on close) `[artcraft-native/src/ui/window.rs:54-111]()`.
- **`window_edges`**: Computes interactive edge/corner hit regions (5px threshold) during non-maximized states, setting resize cursors and issuing `BeginResize` viewport commands `[artcraft-native/src/ui/window.rs:114-155]()`.

```mermaid
graph TD
    Input["Context Pointer Input"] --> CheckMax{"Maximized or Fullscreen?"}
    CheckMax -->|Yes| Skip["Skip Edge Resizing"]
    CheckMax -->|No| Compute["Compute Distances to Edges"]
    Compute --> Hit{"Within RESIZE_EDGE (5px)?"}
    Hit -->|Yes| SetCursor["Set Cursor Icon (e.g. ResizeNorthWest)"]
    SetCursor --> PrimaryPressed{"Primary Pressed?"}
    PrimaryPressed -->|Yes| SendCmd["Send ViewportCommand::BeginResize"]
```
*Sources: `artcraft-native/src/ui/window.rs`*

---

## 6. Headless UI Testing with `egui_kittest`

To ensure robust UI behavior without requiring manual interaction, headless tests are executed via `egui_kittest` in `artcraft-native/src/prompt_box/ui_tests.rs` `[artcraft-native/src/prompt_box/ui_tests.rs:1-144]()`.

The test harness initializes a headless Tokio runtime, a `MediaCache`, and a `Harness` instance configured with a virtual display viewport (1100×600 px) `[artcraft-native/src/prompt_box/ui_tests.rs:32-64]`.

Key test cases validate:
1. **`generate_needs_a_prompt`**: Verifies that the Generate action is disabled when the prompt string is empty and enabled once text is supplied `[artcraft-native/src/prompt_box/ui_tests.rs:70-82]()`.
2. **`enter_generates_only_when_the_setting_is_on`**: Asserts that pressing `Enter` inserts a newline by default, but triggers generation when `enter_to_generate` is active `[artcraft-native/src/prompt_box/ui_tests.rs:85-105]()`.
3. **`aspect_ratio_picker_opens_and_picks`**: Simulates clicks on toolbar pills to change aspect ratio state `[artcraft-native/src/prompt_box/ui_tests.rs:108-116]()`.
4. **`typing_at_offers_mentions_and_enter_inserts_one`**: Simulates `@`-mention triggers and keyboard selection `[artcraft-native/src/prompt_box/ui_tests.rs:119-133]()`.

```mermaid
graph TD
    TestInit["state() -> State"] --> HarnessBuild["Harness::builder().build_ui_state()"]
    HarnessBuild --> DrawFrame["First Frame: theme::apply()"]
    DrawFrame --> RunInteractions["Simulate Clicks / Key Presses"]
    RunInteractions --> QueryNode["harness.get_by_label() / editor()"]
    QueryNode --> Assertions["Assert State & Actions"]
```
*Sources: `artcraft-native/src/prompt_box/ui_tests.rs`*

---

# Page: Shared Rust Crates

# Shared Rust Crates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/AGENTS.md](crates/AGENTS.md)
- [crates/CLAUDE.md](crates/CLAUDE.md)

</details>



The shared Rust foundation under `crates/` provides common API contracts, provider integrations, database schemas, utility functions, and testing infrastructure utilized by both the Tauri desktop application (`crates/desktop/artcraft`) and the pure-native desktop client (`artcraft-native/`) [crates/AGENTS.md:1-61](). 

This architecture prevents code duplication across multiple desktop frontends and maintains a single source of truth for networking protocols, data models, and cryptographic utilities.

```mermaid
graph TD
    sub-name1["Desktop Tauri App"] -->|"uses"| c1["artcraft (crates/desktop/artcraft)"]
    sub-name2["Native egui App"] -->|"uses"| c2["artcraft-native"]
    
    c1 --> shared["Shared Crates (crates/)"]
    c2 --> shared
    
    sub-graph["Shared Crates Space"]
    shared --> api_client["crates/api_clients"]
    shared --> schema_crate["crates/schema"]
    shared --> lib_crate["crates/lib"]
    shared --> testing_crate["crates/testing"]
    shared --> vendor_crate["crates/vendor"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [crates/AGENTS.md:1-61]()*

---

## 5.1. ArtCraft API Definitions & Client

The API client infrastructure governs communication between desktop clients and the hosted ArtCraft backend services. It is split into protocol definitions (`artcraft_api_defs`), core client logic (`artcraft_client`), and provider routing (`artcraft_router`) [crates/AGENTS.md:49-56]().

For details, see [ArtCraft API Definitions & Client](#5.1).

*Sources: [crates/AGENTS.md:49-56]()*

---

## 5.2. External Provider API Clients

To support bring-your-own-account (BYO) credentials and direct integrations with third-party AI generators, the workspace maintains isolated client crates for each vendor. These include `fal_client`, `grok_api_client`/`grok_consumer_client`, `openai_sora_client`, `midjourney_client`, WorldLabs clients, `kinovi_web_client`, and `gmicloud_client` [crates/AGENTS.md:49-56]().

```mermaid
graph TD
    router["artcraft_router"] -->|dispatches| fal["fal_client"]
    router -->|dispatches| grok["grok_consumer_client"]
    router -->|dispatches| sora["openai_sora_client"]
    router -->|dispatches| mj["midjourney_client"]
    router -->|dispatches| kinovi["kinovi_web_client"]
    router -->|dispatches| gmi["gmicloud_client"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [crates/AGENTS.md:49-56]()*

For details, see [External Provider API Clients](#5.2).

*Sources: [crates/AGENTS.md:49-56]()*

---

## 5.3. Schema: Enums & Tokens

The `crates/schema` crate manages database-backed enums stored as `VARCHAR` fields (`enums`) and primary key identifiers prefixed with Stripe-like tokens (`tokens`, e.g., `user_`, `mf_`) [crates/AGENTS.md:55-56](). It includes helper macros (`impl_*`) to ensure database-to-type compatibility and test helpers for database verification.

For details, see [Schema: Enums & Tokens](#5.3).

*Sources: [crates/AGENTS.md:55-56]()*

---

## 5.4. Utility Library Crates

The `crates/lib` crate houses shared utility modules for file system operations, caching, cookie management (`cookie_store` and wrappers), HTTP headers, lightweight JSON Web Tokens (`jwt_light`), URL manipulation (`url_utils`), UUID handling (`uuid_utils`), data formatting, error structures, browser emulation, Cloudflare error mitigation, build metadata, and client identity (`artcraft_client_identity`).

For details, see [Utility Library Crates](#5.4).

*Sources: [crates/AGENTS.md:1-61]()*

---

# Page: ArtCraft API Definitions & Client

# ArtCraft API Definitions & Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/api-conventions.md](.claude/rules/api-conventions.md)
- [crates/api_clients/artcraft/artcraft_api_defs/AGENTS.md](crates/api_clients/artcraft/artcraft_api_defs/AGENTS.md)
- [crates/api_clients/artcraft/artcraft_api_defs/CLAUDE.md](crates/api_clients/artcraft/artcraft_api_defs/CLAUDE.md)
- [crates/api_clients/artcraft/artcraft_api_defs/Cargo.toml](crates/api_clients/artcraft/artcraft_api_defs/Cargo.toml)
- [crates/api_clients/artcraft/artcraft_api_defs/src/analytics/log_active_user.rs](crates/api_clients/artcraft/artcraft_api_defs/src/analytics/log_active_user.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/api_keys/create_api_key.rs](crates/api_clients/artcraft/artcraft_api_defs/src/api_keys/create_api_key.rs)
- [crates/api_clients/artcraft/artcraft_api_defs/src/api_keys/get_api_key.rs](crates/api_clients/artcraft/artcraft_api_defs/src/api_keys/get_api_key.rs)

</details>



This wiki page documents the `artcraft_api_defs`, `artcraft_client`, and `artcraft_router` components within the ArtCraft monorepo. It details request/response contracts for analytics, API keys, media files, and jobs, along with naming conventions, error shapes, and forward-compatible enum handling.

## Purpose and Scope

The shared API infrastructure provides type-safe contracts, URL routing, and execution clients for communication between ArtCraft clients (Tauri desktop app and the pure-Rust native app) and the remote ArtCraft backend (`storyteller_web`). 

- **`artcraft_api_defs`**: Houses pure data structures (request types, success/error models, query/path parameters) shared by both server and client crates without depending on transport frameworks like `actix-web` [crates/api_clients/artcraft/artcraft_api_defs/AGENTS.md:1-22]().
- **`artcraft_client` & `artcraft_router`**: Implements robust client-side routing, serialization layers, and transport mechanisms using `reqwest`.

---

## 1. System Architecture & Component Mapping

The ArtCraft API client framework bridges natural language request operations in the desktop apps with remote REST endpoints.

```mermaid
graph TD
    sub5.1["Natural Language Space"]
    sub5.1_a["Desktop App Commands (Tauri)"] --> sub5.1_b["ArtCraft Client (artcraft_client)"]
    sub5.1_b --> sub5.1_c["API Router (artcraft_router)"]
    sub5.1_c --> sub5.1_d["Shared API Contracts (artcraft_api_defs)"]
    sub5.1_d --> sub5.1_e["Remote Backend (storyteller_web)"]

    Sources["Sources: crates/api_clients/artcraft/artcraft_api_defs/Cargo.toml, .claude/rules/api-conventions.md"]
```
*Diagram: Natural language requirements mapped to client code execution paths.*

Sources: `crates/api_clients/artcraft/artcraft_api_defs/Cargo.toml`, `.claude/rules/api-conventions.md`

---

## 2. API Contracts & Request/Response Layout

All contracts inside `artcraft_api_defs` are organized by feature modules (`analytics/`, `api_keys/`, `media_file/`, `jobs/`, etc.) [crates/api_clients/artcraft/artcraft_api_defs/AGENTS.md:1-7]().

### Conventions
- **Request Types**: Derived with `#[derive(Deserialize, ToSchema)]` [crates/api_clients/artcraft/artcraft_api_defs/AGENTS.md:11]().
- **Response Types**: Derived with `#[derive(Serialize, ToSchema)]` [crates/api_clients/artcraft/artcraft_api_defs/AGENTS.md:12]().
- **Path Parameters**: Derived with `#[derive(Deserialize, ToSchema)]` and suffixed with `PathInfo` [crates/api_clients/artcraft/artcraft_api_defs/AGENTS.md:13]().
- **Query Parameters**: Derived with `#[derive(Deserialize, IntoParams)]` [crates/api_clients/artcraft/artcraft_api_defs/AGENTS.md:14]().

### Feature Contracts

#### Analytics (`log_active_user.rs`)
Tracks client activity, supporting versioned paths (`/v1/analytics/active_user` for V1 and `/v1/analytics/active_user_v2` for V2) [crates/api_clients/artcraft/artcraft_api_defs/src/analytics/log_active_user.rs:5-10]().

```mermaid
erDiagram
    LogAppActiveUserRequest {
        Option_AppSessionToken maybe_app_session_token
        Option_String maybe_os_platform
        Option_String maybe_os_version
        Option_u64 maybe_session_duration_seconds
        Option_u16 total_generation_count
        Option_u16 image_generation_count
    }
    LogAppActiveUserResponse {
        bool success
        u64 wait_for_retry_millis
    }
    LogAppActiveUserRequest ||--o{ LogAppActiveUserResponse : "returns"
```
*Diagram: Entity structure of active user telemetry requests and responses.*

Sources: `crates/api_clients/artcraft/artcraft_api_defs/src/analytics/log_active_user.rs`

#### API Keys (`create_api_key.rs`, `get_api_key.rs`)
Supports provisioning and managing secure API credentials via endpoints such as `POST /v1/api_keys/create` [crates/api_clients/artcraft/artcraft_api_defs/src/api_keys/create_api_key.rs:6-15]().

```rust
#[derive(Deserialize, ToSchema)]
pub struct CreateApiKeyRequest {
  pub name: String,
  pub maybe_description: Option<String>,
}

#[derive(Serialize, ToSchema)]
pub struct CreateApiKeySuccessResponse {
  pub success: bool,
  pub api_key_token: ApiKeyToken,
  pub api_key: String,
}
```
*(Source: `crates/api_clients/artcraft/artcraft_api_defs/src/api_keys/create_api_key.rs`)*

Sources: `crates/api_clients/artcraft/artcraft_api_defs/src/api_keys/create_api_key.rs`, `crates/api_clients/artcraft/artcraft_api_defs/src/api_keys/get_api_key.rs`

---

## 3. Error Handling and The Orphan Rule

Because of Rust's orphan rule, types requiring `ResponseError` implementation (such as Actix-web errors) cannot reside within `artcraft_api_defs` [crates/api_clients/artcraft/artcraft_api_defs/AGENTS.md:16-18](). 

### Error Design Rules
1. **Shared Data Types**: Keep data contracts pure in `artcraft_api_defs` with only `serde`, `utoipa`, `chrono`, `url`, and schema crate dependencies [.claude/rules/api-conventions.md:35-40]().
2. **Server-Side Errors**: Keep `ResponseError` implementations in `storyteller_web` [.claude/rules/api-conventions.md:35-40]().
3. **Error Response Shape**: Standardized JSON bodies include `success: false`, `error_code`, and `error_code_str` [.claude/rules/api-conventions.md:12-19]().

Sources: `.claude/rules/api-conventions.md`, `crates/api_clients/artcraft/artcraft_api_defs/AGENTS.md`

---

## 4. Forward-Compatible Enum Handling

To prevent client crashes when communicating with evolving backend deployments, enums are designed to be forward-compatible [.claude/rules/api-conventions.md:41-50]().

```mermaid
graph TD
    sub5.1_EnumFlow["Incoming Payload from Server"] --> sub5.1_Parse["Deserialization Matcher"]
    sub5.1_Parse -->|Known Variant| sub5.1_Known["Standard Enum Variant"]
    sub5.1_Parse -->|Unknown String| sub5.1_Unknown["Unknown(String) Catch-All"]
    sub5.1_Known --> sub5.1_Client["Tauri Desktop App / Native App"]
    sub5.1_Unknown --> sub5.1_Client

    Sources["Sources: .claude/rules/api-conventions.md"]
```
*Diagram: Forward-compatible enum decoding flow handling unknown string variants.*

Sources: `.claude/rules/api-conventions.md`

---

# Page: External Provider API Clients

# External Provider API Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artcraft-native/src/backend/providers/jobs.rs](artcraft-native/src/backend/providers/jobs.rs)
- [artcraft-native/src/overlays/providers.rs](artcraft-native/src/overlays/providers.rs)

</details>



## Purpose and Scope

This page surveys the specialized per-provider client crates within the ArtCraft monorepo that interface with external AI inference providers. ArtCraft delegates heavy generation tasks (such as image, video, and 3D generation) to commercial services including FAL.ai, xAI (Grok), Midjourney, OpenAI (Sora), WorldLabs, Kinovi, and GMICloud. 

Specifically, this document covers:
- The organization and responsibilities of client crates (`fal_client`, `grok_api_client`, `midjourney_client`, `openai_sora_client`, WorldLabs clients, `kinovi_web_client`, and `gmicloud_client`).
- Authentication models (API keys versus browser-emulated session cookies via webviews).
- Asynchronous polling loops, queue tracking, and persistence (`ProviderJob` and `JobStore` in `artcraft-native/src/backend/providers/jobs.rs`).
- Request construction, response models, and error management across providers.

Sources: [artcraft-native/src/backend/providers/jobs.rs:1-50](), [artcraft-native/src/overlays/providers.rs:1-35]()

---

## Per-Provider Client Crates Survey

ArtCraft isolates communication logic for each external service into dedicated Rust crates. These clients handle HTTP transport, payload serialization, and response parsing.

```mermaid
graph TB
    subgraph "Code Entity Space: Client Crates"
        Fal["fal_client<br/>(FAL.ai API)"]
        Grok["grok_api_client / grok_consumer_client<br/>(xAI Grok)"]
        MJ["midjourney_client<br/>(Midjourney API & Browser Auth)"]
        Sora["openai_sora_client<br/>(OpenAI Sora)"]
        WL["worldlabs clients<br/>(3D World Generation)"]
        Kinovi["kinovi_web_client<br/>(Kinovi Integration)"]
        GMI["gmicloud_client<br/>(GMICloud Inference)"]
    end

    subgraph "Natural Language Space"
        ImageGen["Image & Video Generation Tasks"]
        LLM["Text & Prompt Processing"]
        World3D["3D Environment Generation"]
    end

    ImageGen --> Fal
    ImageGen --> MJ
    ImageGen --> Sora
    LLM --> Grok
    World3D --> WL
    ImageGen --> GMI
    ImageGen --> Kinovi
```

**Diagram: Mapping Provider Client Crates to Natural Language Generation Domains**

### Client Crate Summary

| Crate Name | Primary Provider | Auth Mechanism | Polling / Async Model |
|------------|------------------|----------------|------------------------|
| `fal_client` | FAL.ai | Bearer API Key | Queue Status URL Polling |
| `grok_api_client` / `grok_consumer_client` | xAI (Grok) | API Key / Session Token | Synchronous / Direct HTTP |
| `midjourney_client` | Midjourney | Browser Auth Cookies | Job ID Polling & Webview Capture |
| `openai_sora_client` | OpenAI (Sora) | Bearer Token | Polling Endpoint Check |
| `worldlabs_api_client` | WorldLabs | API Key / Token | Asynchronous Task State Check |
| `kinovi_web_client` | Kinovi | Web Session / Token | HTTP Callback / Status Check |
| `gmicloud_client` | GMICloud | API Key | Job Queue Polling |

Sources: [artcraft-native/src/backend/providers/jobs.rs:16-40](), [artcraft-native/src/overlays/providers.rs:37-75]()

---

## Authentication and Credentials Management

Different providers require distinct authentication strategies ranging from standard API keys to automated browser cookie harvesting.

### API Key Authentication (`fal_client`)
For API-first providers like FAL.ai, credentials are stored as plaintext tokens within user preferences or backend environment stores. The `setup_dialog` component (`[artcraft-native/src/overlays/providers.rs:39-75]`) accepts user API keys and validates them before storing:

```rust
pub fn setup_dialog(ctx: &egui::Context, provider: Provider, fal_key: &mut String) -> Option<SetupAction> {
    // ...
    let ready = provider != Provider::Fal || !fal_key.trim().is_empty();
    if ui.add_enabled_ui(ready, |ui| widgets::button(ui, Some(Icon::ChevronRight), &format!("Set up {name}"), widgets::Kind::Primary, ui.available_width(), 40.0)).inner.clicked() {
        action = Some(if provider == Provider::Fal { SetupAction::SaveFalKey } else { SetupAction::ConnectMidjourney });
    }
    // ...
}
```
*Source: [artcraft-native/src/overlays/providers.rs:66-70]()*

### Browser Cookie Emulation (`midjourney_client`)
Midjourney does not offer an official public API key interface for consumer accounts. Instead, `midjourney_client` relies on captured session cookies acquired via an embedded system webview (`wry`). 

The `MidjourneyLogin` component (`[artcraft-native/src/overlays/providers.rs:143-160]`) launches a dedicated sign-in window, persisting session cookies once authentication succeeds:

```mermaid
graph TB
    subgraph "Code Entity Space: Auth Flow"
        Login["MidjourneyLogin::new<br/>[artcraft-native/src/overlays/providers.rs:158-160]()"]
        Webview["WebViewBuilder<br/>[artcraft-native/src/overlays/providers.rs:14-14]()"]
        CookieCheck["cookie_store_has_auth_cookies<br/>[artcraft-native/src/overlays/providers.rs:10-10]()"]
        Store["CookieStore<br/>[artcraft-native/src/overlays/providers.rs:7-7]()"]
    end

    Login --> Webview
    Webview -->|User Logs In| CookieCheck
    CookieCheck -->|Valid Cookies Found| Store
```

**Diagram: Midjourney Webview Authentication and Cookie Harvesting Flow**

Sources: [artcraft-native/src/overlays/providers.rs:7-15](), [artcraft-native/src/overlays/providers.rs:143-160]()

---

## Polling, Queueing, and Background Jobs

Because external generation jobs take anywhere from several seconds to a few minutes, client crates work closely with background task workers. The `artcraft-native` client implements a persistent job store (`JobStore`) that tracks active requests across application restarts (`[artcraft-native/src/backend/providers/jobs.rs:52-64]()`).

```rust
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct ProviderJob {
  pub id: String,
  pub provider: Provider,
  pub model_id: String,
  pub prompt: String,
  pub created_at: i64,
  pub batch_count: u32,
  pub provider_job_id: String,
  pub maybe_status_url: Option<String>,
  pub maybe_response_url: Option<String>,
  pub maybe_prompt_token: Option<String>,
  pub batch_token: String,
  pub upload_tokens: Vec<String>,
  pub uploaded: Vec<String>,
}
```
*Source: [artcraft-native/src/backend/providers/jobs.rs:17-40]()*

### Job Persistence and Crash Resilience
To prevent data loss if the desktop client crashes or restarts mid-generation, `JobStore` serializes active jobs atomically to `native_provider_jobs.json` (`[artcraft-native/src/backend/providers/jobs.rs:93-101]()`):

```rust
fn save(path: &Path, jobs: &[ProviderJob]) -> anyhow::Result<()> {
  let dir = path.parent().ok_or_else(|| anyhow::anyhow!("no state directory"))?;
  std::fs::create_dir_all(dir)?;
  let mut file = tempfile::NamedTempFile::new_in(dir)?;
  file.write_all(serde_json::to_string_pretty(jobs)?.as_bytes())?;
  file.persist(path)?;
  Ok(())
}
```
*Source: [artcraft-native/src/backend/providers/jobs.rs:94-101]()*

Sources: [artcraft-native/src/backend/providers/jobs.rs:1-122]()

---

## Response Models and Error Handling

Each per-provider client defines domain-specific response models to normalize disparate upstream API schemas into a unified ArtCraft media structure.

### Error Taxonomy
When external provider APIs fail (due to rate limits, expired authentication tokens, or invalid prompts), the respective client crates map HTTP status codes and error payloads into standardized client errors:
- **Authentication Errors**: Trigger re-login prompts (e.g., clearing `MidjourneyLogin` tokens or prompting for a new FAL API key).
- **Transient Failures**: Handled via exponential backoff and retry loops implemented within the worker tasks.
- **Payload Parsing Errors**: Caught by lenient wire decoders that ignore unmapped fields to maintain forward compatibility.

Sources: [artcraft-native/src/backend/providers/jobs.rs:82-90](), [artcraft-native/src/overlays/providers.rs:143-164]()

---

# Page: Schema: Enums & Tokens

# Schema: Enums & Tokens

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/api-conventions.md](.claude/rules/api-conventions.md)
- [.claude/rules/testing.md](.claude/rules/testing.md)

</details>



## Purpose and Scope

This page documents the architecture of shared type definitions within `crates/schema/public/` in the `artcraft` repository. It covers public enums organized by database table (`by_table`), opaque prefixed string primary key tokens, macro implementation patterns (`impl_*`), database compatibility rules for evolving enums, and database testing utilities located in `crates/schema/database/mysql_testing`.

Sources: [.claude/rules/api-conventions.md:41-56](), [.claude/rules/testing.md:1-22]()

---

## 1. Public Enums (`by_table`)

Database-backed enums in the ArtCraft codebase are isolated within `crates/schema/public/enums/src/by_table/{table_name}/` [.claude/rules/api-conventions.md:43-43](). Unlike standard Rust derived enums, these types require explicit string serialization mappings to match database string or integer columns precisely.

Each enum requires manual implementation of `to_str()` and `from_str()` methods [.claude/rules/api-conventions.md:44-44](). To eliminate boilerplate for standard traits, they leverage supporting macros like `impl_enum_display_and_debug_using_to_str!` and `impl_mysql_enum_coders!` [.claude/rules/api-conventions.md:45-45]().

```mermaid
graph TD
    ClientReq["Client Request String"] --> FromStr["EnumType::from_str"]
    FromStr --> MatchArm["Match Variant Arm"]
    MatchArm --> EnumVariant["Enum Variant (e.g., Active)"]
    EnumVariant --> ToStr["EnumType::to_str"]
    ToStr --> DBWrite["Database / Wire Format String"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

**Sources:** [.claude/rules/api-conventions.md:41-51]()

---

## 2. Prefixed String Tokens & Primary Keys

Primary keys across the schema are represented as opaque `String` wrappers prefixed similarly to Stripe identifiers (e.g., `user_`, `mf_`) [.claude/rules/api-conventions.md:54-55](). These tokens reside in `crates/schema/public/tokens/src/tokens/` [.claude/rules/api-conventions.md:54-54]().

The token infrastructure relies heavily on three core macros [.claude/rules/api-conventions.md:56-56]():
- `impl_string_token!`: Defines the struct wrapper, validation logic, and AsRef/Deref traits.
- `impl_mysql_token_from_row!`: Implements SQLx `FromRow` and `Encode`/`Decode` traits for MySQL persistence.
- `impl_crockford_generator!`: Generates sortable, collision-resistant random Crockford Base32 strings prefixed with the domain identifier.

Sources: [.claude/rules/api-conventions.md:52-56]()

---

## 3. Coders & Macros Implementation

The macro system ensures consistent trait implementations across all enums and tokens without repetitive boilerplate code.

### Enum Coders
The `impl_mysql_enum_coders!` macro generates SQLx type mappings so that enums can be bound directly to SQL queries without manual mapping steps:

```rust
// Conceptual expansion pattern for database enums
impl sqlx::Type<sqlx::MySql> for MyCustomEnum {
    fn type_info() -> sqlx::mysql::MySqlTypeInfo {
        <String as sqlx::Type<sqlx::MySql>>::type_info()
    }
}
```

### Token Coders
Tokens implement `sqlx::Decode`, `sqlx::Encode`, and `sqlx::Type` by delegating to their underlying `String` storage, prefixed with a compile-time constant string slice.

Sources: [.claude/rules/api-conventions.md:41-56]()

---

## 4. Database-backed Enum Compatibility Rules

Because enums are serialized across network boundaries to older Tauri desktop clients and stored persistently in MySQL, strict compatibility rules apply [.claude/rules/api-conventions.md:47-50]():

1. **Adding Values**: New enum variants can be safely added, but existing variant values and string mappings must never be altered without an explicit data migration strategy [.claude/rules/api-conventions.md:47-47]().
2. **Client Backward Compatibility**: Older versions of the Tauri desktop app parse JSON responses over IPC. To prevent deserialization crashes when encountering new server-side variants, public API enums should incorporate an `Unknown(String)` catch-all variant [.claude/rules/api-conventions.md:48-50]().
3. **Testing Requirements**: Enum implementations must include comprehensive unit tests verifying serialization, round-trip `to_str()` / `from_str()` conversions, and exact variant counts [.claude/rules/api-conventions.md:46-46]().

```mermaid
graph TD
    IncomingJSON["Incoming JSON Payload"] --> MatchCheck{"Known Variant?"}
    MatchCheck -- Yes --> StandardVariant["Deserializes to Enum Variant"]
    MatchCheck -- No --> UnknownCatch["Falls back to Unknown(String)"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

**Sources:** [.claude/rules/api-conventions.md:41-51]()

---

## 5. Schema Database Testing Helpers

The `crates/schema/database/mysql_testing` crate provides guarded test pools, schema bootstrapping utilities, and isolated fixtures for wallets, users, and sessions [.claude/rules/testing.md:5-7]().

### Guard Rails & Execution Semantics
To prevent accidental data destruction against production environments, database tests enforce strict safety rules:
- Connections are established exclusively via `ARTCRAFT_TEST_DATABASE_URL` (defaulting to `mysql://root:@localhost:3306/artcraft_test`) [.claude/rules/testing.md:12-14]().
- The test guard explicitly panics if the target database name lacks the substring `"test"`, matches `"storyteller"` or `"artcraft"`, or points to a cloud host [.claude/rules/testing.md:12-15]().
- If MySQL is unavailable, tests can be skipped using `SQLX_OFFLINE=true cargo test --features skip_database_tests` [.claude/rules/testing.md:10-11]().

```mermaid
graph TD
    CargoTest["cargo test -p storyteller-web"] --> TestGuard["mysql_testing Guard Check"]
    TestGuard --> NameCheck{"Contains 'test' & Not Cloud?"}
    NameCheck -- No --> Panic["Panic & Abort Test Run"]
    NameCheck -- Yes --> SchemaLock["Single-flight via MySQL Named Lock"]
    SchemaLock --> ParallelExec["Parallel Test Execution (Isolated Rows)"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

### Parallelism and Serial Locks
Database tests run concurrently by default; each test provisions isolated rows for users, wallets, and mock states [.claude/rules/testing.md:16-17](). Schema setup operations are single-flighted using a MySQL named lock [.claude/rules/testing.md:17-18](). Tests that mutate global or shared state must explicitly acquire a serial lock by awaiting `mysql_testing::serial::acquire_serial_test_lock().await` [.claude/rules/testing.md:18-19](). Additionally, external service calls are intercepted by stubbing Kinovi with an in-process HTTP server via `KINOVI_CUSTOM_API_HOST` and `KINOVI_CUSTOM_CDN_HOST` [.claude/rules/testing.md:20-22]().

Sources: [.claude/rules/testing.md:1-22]()

---

# Page: Utility Library Crates

# Utility Library Crates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/code-style.md](.claude/rules/code-style.md)
- [artcraft-native/src/backend/media_cache.rs](artcraft-native/src/backend/media_cache.rs)

</details>



The `crates/lib` crate serves as the foundational utility library for the ArtCraft monorepo. It consolidates cross-cutting primitives, helper modules, and client-side infrastructure used across Tauri desktop applications (`crates/desktop/artcraft`), the pure-Rust native client (`artcraft-native/`), and backend API integrations. By centralizing these routines, ArtCraft ensures consistent error handling, network behavior, caching strategies, and data serialization across diverse runtime environments.

Sources: [.claude/rules/code-style.md:1-12](), [artcraft-native/src/backend/media_cache.rs:1-41]()

## Core Utility Modules in `crates/lib`

The utility library is organized into specialized sub-modules, each addressing a specific domain requirement. Below is an inventory of the primary modules provided by the crate:

- **`files`**: Provides cross-platform file system helpers, safe directory creation, and atomic write patterns for local asset storage.
- **`caching`**: Implements memory and disk-backed caching primitives. For instance, high-performance GPU texture caching and asynchronous background downloads are managed via structures similar to `MediaCache` [artcraft-native/src/backend/media_cache.rs:33-41] and polling loops [artcraft-native/src/backend/media_cache.rs:109-133].
- **`cookie_store` & wrapper**: Manages persistent cookie jars, session cookies, and thread-safe wrappers for integration with `reqwest` HTTP clients.
- **`http_headers`**: Standardizes HTTP header constants, custom authorization headers, and content-type builders.
- **`jwt_light`**: A lightweight JSON Web Token parser that decodes claims, checks expiration, and inspects identity tokens without requiring heavy cryptographic verification suites.
- **`url_utils`**: Offers URL manipulation utilities, query string encoders, and normalization functions.
- **`uuid_utils`**: Standardizes UUIDv4 and UUIDv7 generation and parsing across clients.
- **`data`**: Houses shared data DTOs, pagination wrappers, and serialization helpers.
- **`errors`**: Defines common error types, integration with `anyhow::Result` [.claude/rules/code-style.md:9-9], and standardized error formatting patterns `write!(f, "{:?}", self)` [.claude/rules/code-style.md:17-17].
- **`browser_emulation`**: Configures TLS profiles, request headers, and client fingerprints to mimic standard web browsers when interacting with consumer-facing provider endpoints.
- **`cloudflare_errors` & `mitigation`**: Detects Cloudflare challenge pages, JavaScript challenges, and WAF blocks, implementing exponential backoff, cookie extraction, and request retries.
- **`build_metadata`**: Injects compile-time environment information (such as git hashes and build timestamps) using build scripts.
- **`artcraft_client_identity`**: Defines client identification headers, user-agent strings, and application version tokens sent with outgoing API requests.

Sources: [.claude/rules/code-style.md:1-17](), [artcraft-native/src/backend/media_cache.rs:33-133]()

## Architecture & Data Flow

The following diagram illustrates how the utility library crates interface with application runtimes, network clients, and caching layers.

```mermaid
graph TD
  AppRuntime["AppRuntime"] -->|Uses| UtilLib["crateslib"]
  UtilLib -->|Manages| CookieStore["cookie_store"]
  UtilLib -->|Configures| BrowserEmulation["browser_emulation"]
  UtilLib -->|Handles| CloudflareMitigation["cloudflare_errors"]
  UtilLib -->|Delegates| MediaCache["MediaCache"]
  MediaCache -->|Polls| AsyncWorker["tokio::runtime::Handle"]
  AsyncWorker -->|Downloads| ReqwestClient["reqwest::Client"]
```
*Figure 1: Utility Library Architecture and Data Flow.*

Sources: [artcraft-native/src/backend/media_cache.rs:33-106]()

## Caching and Asynchronous Media Management

The caching subsystem within `crates/lib` (and specialized implementations like `MediaCache` in `artcraft-native/src/backend/media_cache.rs`) handles asset downloads, decoding, and GPU texture uploading. 

As seen in `MediaCache`, downloads execute asynchronously on a Tokio runtime using a semaphore-based concurrency limiter `MAX_CONCURRENT_DOWNLOADS` [artcraft-native/src/backend/media_cache.rs:21-21, 33-41]:

```mermaid
graph TD
  GetRequest[MediaCache::get] --> CheckEntry[Lookup Entry]
  CheckEntry -->|Ready| ReturnTexture[Lookup::Ready]
  CheckEntry -->|Missing| StartDownload[Spawn Tokio Task]
  StartDownload --> AcquireSemaphore[Semaphore::acquire_owned]
  AcquireSemaphore --> DownloadBytes[download http]
  DownloadBytes --> DecodeOffThread[decode image]
  DecodeOffThread --> SendChannel[tx.send Loaded]
  SendChannel --> PollMethod[MediaCache::poll]
  PollMethod --> UploadTexture[ctx.load_texture]
```
*Figure 2: Asynchronous Media Caching and Polling Flow.*

Sources: [artcraft-native/src/backend/media_cache.rs:33-180]()

## Error Handling and Code Style Conventions

Utility library crates adhere strictly to the repository-wide code style rules specified in `.claude/rules/code-style.md`:
- **Indentation**: Two spaces per indentation level [.claude/rules/code-style.md:5-5].
- **Logging**: Use `log` macros (`info!`, `warn!`, `error!`, `debug!`) instead of `println!` or `eprintln!` [.claude/rules/code-style.md:8-8].
- **Error Types**: Fallible functions return `anyhow::Result` or domain-specific error enums following the `{Feature}Error` naming convention [.claude/rules/code-style.md:9-9, 64-64].
- **Display Implementation**: Error types implement `fmt::Display` via `write!(f, "{:?}", self)` [.claude/rules/code-style.md:17-17].

Sources: [.claude/rules/code-style.md:1-17]()

---

# Page: Engineering Conventions & Delivery

# Engineering Conventions & Delivery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)

</details>



This parent page provides a high-level overview of the engineering conventions, testing standards, delivery pipelines, and dependency management policies used across the ArtCraft repository. ArtCraft enforces strict code style guidelines, robust compile-time database safety via SQLx, automated CI/CD desktop publishing workflows, and structured workspace dependency controls. 

For detailed technical specifications, consult the child pages:
- [Code Style & API Conventions](#6.1) — Repository-wide rules on file layout, import grouping, naming conventions, and logging.
- [Testing Strategy](#6.2) — Database fixture rules, compile-time offline flags, serial execution locks, and testing frameworks.
- [CI/CD & Desktop Releases](#6.3) — GitHub Actions workflows, universal macOS/Windows builds, code signing, and artifact publication.
- [Dependency & Build Management](#6.4) — Cargo workspace configuration, hakari workspace-build-acceleration, vendoring, and licensing.

```mermaid
graph TD
    sub-topic-1["Code Style & Conventions"] -->|Guides| files-1["AGENTS.md"]
    sub-topic-2["Testing Strategy"] -->|Uses| files-2["crates/testing"]
    sub-topic-3["CI/CD & Delivery"] -->|Executes| files-3["script/artcraft/"]
    sub-topic-4["Build Management"] -->|Configures| files-4["Cargo.toml"]

    style sub-topic-1 fill:none
    style sub-topic-2 fill:none
    style sub-topic-3 fill:none
    style sub-topic-4 fill:none
```
Sources: [AGENTS.md:3-31]()

---

## 6.1 Code Style & API Conventions

ArtCraft enforces consistent architectural patterns across its Rust backend crates and TypeScript frontend packages. Code layout prioritizes top-to-bottom reading where constants, structs, public APIs, and helper functions follow strict ordering rules. Logging via the `log` crate is required instead of raw `println!` macros outside of tests [AGENTS.md:37-47]().

For detailed rules on file structuring, `maybe_` prefixes, error handling, import aliasing, and shared wire-format API contracts, see [Code Style & API Conventions](#6.1).

Sources: [AGENTS.md:37-60]()

---

## 6.2 Testing Strategy

Testing in the ArtCraft monorepo combines compile-time query verification, database fixtures, and shared test utilities. SQLite queries are strictly checked using compile-time checked macros rather than runtime queries [AGENTS.md:40](). Shared test fixtures and helper utilities reside within dedicated test crates to validate desktop provider integrations and database state transitions.

For details on test layout conventions, `SQLX_OFFLINE` compilation guard rules, serial test locks, and frontend testing setups, see [Testing Strategy](#6.2).

Sources: [AGENTS.md:29-40]()

---

## 6.3 CI/CD & Desktop Releases

Desktop application distribution and verification are automated via GitHub Actions and release scripts located in `script/artcraft/`. The build pipeline handles platform-specific packaging including universal macOS builds with code signing, Windows publishing routines, and SonarCloud code quality scans.

For details on release branch scripts, version bumping, and build artifact destinations, see [CI/CD & Desktop Releases](#6.3).

Sources: [AGENTS.md:28-30]()

---

## 6.4 Dependency & Build Management

The workspace is structured around a top-level Cargo workspace manifest [AGENTS.md:30] alongside an Nx-managed frontend workspace. Build times and dependency versions are optimized using workspace acceleration tooling, Dependabot configuration, and explicit vendoring rules defined in `.gitattributes`.

For details on `cargo-hakari` workspace-build-acceleration, CodeRabbit review configurations, and licensing requirements (MIT/Apache + NOTICE), see [Dependency & Build Management](#6.4).

Sources: [AGENTS.md:25-30]()

---

# Page: Code Style & API Conventions

# Code Style & API Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/api-conventions.md](.claude/rules/api-conventions.md)
- [.claude/rules/code-style.md](.claude/rules/code-style.md)
- [Cranky.toml](Cranky.toml)

</details>



## Purpose and Scope

This page summarizes the repository-wide code style rules, file layout conventions, naming patterns, HTTP handler structures, database enum standards, primary key token definitions, and static analysis constraints defined in the codebase configuration `.claude/rules/` and `Cranky.toml`. 

Sources: `[.claude/rules/code-style.md:1-93]`, `[.claude/rules/api-conventions.md:1-57]`, `[Cranky.toml:1-70]()`

---

## Rust Code Style & Error Handling

Rust code across the workspace adheres to specific formatting and architectural boundaries:
- Indentation uses two spaces instead of four `[.claude/rules/code-style.md:5]()`.
- There is no minimum supported Rust version (MSRV); latest stable features are adopted freely `[.claude/rules/code-style.md:6]()`.
- Binary crates use `#[macro_use] extern crate serde_derive;`, whereas library crates rely on explicit imports like `use serde_derive::{Serialize, Deserialize};` `[.claude/rules/code-style.md:7]()`.
- Never use `println!` or `eprintln!` outside of tests; use log macros (`info!`, `warn!`, `error!`, `debug!`, `trace!`) from the `log` crate `[.claude/rules/code-style.md:8]()`.
- Fallible application functions use `anyhow::Result` / `AnyhowResult`, while new database queries must return `Result<T, sqlx::Error>` `[.claude/rules/code-style.md:9]()`.
- Direct `sqlx::query!` or `sqlx::query()` macros are prohibited inside application and service crates (such as `storyteller-web`). All MySQL queries belong exclusively in the `mysql_queries` crate (`crates/schema/database/mysql_queries/`) `[.claude/rules/code-style.md:10-14]()`.
- Enum `Display` and `Debug` implementations must use the `impl_enum_display_and_debug_using_to_str!` macro rather than `derive_more::Display` to maintain IDE compatibility `[.claude/rules/code-style.md:15]()`.
- Optional fields adopt the `maybe_` prefix (e.g., `maybe_creator_user_token`, `maybe_prompt_token`) `[.claude/rules/code-style.md:16]()`.
- When implementing `fmt::Display` for error types, the standard pattern is `write!(f, "{:?}", self)` `[.claude/rules/code-style.md:17]()`.

Sources: `[.claude/rules/code-style.md:3-18]()`

---

## File Layout and Ordering

Files are organized in a top-to-bottom "newspaper" reading order, putting the most critical information first and allowing readers to drill down into implementation details.

### Ordering within a Source File
1. **Constants** placed at the top immediately following imports `[.claude/rules/code-style.md:27]()`.
2. **The primary public type** (main struct or enum) defined by the file `[.claude/rules/code-style.md:28-29]()`.
3. **Supporting/subordinate types** (sub-structs, helper enums, serialization DTOs) `[.claude/rules/code-style.md:30-32]()`.
4. **API types** ordered as Request, then Response (success), then Error `[.claude/rules/code-style.md:33]()`.
5. **`impl` blocks** following their corresponding type definitions `[.claude/rules/code-style.md:34]()`.

### Ordering within an `impl` Block
1. **Constructors** (`new`, `from_*`, `builder`) at the top `[.claude/rules/code-style.md:38]()`.
2. **Public methods** representing primary entry points `[.claude/rules/code-style.md:39]()`.
3. **Private helper methods** positioned such that meaty helpers appear above leaf helpers, and callers appear above callees to facilitate top-to-bottom reading `[.claude/rules/code-style.md:40-44]()`.

### Ordering within Test Modules
1. **Imports** `[.claude/rules/code-style.md:51]()`
2. **Constants** (test IDs, URLs, fixtures) `[.claude/rules/code-style.md:52]()`
3. **Test functions** or sub-modules grouped by category (`mod pricing_tests { ... }`) `[.claude/rules/code-style.md:53-56]()`
4. **Helper functions** (builders, pipeline runners, assertions) placed at the bottom `[.claude/rules/code-style.md:54]()`

Sources: `[.claude/rules/code-style.md:19-60]()`

---

## Naming Conventions & Identifiers

Consistent symbol naming is enforced across the workspace:
- **Handler functions**: `{verb}_{noun}_handler` (e.g., `get_health_check_handler`, `login_handler`) `[.claude/rules/code-style.md:63]()`.
- **Error enums**: `{Feature}Error` (e.g., `FalWebhookError`, `HealthCheckError`) `[.claude/rules/code-style.md:64]()`.
- **Request/response structs**: `{Action}Request`, `{Action}Response`, `{Action}SuccessResponse` `[.claude/rules/code-style.md:65]()`.
- **Path parameters**: `{Action}PathInfo` `[.claude/rules/code-style.md:66]()`.
- **Builder structs**: `{Thing}Builder` containing `set_` prefixed setters and a `build()` method `[.claude/rules/code-style.md:67]()`.

Sources: `[.claude/rules/code-style.md:61-68]()`

---

## Import Grouping & Aliasing

Imports follow structured ordering and disambiguation practices:
- Group imports in order: standard library, external crates, internal workspace crates, and local `crate::` imports `[.claude/rules/code-style.md:71]()`.
- Prefer `use` imports over inline fully-qualified paths, except for genuine one-off references or name collisions with prelude types (`Result`, `Option`, `Error`) `[.claude/rules/code-style.md:72-75]()`.
- Use specific imports over wildcards, except in `api_doc.rs` and test modules `[.claude/rules/code-style.md:76]()`.
- When two crates export conflicting type names, disambiguate using descriptive crate-suffix aliases:
  ```rust
  use enums::public::CommonResolution as CommonResolutionEnum;
  use artcraft_router::public::CommonResolution as CommonResolutionRouter;
  ```
  `[.claude/rules/code-style.md:77-80]()`

Sources: `[.claude/rules/code-style.md:69-81]()`

---

## HTTP Handlers & API Definitions

Actix-web HTTP handlers in `storyteller_web` adhere to a strict structural flow and error-handling hierarchy.

### Handler Structure
1. Request and response types annotated with `#[derive(Deserialize/Serialize, ToSchema)]` `[.claude/rules/api-conventions.md:7]()`.
2. Error enums implementing `ResponseError`, `Display`, `Serialize`, and `ToSchema` `[.claude/rules/api-conventions.md:8]()`.
3. Handler functions annotated with `#[utoipa::path(...)]` for OpenAPI documentation generation `[.claude/rules/api-conventions.md:9]()`.
4. Handlers return `Result<Json<Response>, ErrorType>`. Use `Result<HttpResponse, ErrorType>` only when manual headers or cookies must be set `[.claude/rules/api-conventions.md:10]()`.

### Error Types & Session Helpers
- Use `CommonWebError` for simple handlers requiring standard HTTP error codes `[.claude/rules/api-conventions.md:14]()`.
- Use custom error enums for endpoint-specific variants (e.g., `LoginErrorType::InvalidCredentials`) `[.claude/rules/api-conners.md:15]()`.
- Error response bodies must serialize `success: false`, `error_code`, and `error_code_str` `[.claude/rules/api-conventions.md:18]()`.
- Session helpers located in `storyteller_web` under `http_server/web_utils/user_session/` accept a generic `mysql_executor: E` (`sqlx::Executor`) `[.claude/rules/api-conventions.md:22-23]`. Prefer passing an open connection (`&mut *conn`) to avoid pool pressure and timeouts `[.claude/rules/api-conventions.md:30-33]()`.
- Shared API request/response contracts reside in `artcraft_api_defs` (`crates/api_clients/artcraft/artcraft_api_defs/`) `[.claude/rules/api-conventions.md:37]()`.

```mermaid
graph TD
  Req["Incoming HttpRequest"] --> Handler["storyteller_web Handler"]
  Handler --> Auth["user_session::require_user_session(req, checker, &mut conn)"]
  Auth --> Res["Result<Json<Response>, CommonWebError>"]
  Res --> Doc["utoipa OpenAPI Spec"]
```
*Figure 1: Actix-Web Request Handling Pipeline bridging Natural Language definitions to code entities.*

Sources: `[.claude/rules/api-conventions.md:1-40]()`

---

## Database Enums & Primary Key Tokens

Database-backed enums and Stripe-like primary key tokens follow rigid serialization and layout constraints.

### Database-Backed Enums
- Located in `crates/schema/public/enums/src/by_table/{table_name}/` `[.claude/rules/api-conventions.md:43]()`.
- Require manual `to_str()` and `from_str()` implementations combined with `impl_enum_display_and_debug_using_to_str!` and `impl_mysql_enum_coders!` macros `[.claude/rules/api-conventions.md:44-45]()`.
- New values can be appended, but existing values must never be altered without a database migration strategy `[.claude/rules/api-conventions.md:47]()`.
- To prevent breaking older Tauri desktop client versions reading responses over IPC, APIs consume unknown variants via an `Unknown(String)` catch-all variant `[.claude/rules/api-conventions.md:48-50]()`.

### Primary Key Tokens
- Located in `crates/schema/public/tokens/src/tokens/` `[.claude/rules/api-conventions.md:54]()`.
- Implemented as opaque `String` wrappers bearing Stripe-like prefixes (e.g., `user_`, `mf_`) using `impl_string_token!`, `impl_mysql_token_from_row!`, and `impl_crockford_generator!` macros `[.claude/rules/api-conventions.md:55-56]()`.

```mermaid
graph TD
  TableName["MySQL Table Schema"] --> EnumFiles["crates/schema/public/enums/src/by_table/{table_name}"]
  EnumFiles --> Macros["impl_mysql_enum_coders! & impl_enum_display_and_debug_using_to_str!"]
  TokenDef["Opaque ID String"] --> TokenMacros["crates/schema/public/tokens/src/tokens/ -> impl_string_token!"]
```
*Figure 2: Schema Entity Mapping for database-backed enums and prefixed primary key tokens.*

Sources: `[.claude/rules/api-conventions.md:41-56]()`

---

## Static Analysis & Linting Constraints (`Cranky.toml`)

Codebase quality and safety are enforced via `cargo-cranky` configurations. The lint configuration explicitly denies unsafe code patterns and performance pitfalls:
- `unsafe_code` `[Cranky.toml:7]()`
- `clippy::borrow_interior_mutable_const` `[Cranky.toml:10]()`
- `clippy::as_ptr_cast_mut`, `clippy::borrow_as_ptr`, `clippy::borrow_deref_ref` `[Cranky.toml:17-19]()`
- `clippy::await_holding_lock` `[Cranky.toml:22]()`
- `clippy::cmp_owned`, `clippy::useless_vec`, `clippy::format_in_format_args` `[Cranky.toml:25-27]()`
- `clippy::clone_on_copy`, `clippy::option_option`, `clippy::zero_sized_map_values` `[Cranky.toml:33-35]()`
- `non_fmt_panics`, `unused_imports`, `unused_mut`, `unused_parens`, `unused_variables` `[Cranky.toml:48-52]()`

Sources: `[Cranky.toml:1-70]()`

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/testing.md](.claude/rules/testing.md)
- [artcraft-native/src/prompt_box/ui_tests.rs](artcraft-native/src/prompt_box/ui_tests.rs)

</details>



This page documents the testing strategy, layout conventions, compilation rules, database fixture guards, parallel vs. serial execution patterns, provider stubbing, shared test utilities, and frontend testing setups for ArtCraft.

## 1. Test Layout and Coding Conventions

In Rust crates across the ArtCraft repository, tests are co-located with implementation code under `#[cfg(test)] mod tests { ... }` blocks positioned at the bottom of source files [/.claude/rules/testing.md:32-35](). 

To maintain clean and readable codebases, test files must adhere to a strict internal ordering where test cases appear before helper functions [/.claude/rules/testing.md:40-43](). Within a `mod tests` block or sub-module, the structure is organized as follows:
1. **Imports**: Placed at the top [/.claude/rules/testing.md:47](). Test fixtures and constants must be imported explicitly via `use` statements rather than using inline fully-qualified paths [/.claude/rules/testing.md:62-66]().
2. **Constants**: Test data IDs, sample URLs, and configuration constants [/.claude/rules/testing.md:48]().
3. **Test Functions**: Annotated with `#[test]` or `#[tokio::test]`, grouped logically into sub-modules by category (e.g., `mod pricing_tests`, `mod resolution_tests`) [/.claude/rules/testing.md:33, 49](). Sub-modules are created only when containing 2 or more tests [/.claude/rules/testing.md:34]().
4. **Helper Functions**: Builders, assertions, and pipeline runners placed at the very bottom of the module [/.claude/rules/testing.md:50]().

```mermaid
graph TD
    File["Source File (.rs)"] --> Impl["Implementation Code"]
    File --> TestMod["#[cfg(test)] mod tests"]
    TestMod --> Imports["1. Imports & Constants"]
    TestMod --> Tests["2. Test Functions #[test] / #[tokio::test]"]
    TestMod --> Helpers["3. Helper Functions & Builders"]

    subgraph "Test Categorization"
        Tests --> Cat1["mod pricing_tests"]
        Tests --> Cat2["mod resolution_tests"]
    end
```
*Figure 1: Internal file layout and module organization for Rust test suites.*

Sources: [/.claude/rules/testing.md:30-69]()

## 2. Compilation and `SQLX_OFFLINE` Configuration

Certain crates in the workspace (such as `storyteller-web` and `mysql_queries`) rely on SQLx compile-time query checking [/.claude/rules/testing.md:27](). When building or testing in environments without a live database instance, compilation requires offline mode metadata [/.claude/rules/testing.md:26-27]().

- **Standard Tests**: Run standard unit tests using `cargo test -p {crate_name}` [/.claude/rules/testing.md:25]().
- **Offline Compilation**: For crates dependent on database query verification, prepend `SQLX_OFFLINE=true`:
  ```bash
  SQLX_OFFLINE=true cargo test -p storyteller-web
  ```
- **Fast Compilation Checks**: Use `cargo check -p {crate_name}` to verify syntax and types quickly without executing test suites [/.claude/rules/testing.md:28]().

```mermaid
graph LR
    Dev["Developer Workstation"] -->|cargo test -p| Target["Crate Test Runner"]
    Target -->|Requires Query Data| SQLX["SQLX_OFFLINE=true"]
    SQLX --> Compile["Successful Compilation & Test Run"]
```
*Figure 2: Compilation flow using SQLX offline query metadata.*

Sources: [/.claude/rules/testing.md:23-29]()

## 3. Database Fixtures and Guard Rules

Live database tests live in-crate (for example, `storyteller-web`'s omni-generation pricing tests) and integrate with the `mysql_testing` crate (`crates/schema/database/mysql_testing`) [/.claude/rules/testing.md:3-7](). These handle guarded connection pools, automated schema setup, and account, session, and wallet fixtures [/.claude/rules/testing.md:6-7]().

### Guard Rails and Safety Checks
To prevent accidental data corruption or execution against production databases, strict guard rules are enforced:
- **Environment Variable**: Database tests connect exclusively via `ARTCRAFT_TEST_DATABASE_URL` (defaulting to `mysql://root:@localhost:3306/artcraft_test`) [/.claude/rules/testing.md:12-14]().
- **Guard Panics**: The guard mechanism immediately panics if:
  - The target database name does not contain the substring `"test"` [/.claude/rules/testing.md:13-14]().
  - The database name is literally `storyteller` or `artcraft` [/.claude/rules/testing.md:14]().
  - The connection targets a known cloud host pattern [/.claude/rules/testing.md:14-15]().
- **Opt-Out Switch**: Environments lacking a local MySQL instance can skip database tests entirely by passing [/.claude/rules/testing.md:9-11]:
  ```bash
  SQLX_OFFLINE=true cargo test -p storyteller-web --features skip_database_tests
  ```

Sources: [/.claude/rules/testing.md:1-22]()

## 4. Concurrency, Parallelism, and Serial Test Locks

Database-backed tests run in **parallel** by default [/.claude/rules/testing.md:16](). Each test isolates its state by provisioning its own unique users, wallets, and database rows [/.claude/rules/testing.md:16-17](). Schema setup is synchronized across test threads using a MySQL named lock to ensure safe single-flight initialization [/.claude/rules/testing.md:17]().

When a test must mutate shared or global state that cannot be safely isolated per-row, it explicitly acquires a serial execution lock [/.claude/rules/testing.md:17-19]().

```rust
mysql_testing::serial::acquire_serial_test_lock().await;
```
*Reference: [/.claude/rules/testing.md:18-19]()*

Sources: [/.claude/rules/testing.md:16-19]()

## 5. Provider Stubbing and Network Isolation

Integration tests and backend service tests must never communicate with live external AI providers [/.claude/rules/testing.md:20-21](). 

- **Kinovi Stubbing**: The test harness stubs external provider services such as Kinovi by spinning up an in-process HTTP mock server [/.claude/rules/testing.md:20-21]().
- **Endpoint Overrides**: Provider endpoints are redirected to the local test server via environment variables:
  ```env
  KINOVI_CUSTOM_API_HOST=http://127.0.0.1:...
  KINOVI_CUSTOM_CDN_HOST=http://127.0.0.1:...
  ```
  *(See [/.claude/rules/testing.md:20-22]())*

Sources: [/.claude/rules/testing.md:20-22]()

## 6. Crates/Testing (`test_data` and `test_utils`)

Shared testing helpers, mock payloads, and standard test fixtures are organized within dedicated testing crates under `crates/testing`. 
- **`test_data`**: Supplies reusable static test assets such as reference image URLs (`JUNO_AT_LAKE_IMAGE_URL`), sample prompt strings, and mock metadata structures [/.claude/rules/testing.md:64-66]().
- **`test_utils`**: Provides shared assertions, HTTP server harnesses, and database pool management utilities used across multiple client and server crates.

Sources: [/.claude/rules/testing.md:62-69]()

## 7. Frontend UI and Component Testing

Artircraft utilizes dual UI testing strategies across its native and web frontend stacks:

### Headless egui Testing (`egui_kittest`)
For the pure-Rust native client (`artcraft-native`), UI components such as the prompt box (`artcraft-native/src/prompt_box/ui_tests.rs`) are tested headlessly using `egui_kittest` [/[artcraft-native/src/prompt_box/ui_tests.rs:1-6]()]. 
- The test harness (`Harness`) initializes a headless egui context, installs fonts, renders widget props, and simulates user input (such as typing, clicking, and keypresses) [/[artcraft-native/src/prompt_box/ui_tests.rs:32-64]()].
- Unit tests validate core behaviors including generation gating, Enter-to-generate rules, aspect ratio pickers, `@`-mention popups, and clear actions [/[artcraft-native/src/prompt_box/ui_tests.rs:70-144]()].

```mermaid
graph TD
    TestFn["#[test] generate_needs_a_prompt()"] --> Harness["Harness::builder().build_ui_state()"]
    Harness --> Show["show(ui, prompt, refs, state, props, cache, slots)"]
    Show --> UserInput["harness.get_by_label('Generate').click()"]
    UserInput --> Assert["assert!(harness.state().actions.is_empty())"]
```
*Figure 3: Headless UI test execution flow using `egui_kittest`.*

### Frontend JavaScript/TypeScript Setups
The web frontend workspace (`frontend/`) utilizes Jest and Vitest setups to test React component rendering, Zustand state stores, and Tauri API/event bridges. These tests run within the Nx build pipeline to verify frontend interaction logic prior to desktop packaging.

Sources: [artcraft-native/src/prompt_box/ui_tests.rs:1-144]()

---

# Page: CI/CD & Desktop Releases

# CI/CD & Desktop Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/artcraft-macos-publish.yml](.github/workflows/artcraft-macos-publish.yml)
- [.github/workflows/artcraft-windows-publish.yml](.github/workflows/artcraft-windows-publish.yml)
- [.github/workflows/sonarcloud.yml](.github/workflows/sonarcloud.yml)

</details>



This page documents the continuous integration and delivery (CI/CD) pipelines implemented for the ArtCraft codebase. It details the GitHub Actions workflows responsible for compiling universal macOS desktop binaries with code signing, publishing Windows desktop releases via Tauri, running static code quality analysis via SonarCloud, and managing version bumping and artifact destinations.

---

## 1. GitHub Actions: macOS Universal Build & Code Signing

The macOS publishing pipeline is defined in [.github/workflows/artcraft-macos-publish.yml]() and executes on pushes to release branches (`release`, `artcraft-release`, and `artcraft-macos`) [.github/workflows/artcraft-macos-publish.yml:1-9](). 

### Build Strategy & Configuration
The job runs on the high-performance `macos-latest-xlarge` runner [.github/workflows/artcraft-macos-publish.yml:22-30](). It configures a stable Rust toolchain targeting both Apple Silicon (`aarch64-apple-darwin`) and Intel (`x86_64-apple-darwin`) to produce a universal binary [.github/workflows/artcraft-macos-publish.yml:39-42](). Prior to building, it swaps the active Tauri configuration with the macOS-specific variant located at `crates/desktop/artcraft/tauri-mac.conf.json` [.github/workflows/artcraft-macos-publish.yml:50-56]().

### Certificate Import and Keychain Setup
For code signing, the workflow decodes a base64-encoded Apple Developer certificate (`APPLE_CERTIFICATE`), creates a temporary build keychain (`build.keychain`), unlocks it, and imports the `.p12` certificate with associated passwords [.github/workflows/artcraft-macos-publish.yml:77-126](). It configures key partition lists to permit `codesign` access without user prompts [.github/workflows/artcraft-macos-publish.yml:135-136]().

**macOS Universal Build & Code Signing Flow**
```mermaid
graph TD
    subgraph "GitHub Actions Runner"
        A["Push to release branch"] --> B["Checkout Source Code"]
        B --> C["Setup Node & Stable Rust toolchain"]
        C --> D["Target: aarch64-apple-darwin, x86_64-apple-darwin"]
        D --> E["Copy tauri-mac.conf.json to tauri.conf.json"]
        E --> F["Install Frontend Workspace Deps (npm ci)"]
        F --> G["Decode APPLE_CERTIFICATE & Create build.keychain"]
        G --> H["Import p12 into Keychain & Set Partition List"]
        H --> I["Execute Tauri Universal Build"]
    end
    
    I --> J[("GitHub Release Artifacts")]
```
**Sources:** [.github/workflows/artcraft-macos-publish.yml:1-155]()

---

## 2. GitHub Actions: Windows Desktop Publish

The Windows build pipeline is defined in [.github/workflows/artcraft-windows-publish.yml]() and targets the `windows-latest` runner [.github/workflows/artcraft-windows-publish.yml:1-25]().

### Dependency Installation & Frontend Pre-Building
Windows builds require native build utilities installed via Chocolatey, including `cmake`, `strawberryperl`, `pkgconfiglite`, `llvm`, and `nasm` [.github/workflows/artcraft-windows-publish.yml:32-39](). 

To optimize performance and avoid Tauri-specific frontend build bottlenecks, the frontend is pre-built using Nx with an increased Node.js memory limit (`--max-old-space-size=8192`) before invoking the Tauri CLI [.github/workflows/artcraft-windows-publish.yml:65-79]():

1. Installs frontend dependencies via `npm ci` [.github/workflows/artcraft-windows-publish.yml:54]().
2. Executes `npx nx run artcraft:build` [.github/workflows/artcraft-windows-publish.yml:75]().
3. Modifies `tauri.conf.json` dynamically via PowerShell to set `beforeBuildCommand = ""` since the frontend artifact is already generated [.github/workflows/artcraft-windows-publish.yml:83-91]().

### Tauri Action Execution
The publishing step uses `tauri-apps/tauri-action@v0` with `SQLX_OFFLINE: true` to leverage the SQLite query cache and forces static C-runtime linking via `RUSTFLAGS="-C target-feature=+crt-static"` [.github/workflows/artcraft-windows-publish.yml:92-99]().

**Windows Build and Publish Pipeline**
```mermaid
graph TD
    subgraph "Windows Runner Workflow"
        W1["Checkout Source & Setup Rust"] --> W2["Install Chokeport/Wreq Dependencies"]
        W2 --> W3["Install Node & Run npm ci"]
        W3 --> W4["Pre-build Frontend: npx nx run artcraft:build"]
        W4 --> W5["Modify tauri.conf.json: beforeBuildCommand = empty"]
        W5 --> W6["Run tauri-apps/tauri-action@v0"]
    end
    
    W6 --> W7["Set SQLX_OFFLINE=true & RUSTFLAGS=crt-static"]
    W7 --> W8[("Upload MSI/EXE to GitHub Release")]
```
**Sources:** [.github/workflows/artcraft-windows-publish.yml:1-107]()

---

## 3. Code Quality Analysis: SonarCloud

Static code analysis and code coverage reporting are integrated via SonarCloud, configured in [.github/workflows/sonarcloud.yml]().

### Workflow Execution
- **Triggers**: Executes on pushes to `main` and pull requests (`opened`, `synchronize`, `reopened`) [.github/workflows/sonarcloud.yml:3-7]().
- **Concurrency**: Automatically cancels in-progress analysis runs for pull requests when newer commits are synchronized, while preserving runs on `main` to ensure coverage metrics are accurately published [.github/workflows/sonarcloud.yml:12-15]().
- **Reusable Action**: Delegates execution to the organization-wide workflow at `storytold/craft-common-actions/.github/workflows/sonarcloud.yml@main` using inherited secrets [.github/workflows/sonarcloud.yml:18-21]().

**SonarCloud CI Integration Flow**
```mermaid
graph LR
    subgraph "GitHub Trigger"
        S1["Push to main / PR Event"] --> S2["concurrency check: cancel-in-progress if PR"]
    end
    
    S2 --> S3["Call Reusable Workflow: craft-common-actions/.github/workflows/sonarcloud.yml"]
    S3 --> S4[("SonarCloud Dashboard")]
```
**Sources:** [.github/workflows/sonarcloud.yml:1-21]()

---

## 4. Release Branching, Version Bumping & Artifact Destinations

ArtCraft utilizes dedicated release branches to automate distribution. The versioning mechanism relies on tag replacement patterns within the GitHub Actions workflows.

### Version Replacement and Draft Releases
Tauri actions automatically replace the `__VERSION__` placeholder in tag configurations with the semantic version declared in Cargo/Tauri manifests (e.g., `artcraft-v__VERSION__`) [.github/workflows/artcraft-windows-publish.yml:102](). Releases are generated as drafts (`releaseDraft: true`) with standard distribution templates attached [.github/workflows/artcraft-windows-publish.yml:105]().

### Build Artifact Summary Table
| Artifact Type | Workflow Source | Destination | Naming / Tagging Convention |
| :--- | :--- | :--- | :--- |
| **macOS Universal App** | `artcraft-macos-publish.yml` | GitHub Releases | `artcraft-vX.Y.Z` (Universal Apple Silicon / Intel) |
| **Windows Desktop Installer** | `artcraft-windows-publish.yml` | GitHub Releases | `artcraft-vX.Y.Z` (`.msi` / `.exe`) |
| **Code Quality Metrics** | `sonarcloud.yml` | SonarCloud Portal | Branch/PR specific scan results |

**Sources:** [.github/workflows/artcraft-macos-publish.yml:1-155](), [.github/workflows/artcraft-windows-publish.yml:1-107](), [.github/workflows/sonarcloud.yml:1-21]()

---

# Page: Dependency & Build Management

# Dependency & Build Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coderabbit.yaml](.coderabbit.yaml)
- [.config/hakari.toml](.config/hakari.toml)
- [.gitattributes](.gitattributes)
- [.github/dependabot.yml](.github/dependabot.yml)
- [LICENSE-APACHE](LICENSE-APACHE)
- [LICENSE-MIT](LICENSE-MIT)

</details>



### Purpose and Scope
This page details the dependency resolution, workspace build acceleration, automated maintenance, repository metadata handling, and licensing frameworks used across the ArtCraft codebase. It covers configuration files and strategies implemented via `cargo-hakari`, Dependabot, CodeRabbit, `.gitattributes`, and dual MIT/Apache licensing structures.

---

### 1. Workspace Build Acceleration (`cargo-hakari`)

ArtCraft utilizes `cargo-hakari` to manage workspace-level dependency unification and accelerate compilation times across multiple target platforms. By generating a workspace-hack crate, duplicate dependency compilation across divergent feature sets in sub-crates is minimized.

The build acceleration configuration is defined in `.config/hakari.toml` [/.config/hakari.toml:1-14]():
* **Hakari Package**: Declared as `workspace-build-acceleration` [/.config/hakari.toml:1]().
* **Resolver**: Uses Cargo resolver version `1` [/.config/hakari.toml:3]().
* **Dependency Format**: Version `4` with `workspace-dotted` line style [/.config/hakari.toml:5-6]().
* **Target Platforms**: Explicitly tracks Linux, macOS, and Windows targets to ensure cross-compilation feature unification [/.config/hakari.toml:8-12]():
  * `x86_64-unknown-linux-gnu`
  * `x86_64-apple-darwin`
  * `x86_64-pc-windows-msvc`
* **Exact Versions**: Enforced via `exact-versions = true` [/.config/hakari.toml:14]().

```mermaid
graph TD
    A["HakariConfig"] -->|Reads| B[".config/hakari.toml"]
    B -->|Configures| C["workspace-build-acceleration"]
    C -->|Unifies Dependencies| D["x86_64-unknown-linux-gnu"]
    C -->|Unifies Dependencies| E["x86_64-apple-darwin"]
    C -->|Unifies Dependencies| F["x86_64-pc-windows-msvc"]
```
*Title: Workspace Hakari Build Flow & Platforms*  
Sources: `[.config/hakari.toml:1-14]()`

---

### 2. Automated Dependency Management (`Dependabot`)

Automated dependency updates are configured through GitHub Actions and Dependabot to maintain security patches and feature updates for both Rust crates and GitHub Actions workflows.

The configuration resides in `.github/dependabot.yml` [/.github/dependabot.yml:1-30]() and establishes:
* **Cargo Ecosystem**: Scans the root directory daily at `06:00 America/New_York` [/.github/dependabot.yml:4-9]().
* **Dependency Grouping**: Consolidates all cargo dependency updates into a single PR (`cargo-dependencies`) using wildcard patterns to reduce noise [/.github/dependabot.yml:10-14]().
* **Commit Message Prefix**: Standardizes PR commit messages under `chore(deps)` [/.github/dependabot.yml:15-16]().
* **GitHub Actions Ecosystem**: Scans workflows daily at `06:00 America/New_York`, grouping updates under the `actions` group with `ci(deps)` commit prefix [/.github/dependabot.yml:18-30]().

| Ecosystem | Directory | Schedule | Group Name | Commit Prefix |
| :--- | :--- | :--- | :--- | :--- |
| `cargo` | `/` | Daily @ 06:00 EST | `cargo-dependencies` | `chore(deps)` |
| `github-actions` | `/` | Daily @ 06:00 EST | `actions` | `ci(deps)` |

Sources: `[.github/dependabot.yml:1-30]()`

---

### 3. AI Code Review Configuration (`CodeRabbit`)

Code review automation is governed by CodeRabbit integration rules. To prevent redundant noise on automated dependency upgrades, Dependabot pull requests are explicitly excluded from code reviews.

The review configuration is located in `.coderabbit.yaml` [/.coderabbit.yaml:1-6]():
* **Auto Review**: Enabled under `reviews.auto_review` [/.coderabbit.yaml:2-3]().
* **Ignored Usernames**: Automatically filters out `dependabot[bot]` to delegate validation strictly to CI checks [/.coderabbit.yaml:5-6]().

```mermaid
graph TD
    A["Dependabot"] -->|.github/dependabot.yml| B["PullRequest"]
    B -->|CodeRabbit| C[".coderabbit.yaml"]
    C -->|Check Username| D["dependabot[bot]"]
    D -->|Match Ignored| E["SkipReview"]
    D -->|No Match| F["ExecuteReview"]
```
*Title: Code Review Pipeline & Dependabot Bypass*  
Sources: `[.coderabbit.yaml:1-6]()`

---

### 4. Repository Metadata & Language Statistics (`.gitattributes`)

To ensure GitHub's language statistics accurately reflect primary source files rather than vendored datasets, third-party codebases, test fixtures, or sqlite packages, `.gitattributes` marks specific paths as vendored.

The vendoring rules are defined in `.gitattributes` [/.gitattributes:1-6]():
* `old_code/trumpet-trumped.com/dictionary/cmudict-0.7b` [/.gitattributes:3]()
* `old_code/voder-vocodes-1.0/frontends/admin/node_modules/**` [/.gitattributes:4]()
* `test_data/html_scraping/**` [/.gitattributes:5]()
* `windows/sqlite/**` [/.gitattributes:6]()

Each path utilizes the `linguist-vendored` attribute to exclude them from repository composition metrics.

Sources: `[.gitattributes:1-6]()`

---

### 5. Licensing & Attribution

ArtCraft is distributed under a dual-licensing model allowing users to select between the MIT License and the Apache License 2.0.

* **MIT License**: Governed by `LICENSE-MIT` [LICENSE-MIT:1-21](), granting permission free of charge to deal in the software without restriction, subject to inclusion of copyright and permission notices. Copyright is held by the ArtCraft Team and contributors [LICENSE-MIT:3]().
* **Apache License 2.0**: Governed by `LICENSE-APACHE` [LICENSE-APACHE:1-126](), defining terms for copyright and patent grants, redistribution conditions, and mandatory NOTICE file inclusion [LICENSE-APACHE:1-126]().

Sources: `[LICENSE-MIT:1-22]`, `[LICENSE-APACHE:1-126]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/api-conventions.md](.claude/rules/api-conventions.md)
- [.claude/rules/code-style.md](.claude/rules/code-style.md)

</details>



This wiki page defines the high-level codebase-specific terms, domain concepts, and architectural vocabulary used across the ArtCraft repository. ArtCraft is organized as a multi-crate Rust workspace paired with an Nx/React frontend and a pure-Rust native app, communicating with a hosted backend.

Sources: [.claude/rules/api-conventions.md:1-56](), [.claude/rules/code-style.md:1-92]()

---

## Product & Platform Concepts

Product and platform concepts describe user-facing capabilities, asset generation pipelines, and external model integrations. Key terms include the crafting workflow (guiding AI generation via 3D scene blocking and 2D composition rather than raw text alone), media classes (categorizing generated images, videos, and audio), provider priority, and bring-your-own (BYO) account configurations.

For a detailed breakdown of user-visible features, model lists, and the omni API, see [Glossary: Product & Platform Concepts](#7.1).

"Product Concept Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Database-Backed Enums"]
        B["API Type Definitions"]
    end

    subgraph "Code Entity Space"
        A --> C["impl_mysql_enum_coders!"]
        B --> D["artcraft_api_defs"]
    end
```
Sources: [.claude/rules/api-conventions.md:41-50]()

---

## API, Data, and Tooling

The API, data, and tooling layer encompasses database-backed enums, Stripe-like prefixed primary key tokens, offline data compilation (`SQLX_OFFLINE`), workspace build optimization (`workspace-hack`), and shared API contract definitions (`artcraft_api_defs`). These components ensure type safety, efficient compilation, and consistent wire formats across Tauri desktop clients, pure-Rust native apps, and web endpoints.

For details on data layers, token structures, and build tooling, see [Glossary: API, Data, and Tooling](#7.2).

"API and Data Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Primary Key Tokens"]
        B["MySQL Queries"]
    end

    subgraph "Code Entity Space"
        A --> C["impl_string_token!"]
        B --> D["mysql_queries"]
    end
```
Sources: [.claude/rules/api-conventions.md:52-56](), [.claude/rules/code-style.md:10-14]()

---

## Editors and Frontend Architecture

Frontend architecture terms cover the Tauri desktop shell (`crates/desktop/artcraft`), the Nx/React frontend (`frontend/`), and the pure-Rust egui native client (`artcraft-native/`). Core concepts include 3D scene blocking (`pagescene`), 2D canvas composition (`pagedraw`), moodboards, promptbox decks, lightboxes, gallery caches, feed stores, and IPC bridges via Tauri commands and events.

For a deep dive into the frontend state management, editor components, and egui shell, see [Glossary: Editors and Frontend Architecture](#7.3).

Sources: [.claude/rules/code-style.md:87-92]()

---

## Glossary Index

| Sub-Glossary | Focus Areas | Implementation / Reference |
|:---|:---|:---|
| **[Glossary: Product & Platform Concepts](#7.1)** | Crafting workflows, media classes, model lists, BYO accounts, omni API. | [.claude/rules/api-conventions.md:41-50]() |
| **[Glossary: API, Data, and Tooling](#7.2)** | Prefixed tokens, database-backed enums, `SQLX_OFFLINE`, `artcraft_api_defs`. | [.claude/rules/api-conventions.md:41-56]() |
| **[Glossary: Editors and Frontend Architecture](#7.3)** | Tauri IPC, `pagescene`, `pagedraw`, promptbox deck, egui shell. | [.claude/rules/code-style.md:87-92]() |

Sources: [.claude/rules/api-conventions.md:41-56](), [.claude/rules/code-style.md:87-92]()

---

# Page: Glossary: Product & Platform Concepts

# Glossary: Product & Platform Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [_docs/artcraft_omni_api.md](_docs/artcraft_omni_api.md)

</details>



This page defines the high-level product concepts, user-visible features, and platform infrastructure of the ArtCraft platform. It bridges the gap between natural language descriptions used by artists and the technical entities implemented in the Rust backend, Tauri desktop core, and React/TypeScript frontend.

---

## 1. Crafting & Workflow Concepts

ArtCraft distinguishes between simple "prompting" and "crafting." Crafting involves multi-step workflows where users maintain explicit control over consistency, depth, composition, and object placement using specialized visual tools [README.md:30-30]().

### Core Crafting Workflows
*   **Image to Location**: Establishing single-location consistency by placing virtual actors into physical environments and planning multiple shots in the same room [README.md:38-38]().
*   **3D Image Compositing**: Layering backdrops, foregrounds, and props in 3D to build compositions with spatial depth [README.md:39-39]().
*   **2D Image Compositing**: Composing a scene with image layers, background removal, and integrated drawing tools [README.md:40-40]().
*   **Image to 3D Mesh**: Converting a 2D image into a 3D object that can be positioned, rotated, and framed precisely [README.md:41-41]().
*   **Character Posing & Identity Transfer**: Posing characters using mannequins as 3D control nets to guide character placement and pose before generation [README.md:42-42](), [README.md:44-44]().
*   **Scene Blocking with Kitbashing**: Combining 3D asset kits to control camera angles, object placement, and depth [README.md:43-43]().
*   **Background Removal**: Isolating subjects to use as props, layers, or backdrops in 2D and 3D scenes [README.md:45-45]().
*   **Mixed Asset Crafting**: Combining image cutouts, worlds, and 3D meshes into a single cohesive scene [README.md:46-46]().

### Technical Entity Mapping: Crafting to Code
The following diagram maps user-visible crafting actions to underlying frontend state stores and backend inference job structures.

**Diagram: Crafting Action to Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Make3DWorld"]
        B["RemoveBackground"]
        C["PoseCharacter"]
        D["GenerateVideo"]
    end

    subgraph "FrontendCodeSpace"
        A1["useImageTo3DWorldStore"]
        B1["useRemoveBackgroundStore"]
        C1["SceneState"]
        D1["usePromptVideoStore"]
    end

    subgraph "BackendCodeSpace"
        A2["InferenceJobType::Hunyuan3D"]
        B2["InferenceJobProductCategory::RemoveBackground"]
        D2["InferenceCategory::ImageToVideo"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1

    A1 -- "invokes" --> A2
    B1 -- "invokes" --> B2
    D1 -- "invokes" --> D2
```
Sources: [README.md:38-46]()

---

## 2. Media & Gallery Concepts

### Media Classes
The system categorizes all generated or uploaded assets into explicit `MediaClasses`. This categorization governs gallery filtering and determines which downstream editors can handle an asset.
*   **Dimensional**: 3D assets, meshes, or virtual worlds.
*   **Visual**: Standard 2D images and MP4 videos.
*   **Audio**: Speech, sound effects, and voice samples.

### Gallery Cache & Virtualization
To ensure the gallery UI maintains high performance, it implements a modular caching and bidirectional virtualization strategy:
*   **Gallery Cache**: Persists `GalleryItem` structures across modal open and close cycles [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:63-72]().
*   **LazyDateGroup**: A virtualization component that mounts and unmounts date-grouped media based on an viewport buffer to stabilize scroll performance [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:134-181]().

### Lightbox
The `LightboxModal` serves as the primary high-resolution viewer, supporting:
*   **Prompt Retrieval**: Debounced fetching of generation metadata via `PromptsApi` when a `mediaId` is activated [frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx:189-215]().
*   **CORS Mitigation**: Appending `?cors=1` query parameters to prevent browser caching of restrictive CORS headers that would otherwise block Canvas or 3D engine texture imports [frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx:136-139]().

Sources: [frontend/libs/components/gallery-modal/src/lib/gallery-modal.tsx:15-216](), [frontend/libs/components/lightbox-modal/src/lib/lightbox-modal.tsx:56-215]()

---

## 3. Platform Infrastructure & Omni API

### Provider Priority & Bring-Your-Own (BYO) Accounts
Users configure preferred AI providers (e.g., OpenAI, Fal, Grok, Bytedance) for specific generation tasks. Providers can be configured using internal credentials or user-provided API keys (BYO accounts) managed via provider settings panes.

### Omni API
The **Omni API** provides an API-key-authenticated interface for programmatic generation, mirroring the desktop application's capabilities [_docs/artcraft_omni_api.md:8-10]().
*   **Authentication**: Authenticates using an `Authorization` header containing an API key prefixed with `artcraft_api_` followed by 40 Crockford-base32 characters [_docs/artcraft_omni_api.md:50-67]().
*   **URL Input Resolution**: Video generation endpoints (`POST /v1/omni_api/generate/video`) accept direct media URLs (`start_frame_image_url`, `reference_video_urls`, etc.). The server downloads, validates, and stores these assets as account media files prior to inference [_docs/artcraft_omni_api.md:12-14]().

**Diagram: Omni API Request Lifecycle**
```mermaid
sequenceDiagram
    participant Client as ProgrammaticClient
    participant Server as OmniApiRouter
    participant Downloader as MediaFetcher
    participant Database as InferenceJobStore

    Client->>Server: POST /v1/omni_api/generate/video (ApiKey, UrlInputs)
    Server->>Server: validate_api_key(AuthorizationHeader)
    alt Invalid Key
        Server-->>Client: Error 401 Unauthorized
    else Valid Key
        Server->>Downloader: fetch_and_store_url_inputs(start_frame_image_url)
        Downloader-->>Server: MediaToken / StoredFile
        Server->>Database: insert_inference_job(idempotency_token)
        Database-->>Server: JobToken
        Server-->>Client: Success (inference_job_token)
    end
```
Sources: [_docs/artcraft_omni_api.md:8-121]()

---

## 4. Model & Creator Metadata

ArtCraft maintains explicit mappings between internal model identifiers, user-facing display names, and their respective creators.

| Model ID (Code) | Display Name | Creator |
| :--- | :--- | :--- |
| `flux_1_dev` | Flux 1 Dev | Black Forest Labs |
| `gpt_image_1p5` | GPT Image 1.5 | OpenAI |
| `kling_2p1_pro` | Kling 2.1 Pro | Kling AI |
| `gemini_25_flash` | Nano Banana | Google |
| `grok_video` | Grok Video | Grok |

### Model Key Normalization
Because backend payloads or external APIs may transmit model keys containing periods (e.g., `kling_1.6_pro`), frontend services apply `normalizeModelKey` to convert them into underscore-delimited formats (e.g., `kling_1_6_pro`) for reliable record lookups in internal model registries [frontend/libs/model-list/src/lib/classes/metadata/ModelMapping.ts:82-83]().

Sources: [frontend/libs/model-list/src/lib/classes/metadata/ModelMapping.ts:7-204]()

---

# Page: Glossary: API, Data, and Tooling

# Glossary: API, Data, and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/api-conventions.md](.claude/rules/api-conventions.md)
- [.config/hakari.toml](.config/hakari.toml)
- [_database/sql/artcraft_migrations/20250708000000_create_tasks_table.sql](_database/sql/artcraft_migrations/20250708000000_create_tasks_table.sql)

</details>



This page defines the technical terminology, data structures, and tooling mechanisms associated with the API layers, persistence, and build infrastructure within the ArtCraft codebase. It covers shared API definitions, database schemas, enums, token wrappers, and workspace-level build configurations.

---

## 1. API Layers & Definitions

### API Definitions (`artcraft_api_defs`)
The `artcraft_api_defs` crate contains shared request and response type contracts used by clients and backend services [.claude/rules/api-conventions.md:37](). Types requiring `ResponseError` implementations remain within web monolith modules due to the Rust orphan rule [.claude/rules/api-conventions.md:38]().

### Router and Client (`artcraft_client` / `artcraft_router`)
The client crates provide structured HTTP routing and request execution abstractions, allowing both the Tauri desktop application and the pure-Rust native app to communicate with remote ArtCraft backend endpoints consistently.

### HTTP Handlers & Error Types
Backend HTTP handlers (built with Actix-web) follow a standardized request/response structure [.claude/rules/api-conventions.md:3-19]().
* **Error Types:** Handlers use `CommonWebError` or custom error enums implementing `ResponseError`, `Display`, and `Serialize` [.claude/rules/api-conventions.md:14-16](). Error response payloads include `success`, `error_code`, and `error_code_str` [.claude/rules/api-conventions.md:18]().
* **Session and Auth Helpers:** Functions such as `require_user_session` and `require_moderator` take a generic `mysql_executor: E` [.claude/rules/api-conventions.md:20-28](). Passing an open connection (`&mut *conn`) is preferred over pool references to avoid connection starvation and pool timeouts [.claude/rules/api-conventions.md:30-33]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        REQ["ActixHttpRequest"]
        HAN["HandlerFunction"]
        CWE["CommonWebError"]
        API["artcraft_api_defs"]
    end

    subgraph "Data Flow"
        REQ --> HAN
        HAN -- "Returns Result" --> CWE
        HAN -- "Uses contracts" --> API
    end
```
**Sources:** [.claude/rules/api-conventions.md:3-40]()

---

## 2. Data Layer & Persistence

### Database-backed Enums
Domain enums are located under `crates/schema/public/enums/src/by_table/{table_name}/` [.claude/rules/api-conventions.md:43]().
* **Implementation:** Require explicit `to_str()` and `from_str()` implementations alongside `impl_enum_display_and_debug_using_to_str!` and `impl_mysql_enum_coders!` macros [.claude/rules/api-conventions.md:44-45]().
* **Versioning:** Existing enum values must remain stable, and APIs should consume variants with an `Unknown(String)` catch-all to ensure backwards compatibility with older Tauri client versions [.claude/rules/api-conventions.md:47-50]().

### Tokens (Primary Keys)
Opaque primary key identifiers located in `crates/schema/public/tokens/src/tokens/` [.claude/rules/api-conventions.md:54]().
* **Structure:** `String` wrappers prefixed similarly to Stripe identifiers (e.g., `user_`, `mf_`) [.claude/rules/api-conventions.md:55]().
* **Macros:** Generated using `impl_string_token!`, `impl_mysql_token_from_row!`, and `impl_crockford_generator!` [.claude/rules/api-conventions.md:56]().

### Task Table (`tasks`)
The local SQLite task queue database manages asynchronous generation jobs via the `tasks` table [_database/sql/artcraft_migrations/20250708000000_create_tasks_table.sql:27-120]().
* **Fields:** Tracks task status (`task_status`), type (`task_type`), model (`model_type`), provider metadata (`provider`, `provider_job_id`), prompt associations (`prompt_token`), completion results, and failure messages [_database/sql/artcraft_migrations/20250708000000_create_tasks_table.sql:32-115]().
* **Migration Integrity:** Migration scripts (e.g., `20250708000000_create_tasks_table.sql`) require strict version increments; failing to update comments or versions can trigger runtime initialization faults [_database/sql/artcraft_migrations/20250708000000_create_tasks_table.sql:3-6]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        SQL["tasks_table.sql"]
        TSK["tasks_sqlite_db"]
        ENUM["by_table_enums"]
        TOK["tokens_module"]
    end

    subgraph "Persistence"
        SQL --> TSK
        ENUM --> TSK
        TOK --> TSK
    end
```
**Sources:** [.claude/rules/api-conventions.md:41-56](), [_database/sql/artcraft_migrations/20250708000000_create_tasks_table.sql:1-120]()

---

## 3. Tooling & Build Infrastructure

### `SQLX_OFFLINE`
An offline compilation mode used by SQLx where database queries are validated against pre-generated JSON metadata files. This enables successful builds and CI/CD pipeline execution without requiring an active live database connection.

### Workspace-Hack (`workspace-build-acceleration`)
Managed via `cargo-hakari` configurations (`.config/hakari.toml`), the `workspace-hack` crate unifies feature flags across workspace dependencies to accelerate parallel compilation times across target platforms (`x86_64-unknown-linux-gnu`, `x86_64-apple-darwin`, `x86_64-pc-windows-msvc`) [.config/hakari.toml:1-12]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        HAK["workspace_hack_toml"]
        CARGO["CargoWorkspace"]
        SQLX["sqlx_offline_data"]
    end

    subgraph "Build Pipeline"
        HAK --> CARGO
        SQLX --> CARGO
    end
```
**Sources:** [.config/hakari.toml:1-14]()

---

# Page: Glossary: Editors and Frontend Architecture

# Glossary: Editors and Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artcraft-native/src/feed/store.rs](artcraft-native/src/feed/store.rs)
- [artcraft-native/src/prompt_box/deck.rs](artcraft-native/src/prompt_box/deck.rs)
- [artcraft-native/src/shell.rs](artcraft-native/src/shell.rs)

</details>



This page defines the technical terms, architectural patterns, and core components governing the ArtCraft editor systems and UI architecture. It covers the reactive state management, the modular Prompt Box ecosystem, the egui shell, the Feed Store, and the integration between native/React frontends and the Tauri/Backend layers.

## 1. Prompt Box Architecture & Reference Deck

The "Prompt Box" is the primary interface for user interaction with AI models across modalities (Image, Video, Audio, 3D). It integrates specialized parameter controls with reference media slots.

### 1.1. Modality-Specific Editors and Deck Actions
Each prompt box variant manages complex state and maps user intent to specific generation requests. The reference deck (`reference_deck`) manages fanned reference assets and keyframe slots `[artcraft-native/src/prompt_box/deck.rs:1-43]()`.

*   **`DeckAction`**: Enumerates operations requested by the reference deck, such as `Upload`, `Library`, `Remove`, `ClearAll`, `ReorderImages`, `Preview`, and `SwapFrames` `[artcraft-native/src/prompt_box/deck.rs:23-43]()`.
*   **`DeckLimits`**: Defines modality constraints like `max_images`, `max_videos`, `max_audios`, and duration limits enforced by selected models `[artcraft-native/src/prompt_box/deck.rs:46-55]()`.

```mermaid
graph TD
    subgraph "Prompt Box & Deck"
        RD["reference_deck()"]
        KC["keyframe_cards()"]
        DA["DeckAction (Upload/Library/Remove)"]
        DL["DeckLimits (max_images/max_videos)"]
    end

    subgraph "Backend / Store"
        Store["promptStore.ts / FeedStore"]
    end

    RD -- "returns actions" --> DA
    KC -- "returns actions" --> DA
    DL -- "constrains" --> RD
    DA -- "triggers" --> Store
```
**Sources:** [artcraft-native/src/prompt_box/deck.rs:23-77](), [artcraft-native/src/prompt_box/deck.rs:80-145]().

## 2. Feed Store & Generation Pipeline

The `FeedStore` manages jobs in flight, failures, and results within a generation session, bridging asynchronous backend polling with immediate UI feedback `[artcraft-native/src/feed/store.rs:1-30]`.

### 2.1. FeedStore Structure and Notices
*   **`FeedStore`**: Tracks `pending` jobs, `failed` jobs, `items` (completed results), `has_more`, pagination, and selection sets `[artcraft-native/src/feed/store.rs:32-51]()`.
*   **`FeedNotice`**: Emits side-effect signals like `Completed`, `Failed(String)`, or `LoadBatch` when a job transitions states `[artcraft-native/src/feed/store.rs:21-30]()`.
*   **`add_enqueued`**: Instantly injects newly submitted jobs into the pending feed before the polling loop acknowledges them `[artcraft-native/src/feed/store.rs:59-69]()`.
*   **`apply_jobs`**: Processes polling updates from the backend, mapping `JobPhase::Running`, `JobPhase::Failed`, and `JobPhase::Succeeded` to feed items and notices `[artcraft-native/src/feed/store.rs:72-134]()`.

**Sources:** [artcraft-native/src/feed/store.rs:1-138]().

## 3. Shell, Navigation, and Layout

The application shell establishes the persistent frame, window controls, and page routing for both desktop runtimes.

### 3.1. Shell Components
*   **`Page`**: Defines all available navigation targets (e.g., `Home`, `CreateImage`, `CreateVideo`, `CreateAudio`, `Library`, `EditImage`, `Stage3d`) and provides breadcrumbs and slugs `[artcraft-native/src/shell.rs:24-117]()`.
*   **`ShellAction`**: Captures user interactions from the frame like `Navigate`, `ToggleSidebar`, `SignIn`, `SignOut`, and `SetViewMode` `[artcraft-native/src/shell.rs:129-139]()`.
*   **`titlebar`**: Renders the custom window title bar, window drag regions, sidebar toggles, account menus, and caption buttons `[artcraft-native/src/shell.rs:143-185]()`.

**Sources:** [artcraft-native/src/shell.rs:24-185]().

## 4. Editors and Canvas Architectures

Specialized editors provide advanced composition tools extending beyond basic text prompts.

*   **Pagedraw (`EditImage`)**: A 2D canvas and inpainting/outpainting editor used for regional composition, mask generation, and layer adjustments `[artcraft-native/src/shell.rs:50]`, `[artcraft-native/src/shell.rs:107]()`.
*   **Pagescene (`Stage3d`)**: A 3D scene editor utilizing Three.js or egui-based viewports to position assets, configure cameras, and render-to-generation handoffs `[artcraft-native/src/shell.rs:51]`, `[artcraft-native/src/shell.rs:108]()`.
*   **Moodboard**: A spatial asset layout tool allowing users to organize reference images, color palettes, and intermediate outputs before generating derived works.

**Sources:** [artcraft-native/src/shell.rs:31-35](), [artcraft-native/src/shell.rs:105-111]().

## 5. Gallery Cache, Lightbox, and Media Management

Media persistence and preview systems ensure high-performance rendering of generated assets.

*   **Gallery Cache**: Maintains local memory and disk caches for image thumbnails (e.g., `THUMBNAIL_WIDTH = 512`) and animated video previews (`ANIMATED_WIDTH = 320`) to prevent UI stuttering `[artcraft-native/src/feed/store.rs:15-18]()`.
*   **Lightbox**: A global overlay triggered to inspect high-resolution media, navigate between batch generation outputs, and inspect metadata.
*   **Reference Objects (`RefImage`, `RefVideo`, `RefAudio`)**: Structured types encapsulating local file references, upload status, and backend `mediaToken` IDs.

**Sources:** [artcraft-native/src/feed/store.rs:15-18](), [artcraft-native/src/prompt_box/deck.rs:8-9]().

## 6. Tauri Commands, Events, and Frontend Architecture

The desktop architecture bridges the React/TypeScript frontend or pure-Rust egui shell to local system capabilities and remote endpoints via Tauri IPC.

*   **Tauri Commands**: Rust functions exposed via `#[tauri::command]` (e.g., `enqueue_text_to_image`, `generate`, `media_files`) invoked asynchronously from the UI client libraries `[frontend/libs/tauri-api/src/lib/enqueue/EnqueueTextToImage.ts:1-20]()`.
*   **Tauri Events**: Push-based communication channel from the Tauri background workers to the frontend (e.g., `generation-failed-event`, progress updates).

**Sources:** [frontend/libs/tauri-api/src/lib/enqueue/EnqueueTextToImage.ts:1-20]()