<!-- source: DeepWiki mcp.deepwiki.com · repo codexu/note-gen · page 2 Technical Architecture · fetched 2026-11-19 -->

# Technical Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/capabilities/default.json](src-tauri/capabilities/default.json)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/screenshot.rs](src-tauri/src/screenshot.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)

</details>



NoteGen is a cross-platform application built with Tauri 2.0 (Rust backend) and Next.js 15 (React frontend), deploying to Windows, macOS, Linux, iOS, and Android. The architecture separates system-level operations (Rust) from UI rendering (React) through Tauri's IPC bridge.

This page documents the high-level architecture and component interactions. For detailed subsystem documentation, see [Tauri Backend](#2.1), [Frontend Structure](#2.2), [State Management](#2.3), and [Data Persistence](#2.4).

## System Foundation

### Technology Stack

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| Frontend Framework | Next.js | 15.1.0 | SSG/Static export, routing |
| UI Library | React | 19.1.0 | Component rendering |
| State Management | Zustand | 5.0.1 | Global state stores |
| UI Components | Radix UI + Tailwind CSS | Multiple | Component library + styling |
| Native Runtime | Tauri | 2.0 | System integration |
| Backend Language | Rust | 2021 edition | Native operations |
| Database | SQLite | via tauri-plugin-sql | Structured data storage |
| Key-Value Store | tauri-plugin-store | 2.x | Configuration persistence |

**Sources:** [package.json:118-142](), [src-tauri/Cargo.toml:21-47](), [src-tauri/tauri.conf.json:2-5]()

### Architecture Layers

**Diagram: Application Architecture Stack**

```mermaid
graph TB
    subgraph "React_Frontend"
        NextApp["next dev / next build"]
        ReactComponents["React Components"]
        ZustandStores["Zustand Stores<br/>useArticleStore<br/>useMarkStore<br/>useChatStore<br/>useSettingStore"]
    end
    
    subgraph "Tauri_IPC_Bridge"
        TauriAPI["@tauri-apps/api"]
        TauriPluginAPIs["Plugin APIs<br/>fs, sql, store, http"]
        InvokeHandlers["invoke() calls"]
    end
    
    subgraph "Rust_Backend"
        MainRS["main.rs"]
        CustomCommands["Custom Commands<br/>screenshot<br/>fuzzy_search<br/>ai_chat_completion_stream<br/>rank_keywords"]
        PluginImpls["Plugin Implementations<br/>tauri_plugin_fs<br/>tauri_plugin_sql<br/>tauri_plugin_store"]
    end
    
    subgraph "Data_Layer"
        SQLiteDB["SQLite Database<br/>sqlite plugin"]
        StoreJSON["store.json<br/>Key-Value Config"]
        FileSystem["File System<br/>Markdown Files<br/>Images/Audio"]
    end
    
    ReactComponents --> ZustandStores
    ZustandStores --> TauriAPI
    TauriAPI --> InvokeHandlers
    InvokeHandlers --> MainRS
    MainRS --> CustomCommands
    MainRS --> PluginImpls
    
    PluginImpls --> SQLiteDB
    PluginImpls --> StoreJSON
    PluginImpls --> FileSystem
    CustomCommands --> FileSystem
```

**Sources:** [src-tauri/src/main.rs:27-84](), [package.json:15-142]()

## Platform-Specific Architecture

### Multi-Platform Strategy

NoteGen targets desktop (Windows, macOS, Linux) and mobile (Android, iOS) platforms using a single codebase.

**Diagram: Platform Routing Logic**

```mermaid
graph TD
    AppStart["Application Start<br/>src/app/page.tsx"] --> LoadStore["await Store.load('store.json')"]
    LoadStore --> CheckPage["Check store.get('currentPage')"]
    CheckPage --> PlatformCheck["isMobileDevice()"]
    
    PlatformCheck -->|Mobile| MobileRoute["Navigate to /mobile/chat"]
    PlatformCheck -->|Desktop| CheckStoredPage{"currentPage exists?"}
    
    CheckStoredPage -->|Yes| StoredRoute["Navigate to stored page"]
    CheckStoredPage -->|No| DefaultRoute["Navigate to /core/main"]
```

**Sources:** [src-tauri/tauri.conf.json:22-57](), [src-tauri/src/main.rs:85-94]()

### Configuration System

**Diagram: Configuration Hierarchy**

```mermaid
graph TB
    subgraph "Build_Time"
        TauriConf["tauri.conf.json<br/>productName: NoteGen<br/>version: 0.27.8<br/>identifier: com.codexu.NoteGen"]
        PackageJSON["package.json<br/>dependencies<br/>scripts"]
    end
    
    subgraph "Runtime"
        StoreJSON["store.json<br/>(Tauri Store)"]
        EnvVars["Environment Variables"]
    end
    
    subgraph "User_Settings"
        SettingStore["useSettingStore<br/>aiModelList<br/>primaryModel<br/>workspacePath"]
    end
    
    TauriConf --> AppBuild["Application Bundle"]
    PackageJSON --> AppBuild
    
    AppBuild --> StoreJSON
    StoreJSON --> SettingStore
    EnvVars --> SettingStore
```

**Sources:** [src-tauri/tauri.conf.json:2-11](), [package.json:1-142]()

## Tauri Plugin System

### Plugin Loading Order

Plugins are initialized in `main.rs` before the application starts running. Core data plugins (FS, Store, SQL) are loaded first to ensure state availability.

```mermaid
graph LR
    Start["tauri::Builder::default()"] --> Core["Core Plugins"]
    Core --> System["System Plugins"]
    System --> UI["UI Plugins"]
    UI --> Feature["Feature Plugins"]
    Feature --> Commands["Register Commands"]
    
    Core --> FS["tauri_plugin_fs"]
    Core --> Store["tauri_plugin_store"]
    Core --> SQL["tauri_plugin_sql"]
    
    System --> Process["tauri_plugin_process"]
    System --> OS["tauri_plugin_os"]
    System --> Shell["tauri_plugin_shell"]
    System --> HTTP["tauri_plugin_http"]
    
    UI --> Dialog["tauri_plugin_dialog"]
    UI --> WindowState["tauri_plugin_window_state"]
    UI --> Clipboard["tauri_plugin_clipboard"]
    UI --> GlobalShortcut["tauri_plugin_global_shortcut"]
    
    Feature --> Updater["tauri_plugin_updater"]
```

**Sources:** [src-tauri/src/main.rs:28-54]()

### Custom Command Handlers

NoteGen implements custom Rust commands for specialized functionality that requires native performance or system access:

| Command Function | Source File | Purpose |
|-----------------|-------------|---------|
| `screenshot` | `src-tauri/src/screenshot.rs` | Screen capture using `xcap` crate |
| `fuzzy_search` | `src-tauri/src/fuzzy_search.rs` | Content search using `fuzzy-matcher` |
| `rank_keywords` | `src-tauri/src/keywords.rs` | Keyword extraction via `jieba-rs` |
| `ai_chat_completion_stream` | `src-tauri/src/ai.rs` | Streaming AI responses |
| `export_app_data` | `src-tauri/src/backup.rs` | Application data backup |
| `start_mcp_stdio_server` | `src-tauri/src/mcp.rs` | Model Context Protocol integration |
| `get_device_id` | `src-tauri/src/device.rs` | Unique hardware identification |

**Sources:** [src-tauri/src/main.rs:57-78](), [src-tauri/Cargo.toml:33-58]()

### Capability-Based Permissions

Permissions are defined in JSON files to control frontend access to native features.

**Common Capabilities** (`src-tauri/capabilities/default.json`):
- `fs:scope` allows access to `$APPDATA` and arbitrary paths.
- `http:allow-fetch` permits requests to any `http/https` URL.
- `sql:default` and specific execution permissions for SQLite.
- `shell:allow-execute` for `bash`, `python`, and `python3`.

**Sources:** [src-tauri/capabilities/default.json:23-118](), [src-tauri/capabilities/default.json:125-153]()

## Data Persistence Architecture

### Storage Layer Overview

**Diagram: Data Storage Layers**

```mermaid
graph TB
    subgraph "Frontend_State"
        ArticleStore["useArticleStore"]
        MarkStore["useMarkStore"]
        ChatStore["useChatStore"]
        SettingStore["useSettingStore"]
    end
    
    subgraph "Persistence_Layer"
        StoreJSON["store.json<br/>(tauri-plugin-store)"]
        SQLiteDB["SQLite Databases<br/>(tauri-plugin-sql)"]
        FileSystem["File System<br/>(tauri-plugin-fs)"]
    end
    
    ArticleStore --> FileSystem
    MarkStore --> SQLiteDB
    ChatStore --> SQLiteDB
    SettingStore --> StoreJSON
```

**Sources:** [src-tauri/src/main.rs:30-32](), [src-tauri/Cargo.toml:25-47]()

## Build and Deployment Pipeline

NoteGen uses GitHub Actions for automated cross-platform builds, including specialized logic for Android signing and icon generation.

### CI/CD Workflow

The `release.yml` workflow handles:
1. **Frontend Build**: `pnpm build` generates the static export in `../out`.
2. **Android Build**: Initializes the Android project, injects permissions (e.g., `RECORD_AUDIO`), generates launcher icons via ImageMagick, and signs the APK/AAB.
3. **Desktop Builds**: Compiles binaries for Windows, macOS, and Linux.
4. **Update Artifacts**: Generates `latest.json` for the Tauri updater.

**Sources:** [.github/workflows/release.yml:9-116](), [src-tauri/tauri.conf.json:6-11](), [src-tauri/tauri.conf.json:59-67]()

This technical architecture provides the foundation for NoteGen's "capture first, organize later" workflow by bridging high-performance Rust logic with a flexible React interface. For more details on specific layers, refer to the child pages listed at the top.

---

