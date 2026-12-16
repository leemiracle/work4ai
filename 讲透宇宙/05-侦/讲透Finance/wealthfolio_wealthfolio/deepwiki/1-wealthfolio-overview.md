<!-- source: DeepWiki mcp.deepwiki.com · repo wealthfolio/wealthfolio · page 1 Wealthfolio Overview · fetched 2026-11-12 -->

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

