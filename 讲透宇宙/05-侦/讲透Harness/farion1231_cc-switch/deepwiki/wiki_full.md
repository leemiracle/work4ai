# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_DE.md](README_DE.md)
- [README_JA.md](README_JA.md)
- [README_ZH.md](README_ZH.md)
- [docs/user-manual/ja/5-faq/5.2-questions.md](docs/user-manual/ja/5-faq/5.2-questions.md)
- [src/config/geminiProviderPresets.ts](src/config/geminiProviderPresets.ts)

</details>



This page guides technical users and developers through the installation process, backend initialization sequence, tool environment detection, adding the initial provider, and navigating the application interface. CC Switch acts as a unified manager for AI CLI tools including Claude Code, Claude Desktop, Codex, Gemini CLI, Grok Build, OpenCode, OpenClaw, Hermes Agent, Pi, MiniMax Code, Kimi Code, DeepSeek Harness, and Oh My Pi [README.md:3-5]().

---

## System Requirements & Architecture Footprint

CC Switch is architected around Tauri 2.0 [README.md:9](), bridging a React/TypeScript frontend with a native Rust backend via IPC commands. It runs across major operating systems.

| Platform | Minimum Version | Supported Architectures | Native Integration |
| :--- | :--- | :--- | :--- |
| **Windows** | Windows 10+ | x64 | Registry autostart, MSI / Portable ZIP (`portable.ini`) [src-tauri/src/commands/misc.rs:67-76]() |
| **macOS** | macOS 12 (Monterey)+ | Intel (x64) / Apple Silicon (arm64) | LaunchAgent autostart, Homebrew Cask, Signed/Notarized DMG [docs/user-manual/en/1-getting-started/1.2-installation.md:126-143]() |
| **Linux** | Modern Distros | x64 / ARM64 | XDG autostart, AppImage, `.deb`, `.rpm`, Arch AUR (`cc-switch-bin`) [docs/user-manual/en/1-getting-started/1.2-installation.md:153-189]() |

Sources: [README.md:9-10](), [src-tauri/src/commands/misc.rs:67-76](), [docs/user-manual/en/1-getting-started/1.2-installation.md:105-189]()

---

## Installation & Distribution Targets

Most managed CLI tools depend on a local Node.js environment (recommended Node.js 18 LTS or higher) [docs/user-manual/en/1-getting-started/1.2-installation.md:15-19](). CC Switch itself is packaged for multiple distribution channels:

* **Portable Mode**: On Windows, the presence of a `portable.ini` file adjacent to the executable switches the storage backend to local portable directories [src-tauri/src/commands/misc.rs:67-76]().
* **CLI Runtimes**: Underlying tools are installed via global npm packages, e.g., Claude Code (`@anthropic-ai/claude-code`), Codex (`@openai/codex`), and Gemini CLI (`@google/gemini-cli`) [docs/user-manual/en/1-getting-started/1.2-installation.md:72-100](). Their execution health is monitored by CC Switch's environment detector [src-tauri/src/commands/misc.rs:105-178]().

Sources: [src-tauri/src/commands/misc.rs:67-178](), [docs/user-manual/en/1-getting-started/1.2-installation.md:59-189]()

---

## First Launch: Initialization Sequence

When the application boots, the frontend bootstrap sequence invokes Rust backend procedures to initialize state stores, verify migration schemas, and check portable environment configurations [src-tauri/src/commands/misc.rs:67-97]().

```mermaid
graph TD
    subgraph "Natural Space"
        A["User Launches CC Switch"] --> B["Application Bootstrapping"]
    end

    subgraph "Code Entity Space"
        B --> C["bootstrap() in main.tsx"]
        C --> D["is_portable_mode() in misc.rs"]
        D -- "Detects portable.ini" --> E["Set Portable Storage Path"]
        D -- "Standard Run" --> F["Set Default ~/.cc-switch/ Path"]
        F --> G["get_init_error()"]
        G --> H["get_migration_result()"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 1.1.1: Initialization Data Flow bridging user execution to backend Rust commands.*

Sources: [src-tauri/src/commands/misc.rs:67-97](), [src/lib/api/settings.ts:64-66]()

---

## Tool Environment Detection

CC Switch inspects the host system to discover installed AI CLI tools, verifying their binary executables and version strings via `get_tool_versions` [src-tauri/src/commands/misc.rs:152-178]().

```mermaid
sequenceDiagram
    participant FE as "Frontend (AboutSection.tsx)"
    participant BE as "Backend (misc.rs)"
    participant OS as "Operating System"

    FE->>BE: "invoke('get_tool_versions')"
    BE->>OS: "Execute tool --version"
    OS-->>BE: "Return version string or std err"
    BE->>BE: "Parse output & populate ToolVersion struct"
    BE-->>FE: "Result<Vec<ToolVersion>, String>"
```
*Figure 1.1.2: Sequence diagram for CLI tool version detection.*

Sources: [src-tauri/src/commands/misc.rs:152-178](), [src/components/settings/AboutSection.tsx:50-60](), [src/lib/api/settings.ts:236-250]()

---

## Adding Your First Provider & Managed App Mapping

CC Switch abstracts configuration management across various CLI tools by mapping UI provider entities to their respective disk configurations [src-tauri/src/commands/misc.rs:114-116]().

| UI Application Name | Internal Tool Key | Default Disk Configuration Directory |
| :--- | :--- | :--- |
| Claude Code | `claude` | `~/.claude/` [docs/user-manual/en/1-getting-started/1.5-settings.md:115]() |
| Claude Desktop | `claude-desktop` | OS-Specific 3P Profile [docs/user-manual/en/2-providers/2.6-claude-desktop.md:14]() |
| Codex | `codex` | `~/.codex/` [docs/user-manual/en/1-getting-started/1.5-settings.md:116]() |
| Gemini CLI | `gemini` | `~/.gemini/` [docs/user-manual/en/1-getting-started/1.5-settings.md:117]() |
| Grok Build | `grok` | `~/.grok/` [docs/user-manual/en/1-getting-started/1.5-settings.md:118]() |
| OpenCode | `opencode` | `~/.config/opencode/` [docs/user-manual/en/1-getting-started/1.5-settings.md:119]() |
| OpenClaw | `openclaw` | `~/.openclaw/` [docs/user-manual/en/1-getting-started/1.5-settings.md:120]() |
| Hermes Agent | `hermes` | `~/.hermes/` [docs/user-manual/en/1-getting-started/1.5-settings.md:121]() |

Sources: [src-tauri/src/commands/misc.rs:114-116](), [docs/user-manual/en/1-getting-started/1.5-settings.md:115-121](), [docs/user-manual/en/2-providers/2.6-claude-desktop.md:14]()

---

## Basic Navigation, Personalization & Lightweight Mode

Users access configuration panels via the sidebar or the global shortcut `Cmd/Ctrl + ,` [docs/user-manual/en/1-getting-started/1.5-settings.md:5-9](). 

* **Language Support**: Multi-language support (English, Simplified Chinese, Traditional Chinese, Japanese) managed via `LanguageSettings.tsx` [src/components/settings/LanguageSettings.tsx:5-39]().
* **Lightweight Mode**: A memory-optimized state where the main UI window is completely destroyed while background tray operations remain active [docs/user-manual/en/1-getting-started/1.5-settings.md:50-85]().
* **Data Import/Export**: Users can backup or restore configuration databases via SQL dump procedures (`export_config_to_file` and `import_config_from_file`) [src/lib/api/settings.ts:127-133](), alongside automated backup intervals [docs/user-manual/en/1-getting-started/1.5-settings.md:195-202]().

Sources: [src/lib/api/settings.ts:1-250](), [docs/user-manual/en/1-getting-started/1.5-settings.md:1-202](), [src/components/settings/LanguageSettings.tsx:1-41]()

---

# Page: Documentation and Release Notes

# Documentation and Release Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/aggregation-mode-guide-zh.md](docs/guides/aggregation-mode-guide-zh.md)
- [docs/release-notes/v4.0.25-en.md](docs/release-notes/v4.0.25-en.md)
- [docs/release-notes/v4.0.25-ja.md](docs/release-notes/v4.0.25-ja.md)
- [docs/release-notes/v4.0.25-zh.md](docs/release-notes/v4.0.25-zh.md)
- [docs/release-notes/v4.0.26-en.md](docs/release-notes/v4.0.26-en.md)
- [docs/release-notes/v4.0.26-ja.md](docs/release-notes/v4.0.26-ja.md)
- [docs/release-notes/v4.0.26-zh.md](docs/release-notes/v4.0.26-zh.md)
- [src-tauri/src/proxy/codex_quota_protection.rs](src-tauri/src/proxy/codex_quota_protection.rs)
- [src-tauri/src/proxy/error.rs](src-tauri/src/proxy/error.rs)
- [src-tauri/src/proxy/error_mapper.rs](src-tauri/src/proxy/error_mapper.rs)
- [src/components/settings/CodexAuthSettings.tsx](src/components/settings/CodexAuthSettings.tsx)
- [src/components/settings/CodexQuotaProtectionSettings.tsx](src/components/settings/CodexQuotaProtectionSettings.tsx)
- [src/whats-new/4.0.25.json](src/whats-new/4.0.25.json)
- [src/whats-new/4.0.26.json](src/whats-new/4.0.26.json)

</details>



## Purpose and Scope

This wiki page maps the `docs/` documentation tree and the application-level `whats-new` data pipeline within CC Switch. It details the structure of the multi-language user manuals, guides, release notes, and the JSON-driven What's New system consumed directly by the React frontend (`src/whats-new/`) [src/whats-new/4.0.26.json:1-33]().

---

## 1. Directory Tree Architecture

The CC Switch repository maintains documentation and release artifacts in a structured `docs/` directory alongside the application's runtime metadata in `src/whats-new/`.

```
docs/
├── guides/
    └── aggregation-mode-guide-zh.md
├── release-notes/
    ├── v4.0.25-en.md
    ├── v4.0.25-ja.md
    ├── v4.0.25-zh.md
    ├── v4.0.26-en.md
    ├── v4.0.26-ja.md
    ├── v4.0.26-zh.md
    └── ...
src/
└── whats-new/
    ├── 4.0.25.json
    └── 4.0.26.json
```

Sources: `docs/release-notes/v4.0.26-en.md:1-5()`, `src/whats-new/4.0.26.json:1-33()`, `docs/guides/aggregation-mode-guide-zh.md:1-10()`

---

## 2. Release Notes and Localization Pipeline

Release notes are maintained per version with localized markdown variants (`-en.md`, `-zh.md`, `-ja.md`) to support global users. 

### Implementation Details
- **Naming Convention**: `v{major}.{minor}.{patch}-{lang}.md` under `docs/release-notes/`.
- **Content Organization**: Each release note document provides a high-level summary followed by explicit sections for **New**, **Changes**, **Fixes**, and acknowledgments [docs/release-notes/v4.0.26-en.md:1-65]().
- **Cross-Referencing**: Release notes link back to GitHub issues and pull requests (e.g., `[#5234](https://github.com/farion1231/cc-switch/issues/5234)`) and reference foundational release documentation for major versions [docs/release-notes/v4.0.26-en.md:3-43]().

```mermaid
graph TD
    A["Release Markdown Files"] --> B["docs/release-notes/v4.0.26-en.md"]
    A --> C["docs/release-notes/v4.0.26-zh.md"]
    A --> D["docs/release-notes/v4.0.26-ja.md"]
    B --> E["GitHub Releases / Web Docs"]
    C --> E
    D --> E
```
Sources: `docs/release-notes/v4.0.26-en.md:1-65()`

---

## 3. User Guides and Technical Manuals

In-depth technical guides are located in `docs/guides/`. These guides map natural language operational workflows to application features, such as the multi-application Aggregation Mode (`docs/guides/aggregation-mode-guide-zh.md`) [docs/guides/aggregation-mode-guide-zh.md:1-11]()

### Key Guide Topics
- **Aggregation Mode (`aggregation-mode-guide-zh.md`)**: Documents how CC Switch routes models across multiple providers simultaneously for tools like Claude Code and Codex [docs/guides/aggregation-mode-guide-zh.md:5-10]().
- **Model Synchronization**: Explains automatic pulling from `models.dev`, capability backfilling (context windows, thinking levels), and default provider mapping [docs/guides/aggregation-mode-guide-zh.md:53-72]().

```mermaid
graph TD
    F["User Guide Source"] --> G["docs/guides/aggregation-mode-guide-zh.md"]
    G --> H["Model Picker Integration"]
    G --> I["Provider Aggregation Setup"]
    G --> J["Sub-agent Configuration"]
```
Sources: `docs/guides/aggregation-mode-guide-zh.md:1-72()`

---

## 4. What's New JSON Data Engine

CC Switch consumes structured JSON files located in `src/whats-new/` to render changelogs and notifications directly inside the application UI upon updates.

### Schema and Structure
Each JSON file corresponds to a release version and defines an array of localized update items categorized by type (`new`, `fix`, etc.) [src/whats-new/4.0.26.json:1-33]().

```json
{
  "version": "4.0.26",
  "items": [
    {
      "type": "new",
      "zh": "授权中心和官方卡片显示账号的订阅计划",
      "zh-TW": "授權中心和官方卡片顯示帳號的訂閱方案",
      "en": "The Auth Center and official cards now show each account's plan",
      "ja": "アカウントと公式カードにサブスクリプションプランを表示"
    }
  ]
}
```

```mermaid
graph TD
    K["src/whats-new/4.0.26.json"] --> L["Frontend WhatsNew Modal Component"]
    L --> M["Language Selector i18n Lookup"]
    M --> N["Rendered UI Changelog Items"]
```
Sources: `src/whats-new/4.0.26.json:1-33()`

---

# Page: Architecture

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

# Page: Technology Stack

# Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)

</details>



This document details the technologies, frameworks, and libraries used to build CC Switch. It covers both frontend (React/TypeScript) and backend (Rust/Tauri) stacks, database integration, proxy infrastructure, build tooling, and platform-specific dependencies.

For information about the overall system architecture and how these technologies integrate, see [Architecture](). For development setup and build processes, see [Development Build System]().

---

## Technology Overview

CC Switch is built as a Tauri 2 desktop application combining a web-based frontend with a Rust-powered backend. This architecture provides native performance, small binary size, and cross-platform compatibility across Windows, macOS, and Linux [src-tauri/Cargo.toml:1-8]() [src-tauri/tauri.conf.json:1-70]().

### System Integration & Component Mapping
```mermaid
graph TB
    subgraph "Frontend Layer"
        SRC_MAIN["src/main.tsx<br/>Bootstrap Entry"]
        SRC_APP["src/App.tsx<br/>Root Component"]
        QUERY["queryClient<br/>lib/query.ts"]
    end
    
    subgraph "IPC Bridge"
        TAURI_API["@tauri-apps/api<br/>Frontend ↔ Backend Bridge"]
    end
    
    subgraph "Backend Layer"
        TAURI_CORE["tauri::Builder<br/>Framework Core"]
        SQLITE["rusqlite<br/>SQLite Database"]
        AXUM["axum::Router<br/>Proxy Service"]
        REQWEST["reqwest::Client<br/>HTTP Upstream"]
    end
    
    SRC_MAIN --> SRC_APP
    SRC_APP --> QUERY
    QUERY --> TAURI_API
    TAURI_API --> TAURI_CORE
    TAURI_CORE --> SQLITE
    TAURI_CORE --> AXUM
    AXUM --> REQWEST
```

**Sources:** [package.json:1-94](), [src-tauri/Cargo.toml:1-126](), [src-tauri/tauri.conf.json:1-71]()

---

## Frontend Technology Stack

### Core Framework: React + TypeScript

The frontend uses **React 18.2** with **TypeScript 5.3** for type-safe component development [package.json:28,40,84](). The application is structured as a single-page application (SPA) with multiple views managed through local state and centralized providers.

### Frontend Code Entity Architecture
```mermaid
graph LR
    subgraph "UI Entry & Routing"
        MAIN["src/main.tsx<br/>Application Boot"]
        APP["src/App.tsx<br/>Root Component"]
    end
    
    subgraph "State & Data"
        TQ["@tanstack/react-query<br/>Server State Sync"]
        HOOKS["src/hooks/<br/>Custom React Hooks"]
    end
    
    subgraph "UI Primitives & Styling"
        UI["src/components/ui/<br/>Radix Primitives"]
        TW["tailwind.config.cjs<br/>Design Tokens"]
    end
    
    MAIN --> APP
    APP --> TQ
    APP --> HOOKS
    APP --> UI
    UI --> TW
```

**Sources:** [src/main.tsx:1-155](), [package.json:69,84]()

### State Management: TanStack Query

**TanStack Query 5.90** manages all server-side state. It handles the synchronization between the frontend and the Rust backend's database via Tauri's IPC [package.json:69]().

- **Data Sync:** Fetches data from the backend via `invoke` commands and query bindings.
- **Caching:** Automatically manages cache invalidation using `queryClient` instances.
- **Virtualization:** Uses `@tanstack/react-virtual` to handle long lists such as session history and provider lists efficiently [package.json:70]().

### UI Framework: Radix UI + Tailwind CSS

The UI is built on **Radix UI** primitives for accessible components, styled with **Tailwind CSS 3.4** [package.json:38,56-68]():

- **Radix UI Components:** Extensive use of `@radix-ui/react-*` libraries for UI elements like Accordion, Dialog, Tabs, and Switch [package.json:56-68]().
- **Tailwind CSS:** Integrated via `tailwindcss`, `postcss`, and `autoprefixer` [package.json:31,36,38](). The configuration uses a custom design system with support for dark/light themes.
- **Icons:** Powered by `lucide-react` [package.json:83]().
- **Animations:** Managed by `framer-motion` [package.json:81]().
- **Notifications:** Managed by `sonner` [package.json:90]().

### Code Editor: CodeMirror

**CodeMirror 6.x** provides in-app code editing for configuration files, MCP configurations, and prompts with language-specific support for JavaScript, JSON, and Markdown [package.json:45-51,79]().

**Sources:** [package.json:22-94]()

---

## Backend Technology Stack

### Framework: Tauri 2

**Tauri 2.8.2** provides the desktop application framework [src-tauri/Cargo.toml:30](). It enables the frontend to access native OS capabilities through a secure IPC bridge.

- **Security:** Strict Content Security Policy (CSP) and asset protocol configuration defined in `tauri.conf.json` [src-tauri/tauri.conf.json:29-36]().
- **Plugins:** Official plugins for logging, updater, process management, deep links, window state, and local store [src-tauri/Cargo.toml:31-38]().

### Backend Code Entity Architecture
```mermaid
graph TB
    subgraph "Tauri Runtime"
        BUILDER["tauri::Builder<br/>Initialization"]
        CMDS["tauri::command<br/>IPC Handlers"]
    end
    
    subgraph "Core Data & Proxy"
        SQLITE_DAO["rusqlite<br/>SQLite Storage"]
        AXUM_SRV["axum::Router<br/>Local Proxy Service"]
        REQ["reqwest::Client<br/>API Dispatcher"]
        JS["rquickjs<br/>Script Execution"]
    end
    
    BUILDER --> CMDS
    CMDS --> SQLITE_DAO
    CMDS --> AXUM_SRV
    AXUM_SRV --> REQ
    CMDS --> JS
```

**Sources:** [src-tauri/Cargo.toml:30,42,51,70,76](), [src-tauri/tauri.conf.json:1-71]()

### Database: SQLite (via rusqlite)

**rusqlite 0.31** provides the interface to the application's SQLite database. The implementation uses the `bundled` feature to ensure a consistent SQLite version across all platforms [src-tauri/Cargo.toml:82]().

- **Functionality:** Supports database backups, hooks for synchronization, and schema version management [src-tauri/Cargo.toml:82]().
- **Initialization:** The backend handles configuration load errors and database versioning, reporting errors to the frontend.

### Proxy & Networking

- **Axum 0.7:** Powers the local proxy service for request interception and failover [src-tauri/Cargo.toml:55]().
- **Reqwest 0.12:** Handles all upstream AI API communication with `rustls-tls` and SOCKS proxy support [src-tauri/Cargo.toml:42]().
- **Tokio:** The underlying async runtime providing multi-threading and sync primitives [src-tauri/Cargo.toml:47]().
- **rquickjs 0.8:** Embedded JavaScript engine for executing custom provider usage scripts and model fetching logic [src-tauri/Cargo.toml:70]().

**Sources:** [src-tauri/Cargo.toml:39-92]()

---

## Build and Deployment Tools

### Dependency Management

- **Frontend:** Managed using `pnpm` version 10.12.3 [package.json:21]().
- **Backend:** Managed using `cargo` with Rust 1.85.0+ [src-tauri/Cargo.toml:9]().

### Optimization Profile
The release profile is tuned for small binary size and execution performance [src-tauri/Cargo.toml:130-138]():
- `codegen-units = 16`: Balances compilation throughput and optimization [src-tauri/Cargo.toml:133]().
- `lto = "thin"`: Link-Time Optimization enabled across crates [src-tauri/Cargo.toml:134]().
- `opt-level = "s"`: Optimized for binary size to reduce final distribution footprint [src-tauri/Cargo.toml:135]().
- `strip = "symbols"`: Removes debugging symbols from release binaries [src-tauri/Cargo.toml:138]().
- `panic = "unwind"`: Allows panic hooks to capture backtraces [src-tauri/Cargo.toml:137]().

### Distribution & Updates
- **Windows:** MSI installer generated via WiX (`per-user-main.wxs`) along with portable ZIP support [src-tauri/tauri.conf.json:48-52]().
- **macOS:** Universal binaries targeting minimum system version 12.0 [src-tauri/tauri.conf.json:53-56]().
- **Auto-Update:** Integrated Tauri updater with signature verification using a public key and endpoints for `latest.json` [src-tauri/Cargo.toml:34](), [src-tauri/tauri.conf.json:63-70]().

**Sources:** [src-tauri/Cargo.toml:130-144](), [src-tauri/tauri.conf.json:37-70](), [package.json:1-21]()

---

# Page: Application Lifecycle

# Application Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/startup_tests.rs](src-tauri/src/commands/startup_tests.rs)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/linux_fix.rs](src-tauri/src/linux_fix.rs)
- [src-tauri/src/tray_panel.rs](src-tauri/src/tray_panel.rs)
- [src/tray-panel/tray-panel.css](src/tray-panel/tray-panel.css)
- [tests/components/TrayPanel.styles.test.ts](tests/components/TrayPanel.styles.test.ts)

</details>



This page documents the startup sequence, initialization logic, data migration handling, shutdown procedures, auto-launch integration, and lightweight mode of CC Switch. It covers the complete lifecycle from process launch to graceful termination, including configuration directory resolution, database initialization, schema migration handling, lightweight mode, system tray integration, and platform-specific window recovery patches.

---

## 1. Application Entry Point and Initialization Sequence

The application lifecycle begins in the `run()` function defined in `src-tauri/src/lib.rs` [src-tauri/src/lib.rs:1-86](). Before execution enters the Tauri event loop, platform-specific bootstrap code sets up environment variables and WebKit/driver workarounds.

### Startup & Initialization Sequence Diagram (Code Entity Space Bridge)

```mermaid
sequenceDiagram
    participant Main as "main.rs"
    participant Run as "lib.rs::run()"
    participant Hook as "panic_hook::setup_panic_hook()"
    participant DB as "database::Database::init()"
    participant State as "store::AppState"
    participant Tray as "tray::create_tray_menu()"
    participant Frontend as "src/App.tsx"

    Main->>Run: "main()" invokes "run()"
    Run->>Hook: "setup_panic_hook()"
    Run->>DB: "Database::init()"
    Note over DB: "Opens SQLite DB & applies migrations"
    Run->>State: "AppState::new(db)"
    Run->>Tray: "create_tray_menu()"
    Run->>Frontend: "Tauri bootstrap WebView"
    Frontend->>Frontend: "invoke('get_init_error')"
```
Sources: [src-tauri/src/lib.rs:1-86](), [src/App.tsx:1-155]()

**Key Responsibilities during Startup:**
- **Panic Hook Setup:** Registers a global panic hook via `panic_hook::setup_panic_hook()` to catch unhandled errors [src-tauri/src/lib.rs:1-86]().
- **Tauri Plugin Registration:** Registers core plugins including single-instance, deep-link, updater, dialog, shell, and window-state [src-tauri/src/lib.rs:1-86]().
- **Database Initialization:** Opens the SQLite database connection via `Database::init()` and executes incremental migrations [src-tauri/src/lib.rs:1-86]().
- **State Container Creation:** Instantiates `AppState` holding the database handle and shared service references [src-tauri/src/lib.rs:1-86]().

Sources: [src-tauri/src/lib.rs:1-86](), [src-tauri/src/store.rs:1-31]()

---

## 2. Configuration Directory Resolution

CC Switch resolves its active configuration directory through a prioritized multi-stage evaluation process to support both standard installations and custom path overrides.

### Directory Resolution Logic
1. **Store Override Check:** The application checks for an active configuration directory override stored in the Tauri plugin store via `app_store` [src-tauri/src/app_store.rs:1-56]().
2. **Platform Default:** If no override is present, it defaults to the standard platform application data directory (`~/.cc-switch` on Unix-like systems) [src-tauri/src/config.rs:1-122]().
3. **Windows Legacy Path Fallback:** On Windows, it verifies whether a legacy database exists under `$HOME/.cc-switch` to prevent configuration loss [src-tauri/src/config.rs:1-122]().

Sources: [src-tauri/src/app_store.rs:1-56](), [src-tauri/src/config.rs:1-122]()

---

## 3. Database Initialization and Migration Handling

The SQLite database serves as the Single Source of Truth (SSOT) for all provider records, MCP server configurations, prompt templates, and application settings.

### Schema Migration and State Flow
- **Incremental Migrations:** Executed during `Database::init()` to bring database schemas up to date with the current binary version [src-tauri/src/lib.rs:1-86]().
- **Legacy JSON Migration:** On first run or when legacy files are detected, configuration migration utilities translate legacy files into relational SQLite rows.
- **Error Handling:** Backend initialization errors are captured in a global synchronization primitive (`init_status.rs`) and polled by the React frontend during bootstrap via Tauri IPC commands.

Sources: [src-tauri/src/lib.rs:1-86](), [src-tauri/src/database.rs:1-65]()

---

## 4. Lightweight Mode and System Tray Integration

CC Switch supports running persistently in the background via system tray integration (`tray_panel.rs`) and a resource-saving lightweight mode (`lightweight.rs`).

### Lightweight Mode & Tray Architecture (Code Entity Space Bridge)

```mermaid
sequenceDiagram
    participant Window as "Tauri WebviewWindow"
    participant Tray as "tray::create_tray_menu()"
    participant Lightweight as "lightweight::"
    participant Proxy as "proxy::"

    Window->>Tray: "Close requested / Minimize to tray"
    alt Lightweight Mode Active
        Window->>Lightweight: "Destroy webview window to free UI memory"
        Lightweight->>Proxy: "Keep proxy server & background daemons running"
        Tray->>Lightweight: "Recreate webview window on tray icon click"
    end
```
Sources: [src-tauri/src/lib.rs:1-86](), [src-tauri/src/lightweight.rs:1-50](), [src-tauri/src/tray_panel.rs:25-50]()

- **Close Window Handling:** Depending on user settings (`minimizeToTrayOnClose`), closing the main window hides or destroys the webview window instead of exiting the entire process [src-tauri/src/lib.rs:1-86]().
- **Lightweight State:** When active, the main window resources are released while background proxy services and tray event loops remain fully operational [src-tauri/src/lightweight.rs:1-50]().
- **Linux Webview Workarounds:** On Linux, webview creation configures specific WebKitGTK parameters like disabling hardware acceleration [src-tauri/src/linux_fix.rs:43-60]() and running nudge sequences to solve input region focus bugs [src-tauri/src/linux_fix.rs:176-203]().

Sources: [src-tauri/src/lib.rs:1-86](), [src-tauri/src/lightweight.rs:1-50](), [src-tauri/src/linux_fix.rs:43-203](), [src-tauri/src/tray_panel.rs:25-50]()

---

## 5. Auto-Launch and Portable Mode

CC Switch provides platform-specific auto-launch capabilities and supports self-contained portable deployments.

### Auto-Launch Implementation
- **Platform Handlers:** Managed via `auto_launch.rs` [src-tauri/src/auto_launch.rs:1-70](). It utilizes registry entries or XDG autostart on Windows and Linux, and resolves the `.app` bundle path on macOS.
- **Portable Mode Detection:** Checks for the presence of a `portable.ini` file adjacent to the executable [src-tauri/src/commands/misc.rs:1-80](). When detected, file operations and database paths are restricted locally to the executable directory.

Sources: [src-tauri/src/auto_launch.rs:1-70](), [src-tauri/src/commands/misc.rs:1-80]()

---

## 6. Shutdown Procedures

When CC Switch receives a termination signal or explicit exit command, it performs a graceful shutdown sequence to ensure data integrity:

1. **Proxy Server Termination:** Active background proxy listener sockets and connection pools are safely terminated [src-tauri/src/lib.rs:1-86]().
2. **Database Flushing:** Pending database transactions are flushed and SQLite connection handles are closed cleanly [src-tauri/src/lib.rs:1-86]().
3. **Event Cleanup:** Tauri `RunEvent::Exit` handlers execute final cleanup routines before the host process terminates [src-tauri/src/lib.rs:1-86]().

Sources: [src-tauri/src/lib.rs:1-86]()

---

# Page: Data Persistence Architecture

# Data Persistence Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/database/backup.rs](src-tauri/src/database/backup.rs)
- [src-tauri/src/database/dao/failover.rs](src-tauri/src/database/dao/failover.rs)
- [src-tauri/src/database/dao/providers.rs](src-tauri/src/database/dao/providers.rs)
- [src-tauri/src/database/dao/providers_tests.rs](src-tauri/src/database/dao/providers_tests.rs)
- [src-tauri/src/database/dao/proxy.rs](src-tauri/src/database/dao/proxy.rs)
- [src-tauri/src/database/dao/settings.rs](src-tauri/src/database/dao/settings.rs)
- [src-tauri/src/database/mod.rs](src-tauri/src/database/mod.rs)
- [src-tauri/src/database/schema.rs](src-tauri/src/database/schema.rs)
- [src-tauri/src/proxy/body_filter.rs](src-tauri/src/proxy/body_filter.rs)
- [src-tauri/src/proxy/handler_context.rs](src-tauri/src/proxy/handler_context.rs)
- [src-tauri/src/proxy/json_canonical.rs](src-tauri/src/proxy/json_canonical.rs)
- [src-tauri/src/proxy/provider_router.rs](src-tauri/src/proxy/provider_router.rs)
- [src-tauri/src/usage_events.rs](src-tauri/src/usage_events.rs)
- [src/hooks/useUsageAutoRefresh.ts](src/hooks/useUsageAutoRefresh.ts)
- [src/hooks/useUsageEventBridge.ts](src/hooks/useUsageEventBridge.ts)
- [src/lib/windowActivity.ts](src/lib/windowActivity.ts)
- [tests/hooks/useUsageAutoRefresh.test.tsx](tests/hooks/useUsageAutoRefresh.test.tsx)
- [tests/hooks/useUsageEventBridge.test.tsx](tests/hooks/useUsageEventBridge.test.tsx)
- [tests/lib/windowActivity.test.ts](tests/lib/windowActivity.test.ts)

</details>



This document describes CC Switch's three-tier data persistence system, covering the SQLite database acting as the Single Source of Truth (SSOT), live configuration files read by AI CLI tools, device-specific storage, and the backup and migration mechanisms connecting them.

Sources: [src-tauri/src/database/schema.rs:18-149](), [src-tauri/src/database/mod.rs:52-157](), [src-tauri/src/database/backup.rs:26-105]()

## Three-Tier Persistence Strategy

CC Switch implements a three-tier persistence strategy to separate concerns, isolate device-specific configurations, and maintain a central source of truth across multiple AI CLI tool integrations.

Title: "Three-Tier Persistence Architecture"
```mermaid
graph TB
    subgraph Tier1["Tier 1: Single Source of Truth (SSOT)"]
        Database_Instance["Database (SQLite: cc-switch.db)"]
        DBTables["Tables:
        - providers [src-tauri/src/database/schema.rs:27]
        - mcp_servers [src-tauri/src/database/schema.rs:64]
        - prompts [src-tauri/src/database/schema.rs:83]
        - skills [src-tauri/src/database/schema.rs:91]
        - settings [src-tauri/src/database/schema.rs:130]
        - proxy_config [src-tauri/src/database/schema.rs:136]"]
    end
    
    subgraph Tier2["Tier 2: Live Configuration Files"]
        ClaudeSettings["~/.claude/settings.json"]
        CodexConfig["~/.codex/config.toml"]
        GeminiEnv["~/.gemini/.env"]
    end
    
    subgraph Tier3["Tier 3: Device-Specific Storage"]
        SettingsJSON["~/.cc-switch/settings.json"]
        Backups["~/.cc-switch/backups/ (*.sql files)"]
        SkillsSSOT["~/.cc-switch/skills/"]
    end
    
    Database_Instance -->|"Database::save_provider()"| ClaudeSettings
    Database_Instance -->|"Database::save_provider()"| CodexConfig
    Database_Instance -->|"Database::save_provider()"| GeminiEnv
    
    Database_Instance -. "export_sql()" .-> Backups
    SkillsSSOT -. "Sync/Deployment" .-> ClaudeSettings
```

Sources: [src-tauri/src/database/schema.rs:27-136](), [src-tauri/src/database/mod.rs:78-157](), [src-tauri/src/database/backup.rs:118-138]()

## Tier 1: SQLite Database (SSOT)

The SQLite database stored at `~/.cc-switch/cc-switch.db` serves as the authoritative repository for all syncable state. The Rust backend uses a `Database` struct containing a `Mutex<Connection>` to ensure thread-safe concurrent access across Tauri commands and asynchronous tasks [src-tauri/src/database/mod.rs:78-82]().

### Database Initialization & Lifecycle

Initialization is orchestrated via `Database::init()`, which verifies paths, opens the connection, applies foreign key constraints, sets up incremental auto-vacuuming, runs pre-migration backups, and applies schema migrations [src-tauri/src/database/mod.rs:100-157]().

Title: "Database Initialization Sequence"
```mermaid
graph TD
    Start["App Start"] --> Init["Database::init()"]
    Init --> Path["get_app_config_dir()"]
    Path --> Open["Connection::open()"]
    Open --> Pragma["PRAGMA foreign_keys = ON"]
    Pragma --> Tables["create_tables()"]
    Tables --> Backup["backup_database_file()"]
    Backup --> Migrate["apply_schema_migrations()"]
    Migrate --> Vacuum["PRAGMA auto_vacuum = INCREMENTAL"]
    Vacuum --> Seed["ensure_model_pricing_seeded()"]
    Seed --> Ready["Database Ready"]
```

Sources: [src-tauri/src/database/mod.rs:100-157](), [src-tauri/src/database/schema.rs:18-21]()

### Schema Version Management

Schema evolution is governed by SQLite's `user_version` pragma. The current schema version is defined by `SCHEMA_VERSION` (currently set to `24`) [src-tauri/src/database/mod.rs:52-54]().

| Table Name | Purpose | Key Columns |
|------------|---------|-------------|
| `providers` | AI CLI provider configurations | `id`, `app_type`, `settings_config`, `is_current` [src-tauri/src/database/schema.rs:27-43]() |
| `provider_endpoints` | Secondary endpoint URLs per provider | `id`, `provider_id`, `app_type`, `url` [src-tauri/src/database/schema.rs:50-60]() |
| `mcp_servers` | Centralized Model Context Protocol servers | `id`, `name`, `server_config`, `enabled_claude`, `enabled_gemini` [src-tauri/src/database/schema.rs:64-77]() |
| `prompts` | Prompt library across application scopes | `id`, `app_type`, `name`, `content`, `enabled` [src-tauri/src/database/schema.rs:83-87]() |
| `skills` | Centralized skill definitions and enablement flags | `id`, `name`, `directory`, `enabled_claude`, `content_hash` [src-tauri/src/database/schema.rs:91-116]() |
| `settings` | Device configuration key-value storage | `key`, `value` [src-tauri/src/database/schema.rs:130-133]() |
| `proxy_config` | Local proxy server and circuit breaker parameters | `app_type`, `proxy_enabled`, `max_retries`, `circuit_failure_threshold` [src-tauri/src/database/schema.rs:136-149]() |

Sources: [src-tauri/src/database/schema.rs:27-149](), [src-tauri/src/database/mod.rs:52-54]()

Sources: [src-tauri/src/database/schema.rs:27-149](), [src-tauri/src/database/mod.rs:52-54]()

## Tier 2: Live Configuration Files

Live configuration files are the files located in user home directories (e.g., `~/.claude/settings.json`, `~/.codex/config.toml`) that are read directly by the underlying AI CLI tools.

### Synchronization Logic

- **Live Synchronization**: When providers or configurations change via database mutations (such as `load_providers` and `save_provider`), synchronization routines project database state to live files [src-tauri/src/database/dao/providers.rs:110-151]() [src-tauri/src/database/dao/providers_tests.rs:67-94]().
- **Change Notification Hooks**: Database mutations via `INSERT`, `UPDATE`, or `DELETE` trigger update hooks registered via `register_db_change_hook()` that notify WebDAV and S3 auto-sync services [src-tauri/src/database/mod.rs:84-94]().
- **Atomic Writes**: File writes use helper utilities like `atomic_write` to avoid half-written configuration states during concurrent reads [src-tauri/src/database/backup.rs:137]().

Sources: [src-tauri/src/database/dao/providers.rs:110-151](), [src-tauri/src/database/mod.rs:84-94](), [src-tauri/src/database/backup.rs:137]()

## Tier 3: Device-Specific Storage & Backups

### Settings System
Device-level preferences (such as window positions, UI themes, and global outbound proxies) are kept separate from syncable data within the `settings` table and local config files [src-tauri/src/database/schema.rs:130-133]().

### Backup Mechanism & Security
CC Switch provides robust backup tools supporting manual and automated snapshots coordinated by `BACKUP_FILE_OPERATION_LOCK` [src-tauri/src/database/backup.rs:26-33]().

- **SQL Export & Import**: Databases can be dumped into SQL text format using `export_sql_string` or restored via `import_sql_string` [src-tauri/src/database/backup.rs:118-157]().
- **Import Authorizer**: To prevent malicious SQL files from executing dangerous operations (e.g., attaching unauthorized files or altering pragmas outside white-listed boundaries like `IMPORT_ALLOWED_PRAGMAS`), imports register an `import_authorizer` filter callback [src-tauri/src/database/backup.rs:35-83]().
- **Sync-Aware Export**: `export_sql_string_for_sync` excludes ephemeral tables defined in `SYNC_SKIP_TABLES` (such as `proxy_request_logs` and `stream_check_logs`) while `import_sql_string_for_sync` preserves local tables listed in `SYNC_PRESERVE_TABLES` [src-tauri/src/database/backup.rs:86-105]().

Title: "Database Import Security and Execution Flow"
```mermaid
sequenceDiagram
    participant UI as Backup Manager (Frontend)
    participant Cmd as import_sql_string_inner_with_hook (Rust)
    participant DB as Database::import_sql_string
    participant Auth as import_authorizer
    participant Temp as NamedTempFile
    
    UI->>Cmd: invoke("import_config_from_file", {filePath})
    Cmd->>DB: import_sql_string(sql_content)
    DB->>Temp: NamedTempFile::new()
    DB->>Auth: Register import_authorizer (Deny Attach/Vtable/Disallowed Pragmas)
    DB->>Temp: Execute SQL Batch under authorizer control
    DB->>DB: Backup::new(temp_conn, main_conn)
    DB->>DB: backup.step(-1) (Atomic Replace)
    DB-->>UI: Return Success Payload
```

Sources: [src-tauri/src/database/backup.rs:26-163](), [src-tauri/src/database/backup.rs:118-157]()

## Data Migration System

### Schema Migrations & Pre-Migration Safety
When the application opens a database with an older schema version, `apply_schema_migrations` executes incremental changes [src-tauri/src/database/mod.rs:143](). Before applying migrations, `Database::init()` creates a safety backup copy of the database file on disk if `version > 0 && version < SCHEMA_VERSION` [src-tauri/src/database/mod.rs:128-141]().

### Version Exceedance Checks
If a stored database version exceeds the binary's supported schema version, `stored_user_version_exceeds_supported` prevents destructive downgrade errors by returning `Some(version)` [src-tauri/src/database/mod.rs:164-173]().

Sources: [src-tauri/src/database/mod.rs:128-173]()

---

# Page: Multi-Application Model

# Multi-Application Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/claude_desktop_config.rs](src-tauri/src/claude_desktop_config.rs)
- [src-tauri/src/database/dao/providers_seed.rs](src-tauri/src/database/dao/providers_seed.rs)
- [src-tauri/src/live/floor.rs](src-tauri/src/live/floor.rs)
- [src-tauri/src/live/project/claude.rs](src-tauri/src/live/project/claude.rs)
- [src-tauri/src/mode/contract.rs](src-tauri/src/mode/contract.rs)
- [src-tauri/src/mode/controller.rs](src-tauri/src/mode/controller.rs)
- [src-tauri/src/mode/stack.rs](src-tauri/src/mode/stack.rs)
- [src-tauri/src/services/provider/claude_editor.rs](src-tauri/src/services/provider/claude_editor.rs)
- [src-tauri/src/services/provider/mod.rs](src-tauri/src/services/provider/mod.rs)
- [tests/hooks/useAddProviderMutation.test.tsx](tests/hooks/useAddProviderMutation.test.tsx)

</details>



## Overview and Scope
CC Switch acts as a unified manager for multiple AI CLI tools simultaneously through a multi-application architecture. This page details how the system represents different AI tools using the `AppType` domain model, differentiates between **exclusive** (switch-based) and **additive** (coexist-based) configuration modes, and orchestrates cross-application synchronization for shared resources like MCP servers and agent skills.

Sources: `[src-tauri/src/app_config.rs:1-60]()`

---

## `AppType` Enumeration and Code Mapping

The backend and frontend define supported CLI applications through the `AppType` domain model and corresponding TypeScript application identifiers.

```mermaid
classDiagram
    title "AppType Enumeration to Code Entity Mapping"
    class "AppType" {
        <<Rust Enum>>
        +Claude
        +ClaudeDesktop
        +Codex
        +Gemini
        +GrokBuild
        +Pi
        +OpenCode
        +OpenClaw
        +Hermes
        +Mcode
        +as_str() &str
        +is_additive_mode() bool
    }

    class "AppConfig" {
        <<TypeScript Interface>>
        +string label
        +ReactNode icon
        +string activeClass
        +string badgeClass
    }

    class "APP_IDS" {
        <<Constant Array>>
        +AppId[] claude, codex, gemini, opencode, openclaw, hermes, pi, mcode
    }

    "AppType" --> "APP_IDS" : "Mapped via as_str()"
    "AppType" --> "AppConfig" : "Visual styling and branding"
```
Sources: `[src-tauri/src/app_config.rs:1-60]()`, `[src/config/appConfig.tsx:12-43]()`

### Application Categories and Operational Modes

Managed applications are partitioned into distinct operational behaviors:

| AppType / AppId | Mode | Config Files Managed | Code Reference |
| :--- | :--- | :--- | :--- |
| `Claude` | Exclusive | `settings.json` | `[src-tauri/src/app_config.rs:30-40]()` |
| `Codex` | Exclusive | `auth.json`, `config.toml` | `[src-tauri/src/codex_config.rs:4-7]()` |
| `Gemini` | Exclusive | `.env` | `[src-tauri/src/services/provider/mod.rs:14-16]()` |
| `GrokBuild` | Exclusive | `grok.json` | `[src-tauri/src/services/provider/mod.rs:17-18]()` |
| `Pi` | Exclusive | `pi.json` | `[src-tauri/src/services/provider/mod.rs:22-22]()` |
| `ClaudeDesktop` | Exclusive | Profile-specific config | `[src-tauri/src/services/provider/mod.rs:145-155]()` |
| `OpenCode` | Additive | `opencode.json` | `[src-tauri/src/services/provider/mod.rs:26-28]()` |
| `OpenClaw` | Additive | `openclaw.json` | `[src-tauri/src/services/provider/mod.rs:28-30]()` |
| `Hermes` | Additive | `config.yaml` | `[src-tauri/src/services/provider/mod.rs:30-32]()` |
| `Mcode` | Additive | MiniMax Code configs | `[src-tauri/src/app_config.rs:33-35]()` |

Sources: `[src-tauri/src/app_config.rs:30-60]()`, `[src/config/appConfig.tsx:57-98]()`

---

## Exclusive vs. Additive Configuration Modes

CC Switch supports two primary management paradigms for target application configuration files:

```mermaid
graph TB
    title "Exclusive vs Additive Data Flow Architecture"
    subgraph "Database SSOT"
        DB["Database (Database)"]
    end

    subgraph "Exclusive Mode (Claude/Codex/Gemini)"
        DB -->|"ProviderService::switch()"| ExLive["Live Config File (Single Active Provider)"]
        ExLive -.->|"Backfill / Import"| DB
    end

    subgraph "Additive Mode (OpenCode/OpenClaw/Hermes)"
        DB -->|"sync_additive_app_to_live()"| AddLive["Live Config File (Multi-Provider Dictionary)"]
        AddLive -.->|"import_*_providers_from_live()"| DB
    end
```
Sources: `[src-tauri/src/services/provider/mod.rs:38-54]()`, `[src-tauri/src/services/provider/live.rs:1-17]()`

### Exclusive Mode Mechanics
In exclusive mode (managed by `ProviderService::switch()`), only one provider configuration is active within the target application's live file at any given moment.
- Switching providers requires backing up or backfilling the current state into SQLite SSOT.
- Critical fields (such as base URLs, API tokens, and model routes) are projected directly into the tool's live files.
- For Codex, atomic updates are handled via `write_codex_live_atomic`, ensuring both `auth.json` and `config.toml` update synchronously without partial writes `[tests/provider_service.rs:100-209]()`.

Sources: `[src-tauri/src/services/provider/mod.rs:74-88]()`, `[tests/provider_service.rs:100-209]()`

### Additive Mode Mechanics
In additive mode (managed via `sync_additive_app_to_live`), multiple providers coexist within a single configuration structure (e.g., `opencode.json` or `config.yaml`).
- All enabled providers marked for the application are written simultaneously into the live file's provider collection.
- Discovery functions such as `import_openclaw_providers_from_live` and `import_opencode_providers_from_live` pull external configurations back into the database SSOT `[src-tauri/src/services/provider/mod.rs:38-42]()`.

Sources: `[src-tauri/src/services/provider/mod.rs:38-42]()`, `[src-tauri/src/services/provider/live.rs:21-37]()`

---

## Cross-Application Synchronization (`McpApps` and `SkillApps`)

Shared resources like Model Context Protocol (MCP) servers and Agent Skills use explicit boolean enablement structures (`McpApps` and `SkillApps`) to control deployment across target applications.

```mermaid
classDiagram
    title "Cross-Application Resource Enablement Architecture"
    class "McpApps" {
        +bool mcode
        +bool claude
        +bool codex
        +bool gemini
        +bool grokbuild
        +bool opencode
        +bool hermes
        +bool pi
        +is_enabled_for(AppType) bool
        +set_enabled_for(AppType, bool)
        +enabled_apps() Vec~AppType~
    }

    class "SkillApps" {
        +bool mcode
        +bool claude
        +bool codex
        +bool gemini
        +bool grokbuild
        +bool opencode
        +bool hermes
        +bool pi
        +is_enabled_for(AppType) bool
        +set_enabled_for(AppType, bool)
    }

    class "McpServer" {
        +string id
        +string name
        +Value server
        +McpApps apps
    }

    class "McpService" {
        +upsert_server()
        +sync_enabled_servers()
    }

    "McpServer" --> "McpApps" : "contains"
    "McpService" --> "McpApps" : "queries enabled_apps()"
```
Sources: `[src-tauri/src/app_config.rs:8-102]()`, `[src-tauri/src/services/provider/mod.rs:33-33]()`

- **Granular Filtering**: Each `McpServer` or `InstalledSkill` entity contains an `apps` allocation map determining which CLI tools receive the configuration sync `[src-tauri/src/app_config.rs:8-26]()`, `[src-tauri/src/app_config.rs:105-123]()`.
- **UI Visibility Toggles**: Users can toggle application visibility and sidebar presentation independently from core synchronization via `AppsPage` and `VisibleApps` settings `[src/components/apps/AppsPage.tsx:129-155]()`.

Sources: `[src-tauri/src/app_config.rs:8-123]()`, `[src/components/apps/AppsPage.tsx:129-155]()`

---

## Configuration Directory Overrides

Path resolution supports custom directory overrides for individual applications to accommodate non-standard installation layouts, WSL environments, and sandboxed setups.

- The system queries helper functions such as `get_claude_config_dir()` or settings overrides before falling back to default user-home locations (`~/.claude`, `~/.codex`, etc.).
- Lexical path normalization (`normalize_path_lexically`) and validation (`path_is_within`) protect against traversal attacks when resolving configuration files and catalogs `[src-tauri/src/config.rs:91-165]()`.

Sources: `[src-tauri/src/config.rs:91-165]()`

---

# Page: Provider Management

# Provider Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/live/project/claude.rs](src-tauri/src/live/project/claude.rs)
- [src-tauri/src/mode/contract.rs](src-tauri/src/mode/contract.rs)
- [src-tauri/src/mode/controller.rs](src-tauri/src/mode/controller.rs)
- [src-tauri/src/services/provider/claude_editor.rs](src-tauri/src/services/provider/claude_editor.rs)
- [src-tauri/src/services/provider/mod.rs](src-tauri/src/services/provider/mod.rs)
- [src/config/claudeDesktopProviderPresets.ts](src/config/claudeDesktopProviderPresets.ts)
- [src/config/claudeProviderPresets.ts](src/config/claudeProviderPresets.ts)
- [src/config/codexProviderPresets.ts](src/config/codexProviderPresets.ts)
- [src/config/grokBuildProviderPresets.ts](src/config/grokBuildProviderPresets.ts)
- [src/config/hermesProviderPresets.ts](src/config/hermesProviderPresets.ts)
- [src/config/openclawProviderPresets.ts](src/config/openclawProviderPresets.ts)
- [src/config/opencodeProviderPresets.ts](src/config/opencodeProviderPresets.ts)
- [src/config/piProviderPresets.ts](src/config/piProviderPresets.ts)

</details>



This page provides an architectural overview of CC Switch's provider system. A **provider** is a configuration profile representing an AI service endpoint—including API credentials, base URLs, model catalogs, and specialized capability mappings—that can be activated across supported AI CLI tools [src-tauri/src/provider.rs:10-44](). The provider system serves as the central bridge between user-managed configurations and the native configuration schemas of tools such as Claude Code, Claude Desktop, Codex, Gemini CLI, Grok Build, OpenCode, OpenClaw, Hermes, Pi, and others.

As a parent page, this document outlines the high-level architecture, core data models, and component lifecycles. For comprehensive implementation details, refer to the dedicated child pages below:
- [Provider Presets and Categories](#3.1) — Preset system configurations, categories (`official`, `aggregator`, `third_party`, `cloud`, `cn_official`), search aliases, and icon mapping.
- [Provider UI Components](#3.2) — React components including `ProviderList`, `ProviderCard`, `ProviderActions`, and the Universal Provider Panel.
- [Provider Forms and Dialogs](#3.3) — Application-specific forms and native config editors for adding/editing providers.
- [Provider Backend Services](#3.4) — Rust `ProviderService` handling CRUD, switching logic, live synchronization, and stack/OMO variants [src-tauri/src/services/provider/mod.rs:1-48]().
- [Provider Configuration Formats](#3.5) — JSON, TOML, and YAML format handling, conversion utilities, and app-specific config structures.
- [Provider Metadata and Advanced Settings](#3.6) — Advanced options including test configs, proxy settings, pricing models, custom endpoints, and usage scripts.
- [Auth Center and Managed Accounts](#3.7) — OAuth flows (Claude, ChatGPT/Codex, GitHub Copilot, xAI, Kimi, AGY, DeepSeek), credential storage, token refresh, and quota tracking.

---

## Core Architecture and Data Structures

The provider system manages state across both the SQLite database (Single Source of Truth) and application-specific live configuration files. The backend orchestrates these mutations using a dual-mode strategy depending on whether an application operates in **exclusive mode** (one active provider at a time) or **additive mode** (multiple coexisting providers) [src-tauri/src/mode/controller.rs:48-56]().

```mermaid
classDiagram
    class Provider {
        +String id
        +String name
        +Value settings_config
        +Option~String~ website_url
        +Option~String~ category
        +Option~ProviderMeta~ meta
        +Option~String~ icon
        +Option~String~ icon_color
    }
    
    class ProviderMeta {
        +Option~String~ provider_type
        +Option~UsageScript~ usage_script
        +Option~bool~ common_config_enabled
    }
    
    Provider --> ProviderMeta
```
*Figure 1: Core Rust `Provider` entity structure.*

Sources: [src-tauri/src/provider.rs:10-44](), [src-tauri/src/services/provider/mod.rs:1-48]()

---

## 3.1. Provider Presets and Categories

CC Switch bundles extensive preset collections for each managed application (e.g., Claude, Codex, Pi, OpenClaw, Hermes, Grok Build) [src/config/claudeProviderPresets.ts:77-100](), [src/config/piProviderPresets.ts:102-110](), [src/config/openclawProviderPresets.ts:104-110](), [src/config/hermesProviderPresets.ts:144-150](), [src/config/grokBuildProviderPresets.ts:52-61](). Presets provide pre-configured base URLs, default model selections, and recommended thinking profiles. 

They are categorized into logical groupings (`official`, `cn_official`, `aggregator`, `third_party`, `cloud`) to streamline discovery, and incorporate search aliases and theme attributes for consistent UI presentation.

For details, see [Provider Presets and Categories](#3.1).

Sources: [src/config/claudeProviderPresets.ts:77-100](), [src/config/piProviderPresets.ts:102-110](), [src/config/openclawProviderPresets.ts:104-110](), [src/config/hermesProviderPresets.ts:144-150](), [src/config/grokBuildProviderPresets.ts:52-61]()

---

## 3.2. Provider UI Components

The frontend provider interface is constructed using modular React components. The `ProviderList` manages collection filtering, search, and sorting, while individual entries are rendered via `ProviderCard`. Action handlers (`ProviderActions`) execute operations such as enabling, editing, testing, or removing providers.

For details, see [Provider UI Components](#3.2).

Sources: [src-tauri/src/services/provider/mod.rs:1-48]()

---

## 3.3. Provider Forms and Dialogs

Adding or modifying custom endpoints requires app-specific input validation and schema structuring. The UI provides specialized forms and native configuration editors tailored to the target tool's requirements—such as custom model routing for Codex, TOML syntax for Grok Build, or environment variable injections for Claude Code.

For details, see [Provider Forms and Dialogs](#3.3).

Sources: [src-tauri/src/services/provider/mod.rs:1-48]()

---

## 3.4. Provider Backend Services

The Rust backend coordinates provider persistence and live state synchronization through `ProviderService` [src-tauri/src/services/provider/mod.rs:151-152](). It manages CRUD transactions in SQLite, computes differential patches when switching active providers, handles local proxy takeover routing, and processes stack or OMO (Oh My Pi) variant structures.

```mermaid
graph TB
    subgraph "Backend Service Layer"
        UI_Cmd["Tauri Commands"] --> PS["ProviderService"]
        PS --> DB[("SQLite SSOT")]
        PS --> LiveSync["Live Config Engine"]
        LiveSync --> TargetFiles["App Config Files"]
    end
```
*Figure 2: Backend ProviderService integration pipeline.*

For details, see [Provider Backend Services](#3.4).

Sources: [src-tauri/src/services/provider/mod.rs:1-152]()

---

## 3.5. Provider Configuration Formats

Managed applications consume configurations across varied serialization formats including JSON (`settings.json`), TOML (`config.toml`), and YAML (`config.yaml`). The backend includes parsing, validation, and format conversion utilities to translate between database representations and target file requirements (e.g., `codex_config`, `grok_config`, `dsh_config`, and `claude_desktop_config`) [src-tauri/src/mode/controller.rs:24-40]().

For details, see [Provider Configuration Formats](#3.5).

Sources: [src-tauri/src/mode/controller.rs:24-40]()

---

## 3.6. Provider Metadata and Advanced Settings

Beyond basic API credentials, providers support advanced configurations stored in `ProviderMeta` [src-tauri/src/provider.rs:32-44](). These include endpoint speed-test candidate URLs, global outbound proxy settings, custom pricing configurations, usage tracking scripts, thinking effort profiles, and dynamic remote model fetching capabilities.

For details, see [Provider Metadata and Advanced Settings](#3.6).

Sources: [src-tauri/src/provider.rs:32-44]()

---

## 3.7. Auth Center and Managed Accounts

The Auth Center unifies authentication for OAuth-backed services—including Claude, ChatGPT/Codex, GitHub Copilot, xAI, Kimi, Antigravity (AGY), and DeepSeek. It manages secure credential storage, automated token refresh cycles, quota footers, and managed account layouts.

For details, see [Auth Center and Managed Accounts](#3.7).

Sources: [src-tauri/src/services/provider/mod.rs:1-48]()

---

# Page: Provider Presets and Categories

# Provider Presets and Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_DE.md](README_DE.md)
- [README_JA.md](README_JA.md)
- [README_ZH.md](README_ZH.md)
- [src/config/claudeDesktopProviderPresets.ts](src/config/claudeDesktopProviderPresets.ts)
- [src/config/claudeProviderPresets.ts](src/config/claudeProviderPresets.ts)
- [src/config/codexProviderPresets.ts](src/config/codexProviderPresets.ts)
- [src/config/geminiProviderPresets.ts](src/config/geminiProviderPresets.ts)
- [src/config/grokBuildProviderPresets.ts](src/config/grokBuildProviderPresets.ts)
- [src/config/hermesProviderPresets.ts](src/config/hermesProviderPresets.ts)
- [src/config/mcodeProviderPresets.test.ts](src/config/mcodeProviderPresets.test.ts)
- [src/config/mcodeProviderPresets.ts](src/config/mcodeProviderPresets.ts)
- [src/config/openclawProviderPresets.ts](src/config/openclawProviderPresets.ts)
- [src/config/opencodeProviderPresets.ts](src/config/opencodeProviderPresets.ts)
- [src/config/piProviderPresets.ts](src/config/piProviderPresets.ts)
- [src/config/presetSearchAliases.ts](src/config/presetSearchAliases.ts)
- [tests/config/teamorouterClaudePresets.test.ts](tests/config/teamorouterClaudePresets.test.ts)

</details>



## Purpose and Scope
This document details CC Switch's provider preset system and category classification model. Provider presets supply pre-configured templates across supported AI CLI tools (Claude Code, Claude Desktop, Codex, Gemini, OpenCode, OpenClaw, Hermes, Pi, MiniMax Code, Kimi Code, and Grok Build), automating endpoint URLs, API formats, authentication schemas, and model catalogues.

Sources: `[src/config/claudeProviderPresets.ts:1-77]()`, `[src/config/codexProviderPresets.ts:1-52]()`, `[src/config/piProviderPresets.ts:1-49]()`

---

## Category System

### ProviderCategory Type Definition
The `ProviderCategory` type classifies providers to dictate conditional UI behavior, badge rendering, and form validation flows [src/config/claudeProviderPresets.ts:4-11]():

```typescript
export type ProviderCategory =
  | "official"        // First-party (Anthropic, OpenAI, Google, xAI)
  | "cn_official"     // Chinese official (DeepSeek, Kimi, etc.)
  | "aggregator"      // Multi-provider gateways (SiliconFlow, OpenRouter, Shengsuanyun)
  | "third_party"     // API resellers and proxies (PackyCode, ZetaAPI)
  | "cloud_provider"  // Infrastructure providers (AWS Bedrock, Azure)
  | "custom"          // User-defined templates
  | "omo"             // Oh My OpenCode standard
  | "omo-slim";       // Oh My OpenCode simplified
```

Sources: `[src/config/claudeProviderPresets.ts:4-11]()`

---

## Preset Structure Hierarchy

Preset definitions compose shared configuration structures (such as visual themes and template variable maps) into application-specific preset interfaces.

Title: "Preset Entity Composition"
```mermaid
graph TB
    subgraph "src/config/claudeProviderPresets.ts"
        TVC["TemplateValueConfig"]
        PT["PresetTheme"]
        CP["ProviderPreset"]
    end

    subgraph "Application Preset Entities"
        CDP["ClaudeDesktopProviderPreset [src/config/claudeDesktopProviderPresets.ts:43-67]"]
        CX["CodexProviderPreset [src/config/codexProviderPresets.ts:19-52]"]
        GP["GeminiProviderPreset [src/config/geminiProviderPresets.ts:16-34]"]
        OC["OpenCodeProviderPreset [src/config/opencodeProviderPresets.ts:5-21]"]
        OW["OpenClawProviderPreset [src/config/openclawProviderPresets.ts:23-47]"]
        HP["HermesProviderPreset [src/config/hermesProviderPresets.ts:100-118]"]
        GBP["GrokBuildProviderPreset [src/config/grokBuildProviderPresets.ts:29-44]"]
        PP["PiProviderPreset [src/config/piProviderPresets.ts:27-49]"]
    end

    CP --> TVC
    CP --> PT
    CDP --> PT
    CX --> PT
    GP --> PT
    OC --> TVC
    OC --> PT
    OW --> TVC
    OW --> PT
    HP --> TVC
    HP --> PT
    GBP --> PT
    PP --> PT
```
Sources: `[src/config/claudeProviderPresets.ts:6-48]`, `[src/config/claudeDesktopProviderPresets.ts:43-67]`, `[src/config/codexProviderPresets.ts:19-52]`, `[src/config/geminiProviderPresets.ts:16-34]`, `[src/config/opencodeProviderPresets.ts:5-21]`, `[src/config/openclawProviderPresets.ts:23-47]`, `[src/config/hermesProviderPresets.ts:100-118]`, `[src/config/grokBuildProviderPresets.ts:29-44]`, `[src/config/piProviderPresets.ts:27-49]`

---

## Application-Specific Implementations and Preset Factories

### Claude Code and Desktop
* **Claude Code**: Utilizes `apiFormat` (`anthropic`, `openai_chat`, `openai_responses`, `gemini_native`) and `endpointCandidates` for connection failover and performance testing [src/config/claudeProviderPresets.ts:41-59]().
* **Claude Desktop**: Defines `CLAUDE_DESKTOP_ROLE_ROUTE_IDS` (`sonnet`, `opus`, `fable`, `haiku`) to satisfy downstream role requirements, using `brandedRoutes` to map role IDs to upstream model identifiers [src/config/claudeDesktopProviderPresets.ts:35-139]().

Sources: `[src/config/claudeProviderPresets.ts:41-59]()`, `[src/config/claudeDesktopProviderPresets.ts:35-139]()`

### Codex and Grok Build
* **Codex**: Serializes credentials into `auth` (`~/.codex/auth.json`) and configuration into `config` (`~/.codex/config.toml`), supporting advanced parameters like `codexChatReasoning` and `promptCacheRouting` [src/config/codexProviderPresets.ts:24-51]().
* **Grok Build**: Maintains separate configurations in `grokBuildProviderPresets.ts`, parsing `base_url`, `model`, and `wire_api` from TOML payloads to construct Grok CLI target states [src/config/grokBuildProviderPresets.ts:4-44]().

Sources: `[src/config/codexProviderPresets.ts:24-51]`, `[src/config/grokBuildProviderPresets.ts:4-44]`

### OpenCode, OpenClaw, Hermes, and Pi
* **OpenCode**: Exposes `OPENCODE_PRESET_MODEL_VARIANTS` containing per-model capabilities, context windows, and thinking configurations [src/config/opencodeProviderPresets.ts:41-156]().
* **OpenClaw**: Utilizes `rebaseOpenClawSuggestedDefaults` to rewrite model references in the format `<provider-key>/<model-id>` upon user customization [src/config/openclawProviderPresets.ts:61-87]().
* **Hermes**: Applies `isHermesReadOnlyProvider` to detect read-only entries sourced from the v12+ `providers` dictionary via `HERMES_PROVIDER_SOURCE_FIELD` [src/config/hermesProviderPresets.ts:22-30]().
* **Pi**: Houses standalone provider presets in `piProviderPresets.ts` containing model catalogs with thinking profiles and protocol-specific compatibility flags [src/config/piProviderPresets.ts:27-101]().

Sources: `[src/config/opencodeProviderPresets.ts:41-156]`, `[src/config/openclawProviderPresets.ts:61-87]`, `[src/config/hermesProviderPresets.ts:22-30]`, `[src/config/piProviderPresets.ts:27-101]`

---

## Natural Language Space to Code Entity Mapping

To bridge conceptual user requirements with internal implementation, the system maps high-level provider categories and preset definitions directly to specific TypeScript modules, preset factories, and normalization functions.

Title: "Natural Language to Code Mapping: Preset Processing"
```mermaid
graph TD
    NL1["User Selects Third-Party Codex Preset"] -->|Mapped To| CE1["generateThirdPartyConfig() src/config/codexProviderPresets.ts:68"]
    NL2["Claude Desktop Role Validation"] -->|Mapped To| CE2["CLAUDE_DESKTOP_ROLE_ROUTE_IDS src/config/claudeDesktopProviderPresets.ts:35"]
    NL3["OpenClaw Model Namespace Rebase"] -->|Mapped To| CE3["rebaseOpenClawSuggestedDefaults() src/config/openclawProviderPresets.ts:61"]
    NL4["Hermes Provider Readonly Check"] -->|Mapped To| CE4["isHermesReadOnlyProvider() src/config/hermesProviderPresets.ts:22"]
    
    CE1 --> Out1["Outputs TOML string with model_provider = custom"]
    CE2 --> Out2["Maps sonnet, opus, fable, haiku route IDs"]
    CE3 --> Out3["Rewrites provider-key/model-id references"]
    CE4 --> Out4["Inspects _cc_source marker field"]
```
Sources: `[src/config/codexProviderPresets.ts:68-92]`, `[src/config/claudeDesktopProviderPresets.ts:35-40]`, `[src/config/openclawProviderPresets.ts:61-87]`, `[src/config/hermesProviderPresets.ts:14-30]`

Title: "Natural Language to Code Mapping: Template and Variant Management"
```mermaid
graph TD
    NL5["Dynamic Variable Replacement"] -->|Managed By| CE5["TemplateValueConfig src/config/claudeProviderPresets.ts:7"]
    NL6["OpenCode Model Variant Configuration"] -->|Managed By| CE6["OPENCODE_PRESET_MODEL_VARIANTS src/config/opencodeProviderPresets.ts:52"]
    NL7["Pi Thinking Profile Integration"] -->|Managed By| CE7["piProviderPresets src/config/piProviderPresets.ts:27"]
    
    CE5 --> Out5["Stores label, placeholder, and editorValue"]
    CE6 --> Out6["Injects reasoning effort and thinking config per model"]
    CE7 --> Out7["Binds PiCatalogModel with compat records"]
```
Sources: `[src/config/claudeProviderPresets.ts:7-12]`, `[src/config/opencodeProviderPresets.ts:52-64]`, `[src/config/piProviderPresets.ts:22-49]`

---

## Template Value System

Dynamic variables are managed via `templateValues`, enabling user inputs to replace placeholders inside raw configurations [src/config/claudeProviderPresets.ts:40-41]():

```typescript
export interface TemplateValueConfig {
  label: string;
  placeholder: string;
  defaultValue?: string;
  editorValue: string;
}
```

Sources: `[src/config/claudeProviderPresets.ts:7-12]`, `[src/config/claudeProviderPresets.ts:40-41]`

---

## Icon and Theme Management

Presets declare a `theme` property for visual consistency alongside individual `icon` string identifiers [src/config/claudeProviderPresets.ts:17-23](). The system resolves icons and metadata through `src/icons/extracted/index.ts` and `src/icons/extracted/metadata.ts`.

Title: "Icon Resolution Pipeline"
```mermaid
graph LR
    subgraph "src/icons/extracted/index.ts"
        SVGs["icons: Record<string, string>"]
    end
    
    subgraph "src/icons/extracted/metadata.ts"
        Meta["iconMetadata: Record<string, IconMetadata>"]
    end
    
    subgraph "src/components/ProviderIcon.tsx"
        Component["ProviderIcon"]
        GetIcon["getIcon"]
        GetMeta["getIconMetadata"]
    end
    
    Component --> GetIcon
    GetIcon -->|"lookup key"| SVGs
    Component --> GetMeta
    GetMeta -->|"lookup metadata"| Meta
```
Sources: `[src/icons/extracted/index.ts:47-48]`, `[src/icons/extracted/metadata.ts:4-10]`, `[src/components/ProviderIcon.tsx:20-133]`

---

# Page: Provider UI Components

# Provider UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/services/agy_account/quota.rs](src-tauri/src/services/agy_account/quota.rs)
- [src-tauri/src/services/subscription.rs](src-tauri/src/services/subscription.rs)
- [src/components/providers/ProviderCard.tsx](src/components/providers/ProviderCard.tsx)
- [src/lib/query/accountPlans.ts](src/lib/query/accountPlans.ts)
- [tests/components/ProviderCard.codexAccount.test.tsx](tests/components/ProviderCard.codexAccount.test.tsx)
- [tests/components/ProviderPresetSelector.test.tsx](tests/components/ProviderPresetSelector.test.tsx)

</details>



## Purpose and Scope

This page documents the React components responsible for displaying and interacting with AI providers in the CC Switch frontend. These components handle the presentation of provider metadata, status monitoring, reordering via drag-and-drop (`@dnd-kit`), and various action workflows such as switching, testing, and terminal integration.

The core UI hierarchy consists of:
- `ProviderList`: The container component managing collections, sorting, and mode-specific sections [src/components/providers/ProviderList.tsx:88-108]().
- `ProviderCard`: The individual display unit for a provider driven by presentation models [src/components/providers/ProviderCard.tsx:161-176]().
- `ProviderCardActions`: The interaction hub for provider-specific commands [src/components/providers/ProviderCard.tsx:36]().
- `UniversalProviderPanel`: The cross-application universal provider management interface.
- `UsageScriptModal`: The interface for configuring custom usage query logic [src/components/UsageScriptModal.tsx:47-53]().

Sources: [src/components/providers/ProviderList.tsx:88-108](), [src/components/providers/ProviderCard.tsx:36](), [src/components/providers/ProviderCard.tsx:161-176](), [src/components/UsageScriptModal.tsx:47-53]()

---

## Component Architecture

The provider display system is organized into a parent-child hierarchy that bridges high-level application state with individual provider entities and presentation calculation engines.

Title: "UI Component to Code Entity Mapping"
```mermaid
graph TB
    subgraph "Container Layer"
        PL["ProviderList (ProviderList.tsx)"]
    end

    subgraph "Presentation & Logic Layer"
        PS["presentation.ts (buildSwitchSections)"]
        PC["ProviderCard (ProviderCard.tsx)"]
    end

    subgraph "Interaction & Detail Layer"
        PCA["ProviderCardActions (ProviderCardActions.tsx)"]
        HC["HealthChip (ProviderCard.tsx)"]
        USM["UsageScriptModal (UsageScriptModal.tsx)"]
    end

    subgraph "Data & Hooks"
        UDS["useDragSort (useDragSort.ts)"]
        UPH["useProviderHealth (failover.ts)"]
        UUQ["useUsageQuery (queries.ts)"]
        USC["useStreamCheck (useStreamCheck.ts)"]
    end

    PL -->|"computes sections"| PS
    PL -->|"maps providers"| PC
    PL -->|"sort logic"| UDS
    PL -->|"batch test"| USC
    PC -->|"contains"| PCA
    PC -->|"monitors health"| UPH
    PC -->|"tracks usage"| UUQ
    PC -->|"renders badge"| HC
    PCA -->|"opens modal"| USM
```
Sources: [src/components/providers/ProviderList.tsx:111-185](), [src/components/providers/ProviderCard.tsx:161-197](), [src/components/providers/presentation.ts:128-148]()

---

## ProviderList Component

`ProviderList` acts as the orchestrator for displaying providers within a specific `AppId` context (Claude, Codex, Gemini, OpenCode, OpenClaw, Hermes, Grok Build, or Pi) [src/components/providers/ProviderList.tsx:62-86]().

### Sorting and Reordering
The component utilizes the `useDragSort` hook to manage provider ordering via `@dnd-kit` [src/components/providers/ProviderList.tsx:111-114]().
- **Sorting Strategy**: Providers are rendered as a sortable list using `SortableContext` with a `verticalListSortingStrategy` [src/components/providers/ProviderList.tsx:4-7]().
- **Persistence**: Reordering is synchronized to the backend via `providersApi.updateSortOrder` [src/lib/api/providers.ts:178-183]().

Sources: [src/components/providers/ProviderList.tsx:62-114](), [src/lib/api/providers.ts:178-183]()

### Application Mode Handling
`ProviderList` adapts its logic based on the application's configuration mode using presentation calculators [src/components/providers/presentation.ts:128-150]():
- **Exclusive Mode (Claude/Codex/Gemini/Grok Build)**: Managed via `buildSwitchSections` where providers are categorized into direct, route, or queue sections based on active app states [src/components/providers/presentation.ts:128-148]().
- **Additive Mode (OpenCode/OpenClaw/Hermes/Pi)**: Multiple providers can be active simultaneously. The component uses live membership hooks like `useOpenClawLiveProviderIds` and `useHermesLiveProviderIds` to determine if a provider is currently in config [src/components/providers/ProviderList.tsx:116-165]().

Sources: [src/components/providers/ProviderList.tsx:116-185](), [src/components/providers/presentation.ts:128-170]()

---

## ProviderCard Component

`ProviderCard` is the primary visual representation of a provider. It receives a `CardPresentation` object calculated by the parent list, eliminating internal mode checks inside the card [src/components/providers/ProviderCard.tsx:45-62](), [src/components/providers/presentation.ts:12-15]().

### Data Flow and URL Extraction
The card extracts display information dynamically from the provider's configuration and metadata:

Title: "Provider Data Extraction Flow"
```mermaid
graph LR
    P["Provider (provider.rs)"] --> SC["settings_config"]
    SC -->|"Claude Env"| ANTH["env.ANTHROPIC_BASE_URL"]
    SC -->|"Gemini Env"| GINI["env.GOOGLE_GEMINI_BASE_URL"]
    SC -->|"Codex Config"| TOML["config (TOML string)"]
    
    ANTH -->|"extractApiUrl"| DU["Display URL"]
    GINI -->|"extractApiUrl"| DU
    TOML -->|"extractCodexBaseUrl"| DU
```
Sources: [src/components/providers/ProviderCard.tsx:115-159](), [src-tauri/src/provider.rs:10-44]()

### Status and Indicators
- **Tone Classes**: Cards support tones like `direct`, `route`, `stack`, and `neutral` which map to specific border and soft-background tokens (`TONE_CLASS`) [src/components/providers/ProviderCard.tsx:65-70]().
- **Health Badge**: Real-time operational, degraded, or circuit-open status via `HealthChip` [src/components/providers/ProviderCard.tsx:97-112]().
- **Usage Footers**: Dynamically renders `UsageFooter`, `SubscriptionQuotaFooter`, or OAuth-specific quotas [src/components/providers/ProviderCard.tsx:20-24]().

Sources: [src/components/providers/ProviderCard.tsx:20-112](), [src/components/providers/ProviderCard.tsx:159-200]()

---

## ProviderActions and Card Actions

Provider action handling is split between card-level presentation buttons (`CardButton`) and secondary menus managed by `ProviderCardActions` [src/components/providers/ProviderCard.tsx:36](), [src/components/providers/presentation.ts:50-58]().

### Contextual Actions Logic
The presentation builders (`buildSwitchSections`, etc.) define actions according to the provider state:
- **Switch/Enable**: Triggers activation for exclusive apps or adds providers to config in additive apps [src/components/providers/presentation.ts:114-125]().
- **Failover Management**: Allows inserting or removing providers from the proxy failover queue [src/components/providers/presentation.ts:119-122]().
- **Terminal Integration**: Invokes `providersApi.openTerminal` to spin up a pre-configured terminal session for any provider [src/lib/api/providers.ts:199-210]().

Sources: [src/components/providers/presentation.ts:50-125](), [src/lib/api/providers.ts:199-210]()

---

## Universal Provider Panel

The `UniversalProviderPanel` manages cross-application universal provider configurations that can be synchronized across Claude, Codex, and Gemini.

- **Storage**: Maintained via unified Rust backend database tables and exposed through IPC commands.
- **Synchronization**: Supports mapping universal schema fields into application-specific JSON or TOML live formats.

Sources: [src/lib/api/providers.ts:1-20]()

---

## Usage Script Modal

The `UsageScriptModal` allows users to define custom JavaScript snippets for querying provider balances or quotas [src/components/UsageScriptModal.tsx:47-53]().

### Template System
The modal provides several predefined templates for common services:
- **General**: Generic Bearer token balance check [src/components/UsageScriptModal.tsx:73-89]().
- **New API**: Support for New-API style quota management [src/components/UsageScriptModal.tsx:91-117]().
- **Native Templates**: Built-in support for GitHub Copilot, DeepSeek, and Official Subscriptions that do not require custom scripts [src/components/UsageScriptModal.tsx:119-130]().

Sources: [src/components/UsageScriptModal.tsx:47-130]()

### Backend Execution via QuickJS
Custom scripts are resolved using provider credentials [src-tauri/src/provider.rs:150-184]() and executed securely in the Rust backend using `rquickjs`:
1. **Variable Substitution**: Frontend and backend prepare variables like `{{apiKey}}` and `{{baseUrl}}` [src-tauri/src/usage_script.rs:23-24]().
2. **Sandbox Restrictions**: `execute_usage_script` enforces strict memory limits (16 MiB), stack bounds (256 KiB), and a 5-second timeout via interrupt handlers [src-tauri/src/usage_script.rs:35-66]().

Sources: [src-tauri/src/provider.rs:150-184](), [src-tauri/src/usage_script.rs:8-66]()

---

## Key Utility Functions

- **`isOfficialProvider`**: Checks if a provider uses official API keys/URLs for Claude, Codex, or Gemini without custom overrides [src/components/providers/ProviderCard.tsx:115-147]().
- **`extractApiUrl`**: Heuristic for finding the primary endpoint URL within notes, website URLs, or environment settings [src/components/providers/ProviderCard.tsx:149-159]().
- **`resolve_usage_credentials`**: Backend helper extracting app-specific credentials for balance and usage scripts [src-tauri/src/provider.rs:150-184]().

Sources: [src/components/providers/ProviderCard.tsx:115-159](), [src-tauri/src/provider.rs:150-184]()

---

# Page: Provider Forms and Dialogs

# Provider Forms and Dialogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src-tauri/src/codex_config.rs](src-tauri/src/codex_config.rs)
- [src-tauri/src/services/model_pricing.rs](src-tauri/src/services/model_pricing.rs)
- [src/components/providers/forms/CodexFormFields.tsx](src/components/providers/forms/CodexFormFields.tsx)
- [src/components/providers/forms/KimiProviderForm.tsx](src/components/providers/forms/KimiProviderForm.tsx)
- [src/components/providers/forms/McodeProviderForm.tsx](src/components/providers/forms/McodeProviderForm.tsx)
- [src/components/providers/forms/PiProviderForm.tsx](src/components/providers/forms/PiProviderForm.tsx)
- [src/components/providers/forms/ProviderForm.tsx](src/components/providers/forms/ProviderForm.tsx)
- [src/components/providers/forms/helpers/kimiToml.ts](src/components/providers/forms/helpers/kimiToml.ts)
- [src/components/providers/forms/helpers/yamlNode.ts](src/components/providers/forms/helpers/yamlNode.ts)
- [src/components/providers/forms/hooks/useCodexConfigState.ts](src/components/providers/forms/hooks/useCodexConfigState.ts)
- [src/components/providers/forms/presetGroups.ts](src/components/providers/forms/presetGroups.ts)
- [src/components/providers/forms/shared/NativeConfigEditor.tsx](src/components/providers/forms/shared/NativeConfigEditor.tsx)
- [src/components/providers/forms/shared/index.ts](src/components/providers/forms/shared/index.ts)
- [src/hooks/useNativeConfigPath.ts](src/hooks/useNativeConfigPath.ts)
- [src/lib/modelsDev.ts](src/lib/modelsDev.ts)
- [src/utils/providerConfigUtils.ts](src/utils/providerConfigUtils.ts)
- [tests/components/CodexFormFields.subagent.test.tsx](tests/components/CodexFormFields.subagent.test.tsx)
- [tests/components/HermesFormFields.test.tsx](tests/components/HermesFormFields.test.tsx)
- [tests/components/KimiProviderForm.test.tsx](tests/components/KimiProviderForm.test.tsx)
- [tests/components/ModelsDevAutoSyncPanel.test.tsx](tests/components/ModelsDevAutoSyncPanel.test.tsx)
- [tests/components/OpenCodeFormFields.test.tsx](tests/components/OpenCodeFormFields.test.tsx)
- [tests/components/PiProviderForm.test.tsx](tests/components/PiProviderForm.test.tsx)
- [tests/hooks/useModelMetadataFill.test.tsx](tests/hooks/useModelMetadataFill.test.tsx)
- [tests/lib/modelsDevAutoSync.test.ts](tests/lib/modelsDevAutoSync.test.ts)
- [tests/utils/providerConfigUtils.codex.test.ts](tests/utils/providerConfigUtils.codex.test.ts)

</details>



The provider form and dialog system enables users to create and edit provider configurations for Claude, Codex, Gemini, OpenCode, OpenClaw, Hermes, Grok Build, Pi, Kimi Code, and MiniMax Code (`mcode`). The architecture consists of modal dialog wrappers (`AddProviderDialog`, `EditProviderDialog`), a central orchestration component (`ProviderForm`), and specialized app-specific form field modules that adapt to the target application type (`AppId`).

---

## Dialog Structure and Lifecycle

Provider forms are presented through full-screen modal wrappers managed by `FullScreenPanel` [src/components/common/FullScreenPanel.tsx:66-205]().

### Add and Edit Dialogs
- **AddProviderDialog**: Handles creation of new providers [src/components/providers/AddProviderDialog.tsx:58-64](). Provides a tabbed interface for "App-Specific" providers and "Universal" providers (which sync across Claude, Codex, and Gemini).
- **EditProviderDialog**: Manages modifications to existing providers [src/components/providers/EditProviderDialog.tsx:67-76](). It loads live configurations from disk via `providersApi.getEditorView` to ensure edits target the active state rather than stale database records [src/components/providers/EditProviderDialog.tsx:154-166]().
- **Live Sync & Conflict Resolution**: Handles draft configuration projection and live conflict mitigation [src/components/providers/EditProviderDialog.tsx:121-122]().

Title: "Dialog to Form Entity Mapping"
```mermaid
graph TB
    UserAction["User Action: Add/Edit Provider"]
    
    subgraph "Dialog Entity Space"
        AddDialog["AddProviderDialog.tsx"]
        EditDialog["EditProviderDialog.tsx"]
    end

    subgraph "Form Entity Space"
        ProviderForm["ProviderForm.tsx"]
        ClaudeDesktopForm["ClaudeDesktopProviderForm.tsx"]
        GrokBuildForm["GrokBuildProviderForm.tsx"]
        PiProviderForm["PiProviderForm.tsx"]
    end
    
    UserAction --> AddDialog
    UserAction --> EditDialog
    
    AddDialog --> ProviderForm
    EditDialog --> ProviderForm
    
    ProviderForm -- "if appId == 'claude-desktop'" --> ClaudeDesktopForm
    ProviderForm -- "if appId == 'grokbuild'" --> GrokBuildForm
    ProviderForm -- "if appId == 'pi'" --> PiProviderForm
```

Sources: [src/components/providers/AddProviderDialog.tsx:41-56](), [src/components/providers/EditProviderDialog.tsx:31-46]()

---

## ProviderForm Component and Zod Validation

The `ProviderForm` component coordinates state management, validation, and rendering [src/components/providers/forms/ProviderForm.tsx:1-191](). It uses `react-hook-form` bound with a Zod resolver (`providerSchema`) [src/components/providers/forms/ProviderForm.tsx:10]() to validate inputs before submission.

### Component Architecture

Title: "ProviderForm Component Hierarchy"
```mermaid
graph TB
    subgraph "React Entity Space"
        PF["ProviderForm.tsx"]
        CDPF["ClaudeDesktopProviderForm.tsx"]
        GBPF["GrokBuildProviderForm.tsx"]
    end
    
    subgraph "State Management Entity Space"
        RHF["useForm (react-hook-form)"]
        Zod["providerSchema (provider.ts)"]
    end
    
    subgraph "Field Component Entity Space"
        PPS["ProviderPresetSelector.tsx"]
        BFF["BasicFormFields.tsx"]
        CFF["ClaudeFormFields.tsx"]
        XFF["CodexFormFields.tsx"]
        GFF["GeminiFormFields.tsx"]
        OCFF["OpenCodeFormFields.tsx"]
        CLFF["OpenClawFormFields.tsx"]
        HFF["HermesFormFields.tsx"]
    end
    
    PF --> RHF
    RHF --> Zod
    
    PF --> PPS
    PF --> BFF
    PF -- "appId == 'claude'" --> CFF
    PF -- "appId == 'codex'" --> XFF
    PF -- "appId == 'gemini'" --> GFF
    PF -- "appId == 'opencode'" --> OCFF
    PF -- "appId == 'openclaw'" --> CLFF
    PF -- "appId == 'hermes'" --> HFF
    PF -- "appId == 'grokbuild'" --> GBPF
```

Sources: [src/components/providers/forms/ProviderForm.tsx:1-191](), [src/components/providers/AddProviderDialog.tsx:1-100]()

---

## App-Specific Form Fields

### CodexFormFields & Codex State Management
`CodexFormFields` manages Codex configurations, mapping inputs to `auth.json` (JSON) and `config.toml` (TOML) [src/components/providers/forms/CodexFormFields.tsx:1-125]().
- **Catalog Management**: `useCodexConfigState` and `mapCodexCatalogModelForForm` handle model metadata mapping, context windows, parallel tool calls, base instructions, and reasoning levels [src/components/providers/forms/hooks/useCodexConfigState.ts:41-100]().
- **TOML Parsing & Validation**: Extraction helpers update top-level configuration values such as `base_url`, `model`, and agent thread limits safely without disrupting other sections [tests/utils/providerConfigUtils.codex.test.ts:18-31]().

Sources: [src/components/providers/forms/CodexFormFields.tsx:1-125](), [src/components/providers/forms/hooks/useCodexConfigState.ts:41-165]()

### ClaudeFormFields
Renders Claude-specific configuration including API keys, OAuth bindings (GitHub Copilot, Codex OAuth, xAI OAuth), and dynamic model fetching via `fetchModelsForConfig` [src/components/providers/forms/ClaudeFormFields.tsx:35-53]().

Sources: [src/components/providers/forms/ClaudeFormFields.tsx:1-182]()

### Pi, Kimi, Mcode, Hermes, and Grok Build Forms
- **PiProviderForm**: Implements identifier duplication checks against live app providers and multi-step custom hierarchy controls [tests/components/PiProviderForm.test.tsx:81-120]().
- **KimiProviderForm**: Manages native capability toggles (`thinking`, `tool_use`, `image_in`), capabilities filtering, and Toml roundtrip conversion [tests/components/KimiProviderForm.test.tsx:87-154]().
- **McodeProviderForm & GrokBuildProviderForm**: Specialized UI wrappers providing tailor-made fields for MiniMax Code and Grok Build environments.

Sources: [tests/components/PiProviderForm.test.tsx:81-120](), [tests/components/KimiProviderForm.test.tsx:87-154]()

---

## Native Config Editors and Validation Utilities

Configuration validation and multi-format text rendering are handled via specialized editor integrations.

- **JSON & TOML Validation**: `validateJsonConfig` checks raw JSON configuration blocks [src/utils/providerConfigUtils.ts:13-29](). TOML validation rules verify block headers and field assignments.
- **Key Extraction & Template Replacement**: `getApiKeyFromConfig` and `hasApiKeyField` extract credentials across app boundaries [src/utils/providerConfigUtils.ts:32-168](), while `applyTemplateValues` injects template parameters into raw strings and nested structures [src/utils/providerConfigUtils.ts:90-132]().

Sources: [src/utils/providerConfigUtils.ts:13-168]()

---

# Page: Provider Backend Services

# Provider Backend Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/database/dao/failover.rs](src-tauri/src/database/dao/failover.rs)
- [src-tauri/src/database/dao/providers.rs](src-tauri/src/database/dao/providers.rs)
- [src-tauri/src/database/dao/providers_tests.rs](src-tauri/src/database/dao/providers_tests.rs)
- [src-tauri/src/database/dao/proxy.rs](src-tauri/src/database/dao/proxy.rs)
- [src-tauri/src/database/dao/settings.rs](src-tauri/src/database/dao/settings.rs)
- [src-tauri/src/live/project/claude.rs](src-tauri/src/live/project/claude.rs)
- [src-tauri/src/mode/contract.rs](src-tauri/src/mode/contract.rs)
- [src-tauri/src/mode/controller.rs](src-tauri/src/mode/controller.rs)
- [src-tauri/src/proxy/body_filter.rs](src-tauri/src/proxy/body_filter.rs)
- [src-tauri/src/proxy/handler_context.rs](src-tauri/src/proxy/handler_context.rs)
- [src-tauri/src/proxy/json_canonical.rs](src-tauri/src/proxy/json_canonical.rs)
- [src-tauri/src/proxy/provider_router.rs](src-tauri/src/proxy/provider_router.rs)
- [src-tauri/src/services/provider/claude_editor.rs](src-tauri/src/services/provider/claude_editor.rs)
- [src-tauri/src/services/provider/mod.rs](src-tauri/src/services/provider/mod.rs)
- [src/components/providers/mode/StackSubagentFields.tsx](src/components/providers/mode/StackSubagentFields.tsx)

</details>



This page documents the Rust backend services responsible for provider management in CC Switch. The `ProviderService` handles provider CRUD operations, switching logic, live configuration synchronization, state management, and stack/OMO variant handling.

For provider data structures and metadata fields, see [4.6 Provider Metadata and Advanced Settings](). For configuration file formats, see [4.5 Provider Configuration Formats](). For UI components, see [4.2 Provider UI Components]().

## ProviderService Structure

The `ProviderService` is implemented as a stateless struct with static methods operating on `AppState` (`src-tauri/src/services/provider/mod.rs`) [src-tauri/src/services/provider/mod.rs:132-152](). It mediates between Tauri IPC command handlers and the SQLite database DAO layer (`src-tauri/src/database/dao/providers.rs`) as well as active filesystem live configurations.

### System Interaction Diagram
Title: Provider Service Architecture and Data Flow
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserCommands["User Action<br/>(Switch/Save Provider)"]
        StateSync["Live State Synchronization"]
    end

    subgraph "Code Entity Space"
        Commands["Tauri Commands<br/>commands/provider.rs"]
        Service["ProviderService<br/>services/provider/mod.rs"]
        DB["Database DAO<br/>database/dao/providers.rs"]
        Controller["Mode Controller<br/>mode/controller.rs"]
        LiveProj["Live Projection<br/>live/project/claude.rs"]
    end
    
    UserCommands -->|invoke| Commands
    Commands -->|call| Service
    Service -->|read/write| DB
    Service -->|manage mode| Controller
    Controller -->|project settings| LiveProj
    StateSync -->|sync_current_to_live| Service
```

**Sources:** [src-tauri/src/services/provider/mod.rs:132-152](), [src-tauri/src/database/dao/providers.rs:110-116](), [src-tauri/src/mode/controller.rs:1-20]()

## Core CRUD Operations

Provider persistence is backed by the SQLite `providers` table and loaded into `IndexMap` structures to maintain stable sorting and ordering.

| Operation | Function/Method | Description | Database / Source Effect |
|-----------|---------|-------------|-----------------|
| List | `get_all_providers` | Returns all providers for an app | Read `providers` table [src-tauri/src/database/dao/providers.rs:110-116]() |
| Save | `save_provider` | Creates or updates provider row | Insert/Update row with json serialization |
| Normalize | `keep_common_config_for_old_versions` | Preserves legacy shared settings | Modifies `Provider` metadata [src-tauri/src/services/provider/mod.rs:112-117]() |

### Provider Persistence & Normalization Flow
Title: Provider Persistence and Normalization Flow
```mermaid
flowchart TD
    Start["ProviderAction"] --> ServiceMod["ProviderService::save_provider()"]
    ServiceMod --> Normalize["keep_common_config_for_old_versions()"]
    Normalize --> Validate["validate_usage_script()"]
    Validate --> SaveDB["Database::save_provider()"]
    SaveDB --> CheckMode{"AppType::has_route_mode()"}
    CheckMode -->|Yes| ModeSync["mode::controller::sync()"]
    CheckMode -->|No| AdditiveSync["live::sync_additive_app_to_live()"]
    ModeSync --> End["Done"]
    AdditiveSync --> End
```

- **Additive Mode Apps** (OpenCode, OpenClaw, Hermes, Pi): These applications support multiple simultaneous providers in their live configuration files. `ProviderService` validates and updates live entries using `provider_exists_in_live_config` [src-tauri/src/services/provider/live.rs:61-64]().
- **Exclusive Mode Apps** (Claude, Codex, Gemini): Enforce single-active provider semantics under direct mode, updating live configuration files only when designated as current.

**Sources:** [src-tauri/src/services/provider/mod.rs:112-117](), [src-tauri/src/database/dao/providers.rs:110-116](), [src-tauri/src/services/provider/live.rs:61-64]()

## Provider Switching Logic and Dual-Mode Controller

The dual-mode controller (`src-tauri/src/mode/controller.rs`) manages the transition between direct connection (`Direct`) and proxy routing (`Proxy`) modes for supported applications (`PROXY_APPS`) [src-tauri/src/mode/controller.rs:50-56]().

### Switching Architecture and Contract Generation
Title: Dual-Mode Switching and Contract Projection
```mermaid
graph TB
    subgraph "Natural Language Space"
        SwitchAction["User Initiates Provider Switch"]
        ProxyCheck["Proxy Takeover Evaluation"]
    end

    subgraph "Code Entity Space"
        Controller["mode::controller.rs<br/>PROXY_APPS"]
        ContractGen["mode::contract.rs<br/>claude() / gemini() / grok()"]
        ClaudeProj["live::project::claude.rs<br/>direct_patch() / project_onto()"]
        LiveNow["mode::controller::LiveNow"]
    end

    SwitchAction --> Controller
    Controller --> ProxyCheck
    ProxyCheck --> LiveNow
    LiveNow -->|compute diff| ClaudeProj
    ClaudeProj -->|generate contract| ContractGen
```

**Key Mechanisms:**
- **Contract Hashing**: `contract::key_of` computes a SHA-256 digest of normalized configuration parts (`src-tauri/src/mode/contract.rs`) [src-tauri/src/mode/contract.rs:18-20](). If a provider switch results in an identical client contract key, the backend bypasses file disk I/O and merely updates the local proxy upstream routing target.
- **Takeover Auth Policy**: `official_provider_supports_proxy_takeover` determines if official app tokens (such as Codex OAuth credentials) can bypass proxy security barriers [src-tauri/src/services/provider/mod.rs:85-88]().

**Sources:** [src-tauri/src/mode/controller.rs:50-56](), [src-tauri/src/mode/contract.rs:18-20](), [src-tauri/src/services/provider/mod.rs:85-88]()

## Live Configuration Synchronization & Projections

The live configuration engine (`src-tauri/src/live/project/claude.rs`) projects provider database rows into app-specific native configuration formats (e.g., `settings.json`) [src-tauri/src/live/project/claude.rs:1-5]().

- **Claude Projections**: `ClaudeProjection::of` extracts top-level critical keys and `env` parameters, handling legacy Bedrock API key structures (`AWS_BEARER_TOKEN_BEDROCK`) [src-tauri/src/live/project/claude.rs:34-66]().
- **Delta Patching**: `direct_patch` compares previous and target projections to clear obsolete fields and safely apply updates without destroying unrelated user configurations or extension hooks [src-tauri/src/live/project/claude.rs:89-114]().

**Sources:** [src-tauri/src/live/project/claude.rs:1-114]()

## Stack and OMO Variant Handling

CC Switch supports advanced routing variants, including Codex stack models and OMO (Oh My OpenAgent / Oh My OpenCode) plugins.

- **Stack Subagents**: `StackSubagentFields` manages subagent model selection, reasoning effort levels, and tool configurations for aggregated Codex targets (`src/components/providers/mode/StackSubagentFields.tsx`) [src-tauri/src/mode/controller.rs:28-31]().
- **Codex Official Models & Catalog**: `codex_client_catalog` and `codex_official_models` manage model resolution and fallback behaviors for official Codex endpoints.

**Sources:** [src-tauri/src/mode/controller.rs:28-31](), [src/components/providers/mode/StackSubagentFields.tsx:29-46]()

---

# Page: Provider Configuration Formats

# Provider Configuration Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/claude_desktop_config.rs](src-tauri/src/claude_desktop_config.rs)
- [src-tauri/src/codex_config.rs](src-tauri/src/codex_config.rs)
- [src-tauri/src/database/dao/providers_seed.rs](src-tauri/src/database/dao/providers_seed.rs)
- [src-tauri/src/grok_config.rs](src-tauri/src/grok_config.rs)
- [src-tauri/src/live/floor.rs](src-tauri/src/live/floor.rs)
- [src-tauri/src/mode/stack.rs](src-tauri/src/mode/stack.rs)
- [src/components/providers/forms/CodexFormFields.tsx](src/components/providers/forms/CodexFormFields.tsx)
- [src/components/providers/forms/ProviderForm.tsx](src/components/providers/forms/ProviderForm.tsx)
- [src/components/providers/forms/hooks/useCodexConfigState.ts](src/components/providers/forms/hooks/useCodexConfigState.ts)
- [src/utils/grokBuildConfig.ts](src/utils/grokBuildConfig.ts)
- [src/utils/providerConfigUtils.ts](src/utils/providerConfigUtils.ts)
- [tests/components/CodexFormFields.subagent.test.tsx](tests/components/CodexFormFields.subagent.test.tsx)
- [tests/hooks/useAddProviderMutation.test.tsx](tests/hooks/useAddProviderMutation.test.tsx)
- [tests/utils/providerConfigUtils.codex.test.ts](tests/utils/providerConfigUtils.codex.test.ts)

</details>



## Purpose and Scope

This document explains the configuration file formats used by CC Switch to manage AI CLI tools and the utilities for parsing, validating, and manipulating these formats. CC Switch supports multiple configuration paradigms: **JSON** (Claude, Claude Desktop, OpenCode, OpenClaw, Hermes, Pi), **TOML** (Codex, MCP, Grok Build), **YAML** (Hermes), and **Environment Variables/.env** (Gemini). The system provides robust utilities for structural manipulation, atomic writes, and format-specific operations for app-specific config modules (`codex_config`, `grok_config`, `dsh_config`, `claude_desktop_config`) to ensure compatibility with various AI agents and CLI runtimes.

---

## Configuration Format Overview

CC Switch manages distinct configuration formats based on the target AI CLI tool. Each tool enforces specific requirements regarding storage paths and syntax rules.

| Format | Applications | Primary Files | Key Features |
|--------|-------------|---------------|--------------|
| JSON | Claude, Claude Desktop, OpenCode, OpenClaw, Pi | `settings.json`, `claude_desktop_config.json`, `opencode.json`, `openclaw.json` | Deep merge, template substitution, atomic writes, route prefixing |
| TOML | Codex, MCP Servers, Grok Build | `config.toml`, `auth.json` | Syntax-preserving edits via `toml_edit`, section-based updates |
| YAML | Hermes | `config.yaml` | Hierarchical block updates, top-level key deduplication |
| .env | Gemini | `.env` | Key-value pairs, Unix permission hardening (`0700` / `0600`) |

### Configuration Parsing & Format Routing

```mermaid
graph TB
    subgraph "Code Entity Space"
        A["ProviderService"] --> B["crate::config::atomic_write"]
        A --> C["crate::claude_desktop_config::run"]
        A --> D["crate::codex_config"]
        A --> E["crate::grok_config::validate_config_toml"]
        A --> F["crate::hermes_config::read_hermes_config"]
        C --> G["claude_desktop_config.json"]
        D --> H["config.toml & auth.json"]
        E --> I["~/.grok/config.toml"]
        F --> J["config.yaml"]
    end
    subgraph "Natural Language Space"
        NL1["Claude Desktop Configs"]
        NL2["Codex TOML & Auth"]
        NL3["Grok Build Profiles"]
        NL4["Hermes YAML Multi-Provider"]
    end
    NL1 -.-> C
    NL2 -.-> D
    NL3 -.-> E
    NL4 -.-> F
```

Sources: [src-tauri/src/claude_desktop_config.rs:184-200](), [src-tauri/src/codex_config.rs:1-18](), [src-tauri/src/grok_config.rs:97-173](), [src-tauri/src/hermes_config.rs:147-164]()

---

## App-Specific Configuration Structures

### Claude Desktop (`claude_desktop_config.rs`)
Claude Desktop configurations are managed via `src-tauri/src/claude_desktop_config.rs` [src-tauri/src/claude_desktop_config.rs:1-200](). The subsystem controls `claude_desktop_config.json` inside the user profile directory and coordinates fallback states between official 1P mode and third-party gateway profiles (`DesktopTarget::Official`, `DesktopTarget::Profile`) [src-tauri/src/claude_desktop_config.rs:150-180]().
- **Default Proxy Routes**: The backend defines standard route mappings for Sonnet, Opus, Haiku, and Fable models with 1M context token support flags (`DEFAULT_PROXY_ROUTES`) [src-tauri/src/claude_desktop_config.rs:60-86]().
- **Direct Gateways**: Handles direct gateway credentials (`DirectGatewayCredentials`) containing base URLs and API keys for direct injection when routing proxies are bypassed [src-tauri/src/claude_desktop_config.rs:100-104]().

### Codex (`codex_config.rs` & `CodexFormFields.tsx`)
Codex uses a split configuration model: `auth.json` (JSON) for credentials and `config.toml` (TOML) for engine parameters [src-tauri/src/codex_config.rs:1-18](), managed through `src/components/providers/forms/CodexFormFields.tsx` [src/components/providers/forms/CodexFormFields.tsx:1-219]().
- **Syntax-Preserving TOML Updates**: The backend utilizes `toml_edit::DocumentMut` to perform edits without stripping user comments or changing unrelated blocks [src-tauri/src/codex_config.rs:15-18]().
- **Web Search Safeguards**: Implements a blacklist (`CODEX_WEB_SEARCH_REJECT_HOSTS` and `CODEX_WEB_SEARCH_REJECT_MODEL_PREFIXES`) to automatically disable the built-in `web_search` hosted tool for upstream gateways (such as MiMo, LongCat, MiniMax, StepFun, and Zhipu GLM) that reject non-standard tool enums [src-tauri/src/codex_config.rs:58-91]().

### Grok Build (`grok_config.rs` & `grokBuildConfig.ts`)
Grok Build configurations reside in `~/.grok/config.toml` [src-tauri/src/grok_config.rs:25-32](). 
- **Validation**: `validate_config_toml` ensures the document contains valid `[models]` and `[model.<name>]` tables with correct `base_url`, `model`, `api_backend`, and positive integer `context_window` constraints [src-tauri/src/grok_config.rs:98-173]().
- **Official Live Detection**: `is_official_live_config` checks whether a live TOML file corresponds to the official xAI OAuth login state by verifying the absence of custom model tables [src-tauri/src/grok_config.rs:88-95]().

### DeepSeek Harness (`dsh_config`) & Other App Configs
Specialized harnesses (such as DeepSeek Harness, MiniMax Code, Kimi Code) implement custom profile wrappers that adapt standard OpenAI-compatible or Anthropic payloads into tool-specific directory structures and environment variables.

### TOML & JSON Write Pipeline

```mermaid
graph LR
    subgraph "Code Entity Space"
        UI["ProviderForm"] --> State["useCodexConfigState"]
        State --> Utils["providerConfigUtils"]
        Utils --> TomlEdit["toml_edit::DocumentMut"]
        Utils --> SerdeJson["serde_json::Value"]
        TomlEdit --> Atomic["crate::config::atomic_write"]
        SerdeJson --> Atomic
    end
    subgraph "Natural Language Space"
        N1["User Provider Form Input"]
        N2["Live config.toml & auth.json Files"]
    end
    N1 -.-> UI
    Atomic -.-> N2
```

Sources: [src-tauri/src/codex_config.rs:15-18](), [src/components/providers/forms/hooks/useCodexConfigState.ts:106-165](), [src/utils/providerConfigUtils.ts:171-240]()

---

## Format Conversion and Utility Functions

CC Switch provides extensive utility functions in `src/utils/providerConfigUtils.ts` and companion modules to handle parsing, validation, and template substitution [src/utils/providerConfigUtils.ts:1-132]().

- **JSON Validation**: `validateJsonConfig` checks that input strings resolve to valid JSON objects rather than primitive types or arrays [src/utils/providerConfigUtils.ts:13-29]().
- **API Key Extraction**: `getApiKeyFromConfig` inspects nested structures across Claude, Codex, Gemini, and Kimi configs to extract active authentication tokens (`ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_API_KEY`, `CODEX_API_KEY`, `GEMINI_API_KEY`, `AWS_BEARER_TOKEN_BEDROCK`) [src/utils/providerConfigUtils.ts:31-87]().
- **Template Substitution**: `applyTemplateValues` performs recursive string interpolation across configuration objects using `${key}` placeholder syntax defined in preset configurations [src/utils/providerConfigUtils.ts:90-132]().

Sources: [src/utils/providerConfigUtils.ts:13-132]()

---

## Atomic Write Strategy and File Security

To prevent corruption from partial writes or crashes, CC Switch implements an atomic write strategy across all backend modules [src-tauri/src/config.rs:32-34]().

1. **Staging**: Serialized configuration data is written to a temporary sibling file in the target directory.
2. **Atomic Swap**: The filesystem rename operation replaces the target configuration file instantaneously.
3. **Permission Hardening**: On Unix platforms, sensitive `.env` or credential files are explicitly assigned `0600` permissions, and parent directories are restricted to `0700` [src-tauri/src/gemini_config.rs:200-222]().

Sources: [src-tauri/src/config.rs:32-34](), [src-tauri/src/gemini_config.rs:200-222]()

---

# Page: Provider Metadata and Advanced Settings

# Provider Metadata and Advanced Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/UsageScriptModal.tsx](src/components/UsageScriptModal.tsx)
- [src/config/piThinkingProfiles.ts](src/config/piThinkingProfiles.ts)
- [tests/components/UsageScriptModal.test.tsx](tests/components/UsageScriptModal.test.tsx)
- [tests/config/codexReasoningLevelPresets.test.ts](tests/config/codexReasoningLevelPresets.test.ts)

</details>



This document details the technical implementation of advanced provider metadata and specialized configuration options in CC Switch. These settings provide fine-grained control over model routing, environment variables, API key states, custom headers/bodies, User-Agent overrides, automated model discovery, usage extraction scripts, thinking profiles, reasoning levels, and connectivity verification.

---

## Overview

Advanced provider settings extend basic API credentials with operational parameters that dictate how CLI tools communicate with upstream endpoints through CC Switch's local proxy layer or direct integrations. 

Key advanced subsystems include:
- **Model Mapping & State Management**: Customization of Anthropic model slots (`ANTHROPIC_MODEL`, `ANTHROPIC_DEFAULT_HAIKU_MODEL`, etc.) and `[1M]` context marker handling [src/components/providers/forms/hooks/useModelState.ts:8-36]().
- **Endpoint and Base URL Management**: Configuration and parsing of endpoints across Claude (JSON), Codex (TOML), and Gemini formats [src/components/providers/forms/hooks/useBaseUrlState.ts:22-34]().
- **Proxy Request Overrides**: Injecting custom header and body JSON into proxied requests [src/components/providers/forms/LocalProxyRequestOverridesField.tsx:10-17]().
- **Custom User-Agent**: Injecting custom User-Agent strings with built-in presets [src/components/providers/forms/CustomUserAgentField.tsx:32-37]().
- **Usage Scripts**: Custom JavaScript execution templates (`TEMPLATE_TYPES`) for fetching account balances and quota metrics from third-party APIs [src/components/UsageScriptModal.tsx:31-168]().
- **Thinking Profiles & Reasoning Levels**: Configuration matrices for advanced reasoning effort (`piThinkingProfiles`, `piThinkingBindings`) and Codex canonical efforts [src/config/piThinkingProfiles.ts:4-184]().
- **Automated Model Fetching**: Querying upstream `GET /v1/models` endpoints with intelligent candidate resolution and compatibility fallback paths [src-tauri/src/services/model_fetch.rs:80-91]().

Sources: [src/components/providers/forms/hooks/useModelState.ts:8-36](), [src/components/providers/forms/hooks/useBaseUrlState.ts:22-34](), [src/components/UsageScriptModal.tsx:31-168](), [src/config/piThinkingProfiles.ts:4-184](), [src-tauri/src/services/model_fetch.rs:80-91]()

---

## 1. Model State and Mapping Architecture

The `useModelState` hook and backend `ModelMapping` struct manage how model names are configured in the user interface and dynamically transformed during proxy request forwarding.

### Model State Hook (`useModelState`)
The hook parses configuration JSON to extract specialized environment variables governing Claude model routing, including Haiku, Sonnet, Opus, Fable, and subagent slots [src/components/providers/forms/hooks/useModelState.ts:41-89](). It preserves the `[1M]` context marker used by Claude Code to indicate 100k/1M context capability [src/components/providers/forms/hooks/useModelState.ts:20-36]().

```mermaid
graph TD
    subgraph "Frontend Space"
    A["settingsConfig (JSON)"] --> B["parseModelsFromConfig()"]
    B --> C["useModelState() Hook"]
    C --> D["handleModelChange()"]
    D --> E["onConfigChange()"]
    end
    subgraph "Backend Proxy Space"
    F["ModelMapping::from_provider()"] --> G["apply_model_mapping()"]
    G --> H["ModelMapper::map_model()"]
    end
    C -.->|"JSON Sync"| F
```
*Figure 3.6.1: Model State Synchronization and Mapping Architecture*

Sources: [src/components/providers/forms/hooks/useModelState.ts:41-116](), [src-tauri/src/proxy/model_mapper.rs:21-56]()

### Upstream Model Mapping (`ModelMapper`)
When a request passes through the local proxy, `apply_model_mapping` inspects the request body and maps model names according to the provider's environment variables [src-tauri/src/proxy/model_mapper.rs:119-145](). Fallback chains are strictly enforced (e.g., `fable` falls back to `opus` if unconfigured) [src-tauri/src/proxy/model_mapper.rs:73-82](). Additionally, local `[1M]` markers are stripped before forwarding requests to upstream providers that do not recognize the custom suffix [src-tauri/src/proxy/model_mapper.rs:147-172]().

Sources: [src-tauri/src/proxy/model_mapper.rs:21-114](), [src-tauri/src/proxy/model_mapper.rs:147-172]()

---

## 2. API Key and Base URL Management Hooks

Managing credentials and endpoint URLs requires decoupling UI input state from underlying configuration schemas (JSON for Claude/Gemini, TOML for Codex).

### API Key State (`useApiKeyState`)
The `useApiKeyState` hook synchronizes the API key input state with the provider's configuration JSON [src/components/providers/forms/hooks/useApiKeyState.ts:22-35](). It handles automatic field creation based on provider categories (`official` vs `third_party` vs `cloud_provider`) [src/components/providers/forms/hooks/useApiKeyState.ts:63-71](), ensuring official providers do not expose editable key inputs [src/components/providers/forms/shared/ApiKeySection.tsx:49-54]().

Sources: [src/components/providers/forms/hooks/useApiKeyState.ts:22-105](), [src/components/providers/forms/shared/ApiKeySection.tsx:24-93]()

### Base URL State (`useBaseUrlState`)
The `useBaseUrlState` hook normalizes endpoint configuration across different application targets (`claude`, `claude-desktop`, `codex`, `gemini`) [src/components/providers/forms/hooks/useBaseUrlState.ts:22-34](). It synchronizes updates to `ANTHROPIC_BASE_URL` (Claude), TOML configuration structures (Codex), or `GOOGLE_GEMINI_BASE_URL` (Gemini) [src/components/providers/forms/hooks/useBaseUrlState.ts:87-171]().

Sources: [src/components/providers/forms/hooks/useBaseUrlState.ts:22-172]()

---

## 3. Proxy Request Overrides and Custom User-Agent

Advanced providers can inject custom headers, request bodies, or User-Agent strings to satisfy strict upstream API gateway requirements.

### Request Overrides Component
The `LocalProxyRequestOverridesField` component provides dual JSON textareas for configuring header and body overrides [src/components/providers/forms/LocalProxyRequestOverridesField.tsx:19-38](). Real-time validation is performed using `parseHeaderOverrideJson` and `parseBodyOverrideJson` [src/components/providers/forms/LocalProxyRequestOverridesField.tsx:30-31]().

```mermaid
sequenceDiagram
    participant User as User / UI
    participant Field as LocalProxyRequestOverridesField
    participant Parser as parseHeaderOverrideJson()
    participant State as Form State
    User->>Field: Type JSON Header Overrides
    Field->>Parser: Validate syntax & structure
    alt Invalid JSON
        Parser-->>Field: Return error string
        Field-->>User: Display validation error message
    else Valid JSON
        Parser-->>Field: Return parsed HeaderMap
        Field->>State: Propagate updated config
    end
```
*Figure 3.6.2: Request Override Validation Pipeline*

Sources: [src/components/providers/forms/LocalProxyRequestOverridesField.tsx:10-89](), [src/lib/api/model-fetch.ts:22-30]()

### Custom User-Agent
The `CustomUserAgentField` component lets users supply custom User-Agent strings [src/components/providers/forms/CustomUserAgentField.tsx:32-37](). It includes a dropdown menu seeded with `USER_AGENT_PRESETS` and validates input against control characters using `isValidUserAgentHeader` [src/components/providers/forms/CustomUserAgentField.tsx:13-14]().

Sources: [src/components/providers/forms/CustomUserAgentField.tsx:16-95]()

---

## 4. Usage Scripts and Balance Extraction Engine

The `UsageScriptModal` component allows configuring custom JavaScript extraction snippets and built-in templates (`TEMPLATE_TYPES`) for querying third-party provider usage metrics and balance states [src/components/UsageScriptModal.tsx:31-168]().

### Template Types and Execution
`UsageScriptModal` provides specialized templates such as `CUSTOM`, `GENERAL`, `NEW_API`, `SUB2API`, `GITHUB_COPILOT`, `TOKEN_PLAN`, `BALANCE`, and `OFFICIAL_SUBSCRIPTION` [src/components/UsageScriptModal.tsx:60-168](). Each template defines an evaluation structure containing an HTTP request blueprint and an `extractor` JavaScript function to normalize raw JSON payloads into unified `UsageData` structures.

Sources: [src/components/UsageScriptModal.tsx:1-168](), [tests/components/UsageScriptModal.test.tsx:75-117]()

---

## 5. Thinking Profiles and Reasoning Level Configurations

Advanced model parameters control internal reasoning and token generation depth through model-specific thinking bindings.

### Pi Thinking Profiles (`piThinkingProfiles`)
The `piThinkingProfiles` module configures reasoning level maps (`PI_THINKING_LEVELS` ranging from `off` to `max`) mapped to upstream vendor parameter structures [src/config/piThinkingProfiles.ts:4-184](). 
- **`piThinkingBindings`**: Associates independent model catalog entries (`PiModelCatalogKey`) with API transports (`PiApiFormat`) and specific profile configurations (`PiThinkingProfileId`) [src/config/piThinkingProfiles.ts:188-283]().
- **Model Compatibility Options**: Supports flags such as `forceAdaptiveThinking` for Anthropic and Gemini advanced reasoning models [src/config/piThinkingProfiles.ts:188-210]().

### Codex Reasoning Level Presets
Codex provider configurations use canonical effort validation (`none`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max`, `ultra`) to handle provider-specific reasoning parameter overrides on a per-model basis [tests/config/codexReasoningLevelPresets.test.ts:15-24]().

Sources: [src/config/piThinkingProfiles.ts:4-283](), [tests/config/codexReasoningLevelPresets.test.ts:1-168]()

---

## 6. Automated Model Fetching Service

CC Switch features an automated model fetching service to query upstream model catalogs (`GET /v1/models`) [src-tauri/src/services/model_fetch.rs:80-91]().

### Backend Fetch Service (`model_fetch.rs`)
The Tauri command `fetch_models` coordinates candidate URL generation, header assembly, and response parsing [src-tauri/src/services/model_fetch.rs:83-91](). 
- **Candidate Fallbacks**: If a base URL contains known compatibility subpaths (e.g., `/api/anthropic`, `/claudecode`), the service automatically generates candidate endpoints by stripping suffixes and appending `/v1/models` or `/models` [src-tauri/src/services/model_fetch.rs:68-78]() [src-tauri/src/services/model_fetch.rs:92]().
- **Response Normalization**: Handles both OpenAI-style responses (`data[].id`) and alternative catalog structures (`models[].slug`) [src-tauri/src/services/model_fetch.rs:30-56]() [src-tauri/src/services/model_fetch.rs:121-138]().

Sources: [src-tauri/src/services/model_fetch.rs:1-164](), [src/lib/api/model-fetch.ts:45-62]()

---

## 7. Endpoint Speed Testing

The `EndpointField` integrates management and speed testing triggers directly into endpoint configuration forms [src/components/providers/forms/shared/EndpointField.tsx:22-76](). Users can test multiple candidate URLs concurrently to measure round-trip latency before saving configuration changes [src/components/providers/forms/shared/EndpointField.tsx:51-60]().

Sources: [src/components/providers/forms/shared/EndpointField.tsx:8-76]()

---

## Sources

- [src/components/providers/forms/hooks/useModelState.ts]()
- [src/lib/api/model-fetch.ts]()
- [src-tauri/src/services/model_fetch.rs]()
- [src/components/providers/forms/hooks/useApiKeyState.ts]()
- [src/components/providers/forms/shared/EndpointField.tsx]()
- [src/components/providers/forms/shared/ApiKeySection.tsx]()
- [src/components/providers/forms/hooks/useBaseUrlState.ts]()
- [src/components/providers/forms/ApiKeyInput.tsx]()
- [src/components/providers/forms/LocalProxyRequestOverridesField.tsx]()
- [src/components/providers/forms/CustomUserAgentField.tsx]()
- [src-tauri/src/proxy/model_mapper.rs]()
- [src/components/UsageScriptModal.tsx]()
- [tests/components/UsageScriptModal.test.tsx]()
- [src/config/piThinkingProfiles.ts]()
- [tests/config/codexReasoningLevelPresets.test.ts]()

---

# Page: Auth Center and Managed Accounts

# Auth Center and Managed Accounts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/auth.rs](src-tauri/src/commands/auth.rs)
- [src-tauri/src/proxy/providers/codex_oauth_auth/browser.rs](src-tauri/src/proxy/providers/codex_oauth_auth/browser.rs)
- [src-tauri/src/services/claude_account/layout.rs](src-tauri/src/services/claude_account/layout.rs)
- [src-tauri/src/services/claude_account/login.rs](src-tauri/src/services/claude_account/login.rs)
- [src-tauri/src/services/claude_account/mod.rs](src-tauri/src/services/claude_account/mod.rs)
- [src/components/providers/DshAccount.tsx](src/components/providers/DshAccount.tsx)
- [src/components/providers/KimiAccountLogin.tsx](src/components/providers/KimiAccountLogin.tsx)
- [src/components/providers/forms/AgyOAuthSection.tsx](src/components/providers/forms/AgyOAuthSection.tsx)
- [src/components/providers/forms/CodexOAuthSection.tsx](src/components/providers/forms/CodexOAuthSection.tsx)
- [src/components/providers/forms/CopilotAuthSection.tsx](src/components/providers/forms/CopilotAuthSection.tsx)
- [src/components/providers/forms/XaiOAuthSection.tsx](src/components/providers/forms/XaiOAuthSection.tsx)
- [src/components/providers/forms/hooks/useKimiOAuth.ts](src/components/providers/forms/hooks/useKimiOAuth.ts)
- [src/components/providers/forms/hooks/useManagedAuth.ts](src/components/providers/forms/hooks/useManagedAuth.ts)
- [src/components/settings/AuthCenterPanel.tsx](src/components/settings/AuthCenterPanel.tsx)
- [src/components/settings/auth/ManagedAccountsGroup.tsx](src/components/settings/auth/ManagedAccountsGroup.tsx)
- [src/lib/api/auth.ts](src/lib/api/auth.ts)
- [src/lib/authLoginLink.ts](src/lib/authLoginLink.ts)

</details>



## Purpose and Scope

The Auth Center in CC Switch serves as a centralized credential and account management subsystem. It standardizes authentication, token refreshing, account scoping, and quota tracking across diverse AI CLI tools and proprietary upstream services. It manages OAuth flows, device-code handshakes, and local file-based credential stores for **Claude Official**, **ChatGPT/Codex**, **GitHub Copilot**, **xAI**, **Kimi**, **Antigravity (AGY)**, and **DeepSeek Harness (DSH)**. 

This page documents the underlying architecture, data flows, layout strategies, token refresh lifecycles, and UI components that power the Auth Center.

Sources: [`src-tauri/src/commands/auth.rs:1-56]()`, [`src/components/settings/AuthCenterPanel.tsx:1-82]()`

---

## 1. Auth Center Architecture and IPC Bridge

The Auth Center bridges frontend React components (`AuthCenterPanel`, `ManagedAccountsGroup`, and provider-specific hooks) with native Rust backend services via Tauri IPC commands. 

```mermaid
graph TD
    UI["AuthCenterPanel.tsx"] -->|invokes| IPC["auth_start_login() src-tauri/src/commands/auth.rs"]
    IPC --> Codex["CodexOAuthState src-tauri/src/proxy/providers/codex_oauth_auth"]
    IPC --> Copilot["CopilotAuthState src-tauri/src/proxy/providers/copilot_auth"]
    IPC --> Xai["XaiOAuthState src-tauri/src/proxy/providers/xai_oauth_auth"]
    IPC --> Agy["AgyAccountState src-tauri/src/commands/agy_account.rs"]
    IPC --> Claude["ClaudeAccountState src-tauri/src/commands/claude_account.rs"]
    Claude --> Layout["layout.rs src-tauri/src/services/claude_account/layout.rs"]
    Codex --> Browser["BrowserFlow src-tauri/src/proxy/providers/codex_oauth_auth/browser.rs"]
```

Sources: [`src-tauri/src/commands/auth.rs:172-186]()`, [`src/components/settings/AuthCenterPanel.tsx:75-184]()`

---

## 2. Provider OAuth and Authentication Flows

CC Switch implements specialized authentication handlers for each supported service, accommodating browser-based callbacks, device codes, and local CLI wrappers.

### 2.1 Claude Official Accounts
Claude Code multi-account support isolates each login within a distinct configuration directory managed at `<app_config_dir>/claude-accounts/<local_id>/` [src-tauri/src/services/claude_account/layout.rs:1-12](). 
- **Spawning Login**: The backend invokes `claude auth login --claudeai` inside the isolated directory [src-tauri/src/services/claude_account/login.rs:1-171]().
- **Browser Interception**: On macOS and Linux, the `BROWSER` environment variable is overridden to catch the loopback callback URL [src-tauri/src/services/claude_account/layout.rs:1-12](). On Windows, browser interaction relies on standard process spawning or manual clipboard paste fallback (`claudeAccountSubmitPaste`) [src-tauri/src/lib/api/auth.rs:148-154]().
- **Keychain Integration**: Credentials are stored in the OS keychain using a SHA-256 hash of the configuration directory path [src-tauri/src/services/claude_account/layout.rs:116-130]().

Sources: [`src-tauri/src/services/claude_account/layout.rs:1-130]()`, [`src-tauri/src/services/claude_account/login.rs:1-195]()`, [`src-tauri/src/lib/api/auth.ts:148-154]()`

### 2.2 ChatGPT / Codex OAuth
Codex supports both a browser authorization-code flow via a local loopback server (`http://localhost:1455/auth/callback`) and a device-code fallback.
- **Browser Flow**: Implemented in `BrowserFlow`, it starts a temporary Axum listener, generates a PKCE challenge (`verifier` and S256 `challenge`), and opens the authorization URL (`https://auth.openai.com/oauth/authorize`) [src-tauri/src/proxy/providers/codex_oauth_auth/browser.rs:1-76]()`.
- **Security Validation**: Callback queries are strictly checked against expected state parameters and protected headers (`CACHE_CONTROL: no-store`, `REFERRER_POLICY: no-referrer`) to prevent replay or fixation attacks [src-tauri/src/proxy/providers/codex_oauth_auth/browser.rs:77-116]()`.

Sources: [`src-tauri/src/proxy/providers/codex_oauth_auth/browser.rs:1-150]()`

### 2.3 GitHub Copilot, xAI, Kimi, Antigravity, and DeepSeek
- **GitHub Copilot**: Uses a device-code flow against GitHub OAuth endpoints, mapping identities to local managed account structs (`ManagedAuthAccount`) [src-tauri/src/commands/auth.rs:81-100]()`.
- **xAI**: Uses `xai_oauth` with background status polling [src/components/providers/forms/hooks/useManagedAuth.ts:52-60]()` to detect invalidated refresh tokens (`requires_reauth`) [src-tauri/src/commands/auth.rs:102-120]()`.
- **Kimi Code**: Orchestrated via `useKimiOAuth`, polling region-specific status endpoints (`kimiOAuthApi.poll`) with error classification and timeout logic [src/components/providers/forms/hooks/useKimiOAuth.ts:80-125]()`.
- **Antigravity (AGY)**: macOS-only workflow managing official Google-based IDE/CLI extension credentials via the system keychain [src/commands/auth.rs:122-137]()`.
- **DeepSeek Harness (DSH)**: Uses a browser login routine that writes credentials into `$DSH_HOME/.credentials.yaml`, shared concurrently between the web service and the desktop harness [src/components/providers/DshAccount.tsx:107-196]()`.

Sources: [`src-tauri/src/commands/auth.rs:81-137]()`, [`src/components/providers/forms/hooks/useManagedAuth.ts:52-60]()`, [`src/components/providers/forms/hooks/useKimiOAuth.ts:80-125]()`, [`src/components/providers/DshAccount.tsx:107-196]()`

---

## 3. Managed Account Layout and Credential Storage

The Auth Center layout organizes accounts into collapsible service cards (`ManagedAccountsGroup`) displaying avatars, login identities, plan tiers, and active user references [src/components/settings/auth/ManagedAccountsGroup.tsx:110-145]().

```mermaid
graph TD
    Store["StoreFile / claude_accounts.json src-tauri/src/services/claude_account/mod.rs"] -->|persists| AccountData["AccountData"]
    AccountData --> LocalDir["accounts_root / claude-accounts/<local_id>/"]
    LocalDir --> Conf["config/ CLAUDE_CONFIG_DIR"]
    LocalDir --> Opener[".open-url / .no-browser"]
    UI["ManagedAccountsGroup.tsx"] -->|renders rows| Row["GroupAccountRow"]
    Row --> Quota["AccountQuotaColumn / DshBalance"]
```

Sources: [`src-tauri/src/services/claude_account/mod.rs:33-64]()`, [`src-tauri/src/services/claude_account/layout.rs:1-35]()`, [`src/components/settings/auth/ManagedAccountsGroup.tsx:33-108]()`

- **Isolation**: Each managed account instance owns isolated filesystems or key paths. For Claude, `assert_config_dir` guarantees that target folders reside strictly beneath the `claude-accounts` root and never target the user's default `~/.claude` directory [src-tauri/src/services/claude_account/layout.rs:55-87]().
- **Sync Behavior**: Metadata stores (such as `claude_accounts.json`) are maintained locally with atomic write protection and thread-safe store guards (`store_file_guard`) [src-tauri/src/services/claude_account/mod.rs:139-157]()`.

Sources: [`src-tauri/src/services/claude_account/layout.rs:55-87]()`, [`src-tauri/src/services/claude_account/mod.rs:139-157]()`

---

## 4. Token Refresh and Account Quota Display

Account health, quota limits, and wallet balances are continuously evaluated and surfaced through UI cells and background hooks.

- **Quota Cells**: Components like `DshBalance` parse wallet currencies (`CNY`, `USD`), balances, and bonus grants, rendering tabular-aligned numerical elements alongside a timestamp freshness indicator (`QuotaRefreshCell`) [src/components/providers/DshAccount.tsx:57-103]().
- **Re-authentication Triggers**: When tokens expire or refresh tokens fail validation (such as in `xai_oauth` or Codex identity gaps), accounts are flagged with `requires_reauth` or `reauth_required`, shifting the UI into a degraded state requiring user re-authorization [src-tauri/src/commands/auth.rs:33-36]()`.

Sources: [`src/components/providers/DshAccount.tsx:57-103]()`, [`src-tauri/src/commands/auth.rs:33-36]()`

---

# Page: Local Proxy Service

# Local Proxy Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/measure-renderer.mjs](scripts/measure-renderer.mjs)
- [src-tauri/src/proxy/forwarder.rs](src-tauri/src/proxy/forwarder.rs)
- [src-tauri/src/proxy/handlers.rs](src-tauri/src/proxy/handlers.rs)
- [src-tauri/src/proxy/loopback_probe.rs](src-tauri/src/proxy/loopback_probe.rs)
- [src-tauri/src/proxy/mod.rs](src-tauri/src/proxy/mod.rs)
- [src-tauri/src/proxy/providers/codex_chat_history.rs](src-tauri/src/proxy/providers/codex_chat_history.rs)
- [src-tauri/src/proxy/providers/transform_codex_responses_xai_sanitize.rs](src-tauri/src/proxy/providers/transform_codex_responses_xai_sanitize.rs)
- [src-tauri/src/proxy/providers/transform_gemini.rs](src-tauri/src/proxy/providers/transform_gemini.rs)
- [src-tauri/src/proxy/usage/logger.rs](src-tauri/src/proxy/usage/logger.rs)
- [src/App.tsx](src/App.tsx)
- [tests/integration/App.test.tsx](tests/integration/App.test.tsx)

</details>



The Local Proxy Service is a high-performance HTTP proxy server written in Rust that runs on the loopback interface (`127.0.0.1`) [src-tauri/src/proxy/mod.rs:1-4](). It intercepts requests from AI CLI tools (such as Claude Code, Codex, and Gemini CLI) to enable advanced features including automatic failover, protocol format conversion, request modification, provider hot-switching, and usage telemetry logging [src-tauri/src/proxy/mod.rs:1-4](), [src-tauri/src/proxy/usage/logger.rs:75-101]().

**Related Child Pages:**
- [Proxy Architecture and Request Routing](#4.1) — Details on server initialization, loopback self-probes, browser/classifier guards, live config takeover, header casing preservation, routing logic, and cache injection.
- [Failover and Circuit Breaker](#4.2) — Documenting the failover queue system, circuit breaker pattern, provider health monitoring, error mapping, automatic switching, and the switch lock mechanism.
- [Request Processing Pipeline](#4.3) — Technical details on authentication processing, protocol format conversion (Anthropic ↔ OpenAI Chat/Responses ↔ Gemini Native), rectifiers, media sanitizing, compaction, and SSE streaming.

---

## Core Concepts and Takeover Mode

The proxy service operates in two distinct operational states to manage client traffic:

* **Normal Mode**: The local proxy server is inactive, and AI CLI tools communicate directly with their standard upstream endpoints using native configuration files [src-tauri/src/proxy/mod.rs:1-4]().
* **Takeover Mode**: The proxy rewrites live configuration files to route all tool traffic through the local proxy listener. Original configurations are backed up safely, and authentication fields are populated with a managed placeholder (`PROXY_MANAGED`) to prevent CLI tools from triggering interactive login prompts while routing credentials securely via backend store configurations [src-tauri/src/proxy/forwarder.rs:48-50]().

This architecture enables **hot-switching**: changing providers in the frontend updates the internal routing tables managed by `ProviderRouter` instantly without requiring restarts of the underlying CLI processes [src-tauri/src/proxy/mod.rs:29]().

Sources: [src-tauri/src/proxy/mod.rs:1-29](), [src-tauri/src/proxy/forwarder.rs:48-50]()

---

## Service Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserApp["AI CLI Tools"]
    end

    subgraph "CodeEntitySpace"
        Server["ProxyServer<br/>(src-tauri/src/proxy/server.rs)"]
        Handlers["handlers<br/>(src-tauri/src/proxy/handlers.rs)"]
        Forwarder["forwarder<br/>(src-tauri/src/proxy/forwarder.rs)"]
        Router["ProviderRouter<br/>(src-tauri/src/proxy/provider_router.rs)"]
        Probe["loopback_probe<br/>(src-tauri/src/proxy/loopback_probe.rs)"]
    end

    UserApp -->|"HTTP Request"| Server
    Server --> Handlers
    Handlers --> Forwarder
    Forwarder --> Router
    Probe -->|"x-cc-switch-loopback-probe"| Handlers
```

**Diagram: Local Proxy Component Bridge**

The `ProxyServer` module initializes the networking layer, while `handlers` processes incoming HTTP methods such as health checks and model listings [src-tauri/src/proxy/handlers.rs:63-135](). The `forwarder` module inspects requests, manages session fingerprints, and dispatches them through `ProviderRouter` [src-tauri/src/proxy/forwarder.rs:1-38](). Additionally, `loopback_probe` verifies that local traffic is not improperly intercepted by system-level proxies [src-tauri/src/proxy/loopback_probe.rs:11-29]().

Sources: [src-tauri/src/proxy/handlers.rs:63-135](), [src-tauri/src/proxy/forwarder.rs:1-38](), [src-tauri/src/proxy/loopback_probe.rs:11-29]()

---

## Proxy Architecture and Request Routing

The proxy server initializes by binding to a local port, configuring Axum routing tables, and setting up Hyper clients with header-case preservation [src-tauri/src/proxy/mod.rs:21-32](). It incorporates specialized guards (`browser_guard`, `classifier_guard`, `upstream_guard`) to validate traffic characteristics and ensure robust loopback reachability via `loopback_probe` [src-tauri/src/proxy/loopback_probe.rs:11-29]().

For complete details on server initialization, live config takeover, backup and restore mechanisms, routing logic, body filtering, and cache injection, see [Proxy Architecture and Request Routing](#4.1).

Sources: [src-tauri/src/proxy/mod.rs:21-32](), [src-tauri/src/proxy/loopback_probe.rs:11-29]()

---

## Failover and Circuit Breaker

To maintain high availability against unstable or rate-limited AI endpoints, the proxy integrates a circuit breaker and failover queue mechanism [src-tauri/src/proxy/mod.rs:8-15](). When error thresholds or timeouts are exceeded, the circuit trips and `ProviderRouter` automatically promotes the next eligible upstream provider [src-tauri/src/proxy/mod.rs:8-15](), [src-tauri/src/proxy/mod.rs:29]().

For details on the failover queue, circuit breaker states, provider health monitoring, error classification, Codex quota protection, and the switch lock mechanism, see [Failover and Circuit Breaker](#4.2).

Sources: [src-tauri/src/proxy/mod.rs:8-15](), [src-tauri/src/proxy/mod.rs:29]()

---

## Request Processing Pipeline

The request pipeline acts as a bidirectional translation layer between different client and upstream schemas [src-tauri/src/proxy/mod.rs:11-38](). It supports multi-format conversion (Anthropic, OpenAI Chat/Responses, and Gemini Native APIs), media sanitization, thinking budget optimization, context compaction, and SSE stream logging via `UsageLogger` [src-tauri/src/proxy/mod.rs:11-38](), [src-tauri/src/proxy/usage/logger.rs:75-101]().

For details on authentication processing, format transformers, rectifiers, and streaming semantics, see [Request Processing Pipeline](#4.3).

Sources: [src-tauri/src/proxy/mod.rs:11-38](), [src-tauri/src/proxy/usage/logger.rs:75-101]()

---

## Configuration and State Integration

```mermaid
classDiagram
    class ProxyState {
        +Arc~Database~ db
        +Arc~RwLock~ProxyConfig~~ config
        +Arc~ProviderRouter~ provider_router
        +Arc~FailoverSwitchManager~ failover_manager
    }
    class RequestLog {
        +String request_id
        +String provider_id
        +String model
        +TokenUsage usage
        +u16 status_code
    }
    class CircuitBreaker {
        +CircuitState state
        +u32 failure_count
    }
    ProxyState --> CircuitBreaker : "Monitors health"
    ProxyState --> RequestLog : "Records usage"
```

**Diagram: Proxy State and Observability Entities**

`ProxyState` acts as the central shared state container for the proxy backend, holding references to the database, configuration parameters, routing tables, and failover managers [src-tauri/src/proxy/mod.rs:1-64](). It coordinates request execution and passes telemetry data to components like `UsageLogger` for persistent tracking [src-tauri/src/proxy/usage/logger.rs:104-111]().

Sources: [src-tauri/src/proxy/mod.rs:1-64](), [src-tauri/src/proxy/usage/logger.rs:104-111]()

---

# Page: Proxy Architecture and Request Routing

# Proxy Architecture and Request Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/measure-renderer.mjs](scripts/measure-renderer.mjs)
- [src-tauri/src/database/dao/failover.rs](src-tauri/src/database/dao/failover.rs)
- [src-tauri/src/database/dao/providers.rs](src-tauri/src/database/dao/providers.rs)
- [src-tauri/src/database/dao/providers_tests.rs](src-tauri/src/database/dao/providers_tests.rs)
- [src-tauri/src/database/dao/proxy.rs](src-tauri/src/database/dao/proxy.rs)
- [src-tauri/src/database/dao/settings.rs](src-tauri/src/database/dao/settings.rs)
- [src-tauri/src/proxy/body_filter.rs](src-tauri/src/proxy/body_filter.rs)
- [src-tauri/src/proxy/browser_guard.rs](src-tauri/src/proxy/browser_guard.rs)
- [src-tauri/src/proxy/handler_context.rs](src-tauri/src/proxy/handler_context.rs)
- [src-tauri/src/proxy/http_client.rs](src-tauri/src/proxy/http_client.rs)
- [src-tauri/src/proxy/hyper_client.rs](src-tauri/src/proxy/hyper_client.rs)
- [src-tauri/src/proxy/json_canonical.rs](src-tauri/src/proxy/json_canonical.rs)
- [src-tauri/src/proxy/loopback_probe.rs](src-tauri/src/proxy/loopback_probe.rs)
- [src-tauri/src/proxy/mod.rs](src-tauri/src/proxy/mod.rs)
- [src-tauri/src/proxy/provider_router.rs](src-tauri/src/proxy/provider_router.rs)
- [src-tauri/src/proxy/server.rs](src-tauri/src/proxy/server.rs)
- [src-tauri/src/services/stream_check.rs](src-tauri/src/services/stream_check.rs)
- [src/App.tsx](src/App.tsx)
- [tests/integration/App.test.tsx](tests/integration/App.test.tsx)

</details>



This page documents the local proxy server architecture, request routing pipeline, loopback probing, browser and classifier security guards, live configuration takeover mechanism, and request transformation/filtering layers implemented in CC Switch. For failover logic and circuit breaker patterns, see page 4.2. For request transformation and SSE streaming details, see page 4.3.

## Overview and Purpose

CC Switch runs a local HTTP proxy server using Axum and a manual hyper HTTP/1.1 accept loop that intercepts API requests from managed CLI tools (Claude Code, Claude Desktop, Codex, Gemini CLI, Grok Build, OpenCode, OpenClaw, Hermes, Pi, MiniMax Code, Kimi Code, DeepSeek Harness, and Oh My Pi) [src-tauri/src/proxy/server.rs:5-10](). The proxy sits between CLI applications and upstream AI service endpoints to deliver:

1. **Local Traffic Capture**: Binds to a configurable loopback address and port, intercepting outgoing model requests [src-tauri/src/proxy/server.rs:110-131]().
2. **Loopback Probe & Safety**: Verifies that local loopback requests are not wrongfully intercepted or hijacked by system proxies (such as Clash rules routing `127.0.0.1` to remote nodes) [src-tauri/src/proxy/loopback_probe.rs:1-12]().
3. **Browser and Rebinding Guards**: Rejects requests originating from web browsers (`Origin` header checks) and blocks DNS-rebinding attacks on loopback listeners [src-tauri/src/proxy/browser_guard.rs:1-13]().
4. **Header Casing Preservation**: Peeks at raw TCP streams via `OriginalHeaderCases` to capture exact client header name casing before hyper lowercases them, maintaining strict wire compatibility [src-tauri/src/proxy/hyper_client.rs:31-51](), [src-tauri/src/proxy/server.rs:165-179]().
5. **Live Configuration Takeover**: Dynamically rewrites local configuration files (`settings.json`, `config.toml`) of AI tools to point to the local proxy endpoint [src-tauri/src/proxy/server.rs:108-131]().

Sources: [src-tauri/src/proxy/server.rs:5-10](), [src-tauri/src/proxy/loopback_probe.rs:1-12](), [src-tauri/src/proxy/browser_guard.rs:1-13](), [src-tauri/src/proxy/hyper_client.rs:31-51]()

## System Architecture & Code Mapping

### Component & Code Entity Mapping

The following diagram bridges natural language architecture descriptions to exact code entities within the Rust backend module `src-tauri/src/proxy/`.

```mermaid
graph TB
    subgraph "Natural Language Space: Client & Network"
        CLI["CLI Tool Request"]
        SysProxy["System Proxy / Clash"]
    end

    subgraph "Code Entity Space: src-tauri/src/proxy/"
        TCP["TcpListener::accept()"] --> Peek["OriginalHeaderCases::from_raw_bytes()"]
        Peek --> Guard["browser_guard::reject_browser_requests()"]
        Guard --> Probe["loopback_probe::hijack_reason()"]
        Probe --> State["ProxyState / ProxyServer"]
        State --> Router["ProviderRouter"]
        Router --> Forwarder["RequestForwarder"]
    end

    CLI --> TCP
    SysProxy -.->|"Potential Hijack"| Probe

    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class TCP,Peek,Guard,Probe,State,Router,Forwarder code;
```

**Architecture Layers:**
* **`ProxyServer` & `ProxyState`**: Encapsulates shared server state, database handles, active provider mappings, and routing tables (`[src-tauri/src/proxy/server.rs:34-53]()`).
* **`OriginalHeaderCases`**: Peeks at raw socket bytes via `stream.peek(&mut peek_buf)` to preserve header wire casing (`[src-tauri/src/proxy/hyper_client.rs:31-51]()`).
* **`browser_guard`**: Intercepts unauthorized browser requests and DNS rebinding (`[src-tauri/src/proxy/browser_guard.rs:29-61]()`).
* **`loopback_probe`**: Validates loopback routing integrity against proxy hijacking (`[src-tauri/src/proxy/loopback_probe.rs:18-29]()`).

Sources: [src-tauri/src/proxy/server.rs:34-53](), [src-tauri/src/proxy/hyper_client.rs:31-51](), [src-tauri/src/proxy/browser_guard.rs:29-61](), [src-tauri/src/proxy/loopback_probe.rs:18-29]()

## Proxy Server Initialization and Loopback Probe

### Initialization Sequence
The proxy server is instantiated via `ProxyServer::new()` and launched via `ProxyServer::start()` (`[src-tauri/src/proxy/server.rs:70-131]()`). It binds a TCP listener to `listen_address` and `listen_port` (`[src-tauri/src/proxy/server.rs:110-128]()`). If `listen_port` is set to `0`, an ephemeral port is assigned by the operating system.

Once bound, the listener runs a manual Axum/hyper HTTP/1.1 accept loop (`[src-tauri/src/proxy/server.rs:151-180]()`). Each incoming connection peeks at the raw TCP stream to extract original header case maps before hyper parses and normalizes the headers (`[src-tauri/src/proxy/server.rs:167-179]()`).

### Loopback Probe Mechanism
Certain system proxy applications (such as Clash) may capture loopback addresses (`127.0.0.1`) and route them through remote nodes, returning empty `502 Bad Gateway` responses without leaving traces in the CLI tool (`[src-tauri/src/proxy/loopback_probe.rs:1-8]()`). 

To prevent silent failures, CC Switch implements a loopback self-check function `hijack_reason()` (`[src-tauri/src/proxy/loopback_probe.rs:18-29]()`):
1. Generates a random UUID nonce and injects it into the `x-cc-switch-loopback-probe` header (`[src-tauri/src/proxy/loopback_probe.rs:32-35]()`).
2. Issues a `GET` request to `<origin>/health` (`[src-tauri/src/proxy/loopback_probe.rs:33-36]()`).
3. Verifies whether the response status is successful and echoes back the identical nonce header (`[src-tauri/src/proxy/loopback_probe.rs:46-47]()`). If hijacked or unreachable, it returns a descriptive error reason (`[src-tauri/src/proxy/loopback_probe.rs:49-53]()`).

Sources: [src-tauri/src/proxy/server.rs:70-131](), [src-tauri/src/proxy/loopback_probe.rs:1-53]()

## Browser, Classifier, and Security Guards

### Browser Guard Implementation
Because the local proxy swaps incoming client credentials for stored upstream provider API keys, unauthorized web applications could theoretically exploit an open proxy port. The `browser_guard` module prevents cross-site browser requests (`[src-tauri/src/proxy/browser_guard.rs:1-13]`).

* **Origin Header Check**: If an `origin` header is present and the path does not start with the token-protected Claude Desktop prefix (`/claude-desktop/`), the request is rejected with `HTTP 403 Forbidden` (`[src-tauri/src/proxy/browser_guard.rs:29-71]()`). CLI tools never send an `Origin` header, whereas browsers attach it to all `POST` and WebSocket requests.
* **Host & Rebinding Validation**: On loopback listeners, the `Host` header is inspected to ensure it points to local host identifiers (`localhost`, IP literals, or private suffixes like `.localhost`, `.local`, `.internal`) rather than external domains vulnerable to DNS rebinding (`[src-tauri/src/proxy/browser_guard.rs:72-120]()`).

Sources: [src-tauri/src/proxy/browser_guard.rs:1-120]()

## Request Routing and Execution Pipeline

### Request Routing Flow

```mermaid
sequenceDiagram
    participant CLI as "CLI Client"
    participant Server as "ProxyServer (server.rs)"
    participant Guard as "browser_guard.rs"
    participant Router as "ProviderRouter (provider_router.rs)"
    participant Forwarder as "forwarder.rs"
    
    CLI->>Server: HTTP Request (POST /v1/messages)
    Server->>Guard: check_request() (Validate Origin & Host)
    Guard-->>Server: Pass / Reject (403)
    Server->>Router: Resolve Active Provider & Endpoints
    Router-->>Server: Selected Provider Config & Auth
    Server->>Forwarder: Forward Request with Header Casing
    Forwarder->>Upstream: Transmit Upstream Request
    Upstream-->>Forwarder: Stream / Response
    Forwarder-->>Server: ProxyResponse
    Server-->>CLI: Client Response
```

**Pipeline Execution Steps:**
1. **Security Filtering**: `reject_browser_requests` evaluates headers for cross-site browser requests and DNS rebinding (`[src-tauri/src/proxy/browser_guard.rs:29-41]()`).
2. **Provider Resolution**: `ProviderRouter` determines the active provider configuration and authentication tokens for the target app type (`[src-tauri/src/proxy/provider_router.rs]()`).
3. **Forwarding & Transformation**: `RequestForwarder` handles upstream dispatch, managing timeouts, retry loops, and stream processing (`[src-tauri/src/proxy/forwarder.rs]()`).

Sources: [src-tauri/src/proxy/browser_guard.rs:29-41](), [src-tauri/src/proxy/provider_router.rs:1-50](), [src-tauri/src/proxy/forwarder.rs:1-50]()

## Body Filtering, Transformation, and Cache Injection

The forwarder and adapter layers inspect and transform request bodies prior to upstream transmission to ensure protocol compatibility and safety limits:

| Feature / Rectifier | Implementation & Behavior | Code Source |
| :--- | :--- | :--- |
| **Response Body Size Limit** | Enforces a strict 128 MiB ceiling (`MAX_RESPONSE_BODY_BYTES`) via chunked stream inspection to prevent compression bombs or out-of-memory errors | `[src-tauri/src/proxy/hyper_client.rs:75-77]`, `[src-tauri/src/proxy/hyper_client.rs:169-186]()` |
| **Thinking History Normalization** | Replays missing or redacted `thinking` blocks for DeepSeek Anthropic-compatible endpoints on multi-turn tool calls | `[src-tauri/src/proxy/providers/claude.rs:139-155]()` |
| **Effort Conflict Mitigation** | Strips `reasoning_effort` or `output_config.effort` when thinking is explicitly disabled, avoiding upstream HTTP 400 validation errors | `[src-tauri/src/proxy/providers/claude.rs:175-185]()` |
| **Codex Prompt Cache Key** | Injects `prompt_cache_key` into Chat Completions payloads when translating from Responses API formats | `[src-tauri/src/proxy/providers/codex.rs:140-164]()` |

Sources: [src-tauri/src/proxy/hyper_client.rs:75-186](), [src-tauri/src/proxy/providers/claude.rs:139-185](), [src-tauri/src/proxy/providers/codex.rs:140-164]()

## Live Configuration Takeover and Backup/Restore

CC Switch manages application configuration files via active mode controllers (`mode::controller`), ensuring seamless integration between the database and live files (`settings.json`, `config.toml`):

* **Proxy Takeover Activation**: Rewrites target application configurations to point API base URLs to `http://127.0.0.1:{port}` and populates placeholder authentication headers (`[src-tauri/src/proxy/server.rs:108-131]()`).
* **Direct Mode Restoration**: Replaces proxy endpoints with direct vendor URLs and original user keys when exiting proxy mode.
* **Hot-Switching**: Updating the active provider in the UI updates database state without requiring restarts of running CLI tools or rewriting live configuration files (`[src-tauri/src/proxy/server.rs:34-53]()`).

Sources: [src-tauri/src/proxy/server.rs:34-131]()

---

# Page: Failover and Circuit Breaker

# Failover and Circuit Breaker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/aggregation-mode-guide-zh.md](docs/guides/aggregation-mode-guide-zh.md)
- [src-tauri/src/proxy/codex_quota_protection.rs](src-tauri/src/proxy/codex_quota_protection.rs)
- [src-tauri/src/proxy/error.rs](src-tauri/src/proxy/error.rs)
- [src-tauri/src/proxy/error_mapper.rs](src-tauri/src/proxy/error_mapper.rs)
- [src-tauri/src/proxy/forwarder.rs](src-tauri/src/proxy/forwarder.rs)
- [src-tauri/src/proxy/handlers.rs](src-tauri/src/proxy/handlers.rs)
- [src-tauri/src/proxy/providers/codex_chat_history.rs](src-tauri/src/proxy/providers/codex_chat_history.rs)
- [src-tauri/src/proxy/providers/transform_codex_responses_xai_sanitize.rs](src-tauri/src/proxy/providers/transform_codex_responses_xai_sanitize.rs)
- [src-tauri/src/proxy/providers/transform_gemini.rs](src-tauri/src/proxy/providers/transform_gemini.rs)
- [src-tauri/src/proxy/usage/logger.rs](src-tauri/src/proxy/usage/logger.rs)
- [src/components/settings/CodexAuthSettings.tsx](src/components/settings/CodexAuthSettings.tsx)
- [src/components/settings/CodexQuotaProtectionSettings.tsx](src/components/settings/CodexQuotaProtectionSettings.tsx)
- [tests/components/CodexQuotaProtectionSettings.test.tsx](tests/components/CodexQuotaProtectionSettings.test.tsx)

</details>



## Purpose and Scope

This document describes the automatic failover queue system, circuit breaker pattern, provider health monitoring, error mapping and classification, automatic switching, Codex quota protection, and the switch lock mechanism. These mechanisms work in tandem to ensure high availability and stability in CC Switch's local proxy service (`src-tauri/src/proxy/`) when upstream AI providers experience degradation, rate limiting, or network timeouts.

## System Architecture

The failover and resilience system is composed of several tightly integrated Rust modules under `src-tauri/src/proxy/` and database tables:

- **Provider Router (`ProviderRouter`)**: Manages candidate provider selection, priority ordering, and failover queue traversal [src-tauri/src/proxy/forwarder.rs:17]().
- **Circuit Breaker (`CircuitBreaker`)**: Implements state machines (Closed, Open, HalfOpen) to bypass failing endpoints.
- **Error Mapper & Classification (`error_mapper.rs`)**: Translates internal `ProxyError` variants to standardized HTTP status codes and user-facing messages [src-tauri/src/proxy/error_mapper.rs:1-19]().
- **Codex Quota Protection (`codex_quota_protection.rs`)**: Implements pre-exhaustion checks using response headers and usage snapshots [src-tauri/src/proxy/codex_quota_protection.rs:1-12]().
- **Switch Lock Mechanism**: Coordinates exclusive switching states to prevent race conditions during rapid provider transitions.

### Architecture Data Flow (Code Entity Space)

```mermaid
graph TB
    subgraph ProxyService["Proxy Service (src-tauri/src/proxy)"]
        Server["server.rs"] -->|"request"| Forwarder["forwarder.rs"]
        Forwarder -->|"select_providers"| Router["provider_router.rs"]
        Router -->|"check state"| CB["circuit_breaker.rs"]
        Router -->|"record result"| Health["Database (provider_health)"]
    end
    
    subgraph Protection["Guards & Mapping"]
        Forwarder -->|"validate quota"| CodexQP["codex_quota_protection.rs"]
        Forwarder -->|"map error"| ErrorMapper["error_mapper.rs"]
    end
    
    ErrorMapper -->|"IntoResponse"| Server
    CodexQP -->|"ProxyError::CodexQuotaProtection"| ErrorMapper
```

**Sources:**
- [src-tauri/src/proxy/forwarder.rs:1-38]()
- [src-tauri/src/proxy/handlers.rs:10-48]()
- [src-tauri/src/proxy/error_mapper.rs:1-65]()
- [src-tauri/src/proxy/codex_quota_protection.rs:1-30]()

## Provider Health Tracking & Circuit Breaker

Each provider's operational health is monitored via failure counters and state transitions managed by `ProviderRouter` and `CircuitBreaker`.

| Code Entity | Type | Purpose |
|-------------|------|---------|
| `failure_threshold` | `u32` | Consecutive failures required before tripping the circuit. |
| `CircuitState` | Enum | Defines `Closed`, `Open`, or `HalfOpen` states. |
| `consecutive_failures` | `AtomicU32` | Lock-free tracking of upstream errors. |
| `ProxyError` | Enum | Categorizes upstream, timeout, quota, and auth failures [src-tauri/src/proxy/error.rs:9-84](). |

### Circuit Breaker State Machine

```mermaid
stateDiagram-v2
    [*] --> Closed: "Initial State"
    Closed --> Open: "consecutive_failures > threshold"
    Open --> HalfOpen: "timeout_seconds elapsed"
    HalfOpen --> Closed: "consecutive_successes >= success_threshold"
    HalfOpen --> Open: "failure during probe"
```

**Sources:**
- [src-tauri/src/proxy/circuit_breaker.rs:16-93]()
- [src-tauri/src/proxy/provider_router.rs:148-184]()

## Error Mapping and Classification

The proxy translates internal failure conditions into HTTP status codes and structured responses via `src-tauri/src/proxy/error_mapper.rs` and `IntoResponse` implementations for `ProxyError` [src-tauri/src/proxy/error.rs:86-188]().

### Error Classification Table

| `ProxyError` Variant | Mapped HTTP Status Code | Description / Trigger |
|----------------------|-------------------------|------------------------|
| `UpstreamError { status, body }` | Upstream status code | Passes through upstream HTTP errors (e.g. 401, 500) [src-tauri/src/proxy/error_mapper.rs:26]() |
| `Timeout` / `StreamIdleTimeout` | `504 Gateway Timeout` | Request or stream chunk took too long [src-tauri/src/proxy/error_mapper.rs:29]() |
| `ForwardFailed` | `502 Bad Gateway` | Network connection failure or DNS resolution error [src-tauri/src/proxy/error_mapper.rs:32]() |
| `NoAvailableProvider` / `MaxRetriesExceeded` | `503 Service Unavailable` | All failover candidates exhausted or unhealthy [src-tauri/src/proxy/error_mapper.rs:34-44]() |
| `AuthError` | `401 Unauthorized` | Invalid or missing authentication credentials [src-tauri/src/proxy/error_mapper.rs:53]() |
| `CodexQuotaProtection` | `403 Forbidden` | Triggered by local pre-exhaustion protection rules [src-tauri/src/proxy/error_mapper.rs:54]() |
| `ConfigError` / `InvalidRequest` | `400 Bad Request` | Malformed configuration or input parameters [src-tauri/src/proxy/error_mapper.rs:50]() |
| `TransformError` | `422 Unprocessable Entity` | Payload conversion failure between formats [src-tauri/src/proxy/error_mapper.rs:59]() |

**Sources:**
- [src-tauri/src/proxy/error_mapper.rs:1-65]()
- [src-tauri/src/proxy/error.rs:86-188]()

## Codex Quota Protection

To prevent upstream ChatGPT/Codex accounts from hitting hard usage bans, CC Switch implements a pre-exhaustion protection module (`src-tauri/src/proxy/codex_quota_protection.rs`) [src-tauri/src/proxy/codex_quota_protection.rs:1-12]().

### Implementation Mechanics
- **Header Inspection**: Responses carry `x-codex-*` rate-limit headers (`x-codex-active-limit`, `used-percent`, `reset-at`) which are parsed into in-memory `Snapshot` structures without incurring extra HTTP overhead [src-tauri/src/proxy/codex_quota_protection.rs:129-170]().
- **Threshold Enforcement**: If usage exceeds configured thresholds (e.g., 95% for 5-hour window, 98% for weekly window), the proxy rejects incoming official requests early with `ProxyError::CodexQuotaProtection`, returning HTTP `403` while leaving third-party fallback models available [src-tauri/src/proxy/codex_quota_protection.rs:76-102]().
- **TTL Caching**: Readings expire after `SNAPSHOT_TTL_SECS` (300 seconds) or upon window reset timestamps [src-tauri/src/proxy/codex_quota_protection.rs:33-74]().

**Sources:**
- [src-tauri/src/proxy/codex_quota_protection.rs:1-170]()
- [src/components/settings/CodexQuotaProtectionSettings.tsx:9-152]()

## Switch Lock Mechanism

The switch lock mechanism coordinates exclusive configuration writes and live-proxy state transitions to prevent race conditions during rapid automatic or manual provider switching.

```mermaid
sequenceDiagram
    participant Client as "Client / UI"
    participant Manager as "FailoverSwitchManager"
    participant Lock as "Switch Lock"
    participant Store as "Live Config / DB"

    Client->>Manager: "request_provider_switch"
    Manager->>Lock: "acquire_exclusive_lock"
    alt Lock Acquired
        Lock-->>Manager: "success"
        Manager->>Store: "atomic_write_config"
        Store-->>Manager: "committed"
        Manager->>Lock: "release_lock"
        Manager-->>Client: "switch_completed"
    else Lock Busy
        Lock-->>Manager: "conflict / timeout"
        Manager-->>Client: "Err(SwitchConflict)"
    end
```

**Sources:**
- [src-tauri/src/proxy/forwarder.rs:10]()
- [src-tauri/src/proxy/error.rs:15-22]()

---

# Page: Request Processing Pipeline

# Request Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user-manual/en/5-faq/5.2-questions.md](docs/user-manual/en/5-faq/5.2-questions.md)
- [docs/user-manual/zh/5-faq/5.2-questions.md](docs/user-manual/zh/5-faq/5.2-questions.md)
- [src-tauri/src/model_capabilities.rs](src-tauri/src/model_capabilities.rs)
- [src-tauri/src/provider.rs](src-tauri/src/provider.rs)
- [src-tauri/src/proxy/media_sanitizer.rs](src-tauri/src/proxy/media_sanitizer.rs)
- [src-tauri/src/proxy/providers/claude.rs](src-tauri/src/proxy/providers/claude.rs)
- [src-tauri/src/proxy/providers/claude_reasoning.rs](src-tauri/src/proxy/providers/claude_reasoning.rs)
- [src-tauri/src/proxy/providers/codex.rs](src-tauri/src/proxy/providers/codex.rs)
- [src-tauri/src/proxy/providers/codex_compaction.rs](src-tauri/src/proxy/providers/codex_compaction.rs)
- [src-tauri/src/proxy/providers/copilot_responses.rs](src-tauri/src/proxy/providers/copilot_responses.rs)
- [src-tauri/src/proxy/providers/mod.rs](src-tauri/src/proxy/providers/mod.rs)
- [src-tauri/src/proxy/providers/responses_late_arguments.rs](src-tauri/src/proxy/providers/responses_late_arguments.rs)
- [src-tauri/src/proxy/providers/streaming.rs](src-tauri/src/proxy/providers/streaming.rs)
- [src-tauri/src/proxy/providers/transform.rs](src-tauri/src/proxy/providers/transform.rs)
- [src-tauri/src/proxy/providers/transform_codex_chat.rs](src-tauri/src/proxy/providers/transform_codex_chat.rs)
- [src-tauri/src/proxy/providers/transform_responses.rs](src-tauri/src/proxy/providers/transform_responses.rs)
- [src/components/providers/forms/ClaudeDesktopProviderForm.tsx](src/components/providers/forms/ClaudeDesktopProviderForm.tsx)
- [src/components/providers/forms/ClaudeFormFields.tsx](src/components/providers/forms/ClaudeFormFields.tsx)
- [src/components/providers/forms/ClaudeReasoningEffortField.tsx](src/components/providers/forms/ClaudeReasoningEffortField.tsx)
- [src/components/providers/forms/helpers/codexChatReasoning.ts](src/components/providers/forms/helpers/codexChatReasoning.ts)
- [tests/components/ClaudeDesktopProviderForm.test.tsx](tests/components/ClaudeDesktopProviderForm.test.tsx)
- [tests/components/CodexFormFields.test.tsx](tests/components/CodexFormFields.test.tsx)
- [tests/components/ProviderForm.codexCopilot.test.tsx](tests/components/ProviderForm.codexCopilot.test.tsx)

</details>



This page details the request transformation and handling pipeline implemented in the CC Switch local proxy server. The pipeline intercepts requests from supported AI CLI tools (Claude Code, Codex, Gemini CLI, OpenCode, OpenClaw, Hermes), extracts and manages authentication, performs cross-format transformations (Anthropic Messages ↔ OpenAI Chat Completions ↔ OpenAI Responses ↔ Gemini Native), executes request rectifiers and media sanitizers, and manages Server-Sent Events (SSE) streaming.

Sources: [src-tauri/src/proxy/handlers.rs:161-210](), [src-tauri/src/proxy/forwarder.rs:116-149]()

---

## 1. Pipeline Architecture and Routing

When takeover mode is active, incoming HTTP requests from CLI clients hit the Axum-based local proxy server. The entry point handler routes requests based on the target application endpoint and client type, determining whether to pass through or execute cross-protocol conversions.

**Title: NaturalLanguageToCodeBridge: Request Routing to Code Entities**

```mermaid
graph TB
    Client["Client CLI Tool request"] --> ProxyHandler["handlers::handle_messages_for_app"]
    ProxyHandler --> ReqCtx["RequestContext::new"]
    ReqCtx --> Router["ProviderRouter::select_providers"]
    Router --> FwdRetry["RequestForwarder::forward_with_retry"]
    
    subgraph "CodeEntitySpace"
        ProxyHandler
        ReqCtx
        Router
        FwdRetry
    end
```
Sources: [src-tauri/src/proxy/handlers.rs:161-210](), [src-tauri/src/proxy/forwarder.rs:116-149]()

---

## 2. Authentication Processing

The proxy extracts credentials from provider configurations and injects them into outbound headers using the `ProviderAdapter` trait [src-tauri/src/proxy/providers/adapter.rs:1-20]().

Supported strategies include:
- `ClaudeAdapter`: Injects `x-api-key` and `anthropic-version` headers or Bearer tokens depending on whether the target is an official Anthropic endpoint or a generic aggregator [src-tauri/src/proxy/providers/claude.rs:1-18]().
- `GeminiAdapter`: Injects `x-goog-api-key` or Google OAuth access tokens [src-tauri/src/proxy/providers/mod.rs:118-140]().
- `CopilotAuthManager`: Manages GitHub OAuth token exchanges [src-tauri/src/proxy/providers/copilot_auth.rs:1-20]().
- `CodexOAuthManager`: Manages ChatGPT session tokens [src-tauri/src/proxy/providers/codex_oauth_auth.rs:1-15]().

Sources: [src-tauri/src/proxy/providers/mod.rs:74-135](), [src-tauri/src/proxy/providers/claude.rs:1-18](), [src-tauri/src/proxy/providers/adapter.rs:1-20]()

---

## 3. Format Conversion Engines

To support arbitrary upstream providers with CLI tools expecting Anthropic format (or vice versa), the pipeline converts payloads across multiple API schemas.

**Title: FormatConversionSpace: Mapping Request Types to Transformation Modules**

```mermaid
graph TB
    InReq["Incoming Request Payload"] --> FormatDetect["claude::get_claude_api_format"]
    
    FormatDetect -->|"openai_chat"| TransChat["transform.rs<br/>resolve_reasoning_effort"]
    FormatDetect -->|"openai_responses"| TransResp["transform_responses.rs<br/>anthropic_image_to_responses_part"]
    FormatDetect -->|"gemini_native"| TransGemini["transform_gemini.rs"]
    FormatDetect -->|"codex_chat"| TransCodex["transform_codex_chat.rs<br/>CodexToolContext"]
    
    subgraph "TransformationModules"
        TransChat
        TransResp
        TransGemini
        TransCodex
    end
```
Sources: [src-tauri/src/proxy/providers/claude.rs:35-94](), [src-tauri/src/proxy/providers/transform.rs:136-144](), [src-tauri/src/proxy/providers/transform_responses.rs:41-65](), [src-tauri/src/proxy/providers/transform_codex_chat.rs:70-78]()

---

## 4. Request Rectifiers and Optimizers

Prior to dispatching, requests pass through several sanitization and optimization layers:
- **Media Sanitizer**: `media_sanitizer::replace_images_for_text_only_model` checks model capabilities from settings or confirmed registries and strips or replaces unsupported image/media blocks with markers like `UNSUPPORTED_IMAGE_MARKER` [src-tauri/src/proxy/media_sanitizer.rs:31-66](). It also inspects model capability definitions via `image_input_capability_from_settings` [src-tauri/src/model_capabilities.rs:36-46]().
- **Thinking Optimizer**: Resolves reasoning effort (`resolve_reasoning_effort`) and maps Anthropic thinking budgets or explicit `output_config.effort` fields to OpenAI `reasoning_effort` or Gemini thinking constraints [src-tauri/src/proxy/providers/transform.rs:136-164]().
- **Opaque State Rectifier**: Inspects upstream HTTP errors (such as 400, 422, or decryption failures) to clear invalid encrypted reasoning or compaction states before retrying requests [src-tauri/src/proxy/providers/codex.rs:25-89]().
- **Stable Item ID Streams**: For responses endpoints like GitHub Copilot, `create_stable_item_id_stream` stabilizes opaque item IDs across lifecycle events to prevent duplication in Codex clients [src-tauri/src/proxy/providers/copilot_responses.rs:118-144]().

Sources: [src-tauri/src/proxy/media_sanitizer.rs:31-66](), [src-tauri/src/model_capabilities.rs:36-46](), [src-tauri/src/proxy/providers/transform.rs:136-164](), [src-tauri/src/proxy/providers/copilot_responses.rs:118-144]()

---

## 5. SSE Streaming and State Machine Converters

Streaming responses are translated back to Anthropic SSE format or client-expected formats using dedicated streaming parsers and stabilizers:
- `streaming::create_anthropic_sse_stream` handles OpenAI Chat SSE chunks, mapping `reasoning_content` and guarding against malformed payloads [src-tauri/src/proxy/providers/streaming.rs:1-40]().
- `copilot_responses::create_stable_item_id_stream` rewrites SSE blocks to maintain consistent item IDs across `response.output_item.added` and `response.output_item.done` events [src-tauri/src/proxy/providers/copilot_responses.rs:118-144]().
- Dedicated transformers handle Codex Responses and Chat conversions [src-tauri/src/proxy/providers/transform_codex_chat.rs:1-31]().

Sources: [src-tauri/src/proxy/providers/streaming.rs:1-40](), [src-tauri/src/proxy/providers/copilot_responses.rs:118-144](), [src-tauri/src/proxy/providers/transform_codex_chat.rs:1-31]()

---

# Page: MCP Server Management

# MCP Server Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user-manual/en/3-extensions/3.1-mcp.md](docs/user-manual/en/3-extensions/3.1-mcp.md)
- [docs/user-manual/ja/3-extensions/3.1-mcp.md](docs/user-manual/ja/3-extensions/3.1-mcp.md)
- [docs/user-manual/zh/3-extensions/3.1-mcp.md](docs/user-manual/zh/3-extensions/3.1-mcp.md)
- [src-tauri/src/mcp/pi.rs](src-tauri/src/mcp/pi.rs)
- [src-tauri/src/services/mcp.rs](src-tauri/src/services/mcp.rs)
- [src-tauri/src/services/mcp_connectivity.rs](src-tauri/src/services/mcp_connectivity.rs)
- [src-tauri/src/services/mcp_connectivity/tests.rs](src-tauri/src/services/mcp_connectivity/tests.rs)
- [src-tauri/tests/mcp_commands.rs](src-tauri/tests/mcp_commands.rs)
- [src-tauri/tests/support.rs](src-tauri/tests/support.rs)
- [src/components/mcp/UnifiedMcpPanel.tsx](src/components/mcp/UnifiedMcpPanel.tsx)
- [src/hooks/useMcpConnectivity.ts](src/hooks/useMcpConnectivity.ts)
- [src/lib/api/mcp.ts](src/lib/api/mcp.ts)
- [tests/components/UnifiedMcpPanel.test.tsx](tests/components/UnifiedMcpPanel.test.tsx)
- [tests/hooks/useMcpConnectivity.test.tsx](tests/hooks/useMcpConnectivity.test.tsx)

</details>



MCP (Model Context Protocol) Server Management provides a unified configuration and synchronization layer for Model Context Protocol servers across supported AI CLI tools (such as Claude Code, Codex, Gemini, OpenCode, Grok Build, Hermes, Pi, and MiniMax Code). The backend uses a single source of truth stored in the SQLite database via `McpService`, handling cross-platform serialization, format conversion, and selective live configuration synchronization based on application enablement flags [src-tauri/src/services/mcp.rs:10-26]().

**Scope**: This page serves as a high-level overview of MCP management. For in-depth technical details, see the respective child pages:
- [MCP Configuration System](#5.1) — Unified database tables, `McpServer` structures, and migration paths.
- [MCP UI Components](#5.2) — `UnifiedMcpPanel`, `McpFormModal`, `McpWizardModal`, and related components.
- [MCP Presets, Validation and Connectivity](#5.3) — Validation primitives, presets, command abstraction, and connectivity checks.
- [MCP Cross-Application Synchronization](#5.4) — Selective live file syncing and multi-app enablement rules.

---

## 5.1. MCP Configuration System

The configuration architecture consolidates disparate per-app MCP formats into a unified SQLite database table managed by `McpService` [src-tauri/src/services/mcp.rs:10-26](). Each server is represented by the `McpServer` structure containing an identifier, name, flexible JSON specification (`McpServerSpec`), and multi-app enablement mapping (`McpApps`) [src-tauri/src/app_config.rs:248-265]().

Title: MCP Service Architecture Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        ["Unified Database Store"] --> ["Server Persistence"]
        ["Per-App Enablement Flags"] --> ["Selective Application Routing"]
    end

    subgraph "Code Entity Space [src-tauri/src/services/mcp.rs]"
        [McpService] --> [upsert_server]
        [McpService] --> [delete_server]
        [McpService] --> [toggle_app]
    end

    subgraph "Data Structures [src-tauri/src/app_config.rs]"
        [McpServer] --> [McpApps]
        [McpServer] --> ["server: serde_json::Value"]
    end

    ["Server Persistence"] -.-> [upsert_server]
    ["Selective Application Routing"] -.-> [toggle_app]
```
Sources: [src-tauri/src/services/mcp.rs:22-126](), [src-tauri/src/app_config.rs:248-265]()

For comprehensive details on database schemas, data structures, and legacy migration paths, see [MCP Configuration System](#5.1).

Sources: [src-tauri/src/services/mcp.rs:22-126]()

---

## 5.2. MCP UI Components

The frontend provides a centralized matrix interface (`UnifiedMcpPanel`) for managing, editing, and toggling MCP servers across tools [src/components/mcp/UnifiedMcpPanel.tsx:144-151](). React hooks like `useAllMcpServers` and `useToggleMcpApp` interact with Tauri IPC commands to maintain state synchronization, search filtering, and optimistic updates [src/hooks/useMcp.ts:10-94](), [src/lib/api/mcp.ts:116-143]().

For detailed documentation on `McpFormModal`, `McpWizardModal`, and panel layouts, see [MCP UI Components](#5.2).

Sources: [src/components/mcp/UnifiedMcpPanel.tsx:144-161](), [src/lib/api/mcp.ts:116-143]()

---

## 5.3. MCP Presets, Validation and Connectivity

CC Switch includes validation primitives, template presets, and an on-demand connectivity check service (`start_mcp_connectivity_checks` / `useMcpConnectivity`) to probe `stdio`, `http`, and `sse` transports [src-tauri/src/services/mcp_connectivity.rs:85-114](), [src/hooks/useMcpConnectivity.ts:28-130](). The backend validates command availability in system paths and handles format conversions between JSON and TOML [src-tauri/src/commands/mcp.rs:38-42]().

For details on presets, validation rules, command abstraction, and transport handshakes, see [MCP Presets, Validation and Connectivity](#5.3).

Sources: [src-tauri/src/services/mcp_connectivity.rs:85-114](), [src/hooks/useMcpConnectivity.ts:28-130]()

---

## 5.4. MCP Cross-Application Synchronization

Synchronization converts the unified database state into application-specific configuration files (such as `~/.claude.json`, `~/.codex/config.toml`, and `~/.pi/agent/mcp.json`) based on per-app enablement flags [src-tauri/src/services/mcp.rs:163-194](), [src-tauri/src/mcp/pi.rs:160-169]().

Title: MCP Synchronization Flow Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        ["Sync Enabled Servers"] --> ["JSON/TOML Transformation"]
        ["Selective Target Routing"] --> ["Atomic File Writes"]
    end

    subgraph "Code Entity Space [src-tauri/src/services/mcp.rs]"
        [McpService] --> [sync_server_to_apps]
        [McpService] --> [sync_server_to_app_no_config]
    end

    subgraph "App-Specific Adapters [src-tauri/src/mcp/]"
        [sync_single_server_to_claude] --> ["~/.claude.json"]
        [sync_single_server_to_codex] --> ["~/.codex/config.toml"]
        [pi::sync] --> ["~/.pi/agent/mcp.json"]
    end

    [sync_server_to_apps] -.-> [sync_server_to_app_no_config]
    [sync_server_to_app_no_config] -.-> [sync_single_server_to_claude]
    [sync_server_to_app_no_config] -.-> [pi::sync]
```
Sources: [src-tauri/src/services/mcp.rs:163-194](), [src-tauri/src/mcp/claude.rs:40-47](), [src-tauri/src/mcp/pi.rs:160-169]()

For detailed documentation on application-specific adapters, conflict resolution, and atomic write mechanics, see [MCP Cross-Application Synchronization](#5.4).

Sources: [src-tauri/src/services/mcp.rs:163-194](), [src-tauri/src/mcp/pi.rs:160-169]()

---

# Page: MCP Configuration System

# MCP Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user-manual/en/3-extensions/3.1-mcp.md](docs/user-manual/en/3-extensions/3.1-mcp.md)
- [docs/user-manual/ja/3-extensions/3.1-mcp.md](docs/user-manual/ja/3-extensions/3.1-mcp.md)
- [docs/user-manual/zh/3-extensions/3.1-mcp.md](docs/user-manual/zh/3-extensions/3.1-mcp.md)
- [src-tauri/src/commands/mcp.rs](src-tauri/src/commands/mcp.rs)
- [src-tauri/src/commands/mod.rs](src-tauri/src/commands/mod.rs)
- [src-tauri/src/commands/omp.rs](src-tauri/src/commands/omp.rs)
- [src-tauri/src/commands/openclaw.rs](src-tauri/src/commands/openclaw.rs)
- [src-tauri/src/commands/pi.rs](src-tauri/src/commands/pi.rs)
- [src-tauri/src/commands/profile.rs](src-tauri/src/commands/profile.rs)
- [src-tauri/src/mcp/pi.rs](src-tauri/src/mcp/pi.rs)
- [src-tauri/src/services/mcp.rs](src-tauri/src/services/mcp.rs)
- [src-tauri/tests/mcp_commands.rs](src-tauri/tests/mcp_commands.rs)
- [src-tauri/tests/support.rs](src-tauri/tests/support.rs)

</details>



This document explains the unified MCP (Model Context Protocol) server configuration system introduced in v3.7.0. It covers the database schema, the `McpServer` data structure, per-application MCP writers, and migration from legacy per-app configurations to the unified Single Source of Truth (SSOT) architecture.

---

## Unified MCP Database (v3.7.0+)

### Purpose

Prior to v3.7.0, MCP server configurations were stored separately for each application (Claude, Codex, Gemini, OpenCode, Hermes, Mcode, Pi) within individual files or legacy configuration blocks. This created duplication when users wanted the same MCP server available across multiple CLI tools.

The v3.7.0 unified system introduces:
- **Single Source of Truth**: A dedicated SQLite table (`mcp_servers`) storing all MCP configurations `[src-tauri/src/database/schema.rs:63-73]()`.
- **Multi-app enablement**: Per-server boolean flags indicating which applications should receive each server `[src-tauri/src/database/schema.rs:67-70]()`.
- **Centralized management**: Add/edit/delete operations occur in one location via `McpService`, then synchronize to live config files based on enablement flags `[src-tauri/src/services/mcp.rs:24-58]()`.

Sources: `[src-tauri/src/database/schema.rs:63-73]()`, `[src-tauri/src/services/mcp.rs:24-58]()`

---

## McpServer Data Structure

### Rust Definition

The backend uses the `McpServer` struct to represent unified servers, managed via `McpService` `[src-tauri/src/services/mcp.rs:4-7]()`.

**Key fields:**
- `id`: Unique identifier (`kebab-case`, e.g., `"fetch"`) `[src-tauri/src/commands/mcp.rs:109]().`
- `server`: Connection parameters (stdio command, HTTP URL, environment variables) stored as a flexible `serde_json::Value` `[src-tauri/src/commands/mcp.rs:111]()`.
- `apps`: Per-application boolean flags (`McpApps`) indicating where to write this server `[src-tauri/src/commands/mcp.rs:112]()`, including specialized integrations for `mcode` (Minimax Code) and `pi` `[src-tauri/src/services/mcp.rs:38-58]().`

Sources: `[src-tauri/src/services/mcp.rs:4-7]()`, `[src-tauri/src/commands/mcp.rs:108-118]()`

---

## Database Schema

### mcp_servers Table

The unified MCP configuration is stored in the `mcp_servers` SQLite table, initialized during database setup `[src-tauri/src/database/mod.rs:121-125]()`.

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | TEXT | PRIMARY KEY, unique identifier `[src-tauri/src/database/schema.rs:65]()` |
| `name` | TEXT | Display name `[src-tauri/src/database/schema.rs:65]()` |
| `server_config` | TEXT | JSON-serialized server connection spec `[src-tauri/src/database/schema.rs:65]()` |
| `tags` | TEXT | JSON array of tags, defaults to `[]` `[src-tauri/src/database/schema.rs:66]()` |
| `enabled_claude`| BOOLEAN| Enablement for Claude Code `[src-tauri/src/database/schema.rs:67]()` |
| `enabled_codex` | BOOLEAN| Enablement for Codex `[src-tauri/src/database/schema.rs:67]()` |
| `enabled_gemini`| BOOLEAN| Enablement for Gemini `[src-tauri/src/database/schema.rs:68]()` |
| `enabled_grokbuild`| BOOLEAN| Enablement for Grok Build `[src-tauri/src/database/schema.rs:68]()` |
| `enabled_opencode`| BOOLEAN| Enablement for OpenCode `[src-tauri/src/database/schema.rs:69]()` |
| `enabled_hermes`| BOOLEAN| Enablement for Hermes `[src-tauri/src/database/schema.rs:70]()` |

Sources: `[src-tauri/src/database/schema.rs:63-73]`, `[src-tauri/src/database/mod.rs:96-125]()`

---

## Configuration Architecture

### Data Flow: Database to Live Configs

The following diagram bridges user intent (Natural Language Space) to the internal database and per-app sync routines (Code Entity Space).

Title: "MCP Data Flow Architecture"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UI_INTENT[""Enable Fetch for Claude, Gemini, and Mcode""]
    end

    subgraph "CodeEntitySpace"
        M_SVC["McpService::upsert_server"]
        DB_OP["Database::save_mcp_server"]
        SYNC_APP["McpService::sync_server_to_apps"]
        
        subgraph "AppSpecificSyncers"
            SYNC_CLAUDE["mcp::sync_single_server_to_claude"]
            SYNC_GEMINI["mcp::sync_single_server_to_gemini"]
            SYNC_CODEX["mcp::sync_single_server_to_codex"]
            SYNC_OPENCODE["mcp::opencode::sync_single_server_to_opencode"]
            SYNC_MCODE["mcp::mcode::sync_and_commit"]
            SYNC_PI["mcp::pi::sync_and_commit"]
        end
    end

    subgraph "PhysicalStorage"
        SQLITE["cc-switch.db"]
        CLAUDE_JSON["~/.claude.json"]
        GEMINI_JSON["~/.gemini/settings.json"]
        CODEX_TOML["~/.codex/config.toml"]
        OPENCODE_JSON["opencode.json"]
        MCODE_JSON[".minimax/mcp.json"]
    end

    UI_INTENT --> M_SVC
    M_SVC --> DB_OP
    DB_OP --> SQLITE
    M_SVC --> SYNC_APP
    SYNC_APP -->|AppType::Claude| SYNC_CLAUDE
    SYNC_APP -->|AppType::Gemini| SYNC_GEMINI
    SYNC_APP -->|AppType::Codex| SYNC_CODEX
    SYNC_APP -->|AppType::OpenCode| SYNC_OPENCODE
    M_SVC -->|AppType::Mcode| SYNC_MCODE
    M_SVC -->|AppType::Pi| SYNC_PI
    SYNC_CLAUDE --> CLAUDE_JSON
    SYNC_GEMINI --> GEMINI_JSON
    SYNC_CODEX --> CODEX_TOML
    SYNC_OPENCODE --> OPENCODE_JSON
    SYNC_MCODE --> MCODE_JSON
```

Sources: `[src-tauri/src/services/mcp.rs:24-142]`, `[src-tauri/src/database/schema.rs:63-73]()`

---

## Synchronization to Live Configuration Files

### Per-Application File Locations and Formats

Each AI CLI tool expects MCP server definitions in a specific file format and location. CC Switch handles conversion from the unified database format to these specific schemas.

| Application | File Path (Default) | Format | Sync Function |
| :--- | :--- | :--- | :--- |
| Claude | `~/.claude.json` | JSON | `mcp::sync_single_server_to_claude` `[src-tauri/src/services/mcp.rs:185]()` |
| Codex | `~/.codex/config.toml` | TOML | `mcp::sync_single_server_to_codex` `[src-tauri/src/services/mcp.rs:193]()` |
| Gemini | `~/.gemini/settings.json` | JSON | `mcp::sync_single_server_to_gemini` `[src-tauri/src/gemini_mcp.rs:76]()` |
| OpenCode | `opencode.json` | JSON | `mcp::opencode::sync_single_server_to_opencode` `[src-tauri/src/mcp/opencode.rs:185]()` |
| Mcode | `~/.minimax/mcp.json` | JSON | `mcp::mcode::sync_and_commit` `[src-tauri/src/services/mcp.rs:51]()` |
| Pi | `~/.pi/agent/mcp.json` | JSON | `mcp::pi::sync_and_commit` `[src-tauri/src/mcp/pi.rs:192-209]()` |

Sources: `[src-tauri/src/services/mcp.rs:24-189]`, `[src-tauri/src/mcp/pi.rs:192-209]()`

---

## McpService Operations and IPC Commands

The `McpService` provides the business logic for managing servers across the database and live files, exposed through Tauri commands `[src-tauri/src/commands/mcp.rs:194-222]()`.

### IPC Command Mapping

Title: "MCP IPC Command Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        USER_ACTION[""Frontend User Toggle / Edit""]
    end

    subgraph "CodeEntitySpace"
        API_GET["get_mcp_servers"]
        API_UP["upsert_mcp_server"]
        API_TOG["toggle_mcp_app"]
        
        SVC_GET["McpService::get_all_servers"]
        SVC_UP["McpService::upsert_server"]
        SVC_TOG["McpService::toggle_app_locked"]
    end

    subgraph "StorageSpace"
        DB_LAYER["Database Operations"]
    end

    USER_ACTION --> API_UP
    USER_ACTION --> API_TOG
    API_GET --> SVC_GET
    API_UP --> SVC_UP
    API_TOG --> SVC_TOG
    SVC_GET --> DB_LAYER
    SVC_UP --> DB_LAYER
    SVC_TOG --> DB_LAYER
```

Sources: `[src-tauri/src/commands/mcp.rs:194-222]`, `[src-tauri/src/services/mcp.rs:24-142]()`

---

## Migration and Import

### Import from Apps
To facilitate onboarding, the system can scrape existing configurations from CLI tools via import commands `[src-tauri/tests/mcp_commands.rs:80-82]()`.
- **Import Validation**: During import, existing JSON/TOML files are read, parsed, and merged into the unified `mcp_servers` SQLite store `[src-tauri/tests/mcp_commands.rs:60-102]()`.
- **Handling Conflicts**: Conflicting server names are flagged or safely updated according to app-specific rules `[src-tauri/tests/mcp_commands.rs:60-102]()`.

Sources: `[src-tauri/tests/mcp_commands.rs:60-102]`, `[src-tauri/src/services/mcp.rs:24-142]()`

---

# Page: MCP UI Components

# MCP UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/services/mcp_connectivity.rs](src-tauri/src/services/mcp_connectivity.rs)
- [src-tauri/src/services/mcp_connectivity/tests.rs](src-tauri/src/services/mcp_connectivity/tests.rs)
- [src/components/hermes/HermesMemoryPanel.tsx](src/components/hermes/HermesMemoryPanel.tsx)
- [src/components/mcp/McpFormModal.tsx](src/components/mcp/McpFormModal.tsx)
- [src/components/mcp/UnifiedMcpPanel.tsx](src/components/mcp/UnifiedMcpPanel.tsx)
- [src/components/prompts/PiNativePromptResources.tsx](src/components/prompts/PiNativePromptResources.tsx)
- [src/components/prompts/PromptFormPanel.tsx](src/components/prompts/PromptFormPanel.tsx)
- [src/components/sessions/reader/SessionReaderHeader.tsx](src/components/sessions/reader/SessionReaderHeader.tsx)
- [src/components/skills/RepoManagerPanel.tsx](src/components/skills/RepoManagerPanel.tsx)
- [src/hooks/useMcpConnectivity.ts](src/hooks/useMcpConnectivity.ts)
- [src/lib/api/mcp.ts](src/lib/api/mcp.ts)
- [src/tray-panel/TrayPanel.tsx](src/tray-panel/TrayPanel.tsx)
- [tests/components/UnifiedMcpPanel.test.tsx](tests/components/UnifiedMcpPanel.test.tsx)
- [tests/hooks/useMcpConnectivity.test.tsx](tests/hooks/useMcpConnectivity.test.tsx)

</details>



This page documents the React components, hooks, and services providing the user interface and connectivity checks for managing Model Context Protocol (MCP) servers in CC-Switch. These components implement a unified management system where configurations are defined once and selectively enabled across supported AI CLI applications (Claude Code, Codex, Gemini, OpenCode, Hermes, Pi, Kimi Code, MiniMax Code, and DeepSeek Harness) via application-specific flags.

---

## Component Architecture and Data Flow

The MCP UI consists of the central management dashboard (`UnifiedMcpPanel`), the configuration sheet/drawer (`McpFormModal`), and live connectivity probing hooks (`useMcpConnectivity`).

### MCP Component Data Flow (Code Entity Mapping)
This diagram maps abstract architectural concepts to their concrete code entities within the frontend and backend codebase.

```mermaid
graph TB
    AppEntry["App.tsx"] -->|"renders"| UnifiedMcpPanel["UnifiedMcpPanel.tsx"]
    UnifiedMcpPanel -->|"opens drawer for add/edit"| McpFormModal["McpFormModal.tsx"]
    McpFormModal -->|"applies preset config"| McpPresets["mcpPresets.ts"]
    McpFormModal -->|"useUpsertMcpServer"| UseMcp["useMcp.ts"]
    McpFormModal -->|"validateDraft"| McpDraft["mcpDraft.ts"]
    UnifiedMcpPanel -->|"useMcpConnectivity"| UseMcpConnectivity["useMcpConnectivity.ts"]
    UseMcpConnectivity -->|"mcpApi.startConnectivityChecks"| McpApi["lib/api/mcp.ts"]

    subgraph "Frontend Code Space"
        UnifiedMcpPanel
        McpFormModal
        UseMcp
        McpDraft
        UseMcpConnectivity
    end

    subgraph "API & State Space"
        McpApi
        McpPresets
    end
```
Sources: [src/components/mcp/UnifiedMcpPanel.tsx:144-180](), [src/components/mcp/McpFormModal.tsx:127-187](), [src/hooks/useMcpConnectivity.ts:28-130]()

---

## UnifiedMcpPanel: Main Management Hub

The `UnifiedMcpPanel` (`[src/components/mcp/UnifiedMcpPanel.tsx]`) serves as the centralized dashboard for all MCP servers. It utilizes a Single Source of Truth (SSOT) database model where servers are listed regardless of their active state in specific apps.

### Key Features and Implementation
- **App Matrix & Toggles**: Renders an application matrix (`[src/components/mcp/AppMatrix.tsx]()`) displaying app columns and server rows with per-app enablement toggles managed via `useToggleMcpApp` and `useBulkToggleMcpApp` [src/components/mcp/UnifiedMcpPanel.tsx:172-176]().
- **Batch Import**: Supports importing server configurations from application-specific configuration files (`~/.claude.json`, `~/.codex/config.toml`, `~/.gemini/settings.json`, etc.) using `useImportMcpFromApps` [src/components/mcp/UnifiedMcpPanel.tsx:91-110](), [src/components/mcp/UnifiedMcpPanel.tsx:175]().
- **Full-Text Search**: Implements `getMcpSearchText` to filter server entries across IDs, names, descriptions, tags, and command arguments while securely omitting sensitive headers and environment variables [src/components/mcp/UnifiedMcpPanel.tsx:64-88]().
- **Write-Then-Save Apps**: For apps requiring direct file patching before database commit (such as `mcode`, `kimi`, `dsh`, `pi`, `agy`, `omp`), state changes are sequenced through `WRITE_THEN_SAVE_APPS` to maintain consistency [src/components/mcp/UnifiedMcpPanel.tsx:113-120]().

Sources: [src/components/mcp/UnifiedMcpPanel.tsx:64-209]()

---

## McpFormModal: Advanced Configuration & Drawer

The `McpFormModal` (`[src/components/mcp/McpFormModal.tsx]`) is a sheet drawer component used for creating or modifying MCP server definitions. It integrates preset templates and raw configuration editors.

### Form Fields and Validation
- **Multi-Format Support**: Allows toggling between structured form inputs and raw JSON configuration views [src/components/mcp/McpFormModal.tsx:152]().
- **Draft Validation**: Utilizes `validateDraft` from `[src/components/mcp/mcpDraft.ts]()` to perform immediate validation checks, including duplicate name detection (`nameExists`) [src/components/mcp/McpFormModal.tsx:173-180]().
- **Preset Integration**: Selects built-in templates from `[src/config/mcpPresets.ts]()` to auto-populate commands, arguments, and metadata [src/components/mcp/McpFormModal.tsx:213-217]().

### McpFormModal Processing Pipeline
This diagram illustrates the flow from user input to backend upsert persistence.

```mermaid
graph TD
    UserInput["User Input (Form/JSON)"] --> ParseSmart["parseJsonText"]
    ParseSmart --> ValidateDraft["validateDraft"]
    ValidateDraft -->|If valid| UpsertMutation["useUpsertMcpServer"]
    UpsertMutation --> BackendApi["mcpApi.upsertUnifiedServer"]
```
Sources: [src/components/mcp/McpFormModal.tsx:134-180](), [src/hooks/useMcp.ts:1-25]()

---

## MCP Connectivity Checking System

CC-Switch provides on-demand connectivity verification for MCP servers without executing probes during application startup.

### Frontend Hook (`useMcpConnectivity`)
The `useMcpConnectivity` hook (`[src/hooks/useMcpConnectivity.ts]`) manages page-local connection states (`unchecked`, `checking`, `connected`, `authRequired`, `disconnected`) [src/hooks/useMcpConnectivity.ts:6-12]().
- **Manual Triggering**: Probes are executed explicitly on user action (`checkAll`, `checkServer`), avoiding background polling or automatic network requests on page load [src/hooks/useMcpConnectivity.ts:23-27](), [src/hooks/useMcpConnectivity.ts:104-109]().
- **Generation Tracking**: Employs `generationRef` and `runningRef` to discard stale responses when server configurations change mid-check [src/hooks/useMcpConnectivity.ts:31-34](), [src/hooks/useMcpConnectivity.ts:57-64]().

### Backend Service (`mcp_connectivity.rs`)
The Rust backend service (`[src-tauri/src/services/mcp_connectivity.rs]`) executes short-lived handshakes against stdio processes or HTTP/SSE endpoints [src-tauri/src/services/mcp_connectivity.rs:1-35]().
- **Concurrency Control**: Enforces `MAX_CONCURRENT_CHECKS` via a shared semaphore (`CHECK_PERMITS`) and supports batch abortion through `cancel_checks` [src-tauri/src/services/mcp_connectivity.rs:36-41](), [src-tauri/src/services/mcp_connectivity.rs:85-120]().
- **Shell PATH Resolution**: Resolves user shell paths on Unix platforms (`LOGIN_SHELL_PATH`) to ensure npx/uvx process launchers locate binaries correctly [src-tauri/src/services/mcp_connectivity.rs:42-51](), [src-tauri/src/services/mcp_connectivity.rs:156-164]().

Sources: [src/hooks/useMcpConnectivity.ts:1-130](), [src-tauri/src/services/mcp_connectivity.rs:85-131]()

---

## Shared UI Patterns

MCP management components share common design primitives:
- **AppMatrix**: Standardized table cells (`MatrixCell`, `MatrixColumnHeader`) and search bars (`MatrixSearch`) for cross-application feature mapping [src/components/mcp/UnifiedMcpPanel.tsx:50-60]().
- **Form Bits**: Reusable form layout components (`DisclosureButton`, `FieldError`) defined in `[src/components/mcp/formBits.ts]()`.

Sources: [src/components/mcp/UnifiedMcpPanel.tsx:50-60](), [src/components/mcp/McpFormModal.tsx:28-37]()

---

# Page: MCP Presets, Validation and Connectivity

# MCP Presets, Validation and Connectivity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/services/mcp_connectivity.rs](src-tauri/src/services/mcp_connectivity.rs)
- [src-tauri/src/services/mcp_connectivity/tests.rs](src-tauri/src/services/mcp_connectivity/tests.rs)
- [src/components/mcp/UnifiedMcpPanel.tsx](src/components/mcp/UnifiedMcpPanel.tsx)
- [src/hooks/useMcpConnectivity.ts](src/hooks/useMcpConnectivity.ts)
- [src/lib/api/mcp.ts](src/lib/api/mcp.ts)
- [tests/components/UnifiedMcpPanel.test.tsx](tests/components/UnifiedMcpPanel.test.tsx)
- [tests/hooks/useMcpConnectivity.test.tsx](tests/hooks/useMcpConnectivity.test.tsx)

</details>



## Purpose and Scope

This document details the built-in Model Context Protocol (MCP) server presets, validation logic, cross-platform command abstraction, format conversion utilities, and the on-demand connectivity check service in CC Switch. It covers the preset system providing quick-start configurations, structural validation for `stdio`, `http`, and `sse` transports, backend process execution safeguards, and the asynchronous hook architecture that powers runtime connectivity probes.

Sources: [src/config/mcpPresets.ts:1-106](), [src-tauri/src/services/mcp_connectivity.rs:1-140](), [src/hooks/useMcpConnectivity.ts:1-130]()

---

## Built-in MCP Presets and Command Generation

CC Switch includes predefined MCP server presets defined in `mcpPresets` [src/config/mcpPresets.ts:31-92](). These configurations allow users to instantiate standard tools instantly.

```mermaid
graph TB
    subgraph "Natural Language Space"
        direction TB
        PresetDefinitions["Built-in MCP Presets"]
        CommandGeneration["Platform Command Wrapper"]
    end

    subgraph "Code Entity Space"
        direction TB
        McpPresetsFile["mcpPresets<br/>(src/config/mcpPresets.ts)"]
        CreateNpxFn["createNpxCommand()<br/>(src/config/mcpPresets.ts)"]
        McpFormModalComp["McpFormModal<br/>(src/components/mcp/McpFormModal.tsx)"]
    end

    PresetDefinitions --> McpPresetsFile
    CommandGeneration --> CreateNpxFn
    McpPresetsFile --> McpFormModalComp
    CreateNpxFn --> McpFormModalComp
```

Sources: [src/config/mcpPresets.ts:4-104]()

### Platform-Specific Command Generation

The `createNpxCommand` utility resolves execution differences between Windows and Unix-like environments for Node-based tools [src/config/mcpPresets.ts:9-24]().

- **Windows**: Prefixes commands with `cmd /c npx` to execute the `.cmd` shim correctly [src/config/mcpPresets.ts:13-17]().
- **Unix/macOS**: Executes `npx` directly [src/config/mcpPresets.ts:18-22]().

### Individual Preset Specifications

| ID | Name | Tags | Default Command (Unix) |
|----|------|------|------------------------|
| `fetch` | `mcp-server-fetch` | `stdio`, `http`, `web` | `uvx mcp-server-fetch` |
| `time` | `mcp-server-time` | `stdio`, `time`, `utility` | `uvx mcp-server-time` |
| `memory` | `@modelcontextprotocol/server-memory` | `stdio`, `memory`, `graph` | `npx -y @modelcontextprotocol/server-memory` |
| `sequential-thinking` | `@modelcontextprotocol/server-sequential-thinking` | `stdio`, `thinking`, `reasoning` | `npx -y @modelcontextprotocol/server-sequential-thinking` |
| `context7` | `@upstash/context7-mcp` | `stdio`, `docs`, `search` | `npx -y @upstash/context7-mcp` |

Sources: [src/config/mcpPresets.ts:31-92]()

---

## Validation System

Validation occurs via frontend linting rules and backend verification functions that enforce structural compliance prior to database persistence or configuration sync.

### Backend Validation

The Rust backend implements `validate_server_spec` to verify structural constraints for unified MCP server entries [src-tauri/src/mcp/validation.rs:8-51]().

- **Transport Types**: Supports `stdio`, `http`, and `sse`. Omitting the `type` field defaults to `stdio` [src-tauri/src/mcp/validation.rs:16-24]().
- **Required Fields**:
    - `stdio` requires a non-empty `command` field [src-tauri/src/mcp/validation.rs:26-33]().
    - `http` and `sse` require a non-empty `url` field [src-tauri/src/mcp/validation.rs:34-49]().

Sources: [src-tauri/src/mcp/validation.rs:8-51]()

---

## On-Demand Connectivity Check Service

CC Switch features an asynchronous connectivity check service (`src-tauri/src/services/mcp_connectivity.rs`) designed to perform short-lived handshakes on demand. Probes are initiated exclusively by user interaction and never during application startup or via background polling.

```mermaid
graph TB
    subgraph "Natural Language Space"
        direction TB
        UserClick["User Requests Connectivity Probe"]
        BatchManagement["Concurrent Batch Execution & Cancellation"]
        TransportHandling["Transport Probing (stdio, http, sse)"]
    end

    subgraph "Code Entity Space"
        direction TB
        ApiBridge["mcpApi.startConnectivityChecks()<br/>(src/lib/api/mcp.ts)"]
        BackendService["start_checks() / check_server()<br/>(src-tauri/src/services/mcp_connectivity.rs)"]
        ConnectFn["connect()<br/>(src-tauri/src/services/mcp_connectivity.rs)"]
        FrontendHook["useMcpConnectivity()<br/>(src/hooks/useMcpConnectivity.ts)"]
    end

    UserClick --> FrontendHook
    FrontendHook --> ApiBridge
    ApiBridge --> BackendService
    BackendService --> ConnectFn
    ConnectFn --> BackendService
```

Sources: [src-tauri/src/services/mcp_connectivity.rs:1-150](), [src/lib/api/mcp.ts:1-32](), [src/hooks/useMcpConnectivity.ts:1-130]()

### Backend Architecture and Execution Flow

1. **Batch Orchestration**: `start_checks()` generates a unique batch ID, registers an `AbortHandle` in the global `BATCHES` map, and spawns a Tokio asynchronous task [src-tauri/src/services/mcp_connectivity.rs:85-114]().
2. **Concurrency Control**: A static semaphore (`CHECK_PERMITS`) bounds concurrent probes to `MAX_CONCURRENT_CHECKS = 3` to prevent resource starvation during package manager downloads (`npx`, `uvx`) [src-tauri/src/services/mcp_connectivity.rs:36-39, 96-97]().
3. **Timeout Enforcement**: Each server check enforces a strict 30-second timeout (`CHECK_TIMEOUT`) to accommodate cold-start package resolution [src-tauri/src/services/mcp_connectivity.rs:34-35, 126]().
4. **Process Lifecycle Management (`stdio`)**: Spawns configured CLI commands via `Command`, resolving login shell PATH variables on Unix systems [src-tauri/src/services/mcp_connectivity.rs:147-164](). Child processes are wrapped with `KillOnDrop` and process-group termination strategies to ensure sub-processes spawned by `npx` or `uvx` are reaped upon cancellation [src-tauri/src/services/mcp_connectivity.rs:174-177]().
5. **Status Mapping**: Results are categorized into three coarse states:
   - `Connected`: Successful protocol handshake.
   - `AuthRequired`: The endpoint responded with `401 Unauthorized` (e.g., OAuth-protected remote servers needing external credentials) [src-tauri/src/services/mcp_connectivity.rs:53-61, 128]().
   - `Failed`: Connection timeout, process failure, or network error [src-tauri/src/services/mcp_connectivity.rs:60, 129]().

Sources: [src-tauri/src/services/mcp_connectivity.rs:34-180]()

### Frontend Connectivity Hook (`useMcpConnectivity`)

The React hook `useMcpConnectivity` manages state transitions on the MCP management panel [src/hooks/useMcpConnectivity.ts:28-130]().

- **State Model**: Tracks individual server connection states: `unchecked`, `checking`, `connected`, `authRequired`, and `disconnected` [src/hooks/useMcpConnectivity.ts:6-11]().
- **Stale Protection**: Uses generation counters (`generationRef`) and configuration fingerprinting (`configOf`) to invalidate late results when server definitions are modified while a check is running [src/hooks/useMcpConnectivity.ts:31-34, 57-64]().
- **Tauri IPC Bridge**: Communicates with Rust using Tauri `Channel` streaming for incremental progress delivery [src/lib/api/mcp.ts:18-32]().

Sources: [src/hooks/useMcpConnectivity.ts:1-130](), [src/lib/api/mcp.ts:1-32]()

---

## Format Conversion and Application Mapping

CC Switch converts unified MCP configurations into application-specific formats.

### Cross-App Format Differences

| Feature | Unified Format | OpenCode Format | Codex Format | Hermes Format |
|---------|----------------|-----------------|--------------|---------------|
| **Local Type** | `stdio` | `local` | `stdio` (inferred) | `stdio` (has `command`) |
| **Remote Type** | `http` / `sse` | `remote` | `http` / `sse` | `sse` (has `url`) |
| **Command** | `command` + `args` | `command: [cmd, ...args]` | `command` + `args` | `command` + `args` |
| **Environment** | `env` | `environment` | `env` | `env` |
| **Headers** | `headers` | `headers` | `http_headers` / `headers` | `headers` |

Sources: [src-tauri/src/mcp/opencode.rs:7-14](), [src-tauri/src/mcp/codex.rs:85-91](), [src-tauri/src/mcp/hermes.rs:7-15]()

### Transformation Logic

1. **OpenCode Conversion**: Translates `stdio` to `local` and merges `command` and `args` into a unified array [src-tauri/src/mcp/opencode.rs:44-105]().
2. **Codex TOML Mapping**: Handles transport inference via `command` or `url` [src-tauri/src/mcp/codex.rs:45-60]() and maps headers stored under `http_headers` or `headers` to the unified schema [src-tauri/src/mcp/codex.rs:144-160]().
3. **Hermes Conversion**: Preserves extra configuration fields (`timeout`, `connect_timeout`, `tools`, `sampling`, `auth`) on write [src-tauri/src/mcp/hermes.rs:32-40]() and strips them on import [src-tauri/src/mcp/hermes.rs:111-163]().

Sources: [src-tauri/src/mcp/opencode.rs:44-178](), [src-tauri/src/mcp/codex.rs:45-160](), [src-tauri/src/mcp/hermes.rs:32-163]()

---

## Error Handling and Backend Mapping

Technical validation errors from the Rust parser are mapped to structured error variants (`AppError::McpValidation`) [src-tauri/src/mcp/validation.rs:10-49]() and translated into localized UI messages.

| Backend Error Condition | Error Variant / Message Pattern |
|-------------------------|---------------------------------|
| Non-object specification | `AppError::McpValidation("MCP 服务器连接定义必须为 JSON 对象")` [src-tauri/src/mcp/validation.rs:9-13]() |
| Invalid transport type | `AppError::McpValidation("MCP 服务器 type 必须是 'stdio'、'http' 或 'sse'")` [src-tauri/src/mcp/validation.rs:20-24]() |
| Missing stdio command | `AppError::McpValidation("stdio 类型的 MCP 服务器缺少 command 字段")` [src-tauri/src/mcp/validation.rs:26-32]() |
| Missing HTTP/SSE URL | `AppError::McpValidation("http/sse 类型的 MCP 服务器缺少 url 字段")` [src-tauri/src/mcp/validation.rs:34-49]() |

Sources: [src-tauri/src/mcp/validation.rs:8-51]()

---

# Page: MCP Cross-Application Synchronization

# MCP Cross-Application Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user-manual/en/3-extensions/3.1-mcp.md](docs/user-manual/en/3-extensions/3.1-mcp.md)
- [docs/user-manual/ja/3-extensions/3.1-mcp.md](docs/user-manual/ja/3-extensions/3.1-mcp.md)
- [docs/user-manual/zh/3-extensions/3.1-mcp.md](docs/user-manual/zh/3-extensions/3.1-mcp.md)
- [src-tauri/src/mcp/pi.rs](src-tauri/src/mcp/pi.rs)
- [src-tauri/src/services/mcp.rs](src-tauri/src/services/mcp.rs)
- [src-tauri/tests/mcp_commands.rs](src-tauri/tests/mcp_commands.rs)
- [src-tauri/tests/support.rs](src-tauri/tests/support.rs)

</details>



## Purpose and Scope

This document details how CC Switch synchronizes Model Context Protocol (MCP) server configurations across multiple AI CLI applications. The system maintains a single source of truth in SQLite while converting configurations to each application's native format (JSON or TOML) and specific schema requirements for Claude, Codex, Gemini, OpenCode, Grok Build, Hermes, MiniMax Code (`mcode`), and Pi.

Sources: `[src-tauri/src/services/mcp.rs:9-12]`, `[src-tauri/src/mcp/pi.rs:1-10]`

## Synchronization Architecture

CC Switch implements a unified MCP management system where MCP servers are defined once and synchronized to multiple applications based on per-app enablement flags stored in the database. The `McpService` struct in `[src-tauri/src/services/mcp.rs]()` acts as the central coordinator for these operations.

### Code Entity Architecture Diagram

```mermaid
graph TB
    subgraph "Frontend_Layer"
        McpFormModal["McpFormModal"]
        mcpApi["mcpApi.toggleApp<br/>(src/lib/api/mcp.ts)"]
    end
    
    subgraph "SQLite_Database_Space"
        McpServersTable["mcp_servers table"]
        Database["Database<br/>(src-tauri/src/database/dao/mcp.rs)"]
    end
    
    subgraph "Rust_Service_Layer"
        McpService["McpService<br/>(src-tauri/src/services/mcp.rs:10)"]
        UpsertServer["upsert_server<br/>(src-tauri/src/services/mcp.rs:29)"]
        ToggleLogic["toggle_app<br/>(src-tauri/src/services/mcp.rs:121)"]
    end
    
    subgraph "App_Specific_Adapters"
        ClaudeSync["sync_enabled_to_claude<br/>(src-tauri/src/mcp/claude.rs)"]
        PiSync["sync<br/>(src-tauri/src/mcp/pi.rs:160)"]
        McodeSync["sync_and_commit<br/>(src-tauri/src/mcode_config.rs)"]
    end
    
    McpFormModal --> mcpApi
    mcpApi --> ToggleLogic
    ToggleLogic --> McpService
    McpService --> Database
    Database --> McpServersTable
    
    UpsertServer --> ClaudeSync
    UpsertServer --> PiSync
    UpsertServer --> McodeSync
    
    PiSync --> PiFile["~/.pi/agent/mcp.json"]
    McodeSync --> McodeFile["~/.minimax/mcp.json"]
```

Sources: `[src-tauri/src/services/mcp.rs:10-84]`, `[src-tauri/src/mcp/pi.rs:160-169]`, `[src-tauri/tests/mcp_commands.rs:1-40]`

## Per-Application Enablement and State Synchronization

Each MCP server contains an `apps` field (of type `McpApps`) that explicitly defines which CLI tools should receive the configuration `[src-tauri/src/services/mcp.rs:4]`, `[src-tauri/src/app_config.rs]()`.

### Data Structure and Triggers

Synchronization triggers occur through primary workflows managed by `McpService`:
1. **Upsert (`McpService::upsert_server`)**: Compares previous application enablement states (`prev_apps`) against the newly submitted `server.apps` state `[src-tauri/src/services/mcp.rs:30-36]`. If an application was previously enabled but is now disabled, `remove_server_from_app` cleans up the live configuration file `[src-tauri/src/services/mcp.rs:118-136]`.
2. **Atomic Commits and Rollbacks (`sync_and_commit`)**: For apps like Pi and MiniMax Code, file writes and database persistence execute within transactional wrappers. If file serialization fails, the database state rolls back to prevent split-brain conditions `[src-tauri/src/mcp/pi.rs:189-209]`.

Sources: `[src-tauri/src/services/mcp.rs:29-142]`, `[src-tauri/src/mcp/pi.rs:189-209]`, `[src-tauri/tests/mcp_commands.rs:105-149]`

## Format-Specific Conversions and Constraints

CC Switch manages adapter layers to translate unified JSON server specs into app-specific native schemas.

### Pi Application Constraints & Synchronization

Pi implements specific validation rules for MCP servers:
- **Transport Restrictions**: Pi does not support the `sse` transport type and will reject it during validation `[src-tauri/src/mcp/pi.rs:145-151]`.
- **Name Normalization**: Server names are restricted to alphanumeric characters, `_`, and `-`. Names differing only by case or hyphen/underscore collision (e.g., `dev-tools` vs `dev_tools`) are treated as identical within Pi `[src-tauri/src/mcp/pi.rs:79-113]`.
- **Tombstones on Disable**: Toggling off a server in Pi retains user-defined metadata (`timeout`, `exposure`, `auth`) while marking `enabled: false` `[src-tauri/src/mcp/pi.rs:37-52]`.

Sources: `[src-tauri/src/mcp/pi.rs:1-187]`, `[src-tauri/tests/mcp_commands.rs:43-57]`

## Implementation Details & Data Flow

### Sequence Diagram: Transactional Upsert Flow

```mermaid
sequenceDiagram
    participant Svc as McpService<br/>(src-tauri/src/services/mcp.rs:29)
    participant PiMod as Pi Module<br/>(src-tauri/src/mcp/pi.rs:192)
    participant DB as Database<br/>(src-tauri/src/database/mod.rs)
    participant File as ~<br/>(PI_CODING_AGENT_DIR/mcp.json)

    Svc->>PiMod: sync_and_commit(&state.db, id, change, commit_fn)
    PiMod->>PiMod: Check name collisions & validate transport
    PiMod->>File: atomic_write_private(path, updated_json)
    alt File Write Success
        PiMod->>DB: commit_fn() (save_mcp_server)
        DB-->>Svc: Ok(())
    else File Write Failure
        PiMod-->>Svc: Err(AppError)
    end
```

Sources: `[src-tauri/src/services/mcp.rs:96-107]`, `[src-tauri/src/mcp/pi.rs:189-209]`, `[src-tauri/src/config.rs]()`

## Safety, Error Handling, and Validation

- **Directory Existence Checks**: Synchronization routines verify that application home directories exist prior to attempting file writes, avoiding the creation of unintended empty directories `[src-tauri/src/mcp/pi.rs:60-63]`.
- **Atomic File Operations**: Live configuration file writes leverage private atomic writing utilities (`atomic_write_private`) to prevent truncated or malformed JSON/TOML states during disk I/O errors `[src-tauri/src/config.rs:12]`, `[src-tauri/src/mcp/pi.rs:12]`.
- **Conflict Handling**: Import routines report and isolate conflicting server entries (e.g., mismatched command structures or duplicate keys) without halting the entire multi-app scan `[src-tauri/tests/mcp_commands.rs:60-102]`.

Sources: `[src-tauri/src/mcp/pi.rs:60-63]`, `[src-tauri/src/config.rs]`, `[src-tauri/tests/mcp_commands.rs:60-102]`

---

# Page: Skills and Prompts

# Skills and Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/skill.rs](src-tauri/src/commands/skill.rs)
- [src/components/skills/SkillsPage.tsx](src/components/skills/SkillsPage.tsx)
- [src/components/skills/UnifiedSkillsPanel.tsx](src/components/skills/UnifiedSkillsPanel.tsx)
- [tailwind.config.cjs](tailwind.config.cjs)

</details>



## Purpose and Scope

The Skills and Prompts subsystems provide a unified framework for managing, synchronizing, and deploying AI agent skills and system prompts across multiple CLI applications (including Claude, Codex, Gemini, OpenCode, OpenClaw, Hermes, Grok Build, Pi, and MiniMax Code) [src-tauri/src/services/skill.rs:4-5](), [src/lib/api/skills.ts:5-15](). Instead of duplicating configuration across disparate tool directories, CC Switch utilizes a Single Source of Truth (SSOT) architecture for centralized storage in `~/.cc-switch/skills/` and database storage for prompts, deploying them on-demand to live configuration files (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, etc.) [src-tauri/src/services/skill.rs:3-6]().

This page serves as a high-level overview of the skills and prompts subsystems. For detailed technical specifications, refer to the child pages:
- [Skills Discovery and Installation](#6.1) — Document skill installation from GitHub repos, ZIP files, deep links, and repository management
- [Skills SSOT and Lifecycle Management](#6.2) — Explain centralized skills storage in `~/.cc-switch/skills/`, unified skill directory mode, backup, reconciliation, and symlink/copy sync across apps
- [Prompts Management](#6.3) — Document the prompts system: database storage, Markdown editor, activation to live files (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`), Pi native prompt resources, and backfill protection

Sources:
- [src-tauri/src/services/skill.rs:3-6]()
- [src/lib/api/skills.ts:5-15]()

---

## Subsystems Architecture Overview

The architecture bridges the React frontend interface components (`UnifiedSkillsPanel`, `SkillsPage`) with Rust backend execution (`SkillService`, `commands/skill.rs`) and persistent storage (`AppState::db`, `~/.cc-switch/skills/`) [src/components/skills/UnifiedSkillsPanel.tsx:115-122](), [src/components/skills/SkillsPage.tsx:157-167](), [src-tauri/src/services/skill.rs:4-6](), [src-tauri/src/commands/skill.rs:30-34]().

Title: "Skills and Prompts Subsystems Architecture"
```mermaid
graph TB
    subgraph "Frontend Code Space"
        UPS["UnifiedSkillsPanel.tsx"]
        SP["SkillsPage.tsx"]
        HOOKS["useSkills.ts"]
    end

    subgraph "Backend Code Space"
        CMD["commands/skill.rs"]
        SVC["SkillService (services/skill.rs)"]
    end

    subgraph "Persistence & FS Space"
        DB["Database (SQLite)"]
        SSOT["MasterDir (~/.cc-switch/skills/)"]
        APPS["Per-App Dirs (Claude, Codex, Gemini, etc.)"]
    end

    UPS -->|calls| HOOKS
    SP -->|calls| HOOKS
    HOOKS -->|invoke()| CMD
    CMD -->|delegates to| SVC
    SVC -->|reads/writes| DB
    SVC -->|manages files| SSOT
    SVC -->|symlink / copy| APPS
```

Sources:
- [src/components/skills/UnifiedSkillsPanel.tsx:115-122]()
- [src/components/skills/SkillsPage.tsx:157-167]()
- [src-tauri/src/commands/skill.rs:30-34]()
- [src-tauri/src/services/skill.rs:4-6]()

---

## Skills Subsystem Summary

The skills subsystem handles discovery from repositories and `skills.sh`, atomic installation, version updates, multi-app enablement toggles, and synchronization across supported CLI tools [src-tauri/src/services/skill.rs:128-191](), [src/lib/api/skills.ts:137-140]().

For detailed technical guides, see:
- [Skills Discovery and Installation](#6.1)
- [Skills SSOT and Lifecycle Management](#6.2)

Sources:
- [src-tauri/src/services/skill.rs:128-191]()
- [src/lib/api/skills.ts:137-140]()

---

## Prompts Management Summary

The prompts subsystem manages system prompts and guidelines via database persistence, a Markdown editor, and deployment to live activation targets (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`) with backfill protection and Pi native prompt integration [src-tauri/src/services/skill.rs:3-6]().

For detailed implementation details, see [Prompts Management](#6.3).

Sources:
- [src-tauri/src/services/skill.rs:3-6]()

---

# Page: Skills Discovery and Installation

# Skills Discovery and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/skill.rs](src-tauri/src/commands/skill.rs)
- [src/components/skills/SkillsPage.tsx](src/components/skills/SkillsPage.tsx)
- [src/components/skills/UnifiedSkillsPanel.tsx](src/components/skills/UnifiedSkillsPanel.tsx)
- [tailwind.config.cjs](tailwind.config.cjs)

</details>



## Purpose and Scope

This page documents the skills discovery, repository management, and installation subsystem in CC Switch (`v3.10.0+`). Skills are pre-packaged capabilities sourced from GitHub repositories, local ZIP files, public directories (`skills.sh`), or deep links (`ccswitch://`), which extend the execution environments of supported AI CLI tools (Claude Code, Codex, Gemini CLI, OpenCode, OpenClaw, Hermes, Pi, and MiniMax Code). 

This page covers:
- Discovering available skills via GitHub repository scanning and the `skills.sh` API.
- Repository configuration and management using `SkillRepo` [src-tauri/src/services/skill.rs:12-14]() and `SkillService` [src-tauri/src/commands/skill.rs:10-14]().
- The installation pipeline from remote fetch or local archive to the Single Source of Truth (SSOT) filesystem (`~/.cc-switch/skills/`).
- Multi-application deployment synchronization via `SyncMethod` (symlink, copy, or auto) [src-tauri/src/services/skill.rs:10-14]().
- Deep link processing and unmanaged skill scanning.

For details on ongoing lifecycle management, multi-app enablement flags, and state reconciliation across app directories, see [Skills SSOT and Lifecycle Management (7.2)]().

---

## Skills System Architecture

The skills system is structured around an SSOT repository store backed by SQLite persistence and runtime filesystem projections. 

### Architecture and Data Flow

Title: "Skills Discovery and Installation Architecture"
```mermaid
graph TB
    subgraph "Discovery_Domain"
        GH["GitHub_Repositories<br/>SkillRepo"]
        SSH["SkillsSh_Public_API<br/>SkillsShDiscoverableSkill"]
        DiscCmd["discover_available_skills()<br/>src-tauri/src/commands/skill.rs"]
        SearchCmd["search_skills_sh()<br/>src-tauri/src/commands/skill.rs"]
        GH --> DiscCmd
        SSH --> SearchCmd
    end
    
    subgraph "Installation_Domain"
        InstallCmd["install_skill_unified()<br/>src-tauri/src/commands/skill.rs"]
        SvcInstall["SkillService::install()<br/>src-tauri/src/services/skill.rs"]
        SSOT["~/.cc-switch/skills/<br/>SkillStorageLocation::CcSwitch"]
        DB["SQLite_Database<br/>InstalledSkill_struct"]
        
        DiscCmd --> InstallCmd
        SearchCmd --> InstallCmd
        InstallCmd --> SvcInstall
        SvcInstall --> SSOT
        SvcInstall --> DB
    end
    
    subgraph "Deployment_Domain"
        Toggle["toggle_skill_app()<br/>SkillApps_flags"]
        Reconcile["SkillService::resync_all_apps()<br/>SyncMethod_execution"]
        ClaudeSkills["~/.claude/skills/"]
        CodexSkills["~/.codex/skills/"]
        
        DB --> Toggle
        Toggle --> Reconcile
        Reconcile --> ClaudeSkills
        Reconcile --> CodexSkills
    end
```
Sources: [src-tauri/src/commands/skill.rs:1-226](), [src-tauri/src/services/skill.rs:1-14]()

---

## Code Entity Reference

| Component / Symbol | File Location | Role & Description |
|--------------------|---------------|-------------------|
| `SkillService` | [src-tauri/src/commands/skill.rs:10-14]() | Rust backend service coordinating SSOT storage, discovery, installation, and app synchronization. |
| `DiscoverableSkill` | [src-tauri/src/commands/skill.rs:10-14]() | Struct representing a candidate skill found via repository scans. |
| `InstalledSkill` | [src-tauri/src/commands/skill.rs:8]() | Struct/TypeScript interface for persistent installed skill records (`v3.10.0+`). |
| `SkillsPage` | [src/components/skills/SkillsPage.tsx:167-177]() | React component rendering the discovery catalog (repositories and `skills.sh`). |
| `UnifiedSkillsPanel` | [src/components/skills/UnifiedSkillsPanel.tsx:119-124]() | Centralized React management dashboard for installed skills, backups, and app enablement matrix. |

Sources: [src-tauri/src/commands/skill.rs:1-14](), [src/components/skills/SkillsPage.tsx:167-177](), [src/components/skills/UnifiedSkillsPanel.tsx:119-124]()

---

## Skill Discovery Sources

CC Switch discovers installable skills from three primary vectors: **Configured GitHub Repositories**, the **skills.sh Public Directory**, and **Deep Links**.

### GitHub Repository Scanning
The backend maintains a list of default and user-configured repositories via `SkillService` and database query methods [src-tauri/src/commands/skill.rs:145-156](). The `discover_available_skills` Tauri command queries these sources and returns a `SkillDiscoveryResult` containing discovered items and repo-level error diagnostics [src-tauri/src/commands/skill.rs:145-156]().

Sources: [src-tauri/src/commands/skill.rs:145-156]()

### skills.sh Public Directory
Users can query the public `skills.sh` ecosystem directory within `SkillsPage.tsx` [src/components/skills/SkillsPage.tsx:167-177]().
- **IPC Command**: Handled via backend search bridges mapped in [src-tauri/src/commands/skill.rs:1-226]().
- **Frontend Hook**: Manages query parameters, pagination (`SKILLSSH_PAGE_SIZE = 20`) [src/components/skills/SkillsPage.tsx:63](), and placeholder result caching.

Sources: [src/components/skills/SkillsPage.tsx:63](), [src/components/skills/SkillsPage.tsx:167-177](), [src-tauri/src/commands/skill.rs:1-226]()

### Deep Link Discovery
External URLs using the `ccswitch://` protocol allow one-click skill and provider imports, processed via application event listeners and command parsers.

Sources: [src-tauri/src/commands/skill.rs:1-226]()

---

## Installation Process

### Unified Installation Workflow
When a user installs a skill from the discovery catalog, the frontend invokes `install_skill_unified` [src-tauri/src/commands/skill.rs:59-72]().

Title: "Unified Skill Installation Sequence"
```mermaid
sequenceDiagram
    participant UI as "SkillsPage.tsx"
    participant Cmd as "install_skill_unified()"
    participant Svc as "SkillService::install()"
    participant SSOT as "~/.cc-switch/skills/"
    participant DB as "Database"

    UI->>Cmd: invoke("install_skill_unified", { skill, currentApp })
    Cmd->>Svc: service.install(db, skill, app_type)
    Svc->>Svc: Download_zipball & extract directory
    Svc->>SSOT: Write unpacked skill to SSOT
    Svc->>DB: Save InstalledSkill record
    Svc->>Svc: reconcile_skills(db)
    Svc-->>Cmd: InstalledSkill result
    Cmd-->>UI: Success notification & query cache update
```
Sources: [src-tauri/src/commands/skill.rs:59-72](), [src/components/skills/SkillsPage.tsx:1-50]()

### Local and Unmanaged Installation
- **ZIP Installation**: Users can import local archives via `useInstallSkillsFromZip` [src/components/skills/UnifiedSkillsPanel.tsx:41](), handling collision detection and skipping reports.
- **Unmanaged Scan**: `scan_unmanaged_skills` discovers orphan skill directories existing within application directories that lack corresponding database entries, enabling quick import into the SSOT [src-tauri/src/commands/skill.rs:117-125]().

Sources: [src-tauri/src/commands/skill.rs:117-125](), [src/components/skills/UnifiedSkillsPanel.tsx:41]()

---

## Deployment and Synchronization

### Single Source of Truth (SSOT) and Storage Location
All installed skill files reside in a centralized directory governed by `SkillStorageLocation` [src-tauri/src/commands/skill.rs:218-223]() inside `~/.cc-switch/skills/` or unified agent directories.

### Synchronization Methods
When enabled for specific apps, skills are projected onto target application directories using synchronization methods (symlink, copy, or auto) as managed by `resync_skills_to_apps` [src-tauri/src/commands/skill.rs:193-200]().

Sources: [src-tauri/src/commands/skill.rs:193-223]()

---

## UI Components

### SkillsPage Discovery Catalog
`SkillsPage.tsx` provides a tabbed interface allowing users to switch between repository presets and `skills.sh` search results [src/components/skills/SkillsPage.tsx:167-177](). It includes virtualized list rendering via `useVirtualizer` (`ROW_HEIGHT = 56`) for high performance when rendering hundreds of discoverable skills [src/components/skills/SkillsPage.tsx:51-52]().

### Unified Skills Panel
`UnifiedSkillsPanel.tsx` serves as the primary matrix dashboard for managing installed skills across all active AI applications [src/components/skills/UnifiedSkillsPanel.tsx:119-124](). It integrates status filtering, search indexing, bulk toggles, and backup management.

Sources: [src/components/skills/SkillsPage.tsx:51-52](), [src/components/skills/SkillsPage.tsx:167-177](), [src/components/skills/UnifiedSkillsPanel.tsx:119-124]()

---

## Update and Migration

### Update Mechanism
The `check_skill_updates` command evaluates installed skills against remote repository HEAD commits [src-tauri/src/commands/skill.rs:179-188](). Detected updates can be applied individually via `update_skill` [src-tauri/src/commands/skill.rs:204-214]().

### Storage Migration
Users can migrate their active SSOT layout between CC Switch storage and unified agent directories using `migrate_skill_storage` [src-tauri/src/commands/skill.rs:217-223]().

Sources: [src-tauri/src/commands/skill.rs:179-188](), [src-tauri/src/commands/skill.rs:204-223]()

---

# Page: Skills SSOT and Lifecycle Management

# Skills SSOT and Lifecycle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/skill.rs](src-tauri/src/commands/skill.rs)
- [src-tauri/src/settings.rs](src-tauri/src/settings.rs)
- [src/i18n/locales/en.json](src/i18n/locales/en.json)
- [src/i18n/locales/ja.json](src/i18n/locales/ja.json)
- [src/i18n/locales/zh-TW.json](src/i18n/locales/zh-TW.json)
- [src/i18n/locales/zh.json](src/i18n/locales/zh.json)
- [src/types.ts](src/types.ts)

</details>



## Purpose and Scope

This page details the Single Source of Truth (SSOT) architecture for AI assistant skills within CC Switch. It covers centralized physical file storage in `~/.cc-switch/skills/`, the SQLite database schema (`skills` table), multi-application synchronization mechanisms (`SkillApps`), the `SyncMethod` strategy (symlink versus copy), reconciliation of unmanaged skills, and the backup/restoration lifecycle.

Sources: [src-tauri/src/services/skill.rs:1-7](), [src-tauri/src/database/schema.rs:85-110]()

---

## SSOT Storage Architecture

CC Switch centralizes all installed skills into a single directory on the filesystem (`~/.cc-switch/skills/`), which serves as the physical Single Source of Truth (SSOT). Metadata, enablement status, and version hashes are maintained relational-style in the SQLite `skills` table defined in `src-tauri/src/database/schema.rs:85-110`.

Diagram: SSOT Storage Architecture bridging SQLite metadata entities with filesystem directories.
```mermaid
graph TB
    subgraph DBSpace["Database Entity Space"]
        A["Database::init()"] --> B["skills Table<br/>src-tauri/src/database/schema.rs"]
    end
    subgraph FileSpace["Filesystem SSOT Space"]
        C["SkillStorageLocation::CcSwitch<br/>~/.cc-switch/skills/"] --> D["SkillFolder<br/>SKILL.md"]
    end
    B -->|"Tracks record ID & app flags"| D
```
*Figure 1: SSOT Storage Architecture bridging SQLite metadata entities with filesystem directories.*

The database schema defines unique identification through `id` (primary key), a relative `directory` path within the SSOT root, repository metadata (`repo_owner`, `repo_name`, `repo_branch`), content hashes (`content_hash`), and per-app boolean flags (`enabled_claude`, `enabled_codex`, `enabled_gemini`, `enabled_grokbuild`, `enabled_opencode`, `enabled_mcode`, `enabled_hermes`) [src-tauri/src/database/schema.rs:87-106]().

Sources: [src-tauri/src/database/schema.rs:85-110](), [src-tauri/src/services/skill.rs:64-73]()

---

## Multi-Application Sync and Enablement

Skills can be enabled or disabled independently across multiple AI CLI tools and agents. This is represented by the `SkillApps` structure in both backend and frontend layers [src-tauri/src/services/skill.rs:18](), [src/lib/api/skills.ts:18-29]().

```typescript
export interface SkillApps {
  claude: boolean;
  "claude-desktop"?: boolean;
  codex: boolean;
  gemini: boolean;
  grokbuild?: boolean;
  opencode: boolean;
  openclaw: boolean;
  hermes: boolean;
  pi: boolean;
  mcode?: boolean;
}
```
*Source: [src/lib/api/skills.ts:18-29]()*

The synchronization engine projects files from the SSOT directory into each application's local `skills/` folder based on the selected `SyncMethod` [src-tauri/src/services/skill.rs:51-62]():
- `SyncMethod::Auto`: Automatically attempts a symbolic link (`symlink`), falling back to a full file copy (`copy`) if symbolic linking fails [src-tauri/src/services/skill.rs:54-57]().
- `SyncMethod::Symlink`: Creates a direct symbolic link to the SSOT folder to conserve disk space [src-tauri/src/services/skill.rs:58-59]().
- `SyncMethod::Copy`: Performs physical directory copying for isolated compatibility [src-tauri/src/services/skill.rs:60-61]().

Sources: [src-tauri/src/services/skill.rs:51-62](), [src/lib/api/skills.ts:18-29]()

---

## Skill Lifecycle Operations

Lifecycle transitions are driven by Tauri commands that coordinate database mutations with filesystem operations in `src-tauri/src/services/skill.rs` and `src-tauri/src/commands/skill.rs`.

Diagram: Code Entity Flow for Skill Installation and Sync Operations.
```mermaid
graph LR
    subgraph FrontendSpace["Frontend Hook Space"]
        E["useInstallSkill / useToggleSkillApp"] --> F["install_skill_unified / toggle_skill_app"]
    end
    subgraph BackendSpace["Backend Service Space"]
        F --> G["SkillService"]
        G -->|"Download/Extract"| H["~/.cc-switch/skills/"]
        G -->|"Persist Meta"| I["skills Table"]
        G -->|"Sync State"| J["App Target Directory<br/>SyncMethod::Auto/Symlink/Copy"]
    end
```
*Figure 2: Code Entity Flow for Skill Installation and Sync Operations.*

Key operations include:
- **Installation (`install_skill_unified`)**: Downloads a skill from a GitHub repository or ZIP archive, extracts it into the SSOT folder, and inserts the record into the database [src-tauri/src/commands/skill.rs:59-72]().
- **Toggling (`toggle_skill_app`)**: Updates the corresponding `enabled_*` column in the database and creates or removes the symlink/copy inside the target application's directory [src-tauri/src/commands/skill.rs:102-114]().
- **Uninstallation (`uninstall_skill_unified`)**: Automatically creates an archive backup in `~/.cc-switch/skill-backups/`, removes the database entry, and purges the SSOT directory [src-tauri/src/commands/skill.rs:76-84]().

Sources: [src-tauri/src/commands/skill.rs:33-114](), [src-tauri/src/services/skill.rs:51-73]()

---

## Reconciliation and Unmanaged Skills

When skills exist inside target application directories without a corresponding entry in the CC Switch SQLite database, the system performs reconciliation via `scan_unmanaged_skills` [src-tauri/src/commands/skill.rs:118-125]().

The frontend presents unmanaged skills to the user through `UnifiedSkillsPanel.tsx` [src/components/skills/UnifiedSkillsPanel.tsx:183-184](). When importing, the user supplies an `ImportSkillSelection` struct detailing which application contexts should adopt the skill:

```typescript
export interface ImportSkillSelection {
  directory: string;
  apps: SkillApps;
}
```
*Source: [src/lib/api/skills.ts:82-85]()*

The backend processes this via `import_skills_from_apps`, moving the files safely into the SSOT directory and recording ownership metadata in the database [src-tauri/src/commands/skill.rs:128-137]().

Sources: [src-tauri/src/commands/skill.rs:118-137](), [src/lib/api/skills.ts:72-85](), [src/components/skills/UnifiedSkillsPanel.tsx:183-184]()

---

## Backup and Recovery Mechanics

To protect against accidental data loss during uninstallation or storage path migrations, the backup system captures full snapshots of skill files and configurations.

The backup entry structure exposed to the frontend includes:
```typescript
export interface SkillBackupEntry {
  backupId: string;
  backupPath: string;
  createdAt: number;
  skill: InstalledSkill;
}
```
*Source: [src/lib/api/skills.ts:53-58]()*

Backups are retrieved via `useSkillBackups` [src/hooks/useSkills.ts:37-43]() and can be restored using `restore_skill_backup`, which re-extracts the stored payload back into the SSOT folder and re-synchronizes the active application bindings [src-tauri/src/commands/skill.rs:87-98]().

Sources: [src-tauri/src/commands/skill.rs:43-98](), [src/lib/api/skills.ts:53-58](), [src/hooks/useSkills.ts:37-43]()

---

# Page: Prompts Management

# Prompts Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/hermes/HermesMemoryPanel.tsx](src/components/hermes/HermesMemoryPanel.tsx)
- [src/components/mcp/McpFormModal.tsx](src/components/mcp/McpFormModal.tsx)
- [src/components/prompts/PiNativePromptResources.tsx](src/components/prompts/PiNativePromptResources.tsx)
- [src/components/prompts/PromptFormPanel.tsx](src/components/prompts/PromptFormPanel.tsx)
- [src/components/sessions/reader/SessionReaderHeader.tsx](src/components/sessions/reader/SessionReaderHeader.tsx)
- [src/components/skills/RepoManagerPanel.tsx](src/components/skills/RepoManagerPanel.tsx)
- [src/tray-panel/TrayPanel.tsx](src/tray-panel/TrayPanel.tsx)

</details>



The Prompts Management system provides centralized management of system instructions (prompts) across Claude Code, Codex, Gemini, OpenCode, OpenClaw, Hermes, Grok Build, Pi, and MCode CLI applications. It enables users to create, switch, and synchronize multiple prompt presets while preserving manual edits through intelligent backfill mechanisms and file synchronization.

**Scope**: This document covers database storage, preset management, Markdown editing, application-specific file mappings, activation logic, and bidirectional synchronization with live configuration files.

---

## System Overview & File Mapping

The Prompts system operates on a **Single Source of Truth (SSOT)** architecture where all prompt templates are stored in the SQLite database and synchronized bidirectionally with application-specific Markdown files. Claude Desktop is explicitly unsupported for prompts [src-tauri/src/prompt_files.rs:21-28]().

### Prompt File Mapping Table
| Application | File Name | Target Directory Resolution |
|-------------|-----------|-----------------------------|
| **Claude Code** | `CLAUDE.md` | `~/.claude` (with fallback) [src-tauri/src/prompt_files.rs:31]() |
| **Codex** | `AGENTS.md` | `~/.codex` (with fallback) [src-tauri/src/prompt_files.rs:32]() |
| **Gemini** | `GEMINI.md` | `~/.gemini` [src-tauri/src/prompt_files.rs:33]() |
| **OpenCode** | `AGENTS.md` | `~/.opencode` [src-tauri/src/prompt_files.rs:35]() |
| **OpenClaw** | `AGENTS.md` | `~/.openclaw` [src-tauri/src/prompt_files.rs:36]() |
| **Hermes** | `SOUL.md` | `~/.hermes` [src-tauri/src/prompt_files.rs:37]() |
| **Grok Build** | `AGENTS.md` | `~/.grok` [src-tauri/src/prompt_files.rs:34]() |
| **Pi** | `AGENTS.md` | `~/.pi-agent` [src-tauri/src/prompt_files.rs:38]() |
| **MCode** | `AGENTS.md` | MCode data directory [src-tauri/src/prompt_files.rs:39]() |

Sources: [src-tauri/src/prompt_files.rs:21-54]()

---

## Architecture & Data Flow Diagrams

### Prompts System Architecture (Code Entity Space)

```mermaid
graph TB
    subgraph Frontend ["Frontend (React/TypeScript)"]
        PromptPanel["PromptPanel.tsx"]
        PiPromptPanel["PiPromptPanel.tsx"]
        PromptFormPanel["PromptFormPanel.tsx"]
        UsePromptActions["usePromptActions.ts"]
    end
    
    subgraph TauriLayer ["Tauri IPC Commands (Rust)"]
        GetPromptsCmd["get_prompts"]
        UpsertPromptCmd["upsert_prompt"]
        EnablePromptCmd["enable_prompt"]
        DeletePromptCmd["delete_prompt"]
    end
    
    subgraph Backend ["Backend Services (Rust)"]
        PromptService["PromptService"]
        PromptFiles["prompt_file_path()"]
        ValidateContent["validate_prompt_content()"]
        Database["AppState::db (SQLite)"]
    end
    
    subgraph Filesystem ["Live Filesystem"]
        ClaudeMd["CLAUDE.md"]
        AgentsMd["AGENTS.md"]
        SoulMd["SOUL.md"]
    end
    
    PromptPanel --> UsePromptActions
    PiPromptPanel --> UsePromptActions
    PromptPanel --> PromptFormPanel
    UsePromptActions --> GetPromptsCmd
    UsePromptActions --> UpsertPromptCmd
    
    UpsertPromptCmd --> PromptService
    EnablePromptCmd --> PromptService
    GetPromptsCmd --> PromptService
    DeletePromptCmd --> PromptService
    
    PromptService --> ValidateContent
    PromptService --> Database
    PromptService --> PromptFiles
    
    PromptFiles -.-> ClaudeMd
    PromptFiles -.-> AgentsMd
    PromptFiles -.-> SoulMd
```

Sources: [src-tauri/src/services/prompt.rs:20-85](), [src/components/prompts/PromptPanel.tsx:37-70](), [src-tauri/src/commands/prompt.rs:15-54](), [src-tauri/src/prompt_files.rs:11-54]()

### Prompt Synchronization Data Flow

```mermaid
sequenceDiagram
    participant UI as "PromptFormPanel.tsx"
    participant Cmd as "commands/prompt.rs"
    participant Svc as "PromptService"
    participant DB as "AppState::db"
    participant FS as "prompt_files.rs"

    UI->>Cmd: upsert_prompt(app, id, prompt)
    Cmd->>Svc: PromptService::upsert_prompt(state, app, id, prompt)
    Svc->>Svc: validate_prompt_content(app, &prompt.content)
    Svc->>DB: state.db.save_prompt(app.as_str(), &prompt)
    alt prompt.enabled == true
        Svc->>FS: prompt_file_path(&app)
        Svc->>FS: write_text_file(&target_path, &prompt.content)
    end
    Svc-->>Cmd: Result::Ok(())
    Cmd-->>UI: Success response
```

Sources: [src-tauri/src/services/prompt.rs:87-123](), [src-tauri/src/commands/prompt.rs:25-33](), [src-tauri/src/prompt_files.rs:11-54]()

---

## Data Model

### Prompt Structure
The `Prompt` entity defines a prompt preset within SQLite and TypeScript client definitions.

```rust
pub struct Prompt {
    pub id: String,
    pub name: String,
    pub description: Option<String>,
    pub content: String,
    pub enabled: bool,
    pub created_at: Option<i64>,
    pub updated_at: Option<i64>,
}
```

Sources: [src-tauri/src/services/prompt.rs:7-10](), [src/lib/api/index.ts]()

---

## Backend Services & Validation

### PromptService Logic
`PromptService` coordinates database persistence, validation rules, and live file projections.

#### 1. Content Validation & MCode Limit
Before saving or updating, `validate_prompt_content` ensures limits are respected. Specifically, `AppType::Mcode` enforces a strict 32 KiB UTF-8 byte limit on global instructions [src-tauri/src/prompt_files.rs:11-18]().

#### 2. Upsert and Sync Behavior
When `upsert_prompt` executes, if the prompt is flagged as `enabled`, its body is immediately committed to disk using `write_text_file` [src-tauri/src/services/prompt.rs:112-114](). If an active prompt is disabled and no other prompts remain enabled, the live file is cleared to prevent dangling configurations [src-tauri/src/services/prompt.rs:105-120]().

#### 3. Activation and Backfill Protection
The `enable_prompt` function implements safeguards against accidental data loss when external edits occur:
1. Checks the target live file path via `prompt_file_path` [src-tauri/src/prompt_files.rs:21]().
2. Reads the existing live file content if present [src-tauri/src/services/prompt.rs:159-162]().
3. Backfills external modifications into the currently enabled prompt or generates a backup record if no prompt was active [src-tauri/src/services/prompt.rs:163-181]().

Sources: [src-tauri/src/services/prompt.rs:54-181](), [src-tauri/src/prompt_files.rs:11-18]()

---

## Frontend Implementation

### Prompt UI Components
The frontend provides a rich management workspace through several key components:
- **`PromptPanel`**: Standard manager supporting searching, filtering, and CRUD operations [src/components/prompts/PromptPanel.tsx:37-70]().
- **`PiPromptPanel`**: Specialized multi-tab interface for Pi CLI featuring global prompts, system prompt files, and templates [src/components/prompts/PiPromptPanel.tsx:54-100]().
- **`PromptFormPanel`**: Full-screen editing drawer providing character/byte counting, validation feedback, and descriptive hints [src/components/prompts/PromptFormPanel.tsx:53-174]().
- **`PiNativePromptResources`**: Specialized resource editor for Pi instruction files such as `APPEND_SYSTEM.md` and `SYSTEM.md` [src/components/prompts/PiNativePromptResources.tsx:142-208]().

Sources: [src/components/prompts/PromptPanel.tsx:1-70](), [src/components/prompts/PiPromptPanel.tsx:37-100](), [src/components/prompts/PromptFormPanel.tsx:53-174](), [src/components/prompts/PiNativePromptResources.tsx:142-208]()

---

## Summary of Operations

| Operation / Feature | Implementation Handler | File Reference |
|---------------------|------------------------|----------------|
| **Get Prompts** | `PromptService::get_prompts` | [src-tauri/src/services/prompt.rs:55-85]() |
| **Upsert & Sync** | `PromptService::upsert_prompt` | [src-tauri/src/services/prompt.rs:87-123]() |
| **Enable & Backfill** | `PromptService::enable_prompt` | [src-tauri/src/services/prompt.rs:150-181]() |
| **File Path Resolution** | `prompt_file_path` | [src-tauri/src/prompt_files.rs:21-54]() |
| **MCode Size Restriction** | `validate_prompt_content` | [src-tauri/src/prompt_files.rs:11-18]() |
| **Frontend Form Drawer** | `PromptFormPanel` | [src/components/prompts/PromptFormPanel.tsx:53-174]() |
| **Pi Native Resources** | `PiInstructionFileEditor` | [src/components/prompts/PiNativePromptResources.tsx:142-208]() |

Sources: [src-tauri/src/services/prompt.rs:55-181](), [src-tauri/src/prompt_files.rs:11-54](), [src/components/prompts/PromptFormPanel.tsx:53-174](), [src/components/prompts/PiNativePromptResources.tsx:142-208]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/misc.rs](src-tauri/src/commands/misc.rs)
- [src-tauri/src/dsh_config.rs](src-tauri/src/dsh_config.rs)
- [src-tauri/src/settings.rs](src-tauri/src/settings.rs)
- [src-tauri/tests/dsh_commands.rs](src-tauri/tests/dsh_commands.rs)
- [src/components/settings/DirectorySettings.tsx](src/components/settings/DirectorySettings.tsx)
- [src/components/settings/sections/AppConfigSection.tsx](src/components/settings/sections/AppConfigSection.tsx)
- [src/hooks/useDirectorySettings.ts](src/hooks/useDirectorySettings.ts)
- [src/hooks/useSettings.ts](src/hooks/useSettings.ts)
- [src/i18n/locales/en.json](src/i18n/locales/en.json)
- [src/i18n/locales/ja.json](src/i18n/locales/ja.json)
- [src/i18n/locales/zh-TW.json](src/i18n/locales/zh-TW.json)
- [src/i18n/locales/zh.json](src/i18n/locales/zh.json)
- [src/types.ts](src/types.ts)

</details>



Purpose: Overview of the configuration system: device settings vs. syncable data, settings structure, and management utilities. Links to child pages.

This page provides an overview of CC Switch's configuration management system, separating device-level preferences from syncable user data, managing path overrides, and orchestrating synchronization across local files and cloud storage.

For specific configuration management features and deep technical details, see the child pages below:
- [Settings System](#7.1) — Detail the `SettingsPage` UI, auto-save vs. manual save behavior, window/theme settings, and restart requirements.
- [Configuration Directory Overrides](#7.2) — Explain directory override functionality for Claude, Codex, Gemini, Grok Build, Pi, and app config directories.
- [Import and Export](#7.3) — Document data export to JSON/SQL, import from live configs, and provider/MCP/skill import workflows.
- [Data Migration](#7.4) — Explain migration from `config.json` to SQLite database, schema versioning, and legacy format handling.
- [Live Configuration Synchronization](#7.5) — Detail the dual-way sync between database and live config files, atomic writes, and backfill during provider switching.
- [Cloud Synchronization](#7.6) — Document WebDAV and S3-compatible auto-sync, protocol versioning, conflict resolution, and manifest-based sync.
- [Project Profiles](#7.7) — Document the project profile system for snapshotting configurations per scope.

---

## Configuration Architecture Overview

CC Switch maintains a clear separation between device-specific settings and syncable operational data to support cross-device cloud synchronization without overwriting local machine configurations.

| Category | Storage Entity | Syncable | Examples |
|----------|                |----------|----------|
| **Syncable Data** | SQLite Database (`cc-switch.db`) | Yes | Providers (`providers`), MCP servers (`mcp_servers`), prompts, skills (`installed_skills`) |
| **Device Settings** | JSON File (`settings.json`) | No | Language, window behavior, directory overrides (`claudeConfigDir`), WebDAV credentials |

The SQLite database acts as the Single Source of Truth (SSOT) for operational records, while `settings.json` stores local Tauri environment preferences managed via `src-tauri/src/settings.rs` and frontend hooks like `useSettings()` [src/hooks/useSettings.ts:81-124]().

### Storage Hierarchy & Code Entity Mapping

```mermaid
graph TB
    subgraph "Code Entity Space: Backend & Frontend Store"
        SettingsRs["src-tauri/src/settings.rs<br/>(AppSettings struct)"]
        Database["cc-switch.db<br/>(SQLite SSOT)"]
        UseSettings["src/hooks/useSettings.ts<br/>(useSettings hook)"]
        UseDir["src/hooks/useDirectorySettings.ts<br/>(useDirectorySettings)"]
    end

    subgraph "Natural Language Space: File System Storage"
        HomeDir["User Home Directory (~/)"]
        SettingsFile["~/.cc-switch/settings.json"]
        AppConfigDir["~/.cc-switch/ (appConfigDir)"]
        ToolConfigs["Tool Configs (~/.claude, ~/.codex, etc.)"]
    end

    HomeDir --> SettingsFile
    HomeDir --> AppConfigDir
    HomeDir --> ToolConfigs
    
    SettingsRs -->|Persists| SettingsFile
    Database -->|SSOT for| ToolConfigs
    UseSettings -->|Orchestrates| SettingsRs
    UseDir -->|Resolves Paths| ToolConfigs
```
**Diagram: Configuration Architecture and Code Association**

Sources: [src-tauri/src/settings.rs:1-10](), [src/hooks/useSettings.ts:81-124](), [src/hooks/useDirectorySettings.ts:140-186]()

---

## Child Page Overviews

### 7.1 Settings System
The settings interface is driven by `SettingsPage` components and hooks such as `useSettingsForm()` [src/hooks/useSettings.ts:87-96]() and `useSettingsMetadata()` [src/hooks/useSettings.ts:117-124](). It supports auto-saving for general preferences and manual confirmation for actions requiring app restarts or directory relocations.
- For details, see [Settings System](#7.1).

Sources: [src/hooks/useSettings.ts:87-124]()

### 7.2 Configuration Directory Overrides
CC Switch allows overriding default paths for managed AI CLI tools (`claudeConfigDir`, `codexConfigDir`, `geminiConfigDir`, etc.). Path resolution is managed by `useDirectorySettings()` [src/hooks/useDirectorySettings.ts:140-186]() and Tauri backend helpers in `src-tauri/src/settings.rs` [src-tauri/src/settings.rs:1-10]().
- For details, see [Configuration Directory Overrides](#7.2).

Sources: [src/hooks/useDirectorySettings.ts:140-186](), [src-tauri/src/settings.rs:1-10]()

### 7.3 Import and Export
Users can export core configuration data to JSON or SQL archives, import live configurations from external tool paths, and bulk-load provider presets, MCP servers, or custom skills.
- For details, see [Import and Export](#7.3).

Sources: [src/hooks/useSettings.ts:81-124]()

### 7.4 Data Migration
CC Switch includes robust schema migration utilities that upgrade legacy JSON configurations (e.g., legacy `config.json`) into the SQLite SSOT structure with backward-compatibility handling.
- For details, see [Data Migration](#7.4).

Sources: [src-tauri/src/settings.rs:1-10]()

### 7.5 Live Configuration Synchronization
Bidirectional synchronization ensures changes in the SQLite database are accurately written out to live configuration files (JSON, TOML, `.env`, dotenv) using atomic writes, patch engines, and backfill protections.
- For details, see [Live Configuration Synchronization](#7.5).

Sources: [src-tauri/src/settings.rs:1-10]()

### 7.6 Cloud Synchronization
Automatic synchronization supports WebDAV and S3-compatible remote storage. It handles conflict resolution, protocol versioning, and manifest-based sync states to keep multi-device environments consistent.
- For details, see [Cloud Synchronization](#7.6).

Sources: [src-tauri/src/settings.rs:1-10]()

### 7.7 Project Profiles
Project profiles permit snapshotting provider, MCP server, skill, and prompt configurations per project directory scope. The `ProfileSwitcher` UI allows switching scopes with dedicated apply semantics.
- For details, see [Project Profiles](#7.7).

Sources: [src/hooks/useSettings.ts:81-124]()

---

## Configuration Write Pipeline

```mermaid
graph LR
    subgraph "Frontend Code Space"
        UseSettings["useSettings()<br/>src/hooks/useSettings.ts"]
        AutoSave["autoSaveSettings()<br/>src/hooks/useSettings.ts"]
    end

    subgraph "IPC Bridge Code Space"
        SaveCmd["save_settings<br/>src-tauri/src/commands/settings.rs"]
    end

    subgraph "Backend Persistence Code Space"
        SettingsStore["settings::save_settings()<br/>src-tauri/src/settings.rs"]
        SettingsJson["settings.json"]
    end

    UseSettings -->|Calls| AutoSave
    AutoSave -->|Invokes IPC| SaveCmd
    SaveCmd -->|Writes| SettingsStore
    SettingsStore -->|Persists| SettingsJson
```
**Diagram: Configuration Write Pipeline and Code Entities**

Sources: [src/hooks/useSettings.ts:205-216](), [src-tauri/src/settings.rs:1-10]()

---

## Summary Table of Configuration Modules

| Module / Hook | Primary Code Entity | Role & Responsibility |
|---------------|---------------------|------------------------|
| **Settings Hook** | `useSettings()` [src/hooks/useSettings.ts:81-124]() | Combines form state, directory overrides, and metadata management. |
| **Directory Hook** | `useDirectorySettings()` [src/hooks/useDirectorySettings.ts:140-186]() | Resolves paths, handles directory browsing dialogs, and defaults. |
| **Backend Store** | `src-tauri/src/settings.rs` [src-tauri/src/settings.rs:1-10]() | Manages app settings structures, defaults, and local file I/O. |

Sources: [src/hooks/useSettings.ts:81-124](), [src/hooks/useDirectorySettings.ts:140-186](), [src-tauri/src/settings.rs:1-10]()

---

# Page: Settings System

# Settings System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/custom_icon.rs](src-tauri/src/commands/custom_icon.rs)
- [src-tauri/src/commands/deeplink.rs](src-tauri/src/commands/deeplink.rs)
- [src-tauri/src/commands/global_proxy.rs](src-tauri/src/commands/global_proxy.rs)
- [src-tauri/src/commands/hermes.rs](src-tauri/src/commands/hermes.rs)
- [src-tauri/src/commands/import_export.rs](src-tauri/src/commands/import_export.rs)
- [src-tauri/src/settings.rs](src-tauri/src/settings.rs)
- [src/i18n/locales/en.json](src/i18n/locales/en.json)
- [src/i18n/locales/ja.json](src/i18n/locales/ja.json)
- [src/i18n/locales/zh-TW.json](src/i18n/locales/zh-TW.json)
- [src/i18n/locales/zh.json](src/i18n/locales/zh.json)
- [src/types.ts](src/types.ts)

</details>



## Purpose and Scope
The Settings System manages device-specific application preferences stored in local configuration locations. It coordinates UI preferences, configuration directory overrides, theme selections, window management, and global outbound proxy configuration [src-tauri/src/settings.rs:181-256](). Unlike provider configurations and MCP servers (which use SQLite for cloud synchronization), settings remain explicitly device-local to accommodate varying filesystem layouts across machines [src-tauri/src/settings.rs:181-182]().

Sources: [src-tauri/src/settings.rs:181-256]()

---

## Settings Architecture Overview
The settings architecture bridges React frontend state management (`useSettings`, `useSettingsForm`) to Tauri IPC commands (`get_settings`, `save_settings`) which access a thread-safe Rust backend store (`SETTINGS_STORE`).

Title: Settings Architecture Flow
```mermaid
graph TB
    subgraph "Frontend Code Space"
        SP["SettingsPage.tsx"] --> US["useSettings() <br/>src/hooks/useSettings.ts"]
        US --> USF["useSettingsForm.ts"]
        US --> SA["settingsApi <br/>src/lib/api/settings.ts"]
    end
    
    subgraph "Tauri IPC Bridge"
        SA -->|"invoke('get_settings')"| GS["get_settings() <br/>src-tauri/src/commands/settings.rs"]
        SA -->|"invoke('save_settings')"| SS["save_settings() <br/>src-tauri/src/commands/settings.rs"]
    end
    
    subgraph "Backend Code Space"
        GS --> ST["SETTINGS_STORE <br/>OnceLock<RwLock<AppSettings>>"]
        SS --> US_FN["update_settings() <br/>src-tauri/src/settings.rs"]
        US_FN --> ST
    end
```

Sources: [src/lib/api/settings.ts:33-40](), [src-tauri/src/commands/settings.rs:57-68](), [src-tauri/src/settings.rs:252-285]()

---

## Data Structure and Storage
The `AppSettings` struct defines device-specific attributes persisted in local JSON storage [src-tauri/src/settings.rs:185-233]().

| Category | Fields | Type | Purpose |
|----------|--------|------|---------|
| **UI/Window** | `show_in_tray` | `bool` | Display system tray icon [src-tauri/src/settings.rs:188]() |
| | `minimize_to_tray_on_close` | `bool` | Hide window to tray on close [src-tauri/src/settings.rs:190]() |
| | `use_app_window_controls` | `bool` | Custom window controls (Linux) [src-tauri/src/settings.rs:192]() |
| **Integrations** | `enable_claude_plugin_integration` | `bool` | Sync with VSCode/Claude extension [src-tauri/src/settings.rs:195]() |
| | `skip_claude_onboarding` | `bool` | Skip Claude Code first-run prompt [src-tauri/src/settings.rs:198]() |
| **Startup** | `launch_on_startup` | `bool` | Auto-launch on system boot [src-tauri/src/settings.rs:201]() |
| | `silent_startup` | `bool` | Start minimized to tray [src-tauri/src/settings.rs:204]() |
| **Proxy/Health** | `enable_local_proxy` | `bool` | Enable local proxy feature [src-tauri/src/settings.rs:207]() |
| | `proxy_client_host` | `Option<String>` | Client outbound proxy binding host [src-tauri/src/settings.rs:53]() |
| **Directories** | `claude_config_dir` | `Option<String>` | Custom path for `.claude` [src-tauri/src/settings.rs:224]() |
| | `codex_config_dir` | `Option<String>` | Custom path for `.codex` [src-tauri/src/settings.rs:225]() |

Sources: [src-tauri/src/settings.rs:185-233]()

---

## Theme and Language Management
- **Theme**: Managed via `ThemeProvider` using `localStorage` and `invoke("set_window_theme")` for native window title bar synchronization [src/components/theme-provider.tsx:31-145]().
- **Language**: Controlled through `useSettingsForm`, syncing `i18next` state with persisted configuration [src/hooks/useSettingsForm.ts:92-100](). It normalizes localized inputs (e.g., `zh-TW`, `zh-HK`) to standard supported locales [src/hooks/useSettingsForm.ts:12-38]().

Sources: [src/components/theme-provider.tsx:31-145](), [src/hooks/useSettingsForm.ts:12-100]()

---

## Frontend UI Components
Settings UI is organized into dedicated sub-components mounted under `SettingsPage`:
- **WindowSettings.tsx**: Manages startup options, tray behavior, and Linux window controls [src/components/settings/WindowSettings.tsx:24-91]().
- **ThemeSettings.tsx**: Provides theme selection (`light`, `dark`, `system`) utilizing the `useTheme` hook [src/components/theme-provider.tsx:164-170]().
- **AboutSection.tsx**: Renders application version information, portability status (`isPortable`), release notes, and update checks [src/components/settings/AboutSection.tsx:48-67]().

Sources: [src/components/settings/AboutSection.tsx:48-67](), [src/components/theme-provider.tsx:164-170]()

---

## Auto-Save vs. Manual Save Behavior
The system implements a dual-save mechanism depending on the settings domain:
1. **Auto-Save (`autoSaveSettings`)**: Triggered immediately upon modifying General/UI parameters (e.g., toggling tray visibility or language). It updates local form state and invokes `save_settings` asynchronously while maintaining optimistic UI updates [src/hooks/useSettings.ts:201-214]().
2. **Manual Save (`saveSettings`)**: Used for complex updates or batch changes. It commits all draft fields (such as directory overrides) and validates them across backend IPC bounds.
3. **Backend Validation & Rollback**: The Rust handler `save_settings` performs merging via `merge_settings_for_save` and checks sub-agent or Codex session integration dependencies [src-tauri/src/commands/settings.rs:13-76](). If dependent live file rewrites fail, the backend rolls back the transaction and returns an error to prevent inconsistent state [src-tauri/src/commands/settings.rs:80-112]().

Sources: [src/hooks/useSettings.ts:201-214](), [src-tauri/src/commands/settings.rs:13-112]()

---

## Configuration Directory Overrides
Users can override default CLI application configuration folders. The `DirectorySettings` component binds to `useDirectorySettings` to manage these overrides [src/hooks/useDirectorySettings.ts:129-132]().

Title: Directory Resolution Flow
```mermaid
graph LR
    subgraph "Frontend Code Space"
        DS["DirectorySettings.tsx"] --> UDS["useDirectorySettings() <br/>src/hooks/useDirectorySettings.ts"]
        UDS --> SD["sanitizeDir() <br/>src/hooks/useSettingsForm.ts"]
        UDS --> API["settingsApi.getConfigDir() <br/>src/lib/api/settings.ts"]
    end
    
    subgraph "Backend Code Space"
        API --> GCD["get_config_dir <br/>Tauri Command"]
        GCD --> RD["resolvedDirs State"]
    end
```

### Key Directory Functions
- **`browseDirectory`**: Invokes native folder pickers via `settingsApi.selectConfigDirectory` [src/lib/api/settings.ts:100-102]().
- **`sanitizeDir`**: Trims and normalizes directory strings, converting blank inputs to `undefined` [src/hooks/useSettingsForm.ts:48-52]().
- **`computeDefaultConfigDir`**: Dynamically resolves system home directories (`homeDir`) and app default folders (e.g., `.claude`, `.codex`) [src/hooks/useDirectorySettings.ts:67-93]().

Sources: [src/lib/api/settings.ts:100-102](), [src/hooks/useSettingsForm.ts:48-52](), [src/hooks/useDirectorySettings.ts:67-132]()

---

## Global Outbound Proxy Configuration
Outbound proxy parameters are integrated directly into backend routing routines and configured via `get_global_proxy_url` and `set_global_proxy_url` IPC commands [src-tauri/src/commands/global_proxy.rs:16-83]().
- **Validation and Application**: `set_global_proxy_url` validates proxy configurations using `http_client::validate_proxy` before persisting them to the database and applying them to runtime `http_client` states [src-tauri/src/commands/global_proxy.rs:40-83]().
- **Connectivity Testing**: `test_proxy_url` builds a temporary `reqwest::Proxy` client to execute connectivity checks against targets like `httpbin.org` and `anthropic.com`, returning measured latencies and errors [src-tauri/src/commands/global_proxy.rs:102-171]().
- **Local Proxy Scanning**: `scan_local_proxies` checks common local ports (e.g., `7890`, `1080`) asynchronously to detect active local proxy daemons [src-tauri/src/commands/global_proxy.rs:226-238]().

Sources: [src-tauri/src/commands/global_proxy.rs:16-238]()

---

## Restart Requirements
Certain changes (such as directory structural shifts or core proxy bindings) necessitate restarting the application runtime for the Rust backend to re-initialize file watchers and bindings.
- **`requiresRestart`**: Tracked via `useSettingsMetadata`, indicating when saved parameters require an application reboot [src/hooks/useSettings.ts:99-102]().
- **`restart_app`**: Invoked via `settingsApi.restart()` when the user confirms the restart prompt modal [src/lib/api/settings.ts:72-74](). In development environments, restarts are gracefully bypassed or logged to preserve Vite HMR connections.

Sources: [src/hooks/useSettings.ts:99-102](), [src/lib/api/settings.ts:72-74]()

---

# Page: Configuration Directory Overrides

# Configuration Directory Overrides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/misc.rs](src-tauri/src/commands/misc.rs)
- [src-tauri/src/dsh_config.rs](src-tauri/src/dsh_config.rs)
- [src-tauri/tests/dsh_commands.rs](src-tauri/tests/dsh_commands.rs)
- [src/components/settings/DirectorySettings.tsx](src/components/settings/DirectorySettings.tsx)
- [src/components/settings/sections/AppConfigSection.tsx](src/components/settings/sections/AppConfigSection.tsx)
- [src/hooks/useDirectorySettings.ts](src/hooks/useDirectorySettings.ts)
- [src/hooks/useSettings.ts](src/hooks/useSettings.ts)
- [tests/hooks/useDirectorySettings.test.tsx](tests/hooks/useDirectorySettings.test.tsx)

</details>



## Purpose and Scope

This document explains CC Switch's configuration directory override system, which allows customizing file system locations where AI CLI tool configurations are read and written. This feature enables testing, multi-profile setups, and custom directory structures without modifying default system paths. It covers overrides for **Claude**, **Codex**, **Gemini**, **Grok Build**, **OpenCode**, **OpenClaw**, **Hermes**, **Pi**, **Oh My Pi (omp)**, **DeepSeek Harness (dsh)**, and the core **CC Switch app configuration directory**.

For general configuration management concepts, see [Configuration Management](9). For live configuration synchronization behavior, see [Live Configuration Synchronization](9.5).

Sources: [src/hooks/useSettings.ts:55-66](), [src/hooks/useDirectorySettings.ts:8-37]()

## Supported Override Types and Default Paths

CC Switch manages overrides through centralized metadata definitions. Each application maps to a specific settings field and a default fallback folder under the user's home directory.

| Application | Default Folder | Setting Field |
|-------------|----------------|---------------|
| **Claude** | `.claude` | `claudeConfigDir` |
| **Codex** | `.codex` | `codexConfigDir` |
| **Gemini** | `.gemini` | `geminiConfigDir` |
| **Grok Build** | `.grok` | `grokConfigDir` |
| **OpenCode** | `.config/opencode` | `opencodeConfigDir` |
| **OpenClaw** | `.openclaw` | `openclawConfigDir` |
| **Hermes** | `.hermes` | `hermesConfigDir` |
| **Pi** | `.pi/agent` | `piConfigDir` |
| **Oh My Pi (omp)** | `.omp/agent` | `ompConfigDir` |
| **DeepSeek Harness (dsh)** | `.dsh` (or `$DSH_HOME`) | `dshConfigDir` |

The central CC Switch application config directory defaults to `~/.cc-switch` and stores the SQLite database (`cc-switch.db`) alongside local settings. For DeepSeek Harness (`dsh`), environment variables such as `DSH_HOME` are respected unless overridden by `dshConfigDir` [src-tauri/src/dsh_config.rs:18-26]().

Sources: [src/hooks/useDirectorySettings.ts:39-54](), [src-tauri/src/dsh_config.rs:18-26]()

## Directory Resolution Logic

The Rust backend handles directory resolution via configuration commands, while the frontend computes and caches resolved paths using `useDirectorySettings` [src/hooks/useDirectorySettings.ts:189-230]().

Title: Directory Resolution Flow
```mermaid
flowchart TB
    Start["Call get_config_dir(app)"]
    CheckOverride{"Is override configured in Settings?"}
    ReturnOverride["Return custom path string"]
    ComputeDefault["Compute homeDir + APP_DIRECTORY_META defaultFolder"]
    
    Start --> CheckOverride
    CheckOverride -->|"Yes"| ReturnOverride
    CheckOverride -->|"No"| ComputeDefault
    ComputeDefault --> FinalPath["Resolved Directory Path"]
    ReturnOverride --> FinalPath
```

Sources: [src/hooks/useDirectorySettings.ts:91-104]()

Title: Code Entity Mapping for Directory Overrides
```mermaid
graph LR
    subgraph "Frontend Code Space"
        UI["DirectorySettings.tsx"]
        Hook["useDirectorySettings.ts"]
        Api["settingsApi.getConfigDir"]
    end
    
    subgraph "Backend Code Space"
    DshConfig["dsh_config.rs"]
    DataDir["data_dir()"]
    Handler["settingsApi"]
    end
    
    UI -- "onDirectoryChange" --> Hook
    Hook -- "settingsApi.getConfigDir" --> Api
    Api -- "Tauri IPC" --> Handler
    Handler -- "Resolves DSH/OMP" --> DshConfig
    DshConfig -- "data_dir" --> DataDir
```

Sources: [src/hooks/useDirectorySettings.ts:189-230](), [src-tauri/src/dsh_config.rs:18-26](), [src/components/settings/DirectorySettings.tsx:36-54]()

## Path Sanitization and Management Hooks

The frontend ensures that empty strings or whitespace-only inputs are converted to `undefined` via `sanitizeDir`, triggering automatic fallbacks to default system paths.

```typescript
const sanitizeDir = (value?: string | null): string | undefined => {
  if (!value) return undefined;
  const trimmed = value.trim();
  return trimmed.length > 0 ? trimmed : undefined;
};
```

These overrides are tracked inside `SettingsFormState` and validated across `useSettings` and `useDirectorySettings` before being committed to persistent storage [src/hooks/useSettings.ts:205-216](), [src/hooks/useDirectorySettings.ts:111-125]().

Sources: [src/hooks/useSettings.ts:205-216](), [src/hooks/useDirectorySettings.ts:72-76](), [src/components/settings/sections/AppConfigSection.tsx:61-63]()

## UI Implementation: DirectorySettings and AppConfigSection

The `DirectorySettings` component and `AppConfigSection` expose the override inputs, allowing users to manually type a path, browse using system dialogs, or reset options back to defaults [src/components/settings/DirectorySettings.tsx:36-54](), [src/components/settings/sections/AppConfigSection.tsx:80-90]().

Title: Directory Browsing Sequence
```mermaid
sequenceDiagram
    participant User as User
    participant View as DirectorySettings.tsx
    participant Hook as useDirectorySettings.ts
    participant API as settingsApi

    User->>View: Click Browse Icon
    View->>Hook: browseDirectory(appId)
    Hook->>API: selectConfigDirectory()
    API-->>Hook: Return selectedPath
    Hook->>View: updateDirectory(appId, selectedPath)
    View->>User: Update input field value
```

Sources: [src/components/settings/DirectorySettings.tsx:36-54](), [src/hooks/useDirectorySettings.ts:111-125]()

## Restart Requirements

Changing the core CC Switch application configuration directory (`appConfigDir`) requires an application restart. Because the database connection pool and store initializations occur upon startup, modifying this root path necessitates a restart prompt managed via `useSettingsMetadata` and executed through Tauri backend commands [src/hooks/useSettings.ts:115-124]().

Sources: [src/hooks/useSettings.ts:115-124]()

---

# Page: Import and Export

# Import and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/custom_icon.rs](src-tauri/src/commands/custom_icon.rs)
- [src-tauri/src/commands/deeplink.rs](src-tauri/src/commands/deeplink.rs)
- [src-tauri/src/commands/global_proxy.rs](src-tauri/src/commands/global_proxy.rs)
- [src-tauri/src/commands/hermes.rs](src-tauri/src/commands/hermes.rs)
- [src-tauri/src/commands/import_export.rs](src-tauri/src/commands/import_export.rs)

</details>



This document details the import and export subsystems in CC Switch, which manage database persistence snapshots, SQLite-compatible SQL dumps, binary database backups, live configuration synchronization, and multi-resource import workflows (such as deep links and live config ingestion) across supported AI CLI tools (Claude, Codex, Gemini, Grok Build, OpenCode, OpenClaw, Hermes, Pi, and MiniMax Code).

Sources: [src-tauri/src/commands/import_export.rs:30-95](), [src-tauri/src/commands/deeplink.rs:67-112](), [src-tauri/src/commands/hermes.rs:22-31]()

## Overview

CC Switch provides multiple layers of data interchange and synchronization:
1. **SQL Database Export**: Full database dumps generated via `Database::export_sql` exposed by `export_config_to_file` [src-tauri/src/commands/import_export.rs:32-49]().
2. **SQL Database Import**: Secure transactional ingestion via `Database::import_sql` with authorizer sandboxing (`import_authorizer`) [src-tauri/src/commands/import_export.rs:53-79]().
3. **Live Config & Provider Ingestion**: Onboarding and backfilling native application configurations (e.g., Hermes `config.yaml`, Claude `settings.json`) into the SQLite SSOT [src-tauri/src/commands/import_export.rs:82-95](), [src-tauri/src/commands/hermes.rs:22-31]().
4. **Unified Deep Link Resource Import**: Single-entry routing via `import_from_deeplink_unified` handling providers, prompts, MCP servers, and skills [src-tauri/src/commands/deeplink.rs:67-112]().
5. **Binary Backup Management**: File-level snapshotting via `Database::backup_database_file` and restoration utilities exposed through Tauri commands [src-tauri/src/commands/import_export.rs:147-200]().

Sources: [src-tauri/src/commands/import_export.rs:31-200](), [src-tauri/src/commands/deeplink.rs:67-112](), [src-tauri/src/commands/hermes.rs:22-31]()

## Export Workflow

The export subsystem extracts database state into portable SQL text scripts via file dialog orchestration and Tauri blocking tasks.

### Diagram: Export Architecture & Code Entities
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UI["UserClickExportButton"]
        FileDialog["save_file_dialog"]
    end

    subgraph "CodeEntitySpace"
        Cmd["export_config_to_file"]
        DbExport["Database::export_sql"]
        Write["AtomicFileWrite"]
    end

    UI --> FileDialog
    FileDialog --> Cmd
    Cmd --> DbExport
    DbExport --> Write
```
Sources: [src-tauri/src/commands/import_export.rs:32-49](), [src-tauri/src/commands/import_export.rs:99-113]()

**Technical Implementation Details:**
- **Command Handling**: `export_config_to_file` receives a target file path and spawns a blocking runtime task to invoke SQLite export logic [src-tauri/src/commands/import_export.rs:32-49]().
- **File Dialogs**: Tauri's plugin dialog API supports `.sql` file filters through `save_file_dialog` and `open_file_dialog` [src-tauri/src/commands/import_export.rs:99-127]().

Sources: [src-tauri/src/commands/import_export.rs:32-49](), [src-tauri/src/commands/import_export.rs:99-127]()

## Import Workflow and Security Guards

Database import replaces the active SQLite database image through a secure staging workflow protected by database restore locks and write guards.

### Diagram: Import Execution & Security Guards
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserImport["UserSelectsSqlFile"]
    end

    subgraph "CodeEntitySpace"
        ImportCmd["import_config_from_file"]
        Lock["run_with_database_restore_lock"]
        SkillGuard["skill_state_write_guard"]
        DbImport["Database::import_sql"]
        Sync["run_post_import_sync"]
    end

    UserImport --> ImportCmd
    ImportCmd --> Lock
    Lock --> SkillGuard
    SkillGuard --> DbImport
    DbImport --> Sync
```
Sources: [src-tauri/src/commands/import_export.rs:19-79]()

**Security and Integrity Measures:**
1. **Database Restore Locking**: `run_with_database_restore_lock` coordinates the synchronization mutex (`sync_mutex()`) to prevent concurrent modifications during database replacement [src-tauri/src/commands/import_export.rs:19-26]().
2. **Skill State Protection**: `skill_state_write_guard()` excludes local skill mutations while the underlying database image is swapped [src-tauri/src/commands/import_export.rs:63-65]().
3. **Post-Import Synchronization**: Automatically executes `run_post_import_sync` to align runtime state following a database restore or SQL import [src-tauri/src/commands/import_export.rs:68-72]().

Sources: [src-tauri/src/commands/import_export.rs:19-79]()

## Live Configuration Synchronization and Ingestion

CC Switch provides mechanisms to pull or push live configurations between native app files and the SQLite backend.

- **Live Synchronization**: `sync_current_providers_live` synchronizes active provider settings to native file targets via `ProviderService::sync_current_to_live` [src-tauri/src/commands/import_export.rs:82-95]().
- **Hermes Live Provider Import**: `import_hermes_providers_from_live` imports user-configured providers from Hermes live YAML configuration into the database in additive mode [src-tauri/src/commands/hermes.rs:22-31]().

Sources: [src-tauri/src/commands/import_export.rs:82-95](), [src-tauri/src/commands/hermes.rs:22-31]()

## Unified Deep Link and Resource Import Workflows

External ingestion via `ccswitch://` deep links or payload sharing is handled by unified routing handlers in the deep link subsystem.

- **Unified Routing**: `import_from_deeplink_unified` parses `DeepLinkImportRequest` and branches based on the target resource type (`provider`, `prompt`, `mcp`, `skill`) [src-tauri/src/commands/deeplink.rs:67-112]().
- **Resource Handlers**: 
  - `import_provider_from_deeplink` [src-tauri/src/commands/deeplink.rs:77-83]()
  - `import_prompt_from_deeplink` [src-tauri/src/commands/deeplink.rs:84-91]()
  - `import_mcp_from_deeplink` [src-tauri/src/commands/deeplink.rs:92-101]()
  - `import_skill_from_deeplink` [src-tauri/src/commands/deeplink.rs:102-109]()

Sources: [src-tauri/src/commands/deeplink.rs:67-112]()

## Database Binary Backup Management

Manual binary snapshot management is handled via dedicated Tauri commands interacting with SQLite backup storage files.

- **Creation**: `create_db_backup` duplicates the underlying database file into a timestamped entry within the backups storage [src-tauri/src/commands/import_export.rs:147-161]().
- **Listing**: `list_db_backups` returns an array of `BackupEntry` backup records [src-tauri/src/commands/import_export.rs:164-171]().
- **Restoration**: `restore_db_backup` locks the database restore mutex and calls `Database::restore_from_backup` [src-tauri/src/commands/import_export.rs:173-200]().

Sources: [src-tauri/src/commands/import_export.rs:147-200]()

---

# Page: Data Migration

# Data Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/database/backup.rs](src-tauri/src/database/backup.rs)
- [src-tauri/src/database/mod.rs](src-tauri/src/database/mod.rs)
- [src-tauri/src/database/schema.rs](src-tauri/src/database/schema.rs)
- [src-tauri/src/usage_events.rs](src-tauri/src/usage_events.rs)
- [src/hooks/useUsageAutoRefresh.ts](src/hooks/useUsageAutoRefresh.ts)
- [src/hooks/useUsageEventBridge.ts](src/hooks/useUsageEventBridge.ts)
- [src/lib/windowActivity.ts](src/lib/windowActivity.ts)
- [tests/hooks/useUsageAutoRefresh.test.tsx](tests/hooks/useUsageAutoRefresh.test.tsx)
- [tests/hooks/useUsageEventBridge.test.tsx](tests/hooks/useUsageEventBridge.test.tsx)
- [tests/lib/windowActivity.test.ts](tests/lib/windowActivity.test.ts)

</details>



## Purpose and Scope

This page documents CC Switch's data migration system, which handles transitions from legacy configuration file formats (`config.json`) to the modern SQLite-based persistence layer (`cc-switch.db`) [src-tauri/src/database/migration.rs:1-4](). The migration system ensures backward compatibility and data integrity as the application evolves from a simple JSON store to a robust relational database.

For details on the database schema itself, see [Data Persistence Architecture](2.3). For the dual-way synchronization between the database and live AI CLI configuration files, see [Live Configuration Synchronization](7.5).

Sources: `[src-tauri/src/database/migration.rs:1-4]()`

---

## Migration Architecture & Data Flow

CC Switch implements a two-tiered migration strategy:
1. **JSON-to-SQLite Migration**: Handles the one-time transition of user data (Providers, MCP, Prompts, Skills, Settings) from the legacy `config.json` into the SQLite database [src-tauri/src/database/migration.rs:11-23]().
2. **Schema Versioning**: Handles incremental updates to the SQLite database structure itself as new features are added [src-tauri/src/database/mod.rs:51-54]().

### Code-Entity to System Mapping

The following diagram bridges the natural language concepts of migration components to their concrete Rust code entities (`Database`, `MultiAppConfig`, `migrate_from_json`).

Title: "Migration Architecture Code Mapping"

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        JSONConfig["Legacy JSON Configuration"]
        MigrationEngine["Migration Service Layer"]
        SQLiteDB["SQLite Persistent Storage"]
    end

    subgraph "CodeEntitySpace [src-tauri/src/database/]"
        MultiAppConfigStruct["MultiAppConfig<br/>[src-tauri/src/app_config.rs]"]
        MigrateFn["Database::migrate_from_json()<br/>[src-tauri/src/database/migration.rs:12-23]"]
        TxFn["Database::migrate_from_json_tx()<br/>[src-tauri/src/database/migration.rs:45-65]"]
        DatabaseStruct["Database<br/>[src-tauri/src/database/mod.rs:77-81]"]
        SchemaMod["schema.rs<br/>[src-tauri/src/database/schema.rs:1-21]"]
    end

    JSONConfig --> MultiAppConfigStruct
    MigrationEngine --> MigrateFn
    MigrateFn --> TxFn
    TxFn --> DatabaseStruct
    SQLiteDB --> SchemaMod
```

Sources: `[src-tauri/src/database/migration.rs:11-65]`, `[src-tauri/src/database/mod.rs:77-81]`, `[src-tauri/src/database/schema.rs:1-21]`

---

## SQLite Schema Versioning

The database uses a `SCHEMA_VERSION` constant [src-tauri/src/database/mod.rs:51-54]() to track the current required structure. Upon initialization, the system compares the database's internal `user_version` with this constant and applies necessary migrations.

### Version Management Lifecycle

The `Database::init()` function orchestrates startup procedures:
1. **Open Connection**: Opens `~/.cc-switch/cc-switch.db` [src-tauri/src/database/mod.rs:99-109]().
2. **Initial Creation**: Runs `create_tables()` to ensure basic tables exist using `IF NOT EXISTS` [src-tauri/src/database/schema.rs:17-21]().
3. **Pre-migration Backup**: If the database version is greater than 0 but less than `SCHEMA_VERSION`, a file-level backup is created via `backup_database_file()` [src-tauri/src/database/mod.rs:128-140]().
4. **Apply Migrations**: `apply_schema_migrations()` executes SQL statements to alter tables or seed data based on the version gap [src-tauri/src/database/mod.rs:142-142]().

Title: "Database Initialization and Versioning Flow"

```mermaid
graph TD
    Init["Database::init()<br/>[src-tauri/src/database/mod.rs:99-167]"] --> CheckExists["Check if cc-switch.db exists"]
    CheckExists --> OpenConn["Connection::open()<br/>[src-tauri/src/database/mod.rs:108]"]
    OpenConn --> CreateTables["Database::create_tables()<br/>[src-tauri/src/database/schema.rs:17-21]"]
    CreateTables --> CheckVersion{"0 < version < SCHEMA_VERSION?"}
    CheckVersion -- Yes --> Backup["Database::backup_database_file()<br/>[src-tauri/src/database/mod.rs:136]"]
    CheckVersion -- No --> Migrate["Database::apply_schema_migrations()<br/>[src-tauri/src/database/mod.rs:142]"]
    Backup --> Migrate
    Migrate --> Vacuum["incremental_vacuum_on_conn()<br/>[src-tauri/src/database/mod.rs:161]"]
```

Sources: `[src-tauri/src/database/mod.rs:99-167]`, `[src-tauri/src/database/schema.rs:17-21]`

---

## Implementation Details

### Provider Migration
The migration logic iterates through all applications in the legacy `MultiAppConfig`. It maps the active provider to the `is_current` boolean flag in the `providers` table [src-tauri/src/database/migration.rs:68-104](). Custom endpoints are extracted from the provider metadata and inserted into the `provider_endpoints` table [src-tauri/src/database/migration.rs:80-114]().

```rust
// Logic from src-tauri/src/database/migration.rs:72-104
for (app_key, manager) in &config.apps {
    let app_type = app_key;
    let current_id = &manager.current;
    for (id, provider) in &manager.providers {
        let is_current = if id == current_id { 1 } else { 0 };
        // Insert into providers table...
    }
}
```

Sources: `[src-tauri/src/database/migration.rs:68-114]`

### Unified Skills Migration (v3.10.0+)
Legacy skills are migrated to a unified `skills` table [src-tauri/src/database/schema.rs:85-109](). This table tracks enablement status across all supported applications including Hermes and MCode [src-tauri/src/database/schema.rs:101-102]().

Title: "Skills Migration Data Model"

```mermaid
classDiagram
    class LegacySkillMigrationRow {
        +String directory
        +String app_type
    }
    class InstalledSkill {
        +String id
        +String name
        +SkillApps apps
        +String directory
    }
    class SkillApps {
        +bool claude
        +bool codex
        +bool gemini
        +bool grokbuild
        +bool opencode
        +bool hermes
        +bool mcode
    }
    LegacySkillMigrationRow --> InstalledSkill : "Migrated via Database::migrate_skills"
    InstalledSkill *-- SkillApps : "Contains app-specific flags"
```

Sources: `[src-tauri/src/database/schema.rs:10-14]`, `[src-tauri/src/database/migration.rs:58-59]`

---

## Backup, Restoration, and Import Security

CC Switch provides a backup manager accessible via UI settings and Tauri IPC commands [src-tauri/src/commands/import_export.rs:31-196]().

### SQL Import Security (`import_authorizer`)
During SQL backup imports (`import_sql_string_inner`), an explicit authorizer callback `import_authorizer` intercepts SQL operations to block escapes such as `ATTACH DATABASE`, `VACUUM INTO`, or unauthorized pragmas [src-tauri/src/database/backup.rs:63-83]().

| Security Check | Blocked Action / Pragma | Purpose |
| :--- | :--- | :--- |
| `AuthAction::Attach` / `Detach` | `ATTACH DATABASE`, `VACUUM INTO` | Prevent writing or reading external files outside the staging DB [src-tauri/src/database/backup.rs:66] |
| `AuthAction::CreateVtable` | Virtual table creation (`csvfile`, `zipfile`) | Prevent arbitrary local file system access via virtual modules [src-tauri/src/database/backup.rs:68] |
| `AuthAction::Pragma` | Any pragma outside `foreign_keys`, `user_version` | Prevent schema manipulation bypass [src-tauri/src/database/backup.rs:70-72] |

Sources: `[src-tauri/src/database/backup.rs:63-83]`, `[src-tauri/src/commands/import_export.rs:53-79]`

---

## Migration Safety, Dry-Run, and Automated Testing

### Dry-Run Mode
The system provides a `migrate_from_json_dry_run` function [src-tauri/src/database/migration.rs:28-42]() which instantiates an in-memory database using `Database::memory()` [src-tauri/src/database/mod.rs:175-194](), applies all current schemas, runs the transaction migration, and drops the connection without modifying production disk files.

Sources: `[src-tauri/src/database/migration.rs:28-42]`, `[src-tauri/src/database/mod.rs:175-194]`

### Automated Schema Tests
Migration pipelines are thoroughly verified against legacy database snapshots (such as `V3_8_SCHEMA_V1_SQL`) in integration tests [src-tauri/src/database/tests.rs:57-121](). These tests guarantee that missing columns (`meta`, `is_current`, app-specific enabled flags) are properly backfilled when migrating older instances.

Sources: `[src-tauri/src/database/tests.rs:57-121]`, `[src-tauri/src/database/tests.rs:187-225]`

---

# Page: Live Configuration Synchronization

# Live Configuration Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/claude_desktop_config.rs](src-tauri/src/claude_desktop_config.rs)
- [src-tauri/src/database/dao/providers_seed.rs](src-tauri/src/database/dao/providers_seed.rs)
- [src-tauri/src/live/floor.rs](src-tauri/src/live/floor.rs)
- [src-tauri/src/live/project/claude.rs](src-tauri/src/live/project/claude.rs)
- [src-tauri/src/mode/contract.rs](src-tauri/src/mode/contract.rs)
- [src-tauri/src/mode/controller.rs](src-tauri/src/mode/controller.rs)
- [src-tauri/src/mode/stack.rs](src-tauri/src/mode/stack.rs)
- [src-tauri/src/services/provider/claude_editor.rs](src-tauri/src/services/provider/claude_editor.rs)
- [src-tauri/src/services/provider/mod.rs](src-tauri/src/services/provider/mod.rs)
- [tests/hooks/useAddProviderMutation.test.tsx](tests/hooks/useAddProviderMutation.test.tsx)

</details>



## Purpose and Scope

Live Configuration Synchronization is the subsystem responsible for bridging CC Switch’s SQLite database (acting as the Single Source of Truth, SSOT) with the concrete, platform-specific configuration files consumed by AI CLI tools and agents. This ensures that any mutation performed within CC Switch—such as provider CRUD operations, switching active providers, or adjusting global common settings—is reliably, atomically, and accurately mirrored into target application configurations (JSON, TOML, dotenv/YAML).

This page details:
- The dual-way synchronization flow between the database and live files [src-tauri/src/services/provider/mod.rs:43-47]().
- The atomic write pattern using temporary files and safe renames.
- The **Live Patch Engine**, including JSON, TOML, and dotenv subset matching and deep-removal mechanisms [src-tauri/src/live/project/claude.rs:89-114]().
- Floor/common config snippets and migration/backfill logic [src-tauri/src/services/provider/mod.rs:112-117]().
- Application-specific writers and context window calibrations [src-tauri/src/mode/controller.rs:48-56]().

---

## Architecture Overview and Data Flow

The live synchronization layer coordinates between the persistent relational database, in-memory state managers, and the host filesystem.

### Natural Language to Code Entity Mapping (System to Code)

| System Concept | Code Entity | File Path |
|:---|:---|:---|
| **SSOT Database** | `Database` | [src-tauri/src/database/mod.rs]() |
| **Provider Orchestrator** | `ProviderService` | [src-tauri/src/services/provider/mod.rs:151-152]() |
| **Live Dispatcher & Patch Engine** | `live` sub-module | [src-tauri/src/services/provider/mod.rs:23]() |
| **Direct Projection Engine** | `ClaudeProjection` | [src-tauri/src/live/project/claude.rs:19-27]() |
| **Atomic File Writer** | `atomic_write` | [src-tauri/src/config.rs:5-7]() |

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Database Tier"
        Database["Database"]
    end
    subgraph "Service Tier"
        ProviderService["ProviderService"]
        LiveModule["services::provider::live"]
    end
    subgraph "Filesystem Tier"
        AtomicWrite["config::atomic_write"]
        LiveFile["Live Configuration Files"]
    end

    Database -->|"Get Providers"| ProviderService
    ProviderService -->|"Sync Live State"| LiveModule
    LiveModule -->|"Serialize and Write"| AtomicWrite
    AtomicWrite -->|"Atomically Replace"| LiveFile
```
*Sources*: [src-tauri/src/database/mod.rs](), [src-tauri/src/services/provider/mod.rs:23](), [src-tauri/src/services/provider/mod.rs:151-152](), [src-tauri/src/live/project/claude.rs:19-27](), [src-tauri/src/config.rs:5-7]()

---

## The Live Patch Engine (JSON / TOML / Dotenv Subsets and Diffing)

To avoid overwriting user customizations that live alongside CC Switch managed fields, the live patch engine implements structural subset analysis and recursive diffing before modifying configuration files.

### Subset Matching and Deep Removal

When applying changes or reconciling states, the patch engine evaluates whether existing live configurations contain subset structures corresponding to managed provider blocks.

- **Direct Projections**: Through `ClaudeProjection::of`, the engine extracts top-level critical keys and `env` parameters, keeping user customizations untouched [src-tauri/src/live/project/claude.rs:34-66]().
- **Patch Application**: `direct_patch` computes differences between previous configurations and target configurations, clearing floor entries while preserving unrelated user environment variables [src-tauri/src/live/project/claude.rs:89-114]().

### Live Patch Engine Data Flow

```mermaid
graph TB
    subgraph "Input State"
        LiveJson["Live Value (settings.json)"]
        PrevProj["ClaudeProjection (prev)"]
        TargetProj["ClaudeProjection (target)"]
    end

    subgraph "Patch Engine"
        DirectPatch["direct_patch(prev, target)"]
        JsonPatch["JsonPatch Struct"]
    end

    subgraph "Execution"
        ApplyTo["JsonPatch::apply_to"]
        AtomicWriter["config::atomic_write"]
    end

    LiveJson --> DirectPatch
    PrevProj --> DirectPatch
    TargetProj --> DirectPatch
    DirectPatch --> JsonPatch
    JsonPatch --> ApplyTo
    LiveJson --> ApplyTo
    ApplyTo --> AtomicWriter
```
*Sources*: [src-tauri/src/live/project/claude.rs:34-127](), [src-tauri/src/config.rs:5-7]()

---

## Dual-Way Synchronization and Backfill

Live configuration synchronization handles both outward projection (database $\rightarrow$ live file) and inward discovery/import (live file $\rightarrow$ database or historical backfill).

### Dual-Way Flows
1. **Outward Write**: Triggered via `ProviderService` or switching flows [src-tauri/src/services/provider/mod.rs:43-47](). The backend resolves the target provider, merges relevant global common configuration snippets, and writes out via format-specific serializers.
2. **Inward Discovery & Import**: Functions such as `import_opencode_providers_from_live`, `import_openclaw_providers_from_live`, and `import_hermes_providers_from_live` scan resident config files to bootstrap unmanaged or legacy providers into the SQLite store [src-tauri/src/services/provider/mod.rs:43-48]().

### Historical Migration and Backfill
To maintain backward compatibility with legacy configurations, CC Switch executes migration hooks like `keep_common_config_for_old_versions` [src-tauri/src/services/provider/mod.rs:112-117](). This function inspects historical provider records, extracts shared configuration keys into the global database snippet store, and explicitly tags legacy records to prevent data loss during subsequent switches.

*Sources*: [src-tauri/src/services/provider/mod.rs:43-48](), [src-tauri/src/services/provider/mod.rs:112-117]()

---

## Floor and Common Configuration Snippets

Floor definitions (`floor.rs`) isolate critical parameters from user-managed configurations.

### Floor Definitions
- **Critical Fields (`CLAUDE_FLOOR_TOP`, `CLAUDE_FLOOR_ENV_PREFIXES`)**: Answer endpoint routing, authentication tokens, model names, and protocol selectors [src-tauri/src/live/floor.rs:28-81](). They are fully managed and overwritten upon provider switching.
- **Exclusive Fields (`CLAUDE_EXCLUSIVE_ENV`)**: Upstream compatibility switches and window configurations (e.g., `CLAUDE_CODE_DISABLE_ARTIFACT`, `CLAUDE_CODE_MAX_CONTEXT_TOKENS`) which are injected during entry and pruned upon exit if unmodified [src-tauri/src/live/floor.rs:88-113]().

*Sources*: [src-tauri/src/live/floor.rs:1-117]()

---

## Application-Specific Writers and Atomic Writes

Different targets require specialized serialization backends combined with a safe filesystem write pattern.

### Atomic Write Pattern
To prevent file corruption during sudden terminations or power losses, all configuration updates utilize atomic write strategies:
1. **Temporary File Generation**: Writes content to a temporary file path with a `.tmp.{timestamp}` suffix within the parent directory of the destination.
2. **Filesystem Rename**: Executes atomic replacement of the target configuration file.

*Sources*: [src-tauri/src/config.rs:5-7](), [src-tauri/src/services/provider/live.rs:61-64]()

---

# Page: Cloud Synchronization

# Cloud Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/services/webdav_sync/archive.rs](src-tauri/src/services/webdav_sync/archive.rs)
- [src-tauri/src/settings.rs](src-tauri/src/settings.rs)
- [src/i18n/locales/en.json](src/i18n/locales/en.json)
- [src/i18n/locales/ja.json](src/i18n/locales/ja.json)
- [src/i18n/locales/zh-TW.json](src/i18n/locales/zh-TW.json)
- [src/i18n/locales/zh.json](src/i18n/locales/zh.json)
- [src/types.ts](src/types.ts)

</details>



## Purpose and Scope

This document describes CC Switch's cloud synchronization capabilities for sharing provider configurations, MCP servers, prompts, skills, and other database-backed data across multiple devices. It details the WebDAV and S3-compatible auto-sync implementation, archive packing, protocol versioning, conflict resolution, manifest-based sync, and the alternative strategy of using cloud storage providers via configuration directory overrides.

Sources: [src-tauri/src/settings.rs:109-170](), [src-tauri/src/services/webdav_sync/archive.rs:31-70]()

---

## Overview

CC Switch provides two distinct cloud synchronization strategies:

| Method | Storage Backend | Sync Scope | Implementation |
|--------|----------------|------------|----------------|
| **WebDAV Sync** | WebDAV servers (Jianguoyun, Nextcloud, Synology, custom) | Database + Skills | Custom Rust implementation with `reqwest` |
| **S3 Sync** | AWS S3, Cloudflare R2, MinIO, Aliyun OSS | Database + Skills | Custom Rust implementation with `reqwest` |
| **Custom Config Directory** | Dropbox, iCloud Drive, OneDrive | Database + Settings + Skills | Filesystem path overrides |

Both approaches use the same underlying SQLite database as the single source of truth, but differ in how synchronization is triggered and managed. WebDAV and S3 sync are implemented as a "snapshot" mechanism (upload/download), while directory overrides allow third-party cloud clients to handle file-level delta sync.

Sources: [src-tauri/src/settings.rs:109-218](), [src-tauri/src/services/webdav_sync/archive.rs:31-108]()

---

## Synchronization Architecture

### System Components

The synchronization system bridges the React frontend with a specialized Rust service layer. The settings UI components manage user configurations and trigger Tauri commands that invoke the `webdav_sync` or `s3_sync` services. Database changes are monitored via SQLite update hooks to trigger auto-sync workflows.

Title: System Components and Code Mapping
```mermaid
graph TB
    subgraph "Local Device (Tauri App)"
        DB["Database (src-tauri/src/database/mod.rs)"]
        DBHook["register_db_change_hook (src-tauri/src/database/mod.rs)"]
        WDService["webdav_sync Service"]
        S3Service["s3_sync Service"]
        WDTransport["webdav.rs Transport"]
        UI["WebdavSyncSection.tsx (React)"]
    end
    
    subgraph "Cloud Storage (WebDAV/S3)"
        RemoteRoot["remoteRoot/profile/"]
        Manifest["manifest.json"]
        DbSnapshot["db.sql"]
        SkillsSnapshot["skills.zip"]
    end
    
    UI -->|webdavSyncUpload| WDService
    UI -->|s3SyncUpload| S3Service
    DBHook -->|notify_db_changed| WDService
    DBHook -->|notify_db_changed| S3Service
    
    WDService --> WDTransport
    WDTransport -->|HTTP PUT/GET| RemoteRoot
    
    RemoteRoot --> Manifest
    RemoteRoot --> DbSnapshot
    RemoteRoot --> SkillsSnapshot
```
Sources: [src-tauri/src/database/mod.rs:83-93](), [src-tauri/src/services/webdav_sync/archive.rs:31-70]()

### Settings and Data Flow

Cloud synchronization settings are part of portal global application settings. The system supports presets for common providers to simplify configuration and structure.

Title: Sync Configuration and Manifest Classes
```mermaid
classDiagram
    class WebDavSyncSettings {
        +bool enabled
        +bool autoSync
        +String baseUrl
        +String username
        +String password
        +Object status
    }
    class S3SyncSettings {
        +bool enabled
        +String endpoint
        +String bucket
        +String accessKeyId
        +String secretAccessKey
    }
    class SyncManifest {
        +String format
        +u32 version
        +Option~u32~ db_compat_version
        +String snapshot_id
        +Map artifacts
    }
    WebDavSyncSettings ..> SyncManifest : "WebDAV Path"
    S3SyncSettings ..> SyncManifest : "S3 Key"
```
Sources: [src-tauri/src/settings.rs:135-169](), [src-tauri/src/settings.rs:209-230]()

---

## Protocol Implementation

### Transport Layer and Archive Packing

The system uses specialized transport modules for different protocols:
- **WebDAV:** Provides low-level HTTP primitives (`PROPFIND`, `MKCOL`, `PUT`, `GET`) using a robust HTTP client.
- **S3:** Handles S3-compatible object storage interactions and chunking.
- **Archive Packing (`archive.rs`):** `zip_skills_ssot` packs the entire user skills SSOT directory into a `skills.zip` archive using `zip::ZipWriter` with `Deflated` compression [src-tauri/src/services/webdav_sync/archive.rs:31-70](). During restoration (`restore_skills_zip`), archive entries are validated against safety limits (such as `MAX_EXTRACT_ENTRIES` set to 30,000 entries and `MAX_SYNC_ARTIFACT_BYTES`) to prevent zip-bomb vectors before extracting files to temporary staging directories and swapping them into the SSOT [src-tauri/src/services/webdav_sync/archive.rs:72-148]().

Sources: [src-tauri/src/services/webdav_sync/archive.rs:22-148]()

### Manifest-Based Sync and Protocol Versioning

The system uses a transport-agnostic manifest structure (`manifest.json`) to track artifact integrity.
- **Protocol Identification:** Wire format uses standard identifiers for backward compatibility across sync layers.
- **Versioning:** Protocol versions and database compatibility IDs are checked before applying payloads.
- **Integrity:** Checksums verify artifacts against the manifest before replacing local data stores.

Sources: [src-tauri/src/services/webdav_sync/archive.rs:31-148]()

### Auto-Sync Logic

Auto-sync is implemented using a debounced worker loop that merges multiple database changes into a single upload.
- **Debounce:** Default debounce intervals prevent burst writes during rapid user edits.
- **Suppression:** Internal write guards are used during download/import operations to prevent the app from re-uploading data it just downloaded.

Sources: [src-tauri/src/database/mod.rs:83-93]()

---

## Conflict Resolution and Safety

### Global Synchronization Lock

To prevent race conditions, CC Switch uses a synchronization mutex for all cloud sync operations across all transports. This ensures that concurrent WebDAV uploads and S3 downloads cannot corrupt local state simultaneously.

Sources: [src-tauri/src/settings.rs:135-169]()

### Post-Import Synchronization

After a successful download and database restoration, the system performs post-import steps to ensure the live environment matches the new database state.
- **Actions:** Syncs providers to live configs, refreshes prompts, reloads settings cache, and invalidates usage caches.
- **Warning System:** Failures in post-sync are treated as non-fatal warnings since the primary database restore succeeded.

Sources: [src-tauri/src/services/webdav_sync/archive.rs:72-148]()

---

## Error Handling and UI Feedback

### Persistence and Reporting

Sync status is persisted in `WebDavSyncStatus` and database records to provide feedback across sessions [src-tauri/src/settings.rs:110-125]().
- **Error Source:** The system tracks if an error occurred during automatic or manual sync cycles [src-tauri/src/settings.rs:115-118]().
- **Validation:** `WebDavSyncSettings::validate` ensures required parameters like `base_url` and `username` are present before attempting operations [src-tauri/src/settings.rs:172-188]().

Sources: [src-tauri/src/settings.rs:110-188]()

### Connectivity Testing

Both WebDAV and S3 support connection testing functions that validate credentials and bucket or directory access before saving settings.
- **Password Preservation:** The UI handles password preservation logic where empty password fields in the form do not overwrite existing encrypted secrets stored in the backend.

Sources: [src-tauri/src/settings.rs:190-207]()

---

# Page: Project Profiles

# Project Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/mcp.rs](src-tauri/src/commands/mcp.rs)
- [src-tauri/src/commands/mod.rs](src-tauri/src/commands/mod.rs)
- [src-tauri/src/commands/omp.rs](src-tauri/src/commands/omp.rs)
- [src-tauri/src/commands/openclaw.rs](src-tauri/src/commands/openclaw.rs)
- [src-tauri/src/commands/pi.rs](src-tauri/src/commands/pi.rs)
- [src-tauri/src/commands/profile.rs](src-tauri/src/commands/profile.rs)

</details>



Project Profiles provide a unified snapshot and switching mechanism for project-specific configurations. A profile captures the state of **Providers**, **MCP Servers**, **Skills**, and **Prompts** for a specific scope, allowing users to switch between different development environments (e.g., a "Web Project" vs. a "Data Science Project") with a single click.

Sources: `[src-tauri/src/commands/profile.rs:1-122]()`

## System Architecture

The profile system is designed as a shared entity model where projects are global, but their application is scoped to specific tool groups to prevent cross-contamination between unrelated workflows.

### Profile Scopes
Profiles are managed within primary scopes defined in `ProfileScope` `[src-tauri/src/services/profile.rs:33-38]()`:
- **Claude**: Controls configurations for the Claude Code CLI.
- **Claude Desktop**: Controls the third-party configuration for the Claude Desktop application.
- **Codex**: Controls configurations for the Codex CLI.

These scopes correspond to independent live configuration directories, such as `~/.claude` for Claude Code and `Application Support/Claude-3p` for Claude Desktop `[src-tauri/src/services/profile.rs:26-30]()`.

Sources: `[src-tauri/src/services/profile.rs:26-38]()`

### Data Model
The `Profile` entity consists of a unique identifier, a display name, and a `ProfilePayload` `[src-tauri/src/services/profile.rs:124-133]()`. The payload uses a `PerApp<T>` container `[src-tauri/src/services/profile.rs:90-95]()` to store configuration "slots" for each supported application.

| Entity | Storage Type | Logic |
| :--- | :--- | :--- |
| **Providers** | `Option<String>` | Stores the ID of the active provider. |
| **MCP Servers** | `Option<Vec<String>>` | Stores IDs of all enabled MCP servers. |
| **Skills** | `Option<Vec<String>>` | Stores IDs of all enabled Skills. |
| **Prompts** | `Option<String>` | Stores the ID of the active prompt. |

All slots are `Option` types. A `None` value indicates that the specific scope has never been snapshotted, ensuring that applying a profile in one scope (e.g., Codex) does not accidentally clear the configuration of another scope (e.g., Claude) `[src-tauri/src/services/profile.rs:119-122]()`.

Sources: `[src-tauri/src/services/profile.rs:90-133]()`

### Logical Flow: Snapshot and Apply
The system follows a "Best-Effort" apply semantics: if one component (e.g., a specific MCP server) fails to apply, the system logs a warning and continues with the remaining components `[src-tauri/src/services/profile.rs:14-15]()`.

Title: Profile Application Logic Flow
```mermaid
graph TD
    subgraph "Frontend Space (React)"
        A["ProfileSwitcher.tsx"] -- "invoke('apply_profile')" --> B["profiles.ts"]
    end

    subgraph "Tauri IPC Command Layer (Rust)"
        B -- "apply_profile()" --> C["commands/profile.rs"]
        C -- "ProfileService::apply()" --> D["ProfilePayload"]
    end

    subgraph "Backend Service Space (Rust)"
        D -- "Extract Slot" --> E["ProfileScope apps()"]
        
        E -- "Provider ID" --> F["ProviderService::switch()"]
        E -- "MCP IDs" --> G["McpService::toggle_app_locked()"]
        E -- "Skill IDs" --> H["SkillService::toggle_app()"]
        E -- "Prompt ID" --> I["PromptService::enable_prompt()"]
        
        F --> J["Live Config Sync"]
        G --> J
        H --> J
        I --> J
    end

    subgraph "Persistence Space (SQLite)"
        D -.-> K["profiles"]
        F -.-> L["providers"]
        G -.-> M["mcp_servers"]
    end
```
Sources: `[src-tauri/src/services/profile.rs:8-15]`, `[src-tauri/src/commands/profile.rs:191-214]`, `[src/components/profiles/ProfileSwitcher.tsx:87-92]`, `[src/lib/api/profiles.ts:99-101]()`

## Database Schema

Profiles are stored in the `profiles` table. The `current_profile_id` is tracked per scope in the `settings` table using a key-value format (e.g., `current_profile_id_claude`) `[src-tauri/src/database/dao/profiles.rs:11-16]()`.

```sql
CREATE TABLE IF NOT EXISTS profiles (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    payload TEXT NOT NULL, -- JSON ProfilePayload string
    sort_order INTEGER,
    created_at INTEGER,
    updated_at INTEGER
);
```
Sources: `[src-tauri/src/database/dao/profiles.rs:11-28]()`

## Implementation Details

### Profile Service
The `ProfileService` is the core orchestrator. Key responsibilities include:
- **`snapshot_current`**: Captures the current active provider, enabled MCPs, enabled skills, and active prompt for the given scope `[src-tauri/src/services/profile.rs:197-200]()`.
- **`apply`**: Orchestrates the transition from the current state to the snapshot state. It calculates the minimal toggle set to avoid redundant file operations `[src-tauri/src/services/profile.rs:171-174]()`.
- **`merge_scope_from`**: When updating a profile, it only overwrites slots for the active scope, preserving snapshots for other scopes `[src-tauri/src/services/profile.rs:139-140]()`.

Sources: `[src-tauri/src/services/profile.rs:139-200]()`

### Best-Effort Semantics
During application, the service collects errors into a warnings vector. This ensures that if a provider has been deleted or an MCP server is misconfigured, the rest of the project environment is still restored `[src-tauri/src/services/profile.rs:14-15]()`. The frontend displays these warnings via toast notifications `[src/lib/query/profiles.ts:134-141]()`.

Sources: `[src-tauri/src/services/profile.rs:14-15]`, `[src/lib/query/profiles.ts:134-141]()`

### Event Emission
After a profile is successfully applied, the backend emits two events to the frontend `[src-tauri/src/commands/profile.rs:63-93]()`:
1. `provider-switched`: Notifies the UI to refresh the active provider and proxy status.
2. `profile-applied`: Updates the active project name in the `ProfileSwitcher`.

Additionally, the `apply_profile` command handles coordination with task locks and tray menu refreshes `[src-tauri/src/commands/profile.rs:63-134]()`.

Sources: `[src-tauri/src/commands/profile.rs:63-134]()`

## User Interface

### ProfileSwitcher
Located in the application header, the `ProfileSwitcher` `[src/components/profiles/ProfileSwitcher.tsx:64]()` provides:
- A list of all available projects.
- Indicators for whether a project has a snapshot for the current scope `[src/components/profiles/ProfileSwitcher.tsx:159-163]()`.
- Quick actions to create a new project from the current state `[src/components/profiles/ProfileSwitcher.tsx:170-180]()`.

Sources: `[src/components/profiles/ProfileSwitcher.tsx:64-180]()`

### ProfileManageDialog
The `ProfileManageDialog` `[src/components/profiles/ProfileManageDialog.tsx:38]()` allows users to rename existing profiles `[src/components/profiles/ProfileManageDialog.tsx:63-67]()` and delete profiles `[src/components/profiles/ProfileManageDialog.tsx:69-73]()`.

Sources: `[src/components/profiles/ProfileManageDialog.tsx:38-73]()`

### Integration with Code Entities

Title: UI to Service Mapping
```mermaid
classDiagram
    class ProfileSwitcher {
        +string activeApp
        +handleApply(id)
        +handleCreate()
    }
    class ProfileManageDialog {
        +boolean isOpen
        +saveRename()
        +handleConfirm()
    }
    class ProfileService {
        +snapshot_current(state, scope)
        +apply(state, id, scope)
        +update(state, id, name, resnapshot, scope)
    }
    class ProfilePayload {
        +PerApp providers
        +PerApp mcp
        +PerApp skills
        +PerApp prompts
    }
    class Database {
        +get_all_profiles()
        +save_profile(profile)
        +get_current_profile_id(scope)
        +set_current_profile_id(scope, id)
    }

    ProfileSwitcher --> ProfileService : "invoke commands"
    ProfileManageDialog --> ProfileService : "invoke update/delete"
    ProfileService --> ProfilePayload : "serializes/deserializes"
    ProfileService --> Database : "persists state"
```
Sources: `[src/components/profiles/ProfileSwitcher.tsx:37-41]`, `[src/components/profiles/ProfileManageDialog.tsx:38-46]`, `[src-tauri/src/services/profile.rs:193-196]`, `[src-tauri/src/database/dao/profiles.rs:30-135]()`

## Best-Effort Apply Logic
When `apply` is called, the system performs the following steps:
1. **Provider Switch**: Calls `ProviderService::switch`. If the provider is missing, it adds a warning.
2. **MCP Reconciliation**: Compares target IDs with current IDs and calls `McpService::toggle_app_locked` only for the difference.
3. **Skill Reconciliation**: Similar to MCP, it calls `SkillService::toggle_app` to sync the local skill directory.
4. **Prompt Activation**: Calls `PromptService::enable_prompt` to update configuration files.

Sources: `[src-tauri/src/services/profile.rs:171-191]`, `[src-tauri/src/commands/profile.rs:208-221]()`

---

# Page: Session and Usage Tracking

# Session and Usage Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/session_manager.rs](src-tauri/src/commands/session_manager.rs)
- [src-tauri/src/commands/session_manager_tests.rs](src-tauri/src/commands/session_manager_tests.rs)
- [src-tauri/src/commands/usage.rs](src-tauri/src/commands/usage.rs)
- [src-tauri/src/lightweight.rs](src-tauri/src/lightweight.rs)
- [src-tauri/src/services/exchange_rates.rs](src-tauri/src/services/exchange_rates.rs)
- [src-tauri/src/services/mod.rs](src-tauri/src/services/mod.rs)
- [src-tauri/src/session_manager/cache.rs](src-tauri/src/session_manager/cache.rs)
- [src-tauri/src/session_manager/model.rs](src-tauri/src/session_manager/model.rs)
- [src/components/usage/UsageDisplaySection.tsx](src/components/usage/UsageDisplaySection.tsx)
- [src/components/usage/UsagePage.tsx](src/components/usage/UsagePage.tsx)
- [src/components/usage/format.ts](src/components/usage/format.ts)
- [src/hooks/useAutoExchangeRates.ts](src/hooks/useAutoExchangeRates.ts)

</details>



This page provides a high-level overview of the observability and history features in CC Switch. These features enable users to browse previous AI chat sessions across multiple managed applications, monitor token usage, calculate costs with custom exchange rates and model pricing, track subscription quotas, and monitor endpoint health. 

As a parent page, this document outlines the architecture and components at a macro level. For deep technical details, refer to the linked child pages.

---

## 8.1. Session Manager

The Session Manager provides a unified interface for browsing conversation history across supported AI CLI tools (Claude Code, Codex, Gemini, OpenCode, OpenClaw, Hermes, Grok Build, and Pi). It handles JSONL and SQLite log parsing, caching via `TranscriptCache`, full-text search, and session deletion.

### Session Architecture and Code Mapping

```mermaid
graph TD
    subgraph "Frontend (Natural Language Space)"
        SMP["SessionManagerPage"]
        SMI["SessionMessageItem"]
        TOC["SessionToc"]
    end

    subgraph "Backend (Code Entity Space)"
        SM_CMD["list_sessions (session_manager.rs)"]
        LM_CMD["get_session_messages (session_manager.rs)"]
        CACHE["TranscriptCache (cache.rs)"]
        MODEL["SessionMessage (model.rs)"]
    end

    subgraph "Local Filesystems"
        CL["~/.claude/projects/*.jsonl"]
        CX["~/.codex/sessions/*.jsonl"]
    end

    SMP -- "list_sessions" --> SM_CMD
    SMP -- "get_session_messages" --> LM_CMD
    LM_CMD -- "load_transcript" --> CACHE
    CACHE -- "parse messages" --> MODEL
    MODEL --> SMI
    TOC -- "anchor navigation" --> SMI
    SM_CMD -- "scan files" --> CL
    SM_CMD -- "scan sessions" --> CX
```
Title: "Session Manager Architecture"
Sources: [src-tauri/src/commands/session_manager.rs:15-38](), [src-tauri/src/session_manager/model.rs:11-36](), [src-tauri/src/session_manager/cache.rs:205-206]()

The backend exposes Tauri commands like `list_sessions` and `stream_session_messages` to stream parsed conversation chunks efficiently to the frontend without blocking the main event loop [src-tauri/src/commands/session_manager.rs:16-87]().

For details, see [Session Manager](#8.1).

Sources: [src-tauri/src/commands/session_manager.rs:16-87](), [src-tauri/src/session_manager/model.rs:11-36](), [src-tauri/src/session_manager/cache.rs:205-206]()

---

## 8.2. Usage Query System

The Usage Query System tracks API consumption, calculates costs, manages exchange rates, and provides daily trends. It aggregates data from both live proxy request logs and per-app session importers.

### Usage Data Flow and Currency Conversion

```mermaid
graph LR
    subgraph "Data Sources"
        Proxy["ProxyService (Live Traffic)"]
        Importer["Per-App Session Importers"]
    end

    subgraph "Persistence and Logic"
        DB["Database Usage Queries (usage.rs)"]
        EX["Exchange Rate Service (exchange_rates.rs)"]
    end

    subgraph "Frontend UI"
        UP["UsagePage (UsagePage.tsx)"]
        UD["UsageDashboard"]
        FS["UsageDisplaySection (format.ts)"]
    end

    Proxy -- "log request" --> DB
    Importer -- "sync usage" --> DB
    DB -- "get_usage_summary" --> UD
    EX -- "fetch_usd_rates" --> FS
    FS -- "resolveMoneyDisplay" --> UD
```
Title: "Usage Data Flow and Conversion"
Sources: [src-tauri/src/commands/usage.rs:23-42](), [src-tauri/src/services/exchange_rates.rs:103-136](), [src/components/usage/UsagePage.tsx:15-54](), [src/components/usage/format.ts:187-200]()

Users can view breakdowns by date, model, and application type. Currency formatting utilities handle real-time conversion between USD (stored base currency) and local display currencies (CNY, EUR, JPY, TWD, TRY) using manual rates or auto-synced exchange APIs [src/components/usage/format.ts:25-45](), [src-tauri/src/services/exchange_rates.rs:103-136]().

For details, see [Usage Query System](#8.2).

Sources: [src-tauri/src/commands/usage.rs:23-97](), [src-tauri/src/services/exchange_rates.rs:103-136](), [src/components/usage/UsagePage.tsx:15-54](), [src/components/usage/format.ts:25-220]()

---

## 8.3. Model Pricing Configuration

Model pricing configuration governs how token consumption translates into estimated costs. The backend maintains pricing tables that map model IDs to input, output, cache read, and cache creation costs per million tokens [src-tauri/src/commands/usage.rs:184-237]().

The system integrates with remote metadata sources (such as `models.dev`) to auto-sync pricing defaults while allowing users to override values through the pricing edit modal and custom pricing storage.

For details, see [Model Pricing Configuration](#8.3).

Sources: [src-tauri/src/commands/usage.rs:184-237]()

---

## 8.4. Endpoint Speed Testing and Health Monitoring

Endpoint speed testing evaluates candidate provider URLs for latency and responsiveness. The background stream check service measures Time to First Token (TTFT) and overall round-trip duration.

Health monitoring detects degraded states, tracks error codes (such as rate limits or upstream timeouts), and surfaces health badges in the provider UI to empower automatic failover mechanisms.

For details, see [Endpoint Speed Testing and Health Monitoring](#8.4).

Sources: [src-tauri/src/services/mod.rs:57-63]()

---

## 8.5. Subscription and Quota Tracking

Subscription and quota tracking queries account limits directly from vendor APIs across supported platforms (Claude, Codex/ChatGPT, GitHub Copilot, Grok/xAI, Antigravity, Kimi, and coding plans). 

Quota footers and the account plan UI aggregate remaining limits, reset timers, and tier statuses, providing a comprehensive view of active subscriptions within CC Switch.

For details, see [Subscription and Quota Tracking](#8.5).

Sources: [src-tauri/src/services/mod.rs:39-41]()

---

# Page: Session Manager

# Session Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/session_manager.rs](src-tauri/src/commands/session_manager.rs)
- [src-tauri/src/commands/session_manager_tests.rs](src-tauri/src/commands/session_manager_tests.rs)
- [src-tauri/src/lightweight.rs](src-tauri/src/lightweight.rs)
- [src-tauri/src/session_manager/cache.rs](src-tauri/src/session_manager/cache.rs)
- [src-tauri/src/session_manager/mod.rs](src-tauri/src/session_manager/mod.rs)
- [src-tauri/src/session_manager/model.rs](src-tauri/src/session_manager/model.rs)
- [src-tauri/src/session_manager/providers/kimi.rs](src-tauri/src/session_manager/providers/kimi.rs)
- [src/components/hermes/HermesMemoryPanel.tsx](src/components/hermes/HermesMemoryPanel.tsx)
- [src/components/mcp/McpFormModal.tsx](src/components/mcp/McpFormModal.tsx)
- [src/components/prompts/PiNativePromptResources.tsx](src/components/prompts/PiNativePromptResources.tsx)
- [src/components/prompts/PromptFormPanel.tsx](src/components/prompts/PromptFormPanel.tsx)
- [src/components/sessions/SessionItem.tsx](src/components/sessions/SessionItem.tsx)
- [src/components/sessions/reader/SessionImageLightbox.tsx](src/components/sessions/reader/SessionImageLightbox.tsx)
- [src/components/sessions/reader/SessionReaderHeader.tsx](src/components/sessions/reader/SessionReaderHeader.tsx)
- [src/components/sessions/utils.ts](src/components/sessions/utils.ts)
- [src/components/skills/RepoManagerPanel.tsx](src/components/skills/RepoManagerPanel.tsx)
- [src/components/ui/dialog.tsx](src/components/ui/dialog.tsx)
- [src/tray-panel/TrayPanel.tsx](src/tray-panel/TrayPanel.tsx)

</details>



## Purpose and Scope

The Session Manager provides a unified interface for browsing, searching, and managing conversation history across all supported AI CLI tools: **Claude Code**, **Codex**, **Gemini CLI**, **OpenCode**, **OpenClaw**, **Hermes**, **Grok Build**, **Pi**, and **MiniMax Code** (`mcode`) [src/components/sessions/utils.ts:8-19](). The backend parses JSONL (JSON Lines) files, legacy JSON documents, and SQLite state databases in parallel, while the React frontend implements virtualized list rendering, full-text search indexing, table-of-contents (TOC) navigation, and batch deletion semantics [src-tauri/src/session_manager/mod.rs:56-96](), [src/components/sessions/SessionManagerPage.tsx:1-1464]().

**Sources:** [src/components/sessions/utils.ts:8-19](), [src-tauri/src/session_manager/mod.rs:56-96](), [src/components/sessions/SessionManagerPage.tsx:1-1464]()

---

## Session Storage and Data Sources

CC Switch aggregates session transcripts from application-specific data directories and formats:

| Application | Data Source Location | Storage Format |
|------------|----------------------|----------------|
| **Claude Code** | `~/.claude/projects/` | `.jsonl` |
| **Codex** | `~/.codex/sessions/` & `archived_sessions/` | `.jsonl` + SQLite / State DBs |
| **Gemini CLI** | `~/.gemini/tmp/[project]/chats/` | `.json` / `.jsonl` |
| **OpenCode** | `$XDG_DATA_HOME/opencode/storage/` or `opencode.db` | `.jsonl` + SQLite (`session`, `session_v2`) |
| **OpenClaw** | `~/.openclaw/agents/[agent]/sessions/` | `.jsonl` + `sessions.json` index |
| **Hermes** | `~/.hermes/state.db` & `sessions/` | SQLite (`state.db`) + `.jsonl` |
| **Grok Build** | `~/.grok/sessions/` & `archived_sessions/` | `.jsonl` |
| **Pi** | `~/.pi/agent/sessions/` | `.jsonl` |
| **MiniMax Code** | `~/.minimax` | External Runtime State |

**Sources:** [src-tauri/src/session_manager/mod.rs:56-96](), [src/components/sessions/utils.ts:27-37](), [src-tauri/src/session_manager/providers/codex.rs:62-68](), [src-tauri/src/session_manager/providers/gemini.rs:19-24](), [src-tauri/src/session_manager/providers/opencode.rs:19-36](), [src-tauri/src/session_manager/providers/hermes.rs:20-26]()

---

## Architecture and Data Flow

The session management subsystem bridges frontend React components (`SessionManagerPage`, `SessionItem`, `SessionReaderHeader`, `SessionImageLightbox`) with Rust backend provider modules via Tauri IPC commands (`list_sessions`, `get_session_messages`, `stream_session_messages`, `get_session_block_content`, `get_session_image`, `reveal_session_path`, `launch_session_terminal`) [src/components/sessions/SessionManagerPage.tsx:1-1464](), [src-tauri/src/commands/session_manager.rs:15-190]().

### System Data Flow and Entity Mapping

Title: SessionDataFlowArchitecture
```mermaid
graph TD
    subgraph "Frontend_Space"
        SMP["SessionManagerPage.tsx"]
        SI["SessionItem.tsx"]
        SRHeader["SessionReaderHeader.tsx"]
        Lightbox["SessionImageLightbox.tsx"]
    end

    subgraph "Tauri_IPC_Bridge"
        CmdScan["list_sessions"]
        CmdLoad["get_session_messages"]
        CmdStream["stream_session_messages"]
        CmdBlock["get_session_block_content"]
        CmdImage["get_session_image"]
        CmdLaunch["launch_session_terminal"]
    end

    subgraph "Backend_Code_Entity_Space"
        Mod["session_manager/mod.rs"]
        ParallelScan["std::thread::scope"]
        CmdHandler["commands/session_manager.rs"]
        
        subgraph "Provider_Parsers"
            CodexMod["providers/codex.rs"]
            ClaudeMod["providers/claude.rs"]
            OpenCodeMod["providers/opencode.rs"]
            HermesMod["providers/hermes.rs"]
            GeminiMod["providers/gemini.rs"]
            OpenClawMod["providers/openclaw.rs"]
        end
    end

    subgraph "Storage_Layer"
        Files[".jsonl / .json Log Files"]
        SQLiteDB["SQLite Databases state.db"]
    end

    SMP -- "useSessionsQuery" --> CmdScan
    SRHeader -- "stream/load" --> CmdStream & CmdLoad
    Lightbox -- "get_session_image" --> CmdImage
    
    CmdScan --> CmdHandler --> Mod
    Mod --> ParallelScan
    ParallelScan --> CodexMod & ClaudeMod & OpenCodeMod & HermesMod & GeminiMod & OpenClawMod
    
    CodexMod & ClaudeMod & OpenClawMod & GeminiMod --> Files
    OpenCodeMod --> Files & SQLiteDB
    HermesMod --> SQLiteDB & Files
```
**Sources:** [src/components/sessions/SessionManagerPage.tsx:1-63](), [src-tauri/src/commands/session_manager.rs:15-190](), [src-tauri/src/session_manager/mod.rs:56-122]()

---

## Backend Implementation & Parsing Strategies

### Parallel Scanning Strategy
To eliminate blocking UI threads when scanning thousands of conversational logs across multiple apps, `scan_sessions` in `src-tauri/src/session_manager/mod.rs` uses `std::thread::scope` to spawn concurrent directory traversals for each provider module [src-tauri/src/session_manager/mod.rs:56-88](). All discovered `SessionMeta` structures are aggregated and sorted in descending order of activity (`last_active_at` falling back to `created_at`) [src-tauri/src/session_manager/mod.rs:89-95]().

### Hybrid SQLite and File Parsing
Several providers maintain both flat-file logs and SQLite state stores:
- **OpenCode**: Merges legacy JSON/JSONL files (`scan_sessions_json`) with newer SQLite databases (`scan_sessions_sqlite`), enforcing SQLite precedence on ID collisions [src-tauri/src/session_manager/providers/opencode.rs:83-107](). SQLite sources use URIs formatted as `sqlite:<db_path>:<session_id>` [src-tauri/src/session_manager/providers/opencode.rs:128-139]().
- **Hermes**: Combines rows scanned from `state.db` with transcript files in `sessions/`, giving SQLite records priority [src-tauri/src/session_manager/providers/hermes.rs:30-53]().

### Head-Tail JSONL Parsing
To optimize performance on large conversation logs without loading entire files into memory, the backend employs a head-tail parsing strategy via `read_head_tail_lines`:
1. **Head Lines (First 10 lines)**: Extracts initialization metadata such as `sessionId`, `cwd`, `created_at`, and the first genuine user message to act as a title fallback [src-tauri/src/session_manager/providers/claude.rs:95-151]().
2. **Tail Lines (Last 30 lines)**: Scans in reverse order to capture `last_active_at`, custom titles (`custom-title`), and the latest conversational summary [src-tauri/src/session_manager/providers/claude.rs:153-186]().
3. **Caching**: Parsed results are guarded by `FileParseCache`, bypassing re-parsing for unchanged files during subsequent scans [src-tauri/src/session_manager/providers/claude.rs:35-44]().

**Sources:** [src-tauri/src/session_manager/mod.rs:56-96](), [src-tauri/src/session_manager/providers/claude.rs:87-186](), [src-tauri/src/session_manager/providers/opencode.rs:83-107](), [src-tauri/src/session_manager/providers/hermes.rs:30-53]()

---

## Frontend UI and Interaction Features

### Full-Text Search and Filtering
The `SessionManagerPage` integrates with custom search hooks to provide real-time query filtering over session metadata and transcripts [src/components/sessions/SessionManagerPage.tsx:18](). Matched substrings are dynamically highlighted. Sessions can be filtered by specific application ID or viewed across all enabled sources (`appFilter = "all"`) [src-tauri/src/session_manager/utils.ts:9-19]().

### Virtualized Navigation and TOC
- **Virtualization**: Built with `@tanstack/react-virtual` (`useVirtualizer`), the list efficiently renders large collections of session items and time/project grouping headers [src/components/sessions/SessionManagerPage.tsx:4-8, 122-123]().
- **Group Modes**: Sessions can be grouped either by time buckets (`today`, `yesterday`, `thisWeek`, `earlier`) or by project directory (`groupSessionsByProject`), remembering expansion state in `localStorage` [src/components/sessions/utils.ts:51-56, 163-194](), [src/components/sessions/SessionManagerPage.tsx:65-96, 151-187]().

### Session Reader UI and Lightbox
- **SessionReaderHeader**: Manages session navigation (previous/next), launch in terminal (`launch_session_terminal`), markdown copying/exporting, and reloading [src/components/sessions/reader/SessionReaderHeader.tsx:66-108]().
- **SessionImageLightbox**: Provides a dedicated modal dialog (`DialogContent`, `DialogTitle`) for inspecting conversation images with 100% actual size toggling, fit-to-window scaling, and direct clipboard copying (`copyImage` using `createImageBitmap` and `ClipboardItem`) [src/components/sessions/reader/SessionImageLightbox.tsx:30-145]().

### Session Deletion
Sessions can be deleted individually from row actions or in batch via Selection Mode [src/components/sessions/SessionManagerPage.tsx:154-162](). The Tauri backend executes `delete_session` or `delete_sessions`, unlinking sidecars and purging the corresponding entries from the `FileParseCache` [src-tauri/src/session_manager/mod.rs:150-193](). Providers like MiniMax Code (`mcode`) explicitly forbid file deletion via CC Switch, delegating removal to the upstream tool runtime [src-tauri/src/session_manager/mod.rs:167-172](), [src/components/sessions/utils.ts:39-41]().

**Sources:** [src/components/sessions/SessionManagerPage.tsx:1-187](), [src/components/sessions/reader/SessionReaderHeader.tsx:66-108](), [src/components/sessions/reader/SessionImageLightbox.tsx:30-145](), [src-tauri/src/commands/session_manager.rs:123-190](), [src-tauri/src/session_manager/mod.rs:150-193](), [src/components/sessions/utils.ts:39-56, 163-194]()

---

# Page: Usage Query System

# Usage Query System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/usage.rs](src-tauri/src/commands/usage.rs)
- [src-tauri/src/database/backup.rs](src-tauri/src/database/backup.rs)
- [src-tauri/src/database/mod.rs](src-tauri/src/database/mod.rs)
- [src-tauri/src/services/exchange_rates.rs](src-tauri/src/services/exchange_rates.rs)
- [src-tauri/src/services/mod.rs](src-tauri/src/services/mod.rs)
- [src-tauri/src/services/session_usage.rs](src-tauri/src/services/session_usage.rs)
- [src-tauri/src/services/session_usage_codex.rs](src-tauri/src/services/session_usage_codex.rs)
- [src-tauri/src/services/session_usage_gemini.rs](src-tauri/src/services/session_usage_gemini.rs)
- [src-tauri/src/services/session_usage_omp.rs](src-tauri/src/services/session_usage_omp.rs)
- [src-tauri/src/services/session_usage_opencode.rs](src-tauri/src/services/session_usage_opencode.rs)
- [src-tauri/src/services/session_usage_pi.rs](src-tauri/src/services/session_usage_pi.rs)
- [src-tauri/src/services/usage_cache.rs](src-tauri/src/services/usage_cache.rs)
- [src-tauri/src/services/usage_stats.rs](src-tauri/src/services/usage_stats.rs)
- [src-tauri/src/usage_events.rs](src-tauri/src/usage_events.rs)
- [src/components/usage/UsageDisplaySection.tsx](src/components/usage/UsageDisplaySection.tsx)
- [src/components/usage/UsagePage.tsx](src/components/usage/UsagePage.tsx)
- [src/components/usage/format.ts](src/components/usage/format.ts)
- [src/hooks/useAutoExchangeRates.ts](src/hooks/useAutoExchangeRates.ts)
- [src/hooks/useUsageAutoRefresh.ts](src/hooks/useUsageAutoRefresh.ts)
- [src/hooks/useUsageEventBridge.ts](src/hooks/useUsageEventBridge.ts)
- [src/lib/api/usage.ts](src/lib/api/usage.ts)
- [src/lib/windowActivity.ts](src/lib/windowActivity.ts)
- [tests/hooks/useUsageAutoRefresh.test.tsx](tests/hooks/useUsageAutoRefresh.test.tsx)
- [tests/hooks/useUsageEventBridge.test.tsx](tests/hooks/useUsageEventBridge.test.tsx)
- [tests/lib/windowActivity.test.ts](tests/lib/windowActivity.test.ts)

</details>



## Purpose and Scope

The Usage Query System tracks API request metrics (token usage, execution costs, latency, and throughput) and provides robust querying and aggregation capabilities for AI CLI tools and proxy traffic. It enables users to monitor consumption across multiple AI applications, calculate costs using configurable pricing rules, perform daily rollups, check token balances, synchronize exchange rates, and inspect request logs through the Usage Dashboard.

The system integrates three primary ingestion paths:
1. **Passive Session Tracking**: Automatically parses local CLI session log files (`.jsonl` / `.json`) for apps like Claude Code, Codex, Gemini CLI, OpenCode, Grok Build, Pi, Oh My Pi (`omp`), and MiniMax Code (`mcode`) [src-tauri/src/services/session_usage.rs:1-10](), [src-tauri/src/services/session_usage_codex.rs:1-15](), [src-tauri/src/services/session_usage_pi.rs:1-15](), [src-tauri/src/services/session_usage_omp.rs:1-37]().
2. **Active Proxy Logging**: Intercepts live requests traversing the built-in local proxy server, extracting granular token metrics and response latencies via `UsageLogger::log_request` [src-tauri/src/proxy/usage/logger.rs:95-101]().
3. **Active Balance, Exchange Rates, and Pricing Queries**: Fetches live quota/balance status, synchronizes exchange rates, and maps model pricing matrices from external definitions [src/lib/api/usage.ts:167-219]().

Sources: [src/types/usage.ts:1-120](), [src-tauri/src/services/usage_stats.rs:1-41](), [src-tauri/src/services/session_usage_omp.rs:1-37]()

---

## System Architecture and Data Flow

The architecture decouples raw ingestion from analytical aggregation and presentation. Data from proxy streams and CLI session logs converge into the SQLite `proxy_request_logs` table, which serves as the source of truth for all downstream queries and dashboard indicators.

```mermaid
graph TB
    subgraph "Ingestion Sources"
        SessionFiles["CLI Session Logs<br/>(~/.claude, ~/.codex, ~/.pi, ~/.omp)"]
        ProxyTraffic["Live Proxy Stream<br/>(Axum/Hyper Handler)"]
    end

    subgraph "Backend Processing Space [src-tauri/src/services/]"
        SessionSync["sync_all_unlocked()<br/>session_usage.rs"]
        PiParser["sync_flavor()<br/>session_usage_pi.rs"]
        OmpParser["sync_omp_usage()<br/>session_usage_omp.rs"]
        Logger["UsageLogger::log_request()<br/>logger.rs"]
        Calculator["CostCalculator<br/>calculator.rs"]
    end

    subgraph "Storage Space [SQLite Database]"
        LogsTable["proxy_request_logs"]
        PricingTable["model_pricing"]
        SyncTable["session_log_sync"]
    end

    subgraph "Presentation Space [src/components/usage/]"
        Dashboard["UsageDashboard.tsx"]
        Hero["UsageHero.tsx"]
        Trend["UsageTrendChart.tsx"]
        Table["RequestLogTable.tsx"]
    end

    SessionFiles -->|"Incremental Sync"| SessionSync
    SessionSync --> PiParser
    SessionSync --> OmpParser
    ProxyTraffic -->|"Intercept Request"| Logger
    
    SessionSync --> Calculator
    Logger --> Calculator
    Calculator -->|"Write Cost/Tokens"| LogsTable
    
    LogsTable -->|"SQL Aggregations"| Dashboard
    Dashboard --> Hero
    Dashboard --> Trend
    Dashboard --> Table
    PricingTable --> Calculator
    SessionSync --> SyncTable
```

Sources: [src-tauri/src/services/usage_stats.rs:1-100](), [src-tauri/src/services/session_usage.rs:133-174](), [src-tauri/src/services/session_usage_omp.rs:83-85]()

---

## Code Entity Mapping and IPC Bridge

User interactions on the React frontend invoke Tauri IPC commands in `src-tauri/src/commands/usage.rs` which are dispatched to Rust service functions interacting directly with SQLite DAOs.

```mermaid
graph LR
    subgraph "Frontend Layer [src/lib/api/usage.ts]"
        API_Summary["usageApi.get_usage_summary()"]
        API_Logs["usageApi.getRequestLogs()"]
        API_Sync["usageApi.syncSessionUsage()"]
        API_Pricing["usageApi.getModelPricing()"]
    end

    subgraph "Tauri IPC Commands [src-tauri/src/commands/usage.rs]"
        CmdSummary["get_usage_summary()"]
        CmdLogs["get_request_logs()"]
        CmdSync["sync_session_usage()"]
        CmdPricing["get_model_pricing()"]
    end

    subgraph "Backend Services [src-tauri/src/services/]"
        SvcUsageStats["Database::get_usage_summary<br/>usage_stats.rs"]
        SvcLogger["UsageLogger<br/>logger.rs"]
        SvcSync["sync_all_unlocked<br/>session_usage.rs"]
        SvcPricing["model_pricing::sync_local_model_pricing"]
    end

    API_Summary -->|"invoke('get_usage_summary')"| CmdSummary
    API_Logs -->|"invoke('get_request_logs')"| CmdLogs
    API_Sync -->|"invoke('sync_session_usage')"| CmdSync
    API_Pricing -->|"invoke('get_model_pricing')"| CmdPricing

    CmdSummary --> SvcUsageStats
    CmdLogs --> SvcUsageStats
    CmdSync --> SvcSync
    CmdPricing --> SvcPricing
```

Sources: [src/lib/api/usage.ts:22-238](), [src-tauri/src/commands/usage.rs:23-183](), [src-tauri/src/services/usage_stats.rs:1-50]()

---

## Data Model & Types

### Request Log Structure
The core tracking entity is represented as `RequestLog` in TypeScript and `RequestLogDetail` in Rust.

| Field Name | Type | Description |
| :--- | :--- | :--- |
| `requestId` | `string` | Unique identifier (`session:{message_id}` or `codex_session:thread-v1`) |
| `providerId` | `string` | Identifier of the provider handling the request |
| `appType` | `string` | Target client app (`claude`, `codex`, `gemini`, `opencode`, `grokbuild`, `pi`, `omp`, `mcode`) |
| `model` | `string` | Model name reported by response or session log |
| `pricingModel` | `string` | Normalized model ID used for cost lookup in `model_pricing` |
| `inputTokens` | `number` | Input token count |
| `outputTokens` | `number` | Output token count |
| `cacheReadTokens` | `number` | Tokens retrieved from cache |
| `cacheCreationTokens` | `number` | Tokens written to cache |
| `totalCostUsd` | `string` | Calculated cost in USD |
| `dataSource` | `string` | Origin source: `proxy`, `session_log`, `pi_session`, `omp_session`, or `backfill` |
| `latencyMs` | `number` | Total request latency in milliseconds |
| `firstTokenMs` | `number` | Time-to-first-token (TTFT) latency if available |

Sources: [src/types/usage.ts:10-37](), [src-tauri/src/proxy/usage/logger.rs:61-87](), [src-tauri/src/services/session_usage_pi.rs:65-72]()

### Summary and Aggregation Structures
Aggregated summaries use the `UsageSummary` and `ProviderStats` structs to expose metrics to the dashboard:

```rust
pub struct UsageSummary {
    pub total_requests: u64,
    pub total_cost: String,
    pub total_input_tokens: u64,
    pub total_output_tokens: u64,
    pub total_cache_creation_tokens: u64,
    pub total_cache_read_tokens: u64,
    pub success_rate: f32,
    pub real_total_tokens: u64,
    pub cache_hit_rate: f64,
}
```
Sources: [src-tauri/src/services/usage_stats.rs:20-37](), [src/types/usage.ts:84-96]()

---

## Cost Calculation & Token Semantics

### Cache Normalization
Different upstream APIs report input token consumption with distinct semantics:
- **Fresh Input Semantics (`INPUT_TOKEN_SEMANTICS_FRESH`)**: Input tokens exclude cached portions. Used by native Anthropic Claude APIs.
- **Total Input Semantics (`INPUT_TOKEN_SEMANTICS_TOTAL`)**: Input tokens include cache reads (OpenAI-compatible APIs like Codex, Gemini, Grok Build). The system strips out `cacheReadTokens` to derive fresh input when needed via `getFreshInputTokens`.

The utility `derive_real_total_and_hit_rate` computes headline consumption:
$$\text{Real Total Tokens} = \text{Fresh Input} + \text{Output} + \text{Cache Creation} + \text{Cache Read}$$
$$\text{Cache Hit Rate} = \frac{\text{Cache Read}}{\text{Fresh Input} + \text{Cache Creation} + \text{Cache Read}}$$

Sources: [src-tauri/src/services/usage_stats.rs:47-63](), [src/types/usage.ts:237-250](), [src-tauri/src/services/sql_helpers.rs:1-10]()

### Pricing Engine
Pricing rules are stored in the `model_pricing` table, tracking per-million-token rates for input, output, cache read, and cache creation [src-tauri/src/commands/usage.rs:208-223](). Users can customize model pricing through the `PricingConfigPanel` component or sync automatically via `models.dev` configuration settings [src/lib/api/usage.ts:167-208]().

Sources: [src-tauri/src/commands/usage.rs:184-233](), [src-tauri/src/services/model_pricing.rs:1-50]()

---

## Session Tracking & Per-App Importers

Session log importers scan local directory trees to extract historical and real-time usage without requiring active proxying.

### Importer Implementations
- **Claude Code (`session_usage.rs`)**: Scans `~/.claude/projects/**/*.jsonl` files, extracting assistant response blocks and deduplicating via `session:{message_id}` [src-tauri/src/services/session_usage.rs:1-15]().
- **Codex (`session_usage_codex.rs`)**: Parses session files under `~/.codex/sessions/`, tracking cumulative token counters across turn contexts and computing delta increments (`DeltaTokens`) for each tool call or response turn [src-tauri/src/services/session_usage_codex.rs:1-15]().
- **Gemini CLI (`session_usage_gemini.rs`)**: Reads session logs from `~/.gemini/tmp/*/chats/session-*.json(l)`, mapping independent per-message token metrics without state reconstruction [src-tauri/src/services/session_usage_gemini.rs:1-16]().
- **Pi (`session_usage_pi.rs`)**: Implements the `Flavor` struct parsing Pi's JSONL session format (`pi_session`), tracking incremental revisions, dedup ledgers, and subagent tool results [src-tauri/src/services/session_usage_pi.rs:58-110]().
- **Oh My Pi (`session_usage_omp.rs`)**: Shares Pi's JSONL parsing engine (`omp_session`) but handles OMP-specific title slots (`TITLE_SLOT_PROBE_BYTES = 4096`), model usage carriers for auto-thinking judges, and root-sharing detection with Pi [src-tauri/src/services/session_usage_omp.rs:1-64]().

The synchronization engine uses a pre-fetched cursor table (`session_log_sync`) to skip unmodified files and prevent duplicate insertions [src-tauri/src/services/session_usage.rs:76-122]().

Sources: [src-tauri/src/services/session_usage.rs:71-174](), [src-tauri/src/services/session_usage_pi.rs:58-110](), [src-tauri/src/services/session_usage_omp.rs:1-85]()

---

## Usage Event Bridge & Auto-Refresh Mechanics

To avoid continuous polling while keeping the usage dashboard synchronized, CC Switch utilizes a real-time event bridge combined with foreground window activity monitoring.

### 1. Backend Event Bridge (`usage_events.rs`)
When `proxy_request_logs` receives new entries (from proxy logging, session syncs, or startup rollups), the backend emits a `usage-log-recorded` Tauri event with a 200ms debounce window (`DEBOUNCE_WINDOW`) to prevent spamming frontend renderers during high-throughput streaming [src-tauri/src/usage_events.rs:1-71]().
- The backend uses an `AppHandle` injected via `OnceLock` during app setup [src-tauri/src/usage_events.rs:25-40]().
- `notify_log_recorded()` can be called safely from any thread without blocking [src-tauri/src/usage_events.rs:42-47]().

### 2. Frontend Event Bridge Hook (`useUsageEventBridge.ts`)
The React hook `useUsageEventBridge` listens to `usage-log-recorded` and immediately marks query keys under `usageKeys.all` as stale, triggering an active refetch only if the window is currently focused [src/hooks/useUsageEventBridge.ts:1-25](), [tests/hooks/useUsageEventBridge.test.tsx:22-41]().

### 3. Auto-Refresh & Rolling Ranges (`useUsageAutoRefresh.ts`)
The `useUsageAutoRefresh` hook manages periodic background session synchronization scans and rolling date boundaries (e.g. crossing midnight for "today" views) [src/hooks/useUsageAutoRefresh.ts:1-98](). It pauses automatically when the Tauri window is hidden or minimized via window activity listeners (`initializeWindowActivity` in `src/lib/windowActivity.ts`) [src/lib/windowActivity.ts:46-158]().

Sources: [src-tauri/src/usage_events.rs:1-81](), [src/hooks/useUsageEventBridge.ts:1-25](), [src/hooks/useUsageAutoRefresh.ts:1-98](), [src/lib/windowActivity.ts:46-158]()

---

## Exchange Rates & Balance Queries

CC Switch includes dedicated services for managing multi-currency exchange rates and querying real-time account balances/quotas across supported providers.
- **Exchange Rates (`exchange_rates.rs`)**: Automatically fetches and caches fiat exchange rates against USD to correctly format local currency representations in the usage dashboard.
- **Balance Queries**: Periodically or on-demand queries provider endpoints for token allowances, subscription status, and remaining credit limits.

Sources: [src-tauri/src/services/exchange_rates.rs:1-30](), [src/lib/api/usage.ts:167-238]()

---

## Speed Metrics & Performance Calculations

Provider and Model statistics include throughput metrics computed from request duration and Time-To-First-Token (TTFT) telemetry:

- **Exact Throughput (Proxy)**: Filtered by `speed_eligible_sql`, requiring `first_token_ms IS NOT NULL`, `output_tokens >= 100` (`SPEED_MIN_OUTPUT_TOKENS`), and a net generation duration greater than $100\text{ms}$ (`SPEED_MIN_GENERATION_MS`) [src-tauri/src/services/usage_stats.rs:143-155]().
- **Estimated Throughput (Session Logs)**: Filtered by `speed_estimate_eligible_sql`, applied to session-imported logs lacking precise TTFT data where latency is estimated from timestamps (`SPEED_ESTIMATE_MIN_OUTPUT_TOKENS = 200`, `SPEED_ESTIMATE_MIN_DURATION_MS = 1000`) [src-tauri/src/services/usage_stats.rs:161-174]().

Sources: [src-tauri/src/services/usage_stats.rs:116-174]()

---

## Dashboard & Frontend Observability

The Usage Dashboard (`UsageDashboard.tsx`) serves as the central control plane for analytics, organized into four primary operational tabs [src/components/usage/UsageDashboard.tsx:1-174]():
1. **Logs (`logs`)**: Paginated table (`RequestLogTable.tsx`) rendering individual request records, response codes, token breakdowns, and direct inspection drawers (`RequestDetailPanel.tsx`) [src/components/usage/UsageDashboard.tsx:47-51]().
2. **Providers (`providers`)**: Aggregated metrics per provider (`ProviderStatsTable.tsx`), tracking request count, total tokens, success rates, and average latencies [src/components/usage/UsageDashboard.tsx:48]().
3. **Models (`models`)**: Per-model consumption analysis (`ModelStatsTable.tsx`) detailing cost per request and volume distribution [src/components/usage/UsageDashboard.tsx:49]().
4. **Pricing (`pricing`)**: Pricing configuration management (`PricingConfigPanel.tsx`) for overriding custom rates or synchronizing with external sources [src/components/usage/UsageDashboard.tsx:50]().

Real-time updates are driven by the `useUsageEventBridge` hook, `useUsageAutoRefresh`, and React Query polling configurations [src/components/usage/UsageDashboard.tsx:3-41](), [src/hooks/useUsageEventBridge.ts:1-25]().

Sources: [src/components/usage/UsageDashboard.tsx:1-187](), [src/lib/query/usage.ts:1-50](), [src/hooks/useUsageAutoRefresh.ts:1-98]()

---

# Page: Model Pricing Configuration

# Model Pricing Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/services/model_pricing.rs](src-tauri/src/services/model_pricing.rs)
- [src/components/usage/PricingConfigPanel.tsx](src/components/usage/PricingConfigPanel.tsx)
- [src/components/usage/PricingEditModal.tsx](src/components/usage/PricingEditModal.tsx)
- [src/i18n/locales/tr.json](src/i18n/locales/tr.json)
- [src/lib/modelsDev.ts](src/lib/modelsDev.ts)
- [tests/components/HermesFormFields.test.tsx](tests/components/HermesFormFields.test.tsx)
- [tests/components/KimiProviderForm.test.tsx](tests/components/KimiProviderForm.test.tsx)
- [tests/components/ModelsDevAutoSyncPanel.test.tsx](tests/components/ModelsDevAutoSyncPanel.test.tsx)
- [tests/components/OpenCodeFormFields.test.tsx](tests/components/OpenCodeFormFields.test.tsx)
- [tests/components/PiProviderForm.test.tsx](tests/components/PiProviderForm.test.tsx)
- [tests/components/PricingConfigPanel.test.tsx](tests/components/PricingConfigPanel.test.tsx)
- [tests/hooks/useModelMetadataFill.test.tsx](tests/hooks/useModelMetadataFill.test.tsx)
- [tests/lib/modelsDevAutoSync.test.ts](tests/lib/modelsDevAutoSync.test.ts)

</details>



This page documents the technical implementation of the Model Pricing Configuration subsystem in CC Switch. The system manages token cost calculations for usage tracking, offering custom pricing overrides, `models.dev` catalog integration with automatic synchronization, persistent storage in local JSON files, and billing source configuration (request vs. response model selection) across routed AI CLI applications.

---

## 1. Storage and Backend Architecture

Model pricing definitions are persisted centrally on the local filesystem as a structured JSON file managed by the Rust backend.

- **Storage Path & Concurrency**: The file is stored at `model-pricing.json` within the application configuration directory (`src-tauri/src/services/model_pricing.rs`). Concurrent modifications are protected using a static lock primitive (`MODEL_PRICING_FILE_LOCK`).
- **Data Structures**: The backend defines `ModelPricingInfo` for individual model costs (measured per million tokens in USD for input, output, cache read, and cache creation) and `ModelsDevSyncConfig` for tracking auto-sync parameters (`src-tauri/src/services/model_pricing.rs`).
- **Validation**: All decimal fields are checked via `normalize_decimal` to guarantee non-negative numerical values using the `rust_decimal` crate (`src-tauri/src/services/model_pricing.rs`).

```mermaid
graph TD
    subgraph "Rust Backend Space"
        A["model_pricing.rs"] -->|Locks via| B["MODEL_PRICING_FILE_LOCK"]
        B -->|Writes atomically| C["model-pricing.json"]
        C -->|Defines| D["ModelPricingInfo"]
        C -->|Defines| E["ModelsDevSyncConfig"]
    end

    subgraph "Frontend UI Space"
        F["PricingEditModal.tsx"] -->|Mutates via| G["useUpdateModelPricing"]
        H["ModelsDevAutoSyncPanel.tsx"] -->|Saves via| I["saveModelsDevSyncConfig"]
    end

    G -.->|IPC Call| A
    I -.->|IPC Call| A

    classDef default font-family:monospace;
```
*Diagram 1: Backend Storage Architecture and IPC Boundaries.*

Sources: `src-tauri/src/services/model_pricing.rs`

---

## 2. Pricing Configuration Panel & Search

The user interface for managing prices is centered around `PricingConfigPanel`, which features prefix-based search filtering and unit price formatting (`src/components/usage/PricingConfigPanel.tsx`).

- **Unit Price Formatting**: `formatUnitPrice` formats cost strings to at least two decimal places, dropping trailing zeros up to four decimal positions (`src/components/usage/PricingConfigPanel.tsx`).
- **Prefix Matching**: `filterPricingByPrefix` splits queries by word boundaries (`WORD_SEPARATOR`), allowing case-insensitive matching against both model IDs and display names at any word start [src/components/usage/PricingConfigPanel.tsx:73-107](). Exact model ID matches are automatically prioritized to the front of results.

Sources: `src/components/usage/PricingConfigPanel.tsx`, `tests/components/PricingConfigPanel.test.tsx`

---

## 3. Pricing Edit Modal & Custom Pricing Storage

The `PricingEditModal` component provides a full-screen editing interface for creating or updating model cost parameters (`src/components/usage/PricingEditModal.tsx`).

- **Form Fields**: Manages state for `modelId`, `displayName`, `inputCost`, `outputCost`, `cacheReadCost`, and `cacheCreationCost` [src/components/usage/PricingEditModal.tsx:33-40]().
- **Validation**: Enforces non-negative decimal strings via `isNonNegativeDecimalString` before triggering mutations (`src/components/usage/PricingEditModal.tsx`).
- **Integration**: Leverages `useUpdateModelPricing` to persist changes back to the Rust data layer (`src/components/usage/PricingEditModal.tsx`).

```mermaid
graph TD
    subgraph "Component Space"
        A["PricingConfigPanel.tsx"] -->|Opens| B["PricingEditModal.tsx"]
        B -->|Validates via| C["isNonNegativeDecimalString"]
        B -->|Pulls from| D["ModelsDevPickerDialog.tsx"]
    end

    subgraph "Data Mutation Space"
        B -->|Invokes| E["useUpdateModelPricing"]
        E -->|Persists| F["model_pricing.rs"]
    end

    classDef default font-family:monospace;
```
*Diagram 2: Pricing Edit and Validation Flow.*

Sources: `src/components/usage/PricingEditModal.tsx`

---

## 4. models.dev Integration and Auto-Sync

CC Switch integrates with the public `models.dev` catalog to auto-populate pricing and model metadata (`src/lib/modelsDev.ts`).

- **Query Caching**: `modelsDevQueryOptions` defines React Query caching with a stale time and garbage collection time of one hour (`src/lib/modelsDev.ts`).
- **Normalization**: `normalizeModelsDevModelId` strips namespace prefixes (`vendor/`), variant suffixes, and memory indicators (`[1m]`) to map equivalent models across different providers to a unified identifier (`src/lib/modelsDev.ts`).
- **Auto-Sync Panel**: `ModelsDevAutoSyncPanel` manages automatic synchronization rules, providing overwrite warnings before enabling automated remote pricing updates (`tests/components/ModelsDevAutoSyncPanel.test.tsx`).

Sources: `src/lib/modelsDev.ts`, `tests/components/ModelsDevAutoSyncPanel.test.tsx`

---

## 5. Billing Defaults (Request vs. Response Model Source)

CC Switch tracks usage and calculates expenses by querying model sources intercepted through its local proxy service (`src/components/usage/PricingConfigPanel.tsx`).

- **Supported Apps**: Billing source configuration applies to the four primary routed CLI tools defined in `PRICING_APPS`: `claude`, `codex`, `gemini`, and `grokbuild` [src/components/usage/PricingConfigPanel.tsx:43-44]().
- **Source Resolution**: `useBillingSources` asynchronously queries `proxyApi.getPricingModelSource` for each app [src/components/usage/PricingConfigPanel.tsx:109-151]().
- **Billing Defaults Dialog**: `BillingDefaultsDialog` allows users to toggle whether cost calculations derive from the user's *request* payload or the provider's *response* payload model identifiers [src/components/usage/PricingConfigPanel.tsx:153-219](), persisting changes via `proxyApi.setPricingModelSource`.

Sources: `src/components/usage/PricingConfigPanel.tsx`

---

# Page: Endpoint Speed Testing and Health Monitoring

# Endpoint Speed Testing and Health Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/proxy/http_client.rs](src-tauri/src/proxy/http_client.rs)
- [src-tauri/src/services/agy_account/quota.rs](src-tauri/src/services/agy_account/quota.rs)
- [src-tauri/src/services/stream_check.rs](src-tauri/src/services/stream_check.rs)
- [src-tauri/src/services/subscription.rs](src-tauri/src/services/subscription.rs)
- [src/components/providers/ProviderCard.tsx](src/components/providers/ProviderCard.tsx)
- [src/lib/query/accountPlans.ts](src/lib/query/accountPlans.ts)
- [tests/components/ProviderCard.codexAccount.test.tsx](tests/components/ProviderCard.codexAccount.test.tsx)

</details>



## Purpose and Scope

The endpoint speed testing system in CC Switch allows users to measure the network latency of various API base URLs to identify the most performant route for AI providers. This feature supports candidate URL collection from presets, custom endpoint management, and real-time latency measurement. 

Additionally, CC Switch implements a **Connectivity Check (Stream Check)** service that specifically probes `base_url` reachability without sending heavy model requests, distinguishing between raw network connectivity and functional API correctness.

---

## Connectivity Check (Stream Check)

The `StreamCheckService` (`[src-tauri/src/services/stream_check.rs:79]`) is responsible for low-level reachability probing. It is designed with the principle that **Reachability ≠ Configuration Correctness**.

### Key Characteristics
- **Non-Invasive**: It only probes the `base_url` to see if the port is open and the gateway is alive. It does not validate API keys or model existence to avoid false negatives from auth filters `[src-tauri/src/services/stream_check.rs:8-11]`.
- **Latency Measurement**: It records Time to First Byte (TTFB) as the latency metric `[src-tauri/src/services/stream_check.rs:6]`.
- **Health States**: Results are categorized as `Operational`, `Degraded` (TTFB > threshold), or `Failed` `[src-tauri/src/services/stream_check.rs:33-39]`.
- **Isolation**: Connectivity checks **never** trigger the circuit breaker/failover system. The circuit breaker is only driven by real traffic failures `[src-tauri/src/services/stream_check.rs:13-17]`.

### Service Implementation

```mermaid
graph TD
    subgraph "FrontendSpace"
        UI["ProviderCard UI"]
        Hook["useStreamCheck Hook"]
    end

    subgraph "BackendCommandSpace"
        Cmd["stream_check_provider"]
        CopilotRes["resolve_copilot_base_url_override"]
    end

    subgraph "ServiceLayerSpace"
        Svc["StreamCheckService"]
        Check["check_with_retry"]
        Once["check_once"]
        Probe["probe_reachability"]
        Resolve["resolve_base_url"]
    end

    UI -->|"Trigger"| Hook
    Hook -->|"IPC"| Cmd
    Cmd --> CopilotRes
    Cmd --> Resolve
    Resolve --> Svc
    Svc --> Check
    Check --> Once
    Once --> Probe
    Probe -->|"HTTP HEAD/GET"| Remote["Remote Endpoint"]
```
**Sources:** `[src-tauri/src/services/stream_check.rs:79-135]`, `[src-tauri/src/services/stream_check.rs:166-191]`, `[src/components/providers/ProviderCard.tsx:46]`

---

## Speed Testing Architecture

### Component Interaction

The `EndpointSpeedTest` component provides a dedicated interface for testing multiple candidates simultaneously. It handles both "New Provider" mode (transient state) and "Edit Provider" mode (persisted state).

| Feature | Implementation Detail |
| :--- | :--- |
| **Concurrency** | Multiple endpoints are tested in parallel via the Rust backend. |
| **Normalization** | URLs are sanitized (trimmed, trailing slashes removed) via `normalizeEndpointUrl` `[src/components/providers/forms/EndpointSpeedTest.tsx:54-55]`. |
| **Timeout Logic** | Clamped by `AppId` (e.g., 12s for Codex, 8s for Claude/Gemini) `[src/components/providers/forms/EndpointSpeedTest.tsx:12-21]`. |
| **Sorting** | Results are sorted by `latency` in ascending order (fastest first) `[src/components/providers/forms/EndpointSpeedTest.tsx:218-227]`. |
| **Persistence** | In edit mode, custom endpoints are loaded via `vscodeApi.getCustomEndpoints` `[src/components/providers/forms/EndpointSpeedTest.tsx:127-130]`. |

**Sources:** `[src/components/providers/forms/EndpointSpeedTest.tsx:11-21]`, `[src/components/providers/forms/EndpointSpeedTest.tsx:54-130]`, `[src/components/providers/forms/EndpointSpeedTest.tsx:218-227]`

---

## Endpoint Candidate Collection

The system uses a specialized hook, `useSpeedTestEndpoints`, to aggregate potential testing targets before opening the speed test UI.

### Collection Logic
The hook gathers URLs from three primary sources to populate the `EndpointCandidate` list:
1.  **Current Base URL**: The URL currently typed into the provider form `[src/components/providers/forms/hooks/useSpeedTestEndpoints.ts:59-61]`.
2.  **Initial Data**: For existing providers, it extracts the URL from the saved `settingsConfig` `[src/components/providers/forms/hooks/useSpeedTestEndpoints.ts:64-75]`.
3.  **Preset Candidates**: If a preset is selected, it pulls the `endpointCandidates` array defined in the preset configuration `[src/components/providers/forms/hooks/useSpeedTestEndpoints.ts:78-101]`.

For **Codex**, the logic specifically uses `extractCodexBaseUrl` to parse the `config` string `[src/components/providers/forms/hooks/useSpeedTestEndpoints.ts:132-135]`.

**Sources:** `[src/components/providers/forms/hooks/useSpeedTestEndpoints.ts:36-101]`, `[src/components/providers/forms/hooks/useSpeedTestEndpoints.ts:132-135]`

---

## Configuration and Overrides

### Global vs. Per-Provider Config
The system allows overriding global test parameters on a per-provider basis via `meta.testConfig` `[src-tauri/src/services/stream_check.rs:141-146]`.

| Parameter | Global Default | Description |
| :--- | :--- | :--- |
| `timeout_secs` | 8s | Max time to wait for response headers `[src-tauri/src/services/stream_check.rs:58]` |
| `max_retries` | 1 | Number of retries for timeout/network jitter `[src-tauri/src/services/stream_check.rs:59]` |
| `degraded_threshold_ms` | 6000ms | TTFB threshold for marking a provider as "Degraded" `[src-tauri/src/services/stream_check.rs:60]` |

**Sources:** `[src-tauri/src/services/stream_check.rs:43-63]`

### Special Handling: Copilot
For GitHub Copilot providers, the `base_url` is dynamic and tied to the OAuth token. The command layer resolves the host from the `CopilotAuthState` before passing it to the reachability service `[src-tauri/src/services/stream_check.rs:86-90]`.

---

## Data Flow for Custom Endpoints

Custom endpoints (user-added URLs that aren't part of presets) have a distinct lifecycle depending on whether the provider is being created or edited.

```mermaid
sequenceDiagram
    participant UI as "EndpointSpeedTest.tsx"
    participant Hook as "useSpeedTestEndpoints.ts"
    participant API as "vscodeApi"
    participant DB as "SQLite"
    participant Rust as "StreamCheckService"

    Note over Hook: "Collects Preset & Form URLs"
    Hook->>UI: "initialEndpoints"
    
    alt "Edit Mode (providerId exists)"
        UI->>API: "getCustomEndpoints(appId, providerId)"
        API->>DB: "SELECT * FROM custom_endpoints"
        DB-->>UI: "Custom URLs"
    end

    UI->>UI: "buildInitialEntries (Deduplicate)"
    
    Note over UI, Rust: "User clicks Run Speed Test"
    
    UI->>Rust: "stream_check_all_providers"
    loop "Parallel Check"
        Rust->>Rust: "probe_reachability"
    end
    Rust-->>UI: "Vec<(Id, StreamCheckResult)>"
    UI->>UI: "Sort by latency ASC"
```

**Sources:** `[src/components/providers/forms/EndpointSpeedTest.tsx:57-132]`, `[src/components/providers/forms/hooks/useSpeedTestEndpoints.ts:36-43]`, `[src-tauri/src/services/stream_check.rs:79-155]`

---

## Integration in Provider Forms

The speed testing and connectivity check features are exposed through various UI hooks and components:

- **`useStreamCheck`**: Provides the check function used in `ProviderCard` (`[src/components/providers/ProviderCard.tsx:46]`) and provider lists to show the health status badge.
- **`EndpointSpeedTest` Component**: A full-screen panel used during provider creation or editing to select the optimal `base_url` `[src/components/providers/forms/EndpointSpeedTest.tsx:8-9]`.
- **`ModelTestConfigPanel`**: A settings UI for users to tune global timeout and retry parameters.
- **`isOfficialProvider`**: Automatically determines official status based on category or missing API keys / base URLs `[src/components/providers/ProviderCard.tsx:132-165]`.

**Sources:** `[src/components/providers/ProviderCard.tsx:46]`, `[src/components/providers/ProviderCard.tsx:132-165]`, `[src/components/providers/forms/EndpointSpeedTest.tsx:8-9]`

---

# Page: Subscription and Quota Tracking

# Subscription and Quota Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/agy_account.rs](src-tauri/src/commands/agy_account.rs)
- [src-tauri/src/commands/provider.rs](src-tauri/src/commands/provider.rs)
- [src-tauri/src/commands/xai_oauth.rs](src-tauri/src/commands/xai_oauth.rs)
- [src-tauri/src/proxy/providers/copilot_auth.rs](src-tauri/src/proxy/providers/copilot_auth.rs)
- [src-tauri/src/services/agy_account/mod.rs](src-tauri/src/services/agy_account/mod.rs)
- [src-tauri/src/services/agy_account/quota.rs](src-tauri/src/services/agy_account/quota.rs)
- [src-tauri/src/services/coding_plan.rs](src-tauri/src/services/coding_plan.rs)
- [src-tauri/src/services/kimi_oauth/account.rs](src-tauri/src/services/kimi_oauth/account.rs)
- [src-tauri/src/services/subscription.rs](src-tauri/src/services/subscription.rs)
- [src-tauri/src/services/subscription_agy.rs](src-tauri/src/services/subscription_agy.rs)
- [src-tauri/src/services/subscription_grok.rs](src-tauri/src/services/subscription_grok.rs)
- [src-tauri/src/tray.rs](src-tauri/src/tray.rs)
- [src/components/CopilotQuotaFooter.tsx](src/components/CopilotQuotaFooter.tsx)
- [src/components/providers/ProviderCard.tsx](src/components/providers/ProviderCard.tsx)
- [src/components/settings/auth/AccountQuota.tsx](src/components/settings/auth/AccountQuota.tsx)
- [src/lib/api/copilot.ts](src/lib/api/copilot.ts)
- [src/lib/query/accountPlans.ts](src/lib/query/accountPlans.ts)
- [src/lib/query/copilot.ts](src/lib/query/copilot.ts)
- [src/types/subscription.ts](src/types/subscription.ts)
- [tests/components/ProviderCard.codexAccount.test.tsx](tests/components/ProviderCard.codexAccount.test.tsx)
- [tests/lib/accountPlans.test.tsx](tests/lib/accountPlans.test.tsx)
- [tests/lib/copilotQuota.test.tsx](tests/lib/copilotQuota.test.tsx)

</details>



## Purpose and Scope

This page documents the technical implementation of subscription and quota tracking across all supported AI CLI tools and cloud providers in CC Switch. It details backend credential ingestion, vendor-specific API querying logic (Claude, Codex/ChatGPT, GitHub Copilot, Grok/xAI, Antigravity/AGY, Kimi, and coding plans), quota tier data models, caching and state management via React Query, and frontend visualization components including account plan UI elements, quota footers, and Auth Center columns.

---

## Vendor-Specific Subscription Query Architecture

CC Switch extracts existing OAuth credentials or API tokens stored by CLI tools to query official provider endpoints and subscription allowances. Each vendor implements a tailored query pipeline mapping raw tokens into a unified `SubscriptionQuota` data structure [src-tauri/src/services/subscription.rs:68-87]().

### Unified Quota Data Model

All vendor query modules normalize their consumption windows, utilization percentages, and reset timestamps into the `SubscriptionQuota` and `QuotaTier` structs [src-tauri/src/services/subscription.rs:28-87]().

| Struct / Enum | Role | Code Entity |
| :--- | :--- | :--- |
| **CredentialStatus** | Tracks token state (`Valid`, `Expired`, `RefreshPending`, `NotFound`, `ParseError`). | `CredentialStatus` [src-tauri/src/services/subscription.rs:18-25]() |
| **QuotaTier** | Represents a rate-limit window (e.g., 5-hour, 7-day) with utilization percentage and reset time. | `QuotaTier` [src-tauri/src/services/subscription.rs:30-43]() |
| **SubscriptionQuota** | Aggregates overall tool status, tiers, optional extra usage, reset credits, and plan display names. | `SubscriptionQuota` [src-tauri/src/services/subscription.rs:68-87]() |

Sources: [src-tauri/src/services/subscription.rs:18-87]()

### Claude Credentials and Quota Query

Claude OAuth credentials are read with priority given to the macOS Keychain (`Claude Code-credentials` service) followed by the local file fallback at `~/.claude/.credentials.json` [src-tauri/src/services/subscription.rs:141-158]().
*   **Keychain Ingestion**: Queries the system security command line utility or Keychain APIs to extract access and refresh tokens [src-tauri/src/services/subscription.rs:161-202]().
*   **Plan Identification**: Combines extracted credential metadata with utility parsers (`claudePlanLabel`) to resolve display tiers such as Claude Pro or Team [src/lib/claudePlan.ts]().

Sources: [src-tauri/src/services/subscription.rs:141-202](), [src/lib/claudePlan.ts]()

### GitHub Copilot Quota and Plan Detection

GitHub Copilot usage queries retrieve quota snapshots covering completions, chat, and premium interactions via the Copilot internal API [src/lib/api/copilot.ts:169-186]().
*   **Plan Resolution**: `copilotPlanLabel` inspects the subscription SKU (`access_type_sku`) and copilot plan tier to identify `Free`, `Student`, `Pro`, `Pro+`, `Max`, `Business`, or `Enterprise` plans [src/lib/query/copilot.ts:36-58]().
*   **Tier Adaptation**: `useCopilotQuota` maps raw rate limit responses into `CopilotQuotaTier` objects, marking unincluded features (such as `premium_interactions` on Free tiers) explicitly [src/lib/query/copilot.ts:71-125]().

Sources: [src/lib/api/copilot.ts:169-186](), [src/lib/query/copilot.ts:36-125]()

### Antigravity (AGY) Account Quota Queries

Antigravity quota queries interact directly with Google's Cloud Code API endpoints (`cloudcode-pa.googleapis.com`) using stored user access tokens [src-tauri/src/services/agy_account/quota.rs:23-27]().
*   **User-Agent Formatting**: Injects a custom User-Agent string `cc-switch/<version> (antigravity/cli/<agy-version>)` to satisfy API routing validation and unlock Gemini quota buckets [src-tauri/src/services/agy_account/quota.rs:105-110]().
*   **Parallel Fetching**: Executes `fetch_tiers` and `fetch_plan` concurrently via `tokio::join!` to retrieve rate limit buckets and `loadCodeAssist` subscription tiers [src-tauri/src/services/agy_account/quota.rs:158-164]().

Sources: [src-tauri/src/services/agy_account/quota.rs:23-191]()

Sources for section: [src-tauri/src/services/subscription.rs:18-202](), [src/lib/api/copilot.ts:169-186](), [src/lib/query/copilot.ts:36-125](), [src-tauri/src/services/agy_account/quota.rs:23-191]()

---

## Quota Footers and Account Plan UI

Quota data and subscription plans are surfaced across provider cards, the Auth Center, and system tray menus.

### Account Plan Caching and Sharing

To avoid redundant API queries and maintain state during temporary failures, CC Switch utilizes React Query external store bindings:
*   **`useQuotaPlansByKey`**: Subscribes to the React Query cache to extract `planName` properties from existing query results without triggering new network requests [src/lib/query/accountPlans.ts:17-51]().
*   **`useAccountQuotaPlans`**: Binds multi-account lists (`[service, "quota", accountId]`) to render second-row plan descriptions in the Auth Center [src/lib/query/accountPlans.ts:57-66]().
*   **`useQuotaPlan`**: Retrieves individual provider card plan metadata, ensuring account switches invalidate stale plan labels [src/lib/query/accountPlans.ts:69-77]().

Sources: [src/lib/query/accountPlans.ts:17-77]()

### Account Quota Columns in Auth Center

The Auth Center layout (`AccountQuotaColumn`) renders quota utilization bars alongside relative timestamp refresh cells (`QuotaRefreshCell`) [src/components/settings/auth/AccountQuota.tsx:71-152]().
*   **State Rendering**: Handles `rows` (successful breakdown drawing), `failed` (error message truncation), `note` (informative text), and `loading` states [src/components/settings/auth/AccountQuota.tsx:48-143]().
*   **Manual Refresh**: Provides an animated `RefreshCw` button bounded by accessibility labels to trigger forced account quota re-queries [src/components/settings/auth/AccountQuota.tsx:166-211]().

Sources: [src/components/settings/auth/AccountQuota.tsx:71-211]()

Sources for section: [src/lib/query/accountPlans.ts:17-77](), [src/components/settings/auth/AccountQuota.tsx:71-211]()

---

## Architecture and Data Flow Diagrams

### Subscription Query and UI Rendering Pipeline

Title: "Subscription and Quota Data Flow"
```mermaid
graph TD
    subgraph "Backend Services"
        SUB["subscription.rs"]
        AGY["agy_account/quota.rs"]
        COP["copilot_auth.rs"]
    end

    subgraph "Query and State Layer"
        ACQ["accountPlans.ts"]
        QCOP["copilot.ts"]
    end

    subgraph "Frontend Components"
        PC["ProviderCard.tsx"]
        AQ["AccountQuota.tsx"]
        SF["SubscriptionQuotaFooter.tsx"]
    end

    SUB -->|"SubscriptionQuota"| ACQ
    AGY -->|"AccountQuota"| ACQ
    COP -->|"CopilotUsageResponse"| QCOP
    
    ACQ -->|"useQuotaPlan"| PC
    ACQ -->|"useAccountQuotaPlans"| AQ
    QCOP -->|"useCopilotQuota"| SF
    
    PC -->|"Render Card Plan"| SF
    AQ -->|"Render Quota Column"| SF
```

Sources: [src-tauri/src/services/subscription.rs:68-87](), [src-tauri/src/services/agy_account/quota.rs:84-87](), [src/lib/query/accountPlans.ts:17-77](), [src/components/settings/auth/AccountQuota.tsx:71-152]()

### Natural Language Space to Code Entity Space (Part 1)

Title: "Subscription Concepts to Code Entities"
```mermaid
graph LR
    subgraph "Natural Language Space"
        N1["Credential Status"]
        N2["Quota Tier Window"]
        N3["Copilot Plan Label"]
        N4["Antigravity User Agent"]
    end

    subgraph "Code Entity Space"
        C1["CredentialStatus"]
        C2["QuotaTier"]
        C3["copilotPlanLabel"]
        C4["user_agent"]
    end

    subgraph "File Path Space"
        F1["src-tauri/src/services/subscription.rs"]
        F2["src-tauri/src/services/subscription.rs"]
        F3["src/lib/query/copilot.ts"]
        F4["src-tauri/src/services/agy_account/quota.rs"]
    end

    N1 --> C1 --> F1
    N2 --> C2 --> F2
    N3 --> C3 --> F3
    N4 --> C4 --> F4
```

Sources: [src-tauri/src/services/subscription.rs:18-25](), [src-tauri/src/services/subscription.rs:30-43](), [src/lib/query/copilot.ts:36-58](), [src-tauri/src/services/agy_account/quota.rs:105-110]()

### Natural Language Space to Code Entity Space (Part 2)

Title: "UI Components to Management Code Entities"
```mermaid
graph LR
    subgraph "Natural Language Space"
        T1["Account Quota Column"]
        T2["Cached Plan Mapping"]
        T3["Quota Refresh Cell"]
        T4["Provider Card Quota"]
    end

    subgraph "Code Entity Space"
        E1["AccountQuotaColumn"]
        E2["useQuotaPlansByKey"]
        E3["QuotaRefreshCell"]
        E4["ProviderCard"]
    end

    subgraph "File Path Space"
        P1["src/components/settings/auth/AccountQuota.tsx"]
        P2["src/lib/query/accountPlans.ts"]
        P3["src/components/settings/auth/AccountQuota.tsx"]
        P4["src/components/providers/ProviderCard.tsx"]
    end

    T1 --> E1 --> P1
    T2 --> E2 --> P2
    T3 --> E3 --> P3
    T4 --> E4 --> P4
```

Sources: [src/components/settings/auth/AccountQuota.tsx:71-152](), [src/lib/query/accountPlans.ts:17-51](), [src/components/settings/auth/AccountQuota.tsx:166-211](), [src/components/providers/ProviderCard.tsx:1-50]()

---

# Page: External Integration

# External Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/misc.rs](src-tauri/src/commands/misc.rs)
- [src-tauri/src/dsh_config.rs](src-tauri/src/dsh_config.rs)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/linux_fix.rs](src-tauri/src/linux_fix.rs)
- [src-tauri/src/tray_panel.rs](src-tauri/src/tray_panel.rs)
- [src-tauri/tests/dsh_commands.rs](src-tauri/tests/dsh_commands.rs)
- [src/components/settings/DirectorySettings.tsx](src/components/settings/DirectorySettings.tsx)
- [src/components/settings/sections/AppConfigSection.tsx](src/components/settings/sections/AppConfigSection.tsx)
- [src/hooks/useDirectorySettings.ts](src/hooks/useDirectorySettings.ts)
- [src/hooks/useSettings.ts](src/hooks/useSettings.ts)
- [src/tray-panel/tray-panel.css](src/tray-panel/tray-panel.css)
- [tests/components/TrayPanel.styles.test.ts](tests/components/TrayPanel.styles.test.ts)

</details>



## Purpose and Scope

This document provides a high-level overview of CC Switch's external integration mechanisms, detailing how the application interacts with external AI CLI tools, system features, and import protocols. CC Switch bridges the gap between centralized management in SQLite and live external systems across multiple operating systems and environments.

For detailed technical specifications, refer to the child pages:
- **AI Application Configuration** — Configuration formats and file locations for managed apps (including DeepSeek Harness profiles, Oh My Pi, Kimi Code, MiniMax Code), tool installation/version management, npm bin collisions, and environment conflict detection: see [AI Application Configuration](#9.1)
- **Deep Links and Import** — The `ccswitch://` URL scheme, deep link parsing, Base64 decoding, provider import dialogs, and single-instance handling: see [Deep Links and Import](#9.2)
- **System Tray and Tray Panel** — Document the system tray menu, tray quick panel window, quick provider switching, usage cache display, lightweight mode, and silent startup: see [System Tray and Tray Panel](#9.3)
- **Terminal Integration** — Explain the 'Open Terminal' feature, cross-platform terminal abstraction, shell escaping, login shell PATH resolution, and WSL support: see [Terminal Integration](#9.4)

---

## Integration Architecture Overview

CC Switch integrates with external systems through distinct Tauri IPC commands and backend services that map external application actions to internal state handlers.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace ["External Systems"]"
        CLI["AI_CLI_Tools"]
        TraySys["System_Tray_And_Panel"]
        TermApp["Terminal_Emulators"]
        Protocol["ccswitch://_Protocol_URL"]
    end

    subgraph "CodeEntitySpace ["Tauri & Frontend Bridge"]"
        ToolVer["get_tool_versions() <br/>[src-tauri/src/commands/misc.rs:157-171]()"]
        TrayPanel["tray_panel.rs <br/>[src-tauri/src/tray_panel.rs:25-32]()"]
        DshCfg["dsh_config.rs <br/>[src-tauri/src/dsh_config.rs:18-26]()"]
        DeepLink["decodeBase64Utf8() <br/>[src/lib/utils/base64.ts:32-66]()"]
    end

    CLI --> ToolVer
    CLI --> DshCfg
    TraySys --> TrayPanel
    Protocol --> DeepLink
```

**External Integration Architecture**

CC Switch integrates with external systems through four primary mechanisms:
1. **Configuration Synchronization** — Live configuration file synchronization for tools like Claude, Codex, Gemini, and DeepSeek Harness (`dsh_config.rs`) [src-tauri/src/dsh_config.rs:18-26]() via backend storage coordination.
2. **Protocol Integration** — Custom URL schemes (`ccswitch://`) handled via frontend Base64 decoders (`decodeBase64Utf8`) [src/lib/utils/base64.ts:32-66]() and safety classification utilities.
3. **Tool Lifecycle Management** — Detection and versioning of external CLI binaries (`VALID_TOOLS` list covering 13 managed apps) [src-tauri/src/commands/misc.rs:173-176]() across native and WSL environments.
4. **System Shell Integration** — Launching platform-specific terminal emulators and managing system tray state (`tray_panel.rs`) [src-tauri/src/tray_panel.rs:25-32]().

Sources: `[src-tauri/src/commands/misc.rs:157-176]`, `[src-tauri/src/dsh_config.rs:18-26]`, `[src-tauri/src/tray_panel.rs:25-32]`, `[src/lib/utils/base64.ts:32-66]()`

---

## Deep Link Protocol (`ccswitch://`)

The deep link system enables external sources (such as web pages or documentation) to invoke configuration imports safely. CC Switch applies client-side safety classification to prevent accidental security regressions.

```mermaid
sequenceDiagram
    participant OS as "OperatingSystem"
    participant Decoder as "decodeBase64Utf8() <br/>[src/lib/utils/base64.ts:32-66]()"
    participant Parser as "classifyEndpoint() <br/>[src/utils/deeplinkRisk.ts:140-187]()"
    participant UI as "DeepLinkImportDialog"

    OS->>Decoder: "ccswitch://v1/import?payload=..."
    Decoder->>Parser: "Extract payload string & parse JSON"
    Parser->>UI: "Classify risk level & render confirmation UI"
```

**Deep Link Processing Pipeline**

- **Decoding & Normalization**: Incoming URIs are processed using `decodeBase64Utf8` [src/lib/utils/base64.ts:32-66]() to support URL-safe Base64 alphabets and missing padding.
- **Risk Classification**: Security filters identify potential issues (e.g., local/private endpoints or shell execution wrappers) to surface clear warnings in the UI before committing changes.

For details, see [Deep Links and Import](#9.2).

Sources: `[src/lib/utils/base64.ts:32-66]`, `[src/utils/deeplinkRisk.ts:140-187]()`

---

## System Tray and Environment Conflicts

CC Switch maintains background operational states and monitors host environments for variable pollution or conflicts.

- **System Tray Panel**: The tray panel architecture supports native glass (macOS `NSGlassEffectView` / `NSVisualEffectView`) and frosted canvas modes (Windows and Linux) [src-tauri/src/tray_panel.rs:25-32]() to display quick provider switching and usage metrics.
- **Versioning and Diagnostics**: Tool states are checked via `get_tool_versions` [src-tauri/src/commands/misc.rs:157-171]() to distinguish between uninstalled tools and broken runtimes across supported apps (`claude`, `codex`, `gemini`, `grok`, `opencode`, `openclaw`, `hermes`, `pi`, `mcode`, `kimi`, `dsh`, `agy`, `omp`) [src-tauri/src/commands/misc.rs:173-176]().

For details, see [System Tray and Tray Panel](#9.3) and [AI Application Configuration](#9.1).

Sources: `[src-tauri/src/tray_panel.rs:25-32]`, `[src-tauri/src/commands/misc.rs:157-176]()`

---

## Terminal and Shell Integration

CC Switch allows users to open pre-configured terminal sessions bound to specific application profiles or working directories.

| Component | Responsibility | Code Identifier |
| :--- | :--- | :--- |
| **Terminal Launcher** | Spawns platform-specific terminals & shells | `launch_terminal` [src-tauri/src/session_manager/terminal/mod.rs:3-32]() |
| **Terminal Selection UI** | Platform-specific options dropdown | `TerminalSelect` [src/components/settings/TerminalSettings.tsx:83-109]() |
| **Linux Webview Patch** | Fixes input regions and focus | `configure_webview` [src-tauri/src/linux_fix.rs:43-60]() |

The terminal integration abstraction layer handles platform differences (macOS AppleScript automation vs. Linux/Windows terminal invocation arguments) and provides robust shell escaping and login shell PATH resolution.

For details, see [Terminal Integration](#9.4).

Sources: `[src-tauri/src/session_manager/terminal/mod.rs:3-32]`, `[src/components/settings/TerminalSettings.tsx:83-109]`, `[src-tauri/src/linux_fix.rs:43-60]()`

---

# Page: AI Application Configuration

# AI Application Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user-manual/en/2-providers/2.6-claude-desktop.md](docs/user-manual/en/2-providers/2.6-claude-desktop.md)
- [docs/user-manual/ja/2-providers/2.6-claude-desktop.md](docs/user-manual/ja/2-providers/2.6-claude-desktop.md)
- [docs/user-manual/zh/2-providers/2.6-claude-desktop.md](docs/user-manual/zh/2-providers/2.6-claude-desktop.md)
- [src-tauri/src/commands/misc.rs](src-tauri/src/commands/misc.rs)
- [src-tauri/src/dsh_config.rs](src-tauri/src/dsh_config.rs)
- [src-tauri/src/proxy/classifier_guard.rs](src-tauri/src/proxy/classifier_guard.rs)
- [src-tauri/tests/dsh_commands.rs](src-tauri/tests/dsh_commands.rs)
- [src/components/apps/useToolManagement.ts](src/components/apps/useToolManagement.ts)
- [src/components/settings/DirectorySettings.tsx](src/components/settings/DirectorySettings.tsx)
- [src/components/settings/sections/AppConfigSection.tsx](src/components/settings/sections/AppConfigSection.tsx)
- [src/hooks/useDirectorySettings.ts](src/hooks/useDirectorySettings.ts)
- [src/hooks/useSettings.ts](src/hooks/useSettings.ts)
- [tests/components/npmBinCollision.test.ts](tests/components/npmBinCollision.test.ts)

</details>



This page details the configuration file locations, data formats, tool installation and version management workflows, npm binary collision recovery mechanisms, and environment conflict detection features for all AI CLI tools managed by CC Switch. Managed tools include Claude Code, Claude Desktop, Codex, Gemini CLI, Grok Build, OpenCode, OpenClaw, Hermes, Pi, MiniMax Code, Kimi Code, DeepSeek Harness (DSH), and Oh My Pi (OMP).

---

## Configuration File Locations and Formats

Each managed AI CLI tool stores its configuration in a standard directory structure within the user's home directory. CC Switch permits users to override these default paths via the application settings system.

### Data Flow: System Paths to Code Entities

The following diagram maps physical configuration directories to the Rust functions and structures responsible for resolving and parsing them.

```mermaid
graph TB
    subgraph "Natural_Language_Space"["System Paths"]
        Default_Claude["~/.claude/"]
        Default_Codex["~/.codex/"]
        Default_Gemini["~/.gemini/"]
        Default_OpenCode["~/.config/opencode/"]
        Default_OpenClaw["~/.openclaw/"]
        Default_Hermes["~/.hermes/"]
        Default_Dsh["~/.dsh/"]
        Default_Omp["~/.omp/"]
    end
    
    subgraph "Code_Entity_Space"["Rust Path Resolvers"]
        Claude_Fn["get_claude_config_dir()"]
        Codex_Fn["get_codex_config_path()"]
        Gemini_Fn["get_gemini_dir()"]
        OpenCode_Fn["get_opencode_dir()"]
        OpenClaw_Fn["get_openclaw_dir()"]
        Hermes_Fn["get_hermes_dir()"]
        Dsh_Fn["dsh_config::data_dir()"]
    end
    
    Default_Claude -.-> Claude_Fn
    Default_Codex -.-> Codex_Fn
    Default_Gemini -.-> Gemini_Fn
    Default_OpenCode -.-> OpenCode_Fn
    Default_OpenClaw -.-> OpenClaw_Fn
    Default_Hermes -.-> Hermes_Fn
    Default_Dsh -.-> Dsh_Fn
    
    subgraph "Files"["Target Config Files"]
        Claude_Set["settings.json"]
        Codex_TOML["config.toml"]
        Gemini_Env[".env"]
        OpenCode_JSON["opencode.json"]
        OpenClaw_JSON["openclaw.json"]
        Hermes_YAML["config.yaml"]
        Dsh_YAML["cordis.patch.yml"]
    end

    Claude_Fn --> Claude_Set
    Codex_Fn --> Codex_TOML
    Gemini_Fn --> Gemini_Env
    OpenCode_Fn --> OpenCode_JSON
    OpenClaw_Fn --> OpenClaw_JSON
    Hermes_Fn --> Hermes_YAML
    Dsh_Fn --> Dsh_YAML
```

Sources: [src-tauri/src/config.rs:37-43](), [src-tauri/src/opencode_config.rs:48-60](), [src-tauri/src/hermes_config.rs:53-103](), [src-tauri/src/gemini_config.rs:9-20](), [src-tauri/src/dsh_config.rs:18-26]()

### App-Specific Formats & DeepSeek Harness Profiles

- **Claude Code / Desktop**: Uses JSON configuration (`settings.json`) and 3P profile structures [docs/user-manual/en/2-providers/2.6-claude-desktop.md:14]().
- **Codex**: Combines TOML configuration (`config.toml`) for provider settings and JSON (`auth.json`) for authentication.
- **DeepSeek Harness (DSH)**: Manages standard profiles (`web`, `desktop`, `headless`, `acp`) located under `$DSH_HOME` (defaulting to `~/.dsh`) [src-tauri/src/dsh_config.rs:1-35](). Each profile utilizes a YAML patch file named `cordis.patch.yml` [src-tauri/src/dsh_config.rs:33-39](). CC Switch preserves native custom plugin entries (including `!!js` environment evaluations) while synchronizing providers and MCP servers across initialized profiles [src-tauri/tests/dsh_commands.rs:46-93]().
- **Oh My Pi (OMP)** & **Pi**: Uses agent JSON configurations and module stores.
- **MiniMax Code (`mcode`)** & **Kimi Code (`kimi`)**: Utilizes dedicated CLI profiles and native installation paths.

Sources: [src-tauri/src/dsh_config.rs:1-126](), [src-tauri/tests/dsh_commands.rs:46-93]()

---

## Tool Installation and Version Management

CC Switch tracks and manages the installation status, version strings, and environment bindings of all supported AI CLI tools [src-tauri/src/commands/misc.rs:116-133]().

### Supported Managed Tools
The application defines a strict set of valid managed tools through `VALID_TOOLS` [src-tauri/src/commands/misc.rs:173-176]():
- `claude` (Claude Code)
- `codex` (Codex CLI)
- `gemini` (Gemini CLI)
- `grok` (Grok Build)
- `opencode` (OpenCode)
- `openclaw` (OpenClaw)
- `hermes` (Hermes)
- `pi` (Pi)
- `mcode` (MiniMax Code)
- `kimi` (Kimi Code)
- `dsh` (DeepSeek Harness)
- `agy` (Antigravity CLI)
- `omp` (Oh My Pi)

### Version Inspection & Lifecycle
The backend function `get_tool_versions` inspects each tool's availability [src-tauri/src/commands/misc.rs:170-195](). It yields a collection of `ToolVersion` structs tracking:
- `name`: Identifier of the tool.
- `version`: Discovered current version string.
- `latest_version`: Remote or registry-latest version.
- `installed_but_broken`: Boolean flag indicating whether the binary or entrypoint was located but failed execution (e.g., due to an incompatible Node.js runtime version).
- `env_type`: Execution environment (`windows`, `wsl`, `macos`, `linux`, or `unknown`) [src-tauri/src/commands/misc.rs:157-171]().

Sources: [src-tauri/src/commands/misc.rs:156-203]()

---

## Npm Bin Collisions Handling

When global package managers (`npm`, `pnpm`, `bun`) attempt to link executable binaries during installation, they can trigger an `EEXIST` error if a conflicting file already exists at the target path (often caused by parallel installations or alternate tool managers) [src-tauri/src/components/apps/useToolManagement.ts:64-72]().

### Collision Detection Utility
The frontend utility function `npmBinCollisionPath` parses stderr/stdout output to extract the conflicting path [src-tauri/src/components/apps/useToolManagement.ts:68-72]():

```typescript
export function npmBinCollisionPath(detail: string): string | null {
  if (!detail.includes("EEXIST")) return null;
  const match = detail.match(/File exists:\s*(.+?)\s*$/m);
  return match?.[1] ?? null;
}
```

This prevents blindly accepting npm's suggestion to run with `--force` (which can destructively overwrite alternative installations) by isolating the collision path and prompting the user with targeted recovery options [src-tauri/src/components/apps/useToolManagement.ts:64-72]().

Sources: [src-tauri/src/components/apps/useToolManagement.ts:64-72](), [tests/components/npmBinCollision.test.ts:1-29]()

---

## Environment Conflict Detection

Managed AI CLI tools rely heavily on environment variables for API keys and endpoint routing (`ANTHROPIC_*`, `OPENAI_*`, `GEMINI_*`, `XAI_API_KEY`). Conflicting environment variables set globally in the operating system or user profile shell scripts can bypass CC Switch proxy routing or authentication injections.

### Conflict Detection Engine
The module `src-tauri/src/services/env_checker.rs` provides `check_env_conflicts` to scan for conflicting variables. 

1. **Keyword Mapping**: Each managed tool specifies keyword filters (exact matches or prefix rules). For instance, `claude` targets `ANTHROPIC` prefixes, while `grok` targets `XAI_API_KEY` and `GROK_DEFAULT_MODEL`.
2. **System Environment Inspection**:
   - On **Windows**, it inspects user and machine environment keys via the Windows Registry (`HKEY_CURRENT_USER\Environment` and `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\Session Manager\Environment`).
   - On **Unix/macOS**, it reads active process environment variables.
3. **Shell Configuration File Scanning (Unix)**: It parses standard shell profile files (`.bashrc`, `.bash_profile`, `.zshrc`, `.zprofile`, `.profile`) line-by-line looking for `export VAR=value` or assignment patterns matching tool keywords.

Sources: [src-tauri/src/commands/misc.rs:1-173]()

---

## Application Synchronization Architecture

The `ProviderService` and `McpService` coordinate data flow from the internal SQLite database to live configuration files across all managed applications, applying atomic file writes (`atomic_write`) to prevent corruption during failures [src-tauri/tests/dsh_commands.rs:119-179]().

Sources: [src-tauri/tests/dsh_commands.rs:119-179]()

---

# Page: Deep Links and Import

# Deep Links and Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/deeplink/parser.rs](src-tauri/src/deeplink/parser.rs)
- [src-tauri/src/deeplink/provider.rs](src-tauri/src/deeplink/provider.rs)
- [src-tauri/src/deeplink/tests.rs](src-tauri/src/deeplink/tests.rs)
- [src/components/DeepLinkImportDialog.tsx](src/components/DeepLinkImportDialog.tsx)
- [src/lib/api/deeplink.ts](src/lib/api/deeplink.ts)

</details>



## Purpose and Scope

The deep link system provides a one-click mechanism for importing resources into CC Switch. When a user clicks a `ccswitch://` link, the application intercepts the request via OS-level protocol registration, parses and validates it using the `deeplink` Rust module `[src-tauri/src/deeplink/tests.rs:1-11]()`, merges any remote or embedded configurations, presents a confirmation dialog in the React frontend `[src/components/DeepLinkImportDialog.tsx:1-42]`, and executes the import via specialized service handlers.

Sources: `[src-tauri/src/deeplink/tests.rs:1-11]()`, `[src/components/DeepLinkImportDialog.tsx:1-42]()`

---

## Deep Link URL Format

### Protocol Structure

Deep links follow the pattern:
`ccswitch://[version]/import?resource=[type]&[params]` `[src-tauri/src/deeplink/parser.rs:11-16]()`

**Core Parameters**:

| Parameter | Required | Description | Example |
| :--- | :--- | :--- | :--- |
| `version` | Yes | Protocol version (currently `v1`) `[src-tauri/src/deeplink/parser.rs:28-39]()` | `ccswitch://v1/...` |
| `resource` | Yes | Resource type: `provider`, `prompt`, `mcp`, `skill` `[src-tauri/src/deeplink/parser.rs:52-67]()` | `resource=provider` |
| `app` | Contextual | Target application (e.g., `claude`, `codex`, `gemini`, `opencode`, `openclaw`, `hermes`) `[src-tauri/src/deeplink/parser.rs:86-112]()` | `app=claude` |
| `name` | Yes | Display name of the resource `[src-tauri/src/deeplink/parser.rs:114-118]()` | `name=MyProvider` |

### Configuration and Usage (v3.8/v3.9+)

Modern deep links support advanced configuration options:
*   **`config`**: Base64-encoded JSON/TOML configuration content `[src-tauri/src/deeplink/parser.rs:171-179]()`.
*   **`configUrl`**: Remote URL to fetch configuration from `[src-tauri/src/deeplink/parser.rs:174-179]()`.
*   **`usageScript`**: Base64-encoded JavaScript for usage/quota tracking `[src-tauri/src/deeplink/parser.rs:183-195]()`.
*   **`usageEnabled`**: Boolean flag to enable usage tracking `[src-tauri/src/deeplink/parser.rs:183-187]()`.

Sources: `[src-tauri/src/deeplink/tests.rs:1-182]()`, `[src-tauri/src/deeplink/parser.rs:11-195]()`, `[src/lib/api/deeplink.ts:1-72]()`

---

## Backend Architecture and Parsing

The backend logic is centralized in the `deeplink` module. It uses `url::Url` to decompose the string and dispatches to specific resource parsers `[src-tauri/src/deeplink/parser.rs:15-68]()`.

Title: Deep Link Parser Data Flow
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        URL["ccswitch:// URL Request"]
    end

    subgraph "CodeEntitySpace"
        MainParser["parse_deeplink_url()<br/>src-tauri/src/deeplink/parser.rs:15-68"]
        ProviderParser["parse_provider_deeplink()<br/>src-tauri/src/deeplink/parser.rs:81-195"]
        RequestStruct["DeepLinkImportRequest struct<br/>src/lib/api/deeplink.ts:5-72"]
        ImportProvider["import_provider_from_deeplink()<br/>src-tauri/src/deeplink/provider.rs:28-178"]
    end

    URL --> MainParser
    MainParser --> ProviderParser
    ProviderParser --> RequestStruct
    RequestStruct --> ImportProvider
```
Sources: `[src-tauri/src/deeplink/parser.rs:15-195]()`, `[src-tauri/src/deeplink/provider.rs:28-178]`, `[src/lib/api/deeplink.ts:5-72]()`

---

## Frontend Integration and Configuration Merging

The `DeepLinkImportDialog` component acts as the global controller for all deep link interactions, listening for Tauri events and orchestrating confirmation and import workflows `[src/components/DeepLinkImportDialog.tsx:1-116]()`.

Title: Deep Link Import Sequence
```mermaid
sequenceDiagram
    participant Event as "Tauri Event (deeplink-pending)"
    participant Dialog as "DeepLinkImportDialog<br/>src/components/DeepLinkImportDialog.tsx:86-206"
    participant API as "deeplinkApi<br/>src/lib/api/deeplink.ts:105-158"
    participant RustBackend as "parse_and_merge_config()<br/>src-tauri/src/deeplink/provider.rs:28-41"

    Event->>Dialog: "Payload received"
    opt Has configUrl or config
        Dialog->>API: "mergeDeeplinkConfig()"
        API->>RustBackend: "Invoke merge backend"
        RustBackend-->>Dialog: "Merged request"
    end
    Dialog->>API: "importFromDeeplink()"
    API-->>Dialog: "ImportResult"
```
Sources: `[src/components/DeepLinkImportDialog.tsx:86-206]()`, `[src/lib/api/deeplink.ts:105-158]`, `[src-tauri/src/deeplink/provider.rs:28-41]()`

---

## Security, Validation, and Robustness

Deep link inputs are treated as untrusted and undergo strict sanitization before persisting data:
*   **URL Scheme Validation**: Ensures incoming URLs strictly use the `ccswitch://` protocol `[src-tauri/src/deeplink/parser.rs:20-27]()`.
*   **Icon and Asset Filtering**: Restricts incoming `icon` parameters to strict builtin identifiers and validates safe `iconUrl` formats to prevent local file inclusion or loopback leaks `[src-tauri/src/deeplink/parser.rs:73-80]()`, `[src-tauri/src/deeplink/tests.rs:83-128]()`.
*   **Endpoint URL Validation**: Validates endpoint formats and sub-components when parsing provider definitions `[src-tauri/src/deeplink/parser.rs:124-139]()`.

Sources: `[src-tauri/src/deeplink/parser.rs:20-139]()`, `[src-tauri/src/deeplink/tests.rs:83-128]()`

---

## Import Execution Result Handling

The frontend processes polymorphic results from the backend via `deeplinkApi.importFromDeeplink` to refresh appropriate UI states `[src/lib/api/deeplink.ts:153-158]()`:
*   **Providers**: Invokes `ProviderService::add` or `ProviderService::add_without_switching` depending on configuration and app type `[src-tauri/src/deeplink/provider.rs:141-151]()`.
*   **Prompts, MCP, and Skills**: Dispatches through unified validation blocks and returns typed results back to the frontend event loop `[src/lib/api/deeplink.ts:83-93]()`.

Sources: `[src-tauri/src/deeplink/provider.rs:141-178]`, `[src/lib/api/deeplink.ts:83-158]()`

---

# Page: System Tray and Tray Panel

# System Tray and Tray Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/provider.rs](src-tauri/src/commands/provider.rs)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/linux_fix.rs](src-tauri/src/linux_fix.rs)
- [src-tauri/src/proxy/providers/copilot_auth.rs](src-tauri/src/proxy/providers/copilot_auth.rs)
- [src-tauri/src/tray.rs](src-tauri/src/tray.rs)
- [src-tauri/src/tray_panel.rs](src-tauri/src/tray_panel.rs)
- [src/components/CopilotQuotaFooter.tsx](src/components/CopilotQuotaFooter.tsx)
- [src/components/settings/auth/AccountQuota.tsx](src/components/settings/auth/AccountQuota.tsx)
- [src/lib/api/copilot.ts](src/lib/api/copilot.ts)
- [src/lib/query/copilot.ts](src/lib/query/copilot.ts)
- [src/tray-panel/api.ts](src/tray-panel/api.ts)
- [src/tray-panel/tray-panel.css](src/tray-panel/tray-panel.css)
- [tests/components/TrayPanel.styles.test.ts](tests/components/TrayPanel.styles.test.ts)
- [tests/components/TrayPanel.test.tsx](tests/components/TrayPanel.test.tsx)
- [tests/lib/copilotQuota.test.tsx](tests/lib/copilotQuota.test.tsx)

</details>



## Purpose and Scope

System Tray Integration provides a persistent background presence for CC Switch, enabling quick access to provider switching, usage monitoring, and window management without requiring the main window to be visible. The system supports dynamic menu generation, a floating or joined tray quick panel window (`tray-panel`), real-time subscription quota updates, platform-specific glass/frosted rendering for macOS, Windows, and Linux, "Lightweight Mode," and silent startup.

Sources: `[src-tauri/src/tray.rs:1-10]`, `[src-tauri/src/tray_panel.rs:1-15]`, `[src-tauri/src/lightweight.rs:5-31]`

---

## Architecture and Data Flow

The system tray subsystem spans both native Rust backend management and a dedicated frontend glass panel. The backend module `[src-tauri/src/tray.rs:1-195]()` controls Tauri native menu structures and OS-level events when native menus are enabled, while `[src-tauri/src/tray_panel.rs:1-191]()` manages a popup webview window (`tray-panel`) for advanced quick-switching.

Title: Natural Language Space to Code Entity Space Mapping for Tray and Quick Panel
```mermaid
graph TB
    subgraph "Frontend_React_Space"
        TrayPanelApp["TrayPanel.tsx"]
        PanelApi["trayPanelApi (api.ts)"]
    end
    
    subgraph "Backend_Rust_Space"
        TrayMod["tray.rs"]
        PanelMod["tray_panel.rs"]
        Lib["lib.rs"]
        Lightweight["lightweight.rs"]
        AppState["AppState"]
    end
    
    subgraph "Core_Entities"
        PanelLabel["PANEL_LABEL = tray-panel"]
        StateCmd["tray_panel_state()"]
        PlacementCmd["tray_panel_placement()"]
        LayoutCmd["tray_panel_layout()"]
        EventHandler["handle_tray_menu_event()"]
    end

    TrayPanelApp -->|"invoke tray_panel_state"| StateCmd
    TrayPanelApp -->|"invoke tray_panel_placement"| PlacementCmd
    TrayPanelApp -->|"invoke tray_panel_layout"| LayoutCmd
    PanelApi --> PanelMod
    Lib --> TrayMod
    Lib --> PanelMod
    PanelMod --> AppState
    TrayMod --> EventHandler
    EventHandler -->|"toggle lightweight"| Lightweight
```

Sources: `[src-tauri/src/tray.rs:1-43]`, `[src-tauri/src/tray_panel.rs:25-48]`, `[src/tray-panel/api.ts:131-138]`

---

## Tray Quick Panel Window and Platform Rendering

Depending on the operating system and user settings, clicking the tray icon either opens a native drop-down menu or launches the `tray-panel` window (`[src-tauri/src/tray_panel.rs:28-32]()`). Linux uses native menus (`uses_native_menu()`), whereas macOS and Windows default to the quick panel window.

*   **macOS**: Uses floating layout (`style::LAYOUT = "floating"`) with native system glass (`style::GLASS = "native"`), such as `NSGlassEffectView` or `NSVisualEffectView` materials (`[src-tauri/src/tray_panel.rs:49-55]()`, `[src/tray-panel/tray-panel.css:27-40]()`).
*   **Windows**: Uses joined layout (`style::LAYOUT = "joined"`) with frosted canvas (`style::GLASS = "frosted"`), keeping window areas outside cards transparent and non-interactive (`[src-tauri/src/tray_panel.rs:56-62]()`, `[src/tray-panel/tray-panel.css:44-69]()`).
*   **Linux**: Uses opaque solid backgrounds and inner canvas rendering to avoid WebKitGTK transparent composition limitations (`[src-tauri/src/tray_panel.rs:63-70]()`, `[src/tray-panel/tray-panel.css:71-86]()`).

Title: Tray Panel Rendering and Positioning Data Flow
```mermaid
graph TD
    subgraph "Trigger"
        TrayClick["Tray Icon Click Event"]
        NativeCheck["uses_native_menu()"]
    end
    
    subgraph "Backend_Placement"
        CalcPlacement["tray_panel_placement()"]
        BuildPanel["WebviewWindowBuilder::new(PANEL_LABEL)"]
    end
    
    subgraph "Frontend_Rendering"
        PanelInit["TrayPanel.tsx mount"]
        FetchPlacement["trayPanelApi.placement()"]
        ApplyStyles["data-glass and data-layout attributes"]
        ReportLayout["trayPanelApi.layout(PanelLayout)"]
    end

    TrayClick --> NativeCheck
    NativeCheck -->|False| CalcPlacement
    CalcPlacement --> BuildPanel
    BuildPanel --> PanelInit
    PanelInit --> FetchPlacement
    FetchPlacement --> ApplyStyles
    ApplyStyles --> ReportLayout
```

Sources: `[src-tauri/src/tray_panel.rs:25-70]`, `[src/tray-panel/tray-panel.css:1-100]`, `[src/tray-panel/api.ts:131-138]`

---

## Tray Menu Structure & Dynamic Generation

When native menus are active, the tray menu is constructed from switchable applications defined in `TRAY_APPS` (`[src-tauri/src/tray.rs:37-44]()`). Additive applications (like OpenCode, OpenClaw, Hermes, Pi, MiniMax Code, Kimi Code, DeepSeek Harness, Oh My Pi) do not enter the tray.

| Section / App | AppType | Display Identifier |
| :--- | :--- | :--- |
| Claude Code | `AppType::Claude` | Claude Code `[src-tauri/src/tray.rs:48]()` |
| Claude Desktop | `AppType::ClaudeDesktop` | Claude Desktop `[src-tauri/src/tray.rs:49]()` |
| Codex | `AppType::Codex` | Codex `[src-tauri/src/tray.rs:50]()` |
| Gemini CLI | `AppType::Gemini` | Gemini CLI `[src-tauri/src/tray.rs:51]()` |
| Grok Build | `AppType::GrokBuild` | Grok Build `[src-tauri/src/tray.rs:52]()` |

To prevent closing active menus on macOS during quota refreshes, the system stores submenu handles in `TRAY_SECTION_SUBMENUS` (`[src-tauri/src/tray.rs:72-78]()`) for in-place title updates.

Sources: `[src-tauri/src/tray.rs:37-78]`

---

## Lightweight Mode & Window Lifecycle

Lightweight mode allows minimizing resource consumption by destroying the main WebView window while preserving background proxy and tray routines.

*   **State Control**: Managed via atomic flags in `[src-tauri/src/lightweight.rs:5-31]()`.
*   **Entering Lightweight Mode**: Hides/destroys the window instance via Tauri window APIs and updates taskbar visibility flags (`[src-tauri/src/lightweight.rs:8-24]()`).
*   **Exiting Lightweight Mode**: Restores or recreates the WebView window and triggers platform-specific rendering nudges (such as `nudge_main_window` on Linux) if required (`[src-tauri/src/lightweight.rs:33-77]`, `[src-tauri/src/linux_fix.rs:1-60]()`).

Sources: `[src-tauri/src/lightweight.rs:5-77]`, `[src-tauri/src/linux_fix.rs:1-60]`

---

## Event Handling and Internationalization (i18n)

Both native menus and the quick panel utilize localized text structures to match system settings without relying on heavy frontend i18n bundles at startup.

*   **Tray Texts**: `TrayTexts` (`[src-tauri/src/tray.rs:81-190]()`) provides translations for English, Japanese, Traditional Chinese, and Simplified Chinese.
*   **Panel Texts**: `PanelTexts` (`[src-tauri/src/tray_panel.rs:76-190]()`) provides panel-specific headings, search placeholders, and duration formats (`durationDays`, `durationHours`, `durationMinutes`).
*   **Locale Detection**: `detect_system_tray_language()` (`[src-tauri/src/tray.rs:180-186]()`) queries `sys_locale` (`[src-tauri/src/tray.rs:182]()`) to map system preferences to supported language codes.

Sources: `[src-tauri/src/tray.rs:81-190]`, `[src-tauri/src/tray_panel.rs:76-190]`

---

# Page: Terminal Integration

# Terminal Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/misc.rs](src-tauri/src/commands/misc.rs)
- [src-tauri/src/dsh_config.rs](src-tauri/src/dsh_config.rs)
- [src-tauri/tests/dsh_commands.rs](src-tauri/tests/dsh_commands.rs)
- [src/components/settings/DirectorySettings.tsx](src/components/settings/DirectorySettings.tsx)
- [src/components/settings/sections/AppConfigSection.tsx](src/components/settings/sections/AppConfigSection.tsx)
- [src/hooks/useDirectorySettings.ts](src/hooks/useDirectorySettings.ts)
- [src/hooks/useSettings.ts](src/hooks/useSettings.ts)

</details>



The Terminal Integration feature enables users to launch a command-line shell directly from the CC Switch UI with provider-specific environment variables and working directories pre-configured. This facilitates immediate, authenticated access to AI CLI tools (such as Claude Code, Codex, Gemini CLI, OpenCode, OpenClaw, Hermes, Grok Build, Pi, and MiniMax Code) without manually configuring shell environments.

---

## Overview

When a user triggers a terminal action, CC Switch invokes platform-specific terminal launchers via the Tauri backend (`src-tauri/src/session_manager/terminal/mod.rs`) [src-tauri/src/session_manager/terminal/mod.rs:3-32](). This automatically provisions the required environment context and resume command.

**Key Features:**
- **One-click Terminal Launch**: Direct access to CLI tools with provider context and working directory (`cwd`) persistence.
- **Cross-platform Terminal Selection**: Support for macOS, Windows, and Linux terminal emulators, configured via `TerminalSelect` [src/components/settings/TerminalSettings.tsx:83-109]().
- **Tool Version and Environment Detection**: Identification of tool installation state, environment type, and execution health via `get_tool_versions` [src-tauri/src/commands/misc.rs:170-195]().
- **WSL Distribution Support**: Specialized handling for Windows Subsystem for Linux (WSL) environments, including distro binding and custom shell preferences (`WslShellPreferenceInput`) [src-tauri/src/commands/misc.rs:135-142]().

Sources: `[src-tauri/src/session_manager/terminal/mod.rs:3-32]`, `[src/components/settings/TerminalSettings.tsx:83-109]`, `[src-tauri/src/commands/misc.rs:170-195]`

---

## User Interaction Flow

The terminal launch sequence bridges frontend UI components with backend process execution through Tauri's IPC bridge.

### Diagram: Terminal Launch Data Flow (Natural Language to Code Entity Space)
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UI_CARD["UserProviderCard"]
        UI_ACT["ActionTriggerButton"]
        UI_SET["TerminalSelectorUI"]
    end

    subgraph "CodeEntitySpace"
        PC["ProviderCard.tsx"]
        PA["ProviderActions.tsx"]
        TS["TerminalSettings.tsx"]
        CMD["open_provider_terminal"]
        LT["launch_terminal"]
    end

    subgraph "OSExecutionSpace"
        OSAS["osascript Terminal.app"]
        OPEN["open iTerm Ghostty"]
        CMD_EXE["cmd powershell wt"]
    end

    UI_CARD -->|"Click"| PC
    UI_ACT -->|"onOpenTerminal"| PA
    UI_SET -->|"Selects Target"| TS
    PA -->|"providersApi.openTerminal"| CMD
    TS -->|"Configures terminal target"| CMD
    CMD -->|"Calls"| LT
    LT -->|"Dispatches target"| OSAS
    LT -->|"Dispatches target"| OPEN
    LT -->|"Dispatches target"| CMD_EXE
```
Sources: `[src/components/providers/ProviderCard.tsx]`, `[src/components/providers/ProviderActions.tsx]`, `[src-tauri/src/session_manager/terminal/mod.rs:3-32]`

---

## Terminal Selection and Configuration

Users configure their preferred terminal application in Settings. The `TerminalSelect` component (`src/components/settings/TerminalSettings.tsx`) provides platform-specific options determined by `getTerminalOptions` [src/components/settings/TerminalSettings.tsx:49-61]().

| Platform | Terminal Options (`value`) | Default |
|----------|---------------------------|---------|
| **macOS** | `terminal`, `iterm2`, `alacritty`, `kitty`, `ghostty`, `otty`, `wezterm`, `kaku`, `warp` | `terminal` |
| **Windows** | `cmd`, `powershell`, `wt` (Windows Terminal) | `cmd` |
| **Linux** | `gnome-terminal`, `konsole`, `xfce4-terminal`, `alacritty`, `kitty`, `ghostty` | `gnome-terminal` |

Sources: `[src/components/settings/TerminalSettings.tsx:12-75]`

---

## Cross-Platform Terminal Abstraction and Shell Escaping

The Rust backend implements a unified terminal abstraction layer in `src-tauri/src/session_manager/terminal/mod.rs`. The core entry point `launch_terminal` inspects the target string and dispatches to specialized handlers [src-tauri/src/session_manager/terminal/mod.rs:3-32]().

### Implementation Details: macOS Launchers
On macOS, terminal applications are controlled via AppleScript (`osascript`) or CLI wrappers:
- **Terminal.app / iTerm2**: Uses `launch_macos_terminal` and `launch_iterm` which format AppleScript commands with escaped strings (`escape_osascript`) [src-tauri/src/session_manager/terminal/mod.rs:34-55](), [src-tauri/src/session_manager/terminal/mod.rs:156-181]().
- **Ghostty / Kitty / Alacritty**: Invoked using system `open` commands with custom argument arrays specifying working directories and shell execution payloads [src-tauri/src/session_manager/terminal/mod.rs:183-215]().
- **Otty**: Locates the CLI executable through `find_otty_cli` across standard paths (`/Applications`, `~/Applications`, `/usr/local/bin`, `/opt/homebrew/bin`) and executes tab or window opening commands [src-tauri/src/session_manager/terminal/mod.rs:88-154]().

### Diagram: Terminal Dispatch Architecture (Code Entity Space)
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        LT_FN["launch_terminal"]
        MAC_TERM["launch_macos_terminal"]
        ITERM["launch_iterm"]
        GHOSTTY["launch_ghostty"]
        OTTY["launch_otty"]
        OTTY_CLI["find_otty_cli"]
    end

    LT_FN -->|"target == terminal"| MAC_TERM
    LT_FN -->|"target == iterm"| ITERM
    LT_FN -->|"target == ghostty"| GHOSTTY
    LT_FN -->|"target == oty"| OTTY
    OTTY --> OTTY_CLI

    MAC_TERM --> OSAS["osascript -e"]
    ITERM --> OSAS
    GHOSTTY --> OPEN_CMD["open -na Ghostty"]
    OTTY --> CLI_EXEC["Command::new(otty_cli)"]
```
Sources: `[src-tauri/src/session_manager/terminal/mod.rs:3-154]`

---

## Tool Environment and WSL Support

CC Switch performs environment detection to determine if CLI tools operate natively or within Windows Subsystem for Linux (WSL).

- **`ToolVersion` Struct**: Contains attributes such as `env_type` (`"windows"`, `"wsl"`, `"macos"`, `"linux"`, `"unknown"`), `wsl_distro`, and `installed_but_broken` [src-tauri/src/commands/misc.rs:116-129]().
- **WSL Shell Preferences**: Handled via `WslShellPreferenceInput`, allowing users to designate custom shells (`wsl_shell`) and execution flags (`wsl_shell_flag`) for tools running inside specific WSL distributions [src-tauri/src/commands/misc.rs:135-142]().
- **Silent Tool Lifecycle Actions**: Tool installations and updates run via `run_tool_lifecycle_silently`, leveraging `CREATE_NO_WINDOW` (`0x08000000`) on Windows to suppress console window flashing [src-tauri/src/commands/misc.rs:16-21]().

Sources: `[src-tauri/src/commands/misc.rs:116-142]`, `[src-tauri/src/commands/misc.rs:16-21]`

---

## Error Handling

The terminal integration layer includes guards and validation checks:
- **Empty Commands**: `launch_terminal` rejects empty or whitespace-only commands, returning `Err("Resume command is empty")` [src-tauri/src/session_manager/terminal/mod.rs:9-11]().
- **Platform Restrictions**: Interactive terminal resume execution via `launch_terminal` is restricted to macOS in the current implementation scope, returning an explicit error on unsupported host platforms [src-tauri/src/session_manager/terminal/mod.rs:13-15]().
- **Broken Installations**: The `ToolVersion` structure flags installations where the binary exists but fails execution checks (e.g., incompatible Node.js runtimes) via `installed_but_broken` [src-tauri/src/commands/misc.rs:122-124]().

Sources: `[src-tauri/src/session_manager/terminal/mod.rs:9-15]`, `[src-tauri/src/commands/misc.rs:122-124]`

---

# Page: Workspace and Memory Features

# Workspace and Memory Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/custom_icon.rs](src-tauri/src/commands/custom_icon.rs)
- [src-tauri/src/commands/deeplink.rs](src-tauri/src/commands/deeplink.rs)
- [src-tauri/src/commands/global_proxy.rs](src-tauri/src/commands/global_proxy.rs)
- [src-tauri/src/commands/hermes.rs](src-tauri/src/commands/hermes.rs)
- [src-tauri/src/commands/import_export.rs](src-tauri/src/commands/import_export.rs)
- [src/components/hermes/HermesMemoryPanel.tsx](src/components/hermes/HermesMemoryPanel.tsx)
- [src/components/mcp/McpFormModal.tsx](src/components/mcp/McpFormModal.tsx)
- [src/components/prompts/PiNativePromptResources.tsx](src/components/prompts/PiNativePromptResources.tsx)
- [src/components/prompts/PromptFormPanel.tsx](src/components/prompts/PromptFormPanel.tsx)
- [src/components/sessions/reader/SessionReaderHeader.tsx](src/components/sessions/reader/SessionReaderHeader.tsx)
- [src/components/skills/RepoManagerPanel.tsx](src/components/skills/RepoManagerPanel.tsx)
- [src/tray-panel/TrayPanel.tsx](src/tray-panel/TrayPanel.tsx)

</details>



The CC Switch workspace and memory management system provides a structured environment for AI agents (specifically OpenClaw and Hermes agents) to persist their identity, configuration tools, and long-term knowledge. This page offers a high-level overview of workspace file management and memory features, bridging the gap between raw CLI configuration files and user interfaces for agent "souls" and memories.

For detailed technical documentation, refer to the child pages:
- [OpenClaw Workspace Files](#10.1) — Document the OpenClaw workspace file system (`AGENTS.md`, `SOUL.md`, `USER.md`, `MEMORY.md`), tools/env panels, and the Daily Memory panel.
- [Hermes Memory Management](#10.2) — Explain Hermes agent memory kinds, the memory editor UI, character limits, enable/disable toggles, and Hermes config roundtrip.

Sources: [src-tauri/src/commands/workspace.rs:9-35](), [src-tauri/src/hermes_config.rs:8-31]()

## OpenClaw Workspace Management

OpenClaw utilizes a dedicated workspace directory located by default at `~/.openclaw/workspace/` [src-tauri/src/commands/workspace.rs:61](). This directory contains a set of whitelisted Markdown files that define the agent's behavior, operational context, and daily logs.

CC Switch provides the `WorkspaceFilesPanel` component [src/components/workspace/WorkspaceFilesPanel.tsx:55]() to manage core identity files (`AGENTS.md`, `SOUL.md`, `IDENTITY.md`) [src-tauri/src/commands/workspace.rs:11-14]() and operational state files (`TOOLS.md`, `MEMORY.md`, `HEARTBEAT.md`) [src-tauri/src/commands/workspace.rs:15-17](). Additionally, the Daily Memory subsystem coordinates time-stamped files in the `workspace/memory/` subdirectory using `YYYY-MM-DD.md` naming conventions [src-tauri/src/commands/workspace.rs:35]() through `DailyMemoryPanel` [src/components/workspace/DailyMemoryPanel.tsx:43]() and `search_daily_memory_files` [src-tauri/src/commands/workspace.rs:194]().

For deep technical details, see [OpenClaw Workspace Files](#10.1).

Sources: [src-tauri/src/commands/workspace.rs:9-35](), [src/components/workspace/WorkspaceFilesPanel.tsx:30-52](), [src/lib/api/workspace.ts:20-56](), [src/components/workspace/DailyMemoryPanel.tsx:42-192]()

## Hermes Memory Management

Hermes agents manage persistent knowledge via `~/.hermes/config.yaml` [src-tauri/src/hermes_config.rs:101]() alongside dedicated memory blobs. Unlike OpenClaw's flat file system, Hermes memory separates entries into specific kinds (such as `USER.md` and `MEMORY.md`) bound by character budgets and enablement toggles exposed through `hermesApi` [src/lib/api/hermes.ts:53-61]() and managed in `HermesMemoryPanel` [src/components/hermes/HermesMemoryPanel.tsx:66]().

CC Switch supports memory editing, character-budget tracking via `useHermesMemory` [src/hooks/useHermes.ts:68](), web UI integration with the local Hermes FastAPI server on port 9119 via `open_hermes_web_ui` [src-tauri/src/commands/hermes.rs:98](), and atomic persistence via `set_hermes_memory` [src-tauri/src/commands/hermes.rs:64]().

For deep technical details, see [Hermes Memory Management](#10.2).

Sources: [src-tauri/src/hermes_config.rs:8-31](), [src-tauri/src/commands/hermes.rs:58-143](), [src/lib/api/hermes.ts:18-67](), [src/hooks/useHermes.ts:15-174]()

## Architecture Overview

The diagrams below map natural language configuration concepts to their underlying code entities and file storage locations.

### OpenClaw Workspace Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentPersonality"]
        B["LongTermMemory"]
        C["DailyLogs"]
    end

    subgraph "CodeEntitySpace"
        D["WorkspaceFilesPanel"]
        E["workspaceApi.readFile"]
        F["list_daily_memory_files"]
        S["search_daily_memory_files"]
    end

    subgraph "FileSystemSSOT"
        G["OpenclawWorkspaceSoulFile"]
        H["OpenclawWorkspaceMemoryFile"]
        I["OpenclawDailyMemoryMarkdown"]
    end

    A --> D
    D --> E
    E --> G
    B --> H
    C --> F
    F --> I
    S --> I
```
Sources: [src/components/workspace/WorkspaceFilesPanel.tsx:30-52](), [src-tauri/src/commands/workspace.rs:9-20](), [src/lib/api/workspace.ts:20-56]()

### Hermes Memory and Configuration Flow

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_MEM["MemoryToggles"]
        NL_LIMIT["CharacterBudgets"]
        NL_WEB["AgentDashboard"]
    end

    subgraph "CodeEntitySpace"
        CMD_TOGGLE["set_hermes_memory_enabled"]
        CMD_LIMIT["get_hermes_memory_limits"]
        CMD_PROBE["open_hermes_web_ui"]
        CMD_DASH["launch_hermes_dashboard"]
    end

    subgraph "ConfigurationSpace"
        YAML["HermesConfigYaml"]
        WEB["FastApiServer9119"]
        TERM["TerminalProcess"]
    end

    NL_MEM --> CMD_TOGGLE
    NL_LIMIT --> CMD_LIMIT
    NL_WEB --> CMD_PROBE
    CMD_TOGGLE --> YAML
    CMD_LIMIT --> YAML
    CMD_PROBE --> WEB
    CMD_DASH --> TERM
```
Sources: [src-tauri/src/hermes_config.rs:8-31](), [src-tauri/src/commands/hermes.rs:68-130](), [src/lib/api/hermes.ts:18-67]()

## Feature Comparison

| Feature | OpenClaw Workspace | Hermes Memory |
| :--- | :--- | :--- |
| **Primary Config** | Markdown Files (`.md`) | YAML (`config.yaml`) + Markdown |
| **Storage Path** | `~/.openclaw/workspace/` [src-tauri/src/commands/workspace.rs:61]() | `~/.hermes/` [src-tauri/src/hermes_config.rs:53]() |
| **Search** | Full-text (Daily Memory) [src-tauri/src/commands/workspace.rs:194]() | Via Hermes Web UI [src-tauri/src/commands/hermes.rs:98]() |
| **Persistence** | Atomic Text Write [src-tauri/src/commands/workspace.rs:148]() | Atomic YAML Write [src-tauri/src/hermes_config.rs:33]() |
| **API Entry** | `workspaceApi` [src/lib/api/workspace.ts:20]() | `hermesApi` [src/lib/api/hermes.ts:18]() |
| **Memory Kinds** | Whitelisted filenames [src-tauri/src/commands/workspace.rs:10]() | `USER`, `MEMORY` blobs [src/lib/api/hermes.ts:40]() |
| **Env Management** | `EnvPanel.tsx` [src/components/openclaw/EnvPanel.tsx:11]() | Via Web UI [src/lib/api/hermes.ts:11-14]() |

Sources: [src-tauri/src/commands/workspace.rs:10-20](), [src-tauri/src/hermes_config.rs:53-67](), [src/lib/api/hermes.ts:18-67](), [src-tauri/src/hermes_config.rs:115-120]()

---

# Page: OpenClaw Workspace Files

# OpenClaw Workspace Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/mcp.rs](src-tauri/src/commands/mcp.rs)
- [src-tauri/src/commands/mod.rs](src-tauri/src/commands/mod.rs)
- [src-tauri/src/commands/omp.rs](src-tauri/src/commands/omp.rs)
- [src-tauri/src/commands/openclaw.rs](src-tauri/src/commands/openclaw.rs)
- [src-tauri/src/commands/pi.rs](src-tauri/src/commands/pi.rs)
- [src-tauri/src/commands/profile.rs](src-tauri/src/commands/profile.rs)
- [src/config/claudeDesktopProviderPresets.ts](src/config/claudeDesktopProviderPresets.ts)
- [src/config/claudeProviderPresets.ts](src/config/claudeProviderPresets.ts)
- [src/config/codexProviderPresets.ts](src/config/codexProviderPresets.ts)
- [src/config/grokBuildProviderPresets.ts](src/config/grokBuildProviderPresets.ts)
- [src/config/hermesProviderPresets.ts](src/config/hermesProviderPresets.ts)
- [src/config/openclawProviderPresets.ts](src/config/openclawProviderPresets.ts)
- [src/config/opencodeProviderPresets.ts](src/config/opencodeProviderPresets.ts)
- [src/config/piProviderPresets.ts](src/config/piProviderPresets.ts)

</details>



## Purpose and Scope
This page documents the OpenClaw workspace file system (`AGENTS.md`, `SOUL.md`, `USER.md`, `MEMORY.md`, etc.), the tools and environment panels, and the Daily Memory panel within CC Switch. It details how the Rust backend safely exposes workspace file operations via Tauri IPC commands, how the React frontend renders editors and panels, and how OpenClaw configuration sections (`agents.defaults`, `env`, and `tools`) are managed [src-tauri/src/commands/workspace.rs:9-30](), [src-tauri/src/openclaw_config.rs:151-190](), [src/components/workspace/WorkspaceFilesPanel.tsx:55-162]().

Sources: [src-tauri/src/commands/workspace.rs:9-30](), [src-tauri/src/openclaw_config.rs:151-190](), [src/components/workspace/WorkspaceFilesPanel.tsx:55-162]()

## Workspace Architecture

OpenClaw utilizes a specialized workspace file system to manage agent personalities, system instructions, and persistent memory. These files are located in the `~/.openclaw/workspace/` directory and are managed through a combination of Rust-based file system commands and a React-based frontend editor [src-tauri/src/commands/workspace.rs:7](), [src/components/workspace/WorkspaceFilesPanel.tsx:87-96]().

### File System Structure
The workspace is rooted at `~/.openclaw/workspace/` [src-tauri/src/commands/workspace.rs:7](). CC Switch provides a management interface to interact with these files safely through a whitelist mechanism (`ALLOWED_FILES`) [src-tauri/src/commands/workspace.rs:9-20](). The application can open these directories directly in the system file explorer using `open_workspace_directory` [src/lib/api/workspace.ts:53-55]().

### Core Workspace Files
The following files are whitelisted for management within the CC Switch interface:

| Filename | Purpose | UI Icon |
| :--- | :--- | :--- |
| `AGENTS.md` | Configuration for agent behaviors and roles | `FileCode` |
| `SOUL.md` | Core personality and "inner voice" definitions | `Heart` |
| `USER.md` | Information about the user for personalized interaction | `User` |
| `IDENTITY.md` | The agent's self-identity and name | `IdCard` |
| `TOOLS.md` | Definitions and instructions for available tools | `Wrench` |
| `MEMORY.md` | Long-term persistent memory and facts | `Brain` |
| `HEARTBEAT.md` | System status and periodic update instructions | `Activity` |
| `BOOTSTRAP.md` | Initial setup and installation instructions | `Rocket` |
| `BOOT.md` | Startup sequence and initialization logic | `Power` |

Sources: [src-tauri/src/commands/workspace.rs:10-20](), [src/components/workspace/WorkspaceFilesPanel.tsx:30-52]()

## Data Flow: Workspace Management

The following diagram illustrates the flow from the user interface through the Tauri IPC bridge to the Rust backend for workspace file operations, bridging Natural Language Space to Code Entity Space.

**Workspace File Interaction Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        A["WorkspaceFilesPanel"] -- "Triggers" --> B["WorkspaceFileEditor"]
        B -- "Calls" --> C["workspaceApi.readFile"]
        B -- "Calls" --> D["workspaceApi.writeFile"]
    end

    subgraph "Code Entity Space (Backend)"
        C -- "IPC: read_workspace_file" --> E["commands/workspace.rs"]
        D -- "IPC: write_workspace_file" --> E
        E -- "Validates" --> F["ALLOWED_FILES Whitelist"]
        F -- "I/O" --> G["~/.openclaw/workspace/*.md"]
    end
```
Sources: [src/components/workspace/WorkspaceFilesPanel.tsx:54-127](), [src/lib/api/workspace.ts:20-27](), [src-tauri/src/commands/workspace.rs:9-30]()

## Daily Memory System

The Daily Memory system manages chronological Markdown files located in `~/.openclaw/workspace/memory/`. Files are named using the `YYYY-MM-DD.md` format, validated via `validate_daily_memory_filename` [src-tauri/src/commands/workspace.rs:34-44]().

### Implementation Details
- **Persistence**: Uses atomic write operations (`write_text_file`) to ensure file integrity during updates [src-tauri/src/commands/workspace.rs:138-150]().
- **Listing**: The `list_daily_memory_files` command scans the directory, extracts metadata (size, modified time), and generates a 200-character preview for the UI [src-tauri/src/commands/workspace.rs:59-115]().
- **Search**: Implements a full-text search across all memory files via `search_daily_memory_files`. It performs case-insensitive search on both filenames (dates) and content, returning snippets of ~120 characters around matches [src-tauri/src/commands/workspace.rs:188-224]().

### Daily Memory Components
The frontend utilizes `DailyMemoryPanel.tsx` to provide a full-screen management interface. It features a debounced search mechanism (300ms) to filter memory logs efficiently [src/components/workspace/DailyMemoryPanel.tsx:115-126]().

**Daily Memory Code Association**
```mermaid
graph LR
    subgraph "Natural Language Space (Frontend)"
        UI["DailyMemoryPanel.tsx"]
        API["workspaceApi.ts"]
        HOOK["loadFiles"]
    end

    subgraph "Code Entity Space (Backend)"
        CMD["commands/workspace.rs"]
        UTIL["get_openclaw_dir"]
        FS["std::fs::read_dir"]
    end

    UI --> HOOK
    HOOK --> API
    API -- "list_daily_memory_files" --> CMD
    CMD --> UTIL
    UTIL --> FS
```
Sources: [src/components/workspace/DailyMemoryPanel.tsx:181-198](), [src/lib/api/workspace.ts:29-31](), [src-tauri/src/commands/workspace.rs:59-65]()

## Configuration and Environment

OpenClaw's primary configuration is stored in `~/.openclaw/openclaw.json` (JSON5 format) [src-tauri/src/openclaw_config.rs:3-4](). CC Switch provides dedicated panels for managing specific sections of this file via `openclawApi` and custom hooks [src/lib/api/openclaw.ts:20-121](), [src/hooks/useOpenClaw.ts:14-22]().

### Agents Defaults Panel
Manages the `agents.defaults` section [src-tauri/src/openclaw_config.rs:151-160]().
- **Primary Model**: The main model used by agents [src/components/openclaw/AgentsDefaultsPanel.tsx:50]().
- **Fallbacks**: An ordered list of models to use if the primary fails [src/components/openclaw/AgentsDefaultsPanel.tsx:51]().
- **Parameters**: Configures `workspace`, `timeoutSeconds`, `contextTokens`, and `maxConcurrent` [src/components/openclaw/AgentsDefaultsPanel.tsx:147-170](). It includes a utility to handle legacy `timeout` (number) vs `timeoutSeconds` fields [src/components/openclaw/AgentsDefaultsPanel.tsx:158-161]().

Sources: [src-tauri/src/openclaw_config.rs:151-160](), [src/components/openclaw/AgentsDefaultsPanel.tsx:50-170]()

### Tools and Environment Panels
- **Tools Panel**: Manages the `tools` section. Users can select a profile (`minimal`, `coding`, `messaging`, `full`) [src-tauri/src/openclaw_config.rs:25]() and define `allow`/`deny` lists for tool execution patterns [src/components/openclaw/ToolsPanel.tsx:80-86]().
- **Env Panel**: Provides a JSON editor for the `env` section, supporting environment variables (`env.vars`) and shell configurations [src/components/openclaw/EnvPanel.tsx:80-95](). It uses `parseOpenClawEnvEditorValue` to validate input before saving [src/components/openclaw/EnvPanel.tsx:43]().

Sources: [src-tauri/src/openclaw_config.rs:25](), [src/components/openclaw/ToolsPanel.tsx:80-86](), [src/components/openclaw/EnvPanel.tsx:43-95]()

### Health and Provider Management
- **Health Checks**: The `scan_openclaw_config_health` command checks for known configuration hazards or parse errors in `openclaw.json` [src-tauri/src/openclaw_config.rs:68-76](), [src/lib/api/openclaw.ts:112-114]().
- **Provider Sync**: Supports reading live provider configurations via `get_openclaw_live_provider` [src/lib/api/openclaw.ts:116-120]().

Sources: [src-tauri/src/openclaw_config.rs:68-76](), [src/lib/api/openclaw.ts:112-120]()

### Implementation Summary Table

| Feature | Logic Location (Backend) | UI Component | Config Path |
| :--- | :--- | :--- | :--- |
| **Workspace Files** | `src-tauri/src/commands/workspace.rs` | `WorkspaceFilesPanel` | `workspace/*.md` |
| **Daily Memory** | `src-tauri/src/commands/workspace.rs` | `DailyMemoryPanel` | `workspace/memory/*.md` |
| **Model Config** | `src-tauri/src/openclaw_config.rs` | `AgentsDefaultsPanel` | `agents.defaults` |
| **Tool Permissions** | `src-tauri/src/openclaw_config.rs` | `ToolsPanel` | `tools` |
| **Environment** | `src-tauri/src/openclaw_config.rs` | `EnvPanel` | `env` |
| **Health Check** | `src-tauri/src/openclaw_config.rs` | `useOpenClawHealth` | N/A |

Sources: [src-tauri/src/commands/workspace.rs:9-150](), [src-tauri/src/openclaw_config.rs:68-190](), [src/components/workspace/WorkspaceFilesPanel.tsx:30-162](), [src/components/openclaw/ToolsPanel.tsx:33-96](), [src/components/openclaw/EnvPanel.tsx:11-106]()

---

# Page: Hermes Memory Management

# Hermes Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/custom_icon.rs](src-tauri/src/commands/custom_icon.rs)
- [src-tauri/src/commands/deeplink.rs](src-tauri/src/commands/deeplink.rs)
- [src-tauri/src/commands/global_proxy.rs](src-tauri/src/commands/global_proxy.rs)
- [src-tauri/src/commands/hermes.rs](src-tauri/src/commands/hermes.rs)
- [src-tauri/src/commands/import_export.rs](src-tauri/src/commands/import_export.rs)
- [src/components/hermes/HermesMemoryPanel.tsx](src/components/hermes/HermesMemoryPanel.tsx)
- [src/components/mcp/McpFormModal.tsx](src/components/mcp/McpFormModal.tsx)
- [src/components/prompts/PiNativePromptResources.tsx](src/components/prompts/PiNativePromptResources.tsx)
- [src/components/prompts/PromptFormPanel.tsx](src/components/prompts/PromptFormPanel.tsx)
- [src/components/sessions/reader/SessionReaderHeader.tsx](src/components/sessions/reader/SessionReaderHeader.tsx)
- [src/components/skills/RepoManagerPanel.tsx](src/components/skills/RepoManagerPanel.tsx)
- [src/tray-panel/TrayPanel.tsx](src/tray-panel/TrayPanel.tsx)

</details>



## Purpose and Scope

This page documents the Hermes Agent memory management subsystem within CC Switch. Hermes utilizes two Markdown-based memory files (`MEMORY.md` and `USER.md`) located within its configuration directory (`memories/`) to maintain cross-session context [src-tauri/src/hermes_config.rs:1-42](), [src/components/hermes/HermesMemoryPanel.tsx:27-54](). CC Switch provides a dedicated memory editor UI with character budget tracking, enable/disable toggles, atomic file persistence, and robust YAML configuration roundtripping that preserves forward-compatibility fields.

Sources: [src-tauri/src/hermes_config.rs:1-42](), [src/components/hermes/HermesMemoryPanel.tsx:27-54]()

## Memory Kinds and File Structure

Hermes memory is divided into two distinct categories represented by `MemoryKind` in the backend [src-tauri/src/commands/hermes.rs:64-72](). These files reside inside a `memories/` subdirectory under the root Hermes directory resolved by `get_hermes_dir()` [src-tauri/src/hermes_config.rs:53-67]().

The directory resolution follows a strict hierarchy:
1. Explicit path override defined in CC Switch settings (`hermes_config_dir`) [src-tauri/src/hermes_config.rs:54-56]().
2. The `HERMES_HOME` environment variable (trimmed, unexpanded) [src-tauri/src/hermes_config.rs:58-64]().
3. Platform-specific defaults (`%LOCALAPPDATA%\hermes` on Windows via `windows_local_hermes_dir()`, or `~/.hermes` on macOS/Linux) [src-tauri/src/hermes_config.rs:71-83]().

| Memory Kind | File Name | Purpose |
| :--- | :--- | :--- |
| `memory` | `MEMORY.md` | Agent working memory for facts, learned behaviors, and task progression. |
| `user` | `USER.md` | User identity context, preferences, and long-term instructions. |

### Diagram: Memory Loading (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentWorkingMemory"] --> B["UserPreferencesContext"]
    end

    subgraph "CodeEntitySpace"
        C["get_hermes_dir()"] --> D["get_hermes_memory(kind: MemoryKind)"]
        D --> E["useHermesMemory(kind, enabled)"]
        E --> F["HermesMemoryPanel.tsx"]
    end

    A -.-> C
    B -.-> C
```
Sources: [src-tauri/src/hermes_config.rs:53-67](), [src-tauri/src/commands/hermes.rs:64-72](), [src/components/hermes/HermesMemoryPanel.tsx:104-127]()

## Memory Configuration, Limits, and Editor UI

Hermes configuration (`config.yaml`) defines individual character budgets (limits) and enablement switches for each memory blob under its `memory:` section.

### Character Budgets and Limits
The backend function `read_memory_limits()` extracts character budgets from `config.yaml`, falling back to Hermes defaults (`2200` for `MEMORY.md`, `1375` for `USER.md`) if unspecified. The frontend fetches these via `useHermesMemoryLimits()` through the Tauri command `get_hermes_memory_limits` [src-tauri/src/commands/hermes.rs:75-78]().

### Enable/Disable Toggles and Editor UI
Users can independently toggle each memory file active or inactive using the `Switch` primitive inside `MemoryTabPane` [src/components/hermes/HermesMemoryPanel.tsx:111-168](). The action is handled by `useToggleHermesMemoryEnabled()`, invoking `set_hermes_memory_enabled` [src-tauri/src/commands/hermes.rs:80-86](), which updates the boolean flag in `config.yaml` via partial YAML merging without disrupting custom budgets or external provider configurations.

### Diagram: Memory Mutation & Persistence Pipeline

```mermaid
graph TD
    subgraph "FrontendHooks"
        A["useSaveHermesMemory()"] --> B["hermesApi.setMemory(kind, content)"]
        C["useToggleHermesMemoryEnabled()"] --> D["hermesApi.setMemoryEnabled(kind, enabled)"]
    end

    subgraph "TauriIPCCommands"
        B --> E["set_hermes_memory(kind, content)"]
        D --> F["set_hermes_memory_enabled(kind, enabled)"]
    end

    subgraph "RustBackendDAOs"
        E --> G["hermes_config::write_memory()"]
        F --> H["hermes_config::set_memory_enabled()"]
    end

    subgraph "FileSystemPersistence"
        G --> I["MEMORY.md"]
        H --> J["config.yaml"]
    end
```
Sources: [src-tauri/src/commands/hermes.rs:64-86](), [src-tauri/src/hermes_config.rs:53-103](), [src/components/hermes/HermesMemoryPanel.tsx:66-168]()

Sources: [src-tauri/src/hermes_config.rs:53-103](), [src-tauri/src/commands/hermes.rs:64-86](), [src/components/hermes/HermesMemoryPanel.tsx:66-168]()

## Hermes Web UI Integration and Dashboard Launch

While CC Switch manages memory files and active model pointers directly, deeper agent controls (such as cron jobs, skills, reasoning effort, and analytics) are delegated to the native Hermes FastAPI Web UI running on local port `9119`.

### Probing and Launch Sequence
The backend command `open_hermes_web_ui` [src-tauri/src/commands/hermes.rs:104-136]() executes a probe-then-launch strategy:
1. **Port Resolution**: Checks `HERMES_WEB_PORT` environment variable, defaulting to `9119` [src-tauri/src/commands/hermes.rs:105-108]().
2. **Health Probe**: Sends an HTTP GET request to `/api/status` with a 1.2-second timeout. Because Hermes enforces Bearer-token authentication on API routes, receiving either `200 OK` or `401 Unauthorized` confirms the server is operational [src-tauri/src/commands/hermes.rs:112-125]().
3. **Offline Erroring**: Connection refusals or timeouts throw `HERMES_WEB_OFFLINE_ERROR` (`hermes_web_offline`) [src-tauri/src/commands/hermes.rs:9-12]().
4. **Dashboard Fallback**: If offline, `launch_hermes_dashboard()` invokes the terminal service to execute `hermes dashboard` [src-tauri/src/commands/hermes.rs:143-150]().

### Diagram: Web UI Bridge (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentDashboardWebUI"] --> B["FastAPIHealthProbe"]
    end

    subgraph "CodeEntitySpace"
        C["open_hermes_web_ui()"] --> D["launch_hermes_dashboard()"]
        D --> E["hermes_dashboard_command_line()"]
    end

    A -.-> C
    B -.-> C
```
Sources: [src-tauri/src/commands/hermes.rs:9-12](), [src-tauri/src/commands/hermes.rs:104-150]()

Sources: [src-tauri/src/commands/hermes.rs:9-12](), [src-tauri/src/commands/hermes.rs:104-150]()

## Implementation Details and Configuration Roundtrip

### YAML Deduplication
Because legacy append operations occasionally produced duplicate top-level keys in `config.yaml` (issue #3633), configuration parsers run deduplication logic on raw configuration strings to retain the *last* occurrence of each top-level key to align with PyYAML and Hermes runtime expectations [src-tauri/src/hermes_config.rs:1-42]().

### Forward-Compatibility Roundtrip
To prevent CC Switch from stripping advanced or future Hermes fields (such as `rate_limit_delay` or `key_env`) configured via the Hermes Web UI, provider and model configurations use flattening (`[serde(flatten)]`) to preserve unknown attributes during CRUD roundtrips [src-tauri/src/hermes_config.rs:1-42]().

Sources: [src-tauri/src/hermes_config.rs:1-42]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/settings.rs](src-tauri/src/settings.rs)
- [src/components/usage/PricingConfigPanel.tsx](src/components/usage/PricingConfigPanel.tsx)
- [src/components/usage/PricingEditModal.tsx](src/components/usage/PricingEditModal.tsx)
- [src/i18n/locales/en.json](src/i18n/locales/en.json)
- [src/i18n/locales/ja.json](src/i18n/locales/ja.json)
- [src/i18n/locales/tr.json](src/i18n/locales/tr.json)
- [src/i18n/locales/zh-TW.json](src/i18n/locales/zh-TW.json)
- [src/i18n/locales/zh.json](src/i18n/locales/zh.json)
- [src/types.ts](src/types.ts)
- [tests/components/PricingConfigPanel.test.tsx](tests/components/PricingConfigPanel.test.tsx)

</details>



This page documents the internationalization (i18n) system of CC Switch, covering supported languages, translation asset organization, runtime language switching mechanisms, backend configuration persistence, and multi-language user manuals.

---

## Supported Languages

CC Switch supports five primary language variants. The translation assets are stored as hierarchical JSON files in the `src/i18n/locales/` directory.

| Language | Code | Translation File |
|----------|------|------------------|
| English | `en` | [src/i18n/locales/en.json:1-5]() |
| Chinese (Simplified) | `zh` | [src/i18n/locales/zh.json:1-5]() |
| Chinese (Traditional) | `zh-TW` | [src/i18n/locales/zh-TW.json:1-5]() |
| Japanese | `ja` | [src/i18n/locales/ja.json:1-5]() |
| Turkish | `tr` | [src/i18n/locales/tr.json:1-5]() |

The user's language preference is persisted in application settings. The backend setting management handles the storage of this preference within the configuration layer [src-tauri/src/settings.rs:1-10]().

Sources: [src/i18n/locales/en.json:1-5](), [src/i18n/locales/zh.json:1-5](), [src/i18n/locales/zh-TW.json:1-5](), [src/i18n/locales/ja.json:1-5](), [src/i18n/locales/tr.json:1-5](), [src-tauri/src/settings.rs:1-10]()

---

## I18n System Architecture

The architecture bridges the "Natural Language Space" (JSON translation files) with the "Code Entity Space" (React hooks, Tauri IPC, and Rust settings services).

### Title: Translation Flow: Natural Language to Code Entity
```mermaid
graph TB
    subgraph "Natural Language Space"
        EN["en.json"]
        ZH["zh.json"]
        ZHTW["zh-TW.json"]
        JA["ja.json"]
        TR["tr.json"]
    end
    
    subgraph "Frontend Code Space"
        I18N["i18next Engine"]
        Hook["useTranslation() hook"]
        AppComp["App.tsx"]
        SetPage["SettingsPage.tsx"]
        
        I18N --> Hook
        Hook --> AppComp
        Hook --> SetPage
    end
    
    subgraph "Backend Code Space"
        UpdateCmd["update_settings (src-tauri/src/lib.rs)"]
        SettingsStruct["AppSettings (src-tauri/src/settings.rs)"]
        
        UpdateCmd --> SettingsStruct
    end
    
    EN -.-> I18N
    ZH -.-> I18N
    ZHTW -.-> I18N
    JA -.-> I18N
    TR -.-> I18N
    
    SetPage -- "IPC: invoke('update_settings')" --> UpdateCmd
```

### Implementation Details

1. **React Integration**: The frontend utilizes `react-i18next`. Components access the translation function `t` via the `useTranslation()` hook [src/components/usage/PricingEditModal.tsx:3-3]().
2. **Settings Synchronization**: The settings page components coordinate language selection changes and dispatch updates to the backend services [src/components/usage/PricingConfigPanel.tsx:2-2]().
3. **Backend Persistence**: Settings are structured within `src-tauri/src/settings.rs`.

Sources: [src/components/usage/PricingEditModal.tsx:3-3](), [src/components/usage/PricingConfigPanel.tsx:2-2](), [src-tauri/src/settings.rs:1-10]()

---

## Translation File Structure

Translation files are organized into namespaces that correspond to major application modules or UI sections.

### Key Namespaces

| Namespace | Scope | Example Keys |
|-----------|-------|--------------|
| `common` | Universal UI labels | `add`, `save`, `loading`, `success` [src/i18n/locales/en.json:6-23]() |
| `provider` | Provider Management | `connectivityCheck`, `addNewProvider`, `importCurrent` [src/i18n/locales/en.json:101-110]() |
| `claudeConfig` | Claude Code settings | `configLabel`, `hideAttribution`, `enableToolSearch` [src/i18n/locales/zh.json:70-76]() |
| `header` | Window & Header controls | `windowMinimize`, `switchToChinese`, `viewOnGithub` [src/i18n/locales/zh.json:87-100]() |

Sources: [src/i18n/locales/en.json:6-110](), [src/i18n/locales/zh.json:70-100]()

---

## Technical Patterns

### 1. Interpolation and Plurals
Strings support dynamic injection of variables using `{{var}}` syntax. This is used for error messages, counts, and app names:
* `bulkToggleFailed`: `"Failed to update {{count}} item(s)"` [src/i18n/locales/en.json:43-43]()
* `formatError`: `"格式化失败：{{error}}"` [src/i18n/locales/zh.json:32-32]()

### 2. Nested Property Access
The i18n system uses dot notation for deep object access across forms and panels.

### 3. Language Switching Sequence

### Title: Language Change Operation Sequence
```mermaid
sequenceDiagram
    participant User
    participant SetPage as "SettingsPage.tsx"
    participant i18next as "i18next Engine"
    participant App as "App.tsx"
    participant Backend as "update_settings (src-tauri/src/lib.rs)"

    User->>SetPage: "Select Language (e.g., 'ja')"
    SetPage->>i18next: "changeLanguage('ja')"
    i18next-->>App: "Trigger Re-render with new 't' function"
    SetPage->>Backend: "invoke('update_settings', { settings })"
    Backend-->>Backend: "Save AppSettings to Storage"
    Note over User, Backend: "UI updates immediately; Preference persists across restarts"
```

Sources: [src/i18n/locales/en.json:43-43](), [src/i18n/locales/zh.json:32-32](), [src-tauri/src/settings.rs:1-10]()

---

## Specialized Localizations and Documentation

### First Run and Onboarding
CC Switch provides a localized `firstRunNotice` namespace to explain the transition from legacy CLI configs to the managed provider system [src/i18n/locales/en.json:55-60]().

### Multi-Language User Manuals
In addition to the in-app UI strings, CC Switch maintains a multi-language user manual and documentation tree located under `docs/user-manual/`:
* English: `docs/user-manual/en/README.md`
* Chinese Simplified: `docs/user-manual/zh/README.md`
* Chinese Traditional: `docs/user-manual/zh-TW/`
* Japanese: `docs/user-manual/ja/README.md`

These documents cover advanced feature guides such as proxy testing and local proxy configuration.

Sources: [src/i18n/locales/en.json:55-60]()

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/components/providers/forms/KimiProviderForm.tsx](src/components/providers/forms/KimiProviderForm.tsx)
- [src/components/providers/forms/McodeProviderForm.tsx](src/components/providers/forms/McodeProviderForm.tsx)
- [src/components/providers/forms/PiProviderForm.tsx](src/components/providers/forms/PiProviderForm.tsx)
- [src/components/providers/forms/helpers/kimiToml.ts](src/components/providers/forms/helpers/kimiToml.ts)
- [src/components/providers/forms/helpers/yamlNode.ts](src/components/providers/forms/helpers/yamlNode.ts)
- [src/components/providers/forms/shared/NativeConfigEditor.tsx](src/components/providers/forms/shared/NativeConfigEditor.tsx)
- [src/components/providers/forms/shared/index.ts](src/components/providers/forms/shared/index.ts)
- [src/hooks/useNativeConfigPath.ts](src/hooks/useNativeConfigPath.ts)

</details>



This page provides an overview of the build system, release pipeline, and deployment mechanisms for CC Switch. It covers the development build workflow, production release process across Windows, macOS, and Linux, platform-specific packaging formats, the Tauri auto-update system, and the GitHub Actions CI/CD pipeline.

As a parent page, this document keeps descriptions high-level. For details on the development environment and tooling setup, see [Development Build System](#12.1). For information on CI/CD release matrix builds and asset preparation, see [Release Pipeline](#12.2). For signature verification and manifest generation, see [Auto-Update System](#12.3). For platform-specific packaging formats, see [Platform-Specific Distribution](#12.4).

---

## Build System Architecture

CC Switch uses a dual-layer build system: **Vite** for the React frontend and **Cargo** for the Rust backend, orchestrated by the **Tauri CLI** (`@tauri-apps/cli`). The build process compiles TypeScript, bundles frontend assets, compiles Rust to native binaries, and packages everything into platform-specific installers.

### Build Pipeline Overview

```mermaid
graph TB
    subgraph "Source_Code"
        TS[""TypeScript/React (src/)""]
        RS[""Rust Backend (src-tauri/src/)""]
        CFG[""Configuration tauri.conf.json, Cargo.toml, package.json""]
    end
    
    subgraph "Development_Build"
        ViteDev[""Vite Dev Server :3000 (Hot Module Reload)""]
        CargoDebug[""cargo build (debug mode)""]
        TauriDev[""tauri dev Spawns app window""]
    end
    
    subgraph "Production_Build"
        ViteBuild[""vite build -> dist/""]
        CargoBuild[""cargo build --release (LTO + strip)""]
        TauriBuild[""tauri build Creates bundles""]
    end
    
    subgraph "Platform_Bundles"
        Windows[""MSI Installer & Portable ZIP""]
        MacOS[""Universal Binary & .app""]
        Linux[""AppImage, deb, rpm, flatpak""]
    end
    
    subgraph "Artifacts"
        Signed[""Signed Bundles (.sig files)""]
        UpdateJSON[""latest.json Update manifest""]
    end
    
    TS --> ViteDev
    TS --> ViteBuild
    RS --> CargoDebug
    RS --> CargoBuild
    CFG --> ViteDev
    CFG --> ViteBuild
    
    ViteDev --> TauriDev
    CargoDebug --> TauriDev
    
    ViteBuild --> TauriBuild
    CargoBuild --> TauriBuild
    
    TauriBuild --> Windows
    TauriBuild --> MacOS
    TauriBuild --> Linux
    
    Windows --> Signed
    MacOS --> Signed
    Linux --> Signed
    
    Signed --> UpdateJSON
```

**Sources:** [package.json:6-17](), [src-tauri/Cargo.toml:130-139](), [src-tauri/tauri.conf.json:6-11]()

### Build Configuration Files

| File | Purpose | Key Settings |
|------|---------|--------------|
| `package.json` | Frontend build scripts, dependencies | `pnpm dev`, `pnpm build`, `pnpm tauri` commands [package.json:6-9]() |
| `src-tauri/Cargo.toml` | Rust dependencies, release profile | `opt-level = "s"`, `lto = "thin"`, `strip = "symbols"` [src-tauri/Cargo.toml:130-139]() |
| `src-tauri/tauri.conf.json` | Tauri app configuration | Window size, bundle targets, updater config, identifier [src-tauri/tauri.conf.json:3-70]() |
| `.github/workflows/release.yml` | CI/CD Release pipeline | Matrix builds, signing logic, asset upload [.github/workflows/release.yml:73-87]() |

**Sources:** [package.json:1-93](), [src-tauri/Cargo.toml:1-144](), [src-tauri/tauri.conf.json:1-72](), [.github/workflows/release.yml:1-201]()

---

## Release Profile Optimization

The Rust release profile configured in `src-tauri/Cargo.toml` balances binary footprint reduction and compilation throughput [src-tauri/Cargo.toml:130-139]():

```toml
[profile.release]
codegen-units = 16
lto = "thin"
opt-level = "s"
panic = "unwind"
strip = "symbols"
```

- **Codegen Units** (`codegen-units = 16`): Balances parallel compilation speed and optimizations [src-tauri/Cargo.toml:133-133]().
- **Thin LTO** (`lto = "thin"`): Link-time optimization balancing build duration and runtime performance [src-tauri/Cargo.toml:134-134]().
- **Size Optimization** (`opt-level = "s"`): Minimizes binary and installer size for distribution [src-tauri/Cargo.toml:135-135]().
- **Panic Strategy** (`panic = "unwind"`): Retains stack unwinding to allow panic hooks to record diagnostics [src-tauri/Cargo.toml:137-137]().
- **Symbol Stripping** (`strip = "symbols"`): Removes debug symbols from release builds [src-tauri/Cargo.toml:138-138]().

**Sources:** [src-tauri/Cargo.toml:130-139]()

---

## GitHub Actions Release Pipeline

The release workflow triggers automatically on version tags (`v*`) or via manual dispatch, executing matrix builds across supported operating systems [.github/workflows/release.yml:1-16]().

### Release Workflow Matrix

```mermaid
graph LR
    subgraph "Trigger"
        TAG[""git push --tags v4.0.26""]
    end
    
    subgraph "Matrix_Jobs_Parallel"
        WIN[""windows-2022 -> MSI + Portable ZIP""]
        WIN_ARM[""windows-11-arm -> ARM64 MSI""]
        MAC[""macos-14 -> Universal .app + tar.gz""]
        LIN_X64[""ubuntu-22.04 -> AppImage/deb/rpm/flatpak""]
        LIN_ARM[""ubuntu-22.04-arm -> AppImage/deb/rpm""]
    end
    
    subgraph "Artifacts"
        ASSETS[""release-assets/ Signed bundles""]
    end
    
    subgraph "GitHub_Release"
        RELEASE[""GitHub Release v4.0.26""]
    end
    
    TAG --> WIN
    TAG --> WIN_ARM
    TAG --> MAC
    TAG --> LIN_X64
    TAG --> LIN_ARM
    
    WIN --> ASSETS
    WIN_ARM --> ASSETS
    MAC --> ASSETS
    LIN_X64 --> ASSETS
    LIN_ARM --> ASSETS
    
    ASSETS --> RELEASE
```

**Sources:** [.github/workflows/release.yml:73-87]()

For detailed information on CI checks, see [Release Pipeline](#12.2).

---

## Build Artifacts and Signatures

CC Switch leverages the Tauri updater plugin [src-tauri/tauri.conf.json:64-70]() and Minisign-based signing keys to verify production update packages.

### Signature Generation Flow

```mermaid
sequenceDiagram
    participant GH as GitHub Secrets
    participant GHA as GitHub Actions
    participant Sign as Tauri CLI (Signer)
    participant Artifact as Bundle File
    participant SigFile as .sig File
    
    GH->>GHA: TAURI_SIGNING_PRIVATE_KEY
    GHA->>Sign: Inject as Base64 Env Var
    Sign->>Artifact: Build MSI/AppImage/tar.gz
    Sign->>SigFile: Generate Minisign signature
    Note over Artifact,SigFile: Uploaded to Release Assets
```

**Sources:** [.github/workflows/release.yml:188-193](), [src-tauri/tauri.conf.json:64-70]()

---

## Platform-Specific Build Outputs

- **Windows**: MSI Installer (via WiX templates) and portable ZIP archives [src-tauri/tauri.conf.json:49-53]().
- **macOS**: Universal application binary supporting `aarch64` and `x86_64` targets [src-tauri/tauri.conf.json:54-56]().
- **Linux**: Native AppImage, `.deb`, `.rpm` packages, and Flatpak builds [.github/workflows/release.yml:116-147]().

**Sources:** [src-tauri/tauri.conf.json:38-57](), [.github/workflows/release.yml:116-147]()

For platform packaging details, see [Platform-Specific Distribution](#12.4).

---

## Build Command Reference

### Development Commands

| Command | Description |
|---------|-------------|
| `pnpm dev` | Start Vite dev server and Tauri dev window [package.json:7-7]() |
| `pnpm typecheck` | Run TypeScript type checking [package.json:12-12]() |
| `pnpm test:unit` | Execute Vitest unit test suites [package.json:15-15]() |
| `cargo clippy` | Run Rust linter across backend crates |
| `cargo test` | Execute Rust unit and integration tests |

### Production Build Commands

| Command | Description |
|---------|-------------|
| `pnpm build` | Compile production bundles for the host platform [package.json:8-8]() |
| `pnpm build:renderer` | Build Vite frontend assets exclusively [package.json:11-11]() |

**Sources:** [package.json:6-17]()

---

## Related Documentation

For deep technical dives into individual build and deployment stages, refer to the following child pages:
- [Development Build System](#12.1)
- [Release Pipeline](#12.2)
- [Auto-Update System](#12.3)
- [Platform-Specific Distribution](#12.4)

---

# Page: Development Build System

# Development Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)
- [scripts/measure-renderer.mjs](scripts/measure-renderer.mjs)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/src/proxy/loopback_probe.rs](src-tauri/src/proxy/loopback_probe.rs)
- [src-tauri/src/proxy/mod.rs](src-tauri/src/proxy/mod.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/App.tsx](src/App.tsx)
- [src/components/skills/SkillsPage.tsx](src/components/skills/SkillsPage.tsx)
- [src/components/skills/UnifiedSkillsPanel.tsx](src/components/skills/UnifiedSkillsPanel.tsx)
- [tailwind.config.cjs](tailwind.config.cjs)
- [tests/integration/App.test.tsx](tests/integration/App.test.tsx)

</details>



This page documents the development build system for CC Switch, covering the local development workflow, tooling configuration, Tauri capabilities, renderer measurement scripts, and hot-reload mechanisms used during active development.

## Overview

The development build system orchestrates three primary tools:
- **pnpm** (v10.12.3) - Package manager and script runner [package.json:21]().
- **Vite** (v7.3.0) - Frontend build tool and development server [package.json:41](), [src-tauri/tauri.conf.json:8-10]().
- **Tauri CLI** (v2.12.4) & Rust backend compiler [package.json:23](), [src-tauri/Cargo.toml:1-15]().

The system provides hot-reload for both frontend (`React`/`TypeScript`) and backend (`Rust`) code, enabling rapid iteration without manual restarts.

Sources: [package.json:21-41](), [src-tauri/Cargo.toml:1-15](), [src-tauri/tauri.conf.json:8-10]().

## Technology Stack Requirements

The development environment requires the following tools and versions:

| Tool | Minimum Version | Code/Config Reference | Purpose |
|------|----------------|-----------------------|---------|
| Node.js | 22.12.0 | [package.json:21]() | JavaScript runtime for frontend tooling |
| Rust | 1.85.0 | [src-tauri/Cargo.toml:9]() | Backend language and compiler |
| pnpm | 10.12.3 | [package.json:21]() | Fast, disk-efficient package manager |
| TypeScript | 5.3.0+ | [package.json:40]() | Frontend type safety |
| Vite | 7.3.0 | [package.json:41]() | Development server and bundler |

Sources: [src-tauri/Cargo.toml:9](), [package.json:21-41]().

## Workspace Architecture and Build Pipeline

The project uses a standard Tauri layout where the root directory contains the frontend code and the `src-tauri/` directory contains the Rust backend.

Title: "Build Pipeline Data Flow and Code Entity Mapping"
```mermaid
graph TB
    subgraph "DeveloperInterface"
        DevCmd["pnpm dev"]
        BuildCmd["pnpm build"]
        MeasureScript["scripts/measure-renderer.mjs"]
    end
    
    subgraph "WorkspaceConfigurationFiles"
        PnpmLock["package.json"]
        TailwindConfig["tailwind.config.cjs"]
        TauriConf["src-tauri/tauri.conf.json"]
        CargoToml["src-tauri/Cargo.toml"]
    end
    
    subgraph "FrontendPipelineVite"
        ViteDevServer["vite dev server port 3000"]
        ViteReactPlugin["@vitejs/plugin-react"]
        CodeInspector["code-inspector-plugin"]
    end
    
    subgraph "BackendPipelineTauri"
        RustBuild["cargo build / rustc"]
    end
    
    DevCmd --> TauriConf
    TauriConf --> ViteDevServer
    ViteDevServer --> ViteReactPlugin
    ViteDevServer --> CodeInspector
    
    TauriConf --> RustBuild
    CargoToml --> RustBuild
    MeasureScript --> PnpmLock
```

Sources: [package.json:6-17](), [src-tauri/tauri.conf.json:6-11](), [src-tauri/Cargo.toml:1-108](), [tailwind.config.cjs:1-172](), [scripts/measure-renderer.mjs:1-40]().

## Vite Configuration and Renderer Measurement

The frontend development environment is powered by Vite, configured in `src-tauri/tauri.conf.json` and standard Vite options.

### Key Configurations
- **Frontend Dist**: Configured to `../dist` relative to the Tauri configuration root [src-tauri/tauri.conf.json:7]().
- **Development Server**: Runs on `http://localhost:3000` via `beforeDevCommand` (`pnpm run dev:renderer`) [src-tauri/tauri.conf.json:8-9]().
- **Plugins**: Uses `@vitejs/plugin-react` [package.json:30]() and `code-inspector-plugin` [package.json:32]() during development.

### Renderer Measurement Scripts
To monitor and audit bundle sizes, CC Switch includes a dedicated measurement utility located at `scripts/measure-renderer.mjs`. 
- It reads the Vite manifest generated during `vite build --manifest` (`dist/.vite/manifest.json`) [scripts/measure-renderer.mjs:9-11]().
- It recursively computes the complete static import graph for all entries, excluding dynamic imports [scripts/measure-renderer.mjs:13-25]().
- It calculates both raw byte sizes and gzip-compressed sizes for precise load-size tracking [scripts/measure-renderer.mjs:26-38]().

Sources: [src-tauri/tauri.conf.json:6-11](), [scripts/measure-renderer.mjs:1-40](), [package.json:30-32]().

## Tauri Backend, Capabilities, and Build Settings

The Rust backend is configured via `src-tauri/Cargo.toml` and `src-tauri/tauri.conf.json`.

### Tauri Plugins and Security
Tauri plugins and security configurations are declared in `src-tauri/tauri.conf.json`:
- **Deep Linking**: Configured under `plugins.deep-link` to handle the `ccswitch://` protocol scheme [src-tauri/tauri.conf.json:59-63]().
- **Updater**: Configured with signature verification public keys and remote endpoints in `plugins.updater` [src-tauri/tauri.conf.json:64-70]().
- **Security CSP**: Enforces strict Content Security Policy rules for `default-src`, `img-src`, `script-src`, and `connect-src` [src-tauri/tauri.conf.json:30-36]().

### Release Profile Optimization
Cargo release profiles in `src-tauri/Cargo.toml` are tuned for binary footprint reduction and compilation speed [src-tauri/Cargo.toml:130-138]():
- `codegen-units = 16` balances compile speed and binary size [src-tauri/Cargo.toml:133]().
- `lto = "thin"` enables thin link-time optimization [src-tauri/Cargo.toml:134]().
- `opt-level = "s"` optimizes for binary size [src-tauri/Cargo.toml:135]().
- `panic = "unwind"` preserves stack traces on panic [src-tauri/Cargo.toml:137]().

Sources: [src-tauri/Cargo.toml:130-138](), [src-tauri/tauri.conf.json:30-71]().

## Styling and UI Framework

The project uses **Tailwind CSS** for styling, integrated via PostCSS.

- **Config**: `tailwind.config.cjs` defines the theme, including custom color maps (`background`, `foreground`, `primary`, `secondary`, `muted`, `accent`, `destructive`, `border`, `input`, `ring`, `app`, `sidebar`, `surface`), UI tokens, and box-shadow utilities [tailwind.config.cjs:1-168]().
- **Dark Mode**: Uses the `["selector", ".dark"]` strategy [tailwind.config.cjs:4]().
- **Components**: UI components rely on Radix UI primitives and Lucide React icons [package.json:56-68](), [package.json:83]().

Sources: [tailwind.config.cjs:1-168](), [package.json:56-83]().

## Development Lifecycle and Startup Sequence

The `pnpm dev` command triggers a coordinated sequence between the Vite frontend server and Tauri Rust backend.

Title: "Startup Sequence and Code Execution Mapping"
```mermaid
sequenceDiagram
    participant P as "pnpm dev [package.json:7]"
    participant T as "TauriCLI"
    participant V as "ViteDevServer [src-tauri/tauri.conf.json:8]"
    participant C as "CargoBuild [src-tauri/Cargo.toml:1]"

    P->>T: "tauri dev"
    T->>V: "beforeDevCommand (pnpm run dev:renderer)"
    V-->>T: "Started at http://localhost:3000"
    T->>C: "cargo build / run"
    C-->>T: "Binary Compiled"
    T->>T: "Launch Application Window"
    Note over T: "Window loads http://localhost:3000"
```

Sources: [package.json:7-10](), [src-tauri/tauri.conf.json:8-9](), [src-tauri/Cargo.toml:1-15]().

### Build and Package Commands

| Command | File Citation | Description |
|---------|---------------|-------------|
| `pnpm dev` | [package.json:7]() | Starts the Tauri development environment with hot-reload. |
| `pnpm build` | [package.json:8]() | Compiles the production application bundle via Tauri. |
| `pnpm dev:renderer` | [package.json:10]() | Starts only the Vite development server. |
| `pnpm build:renderer` | [package.json:11]() | Bundles frontend assets into `dist/` [src-tauri/tauri.conf.json:7](). |
| `pnpm typecheck` | [package.json:12]() | Runs `tsc` to verify frontend type safety. |
| `pnpm test:unit` | [package.json:15]() | Executes Vitest unit tests. |

Sources: [package.json:6-17](), [src-tauri/tauri.conf.json:7]().

---

# Page: Release Pipeline

# Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [docs/release-notes/v4.0.23-en.md](docs/release-notes/v4.0.23-en.md)
- [docs/release-notes/v4.0.23-ja.md](docs/release-notes/v4.0.23-ja.md)
- [docs/release-notes/v4.0.23-zh.md](docs/release-notes/v4.0.23-zh.md)
- [docs/release-notes/v4.0.24-en.md](docs/release-notes/v4.0.24-en.md)
- [docs/release-notes/v4.0.24-ja.md](docs/release-notes/v4.0.24-ja.md)
- [docs/release-notes/v4.0.24-zh.md](docs/release-notes/v4.0.24-zh.md)
- [docs/release-notes/v4.0.26-en.md](docs/release-notes/v4.0.26-en.md)
- [docs/release-notes/v4.0.26-ja.md](docs/release-notes/v4.0.26-ja.md)
- [docs/release-notes/v4.0.26-zh.md](docs/release-notes/v4.0.26-zh.md)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/components/providers/forms/KimiProviderForm.tsx](src/components/providers/forms/KimiProviderForm.tsx)
- [src/components/providers/forms/McodeProviderForm.tsx](src/components/providers/forms/McodeProviderForm.tsx)
- [src/components/providers/forms/PiProviderForm.tsx](src/components/providers/forms/PiProviderForm.tsx)
- [src/components/providers/forms/helpers/kimiToml.ts](src/components/providers/forms/helpers/kimiToml.ts)
- [src/components/providers/forms/helpers/yamlNode.ts](src/components/providers/forms/helpers/yamlNode.ts)
- [src/components/providers/forms/shared/NativeConfigEditor.tsx](src/components/providers/forms/shared/NativeConfigEditor.tsx)
- [src/components/providers/forms/shared/index.ts](src/components/providers/forms/shared/index.ts)
- [src/hooks/useNativeConfigPath.ts](src/hooks/useNativeConfigPath.ts)
- [src/whats-new/4.0.23.json](src/whats-new/4.0.23.json)
- [src/whats-new/4.0.24.json](src/whats-new/4.0.24.json)
- [src/whats-new/4.0.26.json](src/whats-new/4.0.26.json)

</details>



## Purpose and Scope

This document details the automated release pipeline, continuous integration (CI) verification, matrix builds, asset preparation, code signing, and What's New data validation for CC Switch. The pipeline is orchestrated via GitHub Actions workflows [`[.github/workflows/release.yml:1-201]()`] and ensures cross-platform reliability across Windows, macOS, and Linux.

For information regarding the Tauri auto-update mechanism that consumes release artifacts, see [Auto-Update System](#14.3). For platform-specific packaging specifics, see [Platform-Specific Distribution](#14.4). For local development builds, see [Development Build System](#14.1).

Sources: `[.github/workflows/release.yml:1-201]()`

---

## Pipeline Triggers, Concurrency, and What's New Pre-Check

The release workflow is triggered either by pushing a git tag matching `v*` or manually via `workflow_dispatch` (which acts as a dry run for building, signing, and packaging without publishing a GitHub Release) `[.github/workflows/release.yml:3-9]()`.

A concurrency group keyed by event name and reference name prevents redundant parallel builds:

```yaml
concurrency:
  group: release-${{ github.event_name }}-${{ github.ref_name }}
  cancel-in-progress: true
```
Sources: `[.github/workflows/release.yml:13-16]()`

### In-App What's New Validation (`whats-new-check`)

To prevent runtime errors or blank update screens, CC Switch bundles an in-app changelog summary file for each version under `src/whats-new/<version>.json` (e.g., `src/whats-new/4.0.26.json` `[src/whats-new/4.0.26.json:1-33]()`). The release pipeline executes a mandatory pre-check job (`whats-new-check`) before any compilation begins `[.github/workflows/release.yml:23-72]()`:

```mermaid
graph TD
    Trigger["workflow_dispatch / git push tag v*"] --> releaseYml["release.yml release job"]
    releaseYml --> whatsNewCheck["whats-new-check Job ubuntu-22.04"]
    whatsNewCheck --> tagCheck{"github.ref_type == tag"}
    
    tagCheck -->|Yes| fileCheck{"src/whats-new/${TAG#v}.json exists?"}
    fileCheck -->|No| failBuild["Error: Missing summary Exit 1"]
    fileCheck -->|Yes| setupNode["actions/setup-node v20"]
    tagCheck -->|No (Dry Run)| setupNode
    
    setupNode --> installDeps["pnpm install --frozen-lockfile"]
    installDeps --> whatsNewEntriesTest["pnpm vitest run tests/config/whatsNewEntries.test.ts"]
    whatsNewEntriesTest -->|Pass| releaseMatrix["Proceed to matrix builds"]
    whatsNewEntriesTest -->|Fail| failBuild
```
Sources: `[.github/workflows/release.yml:23-72]()`, `[src/whats-new/4.0.26.json:1-33]()`

---

## CI Verification and Path Filtering

Before code reaches a release tag, pull requests and pushes to `main` must pass verification defined in CI workflows. The change detection architecture optimizes runner utilization by filtering paths before executing frontend or backend validation tasks.

Sources: `[.github/workflows/release.yml:23-72]()`

---

## Multi-Platform Build Matrix

Once `whats-new-check` passes, the `release` job executes across a matrix of OS and architecture targets `[.github/workflows/release.yml:73-87]()`:

| Matrix Runner (`os`) | Target Architecture (`arch`) | Output Artifacts & Formats |
|----------------------|---------------------------|----------------------------|
| `windows-2022` | x86_64 (default) | MSI installer, Portable EXE (`.zip`) |
| `windows-11-arm` | `arm64` | MSI installer (`aarch64-pc-windows-msvc`) |
| `ubuntu-22.04` | x86_64 (default) | AppImage, DEB, RPM, Flatpak |
| `ubuntu-22.04-arm` | `arm64` | AppImage, DEB, RPM |

Sources: `[.github/workflows/release.yml:77-87]()`

---

## Build Environment Setup

The build environments configure toolchains securely using pinned versions:
1. **Rust Toolchain:** Parsed directly from `rust-toolchain.toml` to ensure compiler consistency across runners `[.github/workflows/release.yml:98-109]()`.
2. **Node.js & pnpm:** Setup with Corepack and cached via `actions/cache` using `pnpm-lock.yaml` hashes `[.github/workflows/release.yml:43-69]()`.
3. **Linux System Dependencies:** Installs essential build tools, GTK3, WebKit2GTK (preferring `libwebkit2gtk-4.1-dev` with fallback to `4.0-dev`), and `libsoup` (`3.0-dev` with fallback to `2.4-dev`) `[.github/workflows/release.yml:116-147]()`.
4. **Windows ARM64 LLVM Configuration:** Configures `LIBCLANG_PATH` and `CLANG_PATH` pointing to LLVM binaries for cross-compilation `[.github/workflows/release.yml:171-184]()`.

Sources: `[.github/workflows/release.yml:98-184]()`

---

## Code Signing and Security

### Tauri Signing Key Preparation

Update manifests and binaries are cryptographically signed using Tauri's private key infrastructure. The custom workflow action `[.github/actions/prepare-tauri-signing-key/action.yml]()` (invoked at `[.github/workflows/release.yml:188-193]()`) normalizes secret formats:

```mermaid
graph TD
    Start["Input TAURI_SIGNING_PRIVATE_KEY"] --> formatCheck{"Detect Key Format"}
    
    formatCheck -->|Two-line Raw| normal["Pass through raw content"]
    formatCheck -->|Base64 Wrapped| decode["Decode base64 wrapper"]
    formatCheck -->|Single-line Base64| prepend["Prepend untrusted comment header"]
    
    normal --> writeFile["Write to RUNNER_TEMP/tauri_signing.key"]
    decode --> writeFile
    prepend --> writeFile
    
    writeFile --> setEnv["Export TAURI_SIGNING_PRIVATE_KEY to GITHUB_ENV"]
    setEnv --> prepareTauriSigningKey["prepare-tauri-signing-key Action Complete"]
```
Sources: `[.github/workflows/release.yml:188-193]()`

---

## Release Notes and What's New Data

CC Switch maintains structured multilingual release notes (`docs/release-notes/v4.0.26-en.md`, `docs/release-notes/v4.0.26-zh.md`, `docs/release-notes/v4.0.26-ja.md`) `[docs/release-notes/v4.0.26-en.md:1-40]()` alongside JSON-based What's New dialog entries (`src/whats-new/4.0.26.json`) `[src/whats-new/4.0.26.json:1-33]()`. These JSON files categorize updates into `new`, `improve`, and `fix` types with localized strings (`zh`, `zh-TW`, `en`, `ja`), ensuring that users upgrading within the Tauri application receive clear feature breakdowns and bugfix summaries directly upon restart.

Sources: `[docs/release-notes/v4.0.26-en.md:1-40]()`, `[src/whats-new/4.0.26.json:1-33]()`

---

# Page: Auto-Update System

# Auto-Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)

</details>



## Purpose and Scope
This document covers the technical architecture and implementation details of CC Switch's automatic update system. It details the Tauri v2 updater plugin integration, Rust command handlers, GitHub Actions release pipeline, cryptographic signature verification, artifact manifest generation (`latest.json`), and frontend update notification components.

---

## 1. Overview & Tauri Updater Integration

CC Switch integrates the Tauri v2 updater framework (`tauri-plugin-updater`) to deliver seamless, cryptographically verified updates across Windows, macOS, and Linux platforms [src-tauri/Cargo.toml:34](). The client-side plugin queries release endpoints configured in `tauri.conf.json`, with fallback mechanisms connecting GitHub Actions release artifacts to the application runtime [src-tauri/tauri.conf.json:64-70]().

**Diagram: Update Lifecycle and Code Entity Mapping**
```mermaid
graph TB
    subgraph "BuildSpace[.github/workflows/release.yml]"
        Workflow[".github/workflows/release.yml"] -->|runs| Matrix["Strategy Matrix"]
        Matrix -->|signs| Signer["TAURI_SIGNING_PRIVATE_KEY"]
        Signer -->|produces| Artifacts["Platform Bundles"]
        Artifacts -->|generates| Manifest["latest.json"]
    end
    
    subgraph "NetworkSpace[Distribution Channels]"
        Manifest -->|published to| GH_Releases["GitHub Releases"]
        GH_Releases -->|mirrored to| DL_Mirror["dl.ccswitch.io"]
    end
    
    subgraph "ClientSpace[Application Runtime]"
        UpdaterPlugin["tauri_plugin_updater"] -->|queries| GH_Releases
        UpdaterPlugin -->|fallback| DL_Mirror
        Frontend["AboutSection.tsx"] -->|calls| settingsApi["settingsApi.checkUpdates"]
        settingsApi -->|invokes| RustCmd["check_for_updates"]
    end
```
Sources: [.github/workflows/release.yml:1-193](), [src-tauri/tauri.conf.json:64-70](), [src-tauri/src/commands/misc.rs:70-82](), [src/components/settings/AboutSection.tsx:134-184]()

---

## 2. Backend Configuration & Command Handlers

The Tauri backend exposes update capabilities through designated command handlers implemented in Rust, managing fallback behavior, portable mode checks, and download progress reporting.

### Rust Command Implementations
* `check_for_updates`: Initiates an external link or updater probe to verify available releases [src-tauri/src/commands/misc.rs:70-82]().
* `install_update_and_restart`: Triggers the Tauri updater plugin to download, verify signature, and restart the application [src-tauri/src/commands/misc.rs:70-82]().
* `is_portable_mode`: Checks for the presence of a `portable.ini` file adjacent to the executable, determining whether standard updates are permitted or restricted [src-tauri/src/commands/misc.rs:84-93]().

### Download Progress Events
During update downloads, the backend emits `update-download-progress` events containing byte counts (`downloaded` and optional `total`) to update progress indicators in the frontend [src-tauri/src/settings.rs:7-11]().

Sources: [src-tauri/src/commands/misc.rs:70-93](), [src-tauri/src/settings.rs:7-11](), [src/lib/api/settings.ts:76-82]()

---

## 3. Build Pipeline, Artifact Generation, and Signing

The release pipeline is fully automated via GitHub Actions (`.github/workflows/release.yml`), ensuring deterministic builds and secure cryptographic signing.

### Artifact Signing Process
Tauri relies on a minisign-compatible private key (`TAURI_SIGNING_PRIVATE_KEY`) to sign build outputs. The CI workflow handles secret normalization:
1. Validates whether the provided secret contains standard headers [.github/workflows/release.yml:125-193]().
2. Injects the processed key into the Tauri CLI environment during the build phase [.github/workflows/release.yml:188-193]().

### Platform Matrix
Build jobs target multiple architectures concurrently:
* `windows-2022` and `windows-11-arm`: Generates `.msi` and portable `.zip` archives [.github/workflows/release.yml:81-86]().
* `macos-14`: Produces universal macOS binaries [.github/workflows/release.yml:77-87]().
* `ubuntu-22.04` and `ubuntu-22.04-arm`: Builds `.AppImage`, `.deb`, and `.rpm` packages [.github/workflows/release.yml:84-86]().

Sources: [.github/workflows/release.yml:73-193]()

---

## 4. Manifest Generation (`latest.json` & Download Manifests)

Post-build scripts process raw platform bundles into structured JSON manifests consumed by the Tauri client and download website.

**Diagram: Manifest Generation and Code Entity Mapping**
```mermaid
graph LR
    subgraph "ArtifactSpace[Release Assets]"
        A[".msi / .dmg / .AppImage"]
    end
    
    subgraph "ScriptSpace[Build Scripts]"
        B["generate-download-manifest.mjs"]
        C["rewrite-updater-manifest.mjs"]
    end
    
    subgraph "OutputSpace[Manifest Outputs]"
        D["manifest.json"]
        E["latest.json"]
    end
    
    A --> B
    B --> D
    A --> C
    C --> E
```
Sources: [src-tauri/tauri.conf.json:38-57]()

The scripts categorize release assets by analyzing file suffixes, calculating SHA256 checksums for integrity validation, and structuring version metadata for the Tauri updater framework [src-tauri/tauri.conf.json:64-70]().

Sources: [src-tauri/tauri.conf.json:38-70]()

---

## 5. Frontend Integration & Update Notifications

The user interface for managing updates is encapsulated within `AboutSection.tsx` and managed globally via Tauri hooks and API layers [src/components/settings/AboutSection.tsx:48-184]().

### Update Workflow in UI
* **Version Query**: Retrieves the running application version via Tauri's `getVersion()` API [src/components/settings/AboutSection.tsx:71-77]().
* **Manual Check & Install**: Invokes `settingsApi.checkUpdates()` or `settingsApi.installUpdateAndRestart()` based on the current update availability status [src/components/settings/AboutSection.tsx:134-184]().
* **Portable Adaptation**: Disables direct auto-installation if `isPortable` is true, guiding the user to manual update methods [src/components/settings/AboutSection.tsx:136-143]().

Sources: [src/components/settings/AboutSection.tsx:48-184](), [src/lib/api/settings.ts:76-82]()

---

## 6. Security and Cryptographic Verification

Update bundles are secured via end-to-end cryptographic checks:
* **Signature Files**: Every build artifact is accompanied by a `.sig` signature file generated during signing.
* **Client Validation**: The Tauri updater plugin fetches the signature file defined in `latest.json`, validating the downloaded binary against the embedded public key configured in `tauri.conf.json` [src-tauri/tauri.conf.json:64-66]().
* **Notarization & Compliance**: macOS builds undergo automated certificate signing and notarization to satisfy Gatekeeper requirements [.github/workflows/release.yml:188-193]().

Sources: [.github/workflows/release.yml:188-193](), [src-tauri/tauri.conf.json:64-70](), [src-tauri/src/commands/misc.rs:70-82]()

---

# Page: Platform-Specific Distribution

# Platform-Specific Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/linux_fix.rs](src-tauri/src/linux_fix.rs)
- [src-tauri/src/tray_panel.rs](src-tauri/src/tray_panel.rs)
- [src/components/providers/forms/KimiProviderForm.tsx](src/components/providers/forms/KimiProviderForm.tsx)
- [src/components/providers/forms/McodeProviderForm.tsx](src/components/providers/forms/McodeProviderForm.tsx)
- [src/components/providers/forms/PiProviderForm.tsx](src/components/providers/forms/PiProviderForm.tsx)
- [src/components/providers/forms/helpers/kimiToml.ts](src/components/providers/forms/helpers/kimiToml.ts)
- [src/components/providers/forms/helpers/yamlNode.ts](src/components/providers/forms/helpers/yamlNode.ts)
- [src/components/providers/forms/shared/NativeConfigEditor.tsx](src/components/providers/forms/shared/NativeConfigEditor.tsx)
- [src/components/providers/forms/shared/index.ts](src/components/providers/forms/shared/index.ts)
- [src/hooks/useNativeConfigPath.ts](src/hooks/useNativeConfigPath.ts)
- [src/tray-panel/tray-panel.css](src/tray-panel/tray-panel.css)
- [tests/components/TrayPanel.styles.test.ts](tests/components/TrayPanel.styles.test.ts)

</details>



This document details platform-specific packaging, distribution formats, binary architectures, asset generation pipelines, and platform-specific native workarounds for CC Switch across macOS, Windows, and Linux.

For information on the CI/CD pipeline that compiles these artifacts, see [Release Pipeline](#14.2). For details on the Tauri auto-update mechanism that consumes updater payloads, see [Auto-Update System](#14.3).

---

## Overview and Build Matrix

CC Switch is distributed as native desktop binaries for three primary platforms, supporting architecture-specific variants across macOS, Windows (x86_64 and ARM64), and Linux. The release pipeline produces distinct artifact types optimized for manual download, installer-based deployment, and sandboxed execution.

| Platform | Architectures | Updater Artifact | Additional Formats | Implementation Notes |
|----------|--------------|------------------|-------------------|----------------------|
| macOS | Universal (`arm64` + `x86_64`) | `.tar.gz` + `.sig` | `.zip`, `.dmg` | Single universal binary supporting Apple Silicon and Intel |
| Windows | `x86_64`, `arm64` | `.msi` + `.sig` | Portable `.zip` | Per-user MSI installer via WIX toolset |
| Linux | `x86_64`, `arm64` | `.AppImage` + `.sig` | `.deb`, `.rpm`, `.flatpak` | Independent builds per architecture with optional sandboxing |

**Build Matrix to Asset Pipeline:**

```mermaid
graph TB
    subgraph "matrix.os[.github/workflows/release.yml]"
        macOS["macos-14<br/>Apple Silicon runner"]
        WinX64["windows-2022<br/>x86_64 runner"]
        WinARM["windows-11-arm<br/>matrix.arch: arm64"]
        LinuxX64["ubuntu-22.04<br/>x86_64 runner"]
        LinuxARM["ubuntu-22.04-arm<br/>matrix.arch: arm64"]
    end
    
    subgraph "Rust Toolchain Targets"
        macOS_Target["universal-apple-darwin"]
        Win_X64_Target["x86_64-pc-windows-msvc"]
        Win_ARM_Target["aarch64-pc-windows-msvc"]
        Linux_X64_Target["x86_64-unknown-linux-gnu"]
        Linux_ARM_Target["aarch64-unknown-linux-gnu"]
    end
    
    subgraph "src-tauri/target/release/bundle/"
        macOS_Bundle["macos/*.tar.gz<br/>macos/*.app"]
        Win_Bundle["msi/*.msi"]
        Linux_Bundle["*.AppImage<br/>*.deb, *.rpm"]
    end
    
    macOS --> macOS_Target
    WinX64 --> Win_X64_Target
    WinARM --> Win_ARM_Target
    LinuxX64 --> Linux_X64_Target
    LinuxARM --> Linux_ARM_Target
    
    macOS_Target --> macOS_Bundle
    Win_X64_Target --> Win_Bundle
    Win_ARM_Target --> Win_Bundle
    Linux_X64_Target --> Linux_Bundle
    Linux_ARM_Target --> Linux_Bundle
```

Sources: [.github/workflows/release.yml:73-87](), [.github/workflows/release.yml:106-115]()

---

## Natural Language to Code Entity Space: Build Targets

This mapping associates high-level build targets and deployment concepts with their corresponding code entities and configuration files.

```mermaid
graph TD
    subgraph "Natural Language Distribution"
        "Build Windows ARM Binary"
        "Classify Release Artifacts"
        "Verify Tauri Signing Key"
        "Package Flatpak Sandbox"
    end

    subgraph "Code Entity Space"
        rust_target["aarch64-pc-windows-msvc"]
        manifest_script["generate-download-manifest.mjs"]
        signing_action["prepare-tauri-signing-key"]
        flatpak_manifest["com.ccswitch.desktop.yml"]
    end

    "Build Windows ARM Binary" --> rust_target
    "Classify Release Artifacts" --> manifest_script
    "Verify Tauri Signing Key" --> signing_action
    "Package Flatpak Sandbox" --> flatpak_manifest
```

Sources: [.github/workflows/release.yml:111-114](), [scripts/generate-download-manifest.mjs:29-42](), [.github/workflows/release.yml:188-193](), [flatpak/com.ccswitch.desktop.yml:1-23]()

---

## macOS Distribution

### Package Formats

#### Updater Artifact (`.tar.gz`)
The Tauri updater payload containing the compressed `.app` bundle, accompanied by a `.sig` file generated using the private key from `TAURI_SIGNING_PRIVATE_KEY` [.github/workflows/release.yml:188-193]().

#### DMG and ZIP
Manual installation bundles. The DMG image incorporates a branded background asset `src-tauri/icons/dmg-background.png` to guide user drag-and-drop installation into `/Applications`.

### Universal Binary Support
macOS compilation builds universal binaries targeting both `aarch64-apple-darwin` and `x86_64-apple-darwin`, packaging them into a single executable that avoids architecture-specific installer branches [.github/workflows/release.yml:73-87]().

Sources: [.github/workflows/release.yml:188-193](), [src-tauri/icons/dmg-background.png:1-5]()

---

## Windows Distribution & Platform Hooks

### MSI Installer, WiX, and ARM64 Support
Windows deployment supports native ARM64 via the `aarch64-pc-windows-msvc` target [.github/workflows/release.yml:111-114](). CI runners configure LLVM and Clang paths (`LIBCLANG_PATH` and `CLANG_PATH`) to support cross-compilation bindings [.github/workflows/release.yml:171-184]().

### Portable Edition
A self-contained archive identified by the `-Windows-Portable.zip` or `-Windows-arm64-Portable.zip` suffix [scripts/generate-download-manifest.mjs:32-33](). This variant bypasses registry modifications and is designed for restricted user environments.

### Windows Native Integration Hooks
During startup on Windows platforms, runtime initialization registers application identity models and configures WebView2 settings to disable general autofill behaviors [src-tauri/src/lib.rs:98-136]():
* `set_windows_app_user_model_id`: Assigns the explicit AppUserModelID using `windows_sys::Win32::UI::Shell::SetCurrentProcessExplicitAppUserModelID` [src-tauri/src/lib.rs:98-111]().
* `disable_windows_general_autofill`: Casts the webview controller settings via `ICoreWebView2Settings4` to turn off unwanted form autofill popups [src-tauri/src/lib.rs:114-136]().

Sources: [.github/workflows/release.yml:111-114](), [.github/workflows/release.yml:171-184](), [scripts/generate-download-manifest.mjs:32-33](), [src-tauri/src/lib.rs:98-136]()

---

## Linux Distribution, Flatpak, and Webview Workarounds

### Packaging Ecosystem
Linux provides multiple distribution vectors:
*   **AppImage:** Standalone executable running across standard distributions [scripts/generate-download-manifest.mjs:36-37]().
*   **Deb / RPM:** Native package formats for Debian/Ubuntu and RHEL/Fedora derivatives [scripts/generate-download-manifest.mjs:38-41]().
*   **Flatpak:** Sandboxed OCI-compliant application bundle utilizing the GNOME runtime [flatpak/com.ccswitch.desktop.yml:1-6]().

### Flatpak Implementation
The Flatpak manifest `flatpak/com.ccswitch.desktop.yml` extracts the `.deb` artifact and registers desktop entries, custom icons, and sandboxing rules [flatpak/com.ccswitch.desktop.yml:78-98]().

| Sandbox Permission | Target Resource | Purpose in CC Switch |
|--------------------|-----------------|----------------------|
| `--filesystem=home` | Host Home directory | Reads and writes AI CLI configuration files (`~/.claude`, `~/.codex`, `~/.cc-switch`) [flatpak/com.ccswitch.desktop.yml:22]() |
| `--socket=wayland` | Wayland display socket | Native graphical rendering on Wayland sessions [flatpak/com.ccswitch.desktop.yml:12]() |
| `--talk-name=org.kde.StatusNotifierWatcher` | DBus StatusNotifier | System tray icon integration [flatpak/com.ccswitch.desktop.yml:16]() |

### Linux Webview and Styling Workarounds
Due to hardware acceleration limitations and input rendering quirks across various Linux WebKitGTK versions, CC Switch implements specific workarounds:
* **Hardware Acceleration Policy:** `configure_webview` in `src-tauri/src/linux_fix.rs` forces `HardwareAccelerationPolicy::Never` on WebKitWebViews to prevent rendering artifacts and blank gaps during window recreation or lightweight mode toggles [src-tauri/src/linux_fix.rs:43-60]().
* **Tray Panel Rendering Styles:** `src/tray-panel/tray-panel.css` disables backdrop filters on Linux platforms (`backdrop-filter: none`) and assigns solid background colors (`#ebebed` light, `#242428` dark) to maintain consistent panels under software rendering [src/tray-panel/tray-panel.css:75-86]().

Sources: [flatpak/com.ccswitch.desktop.yml:1-23](), [flatpak/README.md:47-65](), [src-tauri/src/linux_fix.rs:43-60](), [src/tray-panel/tray-panel.css:75-86]()

---

## Natural Language to Code Entity Space: Linux & Windows Workarounds

This mapping bridges native distribution patches and platform-specific UI rendering accommodations to their underlying source implementations.

```mermaid
graph TD
    subgraph "Natural Language Distribution"
        "Configure Windows AppUserModelID"
        "Disable WebView2 Autofill"
        "Disable WebKit Hardware Acceleration"
        "Scope Linux Tray Panel Styles"
    end

    subgraph "Code Entity Space"
        win_model_id["set_windows_app_user_model_id"]
        win_autofill["disable_windows_general_autofill"]
        linux_hw_accel["configure_webview"]
        linux_tray_css["src/tray-panel/tray-panel.css"]
    end

    "Configure Windows AppUserModelID" --> win_model_id
    "Disable WebView2 Autofill" --> win_autofill
    "Disable WebKit Hardware Acceleration" --> linux_hw_accel
    "Scope Linux Tray Panel Styles" --> linux_tray_css
```

Sources: [src-tauri/src/lib.rs:98-136](), [src-tauri/src/linux_fix.rs:43-60](), [src/tray-panel/tray-panel.css:75-86]()

---

## Download Manifest Generation & Cloudflare R2 Mirroring

To guarantee high availability and bypass GitHub API rate limits during app self-updates, build assets are mirrored to Cloudflare R2 storage.

### Synchronization Flow
1.  **Trigger Condition:** Execution fires upon publication of a GitHub Release (`released` lifecycle event).
2.  **Manifest Transformation:** The Tauri `latest.json` updater payload is rewritten to point download URLs at `dl.ccswitch.io` while preserving cryptographic signature blocks.
3.  **Root Synchronization:** Only the primary release designated as GitHub's latest updates the root `manifest.json` directory index.

Sources: [scripts/generate-download-manifest.mjs:29-62]()

---

# Page: Development Reference

# Development Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/mcp.rs](src-tauri/src/commands/mcp.rs)
- [src-tauri/src/commands/mod.rs](src-tauri/src/commands/mod.rs)
- [src-tauri/src/commands/omp.rs](src-tauri/src/commands/omp.rs)
- [src-tauri/src/commands/openclaw.rs](src-tauri/src/commands/openclaw.rs)
- [src-tauri/src/commands/pi.rs](src-tauri/src/commands/pi.rs)
- [src-tauri/src/commands/profile.rs](src-tauri/src/commands/profile.rs)
- [src-tauri/src/settings.rs](src-tauri/src/settings.rs)
- [src/i18n/locales/en.json](src/i18n/locales/en.json)
- [src/i18n/locales/ja.json](src/i18n/locales/ja.json)
- [src/i18n/locales/zh-TW.json](src/i18n/locales/zh-TW.json)
- [src/i18n/locales/zh.json](src/i18n/locales/zh.json)
- [src/types.ts](src/types.ts)

</details>



This page provides a technical reference and high-level architecture guide for developers working on the CC Switch codebase. It covers frontend and backend layers, IPC commands, type definitions, configuration utilities, and testing infrastructure, linking to dedicated child pages for deep technical details.

## Child Pages

For specific implementation details, see the following child pages:
- [Frontend Architecture](#13.1) — Explain React component structure, TanStack Query usage, custom hooks, shadcn/Tailwind UI primitives, sidebar/shell navigation, and the AppSwitcher model
- [Backend Architecture](#13.2) — Detail the Rust backend structure: services layer, command handlers, database DAOs, error handling, and the store/state pattern
- [IPC Commands Reference](#13.3) — Comprehensive list of Tauri commands with parameters, return types, and usage examples
- [Type Definitions](#13.4) — Document key TypeScript and Rust type definitions: Provider, McpServer, Settings, UniversalProvider, proxy/usage/subscription types
- [Configuration Utilities](#13.5) — Reference for configuration utility functions: JSON/TOML parsing, deep merge/clone, format conversion, template substitution, and validation
- [Testing Infrastructure](#13.6) — Document the test setup: Vitest unit tests, MSW mock service worker and Tauri mocks, Rust integration/golden tests, and test patterns

---

## 13.1. Frontend Architecture & Component Structure

The frontend is built using React and TypeScript, leveraging TanStack Query for server state management and custom hooks for client-side business logic encapsulation. UI components are styled using Tailwind CSS and structured around a sidebar/shell layout with an `AppSwitcher` model.

For details, see [Frontend Architecture](#13.1).

### Frontend Component to Code Entity Bridge

```mermaid
graph TB
    subgraph "Natural Language Space"
        UI[""UI Component Layer""]
        Hooks[""Custom Hook Layer""]
        API[""API Invocation Layer""]
    end

    subgraph "Code Entity Space"
        AppSwitcher[""src/components/AppSwitcher.tsx""]
        UseProvider[""src/hooks/useProviderActions.ts""]
        ApiModule[""src/lib/api.ts""]
    end

    UI -->|"renders"| AppSwitcher
    Hooks -->|"encapsulates"| UseProvider
    API -->|"calls invoke"| ApiModule

    style UI fill:none
    style Hooks fill:none
    style API fill:none
    style AppSwitcher fill:none
    style UseProvider fill:none
    style ApiModule fill:none
```
Sources: [src/types.ts:1-218]()

---

## 13.2. Backend Architecture & Service Layer

The Rust backend follows a layered architecture where Tauri command handlers (`src-tauri/src/commands/mod.rs`) delegate business logic to services before persisting state via SQLite data access objects. State sharing is managed through the Tauri app store and mutex-protected database connections.

For details, see [Backend Architecture](#13.2).

### Backend Service to Code Entity Bridge

```mermaid
graph TB
    subgraph "Natural Language Space"
        Cmd[""Command Handlers""]
        Srv[""Business Services""]
        DAO[""Data Access / SQLite""]
    end

    subgraph "Code Entity Space"
        CmdMod[""src-tauri/src/commands/provider.rs""]
        ProvSrv[""src-tauri/src/services/provider.rs""]
        SqlHelpers[""src-tauri/src/services/sql_helpers.rs""]
    end

    Cmd -->|"dispatches"| CmdMod
    Srv -->|"implements logic"| ProvSrv
    DAO -->|"queries DB"| SqlHelpers

    style Cmd fill:none
    style Srv fill:none
    style DAO fill:none
    style CmdMod fill:none
    style ProvSrv fill:none
    style SqlHelpers fill:none
```
Sources: [src-tauri/src/commands/mod.rs:1-111]()

---

## 13.3. IPC Commands Reference

Tauri commands bridge the React frontend and Rust backend, facilitating asynchronous operations such as provider CRUD actions, proxy lifecycle management, MCP server synchronization, and profile switching.

For details, see [IPC Commands Reference](#13.3).

Sources: [src-tauri/src/commands/mod.rs:1-111](), [src-tauri/src/commands/mcp.rs:1-40]()

---

## 13.4. Type Definitions

Data exchange across the Tauri IPC boundary relies on strongly-typed interfaces in TypeScript (`src/types.ts`) mapped directly to Serde-serializable Rust structs.

For details, see [Type Definitions](#13.4).

Sources: [src/types.ts:1-218](), [src-tauri/src/settings.rs:1-107]()

---

## 13.5. Configuration Utilities

Configuration utilities handle file parsing (JSON, TOML, dotenv), deep merging of configurations, format conversions, and template value substitution for managed AI CLI applications.

For details, see [Configuration Utilities](#13.5).

Sources: [src-tauri/src/commands/profile.rs:1-60]()

---

## 13.6. Testing Infrastructure

The testing setup integrates Vitest and MSW (Mock Service Worker) for frontend unit and hook testing, alongside Cargo test suites and environment isolation (`CC_SWITCH_TEST_HOME`) for Rust backend integration and golden tests.

For details, see [Testing Infrastructure](#13.6).

Sources: [src-tauri/src/commands/omp.rs:33-73]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/measure-renderer.mjs](scripts/measure-renderer.mjs)
- [src-tauri/src/proxy/loopback_probe.rs](src-tauri/src/proxy/loopback_probe.rs)
- [src-tauri/src/proxy/mod.rs](src-tauri/src/proxy/mod.rs)
- [src/App.tsx](src/App.tsx)
- [src/components/hermes/HermesMemoryPanel.tsx](src/components/hermes/HermesMemoryPanel.tsx)
- [src/components/mcp/McpFormModal.tsx](src/components/mcp/McpFormModal.tsx)
- [src/components/prompts/PiNativePromptResources.tsx](src/components/prompts/PiNativePromptResources.tsx)
- [src/components/prompts/PromptFormPanel.tsx](src/components/prompts/PromptFormPanel.tsx)
- [src/components/sessions/reader/SessionImageLightbox.tsx](src/components/sessions/reader/SessionImageLightbox.tsx)
- [src/components/sessions/reader/SessionReaderHeader.tsx](src/components/sessions/reader/SessionReaderHeader.tsx)
- [src/components/skills/RepoManagerPanel.tsx](src/components/skills/RepoManagerPanel.tsx)
- [src/components/ui/dialog.tsx](src/components/ui/dialog.tsx)
- [src/tray-panel/TrayPanel.tsx](src/tray-panel/TrayPanel.tsx)
- [tests/integration/App.test.tsx](tests/integration/App.test.tsx)

</details>



The frontend of CC Switch is a React 18 single-page application built with TypeScript and bundled via Vite, operating inside a Tauri 2.x desktop shell. It employs a modular architecture featuring TanStack Query for server-state management, custom React hooks for business logic, a presentation layer separating visual mapping from data mutations, and a design system modeled around Tailwind CSS and shadcn/Tailwind UI primitives.

Sources: [src/index.css:1-3](), [src/components/shell/Sidebar.tsx:1-38](), [src/lib/query/queries.ts:1-12]()

## Technology Stack

CC Switch utilizes a modern web stack optimized for desktop performance and deep system integration:

| Technology | Purpose |
|------------|---------|
| **React 18** | UI component framework and declarative lifecycle management |
| **TypeScript** | Strict type safety for data structures and IPC communications |
| **Tauri 2.x** | Desktop container providing the IPC bridge, window management, and native system tray hooks |
| **TanStack Query v5** | Server state management, request caching, background synchronization, and interval polling |
| **Tailwind CSS v3** | Utility-first styling engine configured with custom v7 design tokens and glassmorphism primitives |
| **i18next** | Internationalization engine supporting English, Simplified Chinese, Traditional Chinese, and Japanese |
| **Sonner** | Toast notification system providing operation feedback |

Sources: [src/index.css:1-3](), [src/components/shell/Sidebar.tsx:1-38](), [src/lib/query/queries.ts:1-12]()

## Application Entry and Initialization

The application bootstraps in `main.tsx`, verifying initialization errors before mounting the React element tree. This prevents the UI from rendering if the SQLite database version exceeds backend capabilities or configuration files are malformed.

```mermaid
graph TD
    Start["bootstrap()"] --> CheckErr["invoke('get_init_error')"]
    CheckErr --> DbVerCheck{"kind == 'db_version_too_new'?"}
    DbVerCheck -- "Yes" --> RenderUpgrade["Render DatabaseUpgrade"]
    DbVerCheck -- "No (Error)" --> HandleErr["handleConfigLoadError()"]
    HandleErr --> Exit["exit(1)"]
    DbVerCheck -- "No (Success)" --> RenderApp["Render App.tsx"]
```
Title: Application Startup & Initialization Verification
Sources: [src/main.tsx:1-50](), [src/components/theme-provider.tsx:51-162]()

The `ThemeProvider` component manages application color schemes (`light`, `dark`, `system`) and synchronizes the native window title bar theme by invoking `set_window_theme` via Tauri IPC.

Sources: [src/components/theme-provider.tsx:31-170](), [src/hooks/useDarkMode.ts:10-29]()

## Shell, Sidebar Navigation, and AppSwitcher Model

The application shell is organized around a collapsible sidebar navigation component (`Sidebar.tsx`) that houses app directories, view switches, and global navigation links. The AppSwitcher model allows seamless switching between managed AI CLI tools (such as Claude Code, Codex, Gemini CLI, etc.).

```mermaid
graph TD
    App["App.tsx"] --> Sidebar["Sidebar.tsx: Sidebar()"]
    Sidebar --> TopBar["SidebarTopBar()"]
    TopBar --> Toggle["useSidebarCollapsed()"]
    Sidebar --> CheckSettings{"view === 'settings'?"}
    CheckSettings -- "Yes" --> SettingsDir["SettingsDirectory()"]
    CheckSettings -- "No" --> MainDir["MainDirectory()"]
    MainDir --> AppSwitcher["AppSwitcher Model (VisibleApps)"]
    AppSwitcher --> AppList["ProviderList / App Views"]
    MainDir --> GlobalLinks["Global Pages & Settings"]
```
Title: Shell Navigation and AppSwitcher Mapping
Sources: [src/components/shell/Sidebar.tsx:65-95](), [src/hooks/useSidebarCollapsed.ts:1-20](), [src/App.tsx:63-72]()

- **Sidebar Component**: Manages collapsed and expanded states via `useSidebarCollapsed`, supporting compact 72px icon rails and responsive sizing.
- **SidebarTopBar**: Handles platform-specific layout constraints (such as macOS window traffic-light button regions) using `[data-tauri-drag-region]` attributes.
- **AppSwitcher Model**: Manages visibility and switching state across different AI CLI applications via `VisibleApps` and navigation helper functions (`readStoredView`, `storeView`, `isAppPage`) defined in `src/lib/navigation.ts`.

Sources: [src/components/shell/Sidebar.tsx:65-211](), [src/hooks/useSidebarCollapsed.ts:1-30](), [src/lib/navigation.ts:1-75]()

## Component Architecture and shadcn/Tailwind UI Primitives

CC Switch adopts a component design pattern that decouples business logic from rendering primitives. Components rely on reusable design tokens defined in `src/index.css` and custom UI wrappers inspired by shadcn/ui.

- **Dialog Primitives**: Built on top of Radix UI primitives (`Dialog`, `Sheet`), providing accessible overlay encapsulation, focus trapping, and z-index management (`base`, `nested`, `alert`, `top`) as seen in `src/components/ui/dialog.tsx` and `src/components/ui/sheet.tsx`.
- **ConfirmDialog**: A centralized modal dialog component supporting destructive or informational variants, optional checkbox inputs for confirmation flags, and z-index stratification.
- **ProviderCardActions**: Encapsulates provider card action controls, rendering icon-only buttons with `HoverTip` tooltips, priority movement handlers for failover queues, and dropdown menus for secondary utilities.
- **Presentation Mapping**: Complex components like `ProviderCard` do not evaluate modes directly; instead, presentation builders (`buildSwitchSections`, `buildAdditiveSections`) map raw `Provider` objects into styled `CardPresentation` structures containing tones, chips, buttons, and state indicators.

Sources: [src/components/ui/dialog.tsx:1-139](), [src/components/ConfirmDialog.tsx:31-108](), [src/components/providers/ProviderCardActions.tsx:78-219](), [src/components/providers/presentation.ts:60-149]()

## TanStack Query Usage and Server State Management

Server state and asynchronous IPC operations are managed using **TanStack Query v5**. Data queries are organized into modular options and custom hooks under `src/lib/query/`.

```mermaid
graph TD
    QueryHook["useProvidersQuery(appId)"] --> QueryOpts["providersQueryOptions(appId)"]
    QueryOpts --> API["providersApi.getAll(appId)"]
    API --> TauriBridge["invoke('get_providers')"]
    TauriBridge --> RustBackend["Rust Backend Store"]
    RustBackend --> QueryOpts
    QueryOpts --> Cache["TanStack Query Cache (gcTime: Infinity)"]
    Cache --> ComponentUI["ProviderList / ProviderCard"]
```
Title: TanStack Query Data Flow
Sources: [src/lib/query/queries.ts:50-75](), [src/lib/query/queries.ts:77-91]()

### Keep-Last-Good and Error Resilience
The query layer incorporates sophisticated error handling strategies such as `resolveDisplayUsage` and `isTransientUsageError` to ensure transient network failures or 5xx/429 server errors do not instantly clear valid cached metrics.
- **Transient Errors**: Network timeouts and HTTP 5xx/429 responses retain the last valid success snapshot for up to 10 minutes (`KEEP_LAST_GOOD_MS`).
- **Deterministic Errors**: Authentication failures and 4xx client errors immediately invalidate cached data and expose the underlying error message.

Sources: [src/lib/query/queries.ts:50-100](), [src/lib/query/queries.ts:143-218]()

## Custom Hooks and Business Logic

Business logic is encapsulated into custom React hooks located in `src/hooks/` and `src/lib/query/`, separating imperative side effects and Tauri event listeners from UI components.

- **`useProviderActions`**: Manages provider CRUD mutations, provider switching, duplication, and deletion flows.
- **`useProxyStatus`**: Monitors local proxy server status, loopback probes, and upstream connectivity.
- **`useTauriEvent`**: Subscribes to backend Tauri events (such as configuration updates, provider switch events, and token refresh notifications) with automatic cleanup on unmount.
- **`useLastValidValue`**: Retains previous valid states during background refetching or transient errors.

Sources: [src/hooks/useProviderActions.ts:1-50](), [src/hooks/useProxyStatus.ts:1-40](), [src/hooks/useTauriEvent.ts:1-30]()

## Styling, Theming, and Platform Integration

The application utilizes Tailwind CSS alongside custom HSL CSS variables defined in `:root` and `.dark` blocks within `src/index.css`.

- **Design System v7 Tokens**: The stylesheet declares semantic properties such as `--bg-app`, `--bg-sidebar`, `--action-bg` (`#f97316`), and specific mode colors (`--direct-fill`, `--route-fill`, `--stack-fill`) that adapt seamlessly across light and dark modes.
- **Dark Mode Synchronization**: The `useDarkMode` hook establishes a `MutationObserver` on the `<html>` document element, listening for class changes (`class="dark"`) driven by the `ThemeProvider`.
- **Draggable Regions**: Window dragging across frameless desktop frames is supported via Tauri drag regions (`[data-tauri-drag-region]`).

Sources: [src/index.css:1-150](), [src/components/theme-provider.tsx:31-90](), [src/hooks/useDarkMode.ts:10-29]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/mcp.rs](src-tauri/src/commands/mcp.rs)
- [src-tauri/src/commands/mod.rs](src-tauri/src/commands/mod.rs)
- [src-tauri/src/commands/omp.rs](src-tauri/src/commands/omp.rs)
- [src-tauri/src/commands/openclaw.rs](src-tauri/src/commands/openclaw.rs)
- [src-tauri/src/commands/pi.rs](src-tauri/src/commands/pi.rs)
- [src-tauri/src/commands/profile.rs](src-tauri/src/commands/profile.rs)
- [src-tauri/src/database/dao/failover.rs](src-tauri/src/database/dao/failover.rs)
- [src-tauri/src/database/dao/providers.rs](src-tauri/src/database/dao/providers.rs)
- [src-tauri/src/database/dao/providers_tests.rs](src-tauri/src/database/dao/providers_tests.rs)
- [src-tauri/src/database/dao/proxy.rs](src-tauri/src/database/dao/proxy.rs)
- [src-tauri/src/database/dao/settings.rs](src-tauri/src/database/dao/settings.rs)
- [src-tauri/src/proxy/body_filter.rs](src-tauri/src/proxy/body_filter.rs)
- [src-tauri/src/proxy/handler_context.rs](src-tauri/src/proxy/handler_context.rs)
- [src-tauri/src/proxy/json_canonical.rs](src-tauri/src/proxy/json_canonical.rs)
- [src-tauri/src/proxy/provider_router.rs](src-tauri/src/proxy/provider_router.rs)
- [src/utils/errorUtils.ts](src/utils/errorUtils.ts)

</details>



## Purpose and Scope
This document details the Rust backend architecture of CC Switch, covering the service layer organization, command handlers, database DAOs, asynchronous task execution (`run_db_task`), error handling mechanisms, and the store/state pattern. For related system documentation, see [Architecture]() and [IPC Commands Reference]().

Sources: `[src-tauri/src/services/mod.rs:1-57](), [src-tauri/src/database/mod.rs:1-54]()`

---

## Core Components and Organization
The backend resides in `src-tauri/src/` and is structured around a central `AppState` container that coordinates access to a SQLite database pool, an asynchronous HTTP proxy server, Tauri command handlers, and specialized service modules.

Title: "Backend Component Architecture"
```mermaid
graph TB
    subgraph "Entry and State"
        Main["main.rs"]
        AppState["AppState<br/>(store.rs)"]
        Commands["Commands<br/>(commands/mod.rs)"]
    end
    
    subgraph "Persistence Layer"
        DB["Database<br/>(database/mod.rs)"]
        ProvidersDao["ProvidersDao<br/>(database/dao/providers.rs)"]
        ProxyDao["ProxyDao<br/>(database/dao/proxy.rs)"]
    end
    
    subgraph "Service Layer"
        ProviderSvc["ProviderService<br/>(services/provider/mod.rs)"]
        ProxySvc["ProxyService<br/>(services/proxy.rs)"]
        McpSvc["McpService<br/>(services/mcp.rs)"]
    end
    
    Main --> AppState
    Commands --> AppState
    AppState --> DB
    AppState --> ProxySvc
    DB --> ProvidersDao
    DB --> ProxyDao
    ProviderSvc --> DB
    ProxySvc --> DB
```
Sources: `[src-tauri/src/database/mod.rs:50-54](), [src-tauri/src/services/proxy.rs:20-27](), [src-tauri/src/commands/mod.rs:96-108]()`

---

## Application State Management & Concurrency
The `AppState` container manages shared application state across Tauri command handlers using thread-safe concurrency primitives (`Arc`, `Mutex`, `RwLock`).

### Blocking Task Offloading (`run_db_task`)
In Tauri 2, synchronous commands execute on the main thread. Database connection locks or switching locks can block the entire window and system tray if executed synchronously. To prevent UI freezes, database and blocking service queries are offloaded via `run_db_task` to Tauri's background blocking thread pool:

```rust
async fn run_db_task<T, F>(
    state: &tauri::State<'_, crate::store::AppState>,
    task: F,
) -> Result<T, String>
where
    T: Send + 'static,
    F: FnOnce(&crate::store::AppState) -> Result<T, String> + Send + 'static,
{
    let state = state.inner().clone();
    tauri::async_runtime::spawn_blocking(move || task(&state))
        .await
        .map_err(|error| format!("数据库任务失败: {error}"))?
}
```
*Cited from `[src-tauri/src/commands/mod.rs:96-108]()`*

Sources: `[src-tauri/src/commands/mod.rs:93-108](), [src-tauri/src/store.rs:1-31]()`

---

## Database Architecture and DAOs
The database layer uses SQLite with schema versioning (`SCHEMA_VERSION = 20`) [src-tauri/src/database/mod.rs:53-53]() and automatic migration handling [src-tauri/src/database/schema.rs:1-12]().

### Data Access Objects (DAOs)
- **Providers DAO (`database/dao/providers.rs`)**: Manages CRUD operations, batch-loads providers and custom endpoints without crossing app boundaries, and handles atomic unbinding of Codex managed accounts (`unbind_codex_managed_accounts`) `[src-tauri/src/database/dao/providers.rs:28-108]()`.
- **Proxy DAO (`database/dao/proxy.rs`)**: Handles global proxy configurations, app-level proxy thresholds, circuit breaker settings, and billing source modes (`get_global_proxy_config`, `get_proxy_config_for_app`) `[src-tauri/src/database/dao/proxy.rs:32-170]()`.
- **Change Hooks**: `register_db_change_hook` registers an update hook on the SQLite connection to notify WebDAV and S3 auto-sync routines whenever `INSERT`, `UPDATE`, or `DELETE` actions occur `[src-tauri/src/database/mod.rs:83-93]()`.

Sources: `[src-tauri/src/database/dao/providers.rs:28-135](), [src-tauri/src/database/dao/proxy.rs:32-170](), [src-tauri/src/database/mod.rs:83-93]()`

---

## Service Layer Implementation & Command Handlers
Services encapsulate core business logic, acting as an intermediary between Tauri IPC command handlers and the database DAOs or live configuration files.

- **Provider Service (`ProviderService`)**: Handles provider CRUD operations, provider switching logic, live config synchronization, and state management.
- **Proxy Service (`ProxyService`)**: Coordinates proxy server startup, active target routing, loopback probes, and circuit breaker health monitoring `[src-tauri/src/services/proxy.rs:20-67]()`.
- **MCP Service (`McpService`)**: Manages unified MCP server configurations across multiple application targets `[src-tauri/src/commands/mcp.rs:193-222]()`.
- **Mutations & Serialization Locking**: Certain operations like profile applications require strict serialization. For instance, `PROFILE_LOCK` ensures project write entries and tray updates do not race against auto-saves `[src-tauri/src/commands/profile.rs:134-143]()`.

Sources: `[src-tauri/src/services/provider/mod.rs:132-134](), [src-tauri/src/services/proxy.rs:20-67](), [src-tauri/src/commands/profile.rs:134-143]()`

---

## Error Handling
The backend implements a unified error management strategy via `AppError`. Errors returned by services are converted to `String` values across the IPC boundary so they can be parsed by frontend utility functions like `extractErrorMessage` and `translateMcpBackendError`.

Title: "Command to Service Error Flow"
```mermaid
sequenceDiagram
    participant FE as Frontend
    participant Cmd as Tauri Command
    participant Svc as ProviderService
    participant DB as Database

    FE->>Cmd: invoke("switch_provider", {app, id})
    Cmd->>Svc: ProviderService::switch(state, app, id)
    Svc->>DB: get_all_providers(...)
    DB-->>Svc: Err(rusqlite::Error)
    Svc-->>Cmd: Err(AppError::Database(e))
    Cmd-->>FE: Reject Promise (Stringified Error)
```
Sources: `[src-tauri/src/services/provider/mod.rs:74-89](), [src-tauri/src/database/mod.rs:100-112](), [src/utils/errorUtils.ts:6-38]()`

---

## Data Flow: Natural Language to Code Entity Space

| User Concept | Code Entity (Rust) | Implementation File |
|--------------|--------------------|---------------------|
| "Provider Entity" | `Provider` struct | `src-tauri/src/provider.rs` |
| "Provider Service" | `ProviderService` | `src-tauri/src/services/provider/mod.rs` |
| "Proxy Service" | `ProxyService` | `src-tauri/src/services/proxy.rs` |
| "Database Handle" | `Database` | `src-tauri/src/database/mod.rs` |
| "App Type" | `AppType` enum | `src-tauri/src/app_config.rs` |
| "Request Context" | `RequestContext` | `src-tauri/src/proxy/handler_context.rs` |

Sources: `[src-tauri/src/services/provider/mod.rs:132-134](), [src-tauri/src/services/proxy.rs:20-26](), [src-tauri/src/database/mod.rs:77-81](), [src-tauri/src/proxy/handler_context.rs:36-76]()`

---

# Page: IPC Commands Reference

# IPC Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/custom_icon.rs](src-tauri/src/commands/custom_icon.rs)
- [src-tauri/src/commands/deeplink.rs](src-tauri/src/commands/deeplink.rs)
- [src-tauri/src/commands/global_proxy.rs](src-tauri/src/commands/global_proxy.rs)
- [src-tauri/src/commands/hermes.rs](src-tauri/src/commands/hermes.rs)
- [src-tauri/src/commands/import_export.rs](src-tauri/src/commands/import_export.rs)
- [src-tauri/src/commands/mcp.rs](src-tauri/src/commands/mcp.rs)
- [src-tauri/src/commands/mod.rs](src-tauri/src/commands/mod.rs)
- [src-tauri/src/commands/omp.rs](src-tauri/src/commands/omp.rs)
- [src-tauri/src/commands/openclaw.rs](src-tauri/src/commands/openclaw.rs)
- [src-tauri/src/commands/pi.rs](src-tauri/src/commands/pi.rs)
- [src-tauri/src/commands/profile.rs](src-tauri/src/commands/profile.rs)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/linux_fix.rs](src-tauri/src/linux_fix.rs)
- [src-tauri/src/tray_panel.rs](src-tauri/src/tray_panel.rs)
- [src/tray-panel/tray-panel.css](src/tray-panel/tray-panel.css)
- [tests/components/TrayPanel.styles.test.ts](tests/components/TrayPanel.styles.test.ts)

</details>



## Purpose and Scope

This document provides a comprehensive technical reference for the Tauri IPC (Inter-Process Communication) layer in CC Switch. It details the Tauri commands exposed by the Rust backend (`src-tauri/src/commands/*`), their signatures, threading models (`tokio::async_runtime::spawn_blocking`), data flow, error-handling patterns, and integration with domain services.

Sources: [src-tauri/src/commands/mod.rs:1-111]()

---

## IPC Architecture Overview

CC Switch routes all desktop interactions through Tauri's `invoke` bridge. Command handlers validate input payloads, execute database queries or service logic on background threads using `run_db_task` [src-tauri/src/commands/mod.rs:96-108](), and return standardized `Result<T, String>` structures.

### Command Flow: Natural Language to Code Entities

The following diagram maps high-level user interactions to specific code symbols and backend service routines.

```mermaid
graph TD
    UserAction[""User Clicks Switch Provider""] --> FrontendAPI[""providersApi.switch(id, appId) [src/lib/api/providers.ts:142-144]""]
    FrontendAPI --> TauriBridge[""invoke('switch_provider') [src/lib/api/providers.ts:143]""]
    TauriBridge --> RustCmd[""commands::provider::switch_provider [src-tauri/src/commands/provider.rs:166-196]""]
    RustCmd --> BlockSpawn[""tokio::async_runtime::spawn_blocking [src-tauri/src/commands/provider.rs:178]""]
    BlockSpawn --> ProviderSvc[""ProviderService::switch [src-tauri/src/services/provider.rs:45]""]
    ProviderSvc --> SqliteDB[("AppState.db SQLite SSOT")]
    ProviderSvc --> LiveConfig[""Filesystem Live Config Files""]

    Sources: ["src-tauri/src/commands/provider.rs:166-196", "src/lib/api/providers.ts:142-144", "src-tauri/src/commands/mod.rs:96-108"]
```

**Sources:** [src-tauri/src/commands/provider.rs:166-196](), [src/lib/api/providers.ts:142-144](), [src-tauri/src/commands/mod.rs:96-108]()

---

## Core Command Reference

### Provider Management
Commands for managing AI provider configurations across supported applications.

| Command | Backend Signature / File Reference | Description |
| :--- | :--- | :--- |
| `get_providers` | `fn get_providers(state: State<AppState>, app: String) -> Result<IndexMap<String, Provider>, String>` [src-tauri/src/commands/provider.rs:23-31]() | Fetches all providers for a specific `AppType`. |
| `get_current_provider` | `fn get_current_provider(state: State<AppState>, app: String) -> Result<String, String>` [src-tauri/src/commands/provider.rs:34-37]() | Returns the ID of the currently active provider. |
| `add_provider` | `pub async fn add_provider(...) -> Result<bool, String>` [src-tauri/src/commands/provider.rs:40-58]() | Persists a new provider from the editor. |
| `update_provider` | `pub async fn update_provider(...) -> Result<bool, String>` [src-tauri/src/commands/provider.rs:61-84]() | Updates an existing provider configuration. |
| `get_provider_editor_view` | `pub async fn get_provider_editor_view(...) -> Result<EditorView, String>` [src-tauri/src/commands/provider.rs:90-122]() | Projects live configuration and inactive fields for editor preview. |
| `delete_provider` | `fn delete_provider(state: State<AppState>, app: String, id: String) -> Result<bool, String>` [src-tauri/src/commands/provider.rs:125-134]() | Deletes a provider from the database. |
| `switch_provider` | `pub async fn switch_provider(...) -> Result<SwitchResult, String>` [src-tauri/src/commands/provider.rs:166-196]() | Activates a provider and updates live config files. |

**Sources:** [src-tauri/src/commands/provider.rs:23-196](), [src/lib/api/providers.ts:73-145]()

### MCP Server Management
Commands for managing Model Context Protocol servers across apps.

| Command | Backend Signature / File Reference | Description |
| :--- | :--- | :--- |
| `get_mcp_servers` | `pub async fn get_mcp_servers(state: State<AppState>) -> Result<IndexMap<String, McpServer>, String>` [src-tauri/src/commands/mcp.rs:194-199]() | Retrieves all registered MCP servers. |
| `upsert_mcp_server` | `pub async fn upsert_mcp_server(state: State<AppState>, server: McpServer) -> Result<(), String>` [src-tauri/src/commands/mcp.rs:203-208]() | Creates or updates an MCP server entry. |
| `delete_mcp_server` | `pub async fn delete_mcp_server(state: State<AppState>, id: String) -> Result<bool, String>` [src-tauri/src/commands/mcp.rs:211-214]() | Removes an MCP server definition. |
| `start_mcp_connectivity_checks` | `pub async fn start_mcp_connectivity_checks(...) -> Result<String, String>` [src-tauri/src/commands/mcp.rs:16-36]() | Initiates bounded one-shot connectivity checks for MCP servers via channel streaming. |

**Sources:** [src-tauri/src/commands/mcp.rs:16-214]()

### Global Proxy & Network
Commands managing outbound proxy settings and connectivity.

| Command | Backend Signature / File Reference | Description |
| :--- | :--- | :--- |
| `get_global_proxy_url` | `pub async fn get_global_proxy_url(state: State<AppState>) -> Result<Option<String>, String>` [src-tauri/src/commands/global_proxy.rs:16-31]() | Returns the configured global outbound proxy URL. |
| `set_global_proxy_url` | `pub async fn set_global_proxy_url(state: State<AppState>, url: String) -> Result<(), String>` [src-tauri/src/commands/global_proxy.rs:41-83]() | Validates, persists, and applies a new global proxy URL. |
| `test_proxy_url` | `pub async fn test_proxy_url(url: String) -> Result<ProxyTestResult, String>` [src-tauri/src/commands/global_proxy.rs:101-171]() | Tests network connectivity through a given proxy URL. |

**Sources:** [src-tauri/src/commands/global_proxy.rs:16-171]()

### Profile Management
Commands for snapshotting and applying project profile configurations.

| Command | Backend Signature / File Reference | Description |
| :--- | :--- | :--- |
| `list_profiles` | `pub async fn list_profiles(state: State<AppState>) -> Result<ProfilesResponse, String>` [src-tauri/src/commands/profile.rs:102-107]() | Lists all saved project profiles and active pointers. |
| `create_profile` | `pub async fn create_profile(state: State<AppState>, name: String, scope: String) -> Result<ProfileDto, String>` [src-tauri/src/commands/profile.rs:146-158]() | Creates a new profile snapshot. |
| `apply_profile` | `pub async fn apply_profile(app: AppHandle, state: State<AppState>, id: String, scope: String) -> Result<Vec<String>, String>` [src-tauri/src/commands/profile.rs:207-214]() | Applies a profile configuration to target app scopes. |

**Sources:** [src-tauri/src/commands/profile.rs:102-214]()

---

## Detailed Command Specifications

### `switch_provider`
Activates a specific provider for an application.

- **Parameters**:
  - `app`: `String` (target application type, e.g. `"claude"`, `"codex"`)
  - `id`: `String` (provider UUID)
- **Implementation**: Spawns a blocking task via `tauri::async_runtime::spawn_blocking` to execute `ProviderService::switch` [src-tauri/src/commands/provider.rs:166-196](). Performs atomic file writes and emits `provider-switched` events.
- **Return Type**: `Result<SwitchResult, String>`

**Sources:** [src-tauri/src/commands/provider.rs:166-196]()

### `start_mcp_connectivity_checks`
Executes on-demand connectivity checks (stdio, HTTP, SSE transports).

- **Parameters**:
  - `state`: `State<AppState>`
  - `server_ids`: `Vec<String>`
  - `on_result`: `tauri::ipc::Channel<ConnectivityResult>`
- **Implementation**: Reads server specs via `run_db_task` and starts streaming checks via `crate::services::mcp_connectivity::start_checks` [src-tauri/src/commands/mcp.rs:16-36]().
- **Return Type**: `Result<String, String>` (returns a batch ID)

**Sources:** [src-tauri/src/commands/mcp.rs:16-36](), [src-tauri/src/commands/mod.rs:96-108]()

---

## Error Handling Pattern

CC Switch captures all internal backend errors via `AppError` [src-tauri/src/error.rs:6-66]() and serializes them into standard `String` representations across the Tauri IPC boundary.

### Error Transformation Flow

```mermaid
graph TD
    InternalError[""AppError (Config, Io, Json, Database) [src-tauri/src/error.rs:7-66]""] --> StringConv[""From<AppError> for String [src-tauri/src/error.rs:111-115]""]
    StringConv --> TauriIPC[""Tauri Result<T, String>""]
    TauriIPC --> FrontendCatch[""React / TanStack Query onError handler""]
    FrontendCatch --> Toast[""toast.error() notification""]

    Sources: ["src-tauri/src/error.rs:7-115"]
```

1. **Backend Propagation**: Errors in database calls or services are wrapped in `AppError` and converted via `.map_err(|e| e.to_string())` [src-tauri/src/commands/mcp.rs:22-25]().
2. **Serialization**: `serde::Serialize` implementations ensure structured error messaging [src-tauri/src/error.rs:117-124]().
3. **Frontend Presentation**: Tauri invocation rejections are caught by TanStack Query hooks and surfaced as toast notifications.

**Sources:** [src-tauri/src/error.rs:6-124](), [src-tauri/src/commands/mcp.rs:16-36]()

---

# Page: Type Definitions

# Type Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/settings.rs](src-tauri/src/settings.rs)
- [src/i18n/locales/en.json](src/i18n/locales/en.json)
- [src/i18n/locales/ja.json](src/i18n/locales/ja.json)
- [src/i18n/locales/zh-TW.json](src/i18n/locales/zh-TW.json)
- [src/i18n/locales/zh.json](src/i18n/locales/zh.json)
- [src/types.ts](src/types.ts)
- [src/types/subscription.ts](src/types/subscription.ts)

</details>



This document provides a comprehensive technical reference for the core type definitions used throughout CC Switch, spanning both the TypeScript frontend ([src/types.ts]()) and the Rust backend ([src-tauri/src/settings.rs](), [src-tauri/src/lib.rs]()). Maintaining strict type parity between these layers ensures reliable Tauri IPC communication, robust serialization via `serde`, and consistent data structures across application states.

---

## 1. Core Type Architecture

Data flows between the React frontend and the Tauri Rust backend via strict JSON serialization over the IPC boundary. The type system maps high-level concepts like application types (`AppType`), provider configurations (`Provider`), and system settings (`AppSettings`) to concrete interfaces and structs.

Title: "Type Definition Data Flow Architecture"
```mermaid
graph TB
    subgraph "Frontend_TypeScript"
        TS_Types["src/types.ts"]
        TS_Sub["src/types/subscription.ts"]
    end
    
    subgraph "IPC_Boundary"
        Serde["serde_json_Serialization"]
        Commands["src-tauri/src/commands.rs"]
    end
    
    subgraph "Backend_Rust"
        RsLib["src-tauri/src/lib.rs"]
        RsSettings["src-tauri/src/settings.rs"]
        RsProvider["src-tauri/src/provider.rs"]
    end
    
    TS_Types <--> Serde
    TS_Sub <--> Serde
    Serde <--> RsLib
    RsLib <--> RsSettings
    RsLib <--> RsProvider
    Commands <--> RsLib
```
Sources: [src/types.ts:1-31](), [src-tauri/src/settings.rs:1-65](), [src-tauri/src/lib.rs:42-70]()

---

## 2. Provider and Category Definitions

The `Provider` interface represents a distinct AI service target configured within CC Switch. Providers are categorized by service tiers and support granular metadata via `ProviderMeta`.

### Provider Categories and Interfaces
Providers are classified using `ProviderCategory`, which drives UI presentation and compatibility rules [src/types.ts:1-10]().

| Field / Type | Description | Source |
| :--- | :--- | :--- |
| `ProviderCategory` | Union type (`official`, `cn_official`, `cloud_provider`, `aggregator`, `third_party`, `custom`, `local`, `omo`, `omo-slim`). | [src/types.ts:1-10]() |
| `Provider` | Core entity containing `id`, `name`, `settingsConfig`, `category`, and `meta`. | [src/types.ts:12-32]() |
| `ProviderMeta` | Extended metadata (API format, custom endpoints, usage scripts) stored in `config.json`. | [src/types.ts:175-218]() |

Title: "Provider and Metadata Entity Relationships"
```mermaid
classDiagram
    class Provider {
        +string id
        +string name
        +Record settingsConfig
        +ProviderCategory category
        +ProviderMeta meta
        +string icon
    }
    class ProviderMeta {
        +Record custom_endpoints
        +UsageScript usage_script
        +string apiFormat
        +boolean codexFastMode
        +PromptCacheRoutingMode promptCacheRouting
    }
    class UsageScript {
        +boolean enabled
        +string language
        +string code
        +number autoQueryInterval
    }
    Provider --> ProviderMeta
    ProviderMeta --> UsageScript
```
Sources: [src/types.ts:12-32](), [src/types.ts:55-80](), [src/types.ts:175-218]()

---

## 3. Application State and Navigation Types

Application visibility and tool availability are governed by the `VisibleApps` struct on the backend and corresponding state containers in the frontend [src-tauri/src/settings.rs:27-64]().

### VisibleApps Configuration
The `VisibleApps` struct controls which managed AI CLI tools appear in the UI [src-tauri/src/settings.rs:27-64]().

Title: "Application Visibility and State Mapping"
```mermaid
classDiagram
    class VisibleApps {
        +boolean claude
        +boolean claude_desktop
        +boolean codex
        +boolean gemini
        +boolean grokbuild
        +boolean opencode
        +boolean openclaw
        +boolean hermes
        +boolean pi
        +boolean mcode
        +boolean kimi
        +boolean dsh
        +boolean agy
        +boolean omp
        +is_visible(AppType) bool
    }
    class AppType {
        <<enumeration>>
        Claude
        ClaudeDesktop
        Codex
        Gemini
        GrokBuild
        OpenCode
        OpenClaw
        Hermes
        Pi
        Mcode
        Kimi
        Dsh
        Agy
        Omp
    }
    VisibleApps --> AppType : filters
```
Sources: [src-tauri/src/settings.rs:27-107](), [src-tauri/src/app_config.rs:1-30]()

---

## 4. Proxy, Usage, and Subscription Types

CC Switch manages proxy request modifications, script-based usage fetching, and account quotas using dedicated TypeScript interfaces.

### Proxy and Usage Contracts
- `LocalProxyRequestOverrides`: Injects custom headers or body parameters during proxy forwarding [src/types.ts:170-173]().
- `UsageScript`: Defines JavaScript-based query snippets for retrieving account balance and usage metrics [src/types.ts:56-80]().
- `SubscriptionQuota`: Standardizes tiered usage metrics, expiration timestamps, and credential validity states across vendors [src/types/subscription.ts:31-46]().

Title: "Proxy and Subscription Data Structures"
```mermaid
classDiagram
    class SubscriptionQuota {
        +string tool
        +CredentialStatus credentialStatus
        +boolean success
        +QuotaTier[] tiers
        +ExtraUsage extraUsage
        +number creditsBalance
    }
    class QuotaTier {
        +string name
        +number utilization
        +string resetsAt
        +number usedValueUsd
        +number maxValueUsd
    }
    class UsageScript {
        +boolean enabled
        +string language
        +string code
        +number autoQueryInterval
    }
    SubscriptionQuota --> QuotaTier
```
Sources: [src/types.ts:56-80](), [src/types/subscription.ts:9-46]()

---

## 5. Backend Rust Core Types

The backend relies on robust Rust structs to persist application settings and manage service lifecycles.

| Rust Struct / Enum | Role & Implementation Details | Source |
| :--- | :--- | :--- |
| `AppType` | Enum representing supported CLI applications (`Claude`, `Codex`, `Gemini`, etc.). | [src-tauri/src/app_config.rs:1-35]() |
| `VisibleApps` | Manages UI visibility toggles for each managed application type. | [src-tauri/src/settings.rs:27-64]() |
| `WebDavSyncSettings` | Encapsulates WebDAV configuration parameters and sync status. | [src-tauri/src/settings.rs:135-154]() |
| `CustomEndpoint` | Historical endpoint tracking structure (superseded by `provider.meta`). | [src-tauri/src/settings.rs:14-21]() |

Sources: [src-tauri/src/settings.rs:14-154](), [src-tauri/src/app_config.rs:1-35]()

---

# Page: Configuration Utilities

# Configuration Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/codex_config.rs](src-tauri/src/codex_config.rs)
- [src-tauri/src/grok_config.rs](src-tauri/src/grok_config.rs)
- [src/components/providers/forms/CodexFormFields.tsx](src/components/providers/forms/CodexFormFields.tsx)
- [src/components/providers/forms/ProviderForm.tsx](src/components/providers/forms/ProviderForm.tsx)
- [src/components/providers/forms/hooks/useCodexConfigState.ts](src/components/providers/forms/hooks/useCodexConfigState.ts)
- [src/utils/grokBuildConfig.ts](src/utils/grokBuildConfig.ts)
- [src/utils/providerConfigUtils.ts](src/utils/providerConfigUtils.ts)
- [tests/components/CodexFormFields.subagent.test.tsx](tests/components/CodexFormFields.subagent.test.tsx)
- [tests/utils/providerConfigUtils.codex.test.ts](tests/utils/providerConfigUtils.codex.test.ts)

</details>



This page documents the configuration manipulation utilities provided by `src/utils/providerConfigUtils.ts` [src/utils/providerConfigUtils.ts:1-243](), `src/utils/grokBuildConfig.ts` [src/utils/grokBuildConfig.ts:1-166](), and backend parsers like `src-tauri/src/grok_config.rs` [src-tauri/src/grok_config.rs:1-196](). These utilities support JSON, TOML, and YAML configuration parsing, deep merging and cloning, format conversion, template substitution, and validation across AI CLI tool integrations.

## Configuration Domain Bridge

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_VALIDATION["JSON Validation and Object Checking"]
        NL_TEMPLATE["Template Value Substitution"]
        NL_APIKEY["Multi-Application API Key Management"]
        NL_TOML["Codex TOML Parameter Extraction and Setting"]
    end
    
    subgraph "Code Entity Space"
        CF_VALIDATE["validateJsonConfig() <br/> src/utils/providerConfigUtils.ts"]
        CF_TEMPLATE["applyTemplateValues() <br/> src/utils/providerConfigUtils.ts"]
        CF_KEY["getApiKeyFromConfig() / setApiKeyInConfig() <br/> src/utils/providerConfigUtils.ts"]
        CF_TOML["extractCodexBaseUrl() / setCodexBaseUrl() <br/> tests/utils/providerConfigUtils.codex.test.ts"]
    end
    
    NL_VALIDATION --> CF_VALIDATE
    NL_TEMPLATE --> CF_TEMPLATE
    NL_APIKEY --> CF_KEY
    NL_TOML --> CF_TOML
```

**Sources:** [src/utils/providerConfigUtils.ts:13-242](), [tests/utils/providerConfigUtils.codex.test.ts:18-31]()

## JSON Configuration Parsing and Validation

JSON configuration strings are validated to ensure they evaluate to valid objects rather than arrays or primitive values. The `validateJsonConfig` function verifies string inputs before committing them to state or persistence [src/utils/providerConfigUtils.ts:13-29]().

```mermaid
graph LR
    subgraph "Input Processing Pipeline"
        STRING["Raw String Input"]
        PARSE["JSON.parse()"]
        TYPE_CHECK["Object Type Check"]
        RESULT["Validation Error or Empty String"]
    end
    
    STRING --> PARSE
    PARSE --> TYPE_CHECK
    TYPE_CHECK --> RESULT
```

- **Empty Checks**: Empty or whitespace-only strings return no validation error [src/utils/providerConfigUtils.ts:17-19]().
- **Object Verification**: Parsed outputs must satisfy `typeof parsed === "object" && !Array.isArray(parsed)` [src/utils/providerConfigUtils.ts:22-24]().
- **Linter Integration**: The CodeMirror-based `JsonEditor` component executes inline diagnostics using a linter extension that checks syntax correctness and object conformance [src/components/JsonEditor.tsx:108-145]().

**Sources:** [src/utils/providerConfigUtils.ts:13-29](), [src/components/JsonEditor.tsx:108-145]()

## Deep Object Operations and Utilities

The utility library implements type guards and object manipulation functions designed to protect against prototype pollution while performing deep merges and clones.

| Utility Function | Code Location | Role |
|------------------|---------------|------|
| `isPlainObject` | `src/utils/providerConfigUtils.ts` | Type guard distinguishing plain objects from arrays or null values [src/utils/providerConfigUtils.ts:8-10]() |
| `parseToml` | `smol-toml` | TOML parser utilized for config parsing [src/utils/providerConfigUtils.ts:6-6]() |

- **Plain Object Detection**: `isPlainObject` uses `Object.prototype.toString.call(value) === "[object Object]"` to verify data structures [src/utils/providerConfigUtils.ts:8-10]().

**Sources:** [src/utils/providerConfigUtils.ts:6-10]()

## Template Value Substitution

Configuration presets frequently contain placeholders (such as `${API_KEY}` or custom endpoint variables) that require runtime resolution [src/utils/providerConfigUtils.ts:86-128]().

```mermaid
graph TB
    subgraph "Template Resolution Pipeline"
        CONFIG["Configuration Object / String"]
        TEMPLATE_VALS["Template Values Record"]
        TRAVERSE["traverse() Recursive Walk"]
        REPLACE["replaceInString() Placeholder Substitution"]
        RESOLVED["Resolved Configuration Output"]
    end
    
    CONFIG --> TRAVERSE
    TEMPLATE_VALS --> REPLACE
    TRAVERSE --> REPLACE
    REPLACE --> RESOLVED
```

- **`applyTemplateValues`**: Accepts a configuration structure and a map of `TemplateValueConfig` objects, walking strings recursively to substitute placeholders with editor values or default values [src/utils/providerConfigUtils.ts:86-128]().
- **String Traversal**: Handles strings, arrays, and nested plain objects during substitution [src/utils/providerConfigUtils.ts:110-125]().

**Sources:** [src/utils/providerConfigUtils.ts:86-128]()

## Multi-Application API Key Management

Different managed applications store API keys in distinct locations within their respective JSON structures or environment configurations [src/utils/providerConfigUtils.ts:32-242]().

- **`getApiKeyFromConfig`**: Inspects a configuration string and extracts API keys based on the target `appType` [src/utils/providerConfigUtils.ts:32-83]().
  - **Bedrock**: Checks `env.AWS_BEARER_TOKEN_BEDROCK` or top-level `apiKey` [src/utils/providerConfigUtils.ts:39-52]().
  - **Gemini**: Checks `env.GEMINI_API_KEY` [src/utils/providerConfigUtils.ts:59-62]().
  - **Codex**: Checks `env.CODEX_API_KEY` [src/utils/providerConfigUtils.ts:65-68]().
  - **Claude**: Prioritizes `env.ANTHROPIC_AUTH_TOKEN`, falling back to `env.ANTHROPIC_API_KEY` [src/utils/providerConfigUtils.ts:70-79]().
- **`setApiKeyInConfig`**: Updates or injects API keys into the correct path within the configuration object, supporting optional creation when fields are missing [src/utils/providerConfigUtils.ts:167-242]().

**Sources:** [src/utils/providerConfigUtils.ts:32-83](), [src/utils/providerConfigUtils.ts:167-242]()

## TOML Configuration Utilities (Codex & Grok Build)

Codex utilizes TOML configuration files (`config.toml`) alongside JSON authentication files (`auth.json`) [src/components/providers/forms/hooks/useCodexConfigState.ts:101-103](). Similarly, Grok Build maintains `config.toml` configurations [src-tauri/src/grok_config.rs:25-32](). Specialized text and TOML manipulation functions manage these parameters without discarding comments or unrelated sections.

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_TOML_CODE["Codex TOML Base URL & Model Editing"]
        NL_GROK_CODE["Grok Build TOML Parsing & Validation"]
    end

    subgraph "Code Entity Space"
        CF_CODEX["extractCodexBaseUrl() / setCodexBaseUrl() <br/> tests/utils/providerConfigUtils.codex.test.ts"]
        CF_GROK["parseGrokBuildConfig() / validateGrokBuildConfig() <br/> src/utils/grokBuildConfig.ts"]
    end

    NL_TOML_CODE --> CF_CODEX
    NL_GROK_CODE --> CF_GROK
```

- **Base URL & Model Handling**: `extractCodexBaseUrl` and `setCodexBaseUrl` read and update the `base_url` parameter within the active model provider block, preventing duplication and safely handling special character escaping [tests/utils/providerConfigUtils.codex.test.ts:18-31](), [tests/utils/providerConfigUtils.codex.test.ts:67-85](). `extractCodexModelName` and `setCodexModelName` isolate top-level model identifiers without altering profile-specific declarations [tests/utils/providerConfigUtils.codex.test.ts:33-50]().
- **Catalog Model Mapping**: `mapCodexCatalogModelForForm` normalizes hidden fields (e.g., `supportsParallelToolCalls`, `inputModalities`, `baseInstructions`, `reasoningLevels`) between DB SSOT and live TOML configurations [src/components/providers/forms/hooks/useCodexConfigState.ts:41-100]().
- **Grok Build Configuration**: `parseGrokBuildConfig` and `validateGrokBuildConfig` parse and validate Grok Build `config.toml` documents, ensuring required fields like `model`, `base_url`, `name`, `api_backend`, and positive integer `context_window` are present [src/utils/grokBuildConfig.ts:28-162](), [src-tauri/src/grok_config.rs:98-173]().

**Sources:** [src/components/providers/forms/hooks/useCodexConfigState.ts:41-100](), [tests/utils/providerConfigUtils.codex.test.ts:18-107](), [src/utils/grokBuildConfig.ts:28-162](), [src-tauri/src/grok_config.rs:98-173]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user-manual/en/3-extensions/3.1-mcp.md](docs/user-manual/en/3-extensions/3.1-mcp.md)
- [docs/user-manual/ja/3-extensions/3.1-mcp.md](docs/user-manual/ja/3-extensions/3.1-mcp.md)
- [docs/user-manual/zh/3-extensions/3.1-mcp.md](docs/user-manual/zh/3-extensions/3.1-mcp.md)
- [src-tauri/src/mcp/pi.rs](src-tauri/src/mcp/pi.rs)
- [src-tauri/src/services/mcp.rs](src-tauri/src/services/mcp.rs)
- [src-tauri/tests/mcp_commands.rs](src-tauri/tests/mcp_commands.rs)
- [src-tauri/tests/support.rs](src-tauri/tests/support.rs)
- [tests/components/__snapshots__/ProviderForm.presetRows.golden.test.tsx.snap](tests/components/__snapshots__/ProviderForm.presetRows.golden.test.tsx.snap)
- [tests/msw/handlers.ts](tests/msw/handlers.ts)
- [tests/msw/tauriMocks.ts](tests/msw/tauriMocks.ts)
- [tests/utils/errorUtils.test.ts](tests/utils/errorUtils.test.ts)

</details>



The testing infrastructure of CC Switch provides comprehensive verification across the React/TypeScript frontend and Rust backend. It validates preset configurations for AI CLI providers, ensures correct data synchronization, isolates UI components using Vitest, Mock Service Worker (MSW), and Tauri IPC mocking, and executes Rust-native integration and golden tests.

## Test Stack Overview

The project combines multiple testing frameworks configured via `vitest.config.ts` [vitest.config.ts:1-21]() and `tsconfig.json` [tsconfig.json:1-25]() to ensure complete coverage:

1. **Vitest Unit & Preset Tests**: Validates provider presets, model capabilities, reasoning levels, and configuration structures (`tests/config/`, `src/config/`).
2. **Component & Hook Tests**: Executes component rendering, form validation, and user interactions within a JSDOM environment (`tests/components/`, `tests/hooks/`).
3. **MSW Mocking Layer**: Intercepts Tauri IPC requests and HTTP calls during frontend integration testing using Mock Service Worker (`tests/msw/`) and Tauri IPC request mocks (`tests/msw/tauriMocks.ts`).
4. **Rust Integration & Support Utilities**: Validates backend command execution, file sync, and transactional database updates (`src-tauri/tests/`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["PresetValidation"]
        B["ComponentTesting"]
        C["IPCMockingAndRustTests"]
    end

    subgraph "CodeEntitySpace"
        A --> D["codexChatProviderPresets.test.ts"]
        A --> E["ProviderForm.presetRows.golden.test.tsx.snap"]
        B --> F["PiProviderForm.test.tsx"]
        B --> G["CodexFormFields.modelFetch.test.tsx"]
        C --> H["tests/msw/tauriMocks.ts"]
        C --> I["tests/msw/handlers.ts"]
        C --> J["src-tauri/tests/mcp_commands.rs"]
        C --> K["src-tauri/tests/support.rs"]
    end
```
Sources: [vitest.config.ts:1-21](), [tests/msw/tauriMocks.ts:1-41](), [src-tauri/tests/mcp_commands.rs:18-40]()

---

## Preset and Configuration Golden Tests

A substantial portion of the frontend test suite verifies the correctness of provider presets, model catalogs, and reasoning level maps across managed AI applications (`Codex`, `Pi`, `mcode`, and `TokenPlan`) through snapshot and golden tests.

### Golden Snapshot Verification
*   **Preset Rows Snapshots**: Tests verified via `tests/components/__snapshots__/ProviderForm.presetRows.golden.test.tsx.snap` ensure that preset rows for providers such as Claude Official, AWS Bedrock, E-FlowCode, and Nvidia maintain exact JSON structures, environment variables (`ANTHROPIC_BASE_URL`, `AWS_BEARER_TOKEN_BEDROCK`, etc.), and API format metadata (`anthropic`, `openai_chat`, `openai_responses`) [tests/components/__snapshots__/ProviderForm.presetRows.golden.test.tsx.snap:3-239]().
*   **Codex Chat Presets**: Tests in `tests/config/codexChatProviderPresets.test.ts` ensure that Codex provider presets map correctly to native Responses or Chat Completions endpoints [tests/config/codexChatProviderPresets.test.ts:123-148]().
*   **Reasoning Levels**: Tests in `tests/config/codexReasoningLevelPresets.test.ts` validate pre-filled reasoning levels against canonical effort white-lists (`none`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max`, `ultra`) [tests/config/codexReasoningLevelPresets.test.ts:15-35]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["GoldenSnapshotVerification"]
        B["CodexReasoningValidation"]
        C["PresetCategoryChecking"]
    end

    subgraph "CodeEntitySpace"
        A --> D["ProviderForm.presetRows.golden.test.tsx.snap"]
        B --> E["codexReasoningLevelPresets.test.ts"]
        C --> F["codexChatProviderPresets.test.ts"]
        C --> G["piProviderPresets.test.ts"]
    end
```
Sources: [tests/components/__snapshots__/ProviderForm.presetRows.golden.test.tsx.snap:3-34](), [tests/config/codexReasoningLevelPresets.test.ts:1-35]()

---

## Component and Hook Integration Testing & MSW Tauri Mocks

React components and custom hooks are tested in isolation using React Testing Library (`@testing-library/react`) with JSDOM environment configuration [vitest.config.ts:12-16](). Tauri IPC operations are mocked in `tests/msw/tauriMocks.ts`, where `invoke` routes payload commands over HTTP POST to `http://tauri.local/{command}` [tests/msw/tauriMocks.ts:16-41]().

### Interception & Handlers
*   **MSW Handlers**: `tests/msw/handlers.ts` intercepts Tauri IPC calls such as `/get_providers`, `/switch_provider`, `/add_provider`, and MCP configuration endpoints, delegating state updates to the mock state store [tests/msw/handlers.ts:48-132]().
*   **Event Emitting**: `emitTauriEvent` provides pub-sub simulation for event listeners registered via `@tauri-apps/api/event` [tests/msw/tauriMocks.ts:43-68]().

```mermaid
sequenceDiagram
    participant Test as TestComponent
    participant TauriMock as tauriMocks.ts
    participant MSW as handlers.ts
    
    Test->>TauriMock: invoke("get_providers", { app })
    TauriMock->>MSW: POST http://tauri.local/get_providers
    MSW-->>TauriMock: HttpResponse.json(getProviders(app))
    TauriMock-->>Test: resolved provider list payload
```
Sources: [tests/msw/tauriMocks.ts:16-41](), [tests/msw/handlers.ts:48-60]()

---

## Rust Integration and Golden Tests

Rust backend tests execute within `src-tauri/tests/`, verifying command handlers, database migration, and file synchronization under isolated environments.

### Test Isolation and Support (`support.rs`)
*   **Home Directory Isolation**: `ensure_test_home()` sets up isolated temporary directories (`cc-switch-test-home` or Nextest slot-specific dirs) and overrides environment variables (`CC_SWITCH_TEST_HOME`, `HOME`, `USERPROFILE`, `LOCALAPPDATA`) to prevent polluting real user configurations [src-tauri/tests/support.rs:11-39]().
*   **Filesystem Reset**: `reset_test_fs()` clears test subdirectories (`.claude`, `.codex`, `.cc-switch`, etc.) and resets runtime settings caches prior to test runs [src-tauri/tests/support.rs:42-70]().

### MCP Command Integration Tests (`mcp_commands.rs`)
*   **Unmanaged Entry Preservation**: Tests such as `deleting_other_app_mcp_preserves_matching_unmanaged_disabled_agy_entry` ensure that deleting a shared server preserves unmanaged custom entries in target app files [src-tauri/tests/mcp_commands.rs:18-40]().
*   **Conflict and Rollback Handling**: `mcode_import_ignores_native_metadata_and_continues_after_conflicts` and `mcode_write_failures_keep_managed_mcp_state_for_all_write_entries` verify transactional rollback when writing configuration files encounters invalid JSON or schema conflicts [src-tauri/tests/mcp_commands.rs:60-149]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RustTestIsolation"]
        B["McpCommandIntegration"]
    end

    subgraph "CodeEntitySpace"
        A --> C["ensure_test_home"]
        A --> D["reset_test_fs"]
        A --> E["support.rs"]
        B --> F["deleting_other_app_mcp_preserves_matching_unmanaged_disabled_agy_entry"]
        B --> G["mcode_import_ignores_native_metadata_and_continues_after_conflicts"]
        B --> H["mcp_commands.rs"]
    end
```
Sources: [src-tauri/tests/support.rs:11-70](), [src-tauri/tests/mcp_commands.rs:18-102]()

---

## Error Handling and Utility Tests

Frontend error translation and utility functions are thoroughly covered by dedicated test suites (`tests/utils/errorUtils.test.ts`).

*   **Error Mappings**: Tests verify the correct translation of Tauri string errors, concurrent write conflicts (`Pi models.json changed outside CC Switch`), duplicate provider keys, and backend MCP validation errors (e.g., Pi unsupported SSE transport or naming conflicts) [tests/utils/errorUtils.test.ts:10-60]().
*   **Kimi Provider Constraints**: Validates error mappings when removing models or providers that are actively in use by Kimi Code default selections [tests/utils/errorUtils.test.ts:62-79]().

Sources: [tests/utils/errorUtils.test.ts:1-79]()

---

## Testing Utilities and Configuration

Vitest is configured with setup helpers and global DOM matchers [vitest.config.ts:12-16](). Path aliases (`@/*` mapping to `src/*`) are aligned between `tsconfig.json` [tsconfig.json:17-21]() and `vitest.config.ts` [vitest.config.ts:7-11]() to ensure seamless module resolution across unit and component tests.

Sources: [vitest.config.ts:1-21](), [tsconfig.json:1-25]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/src/proxy/forwarder.rs](src-tauri/src/proxy/forwarder.rs)
- [src-tauri/src/proxy/handlers.rs](src-tauri/src/proxy/handlers.rs)
- [src-tauri/src/proxy/providers/codex_chat_history.rs](src-tauri/src/proxy/providers/codex_chat_history.rs)
- [src-tauri/src/proxy/providers/transform_codex_responses_xai_sanitize.rs](src-tauri/src/proxy/providers/transform_codex_responses_xai_sanitize.rs)
- [src-tauri/src/proxy/providers/transform_gemini.rs](src-tauri/src/proxy/providers/transform_gemini.rs)
- [src-tauri/src/proxy/usage/logger.rs](src-tauri/src/proxy/usage/logger.rs)
- [src-tauri/src/settings.rs](src-tauri/src/settings.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/i18n/locales/en.json](src/i18n/locales/en.json)
- [src/i18n/locales/ja.json](src/i18n/locales/ja.json)
- [src/i18n/locales/zh-TW.json](src/i18n/locales/zh-TW.json)
- [src/i18n/locales/zh.json](src/i18n/locales/zh.json)
- [src/types.ts](src/types.ts)

</details>



## Purpose and Scope

This page provides a comprehensive reference of codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the CC Switch application. It bridges natural language descriptions with precise code entities across all managed AI CLI applications (Claude Code, Claude Desktop, Codex, Gemini CLI, Grok Build, OpenCode, OpenClaw, Hermes Agent, Pi, MiniMax Code, Kimi Code, DeepSeek Harness, Oh My Pi) and core subsystems.

Sources: [package.json:2-5](), [src/types.ts:1-12]()

---

## Core Concepts

### Provider
A **Provider** is a logical grouping of credentials and configuration settings for a specific AI service. It acts as a configuration profile that can be switched into the "Live Configuration" of a supported AI CLI tool.
*   **Implementation**: Defined as a TypeScript interface `Provider` [src/types.ts:12-32]() and corresponding backend models in Rust.
*   **Data Flow**: Providers are stored in the SQLite database and, when activated, their configuration settings are written to the physical configuration files of the target application (e.g., `settings.json` for Claude Code or `config.toml` for Codex) via backend services [src-tauri/src/proxy/forwarder.rs:1-30]().
*   **Metadata**: Advanced settings like custom endpoints, proxy modes, and API formats are managed within the provider metadata structures (`ProviderMeta`) [src/types.ts:176-218]().

### Live Configuration (Live Config)
The actual configuration file used by the AI CLI tools on the local file system. CC Switch manages provider switching by atomically updating these files.
*   **Claude Code**: `~/.claude/settings.json` [src-tauri/Cargo.toml:39-40]()
*   **Codex**: `~/.codex/auth.json` and `~/.codex/config.toml` [src-tauri/src/proxy/handlers.rs:108-114]()
*   **OpenClaw / Hermes / DeepSeek Harness**: Managed via respective configuration files and workspace directories [CHANGELOG.md:22-22]()

### AppType / AppId
An enumeration identifying the supported AI applications managed by CC Switch.
*   **Values**: `claude`, `claude-desktop`, `codex`, `gemini`, `grokbuild`, `opencode`, `openclaw`, `hermes`, `pi`, `mcode`, `kimi`, `dsh`, `omp`.
*   **Implementation**: `AppType` enum in Rust [src-tauri/src/proxy/forwarder.rs:36-36]() and corresponding app identifiers in the frontend [src/types.ts:1-11]().

### Common Config Snippet
A reusable fragment of configuration that can be merged into any provider's settings, preventing the loss of tool-specific customizations during provider switching [src/types.ts:179-180]().

Sources: [src/types.ts:1-37](), [src-tauri/src/proxy/forwarder.rs:30-40](), [CHANGELOG.md:20-23]()

---

## Technical Terms & Jargon

### SSOT (Single Source of Truth)
Refers to the SQLite database managed by the backend storage layer. While AI tools read from local live configs, CC Switch treats the database as the master record for all providers, MCP servers, prompts, and skills [src-tauri/Cargo.toml:82-82]().

### Proxy Service (Local Router)
A local HTTP server implemented using Axum and Hyper that intercepts requests from AI CLI tools [src-tauri/Cargo.toml:55-60](). It enables features like protocol translation (converting Anthropic Messages API to OpenAI Chat Completions, Responses, or Gemini Native formats), body filtering, and failover routing [src-tauri/src/proxy/forwarder.rs:1-28](), [src-tauri/src/proxy/handlers.rs:30-37]().

### MCP (Model Context Protocol)
A standardized protocol allowing AI models to interact with external tools and data sources. CC Switch provides a unified interface to manage MCP servers across multiple target applications [src-tauri/Cargo.toml:50-50]().

### Thinking Optimizer / Reasoner
A mechanism to handle "thinking" or "reasoning" tokens in model responses (e.g., for DeepSeek R1, OpenAI Codex reasoning models, or Gemini thinking budgets) [src/types.ts:129-166]().

Sources: [src-tauri/Cargo.toml:50-82](), [src-tauri/src/proxy/forwarder.rs:1-28](), [src/types.ts:129-166]()

---

## System Mapping Diagrams

### Entity Relationship: Natural Language to Code
This diagram maps common user-facing concepts to their internal code representations.

Title: Concept to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""A Provider""]
        B[""The Local Proxy Router""]
        C[""Codex Configuration""]
        D[""Unified MCP Service""]
        E[""Hermes Agent Custom Provider""]
        F[""Thinking / Reasoning Optimizer""]
    end

    subgraph "Code Entity Space"
        A1[""interface Provider (TS)""]
        A2[""ProviderMeta (TS)""]
        B1[""forwarder.rs""]
        B2[""handlers.rs""]
        C1[""handle_models (Rust)""]
        C2[""codex_chat_history.rs""]
        D1[""rmcp (Rust crate)""]
        D2[""axum Server State""]
        E1[""settings.rs""]
        E2[""AppType (Rust)""]
        F1[""CodexChatReasoning (TS)""]
        F2[""thinking_budget_rectifier.rs""]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
    C --- C2
    D --- D1
    D --- D2
    E --- E1
    E --- E2
    F --- F1
    F --- F2
```
Sources: [src/types.ts:12-32](), [src-tauri/src/proxy/forwarder.rs:1-30](), [src-tauri/src/proxy/handlers.rs:87-135](), [src/types.ts:158-166]()

### Data Synchronization Pipeline
This diagram illustrates how data flows from configuration presets through the Tauri bridge and persistence layer into local live files.

Title: Data Synchronization Pipeline
```mermaid
sequenceDiagram
    participant UI as "React Preset / Form UI"
    participant IPC as "Tauri IPC Bridge"
    participant RS as "ProxyState / Handlers"
    participant DB as "SQLite Database (SSOT)"
    participant FS as "Local File System (Live Config)"

    UI->>IPC: "invoke('save_provider', { provider })"
    IPC->>RS: "Axum / Tauri Command Handler"
    RS->>DB: "rusqlite Database Transaction"
    DB-->>RS: "Persisted"
    RS->>FS: "Atomic File Write (JSON/TOML/YAML)"
    RS-->>IPC: "Ok(())"
    IPC-->>UI: "Success Response"
```
Sources: [src-tauri/Cargo.toml:82-82](), [src-tauri/src/proxy/handlers.rs:80-85]()

---

## Domain Abbreviations

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **BYOK** | Bring Your Own Key | Using personal API keys instead of managed or relay accounts. | [src/types.ts:62-62]() |
| **IPC** | Inter-Process Communication | Communication bridge between the React frontend and Rust backend via Tauri. | [package.json:23-23]() |
| **OMO** | Oh My OpenCode | Specialized category/preset configuration for OpenCode. | [src/types.ts:9-10]() |
| **JSONL** | JSON Lines | File format used for session history logs in AI CLI tools. | [CHANGELOG.md:10-10]() |
| **MCP** | Model Context Protocol | Standard protocol for connecting AI models to external tools. | [src-tauri/Cargo.toml:50-50]() |
| **WSL** | Windows Subsystem for Linux | Supported environment for cross-platform terminal integration and DSH. | [CHANGELOG.md:22-22]() |
| **SSOT** | Single Source of Truth | Centralized SQLite database storage for data consistency. | [src-tauri/Cargo.toml:82-82]() |
| **TOML** | Tom's Obvious Minimal Language | Configuration format used by Codex `config.toml`. | [package.json:89-89]() |
| **SSE** | Server-Sent Events | Streaming protocol used for token generation outputs. | [src-tauri/src/proxy/handlers.rs:21-25]() |

Sources: [package.json:23-89](), [src/types.ts:9-62](), [src-tauri/Cargo.toml:50-82](), [CHANGELOG.md:10-22]()