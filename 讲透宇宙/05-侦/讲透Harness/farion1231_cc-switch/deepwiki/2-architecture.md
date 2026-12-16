<!-- source: DeepWiki mcp.deepwiki.com · repo farion1231/cc-switch · page 2 Architecture · fetched 2026-11-13 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/linux_fix.rs](src-tauri/src/linux_fix.rs)
- [src-tauri/src/tray_panel.rs](src-tauri/src/tray_panel.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/tray-panel/tray-panel.css](src/tray-panel/tray-panel.css)
- [tests/components/TrayPanel.styles.test.ts](tests/components/TrayPanel.styles.test.ts)

</details>



## Purpose and Scope

This document explains CC Switch's overall system architecture, including its three-tier design, technology stack, component interactions, and core design principles. It provides a technical blueprint of how the React frontend, Tauri IPC bridge, and Rust backend work together to manage a suite of AI CLI applications, including Claude Code, Codex, Gemini CLI, OpenCode, OpenClaw, Hermes, Grok Build, and Pi [package.json:2-5]().

As a parent architectural overview, this page introduces the high-level system layers and delegates specific sub-topics to detailed child pages:
- For technology choices, frontend and backend libraries, see [Technology Stack](#2.1) [package.json:22-94](), [src-tauri/Cargo.toml:25-92]()
- For application startup, initialization, migration, and lifecycle management, see [Application Lifecycle](#2.2) [src-tauri/src/lib.rs:1-50]()
- For database design, SSOT, and storage strategies, see [Data Persistence Architecture](#2.3) [src-tauri/src/lib.rs:15-66]()
- For multi-application management and exclusive vs. additive modes, see [Multi-Application Model](#2.4) [src-tauri/src/lib.rs:57-57]()

---

## Three-Tier Architecture Overview

CC Switch implements a clean three-tier architecture that separates presentation, IPC communication, and business logic into distinct layers. The SQLite database serves as the Single Source of Truth (SSOT), with dual-way synchronization to live configuration files.

**Title**: Three-Tier Architecture with Data Flow

```mermaid
graph TB
    subgraph Frontend["Tier 1: Frontend (React + TypeScript)"]
        App["App.tsx"]
        ProviderList["ProviderList"]
        TanStackQuery["TanStackQuery"]
        providersApi["providersApi"]
    end
    
    subgraph IPC["Tier 2: IPC Bridge (Tauri)"]
        invoke["invoke"]
        listen["listen"]
        emit["emit"]
    end
    
    subgraph Backend["Tier 3: Backend (Rust)"]
        Commands["commands.rs"]
        ProviderService["ProviderService"]
        McpService["McpService"]
        ProxyService["ProxyService"]
        Database["database.rs"]
    end
    
    subgraph Storage["Data Persistence"]
        SQLite["cc-switch.db"]
        SettingsJSON["settings.json"]
        LiveConfigs["LiveConfigs"]
    end
    
    App --> ProviderList
    ProviderList --> TanStackQuery
    TanStackQuery --> providersApi
    providersApi --> invoke
    invoke --> Commands
    Commands --> ProviderService
    Commands --> McpService
    Commands --> ProxyService
    ProviderService --> Database
    McpService --> Database
    ProxyService --> Database
    Database --> SQLite
    ProviderService --> LiveConfigs
    emit -.-> listen
    listen -.-> TanStackQuery
    ProviderService --> SettingsJSON
```

**Sources**: [package.json:69-94](), [src-tauri/src/lib.rs:14-86]()

---

## Component Interaction Flow

This diagram shows how specific code entities interact during a typical provider switch operation, mapping UI actions through IPC to database updates and file writes.

**Title**: Provider Switch Sequence

```mermaid
sequenceDiagram
    participant User
    participant ProviderCard as "ProviderCard.tsx"
    participant useProviderActions as "useProviderActions.ts"
    participant providersApi as "api/index.ts"
    participant invoke as "invoke()"
    participant switch_provider as "commands.rs"
    participant ProviderService as "ProviderService"
    participant Database as "database.rs"
    
    User->>ProviderCard: "Click provider card"
    ProviderCard->>useProviderActions: "switchProvider()"
    useProviderActions->>providersApi: "switchProvider()"
    providersApi->>invoke: "invoke('switch_provider')"
    invoke->>switch_provider: "IPC call"
    switch_provider->>ProviderService: "service.switch()"
    ProviderService->>Database: "Update is_current flags"
```

**Sources**: [src-tauri/src/lib.rs:14-86]()

---

## Core Subsystems and Child Pages

### 2.1 Technology Stack
The frontend is built with React 18, TypeScript, Tailwind CSS, and shadcn/UI primitives managed via Vite [package.json:22-94](). Server state and caching rely on TanStack Query [package.json:69-69](). The backend is powered by Rust, utilizing Tauri 2.x for desktop integration, Rusqlite for database operations, and Tokio for asynchronous runtime coordination [src-tauri/Cargo.toml:25-92]().
For detailed information, see [Technology Stack](#2.1).

**Sources**: [package.json:22-94](), [src-tauri/Cargo.toml:25-92]()

### 2.2 Application Lifecycle
CC Switch manages application startup through initialization hooks, checking environment conflicts, running database migrations, and setting up tray integration [src-tauri/src/lib.rs:1-50](). Shutdown procedures ensure state consistency and atomic persistence.
For detailed information, see [Application Lifecycle](#2.2).

**Sources**: [src-tauri/src/lib.rs:1-50]()

### 2.3 Data Persistence Architecture
The persistence strategy employs a three-tier model: SQLite as the Single Source of Truth (SSOT) for syncable entities (providers, MCP servers, prompts, skills), live JSON/TOML configuration files for target AI CLI tools, and local JSON stores for device-specific UI preferences [src-tauri/src/lib.rs:15-66]().
For detailed information, see [Data Persistence Architecture](#2.3).

**Sources**: [src-tauri/src/lib.rs:15-66]()

### 2.4 Multi-Application Model
CC Switch abstracts multiple AI CLI applications under a unified `AppType` taxonomy [src-tauri/src/lib.rs:57-57](). It supports both exclusive mode (switching active providers per app) and additive/coexist modes (such as local proxy routing and MCP server synchronization across tools).
For detailed information, see [Multi-Application Model](#2.4).

**Sources**: [src-tauri/src/lib.rs:57-57]()

---

