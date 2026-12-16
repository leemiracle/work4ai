# Page: Wealthfolio Overview

# Wealthfolio Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.web.example](.env.web.example)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [apps/frontend/package.json](apps/frontend/package.json)
- [apps/frontend/src/adapters/web/activities.ts](apps/frontend/src/adapters/web/activities.ts)
- [apps/frontend/src/adapters/web/ai-streaming.ts](apps/frontend/src/adapters/web/ai-streaming.ts)
- [apps/frontend/src/adapters/web/crypto.ts](apps/frontend/src/adapters/web/crypto.ts)
- [apps/frontend/src/context/auth-context.tsx](apps/frontend/src/context/auth-context.tsx)
- [apps/frontend/src/lib/auth-token.ts](apps/frontend/src/lib/auth-token.ts)
- [apps/frontend/src/pages/activity/components/forms/fields/index.ts](apps/frontend/src/pages/activity/components/forms/fields/index.ts)
- [apps/frontend/src/pages/activity/components/forms/fields/validation-toast.ts](apps/frontend/src/pages/activity/components/forms/fields/validation-toast.ts)
- [apps/frontend/src/pages/net-worth/components/breakdown-table.tsx](apps/frontend/src/pages/net-worth/components/breakdown-table.tsx)
- [apps/frontend/src/pages/net-worth/components/category-detail-sheet.tsx](apps/frontend/src/pages/net-worth/components/category-detail-sheet.tsx)
- [apps/frontend/src/pages/net-worth/components/category-trend-chart.tsx](apps/frontend/src/pages/net-worth/components/category-trend-chart.tsx)
- [apps/frontend/src/pages/net-worth/components/composition-bar.tsx](apps/frontend/src/pages/net-worth/components/composition-bar.tsx)
- [apps/frontend/src/pages/net-worth/components/momentum-card.tsx](apps/frontend/src/pages/net-worth/components/momentum-card.tsx)
- [apps/frontend/src/pages/net-worth/components/utils.test.ts](apps/frontend/src/pages/net-worth/components/utils.test.ts)
- [apps/frontend/src/pages/net-worth/components/utils.ts](apps/frontend/src/pages/net-worth/components/utils.ts)
- [apps/frontend/src/pages/net-worth/components/velocity-card.tsx](apps/frontend/src/pages/net-worth/components/velocity-card.tsx)
- [apps/frontend/src/pages/settings/market-data/custom-provider-form.test.tsx](apps/frontend/src/pages/settings/market-data/custom-provider-form.test.tsx)
- [apps/server/README.md](apps/server/README.md)
- [apps/server/src/auth.rs](apps/server/src/auth.rs)
- [apps/server/src/config.rs](apps/server/src/config.rs)
- [apps/server/src/main.rs](apps/server/src/main.rs)
- [apps/server/tests/auth.rs](apps/server/tests/auth.rs)
- [apps/tauri/gen/apple/project.yml](apps/tauri/gen/apple/project.yml)
- [apps/tauri/gen/apple/wealthfolio-app_iOS/Info.plist](apps/tauri/gen/apple/wealthfolio-app_iOS/Info.plist)
- [apps/tauri/tauri.conf.json](apps/tauri/tauri.conf.json)
- [compose.dev.yml](compose.dev.yml)
- [compose.yml](compose.yml)
- [e2e/11-stock-split.spec.ts](e2e/11-stock-split.spec.ts)
- [e2e/12-asset-backed-income-subtypes.spec.ts](e2e/12-asset-backed-income-subtypes.spec.ts)
- [package.json](package.json)
- [packages/addon-dev-tools/package.json](packages/addon-dev-tools/package.json)
- [packages/addon-sdk/package.json](packages/addon-sdk/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



Wealthfolio is a local-first, privacy-focused personal finance tracker designed for managing investments, net worth, and spending. It emphasizes user control by storing data locally and offering cross-platform support across Desktop (Windows, macOS, Linux), Mobile (iOS), and self-hosted Web environments.

The system is built with a "security-by-default" philosophy, utilizing end-to-end encryption (E2EE) for optional device synchronization and a fail-closed architecture for its self-hosted server components.

## Architecture Philosophy

Wealthfolio follows a **local-first** architecture. Unlike traditional SaaS finance tools, the primary source of truth is a local SQLite database rather than a centralized cloud server.

### Multi-Platform Strategy
The codebase utilizes a monorepo structure to share core logic across three primary deployment targets:
1.  **Desktop:** A Tauri-based application providing a native experience with direct access to the local file system and SQLite [apps/tauri/tauri.conf.json:33-36]().
2.  **Mobile:** iOS support via Tauri's mobile capabilities [apps/tauri/gen/apple/wealthfolio-app_iOS/Info.plist:1-10]().
3.  **Web (Self-Hosted):** A standalone Axum-based REST server that serves the frontend and manages a server-side SQLite instance [apps/server/src/main.rs:1-10]().

### Platform Parity Diagram
This diagram illustrates how the `frontend` application communicates with different backends depending on the `BUILD_TARGET` [apps/frontend/package.json:16-20]().

```mermaid
graph TD
    subgraph "Frontend Space (React)"
        A["App.tsx"] --> B["Adapter Layer"]
    end

    subgraph "Desktop/Mobile Entity Space (Tauri)"
        B -- "BUILD_TARGET=tauri" --> C["@tauri-apps/api/core/invoke"]
        C --> D["src-tauri/src/lib.rs (Commands)"]
        D --> E["ServiceContext (Rust Core)"]
    end

    subgraph "Web Entity Space (Axum)"
        B -- "BUILD_TARGET=web" --> F["Axum Adapter (Fetch API)"]
        F --> G["apps/server/src/main.rs (Router)"]
        G --> E
    end

    subgraph "Persistence"
        E --> H["wealthfolio.db (SQLite)"]
    end
```
**Sources:** [apps/frontend/package.json:16-20](), [apps/tauri/tauri.conf.json:1-7](), [apps/server/src/main.rs:1-10]().

## Key Feature Areas

*   **Portfolio Tracking:** Comprehensive management of stocks, ETFs, crypto, and alternative assets [README.md:54-55]().
*   **Performance Analytics:** Calculation of TWR, IRR, and historical net worth trends [README.md:56-57]().
*   **Market Data:** Multi-provider support (Yahoo Finance, Alpha Vantage, etc.) with a unified quote synchronization engine [README.md:63-64]().
*   **Spending & Budgeting:** Categorization of cash flows and budget tracking [ROADMAP.md:78-80]().
*   **AI Assistant:** A conversational interface for querying portfolio data and automating categorization [README.md:68-69]().
*   **Addon System:** An extensible SDK allowing third-party developers to add custom UI and logic [README.md:67-72]().

## Monorepo Organization

Wealthfolio is organized as a dual-workspace monorepo using **pnpm** for the JavaScript/TypeScript ecosystem and **Cargo** for the Rust ecosystem.

### Directory Structure Overview
| Directory | Role | Primary Technologies |
| :--- | :--- | :--- |
| `apps/frontend` | The React SPA shared by all platforms | React, Tailwind CSS, Vite |
| `apps/tauri` | Desktop and Mobile shell | Rust, Tauri |
| `apps/server` | Self-hosted REST API server | Rust, Axum |
| `crates/*` | Core business logic, storage, and AI | Rust, Diesel, Tokio |
| `packages/*` | Shared UI components and Addon SDK | TypeScript, React |

### Code Entity Mapping
The following diagram maps high-level system responsibilities to specific code entities within the monorepo.

```mermaid
graph LR
    subgraph "UI & Extensibility"
        UI["@wealthfolio/ui"] --- SDK["@wealthfolio/addon-sdk"]
    end

    subgraph "Core Logic (Crates)"
        CORE["wealthfolio-core"]
        MD["wealthfolio-market-data"]
        STORAGE["wealthfolio-storage-sqlite"]
        SYNC["wealthfolio-device-sync"]
    end

    subgraph "External Interfaces"
        API["apps/server/src/main.rs"]
        IPC["apps/tauri/src/lib.rs"]
    end

    UI --> IPC
    UI --> API
    IPC --> CORE
    API --> CORE
    CORE --> STORAGE
    CORE --> MD
    SYNC --> STORAGE
```
**Sources:** [package.json:7-10](), [Cargo.toml:1-7](), [Cargo.toml:67-73]().

## Detailed Documentation Sections

For deeper technical dives into specific areas of the codebase, refer to the following child pages:

### 1.1 [Repository Structure & Monorepo Layout](#)
Detailed breakdown of the workspace configurations, dependency management between Rust crates and NPM packages, and the build pipeline.

### 1.2 [Getting Started & Development Workflow](#)
Guide on setting up the local environment, including prerequisites like Rust and pnpm, and common development commands such as `pnpm tauri dev` and `pnpm run dev:web` [package.json:12-15]().

---
**Sources:** [README.md:42-88](), [package.json:1-10](), [Cargo.toml:1-73](), [ROADMAP.md:1-105]().

---

# Page: Repository Structure & Monorepo Layout

# Repository Structure & Monorepo Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [apps/frontend/package.json](apps/frontend/package.json)
- [apps/frontend/src/adapters/tauri/files.ts](apps/frontend/src/adapters/tauri/files.ts)
- [apps/frontend/src/adapters/tauri/fire-planner.ts](apps/frontend/src/adapters/tauri/fire-planner.ts)
- [apps/frontend/src/adapters/tauri/index.ts](apps/frontend/src/adapters/tauri/index.ts)
- [apps/frontend/src/adapters/types.ts](apps/frontend/src/adapters/types.ts)
- [apps/frontend/src/adapters/web/fire-planner.ts](apps/frontend/src/adapters/web/fire-planner.ts)
- [apps/frontend/src/features/devices-sync/services/sync-service.ts](apps/frontend/src/features/devices-sync/services/sync-service.ts)
- [apps/frontend/src/pages/settings/exports/backup-restore-form.tsx](apps/frontend/src/pages/settings/exports/backup-restore-form.tsx)
- [apps/frontend/src/pages/settings/exports/use-backup-restore.ts](apps/frontend/src/pages/settings/exports/use-backup-restore.ts)
- [apps/frontend/src/pages/settings/exports/use-export-data.ts](apps/frontend/src/pages/settings/exports/use-export-data.ts)
- [apps/frontend/tsconfig.json](apps/frontend/tsconfig.json)
- [apps/server/Cargo.toml](apps/server/Cargo.toml)
- [apps/server/src/api.rs](apps/server/src/api.rs)
- [apps/server/src/api/database_backups.rs](apps/server/src/api/database_backups.rs)
- [apps/tauri/Cargo.toml](apps/tauri/Cargo.toml)
- [apps/tauri/gen/apple/project.yml](apps/tauri/gen/apple/project.yml)
- [apps/tauri/gen/apple/wealthfolio-app_iOS/Info.plist](apps/tauri/gen/apple/wealthfolio-app_iOS/Info.plist)
- [apps/tauri/src/commands/mod.rs](apps/tauri/src/commands/mod.rs)
- [apps/tauri/src/commands/utilities.rs](apps/tauri/src/commands/utilities.rs)
- [apps/tauri/tauri.conf.json](apps/tauri/tauri.conf.json)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/core/src/portfolio/fire/calculator.rs](crates/core/src/portfolio/fire/calculator.rs)
- [crates/core/src/portfolio/fire/model.rs](crates/core/src/portfolio/fire/model.rs)
- [crates/storage-sqlite/src/lib.rs](crates/storage-sqlite/src/lib.rs)
- [package.json](package.json)
- [packages/addon-dev-tools/package.json](packages/addon-dev-tools/package.json)
- [packages/addon-sdk/package.json](packages/addon-sdk/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page describes the organizational structure of the Wealthfolio codebase. Wealthfolio is built as a local-first, multi-platform application using a monorepo approach that bridges the Rust ecosystem (for core logic and desktop/mobile shells) and the Node.js/TypeScript ecosystem (for the frontend and developer tools).

## Monorepo Architecture

Wealthfolio utilizes a dual-workspace monorepo configuration:
1.  **pnpm Workspaces**: Manages the React frontend, shared UI components, and the Addon SDK.
2.  **Cargo Workspaces**: Manages the Rust-based application shells (Tauri and Server) and the shared domain logic crates.

### High-Level Component Relationship

The diagram below illustrates how the different parts of the monorepo interact. The `frontend` is a single codebase that adapts its communication layer depending on whether it is running inside a Tauri shell (Desktop/Mobile) or a standard browser (Self-hosted Web).

```mermaid
graph TD
    subgraph "TypeScript Workspace (pnpm)"
        A["apps/frontend"] -- "Imports" --> B["packages/ui"]
        A -- "Uses" --> C["packages/addon-sdk"]
    end

    subgraph "Rust Workspace (Cargo)"
        D["apps/tauri"] -- "Links" --> F["crates/core"]
        E["apps/server"] -- "Links" --> F
        F -- "Uses" --> G["crates/storage-sqlite"]
        F -- "Uses" --> H["crates/market-data"]
        F -- "Uses" --> I["crates/device-sync"]
    end

    A -- "IPC (invoke)" --> D
    A -- "HTTP (REST)" --> E
```

**Sources:**
- [package.json:7-10]() (pnpm workspaces definition)
- [Cargo.toml:1-7]() (Cargo workspace members)
- [apps/frontend/package.json:58-59]() (Frontend dependencies on internal packages)

---

## Directory Structure

### `apps/` (Entry Points)
This directory contains the executable entry points for the different platforms.

| Directory | Purpose | Key Technologies |
| :--- | :--- | :--- |
| `apps/frontend` | The React-based user interface. It contains the logic for all pages, charts, and forms. | Vite, React 19, Tailwind CSS 4 |
| `apps/tauri` | The desktop (macOS, Windows, Linux) and mobile (iOS, Android) application shell. | Tauri v2, Rust |
| `apps/server` | The standalone Axum-based web server for self-hosting scenarios. | Axum, Rust |

**Sources:**
- [apps/frontend/package.json:1-5]()
- [apps/tauri/tauri.conf.json:33-36]()
- [apps/server/Cargo.toml:1-5]()

### `crates/` (Shared Rust Logic)
Shared logic is modularized into crates to ensure consistency between the Tauri app and the standalone server.

*   `crates/core`: The primary domain logic. Contains the `ActivityService`, `SnapshotEngine`, and `Portfolio` calculations.
*   `crates/storage-sqlite`: The persistence layer using Diesel ORM and SQLite.
*   `crates/market-data`: Integration with external providers (Yahoo Finance, etc.) and symbol resolution.
*   `crates/device-sync`: End-to-end encrypted synchronization logic.
*   `crates/ai`: AI Assistant backend, tool definitions, and provider integrations.
*   `crates/spending`: Personal finance and budget tracking logic.

**Sources:**
- [Cargo.toml:66-73]() (Internal crate path definitions)

### `packages/` (Shared TypeScript/Node Logic)
Internal npm packages used by the frontend or distributed to third-party developers.

*   `packages/ui`: The shared design system. Contains primitive components (Buttons, Inputs) and complex financial components (Charts, DataGrids).
*   `packages/addon-sdk`: The official SDK for building Wealthfolio Addons.
*   `packages/addon-dev-tools`: CLI and hot-reload server for addon developers.

**Sources:**
- [packages/ui/package.json:2-5]()
- [packages/addon-sdk/package.json:2-5]()
- [packages/addon-dev-tools/package.json:2-4]()

---

## Data Flow & Platform Adaptation

Wealthfolio uses an **Adapter Pattern** in the frontend to maintain a single codebase for both Tauri and Web. This allows the frontend to call "commands" without knowing if they are executed via Tauri's IPC or an Axum REST API.

### Command Execution Flow

The following diagram maps the frontend service calls to their respective implementations in the code.

```mermaid
sequenceDiagram
    participant UI as "apps/frontend/src/pages"
    participant AD as "apps/frontend/src/adapters"
    participant T as "apps/tauri/src/commands"
    participant S as "apps/server/src/api"
    participant C as "crates/core/src"

    UI->>AD: "invoke('get_portfolio_summary')"
    
    alt "Is Tauri Build?"
        AD->>T: "tauri::invoke('get_portfolio_summary')"
        T->>C: "PortfolioService::get_summary()"
    else "Is Web Build?"
        AD->>S: "GET /api/portfolio/summary"
        S->>C: "PortfolioService::get_summary()"
    end
    
    C-->>UI: "Returns PortfolioSummary DTO"
```

**Sources:**
- [apps/frontend/package.json:16-17]() (Environment variables `BUILD_TARGET=web` vs `BUILD_TARGET=tauri`)
- [apps/tauri/src/commands/mod.rs:1-5]() (Tauri command registration)
- [apps/server/src/api.rs:1-5]() (Server route registration)

---

## Build System & Scripts

The root `package.json` acts as the orchestrator for the entire monorepo.

| Command | Action |
| :--- | :--- |
| `pnpm dev` | Starts the frontend in web mode. |
| `pnpm dev:tauri` | Starts the Tauri development environment (Frontend + Rust shell). |
| `pnpm build:tauri` | Compiles the production desktop/mobile binaries. |
| `pnpm test:e2e` | Runs Playwright end-to-end tests against a live server. |
| `pnpm lint` | Runs ESLint and Cargo Clippy across the entire workspace. |

**Sources:**
- [package.json:11-44]() (Root script definitions)
- [apps/tauri/tauri.conf.json:2-7]() (Tauri build hooks)

## Platform Specifics (Mobile/Desktop)

The `apps/tauri` directory contains platform-specific configurations, such as Apple's `Info.plist` for iOS permissions (e.g., Camera access for QR pairing).

```mermaid
graph LR
    subgraph "apps/tauri/gen"
        A["apple/wealthfolio-app_iOS/Info.plist"]
    end
    subgraph "Functionality"
        B["NSCameraUsageDescription"]
    end
    A --> B
```

**Sources:**
- [apps/tauri/gen/apple/wealthfolio-app_iOS/Info.plist:43-44]() (Camera usage description for QR scanning)
- [apps/tauri/tauri.conf.json:23-31]() (iOS and macOS bundle configurations)

---

# Page: Getting Started & Development Workflow

# Getting Started & Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/run-e2e-tests/SKILL.md](.claude/skills/run-e2e-tests/SKILL.md)
- [.env.web.example](.env.web.example)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/pr-check.yml](.github/workflows/pr-check.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.node-version](.node-version)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [apps/frontend/src/adapters/web/activities.ts](apps/frontend/src/adapters/web/activities.ts)
- [apps/frontend/src/adapters/web/ai-streaming.ts](apps/frontend/src/adapters/web/ai-streaming.ts)
- [apps/frontend/src/adapters/web/crypto.ts](apps/frontend/src/adapters/web/crypto.ts)
- [apps/frontend/src/context/auth-context.tsx](apps/frontend/src/context/auth-context.tsx)
- [apps/frontend/src/lib/auth-token.ts](apps/frontend/src/lib/auth-token.ts)
- [apps/frontend/src/pages/activity/components/forms/fields/index.ts](apps/frontend/src/pages/activity/components/forms/fields/index.ts)
- [apps/frontend/src/pages/activity/components/forms/fields/validation-toast.ts](apps/frontend/src/pages/activity/components/forms/fields/validation-toast.ts)
- [apps/server/README.md](apps/server/README.md)
- [apps/server/src/auth.rs](apps/server/src/auth.rs)
- [apps/server/src/config.rs](apps/server/src/config.rs)
- [apps/server/src/main.rs](apps/server/src/main.rs)
- [apps/server/tests/auth.rs](apps/server/tests/auth.rs)
- [compose.dev.yml](compose.dev.yml)
- [compose.yml](compose.yml)
- [docs/activities/activity-types.md](docs/activities/activity-types.md)
- [e2e/01-happy-path.spec.ts](e2e/01-happy-path.spec.ts)
- [e2e/03-fx-cash-balance.spec.ts](e2e/03-fx-cash-balance.spec.ts)
- [e2e/10-symbol-mapping-validation.spec.ts](e2e/10-symbol-mapping-validation.spec.ts)
- [e2e/13-multi-exchange-import.spec.ts](e2e/13-multi-exchange-import.spec.ts)
- [e2e/README.md](e2e/README.md)
- [e2e/fixtures/multi-exchange-import.csv](e2e/fixtures/multi-exchange-import.csv)
- [e2e/helpers.ts](e2e/helpers.ts)
- [packaging/server-prebuild/README.md](packaging/server-prebuild/README.md)
- [packaging/server-prebuild/wealthfolio.service.example](packaging/server-prebuild/wealthfolio.service.example)
- [scripts/wait-for-both-servers-to-be-ready.sh](scripts/wait-for-both-servers-to-be-ready.sh)

</details>



This page provides technical instructions for setting up the Wealthfolio development environment, executing the primary development lifecycles, and understanding the quality gates enforced by the CI/CD pipeline.

## Local Setup & Prerequisites

Wealthfolio is a multi-platform application built with **Rust** (backend) and **React** (frontend), orchestrated by **Tauri** for desktop/mobile and **Axum** for web deployments.

### System Requirements
*   **Node.js**: Version 24+ is required as specified in CI [ .github/workflows/pr-check.yml:29-29]().
*   **pnpm**: The primary package manager for the monorepo [README.md:133-133]().
*   **Rust**: Stable toolchain (rustc, cargo) [README.md:134-134]().
*   **System Dependencies (Linux/Ubuntu)**: Building the Tauri shell or the server requires several system libraries including `libwebkit2gtk-4.1-dev`, `libssl-dev`, and `libsqlite3-dev` [ .github/workflows/release.yml:38-39]().

### Initial Configuration
1.  **Install dependencies**: Run `pnpm install` in the root directory to link workspace packages [README.md:148-150]().
2.  **Environment Variables**: Copy `.env.example` to `.env` [README.md:156-158]().
    *   `DATABASE_URL`: Path to the SQLite database file [README.md:165-165]().
    *   `WF_SECRET_KEY`: A 32-byte key (Base64) used for HKDF key derivation of JWT and encryption keys [apps/server/src/config.rs:40-49]().

## Development Workflows

Wealthfolio supports two primary development modes: **Desktop (Tauri)** and **Web (Axum)**.

### 1. Desktop Development (Tauri)
This mode runs the React frontend inside a Tauri-managed WebView, communicating with the Rust core via IPC.

*   **Command**: `pnpm tauri dev` [README.md:173-173]().
*   **Addon Dev Mode**: To enable the hot-reloading server for addons, use `VITE_ENABLE_ADDON_DEV_MODE=true pnpm tauri dev` [README.md:183-183]().

### 2. Web Development (Axum + Vite)
This mode runs a standalone Axum server (`apps/server`) and a Vite dev server for the frontend.

*   **Command**: `pnpm run dev:web` [README.md:223-223]().
*   **Architecture**: The Vite server (port 1420) proxies API calls to the Axum backend (port 8088) [README.md:226-227]().
*   **Auth Configuration**: Web mode requires `WF_AUTH_PASSWORD_HASH` (Argon2id) and `WF_SECRET_KEY` in `.env.web` [apps/server/src/config.rs:57-84]().

### 3. Build & Packaging
*   **Desktop Build**: `pnpm tauri build` packages the app for the host OS [README.md:200-200]().
*   **Docker Build**: Uses a multi-stage `Dockerfile` to cross-compile the Rust server and build the React web assets [Dockerfile:4-23]().

### Development Command Summary

| Command | Description | Context |
| :--- | :--- | :--- |
| `pnpm tauri dev` | Starts Tauri desktop app with HMR | Desktop/Mobile |
| `pnpm run dev:web` | Starts Axum server + Vite dev server | Web/Self-hosting |
| `cargo test` | Runs all Rust unit and integration tests | Backend |
| `pnpm test` | Runs frontend unit tests (Vitest) | Frontend |
| `pnpm test:e2e` | Runs full Playwright suite against a fresh DB | E2E/Integration |
| `pnpm lint` | Runs ESLint and Prettier checks | Quality |
| `cargo clippy` | Runs Rust linter and static analysis | Quality |

**Sources**: [README.md:173-227](), [ .github/workflows/pr-check.yml:38-48](), [e2e/README.md:25-27]()

## Data Flow: Development Environments

The following diagram illustrates how the frontend interacts with the backend across different development targets.

### Development Environment Abstraction
```mermaid
graph TD
    subgraph "Frontend (React)"
        A["UI Components"] --> B["Adapter Layer"]
    end

    subgraph "Desktop Environment (Tauri)"
        B -- "IPC (tauri.invoke)" --> C["Tauri Commands (lib.rs)"]
        C --> D["Rust Core (crates/core)"]
    end

    subgraph "Web Environment (Axum)"
        B -- "REST API (fetch)" --> E["Axum Router (app_router)"]
        E --> D
    end

    D --> F[("SQLite (wealthfolio.db)")]
```
**Sources**: [README.md:103-104](), [apps/server/src/main.rs:125-125](), [apps/server/src/api.rs:14-14]()

## CI/CD Quality Gates

Every Pull Request triggers a two-pronged check in GitHub Actions to ensure code quality and prevent regressions.

### 1. Frontend Check (`frontend-check`)
*   **Type Safety**: `pnpm run build:types` and `pnpm type-check` [ .github/workflows/pr-check.yml:36-45]().
*   **Linting**: `pnpm lint` and `pnpm format:check` [ .github/workflows/pr-check.yml:39-42]().
*   **Unit Tests**: `pnpm test` [ .github/workflows/pr-check.yml:48-48]().

### 2. Rust Check (`rust-check`)
*   **Formatting**: `cargo fmt --check` [ .github/workflows/pr-check.yml:84-84]().
*   **Static Analysis**: `cargo clippy` with `-D warnings` [ .github/workflows/pr-check.yml:87-87]().
*   **Unit/Integration Tests**: `cargo test --workspace` [ .github/workflows/pr-check.yml:90-90]().
*   **Server Compilation**: `cargo check -p wealthfolio-server --release` ensures the standalone server builds correctly [ .github/workflows/pr-check.yml:96-96]().

### 3. E2E Testing Strategy
Wealthfolio uses Playwright for end-to-end testing. These tests run against the **Web** build to ensure full-stack integration without mocks.

*   **Database Isolation**: The `scripts/prep-e2e.mjs` script creates a unique, timestamped SQLite database for every test run [e2e/README.md:45-50]().
*   **Test Execution**: Tests are run serially to prevent race conditions on the local database [e2e/README.md:107-108]().

**Sources**: [ .github/workflows/pr-check.yml:15-97](), [e2e/README.md:3-5](), [e2e/README.md:42-50]()

## Environment Variables Reference

The application behavior is heavily influenced by environment variables, particularly in the standalone server (`apps/server`).

| Variable | Default | Description |
| :--- | :--- | :--- |
| `WF_LISTEN_ADDR` | `0.0.0.0:8088` | Address for the Axum server to bind to [apps/server/src/config.rs:22-25](). |
| `WF_DB_PATH` | `./db/app.db` | Path to the SQLite database [apps/server/src/config.rs:26-26](). |
| `WF_SECRET_KEY` | (Required) | 32-byte key for encryption/JWT [apps/server/src/config.rs:40-43](). |
| `WF_AUTH_PASSWORD_HASH` | (Optional) | Argon2id hash. If set, authentication is enabled [apps/server/src/config.rs:57-61](). |
| `WF_AUTH_REQUIRED` | `true` | If `false`, allows non-loopback access without auth (security risk) [apps/server/src/config.rs:95-99](). |
| `WF_CORS_ALLOW_ORIGINS` | `*` | Allowed CORS origins. Cannot be `*` if auth is enabled [apps/server/src/config.rs:86-91](). |

### Security Model: Fail-Closed
The server implements a "fail-closed" security model. It will refuse to start if it detects a non-loopback listener (`0.0.0.0`) without `WF_AUTH_PASSWORD_HASH` being set, unless explicitly overridden by `WF_AUTH_REQUIRED=false` [apps/server/src/config.rs:95-115]().

**Sources**: [apps/server/src/config.rs:20-128](), [compose.yml:18-45]()

---

# Page: Core Architecture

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

# Page: Frontend Adapter System & Platform Parity

# Frontend Adapter System & Platform Parity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.web.example](.env.web.example)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [README.md](README.md)
- [apps/frontend/src/adapters/adapter-command-parity.test.ts](apps/frontend/src/adapters/adapter-command-parity.test.ts)
- [apps/frontend/src/adapters/shared/activities.ts](apps/frontend/src/adapters/shared/activities.ts)
- [apps/frontend/src/adapters/web/activities.ts](apps/frontend/src/adapters/web/activities.ts)
- [apps/frontend/src/adapters/web/ai-streaming.ts](apps/frontend/src/adapters/web/ai-streaming.ts)
- [apps/frontend/src/adapters/web/core.ts](apps/frontend/src/adapters/web/core.ts)
- [apps/frontend/src/adapters/web/crypto.ts](apps/frontend/src/adapters/web/crypto.ts)
- [apps/frontend/src/adapters/web/index.ts](apps/frontend/src/adapters/web/index.ts)
- [apps/frontend/src/context/auth-context.tsx](apps/frontend/src/context/auth-context.tsx)
- [apps/frontend/src/lib/auth-token.ts](apps/frontend/src/lib/auth-token.ts)
- [apps/frontend/src/lib/query-keys.ts](apps/frontend/src/lib/query-keys.ts)
- [apps/frontend/src/pages/activity/components/forms/fields/index.ts](apps/frontend/src/pages/activity/components/forms/fields/index.ts)
- [apps/frontend/src/pages/activity/components/forms/fields/validation-toast.ts](apps/frontend/src/pages/activity/components/forms/fields/validation-toast.ts)
- [apps/server/README.md](apps/server/README.md)
- [apps/server/src/api/activities.rs](apps/server/src/api/activities.rs)
- [apps/server/src/api/spending.rs](apps/server/src/api/spending.rs)
- [apps/server/src/auth.rs](apps/server/src/auth.rs)
- [apps/server/src/config.rs](apps/server/src/config.rs)
- [apps/server/src/main.rs](apps/server/src/main.rs)
- [apps/server/src/main_lib.rs](apps/server/src/main_lib.rs)
- [apps/server/tests/auth.rs](apps/server/tests/auth.rs)
- [apps/tauri/src/commands/activity.rs](apps/tauri/src/commands/activity.rs)
- [apps/tauri/src/commands/spending.rs](apps/tauri/src/commands/spending.rs)
- [apps/tauri/src/context/providers.rs](apps/tauri/src/context/providers.rs)
- [apps/tauri/src/context/registry.rs](apps/tauri/src/context/registry.rs)
- [apps/tauri/src/lib.rs](apps/tauri/src/lib.rs)
- [compose.dev.yml](compose.dev.yml)
- [compose.yml](compose.yml)

</details>



The Frontend Adapter System is a build-time abstraction layer that allows the React frontend to operate seamlessly across two distinct environments: the **Tauri Desktop/Mobile shell** (using IPC) and the **Axum Web Server** (using REST). This architecture ensures that 100% of the domain logic in the frontend is reused while the transport layer is swapped based on the target platform.

## Architecture Overview

The system relies on a set of "Adapters" located in `apps/frontend/src/adapters/`. At build time, Vite resolves imports to either the `tauri` or `web` implementation.

### Key Components

*   **COMMANDS Registry**: A centralized map in the web adapter that defines the mapping between frontend function calls and REST endpoints [apps/frontend/src/adapters/web/core.ts:29-128]().
*   **Invoke Abstraction**: A unified `invoke` function. In Tauri, this calls the Rust backend via `window.__TAURI_INTERNALS__`. In Web, it performs an authenticated `fetch` request [apps/frontend/src/adapters/web/core.ts:1-25]().
*   **Shared Domain Modules**: High-level functions (e.g., `getAccounts`, `createActivity`) that are platform-agnostic and used by React components [apps/frontend/src/adapters/web/index.ts:74-130]().

### Data Flow: Frontend to Backend

The following diagram illustrates how a single call from a React component travels through the adapter system to reach either the Tauri commands or the Axum routes.

**Platform-Agnostic Command Flow**
```mermaid
graph TD
    subgraph "React Frontend Space"
        UI["Component (e.g., AccountList.tsx)"] -- "calls" --> Shared["Shared Adapter Function (e.g., getAccounts)"]
    end

    subgraph "Adapter Layer"
        Shared -- "calls" --> Invoke["invoke('get_accounts')"]
        Invoke -- "Build Target: Tauri" --> TauriBridge["Tauri IPC (window.__TAURI__.invoke)"]
        Invoke -- "Build Target: Web" --> WebBridge["Web Fetch (REST API)"]
    end

    subgraph "Rust Backend Space"
        TauriBridge -- "triggers" --> TauriCmd["tauri::command: get_accounts"]
        WebBridge -- "hits" --> AxumRoute["axum::routing::get('/accounts')"]
        
        TauriCmd -- "calls" --> Svc["AccountService"]
        AxumRoute -- "calls" --> Svc
    end

    Sources["Sources: apps/frontend/src/adapters/web/core.ts, apps/tauri/src/lib.rs, apps/server/src/main_lib.rs"]
```

Sources: [apps/frontend/src/adapters/web/core.ts:29-128](), [apps/frontend/src/adapters/web/index.ts:74-130](), [apps/tauri/src/lib.rs:142-174](), [apps/server/src/main_lib.rs:65-132]().

## The Web Adapter & COMMANDS Registry

In the web environment, the `COMMANDS` object acts as the routing table for the frontend. Every command available in the Tauri backend must have a corresponding entry here to ensure platform parity.

| Command Key | HTTP Method | REST Path | Implementation File |
| :--- | :--- | :--- | :--- |
| `get_accounts` | `GET` | `/accounts` | [apps/frontend/src/adapters/web/core.ts:30]() |
| `create_activity` | `POST` | `/activities` | [apps/frontend/src/adapters/web/core.ts:105]() |
| `get_holdings` | `POST` | `/holdings/query` | [apps/frontend/src/adapters/web/core.ts:46]() |
| `get_settings` | `GET` | `/settings` | [apps/frontend/src/adapters/web/core.ts:38]() |

### Timeout Management
The web adapter implements a default timeout of 300,000ms (5 minutes) [apps/frontend/src/adapters/web/core.ts:17](). Certain heavy operations, such as `preview_import_assets` and `check_activities_import`, have overrides extending the timeout to 10 minutes to handle large CSV processing [apps/frontend/src/adapters/web/core.ts:22-25]().

Sources: [apps/frontend/src/adapters/web/core.ts:17-46](), [apps/frontend/src/adapters/web/core.ts:105-114]().

## Platform Parity & Service Context

To maintain parity, both the Tauri and Axum backends utilize a unified `ServiceContext`. This struct holds the business logic services (e.g., `AccountService`, `ActivityService`) and is injected into either Tauri's `State` or Axum's `AppState`.

**Entity Relationship: Service Injection**
```mermaid
classDiagram
    class ServiceContext {
        +AccountService account_service
        +ActivityService activity_service
        +PortfolioService portfolio_service
        +SnapshotService snapshot_service
    }
    
    class TauriApp {
        +manage(ServiceContext)
    }
    
    class AxumServer {
        +AppState state
    }

    TauriApp o-- ServiceContext : "Uses State<Arc<ServiceContext>>"
    AxumServer o-- ServiceContext : "Uses State<Arc<AppState>>"
    
    ServiceContext ..> AccountService : "Injected"
    ServiceContext ..> ActivityService : "Injected"

    Sources["Sources: apps/tauri/src/context/registry.rs, apps/server/src/main_lib.rs, apps/tauri/src/context/providers.rs"]
```

### Implementation Differences
While business logic is shared, the transport-specific logic differs:
1.  **Authentication**: The web server uses Argon2id for password hashing and JWT for session management [apps/server/src/auth.rs:4-21](). Tauri relies on local OS security and does not require a login by default.
2.  **Event Handling**: Tauri uses `TauriDomainEventSink` to emit events directly to the frontend via the Tauri event bus [apps/tauri/src/context/providers.rs:111-113](). The web server uses `WebDomainEventSink` which may involve an event bus or direct response triggers [apps/server/src/main_lib.rs:4-7]().

Sources: [apps/tauri/src/context/registry.rs:27-81](), [apps/server/src/main_lib.rs:65-132](), [apps/server/src/auth.rs:4-21](), [apps/tauri/src/context/providers.rs:111-113]().

## Adding New Commands

To add a new feature that works on both Desktop and Web, follow these steps:

1.  **Define the Rust Command**:
    *   In `apps/tauri/src/commands/`, create the `#[tauri::command]`.
    *   In `apps/server/src/api/`, create the corresponding Axum route handler.
2.  **Update the Web Registry**:
    *   Add the command key, method, and path to `COMMANDS` in `apps/frontend/src/adapters/web/core.ts`.
3.  **Expose in Shared Adapters**:
    *   Add a wrapper function in `apps/frontend/src/adapters/shared/` that calls `invoke('your_command_name', args)`.
4.  **Register Query Keys**:
    *   Add a new entry to the `QueryKeys` object in `apps/frontend/src/lib/query-keys.ts` to support TanStack Query caching [apps/frontend/src/lib/query-keys.ts:1-173]().

### Command Parity Testing
The codebase includes automated tests to ensure that every command invoked by the frontend has a valid implementation in both environments. This prevents "missing command" runtime errors when switching platforms.

Sources: [apps/frontend/src/adapters/web/core.ts:29-128](), [apps/frontend/src/lib/query-keys.ts:1-173]().

---

# Page: Tauri Desktop & Mobile Shell

# Tauri Desktop & Mobile Shell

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
- [apps/server/src/api/shared.rs](apps/server/src/api/shared.rs)
- [apps/server/src/api/spending.rs](apps/server/src/api/spending.rs)
- [apps/server/src/domain_events/planner.rs](apps/server/src/domain_events/planner.rs)
- [apps/server/src/domain_events/queue_worker.rs](apps/server/src/domain_events/queue_worker.rs)
- [apps/server/src/domain_events/sink.rs](apps/server/src/domain_events/sink.rs)
- [apps/server/src/main_lib.rs](apps/server/src/main_lib.rs)
- [apps/tauri/gen/apple/project.yml](apps/tauri/gen/apple/project.yml)
- [apps/tauri/gen/apple/wealthfolio-app_iOS/Info.plist](apps/tauri/gen/apple/wealthfolio-app_iOS/Info.plist)
- [apps/tauri/src/commands/spending.rs](apps/tauri/src/commands/spending.rs)
- [apps/tauri/src/context/providers.rs](apps/tauri/src/context/providers.rs)
- [apps/tauri/src/context/registry.rs](apps/tauri/src/context/registry.rs)
- [apps/tauri/src/domain_events/planner.rs](apps/tauri/src/domain_events/planner.rs)
- [apps/tauri/src/domain_events/queue_worker.rs](apps/tauri/src/domain_events/queue_worker.rs)
- [apps/tauri/src/events.rs](apps/tauri/src/events.rs)
- [apps/tauri/src/lib.rs](apps/tauri/src/lib.rs)
- [apps/tauri/src/listeners.rs](apps/tauri/src/listeners.rs)
- [apps/tauri/tauri.conf.json](apps/tauri/tauri.conf.json)
- [crates/core/src/events/domain_event.rs](crates/core/src/events/domain_event.rs)
- [crates/core/src/portfolio/snapshot/quote_sync_reconciliation.rs](crates/core/src/portfolio/snapshot/quote_sync_reconciliation.rs)
- [package.json](package.json)
- [packages/addon-dev-tools/package.json](packages/addon-dev-tools/package.json)
- [packages/addon-sdk/package.json](packages/addon-sdk/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



The Tauri shell serves as the native entry point for Wealthfolio on macOS, Windows, Linux, iOS, and Android. It orchestrates the lifecycle of the Rust core, manages the SQLite database, and provides the IPC bridge for the React frontend. Unlike the web version, the Tauri shell runs a full set of background workers for market data synchronization and domain event processing directly on the user's device.

## Application Lifecycle & Initialization

The application entry point is defined in `apps/tauri/src/lib.rs` [apps/tauri/src/lib.rs:1-236](). The initialization sequence follows a strict order to ensure that the database and core services are available before the UI or background workers start.

1.  **Context Initialization**: The `initialize_context` function [apps/tauri/src/context/providers.rs:66-218]() is called. It initializes the SQLite database [apps/tauri/src/context/providers.rs:69](), runs migrations [apps/tauri/src/context/providers.rs:70](), and creates the connection pool.
2.  **Dependency Injection**: The `ServiceContext` [apps/tauri/src/context/registry.rs:1-132]() is populated with Arc-wrapped service instances (e.g., `AccountService`, `QuoteService`, `ActivityService`).
3.  **Command Registration**: Services are made available to the frontend via `handle.manage(Arc::clone(&context))` [apps/tauri/src/lib.rs:152]().
4.  **Worker Startup**: Background tasks for market data sync, domain event processing, and device sync are spawned into the Tauri async runtime [apps/tauri/src/lib.rs:161-218]().

### Initialization Data Flow

Title: Tauri Startup Sequence
```mermaid
sequenceDiagram
    participant OS as Operating System
    participant Lib as lib.rs (Tauri)
    participant Ctx as ServiceContext
    participant DB as SQLite (write_actor)
    participant FE as React Frontend

    OS->>Lib: Start Application
    Lib->>Ctx: initialize_context(app_data_dir)
    Ctx->>DB: run_migrations()
    Ctx->>DB: spawn_writer_with_outbox_observer()
    Ctx->>Ctx: Instantiate Repositories & Services
    Lib->>Lib: handle.manage(ServiceContext)
    Lib->>Lib: spawn background workers
    Lib->>FE: emit_app_ready
    FE->>Lib: Invoke COMMANDS (IPC)
```
Sources: [apps/tauri/src/lib.rs:142-174](), [apps/tauri/src/context/providers.rs:66-113]()

## ServiceContext & Dependency Injection

The `ServiceContext` is the central registry for all domain services. It is defined as a struct containing `Arc<T>` pointers to every service in the system [apps/tauri/src/context/registry.rs:14-68](). This pattern allows the Tauri shell to share the same service logic as the Axum server while providing platform-specific implementations where necessary (e.g., `TauriAiEnvironment` vs `ServerAiEnvironment`).

Key services registered include:
*   **Portfolio Management**: `SnapshotService`, `HoldingsService`, `ValuationService` [apps/tauri/src/context/providers.rs:22-30]().
*   **Market Data**: `QuoteService`, `FxService` [apps/tauri/src/context/providers.rs:33-36]().
*   **Spending**: `CashActivityService`, `BudgetService` [apps/tauri/src/context/providers.rs:133-156]().

Sources: [apps/tauri/src/context/registry.rs:14-68](), [apps/tauri/src/context/providers.rs:115-161]()

## Background Workers

The Tauri shell maintains several long-running tasks that operate independently of the UI thread:

### 1. Market Data Sync
A periodic worker runs `wealthfolio_core::quotes::scheduler::run_periodic_sync` [apps/tauri/src/lib.rs:191-195](). By default, it triggers a sync every 6 hours with a 2-minute initial delay after startup [apps/tauri/src/lib.rs:194]().

### 2. Domain Event Worker
The `TauriDomainEventSink` uses an `mpsc::unbounded_channel` to queue events like `ActivityCreated` or `QuoteUpdated` [apps/tauri/src/context/providers.rs:111](). The `start_queue_worker` function [apps/tauri/src/domain_events/queue_worker.rs:1-50]() processes these events using a `Planner` to trigger side effects, such as recalculating portfolio snapshots [apps/tauri/src/lib.rs:161-167]().

### 3. Sync Outbox Worker
When `device-sync` is enabled, the `write_actor` in the storage layer observes the outbox table. On any write, it triggers the `sync_outbox_wake_receiver` [apps/tauri/src/context/providers.rs:73-79](), which wakes the `start_sync_outbox_wake_worker` to push changes to other devices [apps/tauri/src/lib.rs:84-107]().

Sources: [apps/tauri/src/lib.rs:84-107](), [apps/tauri/src/lib.rs:161-197](), [apps/tauri/src/context/providers.rs:73-83]()

## Platform Specifics: Desktop vs. Mobile

Wealthfolio uses conditional compilation to handle differences between desktop and mobile environments.

| Feature | Desktop (macOS/Win/Linux) | Mobile (iOS/Android) |
| :--- | :--- | :--- |
| **Menu** | Native OS menu bar via `menu.rs` [apps/tauri/src/lib.rs:118-134]() | No native menu; UI-driven navigation |
| **Auto-Update** | `tauri-plugin-updater` [apps/tauri/src/lib.rs:138]() | Handled by App Store / Play Store |
| **Deep Links** | `wealthfolio://` scheme [apps/tauri/tauri.conf.json:51-53]() | Universal links (e.g., `connect.wealthfolio.app`) [apps/tauri/tauri.conf.json:46-49]() |
| **Permissions** | Standard filesystem access | Camera for QR pairing [apps/tauri/gen/apple/wealthfolio-app_iOS/Info.plist:43-44]() |

### Code Entity Bridge: IPC Commands

The following diagram maps the frontend "Natural Language" command names to their respective Rust implementation modules within the Tauri shell.

Title: Frontend to Tauri Command Mapping
```mermaid
graph LR
    subgraph "Frontend (React)"
        A["invoke('get_holdings')"]
        B["invoke('sync_market_data')"]
        C["invoke('create_activity')"]
    end

    subgraph "Tauri Shell (Rust)"
        A --> CMD_P["commands::portfolio"]
        B --> CMD_M["commands::market_data"]
        C --> CMD_A["commands::activities"]
    end

    subgraph "Core Logic (crates/core)"
        CMD_P --> S_H["HoldingsService"]
        CMD_M --> S_Q["QuoteService"]
        CMD_A --> S_ACT["ActivityService"]
    end
```
Sources: [apps/frontend/src/adapters/web/core.ts:29-130](), [apps/tauri/src/lib.rs:4-11]()

## Auto-Updater

The desktop application includes an integrated updater configured in `tauri.conf.json` [apps/tauri/tauri.conf.json:38-44]().
*   **Endpoints**: The app checks `https://wealthfolio.app/releases/{{target}}/{{arch}}/{{current_version}}` for new manifests [apps/tauri/tauri.conf.json:40]().
*   **Security**: Update payloads are verified using a Minisign public key [apps/tauri/tauri.conf.json:39]().
*   **Implementation**: The `updater` module in `apps/tauri/src/updater/` (desktop-only) handles the download and installation flow [apps/tauri/src/lib.rs:16]().

Sources: [apps/tauri/tauri.conf.json:38-44](), [apps/tauri/src/lib.rs:13-17]()

---

# Page: Axum Web Server & Self-Hosting

# Axum Web Server & Self-Hosting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.web.example](.env.web.example)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/pr-check.yml](.github/workflows/pr-check.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.node-version](.node-version)
- [AGENTS.md](AGENTS.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [apps/frontend/src/adapters/web/activities.ts](apps/frontend/src/adapters/web/activities.ts)
- [apps/frontend/src/adapters/web/ai-streaming.ts](apps/frontend/src/adapters/web/ai-streaming.ts)
- [apps/frontend/src/adapters/web/crypto.ts](apps/frontend/src/adapters/web/crypto.ts)
- [apps/frontend/src/context/auth-context.tsx](apps/frontend/src/context/auth-context.tsx)
- [apps/frontend/src/lib/auth-token.ts](apps/frontend/src/lib/auth-token.ts)
- [apps/frontend/src/pages/activity/components/forms/fields/index.ts](apps/frontend/src/pages/activity/components/forms/fields/index.ts)
- [apps/frontend/src/pages/activity/components/forms/fields/validation-toast.ts](apps/frontend/src/pages/activity/components/forms/fields/validation-toast.ts)
- [apps/frontend/src/pages/settings/about/about-page.tsx](apps/frontend/src/pages/settings/about/about-page.tsx)
- [apps/server/README.md](apps/server/README.md)
- [apps/server/src/auth.rs](apps/server/src/auth.rs)
- [apps/server/src/config.rs](apps/server/src/config.rs)
- [apps/server/src/main.rs](apps/server/src/main.rs)
- [apps/server/tests/auth.rs](apps/server/tests/auth.rs)
- [compose.dev.yml](compose.dev.yml)
- [compose.yml](compose.yml)
- [docs/addons/addon-getting-started.md](docs/addons/addon-getting-started.md)
- [docs/addons/addons-overview.md](docs/addons/addons-overview.md)
- [docs/self-host/README.md](docs/self-host/README.md)
- [docs/self-host/proxmox/README.md](docs/self-host/proxmox/README.md)
- [docs/self-host/unraid/README.md](docs/self-host/unraid/README.md)
- [packaging/server-prebuild/README.md](packaging/server-prebuild/README.md)
- [packaging/server-prebuild/wealthfolio.service.example](packaging/server-prebuild/wealthfolio.service.example)

</details>



The Wealthfolio standalone server (`apps/server`) provides a high-performance REST API and static file hosting environment for web-based self-hosting. It is built using the **Axum** web framework and shares the same core business logic crates as the Tauri desktop application.

## Startup Lifecycle & Configuration

The server follows a "fail-closed" security model during startup. It initializes configuration from environment variables and validates security constraints before binding to a network interface [apps/server/src/config.rs:20-115]().

### Configuration Flow
1.  **Environment Loading**: Loads variables from `.env` via `dotenvy` [apps/server/src/config.rs:21]().
2.  **Security Key Derivation**: Decodes `WF_SECRET_KEY` and uses HKDF to derive distinct keys for JWT signing and secret store encryption [apps/server/src/config.rs:40-49]().
3.  **Auth Validation**: If the server listens on a non-loopback address (e.g., `0.0.0.0`), it requires `WF_AUTH_PASSWORD_HASH` to be set unless `WF_AUTH_REQUIRED` is explicitly `false` [apps/server/src/config.rs:95-115]().
4.  **State Initialization**: Builds the `AppState` which includes the SQLite connection pool, `ServiceContext`, and background worker handles [apps/server/src/main_lib.rs:23](), [apps/server/src/main.rs:66]().
5.  **Service Startup**: Spawns background tasks for market data synchronization [apps/server/src/main.rs:113-120]() and broker sync scheduling [apps/server/src/main.rs:109]().

### Code Entity Mapping: Startup
The following diagram bridges the startup logic to specific code entities.

| System Phase | Code Entity | File |
| :--- | :--- | :--- |
| Entry Point | `main()` | [apps/server/src/main.rs:62]() |
| Config Parsing | `Config::from_env()` | [apps/server/src/config.rs:20]() |
| Key Derivation | `derive_keys()` | [apps/server/src/auth.rs:260-281]() |
| State Assembly | `build_state()` | [apps/server/src/main_lib.rs:23]() |
| Router Setup | `app_router()` | [apps/server/src/api/mod.rs:14]() |

Sources: [apps/server/src/main.rs:62-142](), [apps/server/src/config.rs:20-129](), [apps/server/src/auth.rs:260-281]()

## Authentication & Security

Wealthfolio implements a robust authentication layer using **Argon2id** for password hashing and **JWT** for session management.

### Key Derivation (HKDF)
To prevent key reuse, the `WF_SECRET_KEY` is passed through HKDF-SHA256 to derive two 32-byte keys:
*   **JWT Secret**: Used for signing and verifying session tokens [apps/server/src/auth.rs:275]().
*   **Encryption Key**: Used for the `SecretStore` to encrypt sensitive credentials (like API keys) in the database [apps/server/src/auth.rs:276]().

### Sliding Sessions
The server uses a "sliding session" model implemented via the `auth_middleware` [apps/server/src/auth.rs:213-258]().
1.  **Validation**: Every request checks the `Authorization` header or `wf_session` cookie [apps/server/src/auth.rs:222-225]().
2.  **Refresh Trigger**: If a valid token is past 50% of its TTL (Time-To-Live), the middleware automatically issues a new token [apps/server/src/auth.rs:168-174]().
3.  **Response**: The new token is sent back in the `Set-Cookie` header and a custom `X-Wealthfolio-Token` header to update the client [apps/server/src/auth.rs:240-254]().

### Password Verification
Passwords are verified using the `Argon2` default parameters against the PHC hash provided in `WF_AUTH_PASSWORD_HASH` [apps/server/src/auth.rs:127-137]().

### Security Model Diagram
Title: Authentication and Key Derivation Flow
```mermaid
graph TD
    ENV["WF_SECRET_KEY (Base64)"] --> DECODE["decode_secret_key"]
    DECODE --> HKDF["HKDF-SHA256 Extraction/Expansion"]
    HKDF --> JWT_KEY["JWT Signing Key (32b)"]
    HKDF --> ENC_KEY["SecretStore Encryption Key (32b)"]
    
    USER["User Login"] --> ARGON2["Argon2id Verify"]
    ARGON2 -- "Matches WF_AUTH_PASSWORD_HASH" --> ISSUE["AuthManager::issue_token"]
    ISSUE -- "Sign with JWT_KEY" --> JWT["JWT Access Token"]
    
    REQ["Incoming API Request"] --> MW["auth_middleware"]
    MW -- "Verify with JWT_KEY" --> VALID["Claims Valid?"]
    VALID -- "Yes + >50% TTL" --> REFRESH["Issue New JWT"]
    REFRESH --> RESP["Set-Cookie / X-Wealthfolio-Token"]
```
Sources: [apps/server/src/auth.rs:103-281](), [apps/server/src/config.rs:40-49]()

## Axum Routing & API

The server routes are defined in `app_router`, which combines business logic modules with shared middleware [apps/server/src/api/mod.rs:14]().

*   **Public Routes**: `/api/v1/healthz` and `/api/v1/auth/login` are accessible without a session [apps/server/src/api/mod.rs:20-30]().
*   **Protected Routes**: All portfolio, activity, and market data routes are nested under the `auth_middleware` [apps/server/src/api/mod.rs:32-45]().
*   **Static Hosting**: The server serves the React frontend from the `dist` directory. If a route is not found in the API, it falls back to `index.html` to support client-side routing [apps/server/src/main.rs:122-125]().

Sources: [apps/server/src/api/mod.rs:14-45](), [apps/server/src/main.rs:122-125]()

## Docker & Deployment

Wealthfolio provides a multi-arch Docker image (`linux/amd64`, `linux/arm64`) based on Alpine Linux [Dockerfile:74-95]().

### Deployment Architecture
Title: Containerized Deployment Structure
```mermaid
graph LR
    subgraph "Host System"
        VOL["/path/to/data"] -- "Bind Mount" --> CONT_DATA["/data"]
        ENV_FILE[".env / compose.yml"] --> CONT_ENV["Environment Variables"]
    end

    subgraph "Docker Container (wealthfolio/wealthfolio)"
        BINARY["wealthfolio-server"]
        STATIC["/app/dist (React Assets)"]
        DB["/data/wealthfolio.db (SQLite)"]
        
        BINARY --> DB
        BINARY --> STATIC
    end

    PROXY["Reverse Proxy (Nginx/Caddy)"] -- "Port 8088" --> BINARY
```

### Environment Variables
| Variable | Description | Required |
| :--- | :--- | :--- |
| `WF_SECRET_KEY` | 32-byte base64 string for key derivation | Yes |
| `WF_AUTH_PASSWORD_HASH` | Argon2id PHC hash of the login password | Yes (if 0.0.0.0) |
| `WF_DB_PATH` | Path to the SQLite database file | No (`/data/wealthfolio.db`) |
| `WF_CORS_ALLOW_ORIGINS` | Allowed origins for web access | Yes (if auth enabled) |
| `WF_COOKIE_SECURE` | `auto`, `true`, or `false` for cookie flags | No (`auto`) |

### Self-Hosting Considerations
*   **Permissions**: The container runs as UID/GID `1000:1000`. Host directories for bind mounts must be `chown`ed to this ID [Dockerfile:87-91](), [docs/self-host/README.md:33-40]().
*   **Reverse Proxies**: When behind a proxy, `WF_COOKIE_SECURE=auto` detects HTTPS via the `X-Forwarded-Proto` header [apps/server/src/auth.rs:181-194]().
*   **Database**: The SQLite database is stored in a volume at `/data`. This ensures data persistence across container restarts [Dockerfile:93](), [compose.yml:16-17]().

Sources: [Dockerfile:1-96](), [compose.yml:9-68](), [docs/self-host/README.md:1-61](), [apps/server/src/config.rs:20-129]()

---

# Page: Domain Events & Background Workers

# Domain Events & Background Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/adapters/tauri/events.ts](apps/frontend/src/adapters/tauri/events.ts)
- [apps/frontend/src/adapters/web/events.ts](apps/frontend/src/adapters/web/events.ts)
- [apps/frontend/src/context/portfolio-sync-context.tsx](apps/frontend/src/context/portfolio-sync-context.tsx)
- [apps/frontend/src/lib/query-invalidation.ts](apps/frontend/src/lib/query-invalidation.ts)
- [apps/frontend/src/pages/settings/accounts/components/use-account-mutations.ts](apps/frontend/src/pages/settings/accounts/components/use-account-mutations.ts)
- [apps/frontend/src/use-global-event-listener.ts](apps/frontend/src/use-global-event-listener.ts)
- [apps/server/src/api/shared.rs](apps/server/src/api/shared.rs)
- [apps/server/src/domain_events/planner.rs](apps/server/src/domain_events/planner.rs)
- [apps/server/src/domain_events/queue_worker.rs](apps/server/src/domain_events/queue_worker.rs)
- [apps/server/src/domain_events/sink.rs](apps/server/src/domain_events/sink.rs)
- [apps/tauri/src/domain_events/planner.rs](apps/tauri/src/domain_events/planner.rs)
- [apps/tauri/src/domain_events/queue_worker.rs](apps/tauri/src/domain_events/queue_worker.rs)
- [apps/tauri/src/events.rs](apps/tauri/src/events.rs)
- [apps/tauri/src/listeners.rs](apps/tauri/src/listeners.rs)
- [crates/core/src/events/domain_event.rs](crates/core/src/events/domain_event.rs)
- [crates/core/src/portfolio/snapshot/quote_sync_reconciliation.rs](crates/core/src/portfolio/snapshot/quote_sync_reconciliation.rs)

</details>



Wealthfolio uses a decoupled, event-driven architecture to handle side effects of data mutations. When core services modify the database (e.g., adding an activity or updating an account), they emit `DomainEvent` objects. These events are captured by a platform-specific `DomainEventSink` and processed by a background worker that debounces events and plans complex side effects like portfolio recalculations, market data synchronization, and asset enrichment.

## System Architecture

The event system follows a "Collect → Debounce → Plan → Execute" pipeline. This ensures that rapid-fire mutations (like importing 100 activities) result in a single consolidated portfolio recalculation rather than 100 redundant ones.

### Event Data Flow

The following diagram illustrates the flow from a service mutation to the background worker and finally to the UI via Server-Sent Events (SSE) or Tauri Events.

**Diagram: Domain Event Pipeline**
```mermaid
graph TD
    subgraph "Core Logic"
        [ActivityService] -- "emit()" --> [DomainEventSink]
        [AccountService] -- "emit()" --> [DomainEventSink]
    end

    subgraph "Background Processing"
        [DomainEventSink] -- "mpsc::send" --> [queue_worker]
        [queue_worker] -- "batch events" --> [Planner]
        [Planner] -- "PortfolioJobConfig" --> [queue_worker]
        [queue_worker] -- "execute" --> [Portfolio Engine]
    end

    subgraph "Frontend Feedback"
        [Portfolio Engine] -- "emit event" --> [EventBus/Emitter]
        [EventBus/Emitter] -- "SSE/Tauri Event" --> [useGlobalEventListener]
        [useGlobalEventListener] -- "invalidate" --> [React Query]
    end

    [DomainEventSink]:::code
    [queue_worker]:::code
    [Planner]:::code
    [useGlobalEventListener]:::code

    classDef code font-family:monospace,font-weight:bold
```
**Sources:** [apps/server/src/domain_events/queue_worker.rs:1-5](), [apps/tauri/src/domain_events/queue_worker.rs:46-54](), [apps/frontend/src/use-global-event-listener.ts:41-61]()

## The DomainEvent Entity

The `DomainEvent` enum is defined in `wealthfolio-core` and represents facts about changes in the system. It is designed to be serializable to support cross-process or cross-thread communication.

| Event Variant | Description | Triggers |
| :--- | :--- | :--- |
| `ActivitiesChanged` | Activities created/updated/deleted | Portfolio Recalc, Categorization |
| `HoldingsChanged` | Snapshots manually updated | Portfolio Recalc |
| `AccountsChanged` | Account settings or status changed | Portfolio Recalc |
| `AssetsCreated` | New instruments added to DB | Asset Enrichment |
| `AssetsUpdated` | Asset metadata changed | Portfolio Recalc |
| `TrackingModeChanged`| Transition between HOLDINGS/TRANSACTIONS | Broker Sync, Portfolio Recalc |
| `DeviceSyncPullComplete`| New data pulled from remote | Full Portfolio Recalc |

**Sources:** [crates/core/src/events/domain_event.rs:13-72]()

## DomainEventSink Pattern

The `DomainEventSink` trait allows core services to remain agnostic of the execution environment (Tauri vs. Server). 

### Server Implementation (`WebDomainEventSink`)
In the Axum server, the sink uses a two-phase initialization to resolve circular dependencies between the `AccountService` and the sink itself [apps/server/src/domain_events/sink.rs:24-30](). It utilizes an `mpsc::unbounded_channel` to buffer events until the `start_worker` function is called [apps/server/src/domain_events/sink.rs:41-48]().

### Tauri Implementation
In the Tauri environment, the sink is integrated into the `ServiceContext`. It routes events to a similar `mpsc` channel processed by a tokio task spawned during application setup [apps/tauri/src/domain_events/queue_worker.rs:46-50]().

**Sources:** [apps/server/src/domain_events/sink.rs:31-34](), [apps/server/src/domain_events/sink.rs:130-138]()

## The Planner

The Planner functions are pure logic blocks that analyze a batch of events and produce an execution plan.

1.  **`plan_portfolio_job`**: Aggregates all affected `account_ids` and `asset_ids`. It also determines the `since_date` by finding the `earliest_activity_at_utc` across all events in the batch to perform incremental recalculations [apps/server/src/domain_events/planner.rs:26-55]().
2.  **`plan_asset_enrichment`**: Identifies newly created assets that need metadata (sector, region, etc.) fetched from providers [apps/tauri/src/domain_events/planner.rs:179-192]().
3.  **`plan_broker_sync`**: Identifies accounts that just enabled a tracking mode requiring a fresh fetch from the broker (e.g., `NotSet` -> `Transactions`) [apps/server/src/domain_events/planner.rs:156-189]().

**Sources:** [apps/server/src/domain_events/planner.rs:19-25](), [apps/tauri/src/domain_events/planner.rs:27-35]()

## Queue Worker Implementation

The `queue_worker` runs a loop with a **1000ms debounce window** [apps/server/src/domain_events/queue_worker.rs:25]().

### Processing Logic
When the debounce timer expires or the channel is closed, the worker:
1.  **Enrichment**: Runs `plan_asset_enrichment` and executes it immediately so metadata is available for calculations [apps/server/src/domain_events/queue_worker.rs:140-145]().
2.  **Portfolio Job**: Runs `plan_portfolio_job`. If a job is planned, it triggers a `process_portfolio_job` which handles:
    *   **Quote Reconciliation**: Updates the `QuoteService` with current holdings to ensure all active assets are being tracked [crates/core/src/portfolio/snapshot/quote_sync_reconciliation.rs:28-39]().
    *   **Market Sync**: Fetches latest prices for the planned assets [apps/server/src/api/shared.rs:175-182]().
    *   **Recalculation**: Triggers the `SnapshotService` and `ValuationService` [apps/server/src/api/shared.rs:220-230]().
3.  **Categorization**: Runs `plan_categorization_job` for spending accounts [apps/server/src/domain_events/queue_worker.rs:20-21]().

**Sources:** [apps/server/src/domain_events/queue_worker.rs:73-116](), [apps/tauri/src/domain_events/queue_worker.rs:118-125]()

## Frontend Event Handling

The frontend listens for progress events emitted by the background workers to update the UI and invalidate caches.

### `useGlobalEventListener`
This hook centralizes the response to background tasks:
*   **Toasts**: Displays loading states for "Syncing market data..." and "Calculating portfolio performance..." [apps/frontend/src/use-global-event-listener.ts:71-75](), [apps/frontend/src/use-global-event-listener.ts:119-123]().
*   **Cache Invalidation**: On `PORTFOLIO_UPDATE_COMPLETE`, it triggers a targeted invalidation of React Query keys using `shouldInvalidateAfterPortfolioUpdate` [apps/frontend/src/use-global-event-listener.ts:147-150]().

**Diagram: Code Entity Mapping (Backend to Frontend)**
```mermaid
graph LR
    subgraph "Rust Backend (Tauri/Server)"
        [MARKET_SYNC_START]:::const
        [PORTFOLIO_UPDATE_COMPLETE]:::const
        [process_portfolio_job]:::func
    end

    subgraph "Frontend Adapter Layer"
        [listenMarketSyncStart]:::func
        [listenPortfolioUpdateComplete]:::func
    end

    subgraph "React UI"
        [useGlobalEventListener]:::hook
        [queryClient.invalidateQueries]:::method
    end

    [process_portfolio_job] -- "emits" --> [MARKET_SYNC_START]
    [MARKET_SYNC_START] -- "bridge" --> [listenMarketSyncStart]
    [listenMarketSyncStart] -- "triggers" --> [useGlobalEventListener]
    [PORTFOLIO_UPDATE_COMPLETE] -- "bridge" --> [listenPortfolioUpdateComplete]
    [listenPortfolioUpdateComplete] -- "triggers" --> [queryClient.invalidateQueries]

    classDef const font-family:monospace,font-style:italic
    classDef func font-family:monospace
    classDef hook font-family:monospace,font-weight:bold
    classDef method font-family:monospace
```
**Sources:** [apps/frontend/src/adapters/tauri/events.ts:46-58](), [apps/frontend/src/use-global-event-listener.ts:141-150](), [apps/server/src/api/shared.rs:126-130]()

## Environment Differences

| Feature | Tauri (Desktop/Mobile) | Axum Server (Self-Hosted) |
| :--- | :--- | :--- |
| **Communication** | `tauri::Emitter` [apps/tauri/src/domain_events/queue_worker.rs:12]() | `EventBus` (SSE) [apps/server/src/domain_events/sink.rs:18]() |
| **Worker Context** | `ServiceContext` [apps/tauri/src/domain_events/queue_worker.rs:26]() | `AppState` / `QueueWorkerDeps` [apps/server/src/domain_events/queue_worker.rs:28]() |
| **Concurrency** | Single local user worker | Multi-user shared worker |
| **Triggering** | Direct IPC listeners [apps/tauri/src/listeners.rs:22-34]() | REST API triggers [apps/server/src/api/shared.rs:88-94]() |

**Sources:** [apps/server/src/domain_events/sink.rs:89-105](), [apps/tauri/src/domain_events/queue_worker.rs:46-50]()

---

# Page: SQLite Storage Layer & Migrations

# SQLite Storage Layer & Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/accounts/accounts_model.rs](crates/core/src/accounts/accounts_model.rs)
- [crates/core/src/accounts/accounts_traits.rs](crates/core/src/accounts/accounts_traits.rs)
- [crates/core/src/accounts/mod.rs](crates/core/src/accounts/mod.rs)
- [crates/core/src/activities/compiler.rs](crates/core/src/activities/compiler.rs)
- [crates/core/src/lots/mod.rs](crates/core/src/lots/mod.rs)
- [crates/core/src/portfolio/allocation_targets/drift_service.rs](crates/core/src/portfolio/allocation_targets/drift_service.rs)
- [crates/core/src/portfolio/allocation_targets/target_service.rs](crates/core/src/portfolio/allocation_targets/target_service.rs)
- [crates/core/src/portfolio/allocation_targets/validation.rs](crates/core/src/portfolio/allocation_targets/validation.rs)
- [crates/core/src/portfolio/performance/flow_classifier.rs](crates/core/src/portfolio/performance/flow_classifier.rs)
- [crates/core/src/portfolio/performance/mod.rs](crates/core/src/portfolio/performance/mod.rs)
- [crates/core/src/portfolio/snapshot/holdings_calculator.rs](crates/core/src/portfolio/snapshot/holdings_calculator.rs)
- [crates/core/src/portfolio/snapshot/holdings_calculator_tests.rs](crates/core/src/portfolio/snapshot/holdings_calculator_tests.rs)
- [crates/core/src/portfolio/snapshot/positions_model.rs](crates/core/src/portfolio/snapshot/positions_model.rs)
- [crates/core/src/portfolio/snapshot/snapshot_service.rs](crates/core/src/portfolio/snapshot/snapshot_service.rs)
- [crates/core/src/portfolio/snapshot/snapshot_service_tests.rs](crates/core/src/portfolio/snapshot/snapshot_service_tests.rs)
- [crates/core/src/portfolio/snapshot/snapshot_traits.rs](crates/core/src/portfolio/snapshot/snapshot_traits.rs)
- [crates/storage-sqlite/migrations/2026-05-19-000001_lots_and_snapshot_positions/up.sql](crates/storage-sqlite/migrations/2026-05-19-000001_lots_and_snapshot_positions/up.sql)
- [crates/storage-sqlite/migrations/2026-05-25-000002_allocation_targets/down.sql](crates/storage-sqlite/migrations/2026-05-25-000002_allocation_targets/down.sql)
- [crates/storage-sqlite/migrations/2026-05-25-000002_allocation_targets/up.sql](crates/storage-sqlite/migrations/2026-05-25-000002_allocation_targets/up.sql)
- [crates/storage-sqlite/migrations/2026-05-26-000001_lot_disposals/down.sql](crates/storage-sqlite/migrations/2026-05-26-000001_lot_disposals/down.sql)
- [crates/storage-sqlite/migrations/2026-05-26-000001_lot_disposals/up.sql](crates/storage-sqlite/migrations/2026-05-26-000001_lot_disposals/up.sql)
- [crates/storage-sqlite/src/accounts/mod.rs](crates/storage-sqlite/src/accounts/mod.rs)
- [crates/storage-sqlite/src/accounts/model.rs](crates/storage-sqlite/src/accounts/model.rs)
- [crates/storage-sqlite/src/accounts/repository.rs](crates/storage-sqlite/src/accounts/repository.rs)
- [crates/storage-sqlite/src/db/mod.rs](crates/storage-sqlite/src/db/mod.rs)
- [crates/storage-sqlite/src/lots.rs](crates/storage-sqlite/src/lots.rs)
- [crates/storage-sqlite/src/portfolio/allocation_targets/mod.rs](crates/storage-sqlite/src/portfolio/allocation_targets/mod.rs)
- [crates/storage-sqlite/src/portfolio/allocation_targets/model.rs](crates/storage-sqlite/src/portfolio/allocation_targets/model.rs)
- [crates/storage-sqlite/src/portfolio/allocation_targets/repository.rs](crates/storage-sqlite/src/portfolio/allocation_targets/repository.rs)
- [crates/storage-sqlite/src/portfolio/snapshot/repository.rs](crates/storage-sqlite/src/portfolio/snapshot/repository.rs)
- [crates/storage-sqlite/src/schema.rs](crates/storage-sqlite/src/schema.rs)
- [crates/storage-sqlite/src/spending/categorization_rules.rs](crates/storage-sqlite/src/spending/categorization_rules.rs)
- [crates/storage-sqlite/src/spending/deterministic_ids.rs](crates/storage-sqlite/src/spending/deterministic_ids.rs)

</details>



The `storage-sqlite` crate provides the durable persistence layer for Wealthfolio. It utilizes the **Diesel ORM** for type-safe relational queries and a specialized **Write Actor** pattern to manage SQLite's concurrency limitations (specifically the single-writer constraint of WAL mode).

## Database Architecture & Connection Management

The storage layer is centered around a connection pool and a background worker for write operations. Wealthfolio uses SQLite in **Write-Ahead Logging (WAL)** mode to allow multiple concurrent readers while a single writer is active.

### Connection Pool
The system initializes a `DbPool` using `r2d2` with a `ConnectionManager` for `SqliteConnection` [crates/storage-sqlite/src/db/mod.rs:26-27]().
*   **Initialization**: The `init` function ensures the database directory exists and sets critical PRAGMAs: `journal_mode = WAL`, `foreign_keys = ON`, and `busy_timeout = 30000` [crates/storage-sqlite/src/db/mod.rs:32-46]().
*   **Pool Configuration**: The pool is configured with a maximum of 8 connections and a minimum of 1 idle connection to ensure responsiveness [crates/storage-sqlite/src/db/mod.rs:51-61]().

### The Write Actor Pattern
Because SQLite only supports one writer at a time, Wealthfolio implements a `WriteHandle` [crates/storage-sqlite/src/db/mod.rs:29-30](). This handle communicates with a `write_actor` (a dedicated thread or task) that serializes all `INSERT`, `UPDATE`, and `DELETE` operations.
*   **Serialized Writes**: All mutations are sent to the actor, preventing "database is locked" errors during high-concurrency events like bulk CSV imports or portfolio recalculations.
*   **Transactional Execution**: The `exec_tx` method allows callers to execute multiple Diesel operations within a single ACID transaction on the writer thread [crates/storage-sqlite/src/portfolio/allocation_targets/repository.rs:81-90]().

### Data Flow: Query vs. Command
The system follows a pattern where read-only repositories use the `DbPool` directly for immediate execution, while write-capable repositories utilize the `WriteHandle`.

Title: SQLite Concurrency and Persistence Flow
```mermaid
graph TD
    subgraph "Core Service Layer"
        Service["Service (e.g., SnapshotService)"]
    end

    subgraph "storage-sqlite Crate"
        Repo["Repository Implementation"]
        Pool["DbPool (r2d2)"]
        Handle["WriteHandle"]
        Actor["Write Actor (Single Thread)"]
        Schema["schema.rs (Diesel DSL)"]
    end

    subgraph "SQLite DB"
        DB[("app.db (WAL Mode)")]
    end

    Service -->|"Read Request"| Repo
    Repo -->|"get_connection()"| Pool
    Pool -->|"Read-only Connection"| DB

    Service -->|"Write Request"| Repo
    Repo -->|"exec_tx() / exec()"| Handle
    Handle -->|"MPSC Message"| Actor
    Actor -->|"Exclusive Write Connection"| DB
    
    Repo -.->|"Uses DSL"| Schema
```
Sources: [crates/storage-sqlite/src/db/mod.rs:51-61](), [crates/storage-sqlite/src/db/write_actor.rs:1-50](), [crates/storage-sqlite/src/portfolio/snapshot/repository.rs:21-24]()

## Diesel ORM & Schema Definition

Wealthfolio uses the Diesel DSL (Domain Specific Language) to map Rust structs to SQLite tables.

### Schema DSL (`schema.rs`)
The `schema.rs` file is automatically generated and defines the table structures used by the ORM. Key tables include:
*   `accounts`: Core financial account metadata [crates/storage-sqlite/src/schema.rs:3-22]().
*   `activities`: The ledger of all financial transactions [crates/storage-sqlite/src/schema.rs:24-54]().
*   `assets`: Market instrument definitions [crates/storage-sqlite/src/schema.rs:133-151]().
*   `holdings_snapshots`: JSON-blob snapshots of account states [crates/storage-sqlite/src/schema.rs:280-294]().
*   `lots`: Relational tax lot tracking for FIFO/LIFO calculations [crates/storage-sqlite/src/schema.rs:308-333]().

### Model Mapping
Repositories typically define internal "DB models" (e.g., `AccountStateSnapshotDB`) that implement Diesel traits like `Queryable`, `Insertable`, and `AsChangeset` [crates/storage-sqlite/src/portfolio/allocation_targets/model.rs:7-24](). These are converted to/from Domain entities defined in `wealthfolio-core`.

Title: Mapping Core Entities to SQLite Storage
```mermaid
classDiagram
    class Domain_AllocationTarget {
        +String id
        +String name
        +ScopeType scope_type
    }
    class AllocationTargetDB {
        <<Diesel Model>>
        +String id
        +String name
        +String scope_type
        +From(AllocationTarget)
        +TryFrom(AllocationTargetDB)
    }
    class schema_allocation_targets {
        <<Diesel Table>>
        +id : Text
        +name : Text
        +scope_type : Text
    }

    Domain_AllocationTarget ..> AllocationTargetDB : "Converted via From/TryFrom"
    AllocationTargetDB --|> schema_allocation_targets : "Maps to"
```
Sources: [crates/storage-sqlite/src/portfolio/allocation_targets/model.rs:7-67](), [crates/storage-sqlite/src/schema.rs:260-275]()

## Migration Management

Migrations are managed using `diesel_migrations` and are embedded into the binary for seamless execution on startup.

### Migration Lifecycle
1.  **Embedding**: Migrations located in `crates/storage-sqlite/migrations/` are embedded using `embed_migrations!()` [crates/storage-sqlite/src/db/mod.rs:21]().
2.  **Execution**: The `run_migrations` function is called during application boot [crates/storage-sqlite/src/db/mod.rs:63]().
3.  **Optimization**: During migrations, the system temporarily disables foreign keys and sets `synchronous = OFF` to maximize performance, restoring them immediately after [crates/storage-sqlite/src/db/mod.rs:67-106]().
4.  **Checkpointing**: After migrations, a `WAL_CHECKPOINT(TRUNCATE)` is issued to flush the log into the main database file [crates/storage-sqlite/src/db/mod.rs:109-111]().

### Evolution Example: Tax Lots
The system recently evolved from storing positions solely as JSON blobs in `holdings_snapshots` to a fully relational `lots` table.
*   **Migration `2026-05-19-000001_lots_and_snapshot_positions`**: Introduced the `lots` table to support incremental lot maintenance [crates/storage-sqlite/migrations/2026-05-19-000001_lots_and_snapshot_positions/up.sql:1-20]().
*   **Migration `2026-05-26-000001_lot_disposals`**: Added tracking for realized gains/losses per lot slice [crates/storage-sqlite/migrations/2026-05-26-000001_lot_disposals/up.sql:1-15]().

Sources: [crates/storage-sqlite/src/db/mod.rs:63-126](), [crates/storage-sqlite/src/schema.rs:308-333]()

## Key Repository Implementations

### SnapshotRepository
Responsible for persisting the output of the `SnapshotService`.
*   **Dual-Write Strategy**: It saves the `AccountStateSnapshot` (containing the `positions` JSON blob) and simultaneously writes to the relational `snapshot_positions` table [crates/storage-sqlite/src/portfolio/snapshot/repository.rs:34-76]().
*   **Efficient Lookups**: Uses complex SQL with `ROW_NUMBER() OVER (PARTITION BY ...)` to find the latest snapshots across multiple accounts before a specific date [crates/storage-sqlite/src/portfolio/snapshot/repository.rs:132-181]().

### LotRepository
Manages the lifecycle of tax lots.
*   **`sync_lots_for_account`**: A critical function that performs incremental updates. It upserts open lots, removes stale ones, and marks closures within a single transaction [crates/storage-sqlite/src/lots.rs:231-270]().
*   **Relational Mapping**: Maps `LotRecord` (Domain) to `LotRecordDB` (Diesel) to handle precision-sensitive fields like `remaining_quantity` and `cost_per_unit` as Strings to avoid SQLite floating-point issues [crates/storage-sqlite/src/lots.rs:31-56]().

### AllocationTargetRepository
Manages rebalancing targets and their associated weights.
*   **Atomic Replacement**: When saving weights for a target, it calculates the delta between existing and incoming IDs to perform a clean replacement within a transaction [crates/storage-sqlite/src/portfolio/allocation_targets/repository.rs:161-200]().

Sources: [crates/storage-sqlite/src/portfolio/snapshot/repository.rs:34-181](), [crates/storage-sqlite/src/lots.rs:231-270](), [crates/storage-sqlite/src/portfolio/allocation_targets/repository.rs:78-127]()

---

# Page: Portfolio Engine

# Portfolio Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/pages/asset/alternative-assets/components/alternative-asset-quick-add-schema.ts](apps/frontend/src/pages/asset/alternative-assets/components/alternative-asset-quick-add-schema.ts)
- [apps/frontend/src/pages/asset/alternative-assets/components/update-valuation-schema.ts](apps/frontend/src/pages/asset/alternative-assets/components/update-valuation-schema.ts)
- [apps/tauri/src/commands/alternative_assets.rs](apps/tauri/src/commands/alternative_assets.rs)
- [crates/core/src/accounts/accounts_constants.rs](crates/core/src/accounts/accounts_constants.rs)
- [crates/core/src/activities/compiler.rs](crates/core/src/activities/compiler.rs)
- [crates/core/src/lots/mod.rs](crates/core/src/lots/mod.rs)
- [crates/core/src/portfolio/holdings/holdings_model.rs](crates/core/src/portfolio/holdings/holdings_model.rs)
- [crates/core/src/portfolio/holdings/holdings_service.rs](crates/core/src/portfolio/holdings/holdings_service.rs)
- [crates/core/src/portfolio/holdings/holdings_valuation_service_tests.rs](crates/core/src/portfolio/holdings/holdings_valuation_service_tests.rs)
- [crates/core/src/portfolio/net_worth/net_worth_model.rs](crates/core/src/portfolio/net_worth/net_worth_model.rs)
- [crates/core/src/portfolio/net_worth/net_worth_service.rs](crates/core/src/portfolio/net_worth/net_worth_service.rs)
- [crates/core/src/portfolio/net_worth/net_worth_service_tests.rs](crates/core/src/portfolio/net_worth/net_worth_service_tests.rs)
- [crates/core/src/portfolio/performance/flow_classifier.rs](crates/core/src/portfolio/performance/flow_classifier.rs)
- [crates/core/src/portfolio/performance/mod.rs](crates/core/src/portfolio/performance/mod.rs)
- [crates/core/src/portfolio/snapshot/holdings_calculator.rs](crates/core/src/portfolio/snapshot/holdings_calculator.rs)
- [crates/core/src/portfolio/snapshot/holdings_calculator_tests.rs](crates/core/src/portfolio/snapshot/holdings_calculator_tests.rs)
- [crates/core/src/portfolio/snapshot/positions_model.rs](crates/core/src/portfolio/snapshot/positions_model.rs)
- [crates/core/src/portfolio/snapshot/snapshot_service.rs](crates/core/src/portfolio/snapshot/snapshot_service.rs)
- [crates/core/src/portfolio/snapshot/snapshot_service_tests.rs](crates/core/src/portfolio/snapshot/snapshot_service_tests.rs)
- [crates/core/src/portfolio/snapshot/snapshot_traits.rs](crates/core/src/portfolio/snapshot/snapshot_traits.rs)
- [crates/storage-sqlite/migrations/2026-05-19-000001_lots_and_snapshot_positions/up.sql](crates/storage-sqlite/migrations/2026-05-19-000001_lots_and_snapshot_positions/up.sql)
- [crates/storage-sqlite/src/lots.rs](crates/storage-sqlite/src/lots.rs)
- [crates/storage-sqlite/src/portfolio/snapshot/repository.rs](crates/storage-sqlite/src/portfolio/snapshot/repository.rs)

</details>



The Portfolio Engine is the core computational heart of Wealthfolio. It transforms raw financial activities into a time-series of account states, manages tax lots, calculates live valuations, and derives performance metrics. It is designed to handle multi-currency portfolios with support for both traditional investments and alternative assets.

## Overview Pipeline

The engine operates as a multi-stage pipeline where data flows from activities to snapshots, then to holdings, and finally to performance analytics.

```mermaid
graph TD
    subgraph "Data Ingestion"
        A["Activity (Raw)"] --> B["ActivityService"]
        B --> C["ActivityCompiler"]
    end

    subgraph "State Reconstruction"
        C --> D["HoldingsCalculator"]
        D --> E["AccountStateSnapshot"]
        E --> F["SnapshotRepository"]
    end

    subgraph "Valuation & Analytics"
        F --> G["HoldingsService"]
        G --> H["HoldingsValuationService"]
        H --> I["NetWorthService"]
        H --> J["PerformanceService"]
    end

    subgraph "Storage Entities"
        F -.-> K[("holdings_snapshots")]
        D -.-> L[("lots")]
    end

    style A fill:none
    style K fill:none
    style L fill:none
```
**Sources:** [crates/core/src/portfolio/snapshot/snapshot_service.rs:1-115](), [crates/core/src/portfolio/holdings/holdings_service.rs:1-60]()

---

## 3.1 Activity Management & Lifecycle
Activities are the "source of truth" for transaction-based accounts. The `ActivityService` handles the normalization of raw data into a consistent taxonomy (e.g., `BUY`, `SELL`, `DIVIDEND`, `TRANSFER`). Before calculation, the `ActivityCompiler` expands complex activities like DRIPs into their constituent components.

For details, see [Activity Management & Lifecycle](#3.1).

**Sources:** [crates/core/src/activities/compiler.rs:1-50](), [crates/core/src/portfolio/snapshot/snapshot_service.rs:6-8]()

---

## 3.2 Snapshot Engine & Tax Lots
The `SnapshotService` orchestrates the reconstruction of an account's history. It uses the `HoldingsCalculator` state machine to process activities chronologically, maintaining a set of `Lot` records.

*   **Recalculation Modes:** Supports `Full`, `IncrementalFromLast`, and `SinceDate(date)` [crates/core/src/portfolio/snapshot/snapshot_service.rs:32-40]().
*   **Tax Lots:** Tracks acquisition dates and costs per share. It supports FIFO disposal and handles corporate actions like splits via `split_ratio` [crates/storage-sqlite/src/lots.rs:50-55]().
*   **Dual-Write:** The engine writes state both as a JSON blob in `holdings_snapshots` and as relational rows in the `lots` table [crates/storage-sqlite/src/portfolio/snapshot/repository.rs:68-72]().

For details, see [Snapshot Engine & Tax Lots](#3.2).

**Sources:** [crates/core/src/portfolio/snapshot/snapshot_service.rs:30-115](), [crates/core/src/portfolio/snapshot/holdings_calculator.rs:73-90](), [crates/storage-sqlite/src/lots.rs:1-56]()

---

## 3.3 Holdings, Valuation & Net Worth
While snapshots store historical "frozen" data (quantities and costs), the `HoldingsService` and `HoldingsValuationService` provide the live view.

*   **Valuation:** Integrates with `FxService` and `QuoteService` to calculate current market values in the user's base currency [crates/core/src/portfolio/holdings/holdings_valuation_service_tests.rs:10-18]().
*   **Net Worth:** The `NetWorthService` aggregates assets (Investments, Cash, Property, etc.) and liabilities to provide a total wealth summary [crates/core/src/portfolio/net_worth/net_worth_service.rs:29-37]().
*   **Staleness:** Detects stale valuations if market data hasn't been updated within a threshold (default 90 days) [crates/core/src/portfolio/net_worth/net_worth_service.rs:25-26]().

For details, see [Holdings, Valuation & Net Worth](#3.3).

**Sources:** [crates/core/src/portfolio/holdings/holdings_service.rs:23-52](), [crates/core/src/portfolio/net_worth/net_worth_service.rs:1-60]()

---

## 3.4 Performance Analytics
The `PerformanceService` derives return metrics from the historical snapshots and market valuations. It distinguishes between internal flows (e.g., transfers between accounts) and external flows (contributions/withdrawals) using the `FlowClassifier` to ensure accurate return calculations.

*   **Metrics:** Calculates Time-Weighted Return (TWR) and Internal Rate of Return (IRR).
*   **Net Contribution:** Tracks the cumulative capital invested versus current market value [crates/core/src/portfolio/snapshot/positions_model.rs:1-30]().

For details, see [Performance Analytics](#3.4).

**Sources:** [crates/core/src/portfolio/performance/mod.rs:1-50](), [crates/core/src/portfolio/performance/flow_classifier.rs:1-40]()

---

## 3.5 Allocation Targets & Portfolio Rebalancing
The allocation system allows users to define target weights for their portfolio based on asset classifications (Sector, Region, Asset Class). The `DriftService` calculates the variance between current holdings and targets.

*   **Rebalancing:** Uses a greedy optimization algorithm to suggest trades that minimize drift.
*   **Scenarios:** Supports "Cash Flow Only" or "Sell to Rebalance" modes to model different investment strategies.

For details, see [Allocation Targets & Portfolio Rebalancing](#3.5).

**Sources:** [crates/core/src/portfolio/holdings/holdings_model.rs:124-126]()

---

## System Mapping: Code Entities

This diagram maps the high-level Portfolio Engine concepts to the specific Rust traits and structs that implement them.

```mermaid
classDiagram
    class SnapshotServiceTrait {
        <<interface>>
        recalculate_holdings_snapshots()
        get_daily_holdings_snapshots()
    }
    class SnapshotService {
        holdings_calculator: HoldingsCalculator
        snapshot_repository: SnapshotRepositoryTrait
    }
    class HoldingsCalculator {
        fx_service: FxServiceTrait
        transfer_lots_cache: Mutex
        calculate_state()
    }
    class LotRepositoryTrait {
        <<interface>>
        sync_lots_for_account()
        get_asset_lot_view()
    }
    class NetWorthService {
        calculate_market_value()
        categorize_by_asset_kind()
    }

    SnapshotServiceTrait <|.. SnapshotService
    SnapshotService *-- HoldingsCalculator
    SnapshotService --> SnapshotRepositoryTrait
    HoldingsCalculator --> LotRepositoryTrait
    NetWorthService --> SnapshotRepositoryTrait
```
**Sources:** [crates/core/src/portfolio/snapshot/snapshot_service.rs:43-115](), [crates/core/src/portfolio/snapshot/holdings_calculator.rs:73-90](), [crates/core/src/portfolio/net_worth/net_worth_service.rs:29-37](), [crates/storage-sqlite/src/lots.rs:108-160]()

---

# Page: Activity Management & Lifecycle

# Activity Management & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/features/spending/components/cash-activity-form.tsx](apps/frontend/src/features/spending/components/cash-activity-form.tsx)
- [apps/frontend/src/features/spending/components/events-card.test.tsx](apps/frontend/src/features/spending/components/events-card.test.tsx)
- [apps/frontend/src/features/spending/components/quick-event-popover.tsx](apps/frontend/src/features/spending/components/quick-event-popover.tsx)
- [apps/frontend/src/features/spending/components/spending-transactions-tab.tsx](apps/frontend/src/features/spending/components/spending-transactions-tab.tsx)
- [apps/frontend/src/pages/activity/activity-page.tsx](apps/frontend/src/pages/activity/activity-page.tsx)
- [apps/frontend/src/pages/activity/components/activity-form.tsx](apps/frontend/src/pages/activity/components/activity-form.tsx)
- [apps/frontend/src/pages/activity/components/forms/fields/__tests__/account-select.test.tsx](apps/frontend/src/pages/activity/components/forms/fields/__tests__/account-select.test.tsx)
- [apps/frontend/src/pages/activity/components/forms/fields/account-select.tsx](apps/frontend/src/pages/activity/components/forms/fields/account-select.tsx)
- [apps/frontend/src/pages/activity/utils/url-filters.test.ts](apps/frontend/src/pages/activity/utils/url-filters.test.ts)
- [apps/frontend/src/pages/activity/utils/url-filters.ts](apps/frontend/src/pages/activity/utils/url-filters.ts)
- [crates/connect/src/broker/mapping.rs](crates/connect/src/broker/mapping.rs)
- [crates/core/src/activities/activities_constants.rs](crates/core/src/activities/activities_constants.rs)
- [crates/core/src/activities/activities_model.rs](crates/core/src/activities/activities_model.rs)
- [crates/core/src/activities/activities_model_tests.rs](crates/core/src/activities/activities_model_tests.rs)
- [crates/core/src/activities/activities_service.rs](crates/core/src/activities/activities_service.rs)
- [crates/core/src/activities/activities_service_tests.rs](crates/core/src/activities/activities_service_tests.rs)
- [crates/core/src/activities/activities_traits.rs](crates/core/src/activities/activities_traits.rs)
- [crates/core/src/health/checks/transfer_integrity.rs](crates/core/src/health/checks/transfer_integrity.rs)
- [crates/core/src/limits/limits_service.rs](crates/core/src/limits/limits_service.rs)
- [crates/core/src/quotes/service.rs](crates/core/src/quotes/service.rs)
- [crates/storage-sqlite/migrations/2026-03-18-000001_remove_income_fallback_quotes/down.sql](crates/storage-sqlite/migrations/2026-03-18-000001_remove_income_fallback_quotes/down.sql)
- [crates/storage-sqlite/migrations/2026-03-18-000001_remove_income_fallback_quotes/up.sql](crates/storage-sqlite/migrations/2026-03-18-000001_remove_income_fallback_quotes/up.sql)
- [crates/storage-sqlite/src/activities/model.rs](crates/storage-sqlite/src/activities/model.rs)
- [crates/storage-sqlite/src/activities/repository.rs](crates/storage-sqlite/src/activities/repository.rs)
- [e2e/02-activities.spec.ts](e2e/02-activities.spec.ts)

</details>



The `ActivityService` is the central pipeline for ingesting, validating, and normalizing financial transactions. It acts as the gatekeeper for the `activities` table, ensuring that data from disparate sources (manual entry, CSV imports, and automated broker syncs) is transformed into a consistent canonical format before it reaches the Snapshot Engine.

## Activity Pipeline & Normalization

Every activity entering the system, whether via `create_activity` or bulk import, passes through a normalization layer in `ActivityService`. This ensures economic signs are consistent and mandatory fields are populated.

*   **Economic Sign Normalization**: The service enforces absolute values for `quantity`, `unit_price`, `amount`, and `fee` during ingestion [crates/core/src/activities/activities_service.rs:130-135](). The actual impact (inflow vs. outflow) is determined by the `ActivityType` during portfolio calculation.
*   **Subtype Canonicalization**: Subtypes like `DRIP` or `STAKING_REWARD` are trimmed and converted to a standard uppercase format [crates/core/src/activities/activities_service.rs:147-154]().
*   **Validation**: The service validates that "asset-backed income" (like Dividends or Interest) has the correct combination of quantity and price if applicable [crates/core/src/activities/activities_service.rs:179-189]().

### Activity Ingestion Data Flow
The following diagram illustrates how a raw activity is processed into a stored entity.

**Diagram: Activity Ingestion Pipeline**
```mermaid
graph TD
    subgraph "Input Sources"
        A["Manual Entry (UI)"]
        B["CSV Import Wizard"]
        C["Broker Sync (Connect)"]
    end

    subgraph "ActivityService Pipeline"
        D["normalize_new_activity_economic_signs"]
        E["Asset & Currency Resolution"]
        F["compute_idempotency_key"]
        G["validate_new_activity_income_values"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H[("ActivityRepository (SQLite)")]
    
    subgraph "Side Effects"
        H --> I["DomainEvent::ActivityCreated"]
        I --> J["Snapshot Recalculation"]
    end
```
Sources: [crates/core/src/activities/activities_service.rs:102-135](), [crates/core/src/activities/activities_service.rs:179-195]()

## Taxonomy: ActivityType & Status

Wealthfolio uses a strict taxonomy to classify financial movements. The `ActivityType` is a closed set of 14 canonical types that the portfolio engine understands [crates/core/src/activities/activities_model.rs:109-110]().

### Activity Status Lifecycle
Activities transition through several states defined in `ActivityStatus` [crates/core/src/activities/activities_model.rs:89-97]():
*   **`POSTED`**: The default state. These activities are live and affect all balance and performance calculations [crates/core/src/activities/activities_model.rs:181-183]().
*   **`PENDING`**: Used for transactions awaiting settlement.
*   **`DRAFT`**: Used during imports or for user-created transactions not yet finalized.
*   **`VOID`**: A soft-delete state for cancelled or reversed transactions.

### Asset vs. Cash Activities
The system distinguishes between activities that involve an instrument and those that are pure cash movements:
*   **Asset-Backed**: Requires an `asset_id`. Includes `BUY`, `SELL`, `DIVIDEND`, and `SPLIT` [crates/core/src/activities/activities_model.rs:105-106]().
*   **Pure Cash**: `asset_id` is `NULL`. Includes `DEPOSIT`, `WITHDRAWAL`, and `CASH_FEE` [crates/core/src/activities/activities_model.rs:106]().

Sources: [crates/core/src/activities/activities_model.rs:89-114](), [crates/core/src/activities/activities_model.rs:180-183]()

## Resolution: Assets & Currencies

During ingestion, the system must resolve human-readable symbols (e.g., "AAPL") into internal `Asset` entities and ensure currency consistency.

*   **Asset Resolution**: The `AssetService` is called to find or create a minimal asset based on the symbol, exchange MIC, and instrument type [crates/core/src/activities/activities_service.rs:22-27]().
*   **Currency Resolution**: If an activity is in a currency different from the account's base currency, an `fx_rate` is required. The `FxService` provides the normalization rules for minor-unit currencies (e.g., GBX vs GBP) [crates/core/src/fx/currency.rs:30-30]().
*   **Quote Currency Reconcilliation**: If a provider returns a quote in a different unit than the asset's stored currency (e.g., a stock in USD but the quote in US Cents), the system reconciles these using `reconcile_quote_currency` [crates/core/src/quotes/service.rs:105-109]().

Sources: [crates/core/src/activities/activities_service.rs:22-27](), [crates/core/src/quotes/service.rs:105-109]()

## Deduplication & Idempotency

To prevent duplicate transactions during repeated CSV imports or broker syncs, Wealthfolio uses **Idempotency Keys**.

The function `compute_idempotency_key` generates a stable hash based on the core economic data of a transaction:
1.  Account ID
2.  Activity Date
3.  Activity Type
4.  Quantity and Amount
5.  Asset ID (if applicable)

If a new activity matches an existing `idempotency_key` in the same account, the system can skip the insert or update the existing record depending on the `ImportRunMode` [crates/core/src/activities/activities_service.rs:17-21]().

Sources: [crates/core/src/activities/activities_service.rs:17-21](), [crates/storage-sqlite/src/activities/repository.rs:119-120]()

## Internal Transfer Pairs

Transfers are modeled as two distinct activities: a `TRANSFER_OUT` from the source account and a `TRANSFER_IN` to the destination account.

*   **Securities Transfers**: For transfers of stocks or crypto, the `amount` column in the database is kept `NULL` to ensure the `quantity * unit_price` remains the single source of truth [crates/core/src/activities/activities_service.rs:44-56]().
*   **Transfer Metadata**: The system stores a `source_group_id` or uses metadata to link the two sides of a transfer, allowing the UI to display them as a single logical "Transfer" event [crates/storage-sqlite/src/activities/repository.rs:180-203]().

Sources: [crates/core/src/activities/activities_service.rs:44-56](), [crates/storage-sqlite/src/activities/repository.rs:180-203]()

## Broker Sync & User Protection

When activities are ingested via **Wealthfolio Connect** (broker sync), they are subject to specific protection logic to prevent automated syncs from overwriting manual user corrections.

### The 'user-modified' Flag
The `is_user_modified` flag (stored as an integer in SQLite) tracks whether a user has manually edited an activity originally fetched from a broker [crates/storage-sqlite/src/activities/model.rs:123-123]().

*   **Protection**: If `is_user_modified` is true, subsequent sync runs are prohibited from changing the "economic" fields (quantity, amount, date) of that activity [crates/core/src/activities/activities_model.rs:154-155]().
*   **Review Flag**: If a broker sync results in a low-confidence mapping (confidence score < 0.7), the `needs_review` flag is set to `true`, prompting the user to verify the transaction in the UI [crates/connect/src/broker/mapping.rs:20-25]().

**Diagram: Broker Sync Ingestion Logic**
```mermaid
graph TD
    subgraph "Broker Data (Connect API)"
        A["UniversalActivity"]
    end

    subgraph "storage-sqlite Logic"
        B{"Activity Exists?"}
        C{"is_user_modified?"}
        D["Update Non-Economic Metadata"]
        E["Full Upsert"]
        F["Create New Activity"]
    end

    A --> B
    B -- "Yes" --> C
    C -- "True" --> D
    C -- "False" --> E
    B -- "No" --> F
    
    D --> G["needs_review Flagging"]
    E --> G
    F --> G
```
Sources: [crates/storage-sqlite/src/activities/repository.rs:92-121](), [crates/connect/src/broker/mapping.rs:25-57](), [crates/core/src/activities/activities_model.rs:154-158]()

---

# Page: Snapshot Engine & Tax Lots

# Snapshot Engine & Tax Lots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/accounts/accounts_model.rs](crates/core/src/accounts/accounts_model.rs)
- [crates/core/src/accounts/accounts_traits.rs](crates/core/src/accounts/accounts_traits.rs)
- [crates/core/src/accounts/mod.rs](crates/core/src/accounts/mod.rs)
- [crates/core/src/activities/compiler.rs](crates/core/src/activities/compiler.rs)
- [crates/core/src/lots/mod.rs](crates/core/src/lots/mod.rs)
- [crates/core/src/portfolio/performance/flow_classifier.rs](crates/core/src/portfolio/performance/flow_classifier.rs)
- [crates/core/src/portfolio/performance/mod.rs](crates/core/src/portfolio/performance/mod.rs)
- [crates/core/src/portfolio/snapshot/holdings_calculator.rs](crates/core/src/portfolio/snapshot/holdings_calculator.rs)
- [crates/core/src/portfolio/snapshot/holdings_calculator_tests.rs](crates/core/src/portfolio/snapshot/holdings_calculator_tests.rs)
- [crates/core/src/portfolio/snapshot/positions_model.rs](crates/core/src/portfolio/snapshot/positions_model.rs)
- [crates/core/src/portfolio/snapshot/snapshot_service.rs](crates/core/src/portfolio/snapshot/snapshot_service.rs)
- [crates/core/src/portfolio/snapshot/snapshot_service_tests.rs](crates/core/src/portfolio/snapshot/snapshot_service_tests.rs)
- [crates/core/src/portfolio/snapshot/snapshot_traits.rs](crates/core/src/portfolio/snapshot/snapshot_traits.rs)
- [crates/storage-sqlite/migrations/2026-05-19-000001_lots_and_snapshot_positions/up.sql](crates/storage-sqlite/migrations/2026-05-19-000001_lots_and_snapshot_positions/up.sql)
- [crates/storage-sqlite/migrations/2026-05-26-000001_lot_disposals/down.sql](crates/storage-sqlite/migrations/2026-05-26-000001_lot_disposals/down.sql)
- [crates/storage-sqlite/migrations/2026-05-26-000001_lot_disposals/up.sql](crates/storage-sqlite/migrations/2026-05-26-000001_lot_disposals/up.sql)
- [crates/storage-sqlite/src/accounts/mod.rs](crates/storage-sqlite/src/accounts/mod.rs)
- [crates/storage-sqlite/src/accounts/model.rs](crates/storage-sqlite/src/accounts/model.rs)
- [crates/storage-sqlite/src/accounts/repository.rs](crates/storage-sqlite/src/accounts/repository.rs)
- [crates/storage-sqlite/src/db/mod.rs](crates/storage-sqlite/src/db/mod.rs)
- [crates/storage-sqlite/src/lots.rs](crates/storage-sqlite/src/lots.rs)
- [crates/storage-sqlite/src/portfolio/snapshot/repository.rs](crates/storage-sqlite/src/portfolio/snapshot/repository.rs)

</details>



The Snapshot Engine is the core state machine responsible for transforming a linear stream of activities into point-in-time portfolio states. It calculates holdings, cost basis, and manages the lifecycle of tax lots using a deterministic replay pipeline.

## Snapshot Service & Recalculation Pipeline

The `SnapshotService` orchestrates the generation of `AccountStateSnapshot` records. It supports three distinct recalculation modes to balance performance and data integrity.

### Recalculation Modes
The `SnapshotRecalcMode` enum [crates/core/src/portfolio/snapshot/snapshot_service.rs:32-40]() defines the scope of work:
*   **`Full`**: Wipes all existing snapshots and recalculates from the earliest recorded activity.
*   **`IncrementalFromLast`**: Resumes from the latest existing snapshot, processing only new activities.
*   **`SinceDate(NaiveDate)`**: Wipes snapshots from a specific date forward and resumes from the state immediately preceding that date.

### Implementation Logic
The `recalculate_holdings_snapshots` function [crates/core/src/portfolio/snapshot/snapshot_service.rs:53-57]() executes the following pipeline:
1.  **State Initialization**: Retrieves the starting `AccountStateSnapshot` and associated open `Lot` records for the target accounts.
2.  **Activity Compilation**: Uses the `ActivityCompiler` to expand complex events (like DRIPs) into primitive postings.
3.  **Calculator Execution**: Feeds the compiled activities into the `HoldingsCalculator` state machine.
4.  **Persistence**: Saves the resulting keyframe snapshots to the `holdings_snapshots` table and dual-writes tax lots to the relational `lots` table.

**Sources:** [crates/core/src/portfolio/snapshot/snapshot_service.rs:30-115](), [crates/core/src/portfolio/snapshot/snapshot_service.rs:120-132]()

## Activity Compiler (DRIP Expansion)

The `ActivityCompiler` [crates/core/src/activities/compiler.rs:20-32]() acts as a pre-processor that simplifies the calculator's logic by expanding semantic activity types into canonical primitives.

| Stored Activity (Event) | Expanded Postings (Calculator Input) | Purpose |
| :--- | :--- | :--- |
| **DRIP** (Dividend Reinvestment) | `DIVIDEND` + `BUY` | Recognizes income and immediately acquires shares at FMV. |
| **Staking Reward** | `INTEREST` + `BUY` | Tracks crypto rewards as interest income and new lot acquisition. |
| **Dividend in Kind** | `DIVIDEND` + `BUY` | Handles asset dividends where the payout is units of the same asset. |

**Sources:** [crates/core/src/activities/compiler.rs:37-68](), [crates/core/src/activities/compiler.rs:89-126]()

## Holdings Calculator State Machine

The `HoldingsCalculator` [crates/core/src/portfolio/snapshot/holdings_calculator.rs:73-90]() is a pure-logic component that processes activities sequentially to update an account's state.

### Core Responsibilities
*   **Cash Accounting**: Mutates `cash_balances` (a `HashMap<String, Decimal>`) based on activity amounts and fees [crates/core/src/portfolio/snapshot/holdings_calculator.rs:24-29]().
*   **Position Tracking**: Updates quantities and cost basis for `Position` objects.
*   **Transfer Logic**: Manages a `transfer_lots_cache` [crates/core/src/portfolio/snapshot/holdings_calculator.rs:82]() to preserve tax lot history (acquisition date/price) when moving assets between accounts via `TRANSFER_OUT` and `TRANSFER_IN`.
*   **Split Handling**: Applies `split_ratio` updates to all open lots of an asset without requiring a "sell/buy" event, preserving the original tax lot identity [crates/core/src/portfolio/snapshot/positions_model.rs:133-135]().

### Data Flow: Activity to Snapshot
The following diagram illustrates how the `SnapshotService` uses the `HoldingsCalculator` to produce state.

**Snapshot Recalculation Flow**
```mermaid
graph TD
    subgraph "SnapshotService Pipeline"
        A["recalculate_holdings_snapshots()"] --> B["ActivityRepository::get_for_accounts()"]
        B --> C["DefaultActivityCompiler::compile_all()"]
        C --> D["HoldingsCalculator::calculate_state()"]
        
        subgraph "HoldingsCalculator Logic"
            D --> D1["Process BUY: add_lot()"]
            D --> D2["Process SELL: dispose_lots()"]
            D --> D3["Process SPLIT: update split_ratio"]
            D --> D4["Update cash_balances"]
        end
        
        D4 --> E["SnapshotRepository::save_snapshots()"]
        E --> F["LotRepository::sync_lots_for_account()"]
    end

    style A stroke-width:2px
    style D stroke-width:2px
    style F stroke-width:2px
```
**Sources:** [crates/core/src/portfolio/snapshot/snapshot_service.rs:119-132](), [crates/core/src/portfolio/snapshot/holdings_calculator.rs:73-120](), [crates/core/src/activities/compiler.rs:37-68]()

## Tax Lot Management & FIFO Disposal

Wealthfolio tracks specific tax lots for all accounts in `TRANSACTIONS` mode. This enables accurate realized P&L and cost basis reporting.

### FIFO Lot Disposal
When a `SELL` or `TRANSFER_OUT` occurs, the calculator performs a disposal using the account's configured `CostBasisMethod` (currently defaulting to FIFO) [crates/core/src/portfolio/snapshot/holdings_calculator.rs:153-159]().
*   **Lot Slicing**: If a sell quantity is smaller than the oldest lot, the lot is sliced. The `remaining_quantity` is reduced, and a `LotDisposal` record is generated [crates/core/src/lots/mod.rs:86-105]().
*   **Lot Closure**: When a lot's quantity reaches zero, it is marked as `is_closed` and moved to the `disposed_lots` log [crates/core/src/portfolio/snapshot/holdings_calculator.rs:162-173]().

### Split Handling via split_ratio
Unlike many systems that "re-base" lots during a split, Wealthfolio uses a `split_ratio` field [crates/core/src/portfolio/snapshot/positions_model.rs:133-135]().
*   **Effective Quantity**: `quantity * split_ratio` [crates/core/src/portfolio/snapshot/positions_model.rs:155-157]().
*   **Adjusted Price**: `acquisition_price / split_ratio`.
This preserves the original activity data while allowing the UI to show current-unit equivalent values.

**Sources:** [crates/core/src/lots/mod.rs:37-81](), [crates/core/src/portfolio/snapshot/positions_model.rs:75-135](), [crates/core/src/portfolio/snapshot/holdings_calculator.rs:162-178]()

## Dual-Write Persistence Strategy

Wealthfolio employs a dual-write strategy to ensure both performance and relational integrity.

1.  **JSON Blobs**: The `holdings_snapshots` table stores the entire `Position` map and `Lot` deque as a JSON blob in the `positions` column [crates/storage-sqlite/src/portfolio/snapshot/repository.rs:47-50](). This allows for fast retrieval of the full portfolio state for any given day.
2.  **Relational Lots**: Every snapshot computation also synchronizes the `lots` table [crates/storage-sqlite/src/lots.rs:28-56](). This table stores individual lot rows (`LotRecordDB`), enabling complex SQL queries for tax reporting, cross-account lot analysis, and "Lots" views in the UI.

**Storage Entity Mapping**
```mermaid
classDiagram
    class AccountStateSnapshot {
        String id
        String account_id
        HashMap positions
        HashMap cash_balances
    }
    class Position {
        Decimal quantity
        Decimal total_cost_basis
        VecDeque lots
    }
    class LotRecordDB {
        String id
        String account_id
        String asset_id
        String remaining_quantity
        String split_ratio
        Int is_closed
    }
    
    AccountStateSnapshot *-- Position : "serialized to JSON"
    Position *-- LotRecordDB : "Dual-written to lots table"
    
    SnapshotRepository ..> AccountStateSnapshotDB : "Diesel Mapping"
    LotRepository ..> LotRecordDB : "Diesel Mapping"
```

**Sources:** [crates/storage-sqlite/src/portfolio/snapshot/repository.rs:34-76](), [crates/storage-sqlite/src/lots.rs:28-56](), [crates/core/src/lots/mod.rs:108-162]()

## Tracking Modes: HOLDINGS vs TRANSACTIONS

The engine behavior changes based on the account's `TrackingMode`:

*   **`TRANSACTIONS`**: Full tax lot tracking is enabled. The snapshot is derived entirely from the activity ledger.
*   **`HOLDINGS`**: Used for accounts where only point-in-time balances are known (e.g., manual property valuations or basic bank connections). Snapshots are treated as authoritative state, and the engine ensures at least two snapshots exist to provide an inception boundary for performance charting [crates/core/src/portfolio/snapshot/snapshot_service.rs:101-104]().

**Sources:** [crates/core/src/portfolio/snapshot/snapshot_service.rs:96-104](), [crates/core/src/accounts/accounts_model.rs:4-5]()

---

# Page: Holdings, Valuation & Net Worth

# Holdings, Valuation & Net Worth

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/adapters/shared/portfolio.ts](apps/frontend/src/adapters/shared/portfolio.ts)
- [apps/frontend/src/hooks/use-valuation-history.ts](apps/frontend/src/hooks/use-valuation-history.ts)
- [apps/frontend/src/pages/account/account-holdings.tsx](apps/frontend/src/pages/account/account-holdings.tsx)
- [apps/frontend/src/pages/asset/alternative-assets/components/alternative-asset-quick-add-schema.ts](apps/frontend/src/pages/asset/alternative-assets/components/alternative-asset-quick-add-schema.ts)
- [apps/frontend/src/pages/asset/alternative-assets/components/update-valuation-schema.ts](apps/frontend/src/pages/asset/alternative-assets/components/update-valuation-schema.ts)
- [apps/server/src/api/holdings/dto.rs](apps/server/src/api/holdings/dto.rs)
- [apps/server/src/api/holdings/handlers.rs](apps/server/src/api/holdings/handlers.rs)
- [apps/server/src/api/holdings/mod.rs](apps/server/src/api/holdings/mod.rs)
- [apps/server/src/api/performance.rs](apps/server/src/api/performance.rs)
- [apps/tauri/src/commands/alternative_assets.rs](apps/tauri/src/commands/alternative_assets.rs)
- [apps/tauri/src/commands/portfolio.rs](apps/tauri/src/commands/portfolio.rs)
- [crates/core/src/accounts/accounts_constants.rs](crates/core/src/accounts/accounts_constants.rs)
- [crates/core/src/portfolio/holdings/holdings_model.rs](crates/core/src/portfolio/holdings/holdings_model.rs)
- [crates/core/src/portfolio/holdings/holdings_service.rs](crates/core/src/portfolio/holdings/holdings_service.rs)
- [crates/core/src/portfolio/holdings/holdings_valuation_service_tests.rs](crates/core/src/portfolio/holdings/holdings_valuation_service_tests.rs)
- [crates/core/src/portfolio/net_worth/net_worth_model.rs](crates/core/src/portfolio/net_worth/net_worth_model.rs)
- [crates/core/src/portfolio/net_worth/net_worth_service.rs](crates/core/src/portfolio/net_worth/net_worth_service.rs)
- [crates/core/src/portfolio/net_worth/net_worth_service_tests.rs](crates/core/src/portfolio/net_worth/net_worth_service_tests.rs)
- [crates/core/src/portfolio/valuation/valuation_model.rs](crates/core/src/portfolio/valuation/valuation_model.rs)
- [crates/core/src/portfolio/valuation/valuation_service.rs](crates/core/src/portfolio/valuation/valuation_service.rs)
- [crates/core/src/portfolio/valuation/valuation_traits.rs](crates/core/src/portfolio/valuation/valuation_traits.rs)
- [crates/storage-sqlite/src/portfolio/valuation/repository.rs](crates/storage-sqlite/src/portfolio/valuation/repository.rs)

</details>



This section covers the aggregation and calculation engine responsible for transforming raw account snapshots and market data into real-time holdings views, historical valuations, and total net worth metrics.

## Holdings & Position Aggregation

The `HoldingsService` is the primary entry point for retrieving current positions. It aggregates data from `SnapshotService` and enhances it with live market data via the `HoldingsValuationService`.

### Key Components

*   **HoldingsService**: Orchestrates the assembly of `Holding` models. It supports single-account views and multi-account aggregation where positions in the same asset are merged and weighted [crates/core/src/portfolio/holdings/holdings_service.rs:23-35]().
*   **HoldingsValuationService**: A specialized service that focuses on applying live (or latest cached) quotes and FX rates to positions to calculate `market_value`, `unrealized_gain`, and `day_change` [crates/core/src/portfolio/holdings/holdings_valuation_service_tests.rs:10-12]().
*   **Holding Model**: The `Holding` struct contains the instrument details, quantity, cost basis, and valuation metrics in both local and base currencies [crates/core/src/portfolio/holdings/holdings_model.rs:76-138]().

### Data Flow: Snapshot to Holding

When a user views their portfolio, the system follows this pipeline:
1.  **Retrieve Snapshot**: The latest `AccountStateSnapshot` is fetched from the repository [crates/core/src/portfolio/holdings/holdings_service.rs:155-156]().
2.  **Asset Resolution**: Asset metadata is loaded for all `asset_id`s in the snapshot [crates/core/src/portfolio/holdings/holdings_service.rs:176-180]().
3.  **Live Valuation**: The `HoldingsValuationService` fetches current quotes and applies FX conversion to the base currency [crates/core/src/portfolio/holdings/holdings_service.rs:218-223]().
4.  **Lot Analysis**: If requested, the service joins with the `LotRepository` to provide detailed tax lot breakdowns [crates/core/src/portfolio/holdings/holdings_service.rs:142-145]().

### Holdings Entity Mapping
| Code Entity | Responsibility |
| :--- | :--- |
| `HoldingsService` | Main facade for holdings retrieval and aggregation. |
| `HoldingsValuationService` | Live price and FX adjustment. |
| `Holding` | The view model for a position [crates/core/src/portfolio/holdings/holdings_model.rs:76](). |
| `MonetaryValue` | Pair of `local` and `base` currency decimals [crates/core/src/portfolio/holdings/holdings_model.rs:40](). |

**Sources:** [crates/core/src/portfolio/holdings/holdings_service.rs:1-223](), [crates/core/src/portfolio/holdings/holdings_model.rs:1-138]().

## Valuation History

While holdings represent a "point-in-time" (usually now), the `ValuationService` manages the historical time series of account values.

### Calculation Modes
The service supports three modes for calculating history via `calculate_valuation_history`:
*   **Full**: Deletes all existing valuations and recomputes from the first available snapshot [crates/core/src/portfolio/valuation/valuation_service.rs:38]().
*   **IncrementalFromLast**: Resumes from the latest saved valuation date to compute only missing days [crates/core/src/portfolio/valuation/valuation_service.rs:40]().
*   **SinceDate(date)**: Partial recompute from a specific date forward [crates/core/src/portfolio/valuation/valuation_service.rs:42]().

### Historical Data Pipeline
```mermaid
graph TD
    subgraph "Storage Layer"
        Snapshots["AccountStateSnapshot (JSON/SQL)"]
        Quotes["Historical Quotes"]
        FX["Exchange Rates"]
    end

    subgraph "Valuation Engine"
        Calc["valuation_calculator::calculate_valuation"]
        Service["ValuationService"]
    end

    Service -->|"Iterates Dates"| Snapshots
    Service -->|"Fetches Prices"| Quotes
    Service -->|"Fetches FX"| FX
    Service --> Calc
    Calc -->|"Saves"| Repo["ValuationRepository (DailyAccountValuation)"]
```
**Sources:** [crates/core/src/portfolio/valuation/valuation_service.rs:34-61](), [crates/core/src/portfolio/valuation/valuation_service.rs:134-144]().

## Net Worth Service

The `NetWorthService` provides a top-level view of the user's total wealth by aggregating assets (Investments, Cash, Properties, Vehicles) and subtracting liabilities.

### Categorization Logic
Net worth items are categorized based on either the account type or the specific `AssetKind`:
*   **By Account**: `SECURITIES` become Investments, `CASH` becomes Cash, and `CREDIT_CARD` becomes Liability [crates/core/src/portfolio/net_worth/net_worth_service.rs:63-70]().
*   **By Asset Kind**: Non-standard assets like `Property`, `Vehicle`, or `Collectible` are mapped to their respective categories [crates/core/src/portfolio/net_worth/net_worth_service.rs:73-84]().

### Stale Valuation Detection
For manual or alternative assets, the service tracks the age of the valuation. If a valuation is older than `STALENESS_THRESHOLD_DAYS` (default 90), it is flagged as stale in the `NetWorthResponse` [crates/core/src/portfolio/net_worth/net_worth_service.rs:25-26]().

### Implementation Details
*   **Base Currency Conversion**: All balances are converted to the user's global base currency using `FxService` [crates/core/src/portfolio/net_worth/net_worth_service.rs:153-177]().
*   **Option Handling**: Expired options are filtered out of net worth calculations to prevent ghost balances [crates/core/src/portfolio/net_worth/net_worth_service.rs:86-107]().

### Net Worth Data Flow
```mermaid
graph LR
    subgraph "Service Input"
        AccRepo["AccountRepository"]
        AssetRepo["AssetRepository"]
        ValRepo["ValuationRepository"]
    end

    subgraph "NetWorthService"
        NW_Calc["get_net_worth"]
        Hist_Calc["get_net_worth_history"]
    end

    AccRepo --> NW_Calc
    AssetRepo --> NW_Calc
    ValRepo --> Hist_Calc

    NW_Calc -->|"Response"| UI["NetWorthContent UI"]
```
**Sources:** [crates/core/src/portfolio/net_worth/net_worth_service.rs:1-151](), [crates/core/src/portfolio/net_worth/net_worth_model.rs:1-20]().

## API & IPC Interface

The portfolio engine is exposed via both Tauri IPC (for desktop) and Axum REST (for web).

### Commands & Handlers
*   **Tauri**: `recalculate_portfolio` triggers a full background recalculation [apps/tauri/src/commands/portfolio.rs:200-205]().
*   **Axum**: `get_holdings` handles scope resolution (All, Portfolio, or Account) before calling the underlying service [apps/server/src/api/holdings/handlers.rs:46-67]().
*   **Scope Resolution**: The `AccountScope` struct is used to filter holdings. It is converted from a flat IPC struct into a domain enum [apps/tauri/src/commands/portfolio.rs:47-88]().

| Route / Command | Entity | Description |
| :--- | :--- | :--- |
| `get_holdings` | `HoldingsService` | Returns current positions for a scope [apps/server/src/api/holdings/handlers.rs:46](). |
| `get_historical_valuations` | `ValuationService` | Returns daily value time series [apps/server/src/api/holdings/handlers.rs:177](). |
| `get_asset_lots` | `LotRepository` | Returns tax lots for a specific asset [apps/server/src/api/holdings/handlers.rs:166](). |

**Sources:** [apps/tauri/src/commands/portfolio.rs:1-109](), [apps/server/src/api/holdings/handlers.rs:1-84](), [apps/frontend/src/adapters/shared/portfolio.ts:23-56]().

---

# Page: Performance Analytics

# Performance Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/components/metric-display.tsx](apps/frontend/src/components/metric-display.tsx)
- [apps/frontend/src/components/performance-chart-mobile.tsx](apps/frontend/src/components/performance-chart-mobile.tsx)
- [apps/frontend/src/components/performance-chart.tsx](apps/frontend/src/components/performance-chart.tsx)
- [apps/frontend/src/lib/performance-date-range.test.ts](apps/frontend/src/lib/performance-date-range.test.ts)
- [apps/frontend/src/lib/performance-date-range.ts](apps/frontend/src/lib/performance-date-range.ts)
- [apps/frontend/src/pages/account/account-metrics.tsx](apps/frontend/src/pages/account/account-metrics.tsx)
- [apps/frontend/src/pages/account/account-page.tsx](apps/frontend/src/pages/account/account-page.tsx)
- [apps/frontend/src/pages/account/performance-grid.tsx](apps/frontend/src/pages/account/performance-grid.tsx)
- [apps/frontend/src/pages/income/income-history-chart.tsx](apps/frontend/src/pages/income/income-history-chart.tsx)
- [apps/frontend/src/pages/income/income-page.tsx](apps/frontend/src/pages/income/income-page.tsx)
- [apps/frontend/src/pages/performance/hooks/use-performance-data.test.tsx](apps/frontend/src/pages/performance/hooks/use-performance-data.test.tsx)
- [apps/frontend/src/pages/performance/hooks/use-performance-data.ts](apps/frontend/src/pages/performance/hooks/use-performance-data.ts)
- [apps/frontend/src/pages/performance/hooks/use-performance-summary.ts](apps/frontend/src/pages/performance/hooks/use-performance-summary.ts)
- [apps/frontend/src/pages/performance/performance-page.tsx](apps/frontend/src/pages/performance/performance-page.tsx)
- [crates/core/src/portfolio/income/income_model.rs](crates/core/src/portfolio/income/income_model.rs)
- [crates/core/src/portfolio/income/income_service.rs](crates/core/src/portfolio/income/income_service.rs)
- [crates/core/src/portfolio/performance/performance_service.rs](crates/core/src/portfolio/performance/performance_service.rs)

</details>



The Performance Analytics system is responsible for calculating financial return metrics, risk indicators, and contribution tracking across portfolios and individual accounts. It supports two primary methodologies based on the account's tracking mode: **Time-Weighted Return (TWR)** for transaction-heavy accounts and **Value Return** for snapshot-based accounts.

## PerformanceService Architecture

The `PerformanceService` acts as the central engine for calculating returns, risk metrics, and performance attribution. It orchestrates data from the `ValuationService`, `QuoteService`, and various repositories to construct a historical performance series.

### Key Calculation Methodologies

Wealthfolio distinguishes between two primary return methods depending on the data available:

1.  **Time-Weighted Return (TWR):** Used for `TRANSACTIONS` mode accounts. It neutralizes the effect of external cash flows (deposits/withdrawals) to measure the manager's performance [crates/core/src/portfolio/performance/performance_service.rs:30-32]().
2.  **Internal Rate of Return (IRR):** Calculated for `TRANSACTIONS` mode accounts to show the money-weighted return, accounting for the timing and magnitude of cash flows [crates/core/src/portfolio/performance/performance_service.rs:124-128]().
3.  **Value Return:** Used for `HOLDINGS` mode accounts where granular transaction history is unavailable. It is a simple percentage change in value, adjusted for known snapshots [apps/frontend/src/pages/performance/performance-page.tsx:72-74]().

### Flow Classification
The engine distinguishes between **Internal Transfers** and **External Flows**:
*   **External Flows:** Deposits from or withdrawals to entities outside the tracked portfolio. These trigger TWR sub-period breaks [crates/core/src/portfolio/performance/performance_service.rs:179-184]().
*   **Internal Transfers:** Movement between two tracked accounts. These are net-zero at the portfolio level and do not impact performance calculations [crates/core/src/portfolio/performance/performance_service.rs:2]().

### Data Flow: Performance Calculation

The following diagram illustrates how the `PerformanceService` transforms raw activities and valuations into the `PerformanceResult` consumed by the UI.

**Performance Data Pipeline**
```mermaid
graph TD
    subgraph "Data Sources"
        A["ActivityRepository"] -- "Cash Flows" --> PS["PerformanceService"]
        B["ValuationService"] -- "Daily Valuations" --> PS
        C["LotRepository"] -- "Cost Basis" --> PS
    end

    subgraph "Core Logic (PerformanceService)"
        PS --> FC["Flow Classifier"]
        FC --> TWR["TWR Calculator (Sub-periods)"]
        FC --> IRR["IRR Calculator (Newton-Raphson)"]
        PS --> RA["Risk Analyzer"]
    end

    subgraph "Output Entities"
        TWR --> PR["PerformanceResult Struct"]
        IRR --> PR
        RA --> DD["DrawdownComputation"]
        RA --> VOL["Volatility (StdDev)"]
        DD --> PR
        VOL --> PR
    end

    PR --> API["IPC/REST Adapter"]
```
Sources: `[crates/core/src/portfolio/performance/performance_service.rs:35-84]()`, `[crates/core/src/portfolio/performance/performance_service.rs:116-137]()`

## Frontend Implementation

The performance UI is driven by the `PerformancePage` and specialized hooks that manage multi-series comparisons.

### Multi-Series Comparison
The system allows comparing multiple accounts or symbols (benchmarks) on a single chart. The `useCalculatePerformanceHistory` hook manages the parallel fetching of these series using `@tanstack/react-query` [apps/frontend/src/pages/performance/hooks/use-performance-data.ts:24-32]().

### Performance Page Logic
The UI dynamically adjusts based on the `PerformanceResult` returned by the backend. If a selection contains a mix of `HOLDINGS` and `TRANSACTIONS` accounts, the UI displays a "Mixed mode" warning and switches to compatible metrics [apps/frontend/src/pages/performance/performance-page.tsx:76-87]().

**UI Component Mapping**
```mermaid
graph LR
    subgraph "React Components"
        PP["PerformancePage"] --> PC["PerformanceChart"]
        PP --> PG["PerformanceGrid"]
        PG --> MD["MetricDisplay"]
    end

    subgraph "State & Data"
        UPH["useCalculatePerformanceHistory"] --> API["calculatePerformanceHistory (Adapter)"]
        API --> PR["PerformanceResult (Rust)"]
    end

    subgraph "Visual Logic"
        PC -- "Uses" --> RS["ReturnData Series"]
        MD -- "Displays" --> AM["Annualized Metrics"]
    end
```
Sources: `[apps/frontend/src/pages/performance/performance-page.tsx:160-173]()`, `[apps/frontend/src/pages/performance/hooks/use-performance-data.ts:86-100]()`

## Metric Definitions & Utilities

### Performance Metrics Table

| Metric | Code Entity | Description |
| :--- | :--- | :--- |
| **TWR** | `PerformanceReturns.twr` | Time-Weighted Return (Cumulative) [crates/core/src/portfolio/performance/performance_service.rs:117]() |
| **IRR** | `PerformanceReturns.irr` | Money-Weighted Return (Annualized) [crates/core/src/portfolio/performance/performance_service.rs:125]() |
| **Volatility** | `PerformanceRisk.volatility` | Annualized Standard Deviation of daily returns [crates/core/src/portfolio/performance/performance_service.rs:27]() |
| **Max Drawdown** | `DrawdownComputation` | Largest peak-to-trough decline in the period [crates/core/src/portfolio/performance/performance_service.rs:131-137]() |
| **Net Contribution** | `PerformanceAttribution` | Total external inflows minus outflows [crates/core/src/portfolio/performance/performance_service.rs:26]() |

### Date Range Utilities
Performance calculations are sensitive to date boundaries. The `getPerformanceDateRangeForRequest` utility ensures that "All Time" queries are passed as `undefined` to the backend, allowing the engine to determine the inception date based on the first recorded activity [apps/frontend/src/pages/performance/hooks/use-performance-data.ts:39-42]().

## Income Analytics

While related to performance, Income Analytics is handled by the `IncomeService`. It aggregates `DIVIDEND` and `INTEREST` activities to provide yield insights and year-over-year growth metrics [crates/core/src/portfolio/income/income_service.rs:16-18]().

*   **Aggregation:** Data is grouped by month, asset, and currency [crates/core/src/portfolio/income/income_service.rs:136-145]().
*   **Currency Normalization:** All income is converted to the portfolio's base currency using the `FxService` for unified reporting [crates/core/src/portfolio/income/income_service.rs:148-159]().
*   **Growth Tracking:** Calculates YoY growth by comparing current period totals against the same period in previous years [crates/core/src/portfolio/income/income_service.rs:60-66]().

Sources: `[crates/core/src/portfolio/income/income_service.rs:71-115]()`, `[apps/frontend/src/pages/income/income-page.tsx:136-150]()`

---

# Page: Allocation Targets & Portfolio Rebalancing

# Allocation Targets & Portfolio Rebalancing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/lib/types.ts](apps/frontend/src/lib/types.ts)
- [apps/frontend/src/pages/allocation-targets/components/model-preset-data.ts](apps/frontend/src/pages/allocation-targets/components/model-preset-data.ts)
- [apps/frontend/src/pages/allocation-targets/components/model-preset-picker.tsx](apps/frontend/src/pages/allocation-targets/components/model-preset-picker.tsx)
- [apps/frontend/src/pages/allocation-targets/components/rebalance-tab.tsx](apps/frontend/src/pages/allocation-targets/components/rebalance-tab.tsx)
- [apps/frontend/src/pages/allocation-targets/components/target-detail-header.tsx](apps/frontend/src/pages/allocation-targets/components/target-detail-header.tsx)
- [apps/frontend/src/pages/allocation-targets/components/targets-tab.tsx](apps/frontend/src/pages/allocation-targets/components/targets-tab.tsx)
- [apps/frontend/src/pages/allocation-targets/hooks/use-allocation-targets.ts](apps/frontend/src/pages/allocation-targets/hooks/use-allocation-targets.ts)
- [apps/frontend/src/pages/allocation-targets/hooks/use-rebalance.ts](apps/frontend/src/pages/allocation-targets/hooks/use-rebalance.ts)
- [apps/frontend/src/pages/insights/overview/overview-page.tsx](apps/frontend/src/pages/insights/overview/overview-page.tsx)
- [crates/core/src/portfolio/allocation/allocation_model.rs](crates/core/src/portfolio/allocation/allocation_model.rs)
- [crates/core/src/portfolio/allocation/allocation_service.rs](crates/core/src/portfolio/allocation/allocation_service.rs)
- [crates/core/src/portfolio/allocation_targets/drift_service.rs](crates/core/src/portfolio/allocation_targets/drift_service.rs)
- [crates/core/src/portfolio/allocation_targets/mod.rs](crates/core/src/portfolio/allocation_targets/mod.rs)
- [crates/core/src/portfolio/allocation_targets/model.rs](crates/core/src/portfolio/allocation_targets/model.rs)
- [crates/core/src/portfolio/allocation_targets/optimizer.rs](crates/core/src/portfolio/allocation_targets/optimizer.rs)
- [crates/core/src/portfolio/allocation_targets/rebalance_service.rs](crates/core/src/portfolio/allocation_targets/rebalance_service.rs)
- [crates/core/src/portfolio/allocation_targets/target_service.rs](crates/core/src/portfolio/allocation_targets/target_service.rs)
- [crates/core/src/portfolio/allocation_targets/validation.rs](crates/core/src/portfolio/allocation_targets/validation.rs)
- [crates/core/src/taxonomies/taxonomy_model.rs](crates/core/src/taxonomies/taxonomy_model.rs)
- [crates/core/src/taxonomies/taxonomy_service.rs](crates/core/src/taxonomies/taxonomy_service.rs)
- [crates/core/src/taxonomies/taxonomy_traits.rs](crates/core/src/taxonomies/taxonomy_traits.rs)
- [crates/storage-sqlite/migrations/2026-05-25-000002_allocation_targets/down.sql](crates/storage-sqlite/migrations/2026-05-25-000002_allocation_targets/down.sql)
- [crates/storage-sqlite/migrations/2026-05-25-000002_allocation_targets/up.sql](crates/storage-sqlite/migrations/2026-05-25-000002_allocation_targets/up.sql)
- [crates/storage-sqlite/src/portfolio/allocation_targets/mod.rs](crates/storage-sqlite/src/portfolio/allocation_targets/mod.rs)
- [crates/storage-sqlite/src/portfolio/allocation_targets/model.rs](crates/storage-sqlite/src/portfolio/allocation_targets/model.rs)
- [crates/storage-sqlite/src/portfolio/allocation_targets/repository.rs](crates/storage-sqlite/src/portfolio/allocation_targets/repository.rs)
- [crates/storage-sqlite/src/schema.rs](crates/storage-sqlite/src/schema.rs)
- [crates/storage-sqlite/src/spending/categorization_rules.rs](crates/storage-sqlite/src/spending/categorization_rules.rs)
- [crates/storage-sqlite/src/spending/deterministic_ids.rs](crates/storage-sqlite/src/spending/deterministic_ids.rs)
- [crates/storage-sqlite/src/taxonomies/repository.rs](crates/storage-sqlite/src/taxonomies/repository.rs)
- [docs/features/allocations/portfolio-views-design.md](docs/features/allocations/portfolio-views-design.md)
- [docs/features/allocations/rebalance-algorithm.md](docs/features/allocations/rebalance-algorithm.md)
- [docs/features/allocations/sota-target-model-spec.md](docs/features/allocations/sota-target-model-spec.md)
- [docs/features/allocations/v1-spec.md](docs/features/allocations/v1-spec.md)

</details>



The Allocation Targets system provides the infrastructure for defining desired portfolio compositions, monitoring deviation (drift) from those goals, and generating actionable trade plans to restore balance. It utilizes a greedy optimization algorithm that is exposure-aware across multiple taxonomy dimensions.

## Data Model & Allocation Taxonomy

The system is built around the `AllocationTarget` and its associated `AllocationTargetWeight` entries. Targets are scoped to specific accounts or portfolios and linked to a taxonomy (e.g., Asset Classes, Regions, or GICS Sectors).

### Key Entities
- **AllocationTarget**: Defines the metadata for a target, including `drift_band_bps` (tolerance), `rebalance_goal` (NearestBand vs ExactTarget), and execution constraints like `min_trade_amount` and `whole_shares_only` [crates/core/src/portfolio/allocation_targets/model.rs:101-118]().
- **AllocationTargetWeight**: Maps a specific `category_id` from a taxonomy to a `target_bps` (basis points, where 100 bps = 1%) [crates/core/src/portfolio/allocation_targets/model.rs:135-147]().
- **Exposure Vectors**: Assets are treated as vectors of exposure. An ETF might be 60% US Equity and 40% International Equity. The system tracks these contributions per share to ensure trades accurately impact all relevant categories [docs/features/allocations/rebalance-algorithm.md:105-116]().

### Basis Points (bps)
The system uses integers representing basis points for precision. 
- `10000` bps = 100.00%.
- `drift_band_bps` defines the "In Band" range around the target [crates/core/src/portfolio/allocation_targets/model.rs:110]().

### Allocation Taxonomy Mapping
The `AllocationService` resolves how holdings map to these targets by fetching `AssetTaxonomyAssignment` records [crates/core/src/portfolio/allocation/allocation_service.rs:185-193](). If an asset has no assignment, it is categorized as `__UNKNOWN__` [crates/core/src/portfolio/allocation/allocation_service.rs:196-200]().

Sources: [crates/core/src/portfolio/allocation_targets/model.rs:101-156](), [crates/core/src/portfolio/allocation/allocation_service.rs:153-201](), [docs/features/allocations/rebalance-algorithm.md:105-124]()

## Drift Analysis

The `DriftService` calculates the current state of a portfolio relative to its target. It produces a `DriftReport` containing `DriftRow` entries for every category in the target taxonomy.

### Drift Calculation Logic
1. **Total Value**: The service aggregates the total value of the scope in the base currency [crates/core/src/portfolio/allocation_targets/drift_service.rs:166]().
2. **Current BPS**: Calculated as `(category_value / total_value) * 10000` [crates/core/src/portfolio/allocation_targets/drift_service.rs:114-123]().
3. **Status Determination**: 
   - **InBand**: `abs(drift_bps) <= drift_band_bps`.
   - **Underweight**: `drift_bps < -drift_band_bps`.
   - **Overweight**: `drift_bps > drift_band_bps`.
   - [crates/core/src/portfolio/allocation_targets/drift_service.rs:186-192]().

### Entity Space: Drift Components
The following diagram maps the logical drift concepts to the Rust structs in `crates/core/src/portfolio/allocation_targets/model.rs`.

Title: Drift Data Structures
```mermaid
graph TD
    subgraph "Code Entity Space"
        DR["DriftReport"]
        DROW["DriftRow"]
        DS["DriftStatus"]
        DHR["DriftHoldingsReport"]
    end

    subgraph "Natural Language Concepts"
        C1["Portfolio Deviation"]
        C2["Category Health"]
        C3["Status (Over/Under)"]
        C4["Asset-Level Drift"]
    end

    DR -- "contains vec of" --> DROW
    DROW -- "has" --> DS
    DR -- "optional" --> DHR

    C1 -.-> DR
    C2 -.-> DROW
    C3 -.-> DS
    C4 -.-> DHR
```
Sources: [crates/core/src/portfolio/allocation_targets/drift_service.rs:160-210](), [crates/core/src/portfolio/allocation_targets/model.rs:167-241]()

## Rebalancing Algorithm

The `DriftPriorityOptimizer` implements a greedy algorithm to generate trade suggestions. Unlike linear programming solvers, it is designed for transparency and speed on individual portfolios [docs/features/allocations/rebalance-algorithm.md:31-44]().

### Rebalancing Modes
- **CashFlowOnly**: Uses available cash to buy underweight assets. No sells are performed [crates/core/src/portfolio/allocation_targets/model.rs:67]().
- **SellToRebalance**: Sells overweight assets first to generate a cash pool, then buys underweight assets [crates/core/src/portfolio/allocation_targets/model.rs:68]().
- **Hybrid**: First uses available cash for buys. If categories remain outside the target band, it then performs sells and additional buys [crates/core/src/portfolio/allocation_targets/model.rs:69]().

### The Greedy Optimization Loop
The optimizer iterates until no further drift improvement is possible or cash is exhausted:
1. **Scoring**: For each candidate asset, it calculates a score: `drift_improvement / price` [docs/features/allocations/rebalance-algorithm.md:139]().
2. **Drift Improvement**: Defined as the reduction in the sum of absolute distances from target basis points across all categories [crates/core/src/portfolio/allocation_targets/optimizer.rs:196-207]().
3. **Candidate Selection**: The asset with the highest positive score is selected for a trade (1 share if `whole_shares_only`, or a fractional amount capped at the next "band bend") [crates/core/src/portfolio/allocation_targets/optimizer.rs:74-122]().

Title: Rebalance Execution Flow
```mermaid
sequenceDiagram
    participant UI as Scenario Planner UI
    participant RS as RebalanceService
    participant DP as DriftPriorityOptimizer
    participant AS as AllocationService

    UI->>RS: calculate_plan(CalculateRebalancePlanInput)
    RS->>AS: get_holding_contributions_for_taxonomy_for_accounts()
    AS-->>RS: TaxonomyHoldingContributions
    RS->>RS: build_candidates()
    RS->>DP: plan(RebalanceInput)
    loop Greedy Iteration
        DP->>DP: score_candidates()
        DP->>DP: apply_best_trade()
    end
    DP-->>RS: RebalancePlan
    RS-->>UI: RebalancePlan (trades, afterBps, warnings)
```

Sources: [crates/core/src/portfolio/allocation_targets/rebalance_service.rs:32-104](), [crates/core/src/portfolio/allocation_targets/optimizer.rs:72-215](), [docs/features/allocations/rebalance-algorithm.md:48-101]()

## Scenario Planner UI

The frontend provides a "Scenario Planner" (the Rebalance Tab) where users can simulate trades before execution.

### Components
- **Scenario Mode Selector**: Toggle between `CashFlowOnly`, `SellToRebalance`, and `Hybrid` [apps/frontend/src/pages/allocation-targets/components/rebalance-tab.tsx:139-144]().
- **Drift Visualization**: A comparison of "Before", "Target", and "After" allocations [apps/frontend/src/pages/allocation-targets/components/rebalance-tab.tsx:107-123]().
- **Trade List**: Displays `SuggestedManualTrade` entries, grouped by action (Buy/Sell) [apps/frontend/src/pages/allocation-targets/components/rebalance-tab.tsx:9-12]().
- **Cash Input**: Allows users to specify an amount of "New Cash" to deploy during the simulation [apps/frontend/src/pages/allocation-targets/components/rebalance-tab.tsx:77-89]().

### Rebalance Warnings
The UI surfaces warnings from the engine, such as:
- **UnclassifiedAsset**: Asset has no taxonomy data and is ignored [crates/core/src/portfolio/allocation_targets/rebalance_service.rs:128-138]().
- **PartialClassification**: Asset is only partially mapped to the taxonomy [crates/core/src/portfolio/allocation_targets/rebalance_service.rs:140-149]().
- **MissingQuote**: Asset lacks a price, preventing whole-share calculations [crates/core/src/portfolio/allocation_targets/rebalance_service.rs:154-165]().

Sources: [apps/frontend/src/pages/allocation-targets/components/rebalance-tab.tsx:1-206](), [crates/core/src/portfolio/allocation_targets/rebalance_service.rs:106-167]()

## Implementation Details

### Database Schema
The `allocation_targets` and `allocation_target_weights` tables are managed via Diesel [crates/storage-sqlite/src/schema.rs:356-389](). Writes are handled by the `WriteHandle` actor to ensure sequential execution in SQLite [crates/storage-sqlite/src/portfolio/allocation_targets/repository.rs:18-21]().

### Currency Rounding
The `RebalanceService` handles currency-specific rounding (e.g., 0 decimals for JPY, 3 for BHD) to ensure suggested trade amounts are valid for the target currency [crates/core/src/portfolio/allocation_targets/rebalance_service.rs:54-66]().

Sources: [crates/storage-sqlite/src/schema.rs:356-389](), [crates/storage-sqlite/src/portfolio/allocation_targets/repository.rs:78-165](), [crates/core/src/portfolio/allocation_targets/rebalance_service.rs:54-66]()

---

# Page: Market Data System

# Market Data System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/assets/alternative_assets_service.rs](crates/core/src/assets/alternative_assets_service.rs)
- [crates/core/src/assets/assets_traits.rs](crates/core/src/assets/assets_traits.rs)
- [crates/core/src/quotes/client.rs](crates/core/src/quotes/client.rs)
- [crates/core/src/quotes/service_tests.rs](crates/core/src/quotes/service_tests.rs)
- [crates/core/src/quotes/store.rs](crates/core/src/quotes/store.rs)
- [crates/core/src/quotes/sync.rs](crates/core/src/quotes/sync.rs)
- [crates/core/src/quotes/sync_state.rs](crates/core/src/quotes/sync_state.rs)
- [crates/market-data/Cargo.toml](crates/market-data/Cargo.toml)
- [crates/market-data/src/lib.rs](crates/market-data/src/lib.rs)
- [crates/market-data/src/models/mod.rs](crates/market-data/src/models/mod.rs)
- [crates/market-data/src/models/quote.rs](crates/market-data/src/models/quote.rs)
- [crates/market-data/src/provider/alpha_vantage/mod.rs](crates/market-data/src/provider/alpha_vantage/mod.rs)
- [crates/market-data/src/provider/boerse_frankfurt/mod.rs](crates/market-data/src/provider/boerse_frankfurt/mod.rs)
- [crates/market-data/src/provider/finnhub/mod.rs](crates/market-data/src/provider/finnhub/mod.rs)
- [crates/market-data/src/provider/marketdata_app/mod.rs](crates/market-data/src/provider/marketdata_app/mod.rs)
- [crates/market-data/src/provider/metal_price_api/mod.rs](crates/market-data/src/provider/metal_price_api/mod.rs)
- [crates/market-data/src/provider/mod.rs](crates/market-data/src/provider/mod.rs)
- [crates/market-data/src/provider/openfigi/mod.rs](crates/market-data/src/provider/openfigi/mod.rs)
- [crates/market-data/src/provider/us_treasury_calc/mod.rs](crates/market-data/src/provider/us_treasury_calc/mod.rs)
- [crates/market-data/src/provider/yahoo/mod.rs](crates/market-data/src/provider/yahoo/mod.rs)
- [crates/market-data/src/registry/provider_registry.rs](crates/market-data/src/registry/provider_registry.rs)
- [crates/market-data/src/resolver/asset_resolver.rs](crates/market-data/src/resolver/asset_resolver.rs)
- [crates/market-data/src/resolver/chain.rs](crates/market-data/src/resolver/chain.rs)
- [crates/market-data/src/resolver/mod.rs](crates/market-data/src/resolver/mod.rs)
- [crates/market-data/src/resolver/rules_resolver.rs](crates/market-data/src/resolver/rules_resolver.rs)
- [crates/storage-sqlite/src/assets/repository.rs](crates/storage-sqlite/src/assets/repository.rs)
- [crates/storage-sqlite/src/market_data/model.rs](crates/storage-sqlite/src/market_data/model.rs)
- [crates/storage-sqlite/src/market_data/quote_sync_state_repository.rs](crates/storage-sqlite/src/market_data/quote_sync_state_repository.rs)
- [crates/storage-sqlite/src/market_data/repository.rs](crates/storage-sqlite/src/market_data/repository.rs)

</details>



The **Market Data System** is responsible for the ingestion, normalization, and persistence of financial instrument prices (quotes), exchange rates (FX), and asset metadata. It is architected as a decoupled pipeline that bridges external providers (e.g., Yahoo Finance, Alpha Vantage) with the local portfolio calculation engine.

The system is split into two primary layers:
1.  **Market Data Crate (`wealthfolio-market-data`)**: A standalone Rust library that abstracts third-party APIs into a unified interface with built-in resilience (rate limiting, circuit breaking).
2.  **Quote Service (`wealthfolio-core`)**: The domain layer that orchestrates synchronization based on portfolio activities and manages local SQLite storage.

### High-Level Architecture

The following diagram illustrates the flow from a sync trigger to the storage of a quote.

**Market Data Flow Diagram**
```mermaid
graph TD
    subgraph "Core Domain Layer"
        QS["QuoteSyncService"] -- "plans sync" --> SSP["SyncPlanningInputs"]
        QS -- "calls" --> MDC["MarketDataClient (Facade)"]
    end

    subgraph "Market Data Layer (wealthfolio-market-data)"
        MDC -- "orchestrates" --> PR["ProviderRegistry"]
        PR -- "resolves symbol" --> RC["ResolverChain"]
        PR -- "checks" --> CB["CircuitBreaker"]
        PR -- "applies" --> RL["RateLimiter"]
        
        PR -- "fetches" --> YP["YahooProvider"]
        PR -- "fetches" --> AV["AlphaVantageProvider"]
        PR -- "fetches" --> MP["MetalPriceApiProvider"]
    end

    subgraph "Storage Layer"
        QS -- "persists" --> QStore["QuoteStore (SQLite)"]
    end

    YP --> |Raw JSON| MDC
    AV --> |Raw JSON| MDC
    MDC -- "converts to" --> CoreQuote["core::Quote"]
    CoreQuote --> QStore
```
**Sources:** [crates/core/src/quotes/sync.rs:9-16](), [crates/core/src/quotes/client.rs:9-23](), [crates/market-data/src/registry/provider_registry.rs:29-38]()

---

### Core Components

#### Market Data Providers
The system supports a wide array of providers, each specialized for different asset classes (Equities, Crypto, Metals, Bonds). These are abstracted via the `MarketDataProvider` trait.
*   **Orchestration**: The `ProviderRegistry` manages failover logic, ensuring that if one provider fails (e.g., rate limit reached), the system attempts to fetch from the next available provider.
*   **Symbol Resolution**: The `SymbolResolver` chain converts internal asset identifiers into provider-specific symbols (e.g., converting a Toronto Stock Exchange asset to the `SHOP.TO` format for Yahoo).

For details, see [Market Data Providers](#4.1).

#### Quote Synchronization & Storage
The synchronization logic is **activity-driven**. Instead of fetching data for all assets indefinitely, the system calculates "sync windows" based on the first and last activity dates for a given holding.
*   **Sync State**: Tracks the `last_quote_date` and `data_source` per asset to allow incremental updates.
*   **Gap Filling**: Implements a carry-forward algorithm to handle non-trading days (weekends/holidays) by using the last known price.
*   **Persistence**: Quotes are stored in the `quotes` table via the `QuoteStore` trait, with `MANUAL` overrides taking priority over provider-sourced data.

For details, see [Quote Sync, Storage & Custom Providers](#4.2).

---

### Data Normalization (Code Entity Mapping)

The system maps external provider data structures to internal domain models to ensure the Portfolio Engine receives consistent data regardless of the source.

| Code Entity | Purpose | Source File |
| :--- | :--- | :--- |
| `QuoteContext` | Encapsulates instrument details (Symbol, MIC, Type) for fetching. | [crates/market-data/src/models/mod.rs:22-25]() |
| `ProviderInstrument` | Provider-specific symbol format (e.g., `FxPair`, `CryptoSymbol`). | [crates/market-data/src/models/mod.rs:23-23]() |
| `Quote` (Market) | Raw price data from the `market-data` crate. | [crates/market-data/src/models/quote.rs:1-20]() |
| `Quote` (Core) | Normalized domain model used for portfolio calculations. | [crates/core/src/quotes/model.rs:36-36]() |
| `SyncMode` | Determines if sync is `Incremental`, `RefetchRecent`, or `Backfill`. | [crates/core/src/quotes/sync_state.rs:22-47]() |

**Bridge: Provider to Core Mapping**
```mermaid
classDiagram
    class YahooProvider {
        +get_historical_quotes()
        -fetch_crumb()
    }
    class ProviderRegistry {
        +fetch_quotes(context, start, end)
        -ordered_providers()
    }
    class MarketDataClient {
        +fetch_quotes()
        -create_provider()
    }
    class QuoteSyncService {
        +sync_quotes()
        -calculate_sync_window()
    }

    YahooProvider ..> ProviderRegistry : Implements MarketDataProvider
    ProviderRegistry --> MarketDataClient : Injected into
    MarketDataClient --> QuoteSyncService : Facade for
```
**Sources:** [crates/market-data/src/provider/yahoo/mod.rs:81-93](), [crates/market-data/src/registry/provider_registry.rs:124-129](), [crates/core/src/quotes/client.rs:98-101](), [crates/core/src/quotes/sync.rs:3-5]()

### Sync Categorization Logic
The `QuoteSyncService` categorizes assets to optimize network usage:
*   **`Active`**: Assets currently held in a portfolio.
*   **`RecentlyClosed`**: Assets sold recently (syncs for a grace period to capture final price movements).
*   **`NeedsBackfill`**: Assets where new historical activities were added, requiring older price data.
*   **`Closed`**: Assets no longer held; synchronization is suspended to save API credits.

**Sources:** [crates/core/src/quotes/sync_state.rs:142-153](), [crates/core/src/quotes/sync.rs:104-109]()

---

# Page: Market Data Providers

# Market Data Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/public/market-data/boerse.png](apps/frontend/public/market-data/boerse.png)
- [apps/frontend/public/market-data/metal-price-api.png](apps/frontend/public/market-data/metal-price-api.png)
- [apps/frontend/public/market-data/openfigi.png](apps/frontend/public/market-data/openfigi.png)
- [apps/frontend/public/market-data/treasury.png](apps/frontend/public/market-data/treasury.png)
- [crates/core/src/quotes/client.rs](crates/core/src/quotes/client.rs)
- [crates/market-data/Cargo.toml](crates/market-data/Cargo.toml)
- [crates/market-data/src/lib.rs](crates/market-data/src/lib.rs)
- [crates/market-data/src/models/mod.rs](crates/market-data/src/models/mod.rs)
- [crates/market-data/src/models/quote.rs](crates/market-data/src/models/quote.rs)
- [crates/market-data/src/provider/alpha_vantage/mod.rs](crates/market-data/src/provider/alpha_vantage/mod.rs)
- [crates/market-data/src/provider/boerse_frankfurt/mod.rs](crates/market-data/src/provider/boerse_frankfurt/mod.rs)
- [crates/market-data/src/provider/finnhub/mod.rs](crates/market-data/src/provider/finnhub/mod.rs)
- [crates/market-data/src/provider/marketdata_app/mod.rs](crates/market-data/src/provider/marketdata_app/mod.rs)
- [crates/market-data/src/provider/metal_price_api/mod.rs](crates/market-data/src/provider/metal_price_api/mod.rs)
- [crates/market-data/src/provider/mod.rs](crates/market-data/src/provider/mod.rs)
- [crates/market-data/src/provider/openfigi/mod.rs](crates/market-data/src/provider/openfigi/mod.rs)
- [crates/market-data/src/provider/us_treasury_calc/mod.rs](crates/market-data/src/provider/us_treasury_calc/mod.rs)
- [crates/market-data/src/provider/yahoo/mod.rs](crates/market-data/src/provider/yahoo/mod.rs)
- [crates/market-data/src/registry/provider_registry.rs](crates/market-data/src/registry/provider_registry.rs)
- [crates/market-data/src/resolver/asset_resolver.rs](crates/market-data/src/resolver/asset_resolver.rs)
- [crates/market-data/src/resolver/chain.rs](crates/market-data/src/resolver/chain.rs)
- [crates/market-data/src/resolver/mod.rs](crates/market-data/src/resolver/mod.rs)
- [crates/market-data/src/resolver/rules_resolver.rs](crates/market-data/src/resolver/rules_resolver.rs)
- [crates/storage-sqlite/migrations/2026-03-03-000001_add_phase2_providers/up.sql](crates/storage-sqlite/migrations/2026-03-03-000001_add_phase2_providers/up.sql)
- [crates/storage-sqlite/migrations/2026-03-09-000001_fix_provider_logos/down.sql](crates/storage-sqlite/migrations/2026-03-09-000001_fix_provider_logos/down.sql)
- [crates/storage-sqlite/migrations/2026-03-09-000001_fix_provider_logos/up.sql](crates/storage-sqlite/migrations/2026-03-09-000001_fix_provider_logos/up.sql)

</details>



The `wealthfolio-market-data` crate provides a provider-agnostic interface for fetching market data across multiple asset classes, including equities, cryptocurrencies, foreign exchange (FX), and precious metals [crates/market-data/src/lib.rs:1-12](). It abstracts the complexities of different provider APIs, symbol formats, and rate limits behind a unified orchestration layer.

## Architecture Overview

The system follows a tiered architecture that transforms a canonical `InstrumentId` into provider-specific market data [crates/market-data/src/lib.rs:15-40]().

### System Component Flow
The following diagram illustrates the flow from the Core Domain layer through the Market Data facade to the individual providers.

```mermaid
graph TD
    subgraph "Core Domain (crates/core)"
        A["Asset"] --> B["MarketDataClient"]
    end

    subgraph "Market Data Crate (crates/market-data)"
        B --> C["ProviderRegistry"]
        C --> D["SymbolResolver Chain"]
        D --> E["RateLimiter / CircuitBreaker"]
        E --> F["MarketDataProvider Trait"]
        
        subgraph "Implementations"
            F --> G["YahooProvider"]
            F --> H["AlphaVantageProvider"]
            F --> I["FinnhubProvider"]
            F --> J["...Others"]
        end
    end

    G --> K(("External APIs"))
    H --> K
    I --> K
```
Sources: [crates/core/src/quotes/client.rs:8-24](), [crates/market-data/src/lib.rs:15-40]()

## Provider Registry Orchestration

The `ProviderRegistry` is the central orchestrator. It manages a collection of providers and handles selection, failover, and validation [crates/market-data/src/registry/provider_registry.rs:1-8]().

### Key Functions
- **`fetch_quotes`**: The primary entry point. It filters providers by asset capability, sorts them by priority, resolves the symbol, applies rate limiting, and validates the returned data [crates/market-data/src/registry/provider_registry.rs:124-178]().
- **`ordered_providers`**: Determines the order of attempts based on user-configured `custom_priorities` and provider default priorities [crates/market-data/src/registry/provider_registry.rs:244-255]().

### Resiliency Mechanisms
- **`RateLimiter`**: Meters requests per provider based on their declared `RateLimit` (requests per minute and burst capacity) [crates/market-data/src/registry/provider_registry.rs:70-83]().
- **`CircuitBreaker`**: Tracks provider health. If a provider consistently fails, the circuit opens, and the registry skips that provider for a cooldown period [crates/market-data/src/registry/provider_registry.rs:145-152]().
- **`QuoteValidator`**: Ensures data integrity (e.g., checking for non-zero prices) before returning results to the caller [crates/market-data/src/registry/provider_registry.rs:185-195]().

Sources: [crates/market-data/src/registry/provider_registry.rs:29-38](), [crates/market-data/src/registry/provider_registry.rs:124-200]()

## Symbol Resolution Chain

Because every provider uses different symbology (e.g., Yahoo uses `.TO` for Toronto, while Alpha Vantage might use `.TRT`), the system uses a `ResolverChain` [crates/market-data/src/resolver/chain.rs:1-5]().

```mermaid
graph LR
    A["QuoteContext"] --> B["ResolverChain"]
    B --> C["AssetResolver (Overrides)"]
    C -- "No Match" --> D["RulesResolver (MIC Suffixes)"]
    D -- "Success" --> E["ResolvedInstrument"]
    C -- "Found Override" --> E
```

1.  **`AssetResolver`**: Checks for manual user overrides stored in the `Asset` model's `provider_overrides` field [crates/market-data/src/resolver/asset_resolver.rs:1-10]().
2.  **`RulesResolver`**: Applies deterministic logic using an `ExchangeMap` to append suffixes based on the Market Identifier Code (MIC) [crates/market-data/src/resolver/rules_resolver.rs:1-10]().
    - **Yahoo**: Formats as `TICKER.SUFFIX` (e.g., `SHOP.TO`) [crates/market-data/src/resolver/rules_resolver.rs:72-82]().
    - **FX**: Formats as `CUR1CUR2=X` for Yahoo or pairs for Alpha Vantage [crates/market-data/src/resolver/rules_resolver.rs:124-144]().

Sources: [crates/market-data/src/resolver/chain.rs:14-40](), [crates/market-data/src/resolver/rules_resolver.rs:59-96]()

## Provider Implementations

Each provider implements the `MarketDataProvider` trait, defining its `capabilities` (asset types supported) and `rate_limit` [crates/market-data/src/provider/mod.rs:1-15]().

| Provider | Supported Assets | Auth Method | Notes |
| :--- | :--- | :--- | :--- |
| **Yahoo Finance** | Equities, Crypto, FX, Metals | Crumb/Cookie | Uses `yahoo_finance_api` crate; handles session crumbs [crates/market-data/src/provider/yahoo/mod.rs:77-113](). |
| **Alpha Vantage** | Equities, FX, Crypto | API Key | Free tier limited to 5 calls/min [crates/market-data/src/provider/alpha_vantage/mod.rs:34-41](). |
| **Finnhub** | Equities | API Key | Real-time quotes and company profiles [crates/market-data/src/provider/finnhub/mod.rs:152-160](). |
| **Boerse Frankfurt** | Equities, Bonds, ETFs | User-Agent | Scrapes Xetra/Frankfurt data; no API key required [crates/market-data/src/provider/boerse_frankfurt/mod.rs:1-5](). |
| **Metal Price API** | Precious Metals | API Key | Supports weight-based symbols like `XAU-1KG` [crates/market-data/src/provider/metal_price_api/mod.rs:65-101](). |
| **US Treasury** | US Bonds | None | Calculates yields for US Treasury bonds [crates/market-data/src/provider/us_treasury_calc/mod.rs:1-10](). |
| **MarketData.app** | Equities | Bearer Token | Uses parallel array OHLCV format [crates/market-data/src/provider/marketdata_app/mod.rs:74-85](). |

### Implementation Details: Yahoo Finance
The `YahooProvider` is the most versatile. It implements complex logic for extracting crumbs and cookies to authenticate with the Yahoo Finance v1 API [crates/market-data/src/provider/yahoo/mod.rs:152-198](). It maps various `ProviderInstrument` types into strings like `BTC-USD` for crypto or `EURUSD=X` for FX [crates/market-data/src/provider/yahoo/mod.rs:101-113]().

### Implementation Details: Boerse Frankfurt
The `BoerseFrankfurtProvider` provides critical coverage for European assets. It includes an `isin_cache` to map tickers to ISINs using the Deutsche Boerse search endpoint [crates/market-data/src/provider/boerse_frankfurt/mod.rs:102-137](). It uses the TradingView UDF protocol to fetch historical candles [crates/market-data/src/provider/boerse_frankfurt/mod.rs:1-5]().

Sources: [crates/market-data/src/provider/yahoo/mod.rs:1-30](), [crates/market-data/src/provider/alpha_vantage/mod.rs:1-9](), [crates/market-data/src/provider/boerse_frankfurt/mod.rs:102-115]()

## Data Flow: Fetching a Quote

The process of fetching a quote for an asset (e.g., Apple Inc. on NASDAQ) follows this sequence:

1.  **Request**: `MarketDataClient::new` initializes the `ProviderRegistry` with enabled providers from the user's settings [crates/core/src/quotes/client.rs:114-152]().
2.  **Resolution**: The registry calls `SymbolResolver::resolve`. For Apple (`AAPL` on `XNAS`), the `RulesResolver` determines that no suffix is needed for US markets [crates/market-data/src/resolver/rules_resolver.rs:89-93]().
3.  **Selection**: The registry selects the highest priority provider that supports `InstrumentKind::Equity` (e.g., Yahoo) [crates/market-data/src/registry/provider_registry.rs:244-255]().
4.  **Execution**: The registry acquires a rate limit permit and calls `YahooProvider::get_historical_quotes` [crates/market-data/src/registry/provider_registry.rs:172-177]().
5.  **Validation**: The resulting `Vec<Quote>` is passed through the `QuoteValidator` to strip out invalid data points [crates/market-data/src/registry/provider_registry.rs:185-195]().

Sources: [crates/core/src/quotes/client.rs:98-101](), [crates/market-data/src/registry/provider_registry.rs:124-150](), [crates/market-data/src/resolver/rules_resolver.rs:78-93]()

---

# Page: Quote Sync, Storage & Custom Providers

# Quote Sync, Storage & Custom Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/adapters/shared/custom-provider.ts](apps/frontend/src/adapters/shared/custom-provider.ts)
- [apps/frontend/src/adapters/shared/market-data.ts](apps/frontend/src/adapters/shared/market-data.ts)
- [apps/frontend/src/hooks/use-custom-providers.ts](apps/frontend/src/hooks/use-custom-providers.ts)
- [apps/frontend/src/lib/types/custom-provider.ts](apps/frontend/src/lib/types/custom-provider.ts)
- [apps/frontend/src/pages/settings/market-data/custom-provider-form.tsx](apps/frontend/src/pages/settings/market-data/custom-provider-form.tsx)
- [apps/frontend/src/pages/settings/market-data/json-path-suggestions.tsx](apps/frontend/src/pages/settings/market-data/json-path-suggestions.tsx)
- [apps/frontend/src/pages/settings/market-data/live-preview-pane.tsx](apps/frontend/src/pages/settings/market-data/live-preview-pane.tsx)
- [apps/frontend/src/pages/settings/market-data/provider-templates.ts](apps/frontend/src/pages/settings/market-data/provider-templates.ts)
- [apps/frontend/src/pages/settings/market-data/response-preview.tsx](apps/frontend/src/pages/settings/market-data/response-preview.tsx)
- [apps/frontend/src/pages/settings/market-data/source-config-panel.tsx](apps/frontend/src/pages/settings/market-data/source-config-panel.tsx)
- [apps/frontend/src/pages/settings/market-data/use-market-data-settings.ts](apps/frontend/src/pages/settings/market-data/use-market-data-settings.ts)
- [apps/frontend/src/pages/settings/market-data/use-source-runtime.ts](apps/frontend/src/pages/settings/market-data/use-source-runtime.ts)
- [apps/server/src/api/market_data.rs](apps/server/src/api/market_data.rs)
- [apps/tauri/src/commands/market_data.rs](apps/tauri/src/commands/market_data.rs)
- [crates/core/src/assets/alternative_assets_service.rs](crates/core/src/assets/alternative_assets_service.rs)
- [crates/core/src/assets/assets_traits.rs](crates/core/src/assets/assets_traits.rs)
- [crates/core/src/custom_provider/model.rs](crates/core/src/custom_provider/model.rs)
- [crates/core/src/custom_provider/service.rs](crates/core/src/custom_provider/service.rs)
- [crates/core/src/custom_provider/store.rs](crates/core/src/custom_provider/store.rs)
- [crates/core/src/quotes/custom_scraper_provider.rs](crates/core/src/quotes/custom_scraper_provider.rs)
- [crates/core/src/quotes/mod.rs](crates/core/src/quotes/mod.rs)
- [crates/core/src/quotes/service_tests.rs](crates/core/src/quotes/service_tests.rs)
- [crates/core/src/quotes/store.rs](crates/core/src/quotes/store.rs)
- [crates/core/src/quotes/sync.rs](crates/core/src/quotes/sync.rs)
- [crates/core/src/quotes/sync_state.rs](crates/core/src/quotes/sync_state.rs)
- [crates/storage-sqlite/src/assets/repository.rs](crates/storage-sqlite/src/assets/repository.rs)
- [crates/storage-sqlite/src/custom_provider/mod.rs](crates/storage-sqlite/src/custom_provider/mod.rs)
- [crates/storage-sqlite/src/custom_provider/repository.rs](crates/storage-sqlite/src/custom_provider/repository.rs)
- [crates/storage-sqlite/src/market_data/model.rs](crates/storage-sqlite/src/market_data/model.rs)
- [crates/storage-sqlite/src/market_data/quote_sync_state_repository.rs](crates/storage-sqlite/src/market_data/quote_sync_state_repository.rs)
- [crates/storage-sqlite/src/market_data/repository.rs](crates/storage-sqlite/src/market_data/repository.rs)

</details>



The Market Data system in Wealthfolio is responsible for the lifecycle of financial instrument prices, from ingestion via external providers to persistence and gap-filling for portfolio valuation. It provides a unified facade for fetching quotes, an incremental synchronization engine that tracks state per asset, and a runtime-extensible "Custom Scraper" system for user-defined data sources.

## QuoteService: The Unified Facade

`QuoteService` serves as the central orchestration layer for all market data operations. It abstracts the complexity of multiple providers, local storage, and the synchronization engine.

### Key Responsibilities
- **Search & Resolution**: Interfaces with the `ProviderRegistry` to search for symbols across all enabled providers [crates/core/src/quotes/service.rs:1-50]().
- **CRUD Operations**: Manages manual quote entry, deletion, and CSV imports through the `QuoteStore` [apps/server/src/api/market_data.rs:116-157]().
- **Dividend Ingestion**: Fetches historical and upcoming dividend events for yield tracking [apps/server/src/api/market_data.rs:93-114]().

### Data Flow: Symbol Resolution
When a user adds an asset, the system resolves it into a canonical identity.
1. **Frontend** calls `resolve_symbol_quote` via IPC/REST [apps/tauri/src/commands/market_data.rs:219-226]().
2. **QuoteService** queries the `MarketDataClient` to fetch metadata from providers like Yahoo Finance or Alpha Vantage [crates/core/src/quotes/client.rs:1-30]().
3. **AssetService** validates and persists the instrument, assigning a `QuoteMode` (Market or Manual) [crates/core/src/assets/assets_traits.rs:131-166]().

Sources: [crates/core/src/quotes/service.rs:1-100](), [apps/server/src/api/market_data.rs:1-100](), [apps/tauri/src/commands/market_data.rs:219-235]().

---

## QuoteSyncService: Incremental Synchronization

The `QuoteSyncService` manages the background task of keeping historical prices up to date. It uses a sophisticated planning algorithm to minimize API calls and ensure data integrity.

### Sync State Tracking
Wealthfolio tracks the synchronization status of every asset in the `quote_sync_state` table [crates/core/src/quotes/sync_state.rs:1-10](). This allows the system to perform **Incremental Sync**, where it only fetches data from the `last_quote_date` to the current market date.

### Sync Planning & Categories
Before fetching, the `QuoteSyncService` categorizes assets based on their activity and existing data:
- **Active**: Positions with current holdings; synced to the latest market close [crates/core/src/quotes/sync_state.rs:143]().
- **New**: Assets recently added; requires full history backfill [crates/core/src/quotes/sync_state.rs:144]().
- **NeedsBackfill**: Assets where earlier activity was discovered; requires fetching quotes prior to the earliest stored quote [crates/core/src/quotes/sync_state.rs:148]().
- **RecentlyClosed**: Assets sold within a grace period (e.g., 30 days) continue to sync to ensure final valuation accuracy [crates/core/src/quotes/sync_state.rs:149]().

### Per-Asset Locking
To prevent race conditions during background sync, the system employs a global `SYNC_LOCKS` registry. An RAII `SyncLockGuard` ensures that only one sync operation is in flight for a specific `AssetId` at any time [crates/core/src/quotes/sync.rs:50-82]().

### System Architecture: Sync Pipeline
The following diagram illustrates the relationship between the sync service and the storage layer.

**Quote Sync Architecture**
```mermaid
graph TD
    subgraph "Sync Orchestration"
        QSS["QuoteSyncService"]
        PLAN["SyncPlanningInputs"]
        LOCK["SyncLockGuard"]
    end

    subgraph "Market Data Space"
        MDC["MarketDataClient"]
        REG["ProviderRegistry"]
        YAHOO["Yahoo Finance"]
        CSP["CustomScraperProvider"]
    end

    subgraph "Persistence (storage-sqlite)"
        QS["QuoteStore (MarketDataRepository)"]
        SSS["SyncStateStore"]
        DB[("quotes table")]
    end

    QSS --> LOCK
    QSS --> PLAN
    PLAN --> SSS
    QSS --> MDC
    MDC --> REG
    REG --> YAHOO
    REG --> CSP
    QSS --> QS
    QS --> DB
```
Sources: [crates/core/src/quotes/sync.rs:1-82](), [crates/core/src/quotes/sync_state.rs:140-165](), [crates/storage-sqlite/src/market_data/repository.rs:36-52]().

---

## QuoteStore & Carry-Forward Algorithm

Quotes are stored in the `quotes` table of the SQLite database. The `MarketDataRepository` implements the `QuoteStore` trait to handle CRUD and optimized batch upserts [crates/storage-sqlite/src/market_data/repository.rs:51-57]().

### Data Priority
When multiple quotes exist for the same day (e.g., a manual override vs. a provider quote), the system applies a tie-breaking priority:
1. **MANUAL**: Explicit user-entered prices [crates/storage-sqlite/src/market_data/repository.rs:29-30]().
2. **BROKER**: Prices synced directly from a broker connection [crates/storage-sqlite/src/market_data/repository.rs:29-30]().
3. **PROVIDER**: Prices fetched from market data APIs [crates/storage-sqlite/src/market_data/repository.rs:29-30]().

### Gap Filling (Carry-Forward)
Financial markets are not open 24/7. To provide continuous portfolio valuation, the system uses a **Carry-Forward** algorithm. If a quote is missing for a specific date (e.g., a weekend or holiday), the valuation engine looks back to the most recent available price.

The `upsert_quotes` function in the repository ensures that `MANUAL` quotes are never overwritten by automated provider updates [crates/storage-sqlite/src/market_data/repository.rs:120-166]().

Sources: [crates/storage-sqlite/src/market_data/repository.rs:25-35](), [crates/storage-sqlite/src/market_data/repository.rs:120-166]().

---

## Custom Scraper Provider System

Wealthfolio allows users to define their own data sources via the `CustomScraperProvider`. This is useful for assets not covered by standard APIs, such as niche mutual funds, local real estate indices, or private equity.

### Configuration & Templates
A custom provider consists of one or more "Sources" (Latest or Historical). Each source defines:
- **URL Template**: Supports variables like `{SYMBOL}`, `{ISIN}`, `{CURRENCY}`, and `{DATE:format}` [crates/core/src/custom_provider/model.rs:34-58]().
- **Format**: Supports `JSON`, `HTML`, `HTML Table`, and `CSV` [crates/core/src/custom_provider/model.rs:6]().
- **Extraction Paths**: Uses JSONPath for JSON, CSS Selectors for HTML, and column indices for CSV/Tables [crates/core/src/custom_provider/model.rs:145-170]().

### Runtime Execution
The `CustomScraperProvider` implements the `MarketDataProvider` trait from the `wealthfolio-market-data` crate. At runtime, it:
1. Expands the URL template [crates/core/src/quotes/custom_scraper_provider.rs:55-89]().
2. Injects browser-like headers to bypass basic bot protection [crates/core/src/custom_provider/model.rs:87-128]().
3. Fetches the content and extracts the price using the configured path [crates/core/src/quotes/custom_scraper_provider.rs:119-173]().

### Code Entity Mapping: Custom Provider
This diagram maps the frontend configuration entities to the backend service and storage logic.

**Custom Provider Data Flow**
```mermaid
sequenceDiagram
    participant UI as "custom-provider-form.tsx"
    participant API as "CustomProviderService"
    participant REPO as "CustomProviderSqliteRepository"
    participant SCRAPER as "CustomScraperProvider"

    UI->>API: create(NewCustomProvider)
    API->>API: validate_source_kind_format()
    API->>REPO: create()
    REPO-->>API: CustomProviderWithSources
    API-->>UI: Success

    Note over UI, SCRAPER: During Market Sync
    SCRAPER->>REPO: get_source_by_kind(provider_code, "latest")
    REPO-->>SCRAPER: CustomProviderSource
    SCRAPER->>SCRAPER: expand_template(url, context)
    SCRAPER->>SCRAPER: fetch_body()
    SCRAPER->>SCRAPER: extract_html_value() / parse_json()
```

Sources: [crates/core/src/custom_provider/service.rs:46-78](), [crates/core/src/quotes/custom_scraper_provider.rs:1-50](), [apps/frontend/src/pages/settings/market-data/custom-provider-form.tsx:60-85](), [crates/storage-sqlite/src/custom_provider/repository.rs:102-136]().

---

# Page: Asset Management

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/features/devices-sync/services/sync-service.pairing.test.ts](apps/frontend/src/features/devices-sync/services/sync-service.pairing.test.ts)
- [apps/frontend/src/pages/asset/asset-edit-sheet.tsx](apps/frontend/src/pages/asset/asset-edit-sheet.tsx)
- [crates/core/src/assets/asset_id.rs](crates/core/src/assets/asset_id.rs)
- [crates/core/src/assets/assets_model.rs](crates/core/src/assets/assets_model.rs)
- [crates/core/src/assets/assets_model_tests.rs](crates/core/src/assets/assets_model_tests.rs)
- [crates/core/src/assets/assets_service.rs](crates/core/src/assets/assets_service.rs)
- [crates/core/src/assets/auto_classification.rs](crates/core/src/assets/auto_classification.rs)
- [crates/core/src/assets/mod.rs](crates/core/src/assets/mod.rs)

</details>



The Asset Management system is responsible for the modeling, identity resolution, and classification of all financial instruments within Wealthfolio. It bridges the gap between raw data from external providers (like Yahoo Finance or CoinGecko) and the internal portfolio engine by ensuring every holding is mapped to a unique, canonical instrument.

The system distinguishes between **Market Instruments** (Investment kind), which are automatically priced and tracked via lots, and **Alternative Assets**, which represent physical or non-standard holdings like real estate or collectibles.

## System Overview

The core of the asset system is defined by the `Asset` model and its behavioral classifications.

### Core Entities
*   **AssetKind**: Defines the broad behavior of the asset. `INVESTMENT` and `PRIVATE_EQUITY` are treated as tradable securities, while `PROPERTY`, `VEHICLE`, and `LIABILITY` are treated as alternative assets [crates/core/src/assets/assets_model.rs:28-39]().
*   **InstrumentType**: A granular classification for market instruments (e.g., `EQUITY`, `CRYPTO`, `BOND`, `OPTION`) used primarily for routing to the correct market data provider [crates/core/src/assets/assets_model.rs:47-54]().
*   **QuoteMode**: Determines if an asset is priced via the `MARKET` data pipeline or updated `MANUAL`ly by the user [crates/core/src/assets/assets_model.rs:59-63]().

### Asset Resolution Pipeline
Wealthfolio uses a multi-stage pipeline to resolve ambiguous symbols (e.g., "AAPL" or "BTC-USD") into canonical database entities. This process involves stripping provider-specific suffixes (like Yahoo's `.TO`), identifying crypto pairs, and checking a local index before querying external providers [crates/core/src/assets/assets_service.rs:135-185]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Input: 'AAPL' or 'BTC-USD'"]
    end

    subgraph "Code Entity Space (AssetService)"
        Resolver["AssetService::resolve_assets"]
        LocalIndex["AssetResolutionLocalIndex"]
        Identity["CanonicalMarketIdentity"]
        ProviderSearch["QuoteService::search_symbols"]
    end

    Input --> Resolver
    Resolver --> LocalIndex
    LocalIndex -- "1. Match by ISIN/InstrumentKey" --> Identity
    LocalIndex -- "2. Match by Symbol/Alias" --> Identity
    Identity -- "Not Found" --> ProviderSearch
    ProviderSearch -- "Found" --> NewAsset["NewAsset Struct"]
    NewAsset --> DB[("SQLite: assets table")]
```
Sources: [crates/core/src/assets/assets_service.rs:82-130](), [crates/core/src/assets/assets_service.rs:187-210](), [crates/core/src/assets/assets_model.rs:253-268]()

---

## Sub-Systems

### Asset Service & Identity Resolution
The `AssetService` handles the lifecycle of asset creation and identification. It manages the `InstrumentKey`, a unique string generated from a combination of symbol, exchange MIC, and instrument type to prevent duplicate securities across different exchanges. It also handles specialized logic for crypto pair splitting and CUSIP-to-ISIN normalization.

For details, see [Asset Service & Identity Resolution](#5.1).

### Auto-Classification & Taxonomies
When an asset is added, the `AutoClassificationService` attempts to map it to standard taxonomies. It uses provider metadata (like Yahoo's `quoteType` and `sector`) to automatically assign GICS sectors, regions, and asset classes. This ensures that new holdings immediately contribute to portfolio allocation views without manual tagging.

For details, see [Auto-Classification & Taxonomies](#5.2).

### Alternative Assets & Manual Valuations
Assets that lack a public ticker (e.g., a home or a car) are managed via the `AlternativeAssetService`. These assets bypass the market data pipeline and rely on `QuoteMode::Manual`. The system supports tracking liabilities (mortgages/loans) and linking them to specific assets to calculate net equity.

For details, see [Alternative Assets & Manual Valuations](#5.3).

---

## Technical Mapping

The following diagram illustrates how frontend UI components interact with the Rust backend services to manage assets.

```mermaid
sequenceDiagram
    participant UI as AssetEditSheet (React)
    participant Adapter as invoke('assets_update_profile')
    participant Service as AssetService (Rust)
    participant Classifier as AutoClassificationService
    participant DB as SQLite (assets table)

    UI->>Adapter: Submit Form Data
    Adapter->>Service: UpdateAssetProfile
    Service->>Classifier: ClassificationInput
    Classifier-->>Service: Taxonomy Assignments
    Service->>DB: UPDATE assets SET ...
    DB-->>UI: Success (via DomainEvent)
```
Sources: [apps/frontend/src/pages/asset/asset-edit-sheet.tsx:75-85](), [crates/core/src/assets/assets_service.rs:608-640](), [crates/core/src/assets/auto_classification.rs:172-195]()

### Key Data Structures

| Struct/Enum | Purpose | File |
|:---|:---|:---|
| `Asset` | The primary relational model for all instruments. | [crates/core/src/assets/assets_model.rs:205-240]() |
| `AssetSpec` | Template used for creating or ensuring an asset exists. | [crates/core/src/assets/assets_model.rs:325-340]() |
| `OptionSpec` | Specialized metadata for derivatives (strike, expiry, multiplier). | [crates/core/src/assets/assets_model.rs:121-128]() |
| `BondSpec` | Specialized metadata for fixed-income (maturity, coupon rate). | [crates/core/src/assets/assets_model.rs:133-139]() |

Sources: [crates/core/src/assets/assets_model.rs:1-150]()

---

# Page: Asset Service & Identity Resolution

# Asset Service & Identity Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/components/ticker-avatar.test.tsx](apps/frontend/src/components/ticker-avatar.test.tsx)
- [apps/frontend/src/components/ticker-avatar.tsx](apps/frontend/src/components/ticker-avatar.tsx)
- [apps/frontend/src/features/devices-sync/services/sync-service.pairing.test.ts](apps/frontend/src/features/devices-sync/services/sync-service.pairing.test.ts)
- [apps/frontend/src/hooks/use-platform.ts](apps/frontend/src/hooks/use-platform.ts)
- [apps/frontend/src/pages/activity/components/forms/fields/__tests__/symbol-search.test.tsx](apps/frontend/src/pages/activity/components/forms/fields/__tests__/symbol-search.test.tsx)
- [apps/frontend/src/pages/activity/components/forms/fields/amount-input.tsx](apps/frontend/src/pages/activity/components/forms/fields/amount-input.tsx)
- [apps/frontend/src/pages/activity/import/steps/asset-review-step.tsx](apps/frontend/src/pages/activity/import/steps/asset-review-step.tsx)
- [apps/frontend/src/pages/activity/import/utils/asset-review-utils.ts](apps/frontend/src/pages/activity/import/utils/asset-review-utils.ts)
- [apps/frontend/src/pages/asset/asset-edit-sheet.tsx](apps/frontend/src/pages/asset/asset-edit-sheet.tsx)
- [apps/frontend/src/pages/asset/asset-utils.test.ts](apps/frontend/src/pages/asset/asset-utils.test.ts)
- [apps/frontend/src/pages/asset/asset-utils.ts](apps/frontend/src/pages/asset/asset-utils.ts)
- [apps/frontend/src/pages/asset/assets-page.tsx](apps/frontend/src/pages/asset/assets-page.tsx)
- [apps/frontend/src/pages/asset/create-security-dialog.tsx](apps/frontend/src/pages/asset/create-security-dialog.tsx)
- [crates/core/src/assets/asset_id.rs](crates/core/src/assets/asset_id.rs)
- [crates/core/src/assets/assets_model.rs](crates/core/src/assets/assets_model.rs)
- [crates/core/src/assets/assets_model_tests.rs](crates/core/src/assets/assets_model_tests.rs)
- [crates/core/src/assets/assets_service.rs](crates/core/src/assets/assets_service.rs)
- [crates/core/src/assets/auto_classification.rs](crates/core/src/assets/auto_classification.rs)
- [crates/core/src/assets/mod.rs](crates/core/src/assets/mod.rs)
- [crates/market-data/src/resolver/exchange_metadata.rs](crates/market-data/src/resolver/exchange_metadata.rs)
- [crates/market-data/src/resolver/exchange_suffixes.rs](crates/market-data/src/resolver/exchange_suffixes.rs)
- [crates/market-data/src/resolver/exchanges.json](crates/market-data/src/resolver/exchanges.json)
- [packages/ui/src/components/common/ticker-avatar.tsx](packages/ui/src/components/common/ticker-avatar.tsx)
- [packages/ui/src/components/ui/data-table/data-table-faceted-filter.tsx](packages/ui/src/components/ui/data-table/data-table-faceted-filter.tsx)
- [packages/ui/src/components/ui/faceted-filter.tsx](packages/ui/src/components/ui/faceted-filter.tsx)
- [packages/ui/src/components/ui/select.tsx](packages/ui/src/components/ui/select.tsx)

</details>



The **Asset Service** is the central authority for managing financial instruments within Wealthfolio. It is responsible for resolving ambiguous asset references (e.g., from CSV imports or broker syncs) into canonical identities, normalizing market data identifiers across multiple providers, and maintaining the metadata required for valuation and classification.

## Asset Resolution Pipeline

The `AssetService` implements a multi-stage resolution pipeline designed to find the best match for a given set of identifiers (symbol, ISIN, name, exchange). This process is critical for deduplicating assets and ensuring that activities are linked to the correct market instruments.

### Resolution Stages

1.  **Local Index Lookup**: The service first checks the `AssetResolutionLocalIndex` [crates/core/src/assets/assets_service.rs:82-89](). This index caches existing assets by ID, ISIN, `instrument_key`, and symbol to avoid redundant database queries.
2.  **Identity Matching**: It attempts to match the input against local assets using `asset_matches_identity` [crates/core/src/assets/assets_service.rs:140-185](). This logic handles nuances like matching symbols across different exchanges or validating that the `InstrumentType` (e.g., Equity vs. Crypto) aligns.
3.  **Provider Search**: If no local match is found, the service uses the `QuoteService` to perform a search across configured market data providers (e.g., Yahoo Finance) [crates/core/src/assets/assets_service.rs:7]().
4.  **Ranking & Selection**: Search results are ranked. The system prioritizes exact symbol matches, matches on the user's preferred exchange, or matches where the currency aligns with the portfolio's requirements.

### Data Flow: Identity Resolution

The following diagram illustrates how an ambiguous input (like a ticker from a CSV) is resolved into a concrete `Asset` entity.

**Identity Resolution Sequence**
```mermaid
sequenceDiagram
    participant U as User/Importer
    participant AS as AssetService
    participant LI as AssetResolutionLocalIndex
    participant QS as QuoteService
    participant MD as MarketDataProvider

    U->>AS: resolve_asset(AssetResolutionInput)
    AS->>LI: find_by_isin / find_by_symbol
    alt Local Match Found
        LI-->>AS: Asset
    else No Local Match
        AS->>QS: search_symbols(query)
        QS->>MD: Provider Search (Yahoo/AlphaVantage)
        MD-->>QS: SymbolSearchResult[]
        QS-->>AS: SymbolSearchResult[]
        AS->>AS: select_best_match(results)
    end
    AS-->>U: AssetResolutionOutput
```
Sources: [crates/core/src/assets/assets_service.rs:82-185](), [crates/core/src/assets/assets_service.rs:205-250]()

## Canonical Identity & Normalization

To maintain consistency across disparate data sources, Wealthfolio uses several normalization techniques.

### InstrumentKey Generation
An `instrument_key` is a unique string used to identify a specific instrument across the system. It is generated via `instrument_key_for_identity` [crates/core/src/assets/assets_service.rs:53-70]().
- **Equities**: Formatted as `TYPE:SYMBOL@MIC` (e.g., `EQUITY:AAPL@XNAS`).
- **Crypto/FX**: Formatted as `TYPE:SYMBOL/CURRENCY` (e.g., `CRYPTO:BTC/USD`).

### Normalization Logic
- **Yahoo Suffix Stripping**: Symbols are often stripped of exchange suffixes (like `.TO` or `.DE`) to find the base ticker during resolution [crates/core/src/assets/asset_id.rs:29-31]().
- **Crypto Pair Splitting**: The system can split combined pairs (e.g., `BTCUSD`) into base and quote components using `parse_crypto_pair_symbol` [crates/core/src/assets/asset_id.rs:12]().
- **CUSIP to ISIN**: For US instruments, the system handles conversion and lookup logic to ensure US-based identifiers map to international standards where possible [crates/core/src/assets/assets_service.rs:9]().
- **CanonicalMarketIdentity**: The `canonicalize_market_identity` function ensures that symbols and exchanges are stored in a standard format regardless of how the provider returned them [crates/core/src/assets/assets_model.rs:35]().

Sources: [crates/core/src/assets/assets_service.rs:53-70](), [crates/core/src/assets/assets_model.rs:149-175](), [crates/market-data/src/resolver/exchanges.json:1-240]()

## Asset Domain Model

Assets are classified by `AssetKind` (behavioral category) and `InstrumentType` (market category).

| Field | Type | Description |
| :--- | :--- | :--- |
| `kind` | `AssetKind` | `INVESTMENT`, `PROPERTY`, `LIABILITY`, etc. [crates/core/src/assets/assets_model.rs:28-39]() |
| `instrument_type` | `InstrumentType` | `EQUITY`, `CRYPTO`, `BOND`, `OPTION`, `METAL`. [crates/core/src/assets/assets_model.rs:47-54]() |
| `quote_mode` | `QuoteMode` | `MARKET` (auto-sync) or `MANUAL` (user-defined). [crates/core/src/assets/assets_model.rs:59-63]() |
| `instrument_key` | `String` | The canonical unique identifier. [crates/core/src/assets/assets_service.rs:53]() |

### Code Entity Mapping
The following diagram maps the logical concepts of an asset to the specific Rust structs and TypeScript types used in the codebase.

**Asset Entity Mapping**
```mermaid
classDiagram
    class Asset_Rust {
        <<struct>>
        String id
        AssetKind kind
        Option~InstrumentType~ instrument_type
        Option~String~ instrument_key
        QuoteMode quote_mode
        Option~Value~ metadata
    }

    class Asset_TS {
        <<interface>>
        string id
        AssetKind kind
        InstrumentType instrumentType
        string quoteCcy
        QuoteMode quoteMode
    }

    class AssetService_Rust {
        <<trait>>
        ensure_assets()
        resolve_asset()
        update_asset_profile()
    }

    Asset_Rust ..> Asset_TS : Serializes to
    AssetService_Rust --> Asset_Rust : Manages
```
Sources: [crates/core/src/assets/assets_model.rs:26-54](), [apps/frontend/src/lib/types.ts:8](), [crates/core/src/assets/assets_traits.rs:17-41]()

## Manual Overrides & AssetEditSheet

While the system automates resolution, users can manually override any asset property via the `AssetEditSheet` [apps/frontend/src/pages/asset/asset-edit-sheet.tsx:23]().

### Key Features
- **Quote Mode Toggle**: Users can switch an asset from `MARKET` to `MANUAL` pricing. In manual mode, Wealthfolio stops attempting to fetch prices from providers [apps/frontend/src/pages/asset/asset-edit-sheet.tsx:173-199]().
- **Provider Configuration**: Users can define `providerConfig` overrides, specifying exactly which provider and symbol to use for a specific asset (e.g., forcing a specific Yahoo Finance ticker) [apps/frontend/src/pages/asset/asset-edit-sheet.tsx:84]().
- **Metadata Management**: For complex instruments like Options or Bonds, the UI allows editing specific attributes (Strike, Expiration, Coupon Rate) which are stored in the asset's JSON `metadata` blob [apps/frontend/src/pages/asset/asset-edit-sheet.tsx:118-131]().

Sources: [apps/frontend/src/pages/asset/asset-edit-sheet.tsx:61-85](), [apps/frontend/src/pages/asset/asset-edit-sheet.tsx:134-152]()

## Auto-Classification Integration

When an asset is resolved or created, the `AutoClassificationService` attempts to categorize it based on provider data [crates/core/src/assets/auto_classification.rs:1-8]().
- **Sector Mapping**: Maps provider sector strings (e.g., "Technology") to GICS IDs [crates/core/src/assets/auto_classification.rs:139-157]().
- **Instrument Mapping**: Maps provider types (e.g., "ETF", "MUTUALFUND") to the internal taxonomy [crates/core/src/assets/auto_classification.rs:26-52]().
- **Region Mapping**: Uses the exchange MIC or provider country data to assign a geographical region [crates/core/src/assets/auto_classification.rs:7]().

Sources: [crates/core/src/assets/auto_classification.rs:26-157](), [crates/core/src/assets/assets_service.rs:18]()

---

# Page: Auto-Classification & Taxonomies

# Auto-Classification & Taxonomies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/features/devices-sync/services/sync-service.pairing.test.ts](apps/frontend/src/features/devices-sync/services/sync-service.pairing.test.ts)
- [apps/frontend/src/pages/asset/asset-edit-sheet.tsx](apps/frontend/src/pages/asset/asset-edit-sheet.tsx)
- [crates/core/src/assets/asset_id.rs](crates/core/src/assets/asset_id.rs)
- [crates/core/src/assets/assets_model.rs](crates/core/src/assets/assets_model.rs)
- [crates/core/src/assets/assets_model_tests.rs](crates/core/src/assets/assets_model_tests.rs)
- [crates/core/src/assets/assets_service.rs](crates/core/src/assets/assets_service.rs)
- [crates/core/src/assets/auto_classification.rs](crates/core/src/assets/auto_classification.rs)
- [crates/core/src/assets/mod.rs](crates/core/src/assets/mod.rs)
- [crates/core/src/portfolio/allocation/allocation_model.rs](crates/core/src/portfolio/allocation/allocation_model.rs)
- [crates/core/src/portfolio/allocation/allocation_service.rs](crates/core/src/portfolio/allocation/allocation_service.rs)
- [crates/core/src/taxonomies/taxonomy_model.rs](crates/core/src/taxonomies/taxonomy_model.rs)
- [crates/core/src/taxonomies/taxonomy_service.rs](crates/core/src/taxonomies/taxonomy_service.rs)
- [crates/core/src/taxonomies/taxonomy_traits.rs](crates/core/src/taxonomies/taxonomy_traits.rs)
- [crates/storage-sqlite/src/taxonomies/repository.rs](crates/storage-sqlite/src/taxonomies/repository.rs)

</details>



The Auto-Classification and Taxonomy system provides the infrastructure for organizing financial instruments into meaningful analytical buckets. It transforms raw market data (like Yahoo Finance sector strings or country codes) into a structured hierarchy used for portfolio rebalancing, drift analysis, and risk reporting.

## Auto-Classification Service

The `AutoClassificationService` is responsible for mapping external provider metadata to Wealthfolio's internal taxonomy categories. This process occurs during asset creation or when market data profiles are updated.

### Mapping Logic
The service implements several mapping functions that translate external strings into internal category IDs:

*   **Instrument Type Mapping**: Maps Yahoo `quoteType` (e.g., "EQUITY", "ETF", "CRYPTOCURRENCY") to the `instrument_type` taxonomy [crates/core/src/assets/auto_classification.rs:26-52](). It also includes specialized logic to detect government bonds by analyzing name keywords like "TREASURY" or "GILT" [crates/core/src/assets/auto_classification.rs:57-73]().
*   **Asset Class Mapping**: Maps the same provider types to broader classes such as `EQUITY`, `FIXED_INCOME`, or `DIGITAL_ASSETS` [crates/core/src/assets/auto_classification.rs:78-95]().
*   **GICS Sector Mapping**: Translates Yahoo's simplified sector names (e.g., "Information Technology", "Financial Services") into formal GICS sector codes (e.g., "45", "40") [crates/core/src/assets/auto_classification.rs:139-157]().
*   **Region Mapping**: Maps country names or codes to regional categories [crates/core/src/assets/auto_classification.rs:160-170]().

### Data Flow: External to Internal Classification

The following diagram illustrates how the `AutoClassificationService` bridges the gap between raw provider data and the system's internal `TaxonomyService`.

**Classification Data Flow**
```mermaid
graph TD
    subgraph "Natural Language / External Space"
        A["Yahoo Quote Type: 'ETF'"]
        B["Yahoo Sector: 'Technology'"]
        C["Yahoo Country: 'United States'"]
    end

    subgraph "AutoClassificationService [crates/core/src/assets/auto_classification.rs]"
        D["map_quote_type_to_instrument_type()"]
        E["map_sector_to_gics()"]
        F["map_country_to_region()"]
    end

    subgraph "Code Entity Space [crates/core/src/taxonomies/]"
        G["Category ID: 'ETF'"]
        H["Category ID: '45'"]
        I["Category ID: 'USA'"]
        J["NewAssetTaxonomyAssignment"]
    end

    A --> D
    B --> E
    C --> F
    D --> G
    E --> H
    F --> I
    G & H & I --> J
    J --> K["TaxonomyService::assign_asset_to_category()"]
```
Sources: [crates/core/src/assets/auto_classification.rs:1-170](), [crates/core/src/taxonomies/taxonomy_service.rs:189-203]()

## Taxonomy Service & Storage

The `TaxonomyService` manages the lifecycle of taxonomies and their constituent categories. Taxonomies can be **System** (built-in, like GICS sectors) or **Custom** (user-defined).

### Key Components
*   **TaxonomyService**: Implements business logic, including recursive flattening of JSON structures into database records [crates/core/src/taxonomies/taxonomy_service.rs:27-62]() and validation of asset assignments (e.g., ensuring total weight does not exceed 100% / 10,000 basis points) [crates/core/src/taxonomies/taxonomy_service.rs:108-186]().
*   **TaxonomyRepository**: Handles SQLite persistence using Diesel. It manages three primary tables: `taxonomies`, `taxonomy_categories`, and `asset_taxonomy_assignments` [crates/storage-sqlite/src/taxonomies/repository.rs:24-26]().
*   **Basis Points**: All weights in the system are stored as integers representing basis points (1% = 100 bps) to avoid floating-point rounding errors [crates/core/src/taxonomies/taxonomy_service.rs:139-145]().

### Taxonomy Models
| Model | Description | File |
| :--- | :--- | :--- |
| `Taxonomy` | Defines a classification axis (e.g., "Sectors"). Supports `is_single_select` and `is_system`. | [crates/core/src/taxonomies/taxonomy_model.rs]() |
| `Category` | A node within a taxonomy. Supports hierarchical nesting via `parent_id`. | [crates/core/src/taxonomies/taxonomy_model.rs]() |
| `AssetTaxonomyAssignment` | Links an `Asset` to a `Category` with a specific `weight`. | [crates/core/src/taxonomies/taxonomy_model.rs]() |

Sources: [crates/core/src/taxonomies/taxonomy_service.rs:1-187](), [crates/storage-sqlite/src/taxonomies/repository.rs:49-136]()

## Allocation Mapping

The `AllocationService` bridges holdings to the taxonomy system to produce the "Portfolio Allocation" view.

### Allocation Logic
1.  **Holding Resolution**: The service retrieves all holdings for an account or portfolio [crates/core/src/portfolio/allocation/allocation_service.rs:32-44]().
2.  **Assignment Lookup**: For each holding, it fetches the `AssetTaxonomyAssignment` from the database [crates/core/src/portfolio/allocation/allocation_service.rs:185-193]().
3.  **Weight Application**: If an asset is assigned to multiple categories (e.g., a "Balanced Fund" split 60% Equity / 40% Debt), the service calculates the proportional market value for each category [crates/core/src/portfolio/allocation/allocation_service.rs:213-225]().
4.  **Roll-up**: Categories are rolled up to top-level parents for specific taxonomies like GICS or Regions to provide a clean high-level overview [crates/core/src/portfolio/allocation/allocation_service.rs:93-98]().

**Allocation Service Architecture**
```mermaid
graph LR
    subgraph "Input Services"
        HS["HoldingsServiceTrait"]
        TS["TaxonomyServiceTrait"]
    end

    subgraph "AllocationService [crates/core/src/portfolio/allocation/allocation_service.rs]"
        P["get_portfolio_allocations()"]
        C["contribution_shares_for_holding()"]
        R["rollup_to_top_level()"]
    end

    subgraph "Output Models [crates/core/src/portfolio/allocation/allocation_model.rs]"
        PA["PortfolioAllocations"]
        TA["TaxonomyAllocation"]
        CA["CategoryAllocation"]
    end

    HS & TS --> P
    P --> C
    C --> R
    R --> PA
    PA --> TA
    TA --> CA
```
Sources: [crates/core/src/portfolio/allocation/allocation_service.rs:77-151](), [crates/core/src/portfolio/allocation/allocation_model.rs:54-87]()

## Asset Overrides & Manual Classification

Users can manually override auto-classification results via the `AssetEditSheet` in the frontend.

*   **UI Integration**: The `AssetEditSheet` uses `SingleSelectTaxonomy` and `MultiSelectTaxonomy` components to allow users to assign assets to categories [apps/frontend/src/pages/asset/asset-edit-sheet.tsx:2-3]().
*   **Quote Mode**: Assets can be toggled between `MARKET` and `MANUAL` pricing modes. In `MANUAL` mode, auto-classification is typically bypassed as the user takes full control of the asset's metadata [apps/frontend/src/pages/asset/asset-edit-sheet.tsx:68-82]().
*   **Persistence**: Changes are sent via `AssetService::update_asset_profile`, which updates the `Asset` record and refreshes the `AssetTaxonomyAssignment` entries [crates/core/src/assets/assets_service.rs:15]().

Sources: [apps/frontend/src/pages/asset/asset-edit-sheet.tsx:1-152](), [crates/core/src/assets/assets_service.rs:12-22]()

---

# Page: Alternative Assets & Manual Valuations

# Alternative Assets & Manual Valuations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/components/page/swipable-page.tsx](apps/frontend/src/components/page/swipable-page.tsx)
- [apps/frontend/src/components/page/swipable-routes-page.tsx](apps/frontend/src/components/page/swipable-routes-page.tsx)
- [apps/frontend/src/features/ai-assistant/components/thread.tsx](apps/frontend/src/features/ai-assistant/components/thread.tsx)
- [apps/frontend/src/pages/asset/alternative-assets/components/alternative-asset-quick-add-schema.ts](apps/frontend/src/pages/asset/alternative-assets/components/alternative-asset-quick-add-schema.ts)
- [apps/frontend/src/pages/asset/alternative-assets/components/update-valuation-schema.ts](apps/frontend/src/pages/asset/alternative-assets/components/update-valuation-schema.ts)
- [apps/frontend/src/pages/asset/asset-lots-table.tsx](apps/frontend/src/pages/asset/asset-lots-table.tsx)
- [apps/frontend/src/pages/asset/asset-profile-page.tsx](apps/frontend/src/pages/asset/asset-profile-page.tsx)
- [apps/frontend/src/pages/dashboard/dashboard-content.tsx](apps/frontend/src/pages/dashboard/dashboard-content.tsx)
- [apps/frontend/src/pages/dashboard/portfolio-page.tsx](apps/frontend/src/pages/dashboard/portfolio-page.tsx)
- [apps/frontend/src/pages/net-worth/net-worth-chart.tsx](apps/frontend/src/pages/net-worth/net-worth-chart.tsx)
- [apps/frontend/src/pages/net-worth/net-worth-content.tsx](apps/frontend/src/pages/net-worth/net-worth-content.tsx)
- [apps/frontend/src/pages/settings/settings-layout.tsx](apps/frontend/src/pages/settings/settings-layout.tsx)
- [apps/tauri/src/commands/alternative_assets.rs](apps/tauri/src/commands/alternative_assets.rs)
- [crates/core/src/accounts/accounts_constants.rs](crates/core/src/accounts/accounts_constants.rs)
- [crates/core/src/portfolio/holdings/holdings_model.rs](crates/core/src/portfolio/holdings/holdings_model.rs)
- [crates/core/src/portfolio/holdings/holdings_service.rs](crates/core/src/portfolio/holdings/holdings_service.rs)
- [crates/core/src/portfolio/holdings/holdings_valuation_service_tests.rs](crates/core/src/portfolio/holdings/holdings_valuation_service_tests.rs)
- [crates/core/src/portfolio/net_worth/net_worth_model.rs](crates/core/src/portfolio/net_worth/net_worth_model.rs)
- [crates/core/src/portfolio/net_worth/net_worth_service.rs](crates/core/src/portfolio/net_worth/net_worth_service.rs)
- [crates/core/src/portfolio/net_worth/net_worth_service_tests.rs](crates/core/src/portfolio/net_worth/net_worth_service_tests.rs)

</details>



Wealthfolio distinguishes between "standard" assets (securities with automated market data feeds) and "alternative" assets. Alternative assets are instruments where the user typically provides manual valuations or where the asset represents a non-marketable physical item or a liability.

## Alternative Asset Taxonomy

Alternative assets are identified by their `AssetKind` in the Rust core. Unlike standard `Investment` assets, these are often excluded from standard performance metrics (like TWR) but are central to the Net Worth calculation.

| AssetKind | Description | Net Worth Category |
| :--- | :--- | :--- |
| `PROPERTY` | Real estate or land. | `Property` |
| `VEHICLE` | Cars, boats, etc. | `Vehicle` |
| `COLLECTIBLE` | Art, watches, wine. | `Collectible` |
| `PRECIOUS_METAL` | Gold, silver (often manually valued). | `Precious Metal` |
| `LIABILITY` | Mortgages, loans, debt. | `Liability` |
| `OTHER` | Any other manual asset. | `Other Assets` |

Sources: `[crates/core/src/portfolio/net_worth/net_worth_service.rs:73-84]()`, `[crates/core/src/portfolio/net_worth/net_worth_service.rs:180-190]()`

## Manual Valuations & Snapshots

Because alternative assets do not have automated ticker symbols (e.g., a personal residence), Wealthfolio uses a **Manual Snapshot** system. Instead of the `ActivityService` deriving state from transactions, the user creates `AccountStateSnapshot` entries directly.

### Data Flow: Manual Update
1. **Frontend**: The user enters a new valuation in the `AlternativeAssetContent` or via the `AssetEditSheet`.
2. **IPC/REST**: The command `update_alternative_asset_valuation` is invoked.
3. **Backend**: The `SnapshotService` saves a new snapshot with `SnapshotSource::Manual`.
4. **Recalculation**: The `NetWorthService` consumes these snapshots to update the historical time series.

### Code Entity Mapping: Valuation Flow

The following diagram maps the UI interaction for updating a property value to the underlying Rust services.

"Manual Valuation Flow"
```mermaid
graph TD
    UI["AssetProfilePage (UI)"] -- "updateAssetValuation()" --> ADAPT["Alternative Asset Adapter"]
    ADAPT -- "IPC: update_alternative_asset_valuation" --> CMD["tauri::commands::alternative_assets"]
    CMD -- "calls" --> SN_SVC["SnapshotService"]
    SN_SVC -- "Persists" --> DB[("sqlite: snapshots table")]
    
    NW_SVC["NetWorthService"] -- "Reads latest" --> DB
    NW_SVC -- "Computes" --> RESP["NetWorthResponse"]
    RESP --> NW_UI["NetWorthContent (UI)"]

    subgraph "crates/core/src/portfolio"
        SN_SVC
        NW_SVC
    end
```
Sources: `[apps/frontend/src/pages/asset/asset-profile-page.tsx:55-62]()`, `[crates/core/src/portfolio/net_worth/net_worth_service.rs:29-37]()`

## Quick-Add Flow & Liability Linking

Wealthfolio provides a specialized "Quick-Add" flow for alternative assets to bypass the complex security-search pipeline used for stocks.

### Liability Linking
A unique feature of the alternative asset system is the ability to link a `LIABILITY` (e.g., a Mortgage) to a `PROPERTY`.
- **Logic**: When adding a property, the UI offers to "Add a Mortgage".
- **Implementation**: The `AlternativeAssetQuickAddModal` tracks a `linkedAssetId`.
- **UI Interaction**: In `PortfolioPage`, `handleOpenLiabilityQuickAdd` captures the `propertyId` to pre-populate the liability form.

Sources: `[apps/frontend/src/pages/dashboard/portfolio-page.tsx:65-74]()`, `[apps/frontend/src/pages/dashboard/portfolio-page.tsx:168-185]()`

## Net Worth Integration

The `NetWorthService` is responsible for aggregating standard holdings (from `HoldingsService`) and alternative assets.

### Categorization Logic
The service maps assets to categories for the Net Worth breakdown:
- **By Account Type**: `CASH` accounts map to `AssetCategory::Cash`. `CREDIT_CARD` maps to `AssetCategory::Liability`.
- **By Asset Kind**: `AssetKind::Property` maps to `AssetCategory::Property`.

### Staleness Tracking
Alternative assets often suffer from stale data. The system tracks the last update date and compares it against `STALENESS_THRESHOLD_DAYS` (default 90 days). If a valuation is older than this, it is flagged in the `NetWorthResponse` as a `StaleAssetInfo` object, which triggers a warning in the `NetWorthContent` UI.

"Net Worth Entity Relationship"
```mermaid
graph LR
    subgraph "Domain Entities"
        A["Asset (PROPERTY/LIABILITY)"]
        S["AccountStateSnapshot"]
        H["Holding"]
    end

    subgraph "Calculation Services"
        NWS["NetWorthService"]
        HVS["HoldingsValuationService"]
    end

    A --> S
    S --> H
    H --> HVS
    HVS --> NWS
    NWS --> OUT["NetWorthResponse"]
```
Sources: `[crates/core/src/portfolio/net_worth/net_worth_service.rs:26-26]()`, `[crates/core/src/portfolio/net_worth/net_worth_service.rs:63-84]()`, `[apps/frontend/src/pages/net-worth/net-worth-content.tsx:163-163]()`

## Technical Implementation Details

### Holdings vs. Snapshots
For alternative assets, the `HoldingsService` converts snapshots into `Holding` objects.
- **Function**: `holdings_from_snapshot` in `HoldingsService`.
- **Behavior**: It performs a lightweight conversion without attempting to fetch market quotes, as alternative assets use the price embedded in the snapshot.

### Asset Profile Polymorphism
The `AssetProfilePage` adapts its UI based on whether the asset is "alternative":
- **Standard Assets**: Show `AssetLotsTable` and `ActivityTable`.
- **Alternative Assets**: Show `AssetSnapshotHistory` and `AlternativeAssetContent`.

Sources: `[crates/core/src/portfolio/holdings/holdings_service.rs:47-51]()`, `[apps/frontend/src/pages/asset/asset-profile-page.tsx:55-67]()`, `[apps/frontend/src/pages/asset/asset-profile-page.tsx:122-131]()`

---

# Page: Activity Import & CSV Pipeline

# Activity Import & CSV Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/lib/schemas.ts](apps/frontend/src/lib/schemas.ts)
- [apps/frontend/src/pages/activity/import/activity-import-page.tsx](apps/frontend/src/pages/activity/import/activity-import-page.tsx)
- [apps/frontend/src/pages/activity/import/components/import-columns.tsx](apps/frontend/src/pages/activity/import/components/import-columns.tsx)
- [apps/frontend/src/pages/activity/import/components/import-review-grid.tsx](apps/frontend/src/pages/activity/import/components/import-review-grid.tsx)
- [apps/frontend/src/pages/activity/import/components/mapping-table-cells.tsx](apps/frontend/src/pages/activity/import/components/mapping-table-cells.tsx)
- [apps/frontend/src/pages/activity/import/components/mapping-table.tsx](apps/frontend/src/pages/activity/import/components/mapping-table.tsx)
- [apps/frontend/src/pages/activity/import/context/import-actions.ts](apps/frontend/src/pages/activity/import/context/import-actions.ts)
- [apps/frontend/src/pages/activity/import/context/import-context.tsx](apps/frontend/src/pages/activity/import/context/import-context.tsx)
- [apps/frontend/src/pages/activity/import/hooks/use-import-mapping.ts](apps/frontend/src/pages/activity/import/hooks/use-import-mapping.ts)
- [apps/frontend/src/pages/activity/import/steps/confirm-step.tsx](apps/frontend/src/pages/activity/import/steps/confirm-step.tsx)
- [apps/frontend/src/pages/activity/import/steps/mapping-step-unified.tsx](apps/frontend/src/pages/activity/import/steps/mapping-step-unified.tsx)
- [apps/frontend/src/pages/activity/import/steps/review-step.tsx](apps/frontend/src/pages/activity/import/steps/review-step.tsx)
- [apps/frontend/src/pages/activity/import/steps/upload-step.tsx](apps/frontend/src/pages/activity/import/steps/upload-step.tsx)
- [apps/frontend/src/pages/activity/import/utils/default-activity-template.ts](apps/frontend/src/pages/activity/import/utils/default-activity-template.ts)
- [apps/frontend/src/pages/activity/import/utils/draft-utils.test.ts](apps/frontend/src/pages/activity/import/utils/draft-utils.test.ts)
- [apps/frontend/src/pages/activity/import/utils/draft-utils.ts](apps/frontend/src/pages/activity/import/utils/draft-utils.ts)
- [apps/frontend/src/pages/activity/import/utils/validation-utils.ts](apps/frontend/src/pages/activity/import/utils/validation-utils.ts)

</details>



The Activity Import and CSV Pipeline is a multi-stage system designed to ingest financial data from external sources—primarily CSV files and cloud broker connections—into the Wealthfolio portfolio engine. It focuses on normalization, asset resolution, and deduplication to ensure data integrity before persistence.

## System Overview

The pipeline supports two primary ingestion paths:
1.  **CSV Import Wizard**: A reactive, step-based UI for manual file uploads, column mapping, and data review.
2.  **Wealthfolio Connect (Broker Sync)**: An automated path for syncing activities and holdings directly from financial institutions via a cloud API.

### High-Level Data Flow

```mermaid
graph TD
    subgraph "Ingestion Sources"
        CSV["CSV File"]
        Connect["Wealthfolio Connect (Broker API)"]
    end

    subgraph "Frontend Pipeline (ImportContext)"
        Parser["CSV Parser (PapaParse)"]
        Mapper["Field/Activity Mapping"]
        AssetRes["Asset Identity Resolution"]
        Validator["Draft Validator"]
    end

    subgraph "Backend Processing"
        API["ActivityService / BrokerSyncService"]
        Idem["Idempotency / Duplicate Check"]
        Engine["Portfolio Engine (Snapshots)"]
    end

    CSV --> Parser
    Parser --> Mapper
    Mapper --> AssetRes
    AssetRes --> Validator
    Connect --> API
    Validator -- "bulkCreateActivities" --> API
    API --> Idem
    Idem --> Engine
```

**Sources:** [apps/frontend/src/pages/activity/import/activity-import-page.tsx:71-111](), [apps/frontend/src/pages/activity/import/context/import-context.tsx:27-40]()

---

## CSV Import Wizard

The CSV Import Wizard is a stateful multi-step flow managed by the `ImportContext`. It allows users to transform arbitrary CSV structures into valid Wealthfolio `Activity` entities.

### Key Components

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `ImportProvider` | Manages the `ImportState` machine and transitions. | [import-context.tsx:229-250]() |
| `UploadStep` | Handles file selection, encoding, and initial parsing. | [upload-step.tsx:68-137]() |
| `MappingStepUnified` | Associates CSV headers with domain fields (Date, Amount, etc.). | [mapping-step-unified.tsx:53-140]() |
| `AssetReviewStep` | Resolves tickers/ISINs to canonical `Asset` identities. | [asset-review-step.tsx:1-50]() |
| `ReviewStep` | Final data grid for editing and resolving validation errors. | [review-step.tsx:91-163]() |

### Import State Machine
The wizard follows a strict sequence of steps, transitioning through different views while maintaining a list of `DraftActivity` objects.

```mermaid
stateDiagram-v2
    [*] --> upload: File Selected
    upload --> mapping: Parse Config Set
    mapping --> assets: Headers Mapped
    assets --> review: Assets Resolved
    review --> confirm: Validation Passed
    confirm --> result: API Response
    result --> [*]
```

For detailed technical implementation of the wizard, including `draft-utils` and the `ImportReviewGrid`, see **[CSV Import Wizard](#6.1)**.

**Sources:** [apps/frontend/src/pages/activity/import/context/import-context.tsx:113-137](), [apps/frontend/src/pages/activity/import/activity-import-page.tsx:86-111]()

---

## Wealthfolio Connect & Broker Sync

Wealthfolio Connect provides an automated alternative to CSV imports by fetching data directly from financial institutions. This path uses a specialized pipeline that handles incremental updates and account linking.

### Pipeline Features
*   **SyncOrchestrator**: Manages the lifecycle of a connection sync, from authentication to data ingestion.
*   **Tracking Modes**: Supports both `TRANSACTIONS` (activity-based) and `HOLDINGS` (snapshot-based) tracking.
*   **Waterline Strategy**: Uses cursors/dates to perform incremental fetches, avoiding duplicate processing of old data.
*   **Confidence Scoring**: Assigns scores to asset resolutions to determine if manual user intervention is required.

For details on the cloud API client and the `SyncOrchestrator` pipeline, see **[Wealthfolio Connect & Broker Sync](#6.2)**.

**Sources:** [apps/frontend/src/lib/schemas.ts:84-112](), [apps/frontend/src/pages/activity/import/utils/activity-import-profile.ts:16-33]()

---

## Data Normalization & Validation

Before activities are committed to the database, they undergo rigorous normalization. This ensures that variations in CSV formatting (e.g., date formats, currency symbols, or negative numbers for withdrawals) are unified.

### Code Entity Association

```mermaid
classDiagram
    class DraftActivity {
        +rowIndex: number
        +status: DraftActivityStatus
        +errors: Record
        +isEdited: boolean
    }
    class DraftUtils {
        +validateDraft(draft)
        +parseDateValue(value, format)
        +mapActivityType(csvValue, mappings)
    }
    class ValidationUtils {
        +validateTickerSymbol(symbol)
        +normalizeNumericValue(value)
        +calculateCashActivityAmount(qty, price)
    }
    class ImportMappingData {
        +fieldMappings: Record
        +activityMappings: Record
        +symbolMappings: Record
    }

    DraftActivity ..> DraftUtils : validated by
    DraftUtils ..> ValidationUtils : uses for parsing
    DraftUtils ..> ImportMappingData : applies
```

### Core Utilities
*   **`validateDraft`**: Checks for required fields, valid dates, and account compatibility. [apps/frontend/src/pages/activity/import/utils/draft-utils.ts:172-210]()
*   **`normalizeNumericValue`**: Strips currency symbols, commas, and handles parentheses for negative values. [apps/frontend/src/pages/activity/import/utils/validation-utils.ts:108-138]()
*   **`mapActivityType`**: Uses `activityMappings` to translate broker-specific strings (e.g., "Buy Order") to internal `ActivityType.BUY`. [apps/frontend/src/pages/activity/import/utils/draft-utils.ts:116-122]()

**Sources:** [apps/frontend/src/pages/activity/import/utils/draft-utils.ts:15-90](), [apps/frontend/src/pages/activity/import/utils/validation-utils.ts:1-37]()

---

## Sub-Pages
*   **[CSV Import Wizard](#6.1)**: Deep dive into the state machine, mapping logic, and the `ImportReviewGrid`.
*   **[Wealthfolio Connect & Broker Sync](#6.2)**: Technical details of the cloud sync orchestrator and automated ingestion.

---

# Page: CSV Import Wizard

# CSV Import Wizard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/public/sample-import.csv](apps/frontend/public/sample-import.csv)
- [apps/frontend/src/lib/schemas.ts](apps/frontend/src/lib/schemas.ts)
- [apps/frontend/src/pages/activity/import/activity-import-page.tsx](apps/frontend/src/pages/activity/import/activity-import-page.tsx)
- [apps/frontend/src/pages/activity/import/components/holdings-data-grid.tsx](apps/frontend/src/pages/activity/import/components/holdings-data-grid.tsx)
- [apps/frontend/src/pages/activity/import/components/import-columns.tsx](apps/frontend/src/pages/activity/import/components/import-columns.tsx)
- [apps/frontend/src/pages/activity/import/components/import-review-grid.tsx](apps/frontend/src/pages/activity/import/components/import-review-grid.tsx)
- [apps/frontend/src/pages/activity/import/components/mapping-table-cells.tsx](apps/frontend/src/pages/activity/import/components/mapping-table-cells.tsx)
- [apps/frontend/src/pages/activity/import/components/mapping-table.tsx](apps/frontend/src/pages/activity/import/components/mapping-table.tsx)
- [apps/frontend/src/pages/activity/import/components/template-picker.tsx](apps/frontend/src/pages/activity/import/components/template-picker.tsx)
- [apps/frontend/src/pages/activity/import/context/import-actions.ts](apps/frontend/src/pages/activity/import/context/import-actions.ts)
- [apps/frontend/src/pages/activity/import/context/import-context.tsx](apps/frontend/src/pages/activity/import/context/import-context.tsx)
- [apps/frontend/src/pages/activity/import/hooks/use-import-mapping.ts](apps/frontend/src/pages/activity/import/hooks/use-import-mapping.ts)
- [apps/frontend/src/pages/activity/import/import-help.tsx](apps/frontend/src/pages/activity/import/import-help.tsx)
- [apps/frontend/src/pages/activity/import/steps/confirm-step.tsx](apps/frontend/src/pages/activity/import/steps/confirm-step.tsx)
- [apps/frontend/src/pages/activity/import/steps/holdings-confirm-step.tsx](apps/frontend/src/pages/activity/import/steps/holdings-confirm-step.tsx)
- [apps/frontend/src/pages/activity/import/steps/holdings-mapping-step.tsx](apps/frontend/src/pages/activity/import/steps/holdings-mapping-step.tsx)
- [apps/frontend/src/pages/activity/import/steps/holdings-review-step.test.ts](apps/frontend/src/pages/activity/import/steps/holdings-review-step.test.ts)
- [apps/frontend/src/pages/activity/import/steps/holdings-review-step.tsx](apps/frontend/src/pages/activity/import/steps/holdings-review-step.tsx)
- [apps/frontend/src/pages/activity/import/steps/mapping-step-unified.tsx](apps/frontend/src/pages/activity/import/steps/mapping-step-unified.tsx)
- [apps/frontend/src/pages/activity/import/steps/review-step.tsx](apps/frontend/src/pages/activity/import/steps/review-step.tsx)
- [apps/frontend/src/pages/activity/import/steps/upload-step.tsx](apps/frontend/src/pages/activity/import/steps/upload-step.tsx)
- [apps/frontend/src/pages/activity/import/utils/default-activity-template.ts](apps/frontend/src/pages/activity/import/utils/default-activity-template.ts)
- [apps/frontend/src/pages/activity/import/utils/draft-utils.test.ts](apps/frontend/src/pages/activity/import/utils/draft-utils.test.ts)
- [apps/frontend/src/pages/activity/import/utils/draft-utils.ts](apps/frontend/src/pages/activity/import/utils/draft-utils.ts)
- [apps/frontend/src/pages/activity/import/utils/holdings-import-utils.ts](apps/frontend/src/pages/activity/import/utils/holdings-import-utils.ts)
- [apps/frontend/src/pages/activity/import/utils/sample-csv.ts](apps/frontend/src/pages/activity/import/utils/sample-csv.ts)
- [apps/frontend/src/pages/activity/import/utils/validation-utils.ts](apps/frontend/src/pages/activity/import/utils/validation-utils.ts)

</details>



The CSV Import Wizard is a multi-step workflow designed to ingest historical financial data from arbitrary CSV files into Wealthfolio. It handles parsing, field mapping, asset identity resolution, and duplicate detection through a state-machine-driven UI.

## Overview and Data Flow

The wizard operates as a linear progression of steps, managed by the `ImportProvider` and a central `useReducer` state machine. The flow adapts based on whether the target account uses `TRANSACTIONS` or `HOLDINGS` tracking mode.

### Import Lifecycle
1.  **Upload**: User selects a file and configures basic CSV parsing (delimiters, date formats) [apps/frontend/src/pages/activity/import/steps/upload-step.tsx:42-51]().
2.  **Mapping**: User maps CSV headers to Wealthfolio internal fields (`Date`, `Symbol`, `Quantity`, etc.) and reconciles activity types (e.g., "Buy Order" → `BUY`) [apps/frontend/src/pages/activity/import/steps/mapping-step-unified.tsx:53-104]().
3.  **Asset Review**: Resolves ambiguous ticker symbols from the CSV to canonical assets in the database or market data providers [apps/frontend/src/pages/activity/import/steps/asset-review-step.tsx:37-42]().
4.  **Review**: A high-density grid where users can edit parsed data, fix validation errors, and manage duplicates [apps/frontend/src/pages/activity/import/steps/review-step.tsx:91-115]().
5.  **Confirm**: Final summary of the import batch before committing to the database [apps/frontend/src/pages/activity/import/steps/confirm-step.tsx:154-159]().

### Wizard State Machine
The `ImportContext` maintains the `ImportState`, which includes the raw `parsedRows`, the active `mapping` configuration, and the `draftActivities` (normalized objects used for validation and editing).

Sources: `[apps/frontend/src/pages/activity/import/context/import-context.tsx:113-137]()`, `[apps/frontend/src/pages/activity/import/activity-import-page.tsx:86-111]()`

## Implementation Details

### ImportContext & State Management
The state machine is defined in `import-context.tsx`. It tracks the current step, file metadata, and a "revision" counter to trigger re-validation when drafts are edited.

| State Property | Description |
| :--- | :--- |
| `draftActivities` | Array of `DraftActivity` objects representing the pending import rows. |
| `mapping` | `ImportMappingData` containing field, activity, and symbol maps. |
| `parseConfig` | Settings for the CSV parser (delimiter, quote char, date format). |
| `duplicates` | Map of idempotency keys to existing activity IDs to prevent double-counting. |

Sources: `[apps/frontend/src/pages/activity/import/context/import-context.tsx:44-90]()`, `[apps/frontend/src/pages/activity/import/context/import-context.tsx:156-180]()`

### CSV Parsing and Mapping
The `UploadStep` uses the `parseCsv` adapter to convert raw text into a `string[][]` [apps/frontend/src/pages/activity/import/steps/upload-step.tsx:1-6]().
Auto-mapping is performed by `use-import-mapping.ts`, which uses a dictionary of `COLUMN_ALIASES` to guess field associations based on header names (e.g., "qty", "shares", and "volume" all map to `QUANTITY`) [apps/frontend/src/pages/activity/import/hooks/use-import-mapping.ts:22-106]().

### Validation Logic
Validation occurs on the frontend using `validateDraft`. It checks for:
- **Required Fields**: Date, Activity Type, Currency, and Account [apps/frontend/src/pages/activity/import/utils/draft-utils.ts:186-205]().
- **Format Errors**: Invalid dates or non-numeric values in quantity/price fields.
- **Logic Warnings**: Negative quantities for `BUY` activities or missing symbols for trade types [apps/frontend/src/pages/activity/import/utils/draft-utils.ts:207-240]().

Sources: `[apps/frontend/src/pages/activity/import/utils/draft-utils.ts:172-240]()`, `[apps/frontend/src/pages/activity/import/utils/validation-utils.ts:25-37]()`

## Code-to-Entity Mapping

### Wizard Navigation Logic
This diagram bridges the UI step names to the internal React components and state transitions.

```mermaid
graph TD
    subgraph "UI Space (Steps)"
        U["Upload Step"]
        M["Mapping Step"]
        A["Asset Review"]
        R["Review Grid"]
        C["Confirm"]
    end

    subgraph "Code Entity Space (Components & Actions)"
        direction LR
        UploadStep["upload-step.tsx"]
        MappingStep["mapping-step-unified.tsx"]
        AssetStep["asset-review-step.tsx"]
        ReviewStep["review-step.tsx"]
        ConfirmStep["confirm-step.tsx"]
        
        NEXT_STEP["dispatch({ type: 'NEXT_STEP' })"]
        SET_STEP["dispatch({ type: 'SET_STEP' })"]
    end

    U --- UploadStep
    M --- MappingStep
    A --- AssetStep
    R --- ReviewStep
    C --- ConfirmStep

    UploadStep --> NEXT_STEP
    MappingStep --> NEXT_STEP
    AssetStep --> NEXT_STEP
    ReviewStep --> NEXT_STEP
    ConfirmStep --> SET_STEP
```
Sources: `[apps/frontend/src/pages/activity/import/activity-import-page.tsx:86-111]()`, `[apps/frontend/src/pages/activity/import/context/import-context.tsx:215-218]()`

### Data Transformation Pipeline
This diagram illustrates how raw CSV data becomes a validated `DraftActivity`.

```mermaid
graph TD
    CSV["Raw CSV File"] -->|parseCsv| RawRows["string[][] (parsedRows)"]
    RawRows -->|computeFieldMappings| Mapping["ImportMappingData"]
    
    subgraph "Normalization (draft-utils.ts)"
        Mapping -->|createDraftActivities| Drafts["DraftActivity[]"]
        Drafts -->|parseDateValue| ISO["ISO Date Strings"]
        Drafts -->|parseNumericValue| Decimals["Cleaned Numbers"]
        Drafts -->|mapActivityType| WFType["Wealthfolio ActivityType"]
    end
    
    WFType -->|validateDraft| Status["Status: valid | error | duplicate"]
    Status -->|ReviewStep| UI["ImportReviewGrid (Editable)"]
```
Sources: `[apps/frontend/src/pages/activity/import/utils/draft-utils.ts:78-122]()`, `[apps/frontend/src/pages/activity/import/hooks/use-import-mapping.ts:282-300]()`, `[apps/frontend/src/pages/activity/import/components/import-review-grid.tsx:188-210]()`

## Key Components

### ImportReviewGrid
A high-performance grid built on `DataGrid` (TanStack Table) that allows inline editing of draft activities. It supports:
- **Faceted Filtering**: Filter by status (Error, Warning, Duplicate), account, or symbol [apps/frontend/src/pages/activity/import/steps/review-step.tsx:132-163]().
- **Bulk Actions**: Force-importing duplicates, skipping rows, or changing accounts for multiple selections [apps/frontend/src/pages/activity/import/components/import-review-grid.tsx:42-57]().
- **Validation Feedback**: Status dots and tooltips showing specific field errors [apps/frontend/src/pages/activity/import/components/import-review-grid.tsx:95-128]().

### Template Picker
The `TemplatePicker` allows users to save and reuse mapping configurations. Wealthfolio provides built-in templates for common brokers and a "Default" template that uses the `COLUMN_ALIASES` logic.
Sources: `[apps/frontend/src/pages/activity/import/components/template-picker.tsx:1-20]()`, `[apps/frontend/src/pages/activity/import/utils/default-activity-template.ts:53-58]()`

### Holdings Import
When an account is in `HOLDINGS` mode, the wizard switches to a specialized flow (`HoldingsMappingStep`, `HoldingsReviewStep`). Instead of individual transactions, it imports point-in-time snapshots of total quantity held.
Sources: `[apps/frontend/src/pages/activity/import/activity-import-page.tsx:96-111]()`, `[apps/frontend/src/pages/activity/import/utils/holdings-import-utils.ts:1-10]()`

## Utility Modules

| Module | Purpose |
| :--- | :--- |
| `draft-utils.ts` | Functions for creating drafts from CSV rows and parsing field values. [apps/frontend/src/pages/activity/import/utils/draft-utils.ts:1-20]() |
| `validation-utils.ts` | Regex-based validation for ticker symbols, ISINs, and CUSIPs. [apps/frontend/src/pages/activity/import/utils/validation-utils.ts:18-37]() |
| `asset-review-utils.ts` | Logic for grouping draft rows by symbol to facilitate batch asset resolution. [apps/frontend/src/pages/activity/import/utils/asset-review-utils.ts:18-21]() |
| `activity-import-profile.ts` | Determines which columns and activity types are relevant based on the account type (e.g., Banking vs. Brokerage). [apps/frontend/src/pages/activity/import/utils/activity-import-profile.ts:52-64]() |

Sources: `[apps/frontend/src/pages/activity/import/utils/draft-utils.ts:1-20]()`, `[apps/frontend/src/pages/activity/import/utils/validation-utils.ts:1-17]()`, `[apps/frontend/src/pages/activity/import/utils/activity-import-profile.ts:1-20]()`

---

# Page: Wealthfolio Connect & Broker Sync

# Wealthfolio Connect & Broker Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/App.tsx](apps/frontend/src/App.tsx)
- [apps/frontend/src/adapters/shared/connect.ts](apps/frontend/src/adapters/shared/connect.ts)
- [apps/frontend/src/features/spending/components/event-dialog-provider.tsx](apps/frontend/src/features/spending/components/event-dialog-provider.tsx)
- [apps/frontend/src/features/spending/components/event-type-form-dialog.tsx](apps/frontend/src/features/spending/components/event-type-form-dialog.tsx)
- [apps/frontend/src/features/wealthfolio-connect/components/broker-account-card.tsx](apps/frontend/src/features/wealthfolio-connect/components/broker-account-card.tsx)
- [apps/frontend/src/features/wealthfolio-connect/components/connected-view.tsx](apps/frontend/src/features/wealthfolio-connect/components/connected-view.tsx)
- [apps/frontend/src/features/wealthfolio-connect/lib/import-run-review.test.ts](apps/frontend/src/features/wealthfolio-connect/lib/import-run-review.test.ts)
- [apps/frontend/src/features/wealthfolio-connect/lib/import-run-review.ts](apps/frontend/src/features/wealthfolio-connect/lib/import-run-review.ts)
- [apps/frontend/src/features/wealthfolio-connect/pages/connect-page.tsx](apps/frontend/src/features/wealthfolio-connect/pages/connect-page.tsx)
- [apps/frontend/src/features/wealthfolio-connect/providers/wealthfolio-connect-provider.tsx](apps/frontend/src/features/wealthfolio-connect/providers/wealthfolio-connect-provider.tsx)
- [apps/frontend/src/features/wealthfolio-connect/services/auth-service.ts](apps/frontend/src/features/wealthfolio-connect/services/auth-service.ts)
- [apps/frontend/src/hooks/use-health.ts](apps/frontend/src/hooks/use-health.ts)
- [apps/frontend/src/pages/dashboard/dashboard-actions.tsx](apps/frontend/src/pages/dashboard/dashboard-actions.tsx)
- [apps/tauri/src/commands/brokers_sync.rs](apps/tauri/src/commands/brokers_sync.rs)
- [apps/tauri/src/commands/device_enroll_service.rs](apps/tauri/src/commands/device_enroll_service.rs)
- [apps/tauri/src/commands/wealthfolio_connect.rs](apps/tauri/src/commands/wealthfolio_connect.rs)
- [apps/tauri/src/services/connect_service.rs](apps/tauri/src/services/connect_service.rs)
- [crates/connect/Cargo.toml](crates/connect/Cargo.toml)
- [crates/connect/src/broker/mod.rs](crates/connect/src/broker/mod.rs)
- [crates/connect/src/broker/models.rs](crates/connect/src/broker/models.rs)
- [crates/connect/src/broker/orchestrator.rs](crates/connect/src/broker/orchestrator.rs)
- [crates/connect/src/broker/orchestrator/activity_pagination.rs](crates/connect/src/broker/orchestrator/activity_pagination.rs)
- [crates/connect/src/broker/orchestrator/activity_phase.rs](crates/connect/src/broker/orchestrator/activity_phase.rs)
- [crates/connect/src/broker/service.rs](crates/connect/src/broker/service.rs)
- [crates/connect/src/broker/sync_readiness.rs](crates/connect/src/broker/sync_readiness.rs)
- [crates/connect/src/broker/traits.rs](crates/connect/src/broker/traits.rs)
- [crates/connect/src/broker_ingest/models.rs](crates/connect/src/broker_ingest/models.rs)
- [crates/connect/src/client.rs](crates/connect/src/client.rs)
- [crates/connect/src/lib.rs](crates/connect/src/lib.rs)
- [crates/connect/src/token_lifecycle.rs](crates/connect/src/token_lifecycle.rs)
- [crates/core/src/health/checks/quote_sync.rs](crates/core/src/health/checks/quote_sync.rs)
- [crates/device-sync/src/client.rs](crates/device-sync/src/client.rs)
- [crates/storage-sqlite/src/sync/state/repository.rs](crates/storage-sqlite/src/sync/state/repository.rs)

</details>



Wealthfolio Connect is the cloud-based bridge that enables automated data synchronization between external financial institutions and the local Wealthfolio database. It facilitates secure authentication, brokerage connection management, and a robust ingestion pipeline for activities and holdings.

## System Overview

The synchronization system is split between a cloud-hosted API (Wealthfolio Connect) and a local orchestrator that manages the data lifecycle. The local system ensures that even though data is fetched from the cloud, it is stored and processed locally, maintaining the "local-first" philosophy.

### Architecture Diagram: Broker Sync Pipeline

This diagram illustrates the flow from the cloud API through the `SyncOrchestrator` into the local domain services.

```mermaid
graph TD
    subgraph "Cloud Space (Wealthfolio Connect)"
        API["Connect API (api.wealthfolio.app)"]
        Auth["Auth Service (auth.wealthfolio.app)"]
    end

    subgraph "Code Entity Space (Local App)"
        Client["ConnectApiClient [crates/connect/src/client.rs]"]
        Orch["SyncOrchestrator [crates/connect/src/broker/orchestrator.rs]"]
        Service["BrokerSyncService [crates/connect/src/broker/service.rs]"]
        
        subgraph "Domain Services [crates/core/src]"
            AccSvc["AccountService"]
            ActSvc["ActivityService"]
            SnapSvc["SnapshotService"]
        end
    end

    Auth -- "JWT Tokens" --> Client
    API -- "JSON Data" --> Client
    Client -- "Trait: BrokerApiClient" --> Orch
    Orch -- "Trait: BrokerSyncServiceTrait" --> Service
    Service --> AccSvc
    Service --> ActSvc
    Service --> SnapSvc
```

**Sources:** [crates/connect/src/client.rs:141-145](), [crates/connect/src/broker/orchestrator.rs:121-125](), [crates/connect/src/broker/service.rs:69-81]().

---

## Authentication & Token Lifecycle

Wealthfolio Connect uses **Supabase Auth** with a PKCE flow for secure authentication. On desktop (Tauri), refresh tokens are stored in the system keyring via the `SecretStore`.

### Token Management
The `TokenLifecycleState` manages the rotation and caching of JWT access tokens. It includes a wall-clock expiry check to handle device sleep/wake cycles where monotonic timers might fail.

*   **Keyring Keys:** `sync_refresh_token` and `sync_access_token` [crates/connect/src/token_lifecycle.rs:13-14]().
*   **Buffer:** A 60-second expiry buffer is used to prevent request failure during token transition [crates/connect/src/token_lifecycle.rs:16]().
*   **Verification:** `is_access_token_fresh` parses the JWT `exp` claim to validate the token against `SystemTime::now()` [crates/connect/src/token_lifecycle.rs:181-191]().

**Sources:** [crates/connect/src/token_lifecycle.rs:105-179](), [apps/frontend/src/features/wealthfolio-connect/providers/wealthfolio-connect-provider.tsx:30-40]().

---

## The Sync Pipeline

The `SyncOrchestrator` implements a three-stage pipeline to ensure data consistency across connections, accounts, and transactions.

### 1. Connection Sync
Fetches all brokerage authorizations from the cloud and upserts them as `Platform` entities in the local database.
*   **Function:** `sync_connections` [crates/connect/src/broker/service.rs:135-189]().
*   **Mapping:** Brokerage slugs (e.g., `QUESTRADE`) are used as primary identifiers for platforms [crates/connect/src/broker/service.rs:145-148]().

### 2. Account Sync
Maps cloud-provided accounts to local `Account` entities.
*   **TrackingMode:** Users can configure accounts as `TRANSACTIONS` (full history) or `HOLDINGS` (current balance only) [crates/connect/src/broker/orchestrator.rs:59-62]().
*   **Currency Registration:** New accounts trigger automatic FX rate registration in the `AccountService` [crates/connect/src/broker/models.rs:198-201]().

### 3. Data Ingestion (Activity & Holdings)
The orchestrator manages a cursor-based "waterline" strategy to avoid duplicate data.

| Phase | Strategy | Code Reference |
| :--- | :--- | :--- |
| **Activity Phase** | Cursor-based (Incremental) | `sync_activity_phase` [crates/connect/src/broker/orchestrator/activity_phase.rs:15-20]() |
| **Holdings Phase** | Snapshot-based (Full) | `sync_holdings_phase` [crates/connect/src/broker/orchestrator/holdings_phase.rs]() |

**Sources:** [crates/connect/src/broker/orchestrator.rs:175-230](), [crates/connect/src/broker/service.rs:24-25]().

---

## Tracking Modes & Waterlines

Wealthfolio uses a `waterline` (or cursor) strategy to determine what data needs to be fetched.

### Waterline Logic
The system compares the `provider_activity_status` (from the cloud) with the `local_activity_state` (stored in the local SQLite DB).
*   **Provider Readiness:** Sync is deferred if the provider reports that data is still being processed (`NotReady`) [crates/connect/src/broker/orchestrator/activity_phase.rs:163-165]().
*   **Cursor Update:** Upon successful ingestion, the `last_successful_at` cursor is advanced to the date provided by the broker [crates/connect/src/broker/orchestrator/activity_phase.rs:129-134]().

### Implementation Diagram: Sync Readiness

```mermaid
sequenceDiagram
    participant O as SyncOrchestrator
    participant S as BrokerSyncService
    participant C as ConnectApiClient

    O->>S: get_activity_sync_state(account_id)
    S-->>O: Local Cursor (Date)
    O->>C: list_accounts()
    C-->>O: Provider Waterline (Date)
    
    alt Provider Waterline > Local Cursor
        O->>O: Proceed with Pagination
    else Provider Waterline <= Local Cursor
        O->>O: Skip (Up to date)
    end
```

**Sources:** [crates/connect/src/broker/orchestrator/activity_phase.rs:115-162](), [crates/connect/src/broker/sync_readiness.rs]().

---

## ImportRun Lifecycle & Confidence

Every broker sync session is tracked via an `ImportRun`. This entity provides auditability and allows users to review data before it impacts portfolio calculations.

### ImportRun States
*   **`STARTED`**: The sync is currently active.
*   **`NEEDS_REVIEW`**: Data was imported, but high-impact warnings (e.g., unknown assets) were detected [crates/connect/src/broker/traits.rs:125-130]().
*   **`COMPLETED`**: Sync finished successfully.
*   **`FAILED`**: An error occurred during the pipeline.

### Confidence Scoring
During activity ingestion, the `BrokerSyncService` calculates a "needs review" count based on asset resolution confidence. If the `AssetService` cannot find a definitive match for a ticker symbol, the activity is flagged [crates/connect/src/broker/service.rs:100-106]().

**Sources:** [crates/connect/src/broker_ingest/models.rs](), [crates/connect/src/broker/traits.rs:143-154]().

---

## ConnectPage UI

The `ConnectPage` is the central hub for managing cloud features. It integrates `useWealthfolioConnect` (for auth state) and `useSyncBrokerData` (for triggering orchestrator runs).

### Key Components
*   **`BrokerAccountCard`**: Displays the link status, institution logo, and last sync date for individual accounts [apps/frontend/src/features/wealthfolio-connect/components/broker-account-card.tsx]().
*   **`NewAccountsFoundModal`**: Triggered via a custom event when the orchestrator detects accounts in the cloud that are not yet mapped locally [apps/frontend/src/features/wealthfolio-connect/pages/connect-page.tsx:79-93]().
*   **`ImportRun` History**: A paginated list of recent sync attempts with status indicators [apps/frontend/src/features/wealthfolio-connect/pages/connect-page.tsx:104-120]().

**Sources:** [apps/frontend/src/features/wealthfolio-connect/pages/connect-page.tsx:42-70](), [apps/frontend/src/features/wealthfolio-connect/components/connected-view.tsx:137-160]().

---

# Page: Spending Module

# Spending Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/features/spending/components/budget-editor.tsx](apps/frontend/src/features/spending/components/budget-editor.tsx)
- [apps/frontend/src/features/spending/components/budget-line-chart-card.tsx](apps/frontend/src/features/spending/components/budget-line-chart-card.tsx)
- [apps/frontend/src/features/spending/components/event-form-dialog.tsx](apps/frontend/src/features/spending/components/event-form-dialog.tsx)
- [apps/frontend/src/features/spending/components/events-card.tsx](apps/frontend/src/features/spending/components/events-card.tsx)
- [apps/frontend/src/features/spending/components/reports/category-hierarchy-table.tsx](apps/frontend/src/features/spending/components/reports/category-hierarchy-table.tsx)
- [apps/frontend/src/features/spending/components/reports/category-transactions-sheet.tsx](apps/frontend/src/features/spending/components/reports/category-transactions-sheet.tsx)
- [apps/frontend/src/features/spending/components/reports/heatmap-cell-sheet.tsx](apps/frontend/src/features/spending/components/reports/heatmap-cell-sheet.tsx)
- [apps/frontend/src/features/spending/components/reports/insights/what-changed-stage.tsx](apps/frontend/src/features/spending/components/reports/insights/what-changed-stage.tsx)
- [apps/frontend/src/features/spending/components/reports/insights/when-where-stage.tsx](apps/frontend/src/features/spending/components/reports/insights/when-where-stage.tsx)
- [apps/frontend/src/features/spending/components/reports/insights/when-you-spend-card.tsx](apps/frontend/src/features/spending/components/reports/insights/when-you-spend-card.tsx)
- [apps/frontend/src/features/spending/components/reports/insights/where-i-am-stage.tsx](apps/frontend/src/features/spending/components/reports/insights/where-i-am-stage.tsx)
- [apps/frontend/src/features/spending/components/spending-period-toggle.tsx](apps/frontend/src/features/spending/components/spending-period-toggle.tsx)
- [apps/frontend/src/features/spending/components/spending-tab-content.tsx](apps/frontend/src/features/spending/components/spending-tab-content.tsx)
- [apps/frontend/src/features/spending/pages/spending-insights-page.tsx](apps/frontend/src/features/spending/pages/spending-insights-page.tsx)
- [apps/frontend/src/pages/allocation-targets/hooks/use-allocation-targets.test.tsx](apps/frontend/src/pages/allocation-targets/hooks/use-allocation-targets.test.tsx)
- [crates/ai/src/tools/propose_categories.rs](crates/ai/src/tools/propose_categories.rs)
- [crates/spending/src/activity_classification.rs](crates/spending/src/activity_classification.rs)
- [crates/spending/src/analytics/mod.rs](crates/spending/src/analytics/mod.rs)
- [crates/spending/src/analytics/model.rs](crates/spending/src/analytics/model.rs)
- [crates/spending/src/analytics/service.rs](crates/spending/src/analytics/service.rs)
- [crates/spending/src/budget/service.rs](crates/spending/src/budget/service.rs)
- [crates/spending/src/cash_activities/model.rs](crates/spending/src/cash_activities/model.rs)
- [crates/spending/src/cash_activities/service.rs](crates/spending/src/cash_activities/service.rs)
- [crates/spending/src/events/service.rs](crates/spending/src/events/service.rs)
- [crates/spending/src/insight/model.rs](crates/spending/src/insight/model.rs)
- [crates/spending/src/insight/service.rs](crates/spending/src/insight/service.rs)
- [crates/storage-sqlite/migrations/2026-05-25-000001_spending_module/down.sql](crates/storage-sqlite/migrations/2026-05-25-000001_spending_module/down.sql)
- [crates/storage-sqlite/migrations/2026-05-25-000001_spending_module/up.sql](crates/storage-sqlite/migrations/2026-05-25-000001_spending_module/up.sql)
- [crates/storage-sqlite/src/taxonomies/sync.rs](crates/storage-sqlite/src/taxonomies/sync.rs)

</details>



The **Spending Module** provides a comprehensive personal finance tracking suite within Wealthfolio. It extends the core portfolio engine by focusing on cash-flow management, budgeting, and behavioral spending analysis. The module is designed to help users understand not just what they own, but how they spend across their various accounts.

### System Overview

The module operates as a layer on top of `wealthfolio-core`, specifically utilizing the `ActivityService` and `TaxonomyService` to classify cash movements. It introduces a specialized classification engine that distinguishes between consumption (spending), income, savings, and neutral transfers.

```mermaid
graph TD
    subgraph "Backend (Rust)"
        CA["CashActivity / Activity"]
        CRS["CategorizationRulesService"]
        BS["BudgetService"]
        AS["AnalyticsService"]
        IS["InsightService"]
    end

    subgraph "Frontend (React)"
        STC["SpendingTabContent"]
        IP["SpendingInsightsPage"]
        BC["BudgetLineChartCard"]
    end

    CA --> CRS
    CRS --> AS
    AS --> IS
    IS --> STC
    BS --> BC
    BC --> IP
```
**Sources:** [crates/spending/src/insight/service.rs:47-76](), [apps/frontend/src/features/spending/pages/spending-insights-page.tsx:108-117]()

---

### Cash Activities & Categorization

At the foundation of the module is the **Cash Activity** pipeline. Unlike investment activities (Buy/Sell), cash activities focus on the flow of money into and out of the "Spending" ecosystem. 

*   **Bucketing:** Activities are classified into `Spending`, `Income`, `Saving`, or `Neutral` buckets based on the account type and transaction nature [crates/spending/src/analytics/service.rs:19-24]().
*   **Categorization Rules:** The `CategorizationRulesService` manages a user-defined rule engine that automatically assigns categories to transactions based on merchant names or descriptions.
*   **Taxonomy Integration:** The module uses dedicated taxonomies: `spending_categories`, `income_sources`, and `savings_categories` [crates/spending/src/budget/service.rs:27-29]().

For details, see **[Cash Activities & Categorization](#7.1)**.

**Sources:** [crates/spending/src/analytics/service.rs:26-33](), [crates/spending/src/insight/service.rs:33-35]()

---

### Budgets & Spending Insights

The module provides high-level analytical tools to track financial health and progress against goals.

*   **Budgeting:** The `BudgetService` allows users to set targets at the category or group level (e.g., "Needs", "Wants"). It supports rollovers and group-level buffers [crates/spending/src/budget/service.rs:187-216]().
*   **Insight Stages:** The frontend organizes analysis into a three-stage narrative [apps/frontend/src/features/spending/pages/spending-insights-page.tsx:110-114]():
    1.  **Where I Am:** Real-time pacing against budget and current cash flow [apps/frontend/src/features/spending/components/reports/insights/where-i-am-stage.tsx:62-75]().
    2.  **What Changed:** Period-over-period comparisons and "movers" analysis [apps/frontend/src/features/spending/components/reports/insights/what-changed-stage.tsx:55-66]().
    3.  **When & Where:** Behavioral patterns using heatmaps and specific "Spending Events" (like trips or holidays) [apps/frontend/src/features/spending/components/reports/insights/when-where-stage.tsx:22-44]().

For details, see **[Budgets & Spending Insights](#7.2)**.

**Sources:** [apps/frontend/src/features/spending/components/budget-line-chart-card.tsx:58-92](), [crates/spending/src/insight/service.rs:78-83]()

---

### Data Flow: Activity to Insight

This diagram illustrates how raw activity data is transformed into the visual insights seen on the dashboard.

```mermaid
sequenceDiagram
    participant DB as SQLite (storage-sqlite)
    participant AS as AnalyticsService
    participant IS as InsightService
    participant UI as SpendingInsightsPage

    UI->>IS: compute(SpendingInsightRequest)
    IS->>AS: monthly_report(ReportRequest)
    AS->>DB: query activities where account_purpose = Spending
    DB-->>AS: Raw Activity Rows
    AS->>AS: Apply FX Conversion & Categorization
    AS-->>IS: MonthlyReport (Bucketed Data)
    IS->>IS: Calculate Pace & HealthStatus
    IS-->>UI: SpendingInsight (JSON Payload)
    UI->>UI: Render Stages (Where/Changed/When)
```
**Sources:** [crates/spending/src/analytics/service.rs:110-115](), [crates/spending/src/insight/service.rs:78-83](), [apps/frontend/src/features/spending/hooks/use-spending-insight.ts]()

### Key Components & Services

| Entity | Location | Role |
| :--- | :--- | :--- |
| `BudgetService` | `crates/spending/src/budget/service.rs` | Manages budget targets, groups, and rollover logic. |
| `AnalyticsService` | `crates/spending/src/analytics/service.rs` | Aggregates raw activities into category and day buckets. |
| `InsightService` | `crates/spending/src/insight/service.rs` | High-level service that reconciles budgets vs. actuals for the UI. |
| `SpendingInsightsPage` | `apps/frontend/.../spending-insights-page.tsx` | Main UI container for the three-stage insights flow. |
| `BudgetLineChartCard` | `apps/frontend/.../budget-line-chart-card.tsx` | Visualizes spending pace against a historical curve. |

**Sources:** [crates/spending/src/budget/service.rs:187-195](), [crates/spending/src/analytics/service.rs:46-55](), [apps/frontend/src/features/spending/pages/spending-insights-page.tsx:127-142]()

---

# Page: Cash Activities & Categorization

# Cash Activities & Categorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/features/ai-assistant/components/tool-uis/create-categorization-rule-tool-ui.tsx](apps/frontend/src/features/ai-assistant/components/tool-uis/create-categorization-rule-tool-ui.tsx)
- [apps/frontend/src/features/spending/adapters/cash-activities.ts](apps/frontend/src/features/spending/adapters/cash-activities.ts)
- [apps/frontend/src/features/spending/adapters/rules.ts](apps/frontend/src/features/spending/adapters/rules.ts)
- [apps/frontend/src/features/spending/components/cash-activity-form.tsx](apps/frontend/src/features/spending/components/cash-activity-form.tsx)
- [apps/frontend/src/features/spending/components/category-item.tsx](apps/frontend/src/features/spending/components/category-item.tsx)
- [apps/frontend/src/features/spending/components/events-card.test.tsx](apps/frontend/src/features/spending/components/events-card.test.tsx)
- [apps/frontend/src/features/spending/components/quick-event-popover.tsx](apps/frontend/src/features/spending/components/quick-event-popover.tsx)
- [apps/frontend/src/features/spending/components/rule-edit-modal.tsx](apps/frontend/src/features/spending/components/rule-edit-modal.tsx)
- [apps/frontend/src/features/spending/components/rule-form.tsx](apps/frontend/src/features/spending/components/rule-form.tsx)
- [apps/frontend/src/features/spending/components/rule-item.tsx](apps/frontend/src/features/spending/components/rule-item.tsx)
- [apps/frontend/src/features/spending/components/rule-preset-constants.ts](apps/frontend/src/features/spending/components/rule-preset-constants.ts)
- [apps/frontend/src/features/spending/components/rule-preset-picker.tsx](apps/frontend/src/features/spending/components/rule-preset-picker.tsx)
- [apps/frontend/src/features/spending/components/spending-transactions-tab.tsx](apps/frontend/src/features/spending/components/spending-transactions-tab.tsx)
- [apps/frontend/src/features/spending/components/transaction-card.tsx](apps/frontend/src/features/spending/components/transaction-card.tsx)
- [apps/frontend/src/features/spending/components/transaction-row.tsx](apps/frontend/src/features/spending/components/transaction-row.tsx)
- [apps/frontend/src/features/spending/hooks/use-cash-activities.ts](apps/frontend/src/features/spending/hooks/use-cash-activities.ts)
- [apps/frontend/src/features/spending/hooks/use-cash-activity-search.ts](apps/frontend/src/features/spending/hooks/use-cash-activity-search.ts)
- [apps/frontend/src/features/spending/hooks/use-categorization-rules.ts](apps/frontend/src/features/spending/hooks/use-categorization-rules.ts)
- [apps/frontend/src/features/spending/hooks/use-spending-settings.ts](apps/frontend/src/features/spending/hooks/use-spending-settings.ts)
- [apps/frontend/src/features/spending/lib/constants.test.ts](apps/frontend/src/features/spending/lib/constants.test.ts)
- [apps/frontend/src/features/spending/lib/constants.ts](apps/frontend/src/features/spending/lib/constants.ts)
- [apps/frontend/src/features/spending/lib/transactions-helpers.ts](apps/frontend/src/features/spending/lib/transactions-helpers.ts)
- [apps/frontend/src/features/spending/types/cash-activity.ts](apps/frontend/src/features/spending/types/cash-activity.ts)
- [apps/frontend/src/features/spending/types/rule.ts](apps/frontend/src/features/spending/types/rule.ts)
- [apps/frontend/src/pages/activity/activity-page.tsx](apps/frontend/src/pages/activity/activity-page.tsx)
- [apps/frontend/src/pages/activity/components/activity-form.tsx](apps/frontend/src/pages/activity/components/activity-form.tsx)
- [apps/frontend/src/pages/activity/components/forms/fields/__tests__/account-select.test.tsx](apps/frontend/src/pages/activity/components/forms/fields/__tests__/account-select.test.tsx)
- [apps/frontend/src/pages/activity/components/forms/fields/account-select.tsx](apps/frontend/src/pages/activity/components/forms/fields/account-select.tsx)
- [apps/frontend/src/pages/activity/utils/url-filters.test.ts](apps/frontend/src/pages/activity/utils/url-filters.test.ts)
- [apps/frontend/src/pages/activity/utils/url-filters.ts](apps/frontend/src/pages/activity/utils/url-filters.ts)
- [apps/frontend/src/pages/settings/spending/categories/spending-categories-page.tsx](apps/frontend/src/pages/settings/spending/categories/spending-categories-page.tsx)
- [apps/frontend/src/pages/settings/spending/events/spending-events-page.tsx](apps/frontend/src/pages/settings/spending/events/spending-events-page.tsx)
- [apps/frontend/src/pages/settings/spending/rules/spending-rules-page.tsx](apps/frontend/src/pages/settings/spending/rules/spending-rules-page.tsx)
- [crates/ai/src/tools/create_categorization_rule.rs](crates/ai/src/tools/create_categorization_rule.rs)
- [crates/core/src/health/checks/transfer_integrity.rs](crates/core/src/health/checks/transfer_integrity.rs)
- [crates/spending/src/cash_activities/mod.rs](crates/spending/src/cash_activities/mod.rs)
- [crates/spending/src/categorization_rules/matcher.rs](crates/spending/src/categorization_rules/matcher.rs)
- [crates/spending/src/categorization_rules/service.rs](crates/spending/src/categorization_rules/service.rs)
- [crates/spending/src/error.rs](crates/spending/src/error.rs)
- [crates/spending/src/lib.rs](crates/spending/src/lib.rs)
- [e2e/02-activities.spec.ts](e2e/02-activities.spec.ts)

</details>



The Spending module in Wealthfolio extends the core portfolio tracking capabilities to support personal finance workflows. This system is built around the `CashActivity` model and an automated categorization engine that maps transactions to specific income, expense, or savings buckets.

## Cash Activity Model & Buckets

Cash activities are specialized `Activity` records associated with accounts designated for spending tracking [apps/frontend/src/features/spending/lib/constants.ts:53-54](). Unlike investment activities (Buy/Sell), cash activities focus on the movement of liquid funds.

### Cash Flow Buckets
Transactions are classified into four primary buckets to drive the spending analytics engine [apps/frontend/src/features/spending/types/cash-activity.ts:56]():

| Bucket | Purpose | Example Activity Types |
| :--- | :--- | :--- |
| **Income** | Inflow of funds from external sources. | `DEPOSIT`, `INTEREST`, `CREDIT` |
| **Spending** | Outflow of funds for consumption. | `WITHDRAWAL`, `FEE`, `TAX` |
| **Saving** | Outflow of funds toward long-term goals/assets. | `TRANSFER_OUT` (to brokerage) |
| **Neutral** | Internal movements that don't change net worth. | `TRANSFER_IN`, `TRANSFER_OUT` (between cash accounts) |

### Activity Lifecycle
The system distinguishes between categorized and uncategorized activities. An activity is considered "categorized" once it has an entry in the `activity_taxonomy_assignments` table, linking it to a specific category in the `spending_categories`, `income_sources`, or `savings_categories` taxonomies [apps/frontend/src/features/spending/components/spending-transactions-tab.tsx:73-75]().

**Sources:**
- [apps/frontend/src/features/spending/lib/constants.ts:40-54]()
- [apps/frontend/src/features/spending/types/cash-activity.ts:56]()
- [apps/frontend/src/features/spending/components/spending-transactions-tab.tsx:73-75]()

## CategorizationRulesService

The `CategorizationRulesService` is the Rust-based engine responsible for managing and executing rules that automatically assign categories to activities based on their metadata [crates/spending/src/categorization_rules/service.rs:19-32]().

### Rule Matching Engine
Rules use a pattern-matching approach against activity notes and types. The `matcher.rs` logic supports:
- **Exact Matches**: Case-insensitive string comparison.
- **Regex Matches**: Regular expression evaluation against activity notes [crates/spending/src/categorization_rules/service.rs:8-11]().
- **Scoped Rules**: Rules can be "Global" or restricted to a specific `account_id` [crates/spending/src/categorization_rules/service.rs:55]().

### Rerun Logic & Concurrency
The `rerun_all` function applies the rule-set to historical data. It employs a `rerun_lock` (a `Mutex<()>`) to prevent race conditions where a background rerun might clobber a manual user assignment [crates/spending/src/categorization_rules/service.rs:23-31]().

**Key Logic in `rerun_all`**:
1. **Fetch Activities**: Retrieves all activities for the target accounts [crates/spending/src/categorization_rules/service.rs:114-117]().
2. **Build Skip-Set**: Identifies activities with `source = "manual"` assignments. These are **never** overwritten by rules [crates/spending/src/categorization_rules/service.rs:101-102]().
3. **Execute Matcher**: Compiles rules and evaluates them against activity notes (converted to uppercase for consistency) [crates/spending/src/categorization_rules/service.rs:145-152]().
4. **Bulk Apply**: Writes new assignments to the database in a batch transaction [crates/spending/src/categorization_rules/service.rs:148]().

### Rule Preset System
Wealthfolio includes a preset system allowing users to import community-curated rule sets (e.g., for specific countries or banks) [crates/spending/src/categorization_rules/service.rs:12](). These presets are managed via `RulePresetSummary` and can be installed or removed without affecting custom user rules [apps/frontend/src/pages/settings/spending/rules/spending-rules-page.tsx:63]().

**Sources:**
- [crates/spending/src/categorization_rules/service.rs:19-113]()
- [crates/spending/src/categorization_rules/matcher.rs:1-10]()
- [apps/frontend/src/pages/settings/spending/rules/spending-rules-page.tsx:123-132]()

## Data Flow: Activity to Category

The following diagram illustrates how a raw transaction flows through the system to become a categorized spending event.

### System Entity Mapping: Transaction Pipeline
Title: Transaction Categorization Data Flow
```mermaid
graph TD
    subgraph "Frontend Space"
        UI["SpendingTransactionsTab"] -- "calls" --> AD["createActivity / updateActivity"]
        FORM["CashActivityForm"] -- "collects" --> UI
    end

    subgraph "Rust Backend Space (Service Layer)"
        AD -- "IPC/REST" --> CS["ActivityService"]
        CS -- "triggers" --> CRS["CategorizationRulesService"]
        CRS -- "uses" --> MATCHER["matcher::match_compiled"]
    end

    subgraph "Storage Layer (SQLite)"
        CS -- "writes" --> T_ACT["activities table"]
        CRS -- "writes" --> T_ASSIGN["activity_taxonomy_assignments"]
        MATCHER -- "reads" --> T_RULES["categorization_rules table"]
    end

    UI -- "source: manual" --> T_ASSIGN
    CRS -- "source: rule" --> T_ASSIGN
```
**Sources:**
- [apps/frontend/src/features/spending/components/spending-transactions-tab.tsx:15-16]()
- [crates/spending/src/categorization_rules/service.rs:14-17]()
- [crates/spending/src/categorization_rules/service.rs:144-160]()

## Spending UI Components

### SpendingTransactionsTab
This is the primary interface for managing cash flow. It provides a specialized view of the activity ledger with spending-specific filters:
- **Status Filters**: "Needs Review", "Uncategorized", "Categorized" [apps/frontend/src/features/spending/components/spending-transactions-tab.tsx:101-105]().
- **Amount Range**: Filtering by transaction magnitude [apps/frontend/src/features/spending/components/spending-transactions-tab.tsx:107-114]().
- **Bulk Actions**: Support for bulk categorization and deletion [apps/frontend/src/features/spending/components/spending-transactions-tab.tsx:43-46]().

### CashActivityForm
A specialized form for creating/editing cash transactions. It differs from the standard `ActivityForm` by focusing on:
- **Taxonomy Integration**: Direct selection of categories from Spending, Income, or Savings taxonomies [apps/frontend/src/features/spending/components/cash-activity-form.tsx:58-60]().
- **Event Tagging**: Associating transactions with specific `SpendingEvents` (e.g., "Summer Vacation 2024") [apps/frontend/src/features/spending/components/cash-activity-form.tsx:142-149]().
- **Account Context**: Filters account selection to only those enabled for spending tracking [apps/frontend/src/features/spending/components/cash-activity-form.tsx:108-116]().

### URL Filter Orchestration
The system uses URL parameters to allow deep-linking into specific filtered views (e.g., from a Health Center alert about an incomplete transfer) [apps/frontend/src/pages/activity/utils/url-filters.ts:15-35]().

Title: URL Filter Resolution Logic
```mermaid
graph LR
    URL["URLSearchParams"] --> RESOLVER["resolveActivityUrlFilters"]
    RESOLVER --> SCOPE["AccountScope"]
    RESOLVER --> STATUS["ActivityStatusFilter"]
    RESOLVER --> TYPES["ActivityType[]"]
    
    subgraph "UI Routing"
        TAB_DET["resolveActivityTabFromUrlFilters"]
        TAB_DET -- "spending account?" --> SP_TAB["Spending Tab"]
        TAB_DET -- "investment account?" --> INV_TAB["Investments Tab"]
    end
```

**Sources:**
- [apps/frontend/src/features/spending/components/spending-transactions-tab.tsx:141-155]()
- [apps/frontend/src/features/spending/components/cash-activity-form.tsx:97-150]()
- [apps/frontend/src/pages/activity/utils/url-filters.ts:15-45]()
- [crates/core/src/health/checks/transfer_integrity.rs:82-96]()

---

# Page: Budgets & Spending Insights

# Budgets & Spending Insights

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/components/classification/multi-select-taxonomy.tsx](apps/frontend/src/components/classification/multi-select-taxonomy.tsx)
- [apps/frontend/src/components/classification/single-select-taxonomy.tsx](apps/frontend/src/components/classification/single-select-taxonomy.tsx)
- [apps/frontend/src/features/spending/adapters/budget.ts](apps/frontend/src/features/spending/adapters/budget.ts)
- [apps/frontend/src/features/spending/adapters/insight.ts](apps/frontend/src/features/spending/adapters/insight.ts)
- [apps/frontend/src/features/spending/components/amount-input.tsx](apps/frontend/src/features/spending/components/amount-input.tsx)
- [apps/frontend/src/features/spending/components/budget-editor.tsx](apps/frontend/src/features/spending/components/budget-editor.tsx)
- [apps/frontend/src/features/spending/components/budget-line-chart-card.tsx](apps/frontend/src/features/spending/components/budget-line-chart-card.tsx)
- [apps/frontend/src/features/spending/components/cash-flow-strip.tsx](apps/frontend/src/features/spending/components/cash-flow-strip.tsx)
- [apps/frontend/src/features/spending/components/event-form-dialog.tsx](apps/frontend/src/features/spending/components/event-form-dialog.tsx)
- [apps/frontend/src/features/spending/components/events-card.tsx](apps/frontend/src/features/spending/components/events-card.tsx)
- [apps/frontend/src/features/spending/components/reports/budget-vs-actual-bars.tsx](apps/frontend/src/features/spending/components/reports/budget-vs-actual-bars.tsx)
- [apps/frontend/src/features/spending/components/reports/cashflow-area-chart.tsx](apps/frontend/src/features/spending/components/reports/cashflow-area-chart.tsx)
- [apps/frontend/src/features/spending/components/reports/cashflow-diverging-bars.tsx](apps/frontend/src/features/spending/components/reports/cashflow-diverging-bars.tsx)
- [apps/frontend/src/features/spending/components/reports/category-hierarchy-table.tsx](apps/frontend/src/features/spending/components/reports/category-hierarchy-table.tsx)
- [apps/frontend/src/features/spending/components/reports/category-hierarchy/builders.ts](apps/frontend/src/features/spending/components/reports/category-hierarchy/builders.ts)
- [apps/frontend/src/features/spending/components/reports/category-sparkline-grid.tsx](apps/frontend/src/features/spending/components/reports/category-sparkline-grid.tsx)
- [apps/frontend/src/features/spending/components/reports/category-transactions-sheet.tsx](apps/frontend/src/features/spending/components/reports/category-transactions-sheet.tsx)
- [apps/frontend/src/features/spending/components/reports/day-of-week-chart.tsx](apps/frontend/src/features/spending/components/reports/day-of-week-chart.tsx)
- [apps/frontend/src/features/spending/components/reports/heatmap-cell-sheet.tsx](apps/frontend/src/features/spending/components/reports/heatmap-cell-sheet.tsx)
- [apps/frontend/src/features/spending/components/reports/hero-strip.tsx](apps/frontend/src/features/spending/components/reports/hero-strip.tsx)
- [apps/frontend/src/features/spending/components/reports/insights/event-detail-panel.tsx](apps/frontend/src/features/spending/components/reports/insights/event-detail-panel.tsx)
- [apps/frontend/src/features/spending/components/reports/insights/events-calendar-card.tsx](apps/frontend/src/features/spending/components/reports/insights/events-calendar-card.tsx)
- [apps/frontend/src/features/spending/components/reports/insights/events-timeline-card.tsx](apps/frontend/src/features/spending/components/reports/insights/events-timeline-card.tsx)
- [apps/frontend/src/features/spending/components/reports/insights/what-changed-stage.tsx](apps/frontend/src/features/spending/components/reports/insights/what-changed-stage.tsx)
- [apps/frontend/src/features/spending/components/reports/insights/when-where-stage.tsx](apps/frontend/src/features/spending/components/reports/insights/when-where-stage.tsx)
- [apps/frontend/src/features/spending/components/reports/insights/when-you-spend-card.tsx](apps/frontend/src/features/spending/components/reports/insights/when-you-spend-card.tsx)
- [apps/frontend/src/features/spending/components/reports/insights/where-i-am-stage.tsx](apps/frontend/src/features/spending/components/reports/insights/where-i-am-stage.tsx)
- [apps/frontend/src/features/spending/components/reports/notable-changes-card.tsx](apps/frontend/src/features/spending/components/reports/notable-changes-card.tsx)
- [apps/frontend/src/features/spending/components/reports/overall-budget-meter.tsx](apps/frontend/src/features/spending/components/reports/overall-budget-meter.tsx)
- [apps/frontend/src/features/spending/components/reports/spending-rhythm-heatmap.tsx](apps/frontend/src/features/spending/components/reports/spending-rhythm-heatmap.tsx)
- [apps/frontend/src/features/spending/components/spending-period-toggle.tsx](apps/frontend/src/features/spending/components/spending-period-toggle.tsx)
- [apps/frontend/src/features/spending/components/spending-tab-content.tsx](apps/frontend/src/features/spending/components/spending-tab-content.tsx)
- [apps/frontend/src/features/spending/hooks/use-budget.ts](apps/frontend/src/features/spending/hooks/use-budget.ts)
- [apps/frontend/src/features/spending/hooks/use-spending-insight.ts](apps/frontend/src/features/spending/hooks/use-spending-insight.ts)
- [apps/frontend/src/features/spending/lib/invalidation.ts](apps/frontend/src/features/spending/lib/invalidation.ts)
- [apps/frontend/src/features/spending/pages/spending-insights-page.tsx](apps/frontend/src/features/spending/pages/spending-insights-page.tsx)
- [apps/frontend/src/pages/allocation-targets/hooks/use-allocation-targets.test.tsx](apps/frontend/src/pages/allocation-targets/hooks/use-allocation-targets.test.tsx)
- [crates/ai/src/tools/propose_categories.rs](crates/ai/src/tools/propose_categories.rs)
- [crates/spending/src/activity_classification.rs](crates/spending/src/activity_classification.rs)
- [crates/spending/src/analytics/mod.rs](crates/spending/src/analytics/mod.rs)
- [crates/spending/src/analytics/model.rs](crates/spending/src/analytics/model.rs)
- [crates/spending/src/analytics/service.rs](crates/spending/src/analytics/service.rs)
- [crates/spending/src/budget/mod.rs](crates/spending/src/budget/mod.rs)
- [crates/spending/src/budget/model.rs](crates/spending/src/budget/model.rs)
- [crates/spending/src/budget/service.rs](crates/spending/src/budget/service.rs)
- [crates/spending/src/budget/traits.rs](crates/spending/src/budget/traits.rs)
- [crates/spending/src/cash_activities/model.rs](crates/spending/src/cash_activities/model.rs)
- [crates/spending/src/cash_activities/service.rs](crates/spending/src/cash_activities/service.rs)
- [crates/spending/src/events/service.rs](crates/spending/src/events/service.rs)
- [crates/spending/src/insight/model.rs](crates/spending/src/insight/model.rs)
- [crates/spending/src/insight/service.rs](crates/spending/src/insight/service.rs)
- [crates/storage-sqlite/migrations/2026-05-25-000001_spending_module/down.sql](crates/storage-sqlite/migrations/2026-05-25-000001_spending_module/down.sql)
- [crates/storage-sqlite/migrations/2026-05-25-000001_spending_module/up.sql](crates/storage-sqlite/migrations/2026-05-25-000001_spending_module/up.sql)
- [crates/storage-sqlite/src/spending/budget.rs](crates/storage-sqlite/src/spending/budget.rs)
- [crates/storage-sqlite/src/taxonomies/sync.rs](crates/storage-sqlite/src/taxonomies/sync.rs)

</details>



The Budgets & Spending Insights module provides a comprehensive personal finance tracking system within Wealthfolio. It extends the core portfolio engine to handle cash flow analysis, hierarchical budgeting with rollovers, and a three-stage narrative-driven insight pipeline.

## Budgeting System

The budgeting system is managed by the `BudgetService` in the Rust core. It supports multi-level organization using **Budget Groups** (e.g., Needs, Wants, Savings) and **Category Targets**.

### Data Model and Service
The `BudgetService` orchestrates the retrieval and computation of budget snapshots. It utilizes a `BudgetRepositoryTrait` for persistence and interacts with the `TaxonomyService` to map spending to specific categories [crates/spending/src/budget/service.rs:187-216]().

Key features include:
*   **Budget Groups**: Logical containers for categories. The system seeds default groups such as "Needs" (`BUDGET_GROUP_NEEDS_ID`), "Wants", and "Savings" [crates/spending/src/budget/service.rs:49-105]().
*   **Targets**: Specific spending goals assigned to categories (`BudgetTarget`). Targets can be defined as fixed amounts or based on historical averages [crates/spending/src/budget/model.rs:56-61]().
*   **Rollovers**: Supports carrying over remaining balances to the next period using `BudgetRolloverSetting` [crates/spending/src/budget/model.rs:72-80]().
*   **Proration**: When viewing partial periods, the service calculates a `spendingPlanned` value that is prorated based on the days elapsed in the current month [crates/spending/src/insight/service.rs:431-440]().

### Budget Line Chart Visualization
The `BudgetLineChartCard` provides a high-level view of current spending vs. budget targets. It features a historical pace curve that compares the current month's trajectory against the user's typical spending patterns [apps/frontend/src/features/spending/components/budget-line-chart-card.tsx:58-92]().

*   **Pace Calculation**: The component calculates a `forecast` by combining actual spent amounts with historical daily averages for the remaining days in the month [apps/frontend/src/features/spending/components/budget-line-chart-card.tsx:203-210]().
*   **Status Indicators**: The chart color-codes the trajectory as `ok` (on track), `warn` (trending high), or `over` (over budget) [apps/frontend/src/features/spending/components/budget-line-chart-card.tsx:25-56]().

**Sources**: [crates/spending/src/budget/service.rs](), [apps/frontend/src/features/spending/components/budget-line-chart-card.tsx](), [crates/spending/src/budget/model.rs]()

---

## Spending Insights Pipeline

Wealthfolio implements a three-stage insights engine that transitions from high-level status to granular behavior analysis. The `SpendingInsightsPage` coordinates these stages, ensuring data hooks run unconditionally for instant tab switching [apps/frontend/src/features/spending/pages/spending-insights-page.tsx:109-117]().

### Stage 1: Where I Am (`WhereIAmStage`)
Focuses on the current period's health and composition.
*   **Pace Card**: Displays a narrative-style hero section showing if the user is on track based on `reconciledPace` from the backend [apps/frontend/src/features/spending/components/reports/insights/where-i-am-stage.tsx:138-154]().
*   **Category Hierarchy**: Renders a hierarchical table of Budgeted vs. Spent using `CategoryHierarchyTable`, supporting multi-level rollups from subcategories to groups [apps/frontend/src/features/spending/components/reports/category-hierarchy-table.tsx:55-65]().

### Stage 2: What Changed (`WhatChangedStage`)
Performs period-over-period trend analysis.
*   **Headline Model**: Uses `buildHeadline` to generate natural language summaries of spending changes (e.g., "Spending is up 12% driven by Travel") [apps/frontend/src/features/spending/components/reports/insights/what-changed-stage.tsx:100-111]().
*   **Movers**: Identifies "Movers" — categories with the largest absolute or percentage delta compared to the prior period [apps/frontend/src/features/spending/components/reports/insights/what-changed-stage.tsx:88-98]().

### Stage 3: When & Where (`WhenWhereStage`)
Analyzes temporal patterns and specific spending events.
*   **Heatmap**: A weekday-hour heatmap visualization (`WhenYouSpendCard`) showing when activities typically occur [apps/frontend/src/features/spending/components/reports/insights/when-where-stage.tsx:82-89]().
*   **Spending Events**: Tracks specific time-bound occurrences like "Summer Vacation" or "Home Renovation" via `EventSpendingSummary` [apps/frontend/src/features/spending/components/reports/insights/when-where-stage.tsx:15-20]().

**Sources**: [apps/frontend/src/features/spending/pages/spending-insights-page.tsx](), [apps/frontend/src/features/spending/components/reports/insights/where-i-am-stage.tsx](), [apps/frontend/src/features/spending/components/reports/insights/what-changed-stage.tsx](), [apps/frontend/src/features/spending/components/reports/insights/when-where-stage.tsx]()

---

## Technical Architecture

### Data Flow: Natural Language to Code Entity Space

The following diagram maps the conceptual "Insights" stages to the specific Rust services and React components that implement them.

Title: Spending Insights Architecture Map
```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["'Where am I?'"]
        N2["'What changed?'"]
        N3["'When do I spend?'"]
    end

    subgraph "Frontend (Code Entity Space)"
        F1["WhereIAmStage.tsx"]
        F2["WhatChangedStage.tsx"]
        F3["WhenWhereStage.tsx"]
        F4["BudgetLineChartCard.tsx"]
    end

    subgraph "Backend (Code Entity Space)"
        B1["InsightService::compute"]
        B2["AnalyticsService::monthly_report"]
        B3["BudgetService::get"]
        B4["EventsService"]
    end

    N1 --> F1
    N2 --> F2
    N3 --> F3

    F1 --> B1
    F2 --> B2
    F3 --> B4
    F4 --> B3
```
**Sources**: [apps/frontend/src/features/spending/pages/spending-insights-page.tsx:14-17](), [crates/spending/src/insight/service.rs:47-55](), [crates/spending/src/analytics/service.rs:46-55]()

### Implementation of Spending Events

Spending Events allow users to tag a cluster of transactions to a specific event (e.g., a trip). The `EventsService` manages the lifecycle of these events, while the frontend provides a `EventFormDialog` for creation and tagging [apps/frontend/src/features/spending/components/event-form-dialog.tsx:89-97]().

*   **Candidate Selection**: When creating an event, the UI automatically suggests transactions within the selected date range that haven't been tagged yet [apps/frontend/src/features/spending/components/event-form-dialog.tsx:166-174]().
*   **Event Summaries**: The `AnalyticsService` computes summaries for these events, comparing event-specific spending against a "baseline" daily average to show the event's impact on the budget [apps/frontend/src/features/spending/components/events-card.tsx:132-151]().

Title: Event Tagging and Analytics Flow
```mermaid
sequenceDiagram
    participant UI as EventFormDialog.tsx
    participant CS as CashActivityService (Rust)
    participant AS as AnalyticsService (Rust)
    participant DB as SQLite (spending_events)

    UI->>CS: useCashActivities(range)
    CS-->>UI: List candidate activities
    UI->>DB: create_event(NewSpendingEvent)
    UI->>CS: set_activity_event(activity_id, event_id)
    Note over AS: Later, for Insights...
    AS->>DB: get_event_spending_summaries()
    AS-->>UI: EventSpendingSummary (Total vs Baseline)
```
**Sources**: [apps/frontend/src/features/spending/components/event-form-dialog.tsx:158-177](), [crates/spending/src/analytics/service.rs:52-54](), [apps/frontend/src/features/spending/components/events-card.tsx:132-151]()

### Analytics and Insight Services

The backend logic is split between two primary services:

| Service | Responsibility | Key Function |
| :--- | :--- | :--- |
| `AnalyticsService` | Raw data aggregation and report generation for specific periods. | `monthly_report` [crates/spending/src/analytics/service.rs:110]() |
| `InsightService` | Higher-level reconciliation of budgets, actuals, and health statuses. | `compute` [crates/spending/src/insight/service.rs:78]() |

The `InsightService` specifically handles the complexity of "reconciled pace," which ensures that the dashboard hero numbers agree with the detailed category breakdown by using a unified proration and FX conversion logic [crates/spending/src/insight/service.rs:46-55]().

**Sources**: [crates/spending/src/analytics/service.rs](), [crates/spending/src/insight/service.rs]()

---

# Page: Device Sync (E2EE)

# Device Sync (E2EE)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/sync/app_sync_model.rs](crates/core/src/sync/app_sync_model.rs)
- [crates/device-sync/src/engine/mod.rs](crates/device-sync/src/engine/mod.rs)
- [crates/device-sync/src/types.rs](crates/device-sync/src/types.rs)
- [crates/storage-sqlite/src/spending/mod.rs](crates/storage-sqlite/src/spending/mod.rs)
- [crates/storage-sqlite/src/sync/app_sync/adapters/mod.rs](crates/storage-sqlite/src/sync/app_sync/adapters/mod.rs)
- [crates/storage-sqlite/src/sync/app_sync/outbox_models.rs](crates/storage-sqlite/src/sync/app_sync/outbox_models.rs)
- [crates/storage-sqlite/src/sync/app_sync/repository.rs](crates/storage-sqlite/src/sync/app_sync/repository.rs)
- [crates/storage-sqlite/src/sync/mod.rs](crates/storage-sqlite/src/sync/mod.rs)

</details>



Wealthfolio provides an end-to-end encrypted (E2EE) synchronization system that allows users to keep their portfolio data consistent across multiple devices (Desktop, Mobile, and Web) without exposing sensitive financial data to the server. The system uses a local-first architecture where the server acts as a blind relay for encrypted payloads.

### System Architecture Overview

The synchronization architecture is split between a background engine that orchestrates network cycles and a storage layer that manages the local "outbox" and "inbox" (replay) logic.

Title: Sync System Components
```mermaid
graph TD
    subgraph "Local Device"
        A["UI / Domain Services"] -- "Mutations" --> B["SQLite DB"]
        B -- "Triggers" --> C["Sync Outbox"]
        D["Sync Engine (Rust)"] -- "Polls" --> C
        D -- "Replay" --> B
        E["Credential Store"] -- "Root Key" --> D
    end
    
    subgraph "Cloud / Self-Hosted Server"
        F["Axum Sync API"] -- "Encrypted Envelopes" --> G["Event Store (Postgres/SQLite)"]
    end

    D <--> F
    
    style G fill:none
```
Sources: [crates/device-sync/src/engine/mod.rs:1-40](), [crates/storage-sqlite/src/sync/app_sync/repository.rs:1-30]()

### Key Concepts

| Concept | Description | Code Entity |
|:---|:---|:---|
| **Sync Entity** | A domain model that participates in synchronization. | `SyncEntity` [crates/core/src/sync/app_sync_model.rs:78-118]() |
| **Outbox** | A local table tracking pending changes to be pushed to the server. | `sync_outbox` [crates/storage-sqlite/src/schema.rs:24-24]() |
| **LWW** | Last-Write-Wins conflict resolution based on client timestamps. | `should_apply_lww` [crates/core/src/sync/app_sync_model.rs:229-235]() |
| **Root Key** | The master E2EE key, never sent to the server. | `SyncIdentity` [crates/device-sync/src/engine/ports.rs:16-16]() |
| **Sync Cursor** | A sequence number tracking the last pulled event from the server. | `SyncEngineStatus` [crates/core/src/sync/app_sync_model.rs:173-182]() |

---

### Sync Engine & Conflict Resolution
The **Sync Engine** is a background worker that orchestrates the `run_sync_cycle`. It handles the transition of events from the local `sync_outbox` to the remote server and replays remote events into the local database. 

Conflict resolution is handled via **Last-Write-Wins (LWW)** metadata stored in the `sync_entity_metadata` table. When a remote event is pulled, the engine compares the remote `client_timestamp` and `event_id` against local metadata to determine if the change should be applied.

For details, see [Sync Engine & Conflict Resolution](#8.1).

Title: Sync Cycle Data Flow
```mermaid
sequenceDiagram
    participant DB as "AppSyncRepository"
    participant SE as "SyncEngine"
    participant API as "Cloud API"

    SE->>DB: "get_pending_outbox_events()"
    DB-->>SE: "Vec<SyncOutboxEvent>"
    SE->>API: "push_events(EncryptedEnvelopes)"
    API-->>SE: "Success"
    SE->>DB: "mark_outbox_sent(event_ids)"
    
    SE->>API: "pull_events(cursor)"
    API-->>SE: "Vec<RemoteEvent>"
    SE->>DB: "apply_remote_events(ReplayStore)"
```
Sources: [crates/device-sync/src/engine/mod.rs:160-182](), [crates/storage-sqlite/src/sync/app_sync/repository.rs:154-172]()

---

### Device Pairing & Key Management
Because the system is end-to-end encrypted, a new device cannot simply log in with a password to access data. It must undergo a **Pairing Ceremony**. 

The first device "Bootstraps" the system by generating a **Root Key**. Subsequent devices enter a "Pairing" mode where they must be approved by an existing "Trusted" device. This process involves:
1. **Device Registration**: Identifying the physical device via a unique nonce.
2. **Key Exchange**: Securely transferring the Root Key from an Issuer to a Claimer.
3. **SAS Verification**: (Short Authentication String) Optional manual verification of numeric codes to prevent MITM attacks.

For details, see [Device Pairing & Key Management](#8.2).

Sources: [crates/device-sync/src/types.rs:130-150](), [crates/device-sync/src/engine/runtime.rs:19-22]()

---

### Synchronized Entities
Not all data in Wealthfolio is synced. Market data (quotes) is generally fetched per-device, while user-authored data (activities, accounts, portfolios) is synchronized. The system defines a canonical list of `APP_SYNC_TABLES` that participate in the E2EE flow.

| Entity Type | Sync Logic |
|:---|:---|
| **Core Portfolio** | Accounts, Activities, Portfolios, Assets. |
| **Spending** | Categories, Budget Groups, Categorization Rules. |
| **AI Assistant** | Threads, Messages, and Tags. |
| **Settings** | Contribution limits and specific app settings. |

Sources: [crates/core/src/sync/app_sync_model.rs:7-73](), [crates/storage-sqlite/src/sync/app_sync/outbox_models.rs:1-30]()

---

# Page: Sync Engine & Conflict Resolution

# Sync Engine & Conflict Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/features/devices-sync/components/device-sync-section.test.tsx](apps/frontend/src/features/devices-sync/components/device-sync-section.test.tsx)
- [apps/frontend/src/features/devices-sync/components/device-sync-section.tsx](apps/frontend/src/features/devices-sync/components/device-sync-section.tsx)
- [apps/frontend/src/features/devices-sync/components/pairing-flow/display-code.tsx](apps/frontend/src/features/devices-sync/components/pairing-flow/display-code.tsx)
- [apps/frontend/src/features/devices-sync/components/pairing-flow/waiting-state.tsx](apps/frontend/src/features/devices-sync/components/pairing-flow/waiting-state.tsx)
- [apps/frontend/src/features/devices-sync/hooks/index.ts](apps/frontend/src/features/devices-sync/hooks/index.ts)
- [apps/frontend/src/features/devices-sync/hooks/use-pairing-claimer.ts](apps/frontend/src/features/devices-sync/hooks/use-pairing-claimer.ts)
- [crates/core/src/sync/app_sync_model.rs](crates/core/src/sync/app_sync_model.rs)
- [crates/device-sync/src/engine/mod.rs](crates/device-sync/src/engine/mod.rs)
- [crates/device-sync/src/types.rs](crates/device-sync/src/types.rs)
- [crates/storage-sqlite/src/spending/activity_assignments.rs](crates/storage-sqlite/src/spending/activity_assignments.rs)
- [crates/storage-sqlite/src/spending/activity_events.rs](crates/storage-sqlite/src/spending/activity_events.rs)
- [crates/storage-sqlite/src/spending/activity_sync.rs](crates/storage-sqlite/src/spending/activity_sync.rs)
- [crates/storage-sqlite/src/spending/events.rs](crates/storage-sqlite/src/spending/events.rs)
- [crates/storage-sqlite/src/spending/mod.rs](crates/storage-sqlite/src/spending/mod.rs)
- [crates/storage-sqlite/src/sync/app_sync/adapters/mod.rs](crates/storage-sqlite/src/sync/app_sync/adapters/mod.rs)
- [crates/storage-sqlite/src/sync/app_sync/outbox_models.rs](crates/storage-sqlite/src/sync/app_sync/outbox_models.rs)
- [crates/storage-sqlite/src/sync/app_sync/repository.rs](crates/storage-sqlite/src/sync/app_sync/repository.rs)
- [crates/storage-sqlite/src/sync/broker_activity_patch.rs](crates/storage-sqlite/src/sync/broker_activity_patch.rs)
- [crates/storage-sqlite/src/sync/mod.rs](crates/storage-sqlite/src/sync/mod.rs)

</details>



The Wealthfolio Sync Engine provides an end-to-end encrypted (E2EE), local-first synchronization mechanism across multiple devices. It employs an outbox-based push/pull model with Last-Write-Wins (LWW) conflict resolution, ensuring that user data remains consistent across desktop, mobile, and self-hosted environments without the server ever seeing unencrypted content.

## Sync Cycle Orchestration

The synchronization process is managed by the `run_sync_cycle` logic, which orchestrates the transition of data between the local SQLite database and the remote sync server. The engine operates on a periodic interval (defaulting to 5 minutes) or can be triggered by local mutations [crates/device-sync/src/engine/mod.rs:25-31]().

### The Sync Cycle Flow
1.  **Push Phase**: The engine scans the `sync_outbox` for `pending` events. It encrypts the payloads using the device's E2EE root key and pushes them to the server [crates/core/src/sync/app_sync_model.rs:138-156]().
2.  **Pull Phase**: The engine requests new events from the server starting from the local `sync_cursor`.
3.  **Replay Phase**: Pulled events are decrypted and applied to the local database via the `AppSyncRepository`.
4.  **Cursor Update**: Upon successful application, the local `sync_cursor` is advanced to the latest sequence number provided by the server [crates/core/src/sync/app_sync_model.rs:171-182]().

### Implementation Diagram: Sync Cycle
The following diagram illustrates the interaction between the background worker, the transport layer, and the storage repository.

Title: Sync Engine Orchestration Flow
```mermaid
sequenceDiagram
    participant W as DeviceSyncWorker
    participant T as SyncTransport (API)
    participant R as AppSyncRepository (SQLite)
    participant DB as SQLite DB

    W->>R: get_pending_outbox_events()
    R->>DB: SELECT FROM sync_outbox WHERE status='pending'
    W->>T: push_events(encrypted_payloads)
    T-->>W: push_success
    W->>R: mark_outbox_sent(event_ids)

    W->>T: pull_events(since_cursor)
    T-->>W: remote_events[]
    
    loop For each Event
        W->>R: replay_event(event)
        R->>R: check_lww_conflict()
        R->>DB: UPDATE/INSERT entity
        R->>DB: UPDATE sync_entity_metadata
    end

    W->>R: update_sync_cursor(new_seq)
```
Sources: [crates/device-sync/src/engine/mod.rs:160-180](), [crates/storage-sqlite/src/sync/app_sync/repository.rs:1-34]()

## Outbox-Based Push Model

Wealthfolio uses an "Outbox Pattern" to ensure atomicity between local data changes and synchronization. Every syncable mutation (Create, Update, Delete) is wrapped in a database transaction that both modifies the entity table and inserts a corresponding record into the `sync_outbox` table [crates/storage-sqlite/src/sync/mod.rs:100-122]().

### Syncable Entities
Not all data is synced. The system distinguishes between user-authored data and derived/broker-provided data:
*   **Syncable**: Manual activities, CSV imports, account definitions, manual quotes, spending categories, and AI threads [crates/core/src/sync/app_sync_model.rs:7-73]().
*   **Non-Syncable**: Broker-synced activities (refetched per device), calculated snapshots, and system taxonomies [crates/storage-sqlite/src/sync/mod.rs:46-62]().

### Dead-Lettering & Backoff
If an event fails to push (e.g., due to schema validation or server errors), the engine implements:
*   **Exponential Backoff**: Retries are scheduled with increasing delays: $2^{retry} \times 5$ seconds [crates/device-sync/src/engine/mod.rs:43-49]().
*   **Dead-Lettering**: After repeated failures, events are marked as `dead` in the `sync_outbox` to prevent blocking the entire sync pipeline [crates/core/src/sync/app_sync_model.rs:132-136]().

Sources: [crates/core/src/sync/app_sync_model.rs:138-156](), [crates/storage-sqlite/src/sync/mod.rs:79-98]()

## Conflict Resolution (LWW)

Conflict resolution is handled using **Last-Write-Wins (LWW)** logic based on client-side timestamps. This is facilitated by the `sync_entity_metadata` table, which tracks the state of every synced row [crates/core/src/sync/app_sync_model.rs:158-168]().

### Resolution Rules
When a remote event is received, the `should_apply_lww` function compares it against local metadata:
1.  **Timestamp**: The event with the higher `client_timestamp` wins [crates/core/src/sync/app_sync_model.rs:229-231]().
2.  **Tie-breaking**: If timestamps are identical, the lexicographically greater `event_id` wins [crates/core/src/sync/app_sync_model.rs:232-234]().

### Metadata Tracking
The `sync_entity_metadata` table stores:
*   `last_client_timestamp`: The timestamp of the last successful mutation.
*   `last_op`: The operation type (Create/Update/Delete).
*   `last_event_id`: To prevent replaying the same event multiple times.

Title: Conflict Resolution Logic
```mermaid
graph TD
    A["Remote Event Received"] --> B{"Metadata Exists?"}
    B -- "No" --> C["Apply Mutation"]
    B -- "Yes" --> D{"Remote TS > Local TS?"}
    D -- "Yes" --> C
    D -- "No" --> E{"Remote TS == Local TS?"}
    E -- "Yes" --> F{"Remote ID > Local ID?"}
    F -- "Yes" --> C
    F -- "No" --> G["Ignore (Stale)"]
    E -- "No" --> G
    C --> H["Update Entity Table"]
    H --> I["Update sync_entity_metadata"]
```
Sources: [crates/core/src/sync/app_sync_model.rs:229-234](), [crates/storage-sqlite/src/sync/app_sync/repository.rs:31-34]()

## AppSyncRepository & Transactional Replay

The `AppSyncRepository` in `crates/storage-sqlite` is responsible for the low-level execution of sync operations. It uses `diesel` to perform transactional writes that ensure the database remains in a consistent state even if a sync cycle is interrupted.

### Payload Normalization
Because the client and server may run different versions of the software, the repository performs payload normalization. It uses `serde_json` to map incoming encrypted bodies to local `Sqlite` models. This allows for schema evolution where new fields are ignored by older clients or defaulted by newer ones [crates/storage-sqlite/src/sync/app_sync/repository.rs:37-43]().

### Key Functions
| Function | Responsibility |
| :--- | :--- |
| `apply_broker_activity_user_patch_tx` | Merges user-applied corrections to broker data across devices [crates/storage-sqlite/src/sync/app_sync/repository.rs:27-29](). |
| `validate_sync_table` | Ensures the incoming entity belongs to the `APP_SYNC_TABLES` allowlist [crates/storage-sqlite/src/sync/app_sync/repository.rs:45-53](). |
| `mark_engine_error` | Persists sync failures to the `sync_engine_state` table for UI reporting [crates/device-sync/src/engine/mod.rs:170-179](). |

Sources: [crates/storage-sqlite/src/sync/app_sync/repository.rs:1-100](), [crates/core/src/sync/app_sync_model.rs:7-73]()

## Sync Cursor Management

The `sync_cursor` is a monotonically increasing sequence number assigned by the sync server. It represents the "waterline" of events the local device has successfully processed.

*   **Persistence**: The cursor is stored in the `sync_cursor` table [crates/storage-sqlite/src/schema.rs:23-25]().
*   **Reset/Reinitialization**: If a device detects a "stale cursor" (e.g., after a long period of inactivity where server logs were pruned), it triggers a `reinitializeSync` flow, which may involve a full bootstrap to reconcile state [apps/frontend/src/features/devices-sync/components/device-sync-section.tsx:149-160]().

Sources: [crates/storage-sqlite/src/sync/app_sync/model.rs:31-34](), [apps/frontend/src/features/devices-sync/components/device-sync-section.tsx:212-218]()

---

# Page: Device Pairing & Key Management

# Device Pairing & Key Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/features/devices-sync/components/device-sync-section.test.tsx](apps/frontend/src/features/devices-sync/components/device-sync-section.test.tsx)
- [apps/frontend/src/features/devices-sync/components/device-sync-section.tsx](apps/frontend/src/features/devices-sync/components/device-sync-section.tsx)
- [apps/frontend/src/features/devices-sync/components/e2ee-setup-card.tsx](apps/frontend/src/features/devices-sync/components/e2ee-setup-card.tsx)
- [apps/frontend/src/features/devices-sync/components/pairing-flow/display-code.tsx](apps/frontend/src/features/devices-sync/components/pairing-flow/display-code.tsx)
- [apps/frontend/src/features/devices-sync/components/pairing-flow/index.test.tsx](apps/frontend/src/features/devices-sync/components/pairing-flow/index.test.tsx)
- [apps/frontend/src/features/devices-sync/components/pairing-flow/index.tsx](apps/frontend/src/features/devices-sync/components/pairing-flow/index.tsx)
- [apps/frontend/src/features/devices-sync/components/pairing-flow/pairing-result.tsx](apps/frontend/src/features/devices-sync/components/pairing-flow/pairing-result.tsx)
- [apps/frontend/src/features/devices-sync/components/pairing-flow/waiting-state.tsx](apps/frontend/src/features/devices-sync/components/pairing-flow/waiting-state.tsx)
- [apps/frontend/src/features/devices-sync/hooks/index.ts](apps/frontend/src/features/devices-sync/hooks/index.ts)
- [apps/frontend/src/features/devices-sync/hooks/use-pairing-claimer.ts](apps/frontend/src/features/devices-sync/hooks/use-pairing-claimer.ts)
- [apps/frontend/src/features/devices-sync/utils/error-messages.ts](apps/frontend/src/features/devices-sync/utils/error-messages.ts)
- [apps/frontend/src/pages/settings/accounts/accounts-page.tsx](apps/frontend/src/pages/settings/accounts/accounts-page.tsx)
- [apps/frontend/src/pages/settings/contribution-limits/contribution-limits-page.tsx](apps/frontend/src/pages/settings/contribution-limits/contribution-limits-page.tsx)
- [apps/frontend/src/pages/settings/market-data/market-data-settings.tsx](apps/frontend/src/pages/settings/market-data/market-data-settings.tsx)
- [apps/frontend/src/pages/settings/portfolios/portfolios-page.test.tsx](apps/frontend/src/pages/settings/portfolios/portfolios-page.test.tsx)
- [apps/server/src/api/connect.rs](apps/server/src/api/connect.rs)
- [apps/server/src/api/device_sync.rs](apps/server/src/api/device_sync.rs)
- [apps/server/src/api/device_sync_engine.rs](apps/server/src/api/device_sync_engine.rs)
- [apps/tauri/src/commands/device_sync/engine.rs](apps/tauri/src/commands/device_sync/engine.rs)
- [apps/tauri/src/commands/device_sync/mod.rs](apps/tauri/src/commands/device_sync/mod.rs)
- [apps/tauri/src/commands/device_sync/snapshot.rs](apps/tauri/src/commands/device_sync/snapshot.rs)
- [crates/device-sync/src/engine/ports.rs](crates/device-sync/src/engine/ports.rs)
- [crates/device-sync/src/engine/runtime.rs](crates/device-sync/src/engine/runtime.rs)
- [crates/storage-sqlite/src/spending/activity_assignments.rs](crates/storage-sqlite/src/spending/activity_assignments.rs)
- [crates/storage-sqlite/src/spending/activity_events.rs](crates/storage-sqlite/src/spending/activity_events.rs)
- [crates/storage-sqlite/src/spending/activity_sync.rs](crates/storage-sqlite/src/spending/activity_sync.rs)
- [crates/storage-sqlite/src/spending/events.rs](crates/storage-sqlite/src/spending/events.rs)
- [crates/storage-sqlite/src/sync/broker_activity_patch.rs](crates/storage-sqlite/src/sync/broker_activity_patch.rs)

</details>



The Device Pairing and Key Management system facilitates the secure, end-to-end encrypted (E2EE) exchange of cryptographic material between devices. This process allows a new device (the **Claimer**) to join an existing sync group by receiving the **Root Key** from an already authorized device (the **Issuer**).

## Pairing Ceremony Roles

The pairing process is a "ceremony" involving two distinct roles defined in the frontend and backend logic:

| Role | Responsibility | Code Entity |
| :--- | :--- | :--- |
| **Issuer** | A trusted device that generates a pairing code and transmits the encrypted Root Key. | `usePairingIssuer` [apps/frontend/src/features/devices-sync/components/pairing-flow/index.tsx:94-106](), `IssuerFlow` [apps/frontend/src/features/devices-sync/components/pairing-flow/index.tsx:94-183]() |
| **Claimer** | A new or untrusted device that enters a code and receives the Root Key to enable decryption. | `usePairingClaimer` [apps/frontend/src/features/devices-sync/components/pairing-flow/index.tsx:186-204](), `ClaimerFlow` [apps/frontend/src/features/devices-sync/components/pairing-flow/index.tsx:186-297]() |

### Data Flow: Pairing Ceremony

The following diagram illustrates the interaction between the Issuer, the Claimer, and the Cloud API during the pairing ceremony.

**Ceremony Sequence**
```mermaid
sequenceDiagram
    participant I as Issuer (Trusted Device)
    participant S as Cloud API (Relay)
    participant C as Claimer (New Device)

    Note over I: startPairing()
    I->>S: CreatePairingRequest
    S-->>I: pairing_code, expires_at
    I->>I: Display QR/Code

    Note over C: submitCode(pairing_code)
    C->>S: ClaimPairingRequest
    S-->>C: SAS (Short Authentication String)
    S-->>I: SAS (Short Authentication String)

    Note over I,C: SAS Verification (User confirms 3-digit code)
    I->>S: ConfirmPairingRequest
    C->>S: ConfirmPairingRequest

    Note over I: Encrypt Root Key with Session Key
    I->>S: CompletePairingRequest (Encrypted Payload)
    S-->>C: PairingMessages (Encrypted Payload)
    
    Note over C: Decrypt Root Key & Persist
    C->>C: persist_device_config_from_identity()
```
**Sources:** [apps/frontend/src/features/devices-sync/components/pairing-flow/index.tsx:94-297](), [apps/tauri/src/commands/device_sync/mod.rs:21-29]()

---

## Key Management & Storage

Cryptographic identities and keys are managed through the `SyncIdentity` struct and persisted in platform-specific secure storage.

### SyncIdentity Structure
The identity consists of the unique device identifier and the shared encryption material:
*   `device_id`: The UUID assigned by the server upon registration [apps/tauri/src/commands/device_sync/mod.rs:52]().
*   `root_key`: The 256-bit key used for E2EE, stored as a hex-encoded string [apps/tauri/src/commands/device_sync/mod.rs:53]().
*   `key_version`: Incremental version for key rotation support [apps/tauri/src/commands/device_sync/mod.rs:54]().

### Storage Providers
*   **Desktop/Mobile:** Uses `KeyringSecretStore` which wraps the system keychain (macOS Keychain, Windows Credential Manager, etc.) [apps/tauri/src/commands/device_sync/mod.rs:18-19](), [apps/tauri/src/commands/device_sync/mod.rs:60-93]().
*   **Web/Self-Hosted:** Uses the `secret_store` abstraction within the `AppState` [apps/server/src/api/device_sync_engine.rs:184-196]().

**Sources:** [apps/tauri/src/commands/device_sync/mod.rs:49-55](), [apps/server/src/api/device_sync_engine.rs:35-36]()

---

## Bootstrap vs. Incremental Sync

Once a device is paired, it must synchronize its local database with the cloud. The system distinguishes between two modes:

### 1. Bootstrap Sync
Triggered when a device has no local data or its `cursor` is significantly behind the server's `snapshot`.
*   **Snapshot Generation:** A trusted device creates a full SQLite image of the sync-enabled tables [apps/tauri/src/commands/device_sync/snapshot.rs:1-14]().
*   **Freshness Gate:** The `snapshot_satisfies_freshness_gate` function ensures the snapshot is recent enough to be useful [apps/tauri/src/commands/device_sync/snapshot.rs:94-138]().
*   **Overwrite Protection:** If the Claimer has existing local data, `DeviceSyncSection` prompts the user for approval via `setShowBootstrapOverwriteDialog` before wiping local state [apps/frontend/src/features/devices-sync/components/device-sync-section.tsx:102-113]().

### 2. Incremental Sync (Sync Cycle)
The `run_sync_cycle` (orchestrated by the background engine) performs a "Pull-then-Push" operation:
1.  **Pull:** Fetch remote events from the server `cursor` using `pull_events` [apps/tauri/src/commands/device_sync/engine.rs:210-227]().
2.  **Apply:** Remote events are replayed into the local DB using Last-Write-Wins (LWW) conflict resolution [apps/tauri/src/commands/device_sync/engine.rs:127-136]().
3.  **Push:** Pending local events in the `SyncOutbox` are encrypted and sent via `push_events` [apps/tauri/src/commands/device_sync/engine.rs:197-208]().

**Sources:** [apps/tauri/src/commands/device_sync/snapshot.rs:47-92](), [apps/tauri/src/commands/device_sync/engine.rs:64-181]()

---

## UI Components & PairingFlow

The frontend implements a state machine to guide the user through pairing.

### PairingFlow Orchestration
The `PairingFlow` component [apps/frontend/src/features/devices-sync/components/pairing-flow/index.tsx:52]() acts as a polymorphic wrapper that detects the device's `trustState` to render either `IssuerFlow` or `ClaimerFlow`.

| Component | Function |
| :--- | :--- |
| `DisplayCode` | Renders the pairing code and QR for the Issuer [apps/frontend/src/features/devices-sync/components/pairing-flow/display-code.tsx](). |
| `EnterCode` | Provides the input UI for the Claimer to join a session [apps/frontend/src/features/devices-sync/components/pairing-flow/index.tsx:25](). |
| `SASVerification` | Displays the 3-digit Short Authentication String for manual out-of-band verification [apps/frontend/src/features/devices-sync/components/pairing-flow/sas-verification.tsx](). |
| `WaitingState` | Generic loading/transition UI with status messages [apps/frontend/src/features/devices-sync/components/pairing-flow/waiting-state.tsx](). |

### Device Sync Section
The `DeviceSyncSection` [apps/frontend/src/features/devices-sync/components/device-sync-section.tsx:88]() is the primary settings entry point. It manages:
*   **Device Revocation:** Using `useRevokeDevice` [apps/frontend/src/features/devices-sync/components/device-sync-section.tsx:61]().
*   **Background Engine Control:** Starting/stopping the sync worker via `useSyncActions` [apps/frontend/src/features/devices-sync/components/device-sync-section.tsx:90]().
*   **Recovery:** Handling `RECOVERY` states where the Root Key must be re-imported [apps/frontend/src/features/devices-sync/components/device-sync-section.tsx:71]().

**Sources:** [apps/frontend/src/features/devices-sync/components/device-sync-section.tsx:1-106](), [apps/frontend/src/features/devices-sync/components/pairing-flow/index.tsx:1-91]()

---

## Server-Side Connect API

The `apps/server/src/api/connect.rs` module provides the bridge between the local application and the Wealthfolio Connect cloud service.

### Key API Endpoints
*   `POST /api/connect/session`: Stores the cloud refresh token [apps/server/src/api/connect.rs:109-111]().
*   `GET /api/connect/sync/status`: Returns the current sync engine state including cursor and failure counts [apps/server/src/api/connect.rs:128-139]().
*   `POST /api/connect/sync/bootstrap`: Triggers the bootstrap process for a device that is out of sync [apps/server/src/api/connect.rs:168-173]().

**Entity Mapping Diagram**
```mermaid
classDiagram
    class AppState {
        +secret_store
        +event_bus
    }
    class DeviceSyncEngine {
        +run_sync_cycle()
        +get_engine_status()
    }
    class ConnectApiClient {
        +new(base_url, token)
    }
    class SyncOrchestrator {
        +sync_accounts()
        +sync_activities()
    }

    AppState --> DeviceSyncEngine : "orchestrates"
    DeviceSyncEngine --> ConnectApiClient : "uses for transport"
    ConnectApiClient --> SyncOrchestrator : "provides credentials to"
```
**Sources:** [apps/server/src/api/connect.rs:23-32](), [apps/server/src/api/connect.rs:96-101](), [apps/server/src/api/device_sync_engine.rs:82-148]()

---

# Page: AI Assistant

# AI Assistant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/features/ai-assistant/components/chat-shell.tsx](apps/frontend/src/features/ai-assistant/components/chat-shell.tsx)
- [apps/frontend/src/features/ai-assistant/components/provider-settings-card.tsx](apps/frontend/src/features/ai-assistant/components/provider-settings-card.tsx)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/asset-classification-tool-ui.test.tsx](apps/frontend/src/features/ai-assistant/components/tool-uis/asset-classification-tool-ui.test.tsx)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/asset-classification-tool-ui.tsx](apps/frontend/src/features/ai-assistant/components/tool-uis/asset-classification-tool-ui.tsx)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/asset-classification-tool-utils.test.ts](apps/frontend/src/features/ai-assistant/components/tool-uis/asset-classification-tool-utils.test.ts)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/asset-classification-tool-utils.ts](apps/frontend/src/features/ai-assistant/components/tool-uis/asset-classification-tool-utils.ts)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/asset-taxonomy-read-tool-uis.tsx](apps/frontend/src/features/ai-assistant/components/tool-uis/asset-taxonomy-read-tool-uis.tsx)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/index.ts](apps/frontend/src/features/ai-assistant/components/tool-uis/index.ts)
- [apps/frontend/src/features/ai-assistant/hooks/use-chat-runtime.ts](apps/frontend/src/features/ai-assistant/hooks/use-chat-runtime.ts)
- [apps/frontend/src/features/ai-assistant/types.ts](apps/frontend/src/features/ai-assistant/types.ts)
- [apps/server/src/ai_environment.rs](apps/server/src/ai_environment.rs)
- [apps/tauri/src/context/ai_environment.rs](apps/tauri/src/context/ai_environment.rs)
- [crates/ai/src/system_prompt.txt](crates/ai/src/system_prompt.txt)
- [crates/ai/src/tools/mod.rs](crates/ai/src/tools/mod.rs)
- [crates/ai/src/types.rs](crates/ai/src/types.rs)

</details>



The Wealthfolio AI Assistant is a local-first, privacy-focused conversational interface that allows users to query their financial data, draft transactions, and perform complex portfolio analysis using natural language. It is built on a tool-calling architecture that bridges the gap between unstructured chat and the structured Portfolio Engine.

## System Architecture

The AI system is split between a Rust backend (`wealthfolio-ai`) that handles provider orchestration and tool execution, and a React frontend that manages the streaming chat interface and specialized Tool UIs.

### Natural Language to Code Entity Mapping

The following diagram illustrates how the AI Assistant maps user intent to internal system services and data structures.

**AI Intent Resolution Diagram**
```mermaid
graph TD
    User["User Natural Language"] -- "Prompt" --> ChatShell["ChatShell (Frontend)"]
    ChatShell -- "Streaming Request" --> AiCrate["wealthfolio-ai (Crate)"]
    
    subgraph "Code Entity Space"
        AiCrate -- "Tool Call" --> ToolSet["ToolSet<E: AiEnvironment>"]
        ToolSet -- "get_holdings" --> HoldingsService["HoldingsServiceTrait"]
        ToolSet -- "record_activity" --> ActivityService["ActivityServiceTrait"]
        ToolSet -- "get_performance" --> PerformanceService["PerformanceServiceTrait"]
        
        AiCrate -- "System Prompt" --> PromptFile["system_prompt.txt"]
    end
    
    subgraph "Natural Language Space"
        HoldingsService -- "JSON Data" --> Assistant["Assistant Narrative"]
        ActivityService -- "Draft Widget" --> ReviewUI["RecordActivityToolUI"]
    end
```
**Sources:** [crates/ai/src/tools/mod.rs:68-88](), [apps/frontend/src/features/ai-assistant/components/chat-shell.tsx:201-230](), [crates/ai/src/system_prompt.txt:1-40]()

## AI Backend: Tools & Providers

The backend logic resides in the `wealthfolio-ai` crate. It defines the `ToolSet`, which contains all capabilities exposed to the LLM, ranging from read-only data fetching (holdings, performance) to state-mutating drafts (recording activities, importing CSVs).

*   **AiEnvironment:** A trait used for dependency injection, allowing the AI crate to run in both the Tauri desktop app (`TauriAiEnvironment`) and the standalone web server (`ServerAiEnvironment`).
*   **Tool Calling:** Tools are implemented using the `rig-core` library. Each tool has a strict definition and a set of instructions in the system prompt to ensure accurate parameter extraction.
*   **Streaming:** The backend uses a versioned JSON streaming protocol to send text deltas, reasoning blocks, and tool calls to the frontend.

For details on tool definitions and the provider registry, see **[AI Backend: Tools, Providers & Evaluation](#9.1)**.

**Sources:** [crates/ai/src/tools/mod.rs:1-34](), [apps/server/src/ai_environment.rs:25-45](), [apps/tauri/src/context/ai_environment.rs:25-45]()

## AI Frontend: Chat & Tool UIs

The frontend provides a rich, interactive chat experience using `@assistant-ui/react`. It is designed to handle financial data safely by using "Review Widgets" for any action that modifies data.

### Tool UI Interaction Flow

When a tool is called, the frontend matches the tool name to a component in the `toolUIs` registry.

**Tool Execution and Rendering**
```mermaid
sequenceDiagram
    participant LLM as LLM (Provider)
    participant Crate as wealthfolio-ai
    participant UI as ChatShell (Frontend)
    participant ToolUI as ToolUI Registry

    LLM->>Crate: tool_call: "record_activity" { qty: 10, symbol: "AAPL" }
    Crate->>UI: Stream Event: type "toolCall"
    UI->>ToolUI: Lookup "record_activity"
    ToolUI->>UI: Render RecordActivityToolUI (Draft Widget)
    UI->>User: Show "Confirm Buy 10 AAPL"
    User->>UI: Clicks "Confirm"
    UI->>Crate: Invoke Backend Service
```
**Sources:** [apps/frontend/src/features/ai-assistant/components/tool-uis/index.ts:32-50](), [apps/frontend/src/features/ai-assistant/types.ts:245-252](), [apps/frontend/src/features/ai-assistant/hooks/use-chat-runtime.ts:185-200]()

*   **ChatShell:** The main container managing thread history, provider selection, and the streaming runtime.
*   **Tool UI Registry:** A mapping of backend tool names (e.g., `get_holdings`) to specialized React components (e.g., `HoldingsToolUI`) that render data as charts or tables instead of plain text.
*   **Streaming & Reasoning:** Supports "thinking" models by rendering reasoning blocks in collapsible groups before the final response.

For details on the UI registry and chat runtime, see **[AI Frontend: Chat Shell & Tool UIs](#9.2)**.

**Sources:** [apps/frontend/src/features/ai-assistant/components/chat-shell.tsx:1-41](), [apps/frontend/src/features/ai-assistant/components/tool-uis/index.ts:1-50]()

## Configuration & Privacy

Wealthfolio does not provide a built-in LLM. Users must configure their own providers (OpenAI, Anthropic, or local options like Ollama) in the **AI Providers** settings page.

| Feature | Implementation |
| :--- | :--- |
| **Local-First** | Data is fetched locally via tools before being sent to the LLM context. |
| **Provider Registry** | Defined in `ai_providers.json` with support for custom base URLs. |
| **Tool Allowlist** | Users can toggle specific capabilities (e.g., "Transactions") on or off per provider. |
| **Privacy** | Only the data necessary to answer the specific user query is sent to the provider. |

**Sources:** [apps/frontend/src/features/ai-assistant/components/provider-settings-card.tsx:66-116](), [crates/ai/src/types.rs:28-48]()

---

# Page: AI Backend: Tools, Providers & Evaluation

# AI Backend: Tools, Providers & Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/features/ai-assistant/components/tool-uis/chat-review-grid.tsx](apps/frontend/src/features/ai-assistant/components/tool-uis/chat-review-grid.tsx)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/import-csv-tool-ui.tsx](apps/frontend/src/features/ai-assistant/components/tool-uis/import-csv-tool-ui.tsx)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/record-activities-tool-utils.test.ts](apps/frontend/src/features/ai-assistant/components/tool-uis/record-activities-tool-utils.test.ts)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/record-activities-tool-utils.ts](apps/frontend/src/features/ai-assistant/components/tool-uis/record-activities-tool-utils.ts)
- [apps/frontend/src/features/ai-assistant/hooks/use-chat-import-session.test.tsx](apps/frontend/src/features/ai-assistant/hooks/use-chat-import-session.test.tsx)
- [apps/frontend/src/features/ai-assistant/hooks/use-chat-import-session.ts](apps/frontend/src/features/ai-assistant/hooks/use-chat-import-session.ts)
- [apps/frontend/src/lib/utils.currency.test.ts](apps/frontend/src/lib/utils.currency.test.ts)
- [apps/frontend/src/pages/activity/import/components/import-toolbar.tsx](apps/frontend/src/pages/activity/import/components/import-toolbar.tsx)
- [apps/frontend/src/pages/settings/ai-providers/ai-providers-page.tsx](apps/frontend/src/pages/settings/ai-providers/ai-providers-page.tsx)
- [apps/server/src/ai_environment.rs](apps/server/src/ai_environment.rs)
- [apps/tauri/src/context/ai_environment.rs](apps/tauri/src/context/ai_environment.rs)
- [crates/ai/CHANGELOG.md](crates/ai/CHANGELOG.md)
- [crates/ai/Cargo.toml](crates/ai/Cargo.toml)
- [crates/ai/README.md](crates/ai/README.md)
- [crates/ai/evals/README.md](crates/ai/evals/README.md)
- [crates/ai/evals/cases/asset_classification.toml](crates/ai/evals/cases/asset_classification.toml)
- [crates/ai/evals/cases/categorization.toml](crates/ai/evals/cases/categorization.toml)
- [crates/ai/evals/cases/data_queries.toml](crates/ai/evals/cases/data_queries.toml)
- [crates/ai/evals/cases/recording.toml](crates/ai/evals/cases/recording.toml)
- [crates/ai/evals/cases/safety.toml](crates/ai/evals/cases/safety.toml)
- [crates/ai/src/ai_providers.json](crates/ai/src/ai_providers.json)
- [crates/ai/src/bin/eval.rs](crates/ai/src/bin/eval.rs)
- [crates/ai/src/chat/mod.rs](crates/ai/src/chat/mod.rs)
- [crates/ai/src/chat/streaming.rs](crates/ai/src/chat/streaming.rs)
- [crates/ai/src/chat/working_context.rs](crates/ai/src/chat/working_context.rs)
- [crates/ai/src/env/mod.rs](crates/ai/src/env/mod.rs)
- [crates/ai/src/env/test_env.rs](crates/ai/src/env/test_env.rs)
- [crates/ai/src/eval/mod.rs](crates/ai/src/eval/mod.rs)
- [crates/ai/src/lib.rs](crates/ai/src/lib.rs)
- [crates/ai/src/live_evals/mod.rs](crates/ai/src/live_evals/mod.rs)
- [crates/ai/src/live_evals/runner.rs](crates/ai/src/live_evals/runner.rs)
- [crates/ai/src/live_evals/schema.rs](crates/ai/src/live_evals/schema.rs)
- [crates/ai/src/live_evals/trace.rs](crates/ai/src/live_evals/trace.rs)
- [crates/ai/src/provider_model.rs](crates/ai/src/provider_model.rs)
- [crates/ai/src/provider_service.rs](crates/ai/src/provider_service.rs)
- [crates/ai/src/providers.rs](crates/ai/src/providers.rs)
- [crates/ai/src/stream_hook.rs](crates/ai/src/stream_hook.rs)
- [crates/ai/src/system_prompt.txt](crates/ai/src/system_prompt.txt)
- [crates/ai/src/title_generator.rs](crates/ai/src/title_generator.rs)
- [crates/ai/src/tools/accounts.rs](crates/ai/src/tools/accounts.rs)
- [crates/ai/src/tools/activities.rs](crates/ai/src/tools/activities.rs)
- [crates/ai/src/tools/allocation.rs](crates/ai/src/tools/allocation.rs)
- [crates/ai/src/tools/asset_classification.rs](crates/ai/src/tools/asset_classification.rs)
- [crates/ai/src/tools/cash_balances.rs](crates/ai/src/tools/cash_balances.rs)
- [crates/ai/src/tools/constants.rs](crates/ai/src/tools/constants.rs)
- [crates/ai/src/tools/holdings.rs](crates/ai/src/tools/holdings.rs)
- [crates/ai/src/tools/import_csv.rs](crates/ai/src/tools/import_csv.rs)
- [crates/ai/src/tools/mod.rs](crates/ai/src/tools/mod.rs)
- [crates/ai/src/tools/performance.rs](crates/ai/src/tools/performance.rs)
- [crates/ai/src/tools/record_activities.rs](crates/ai/src/tools/record_activities.rs)
- [crates/ai/src/tools/record_activity.rs](crates/ai/src/tools/record_activity.rs)
- [crates/ai/src/tools/valuation.rs](crates/ai/src/tools/valuation.rs)
- [crates/ai/src/types.rs](crates/ai/src/types.rs)
- [crates/ai/tests/allowlist.rs](crates/ai/tests/allowlist.rs)
- [crates/ai/tests/snapshots/tool_schemas__snapshot_prepare_asset_classification.snap](crates/ai/tests/snapshots/tool_schemas__snapshot_prepare_asset_classification.snap)
- [crates/ai/tests/system_prompt.rs](crates/ai/tests/system_prompt.rs)
- [crates/core/src/activities/mod.rs](crates/core/src/activities/mod.rs)
- [crates/core/src/activities/transfer_pairs.rs](crates/core/src/activities/transfer_pairs.rs)
- [crates/core/src/fx/currency.rs](crates/core/src/fx/currency.rs)
- [crates/storage-sqlite/src/portfolio/valuation/model.rs](crates/storage-sqlite/src/portfolio/valuation/model.rs)

</details>



The `wealthfolio-ai` crate provides a conversational interface for portfolio management, leveraging Large Language Models (LLMs) to perform data analysis, transaction recording, and CSV mapping. The system is built on a tool-calling architecture where the AI acts as an agent capable of querying the user's local financial data and proposing state mutations.

## Architecture Overview

The AI backend is decoupled from specific LLM providers using the `rig-core` library. It defines a unified `AiEnvironment` trait that allows the same AI logic to run in different host environments (Tauri desktop vs. Axum server).

### Natural Language to Code Entity Mapping

The following diagram illustrates how natural language requests are routed through the AI system to specific Rust code entities.

**Diagram: AI Command Routing**
```mermaid
graph TD
    User["User Message"] --> ChatService["ChatService (crates/ai/src/chat/mod.rs)"]
    ChatService --> Provider["LLM Provider (OpenAI/Anthropic/Ollama)"]
    Provider -- "Tool Call" --> ToolSet["ToolSet (crates/ai/src/tools/mod.rs)"]
    
    subgraph Tools ["Code Entity Space: Tools"]
        ToolSet --> GetHoldingsTool["GetHoldingsTool (src/tools/holdings.rs)"]
        ToolSet --> RecordActivityTool["RecordActivityTool (src/tools/record_activity.rs)"]
        ToolSet --> ImportCsvTool["ImportCsvTool (src/tools/import_csv.rs)"]
        ToolSet --> ProposeCategoriesTool["ProposeCategoriesTool (src/tools/propose_categories.rs)"]
    end

    GetHoldingsTool --> HoldingsService["HoldingsService (wealthfolio-core)"]
    RecordActivityTool --> AssetService["AssetService (wealthfolio-core)"]
    ImportCsvTool --> ActivityService["ActivityService (wealthfolio-core)"]
```
Sources: [crates/ai/src/chat/mod.rs:1-50](), [crates/ai/src/tools/mod.rs:68-115](), [crates/ai/src/tools/holdings.rs:74-85]().

## Provider Registry & Configuration

Wealthfolio supports multiple AI providers (Ollama, OpenAI, Anthropic, Groq, Google Gemini) defined in a central catalog.

- **`ai_providers.json`**: The source of truth for provider capabilities, default models, and UI connection fields [crates/ai/src/ai_providers.json:1-250]().
- **`AiProviderService`**: Merges the static catalog with user-defined settings (API keys, custom URLs) stored in the database [crates/ai/src/provider_service.rs:59-80]().
- **Secrets**: API keys are stored securely using the `SecretStore` and are never exposed to the frontend [crates/ai/src/provider_service.rs:146-154]().

### Model Capabilities
Providers are categorized by their ability to support `tools`, `thinking` (reasoning models like DeepSeek-R1), and `vision` [crates/ai/src/ai_providers.json:24-39]().

## Tool System

Tools are the primary way the AI interacts with the Wealthfolio core. Each tool implements the `rig::tool::Tool` trait.

### Key Tools & Implementations

| Tool Name | Purpose | Implementation File |
| :--- | :--- | :--- |
| `get_holdings` | Fetches current positions, gains, and weights. | [crates/ai/src/tools/holdings.rs]() |
| `record_activity` | Drafts a single transaction from natural language. | [crates/ai/src/tools/record_activity.rs]() |
| `import_csv` | Infers mapping for unknown CSV formats. | [crates/ai/src/tools/import_csv.rs]() |
| `propose_categories` | Suggests categories for spending transactions. | [crates/ai/src/tools/propose_categories.rs]() |
| `get_performance` | Calculates TWR/IRR for the requested period. | [crates/ai/src/tools/performance.rs]() |

### The CSV Import Tool Flow
The `ImportCsvTool` is unique because it does not mutate state directly. It performs "Mapping Inference" [crates/ai/src/tools/import_csv.rs:1-15]().

**Diagram: CSV Mapping Inference Flow**
```mermaid
sequenceDiagram
    participant LLM as LLM Agent
    participant Tool as ImportCsvTool
    participant Core as ActivityService (wealthfolio-core)
    participant UI as ChatImportToolUI (Frontend)

    LLM->>Tool: call(csv_content, account_id)
    Tool->>Core: parse_csv(content)
    Core-->>Tool: headers, sample_rows
    Tool->>Tool: Infer FieldMappings (LLM logic)
    Tool-->>LLM: MappingData (JSON)
    LLM-->>UI: Display Review Widget
    UI->>Core: import_activities(final_mapping)
```
Sources: [crates/ai/src/tools/import_csv.rs:107-152](), [apps/frontend/src/features/ai-assistant/hooks/use-chat-import-session.ts:1-30]().

## System Prompt & Guardrails

The `system_prompt.txt` defines the persona and operational constraints of "Wealthfolio AI" [crates/ai/src/system_prompt.txt:1-10]().

- **Investigate Before Answering**: The agent is instructed to call data tools before answering any portfolio questions to avoid hallucinating stale data [crates/ai/src/system_prompt.txt:28-33]().
- **Confirmation Utterances**: For tools that mutate state (e.g., `record_activity`), the agent must state its intent in a short sentence before the widget appears [crates/ai/src/system_prompt.txt:34-40]().
- **Uncertainty**: If a tool returns no data, the agent must say "I don't have that information" rather than speculating [crates/ai/src/system_prompt.txt:31-33]().

## AI Environment Abstraction

To support both local-first (Tauri) and self-hosted (Server) deployments, the AI system uses an environment trait.

- **`AiEnvironment`**: A trait providing access to `AccountService`, `HoldingsService`, `AssetService`, etc [crates/ai/src/env/mod.rs]().
- **`TauriAiEnvironment`**: Implements the trait by wrapping the Tauri application state [apps/tauri/src/context/ai_environment.rs]().
- **`ServerAiEnvironment`**: Implements the trait for the Axum web server [apps/server/src/ai_environment.rs]().
- **`MockEnvironment`**: Used for unit tests and the live evaluation framework [crates/ai/src/env/test_env.rs:1-10]().

## Live Evaluation Framework

Wealthfolio includes a specialized `eval` binary to measure LLM performance against real-world scenarios.

- **Test Cases**: Defined in `.toml` files (e.g., `asset_classification.toml`, `safety.toml`), specifying a prompt and expected tool calls [crates/ai/src/live_evals/runner.rs:1-15]().
- **Assertions**: The framework asserts that the correct tools were called with specific arguments [crates/ai/src/live_evals/runner.rs:80-100]().
- **Mocking**: Evals run against `MockEnvironment`, allowing for deterministic testing of agent behavior without a database [crates/ai/src/live_evals/runner.rs:150-165]().

Sources: [crates/ai/src/live_evals/runner.rs:41-68](), [crates/ai/src/env/test_env.rs:91-110]().

---

# Page: AI Frontend: Chat Shell & Tool UIs

# AI Frontend: Chat Shell & Tool UIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/components/page/swipable-page.tsx](apps/frontend/src/components/page/swipable-page.tsx)
- [apps/frontend/src/components/page/swipable-routes-page.tsx](apps/frontend/src/components/page/swipable-routes-page.tsx)
- [apps/frontend/src/features/ai-assistant/components/attachment.tsx](apps/frontend/src/features/ai-assistant/components/attachment.tsx)
- [apps/frontend/src/features/ai-assistant/components/chat-shell.tsx](apps/frontend/src/features/ai-assistant/components/chat-shell.tsx)
- [apps/frontend/src/features/ai-assistant/components/provider-settings-card.tsx](apps/frontend/src/features/ai-assistant/components/provider-settings-card.tsx)
- [apps/frontend/src/features/ai-assistant/components/thread.tsx](apps/frontend/src/features/ai-assistant/components/thread.tsx)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/accounts-tool-ui.tsx](apps/frontend/src/features/ai-assistant/components/tool-uis/accounts-tool-ui.tsx)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/activities-tool-ui.tsx](apps/frontend/src/features/ai-assistant/components/tool-uis/activities-tool-ui.tsx)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/allocation-tool-ui.tsx](apps/frontend/src/features/ai-assistant/components/tool-uis/allocation-tool-ui.tsx)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/asset-classification-tool-ui.test.tsx](apps/frontend/src/features/ai-assistant/components/tool-uis/asset-classification-tool-ui.test.tsx)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/asset-classification-tool-ui.tsx](apps/frontend/src/features/ai-assistant/components/tool-uis/asset-classification-tool-ui.tsx)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/asset-classification-tool-utils.test.ts](apps/frontend/src/features/ai-assistant/components/tool-uis/asset-classification-tool-utils.test.ts)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/asset-classification-tool-utils.ts](apps/frontend/src/features/ai-assistant/components/tool-uis/asset-classification-tool-utils.ts)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/asset-taxonomy-read-tool-uis.tsx](apps/frontend/src/features/ai-assistant/components/tool-uis/asset-taxonomy-read-tool-uis.tsx)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/goals-tool-ui.tsx](apps/frontend/src/features/ai-assistant/components/tool-uis/goals-tool-ui.tsx)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/holdings-tool-ui.tsx](apps/frontend/src/features/ai-assistant/components/tool-uis/holdings-tool-ui.tsx)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/income-tool-ui.tsx](apps/frontend/src/features/ai-assistant/components/tool-uis/income-tool-ui.tsx)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/index.ts](apps/frontend/src/features/ai-assistant/components/tool-uis/index.ts)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/performance-tool-ui.tsx](apps/frontend/src/features/ai-assistant/components/tool-uis/performance-tool-ui.tsx)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/record-activities-tool-ui.tsx](apps/frontend/src/features/ai-assistant/components/tool-uis/record-activities-tool-ui.tsx)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/record-activity-tool-ui.tsx](apps/frontend/src/features/ai-assistant/components/tool-uis/record-activity-tool-ui.tsx)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/shared/compact-tool-card.tsx](apps/frontend/src/features/ai-assistant/components/tool-uis/shared/compact-tool-card.tsx)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/shared/index.ts](apps/frontend/src/features/ai-assistant/components/tool-uis/shared/index.ts)
- [apps/frontend/src/features/ai-assistant/components/tool-uis/valuation-tool-ui.tsx](apps/frontend/src/features/ai-assistant/components/tool-uis/valuation-tool-ui.tsx)
- [apps/frontend/src/features/ai-assistant/hooks/use-chat-runtime.ts](apps/frontend/src/features/ai-assistant/hooks/use-chat-runtime.ts)
- [apps/frontend/src/features/ai-assistant/types.ts](apps/frontend/src/features/ai-assistant/types.ts)
- [apps/frontend/src/pages/asset/asset-lots-table.tsx](apps/frontend/src/pages/asset/asset-lots-table.tsx)
- [apps/frontend/src/pages/asset/asset-profile-page.tsx](apps/frontend/src/pages/asset/asset-profile-page.tsx)
- [apps/frontend/src/pages/dashboard/dashboard-content.tsx](apps/frontend/src/pages/dashboard/dashboard-content.tsx)
- [apps/frontend/src/pages/dashboard/portfolio-page.tsx](apps/frontend/src/pages/dashboard/portfolio-page.tsx)
- [apps/frontend/src/pages/net-worth/net-worth-chart.tsx](apps/frontend/src/pages/net-worth/net-worth-chart.tsx)
- [apps/frontend/src/pages/net-worth/net-worth-content.tsx](apps/frontend/src/pages/net-worth/net-worth-content.tsx)
- [apps/frontend/src/pages/settings/settings-layout.tsx](apps/frontend/src/pages/settings/settings-layout.tsx)
- [packages/ui/src/components/ui/button-variants.ts](packages/ui/src/components/ui/button-variants.ts)
- [packages/ui/src/components/ui/date-picker-input.tsx](packages/ui/src/components/ui/date-picker-input.tsx)
- [packages/ui/src/components/ui/form.tsx](packages/ui/src/components/ui/form.tsx)
- [packages/ui/src/components/ui/input.tsx](packages/ui/src/components/ui/input.tsx)
- [packages/ui/src/components/ui/sheet.tsx](packages/ui/src/components/ui/sheet.tsx)
- [packages/ui/src/styles.css](packages/ui/src/styles.css)

</details>



The AI Frontend provides a conversational interface for interacting with financial data. It is built on top of the `@assistant-ui/react` framework and integrates with the Wealthfolio AI streaming API. The system supports multi-model selection, interleaved text and tool rendering, and specialized UI components for financial operations.

## Chat Architecture Overview

The frontend AI system follows a decoupled architecture where the UI components interact with a "Runtime" that manages message state, streaming deltas, and tool execution lifecycle.

### Data Flow: Natural Language to Tool UI

The following diagram illustrates how a user prompt moves from the UI through the streaming backend and results in a specialized Tool UI component.

```mermaid
graph TD
    User["User Prompt"] --> CS["ChatShell [apps/frontend/src/features/ai-assistant/components/chat-shell.tsx]"]
    CS --> UCR["useChatRuntime [apps/frontend/src/features/ai-assistant/hooks/use-chat-runtime.ts]"]
    UCR --> API["streamChatResponse [apps/frontend/src/features/ai-assistant/api.ts]"]
    API -- "SSE Stream" --> UCR
    UCR -- "toolCall Event" --> T["Thread [apps/frontend/src/features/ai-assistant/components/thread.tsx]"]
    T -- "Lookup Registry" --> TR["Tool UI Registry [apps/frontend/src/features/ai-assistant/components/tool-uis/index.ts]"]
    TR --> HTU["HoldingsToolUI [apps/frontend/src/features/ai-assistant/components/tool-uis/holdings-tool-ui.tsx]"]
    HTU -- "Render" --> CS
```

**Sources:** [apps/frontend/src/features/ai-assistant/components/chat-shell.tsx:198-230](), [apps/frontend/src/features/ai-assistant/hooks/use-chat-runtime.ts:5-20](), [apps/frontend/src/features/ai-assistant/components/thread.tsx:27-68]()

## Core Components

### ChatShell
The `ChatShell` is the top-level container for the AI assistant. It manages the layout, including the sidebar for thread history and the main conversation area.

*   **Sidebar Management**: Handles collapsed/expanded states for the thread list [apps/frontend/src/features/ai-assistant/components/chat-shell.tsx:75-118]().
*   **Provider/Model Selection**: Integrates `ProviderPicker` and `ModelPicker` to allow users to switch between configured AI backends (e.g., OpenAI, Anthropic, Ollama) [apps/frontend/src/features/ai-assistant/components/chat-shell.tsx:123-147]().
*   **Initial Prompt Handling**: Uses `InitialPromptSender` to auto-send prompts passed via navigation state (e.g., from Spending Insights) [apps/frontend/src/features/ai-assistant/components/chat-shell.tsx:181-196]().

### Thread & Rendering
The `Thread` component handles the rendering of message history using `@assistant-ui/react` primitives.

*   **Streaming Deltas**: Supports `textDelta` and `reasoningDelta` (thinking) events [apps/frontend/src/features/ai-assistant/types.ts:221-241]().
*   **Reasoning Groups**: Displays "thinking" blocks for models that support reasoning, such as DeepSeek or Claude [apps/frontend/src/features/ai-assistant/components/thread.tsx:21-21]().
*   **Error Boundaries**: Uses `ErrorPrimitive` to catch and format API or provider errors with actionable guidance [apps/frontend/src/features/ai-assistant/hooks/use-chat-runtime.ts:92-147]().

**Sources:** [apps/frontend/src/features/ai-assistant/components/chat-shell.tsx:43-147](), [apps/frontend/src/features/ai-assistant/components/thread.tsx:27-68](), [apps/frontend/src/features/ai-assistant/hooks/use-chat-runtime.ts:89-147]()

## The useChatRuntime Hook

This hook acts as the adapter between Wealthfolio's SQLite-backed thread storage and the `assistant-ui` runtime.

| Functionality | Implementation Detail |
| :--- | :--- |
| **Persistence** | Uses `useExternalStoreRuntime` to sync messages with the local database [apps/frontend/src/features/ai-assistant/hooks/use-chat-runtime.ts:9-16](). |
| **Streaming** | Adapts SSE events (system, textDelta, toolCall, toolResult) into runtime state [apps/frontend/src/features/ai-assistant/hooks/use-chat-runtime.ts:199-256](). |
| **Title Generation** | Automatically derives thread titles from the first user message [apps/frontend/src/features/ai-assistant/hooks/use-chat-runtime.ts:28-38](). |
| **Error Mapping** | Maps HTTP/Provider errors (401, 429, 500) to user-friendly Markdown messages [apps/frontend/src/features/ai-assistant/hooks/use-chat-runtime.ts:92-147](). |

**Sources:** [apps/frontend/src/features/ai-assistant/hooks/use-chat-runtime.ts:1-150]()

## Tool UI Registry

Tool UIs are specialized React components that render the structured output of AI tool calls. They are registered via `makeAssistantToolUI`.

### Key Tool UIs

| Tool UI | Purpose | Key Code Entity |
| :--- | :--- | :--- |
| **Holdings** | Renders current positions and values. | `HoldingsToolUI` |
| **Performance** | Displays returns and performance metrics. | `PerformanceToolUI` |
| **Record Activity** | Provides a draft form for confirming new transactions. | `RecordActivityToolUI` |
| **Import CSV** | Handles file mapping and ingestion. | `ImportCsvToolUI` |
| **Asset Classification** | Displays and allows editing of asset taxonomies. | `AssetClassificationToolUI` |

### RecordActivityToolUI Implementation
The `RecordActivityToolUI` is a complex interactive tool. It doesn't just display data; it allows the user to validate and submit a transaction suggested by the AI.

1.  **Normalization**: It parses the AI's suggested arguments into a `ActivityDraft` [apps/frontend/src/features/ai-assistant/components/tool-uis/record-activity-tool-ui.tsx:207-230]().
2.  **Validation**: It checks for missing fields (account, date, amount) and displays warnings [apps/frontend/src/features/ai-assistant/components/tool-uis/record-activity-tool-ui.tsx:62-71]().
3.  **Submission**: It uses `useActivityMutations` to commit the transaction to the database once the user clicks "Confirm" [apps/frontend/src/features/ai-assistant/components/tool-uis/record-activity-tool-ui.tsx:21-22]().

**Sources:** [apps/frontend/src/features/ai-assistant/components/chat-shell.tsx:20-38](), [apps/frontend/src/features/ai-assistant/components/tool-uis/record-activity-tool-ui.tsx:28-104]()

## AI Provider Settings

The `ProviderSettingsCard` manages the configuration for individual AI backends.

*   **API Key Management**: Secure storage and retrieval of keys using the adapter layer [apps/frontend/src/features/ai-assistant/components/provider-settings-card.tsx:128-130]().
*   **Model Fetching**: Supports dynamic fetching of available models from the provider (e.g., listing local models in Ollama) [apps/frontend/src/features/ai-assistant/components/provider-settings-card.tsx:163-175]().
*   **Data Access Scoping**: Allows users to toggle specific tool groups (Accounts, Transactions, Performance) to control what data the AI can see [apps/frontend/src/features/ai-assistant/components/provider-settings-card.tsx:66-116]().

```mermaid
classDiagram
    class ProviderSettingsCard {
        +MergedProvider provider
        +onSaveApiKey(string)
        +onToolsAllowlistChange(string[])
        +onTuningOverridesChange(overrides)
    }
    class DATA_ACCESS_OPTIONS {
        +toolIds: string[]
        +label: string
    }
    ProviderSettingsCard --> DATA_ACCESS_OPTIONS : renders toggles for
```

**Sources:** [apps/frontend/src/features/ai-assistant/components/provider-settings-card.tsx:36-62](), [apps/frontend/src/features/ai-assistant/components/provider-settings-card.tsx:66-116]()

---

# Page: Goals & Financial Planning

# Goals & Financial Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/features/goals/retirement-planner/lib/plan-adapter.ts](apps/frontend/src/features/goals/retirement-planner/lib/plan-adapter.ts)
- [apps/frontend/src/features/goals/retirement-planner/types.ts](apps/frontend/src/features/goals/retirement-planner/types.ts)
- [apps/server/src/api/goals.rs](apps/server/src/api/goals.rs)
- [apps/tauri/src/commands/fire.rs](apps/tauri/src/commands/fire.rs)
- [crates/core/src/goals/goals_service.rs](crates/core/src/goals/goals_service.rs)
- [crates/core/src/planning/retirement/analysis.rs](crates/core/src/planning/retirement/analysis.rs)
- [crates/core/src/planning/retirement/dto.rs](crates/core/src/planning/retirement/dto.rs)
- [crates/core/src/planning/retirement/engine.rs](crates/core/src/planning/retirement/engine.rs)
- [crates/core/src/planning/retirement/model.rs](crates/core/src/planning/retirement/model.rs)
- [crates/core/src/planning/retirement/withdrawal.rs](crates/core/src/planning/retirement/withdrawal.rs)

</details>



The Goals and Financial Planning system provides a framework for defining long-term financial objectives and simulating the trajectory of a portfolio against those objectives. It bridges current portfolio valuations with future projections using deterministic and stochastic modeling.

## System Overview

The system is centered around the `Goal` entity, which represents a financial target. Goals are categorized primarily into "Save-Up" goals (fixed targets) and "Retirement" goals (complex cash-flow projections). The `GoalService` orchestrates the lifecycle of these goals, from creation and funding to progress tracking and simulation.

### Goal Architecture

The following diagram illustrates the relationship between the goal management services and the underlying planning engines.

**Goal Management & Planning Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserGoal["User Financial Goal"]
        Plan["Retirement/Save-Up Plan"]
        Progress["Goal Progress Tracking"]
    end

    subgraph "Code Entity Space"
        GS["GoalsService [crates/core/src/goals/goals_service.rs]"]
        GR["GoalRepositoryTrait"]
        RE["Retirement Engine [crates/core/src/planning/retirement/engine.rs]"]
        SU["SaveUp Engine [crates/core/src/planning/mod.rs]"]
        GM["Goal Model [crates/core/src/goals/goals_model.rs]"]
    end

    UserGoal --> GS
    GS --> GM
    GS --> GR
    Plan --> RE
    Plan --> SU
    GS -- "computes overview" --> RE
    GS -- "computes overview" --> SU
```
Sources: [crates/core/src/goals/goals_service.rs:1-20](), [crates/core/src/planning/retirement/engine.rs:1-15]()

## Goal Lifecycle & Funding

Goals progress through several lifecycle stages: `active`, `achieved`, and `archived` [crates/core/src/goals/goals_service.rs:19-21](). 

Funding is managed through `GoalFundingRule` entities, which map a percentage of specific accounts to a goal [crates/core/src/goals/goals_model.rs:3-6](). The `GoalService` ensures that accounts are not over-allocated across multiple goals by validating that the sum of `share_percent` for any account does not exceed 100% [crates/core/src/goals/goals_service.rs:158-186]().

### Key Functions
| Function | Description |
| :--- | :--- |
| `refresh_goal_summary` | Recalculates the current value and health of a goal based on latest account valuations [crates/core/src/goals/goals_service.rs:94-108](). |
| `compute_goal_value_from_shares` | Aggregates values from multiple accounts based on defined funding rules [crates/core/src/goals/goals_service.rs:37-54](). |
| `validate_goal_funding_capacity` | Prevents over-allocation of accounts to multiple goals [crates/core/src/goals/goals_service.rs:158-186](). |

Sources: [crates/core/src/goals/goals_service.rs:37-186]()

## Save-Up Goals

Save-up goals are designed for specific purchase targets (e.g., a house down payment or a vehicle). These goals use a deterministic calculation to determine if the user is on track based on their current savings, monthly contributions, and expected returns.

For implementation details on progress calculation and the configuration UI, see **[Goals Service & Save-Up Goals (#10.1)]**.

Sources: [crates/core/src/planning/mod.rs:12-23]()

## Retirement Planning & FIRE

The retirement planner is a sophisticated engine capable of projecting portfolio survival over long horizons. It supports:
*   **Monte Carlo Simulations**: Running thousands of iterations with randomized returns and inflation to determine a "Success Rate" [crates/core/src/planning/retirement/analysis.rs:16-39]().
*   **Tax-Aware Withdrawals**: Simulating withdrawals across Taxable, Tax-Deferred, and Tax-Free buckets while accounting for early withdrawal penalties [crates/core/src/planning/retirement/withdrawal.rs:107-170]().
*   **Glide Paths**: Automatically shifting asset allocation (and expected returns/volatility) as the user approaches the planning horizon [crates/core/src/planning/retirement/engine.rs:83-119]().

**Retirement Calculation Logic**
```mermaid
graph LR
    subgraph "Input Data"
        RP["RetirementPlan [crates/core/src/planning/retirement/model.rs]"]
        VM["ValuationMap"]
    end

    subgraph "Processing [crates/core/src/planning/retirement/analysis.rs]"
        MC["run_monte_carlo_with_mode"]
        ST["run_stress_tests"]
        SA["run_scenario_analysis"]
    end

    subgraph "Output [crates/core/src/planning/retirement/dto.rs]"
        FP["FireProjection"]
        MCR["MonteCarloResult"]
    end

    RP --> MC
    VM --> MC
    MC --> MCR
    RP --> ST
    ST --> FP
```
Sources: [crates/core/src/planning/retirement/analysis.rs:16-40](), [crates/core/src/planning/retirement/dto.rs:46-96]()

For details on withdrawal strategies, the Risk Lab, and the FIRE calculator, see **[Retirement Planner & FIRE Calculator (#10.2)]**.

## Integration with Services

The goals system integrates with several other core modules to provide accurate data:
*   **ValuationService**: Provides the latest market values for accounts linked to goals [apps/server/src/api/goals.rs:183-201]().
*   **AccountService**: Identifies eligible accounts for goal funding [crates/core/src/goals/goals_service.rs:70-84]().
*   **Market Data**: Feeds the valuations that determine current goal progress.

Sources: [apps/server/src/api/goals.rs:183-201](), [crates/core/src/goals/goals_service.rs:1-15]()

---

# Page: Goals Service & Save-Up Goals

# Goals Service & Save-Up Goals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/adapters/shared/health.ts](apps/frontend/src/adapters/shared/health.ts)
- [apps/frontend/src/features/goals/components/goal-lever-constants.ts](apps/frontend/src/features/goals/components/goal-lever-constants.ts)
- [apps/frontend/src/features/goals/components/goal-lever-row.tsx](apps/frontend/src/features/goals/components/goal-lever-row.tsx)
- [apps/frontend/src/features/goals/pages/goal-new-page.tsx](apps/frontend/src/features/goals/pages/goal-new-page.tsx)
- [apps/frontend/src/features/goals/retirement-planner/components/sidebar-configurator.tsx](apps/frontend/src/features/goals/retirement-planner/components/sidebar-configurator.tsx)
- [apps/frontend/src/features/goals/retirement-planner/lib/plan-adapter.ts](apps/frontend/src/features/goals/retirement-planner/lib/plan-adapter.ts)
- [apps/frontend/src/features/goals/retirement-planner/types.ts](apps/frontend/src/features/goals/retirement-planner/types.ts)
- [apps/frontend/src/features/goals/save-up/components/save-up-detail.tsx](apps/frontend/src/features/goals/save-up/components/save-up-detail.tsx)
- [apps/frontend/src/lib/utils.timezone.test.ts](apps/frontend/src/lib/utils.timezone.test.ts)
- [apps/frontend/src/pages/health/components/issue-detail-sheet.test.tsx](apps/frontend/src/pages/health/components/issue-detail-sheet.test.tsx)
- [apps/server/src/api/goals.rs](apps/server/src/api/goals.rs)
- [apps/tauri/src/commands/fire.rs](apps/tauri/src/commands/fire.rs)
- [apps/tauri/src/commands/goal.rs](apps/tauri/src/commands/goal.rs)
- [crates/core/src/goals/goals_service.rs](crates/core/src/goals/goals_service.rs)
- [crates/core/src/planning/retirement/analysis.rs](crates/core/src/planning/retirement/analysis.rs)
- [crates/core/src/planning/retirement/dto.rs](crates/core/src/planning/retirement/dto.rs)
- [crates/core/src/planning/retirement/engine.rs](crates/core/src/planning/retirement/engine.rs)
- [crates/core/src/planning/retirement/model.rs](crates/core/src/planning/retirement/model.rs)
- [crates/core/src/planning/retirement/withdrawal.rs](crates/core/src/planning/retirement/withdrawal.rs)
- [crates/storage-sqlite/migrations/2026-03-30-000001_goals_and_retirement_planning/up.sql](crates/storage-sqlite/migrations/2026-03-30-000001_goals_and_retirement_planning/up.sql)
- [crates/storage-sqlite/src/goals/mod.rs](crates/storage-sqlite/src/goals/mod.rs)
- [crates/storage-sqlite/src/goals/model.rs](crates/storage-sqlite/src/goals/model.rs)
- [crates/storage-sqlite/src/goals/repository.rs](crates/storage-sqlite/src/goals/repository.rs)
- [packages/ui/src/lib/utils.ts](packages/ui/src/lib/utils.ts)

</details>



The Goals system provides a framework for financial planning, tracking, and projection. It is built around a unified `GoalsService` that manages the lifecycle of various goal types (e.g., "Save-Up" and "Retirement") and calculates progress based on real-time portfolio valuations.

## Goals Service Architecture

The `GoalServiceTrait` and its implementation in `GoalsService` serve as the central orchestrator for goal management. It interacts with the `GoalRepositoryTrait` for persistence and the `AccountService` to resolve account valuations for funding calculations.

### Goal Lifecycle
Goals transition through three primary lifecycle states:
*   **Active**: The goal is currently being tracked and projected [crates/core/src/goals/goals_service.rs:19]().
*   **Achieved**: The goal target has been met. For achieved goals, the system preserves the final valuation snapshot [crates/core/src/goals/goals_service.rs:20,99-108]().
*   **Archived**: The goal is no longer active but is kept for historical reference [crates/core/src/goals/goals_service.rs:21]().

### Data Flow: Valuation & Summary Refresh
Goal progress is not static; it is recalculated when funding rules or underlying account valuations change.

**Natural Language to Code Entity Space: Goal Refresh Pipeline**

```mermaid
graph TD
    subgraph "Frontend Space"
        UI["SaveUpDetailPage"] -- "savePlanMutation" --> Hooks["useGoalPlanMutations"]
    end

    subgraph "IPC / REST Layer"
        Hooks -- "invoke('save_goal_plan')" --> Cmd["save_goal_plan (Rust Command)"]
    end

    subgraph "Core Service Space"
        Cmd -- "1. save_goal_plan()" --> GS["GoalsService"]
        Cmd -- "2. build_valuation_map()" --> VS["ValuationService"]
        Cmd -- "3. refresh_goal_summary()" --> GS
        GS -- "compute_goal_value_from_shares()" --> Calc["Valuation Logic"]
        GS -- "update_goal_summary()" --> Repo["GoalRepository"]
    end

    subgraph "Storage Space"
        Repo -- "UPDATE goals" --> DB[("SQLite")]
    end
```
Sources: [apps/frontend/src/features/goals/save-up/components/save-up-detail.tsx:90](), [apps/tauri/src/commands/goal.rs:118-135](), [crates/core/src/goals/goals_service.rs:94-108](), [apps/server/src/api/goals.rs:107-122]()

## Save-Up Goals

Save-up goals focus on accumulating a specific nominal amount by a target date.

### Implementation Details
The `SaveUpDetailPage` manages the interactive projection UI. It uses a debounced preview pattern to provide real-time feedback as users adjust "levers" (monthly contributions, expected returns) without immediately persisting changes [apps/frontend/src/features/goals/save-up/components/save-up-detail.tsx:134-155]().

**Key Functions:**
*   `compute_save_up_overview`: Calculates the trajectory, including optimistic and pessimistic ranges based on volatility [crates/core/src/goals/goals_service.rs:226-237]().
*   `parseSaveUpSettings`: Deserializes the JSON blob stored in the `goal_plans` table into a typed `SaveUpPlanSettings` object [apps/frontend/src/features/goals/save-up/components/save-up-detail.tsx:45-68]().

### Goal Funding Rules
Goals are funded by "shares" of accounts. A `GoalFundingRule` defines what percentage of a specific account's total value is allocated to a goal [crates/core/src/goals/goals_service.rs:37-54]().
*   **Validation**: The service ensures that the sum of shares for a single account across all active goals does not exceed 100% [crates/core/src/goals/goals_service.rs:158-186]().
*   **Tax Buckets**: Rules can specify tax buckets (`taxable`, `tax_deferred`, `tax_free`) which are critical for retirement withdrawal simulations [crates/core/src/goals/goals_service.rs:199-208]().

Sources: [crates/core/src/goals/goals_service.rs:37-54](), [apps/frontend/src/features/goals/save-up/components/save-up-detail.tsx:45-68](), [crates/core/src/goals/goals_service.rs:158-186]()

## UI Components & Levers

The system uses a standardized "Lever" UI to handle financial inputs with sliders and text overrides.

### GoalLeverRow
The `GoalLeverRow` component provides a synchronized input mechanism:
*   **Dual-Binding**: A slider for rapid adjustment and a `MoneyInput` or text input for precision [apps/frontend/src/features/goals/components/goal-lever-row.tsx:115-186]().
*   **Dynamic Scaling**: The `sliderMaxFor` and `rateSliderMaxFor` utilities calculate sensible slider bounds based on the current value to prevent the slider from becoming unusable for very large or small targets [apps/frontend/src/features/goals/components/goal-lever-row.tsx:7-25]().
*   **Draft State**: To prevent the UI from "snapping" during typing, the component maintains a local `moneyDraftValue` that only commits to the parent state on blur or Enter [apps/frontend/src/features/goals/components/goal-lever-row.tsx:70-88]().

**Natural Language to Code Entity Space: Lever Component Interaction**

```mermaid
graph LR
    subgraph "UI Layer"
        A["GoalLeverRow"] -- "onValueChange" --> B["moneyDraftValue (Local State)"]
        B -- "onBlur / Enter" --> C["commitMoneyDraftValue"]
        C -- "onChange(next)" --> D["Parent State (e.g. SaveUpDetailPage)"]
    end

    subgraph "Validation & Constraints"
        D -- "preview_save_up_overview" --> E["Rust Core Validator"]
        E -- "Error if > 1T" --> D
    end
```
Sources: [apps/frontend/src/features/goals/components/goal-lever-row.tsx:70-88](), [apps/frontend/src/features/goals/save-up/components/save-up-detail.tsx:32-34](), [apps/frontend/src/features/goals/components/goal-lever-row.tsx:7-25]()

### SaveUpDetail Components
*   **SaveUpProjectionCard**: Renders the `trajectory` data using the `Recharts` library, showing the nominal path alongside `optimistic` and `pessimistic` ranges [apps/frontend/src/features/goals/save-up/components/save-up-detail.tsx:165-176]().
*   **SavingsMilestonesCard**: Generates a list of time-based milestones (e.g., "50% reached in 2 years") based on the projected trajectory [apps/frontend/src/features/goals/save-up/components/save-up-detail.tsx:29]().

## Technical Constraints & Validation
The system enforces hard caps on planning inputs to ensure calculation stability:
*   **Save-Up Target**: Max 1 Trillion [apps/frontend/src/features/goals/save-up/components/save-up-detail.tsx:32]().
*   **Annual Return**: Max 50% [apps/frontend/src/features/goals/save-up/components/save-up-detail.tsx:34]().
*   **Retirement Volatility**: Max 100% [apps/frontend/src/features/goals/retirement-planner/components/sidebar-configurator.tsx:57]().

Sources: [apps/frontend/src/features/goals/save-up/components/save-up-detail.tsx:31-35](), [apps/frontend/src/features/goals/retirement-planner/components/sidebar-configurator.tsx:53-59]()

---

# Page: Retirement Planner & FIRE Calculator

# Retirement Planner & FIRE Calculator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/adapters/tauri/fire-planner.ts](apps/frontend/src/adapters/tauri/fire-planner.ts)
- [apps/frontend/src/adapters/tauri/index.ts](apps/frontend/src/adapters/tauri/index.ts)
- [apps/frontend/src/adapters/types.ts](apps/frontend/src/adapters/types.ts)
- [apps/frontend/src/adapters/web/fire-planner.ts](apps/frontend/src/adapters/web/fire-planner.ts)
- [apps/frontend/src/features/devices-sync/services/sync-service.ts](apps/frontend/src/features/devices-sync/services/sync-service.ts)
- [apps/frontend/src/features/goals/retirement-planner/hooks/use-portfolio.ts](apps/frontend/src/features/goals/retirement-planner/hooks/use-portfolio.ts)
- [apps/frontend/src/features/goals/retirement-planner/lib/dashboard-math.test.ts](apps/frontend/src/features/goals/retirement-planner/lib/dashboard-math.test.ts)
- [apps/frontend/src/features/goals/retirement-planner/lib/dashboard-math.ts](apps/frontend/src/features/goals/retirement-planner/lib/dashboard-math.ts)
- [apps/frontend/src/features/goals/retirement-planner/lib/plan-adapter.test.ts](apps/frontend/src/features/goals/retirement-planner/lib/plan-adapter.test.ts)
- [apps/frontend/src/features/goals/retirement-planner/lib/plan-adapter.ts](apps/frontend/src/features/goals/retirement-planner/lib/plan-adapter.ts)
- [apps/frontend/src/features/goals/retirement-planner/pages/dashboard-page.tsx](apps/frontend/src/features/goals/retirement-planner/pages/dashboard-page.tsx)
- [apps/frontend/src/features/goals/retirement-planner/pages/guide-page.tsx](apps/frontend/src/features/goals/retirement-planner/pages/guide-page.tsx)
- [apps/frontend/src/features/goals/retirement-planner/pages/risk-lab-page.tsx](apps/frontend/src/features/goals/retirement-planner/pages/risk-lab-page.tsx)
- [apps/frontend/src/features/goals/retirement-planner/types.ts](apps/frontend/src/features/goals/retirement-planner/types.ts)
- [apps/frontend/tsconfig.json](apps/frontend/tsconfig.json)
- [apps/server/Cargo.toml](apps/server/Cargo.toml)
- [apps/server/src/api.rs](apps/server/src/api.rs)
- [apps/server/src/api/goals.rs](apps/server/src/api/goals.rs)
- [apps/tauri/src/commands/fire.rs](apps/tauri/src/commands/fire.rs)
- [apps/tauri/src/commands/mod.rs](apps/tauri/src/commands/mod.rs)
- [crates/core/src/goals/goals_service.rs](crates/core/src/goals/goals_service.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/core/src/planning/retirement/analysis.rs](crates/core/src/planning/retirement/analysis.rs)
- [crates/core/src/planning/retirement/dto.rs](crates/core/src/planning/retirement/dto.rs)
- [crates/core/src/planning/retirement/engine.rs](crates/core/src/planning/retirement/engine.rs)
- [crates/core/src/planning/retirement/model.rs](crates/core/src/planning/retirement/model.rs)
- [crates/core/src/planning/retirement/withdrawal.rs](crates/core/src/planning/retirement/withdrawal.rs)
- [crates/core/src/portfolio/fire/calculator.rs](crates/core/src/portfolio/fire/calculator.rs)
- [crates/core/src/portfolio/fire/model.rs](crates/core/src/portfolio/fire/model.rs)

</details>



The Retirement Planner is a comprehensive forecasting engine within Wealthfolio that allows users to project their financial future using both deterministic and stochastic (Monte Carlo) models. It supports Financial Independence, Retire Early (FIRE) logic, traditional retirement planning, and complex withdrawal strategies including tax-bucket sequencing and asset glidepaths.

## Core Engine Architecture

The retirement planning logic is primarily implemented in the `wealthfolio-core` crate under the `planning::retirement` module. It separates the mathematical engine from the data transfer objects (DTOs) and the high-level analysis routines.

### Data Flow & Resolution
When a simulation is triggered, the system resolves current portfolio values and links them to the user's `RetirementPlan`.

1.  **Input Resolution**: The `resolve_retirement_inputs` function in the Tauri layer or the `build_valuation_map` in the server layer gathers the latest account valuations across the user's portfolio [apps/tauri/src/commands/fire.rs:76-103](), [apps/server/src/api/goals.rs:183-201]().
2.  **Plan Preparation**: `GoalService` prepares the simulation input by mapping eligible accounts to the plan's funding rules [crates/core/src/goals/goals_service.rs:85-94]().
3.  **Engine Execution**: The plan is passed to the `project_retirement` or `run_monte_carlo` functions [crates/core/src/planning/retirement/analysis.rs:16-22]().

### Code Entity Mapping
The following diagram maps high-level retirement concepts to their specific Rust implementations.

**Retirement System Mapping**
```mermaid
graph TD
    subgraph "Frontend Space"
        UI["DashboardPage.tsx"]
        Adapter["fire-planner.ts"]
    end

    subgraph "Command Layer (Tauri/Axum)"
        TauriCmd["commands/fire.rs"]
        ServerApi["api/goals.rs"]
    end

    subgraph "Domain Logic (wealthfolio-core)"
        PlanStruct["RetirementPlan (model.rs)"]
        Engine["project_retirement (engine.rs)"]
        MC["run_monte_carlo (analysis.rs)"]
        Withdrawal["apply_planned_spending_withdrawal (withdrawal.rs)"]
    end

    UI -->|Invoke| Adapter
    Adapter -->|IPC/REST| TauriCmd
    Adapter -->|IPC/REST| ServerApi
    TauriCmd --> Engine
    TauriCmd --> MC
    ServerApi --> Engine
    Engine --> PlanStruct
    MC --> PlanStruct
    Engine --> Withdrawal
```
Sources: [apps/frontend/src/features/goals/retirement-planner/pages/dashboard-page.tsx:180-190](), [apps/tauri/src/commands/fire.rs:118-133](), [crates/core/src/planning/retirement/engine.rs:1-10](), [crates/core/src/planning/retirement/analysis.rs:16-31]().

## Simulation Engines

Wealthfolio provides multiple modes of analysis to evaluate plan robustness.

### 1. Deterministic Projection
The deterministic engine (`project_retirement`) calculates a year-by-year trajectory using fixed expected returns and inflation rates defined in the `RetirementPlan` [crates/core/src/planning/retirement/dto.rs:46-60](). It accounts for:
*   **Accumulation Phase**: Monthly contributions grown at `pre_retirement_annual_return` [crates/core/src/planning/retirement/engine.rs:146-151]().
*   **Withdrawal Phase**: Portfolio depletion based on `ExpenseBudget` and `IncomeStreams` [crates/core/src/planning/retirement/engine.rs:164-192]().

### 2. Monte Carlo Simulation
The stochastic engine runs thousands of simulations (default 10,000, max 500,000) using a lognormal distribution for returns [apps/tauri/src/commands/fire.rs:21-25]().

*   **Lognormal Calibration**: The `sample_return_from_standard` function ensures the median path aligns with deterministic expectations while modeling volatility [crates/core/src/planning/retirement/engine.rs:60-69]().
*   **Correlation**: It models a -0.25 correlation between asset returns and inflation (`RETURN_INFLATION_CORRELATION`) [crates/core/src/planning/retirement/engine.rs:19-20]().
*   **Parallel Execution**: Simulations are distributed across CPU cores using `rayon` [crates/core/src/planning/retirement/analysis.rs:82-84]().

### 3. Sequence of Returns Risk (SORR) & Glidepaths
To mitigate SORR, the engine supports an asset glidepath that gradually shifts from equities to bonds during the withdrawal phase [crates/core/src/portfolio/fire/model.rs:6-14]().
*   **Blended Returns**: The `blended_return_params_mc` function interpolates between the `bond_allocation_at_fire` and `bond_allocation_at_horizon` [crates/core/src/planning/retirement/engine.rs:83-119]().

## Withdrawal Strategies & Taxation

The `withdrawal.rs` module handles the complex logic of extracting funds from various account types while respecting tax implications.

| Strategy Component | Implementation Detail |
| :--- | :--- |
| **Tax Buckets** | Supports `taxable`, `tax_deferred`, and `tax_free` buckets [crates/core/src/goals/goals_service.rs:199-208](). |
| **Sequencing** | Funds are typically drawn from taxable accounts first, then tax-deferred, then tax-free (though this is configurable via `GoalFundingRule`). |
| **DC Payouts** | Defined Contribution (DC) plans are resolved into age-specific payouts using `resolve_plan_dc_payouts` [crates/core/src/planning/retirement/analysis.rs:72-79](). |

## The Risk Lab & Sensitivity Analysis

The "Risk Lab" provides advanced stress-testing capabilities beyond simple projections.

*   **Stress Tests**: Runs specific scenarios like "Early Crash" (market drop in year 1), "Inflation Shock", and "Save Less" [crates/core/src/planning/retirement/dto.rs:175-182]().
*   **Decision Sensitivity Matrix**: Generates a 2D grid (e.g., Retirement Age vs. Annual Spending) to show how changes in one variable affect the success rate or FI age [crates/core/src/planning/retirement/dto.rs:154-164]().
*   **Implementation**: These are handled via the `run_retirement_decision_sensitivity_map` and `run_retirement_stress_tests` commands [apps/tauri/src/commands/fire.rs:154-168]().

## UI Components & Dashboard

The frontend is built with React and localized in `apps/frontend/src/features/goals/retirement-planner`.

### Key UI Entities
*   **`DashboardPage`**: The primary view showing the retirement trajectory, coverage charts, and "funded progress" [apps/frontend/src/features/goals/retirement-planner/pages/dashboard-page.tsx:180-195]().
*   **`SidebarConfigurator`**: Allows real-time adjustment of plan parameters (age, spending, returns) which triggers background recalculations [apps/frontend/src/features/goals/retirement-planner/pages/dashboard-page.tsx:32-47]().
*   **`RetirementChart`**: A Recharts-based component that renders both deterministic lines and Monte Carlo percentile bands (`p10`, `p50`, `p90`) [apps/frontend/src/features/goals/retirement-planner/pages/dashboard-page.tsx:18-25]().

### Frontend-to-Backend Bridge
The frontend interacts with the Rust engine through platform-agnostic adapters.

**Command Invocation Flow**
```mermaid
sequenceDiagram
    participant UI as DashboardPage.tsx
    participant Adapter as fire-planner.ts
    participant Platform as #platform (Tauri/Web)
    participant Rust as commands/fire.rs

    UI->>Adapter: calculateRetirementProjection(plan, portfolio)
    Adapter->>Platform: invoke("calculate_retirement_projection", args)
    Platform->>Rust: calculate_retirement_projection(...)
    Rust->>Rust: resolve_retirement_inputs()
    Rust-->>Platform: FireProjection (JSON)
    Platform-->>Adapter: FireProjection
    Adapter-->>UI: Update State
```
Sources: [apps/frontend/src/adapters/web/fire-planner.ts:14-26](), [apps/tauri/src/commands/fire.rs:118-133](), [apps/frontend/src/adapters/tauri/index.ts:228-235]().

## Contribution Limits Service

The `ContributionLimitsService` (referenced in [apps/frontend/src/adapters/tauri/index.ts:103-104]()) provides metadata for various tax-advantaged accounts (e.g., 401k, IRA, ISA). This data is used to validate and cap the `monthly_contribution` inputs in the retirement plan to ensure projections remain realistic under current tax laws.

Sources:
- `crates/core/src/planning/retirement/engine.rs`
- `crates/core/src/planning/retirement/analysis.rs`
- `crates/core/src/planning/retirement/dto.rs`
- `crates/core/src/goals/goals_service.rs`
- `apps/tauri/src/commands/fire.rs`
- `apps/server/src/api/goals.rs`
- `apps/frontend/src/features/goals/retirement-planner/pages/dashboard-page.tsx`
- `apps/frontend/src/adapters/web/fire-planner.ts`

---

# Page: Frontend UI System

# Frontend UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/components/history-chart-marker.tsx](apps/frontend/src/components/history-chart-marker.tsx)
- [apps/frontend/src/components/history-chart-symbol.tsx](apps/frontend/src/components/history-chart-symbol.tsx)
- [apps/frontend/src/components/sonner.tsx](apps/frontend/src/components/sonner.tsx)
- [apps/frontend/src/globals.css](apps/frontend/src/globals.css)
- [apps/frontend/src/pages/activity/components/activity-date-list.tsx](apps/frontend/src/pages/activity/components/activity-date-list.tsx)
- [apps/frontend/src/pages/activity/components/activity-date-sheet.tsx](apps/frontend/src/pages/activity/components/activity-date-sheet.tsx)
- [apps/frontend/src/pages/asset/asset-history-card.tsx](apps/frontend/src/pages/asset/asset-history-card.tsx)
- [packages/ui/src/components/financial/currency-input.tsx](packages/ui/src/components/financial/currency-input.tsx)
- [packages/ui/src/components/ui/budget-gauge.tsx](packages/ui/src/components/ui/budget-gauge.tsx)
- [packages/ui/src/components/ui/icons.tsx](packages/ui/src/components/ui/icons.tsx)
- [packages/ui/src/components/ui/month-year-picker.tsx](packages/ui/src/components/ui/month-year-picker.tsx)
- [packages/ui/src/components/ui/page.tsx](packages/ui/src/components/ui/page.tsx)
- [packages/ui/src/components/ui/responsive-select.tsx](packages/ui/src/components/ui/responsive-select.tsx)
- [packages/ui/src/index.ts](packages/ui/src/index.ts)

</details>



The Wealthfolio UI is built on a modular architecture that separates design primitives, financial-specific components, and page-level orchestration. It leverages a shared UI package to ensure visual and functional consistency across the Desktop (Tauri), Mobile (Tauri), and Web (Axum) platforms.

## Shared UI Package (`@wealthfolio/ui`)

The core of the frontend is the `@wealthfolio/ui` package. This package contains the design system, atomic components, and financial-specific UI primitives used throughout the application.

*   **Design System:** Built with Tailwind CSS v4 and the **Flexoki** color palette [apps/frontend/src/globals.css:92-211](). It uses a "Liquid Glass" aesthetic with backdrop blurs and smooth transitions for a native app feel [packages/ui/src/components/ui/page.tsx:141-152]().
*   **Icon Registry:** A centralized registry in `icons.tsx` that unifies **Lucide** and **Phosphor** icons into a single `Icon` type [packages/ui/src/components/ui/icons.tsx:198-209]().
*   **Layout Primitives:** Standardized page structures using `PageScrollContainer`, `PageHeader`, and `PageContent` to handle scroll shadows, safe areas, and mobile navigation offsets [packages/ui/src/components/ui/page.tsx:19-53]().
*   **Financial Components:** High-level components for financial data entry and display, such as `CurrencyInput` [packages/ui/src/components/financial/currency-input.tsx:36](), `BudgetProgressRing` [packages/ui/src/components/ui/budget-gauge.tsx:25](), and `AmountDisplay`.

For details, see [Design System & Shared UI Package](#11.1).

## Component Architecture

Wealthfolio uses a hierarchical component structure to manage complexity:

| Layer | Responsibility | Examples |
| :--- | :--- | :--- |
| **Primitives** | Atomic UI elements | `Button`, `Input`, `Card`, `Icons` |
| **Financial** | Domain-specific inputs/displays | `CurrencyInput`, `PrivacyAmount`, `MoneyInput` |
| **Data Visualization** | Complex charts and grids | `HistoryChart`, `DataGrid`, `DonutChart` |
| **Orchestrators** | Page-level state and routing | `PortfolioPage`, `ActivityPage`, `AssetProfilePage` |

Sources: [packages/ui/src/index.ts:1-76](), [apps/frontend/src/pages/asset/asset-history-card.tsx:48-56]()

### UI System Data Flow
This diagram illustrates how data flows from the platform-agnostic UI package to specialized page components.

```mermaid
graph TD
    subgraph "Code Entity Space: @wealthfolio/ui"
        A["Icons Registry (icons.tsx)"] --> B["Base Primitives (button.tsx, card.tsx)"]
        B --> C["Financial Primitives (currency-input.tsx, budget-gauge.tsx)"]
    end

    subgraph "Code Entity Space: apps/frontend"
        C --> D["Visualization Components (history-chart-symbol.tsx)"]
        D --> E["Feature Cards (asset-history-card.tsx)"]
        E --> F["Page Orchestrators (PortfolioPage, AssetProfilePage)"]
    end

    subgraph "Natural Language Space"
        direction LR
        "Design Tokens" -.-> B
        "Market Data" -.-> D
        "User Actions" -.-> F
    end
```
Sources: [packages/ui/src/index.ts:1-76](), [apps/frontend/src/pages/asset/asset-history-card.tsx:1-56]()

## Key Frontend Patterns

### 1. Platform Parity & Responsive Strategy
The UI system uses a `useIsMobile` hook to toggle between desktop-optimized components (like Popovers) and mobile-optimized components (like Sheets/Drawers) [packages/ui/src/components/financial/currency-input.tsx:69-71]().

### 2. Financial Visualization
Charts are primarily built using **Recharts**, with custom markers for financial events. For example, `HistoryChart` supports `HistoryChartActivityMarker` to display Buy (B) and Sell (S) points directly on price curves [apps/frontend/src/components/history-chart-marker.tsx:31-73]().

### 3. Privacy & Obfuscation
The system includes a global "Balance Privacy" mode. Components like `AmountDisplay` and `PrivacyAmount` respect the `isBalanceHidden` state to mask sensitive financial figures [apps/frontend/src/pages/asset/asset-history-card.tsx:182-186]().

### 4. Layout Orchestration
Pages are composed using a "Scroll Container" pattern. The `PageHeader` is sticky and provides a `data-tauri-drag-region` to allow window dragging in desktop builds [packages/ui/src/components/ui/page.tsx:126-157]().

```mermaid
graph TD
    subgraph "Layout Hierarchy"
        PC["Page (page.tsx)"] --> PSC["PageScrollContainer"]
        PSC --> PH["PageHeader (Sticky)"]
        PSC --> PCON["PageContent"]
    end

    subgraph "Component Mapping"
        PH --> |"Provides"| DR["tauri-drag-region"]
        PCON --> |"Hosts"| GR["DataGrid / Charts"]
    end
```
Sources: [packages/ui/src/components/ui/page.tsx:19-208]()

## Feature Pages

The frontend is organized into several major functional areas, each covered in detail in child pages:

*   **Dashboard & Portfolios:** Aggregated views of net worth, performance, and asset profiles. For details, see [Dashboard, Portfolio & Asset Pages](#11.2).
*   **Activity & Transactions:** Management of financial activities through desktop forms and mobile step-based wizards. For details, see [Activity Forms & Transaction UI](#11.3).
*   **Holdings & Analytics:** Deep dives into asset composition, income history, and application settings. For details, see [Holdings, Income & Settings Pages](#11.4).

Sources: [apps/frontend/src/pages/activity/components/activity-date-list.tsx:53-127](), [apps/frontend/src/pages/asset/asset-history-card.tsx:48-56]()

---

# Page: Design System & Shared UI Package

# Design System & Shared UI Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/components/history-chart-marker.tsx](apps/frontend/src/components/history-chart-marker.tsx)
- [apps/frontend/src/components/history-chart-symbol.tsx](apps/frontend/src/components/history-chart-symbol.tsx)
- [apps/frontend/src/components/renderable-chart-container.tsx](apps/frontend/src/components/renderable-chart-container.tsx)
- [apps/frontend/src/components/sonner.tsx](apps/frontend/src/components/sonner.tsx)
- [apps/frontend/src/globals.css](apps/frontend/src/globals.css)
- [apps/frontend/src/pages/activity/components/activity-date-list.tsx](apps/frontend/src/pages/activity/components/activity-date-list.tsx)
- [apps/frontend/src/pages/activity/components/activity-date-sheet.tsx](apps/frontend/src/pages/activity/components/activity-date-sheet.tsx)
- [apps/frontend/src/pages/asset/asset-history-card.tsx](apps/frontend/src/pages/asset/asset-history-card.tsx)
- [apps/frontend/src/pages/asset/assets-table-mobile.tsx](apps/frontend/src/pages/asset/assets-table-mobile.tsx)
- [apps/frontend/src/pages/asset/assets-table.tsx](apps/frontend/src/pages/asset/assets-table.tsx)
- [apps/frontend/src/pages/asset/quote-history-data-grid.tsx](apps/frontend/src/pages/asset/quote-history-data-grid.tsx)
- [apps/frontend/src/pages/asset/quote-history-toolbar.tsx](apps/frontend/src/pages/asset/quote-history-toolbar.tsx)
- [apps/frontend/src/pages/dashboard/balance.tsx](apps/frontend/src/pages/dashboard/balance.tsx)
- [packages/ui/components.json](packages/ui/components.json)
- [packages/ui/src/components/common/date-range-selector.tsx](packages/ui/src/components/common/date-range-selector.tsx)
- [packages/ui/src/components/common/donut-chart.tsx](packages/ui/src/components/common/donut-chart.tsx)
- [packages/ui/src/components/common/index.ts](packages/ui/src/components/common/index.ts)
- [packages/ui/src/components/data-grid/data-grid-cell-wrapper.tsx](packages/ui/src/components/data-grid/data-grid-cell-wrapper.tsx)
- [packages/ui/src/components/data-grid/data-grid-cell.tsx](packages/ui/src/components/data-grid/data-grid-cell.tsx)
- [packages/ui/src/components/data-grid/data-grid-column-header.tsx](packages/ui/src/components/data-grid/data-grid-column-header.tsx)
- [packages/ui/src/components/data-grid/data-grid-context-menu.tsx](packages/ui/src/components/data-grid/data-grid-context-menu.tsx)
- [packages/ui/src/components/data-grid/data-grid-paste-dialog.tsx](packages/ui/src/components/data-grid/data-grid-paste-dialog.tsx)
- [packages/ui/src/components/data-grid/data-grid-row.tsx](packages/ui/src/components/data-grid/data-grid-row.tsx)
- [packages/ui/src/components/data-grid/data-grid-search.tsx](packages/ui/src/components/data-grid/data-grid-search.tsx)
- [packages/ui/src/components/data-grid/data-grid.tsx](packages/ui/src/components/data-grid/data-grid.tsx)
- [packages/ui/src/components/data-grid/index.tsx](packages/ui/src/components/data-grid/index.tsx)
- [packages/ui/src/components/data-grid/use-data-grid.ts](packages/ui/src/components/data-grid/use-data-grid.ts)
- [packages/ui/src/components/financial/currency-input.tsx](packages/ui/src/components/financial/currency-input.tsx)
- [packages/ui/src/components/financial/gain-amount.tsx](packages/ui/src/components/financial/gain-amount.tsx)
- [packages/ui/src/components/financial/index.ts](packages/ui/src/components/financial/index.ts)
- [packages/ui/src/components/financial/interval-selector.tsx](packages/ui/src/components/financial/interval-selector.tsx)
- [packages/ui/src/components/ui/animated-toggle-group.tsx](packages/ui/src/components/ui/animated-toggle-group.tsx)
- [packages/ui/src/components/ui/budget-gauge.tsx](packages/ui/src/components/ui/budget-gauge.tsx)
- [packages/ui/src/components/ui/chart.tsx](packages/ui/src/components/ui/chart.tsx)
- [packages/ui/src/components/ui/data-table/data-table-toolbar.tsx](packages/ui/src/components/ui/data-table/data-table-toolbar.tsx)
- [packages/ui/src/components/ui/data-table/index.tsx](packages/ui/src/components/ui/data-table/index.tsx)
- [packages/ui/src/components/ui/icons.tsx](packages/ui/src/components/ui/icons.tsx)
- [packages/ui/src/components/ui/month-year-picker.tsx](packages/ui/src/components/ui/month-year-picker.tsx)
- [packages/ui/src/components/ui/page.tsx](packages/ui/src/components/ui/page.tsx)
- [packages/ui/src/components/ui/popover.tsx](packages/ui/src/components/ui/popover.tsx)
- [packages/ui/src/components/ui/responsive-select.tsx](packages/ui/src/components/ui/responsive-select.tsx)
- [packages/ui/src/components/ui/swipable-view.tsx](packages/ui/src/components/ui/swipable-view.tsx)
- [packages/ui/src/index.ts](packages/ui/src/index.ts)
- [playwright.config.ts](playwright.config.ts)

</details>



The `@wealthfolio/ui` package is the centralized design system for Wealthfolio, providing a unified visual language and a set of highly optimized React components used across the desktop, mobile, and web applications. It is built on **Tailwind CSS v4**, utilizing the **Flexoki** color palette and custom layout primitives designed for financial data density.

## Visual Foundation & Theme

Wealthfolio uses a custom theme configuration that replaces default Tailwind colors with the **Flexoki** palette, a warm and high-contrast scheme designed for long-term legibility.

### Color Palette & Liquid Glass
The design system implements a "Liquid Glass" utility pattern, which combines high-transparency backgrounds with `backdrop-blur-xl` to create a native app feel, especially on macOS and iOS [packages/ui/src/components/ui/page.tsx:145-147]().

| Category | Token Variable | Implementation Detail |
| :--- | :--- | :--- |
| **Base** | `--color-paper` | Main background color (#fffcf0) [apps/frontend/src/globals.css:93-93]() |
| **Success** | `--color-green-600` | Used for positive gains and "Buy" activities [apps/frontend/src/globals.css:153-153]() |
| **Destructive** | `--color-red-600` | Used for losses and "Sell" activities [apps/frontend/src/globals.css:114-114]() |
| **Typography** | `--font-sans` | **Inter Variable** for UI; **Merriweather** for serif headings [apps/frontend/src/globals.css:61-62]() |

### Icons Registry
Wealthfolio centralizes icon usage through a unified `Icons` registry [packages/ui/src/components/ui/icons.tsx:211-310](). This registry abstracts two underlying libraries:
1.  **Lucide React**: Used for standard UI actions (Arrows, Settings, Trash) [packages/ui/src/components/ui/icons.tsx:3-175]().
2.  **Phosphor Icons**: Used for domain-specific financial metaphors (Coins, Wallet, CarProfile) [packages/ui/src/components/ui/icons.tsx:179-195]().

**Sources:** [apps/frontend/src/globals.css:1-211](), [packages/ui/src/components/ui/icons.tsx:1-310]()

---

## Layout Primitives

Wealthfolio provides specialized layout components that handle scroll synchronization, mobile navigation offsets, and native-like header behavior.

### Page Architecture
The `PageScrollContainer` and `PageHeader` work in tandem via `PageContext` to trigger visual changes (like borders or shadows) based on scroll position [packages/ui/src/components/ui/page.tsx:7-15]().

*   **`PageScrollContainer`**: A custom div that manages "momentum-scroll" and applies `scroll-pb-nav` to ensure content isn't hidden behind the mobile navigation bar [packages/ui/src/components/ui/page.tsx:25-51]().
*   **`PageHeader`**: A sticky header that implements `data-tauri-drag-region` for desktop window dragging and applies backdrop blur on scroll [packages/ui/src/components/ui/page.tsx:111-176]().

### SwipableView
For mobile-first navigation (e.g., switching between Dashboard, Net Worth, and Performance), the `SwipableView` uses **Embla Carousel** [packages/ui/src/components/ui/swipable-view.tsx:57-64]().
*   **Performance Optimization**: It only renders the active slide and immediate neighbors (±1) to minimize DOM nodes [packages/ui/src/components/ui/swipable-view.tsx:122-124]().
*   **Gesture Conflict Resolution**: Uses `[data-no-swipe-drag]` to prevent horizontal swipes from triggering when interacting with charts or sliders [packages/ui/src/components/ui/swipable-view.tsx:8-18]().

**Sources:** [packages/ui/src/components/ui/page.tsx:1-209](), [packages/ui/src/components/ui/swipable-view.tsx:1-203]()

---

## Data Visualization & Grids

Wealthfolio handles large volumes of financial data using two distinct table implementations.

### 1. DataGrid (High Performance)
The `DataGrid` is a virtualization-powered spreadsheet-like component used for quote history and activity bulk editing.
*   **Implementation**: Uses `@tanstack/react-virtual` for row virtualization and a custom `DataGridStore` for low-latency cell updates [packages/ui/src/components/data-grid/use-data-grid.ts:18-19](), [packages/ui/src/components/data-grid/use-data-grid.ts:98-110]().
*   **Features**: Keyboard navigation, cell-level focus management, and batch update notifications [packages/ui/src/components/data-grid/use-data-grid.ts:80-96]().

### 2. DataTable (Standard)
The `DataTable` is a wrapper around `@tanstack/react-table` used for asset lists and account overviews [packages/ui/src/components/ui/data-table/index.tsx:1-14]().
*   **Persistence**: Automatically saves column visibility and sorting states to `localStorage` via `usePersistentState` [packages/ui/src/components/ui/data-table/index.tsx:57-65]().

### Financial Charts
*   **`HistoryChart`**: A Recharts-based `AreaChart` that supports `activityMarkers` to visualize buy/sell points directly on the price curve [apps/frontend/src/components/history-chart-symbol.tsx:53-153]().
*   **`DonutChart`**: Used for portfolio allocation and sector breakdown [packages/ui/src/index.ts:75-75]().

**Data Visualization Relationship**
```mermaid
graph TD
    subgraph "@wealthfolio/ui"
        DG["DataGrid (Virtualizer)"]
        DT["DataTable (React Table)"]
        HC["HistoryChart (Recharts)"]
    end

    subgraph "Logic & State"
        DGS["DataGridStore"]
        UPS["usePersistentState"]
        AM["ActivityMarkers"]
    end

    DG --> DGS
    DT --> UPS
    HC --> AM
```
**Sources:** [packages/ui/src/components/data-grid/use-data-grid.ts:1-110](), [packages/ui/src/components/ui/data-table/index.tsx:42-147](), [apps/frontend/src/components/history-chart-symbol.tsx:53-153]()

---

## Financial Components

Specialized inputs and displays designed for currency and time-series data.

| Component | Purpose | Key Logic |
| :--- | :--- | :--- |
| `IntervalSelector` | Switches chart timeframes (1D, 1M, YTD, etc.) | Calculates `DateRange` using `date-fns` [packages/ui/src/components/financial/interval-selector.tsx:8-78]() |
| `MoneyInput` | Specialized numeric input for financial amounts | Handles precision and currency symbols [packages/ui/src/index.ts:72-72]() |
| `GainAmount` | Color-coded display for profit/loss | Automatically applies `text-success` or `text-destructive` [packages/ui/src/components/financial/gain-amount.tsx:1-20]() |
| `AnimatedToggleGroup` | High-fidelity switch with spring animations | Uses `motion/react` for layout transitions [packages/ui/src/components/ui/animated-toggle-group.tsx:117-128]() |

### Interval Selector Logic
The `IntervalSelector` uses a `storageKey` to remember the user's preferred timeframe across sessions [packages/ui/src/components/financial/interval-selector.tsx:107-113](). It maps codes like `3M` to actual `DateRange` objects via `calculateRange` functions [packages/ui/src/components/financial/interval-selector.tsx:49-52]().

**Interval Selection Flow**
```mermaid
sequenceDiagram
    participant User
    participant IS as IntervalSelector
    participant PS as usePersistentState
    participant Parent as PageComponent

    User->>IS: Clicks "YTD"
    IS->>PS: setPersistedValue("YTD")
    IS->>IS: getIntervalData("YTD")
    IS->>Parent: onIntervalSelect(code, desc, range)
    Note over Parent: Triggers Re-fetch/Filter
```
**Sources:** [packages/ui/src/components/financial/interval-selector.tsx:1-173](), [packages/ui/src/components/ui/animated-toggle-group.tsx:1-134]()

---

## Mobile Adaptations

The UI package provides specific patterns for mobile responsiveness:
1.  **`AssetsTableMobile`**: Replaces the multi-column desktop table with a card-based layout featuring a search bar and filter sheet [apps/frontend/src/pages/asset/assets-table-mobile.tsx:47-135]().
2.  **`Sheet` over `Dialog`**: Uses bottom-drawer sheets for mobile inputs to ensure thumb-reachability [apps/frontend/src/pages/asset/assets-table-mobile.tsx:22-28]().
3.  **Haptic Feedback**: The `IntervalSelector` and `SwipableView` include optional `onHaptic` callbacks for mobile device integration [packages/ui/src/components/financial/interval-selector.tsx:127-127]().

**Sources:** [apps/frontend/src/pages/asset/assets-table-mobile.tsx:1-209](), [packages/ui/src/components/ui/swipable-view.tsx:129-165]()

---

# Page: Dashboard, Portfolio & Asset Pages

# Dashboard, Portfolio & Asset Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/components/history-chart-marker.tsx](apps/frontend/src/components/history-chart-marker.tsx)
- [apps/frontend/src/components/history-chart-scale.test.ts](apps/frontend/src/components/history-chart-scale.test.ts)
- [apps/frontend/src/components/history-chart-scale.ts](apps/frontend/src/components/history-chart-scale.ts)
- [apps/frontend/src/components/history-chart-symbol.tsx](apps/frontend/src/components/history-chart-symbol.tsx)
- [apps/frontend/src/components/history-chart.tsx](apps/frontend/src/components/history-chart.tsx)
- [apps/frontend/src/components/page/swipable-page.tsx](apps/frontend/src/components/page/swipable-page.tsx)
- [apps/frontend/src/components/page/swipable-routes-page.tsx](apps/frontend/src/components/page/swipable-routes-page.tsx)
- [apps/frontend/src/components/sonner.tsx](apps/frontend/src/components/sonner.tsx)
- [apps/frontend/src/features/ai-assistant/components/thread.tsx](apps/frontend/src/features/ai-assistant/components/thread.tsx)
- [apps/frontend/src/globals.css](apps/frontend/src/globals.css)
- [apps/frontend/src/pages/activity/components/activity-date-list.tsx](apps/frontend/src/pages/activity/components/activity-date-list.tsx)
- [apps/frontend/src/pages/activity/components/activity-date-sheet.tsx](apps/frontend/src/pages/activity/components/activity-date-sheet.tsx)
- [apps/frontend/src/pages/asset/asset-history-card.tsx](apps/frontend/src/pages/asset/asset-history-card.tsx)
- [apps/frontend/src/pages/asset/asset-lots-table.tsx](apps/frontend/src/pages/asset/asset-lots-table.tsx)
- [apps/frontend/src/pages/asset/asset-profile-page.tsx](apps/frontend/src/pages/asset/asset-profile-page.tsx)
- [apps/frontend/src/pages/dashboard/dashboard-content.tsx](apps/frontend/src/pages/dashboard/dashboard-content.tsx)
- [apps/frontend/src/pages/dashboard/portfolio-page.tsx](apps/frontend/src/pages/dashboard/portfolio-page.tsx)
- [apps/frontend/src/pages/net-worth/net-worth-chart.tsx](apps/frontend/src/pages/net-worth/net-worth-chart.tsx)
- [apps/frontend/src/pages/net-worth/net-worth-content.tsx](apps/frontend/src/pages/net-worth/net-worth-content.tsx)
- [apps/frontend/src/pages/settings/settings-layout.tsx](apps/frontend/src/pages/settings/settings-layout.tsx)
- [packages/ui/src/components/ui/icons.tsx](packages/ui/src/components/ui/icons.tsx)
- [packages/ui/src/components/ui/page.tsx](packages/ui/src/components/ui/page.tsx)

</details>



This section covers the primary financial visualization and management interfaces of the Wealthfolio frontend. These pages leverage the build-time adapter pattern to fetch data from either Tauri IPC or the Axum REST server.

## Portfolio & Swipable Page Architecture

The `PortfolioPage` serves as the main entry point for the application's financial overview. It utilizes the `SwipablePage` component to provide a tabbed interface that supports touch gestures on mobile and standard navigation on desktop.

### SwipablePage Implementation
`SwipablePage` manages the navigation state between major sections like Investments, Net Worth, and Spending. It synchronizes state with the URL via the `tab` search parameter and optionally persists the last active tab in `localStorage` [apps/frontend/src/components/page/swipable-page.tsx:163-188]().

- **Data Flow**: The component uses `useSearchParams` to act as the single source of truth for the active view [apps/frontend/src/components/page/swipable-page.tsx:208-210]().
- **Persistence**: If a `persistKey` is provided, the selected tab is saved to `window.localStorage` [apps/frontend/src/components/page/swipable-page.tsx:213-216]().
- **Navigation**: It renders `NavigationPills` for desktop and a `MobileNavigation` component that adapts to mobile viewports [apps/frontend/src/components/page/swipable-page.tsx:36-151]().

### Dashboard Navigation Map
The following diagram maps the logical navigation sections to their corresponding code entities.

| Feature | Component / Entity | Source File |
| :--- | :--- | :--- |
| **Investments Tab** | `DashboardContent` | [apps/frontend/src/pages/dashboard/dashboard-content.tsx:72]() |
| **Net Worth Tab** | `NetWorthContent` | [apps/frontend/src/pages/net-worth/net-worth-content.tsx:49]() |
| **Spending Tab** | `SpendingTabContent` | [apps/frontend/src/pages/dashboard/portfolio-page.tsx:136]() |
| **Tab Persistence** | `persistKey="dashboard-tab"` | [apps/frontend/src/pages/dashboard/portfolio-page.tsx:166]() |

**Sources:** [apps/frontend/src/pages/dashboard/portfolio-page.tsx:109-155](), [apps/frontend/src/components/page/swipable-page.tsx:153-220]()

---

## Dashboard & Performance Summary

`DashboardContent` provides the high-level performance overview of the investment portfolio. It integrates balance displays, performance metrics, and the historical value chart.

### Key Components & Logic
- **Balance & Performance**: Displays total portfolio value (excluding alternative assets and cash for specific summaries) [apps/frontend/src/pages/dashboard/dashboard-content.tsx:102-109](). It calls `calculatePerformanceSummary` to retrieve Time-Weighted Return (TWR) and PnL metrics [apps/frontend/src/pages/dashboard/dashboard-content.tsx:121-132]().
- **Interval Management**: Uses `IntervalSelector` to manage date ranges (1D, 1M, 1Y, ALL). The selection updates the `valuationHistory` query [apps/frontend/src/pages/dashboard/dashboard-content.tsx:111-120]().
- **History Chart**: Renders a `HistoryChart` with a dual-axis capability showing both Total Value and Net Contribution (deposits/withdrawals) [apps/frontend/src/pages/dashboard/dashboard-content.tsx:159-168]().

### Data Integration Diagram
This diagram shows how the Dashboard UI interacts with the Adapter layer and Rust Services.

```mermaid
graph TD
    subgraph "Frontend Space (React)"
        DC["DashboardContent"]
        IS["IntervalSelector"]
        HC["HistoryChart"]
    end

    subgraph "Adapter Space"
        CPS["calculatePerformanceSummary"]
        UVH["useValuationHistory"]
    end

    subgraph "Rust Backend Space"
        PS["PerformanceService"]
        NWS["NetWorthService"]
        DB[("SQLite (storage-sqlite)")]
    end

    IS -- "Set DateRange" --> DC
    DC -- "Request Summary" --> CPS
    DC -- "Request History" --> UVH
    CPS -- "Invoke IPC/REST" --> PS
    UVH -- "Invoke IPC/REST" --> NWS
    PS -- "Query Snapshots" --> DB
    NWS -- "Query Valuations" --> DB
```
**Sources:** [apps/frontend/src/pages/dashboard/dashboard-content.tsx:1-136](), [apps/frontend/src/components/history-chart.tsx:20-42]()

---

## Net Worth & Momentum Metrics

`NetWorthContent` extends the dashboard concept to include alternative assets (property, vehicles) and liabilities (mortgages, loans).

### Financial Velocity and Momentum
The Net Worth page introduces advanced metrics to track financial health:
- **Velocity**: Calculated via `computeVelocity`, representing the rate of change in net worth over the selected period [apps/frontend/src/pages/net-worth/net-worth-content.tsx:141]().
- **Momentum**: Calculated via `computeMomentum`, comparing the current period's growth against a prior equal window [apps/frontend/src/pages/net-worth/net-worth-content.tsx:147-150]().
- **Stale Valuation Warnings**: The UI surfaces warnings if alternative assets have not been manually revalued within a certain threshold [apps/frontend/src/pages/net-worth/net-worth-content.tsx:163]().

**Sources:** [apps/frontend/src/pages/net-worth/net-worth-content.tsx:107-164]()

---

## Asset Profile & Lots

The `AssetProfilePage` is a polymorphic interface that adapts its layout based on the `AssetKind` (e.g., STOCK, CRYPTO, PROPERTY, LIABILITY) [apps/frontend/src/pages/asset/asset-profile-page.tsx:55-62]().

### Asset Lots and Tax Tracking
For tradeable assets, the `AssetLotsTable` provides a detailed breakdown of holdings by account and individual tax lots.
- **Grouping**: Lots are grouped by `accountId` using `groupLotsByAccount` [apps/frontend/src/pages/asset/asset-lots-table.tsx:167-175]().
- **Calculations**: Each lot calculates its own `gainLossAmount` and `gainLossPercent` based on the current market price and split-adjusted quantity [apps/frontend/src/pages/asset/asset-lots-table.tsx:217-230]().
- **Source Differentiation**: The table distinguishes between lots derived from `TRANSACTIONS` and those from manual `SNAPSHOT_POSITION` entries [apps/frontend/src/pages/asset/asset-lots-table.tsx:222-226]().

### Asset History Chart
The `AssetHistoryCard` displays the price history of a specific symbol.
- **Activity Markers**: It can overlay "Buy" and "Sell" markers directly on the price chart by correlating `tradeActivities` with the `quoteHistory` timestamps [apps/frontend/src/pages/asset/asset-history-card.tsx:114-117]().
- **Scaling**: Uses `getAutomaticHistoryChartScale` to ensure the Y-axis domain provides a readable view of price action regardless of volatility [apps/frontend/src/components/history-chart.tsx:146-156]().

**Sources:** [apps/frontend/src/pages/asset/asset-profile-page.tsx:143-181](), [apps/frontend/src/pages/asset/asset-lots-table.tsx:42-133](), [apps/frontend/src/pages/asset/asset-history-card.tsx:48-168]()

---

## AI Thread Integration

The AI Assistant is integrated into the dashboard via the `Thread` component, allowing users to query their portfolio data using natural language.

- **Streaming**: The component uses `ThreadPrimitive` from `@assistant-ui/react` to handle streaming responses and reasoning groups [apps/frontend/src/features/ai-assistant/components/thread.tsx:27-68]().
- **Tool UI Registry**: When the AI invokes a tool (e.g., `calculatePerformanceSummary`), the `AssistantMessage` component renders specific tool-calling UIs or fallbacks [apps/frontend/src/features/ai-assistant/components/thread.tsx:48-54]().
- **Contextual Suggestions**: Provides prompt suggestions like "Analyze my asset allocation" to guide the user [apps/frontend/src/features/ai-assistant/components/thread.tsx:102-145]().

**Sources:** [apps/frontend/src/features/ai-assistant/components/thread.tsx:1-167]()

---

# Page: Activity Forms & Transaction UI

# Activity Forms & Transaction UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/features/spending/components/cash-activity-form.tsx](apps/frontend/src/features/spending/components/cash-activity-form.tsx)
- [apps/frontend/src/features/spending/components/events-card.test.tsx](apps/frontend/src/features/spending/components/events-card.test.tsx)
- [apps/frontend/src/features/spending/components/quick-event-popover.tsx](apps/frontend/src/features/spending/components/quick-event-popover.tsx)
- [apps/frontend/src/features/spending/components/spending-transactions-tab.tsx](apps/frontend/src/features/spending/components/spending-transactions-tab.tsx)
- [apps/frontend/src/lib/activity-utils.test.ts](apps/frontend/src/lib/activity-utils.test.ts)
- [apps/frontend/src/lib/activity-utils.ts](apps/frontend/src/lib/activity-utils.ts)
- [apps/frontend/src/lib/constants.ts](apps/frontend/src/lib/constants.ts)
- [apps/frontend/src/pages/activity/activity-page.tsx](apps/frontend/src/pages/activity/activity-page.tsx)
- [apps/frontend/src/pages/activity/components/activity-data-grid/activity-data-grid.tsx](apps/frontend/src/pages/activity/components/activity-data-grid/activity-data-grid.tsx)
- [apps/frontend/src/pages/activity/components/activity-data-grid/activity-utils.test.ts](apps/frontend/src/pages/activity/components/activity-data-grid/activity-utils.test.ts)
- [apps/frontend/src/pages/activity/components/activity-data-grid/activity-utils.ts](apps/frontend/src/pages/activity/components/activity-data-grid/activity-utils.ts)
- [apps/frontend/src/pages/activity/components/activity-data-grid/types.ts](apps/frontend/src/pages/activity/components/activity-data-grid/types.ts)
- [apps/frontend/src/pages/activity/components/activity-data-grid/use-activity-columns.tsx](apps/frontend/src/pages/activity/components/activity-data-grid/use-activity-columns.tsx)
- [apps/frontend/src/pages/activity/components/activity-detail-sheet.tsx](apps/frontend/src/pages/activity/components/activity-detail-sheet.tsx)
- [apps/frontend/src/pages/activity/components/activity-form.tsx](apps/frontend/src/pages/activity/components/activity-form.tsx)
- [apps/frontend/src/pages/activity/components/activity-table/activity-table-mobile.tsx](apps/frontend/src/pages/activity/components/activity-table/activity-table-mobile.tsx)
- [apps/frontend/src/pages/activity/components/activity-table/activity-table.tsx](apps/frontend/src/pages/activity/components/activity-table/activity-table.tsx)
- [apps/frontend/src/pages/activity/components/activity-type-badge.tsx](apps/frontend/src/pages/activity/components/activity-type-badge.tsx)
- [apps/frontend/src/pages/activity/components/forms/__tests__/form-schemas.test.ts](apps/frontend/src/pages/activity/components/forms/__tests__/form-schemas.test.ts)
- [apps/frontend/src/pages/activity/components/forms/buy-form.tsx](apps/frontend/src/pages/activity/components/forms/buy-form.tsx)
- [apps/frontend/src/pages/activity/components/forms/deposit-form.tsx](apps/frontend/src/pages/activity/components/forms/deposit-form.tsx)
- [apps/frontend/src/pages/activity/components/forms/dividend-form.tsx](apps/frontend/src/pages/activity/components/forms/dividend-form.tsx)
- [apps/frontend/src/pages/activity/components/forms/fee-form.tsx](apps/frontend/src/pages/activity/components/forms/fee-form.tsx)
- [apps/frontend/src/pages/activity/components/forms/fields/__tests__/account-select.test.tsx](apps/frontend/src/pages/activity/components/forms/fields/__tests__/account-select.test.tsx)
- [apps/frontend/src/pages/activity/components/forms/fields/account-select.tsx](apps/frontend/src/pages/activity/components/forms/fields/account-select.tsx)
- [apps/frontend/src/pages/activity/components/forms/fields/asset-type-selector.tsx](apps/frontend/src/pages/activity/components/forms/fields/asset-type-selector.tsx)
- [apps/frontend/src/pages/activity/components/forms/fields/symbol-search.tsx](apps/frontend/src/pages/activity/components/forms/fields/symbol-search.tsx)
- [apps/frontend/src/pages/activity/components/forms/interest-form.tsx](apps/frontend/src/pages/activity/components/forms/interest-form.tsx)
- [apps/frontend/src/pages/activity/components/forms/schemas.ts](apps/frontend/src/pages/activity/components/forms/schemas.ts)
- [apps/frontend/src/pages/activity/components/forms/sell-form.tsx](apps/frontend/src/pages/activity/components/forms/sell-form.tsx)
- [apps/frontend/src/pages/activity/components/forms/split-form.tsx](apps/frontend/src/pages/activity/components/forms/split-form.tsx)
- [apps/frontend/src/pages/activity/components/forms/tax-form.tsx](apps/frontend/src/pages/activity/components/forms/tax-form.tsx)
- [apps/frontend/src/pages/activity/components/forms/transfer-form.tsx](apps/frontend/src/pages/activity/components/forms/transfer-form.tsx)
- [apps/frontend/src/pages/activity/components/forms/withdrawal-form.tsx](apps/frontend/src/pages/activity/components/forms/withdrawal-form.tsx)
- [apps/frontend/src/pages/activity/components/mobile-forms/__tests__/validate-transfer-fields.test.ts](apps/frontend/src/pages/activity/components/mobile-forms/__tests__/validate-transfer-fields.test.ts)
- [apps/frontend/src/pages/activity/components/mobile-forms/mobile-activity-form.tsx](apps/frontend/src/pages/activity/components/mobile-forms/mobile-activity-form.tsx)
- [apps/frontend/src/pages/activity/components/mobile-forms/mobile-activity-type-step.tsx](apps/frontend/src/pages/activity/components/mobile-forms/mobile-activity-type-step.tsx)
- [apps/frontend/src/pages/activity/components/mobile-forms/mobile-activity-utils.ts](apps/frontend/src/pages/activity/components/mobile-forms/mobile-activity-utils.ts)
- [apps/frontend/src/pages/activity/components/mobile-forms/mobile-details-step.tsx](apps/frontend/src/pages/activity/components/mobile-forms/mobile-details-step.tsx)
- [apps/frontend/src/pages/activity/config/activity-form-config.ts](apps/frontend/src/pages/activity/config/activity-form-config.ts)
- [apps/frontend/src/pages/activity/hooks/use-activity-form.ts](apps/frontend/src/pages/activity/hooks/use-activity-form.ts)
- [apps/frontend/src/pages/activity/hooks/use-activity-mutations.ts](apps/frontend/src/pages/activity/hooks/use-activity-mutations.ts)
- [apps/frontend/src/pages/activity/utils/url-filters.test.ts](apps/frontend/src/pages/activity/utils/url-filters.test.ts)
- [apps/frontend/src/pages/activity/utils/url-filters.ts](apps/frontend/src/pages/activity/utils/url-filters.ts)
- [crates/core/src/health/checks/transfer_integrity.rs](crates/core/src/health/checks/transfer_integrity.rs)
- [e2e/02-activities.spec.ts](e2e/02-activities.spec.ts)
- [packages/ui/src/components/data-grid/data-grid-cell-variants.tsx](packages/ui/src/components/data-grid/data-grid-cell-variants.tsx)
- [packages/ui/src/components/data-grid/data-grid-types.ts](packages/ui/src/components/data-grid/data-grid-types.ts)

</details>



The Activity system provides the primary interface for recording financial transactions, including trades, transfers, corporate actions, and cash flows. It utilizes a dual-interface approach: a high-density `ActivityDataGrid` for desktop power users and a step-based `MobileActivityForm` for touch devices.

## ActivityPage Orchestration

`ActivityPage` serves as the central hub for transaction management. It manages two primary views: **Investments** and **Spending**, switching between them based on URL parameters or account selection [apps/frontend/src/pages/activity/activity-page.tsx:71-82]().

### Data Flow & URL Filtering
The page uses `resolveActivityUrlFilters` to extract state from the browser URL, allowing for deep-linking into specific filtered views (e.g., from health checks or reports) [apps/frontend/src/pages/activity/utils/url-filters.ts:15-36]().

- **Account Scope**: Filters activities by a specific account ID or "all" [apps/frontend/src/pages/activity/activity-page.tsx:133-134]().
- **Status Filter**: Scopes the view to `pending`, `posted`, or `draft` activities [apps/frontend/src/pages/activity/activity-page.tsx:134-135]().
- **Persistence**: Filter states (sorting, page size, view mode) are persisted across sessions using `usePersistentState` [apps/frontend/src/pages/activity/activity-page.tsx:90-125]().

### UI Component Mapping

| Component | Purpose | Context |
| :--- | :--- | :--- |
| `ActivityDataGrid` | Spreadsheet-like inline editing | Desktop View Mode [apps/frontend/src/pages/activity/components/activity-data-grid/activity-data-grid.tsx]() |
| `ActivityTable` | Traditional row-based list | Desktop Table Mode [apps/frontend/src/pages/activity/components/activity-table/activity-table.tsx]() |
| `ActivityTableMobile` | Card-based list with swipe actions | Mobile View [apps/frontend/src/pages/activity/components/activity-table/activity-table-mobile.tsx:76-162]() |
| `SpendingTransactionsTab` | Specialized cash-flow management | Spending Tab [apps/frontend/src/features/spending/components/spending-transactions-tab.tsx:141-142]() |

Sources: [apps/frontend/src/pages/activity/activity-page.tsx:71-150](), [apps/frontend/src/pages/activity/utils/url-filters.ts:15-45]().

## Activity Form Architecture

The system uses a configuration-driven approach to render forms. `ACTIVITY_FORM_CONFIG` maps `ActivityType` values to specific React components and data transformation logic [apps/frontend/src/pages/activity/config/activity-form-config.ts:104-107]().

### Desktop Forms
Desktop forms are typically rendered within a `Sheet` or `Dialog`. Each form (e.g., `BuyForm`, `SellForm`, `TransferForm`) is built using `react-hook-form` and `zod` for validation [apps/frontend/src/pages/activity/components/forms/buy-form.tsx:163-192]().

- **Asset Resolution**: Uses `SymbolSearch` to resolve market identities. For options, it triggers `buildOccSymbol` to generate standardized identifiers [apps/frontend/src/pages/activity/components/forms/buy-form.tsx:82-127]().
- **Advanced Options**: Supports multi-currency transactions via `fxRate` and manual price overrides via `quoteMode` [apps/frontend/src/pages/activity/components/forms/buy-form.tsx:67-75]().

### Mobile Activity Form (Step-based)
`MobileActivityForm` implements a wizard-style interface to reduce cognitive load on small screens [apps/frontend/src/pages/activity/components/mobile-forms/mobile-activity-form.tsx:35-36]().

1. **Type Selection**: User picks the activity category (Trade, Transfer, Income, etc.).
2. **Asset/Account**: User selects the instrument or the target account.
3. **Details**: User enters quantity, price, or amount.
4. **Validation**: Specialized logic in `validateTransferFields` ensures cross-field requirements (e.g., destination account required for internal transfers) are met before submission [apps/frontend/src/pages/activity/components/mobile-forms/mobile-activity-form.tsx:111-166]().

### Activity Configuration Entity Map

```mermaid
graph TD
    subgraph "Natural Language Space"
        Trade["Trade (Buy/Sell)"]
        CorporateAction["Corporate Action (Split)"]
        MoveMoney["Transfer"]
    end

    subgraph "Code Entity Space (activity-form-config.ts)"
        BUY["ACTIVITY_FORM_CONFIG.BUY"]
        SELL["ACTIVITY_FORM_CONFIG.SELL"]
        SPLIT["ACTIVITY_FORM_CONFIG.SPLIT"]
        TRANSFER["ACTIVITY_FORM_CONFIG.TRANSFER"]
        
        BuyForm["BuyForm Component"]
        SplitForm["SplitForm Component"]
        TransferForm["TransferForm Component"]
    end

    Trade --> BUY
    Trade --> SELL
    CorporateAction --> SPLIT
    MoveMoney --> TRANSFER

    BUY --> BuyForm
    SPLIT --> SplitForm
    TRANSFER --> TransferForm
    
    subgraph "Validation & Submission"
        Schema["newActivitySchema (schemas.ts)"]
        Payload["toPayload() (activity-form-config.ts)"]
    end
    
    BuyForm --> Schema
    Schema --> Payload
```

Sources: [apps/frontend/src/pages/activity/config/activity-form-config.ts:1-107](), [apps/frontend/src/pages/activity/components/mobile-forms/mobile-activity-form.tsx:100-166]().

## Activity Data Grid

The `ActivityDataGrid` provides a high-performance, spreadsheet-like interface for bulk editing and reviewing activities.

### Implementation Details
- **Column Definitions**: `useActivityColumns` defines cell behavior, including custom renderers like `ActivityTypeBadge` and interactive elements like `StatusIndicator` [apps/frontend/src/pages/activity/components/activity-data-grid/use-activity-columns.tsx:80-157]().
- **Cell Variants**: Utilizes specialized cells from the UI package:
    - `ShortTextCell`: Inline text editing with blur-to-save [packages/ui/src/components/data-grid/data-grid-cell-variants.tsx:32-45]().
    - `SelectCell`: Dropdowns for accounts and activity types [apps/frontend/src/pages/activity/components/activity-data-grid/use-activity-columns.tsx:178-185]().
- **Review Workflow**: Activities marked as `ActivityStatus.PENDING` (often from automated imports) display a review indicator [apps/frontend/src/pages/activity/components/activity-data-grid/use-activity-columns.tsx:142-157]().

Sources: [apps/frontend/src/pages/activity/components/activity-data-grid/use-activity-columns.tsx:1-200](), [packages/ui/src/components/data-grid/data-grid-cell-variants.tsx:32-181]().

## Transaction Logic Utilities

The system relies on `activity-utils.ts` to categorize and calculate transaction values consistently across the UI.

- **Cash vs Securities**: `isCashTransfer` and `isSecuritiesTransfer` distinguish between moving currency and moving assets based on the presence of symbols or specific "CASH" identifiers [apps/frontend/src/lib/activity-utils.ts:95-148]().
- **Asset-Backed Income**: Identifies dividends or interest that result in asset acquisition (e.g., DRIP) via `isAssetBackedIncomeSubtype` [apps/frontend/src/lib/activity-utils.ts:55-68]().
- **Value Calculation**: `calculateActivityValue` (referenced in mobile table) provides the base currency equivalent for display [apps/frontend/src/pages/activity/components/activity-table/activity-table-mobile.tsx:98]().

### Activity Categorization Flow

```mermaid
flowchart TD
    Activity["Activity Object"] --> TypeCheck{"Check activityType"}
    
    TypeCheck -- "TRANSFER_IN/OUT" --> CashCheck{"isCashTransfer()"}
    CashCheck -- "Yes" --> CashTrans["Cash Transfer UI"]
    CashCheck -- "No" --> SecTrans["Securities Transfer UI"]
    
    TypeCheck -- "DIVIDEND/INTEREST" --> IncomeCheck{"isAssetBackedIncomeSubtype()"}
    IncomeCheck -- "Yes (DRIP/Staking)" --> AssetIncome["Asset-Backed Income (Requires Symbol)"]
    IncomeCheck -- "No" --> CashIncome["Cash Income"]
    
    TypeCheck -- "BUY/SELL" --> Trade["Standard Trade (Requires Symbol)"]
    
    subgraph "activity-utils.ts"
        isCashTransfer["isCashTransfer()"]
        isSecuritiesTransfer["isSecuritiesTransfer()"]
        isAssetBackedIncomeSubtype["isAssetBackedIncomeSubtype()"]
    end
```

Sources: [apps/frontend/src/lib/activity-utils.ts:1-148](), [apps/frontend/src/pages/activity/components/activity-table/activity-table-mobile.tsx:76-100]().

## Spending Module Integration

When the spending module is enabled, cash-based activities are managed through the `SpendingTransactionsTab`.

- **CashActivityForm**: A specialized version of the activity form optimized for spending, including fields for `category` (taxonomy-based) and `eventId` (spending events) [apps/frontend/src/features/spending/components/cash-activity-form.tsx:62-82]().
- **Bulk Actions**: Supports bulk categorization and event tagging for multiple transactions [apps/frontend/src/features/spending/components/spending-transactions-tab.tsx:46-67]().
- **Taxonomy Binding**: Categories are resolved from `spending_categories`, `income_sources`, or `savings_categories` taxonomies [apps/frontend/src/features/spending/components/cash-activity-form.tsx:58-60]().

Sources: [apps/frontend/src/features/spending/components/spending-transactions-tab.tsx:1-140](), [apps/frontend/src/features/spending/components/cash-activity-form.tsx:1-82]().

---

# Page: Holdings, Income & Settings Pages

# Holdings, Income & Settings Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [apps/frontend/src/adapters/web/settings.test.ts](apps/frontend/src/adapters/web/settings.test.ts)
- [apps/frontend/src/adapters/web/settings.ts](apps/frontend/src/adapters/web/settings.ts)
- [apps/frontend/src/components/metric-display.tsx](apps/frontend/src/components/metric-display.tsx)
- [apps/frontend/src/components/performance-chart-mobile.tsx](apps/frontend/src/components/performance-chart-mobile.tsx)
- [apps/frontend/src/components/performance-chart.tsx](apps/frontend/src/components/performance-chart.tsx)
- [apps/frontend/src/components/startup-error.tsx](apps/frontend/src/components/startup-error.tsx)
- [apps/frontend/src/features/devices-sync/components/e2ee-setup-card.tsx](apps/frontend/src/features/devices-sync/components/e2ee-setup-card.tsx)
- [apps/frontend/src/features/devices-sync/components/pairing-flow/index.test.tsx](apps/frontend/src/features/devices-sync/components/pairing-flow/index.test.tsx)
- [apps/frontend/src/features/devices-sync/components/pairing-flow/index.tsx](apps/frontend/src/features/devices-sync/components/pairing-flow/index.tsx)
- [apps/frontend/src/features/devices-sync/components/pairing-flow/pairing-result.tsx](apps/frontend/src/features/devices-sync/components/pairing-flow/pairing-result.tsx)
- [apps/frontend/src/features/devices-sync/utils/error-messages.ts](apps/frontend/src/features/devices-sync/utils/error-messages.ts)
- [apps/frontend/src/features/spending/components/recent-activity-card.test.tsx](apps/frontend/src/features/spending/components/recent-activity-card.test.tsx)
- [apps/frontend/src/features/spending/pages/spending-budget-page.tsx](apps/frontend/src/features/spending/pages/spending-budget-page.tsx)
- [apps/frontend/src/lib/occ-symbol.ts](apps/frontend/src/lib/occ-symbol.ts)
- [apps/frontend/src/pages/activity/components/forms/fields/option-contract-fields.tsx](apps/frontend/src/pages/activity/components/forms/fields/option-contract-fields.tsx)
- [apps/frontend/src/pages/holdings/components/drillable-account-chart.tsx](apps/frontend/src/pages/holdings/components/drillable-account-chart.tsx)
- [apps/frontend/src/pages/holdings/components/holdings-mobile-filter-sheet.tsx](apps/frontend/src/pages/holdings/components/holdings-mobile-filter-sheet.tsx)
- [apps/frontend/src/pages/holdings/components/holdings-table-mobile.tsx](apps/frontend/src/pages/holdings/components/holdings-table-mobile.tsx)
- [apps/frontend/src/pages/holdings/components/holdings-table.tsx](apps/frontend/src/pages/holdings/components/holdings-table.tsx)
- [apps/frontend/src/pages/holdings/holdings-page.tsx](apps/frontend/src/pages/holdings/holdings-page.tsx)
- [apps/frontend/src/pages/income/income-history-chart.tsx](apps/frontend/src/pages/income/income-history-chart.tsx)
- [apps/frontend/src/pages/income/income-mobile-filter-sheet.tsx](apps/frontend/src/pages/income/income-mobile-filter-sheet.tsx)
- [apps/frontend/src/pages/income/income-page.tsx](apps/frontend/src/pages/income/income-page.tsx)
- [apps/frontend/src/pages/layouts/app-layout.tsx](apps/frontend/src/pages/layouts/app-layout.tsx)
- [apps/frontend/src/pages/layouts/navigation/app-navigation.tsx](apps/frontend/src/pages/layouts/navigation/app-navigation.tsx)
- [apps/frontend/src/pages/layouts/navigation/floating-navigation-bar.tsx](apps/frontend/src/pages/layouts/navigation/floating-navigation-bar.tsx)
- [apps/frontend/src/pages/layouts/navigation/mobile-navbar.tsx](apps/frontend/src/pages/layouts/navigation/mobile-navbar.tsx)
- [apps/frontend/src/pages/onboarding/onboarding-page.tsx](apps/frontend/src/pages/onboarding/onboarding-page.tsx)
- [apps/frontend/src/pages/performance/hooks/use-performance-summary.ts](apps/frontend/src/pages/performance/hooks/use-performance-summary.ts)
- [apps/frontend/src/pages/settings/accounts/accounts-page.tsx](apps/frontend/src/pages/settings/accounts/accounts-page.tsx)
- [apps/frontend/src/pages/settings/contribution-limits/contribution-limits-page.tsx](apps/frontend/src/pages/settings/contribution-limits/contribution-limits-page.tsx)
- [apps/frontend/src/pages/settings/market-data/market-data-settings.tsx](apps/frontend/src/pages/settings/market-data/market-data-settings.tsx)
- [apps/frontend/src/pages/settings/portfolios/portfolios-page.test.tsx](apps/frontend/src/pages/settings/portfolios/portfolios-page.test.tsx)
- [apps/frontend/src/pages/settings/spending/components/accounts-card.test.tsx](apps/frontend/src/pages/settings/spending/components/accounts-card.test.tsx)
- [apps/frontend/src/pages/settings/spending/components/accounts-card.tsx](apps/frontend/src/pages/settings/spending/components/accounts-card.tsx)
- [apps/frontend/src/pages/settings/spending/components/budget-overview-card.tsx](apps/frontend/src/pages/settings/spending/components/budget-overview-card.tsx)
- [apps/frontend/src/pages/settings/spending/components/categories-overview-card.tsx](apps/frontend/src/pages/settings/spending/components/categories-overview-card.tsx)
- [apps/frontend/src/pages/settings/spending/components/event-types-overview-card.tsx](apps/frontend/src/pages/settings/spending/components/event-types-overview-card.tsx)
- [apps/frontend/src/pages/settings/spending/components/format.ts](apps/frontend/src/pages/settings/spending/components/format.ts)
- [apps/frontend/src/pages/settings/spending/components/module-card.tsx](apps/frontend/src/pages/settings/spending/components/module-card.tsx)
- [apps/frontend/src/pages/settings/spending/components/overview-card.tsx](apps/frontend/src/pages/settings/spending/components/overview-card.tsx)
- [apps/frontend/src/pages/settings/spending/components/rules-overview-card.tsx](apps/frontend/src/pages/settings/spending/components/rules-overview-card.tsx)
- [apps/frontend/src/pages/settings/spending/spending-settings-page.tsx](apps/frontend/src/pages/settings/spending/spending-settings-page.tsx)
- [apps/frontend/src/routes.tsx](apps/frontend/src/routes.tsx)
- [apps/server/src/api/connect.rs](apps/server/src/api/connect.rs)
- [apps/server/src/api/device_sync.rs](apps/server/src/api/device_sync.rs)
- [apps/server/src/api/device_sync_engine.rs](apps/server/src/api/device_sync_engine.rs)
- [apps/tauri/src/commands/device_sync/engine.rs](apps/tauri/src/commands/device_sync/engine.rs)
- [apps/tauri/src/commands/device_sync/mod.rs](apps/tauri/src/commands/device_sync/mod.rs)
- [apps/tauri/src/commands/device_sync/snapshot.rs](apps/tauri/src/commands/device_sync/snapshot.rs)
- [crates/core/src/portfolio/holdings/holdings_valuation_service.rs](crates/core/src/portfolio/holdings/holdings_valuation_service.rs)
- [crates/core/src/portfolio/income/income_model.rs](crates/core/src/portfolio/income/income_model.rs)
- [crates/core/src/portfolio/income/income_service.rs](crates/core/src/portfolio/income/income_service.rs)
- [crates/device-sync/src/engine/ports.rs](crates/device-sync/src/engine/ports.rs)
- [crates/device-sync/src/engine/runtime.rs](crates/device-sync/src/engine/runtime.rs)
- [packages/ui/src/components/ui/switch.tsx](packages/ui/src/components/ui/switch.tsx)

</details>



This page details the implementation of the primary portfolio management views and the centralized settings infrastructure. These components handle data visualization for asset positions, historical income tracking, and the configuration of the local-first environment.

## Holdings Page

The `HoldingsPage` is a polymorphic view that manages standard investment positions, cash, and alternative assets (e.g., property, liabilities). It supports multi-currency display, asset classification, and manual holding management for specific account types.

### Implementation Details

- **Data Fetching**: Uses the `useHoldings` hook which interfaces with the `HoldingsService` to retrieve aggregated positions across accounts [apps/frontend/src/pages/holdings/holdings-page.tsx:69-69]().
- **Table Orchestration**:
    - **Desktop**: Utilizes `HoldingsTable`, a wrapper around the `DataTable` component from `@wealthfolio/ui` [apps/frontend/src/pages/holdings/components/holdings-table.tsx:114-114]().
    - **Mobile**: Switches to `HoldingsTableMobile`, which provides a card-based layout and a specialized `HoldingsMobileFilterSheet` [apps/frontend/src/pages/holdings/components/holdings-table-mobile.tsx:35-52]().
- **Alternative Assets**: Integrates `AlternativeHoldingsTable` for non-ticker assets like real estate or vehicles, supporting manual valuation updates via `UpdateValuationModal` [apps/frontend/src/pages/holdings/holdings-page.tsx:37-47]().
- **Currency Normalization**: The UI allows toggling between "Asset Currency" and "Base Currency" using the `showConvertedValues` state, which applies `fxRate` calculations derived from the `HoldingsValuationService` [apps/frontend/src/pages/holdings/components/holdings-table.tsx:30-51]().

### Holdings Data Flow

```mermaid
graph TD
    subgraph "Frontend Space"
        HP["HoldingsPage (holdings-page.tsx)"]
        HT["HoldingsTable (holdings-table.tsx)"]
        HM["HoldingsTableMobile (holdings-table-mobile.tsx)"]
        UH["useHoldings (Hook)"]
    end

    subgraph "Backend Space (Rust)"
        HS["HoldingsService (crates/core)"]
        HVS["HoldingsValuationService (crates/core)"]
        DB[("SQLite (wealthfolio.db)")]
    end

    HP --> UH
    UH -- "IPC/REST" --> HS
    HS --> HVS
    HVS --> DB
    HP --> HT
    HP --> HM
```
Sources: [apps/frontend/src/pages/holdings/holdings-page.tsx:55-136](), [apps/frontend/src/pages/holdings/components/holdings-table.tsx:53-77](), [crates/core/src/portfolio/holdings/holdings_valuation_service.rs:1-20]()

## Income Page

The `IncomePage` provides analytics on cash flows generated by the portfolio (dividends, interest, etc.). It visualizes these flows using a composed chart showing monthly performance vs. cumulative totals.

### Key Components

- **IncomeHistoryChart**: A Recharts-based `ComposedChart` that renders monthly income as `Bar` elements and cumulative income as an `Area` overlay [apps/frontend/src/pages/income/income-history-chart.tsx:22-22]().
- **Tick Alignment**: Uses `getNiceTicks` and `getAlignedTicks` to ensure that the primary Y-axis (monthly) and secondary Y-axis (cumulative) gridlines align perfectly despite different scales [apps/frontend/src/pages/income/income-history-chart.tsx:40-52]().
- **Account Drilldown**: Supports a `viewMode` toggle between "Combined" and "By Account", allowing users to see which specific accounts contribute to the income stream [apps/frontend/src/pages/income/income-history-chart.tsx:86-86]().

### Performance Visualization

For mobile devices, the `PerformanceChartMobile` uses an aggressive `getTickInterval` algorithm to thin X-axis labels based on the date range (e.g., showing only years for >36 month spans) to maintain readability on small screens [apps/frontend/src/components/performance-chart-mobile.tsx:38-53]().

Sources: [apps/frontend/src/pages/income/income-history-chart.tsx:77-111](), [apps/frontend/src/pages/income/income-page.tsx:1-50](), [crates/core/src/portfolio/income/income_service.rs:1-15]()

## Settings Infrastructure

The settings system is organized into a nested layout managed by `SettingsLayout` and defined in the central routing configuration [apps/frontend/src/routes.tsx:127-145]().

### Configuration Categories

| Category | Page Component | Responsibility |
| :--- | :--- | :--- |
| **Accounts** | `SettingsAccountsPage` | CRUD for brokerage/bank accounts and manual tracking accounts [apps/frontend/src/pages/settings/accounts/accounts-page.tsx:1-20](). |
| **Portfolios** | `PortfoliosPage` | Logical grouping of accounts for aggregate reporting. |
| **Market Data** | `MarketDataSettingsPage` | Provider configuration (Yahoo, AlphaVantage) and API key management [apps/frontend/src/pages/settings/market-data/market-data-settings.tsx:1-30](). |
| **Device Sync** | `ConnectSettingsPage` | E2EE pairing and cloud sync orchestration [apps/frontend/src/pages/settings/wealthfolio-connect/connect-settings-page.tsx:1-20](). |
| **Spending** | `SpendingSettingsPage` | Categories, rules, and budget limits [apps/frontend/src/pages/settings/spending/spending-settings-page.tsx:1-20](). |

### Device Sync & Pairing Flow

The `PairingFlow` component orchestrates the "Issuer" (trusted device) and "Claimer" (new device) roles during the End-to-End Encrypted (E2EE) setup [apps/frontend/src/features/devices-sync/components/pairing-flow/index.tsx:52-91]().

1. **Issuer Role**: Generates a `pairingCode` and displays a QR code. It waits for the `verify_sas` step to confirm the Short Authentication String [apps/frontend/src/features/devices-sync/components/pairing-flow/index.tsx:94-183]().
2. **Claimer Role**: Enters the code, verifies the SAS, and performs a `bootstrap` if the local database is empty or requires overwriting [apps/frontend/src/features/devices-sync/components/pairing-flow/index.tsx:186-210]().
3. **Rust Backend**: The `device_sync_engine.rs` handles the actual transport, using a `CredentialStore` to persist the `SyncIdentity` (Device ID + Root Key) [apps/server/src/api/device_sync_engine.rs:184-196]().

### Settings Data Flow Diagram

```mermaid
graph LR
    subgraph "UI Layer"
        SL["SettingsLayout"]
        GP["GeneralSettingsPage"]
        MDP["MarketDataSettingsPage"]
        CSP["ConnectSettingsPage"]
    end

    subgraph "Adapter Layer"
        SA["SettingsAdapter (IPC/REST)"]
    end

    subgraph "Core Layer"
        SC["ServiceContext"]
        QS["QuoteService"]
        DS["DeviceSyncEngine"]
    end

    SL --> GP & MDP & CSP
    GP & MDP & CSP --> SA
    SA --> SC
    MDP --> QS
    CSP --> DS
```
Sources: [apps/frontend/src/pages/settings/settings-layout.tsx:1-20](), [apps/tauri/src/commands/device_sync/mod.rs:1-50](), [apps/server/src/api/connect.rs:23-32]()

## Mobile Optimization

The frontend uses a `shouldUseMobileNavigation` flag to switch between a sidebar-based desktop layout and a bottom-nav/swipe-based mobile layout [apps/frontend/src/pages/layouts/app-layout.tsx:40-41]().

- **SwipablePage**: Used in Holdings and Income pages to allow horizontal swiping between tabs (e.g., "Investments" vs "Alternative Assets") [apps/frontend/src/pages/holdings/holdings-page.tsx:7-7]().
- **MobileNavBar**: Provides the primary navigation touchpoints for mobile users [apps/frontend/src/pages/layouts/navigation/mobile-navbar.tsx:1-19]().

Sources: [apps/frontend/src/pages/layouts/app-layout.tsx:22-127](), [apps/frontend/src/hooks/use-platform.ts:1-20]()

---

# Page: Addon System

# Addon System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/adapters/shared/goals.ts](apps/frontend/src/adapters/shared/goals.ts)
- [apps/frontend/src/addons/addons-runtime-context.ts](apps/frontend/src/addons/addons-runtime-context.ts)
- [apps/frontend/src/addons/type-bridge.ts](apps/frontend/src/addons/type-bridge.ts)
- [apps/tauri/src/commands/addon.rs](apps/tauri/src/commands/addon.rs)
- [apps/tauri/src/menu.rs](apps/tauri/src/menu.rs)
- [crates/ai/src/tools/goals.rs](crates/ai/src/tools/goals.rs)
- [crates/core/src/addons/service.rs](crates/core/src/addons/service.rs)
- [crates/core/src/addons/tests.rs](crates/core/src/addons/tests.rs)
- [docs/addons/addon-api-reference.md](docs/addons/addon-api-reference.md)
- [docs/addons/addon-architecture.md](docs/addons/addon-architecture.md)
- [docs/addons/index.md](docs/addons/index.md)
- [packages/addon-sdk/CHANGELOG.md](packages/addon-sdk/CHANGELOG.md)
- [packages/addon-sdk/README.md](packages/addon-sdk/README.md)
- [packages/addon-sdk/src/data-types.ts](packages/addon-sdk/src/data-types.ts)
- [packages/addon-sdk/src/goal-progress.ts](packages/addon-sdk/src/goal-progress.ts)
- [packages/addon-sdk/src/host-api.ts](packages/addon-sdk/src/host-api.ts)
- [packages/addon-sdk/src/index.ts](packages/addon-sdk/src/index.ts)
- [packages/addon-sdk/src/permissions.ts](packages/addon-sdk/src/permissions.ts)

</details>



The Addon System provides a secure, type-safe extensibility framework for third-party developers to enhance Wealthfolio with custom analytics, visualizations, and integrations. It is built on a sandboxed architecture that bridges the React-based frontend with the Rust-based core while maintaining strict user-controlled permissions.

## Architecture Overview

The system is divided into a development-time SDK and a production-time runtime. Addons are distributed as ZIP archives containing a `manifest.json` and a JavaScript bundle.

### System Entity Mapping

The following diagram bridges the high-level concepts to specific code entities across the SDK, Frontend, and Rust Core.

**Addon System Bridge**
```mermaid
graph TD
    subgraph "SDK Space (packages/addon-sdk)"
        SDK["@wealthfolio/addon-sdk"]
        Manifest["AddonManifest [manifest.ts]"]
        HAPI["HostAPI [host-api.ts]"]
    end

    subgraph "Runtime Space (apps/frontend)"
        RTC["AddonRuntimeContext [addons-runtime-context.ts]"]
        Bridge["createSDKHostAPIBridge [type-bridge.ts]"]
        Nav["dynamicNavItems [addons-runtime-context.ts]"]
    end

    subgraph "Core Space (crates/core)"
        AS["AddonService [addons/service.rs]"]
        PD["detect_addon_permissions [addons/service.rs]"]
        AM["AddonManifest [addons/models.rs]"]
    end

    SDK -- "defines" --> Manifest
    Manifest -- "parsed by" --> AM
    RTC -- "uses" --> Bridge
    Bridge -- "maps to" --> HAPI
    AS -- "runs" --> PD
```
Sources: [packages/addon-sdk/src/manifest.ts:47-56](), [apps/frontend/src/addons/addons-runtime-context.ts:167-217](), [crates/core/src/addons/service.rs:150-153]()

## Key Components

### 1. Addon SDK & Developer Tools
The SDK provides the contract between the host and the addon. It includes comprehensive TypeScript definitions for Wealthfolio's domain models (Accounts, Activities, Holdings) and the `HostAPI` interface.

*   **Host API**: Organized by domain (e.g., `AccountsAPI`, `PortfolioAPI`, `MarketDataAPI`) [packages/addon-sdk/src/host-api.ts:57-229]().
*   **Permissions**: A granular system where functions are categorized by `RiskLevel` (low, medium, high) [packages/addon-sdk/src/permissions.ts:8-12]().
*   **Lifecycle**: Addons export an `enable(ctx: AddonContext)` function to initialize and register cleanup via `ctx.onDisable` [packages/addon-sdk/src/index.ts:103-107]().

For details, see [Addon SDK & Developer Tools](#12.1).

### 2. Addon Runtime & Host Integration
The runtime manages the execution of addons within the Wealthfolio shell. It handles the dynamic registration of UI elements and enforces security boundaries.

*   **Type Bridge**: Maps internal application commands to the public SDK interfaces [apps/frontend/src/addons/type-bridge.ts:53-196]().
*   **Dynamic UI**: Allows addons to inject sidebar items via `sidebar.addItem` and register custom pages via `router.add` [apps/frontend/src/addons/addons-runtime-context.ts:169-213]().
*   **Static Analysis**: The Rust backend performs static analysis of addon code during installation to detect undeclared API usage [crates/core/src/addons/service.rs:150-250]().

For details, see [Addon Runtime & Host Integration](#12.2).

## Data Flow: Addon Interaction

The diagram below illustrates how an addon interacts with the Wealthfolio core via the `AddonContext`.

**Addon Execution Flow**
```mermaid
sequenceDiagram
    participant A as Addon (JS Bundle)
    participant RTC as AddonRuntimeContext
    participant TB as TypeBridge
    participant C as Rust Core (Tauri Commands)

    Note over A: enable(ctx) called
    A->>RTC: ctx.sidebar.addItem({ label: "My Addon" })
    RTC->>RTC: Update dynamicNavItems Map
    A->>RTC: ctx.api.portfolio.getHoldings(id)
    RTC->>TB: createSDKHostAPIBridge call
    TB->>C: invoke("get_holdings", { accountId })
    C-->>TB: Vec<Holding>
    TB-->>A: Promise<Holding[]>
```
Sources: [apps/frontend/src/addons/addons-runtime-context.ts:167-253](), [apps/frontend/src/addons/type-bridge.ts:218-221](), [apps/frontend/src/adapters/shared/goals.ts:16-23]()

## Security Model

The system operates on a "Declared + Detected" permission model:
1.  **Declared**: The developer specifies required permissions in `manifest.json` [packages/addon-sdk/src/manifest.ts:191-203]().
2.  **Detected**: The `AddonService` in the Rust core scans the JavaScript bundle for function calls matching known API patterns [crates/core/src/addons/service.rs:150-210]().
3.  **Enforcement**: The user must explicitly grant these permissions during installation or activation.

Sources: [packages/addon-sdk/src/permissions.ts:55-210](), [crates/core/src/addons/service.rs:150-250](), [crates/core/src/addons/tests.rs:120-147]()

---

# Page: Addon SDK & Developer Tools

# Addon SDK & Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [apps/frontend/src/adapters/shared/goals.ts](apps/frontend/src/adapters/shared/goals.ts)
- [apps/frontend/src/addons/addons-runtime-context.ts](apps/frontend/src/addons/addons-runtime-context.ts)
- [apps/frontend/src/addons/type-bridge.ts](apps/frontend/src/addons/type-bridge.ts)
- [apps/frontend/src/pages/settings/about/about-page.tsx](apps/frontend/src/pages/settings/about/about-page.tsx)
- [crates/ai/src/tools/goals.rs](crates/ai/src/tools/goals.rs)
- [docs/addons/addon-api-reference.md](docs/addons/addon-api-reference.md)
- [docs/addons/addon-architecture.md](docs/addons/addon-architecture.md)
- [docs/addons/addon-getting-started.md](docs/addons/addon-getting-started.md)
- [docs/addons/addons-overview.md](docs/addons/addons-overview.md)
- [docs/addons/index.md](docs/addons/index.md)
- [docs/self-host/README.md](docs/self-host/README.md)
- [docs/self-host/proxmox/README.md](docs/self-host/proxmox/README.md)
- [docs/self-host/unraid/README.md](docs/self-host/unraid/README.md)
- [packages/addon-sdk/CHANGELOG.md](packages/addon-sdk/CHANGELOG.md)
- [packages/addon-sdk/README.md](packages/addon-sdk/README.md)
- [packages/addon-sdk/src/data-types.ts](packages/addon-sdk/src/data-types.ts)
- [packages/addon-sdk/src/goal-progress.ts](packages/addon-sdk/src/goal-progress.ts)
- [packages/addon-sdk/src/host-api.ts](packages/addon-sdk/src/host-api.ts)
- [packages/addon-sdk/src/index.ts](packages/addon-sdk/src/index.ts)
- [packages/addon-sdk/src/permissions.ts](packages/addon-sdk/src/permissions.ts)

</details>



This page details the Wealthfolio Addon SDK (`@wealthfolio/addon-sdk`) and the associated developer tools (`@wealthfolio/addon-dev-tools`). It covers the core components of the SDK, including `host-api.ts`, `data-types.ts`, `permissions.ts`, and `goal-progress.ts`. Furthermore, it explains the functionality of the CLI for scaffolding and running a development server with hot reload, the addon manifest format, and the overall workflow for getting started with addon development.

## @wealthfolio/addon-sdk

The `@wealthfolio/addon-sdk` package provides a TypeScript-first interface for building secure and feature-rich addons for Wealthfolio [packages/addon-sdk/README.md:9-10](). It offers type safety, comprehensive permission management, and seamless integration with the Wealthfolio application.

Sources: [packages/addon-sdk/README.md:9-10]()

### Core Components

The SDK is structured into several key modules:

#### `host-api.ts`

This file defines the `HostAPI` interface, which is the primary way addons interact with the Wealthfolio application's core functionality [packages/addon-sdk/src/host-api.ts:1-4](). It provides comprehensive access to various domains such as accounts, portfolio, activities, market data, and settings. Each domain is exposed through a dedicated interface (e.g., `AccountsAPI`, `PortfolioAPI`, `ActivitiesAPI`).

For example, to get all accounts, an addon would call `ctx.api.accounts.getAll()` [packages/addon-sdk/src/host-api.ts:62-62](). To create an activity, it would use `ctx.api.activities.create()` [packages/addon-sdk/src/host-api.ts:163-163](). The `HostAPI` also includes methods for event listening, file operations, and managing secrets.

```typescript
export interface HostAPI {
  accounts: AccountsAPI;
  activities: ActivitiesAPI;
  marketData: MarketDataAPI;
  portfolio: PortfolioAPI;
  settings: SettingsAPI;
  secrets: SecretsAPI;
  events: EventsAPI;
  files: FilesAPI;
  navigation: NavigationAPI;
  query: QueryAPI;
  logger: LoggerAPI;
  toast: ToastAPI;
  goals: GoalsAPI;
  contributionLimits: ContributionLimitsAPI;
  currency: CurrencyAPI;
  assets: AssetsAPI;
  quotes: QuotesAPI;
  performance: PerformanceAPI;
  snapshots: SnapshotsAPI;
}
```
Sources: [packages/addon-sdk/src/host-api.ts:1-4](), [packages/addon-sdk/src/host-api.ts:62-62](), [packages/addon-sdk/src/host-api.ts:163-163]()

#### `data-types.ts`

This module contains a comprehensive set of TypeScript data types that mirror the main application's internal types [packages/addon-sdk/src/data-types.ts:1-4](). This ensures compatibility and type safety when addons interact with Wealthfolio data. It defines types for:
*   `ActivityType`, `ActivityStatus`, `ActivitySubtype` [packages/addon-sdk/src/data-types.ts:7-101]()
*   `AssetKind`, `QuoteMode`, `DataSource`, `AccountType`, `HoldingType` [packages/addon-sdk/src/data-types.ts:103-147]()
*   Core entities like `Account`, `Activity`, `Asset`, `Holding`, `Goal`, `Quote`, `Settings`, etc. [packages/addon-sdk/src/data-types.ts:152-170]()

These types are crucial for defining the input and output of `HostAPI` functions, allowing developers to work with Wealthfolio data in a structured and predictable manner.

Sources: [packages/addon-sdk/src/data-types.ts:1-4](), [packages/addon-sdk/src/data-types.ts:7-101](), [packages/addon-sdk/src/data-types.ts:103-147](), [packages/addon-sdk/src/data-types.ts:152-170]()

#### `permissions.ts`

The `permissions.ts` file defines the permission system for Wealthfolio addons [packages/addon-sdk/src/permissions.ts:1-3](). This system is critical for security, ensuring that addons only access the data and functionality they explicitly request and are granted by the user.

Key interfaces and types include:
*   `RiskLevel`: Defines the security risk associated with an operation (`low`, `medium`, `high`) [packages/addon-sdk/src/permissions.ts:8-8]().
*   `FunctionPermission`: Tracks whether a specific API function was declared in the manifest or detected by static analysis [packages/addon-sdk/src/permissions.ts:11-22]().
*   `Permission`: Represents a requested permission, including its category, functions, and purpose [packages/addon-sdk/src/permissions.ts:27-34]().
*   `PermissionCategory`: Groups related API functions and assigns a `riskLevel` [packages/addon-sdk/src/permissions.ts:39-50]().

The `PERMISSION_CATEGORIES` array lists all predefined categories like `accounts`, `portfolio`, `activities`, `market-data`, `settings`, `secrets`, and `ui`, each with its associated functions and risk level [packages/addon-sdk/src/permissions.ts:55-210](). Helper functions like `getFunctionRiskLevel` and `isPermissionRequired` are provided for permission management [packages/addon-sdk/src/permissions.ts:252-260]().

Sources: [packages/addon-sdk/src/permissions.ts:1-3](), [packages/addon-sdk/src/permissions.ts:8-8](), [packages/addon-sdk/src/permissions.ts:11-22](), [packages/addon-sdk/src/permissions.ts:27-34](), [packages/addon-sdk/src/permissions.ts:39-50](), [packages/addon-sdk/src/permissions.ts:55-210](), [packages/addon-sdk/src/permissions.ts:252-260]()

#### `goal-progress.ts`

This module provides the `calculateGoalProgress` function, which is used to determine the progress of a financial goal [packages/addon-sdk/src/goal-progress.ts:1-3](). It takes a `Goal` object and an array of `GoalAllocation` objects as input.

The function calculates the total allocated amount towards a goal and compares it against the goal's target amount to determine the progress percentage. It also provides the remaining amount needed to reach the goal. This utility is essential for addons that need to display or analyze goal progress.

Sources: [packages/addon-sdk/src/goal-progress.ts:1-3]()

### SDK Architecture Diagram

```mermaid
graph TD
    subgraph "Wealthfolio Addon"
        A[Addon Entry Point (enable function)] --> B{AddonContext}
        B --> C[ctx.api: HostAPI]
        B --> D[ctx.sidebar: SidebarAPI]
        B --> E[ctx.router: RouterAPI]
        B --> F[ctx.onDisable: Cleanup]
        C --> C1[AccountsAPI]
        C --> C2[ActivitiesAPI]
        C --> C3[MarketDataAPI]
        C --> C4[PortfolioAPI]
        C --> C5[SettingsAPI]
        C --> C6[SecretsAPI]
        C --> C7[EventsAPI]
        C --> C8[FilesAPI]
        C --> C9[NavigationAPI]
        C --> C10[QueryAPI]
        C --> C11[LoggerAPI]
        C --> C12[ToastAPI]
        C --> C13[GoalsAPI]
        C --> C14[ContributionLimitsAPI]
        C --> C15[CurrencyAPI]
        C --> C16[AssetsAPI]
        C --> C17[QuotesAPI]
        C --> C18[PerformanceAPI]
        C --> C19[SnapshotsAPI]
        C13 --> C13a[calculateGoalProgress]
    end

    subgraph "Wealthfolio Host Application"
        H[Host Runtime] --> I[Addon Runtime Context]
        I --> J[InternalHostAPI (type-bridge.ts)]
        J --> K[Core Application Adapters]
        K --> L[Wealthfolio Backend Services]
        I --> M[Dynamic Sidebar Management]
        I --> N[Dynamic Route Management]
        I --> O[Permission Enforcement]
    end

    C -- "Calls" --> J
    D -- "Adds/Removes UI" --> M
    E -- "Registers Routes" --> N
    C13a -- "Uses" --> P[Goal Data (data-types.ts)]
    C -- "Uses" --> Q[Data Types (data-types.ts)]
    C -- "Requires" --> R[Permissions (permissions.ts)]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style F fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#afa,stroke:#333,stroke-width:2px
    style I fill:#afa,stroke:#333,stroke-width:2px
    style J fill:#afa,stroke:#333,stroke-width:2px
    style K fill:#afa,stroke:#333,stroke-width:2px
    style L fill:#afa,stroke:#333,stroke-width:2px
    style M fill:#afa,stroke:#333,stroke-width:2px
    style N fill:#afa,stroke:#333,stroke-width:2px
    style O fill:#afa,stroke:#333,stroke-width:2px
    style P fill:#ffc,stroke:#333,stroke-width:1px
    style Q fill:#ffc,stroke:#333,stroke-width:1px
    style R fill:#ffc,stroke:#333,stroke-width:1px
```
**Diagram 1: Addon SDK Interaction with Wealthfolio Host**

This diagram illustrates how an addon, through the `AddonContext` provided by the SDK, interacts with the Wealthfolio host application. The `HostAPI` acts as a bridge, calling into the `InternalHostAPI` within the host's addon runtime, which then dispatches to the core application adapters and backend services. UI-related APIs (`SidebarAPI`, `RouterAPI`) directly influence the host's UI management. Permissions and data types are foundational to these interactions.

Sources: [packages/addon-sdk/src/host-api.ts](), [packages/addon-sdk/src/data-types.ts](), [packages/addon-sdk/src/permissions.ts](), [packages/addon-sdk/src/goal-progress.ts](), [apps/frontend/src/addons/type-bridge.ts](), [apps/frontend/src/addons/addons-runtime-context.ts]()

## @wealthfolio/addon-dev-tools CLI

The `@wealthfolio/addon-dev-tools` package provides a command-line interface (CLI) to streamline addon development.

### Scaffolding

The CLI includes a `create` command to scaffold a new addon project [docs/addons/addon-getting-started.md:56-56](). This command sets up a basic project structure with essential files like `manifest.json`, `src/addon.tsx`, `package.json`, `vite.config.ts`, and `tsconfig.json` [docs/addons/addon-getting-started.md:63-80](). This allows developers to quickly get started without manual setup.

Example usage:
```bash
npx @wealthfolio/addon-dev-tools create hello-world-addon
```
Sources: [docs/addons/addon-getting-started.md:56-56](), [docs/addons/addon-getting-started.md:63-80]()

### Dev Server with Hot Reload

The `pnpm dev:server` command starts a development server for the addon [docs/addons/addon-getting-started.md:156-156](). This server provides a hot reload feature, which automatically rebuilds and reloads the addon in the Wealthfolio application when changes are detected in the `src/` directory [docs/addons/addon-getting-started.md:169-173](). This significantly speeds up the development cycle by providing instant feedback on code changes.

To enable this, Wealthfolio must be run in addon development mode using `VITE_ENABLE_ADDON_DEV_MODE=true pnpm tauri dev` [docs/addons/addon-getting-started.md:36-36](). This mode also enables better error messages, debugging, automatic addon discovery, and console logging [docs/addons/addon-getting-started.md:40-44]().

Sources: [docs/addons/addon-getting-started.md:156-156](), [docs/addons/addon-getting-started.md:169-173](), [docs/addons/addon-getting-started.md:36-36](), [docs/addons/addon-getting-started.md:40-44]()

## Addon Manifest Format

The `manifest.json` file is central to every Wealthfolio addon. It defines metadata about the addon and, crucially, its requested permissions [packages/addon-sdk/README.md:174-175]().

### Required Fields

| Field     | Type     | Description                                    |
| --------- | -------- | ---------------------------------------------- |
| `id`      | `string` | Unique identifier (lowercase, hyphens allowed) |
| `name`    | `string` | Human-readable addon name                      |
| `version` | `string` | Semantic version (e.g., "1.0.0")               |

Sources: [packages/addon-sdk/README.md:207-212]()

### Optional Fields

The manifest can also include optional fields such as `description`, `author`, `homepage`, `license`, `main` (entry point), `sdkVersion`, `minWealthfolioVersion`, `keywords`, and `icon` [packages/addon-sdk/README.md:215-220]().

### Permissions

The `permissions` field is an array of objects, where each object specifies a `category`, a list of `functions` within that category, and a `purpose` explaining why the addon needs those permissions [packages/addon-sdk/README.md:191-202](). This explicit declaration is a core part of Wealthfolio's security model.

Example `manifest.json` snippet:
```json
{
  "id": "investment-fees-tracker",
  "name": "Investment Fees Tracker",
  "version": "1.0.0",
  "description": "Track and analyze investment fees across your portfolio",
  "author": "Your Name",
  "homepage": "https://github.com/yourname/investment-fees-tracker",
  "license": "MIT",
  "main": "dist/addon.js",
  "sdkVersion": "1.0.0",
  "minWealthfolioVersion": "1.0.0",
  "keywords": ["portfolio", "fees", "tracking", "analytics"],
  "icon": "data:image/svg+xml;base64,...",
  "permissions": [
    {
      "category": "portfolio",
      "functions": ["getHoldings"],
      "purpose": "Access portfolio data to calculate fee analytics"
    },
    {
      "category": "activities",
      "functions": ["getAll"],
      "purpose": "Analyze transaction history for fee calculations"
    }
  ]
}
```
Sources: [packages/addon-sdk/README.md:174-175](), [packages/addon-sdk/README.md:207-212](), [packages/addon-sdk/README.md:215-220](), [packages/addon-sdk/README.md:191-202]()

## Addon Getting Started Workflow

The recommended workflow for developing Wealthfolio addons involves several steps to ensure a smooth development experience with live reloading and proper testing.

### Prerequisites

Before starting, ensure Node.js (version 20+), pnpm, and basic TypeScript/React knowledge are in place [docs/addons/addon-getting-started.md:14-16](). A code editor like VS Code is recommended [docs/addons/addon-getting-started.md:20-20]().

### Start Wealthfolio in Addon Development Mode

For the best development experience, clone the Wealthfolio repository and start the application in addon development mode:
```bash
git clone https://github.com/wealthfolio/wealthfolio.git
cd wealthfolio
pnpm install
VITE_ENABLE_ADDON_DEV_MODE=true pnpm tauri dev
```
This command enables live addon reload, improved error messages, automatic addon discovery, and console logging [docs/addons/addon-getting-started.md:36-44]().

### Create New Addon

Use the `@wealthfolio/addon-dev-tools` CLI to scaffold a new addon:
```bash
cd ~/Documents/WealthfolioAddons
npx @wealthfolio/addon-dev-tools create my-addon
cd my-addon
pnpm install
```
This generates a standard project structure [docs/addons/addon-getting-started.md:63-80]().

### Implement Addon Logic

The main addon logic resides in `src/addon.tsx` (or `src/index.ts`). Addons export an `enable` function that receives an `AddonContext` object [packages/addon-sdk/README.md:99-99](). This context provides access to the `HostAPI`, `SidebarAPI`, `RouterAPI`, and an `onDisable` callback for cleanup [packages/addon-sdk/README.md:11-16]().

Example of `src/addon.tsx`:
```typescript
import React from 'react';
import type { AddonContext } from '@wealthfolio/addon-sdk';
import { Icons } from '@wealthfolio/ui';

function HelloWorldPage() { /* ... */ }

export default function enable(ctx: AddonContext) {
  const sidebarItem = ctx.sidebar.addItem({ /* ... */ });
  ctx.router.add({ /* ... */ });
  ctx.api.logger.info('Hello World addon loaded');

  return {
    disable() {
      sidebarItem.remove();
      ctx.api.logger.info('Hello World addon disabled');
    }
  };
}
```
Sources: [docs/addons/addon-getting-started.md:106-151](), [docs/addons/addon-getting-started.md:36-44](), [docs/addons/addon-getting-started.md:63-80](), [packages/addon-sdk/README.md:99-99](), [packages/addon-sdk/README.md:11-16]()

### Start Development Server

Run the addon's development server:
```bash
pnpm dev:server
```
This command watches for file changes in `src/`, performs fast rebuilds with Vite, and enables Hot Module Replacement (HMR) [docs/addons/addon-getting-started.md:169-173](). The Wealthfolio application, running in dev mode, will automatically discover and reload the addon.

### Data Access

Addons can access Wealthfolio data using the `HostAPI` via `ctx.api`. It's recommended to use TanStack Query for data fetching and caching [docs/addons/addon-getting-started.md:198-199]().

Example of data access using TanStack Query:
```typescript
import { useQuery } from '@tanstack/react-query';
// ...
function HelloWorldPage({ ctx }: { ctx: AddonContext }) {
  const { data: accounts = [], isLoading } = useQuery<Account[]>({
    queryKey: ['accounts'],
    queryFn: () => ctx.api.accounts.getAll(),
    onError: (error) => {
      ctx.api.logger.error('Failed to load accounts:', error);
    },
    staleTime: 5 * 60 * 1000, // 5 minutes
    refetchOnWindowFocus: false,
  });
  // ...
}
```
Sources: [docs/addons/addon-getting-started.md:198-199](), [docs/addons/addon-getting-started.md:210-229]()

### Addon Development Workflow

```mermaid
graph TD
    A[Developer] --> B{npx @wealthfolio/addon-dev-tools create <addon-name>}
    B --> C[Scaffolded Addon Project]
    C --> D[Edit manifest.json]
    D --> E[Implement Addon Logic in src/addon.tsx]
    E --> F{pnpm dev:server (in addon project)}
    F -- "Watches for changes" --> E
    F -- "Serves addon bundle" --> G[Wealthfolio Host Application (VITE_ENABLE_ADDON_DEV_MODE=true pnpm tauri dev)]
    G -- "Discovers & Loads Addon" --> H[Addon UI/Functionality in Wealthfolio]
    E -- "Uses ctx.api" --> I[HostAPI (host-api.ts)]
    I -- "Requires" --> J[Permissions (permissions.ts)]
    I -- "Exchanges" --> K[Data Types (data-types.ts)]
    I -- "Calculates" --> L[Goal Progress (goal-progress.ts)]
    G -- "Hot Reloads" --> H
    H -- "User Interaction" --> E

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#afa,stroke:#333,stroke-width:2px
    style H fill:#afa,stroke:#333,stroke-width:2px
    style I fill:#ffc,stroke:#333,stroke-width:1px
    style J fill:#ffc,stroke:#333,stroke-width:1px
    style K fill:#ffc,stroke:#333,stroke-width:1px
    style L fill:#ffc,stroke:#333,stroke-width:1px
```
**Diagram 2: Addon Development Workflow**

This diagram illustrates the typical development workflow for a Wealthfolio addon. The developer uses the `addon-dev-tools` CLI to scaffold a project, then iteratively develops the addon while running a local development server. The Wealthfolio host application, running in a special development mode, consumes the addon bundle and provides hot-reloading capabilities. The SDK components (`HostAPI`, `permissions.ts`, `data-types.ts`, `goal-progress.ts`) are integral to the addon's interaction with the host.

Sources: [docs/addons/addon-getting-started.md](), [packages/addon-sdk/src/host-api.ts](), [packages/addon-sdk/src/data-types.ts](), [packages/addon-sdk/src/permissions.ts](), [packages/addon-sdk/src/goal-progress.ts]()

---

# Page: Addon Runtime & Host Integration

# Addon Runtime & Host Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/adapters/shared/goals.ts](apps/frontend/src/adapters/shared/goals.ts)
- [apps/frontend/src/addons/addons-runtime-context.ts](apps/frontend/src/addons/addons-runtime-context.ts)
- [apps/frontend/src/addons/type-bridge.ts](apps/frontend/src/addons/type-bridge.ts)
- [apps/tauri/src/commands/addon.rs](apps/tauri/src/commands/addon.rs)
- [apps/tauri/src/menu.rs](apps/tauri/src/menu.rs)
- [crates/ai/src/tools/goals.rs](crates/ai/src/tools/goals.rs)
- [crates/core/src/addons/service.rs](crates/core/src/addons/service.rs)
- [crates/core/src/addons/tests.rs](crates/core/src/addons/tests.rs)
- [docs/addons/addon-api-reference.md](docs/addons/addon-api-reference.md)
- [docs/addons/addon-architecture.md](docs/addons/addon-architecture.md)
- [docs/addons/index.md](docs/addons/index.md)
- [packages/addon-sdk/CHANGELOG.md](packages/addon-sdk/CHANGELOG.md)
- [packages/addon-sdk/README.md](packages/addon-sdk/README.md)
- [packages/addon-sdk/src/data-types.ts](packages/addon-sdk/src/data-types.ts)
- [packages/addon-sdk/src/goal-progress.ts](packages/addon-sdk/src/goal-progress.ts)
- [packages/addon-sdk/src/host-api.ts](packages/addon-sdk/src/host-api.ts)
- [packages/addon-sdk/src/index.ts](packages/addon-sdk/src/index.ts)
- [packages/addon-sdk/src/permissions.ts](packages/addon-sdk/src/permissions.ts)

</details>



The Addon Runtime serves as the bridge between third-party addon code and the Wealthfolio host application. It provides a secure, sandboxed environment where addons can access portfolio data, register navigation items, and add custom UI routes while adhering to a strict permission system.

## Host-Side Runtime Architecture

The runtime is managed on the frontend by the `addons-runtime-context.ts`, which generates a scoped `AddonContext` for each enabled addon. This context provides the addon with access to the `HostAPI`, navigation management, and secure storage.

### Data Flow & Type Bridge

Because the internal application types often contain complex entities (like Decimal objects or platform-specific metadata), the `type-bridge.ts` utility converts these into clean, plain-object TypeScript interfaces defined in the SDK.

- **InternalHostAPI**: An internal interface that matches the application's command signatures [apps/frontend/src/addons/type-bridge.ts:53-196]().
- **createSDKHostAPIBridge**: Maps these internal functions to the public-facing `HostAPI` provided to addons [apps/frontend/src/addons/addons-runtime-context.ts:218-285]().

### Host Integration Diagram

The following diagram illustrates how an addon interacts with the host application through the runtime bridge.

**Addon to Host Communication Flow**
```mermaid
graph TD
    subgraph "Addon Space (Iframe/Sandbox)"
        A["Addon Code"] -- "calls" --> B["AddonContext.api"]
    end

    subgraph "Frontend Runtime (Host)"
        B -- "invokes" --> C["createSDKHostAPIBridge"]
        C -- "transforms types" --> D["InternalHostAPI"]
        D -- "calls" --> E["@/adapters (Commands)"]
    end

    subgraph "Rust Backend (Core)"
        E -- "Tauri Invoke" --> F["Tauri Command Handler"]
        F -- "calls" --> G["AddonService"]
        G -- "accesses" --> H[("SQLite DB")]
    end

    subgraph "UI Registry"
        A -- "ctx.sidebar.addItem" --> I["dynamicNavItems (Map)"]
        A -- "ctx.router.add" --> J["dynamicRoutes (Map)"]
    end
```
Sources: [apps/frontend/src/addons/addons-runtime-context.ts:167-213](), [apps/frontend/src/addons/type-bridge.ts:53-196]()

## Permission Detection & Enforcement

Wealthfolio employs a dual-layered permission system: **Declaration** (in `manifest.json`) and **Detection** (via static analysis of the addon's source code).

### Categories and Risk Levels
Permissions are grouped into categories, each assigned a `RiskLevel` (`low`, `medium`, or `high`) [packages/addon-sdk/src/permissions.ts:8-50]().

| Category | Risk Level | Example Functions |
| :--- | :--- | :--- |
| `accounts` | High | `getAll`, `create` |
| `portfolio` | High | `getHoldings`, `recalculate` |
| `secrets` | High | `set`, `get`, `delete` |
| `market-data`| Low | `searchTicker`, `fetchDividends` |
| `ui` | Low | `sidebar.addItem`, `router.add` |

Sources: [packages/addon-sdk/src/permissions.ts:55-210]()

### Backend Static Analysis
The Rust core includes a `detect_addon_permissions` function that scans the addon's source files for API call patterns to identify undeclared permission requirements [crates/core/src/addons/service.rs:150-182]().

**Permission Detection Logic**
```mermaid
graph LR
    subgraph "Rust AddonService"
        files["AddonFile[]"] --> scanner["detect_addon_permissions"]
        scanner --> patterns["Permission Patterns"]
        patterns -- "match ctx.api.portfolio" --> port["Portfolio Category"]
        patterns -- "match ctx.sidebar" --> ui["UI Category"]
    end
    
    port --> result["DetectedPermissions"]
    ui --> result
```
Sources: [crates/core/src/addons/service.rs:150-250](), [crates/core/src/addons/tests.rs:120-147]()

## AddonService Rust Core

The `AddonService` in `crates/core/src/addons/` handles the lifecycle of addons on the filesystem and communication with the Wealthfolio Addon Store.

### Key Functions
- **`ensure_addons_directory`**: Initializes the `addons/` folder in the user's data directory [crates/core/src/addons/service.rs:77-84]().
- **`validated_addon_archive_path`**: Security utility to prevent directory traversal attacks during addon extraction by checking for `..`, absolute paths, and backslashes [crates/core/src/addons/service.rs:92-146]().
- **`handle_api_response`**: A generic handler for processing JSON responses from the Addon Store API [crates/core/src/addons/service.rs:45-74]().

Sources: [crates/core/src/addons/service.rs:11-146]()

## UI Integration & Navigation

Addons integrate into the host UI via two primary mechanisms: the Sidebar and the Router.

### Dynamic Navigation Items
Addons call `ctx.sidebar.addItem()` to register themselves in the main navigation. These are stored in a `dynamicNavItems` Map in the runtime context [apps/frontend/src/addons/addons-runtime-context.ts:93-177]().
- **State Management**: The host UI subscribes to updates via `subscribeToNavigationUpdates` [apps/frontend/src/addons/addons-runtime-context.ts:121-124]().
- **Cleanup**: When an addon is disabled, the `triggerAllDisableCallbacks` function is called, which clears the dynamic maps and executes any `onDisable` callbacks registered by the addon [apps/frontend/src/addons/addons-runtime-context.ts:132-144]().

### Secure Storage (Secrets)
Addons are provided with a scoped secret storage. Keys are automatically prefixed with `addon_{addonId}_` to ensure isolation between different addons [apps/frontend/src/addons/addons-runtime-context.ts:147-164]().

**Secret Scoping Example:**
```typescript
// Addon Code
ctx.api.secrets.set("api_key", "12345");

// Host Logic
// Internal key becomes: addon_my-addon-id_api_key
```
Sources: [apps/frontend/src/addons/addons-runtime-context.ts:147-164]()

## Goal Progress Utility

The SDK provides a specialized `calculateGoalProgress` utility used by both the host and addons to determine financial health. It maps `AccountValuation` and `GoalAllocation` data into a unified `GoalProgress` object [packages/addon-sdk/src/goal-progress.ts:27-85]().

**Calculation Logic:**
1. Filter for `active` goals [packages/addon-sdk/src/goal-progress.ts:3-9]().
2. Map account valuations to a base currency [packages/addon-sdk/src/goal-progress.ts:39-43]().
3. Aggregate values across allocated accounts based on `sharePercent` [packages/addon-sdk/src/goal-progress.ts:64-67]().
4. Derive a percentage progress (0.0 to 1.0) [packages/addon-sdk/src/goal-progress.ts:70-73]().

Sources: [packages/addon-sdk/src/goal-progress.ts:1-85]()

---

# Page: Infrastructure, Testing & Deployment

# Infrastructure, Testing & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/run-e2e-tests/SKILL.md](.claude/skills/run-e2e-tests/SKILL.md)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/pr-check.yml](.github/workflows/pr-check.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.node-version](.node-version)
- [Dockerfile](Dockerfile)
- [docs/activities/activity-types.md](docs/activities/activity-types.md)
- [e2e/01-happy-path.spec.ts](e2e/01-happy-path.spec.ts)
- [e2e/03-fx-cash-balance.spec.ts](e2e/03-fx-cash-balance.spec.ts)
- [e2e/10-symbol-mapping-validation.spec.ts](e2e/10-symbol-mapping-validation.spec.ts)
- [e2e/13-multi-exchange-import.spec.ts](e2e/13-multi-exchange-import.spec.ts)
- [e2e/README.md](e2e/README.md)
- [e2e/fixtures/multi-exchange-import.csv](e2e/fixtures/multi-exchange-import.csv)
- [e2e/helpers.ts](e2e/helpers.ts)
- [packaging/server-prebuild/README.md](packaging/server-prebuild/README.md)
- [packaging/server-prebuild/wealthfolio.service.example](packaging/server-prebuild/wealthfolio.service.example)
- [scripts/wait-for-both-servers-to-be-ready.sh](scripts/wait-for-both-servers-to-be-ready.sh)

</details>



This section provides a high-level overview of the automation, quality assurance, and distribution pipelines for Wealthfolio. The project utilizes a unified CI/CD strategy to support its multi-platform nature (Desktop, Web, and Mobile) while maintaining a rigorous testing suite that spans from Rust unit tests to full-system End-to-End (E2E) browser tests.

## CI/CD & Release Engineering

Wealthfolio's automation is driven by GitHub Actions, handling everything from pull request validation to multi-platform binary distribution.

### Quality Gates (PR Check)
The `pr-check.yml` workflow acts as the primary quality gate for all incoming code. It runs two parallel jobs:
- **Frontend Check**: Executes `pnpm install`, `pnpm type-check`, `pnpm lint`, and `pnpm test` [.github/workflows/pr-check.yml:15-52]().
- **Rust Check**: Performs `cargo fmt`, `cargo clippy` (with denied warnings), and `cargo test --workspace` [.github/workflows/pr-check.yml:53-90]().

### Release Strategy
The `release.yml` workflow manages the creation of production artifacts across five target platforms using the Tauri action [.github/workflows/release.yml:12-27]().
- **Desktop**: Builds signed installers for macOS (Intel/Apple Silicon), Windows (x64/ARM64), and Linux (AppImage/Deb).
- **Self-Hosted Server**: A dedicated `prebuild-server-linux` job creates a standalone tarball containing the `wealthfolio-server` binary and the bundled `dist/` frontend for users running on bare metal or Proxmox [.github/workflows/release.yml:110-188]().
- **Docker**: The `docker-publish.yml` workflow utilizes `tonistiigi/xx` for multi-arch builds (`linux/amd64`, `linux/arm64`), pushing images to Docker Hub and GHCR [.github/workflows/docker-publish.yml:64-79]().

For details, see [CI/CD & Release Engineering](#13.1).

---

## Testing Strategy

The testing architecture is designed to validate the system at multiple levels of granularity, ensuring that complex financial calculations and cross-platform UI interactions remain stable.

### System Verification Flow
The following diagram illustrates how the different testing layers interact with the codebase:

**Test Architecture & Code Entity Mapping**
```mermaid
graph TD
    subgraph "External/Integration Space"
        PW["Playwright (e2e/*.spec.ts)"]
        CT["Cargo Test (Rust Crates)"]
    end

    subgraph "Application Space"
        direction TB
        AS["Axum Server (apps/server)"]
        TA["Tauri App (apps/tauri)"]
        FE["React Frontend (apps/frontend)"]
    end

    subgraph "Data & Environment"
        DB[("SQLite (WF_DB_PATH)")]
        FX["Test Fixtures (e2e/fixtures/*.csv)"]
    end

    PW -- "HTTP Requests" --> AS
    PW -- "DOM Interaction" --> FE
    AS -- "SQL Queries" --> DB
    CT -- "Unit/Integration" --> crates["crates/core, crates/storage-sqlite"]
    PW -- "Load" --> FX
```
Sources: [e2e/README.md:3-5](), [.github/workflows/pr-check.yml:89-90](), [Dockerfile:79-79]()

### End-to-End (E2E) Testing
Wealthfolio uses Playwright to run "black-box" tests against the web target. These tests are unique because they use **no mocks**; they run against a real Axum server and a fresh SQLite database for every run [e2e/README.md:3-5]().
- **Isolation**: The `prep-e2e.mjs` script generates timestamped databases to ensure test runs do not interfere with each other [e2e/README.md:42-50]().
- **Coverage**: The suite includes 13+ spec files covering the "Happy Path" [e2e/01-happy-path.spec.ts:1-6](), complex FX calculations [e2e/03-fx-cash-balance.spec.ts:6-31](), and multi-exchange CSV imports [e2e/13-multi-exchange-import.spec.ts:49-120]().

### Unit & Integration Testing
- **Rust**: Every crate in the `crates/` directory contains unit tests. Critical logic, such as the `SnapshotService` and `ActivityService`, is verified via `cargo test`.
- **Frontend**: Component-level logic in `@wealthfolio/ui` and the main frontend is tested via Vitest.

For details, see [End-to-End & Unit Testing](#13.2).

---

## Deployment & Docker

Wealthfolio is distributed primarily as a local-first desktop application, but also supports a robust self-hosting model via Docker or standalone binaries.

### Docker Architecture
The `Dockerfile` uses a multi-stage build process to optimize the final image size and ensure security.

**Docker Build Pipeline**
```mermaid
graph LR
    subgraph "Stage 1: Frontend"
        node["node:24-alpine"] -- "pnpm build" --> dist["/web-dist"]
    end

    subgraph "Stage 2: Backend"
        rust["rust:1.91-alpine"] -- "xx-cargo build" --> bin["wealthfolio-server"]
    end

    subgraph "Final Image"
        alpine["alpine:3.19"]
        dist --> alpine
        bin --> alpine
        user["USER 1000:1000"]
    end
```
Sources: [Dockerfile:6-23](), [Dockerfile:27-71](), [Dockerfile:74-95]()

### Deployment Configuration
The server environment is configured via variables:
- `WF_DB_PATH`: Path to the SQLite database [Dockerfile:79-79]().
- `WF_STATIC_DIR`: Location of the frontend assets [packaging/server-prebuild/README.md:24-24]().
- `WF_AUTH_PASSWORD_HASH`: Argon2id hash for self-hosted authentication [packaging/server-prebuild/README.md:26-26]().

### Distribution Summary

| Platform | Format | Distribution |
| :--- | :--- | :--- |
| **macOS** | `.dmg`, `.app` | GitHub Releases (Universal/Intel/Silicon) |
| **Windows** | `.msi`, `.exe` | GitHub Releases (NSIS/WiX) |
| **Linux (Desktop)** | `.AppImage`, `.deb` | GitHub Releases |
| **Self-Hosted** | Docker Image | Docker Hub / GHCR (`linux/amd64`, `linux/arm64`) |
| **Self-Hosted** | Linux Tarball | GitHub Releases (Binary + `dist/` + `systemd` unit) |

Sources: [.github/workflows/release.yml:12-27](), [.github/workflows/docker-publish.yml:64-72](), [packaging/server-prebuild/README.md:1-12]()

---

# Page: CI/CD & Release Engineering

# CI/CD & Release Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/pr-check.yml](.github/workflows/pr-check.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.node-version](.node-version)
- [Dockerfile](Dockerfile)
- [packaging/server-prebuild/README.md](packaging/server-prebuild/README.md)
- [packaging/server-prebuild/wealthfolio.service.example](packaging/server-prebuild/wealthfolio.service.example)

</details>



This page details the automation pipelines and release engineering processes that ensure code quality and handle the multi-platform distribution of Wealthfolio. The system utilizes GitHub Actions for continuous integration, multi-arch Docker builds, and cross-platform Tauri desktop releases.

## Quality Gates: PR Check

The `pr-check.yml` workflow acts as the primary quality gate for all pull requests targeting `main`, `develop`, or `feature/**` branches [.github/workflows/pr-check.yml:3-9](). It runs a dual-track validation process for both the TypeScript frontend and the Rust backend.

### Frontend Validation
The `frontend-check` job uses Node.js version 24, as pinned in the repository [.node-version:1-1](). It executes the following sequence:
1. **Dependency Installation**: Uses `pnpm install --frozen-lockfile` [.github/workflows/pr-check.yml:33]().
2. **Type Generation**: Runs `pnpm run build:types` to ensure workspace package boundaries are respected [.github/workflows/pr-check.yml:36]().
3. **Linting & Formatting**: Executes `pnpm format:check` and `pnpm lint` [.github/workflows/pr-check.yml:39-42]().
4. **Testing**: Runs `pnpm test` for frontend unit and component tests [.github/workflows/pr-check.yml:48]().

### Rust Validation
The `rust-check` job validates the workspace crates and the standalone server:
1. **Clippy**: Enforces strict linting with `-D warnings` across the entire workspace and all features [.github/workflows/pr-check.yml:87]().
2. **Workspace Tests**: Executes `cargo test --workspace`. Notably, it injects a mock `CONNECT_API_URL` required for outbox integration tests in `storage-sqlite` [.github/workflows/pr-check.yml:90-93]().
3. **Server Check**: Specifically validates that the `wealthfolio-server` crate compiles in release mode [.github/workflows/pr-check.yml:96]().

### Workflow Data Flow
The following diagram illustrates the dependency graph of the PR Check workflow:

**PR Check Execution Flow**
```mermaid
graph TD
    subgraph "Frontend Check Job"
        A["pnpm install"] --> B["pnpm run build:types"]
        B --> C["pnpm lint"]
        B --> D["pnpm type-check"]
        D --> E["pnpm test"]
    end

    subgraph "Rust Check Job"
        F["cargo fmt"] --> G["cargo clippy"]
        G --> H["cargo test --workspace"]
        H --> I["cargo check -p wealthfolio-server"]
    end

    E --> J["build-status"]
    I --> J["build-status"]

    style J stroke-width:2px
```
Sources: [.github/workflows/pr-check.yml:15-116]()

---

## Desktop Release Engineering

The `release.yml` workflow manages the compilation, signing, and distribution of Tauri-based desktop applications for macOS, Windows, and Linux.

### Multi-Platform Matrix
The workflow uses a build matrix to target specific architectures [.github/workflows/release.yml:14-27]():
*   **macOS**: `x86_64-apple-darwin` and `aarch64-apple-darwin` (Universal binaries).
*   **Windows**: `x86_64-pc-windows-msvc` and `aarch64-pc-windows-msvc`.
*   **Linux**: Ubuntu-based builds for `amd64` and `arm`.

### Code Signing & Security
Release builds incorporate several security and identity layers:
*   **macOS Notarization**: Uses `APPLE_CERTIFICATE`, `APPLE_ID`, and `APPLE_TEAM_ID` to sign and notarize `.dmg` and `.app` bundles [.github/workflows/release.yml:94-99]().
*   **Tauri Updates**: Uses `TAURI_SIGNING_PRIVATE_KEY` to sign update artifacts for the built-in auto-updater [.github/workflows/release.yml:100-101]().
*   **Windows Bundles**: A custom logic step determines if the build should produce `.msi` (via WiX) or `.exe` (via NSIS). If the version string contains non-numeric pre-release tags, it defaults to NSIS as WiX requires strict numeric versioning [.github/workflows/release.yml:72-83]().

### Build Orchestration
The build is handled by `tauri-apps/tauri-action`, which automates the replacement of `__VERSION__` strings in the release name and uploads the resulting artifacts to a GitHub Release draft [.github/workflows/release.yml:85-108]().

Sources: [.github/workflows/release.yml:14-108]()

---

## Docker & Multi-Arch Publishing

Wealthfolio provides official Docker images via `docker-publish.yml`. This pipeline utilizes `docker/build-push-action` and `tonistiigi/xx` for efficient cross-compilation [.github/workflows/docker-publish.yml:64-69]().

### Dockerfile Architecture
The `Dockerfile` is structured into three stages to minimize final image size and optimize layer caching:

1.  **Stage 1: Frontend**: Builds the React application with `BUILD_TARGET=web`. This ensures the adapter system points to the REST API instead of Tauri IPC [.Dockerfile:6-22]().
2.  **Stage 2: Backend**: Uses `tonistiigi/xx` to cross-compile the Rust `wealthfolio-server`. It installs target-specific dependencies like `openssl-dev` and `sqlite-dev` via `xx-apk` [.Dockerfile:25-47](). It forces `OPENSSL_STATIC=1` to ensure the binary is portable [.Dockerfile:67]().
3.  **Stage 3: Final**: A lightweight Alpine image containing only the `wealthfolio-server` binary and the static `dist` folder [.Dockerfile:74-78]().

### Image Metadata & Registry
Images are pushed to both **Docker Hub** and **GitHub Container Registry (ghcr.io)** [.github/workflows/docker-publish.yml:30-45](). The tagging strategy includes:
*   Semver patterns (e.g., `v1.2.3`, `v1.2`) [.github/workflows/docker-publish.yml:57-58]().
*   The `latest` tag (only for stable releases) [.github/workflows/docker-publish.yml:59]().
*   Full SHA tags for auditability [.github/workflows/docker-publish.yml:60]().

**Docker Build Entity Map**
```mermaid
graph LR
    subgraph "Build Arguments"
        CAU["CONNECT_AUTH_URL"]
        CAPK["CONNECT_AUTH_PUBLISHABLE_KEY"]
    end

    subgraph "Dockerfile Stages"
        F["Stage: frontend"] -- "dist/" --> Final["Stage: final"]
        B["Stage: backend"] -- "wealthfolio-server" --> Final
    end

    subgraph "Outputs"
        Final --> DH["Docker Hub"]
        Final --> GHCR["ghcr.io"]
    end

    CAU -.-> F
    CAPK -.-> F
    CAU -.-> B
    CAPK -.-> B
```
Sources: [Dockerfile:1-96](), [.github/workflows/docker-publish.yml:48-79]()

---

## Server Prebuilds for Self-Hosters

For users who prefer not to use Docker (e.g., Proxmox LXC, bare metal), the `release.yml` workflow includes a `prebuild-server-linux` job [.github/workflows/release.yml:110]().

### Build Specification
*   **Environment**: Built on `ubuntu-22.04` to ensure `glibc 2.35` compatibility, supporting Debian 12+ and Ubuntu 22.04+ [.github/workflows/release.yml:113-118]().
*   **Static Linking**: The server is built with `OPENSSL_STATIC: "1"`. The workflow includes a verification step using `ldd` to ensure the binary does not dynamically link to `libssl` or `libcrypto` [.github/workflows/release.yml:159-172]().

### Artifact Composition
The resulting tarball (`wealthfolio-server-{version}-linux-amd64.tar.gz`) contains:
*   `wealthfolio-server`: The compiled Axum server binary [.github/workflows/release.yml:178]().
*   `dist/`: The pre-compiled frontend assets [.github/workflows/release.yml:179]().
*   `wealthfolio.service.example`: A systemd unit file configured for `/opt/wealthfolio` [packaging/server-prebuild/wealthfolio.service.example:1-16]().
*   `README.md`: Instructions for environment variable configuration (`WF_DB_PATH`, `WF_SECRET_KEY`, etc.) [packaging/server-prebuild/README.md:1-40]().

Sources: [.github/workflows/release.yml:110-189](), [packaging/server-prebuild/README.md:1-40]()

---

# Page: End-to-End & Unit Testing

# End-to-End & Unit Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/run-e2e-tests/SKILL.md](.claude/skills/run-e2e-tests/SKILL.md)
- [crates/ai/CHANGELOG.md](crates/ai/CHANGELOG.md)
- [crates/ai/README.md](crates/ai/README.md)
- [crates/ai/evals/README.md](crates/ai/evals/README.md)
- [crates/ai/evals/cases/asset_classification.toml](crates/ai/evals/cases/asset_classification.toml)
- [crates/ai/evals/cases/categorization.toml](crates/ai/evals/cases/categorization.toml)
- [crates/ai/evals/cases/data_queries.toml](crates/ai/evals/cases/data_queries.toml)
- [crates/ai/evals/cases/recording.toml](crates/ai/evals/cases/recording.toml)
- [crates/ai/evals/cases/safety.toml](crates/ai/evals/cases/safety.toml)
- [crates/ai/src/bin/eval.rs](crates/ai/src/bin/eval.rs)
- [crates/ai/src/eval/mod.rs](crates/ai/src/eval/mod.rs)
- [crates/ai/src/lib.rs](crates/ai/src/lib.rs)
- [crates/ai/src/live_evals/mod.rs](crates/ai/src/live_evals/mod.rs)
- [crates/ai/src/live_evals/runner.rs](crates/ai/src/live_evals/runner.rs)
- [crates/ai/src/live_evals/schema.rs](crates/ai/src/live_evals/schema.rs)
- [crates/ai/src/live_evals/trace.rs](crates/ai/src/live_evals/trace.rs)
- [crates/ai/src/stream_hook.rs](crates/ai/src/stream_hook.rs)
- [crates/ai/src/tools/constants.rs](crates/ai/src/tools/constants.rs)
- [docs/activities/activity-types.md](docs/activities/activity-types.md)
- [e2e/01-happy-path.spec.ts](e2e/01-happy-path.spec.ts)
- [e2e/03-fx-cash-balance.spec.ts](e2e/03-fx-cash-balance.spec.ts)
- [e2e/10-symbol-mapping-validation.spec.ts](e2e/10-symbol-mapping-validation.spec.ts)
- [e2e/13-multi-exchange-import.spec.ts](e2e/13-multi-exchange-import.spec.ts)
- [e2e/README.md](e2e/README.md)
- [e2e/fixtures/multi-exchange-import.csv](e2e/fixtures/multi-exchange-import.csv)
- [e2e/helpers.ts](e2e/helpers.ts)
- [scripts/wait-for-both-servers-to-be-ready.sh](scripts/wait-for-both-servers-to-be-ready.sh)

</details>



Wealthfolio employs a multi-layered testing strategy designed to ensure the integrity of financial calculations, the reliability of cross-platform UI adapters, and the behavioral consistency of the AI assistant. The suite ranges from low-level Rust unit tests to high-level Playwright E2E tests that run against a real server and database.

## End-to-End Testing (Playwright)

The E2E suite uses [Playwright](https://playwright.dev/) to test the web application. Unlike typical frontend tests, Wealthfolio E2E tests use **no mocks**; they run against the real Axum server and a fresh SQLite database to validate the entire vertical slice of the application `[e2e/README.md:1-6]()`.

### Test Infrastructure & Lifecycle

E2E tests are executed serially to prevent race conditions on the shared database `[e2e/README.md:107-108]()`. The lifecycle is managed by several scripts:

*   **`prep-e2e.mjs`**: Creates a new timestamped SQLite database (e.g., `db/app-testing-20260411T120000Z.db`) and updates `.env.web` with the path. This ensures test isolation `[e2e/README.md:42-50]()`.
*   **`wait-for-both-servers-to-be-ready.sh`**: Polls logs to ensure both the Vite dev server and the Axum backend (port 8088) are fully initialized before starting tests `[e2e/README.md:63-74]()`.
*   **`helpers.ts`**: Provides common utilities for interacting with the UI, such as `fillDateField` for React Aria components, `searchAndSelectSymbol`, and `waitForSyncToast` to wait for background market data synchronization `[e2e/helpers.ts:16-112]()`, `[e2e/helpers.ts:177-186]()`.

### E2E Test Map

| Spec File | Coverage |
| :--- | :--- |
| `01-happy-path.spec.ts` | Onboarding, account creation, deposits, and basic trades `[e2e/README.md:116-116]()`. |
| `03-fx-cash-balance.spec.ts` | Cross-currency buys (e.g., EUR account buying USD asset) and FX rate application `[e2e/03-fx-cash-balance.spec.ts:6-23]()`. |
| `10-symbol-mapping-validation.spec.ts` | Real-time validation of symbol mappings for providers like Yahoo Finance and Börse Frankfurt `[e2e/10-symbol-mapping-validation.spec.ts:8-121]()`. |
| `13-multi-exchange-import.spec.ts` | Resolution of assets across XETRA, LSE, TSX, and NASDAQ, including region classification `[e2e/13-multi-exchange-import.spec.ts:49-148]()`. |

### E2E Execution Flow
The following diagram illustrates how the E2E runner orchestrates the environment.

**Title: E2E Environment Orchestration**
```mermaid
graph TD
    subgraph "Test Runner"
        A["pnpm test:e2e"] --> B["node scripts/prep-e2e.mjs"]
        B --> C["pnpm run dev:web"]
        C --> D["./scripts/wait-for-both-servers-to-be-ready.sh"]
        D --> E["npx playwright test"]
    end

    subgraph "Application Stack"
        C --> F["Vite Dev Server (Port 1420)"]
        C --> G["Axum Server (Port 8088)"]
        G --> H["SQLite DB (Test Instance)"]
    end

    E -- "HTTP Requests" --> F
    F -- "API Calls" --> G
```
Sources: `[e2e/README.md:19-74]()`, `[e2e/helpers.ts:3-5]()`

## AI Live Eval Framework

The `wealthfolio-ai` crate includes a "Live Eval" framework to test the non-deterministic behavior of LLMs. It uses TOML-based test cases to assert that the AI agent calls the correct tools with the expected arguments `[crates/ai/src/lib.rs:21-22]()`, `[crates/ai/src/live_evals/runner.rs:1-9]()`.

### Eval Components
*   **`RunnerConfig`**: Configures the LLM provider (e.g., Ollama, OpenAI) via environment variables like `WF_EVAL_PROVIDER` `[crates/ai/src/live_evals/runner.rs:42-68]()`.
*   **`MockEnvironment`**: Provides stubs for `AssetService` and `TaxonomyService`, allowing evals to run without a real database or network `[crates/ai/src/live_evals/runner.rs:27-27]()`.
*   **`ToolTrace`**: Captures the sequence of `AiStreamEvent` results during a chat turn to verify agent logic `[crates/ai/src/live_evals/runner.rs:197-208]()`.

### Assertion Logic
Evals define `expected_tools` and `forbidden_tools`. For example, a request to update asset sectors should trigger `list_asset_taxonomies` and `prepare_asset_classification`, but is forbidden from calling `get_asset_taxonomy_assignments` to ensure efficiency `[crates/ai/evals/cases/asset_classification.toml:12-49]()`.

**Title: AI Eval Execution Trace**
```mermaid
sequenceDiagram
    participant R as Eval Runner
    participant S as ChatService
    participant M as MockEnvironment
    participant L as LLM (Ollama/Cloud)

    R->>S: send_message(prompt)
    S->>L: Generate Tool Calls
    L-->>S: call: list_asset_taxonomies
    S->>M: list_asset_taxonomies()
    M-->>S: Taxonomy List
    S->>L: Tool Results
    L-->>S: call: prepare_asset_classification
    S->>R: AiStreamEvent::ToolResult
    R->>R: assert_trace(ToolTrace)
```
Sources: `[crates/ai/src/live_evals/runner.rs:149-208]()`, `[crates/ai/evals/cases/asset_classification.toml:1-33]()`

## Rust Unit & Integration Testing

The core logic of Wealthfolio is tested using standard `cargo test` workflows. These tests are deterministic and fast, focusing on the `wealthfolio-core` and `wealthfolio-ai` crates.

### Core Areas of Coverage
*   **Portfolio Engine**: Validates FIFO lot disposal, split ratio adjustments, and cost basis calculations in `SnapshotService`.
*   **Activity Normalization**: Ensures that different `ActivityType` entries (BUY, SELL, DIVIDEND, etc.) result in the correct cash and holdings impact `[docs/activities/activity-types.md:22-37]()`.
*   **AI Tool Logic**: The `wealthfolio-ai` crate uses `cargo test` to verify tool output bounding, ensuring that large datasets (e.g., >200 activity rows) are truncated correctly before being sent to the LLM `[crates/ai/src/tools/constants.rs:6-10]()`, `[crates/ai/src/lib.rs:29-29]()`.

### Testing Constraints & Constants
To prevent LLM context overflow and maintain performance, the system enforces strict limits on tool outputs which are validated via unit tests:
*   `MAX_ACTIVITIES_ROWS`: 200 `[crates/ai/src/tools/constants.rs:10-10]()`
*   `MAX_HOLDINGS`: 100 `[crates/ai/src/tools/constants.rs:19-19]()`
*   `MAX_VALUATIONS_POINTS`: 400 `[crates/ai/src/tools/constants.rs:16-16]()`

## Test Fixtures

The codebase maintains a set of fixtures to ensure reproducible test runs:
*   **CSV Fixtures**: Located in `e2e/fixtures/`, these include `multi-exchange-import.csv` used to test complex asset resolution scenarios `[e2e/13-multi-exchange-import.spec.ts:8-10]()`.
*   **AI Eval Cases**: Located in `crates/ai/evals/cases/`, these TOML files define prompts and expected tool traces for categorization, recording, and data queries `[crates/ai/evals/cases/asset_classification.toml:1-10]()`.

Sources: `[e2e/README.md:1-142]()`, `[crates/ai/src/live_evals/runner.rs:1-135]()`, `[crates/ai/src/tools/constants.rs:1-48]()`, `[docs/activities/activity-types.md:1-104]()`.

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/adapters/adapter-command-parity.test.ts](apps/frontend/src/adapters/adapter-command-parity.test.ts)
- [apps/frontend/src/adapters/tauri/fire-planner.ts](apps/frontend/src/adapters/tauri/fire-planner.ts)
- [apps/frontend/src/adapters/tauri/index.ts](apps/frontend/src/adapters/tauri/index.ts)
- [apps/frontend/src/adapters/types.ts](apps/frontend/src/adapters/types.ts)
- [apps/frontend/src/adapters/web/core.ts](apps/frontend/src/adapters/web/core.ts)
- [apps/frontend/src/adapters/web/fire-planner.ts](apps/frontend/src/adapters/web/fire-planner.ts)
- [apps/frontend/src/adapters/web/index.ts](apps/frontend/src/adapters/web/index.ts)
- [apps/frontend/src/features/devices-sync/services/sync-service.pairing.test.ts](apps/frontend/src/features/devices-sync/services/sync-service.pairing.test.ts)
- [apps/frontend/src/features/devices-sync/services/sync-service.ts](apps/frontend/src/features/devices-sync/services/sync-service.ts)
- [apps/frontend/src/features/spending/components/budget-editor.tsx](apps/frontend/src/features/spending/components/budget-editor.tsx)
- [apps/frontend/src/features/spending/components/budget-line-chart-card.tsx](apps/frontend/src/features/spending/components/budget-line-chart-card.tsx)
- [apps/frontend/src/features/spending/components/event-form-dialog.tsx](apps/frontend/src/features/spending/components/event-form-dialog.tsx)
- [apps/frontend/src/features/spending/components/events-card.tsx](apps/frontend/src/features/spending/components/events-card.tsx)
- [apps/frontend/src/features/spending/components/reports/category-hierarchy-table.tsx](apps/frontend/src/features/spending/components/reports/category-hierarchy-table.tsx)
- [apps/frontend/src/features/spending/components/reports/category-transactions-sheet.tsx](apps/frontend/src/features/spending/components/reports/category-transactions-sheet.tsx)
- [apps/frontend/src/features/spending/components/reports/heatmap-cell-sheet.tsx](apps/frontend/src/features/spending/components/reports/heatmap-cell-sheet.tsx)
- [apps/frontend/src/features/spending/components/reports/insights/what-changed-stage.tsx](apps/frontend/src/features/spending/components/reports/insights/what-changed-stage.tsx)
- [apps/frontend/src/features/spending/components/reports/insights/when-where-stage.tsx](apps/frontend/src/features/spending/components/reports/insights/when-where-stage.tsx)
- [apps/frontend/src/features/spending/components/reports/insights/when-you-spend-card.tsx](apps/frontend/src/features/spending/components/reports/insights/when-you-spend-card.tsx)
- [apps/frontend/src/features/spending/components/reports/insights/where-i-am-stage.tsx](apps/frontend/src/features/spending/components/reports/insights/where-i-am-stage.tsx)
- [apps/frontend/src/features/spending/components/spending-period-toggle.tsx](apps/frontend/src/features/spending/components/spending-period-toggle.tsx)
- [apps/frontend/src/features/spending/components/spending-tab-content.tsx](apps/frontend/src/features/spending/components/spending-tab-content.tsx)
- [apps/frontend/src/features/spending/pages/spending-insights-page.tsx](apps/frontend/src/features/spending/pages/spending-insights-page.tsx)
- [apps/frontend/src/lib/query-keys.ts](apps/frontend/src/lib/query-keys.ts)
- [apps/frontend/src/lib/types.ts](apps/frontend/src/lib/types.ts)
- [apps/frontend/src/pages/allocation-targets/components/rebalance-tab.tsx](apps/frontend/src/pages/allocation-targets/components/rebalance-tab.tsx)
- [apps/frontend/src/pages/allocation-targets/hooks/use-allocation-targets.test.tsx](apps/frontend/src/pages/allocation-targets/hooks/use-allocation-targets.test.tsx)
- [apps/frontend/src/pages/asset/asset-edit-sheet.tsx](apps/frontend/src/pages/asset/asset-edit-sheet.tsx)
- [apps/frontend/tsconfig.json](apps/frontend/tsconfig.json)
- [apps/server/Cargo.toml](apps/server/Cargo.toml)
- [apps/server/src/api.rs](apps/server/src/api.rs)
- [apps/server/src/api/spending.rs](apps/server/src/api/spending.rs)
- [apps/server/src/main_lib.rs](apps/server/src/main_lib.rs)
- [apps/tauri/src/commands/mod.rs](apps/tauri/src/commands/mod.rs)
- [apps/tauri/src/commands/spending.rs](apps/tauri/src/commands/spending.rs)
- [apps/tauri/src/context/providers.rs](apps/tauri/src/context/providers.rs)
- [apps/tauri/src/context/registry.rs](apps/tauri/src/context/registry.rs)
- [apps/tauri/src/lib.rs](apps/tauri/src/lib.rs)
- [crates/connect/src/broker/mapping.rs](crates/connect/src/broker/mapping.rs)
- [crates/core/src/activities/activities_model.rs](crates/core/src/activities/activities_model.rs)
- [crates/core/src/activities/activities_model_tests.rs](crates/core/src/activities/activities_model_tests.rs)
- [crates/core/src/activities/activities_service.rs](crates/core/src/activities/activities_service.rs)
- [crates/core/src/activities/activities_service_tests.rs](crates/core/src/activities/activities_service_tests.rs)
- [crates/core/src/activities/activities_traits.rs](crates/core/src/activities/activities_traits.rs)
- [crates/core/src/activities/compiler.rs](crates/core/src/activities/compiler.rs)
- [crates/core/src/assets/asset_id.rs](crates/core/src/assets/asset_id.rs)
- [crates/core/src/assets/assets_model.rs](crates/core/src/assets/assets_model.rs)
- [crates/core/src/assets/assets_model_tests.rs](crates/core/src/assets/assets_model_tests.rs)
- [crates/core/src/assets/assets_service.rs](crates/core/src/assets/assets_service.rs)
- [crates/core/src/assets/auto_classification.rs](crates/core/src/assets/auto_classification.rs)
- [crates/core/src/assets/mod.rs](crates/core/src/assets/mod.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/core/src/limits/limits_service.rs](crates/core/src/limits/limits_service.rs)
- [crates/core/src/lots/mod.rs](crates/core/src/lots/mod.rs)
- [crates/core/src/portfolio/allocation_targets/mod.rs](crates/core/src/portfolio/allocation_targets/mod.rs)
- [crates/core/src/portfolio/allocation_targets/model.rs](crates/core/src/portfolio/allocation_targets/model.rs)
- [crates/core/src/portfolio/allocation_targets/optimizer.rs](crates/core/src/portfolio/allocation_targets/optimizer.rs)
- [crates/core/src/portfolio/allocation_targets/rebalance_service.rs](crates/core/src/portfolio/allocation_targets/rebalance_service.rs)
- [crates/core/src/portfolio/fire/calculator.rs](crates/core/src/portfolio/fire/calculator.rs)
- [crates/core/src/portfolio/fire/model.rs](crates/core/src/portfolio/fire/model.rs)
- [crates/core/src/portfolio/performance/flow_classifier.rs](crates/core/src/portfolio/performance/flow_classifier.rs)
- [crates/core/src/portfolio/performance/mod.rs](crates/core/src/portfolio/performance/mod.rs)
- [crates/core/src/portfolio/snapshot/holdings_calculator.rs](crates/core/src/portfolio/snapshot/holdings_calculator.rs)
- [crates/core/src/portfolio/snapshot/holdings_calculator_tests.rs](crates/core/src/portfolio/snapshot/holdings_calculator_tests.rs)
- [crates/core/src/portfolio/snapshot/positions_model.rs](crates/core/src/portfolio/snapshot/positions_model.rs)
- [crates/core/src/portfolio/snapshot/snapshot_service.rs](crates/core/src/portfolio/snapshot/snapshot_service.rs)
- [crates/core/src/portfolio/snapshot/snapshot_service_tests.rs](crates/core/src/portfolio/snapshot/snapshot_service_tests.rs)
- [crates/core/src/portfolio/snapshot/snapshot_traits.rs](crates/core/src/portfolio/snapshot/snapshot_traits.rs)
- [crates/core/src/quotes/client.rs](crates/core/src/quotes/client.rs)
- [crates/core/src/quotes/service.rs](crates/core/src/quotes/service.rs)
- [crates/core/src/sync/app_sync_model.rs](crates/core/src/sync/app_sync_model.rs)
- [crates/device-sync/src/engine/mod.rs](crates/device-sync/src/engine/mod.rs)
- [crates/device-sync/src/types.rs](crates/device-sync/src/types.rs)
- [crates/market-data/Cargo.toml](crates/market-data/Cargo.toml)
- [crates/market-data/src/lib.rs](crates/market-data/src/lib.rs)
- [crates/market-data/src/models/mod.rs](crates/market-data/src/models/mod.rs)
- [crates/market-data/src/models/quote.rs](crates/market-data/src/models/quote.rs)
- [crates/market-data/src/provider/alpha_vantage/mod.rs](crates/market-data/src/provider/alpha_vantage/mod.rs)
- [crates/market-data/src/provider/boerse_frankfurt/mod.rs](crates/market-data/src/provider/boerse_frankfurt/mod.rs)
- [crates/market-data/src/provider/finnhub/mod.rs](crates/market-data/src/provider/finnhub/mod.rs)
- [crates/market-data/src/provider/marketdata_app/mod.rs](crates/market-data/src/provider/marketdata_app/mod.rs)
- [crates/market-data/src/provider/metal_price_api/mod.rs](crates/market-data/src/provider/metal_price_api/mod.rs)
- [crates/market-data/src/provider/mod.rs](crates/market-data/src/provider/mod.rs)
- [crates/market-data/src/provider/openfigi/mod.rs](crates/market-data/src/provider/openfigi/mod.rs)
- [crates/market-data/src/provider/us_treasury_calc/mod.rs](crates/market-data/src/provider/us_treasury_calc/mod.rs)
- [crates/market-data/src/provider/yahoo/mod.rs](crates/market-data/src/provider/yahoo/mod.rs)
- [crates/market-data/src/registry/provider_registry.rs](crates/market-data/src/registry/provider_registry.rs)
- [crates/market-data/src/resolver/asset_resolver.rs](crates/market-data/src/resolver/asset_resolver.rs)
- [crates/market-data/src/resolver/chain.rs](crates/market-data/src/resolver/chain.rs)
- [crates/market-data/src/resolver/mod.rs](crates/market-data/src/resolver/mod.rs)
- [crates/market-data/src/resolver/rules_resolver.rs](crates/market-data/src/resolver/rules_resolver.rs)
- [crates/spending/src/events/service.rs](crates/spending/src/events/service.rs)
- [crates/storage-sqlite/migrations/2026-05-19-000001_lots_and_snapshot_positions/up.sql](crates/storage-sqlite/migrations/2026-05-19-000001_lots_and_snapshot_positions/up.sql)
- [crates/storage-sqlite/src/activities/model.rs](crates/storage-sqlite/src/activities/model.rs)
- [crates/storage-sqlite/src/activities/repository.rs](crates/storage-sqlite/src/activities/repository.rs)
- [crates/storage-sqlite/src/lots.rs](crates/storage-sqlite/src/lots.rs)
- [crates/storage-sqlite/src/portfolio/snapshot/repository.rs](crates/storage-sqlite/src/portfolio/snapshot/repository.rs)
- [crates/storage-sqlite/src/spending/mod.rs](crates/storage-sqlite/src/spending/mod.rs)
- [crates/storage-sqlite/src/sync/app_sync/adapters/mod.rs](crates/storage-sqlite/src/sync/app_sync/adapters/mod.rs)
- [crates/storage-sqlite/src/sync/app_sync/outbox_models.rs](crates/storage-sqlite/src/sync/app_sync/outbox_models.rs)
- [crates/storage-sqlite/src/sync/app_sync/repository.rs](crates/storage-sqlite/src/sync/app_sync/repository.rs)
- [crates/storage-sqlite/src/sync/mod.rs](crates/storage-sqlite/src/sync/mod.rs)
- [docs/features/allocations/rebalance-algorithm.md](docs/features/allocations/rebalance-algorithm.md)

</details>



This page provides definitions for codebase-specific terms, domain concepts, and technical jargon used within the Wealthfolio project. It serves as a bridge between financial domain language and the specific implementation patterns found in the Rust backend and React frontend.

## 1. Core Domain Concepts

### Activity
The atomic unit of financial data. An activity represents a single event in an account (e.g., Buy, Sell, Dividend, Transfer). Activities are immutable records of "what happened" and serve as the source of truth for the [Snapshot Engine](#snapshot-engine).
*   **Code Pointers:**
    *   `Activity` struct: [crates/core/src/activities/activities_model.rs:117-172]()
    *   `ActivityType` (Canonical set of 15 types): [apps/frontend/src/lib/types.ts:127-127]()
    *   `ActivityService`: [crates/core/src/activities/activities_service.rs:102-110]()

### Snapshot
A point-in-time calculation of an account's holdings. Unlike activities (which are deltas), a snapshot represents the state of the world (quantities, cost basis) at a specific moment. Snapshots can be `MANUAL_ENTRY` (user-provided) or `SYNTHETIC` (calculated from activities).
*   **Code Pointers:**
    *   `SnapshotService`: [crates/core/src/portfolio/snapshot/snapshot_service.rs:1-20]()
    *   `AccountStateSnapshot`: [crates/core/src/portfolio/snapshot/snapshot_service.rs:16-18]()

### Holding
A position in a specific asset within an account or portfolio. A holding includes the current quantity, market value, and cost basis. It is derived by the `HoldingsService` by aggregating the latest snapshots.
*   **Code Pointers:**
    *   `Holding` struct: [crates/core/src/portfolio/holdings.rs:1-10]()
    *   `HoldingsServiceTrait`: [crates/core/src/portfolio/allocation_targets/rebalance_service.rs:10-10]()

### Instrument Key
A unique string identifier for a financial asset, constructed from its symbol, exchange MIC, and instrument type. It is used for local indexing and deduplication.
*   **Code Pointers:**
    *   Key generation logic: [crates/core/src/assets/assets_service.rs:53-70]()
    *   `AssetSpec::instrument_key()`: [crates/core/src/assets/assets_service.rs:156-157]()

---

## 2. Technical Architecture Terms

### Adapter Pattern (Frontend)
A build-time abstraction that allows the React frontend to communicate with either a Tauri IPC backend (Desktop/Mobile) or an Axum REST API (Web) using a unified `invoke` function.
*   **Code Pointers:**
    *   Web Implementation: [apps/frontend/src/adapters/web/core.ts:1-30]()
    *   Command Registry: [apps/frontend/src/adapters/web/core.ts:29-129]()

### Write Actor / Write Handle
A pattern used in the `storage-sqlite` crate to serialize database writes. Because SQLite performs better with a single writer, all mutating operations are sent through a `WriteHandle` to a background actor.
*   **Code Pointers:**
    *   `WriteHandle` usage: [crates/storage-sqlite/src/activities/repository.rs:27-27]()
    *   `DbWriteTx`: [crates/storage-sqlite/src/activities/repository.rs:132-132]()

### Domain Event Sink
An interface for broadcasting system events (e.g., `ActivityCreated`, `SyncCompleted`). These events trigger background workers like the Portfolio Planner.
*   **Code Pointers:**
    *   `DomainEventSink` trait: [crates/core/src/activities/activities_service.rs:29-29]()
    *   `MockDomainEventSink`: [crates/core/src/activities/activities_service_tests.rs:13-13]()

---

## 3. System Diagrams

### Data Flow: From Activity to Net Worth
This diagram bridges the "Natural Language" of financial events to the "Code Entities" responsible for processing them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User buys 10 AAPL"] --> B["Broker Sync / CSV Import"]
    end

    subgraph "Code Entity Space"
        B --> C["ActivityService::create_activity"]
        C --> D["ActivityRepository::upsert"]
        D -- "Triggers" --> E["DomainEventSink"]
        E -- "Event: ActivityCreated" --> F["SnapshotService::recalculate_portfolio"]
        F --> G["HoldingsCalculator::calculate"]
        G --> H["HoldingsRepository::save_lots"]
        H --> I["NetWorthService::get_total_value"]
    end

    [crates/core/src/activities/activities_service.rs:102-110]
    [crates/core/src/portfolio/snapshot/snapshot_service.rs:1-20]
```
Sources: [crates/core/src/activities/activities_service.rs:102-110](), [crates/core/src/portfolio/snapshot/snapshot_service.rs:1-20]()

### Rebalancing Logic: Natural Language to Code
How the system translates a "Rebalance Plan" into specific code candidates and trades.

```mermaid
graph LR
    subgraph "Natural Language"
        Goal["'Get back to 60/40 Equity/Bond'"]
    end

    subgraph "Code Entity Space"
        Goal --> S["RebalanceService::calculate_plan"]
        S --> O["DriftPriorityOptimizer::plan"]
        O --> C["AssetCandidate"]
        O --> SC["SellCandidate"]
        C --> T["SuggestedManualTrade"]
    end

    [crates/core/src/portfolio/allocation_targets/rebalance_service.rs:32-37]
    [crates/core/src/portfolio/allocation_targets/optimizer.rs:72-76]
    [crates/core/src/portfolio/allocation_targets/optimizer.rs:32-41]
```
Sources: [crates/core/src/portfolio/allocation_targets/rebalance_service.rs:32-37](), [crates/core/src/portfolio/allocation_targets/optimizer.rs:72-76](), [crates/core/src/portfolio/allocation_targets/optimizer.rs:32-41]()

---

## 4. Jargon & Abbreviations

| Term | Definition | Relevant Code |
| :--- | :--- | :--- |
| **BPS** | Basis Points (1/100th of 1%). Used in allocation targets and drift calculations. | [crates/core/src/portfolio/allocation_targets/optimizer.rs:17-17]() |
| **MIC** | Market Identifier Code (ISO 10383). Used to identify stock exchanges (e.g., XNAS for Nasdaq). | [crates/core/src/activities/activities_service.rs:90-90]() |
| **LWW** | Last-Write-Wins. The conflict resolution strategy used in the device sync engine. | [crates/storage-sqlite/src/sync/app_sync/repository.rs:16-16]() |
| **ISIN** | International Securities Identification Number. A 12-character alphanumeric code. | [crates/core/src/activities/activities_service.rs:58-62]() |
| **FX** | Foreign Exchange. Refers to currency conversion and exchange rate services. | [crates/core/src/activities/activities_service.rs:31-31]() |
| **DRIP** | Dividend Reinvestment Plan. A specific `subtype` of activity. | [apps/frontend/src/lib/types.ts:130-130]() |
| **MTD/YTD** | Month-to-Date / Year-to-Date. Common time range filters for spending and performance. | [apps/frontend/src/features/spending/components/spending-tab-content.tsx:69-70]() |

---

## 5. Sync & Storage Jargon

### Sync Outbox
A table (`sync_outbox`) that stores local changes that need to be pushed to other devices. Events are queued here by the `ActivityRepository` or `SettingsService`.
*   **Code Pointers:**
    *   `SyncOutboxEvent`: [crates/storage-sqlite/src/sync/app_sync/repository.rs:15-18]()
    *   `queue_outbox`: [crates/storage-sqlite/src/activities/repository.rs:146-146]()

### Sync Cursor
A pointer representing the last synchronized state for a specific table or device, used to perform incremental pulls.
*   **Code Pointers:**
    *   `SyncCursorDB`: [crates/storage-sqlite/src/sync/app_sync/repository.rs:32-32]()

### Tracking Mode
Determines how an account's data is managed. `TRANSACTIONS` mode calculates holdings from activities; `HOLDINGS` mode relies on periodic snapshots of current positions.
*   **Code Pointers:**
    *   `TrackingMode` definition: [apps/frontend/src/lib/types.ts:86-86]()

---

## 6. Spending Module Concepts

### Cash Activity
A specialized view of an activity used in the spending module. It filters for activities affecting cash and joins with `activity_events` to provide categorization and budget context.
*   **Code Pointers:**
    *   `CashActivity` search: [apps/frontend/src/lib/types.ts:152-155]()
    *   `useCashActivities` hook: [apps/frontend/src/features/spending/components/spending-tab-content.tsx:44-44]()

### Categorization Rule
A user-defined or system-preset rule that automatically assigns a category to a transaction based on its description or merchant.
*   **Code Pointers:**
    *   `useCategorizationRules`: [apps/frontend/src/features/spending/components/spending-tab-content.tsx:43-43]()
    *   `spending_preset_rule_deletions`: [crates/storage-sqlite/src/sync/app_sync/repository.rs:23-23]()

### Budget Line Chart (Pace Curve)
A visualization that compares actual cumulative spending against a linear budget "pace" throughout a month.
*   **Code Pointers:**
    *   `BudgetLineChartCard`: [apps/frontend/src/features/spending/components/spending-tab-content.tsx:62-62]()

Sources: [crates/core/src/activities/activities_service.rs:102-110](), [crates/core/src/portfolio/allocation_targets/rebalance_service.rs:32-37](), [crates/core/src/portfolio/allocation_targets/optimizer.rs:72-76](), [apps/frontend/src/adapters/web/core.ts:29-129](), [crates/storage-sqlite/src/sync/app_sync/repository.rs:1-35](), [apps/frontend/src/lib/types.ts:1-200](), [apps/frontend/src/features/spending/components/spending-tab-content.tsx:1-150]()