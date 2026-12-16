<!-- source: DeepWiki mcp.deepwiki.com · repo farion1231/cc-switch · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README_DE.md](README_DE.md)
- [README_JA.md](README_JA.md)
- [README_ZH.md](README_ZH.md)
- [package.json](package.json)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/config/geminiProviderPresets.ts](src/config/geminiProviderPresets.ts)

</details>



## Purpose and Scope

CC Switch is a unified desktop management application designed to streamline the administration of AI-powered CLI tools and autonomous agents [README.md:3-5](). It supports a comprehensive suite of applications including **Claude Code**, **Claude Desktop**, **Codex**, **Gemini CLI**, **Grok Build**, **OpenCode**, **OpenClaw**, **Hermes Agent**, **Pi**, **MiniMax Code**, **Kimi Code**, **DeepSeek Harness**, and **Oh My Pi** [README.md:3-5](), [CHANGELOG.md:10](). 

The application provides a visual, reactive interface to manage API provider configurations, MCP (Model Context Protocol) servers, Skills, system prompts, and local session history. By acting as a single source of truth (SSOT) backed by SQLite, CC Switch eliminates the need for manual editing of complex JSON, TOML, YAML, and `.env` configuration files distributed across various hidden directories [README.md:7](), [src-tauri/Cargo.toml:82]().

For installation guides and initial setup, see [Getting Started](#1.1). For user manuals and release documentation, see [Documentation and Release Notes](#1.2).

Sources: [README.md:3-7](), [CHANGELOG.md:10](), [src-tauri/Cargo.toml:82]()

---

## Problem Statement

Modern AI-assisted development relies on multiple CLI tools and agents, each enforcing distinct configuration layouts, authentication mechanisms, and file storage locations:

| Application | Config Format | Primary Location | Management Complexity |
|------------|---------------|------------------|---------------------|
| **Claude Code** | JSON | `~/.claude/settings.json` | Manual API key rotation, isolated MCP configuration file [src-tauri/Cargo.toml:82]() |
| **Codex** | TOML + JSON | `~/.codex/auth.json`, `config.toml` | Split authentication credentials and application configuration [src-tauri/Cargo.toml:82]() |
| **Gemini CLI** | .env + JSON | `~/.gemini/.env`, `settings.json` | Environment variables mixed with raw JSON parameters [src-tauri/Cargo.toml:82]() |
| **Grok Build** | JSON | `~/.grok-build/config.json` | Fragmented per-app state management [src-tauri/Cargo.toml:82]() |
| **OpenCode** | JSON | `~/.opencode/opencode.json` | Additive multi-provider array mapping and OMO integration [src-tauri/Cargo.toml:82]() |
| **OpenClaw** | JSON | `~/.openclaw/` | Agent workspace files and prompt/memory coordination [src-tauri/Cargo.toml:82]() |
| **Hermes** | JSON/TOML | `~/.hermes/` | Specialized agent memory management and runtime configs [src-tauri/Cargo.toml:82]() |

CC Switch solves this fragmentation by maintaining a local SQLite database that stores all provider presets, profiles, MCP endpoints, and prompts centrally, synchronizing updates atomically to target live configuration files [src-tauri/Cargo.toml:82]().

Sources: [README.md:3-7](), [src-tauri/Cargo.toml:82]()

---

## System Architecture

CC Switch utilizes a strict **three-tier architecture** separating the React/TypeScript presentation layer, the Tauri IPC communication bridge, and the Rust-powered backend service layer [package.json:38-84](), [src-tauri/Cargo.toml:30-47]().

**System Architecture Overview**

```mermaid
graph TB
    subgraph Frontend["Frontend Layer (src/)"]
        AppTsx["App.tsx"]
        ProviderList["ProviderList.tsx"]
        SettingsPage["SettingsPage.tsx"]
        UnifiedMcpPanel["UnifiedMcpPanel.tsx"]
        useProvidersQuery["useProvidersQuery()"]
    end
    
    subgraph IPC["IPC Bridge (Tauri)"]
        invoke["invoke()"]
        listen["listen()"]
        TauriCommands["#[tauri::command] handlers"]
    end
    
    subgraph Backend["Backend Services (src-tauri/src/)"]
        AppState["AppState"]
        ProviderService["ProviderService"]
        McpService["McpService"]
        ProxyService["ProxyService"]
        SkillService["SkillService"]
    end
    
    subgraph Persistence["Data Persistence Layer"]
        Database["Database struct"]
        SQLiteFile["cc-switch.db"]
        LiveConfigs["Live Files (~/.claude, ~/.codex)"]
    end
    
    AppTsx --> useProvidersQuery
    useProvidersQuery --> invoke
    invoke --> TauriCommands
    TauriCommands --> ProviderService
    ProviderService --> AppState
    AppState --> Database
    Database --> SQLiteFile
    ProviderService -.-> LiveConfigs
    TauriCommands -.-> listen
    listen --> useProvidersQuery
```
Sources: [package.json:38-84](), [src-tauri/Cargo.toml:30-47]()

### Architecture Layers

1. **Frontend Layer** (`src/`)
   - `App.tsx` serves as the primary orchestrator, managing view routing and global UI layouts [package.json:84]().
   - Data fetching and caching are powered by TanStack Query hooks like `useProvidersQuery` and `useSettingsQuery` [package.json:69]().

2. **IPC Bridge** (Tauri Framework)
   - Exposes asynchronous backend commands to the UI renderer via Tauri's `invoke` API [src-tauri/Cargo.toml:30]().
   - Emits system events back to the frontend to keep reactive views synchronized [src-tauri/Cargo.toml:30]().

3. **Backend Services** (`src-tauri/src/services/`)
   - `AppState` manages thread-safe shared references (`Arc`) to database connections and runtime states [src-tauri/Cargo.toml:47]().
   - Specialized service modules (`ProviderService`, `McpService`, `ProxyService`, `SkillService`) encapsulate business workflows [src-tauri/Cargo.toml:51-58]().

Sources: [package.json:69-84](), [src-tauri/Cargo.toml:30-58]()

---

## Core Components Mapping

The following diagram links high-level abstraction models to underlying code structures and physical database schemas.

**Data Model to Storage Flow**

```mermaid
graph TB
    subgraph TypeScript["Frontend Types (src/types.ts)"]
        Provider["Provider interface"]
        ProviderMeta["ProviderMeta interface"]
    end
    
    subgraph Rust["Backend Structs (src-tauri/src/)"]
        ProviderStruct["Provider struct"]
        McpServerStruct["McpServer struct"]
        AppSettingsStruct["AppSettings struct"]
    end
    
    subgraph Database["Database Schema (database.rs)"]
        providers_table["providers table"]
        mcp_servers_table["mcp_servers table"]
        skills_table["skills table"]
    end
    
    subgraph Target["Target Environments"]
        claude_settings["~/.claude/settings.json"]
        codex_auth["~/.codex/auth.json"]
    end
    
    Provider -.-> ProviderStruct
    ProviderStruct --> providers_table
    providers_table -.ProviderService.-> claude_settings
    providers_table -.ProviderService.-> codex_auth
    McpServerStruct --> mcp_servers_table
```
Sources: [src-tauri/Cargo.toml:82]()

### Entity Mapping Reference

| Architectural Concept | Frontend Symbol | Backend Entity | Database Entity |
|----------------------|-----------------|----------------|-----------------|
| **AI Provider** | `Provider` [package.json:40]() | `Provider` [src-tauri/Cargo.toml:82]() | `providers` table [src-tauri/Cargo.toml:82]() |
| **MCP Server** | `McpServer` [package.json:40]() | `McpServer` [src-tauri/Cargo.toml:50]() | `mcp_servers` table [src-tauri/Cargo.toml:82]() |
| **Application Settings** | `AppSettings` [package.json:40]() | `AppSettings` [src-tauri/Cargo.toml:82]() | SQLite key-value store [src-tauri/Cargo.toml:82]() |

Sources: [package.json:40](), [src-tauri/Cargo.toml:50-82]()

---

## Application Lifecycle

CC Switch initializes sequentially during startup to guarantee database integrity, configuration migration, and background proxy readiness [src-tauri/Cargo.toml:76-82]().

**Startup Sequence**

```mermaid
sequenceDiagram
    participant main["main.rs"]
    participant lib["lib.rs::run()"]
    participant panic["panic_hook.rs"]
    participant db["Database::init()"]
    participant services["AppState::new()"]
    participant ui["App.tsx"]
    
    main->>lib: "run()"
    lib->>panic: "setup_panic_hook()"
    lib->>db: "Initialize SQLite DB"
    db->>db: "Execute Migrations"
    lib->>services: "Initialize AppState & Services"
    lib->>ui: "Mount Tauri Window"
```
Sources: [src-tauri/Cargo.toml:76-82]()

### Initialization Steps

1. **Panic Hook Configuration**: Captures thread panics and writes diagnostics to disk [src-tauri/Cargo.toml:71]().
2. **Database Initialization**: Sets up SQLite via `rusqlite` bundled drivers and applies incremental schema migrations [src-tauri/Cargo.toml:82]().
3. **Deep Link Registration**: Configures protocol handlers for `ccswitch://` import workflows [src-tauri/src/tauri.conf.json:59-63]().
4. **System Tray Integration**: Builds status tray items for fast provider toggling and lightweight background execution [src-tauri/src/tauri.conf.json:3]().

Sources: [src-tauri/Cargo.toml:71-82](), [src-tauri/tauri.conf.json:3-63]()

---

## Multi-Application Support

CC Switch classifies managed tools into distinct operational models via application type definitions [src-tauri/Cargo.toml:82]().

### Exclusive Mode (Switch Pattern)
Applies to **Claude Code**, **Codex**, **Gemini CLI**, **Grok Build**, and **Pi**. Only one API provider configuration can be active at any given moment. Switching providers atomically replaces the target configuration file or authentication token state [src-tauri/Cargo.toml:82]().

### Additive Mode (Coexist Pattern)
Applies to **OpenCode**, **OpenClaw**, **Hermes**, **MiniMax Code**, **Kimi Code**, **DeepSeek Harness**, and **Oh My Pi**, where multiple provider profiles or tool definitions can coexist inside a single configuration document or directory structure [src-tauri/Cargo.toml:82]().

Sources: [src-tauri/Cargo.toml:82]()

---

## Technology Stack

| Layer | Technology | Primary Role |
|-------|-----------|--------------|
| **Frontend UI** | React 18, Tailwind CSS | Component architecture and styling [package.json:38, 84]() |
| **Language** | TypeScript | Type safety and interface contracts [package.json:40]() |
| **State Management** | TanStack Query | Asynchronous caching, synchronization, and polling [package.json:69]() |
| **Desktop Shell** | Tauri 2 | Native application container and system integration [src-tauri/Cargo.toml:30]() |
| **Backend Runtime** | Rust (Edition 2021) | High-performance system services, parsing, and file I/O [src-tauri/Cargo.toml:8-47]() |
| **Database** | SQLite (`rusqlite`) | Structured ACID persistence and single source of truth [src-tauri/Cargo.toml:82]() |
| **Proxy Engine** | Axum, Hyper, Tower | High-concurrency local request routing and failover [src-tauri/Cargo.toml:51-58]() |
| **Internationalization** | i18next | Multi-language UI translation (EN, ZH, JA, ZH-TW) [package.json:82-87]() |

Sources: [package.json:1-93](), [src-tauri/Cargo.toml:1-144]()

---

