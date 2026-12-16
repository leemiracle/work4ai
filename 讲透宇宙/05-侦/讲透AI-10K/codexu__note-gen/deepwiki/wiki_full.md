# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [messages/en.json](messages/en.json)
- [messages/ja.json](messages/ja.json)
- [messages/pt-BR.json](messages/pt-BR.json)
- [messages/zh-TW.json](messages/zh-TW.json)
- [messages/zh.json](messages/zh.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/capabilities/default.json](src-tauri/capabilities/default.json)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/screenshot.rs](src-tauri/src/screenshot.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/stores/article.ts](src/stores/article.ts)
- [src/stores/setting.ts](src/stores/setting.ts)

</details>



NoteGen is an open-source, cross-platform Markdown note-taking application built with **Tauri 2** and **Next.js 15**. It is designed to bridge the gap between "messy thinking" and "structured writing" by providing an AI-native workflow that organizes work into three interconnected spaces: **Recording** (mark-based capture), **Notes** (Markdown editing), and **AI Dialogue** (conversational assistance).

For technical implementation details, see [Technical Architecture](#2).

## System Purpose and Scope

NoteGen addresses the friction of capturing scattered ideas, images, and snippets without disrupting flow. The system provides:

1.  **Recording Capabilities**: A mark-based capture system supporting text, images, screenshots, audio, links, and files with AI-powered content extraction (OCR, VLM, STT). [README.md:29-31](), [README.md:53-53]()
2.  **Writing Environment**: A structured Markdown editor with file tree management, AI assistance (continue writing, polish, translate), and native Markdown storage. [README.md:32-32](), [README.md:54-54]()
3.  **AI Dialogue**: A chat interface that leverages a built-in knowledge base (RAG), vector indexing, and tool use via the Model Context Protocol (MCP). [README.md:33-34](), [README.md:55-55]()
4.  **Synchronization**: Multi-provider Git sync (GitHub, GitLab, Gitee, Gitea) and WebDAV/S3 support for cross-device portability. [README.md:35-35](), [src/stores/setting.ts:171-172]()

Sources: [README.md:23-37](), [README.md:48-56](), [src-tauri/tauri.conf.json:1-10](), [package.json:1-14]()

## Technology Stack Overview

**Technology Stack and Version Map**

```mermaid
graph TB
    subgraph "Frontend Layer (Next.js 15)"
        NextJS["next 15.1.0"]
        React["react 19.1.0"]
        Zustand["zustand 5.0.1<br/>State Management"]
        Tiptap["tiptap 3.19.0<br/>Rich Editor"]
        RadixUI["Radix UI<br/>Shadcn Components"]
        TailwindCSS["tailwindcss 4.1.18"]
    end
    
    subgraph "Tauri Backend Core (Rust)"
        TauriCore["tauri 2.0.0"]
        TauriPluginFS["tauri-plugin-fs 2.4.0"]
        TauriPluginSQL["tauri-plugin-sql 2.0.0 (sqlite)"]
        TauriPluginStore["tauri-plugin-store 2.3.0"]
        TauriPluginHTTP["tauri-plugin-http 2.3.0"]
    end
    
    subgraph "Desktop-Only Capabilities"
        TauriPluginClipboard["tauri-plugin-clipboard 2.0.0"]
        TauriPluginGlobalShortcut["tauri-plugin-global-shortcut 2.0.0"]
        TauriPluginUpdater["tauri-plugin-updater 2.0.0"]
        TauriPluginWindowState["tauri-plugin-window-state 2.0.0"]
    end
    
    subgraph "Native Rust Libraries"
        Xcap["xcap 0.6.0<br/>Screenshot"]
        FuzzyMatcher["fuzzy-matcher 0.3.7<br/>Search"]
        Jieba["jieba-rs 0.7<br/>Tokenization"]
        ReqwestDAV["reqwest_dav 0.2.1<br/>WebDAV Client"]
    end
    
    subgraph "AI & Processing"
        OpenAISDK["openai 4.78.1"]
        TesseractJS["tesseract.js 5.1.1<br/>OCR"]
        Mermaid["mermaid 11.12.2<br/>Diagrams"]
    end
    
    NextJS --> TauriCore
    Zustand --> TauriPluginSQL
    Zustand --> TauriPluginStore
    Tiptap --> TauriPluginFS
    TauriCore --> Xcap
    TauriCore --> FuzzyMatcher
    OpenAISDK --> TauriPluginHTTP
```

**Core Version Matrix**

| Component | Version | Purpose |
| :--- | :--- | :--- |
| `tauri` | 2.0.0 | Application framework [src-tauri/Cargo.toml:21-21]() |
| `next` | 15.1.0 | Frontend framework [package.json:118-118]() |
| `react` | 19.1.0 | UI library [package.json:124-124]() |
| `zustand` | 5.0.1 | State management [package.json:142-142]() |
| `tiptap` | 3.19.0 | Core Markdown editor engine [package.json:61-91]() |
| `openai` | 4.78.1 | AI Service SDK [package.json:121-121]() |
| `xcap` | 0.6.0 | Native screenshot capture [src-tauri/Cargo.toml:54-54]() |

Sources: [package.json:61-142](), [src-tauri/Cargo.toml:20-60](), [src-tauri/tauri.conf.json:2-5]()

## Application Architecture

**Backend Module Organization (src-tauri/src/)**

```mermaid
graph TB
    subgraph "main.rs Entry Point"
        MainRS["main.rs<br/>Plugin Init + Command Registration"]
    end
    
    subgraph "Rust Modules"
        ScreenshotMod["screenshot.rs<br/>screenshot()"]
        WebDAVMod["webdav.rs<br/>webdav_backup/sync/test"]
        FuzzySearchMod["fuzzy_search.rs<br/>fuzzy_search/parallel"]
        TrayMod["tray.rs<br/>System Tray Management"]
        McpMod["mcp.rs<br/>MCP Server Management"]
        BackupMod["backup.rs<br/>Export/Import App Data"]
    end
    
    MainRS --> ScreenshotMod
    MainRS --> WebDAVMod
    MainRS --> FuzzySearchMod
    MainRS --> McpMod
    MainRS --> TrayMod
    MainRS --> BackupMod
```

**Frontend State & Persistence Architecture**

```mermaid
graph TB
    subgraph "Zustand Stores (src/stores/)"
        ArticleStore["article.ts<br/>File Tree & Markdown Content"]
        MarkStore["mark.ts<br/>Captured Fragments"]
        ChatStore["chat.ts<br/>AI Message History"]
        SettingStore["setting.ts<br/>App Configuration"]
    end
    
    subgraph "Persistence Layer"
        SQLiteDB["tauri-plugin-sql (SQLite)<br/>Marks, Tags, Chats"]
        FileSystem["tauri-plugin-fs<br/>*.md Files, Assets"]
        StoreJSON["tauri-plugin-store (store.json)<br/>Settings, UI State"]
    end
    
    ArticleStore --> FileSystem
    MarkStore --> SQLiteDB
    ChatStore --> SQLiteDB
    SettingStore --> StoreJSON
```

Sources: [src-tauri/src/main.rs:1-82](), [src/stores/article.ts:29-35](), [src/stores/setting.ts:32-100]()

## Plugin System Integration

The application initializes a suite of Tauri plugins to handle system-level operations. These are configured in `src-tauri/src/main.rs` and granted permissions via capability files.

**Plugin Configuration Matrix**

| Plugin | Purpose | File Pointer |
| :--- | :--- | :--- |
| `tauri-plugin-fs` | Markdown file CRUD and workspace directory access. | [src-tauri/src/main.rs:26-26]() |
| `tauri-plugin-sql` | Persistence for structured data (Marks/Chats) using SQLite. | [src-tauri/src/main.rs:45-47]() |
| `tauri-plugin-store` | Key-value persistence for settings in `store.json`. | [src-tauri/src/main.rs:25-25]() |
| `tauri-plugin-http` | Proxy for AI API requests and remote sync (WebDAV/Git). | [src-tauri/src/main.rs:28-28]() |
| `tauri-plugin-clipboard` | Monitoring system clipboard for automatic fragment capture. | [src-tauri/Cargo.toml:53-53]() |
| `tauri-plugin-updater` | Automated software updates via the UpgradeLink service. | [src-tauri/tauri.conf.json:59-67]() |

Sources: [src-tauri/src/main.rs:20-50](), [src-tauri/Cargo.toml:21-56](), [src-tauri/tauri.conf.json:58-68]()

## Command Handler Architecture

NoteGen extends Tauri's functionality with custom Rust commands registered in the `main` function.

```mermaid
graph LR
    subgraph "Frontend Invocations"
        InvokeScreenshot["invoke('screenshot')"]
        InvokeFuzzy["invoke('fuzzy_search')"]
        InvokeWebDAV["invoke('webdav_sync')"]
        InvokeMCP["invoke('start_mcp_stdio_server')"]
    end
    
    subgraph "Rust Handlers (src-tauri/src/)"
        HandlerScreenshot["screenshot.rs::screenshot"]
        HandlerFuzzy["fuzzy_search.rs::fuzzy_search"]
        HandlerWebDAV["webdav.rs::webdav_sync"]
        HandlerMCP["mcp.rs::start_mcp_stdio_server"]
    end
    
    InvokeScreenshot --> HandlerScreenshot
    InvokeFuzzy --> HandlerFuzzy
    InvokeWebDAV --> HandlerWebDAV
    InvokeMCP --> HandlerMCP
```

**Command Registration Site**
The commands are registered using the `tauri::generate_handler!` macro in `src-tauri/src/main.rs`. This includes specialized functions for WebDAV operations, parallel fuzzy searching, and MCP server lifecycle management. [src-tauri/src/main.rs:52-68]()

Sources: [src-tauri/src/main.rs:52-68](), [src-tauri/src/screenshot.rs:1-10]()

## AI Service Integration

NoteGen supports a wide array of AI providers through a unified configuration system.

**Provider & Feature Mapping**

| Feature | Logic Location | Supported Providers |
| :--- | :--- | :--- |
| **Chat/Writing** | `useSettingStore` | OpenAI, Anthropic, Gemini, Ollama, SiliconFlow |
| **Vision (VLM)** | `primaryImageMethod` | Models with vision capabilities (e.g., GPT-4o) |
| **OCR** | `tesseract.js` | Local browser-based processing |
| **STT/TTS** | `sttModel`, `audioModel` | OpenAI Whisper, Local providers |
| **RAG** | `embeddingModel` | Vector-based retrieval for local notes |
| **Agents** | `mcp.rs` | Model Context Protocol for tool calling |

The application allows users to assign different models to specific tasks (e.g., a lightweight model for commit messages and a powerful model for chat). [src/stores/setting.ts:51-91]()

Sources: [src/stores/setting.ts:44-91](), [README.md:33-34](), [messages/en.json:220-245]()

---

# Page: Technical Architecture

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

# Page: Tauri Backend

# Tauri Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/Info.plist](src-tauri/Info.plist)
- [src-tauri/capabilities/default.json](src-tauri/capabilities/default.json)
- [src-tauri/capabilities/desktop.json](src-tauri/capabilities/desktop.json)
- [src-tauri/src/app_setup.rs](src-tauri/src/app_setup.rs)
- [src-tauri/src/backup.rs](src-tauri/src/backup.rs)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/screenshot.rs](src-tauri/src/screenshot.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/app/core/main/mark/index.tsx](src/app/core/main/mark/index.tsx)
- [src/app/core/main/mark/mark-filters.ts](src/app/core/main/mark/mark-filters.ts)
- [src/app/core/main/mark/mark-list.tsx](src/app/core/main/mark/mark-list.tsx)
- [src/app/core/main/mark/tag-manage.tsx](src/app/core/main/mark/tag-manage.tsx)
- [src/app/core/setting/dev/set-config.tsx](src/app/core/setting/dev/set-config.tsx)
- [src/app/core/setting/dev/setting-dev.tsx](src/app/core/setting/dev/setting-dev.tsx)
- [src/app/core/setting/imageMethod/vlm.tsx](src/app/core/setting/imageMethod/vlm.tsx)
- [src/app/core/setting/rag/model-setting.tsx](src/app/core/setting/rag/model-setting.tsx)
- [src/app/core/setting/rag/settings.tsx](src/app/core/setting/rag/settings.tsx)
- [src/app/core/setting/template/setting-template.tsx](src/app/core/setting/template/setting-template.tsx)
- [src/components/ui/item.tsx](src/components/ui/item.tsx)
- [src/lib/shortcut/quick-record-text.ts](src/lib/shortcut/quick-record-text.ts)
- [src/lib/shortcut/show-window.ts](src/lib/shortcut/show-window.ts)

</details>



## Purpose and Scope

This document details the Rust backend implementation of NoteGen, built on the Tauri framework. It covers the initialization process in `main.rs`, the plugin architecture, the expanded custom command system, and the capabilities-based security model.

The backend serves as a bridge between the Next.js frontend and native operating system capabilities, managing complex tasks like screen capture, fuzzy searching, and AI request orchestration.

---

## Backend Architecture Overview

The Tauri backend is structured around a plugin-based architecture with managed state for complex services. It uses a singleton-like pattern via Tauri's `.manage()` system to share state across command handlers.

### Main Entry Point and Control Flow

```mermaid
graph TB
    main["main()<br/>src-tauri/src/main.rs:27"]
    builder["tauri::Builder::default()"]
    
    subgraph "Plugin Initialization Phase"
        core_plugins["Core Plugins<br/>fs, store, sql, single_instance"]
        system_plugins["System Plugins<br/>process, os, shell, http"]
        ui_plugins["UI Plugins<br/>dialog, window_state, opener,<br/>clipboard, global_shortcut"]
        feature_plugins["Feature Plugins<br/>updater"]
    end
    
    subgraph "Service Management"
        mcp_manager["McpServerManager<br/>src-tauri/src/main.rs:36"]
        runtime_manager["RuntimeInstallManager<br/>src-tauri/src/main.rs:37"]
        ai_manager["AiRequestManager<br/>src-tauri/src/main.rs:38"]
    end
    
    subgraph "Command Registration"
        commands["invoke_handler!<br/>src-tauri/src/main.rs:57-78"]
    end
    
    subgraph "Application Lifecycle"
        setup["app_setup::setup_app<br/>src-tauri/src/main.rs:81"]
        build["tauri::generate_context!<br/>src-tauri/src/main.rs:83"]
        run["app_handle.run()<br/>src-tauri/src/main.rs:85"]
    end
    
    main --> builder
    builder --> core_plugins
    core_plugins --> mcp_manager
    mcp_manager --> runtime_manager
    runtime_manager --> ai_manager
    ai_manager --> system_plugins
    system_plugins --> ui_plugins
    ui_plugins --> feature_plugins
    feature_plugins --> commands
    commands --> setup
    setup --> build
    build --> run
    
    run --> event_handlers["Event Handlers<br/>Reopen (macOS), Exit"]
```

**Sources:** [src-tauri/src/main.rs:27-95]()

---

## Plugin System

NoteGen utilizes a specific initialization order to ensure that fundamental services (like the file system and store) are available to subsequent plugins and setup routines.

### Plugin Initialization Order

| Initialization Order | Plugin Name | Purpose | Configuration Source |
|---------------------|-------------|---------|---------------------|
| 1 | `tauri_plugin_fs` | File system access | [src-tauri/Cargo.toml:26]() |
| 2 | `tauri_plugin_store` | Key-value persistence (`store.json`) | [src-tauri/Cargo.toml:25]() |
| 3 | `tauri_plugin_sql` | SQLite database access | [src-tauri/Cargo.toml:45-48]() |
| 4 | `tauri_plugin_single_instance` | Prevents multiple app instances | [src-tauri/Cargo.toml:30]() |
| 5 | `tauri_plugin_process` | Process management (Desktop) | [src-tauri/Cargo.toml:56]() |
| 6 | `tauri_plugin_os` | OS metadata access | [src-tauri/Cargo.toml:29]() |
| 7 | `tauri_plugin_shell` | Shell command execution | [src-tauri/Cargo.toml:22]() |
| 8 | `tauri_plugin_http` | HTTP client with unsafe headers support | [src-tauri/Cargo.toml:28]() |
| 9 | `tauri_plugin_dialog` | Native file/folder dialogs | [src-tauri/Cargo.toml:27]() |
| 10 | `tauri_plugin_window_state` | Window size/position persistence | [src-tauri/Cargo.toml:52]() |
| 11 | `tauri_plugin_opener` | Open files with system defaults | [src-tauri/Cargo.toml:41]() |
| 12 | `tauri_plugin_clipboard` | Native clipboard access | [src-tauri/Cargo.toml:53]() |
| 13 | `tauri_plugin_global_shortcut` | Global hotkey registration | [src-tauri/Cargo.toml:50]() |
| 14 | `tauri_plugin_updater` | Automatic app updates | [src-tauri/Cargo.toml:51]() |

**Sources:** [src-tauri/src/main.rs:30-54](), [src-tauri/Cargo.toml:20-60]()

---

## Custom Command Modules

The backend implements domain-specific functionality across several Rust modules, registered via `tauri::generate_handler!`.

### Command Module Architecture

```mermaid
graph TB
    subgraph "Custom Modules<br/>src-tauri/src/"
        screenshot_mod["screenshot.rs<br/>screenshot()"]
        fuzzy_mod["fuzzy_search.rs<br/>fuzzy_search()<br/>fuzzy_search_parallel()"]
        backup_mod["backup.rs<br/>export_app_data()<br/>import_app_data()"]
        mcp_mod["mcp.rs<br/>start_mcp_stdio_server()<br/>send_mcp_message()"]
        ai_mod["ai.rs<br/>ai_chat_completion_stream()<br/>ai_json_request()"]
        device_mod["device.rs<br/>get_device_id()"]
    end
    
    subgraph "Support Modules"
        window_mod["window.rs<br/>handle_macos_reopen()"]
        app_setup_mod["app_setup.rs<br/>setup_app()"]
    end
    
    invoke_handler["invoke_handler!<br/>src-tauri/src/main.rs:57-78"]
    
    screenshot_mod --> invoke_handler
    fuzzy_mod --> invoke_handler
    backup_mod --> invoke_handler
    mcp_mod --> invoke_handler
    ai_mod --> invoke_handler
    device_mod --> invoke_handler
    
    window_mod -.->|lifecycle| app_setup_mod
```

**Sources:** [src-tauri/src/main.rs:4-25](), [src-tauri/src/main.rs:57-78]()

### Key Module Details

#### AI Module
The AI module handles complex network requests to AI providers, including streaming completions and multipart uploads for vision models.
- **Commands**: `ai_json_request`, `ai_binary_request`, `ai_multipart_request`, `ai_chat_completion_stream`, `cancel_ai_request`.
- **Managed State**: `AiRequestManager` tracks active requests to allow cancellation.

**Sources:** [src-tauri/src/main.rs:25](), [src-tauri/src/main.rs:38](), [src-tauri/src/main.rs:73-77]()

#### Screenshot Module
Uses the `xcap` crate to capture window-specific images. It filters out system windows (like "Dock" or "Menu Bar") and saves temporary files to the AppData directory.
- **Commands**: `screenshot`.
- **Functionality**: `cleanup_temp_screenshot_dir` is called on app exit and before new captures to manage disk space.

**Sources:** [src-tauri/src/screenshot.rs:44-109](), [src-tauri/src/main.rs:91]()

#### MCP (Model Context Protocol) Module
Manages external MCP servers that provide tools to AI agents.
- **Commands**: `start_mcp_stdio_server`, `stop_mcp_server`, `send_mcp_message`.
- **Runtime Management**: `install_mcp_runtime`, `inspect_mcp_runtime` (handled in `mcp_runtime.rs`).

**Sources:** [src-tauri/src/main.rs:22-23](), [src-tauri/src/main.rs:36-37](), [src-tauri/src/main.rs:66-71]()

---

## Capabilities System

Tauri 2.0 permissions are defined in the `capabilities` directory. These JSON files explicitly grant access to core and plugin features.

### Permission Granularity

| Capability File | Scope | Key Permissions |
|-----------------|-------|-----------------|
| `default.json` | Main Window | `fs:default`, `sql:default`, `http:allow-fetch` (all URLs), `shell:allow-execute` (bash, python) |
| `desktop.json` | Desktop Platforms | `global-shortcut:*`, `window-state:default`, `clipboard:read-all`, `updater:default` |

#### File System Scopes
The `default.json` capability grants broad access to the file system, specifically targeting the `$APPDATA` directory for application data and `**` for user workspace management.

**Sources:** [src-tauri/capabilities/default.json:23-78](), [src-tauri/capabilities/desktop.json:11-31]()

---

## Application Configuration

### tauri.conf.json
This file defines the build environment and security policies.

- **Security**: Disables CSP (`"csp": null`) to support dynamic markdown rendering and enables the `assetProtocol` for loading local media files. [src-tauri/tauri.conf.json:15-20]()
- **Window**: The main window is configured with `titleBarStyle: Overlay` and `dragDropEnabled: false`. [src-tauri/tauri.conf.json:22-31]()
- **Updater**: Configured with a public key and two endpoints (UpgradeLink and GitHub). [src-tauri/tauri.conf.json:58-67]()

### App Setup (`app_setup.rs`)
The `setup_app` function handles final initialization before the window is shown.
- **Windows Specific**: Explicitly disables decorations and sets the window title. [src-tauri/src/app_setup.rs:14-20]()
- **Event Listeners**: Calls `window::setup_window_events`. [src-tauri/src/app_setup.rs:23]()
- **System Tray**: Initializes the tray icon via `create_tray`. [src-tauri/src/app_setup.rs:26]()

**Sources:** [src-tauri/src/app_setup.rs:8-29](), [src-tauri/tauri.conf.json:1-69]()

---

## Summary Table of Backend Commands

| Command | Module | Purpose |
|---------|--------|---------|
| `screenshot` | `screenshot.rs` | Capture active windows |
| `fuzzy_search_parallel` | `fuzzy_search.rs` | Multi-threaded content search |
| `rank_keywords` | `keywords.rs` | TextRank keyword extraction |
| `ai_chat_completion_stream` | `ai.rs` | Streaming AI dialogue |
| `start_mcp_stdio_server` | `mcp.rs` | Launch tool-providing servers |
| `get_device_id` | `device.rs` | Unique hardware identification |

**Sources:** [src-tauri/src/main.rs:57-78]()

---

# Page: Frontend Structure

# Frontend Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.json](.eslintrc.json)
- [components.json](components.json)
- [next.config.ts](next.config.ts)
- [postcss.config.mjs](postcss.config.mjs)
- [src/app/core/layout.tsx](src/app/core/layout.tsx)
- [src/app/core/main/editor/markdown/search-navigation.ts](src/app/core/main/editor/markdown/search-navigation.ts)
- [src/app/core/main/page.tsx](src/app/core/main/page.tsx)
- [src/app/globals.css](src/app/globals.css)
- [src/app/layout.tsx](src/app/layout.tsx)
- [src/app/page.tsx](src/app/page.tsx)
- [src/components/app-sidebar.tsx](src/components/app-sidebar.tsx)
- [src/components/search-dialog.tsx](src/components/search-dialog.tsx)
- [src/components/title-bar.tsx](src/components/title-bar.tsx)
- [src/components/ui/dialog.tsx](src/components/ui/dialog.tsx)
- [src/stores/sidebar.ts](src/stores/sidebar.ts)
- [tsconfig.json](tsconfig.json)

</details>



This page documents the Next.js frontend architecture of NoteGen, including its routing structure, layout components, and navigation system. For information about state management implementation, see [State Management](#2.3).

## Overview

NoteGen's frontend is built with Next.js using client-side rendering and static export for Tauri integration. The architecture implements a hierarchical component system with specialized styling, internationalization, and mobile optimization. All components are client-side (`'use client'`) to maintain compatibility with Tauri's webview environment.

### Frontend Architecture

```mermaid
graph TD
    subgraph "Next.js Application Structure"
        RootLayout["RootLayout"] --> NextIntlProvider["NextIntlProvider"]
        NextIntlProvider --> CoreLayout["Core Layout (/core/layout.tsx)"]
        
        subgraph "Core Module Routes"
            CoreLayout --> MainCombinedPage["/core/main (Unified Editor/Chat)"]
            CoreLayout --> SearchDialog["SearchDialog (Global)"]
            CoreLayout --> ImagePage["/core/image"]
            CoreLayout --> SettingPage["/core/setting"]
        end
        
        subgraph "Layout Components"
            CoreLayout --> TitleBar["TitleBar (Custom Window Controls)"]
            CoreLayout --> AppSidebar["AppSidebar (Navigation)"]
            MainCombinedPage --> ResizablePanelGroup["ResizablePanelGroup"]
        end
        
        subgraph "Provider Stack"
            CoreLayout --> ThemeProvider["ThemeProvider"]
            CoreLayout --> TextSizeProvider["TextSizeProvider"]
            CoreLayout --> TooltipProvider["TooltipProvider"]
        end
    end
```

Sources: [src/app/layout.tsx:11-57](), [src/app/core/layout.tsx:30-185](), [src/app/core/main/page.tsx:237-260]()

## Routing System

NoteGen uses Next.js's file-based routing structure within the `src/app` directory. The application implements client-side navigation between different functional modules.

```mermaid
graph TD
    subgraph "Route Structure"
        A["/"] --> B["Redirect to current page"]
        C["/core/*"] --> D["/core/main (Unified Workspace)"]
        C --> F["/core/search (via SearchDialog)"]
        C --> G["/core/image (Gallery)"]
        C --> H["/core/setting (Settings)"]
        
        subgraph "Mobile Routes"
            M["/mobile/*"] --> M1["/mobile/chat"]
            M --> M2["/mobile/mark"]
        end
    end
```

Sources: [src/app/page.tsx:7-38](), [src/app/core/layout.tsx:47-57]()

### Navigation and Redirection Logic

The application's root route (`/`) redirects users based on their device type and last active page, which is stored in Tauri's `store.json` [src/app/page.tsx:9-34]().

- **Legacy Path Redirection**: Old paths like `/core/article` and `/core/record` are automatically redirected to the unified `/core/main` workspace [src/app/core/layout.tsx:47-57]().
- **Mobile Routing**: If the device is detected as mobile, users are redirected to `/mobile/chat` [src/app/page.tsx:13-19]().

## Layout Structure

NoteGen implements a hierarchical layout system to maintain consistent UI across the application.

### Root Layout

The `RootLayout` component in `src/app/layout.tsx` provides the foundational HTML structure with mobile optimization and compatibility fixes.

- **Mobile Optimization**: Includes viewport meta tags with `user-scalable=no` and PWA support [src/app/layout.tsx:25-32]().
- **Compatibility Fixes**: Implements a global `isSpace` function to resolve `markdown-it` issues with Next.js Turbopack [src/app/layout.tsx:35-43]().

### Core Layout

The core layout (`src/app/core/layout.tsx`) initializes application-wide services and provides the global UI framework:

- **Initialization Pipeline**: Orchestrates the startup of databases, settings, shortcuts, vector DB, and MCP (Model Context Protocol) services [src/app/core/layout.tsx:62-83]().
- **UI Customization**: Applies `uiScale` and `customThemeColors` dynamically to the document root [src/app/core/layout.tsx:96-105]().
- **Global Event Listeners**: Manages global keyboard shortcuts, such as `Cmd/Ctrl+F` for search and blocking default `Backspace` navigation [src/app/core/layout.tsx:121-161]().

Sources: [src/app/core/layout.tsx:30-185]()

## Navigation Components

### TitleBar Component

The `TitleBar` serves as the primary toolbar and window control center for desktop platforms [src/components/title-bar.tsx:51-179]().

- **Platform-Specific UI**: Adjusts padding for macOS "traffic lights" and provides custom minimize/maximize/close buttons for Windows/Linux [src/components/title-bar.tsx:138-177]().
- **Record Toolbar**: Contains a draggable set of tools (`ControlText`, `ControlRecording`, `ControlScan`, etc.) for quick mark creation [src/components/title-bar.tsx:190-230]().
- **Workspace Toggles**: Provides buttons to toggle the visibility of the left sidebar, center editor, and right chat panel [src/components/title-bar.tsx:56-75]().

### AppSidebar Component

The `AppSidebar` handles primary module navigation and persistent state:

- **Navigation Items**: Dynamically builds the menu, including optional items like "GitHub Image Hosting" if configured [src/components/app-sidebar.tsx:45-56]().
- **Persistence**: Updates the `currentPage` in the Tauri `Store` whenever a menu item is clicked [src/components/app-sidebar.tsx:67-69]().

Sources: [src/components/app-sidebar.tsx:26-140]()

## Workspace Layout (/core/main)

The unified workspace uses a resizable three-panel system implemented via `react-resizable-panels`.

```mermaid
graph LR
    subgraph "ResizablePanelGroup"
        Left["LeftSidebar (Files/Notes)"] --- Handle1["Handle"]
        Handle1 --- Center["EditorLayout (Markdown)"]
        Center --- Handle2["Handle"]
        Handle2 --- Right["Chat (AI Dialogue)"]
    end
```

- **Panel Management**: The `useSidebarStore` manages the visibility of each panel. The layout logic prevents users from closing all panels, ensuring at least one remains visible [src/stores/sidebar.ts:68-137]().
- **Layout Persistence**: Current panel sizes are saved to `localStorage` using keys like `react-resizable-panels:main-layout:left-center-right` [src/app/core/main/page.tsx:151-155]().

Sources: [src/app/core/main/page.tsx:58-235](), [src/stores/sidebar.ts:40-170]()

## Search System

The search functionality is implemented as a global `SearchDialog` accessible via `Cmd/Ctrl+F` or the TitleBar [src/components/search-dialog.tsx:56-68]().

- **Search Scope**: Aggregates data from `allArticle` (markdown files) and `allMarks` (captured records/tags) [src/components/search-dialog.tsx:142-171]().
- **Implementation**: Uses a debounced fuzzy search utility with hit highlighting [src/components/search-dialog.tsx:78-111, 211-214]().

Sources: [src/components/search-dialog.tsx:135-208]()

## Styling and Theming

NoteGen uses Tailwind CSS with the `@theme inline` directive (Tailwind v4 style) for performance and flexibility.

- **Theme Variables**: Defines HSL variables for `background`, `foreground`, `primary`, and `sidebar` components for both light and dark modes [src/app/globals.css:114-201]().
- **Custom Animations**: Includes animations for UI interactions, such as `accordion-down`, `iconBounce`, and `recordSearchBreathe` [src/app/globals.css:42-106]().
- **Dynamic Theming**: Custom primary colors can be applied at runtime via `applyThemeColors` [src/app/core/layout.tsx:103-105]().

Sources: [src/app/globals.css:12-211]()

## Configuration

### Next.js Config

The `next.config.ts` is optimized for Tauri's static environment:

| Option | Value | Purpose |
| :--- | :--- | :--- |
| `output` | `"export"` | Enables static HTML/JS/CSS generation [next.config.ts:11]() |
| `images.unoptimized` | `true` | Required for static export as there is no Next.js image server [next.config.ts:13]() |
| `reactStrictMode` | `false` | Often disabled in Tauri to prevent double-initialization of native plugins [next.config.ts:19]() |
| `webpack.warningsFilter` | `flushSync` | Filters known warnings from the Tiptap editor [next.config.ts:22-31]() |

Sources: [next.config.ts:9-34]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [messages/en.json](messages/en.json)
- [messages/ja.json](messages/ja.json)
- [messages/pt-BR.json](messages/pt-BR.json)
- [messages/zh-TW.json](messages/zh-TW.json)
- [messages/zh.json](messages/zh.json)
- [next.config.ts](next.config.ts)
- [src-tauri/gen/android/app/src/main/AndroidManifest.xml](src-tauri/gen/android/app/src/main/AndroidManifest.xml)
- [src/app/core/main/page.tsx](src/app/core/main/page.tsx)
- [src/app/layout.tsx](src/app/layout.tsx)
- [src/app/page.tsx](src/app/page.tsx)
- [src/components/app-sidebar.tsx](src/components/app-sidebar.tsx)
- [src/components/title-bar-toolbars/sync-toggle.tsx](src/components/title-bar-toolbars/sync-toggle.tsx)
- [src/components/title-bar.tsx](src/components/title-bar.tsx)
- [src/db/chats.ts](src/db/chats.ts)
- [src/db/marks.ts](src/db/marks.ts)
- [src/stores/article.ts](src/stores/article.ts)
- [src/stores/chat.ts](src/stores/chat.ts)
- [src/stores/mark.ts](src/stores/mark.ts)
- [src/stores/recording.ts](src/stores/recording.ts)
- [src/stores/setting.ts](src/stores/setting.ts)
- [src/stores/sidebar.ts](src/stores/sidebar.ts)
- [src/stores/tag.ts](src/stores/tag.ts)

</details>



The NoteGen application uses **Zustand** as its primary state management solution, implementing a domain-driven store architecture where each store manages a specific feature area. State is persisted across application restarts through a combination of JSON files and SQLite databases, with stores serving as the single source of truth for UI components.

This page documents the store architecture, persistence mechanisms, and state flow patterns.

## Store Architecture Overview

The application organizes state into several primary Zustand stores, each responsible for a distinct domain:

```mermaid
graph TB
    subgraph "Store Layer (Zustand)"
        ArticleStore["useArticleStore<br/>(src/stores/article.ts)"]
        MarkStore["useMarkStore<br/>(src/stores/mark.ts)"]
        ChatStore["useChatStore<br/>(src/stores/chat.ts)"]
        SettingStore["useSettingStore<br/>(src/stores/setting.ts)"]
        SidebarStore["useSidebarStore<br/>(src/stores/sidebar.ts)"]
    end
    
    subgraph "Persistence Layer"
        StoreJSON["store.json<br/>(Tauri Plugin Store)"]
        SQLiteDB["SQLite Database<br/>(chats, marks, tags)"]
        FileSystem["File System<br/>(Markdown Files)"]
    end
    
    subgraph "Components"
        FileManager["File Manager"]
        Editor["Markdown Editor"]
        ChatUI["Chat Interface"]
        RecordUI["Record Interface"]
        SettingsUI["Settings Panel"]
    end
    
    ArticleStore --> StoreJSON
    ArticleStore --> FileSystem
    MarkStore --> SQLiteDB
    ChatStore --> SQLiteDB
    SettingStore --> StoreJSON
    
    FileManager --> ArticleStore
    Editor --> ArticleStore
    ChatUI --> ChatStore
    ChatUI --> MarkStore
    RecordUI --> MarkStore
    SettingsUI --> SettingStore
```

**Sources:** [src/stores/article.ts:21-35](), [src/stores/setting.ts:1-32](), [src/stores/chat.ts:1-123](), [src/stores/mark.ts:1-127]()

## Article Store

The `useArticleStore` manages all file tree navigation, document editing, and multi-file tab management for the writing module.

### State Structure

| State Property | Type | Purpose |
|---------------|------|---------|
| `fileTree` | `DirTree[]` | Hierarchical file/folder structure [src/stores/article.ts:40-51]() |
| `activeFilePath` | `string` | Currently selected file path [src/stores/article.ts:194-195]() |
| `openTabs` | `Array<{id, path, name}>` | Tracks multiple open documents [src/stores/article.ts:202-207]() |
| `editorViewStates` | `Record<string, EditorViewState>` | Stores scroll position and selection per file [src/stores/article.ts:208-212]() |
| `sortType` | `SortType` | Sorting method: name, created, modified [src/stores/article.ts:37]() |
| `loading` | `boolean` | Global loading state for file operations [src/stores/article.ts:191-192]() |

**Sources:** [src/stores/article.ts:37-216]()

### Key Operations

The store manages the tree structure in-memory and provides methods to synchronize with the disk.

*   **Tree Manipulation:** Functions like `insertNodeIntoTree` [src/stores/article.ts:107-134](), `removeNodeFromTree` [src/stores/article.ts:136-159](), and `attachNodeToTree` [src/stores/article.ts:161-188]() allow the UI to reflect file system changes instantly.
*   **Persistence:** The store uses a singleton `Store` instance from `@tauri-apps/plugin-store` to save UI-related state like `activeFilePath` to `store.json` [src/stores/article.ts:29-35]().

## Setting Store

The `useSettingStore` centralizes all application configuration, including AI models, sync providers, and UI preferences.

### Configuration Categories

```mermaid
graph TB
    subgraph "AI Models (useSettingStore)"
        aiModelList["aiModelList: AiConfig[]"]
        primaryModel["primaryModel"]
        embeddingModel["embeddingModel"]
        completionModel["completionModel"]
        sttModel["sttModel"]
    end
    
    subgraph "Sync Providers"
        primaryBackupMethod["primaryBackupMethod"]
        githubConfig["GitHub Settings"]
        giteeConfig["Gitee Settings"]
        gitlabConfig["GitLab Settings"]
    end
    
    subgraph "UI Scaling"
        uiScale["uiScale"]
        contentTextScale["contentTextScale"]
        recordTextSize["recordTextSize"]
    end
    
    subgraph "Persistence"
        StoreFile["store.json"]
    end
    
    aiModelList --> StoreFile
    primaryBackupMethod --> StoreFile
    uiScale --> StoreFile
```

**Sources:** [src/stores/setting.ts:32-235]()

### Model Configuration

The store maintains specific model assignments for different AI features:
*   `primaryModel`: Default chat model [src/stores/setting.ts:51-52]().
*   `completionModel`: Used for inline editor completions [src/stores/setting.ts:57-58]().
*   `embeddingModel`: Used for RAG/Knowledge base vectorization [src/stores/setting.ts:66-67]().
*   `sttModel` / `audioModel`: Used for speech-to-text and audio processing [src/stores/setting.ts:75-79]().

## Chat Store

The `useChatStore` manages conversation history, AI interaction state, and the new multi-conversation management system.

### Conversation Management

NoteGen transitioned from a single-thread chat to a conversation-based system:
*   `conversations`: A list of `Conversation` objects from the database [src/stores/chat.ts:113]().
*   `currentConversationId`: Tracks the active chat thread [src/stores/chat.ts:112]().
*   `initConversations()`: Loads all threads from SQLite [src/stores/chat.ts:116]().
*   `switchConversation(id)`: Changes the active thread and loads its messages [src/stores/chat.ts:118]().

**Sources:** [src/stores/chat.ts:110-123]()

### Message Condensing (Context Optimization)

The store implements a "Condense" mechanism to manage AI context limits:
*   `isCondensing`: Tracks if a background task is summarizing old messages [src/stores/chat.ts:132]().
*   `maybeCondense()`: Triggered after messages are sent to check if the context length exceeds thresholds and requires summarization [src/stores/chat.ts:135-206]().

**Sources:** [src/stores/chat.ts:135-206]()

## Mark Store

The `useMarkStore` manages the recording system, including "Marks" (fragmented notes), tags, and filters.

### Filtering and View Modes

The store provides state for the complex filtering UI in the recording module:
*   `recordFilters`: Includes search text, selected types (image, text, link, etc.), and time presets (today, last 7 days) [src/stores/mark.ts:28-40]().
*   `recordViewMode`: Supports 'list', 'compact', and 'cards' layouts [src/stores/mark.ts:26]().
*   `persistRecordFilters()`: Saves filter preferences to `store.json` so they persist between sessions [src/stores/mark.ts:42-45]().

**Sources:** [src/stores/mark.ts:25-50](), [src/stores/mark.ts:107-118]()

### Multi-Select State

The store manages batch operations on marks:
*   `selectedMarkIds`: A `Set` of IDs currently selected in the UI [src/stores/mark.ts:93-97]().
*   `isMultiSelectMode`: Toggles the batch operation UI [src/stores/mark.ts:98-99]().

**Sources:** [src/stores/mark.ts:209-233]()

## State Persistence Mechanisms

The application uses three distinct layers for state persistence:

| Mechanism | Entity in Code | Data Type | Location |
|-----------|----------------|-----------|----------|
| **Key-Value Store** | `Store.load('store.json')` | UI preferences, simple settings, active paths | `AppData/store.json` |
| **Relational DB** | `getDb()` (SQLite) | Chats, Conversations, Marks, Tags | `AppData/notegen.db` |
| **File System** | `tauri-apps/plugin-fs` | Markdown content, local assets (images/audio) | `Workspace/` or `AppData/` |

**Sources:** [src/stores/article.ts:30-35](), [src/db/marks.ts:100-113](), [src/db/chats.ts:1-10]()

### Initialization Flow

On application startup, stores are hydrated in a specific sequence:

```mermaid
sequenceDiagram
    participant App as AppLayout
    participant Setting as useSettingStore
    participant Article as useArticleStore
    participant Chat as useChatStore
    participant DB as SQLite (index.ts)
    
    App->>DB: getDb() (Initialize Tables)
    App->>Setting: initSettingData()
    Setting->>Setting: Load store.json
    App->>Article: loadFileTree()
    App->>Chat: initConversations()
    Chat->>DB: SELECT * FROM conversations
```

**Sources:** [src/stores/setting.ts:33](), [src/stores/chat.ts:116](), [src/db/marks.ts:83-113]()

---

# Page: Data Persistence

# Data Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/title-bar-toolbars/sync-toggle.tsx](src/components/title-bar-toolbars/sync-toggle.tsx)
- [src/db/chats.ts](src/db/chats.ts)
- [src/db/marks.ts](src/db/marks.ts)
- [src/db/notes.ts](src/db/notes.ts)
- [src/db/tags.ts](src/db/tags.ts)
- [src/db/vector.ts](src/db/vector.ts)
- [src/lib/markdown.ts](src/lib/markdown.ts)
- [src/lib/rag.ts](src/lib/rag.ts)
- [src/stores/chat.ts](src/stores/chat.ts)
- [src/stores/mark.ts](src/stores/mark.ts)
- [src/stores/tag.ts](src/stores/tag.ts)
- [src/stores/vector.ts](src/stores/vector.ts)

</details>



This document describes NoteGen's three-layer data persistence architecture: SQLite database for structured records, file system for documents and media, and key-value store for application settings.

## Architecture Overview

NoteGen implements a three-tier data persistence strategy, each optimized for different types of data:

```mermaid
graph TB
    subgraph "Application Layer (Code Entities)"
        ArticleStore["useArticleStore (src/stores/article.ts)"]
        MarkStore["useMarkStore (src/stores/mark.ts)"]
        ChatStore["useChatStore (src/stores/chat.ts)"]
        SettingStore["useSettingStore (src/stores/setting.ts)"]
        VectorStore["useVectorStore (src/stores/vector.ts)"]
    end
    
    subgraph "Persistence Layer"
        SQLite["SQLite Database<br/>(tauri-plugin-sql)<br/>note-gen.db"]
        FileSystem["File System<br/>(tauri-plugin-fs)<br/>AppData/article/"]
        StoreJSON["Key-Value Store<br/>(tauri-plugin-store)<br/>store.json"]
        VectorDB["Vector Cache<br/>(VectorCache class)"]
    end
    
    subgraph "Data Content"
        Structured["Structured Records<br/>(chats, marks, tags, notes)"]
        Documents["Markdown & Media<br/>(.md, images, recordings)"]
        Settings["App Configuration<br/>(AI keys, sync provider)"]
        Embeddings["Vector Documents<br/>(chunk_id, embedding)"]
    end
    
    ChatStore --> SQLite
    MarkStore --> SQLite
    ArticleStore --> FileSystem
    SettingStore --> StoreJSON
    VectorStore --> VectorDB
    
    SQLite --> Structured
    FileSystem --> Documents
    StoreJSON --> Settings
    VectorDB --> Embeddings
```

**Sources:** [src/stores/article.ts:1-17](), [src/stores/chat.ts:1-125](), [src/stores/mark.ts:1-129](), [src/stores/vector.ts:1-29](), [src/db/index.ts:1-10]()

---

## SQLite Database Layer

### Database Initialization

The SQLite database is managed through Tauri's SQL plugin. The database file `note-gen.db` is initialized via `getDb()` [src/db/index.ts:1-10](). Each module provides an initialization function to ensure table existence and handle schema migrations.

| Init Function | Table | Purpose |
| :--- | :--- | :--- |
| `initChatsDb()` | `chats` | AI conversation history and RAG sources [src/db/chats.ts:30-48]() |
| `initMarksDb()` | `marks` | Knowledge fragments (text, images, audio) [src/db/marks.ts:83-113]() |
| `initTagsDb()` | `tags` | Organizational categories and sort order [src/db/tags.ts:14-24]() |
| `initNotesDb()` | `notes` | Legacy or specific note records [src/db/notes.ts:14-30]() |
| `initVectorDb()` | `vector_documents` | Chunked text and JSON-stringified vectors [src/db/vector.ts:125-146]() |

**Sources:** [src/db/chats.ts:30-160](), [src/db/marks.ts:83-113](), [src/db/tags.ts:14-51](), [src/db/vector.ts:125-146]()

### Database Schema (ERD)

```mermaid
erDiagram
    tags ||--o{ marks : "tagId"
    tags ||--o{ chats : "tagId"
    conversations ||--o{ chats : "conversationId"
    
    tags {
        integer id PK
        text name
        boolean isLocked
        integer sortOrder
    }
    
    marks {
        integer id PK
        integer tagId FK
        text type "scan|text|image|link|file|recording"
        text content
        text url
        integer createdAt
        integer deleted "0|1"
    }
    
    chats {
        integer id PK
        integer conversationId FK
        text role "user|system"
        text type "chat|note|condensed"
        text content
        text ragSources "JSON array"
        text thinking "AI reasoning"
        text condensedContent "Summary"
    }

    vector_documents {
        integer id PK
        text filename
        integer chunk_id
        text content
        text embedding "JSON string"
    }
```

**Sources:** [src/db/marks.ts:6-15](), [src/db/chats.ts:8-27](), [src/db/tags.ts:4-11](), [src/db/vector.ts:4-11]()

---

## File System Layer

### Directory Structure

NoteGen uses the application data directory (`BaseDirectory.AppData`) for storing unstructured media and the document workspace.

*   **`article/`**: Root for the Markdown workspace [src/db/notes.ts:15-18]().
*   **`image/`**: Stores standard image assets [src/db/marks.ts:88-91]().
*   **`screenshot/`**: Stores OCR scans and captured screen fragments [src/db/marks.ts:84-87]().
*   **`recordings/`**: Stores audio files from the recording module [src/db/marks.ts:92-95]().

### Local Asset Resolution

The system maps database `url` fields to local file system paths using `getMarkLocalAssetPath` [src/db/marks.ts:34-55]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        MarkObject["Mark Object (src/db/marks.ts)"]
        Resolver["getMarkLocalAssetPath()"]
    end
    
    subgraph "Natural Language Space"
        TypeScan["'scan' Type"] --> PathScan["screenshot/filename.png"]
        TypeImg["'image' Type"] --> PathImg["image/filename.png"]
        TypeRec["'recording' Type"] --> PathRec["recordings/audio.webm"]
    end
    
    MarkObject --> Resolver
    Resolver --> TypeScan
    Resolver --> TypeImg
    Resolver --> TypeRec
```

**Sources:** [src/db/marks.ts:34-55](), [src/db/marks.ts:83-99]()

---

## Key-Value Store (Settings)

Application state and user preferences are persisted in `store.json` via the `tauri-plugin-store`.

### Key Persisted States

| Store Key | Purpose | Implementation Site |
| :--- | :--- | :--- |
| `currentTagId` | Remembers the last active tag | [src/stores/tag.ts:41-43]() |
| `recordFilters` | Persists search/filter state in the Mark module | [src/stores/mark.ts:42-45]() |
| `recordViewMode` | Saves user preference for list/card view | [src/stores/mark.ts:47-50]() |
| `isRagEnabled` | Toggles RAG functionality | [src/stores/vector.ts:75-76]() |
| `primaryBackupMethod` | Current sync provider (GitHub, S3, etc.) | [src/stores/tag.ts:89]() |

**Sources:** [src/stores/mark.ts:42-50](), [src/stores/tag.ts:41-43](), [src/stores/vector.ts:45-47]()

---

## RAG and Vector Persistence

The Vector Database is a hybrid system combining SQLite for persistent storage and an in-memory `VectorCache` for high-performance similarity search.

### Vector Data Flow

```mermaid
sequenceDiagram
    participant VS as useVectorStore (src/stores/vector.ts)
    participant RAG as RAG Lib (src/lib/rag.ts)
    participant VDB as Vector DB (src/db/vector.ts)
    participant Cache as VectorCache (In-Memory)

    VS->>RAG: processAllMarkdownFiles()
    RAG->>RAG: chunkText()
    RAG->>VDB: upsertVectorDocument()
    VDB->>VDB: INSERT INTO vector_documents
    VDB->>Cache: add(document)
    
    Note over VS, Cache: Similarity Search
    VS->>VDB: getSimilarDocuments(queryEmbedding)
    VDB->>Cache: getAll()
    Cache-->>VDB: cached vectors
    VDB->>VDB: cosineSimilarity()
    VDB-->>VS: Ranked results
```

### Vector Cache Implementation
The `VectorCache` class [src/db/vector.ts:23-119]() manages a `Map<number, CachedVector>` to avoid expensive JSON parsing of embedding strings during query time. It invalidates every 5 minutes or when the cache is empty [src/db/vector.ts:116-118]().

**Sources:** [src/db/vector.ts:23-119](), [src/db/vector.ts:148-163](), [src/db/vector.ts:192-225](), [src/lib/rag.ts:96-175]()

---

## Data Synchronization

NoteGen supports multi-platform synchronization for database records (Tags, Marks, Chats) by serializing them to JSON files in a `.data/` directory on remote providers.

### Sync Providers
The system supports:
*   **Git-based**: GitHub, Gitee, GitLab, Gitea [src/stores/tag.ts:95-161]()
*   **Storage-based**: S3, WebDAV [src/stores/tag.ts:162-185]()

### Sync Logic
1.  **Upload**: Fetches all records from SQLite, converts to JSON, and pushes to remote [src/stores/tag.ts:83-192]().
2.  **Download**: Fetches JSON from remote, clears local SQLite tables, and performs batch insertion [src/stores/tag.ts:193-240]().

**Sources:** [src/stores/tag.ts:83-240](), [src/db/chats.ts:216-232](), [src/db/marks.ts:185-198]()

---

# Page: Core Modules

# Core Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/screenshot.rs](src-tauri/src/screenshot.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/app/core/layout.tsx](src/app/core/layout.tsx)
- [src/app/core/main/editor/markdown/search-navigation.ts](src/app/core/main/editor/markdown/search-navigation.ts)
- [src/app/globals.css](src/app/globals.css)
- [src/components/search-dialog.tsx](src/components/search-dialog.tsx)
- [src/components/ui/dialog.tsx](src/components/ui/dialog.tsx)

</details>



This document provides a high-level overview of the primary functional modules within NoteGen. These modules are organized around a three-part workflow: capturing fragmented thoughts (**Recording**), refining them into structured documents (**Writing**), and interacting with them via **AI Dialogue**.

For details on the technical implementation of the Rust backend, see [Tauri Backend](#2.1). For state management details, see [State Management](#2.3).

## Module Overview

NoteGen is structured into two primary feature spaces and several supporting systems. The application redirects users to the most relevant entry point upon startup.

**Primary Core Modules:**
1.  **Recording Module** (`/core/record`): A conversational interface for rapid capture and organization of fragmented knowledge ("Marks").
2.  **Writing Module** (`/core/article`): A file-based Markdown workspace for structured document editing and synchronization.

**Supporting Systems:**
3.  **Search System**: A unified search interface for both database-stored marks and file-system-stored articles.
4.  **Image Management**: A centralized gallery and hosting system for managing media assets.

### Core Workflow: Capture to Composition

The application bridges the gap between messy capture and structured output through the interaction of these modules.

| Stage | Module | Code Entity / Store | Data Type |
| :--- | :--- | :--- | :--- |
| **Capture** | Recording | `useMarkStore`, `useChatStore` | SQLite Records (Marks) |
| **Organize** | Recording (Gen Mode) | `MarkGen`, `useTagStore` | Tagged Collections |
| **Refine** | Writing | `useArticleStore`, `MdEditor` | Markdown Files (.md) |
| **Sync** | Writing | `git` integration in Store | Remote Repositories |

Sources: [README.md:47-56](), [src/app/core/layout.tsx:47-57]()

## Core Module Architecture

The following diagram illustrates how the frontend components associate with specific stores and backend capabilities.

```mermaid
graph TD
    subgraph "Frontend [Next.js / src/app/core/]"
        direction TB
        subgraph "Recording_Space [record/]"
            ChatInput["ChatInput [chat-input.tsx]"]
            MarkGen["MarkGen [mark-gen.tsx]"]
            ClipMon["ClipboardMonitor [clipboard-monitor.tsx]"]
        end

        subgraph "Writing_Space [article/]"
            MdEditor["MdEditor [md-editor.tsx]"]
            FileManager["FileManager [file-manager.tsx]"]
        end
        
        SearchDialog["SearchDialog [search-dialog.tsx]"]
    end

    subgraph "State_Layer [src/stores/]"
        MarkStore["useMarkStore"]
        ChatStore["useChatStore"]
        ArticleStore["useArticleStore"]
    end

    subgraph "Data_Layer"
        SQLite["SQLite DB [tauri-plugin-sql]"]
        FS["Local File System [tauri-plugin-fs]"]
        VectorDB["Vector DB [useVectorStore]"]
    end

    ChatInput --> ChatStore
    MarkGen --> MarkStore
    ClipMon --> MarkStore
    MdEditor --> ArticleStore
    FileManager --> ArticleStore
    
    ChatStore --> SQLite
    MarkStore --> SQLite
    ArticleStore --> FS
    SearchDialog --> ArticleStore
    SearchDialog --> MarkStore
    ChatStore -.-> VectorDB
```

Sources: [src/app/core/layout.tsx:62-85](), [src-tauri/src/lib.rs:17-27](), [src/components/search-dialog.tsx:63-66]()

---

## Recording Module

The **Recording Module** is designed for high-velocity information capture. It uses a "Mark" system to store fragmented text, images, and links without requiring immediate organization into files.

*   **Chat Interface**: Provides AI-powered dialogue where messages can be converted into persistent marks.
*   **Mark System**: Captures content from the clipboard, manual input, or AI processing (OCR/STT).
*   **Tag Management**: Organizes marks into hierarchical categories using a SQLite backend.
*   **Input Modes**: Supports standard Chat, Translation, and "Gen" (Organization) modes.

For details, see [Recording Module](#3.1).

Sources: [src/app/core/record/chat/chat-input.tsx:29-271](), [src/app/core/record/chat/input-mode-select.tsx:12-58]()

---

## Writing Module

The **Writing Module** is a full-featured Markdown workspace. Unlike the database-centric Recording module, this module operates directly on the local file system.

*   **File Management**: A recursive file tree supporting standard CRUD operations and Git-based synchronization.
*   **Markdown Editor**: Powered by Vditor, providing WYSIWYG editing, math formulas, and flowcharts.
*   **AI Extensions**: Context-aware tools integrated into the editor toolbar for polishing, continuing, or translating text.
*   **Synchronization**: Automated backup and versioning via GitHub, Gitee, or GitLab.

For details, see [Writing Module](#3.2).

Sources: [src/app/core/article/md-editor.tsx:27-469](), [src/stores/article.ts:219-399]()

---

## Supporting Systems

### Image Management
Centralizes media handling across the app. It supports local path resolution for Markdown files and integrates with image hosting services (e.g., GitHub, PicGo) to ensure notes remain portable.
For details, see [Image Management](#3.3).

Sources: [src/app/core/layout.tsx:36-36]()

### Search System
A unified search interface implemented using a combination of the Rust backend's parallel processing and frontend fuzzy matching. It allows users to search across both the SQLite database (marks) and the local file system (articles) simultaneously.

```mermaid
sequenceDiagram
    participant UI as SearchDialog
    participant RS as Rust Backend (Fuzzy Search)
    participant DB as SQLite (Marks)
    participant FS as File System (Articles)

    UI->>DB: Fetch allMarks
    UI->>FS: Fetch allArticle
    UI->>RS: Perform Fuzzy Match (Search Query)
    RS-->>UI: Return Ranked Results
    UI->>UI: Highlight Matches
```

For details, see [Search System](#3.4).

Sources: [src/components/search-dialog.tsx:135-208](), [src-tauri/Cargo.toml:33-33]()

---

## Module Interactions

The modules are bridged by the `RootLayout` which manages global shortcuts and initialization.

| Action | Source Module | Target Module | Mechanism |
| :--- | :--- | :--- | :--- |
| **Convert Mark** | Recording | Writing | `MarkGen` creates `.md` file in Article workspace |
| **Reference File** | Writing | Recording | `FileLink` provides file context to AI Chat |
| **Search Global** | Any | Search | `Cmd/Ctrl + F` triggers `SearchDialog` |
| **Quick Record** | Global | Recording | Global shortcut captures to `useMarkStore` |

Sources: [src/app/core/layout.tsx:121-142](), [src/app/core/layout.tsx:75-76]()

---

# Page: Recording Module

# Recording Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/app_setup.rs](src-tauri/src/app_setup.rs)
- [src/app/core/main/mark/image-gallery.tsx](src/app/core/main/mark/image-gallery.tsx)
- [src/app/core/main/mark/index.tsx](src/app/core/main/mark/index.tsx)
- [src/app/core/main/mark/mark-filters.ts](src/app/core/main/mark/mark-filters.ts)
- [src/app/core/main/mark/mark-item.tsx](src/app/core/main/mark/mark-item.tsx)
- [src/app/core/main/mark/mark-list.tsx](src/app/core/main/mark/mark-list.tsx)
- [src/app/core/main/mark/mark-open-path.ts](src/app/core/main/mark/mark-open-path.ts)
- [src/app/core/main/mark/tag-manage.tsx](src/app/core/main/mark/tag-manage.tsx)
- [src/components/title-bar-toolbars/sync-toggle.tsx](src/components/title-bar-toolbars/sync-toggle.tsx)
- [src/db/marks.ts](src/db/marks.ts)
- [src/stores/mark.ts](src/stores/mark.ts)
- [src/stores/tag.ts](src/stores/tag.ts)

</details>



## Purpose and Scope

The Recording Module implements a mark-based system for capturing fragmented knowledge without immediate organization requirements. Users create "marks" — lightweight records of text, images, screenshots, audio, links, and files — that are automatically processed by AI and organized into tags. The system emphasizes rapid capture over structured organization, with AI handling content extraction and description generation.

This page provides an overview of the mark recording system, tag organization, and processing workflows. For detailed subsystems, see:
- [Chat Interface](#3.1.1) — Detailed documentation of the chat system, including message input/output, streaming responses, context management, and agent mode
- [Mark System](#3.1.2) — Documentation of mark types (text, image, scan, audio, link, file), creation workflows, AI processing (OCR/VLM/STT), and display/management
- [Tag Management](#3.1.3) — How tags organize marks, including creation, deletion, sorting, drag-and-drop reordering, and accordion-based display
- [Clipboard Integration](#3.1.4) — Automatic clipboard detection and processing for images and text, countdown mechanism, and integration with mark creation

For structured document editing, see [Writing Module](#3.2). For AI configuration, see [AI Integration](#4).

## Architecture Overview

The Recording Module consists of mark creation controls, an AI processing pipeline, tag-based organization, and state management through Zustand stores. Marks are stored in a SQLite database with associated media files in the local file system.

**Recording Module Architecture**

```mermaid
graph TB
    subgraph "Mark Creation Controls"
        ControlText["ControlText"]
        ControlImage["ControlImage"]
        ControlScan["ControlScan"]
        ControlRecording["ControlRecording"]
        ControlLink["ControlLink"]
        ControlFile["ControlFile"]
    end
    
    subgraph "Processing Pipeline"
        QueueSystem["MarkQueue System"]
        OCRProcess["ocr()"]
        VLMProcess["fetchAiDescByImage()"]
        STTProcess["transcribeRecording()"]
        DescGeneration["fetchAiDesc()"]
    end
    
    subgraph "Storage Layer"
        MarkStore["useMarkStore"]
        TagStore["useTagStore"]
        MarksDB[("marks table")]
        TagsDB[("tags table")]
        FileSystem["AppData/image<br/>AppData/screenshot<br/>AppData/recordings"]
    end
    
    subgraph "Display Layer"
        TagManage["TagManage<br/>Accordion UI"]
        MarkItem["MarkItem<br/>Context Menu"]
        ImageGallery["ImageGallery"]
        MarkLoading["MarkLoading<br/>Queue Display"]
    end
    
    ControlText --> MarkStore
    ControlImage --> QueueSystem
    ControlScan --> QueueSystem
    ControlRecording --> QueueSystem
    ControlLink --> QueueSystem
    ControlFile --> MarkStore
    
    QueueSystem --> OCRProcess
    QueueSystem --> VLMProcess
    QueueSystem --> STTProcess
    QueueSystem --> DescGeneration
    
    OCRProcess --> MarkStore
    VLMProcess --> MarkStore
    STTProcess --> MarkStore
    DescGeneration --> MarkStore
    
    MarkStore --> MarksDB
    MarkStore --> FileSystem
    TagStore --> TagsDB
    
    MarksDB --> TagManage
    TagsDB --> TagManage
    TagManage --> MarkItem
    TagManage --> ImageGallery
    QueueSystem --> MarkLoading
```

Sources: [src/stores/mark.ts:17-127](), [src/db/marks.ts:83-113](), [src/app/core/main/mark/index.tsx:15-58](), [src/app/core/main/mark/tag-manage.tsx:129-240]()

## Mark Types and Creation

The Recording Module supports seven mark types, defined in the `Mark` interface [src/db/marks.ts:6-15]().

| Mark Type | Interface `type` | AI Processing | Storage Location |
|-----------|-----------|---------------|------------------|
| `text` | `text` | None (direct storage) | Database only |
| `image` | `image` | OCR or VLM → `fetchAiDesc()` | `AppData/image/` |
| `scan` | `scan` | OCR or VLM → `fetchAiDesc()` | `AppData/screenshot/` |
| `recording`| `recording` | `transcribeRecording()` | `AppData/recordings/` |
| `link` | `link` | HTML parsing | Database (URL + content) |
| `file` | `file` | None (direct read) | Database (path + content) |
| `todo` | `todo` | None | Database |

**Mark Creation Workflow**

```mermaid
sequenceDiagram
    participant User
    participant UI as Control Component
    participant MS as useMarkStore
    participant AI as AI Processing Pipeline
    participant DB as SQLite (marks table)
    
    User->>UI: Create mark (e.g., paste image)
    UI->>MS: addQueue(queueId, tagId, type, ...)
    MS-->>User: Show MarkLoading progress
    UI->>AI: Process content (OCR/STT/VLM)
    AI-->>MS: setQueue(progress updates)
    AI->>UI: Return processed text/desc
    UI->>MS: removeQueue(queueId)
    UI->>DB: insertMark({tagId, type, content, url, desc})
    DB-->>MS: fetchMarks()
```

Sources: [src/db/marks.ts:121-141](), [src/stores/mark.ts:178-207](), [src/app/core/main/mark/mark-item.tsx:159-178]()

## Tag-Based Organization

Tags provide the primary organizational structure for marks. The `TagManage` component implements an accordion-based interface with drag-and-drop reordering using `@dnd-kit` [src/app/core/main/mark/tag-manage.tsx:42-57]().

### Tag State Management
The `useTagStore` maintains the global state for tags, including the `currentTagId` which determines which marks are currently visible in the sidebar [src/stores/tag.ts:36-72](). 

### Drag-and-Drop Reordering
`TagManage` uses `DndContext` and `SortableContext` to allow users to reorder tags vertically [src/app/core/main/mark/tag-manage.tsx:142-154](). When a drag operation completes, `updateTagsOrder` is called to persist the new sequence to the database [src/db/tags.ts:20]().

Sources: [src/stores/tag.ts:36-72](), [src/app/core/main/mark/tag-manage.tsx:129-240]()

## Processing Queue System

The queue system provides visual feedback during long-running AI processing operations (like transcription or VLM analysis). `useMarkStore` manages an array of `MarkQueue` objects [src/stores/mark.ts:17-23]().

- `addQueue`: Adds a new item to the processing list [src/stores/mark.ts:179-185]().
- `setQueue`: Updates the `progress` string for a specific `queueId` [src/stores/mark.ts:186-200]().
- `removeQueue`: Removes the item once processing is finished [src/stores/mark.ts:201-207]().

Sources: [src/stores/mark.ts:17-23](), [src/stores/mark.ts:178-207]()

## Mark Display and Operations

Marks are rendered through the `MarkItem` and `MarkWrapper` components [src/app/core/main/mark/mark-item.tsx:150-281]().

### Mark Type Rendering
`MarkWrapper` uses `getMarkListItemContent` to determine how to render different types [src/app/core/main/mark/mark-item.tsx:163](). For example, `recording` types render with an `AudioPlayer` [src/app/core/main/mark/mark-item.tsx:28](), while `image` and `scan` types use `LocalImage` [src/app/core/main/mark/mark-item.tsx:20]().

### Context Menu Operations
Each mark has an enhanced context menu [src/app/core/main/mark/mark-item.tsx:6-14]() providing several operations:
- **Transfer**: Move a mark to a different tag via `updateMark` [src/app/core/main/mark/mark-item.tsx:3]().
- **Regenerate**: Trigger `fetchAiDesc` to update the mark's description [src/app/core/main/mark/mark-item.tsx:21]().
- **File System**: Open the local asset in the OS file explorer using `revealItemInDir` or `openPath` [src/app/core/main/mark/mark-item.tsx:26]().
- **Deletion**: Soft delete (move to trash) via `delMark` or permanent removal via `delMarkForever` [src/db/marks.ts:166-178](), [src/db/marks.ts:200-205]().

Sources: [src/app/core/main/mark/mark-item.tsx:150-281](), [src/app/core/main/mark/mark-open-path.ts:129-145](), [src/db/marks.ts:148-178]()

## Image Gallery

The `ImageGallery` component automatically groups "empty" image marks (those without content/transcription) into a collapsible grid [src/app/core/main/mark/image-gallery.tsx:178-232]().

- **Filtering**: It identifies marks where `type` is `image` or `scan` and `content` is empty [src/app/core/main/mark/image-gallery.tsx:183-186]().
- **Preview**: Uses `PhotoPreviewProvider` and `PhotoView` for full-screen image inspection [src/app/core/main/mark/image-gallery.tsx:112-133]().
- **Local Loading**: Resolves local paths using `convertImage` to bypass standard web security restrictions for local assets [src/app/core/main/mark/image-gallery.tsx:44-53]().

Sources: [src/app/core/main/mark/image-gallery.tsx:1-233]()

## Data Persistence and Sync

Marks are persisted in the `marks` table of the SQLite database [src/db/marks.ts:101-112](). The module supports synchronization of marks and tags to remote providers (GitHub, Gitee, GitLab, Gitea, S3, WebDAV) [src/stores/mark.ts:2-7]().

- `uploadMarks` / `uploadTags`: Serializes data to JSON and pushes to the configured remote repository [src/stores/mark.ts:125](), [src/stores/tag.ts:83-192]().
- `downloadMarks` / `downloadTags`: Fetches JSON from remote and merges/replaces local data [src/stores/mark.ts:126](), [src/stores/tag.ts:193-215]().

Sources: [src/db/marks.ts:101-112](), [src/stores/mark.ts:120-127](), [src/stores/tag.ts:83-215]()

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/core/main/chat/chat-input.tsx](src/app/core/main/chat/chat-input.tsx)
- [src/app/core/main/chat/chat-preview.tsx](src/app/core/main/chat/chat-preview.tsx)
- [src/app/core/main/chat/chat-send.tsx](src/app/core/main/chat/chat-send.tsx)
- [src/app/core/main/chat/quote-display.tsx](src/app/core/main/chat/quote-display.tsx)
- [src/app/core/main/chat/quote-preview.ts](src/app/core/main/chat/quote-preview.ts)
- [src/app/core/main/chat/streaming-smoother.ts](src/app/core/main/chat/streaming-smoother.ts)
- [src/app/core/main/editor/markdown/mobile-editor-context-bar.tsx](src/app/core/main/editor/markdown/mobile-editor-context-bar.tsx)
- [src/app/core/main/editor/markdown/mobile-editor-more-sheet.tsx](src/app/core/main/editor/markdown/mobile-editor-more-sheet.tsx)
- [src/app/core/main/editor/markdown/mobile-selection-context.ts](src/app/core/main/editor/markdown/mobile-selection-context.ts)
- [src/app/core/main/editor/markdown/quote-mark.ts](src/app/core/main/editor/markdown/quote-mark.ts)
- [src/db/chats.ts](src/db/chats.ts)
- [src/lib/agent/tool-confirmation-display.ts](src/lib/agent/tool-confirmation-display.ts)
- [src/lib/agent/tools/editor-tools.ts](src/lib/agent/tools/editor-tools.ts)
- [src/stores/chat.ts](src/stores/chat.ts)

</details>



The Chat Interface is the primary user interaction system within the Recording Module, providing conversational AI capabilities with support for standard chat, agent mode with tool calling, translation, and mark organization. It features streaming responses, context management through marks and file linking, RAG integration, image attachments, code quote references, and MCP (Model Context Protocol) server integration for extended tool capabilities.

## Database Schema

The chat system persists conversations in the `chats` table. Recent migrations have added support for RAG source details, agent history, and message condensation for long-context management.

| Field | Type | Purpose |
|-------|------|---------|
| `id` | integer | Primary key |
| `conversationId` | integer | Associated session ID [src/db/chats.ts:11]() |
| `content` | text | Message content (markdown) |
| `role` | Role | `'system'` or `'user'` [src/db/chats.ts:13]() |
| `type` | ChatType | `'chat'`, `'note'`, `'clipboard'`, `'clear'`, or `'condensed'` [src/db/chats.ts:14]() |
| `images` | text | JSON array of image URLs [src/db/chats.ts:16]() |
| `ragSourceDetails` | text | JSON containing file paths and text fragments [src/db/chats.ts:20]() |
| `agentHistory` | text | JSON object with agent execution steps [src/db/chats.ts:21]() |
| `thinking` | text | AI reasoning process for models like DeepSeek-R1 [src/db/chats.ts:22]() |
| `quoteData` | text | JSON object with code quote metadata [src/db/chats.ts:23]() |
| `condensedContent`| text | Summary of the message used for context compression [src/db/chats.ts:25]() |

**Sources:** [src/db/chats.ts:5-27](), [src/db/chats.ts:30-160]()

## System Architecture

The interface uses a specialized component hierarchy to separate input logic from display. The `useChatStore` manages global chat state, including the active conversation, agent status, and temporary MCP tool call records.

### Chat Interface Component Architecture

```mermaid
graph TB
    subgraph "Main Container"
        ChatContent["ChatContent [src/app/core/main/chat/chat-content.tsx]"]
        ChatInput["ChatInput [src/app/core/main/chat/chat-input.tsx]"]
    end
    
    subgraph "Input Layer"
        ChatSend["ChatSend [src/app/core/main/chat/chat-send.tsx]"]
        Textarea["Textarea [src/components/ui/textarea.tsx]"]
        QuoteDisplay["QuoteDisplay [src/app/core/main/chat/quote-display.tsx]"]
    end
    
    subgraph "AI Processing"
        AgentHandler["AgentHandler [src/lib/agent/agent-handler.ts]"]
        fetchAiStream["fetchAiStream [src/lib/ai/index.ts]"]
        RAG["getContextForQuery [src/lib/rag/index.ts]"]
    end
    
    subgraph "State Management"
        useChatStore["useChatStore [src/stores/chat.ts]"]
        useSettingStore["useSettingStore [src/stores/setting.ts]"]
    end
    
    ChatInput --> Textarea
    ChatInput --> ChatSend
    ChatSend --> AgentHandler
    ChatSend --> fetchAiStream
    ChatSend --> RAG
    ChatSend --> useChatStore
    ChatContent --> useChatStore
```

**Sources:** [src/app/core/main/chat/chat-input.tsx:104-130](), [src/app/core/main/chat/chat-send.tsx:40-55](), [src/stores/chat.ts:42-123]()

## Input System

### Context Assembly and RAG

The `ChatSend` component assembles context from multiple sources. It performs keyword extraction for RAG and filters out stop words to improve retrieval accuracy.

**Natural Language to Code Entity Space: RAG Pipeline**

```mermaid
graph LR
    UserQuery["'Tell me about the editor'"] -- "1. rank_keywords" --> TauriInvoke["invoke('rank_keywords') [src/app/core/main/chat/chat-send.tsx:720]"]
    TauriInvoke -- "2. filterRAGKeywords" --> StopWords["filterRAGKeywords [src/app/core/main/chat/chat-send.tsx:72]"]
    StopWords -- "3. getContextForQuery" --> VectorDB["getContextForQuery [src/lib/rag/index.ts]"]
    VectorDB -- "4. ragContext" --> ChatPrompt["Assemble request_content [src/app/core/main/chat/chat-send.tsx:840]"]
```

| Context Source | Logic | Code Pointer |
| :--- | :--- | :--- |
| **Code Quotes** | Injects specific file lines into the prompt | [src/app/core/main/chat/chat-send.tsx:798-806]() |
| **Linked Files** | Reads entire content of the associated file | [src/app/core/main/chat/chat-send.tsx:816-830]() |
| **RAG** | Vector search across the workspace | [src/app/core/main/chat/chat-send.tsx:720-745]() |
| **Images** | Base64 encoded attachments for VLM | [src/app/core/main/chat/chat-send.tsx:772-780]() |

**Sources:** [src/app/core/main/chat/chat-send.tsx:70-94](), [src/app/core/main/chat/chat-send.tsx:715-850]()

### Toolbar Customization

The toolbar supports drag-and-drop reordering via `@dnd-kit`. The configuration is persisted in `useSettingStore`.

**Toolbar Reordering Logic**
1. `ChatInput` renders items based on `chatToolbarConfigPc` [src/app/core/main/chat/chat-input.tsx:505-515]().
2. `SortableToolbarItem` wraps individual tools like `ModelSelect` and `RagSwitch` [src/app/core/main/chat/chat-input.tsx:55-101]().
3. On `DragEnd`, `arrayMove` updates the store [src/app/core/main/chat/chat-input.tsx:415-425]().

**Sources:** [src/app/core/main/chat/chat-input.tsx:55-101](), [src/app/core/main/chat/chat-input.tsx:411-428]()

## Message Display and Streaming

### Markdown Rendering with Smoothing

`ChatPreview` uses `markdown-it` with KaTeX and Highlight.js. To prevent UI flickering during fast AI output, it employs a `streaming-smoother`.

**Streaming Smoothing Mechanism**
- **Adaptive Speed**: `getAdaptiveCharsPerSecond` increases character output rate if the backlog (received vs. displayed) grows [src/app/core/main/chat/streaming-smoother.ts:15-20]().
- **Frame Updates**: `advanceStreamingSmoother` calculates how many characters to add in the current animation frame based on `elapsedMs` [src/app/core/main/chat/streaming-smoother.ts:22-54]().

**Sources:** [src/app/core/main/chat/chat-preview.tsx:119-150](), [src/app/core/main/chat/streaming-smoother.ts:1-55]()

## Agent Mode and Tool Calling

The Chat Interface serves as the host for the `AgentHandler`. It supports "ReAct" (Reasoning + Acting) patterns and integrates with the MCP (Model Context Protocol).

**Natural Language Space to Code Entity Space: Agent Execution**

```mermaid
graph TB
    subgraph "Natural Language Goal"
        Goal["'Refactor this function'"]
    end

    subgraph "Agent Logic [src/lib/agent/]"
        Handler["AgentHandler.execute()"]
        Tools["getToolByName() [src/lib/agent/tools/index.ts]"]
    end

    subgraph "Editor Actions [src/lib/agent/tools/editor-tools.ts]"
        GetContent["get_editor_content"]
        ReplaceContent["replace_editor_content"]
    end

    subgraph "UI Interaction"
        Confirm["requestConfirmation [src/app/core/main/chat/chat-send.tsx:160]"]
        Display["ToolConfirmationDisplay [src/lib/agent/tool-confirmation-display.ts]"]
    end

    Goal --> Handler
    Handler --> Tools
    Tools --> GetContent
    GetContent --> Confirm
    Confirm --> Display
    Display --> ReplaceContent
```

### Tool Confirmation Flow
For sensitive operations (e.g., `replace_editor_content`, `delete_markdown_file`), the agent must pause for user approval.
- `requestConfirmation` sets `pendingConfirmation` in `useChatStore` [src/app/core/main/chat/chat-send.tsx:190-200]().
- The UI renders a preview using `formatConfirmationPreview` [src/lib/agent/tool-confirmation-display.ts:96-121]().
- The execution promise in `ChatSend` polls the store until the user clicks "Confirm" or "Cancel" [src/app/core/main/chat/chat-send.tsx:203-215]().

**Sources:** [src/app/core/main/chat/chat-send.tsx:160-220](), [src/lib/agent/tools/editor-tools.ts:149-223](), [src/lib/agent/tool-confirmation-display.ts:22-90]()

## Context Condensation

To handle long conversations, NoteGen implements an automatic condensation system. When a conversation exceeds a specific threshold, `maybeCondense` is triggered.

1. **Check**: `shouldCondense` determines if the token count or message count is too high [src/stores/chat.ts:163]().
2. **Summarize**: `condenseChats` generates summaries for previous messages [src/stores/chat.ts:177]().
3. **Persist**: `updateChatCondensedContent` saves the summary to the database, allowing the system to send summaries instead of full history in subsequent requests [src/stores/chat.ts:187]().

**Sources:** [src/stores/chat.ts:135-206](), [src/db/chats.ts:25-27]()

## Mobile Adaptations

The mobile chat interface utilizes specialized components for limited screen real estate:
- **ChatToolsDrawer**: A bottom drawer for tool selection instead of a fixed toolbar [src/app/core/main/chat/chat-input.tsx:22]().
- **MobileEditorMoreSheet**: Provides AI actions (polish, expand) via a drawer [src/app/core/main/editor/markdown/mobile-editor-more-sheet.tsx:34-107]().

**Sources:** [src/app/core/main/chat/chat-input.tsx:22-27](), [src/app/core/main/editor/markdown/mobile-editor-more-sheet.tsx:34-107]()

---

# Page: Mark System

# Mark System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/core/main/chat/image-attachments.tsx](src/app/core/main/chat/image-attachments.tsx)
- [src/app/core/main/editor/editor-layout.tsx](src/app/core/main/editor/editor-layout.tsx)
- [src/app/core/main/editor/image/image-editor.tsx](src/app/core/main/editor/image/image-editor.tsx)
- [src/app/core/main/editor/markdown/markdown-paragraph.ts](src/app/core/main/editor/markdown/markdown-paragraph.ts)
- [src/app/core/main/mark/control-scan.tsx](src/app/core/main/mark/control-scan.tsx)
- [src/app/core/main/mark/image-gallery.tsx](src/app/core/main/mark/image-gallery.tsx)
- [src/app/core/main/mark/mark-item.tsx](src/app/core/main/mark/mark-item.tsx)
- [src/app/core/main/mark/mark-open-path.ts](src/app/core/main/mark/mark-open-path.ts)
- [src/components/image-viewer.tsx](src/components/image-viewer.tsx)
- [src/components/photo-preview-provider.tsx](src/components/photo-preview-provider.tsx)
- [src/components/title-bar-toolbars/sync-toggle.tsx](src/components/title-bar-toolbars/sync-toggle.tsx)
- [src/db/marks.ts](src/db/marks.ts)
- [src/lib/mark-to-markdown.ts](src/lib/mark-to-markdown.ts)
- [src/lib/ocr.ts](src/lib/ocr.ts)
- [src/lib/pdf.ts](src/lib/pdf.ts)
- [src/stores/mark.ts](src/stores/mark.ts)
- [src/stores/tag.ts](src/stores/tag.ts)

</details>



## Purpose and Scope

The Mark System is a core component of NoteGen's Recording Module that enables users to capture, organize, and manage various types of information snippets ("marks"). It provides functionality for recording different types of content (screenshots, text, images, links, audio, and files) with associated metadata, organizing them with tags, and supporting operations like updating, deleting, and restoring. The system features deep AI integration for OCR, Visual Language Models (VLM), and Speech-to-Text (STT) to automatically generate descriptions and searchable content from media.

## Mark System Architecture

The Mark System follows a modular architecture pattern with clear separation between data storage, state management, and UI components.

```mermaid
graph TD
    subgraph "Mark System Components [Frontend Space]"
        MS["useMarkStore (src/stores/mark.ts)"]
        MC["ControlScan / ControlImage / ControlText"]
        MI["MarkWrapper (src/app/core/main/mark/mark-item.tsx)"]
        MT["MarkToolbar"]
    end
    
    subgraph "Database Layer [Data Space]"
        MD["marks.ts DB Functions (src/db/marks.ts)"]
        DB[("SQLite 'marks' table")]
    end
    
    subgraph "Processing & Storage"
        AI["AI Service (OCR/VLM/STT)"]
        FS["File System (AppData/screenshot, AppData/image, AppData/recordings)"]
    end
    
    MI -->|"Displays"| MS
    MS -->|"CRUD Operations"| MD
    MD -->|"SQL Queries"| DB
    MC -->|"Creates marks via insertMark()"| MD
    MT -->|"Contains"| MC
    
    MS -->|"Uses for descriptions"| AI
    MD -->|"Manages assets"| FS
```

Sources: [src/stores/mark.ts:129-234](), [src/db/marks.ts:83-113](), [src/app/core/main/mark/mark-item.tsx:150-170]()

## Data Model

### Mark Schema

The Mark System stores data in a SQLite table called `marks`.

```mermaid
erDiagram
    marks {
        integer id PK "Primary Key"
        integer tagId FK "Tag reference"
        text type "scan | text | image | link | file | recording | todo"
        text content "Extracted text or main content"
        text url "Resource path or URL"
        text desc "AI-generated or manual description"
        integer deleted "Trash flag (0/1)"
        integer createdAt "Timestamp"
    }
```

Sources: [src/db/marks.ts:6-15](), [src/db/marks.ts:101-112]()

### Mark Types and Asset Mapping

The system handles local assets by mapping the `url` field to specific subdirectories within the application's data directory.

| Type | Description | Visual Indicator | Local Path Mapping |
|------|-------------|------------------|--------------------|
| `scan` | Screenshots with OCR/VLM | Cyan Badge | `screenshot/{filename}` |
| `text` | Plain text snippets | Lime Badge | N/A (DB only) |
| `image` | Uploaded images | Fuchsia Badge | `image/{filename}` |
| `link` | Hyperlinks | Blue Badge | N/A (DB only) |
| `file` | Document content | Orange Badge | N/A (DB only) |
| `recording` | Audio notes with STT | Purple Badge | `recordings/{filename}` |
| `todo` | Task items | Priority Dot | N/A (DB only) |

Sources: [src/db/marks.ts:34-55](), [src/app/core/main/mark/mark-item.tsx:40-41]()

## State Management

The `useMarkStore` (Zustand) manages the application's reactive state for marks, including filters, view modes, and an asynchronous processing queue.

### Processing Queue (`MarkQueue`)

When media (images, audio) is processed, it enters a queue to track background AI tasks (OCR, VLM, STT).

```typescript
export interface MarkQueue {
  queueId: string
  tagId: number
  type: Mark["type"]
  progress: string // e.g., "OCR", "AI Analysis"
  startTime: number
}
```

Sources: [src/stores/mark.ts:17-23](), [src/stores/mark.ts:178-207]()

### Filters and View Modes

Users can filter marks by type, time, and search queries. These settings are persisted to `store.json`.
- **View Modes**: `list`, `compact`, `cards`.
- **Time Presets**: `all`, `today`, `last7Days`, `last30Days`.

Sources: [src/stores/mark.ts:25-50](), [src/stores/mark.ts:107-118]()

## AI Processing Workflows

### Screenshot & Image Workflow (OCR/VLM)

The `ControlScan` component orchestrates screenshot capture and AI analysis.

```mermaid
sequenceDiagram
    participant UI as ControlScan (Frontend)
    participant Rust as main.rs (Backend)
    participant AI as AI Service (VLM/OCR)
    participant DB as marks.ts
    
    UI->>Rust: invoke("screenshot")
    Rust-->>UI: ScreenshotImage path
    UI->>UI: Cropper.js (User selects area)
    UI->>DB: insertMark() [Save local PNG]
    
    alt if primaryImageMethod == 'vlm'
        UI->>AI: fetchAiDescByImage(base64)
    else if primaryImageMethod == 'ocr'
        UI->>AI: ocr(path) via Tesseract.js
        UI->>AI: fetchAiDesc(text)
    end
    
    AI-->>UI: Generated Content/Description
    UI->>DB: updateMark(id, content, desc)
```

Sources: [src/app/core/main/mark/control-scan.tsx:85-150](), [src/lib/ocr.ts:5-24](), [src/lib/ai/description.ts:1-20]()

### Audio Recording Workflow (STT)

Audio is recorded and then transcribed using the configured STT model (e.g., OpenAI Whisper).

1. **Capture**: Audio is saved to the `recordings/` directory.
2. **Transcription**: The `transcribeRecording` function is called.
3. **Storage**: The transcription is stored in the `content` field, while the file path is in `url`.

Sources: [src/app/core/main/mark/mark-item.tsx:39-43](), [src/db/marks.ts:92-95]()

## UI and Management

### Mark Item Components

- **`MarkWrapper`**: The primary renderer for a mark in the list. It handles conditional rendering based on `mark.type` and provides the checkbox for multi-select mode. [src/app/core/main/mark/mark-item.tsx:150-170]()
- **`DetailViewer`**: A `Sheet` (drawer) component that allows full-screen viewing and editing of mark content and descriptions. [src/app/core/main/mark/mark-item.tsx:77-145]()
- **`ImageGallery`**: A specialized view that groups image-type marks without text content into a collapsible grid. [src/app/core/main/mark/image-gallery.tsx:178-216]()

### Management Operations

The system supports standard CRUD and advanced organization:
- **Trash System**: Marks are soft-deleted (`deleted: 1`) and can be restored or permanently purged. [src/db/marks.ts:157-178]()
- **Batch Operations**: Users can select multiple marks to move them to a different tag or delete them in bulk. [src/stores/mark.ts:210-233]()
- **Path Resolution**: `getMarkOpenAction` determines how to open the source file or containing folder using the Tauri `opener` plugin. [src/app/core/main/mark/mark-open-path.ts:129-145]()

Sources: [src/app/core/main/mark/mark-item.tsx:210-250](), [src/db/marks.ts:200-212]()

## Synchronization

Marks are synchronized as a JSON file (`marks.json`) stored in a hidden `.data` folder on the configured remote platform (GitHub, Gitee, GitLab, Gitea, S3, or WebDAV).

1. **Upload**: `uploadMarks()` fetches all records from SQLite, serializes them, and pushes to the remote. [src/stores/mark.ts:125-127]()
2. **Download**: `downloadMarks()` retrieves the remote JSON and performs a bulk `insertMarks()` or `updateMarks()` to reconcile the local database. [src/stores/mark.ts:126-127]()

Sources: [src/stores/mark.ts:2-10](), [src/components/title-bar-toolbars/sync-toggle.tsx:108-160]()

---

# Page: Tag Management

# Tag Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/app_setup.rs](src-tauri/src/app_setup.rs)
- [src/app/core/main/mark/index.tsx](src/app/core/main/mark/index.tsx)
- [src/app/core/main/mark/mark-filters.ts](src/app/core/main/mark/mark-filters.ts)
- [src/app/core/main/mark/mark-list.tsx](src/app/core/main/mark/mark-list.tsx)
- [src/app/core/main/mark/tag-manage.tsx](src/app/core/main/mark/tag-manage.tsx)
- [src/components/title-bar-toolbars/sync-toggle.tsx](src/components/title-bar-toolbars/sync-toggle.tsx)
- [src/db/marks.ts](src/db/marks.ts)
- [src/db/notes.ts](src/db/notes.ts)
- [src/db/tags.ts](src/db/tags.ts)
- [src/lib/markdown.ts](src/lib/markdown.ts)
- [src/stores/mark.ts](src/stores/mark.ts)
- [src/stores/tag.ts](src/stores/tag.ts)

</details>



## Purpose and Scope

The tag management system organizes marks (records) in the Recording Module. Tags provide a primary categorization system where each mark belongs to exactly one tag. The interface uses an accordion-style display with drag-and-drop reordering, allowing users to switch between different contexts (e.g., "Ideas", "Tasks", "Project A") while maintaining a centralized recording workflow.

For information about marks themselves and their types, see [Mark System](#3.1.2). For the broader Recording Module architecture, see [Recording Module](#3.1).

---

## System Architecture

The tag management system is built on a React frontend using Zustand for state management and a SQLite database for persistence. The UI uses Radix-based components (Shadcn UI) for the accordion and `dnd-kit` for reordering logic.

### Component and Data Flow

```mermaid
graph TB
    subgraph "Frontend Layer (React)"
        TagManage["TagManage Component<br/>tag-manage.tsx"]
        DndContext["DndContext<br/>@dnd-kit/core"]
        SortableContext["SortableContext"]
        Accordion["Accordion<br/>Shadcn UI"]
    end
    
    subgraph "State Management (Zustand)"
        useTagStore["useTagStore<br/>stores/tag.ts"]
        useMarkStore["useMarkStore<br/>stores/mark.ts"]
    end
    
    subgraph "Persistence Layer"
        TagDB["Tag DB Operations<br/>db/tags.ts"]
        SQLite["SQLite Database<br/>tags table"]
        StoreJSON["store.json<br/>currentTagId"]
    end
    
    TagManage --> DndContext
    DndContext --> SortableContext
    SortableContext --> Accordion
    
    TagManage <--> useTagStore
    TagManage <--> useMarkStore
    
    useTagStore <--> TagDB
    TagDB <--> SQLite
    useTagStore <--> StoreJSON
```

**Sources:** [src/app/core/main/mark/tag-manage.tsx:1-58](), [src/stores/tag.ts:36-60]()

---

## Data Model

### Tag Entity

Tags are defined by the `Tag` interface. They include metadata for sorting, locking (to prevent deletion of system tags), and pinning.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `number` | Primary key |
| `name` | `string` | Display name |
| `isLocked` | `boolean` | If true, tag cannot be deleted (e.g., default 'Idea' tag) |
| `isPin` | `boolean` | Priority pinning in UI |
| `sortOrder` | `number` | User-defined sequence for drag-and-drop |
| `total` | `number` | Computed count of marks associated with this tag |

**Sources:** [src/db/tags.ts:4-11](), [src/db/tags.ts:53-65]()

### Database Schema

The `tags` table is initialized with a default "Idea" tag if empty. It also includes a `sortOrder` column to persist the user's preferred layout.

```sql
CREATE TABLE IF NOT EXISTS tags (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  isLocked BOOLEAN DEFAULT false,
  isPin BOOLEAN DEFAULT false,
  sortOrder INTEGER DEFAULT 0
);
```

**Sources:** [src/db/tags.ts:14-51]()

---

## State Management

The `useTagStore` manages the active tag and synchronization state. It persists the `currentTagId` to `store.json` using the Tauri Store plugin to ensure the user returns to the same tag upon app restart.

### Key Store Actions

| Action | Implementation | Description |
|--------|----------------|-------------|
| `setCurrentTagId` | `store.set('currentTagId', id)` | Updates active tag and persists to local JSON |
| `fetchTags` | `getTags()` | Retrieves all tags from SQLite and updates local state |
| `deleteTag` | `delTag(id)` | Removes tag and resets `currentTagId` to the first available tag |
| `uploadTags` | `JSON.stringify(tags)` | Serializes tags for cloud synchronization |

**Sources:** [src/stores/tag.ts:36-72](), [src/stores/tag.ts:83-104]()

---

## UI Interactions

### Accordion-Based Display

The sidebar uses a single-expand accordion. When a tag is expanded, it triggers a mark fetch for that specific `tagId`.

1.  **Selection**: Clicking a tag calls `handleSelectTag(tag)`, which updates `currentTagId` and fetches associated marks [src/app/core/main/mark/tag-manage.tsx:205-210]().
2.  **Expansion**: The `expandedTagId` state controls which tag is open. New tags are automatically expanded upon creation [src/app/core/main/mark/tag-manage.tsx:190-203]().
3.  **Content**: Each accordion item renders `MarkLoading` (for active processing), `ImageGallery` (for content-less images), and the standard `MarkList` [src/app/core/main/mark/tag-manage.tsx:356-395]().

### Drag-and-Drop Reordering

Reordering is implemented using `dnd-kit`. To prevent conflicts with the mark system (where marks are draggable into the editor), a custom `PointerSensor` is used with an activation constraint.

```mermaid
sequenceDiagram
    participant User
    participant Sensor["PointerSensor"]
    participant Dnd["DndContext"]
    participant DB["updateTagsOrder"]

    User->>Sensor: Press and Hold (250ms)
    Sensor->>Dnd: Activate Drag
    User->>Dnd: Move Tag to New Position
    Dnd->>User: Visual Feedback (opacity: 0.5)
    User->>Dnd: Release
    Dnd->>DB: Persist new sortOrder for all tags
    DB-->>Dnd: Success
```

**Sources:** [src/app/core/main/mark/tag-manage.tsx:142-164](), [src/app/core/main/mark/tag-manage.tsx:222-241]()

### CRUD Operations

-   **Creation**: `handleAddTag` inserts a new record and initializes a chat session for that tag [src/app/core/main/mark/tag-manage.tsx:190-203]().
-   **Renaming**: Inline editing is supported via `startEditing`. The input uses `e.stopPropagation()` to prevent the accordion from collapsing during typing [src/app/core/main/mark/tag-manage.tsx:218-225](), [src/app/core/main/mark/tag-manage.tsx:325]().
-   **Deletion**: `handleDeleteTag` removes the tag. If the deleted tag was the current one, the store selects the first remaining tag [src/stores/tag.ts:68-72]().

---

## Mark Filtering and Organization

Tags act as the primary filter for marks. The `filterMarks` utility uses the `tagId` from the current filter state to slice the `marks` array in the store.

```typescript
// Filtering logic in mark-filters.ts
export function filterMarks(marks: Mark[], filters?: Partial<RecordFiltersLike>) {
  const normalizedFilters = normalizeRecordFilters(filters)
  const tagId = normalizedFilters.tagId

  return marks.filter((mark) => {
    if (tagId !== 'all' && mark.tagId !== tagId) {
      return false
    }
    // ... other filters (search, time, type)
    return true
  })
}
```

**Sources:** [src/app/core/main/mark/mark-filters.ts:109-135](), [src/stores/mark.ts:67-72]()

---

## Synchronization

Tags are synchronized as a `tags.json` file in the `.data` directory of the remote repository. The `uploadTags` and `downloadTags` functions in `useTagStore` handle the transformation between SQLite records and JSON files for providers like GitHub, Gitee, S3, and WebDAV.

**Sources:** [src/stores/tag.ts:83-104](), [src/stores/tag.ts:193-204]()

---

# Page: Clipboard Integration

# Clipboard Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/core/main/chat/image-attachments.tsx](src/app/core/main/chat/image-attachments.tsx)
- [src/app/core/main/editor/editor-layout.tsx](src/app/core/main/editor/editor-layout.tsx)
- [src/app/core/main/editor/image/image-editor.tsx](src/app/core/main/editor/image/image-editor.tsx)
- [src/app/core/main/editor/markdown/markdown-paragraph.ts](src/app/core/main/editor/markdown/markdown-paragraph.ts)
- [src/app/core/main/mark/control-scan.tsx](src/app/core/main/mark/control-scan.tsx)
- [src/components/image-viewer.tsx](src/components/image-viewer.tsx)
- [src/components/photo-preview-provider.tsx](src/components/photo-preview-provider.tsx)
- [src/components/title-bar-toolbars/sync-toggle.tsx](src/components/title-bar-toolbars/sync-toggle.tsx)
- [src/db/marks.ts](src/db/marks.ts)
- [src/stores/mark.ts](src/stores/mark.ts)
- [src/stores/tag.ts](src/stores/tag.ts)

</details>



## Purpose and Scope

The Clipboard Integration system provides automatic detection and processing of clipboard content (images and text) within the Recording Module. When enabled, the system monitors clipboard changes, applies a countdown mechanism to prevent false captures, and automatically creates entries from clipboard content. This feature enables rapid capture of fragmented knowledge without manual mark creation steps.

---

## System Architecture

### Component Overview

The clipboard integration consists of components that work together to monitor, process, and display clipboard content. It bridges the native clipboard state to the application's persistent storage.

```mermaid
graph TB
    subgraph "Frontend UI (Code Entity Space)"
        ControlScan["ControlScan Component"]
        ImageEditor["ImageEditor Component"]
        useMarkStore["useMarkStore (Zustand)"]
    end
    
    subgraph "Tauri Backend & Native (Code Entity Space)"
        TauriInvoke["Tauri Invoke (screenshot)"]
        NativeClipboard["Native Clipboard API"]
        FSPlugin["@tauri-apps/plugin-fs"]
    end
    
    subgraph "Data Layer"
        MarksDB["marks table (SQLite)"]
        StoreJson["store.json (Settings)"]
    end
    
    ControlScan -->|"invoke('screenshot')"| TauriInvoke
    TauriInvoke -->|"captures"| NativeClipboard
    ControlScan -->|"writes to"| FSPlugin
    FSPlugin -->|"screenshot/*.png"| MarksDB
    ControlScan -->|"insertMark()"| MarksDB
    useMarkStore -->|"manages queues"| ControlScan
    
    ControlScan -.->|"reads"| StoreJson
```

**Diagram: Clipboard and Screen Capture Architecture**

Sources: [src/app/core/main/mark/control-scan.tsx:86-116](), [src/db/marks.ts:100-113](), [src/stores/mark.ts:129-135]()

### Data Flow Pipeline

The clipboard integration follows a sequential processing pipeline from detection to storage, specifically within the context of screen capture and image processing.

```mermaid
sequenceDiagram
    participant User
    participant CS as ControlScan
    participant T as Tauri Backend
    participant Q as MarkQueue (useMarkStore)
    participant AI as AI Service (OCR/VLM)
    participant DB as marks table

    User->>CS: Trigger Scan/Capture
    CS->>T: invoke('screenshot')
    T-->>CS: Return ScreenshotImage[]
    User->>CS: Select area (Cropper)
    CS->>Q: addQueue(queueId, 'scan')
    
    alt OCR Method
        CS->>AI: ocr(imagePath)
        AI-->>CS: text content
    else VLM Method
        CS->>AI: fetchAiDescByImage(base64)
        AI-->>CS: visual description
    end
    
    CS->>DB: insertMark(tagId, type, content, url, desc)
    CS->>Q: removeQueue(queueId)
    DB-->>User: Mark appears in list
```

**Diagram: Screen Capture and Image Processing Flow**

Sources: [src/app/core/main/mark/control-scan.tsx:105-146](), [src/db/marks.ts:121-141](), [src/stores/mark.ts:178-207]()

---

## Content Processing

### Image Detection and Capture

When a user initiates a screen capture (often the primary way clipboard-like image data enters the system), the `ControlScan` component handles the lifecycle:

1.  **Capture**: Calls the Rust backend via `invoke('screenshot')` to get temporary system screenshots [src/app/core/main/mark/control-scan.tsx:86]().
2.  **Selection**: Uses `CropperJS` to allow the user to select a specific region [src/app/core/main/mark/control-scan.tsx:70-83]().
3.  **Persistence**: The cropped image is converted to a Blob and written to the application data directory under `screenshot/` [src/app/core/main/mark/control-scan.tsx:110-116]().
4.  **Queue Management**: During processing, a `MarkQueue` item is added to `useMarkStore` to show progress in the UI [src/app/core/main/mark/control-scan.tsx:126-135]().

Sources: [src/app/core/main/mark/control-scan.tsx:70-146](), [src/db/marks.ts:39-42]()

### AI-Enhanced Processing

Captured clipboard/screenshot images can be automatically processed based on user settings:

*   **OCR (Optical Character Recognition)**: If `primaryImageMethod` is not 'vlm', the system uses the `ocr` library to extract text from the saved image [src/app/core/main/mark/control-scan.tsx:135-136]().
*   **VLM (Vision Language Model)**: If `primaryImageMethod` is 'vlm', the image is sent to an AI provider via `fetchAiDescByImage` to generate a natural language description [src/app/core/main/mark/control-scan.tsx:129-133]().
*   **AI Refinement**: Extracted OCR text can be further refined into a description using `fetchAiDesc` if a `primaryModel` is configured [src/app/core/main/mark/control-scan.tsx:137-139]().

Sources: [src/app/core/main/mark/control-scan.tsx:124-143](), [src/stores/setting.ts:1]() (implied by usage)

---

## Integration with Mark System

### Mark Creation

Processed clipboard content is saved to the SQLite database as a `Mark` entity.

| Field | Purpose | Source in Capture |
| :--- | :--- | :--- |
| `tagId` | Categorization | `currentTagId` from `useTagStore` |
| `type` | Content type | Set to `'scan'` or `'image'` |
| `content` | Raw data | OCR text or VLM output |
| `url` | File reference | Path to saved file (e.g., `uuid.png`) |
| `desc` | AI description | Refined AI text or summary |

[src/db/marks.ts:6-15](), [src/app/core/main/mark/control-scan.tsx:145]()

### Queue and State Management

The `useMarkStore` tracks the progress of clipboard/scan operations through the `queues` array. This allows the UI to show "OCR-ing..." or "Saving..." states.

*   `addQueue`: Initializes the progress tracker [src/stores/mark.ts:179-185]().
*   `setQueue`: Updates the `progress` string (e.g., from "AI Analysis" to "Saving") [src/stores/mark.ts:186-200]().
*   `removeQueue`: Cleans up the state once the database insertion is complete [src/stores/mark.ts:201-207]().

Sources: [src/stores/mark.ts:17-23](), [src/stores/mark.ts:178-207]()

---

## Image Management and Editing

Captured clipboard images can be further manipulated using the `ImageEditor`.

### Transformation Features
The `ImageEditor` component [src/app/core/main/editor/image/image-editor.tsx:42]() provides:
*   **Rotation**: 90-degree increments [src/app/core/main/editor/image/image-editor.tsx:163-171]().
*   **Flipping**: Horizontal and vertical mirroring [src/app/core/main/editor/image/image-editor.tsx:173-191]().
*   **Cropping**: Precise region selection via `react-advanced-cropper` [src/app/core/main/editor/image/image-editor.tsx:4-5]().

### Asset Path Resolution
The system uses `getMarkLocalAssetPath` to resolve database URLs to physical file system paths:
*   `scan` types resolve to `screenshot/` [src/db/marks.ts:39-42]().
*   `image` types resolve to `image/` [src/db/marks.ts:44-47]().

Sources: [src/db/marks.ts:34-55](), [src/app/core/main/editor/image/image-editor.tsx:163-191]()

---

## Database Schema

Clipboard-derived marks are stored in the `marks` table.

```sql
create table if not exists marks (
  id integer primary key autoincrement,
  tagId integer not null,
  type text not null,
  content text default null,
  url text default null,
  desc text default null,
  deleted integer default 0,
  createdAt integer
)
```
Sources: [src/db/marks.ts:101-112]()

---

# Page: Writing Module

# Writing Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [messages/en.json](messages/en.json)
- [messages/ja.json](messages/ja.json)
- [messages/pt-BR.json](messages/pt-BR.json)
- [messages/zh-TW.json](messages/zh-TW.json)
- [messages/zh.json](messages/zh.json)
- [src/app/core/main/editor/markdown/md-editor-wrapper.tsx](src/app/core/main/editor/markdown/md-editor-wrapper.tsx)
- [src/app/core/main/editor/markdown/tiptap-editor.tsx](src/app/core/main/editor/markdown/tiptap-editor.tsx)
- [src/lib/emitter.ts](src/lib/emitter.ts)
- [src/stores/article.ts](src/stores/article.ts)
- [src/stores/setting.ts](src/stores/setting.ts)

</details>



## Purpose and Scope

The Writing Module provides a structured document editing system for creating, editing, and managing markdown files. It integrates a rich Markdown editor with file tree navigation, AI-powered writing assistance, and Git-based version control. This module bridges fragmented knowledge capture from the Recording Module (see [Recording Module](#3.1)) with organized long-form content creation.

For details, see:
- [File Management](#3.2.1) — File tree navigation, CRUD operations, and path resolution.
- [Markdown Editor](#3.2.2) — Editor integration, configuration, and event-driven architecture.
- [AI Toolbar Extensions](#3.2.3) — Custom AI features including continue, translation, and mark insertion.
- [Document Synchronization](#3.2.4) — Manual and automatic sync with Git providers and version history.

---

## Architecture Overview

The Writing Module is built on a multi-layered architecture involving a file management sidebar, a multi-tab editor workspace, and a robust state management layer using Zustand.

### Writing System Architecture

```mermaid
graph TB
    subgraph "Writing Module Architecture"
        FileSidebar["FileSidebar<br/>(file/index.tsx)"]
        MdEditorWrapper["MdEditorWrapper<br/>(md-editor-wrapper.tsx)"]
        TipTapEditor["TipTapEditor<br/>(tiptap-editor.tsx)"]
        
        subgraph "File Management Layer"
            FileManager["FileManager<br/>(file-manager.tsx)"]
            FileToolbar["FileToolbar<br/>(file-toolbar.tsx)"]
            FileItem["FileItem<br/>(file-item.tsx)"]
        end
        
        subgraph "Editor Layer"
            TipTapInstance["TipTap Instance"]
            FloatingMenus["FloatingMenus<br/>(bubble-menu.tsx)"]
            SlashCommands["SlashCommands<br/>(slash-command.tsx)"]
            AISuggestion["AISuggestion<br/>(ai-suggestion.tsx)"]
        end
        
        subgraph "State Management"
            useArticleStore["useArticleStore<br/>(stores/article.ts)"]
            useSettingStore["useSettingStore<br/>(stores/setting.ts)"]
            useChatStore["useChatStore<br/>(stores/chat.ts)"]
        end
        
        FileSidebar --> FileManager
        FileManager --> FileItem
        
        MdEditorWrapper --> TipTapEditor
        TipTapEditor --> TipTapInstance
        TipTapEditor --> FloatingMenus
        TipTapEditor --> SlashCommands
        TipTapEditor --> AISuggestion
        
        FileItem --> useArticleStore
        TipTapEditor --> useArticleStore
        TipTapEditor --> useSettingStore
        TipTapEditor --> useChatStore
        
        useArticleStore -.->|"activeFilePath"| FileItem
        useArticleStore -.->|"openTabs"| MdEditorWrapper
    end
```

**Sources:** [src/app/core/main/editor/markdown/md-editor-wrapper.tsx:1-53](), [src/app/core/main/editor/markdown/tiptap-editor.tsx:1-193](), [src/stores/article.ts:190-220]()

---

## File Management System

### File Tree Structure
The system uses a hierarchical `DirTree` structure to represent the workspace. The `useArticleStore` manages the `fileTree` and provides utilities like `findFolderInTree` to navigate the hierarchy [src/stores/article.ts:40-77](). It supports local files (`isLocale: true`) and remote-only files discovered through Git providers [src/stores/article.ts:100-104]().

### Workspace and Path Resolution
The application supports two workspace modes: a default AppData directory and a custom user-specified directory. Path resolution is handled via `getFilePathOptions()` and `getWorkspacePath()`, which determine if a file resides in the local filesystem or a custom workspace [src/stores/article.ts:22-26]().

### Multi-Tab Editing
The system supports editing multiple files simultaneously through a tab system. The `useArticleStore` tracks `openTabs`, `activeTabId`, and `editorViewStates` (scroll position and selection) for each open file [src/stores/article.ts:201-215]().

**Sources:** [src/stores/article.ts:40-105](), [src/stores/article.ts:201-215](), [src/lib/path.ts:1-15]()

---

## Markdown Editor

### TipTap Integration
The core editor is built on [TipTap](https://tiptap.dev/), providing a WYSIWYG editing experience with Markdown support via the `@tiptap/markdown` extension [src/app/core/main/editor/markdown/tiptap-editor.tsx:3-21](). It includes advanced extensions for:
*   **Math**: Katex-based inline and block math [src/app/core/main/editor/markdown/tiptap-editor.tsx:27]().
*   **Diagrams**: Mermaid.js integration [src/app/core/main/editor/markdown/tiptap-editor.tsx:28]().
*   **Code**: Syntax highlighting via Lowlight [src/app/core/main/editor/markdown/tiptap-editor.tsx:57]().
*   **Collaboration**: Unique ID tracking for nodes [src/app/core/main/editor/markdown/tiptap-editor.tsx:23]().

### Editor Lifecycle
The `MdEditor` wrapper manages the content lifecycle. It loads content from disk or cache using `readTextFile` and initializes the editor only when the file is ready [src/app/core/main/editor/markdown/md-editor-wrapper.tsx:154-185](). Changes are synchronized back to the `useArticleStore` and eventually persisted to the filesystem [src/app/core/main/editor/markdown/md-editor-wrapper.tsx:19-26]().

**Sources:** [src/app/core/main/editor/markdown/tiptap-editor.tsx:1-193](), [src/app/core/main/editor/markdown/md-editor-wrapper.tsx:127-185]()

---

## AI-Powered Writing

### AI Assistance Pipeline
The editor integrates AI at multiple levels, from ghost-text completions to complex document rewriting.

```mermaid
graph LR
    subgraph "AI Interaction Space"
        Editor["TipTap Editor"]
        Emitter["mitt Emitter<br/>(lib/emitter.ts)"]
        AI_Service["AI Service Layer"]
        
        subgraph "AI Capabilities"
            Completion["Completion<br/>(ai/completion.ts)"]
            Translate["Translate<br/>(ai/translate.ts)"]
            Polish["Polish/Rewrite<br/>(ai/rewrite.ts)"]
        end
        
        Editor -->|"editor-ai-streaming"| Emitter
        Emitter --> AI_Service
        AI_Service --> Completion
        AI_Service --> Translate
        AI_Service --> Polish
        
        Completion -->|"update-ai-streaming-content"| Editor
    end
```

### AI Features
*   **Inline Completion**: Ghost text suggestions as the user types [src/app/core/main/editor/markdown/tiptap-editor.tsx:49]().
*   **Slash Commands**: Triggering AI actions or formatting via `/` menu [src/app/core/main/editor/markdown/tiptap-editor.tsx:47-48]().
*   **Bubble Menus**: Context-aware AI tools (Polish, Concise, Expand) appearing on text selection [src/app/core/main/editor/markdown/tiptap-editor.tsx:41-51]().

**Sources:** [src/app/core/main/editor/markdown/tiptap-editor.tsx:41-53](), [src/lib/emitter.ts:81-108]()

---

## Document Synchronization

The Writing Module provides integrated Git support for multi-platform synchronization. Users can sync with GitHub, Gitee, GitLab, or Gitea [src/stores/article.ts:1-8]().

### Sync Operations
*   **Auto-Sync**: Configurable intervals for automatic pulling and pushing of changes [src/stores/setting.ts:121-137]().
*   **Conflict Resolution**: Uses SHA-based mismatch detection to handle remote and local differences [src/lib/emitter.ts:53]().
*   **AI Commits**: Automatically generates meaningful commit messages based on document changes [src/stores/setting.ts:63-64]().

For details, see [Document Synchronization](#3.2.4).

**Sources:** [src/stores/article.ts:1-15](), [src/stores/setting.ts:121-172](), [src/lib/emitter.ts:42-53]()

---

# Page: File Management

# File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/core/main/editor/folder/folder-stats.tsx](src/app/core/main/editor/folder/folder-stats.tsx)
- [src/app/core/main/editor/markdown/math-extension.tsx](src/app/core/main/editor/markdown/math-extension.tsx)
- [src/app/core/main/file/file-footer.tsx](src/app/core/main/file/file-footer.tsx)
- [src/app/core/main/file/file-item.tsx](src/app/core/main/file/file-item.tsx)
- [src/app/core/main/file/file-manager.tsx](src/app/core/main/file/file-manager.tsx)
- [src/app/core/main/file/folder-item/delete-folder.tsx](src/app/core/main/file/folder-item/delete-folder.tsx)
- [src/app/core/main/file/folder-item/folder-vector-menu.tsx](src/app/core/main/file/folder-item/folder-vector-menu.tsx)
- [src/app/core/main/file/folder-item/index.tsx](src/app/core/main/file/folder-item/index.tsx)
- [src/app/core/main/file/folder-item/paste-in-folder.tsx](src/app/core/main/file/folder-item/paste-in-folder.tsx)
- [src/app/core/main/file/folder-item/paste-into-folder.js](src/app/core/main/file/folder-item/paste-into-folder.js)
- [src/app/core/main/file/folder-item/paste-target.js](src/app/core/main/file/folder-item/paste-target.js)
- [src/app/core/main/file/folder-item/paste-target.spec.mjs](src/app/core/main/file/folder-item/paste-target.spec.mjs)
- [src/app/core/main/file/root-drop.ts](src/app/core/main/file/root-drop.ts)
- [src/app/core/main/file/workspace-selector.tsx](src/app/core/main/file/workspace-selector.tsx)
- [src/app/core/main/mark/organize-notes.tsx](src/app/core/main/mark/organize-notes.tsx)
- [src/lib/files.ts](src/lib/files.ts)
- [src/lib/folder-vector.ts](src/lib/folder-vector.ts)
- [src/lib/path.ts](src/lib/path.ts)
- [src/lib/workspace-name.ts](src/lib/workspace-name.ts)

</details>



This document describes the file management system within the Writing Module. It covers the hierarchical file tree structure, CRUD operations on markdown files and folders, path resolution strategies for different workspace types, remote repository integration, and interactive features like drag-and-drop, context menus, and vector database integration.

---

## File Tree Architecture

The file management system is built around a recursive tree structure that represents both local and remote files. The core data model is the `DirTree` interface, which extends Tauri's `DirEntry` with synchronization and vector calculation metadata.

### DirTree Structure

```mermaid
classDiagram
    class DirTree {
        +string name
        +boolean isFile
        +boolean isDirectory
        +boolean isSymlink
        +DirTree[] children
        +DirTree parent
        +string sha
        +boolean isEditing
        +boolean isLocale
        +string createdAt
        +string modifiedAt
        +boolean loading
        +string vectorCalcStatus
    }
    
    class DirEntry {
        <<Tauri>>
        +string name
        +boolean isFile
        +boolean isDirectory
        +boolean isSymlink
    }
    
    DirTree --|> DirEntry
    DirTree "0..*" --> "0..1" DirTree : parent
    DirTree "1" --> "0..*" DirTree : children
```

Sources: [src/stores/article.ts:22-31]()

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `string` | File or folder name |
| `isFile` | `boolean` | Whether this is a file |
| `isDirectory` | `boolean` | Whether this is a folder |
| `children` | `DirTree[]` | Child items (for folders) |
| `parent` | `DirTree` | Parent folder reference |
| `sha` | `string` | Git SHA hash if synchronized |
| `isEditing` | `boolean` | Whether item is in rename mode |
| `isLocale` | `boolean` | Whether file exists locally |
| `vectorCalcStatus` | `idle \| calculating \| completed` | Status of AI vector indexing |

Sources: [src/stores/article.ts:22-31](), [src/app/core/main/file/file-item.tsx:111-119]()

### State Management

The file tree is managed by `useArticleStore`, a Zustand store that maintains the entire file hierarchy in memory.

```mermaid
graph TB
    Store["useArticleStore"]
    FileTree["fileTree: DirTree[]"]
    Active["activeFilePath: string"]
    Collapsed["collapsibleList: string[]"]
    VectorMap["vectorIndexedFiles: Set<string>"]
    
    Store --> FileTree
    Store --> Active
    Store --> Collapsed
    Store --> VectorMap
    
    FileTree --> |"rendered by"| FileManager["FileManager Component"]
    Active --> |"highlights"| FileItem["FileItem Component"]
    VectorMap --> |"status icon"| FileItem
```

Sources: [src/stores/article.ts:38-101](), [src/app/core/main/file/file-manager.tsx:1-192]()

---

## Path Resolution Strategies

NoteGen supports two workspace types: a default workspace in `AppData` and custom workspace directories. Path resolution varies significantly between these modes.

### Workspace Types

```mermaid
graph LR
    Workspace["Workspace"]
    Default["Default Workspace"]
    Custom["Custom Workspace"]
    
    Workspace --> Default
    Workspace --> Custom
    
    Default --> AppData["BaseDirectory.AppData<br/>article/"]
    Custom --> UserPath["User-specified<br/>absolute path"]
    
    AppData --> LocalFiles["Local Files"]
    UserPath --> LocalFiles
```

Sources: [src/stores/article.ts:281-297](), [src/app/core/main/file/file-item.tsx:182-195]()

### Path Computation

The `computedParentPath` function recursively builds the full path for any tree node by traversing parent references.

```mermaid
flowchart TD
    Start["computedParentPath(item)"]
    Init["path = item.name"]
    HasParent{"item.parent<br/>exists?"}
    Prepend["path = parent.name + '/' + path"]
    CheckGrandparent{"parent.parent<br/>exists?"}
    Recurse["readParentPath(parent)"]
    Return["return path"]
    
    Start --> Init
    Init --> HasParent
    HasParent -->|Yes| Prepend
    HasParent -->|No| Return
    Prepend --> CheckGrandparent
    CheckGrandparent -->|Yes| Recurse
    CheckGrandparent -->|No| Return
    Recurse --> Return
```

Sources: [src/lib/path.ts:3-16]()

The `getCurrentFolder` function navigates the tree to find a folder at a given path by splitting on `/` and traversing children arrays [src/lib/path.ts:18-42]().

---

## CRUD Operations

### File and Folder Creation

**Creating a New Item:**
Users can create files or folders via context menus. This adds a temporary `DirTree` node with `isEditing: true` [src/app/core/main/file/folder-item/index.tsx:142-204]().

**Filename Sanitization Rules:**
- Spaces are replaced with underscores (`_`) [src/app/core/main/file/file-item.tsx:49]().
- `.md` extension is added automatically if missing for files [src/app/core/main/file/file-item.tsx:51]().
- IME (Input Method Editor) support is handled via `isComposing` state to prevent premature sanitization during character synthesis [src/app/core/main/file/file-item.tsx:154-180]().

### File Deletion

Deletion handles local removal via `@tauri-apps/plugin-fs` and optional remote removal via Git provider APIs (GitHub, Gitee, GitLab, Gitea) [src/app/core/main/file/file-item.tsx:20-26]().

```mermaid
flowchart TD
    Delete["handleDeleteFile()"]
    Confirm{"User confirms?"}
    GetPath["computedParentPath(item)"]
    DeleteLocal["remove(path)"]
    HasSha{"item.sha exists?"}
    DeleteRemote["Git API: deleteFile()"]
    RemoveTree["Remove from fileTree"]
    
    Delete --> Confirm
    Confirm -->|Yes| GetPath
    GetPath --> DeleteLocal
    DeleteLocal --> HasSha
    HasSha -->|Yes| DeleteRemote
    HasSha -->|No| RemoveTree
    DeleteRemote --> RemoveTree
```

Sources: [src/app/core/main/file/file-item.tsx:182-368]()

---

## Vector Database Management

A key feature of the file manager is the integration with RAG (Retrieval-Augmented Generation) through vector indexing of Markdown files.

### Indexing Status
- **File Status**: Files display a `Database` icon if they are indexed in the vector store [src/app/core/main/file/file-item.tsx:107-119]().
- **Folder Status**: Folders display a progress indicator (e.g., `5/10`) showing the ratio of indexed Markdown files [src/app/core/main/file/folder-item/index.tsx:115-139]().

### Batch Operations
The `FolderVectorMenu` provides batch processing capabilities:
1. **Batch Calculate**: Recursively collects all `.md` files in a folder and processes them through the embedding model [src/app/core/main/file/folder-item/folder-vector-menu.tsx:24-102]().
2. **Batch Delete**: Removes all vector embeddings associated with files in the selected folder [src/app/core/main/file/folder-item/folder-vector-menu.tsx:105-166]().

Sources: [src/lib/folder-vector.ts:29-122](), [src/app/core/main/file/folder-item/folder-vector-menu.tsx:1-201]()

---

## Interactive Features

### Drag and Drop
The `FileManager` handles both internal moves and external file imports.

- **Internal Move**: Drags a file path and renames it to the target directory [src/app/core/main/file/file-manager.tsx:60-89]().
- **External Import**: Accepts `.md` and image files. Files are sanitized and written to the workspace root [src/app/core/main/file/file-manager.tsx:91-139]().

### Workspace Management
The `FileFooter` component allows users to switch between different workspaces and maintains a history of recently used directories [src/app/core/main/file/file-footer.tsx:24-151]().

```mermaid
graph LR
    Footer["FileFooter"]
    Selector["Workspace Selector"]
    Sort["Sort Controls"]
    Cloud["Cloud Toggle"]
    
    Footer --> Selector
    Footer --> Sort
    Footer --> Cloud
    
    Selector --> |"Switch"| Store["setWorkspacePath()"]
    Store --> Refresh["loadFileTree()"]
```

Sources: [src/app/core/main/file/file-footer.tsx:24-151](), [src/lib/workspace-name.ts:1-13]()

### Note Organization Integration
The `OrganizeNotes` component integrates with the file system by generating new Markdown files from AI-processed fragments ("marks"). It creates a new file with a timestamped name (e.g., `整理笔记_123456.md`) and sets it as the active article [src/app/core/main/mark/organize-notes.tsx:144-160]().

Sources: [src/app/core/main/mark/organize-notes.tsx:132-172]()

---

# Page: Markdown Editor

# Markdown Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/core/main/chat/onboarding-typing.ts](src/app/core/main/chat/onboarding-typing.ts)
- [src/app/core/main/editor/empty-state-actions.ts](src/app/core/main/editor/empty-state-actions.ts)
- [src/app/core/main/editor/empty-state.tsx](src/app/core/main/editor/empty-state.tsx)
- [src/app/core/main/editor/markdown/md-editor-wrapper.tsx](src/app/core/main/editor/markdown/md-editor-wrapper.tsx)
- [src/app/core/main/editor/markdown/outline.tsx](src/app/core/main/editor/markdown/outline.tsx)
- [src/app/core/main/editor/markdown/slash-command/suggestion.tsx](src/app/core/main/editor/markdown/slash-command/suggestion.tsx)
- [src/app/core/main/editor/markdown/style.css](src/app/core/main/editor/markdown/style.css)
- [src/app/core/main/editor/markdown/tiptap-editor.tsx](src/app/core/main/editor/markdown/tiptap-editor.tsx)
- [src/app/core/main/editor/tab-bar.tsx](src/app/core/main/editor/tab-bar.tsx)
- [src/app/core/main/file/index.tsx](src/app/core/main/file/index.tsx)
- [src/app/core/setting/editor/outline.tsx](src/app/core/setting/editor/outline.tsx)
- [src/app/core/setting/editor/page.tsx](src/app/core/setting/editor/page.tsx)
- [src/app/core/setting/editor/show-undo-redo.tsx](src/app/core/setting/editor/show-undo-redo.tsx)
- [src/components/ui/diff-viewer.tsx](src/components/ui/diff-viewer.tsx)
- [src/lib/agent/react-diff-helpers.ts](src/lib/agent/react-diff-helpers.ts)
- [src/lib/editor-layout-styles.ts](src/lib/editor-layout-styles.ts)
- [src/lib/emitter.ts](src/lib/emitter.ts)
- [src/lib/is-editable-keyboard-target.ts](src/lib/is-editable-keyboard-target.ts)
- [src/lib/outline-preferences.ts](src/lib/outline-preferences.ts)
- [src/lib/outline-styles.ts](src/lib/outline-styles.ts)

</details>



## Purpose and Scope

The Markdown Editor is the core editing component of NoteGen's Writing Module. It provides a structured document editing system based on the **TipTap** framework (migrated from Vditor), featuring AI-powered inline completion, a responsive toolbar, document outline navigation, and an event-driven architecture. The editor handles markdown persistence, image management, and real-time AI assistance within a Tauri-based desktop environment.

---

## Component Architecture

The editor is structured as a wrapper-based architecture where `MdEditor` (the container) manages file loading and lifecycle, while `TipTapEditor` handles the rendering and editing logic.

### Editor Hierarchy and Dependencies

```mermaid
graph TB
    MdEditor["MdEditor Wrapper<br/>(md-editor-wrapper.tsx)"]
    
    subgraph "Core Editor"
        TipTapEditor["TipTapEditor Component<br/>(tiptap-editor.tsx)"]
        useEditor["useEditor Hook<br/>(Tiptap Core)"]
    end
    
    subgraph "Feature Extensions"
        SlashCommand["SlashCommand<br/>(suggestion.tsx)"]
        Outline["Outline Component<br/>(outline.tsx)"]
        AiSuggestion["AISuggestion<br/>(ai-suggestion.tsx)"]
        Mermaid["MermaidDiagram<br/>(mermaid-extension.ts)"]
        Math["MathExtension<br/>(math-extension.ts)"]
    end
    
    subgraph "State & Events"
        ArticleStore["useArticleStore<br/>(article.ts)"]
        Emitter["Emitter<br/>(emitter.ts)"]
        SettingStore["useSettingStore<br/>(setting.ts)"]
    end
    
    MdEditor --> TipTapEditor
    TipTapEditor --> useEditor
    TipTapEditor --> SlashCommand
    TipTapEditor --> Outline
    TipTapEditor --> AiSuggestion
    TipTapEditor --> Emitter
    TipTapEditor --> ArticleStore
    TipTapEditor --> SettingStore
    useEditor --> Mermaid
    useEditor --> Math
```

**Sources:** [src/app/core/main/editor/markdown/md-editor-wrapper.tsx:1-47](), [src/app/core/main/editor/markdown/tiptap-editor.tsx:1-71]()

---

## Editor Initialization and Content Flow

The initialization process involves loading content from the file system or cache and mounting the TipTap instance with a suite of extensions.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Wrapper as MdEditor Wrapper
    participant Store as ArticleStore
    participant FS as @tauri-apps/plugin-fs
    participant Editor as TipTapEditor
    
    Wrapper->>Store: Check activeFilePath
    Wrapper->>FS: readTextFile(path)
    FS-->>Wrapper: markdown content
    Wrapper->>Editor: Pass initialContent
    Editor->>Editor: useEditor() with Extensions
    Note over Editor: StarterKit, Markdown, Math, Mermaid,<br/>SlashCommand, SearchAndReplace
    Editor-->>Wrapper: onEditorReady(editor)
    Wrapper->>Wrapper: setIsLoading(false)
```

**Key Extensions:**
*   **Markdown:** Handles the conversion between TipTap's JSON structure and Markdown strings [src/app/core/main/editor/markdown/tiptap-editor.tsx:21-21]().
*   **PasteMarkdown:** A custom extension that uses heuristics (`looksLikeMarkdown`) to detect if pasted text should be parsed as markdown [src/app/core/main/editor/markdown/tiptap-editor.tsx:76-135]().
*   **Lowlight:** Provides syntax highlighting for code blocks [src/app/core/main/editor/markdown/tiptap-editor.tsx:20-20]().
*   **UniqueId:** Assigns IDs to nodes for stable tracking [src/app/core/main/editor/markdown/tiptap-editor.tsx:23-23]().

**Sources:** [src/app/core/main/editor/markdown/md-editor-wrapper.tsx:154-185](), [src/app/core/main/editor/markdown/tiptap-editor.tsx:3-30]()

---

## AI-Powered Editing System

The editor integrates deeply with AI services for content generation, polishing, and completion.

### AI Completion and Streaming

The editor uses a streaming architecture to insert AI-generated text in real-time. It supports "Continue", "Polish", "Concise", and "Translate" operations.

```mermaid
graph LR
    subgraph "Trigger"
        Slash["Slash Command"]
        Toolbar["Toolbar Extension"]
        Emitter["Emitter Event"]
    end
    
    subgraph "AI Pipeline"
        Fetch["fetchCompletionStream<br/>(completion.ts)"]
        Stream["Streaming Response"]
    end
    
    subgraph "Editor Insertion"
        Insert["editor.commands.insertContent"]
        Diff["react-diff-helpers.ts<br/>replaceLinesInRange"]
    end
    
    Trigger --> Fetch
    Fetch --> Stream
    Stream --> Insert
    Stream --> Diff
```

**Key Implementation Details:**
*   **Slash Commands:** Typing `/` triggers a suggestion menu for AI actions like "Continue" [src/app/core/main/editor/markdown/slash-command/suggestion.tsx:214-221]().
*   **Streaming State:** The `editor-ai-streaming` event notifies the UI to show loading states or termination buttons [src/lib/emitter.ts:37-37]().
*   **Diffing:** For "Polish" or "Rewrite" tasks, the system uses `replaceLinesInRange` to apply changes precisely [src/app/core/main/editor/markdown/tiptap-editor.tsx:40-40]().

**Sources:** [src/app/core/main/editor/markdown/tiptap-editor.tsx:49-53](), [src/app/core/main/editor/markdown/slash-command/suggestion.tsx:32-61](), [src/lib/emitter.ts:81-108]()

---

## Responsive Toolbar and UI Controls

The editor UI adapts to both desktop and mobile environments, providing contextual controls.

### Desktop vs. Mobile Interface

| Feature | Desktop Implementation | Mobile Implementation |
| :--- | :--- | :--- |
| **Toolbar** | Fixed/Floating top toolbar | `MobileEditorContextBar` at bottom [src/app/core/main/editor/markdown/tiptap-editor.tsx:64-64]() |
| **Outline** | Side panel (Left/Right) [src/lib/outline-styles.ts:4-17]() | Bottom Drawer [src/app/core/main/editor/markdown/outline.tsx:9-13]() |
| **Menu** | Bubble Menu on selection [src/app/core/main/editor/markdown/tiptap-editor.tsx:41-41]() | `MobileEditorMoreSheet` [src/app/core/main/editor/markdown/tiptap-editor.tsx:65-65]() |

### Document Outline Navigation

The `Outline` component extracts headings from the TipTap document and synchronizes the active heading with the scroll position.

```mermaid
graph TD
    Doc["editor.state.doc"]
    Extract["extractHeadings()"]
    Scroll["Scroll Event"]
    Active["findActiveHeadingByScroll()"]
    UI["Render OutlineItems"]
    
    Doc --> Extract
    Extract --> UI
    Scroll --> Active
    Active --> UI
```

**Sources:** [src/app/core/main/editor/markdown/outline.tsx:136-161](), [src/app/core/main/editor/markdown/outline.tsx:223-260]()

---

## Event-Driven Architecture

The editor communicates with the rest of the application via a global `emitter`. This allows external modules (like the Chat Agent or File Manager) to manipulate the editor without direct coupling.

### Global Editor Events

| Event Name | Purpose | Source |
| :--- | :--- | :--- |
| `editor-get-content` | Requests the current markdown, text, and word count | [src/lib/emitter.ts:112-112]() |
| `editor-insert` | Inserts content at the current cursor position | [src/lib/emitter.ts:113-113]() |
| `editor-replace` | Replaces a specific range or line with new content | [src/lib/emitter.ts:119-128]() |
| `editor-undo-redo-changed` | Notifies UI to update Undo/Redo button states | [src/lib/emitter.ts:118-118]() |
| `sync-content-updated` | Updates editor content after a Git pull | [src/lib/emitter.ts:51-51]() |

**Sources:** [src/lib/emitter.ts:110-131](), [src/app/core/main/editor/tab-bar.tsx:226-248]()

---

## Image Management and Assets

Images are handled via the `handleImageUpload` utility, which supports local workspace storage and Tauri asset protocol resolution.

1.  **Paste/Drop:** Images pasted into the editor trigger `handleImageUpload` [src/app/core/main/editor/markdown/tiptap-editor.tsx:34-34]().
2.  **Path Resolution:** Markdown paths (e.g., `./assets/img.png`) are resolved to full system paths using `resolveImagePathFromMarkdown` [src/app/core/main/editor/markdown/tiptap-editor.tsx:37-37]().
3.  **Asset Protocol:** Tauri's `convertFileSrc` (wrapped in `convertImageByWorkspace`) converts local paths to `asset://` URLs for rendering in the webview [src/app/core/main/editor/markdown/tiptap-editor.tsx:36-36]().

**Sources:** [src/app/core/main/editor/markdown/tiptap-editor.tsx:34-37](), [src/app/core/main/editor/markdown/tiptap-editor.tsx:58-58]()

---

## Settings and Customization

Editor behavior is controlled via `useSettingStore` and the `EditorSettingPage`.

*   **Centered Content:** Adjusts the editor width for a focused writing experience [src/lib/editor-layout-styles.ts:17-19]().
*   **Undo/Redo Visibility:** Toggles the display of history controls in the tab bar [src/app/core/setting/editor/show-undo-redo.tsx:1-10]().
*   **Outline Preferences:** Users can toggle the outline and choose its position (Left/Right) [src/app/core/setting/editor/outline.tsx:1-10]().

**Sources:** [src/app/core/setting/editor/page.tsx:10-21](), [src/lib/outline-preferences.ts:1-15]()

---

# Page: AI Toolbar Extensions

# AI Toolbar Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/keywords.rs](src-tauri/src/keywords.rs)
- [src/app/core/main/editor/markdown/ai-suggestion-floating.tsx](src/app/core/main/editor/markdown/ai-suggestion-floating.tsx)
- [src/app/core/main/editor/markdown/bubble-menu.tsx](src/app/core/main/editor/markdown/bubble-menu.tsx)
- [src/app/core/main/editor/markdown/md-editor-wrapper.tsx](src/app/core/main/editor/markdown/md-editor-wrapper.tsx)
- [src/app/core/main/editor/markdown/tiptap-editor.tsx](src/app/core/main/editor/markdown/tiptap-editor.tsx)
- [src/hooks/use-toolbar-shortcuts.ts](src/hooks/use-toolbar-shortcuts.ts)
- [src/lib/ai/description.ts](src/lib/ai/description.ts)
- [src/lib/ai/rewrite.ts](src/lib/ai/rewrite.ts)
- [src/lib/ai/sanitize.ts](src/lib/ai/sanitize.ts)
- [src/lib/ai/translate.ts](src/lib/ai/translate.ts)
- [src/lib/emitter.ts](src/lib/emitter.ts)
- [src/lib/toolbar-shortcuts.ts](src/lib/toolbar-shortcuts.ts)

</details>



This document covers the AI-powered toolbar extensions that enhance the markdown editor in NoteGen's Writing Module. These extensions provide intelligent text manipulation capabilities through integration with various AI models and services, primarily utilizing the Tiptap editor framework.

The AI toolbar extensions consist of two main categories: persistent custom toolbar tools and contextual bubble menus that appear on text selection. For general markdown editor functionality, see [Markdown Editor (3.2.2)](). For AI service configuration, see [AI Service Architecture (4.1)]().

## System Architecture

The AI toolbar extensions are integrated into the `TipTapEditor` component and communicate via a centralized event emitter system.

### Component Structure

```mermaid
graph TB
    subgraph EditorModule["TipTapEditor Component"]
        TiptapCore["Tiptap Editor Instance"]
        BubbleMenu["BubbleMenu"]
        AISuggestion["AISuggestionFloating"]
        SlashCommand["SlashCommand"]
    end
    
    subgraph ToolbarExtensions["Toolbar Extensions"]
        Continue["toolbar-continue"]
        Translation["toolbar-translation"]
        Mark["toolbar-mark"]
    end
    
    subgraph BubbleMenuActions["Bubble Menu Actions"]
        Polish["onAIPolish"]
        Concise["onAIConcise"]
        Expand["onAIExpand"]
        Translate["onAITranslate"]
    end
    
    subgraph AIServices["AI Library (src/lib/ai/*)"]
        fetchAiPolishStream["fetchAiPolishStream"]
        fetchAiTranslateStream["fetchAiTranslateStream"]
        fetchCompletionStream["fetchCompletionStream"]
    end
    
    subgraph EventSystem["Event System (mitt)"]
        emitter["emitter"]
    end
    
    TiptapCore --> BubbleMenu
    TiptapCore --> AISuggestion
    
    emitter -- "trigger" --> Continue
    emitter -- "trigger" --> Translation
    
    BubbleMenuActions --> AIServices
    AIServices -- "stream" --> AISuggestion
    AISuggestion -- "insert" --> TiptapCore
```

Sources: [src/app/core/main/editor/markdown/tiptap-editor.tsx:41-53](), [src/lib/emitter.ts:67-71](), [src/app/core/main/editor/markdown/bubble-menu.tsx:40-56]()

### Data Flow: AI Rewrite Pipeline

The rewrite pipeline (Polish, Concise, Expand) follows a streaming data flow from the AI provider to a floating suggestion UI before final insertion into the document.

```mermaid
graph LR
    subgraph UI["User Interface"]
        Selection["Text Selection"]
        BubbleBtn["Bubble Menu Button"]
    end
    
    subgraph Logic["AI Logic"]
        RewriteFn["fetchAiPolishStream (rewrite.ts)"]
        Processor["createAiStreamContentProcessor (sanitize.ts)"]
    end
    
    subgraph Feedback["Visual Feedback"]
        FloatingUI["AISuggestionFloating"]
        Thinking["Thinking Content"]
    end
    
    Selection --> BubbleBtn
    BubbleBtn --> RewriteFn
    RewriteFn --> Processor
    Processor -- "onThinkingUpdate" --> Thinking
    Processor -- "onChunk" --> FloatingUI
    FloatingUI -- "Apply" --> Editor["Tiptap Editor"]
```

Sources: [src/lib/ai/rewrite.ts:123-147](), [src/lib/ai/sanitize.ts:75-82](), [src/app/core/main/editor/markdown/ai-suggestion-floating.tsx:136-164]()

## Contextual Bubble Menu

The `BubbleMenu` appears when text is selected, offering formatting and AI-powered transformations.

### AI Rewrite Tools
The bubble menu provides three primary rewrite functions via `src/lib/ai/rewrite.ts`:
*   **Polish**: Improves prose quality while preserving meaning. [src/lib/ai/rewrite.ts:123-128]()
*   **Concise**: Shortens text to be more brief. [src/lib/ai/rewrite.ts:205-210]()
*   **Expand**: Adds detail and elaboration. [src/lib/ai/rewrite.ts:287-292]()

### Translation Submenu
The translation tool supports a list of popular languages and custom language input.
*   **Logic**: Uses `fetchAiTranslateStream` to stream the translation. [src/lib/ai/translate.ts:40-46]()
*   **UI**: Includes a nested menu for language selection (`POPULAR_LANGUAGES`). [src/app/core/main/editor/markdown/bubble-menu.tsx:28-38]()
*   **Prompting**: Instructs the AI to maintain original formatting and markdown syntax. [src/lib/ai/translate.ts:54-55]()

## AI Suggestion & Streaming

The `AISuggestionFloating` component manages the state of AI-generated content before it is committed to the editor.

### Features
*   **Thinking Process**: Displays the AI's "reasoning" or "thinking" tokens (e.g., from DeepSeek or similar models) in an expandable section. [src/app/core/main/editor/markdown/ai-suggestion-floating.tsx:64-65]()
*   **Sanitization**: Uses `createAiStreamContentProcessor` to separate `<think>` tags from the actual output content. [src/lib/ai/sanitize.ts:75-80]()
*   **Positioning**: Calculates its coordinates based on the editor's scroll container and the text selection bounds. [src/app/core/main/editor/markdown/ai-suggestion-floating.tsx:29-55]()
*   **Abort Support**: Allows users to terminate a stream mid-generation via an `AbortController`. [src/app/core/main/editor/markdown/ai-suggestion-floating.tsx:66-82]()

Sources: [src/app/core/main/editor/markdown/ai-suggestion-floating.tsx:1-220](), [src/lib/ai/sanitize.ts:1-148]()

## Toolbar & Shortcut Integration

AI features are also accessible via global shortcuts and the main application toolbar.

### Shortcut Resolution
The system maps numeric shortcuts (e.g., `Alt+1`, `Cmd+2`) to toolbar items based on the user's configuration.
*   **Platform Detection**: Adjusts modifiers between `metaKey` (macOS) and `altKey` (Windows/Linux). [src/hooks/use-toolbar-shortcuts.ts:15-28]()
*   **Event Dispatch**: Emits events like `toolbar-shortcut-recording` or `toolbar-continue` based on the configured order. [src/hooks/use-toolbar-shortcuts.ts:40-54]()

### Key AI Toolbar Events
| Event | Function | Source |
| :--- | :--- | :--- |
| `toolbar-continue` | Triggers AI completion from the current cursor. | [src/lib/emitter.ts:68]() |
| `toolbar-translation` | Opens the translation interface. | [src/lib/emitter.ts:70]() |
| `toolbar-mark` | Opens the mark insertion panel. | [src/lib/emitter.ts:67]() |
| `toolbar-question` | Triggers a contextual AI query. | [src/lib/emitter.ts:69]() |

Sources: [src/hooks/use-toolbar-shortcuts.ts:1-90](), [src/lib/toolbar-shortcuts.ts:12-35](), [src/lib/emitter.ts:67-71]()

## Implementation Patterns

### Streaming Processor Pattern
To handle modern LLMs that output reasoning tags, NoteGen uses a lookback-buffer strategy:
1.  **Buffer**: `STREAM_LOOKBACK` (32 characters) is used to detect partial tags like `<thi`. [src/lib/ai/sanitize.ts:1-3]()
2.  **Separation**: The processor identifies content inside `<think>` tags and routes it to `onThinkingUpdate`, while other text goes to `onChunk`. [src/lib/ai/sanitize.ts:82-132]()
3.  **Finalization**: `flush()` ensures any remaining text in the buffer is emitted when the stream ends. [src/lib/ai/sanitize.ts:134-147]()

### Editor Interaction Pattern
When an AI suggestion is "Accepted":
1.  The `AISuggestionFloating` component calls `editor.chain()`.
2.  It deletes the original selection (if any).
3.  It inserts the `suggestedText`.
4.  It focuses the editor.

Sources: [src/app/core/main/editor/markdown/ai-suggestion-floating.tsx:210-218]()

---

# Page: Document Synchronization

# Document Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/core/main/editor/markdown/sync/conflict-dialog.tsx](src/app/core/main/editor/markdown/sync/conflict-dialog.tsx)
- [src/app/core/main/editor/markdown/sync/history-sheet.tsx](src/app/core/main/editor/markdown/sync/history-sheet.tsx)
- [src/app/core/main/editor/markdown/sync/pull-button.tsx](src/app/core/main/editor/markdown/sync/pull-button.tsx)
- [src/app/core/main/editor/markdown/sync/sync-button.tsx](src/app/core/main/editor/markdown/sync/sync-button.tsx)
- [src/app/core/main/file/folder-item/sync-folder.tsx](src/app/core/main/file/folder-item/sync-folder.tsx)
- [src/hooks/use-sync-settings.ts](src/hooks/use-sync-settings.ts)
- [src/lib/sync/auto-sync.ts](src/lib/sync/auto-sync.ts)
- [src/lib/sync/folder-sync-helper.ts](src/lib/sync/folder-sync-helper.ts)
- [src/lib/sync/folder-sync-payload.ts](src/lib/sync/folder-sync-payload.ts)
- [src/lib/sync/folder-sync.ts](src/lib/sync/folder-sync.ts)
- [src/lib/sync/gitea.ts](src/lib/sync/gitea.ts)
- [src/lib/sync/gitlab.ts](src/lib/sync/gitlab.ts)
- [src/lib/sync/sync-manager.ts](src/lib/sync/sync-manager.ts)
- [src/lib/sync/sync-push-queue.ts](src/lib/sync/sync-push-queue.ts)

</details>



This document covers the document synchronization system within NoteGen's Writing Module, which enables automatic and manual synchronization of markdown files to cloud providers. The system supports Git-based providers (GitHub, Gitee, GitLab, Gitea) and storage-based providers (S3, WebDAV), providing version history management and conflict resolution.

## System Overview

The document synchronization system operates at the individual file level, uploading markdown documents to configured repositories whenever content changes occur. It utilizes a background queue system to manage uploads without blocking the user interface.

```mermaid
graph TB
    subgraph "Editor Layer"
        TiptapEditor["Tiptap Editor"]
        EditorEvents["emitter.emit('article-saved')"]
    end
    
    subgraph "Sync Management"
        SyncPushQueue["SyncPushQueue Class"]
        AutoSyncHandler["auto-sync.ts Logic"]
        ConflictResolution["conflict-resolution.ts"]
    end
    
    subgraph "Provider Modules"
        GitHubLib["github.ts"]
        GiteeLib["gitee.ts"]
        GitLabLib["gitlab.ts"]
        GiteaLib["gitea.ts"]
        S3Lib["s3.ts"]
        WebDAVLib["webdav.ts"]
    end
    
    subgraph "Storage & Config"
        TauriStore["store.json (Settings)"]
        FileSystem["@tauri-apps/plugin-fs"]
    end
    
    TiptapEditor --> EditorEvents
    EditorEvents --> SyncPushQueue
    SyncPushQueue --> AutoSyncHandler
    AutoSyncHandler --> GitHubLib
    AutoSyncHandler --> GiteeLib
    AutoSyncHandler --> GitLabLib
    AutoSyncHandler --> GiteaLib
    AutoSyncHandler --> S3Lib
    AutoSyncHandler --> WebDAVLib
    
    AutoSyncHandler --> ConflictResolution
    AutoSyncHandler --> TauriStore
    AutoSyncHandler --> FileSystem
    
    style SyncPushQueue fill:#e1f5fe
    style AutoSyncHandler fill:#e8f5e8
    style ConflictResolution fill:#fff3e0
```

**Sources:** [src/lib/sync/sync-push-queue.ts:63-91](), [src/lib/sync/auto-sync.ts:1-26](), [src/lib/sync/sync-manager.ts:103-117]()

## Manual Synchronization

Manual synchronization is triggered through the `SyncButton` or `PullButton` components in the editor toolbar. The system differentiates between "Pushing" (uploading local changes) and "Pulling" (fetching remote updates).

### Push Process Flow
The `SyncButton` handles manual uploads by reading the file from the local workspace and invoking the provider-specific upload function.

```mermaid
flowchart TD
    TriggerPush["User clicks SyncButton"]
    ReadConfig["Load primaryBackupMethod from store.json"]
    GetContent["readTextFile from local path"]
    GenMsg["generateCommitMessage via AI"]
    GetSHA["Get remote file SHA (Git providers)"]
    Upload["Call provider.uploadFile()"]
    Notify["emitter.emit('sync-push-completed')"]
    
    TriggerPush --> ReadConfig
    ReadConfig --> GetContent
    GetContent --> GenMsg
    GenMsg --> GetSHA
    GetSHA --> Upload
    Upload --> Notify
```

**Sources:** [src/app/core/main/editor/markdown/sync/sync-button.tsx:103-198](), [src/lib/sync/github.ts:133-172]()

### AI-Generated Commit Messages
When pushing to Git providers, the system can generate commit messages using AI. The `generateCommitMessage` function sends the first 1000 characters of the document to the configured AI model with a prompt to generate a concise summary.

**Sources:** [src/app/core/main/editor/markdown/sync/sync-button.tsx:87-100]()

## Automatic Synchronization

Automatic synchronization is managed by the `SyncPushQueue`, which implements an "Idle Threshold" strategy to avoid excessive API calls during active typing.

### Idle Threshold Logic
1.  **Input Detection**: The queue listens for `editor-input` and `article-saved` events [src/lib/sync/sync-push-queue.ts:98-107]().
2.  **Debouncing**: Every change resets a timer. The synchronization only triggers if the user has been idle for a duration defined by the `autoSync` setting (defaulting to several seconds) [src/lib/sync/sync-push-queue.ts:173-197]().
3.  **Queue Processing**: The `flush()` method groups tasks by path, ensuring only the latest version of a file is pushed if multiple changes occurred during the idle period [src/lib/sync/sync-push-queue.ts:203-219]().

**Sources:** [src/lib/sync/sync-push-queue.ts:69-82](), [src/lib/sync/sync-push-queue.ts:145-168]()

## Conflict Resolution

NoteGen implements a robust conflict detection system by comparing local file metadata with remote state.

### Detection Mechanism
The `compareFileVersions` function in `auto-sync.ts` evaluates the sync state:
- **`synced`**: Local SHA matches the recorded remote SHA.
- **`pull`**: Remote SHA has changed since the last sync.
- **`push`**: Local content has changed, but remote remains the same as the last recorded state.
- **`conflict`**: Both local and remote have changed independently.

### Conflict Handling
When a conflict is detected, the `ConflictDialog` component is presented to the user. It performs a line-by-line diff using a simple comparison algorithm to highlight additions and removals between the `localContent` (from Tiptap) and `remoteContent` (fetched via provider API).

| Action | Logic |
| :--- | :--- |
| **Keep Local** | Updates the local sync timestamp to match the remote, effectively "ignoring" the remote change until the next local save [src/app/core/main/editor/markdown/sync/conflict-dialog.tsx:106-122](). |
| **Keep Remote** | Overwrites the local file using `saveLocalFile` and updates the editor content via `editor.commands.setContent` [src/app/core/main/editor/markdown/sync/conflict-dialog.tsx:124-141](). |

**Sources:** [src/lib/sync/auto-sync.ts:107-155](), [src/app/core/main/editor/markdown/sync/conflict-dialog.tsx:27-67](), [src/app/core/main/editor/markdown/sync/pull-button.tsx:132-170]()

## Version History

The `HistorySheet` component allows users to browse and restore previous versions of a document by interacting with the Git provider's Commit API.

1.  **Fetching History**: The component calls provider-specific functions like `getGithubFileCommits` or `getGiteaFileCommits` [src/app/core/main/editor/markdown/sync/history-sheet.tsx:70-92]().
2.  **Normalization**: Commit data (SHA, message, author, date) is normalized into a standard `CommitInfo` interface [src/app/core/main/editor/markdown/sync/history-sheet.tsx:132-142]().
3.  **Restoration**: When a user selects a version, the system fetches the file content at that specific `commitSha`, saves it locally, and reloads the editor [src/app/core/main/editor/markdown/sync/history-sheet.tsx:165-200]().

**Sources:** [src/app/core/main/editor/markdown/sync/history-sheet.tsx:21-30](), [src/lib/sync/gitea.ts:246-258]()

## Folder Synchronization

Beyond individual file sync, NoteGen supports bulk synchronization of entire directories via the `FolderSync` class.

- **Collection**: Uses `collectMarkdownFiles` to find all `.md` files in a local path [src/lib/sync/folder-sync.ts:46]().
- **Batching**:
    - **GitHub**: Uses the Trees API to create a single commit with multiple blobs [src/lib/sync/folder-sync.ts:198-230]().
    - **GitLab**: Uses the Commits API with an array of `actions` (create/update) [src/lib/sync/folder-sync-payload.ts:45-52]().
    - **Gitea/Gitee**: Typically falls back to sequential uploads if batch APIs are unavailable [src/lib/sync/folder-sync.ts:102-110]().

**Sources:** [src/lib/sync/folder-sync.ts:40-155](), [src/app/core/main/file/folder-item/sync-folder.tsx:16-46]()

---

# Page: Image Management

# Image Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/core/main/chat/image-attachments.tsx](src/app/core/main/chat/image-attachments.tsx)
- [src/app/core/main/editor/editor-layout.tsx](src/app/core/main/editor/editor-layout.tsx)
- [src/app/core/main/editor/image/image-editor.tsx](src/app/core/main/editor/image/image-editor.tsx)
- [src/app/core/main/editor/markdown/markdown-paragraph.ts](src/app/core/main/editor/markdown/markdown-paragraph.ts)
- [src/app/core/main/mark/control-scan.tsx](src/app/core/main/mark/control-scan.tsx)
- [src/app/core/setting/imageHosting/page.tsx](src/app/core/setting/imageHosting/page.tsx)
- [src/app/core/setting/imageHosting/smms.tsx](src/app/core/setting/imageHosting/smms.tsx)
- [src/components/image-viewer.tsx](src/components/image-viewer.tsx)
- [src/components/local-image.tsx](src/components/local-image.tsx)
- [src/components/photo-preview-provider.tsx](src/components/photo-preview-provider.tsx)
- [src/lib/image-handler.ts](src/lib/image-handler.ts)
- [src/lib/image-hosting-config.ts](src/lib/image-hosting-config.ts)
- [src/lib/imageHosting/github.ts](src/lib/imageHosting/github.ts)
- [src/lib/imageHosting/index.ts](src/lib/imageHosting/index.ts)
- [src/lib/imageHosting/s3.ts](src/lib/imageHosting/s3.ts)
- [src/lib/imageHosting/smms.ts](src/lib/imageHosting/smms.ts)
- [src/lib/markdown-image-path.ts](src/lib/markdown-image-path.ts)
- [src/lib/writing-assets-path.ts](src/lib/writing-assets-path.ts)
- [src/stores/imageHosting.ts](src/stores/imageHosting.ts)

</details>



The Image Management system handles image rendering, local storage, path conversion, and integration with external image hosting services. Images are stored locally in the application data directory and can optionally be uploaded to image hosting providers (GitHub, SM.MS, PicGo, or S3). The system provides automatic path conversion for Tauri's security model and supports both local and remote image sources.

## Architecture Overview

The Image Management system operates across three layers: local storage in `BaseDirectory.AppData`, path conversion for secure access, and optional cloud hosting integration.

```mermaid
graph TB
    subgraph "Image Sources"
        UserUpload["User Image Upload"]
        Screenshot["Screenshot Capture"]
        ClipboardImage["Clipboard Detection"]
    end
    
    subgraph "Local Storage"
        ImageDir["AppData/image/<br/>User-uploaded images"]
        ScreenshotDir["AppData/screenshot/<br/>Screen captures"]
        TauriFS["tauri_plugin_fs<br/>File System Access"]
    end
    
    subgraph "Path Conversion"
        ConvertFileSrc["convertFileSrc()<br/>Tauri Core API"]
        ConvertImage["convertImage()<br/>Custom Utility"]
    end
    
    subgraph "Rendering"
        LocalImage["LocalImage Component"]
        NextImage["Next.js Image"]
    end
    
    subgraph "Image Hosting"
        UploadImage["uploadImage()"]
        GithubHosting["GitHub Repository"]
        S3Hosting["S3 Bucket"]
        SmmsHosting["SM.MS Service"]
    end
    
    UserUpload --> TauriFS
    Screenshot --> TauriFS
    ClipboardImage --> TauriFS
    
    TauriFS --> ImageDir
    TauriFS --> ScreenshotDir
    
    ImageDir --> ConvertImage
    ScreenshotDir --> ConvertImage
    ConvertImage --> ConvertFileSrc
    ConvertFileSrc --> LocalImage
    
    LocalImage --> NextImage
    
    TauriFS --> UploadImage
    UploadImage --> GithubHosting
    UploadImage --> S3Hosting
    UploadImage --> SmmsHosting
```

**Sources:** [src/components/local-image.tsx:1-29](), [src/lib/imageHosting/index.ts:1-43](), [src/app/core/main/mark/control-scan.tsx:105-164]()

## Local Storage and Path Conversion

Images are stored locally in the application data directory. When rendering, these local paths must be converted to URLs that the webview can resolve.

### LocalImage Component
The `LocalImage` component is the primary interface for rendering images. It dynamically detects if a source is a remote URL or a local path and applies necessary transformations.

```mermaid
graph TB
    LocalImage["LocalImage Component"]
    LocalImage --> CheckSrc["Check src.includes('http')"]
    CheckSrc -->|Yes| SetRemote["setLocalSrc(src)"]
    CheckSrc -->|No| Convert["convertImage(src)"]
    Convert --> SetLocal["setLocalSrc(webviewUrl)"]
    SetRemote --> Render["Next.js Image"]
    SetLocal --> Render
```

**Sources:** [src/components/local-image.tsx:6-28]()

### Image Editor and Manipulation
The `ImageEditor` component provides client-side image manipulation capabilities using `react-advanced-cropper`. It allows users to rotate, flip, zoom, and crop images directly within the application.

- **Loading**: Reads raw image data using `@tauri-apps/plugin-fs` [src/app/core/main/editor/image/image-editor.tsx:85-125]().
- **Transformation**: Uses HTML5 Canvas to apply rotations and flips [src/app/core/main/editor/image/image-editor.tsx:127-161]().
- **Saving**: Writes the transformed `Uint8Array` back to the file system, replacing the original file [src/app/core/main/editor/image/image-editor.tsx:222-260]().

## Image Hosting Services

NoteGen supports several image hosting providers. This is configured via the `useImageRepo` setting and the `mainImageHosting` provider selection.

### Supported Providers
The system uses a strategy pattern to handle different hosting services through the `uploadImage` entry point [src/lib/imageHosting/index.ts:8-43]().

| Provider | Implementation | Configuration Store Key |
|----------|----------------|-------------------------|
| **GitHub** | `uploadImageByGithub` | `githubImageAccessToken`, `githubImageUsername` |
| **SM.MS** | `uploadImageBySmms` | `smms` (token) |
| **PicGo** | `uploadImageByPicgo` | `picgo` (endpoint) |
| **S3** | `uploadImageByS3` | `s3Config` |

**Sources:** [src/lib/imageHosting/index.ts:31-42](), [src/lib/imageHosting/github.ts:89-98](), [src/app/core/setting/imageHosting/smms.tsx:24-38]()

### GitHub Hosting Workflow
GitHub hosting is a popular choice that can optionally use jsDelivr as a CDN.

1. **Upload**: Converts the file to Base64 and performs a `PUT` request to the GitHub API [src/lib/imageHosting/github.ts:112-133]().
2. **CDN Purge**: If `jsdelivr` is enabled, the system calls the jsDelivr purge API to ensure the latest version is cached [src/lib/imageHosting/github.ts:139-144]().
3. **URL Generation**: Returns either the raw GitHub download URL or the jsDelivr CDN URL.

## Integration with Writing Module

In the Markdown editor, images are handled by the `handleImageUpload` utility. This function decides whether to upload to a cloud provider or save the file locally based on user settings.

### Image Upload Logic (`handleImageUpload`)
```mermaid
graph TD
    Start["handleImageUpload(file, activeFilePath)"] --> CheckConfig["isImageHostingConfigured()"]
    CheckConfig -->|True| CloudUpload["uploadImage(file)"]
    CheckConfig -->|False| LocalSave["saveImageLocally(file, activeFilePath)"]
    
    CloudUpload -->|Success| ReturnRemote["Return Remote URL"]
    CloudUpload -->|Failure| Error["Throw Error"]
    
    LocalSave --> GetRel["Calculate Relative Path"]
    GetRel --> SyncTree["syncImageIntoFileTree()"]
    SyncTree --> ReturnLocal["Return Local Path"]
```

**Sources:** [src/lib/image-handler.ts:28-74](), [src/lib/image-handler.ts:197-211]()

### Local Assets Directory
When saving locally, NoteGen organizes images into an assets directory (defaulting to `images/` or a user-defined path via `assetsPath` setting).
- The directory is relative to the Markdown file being edited [src/lib/image-handler.ts:123-124]().
- Images are assigned a UUID filename to avoid collisions [src/lib/image-handler.ts:87-88]().
- The `syncImageIntoFileTree` function ensures the new image appears in the application's sidebar without a full refresh [src/lib/image-handler.ts:149-168]().

## Screenshot and OCR Integration

The `ControlScan` component manages the screenshot workflow, which bridges image management with the Mark system and AI processing.

1. **Capture**: Invokes the Rust `screenshot` command [src/app/core/main/mark/control-scan.tsx:86]().
2. **Crop**: Uses `cropperjs` to allow users to select a specific area [src/app/core/main/mark/control-scan.tsx:70-83]().
3. **Storage**: Saves the crop to `screenshot/{uuid}.png` in `AppData` [src/app/core/main/mark/control-scan.tsx:114-116]().
4. **AI Processing**:
    - If `primaryImageMethod` is `vlm`, it sends the base64 image to a Vision Language Model [src/app/core/main/mark/control-scan.tsx:129-133]().
    - If `ocr` is selected, it runs local/remote OCR and then optionally uses an LLM to generate a description [src/app/core/main/mark/control-scan.tsx:135-142]().

**Sources:** [src/app/core/main/mark/control-scan.tsx:105-150]()

---

# Page: Search System

# Search System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/fuzzy_search.rs](src-tauri/src/fuzzy_search.rs)
- [src/app/core/layout.tsx](src/app/core/layout.tsx)
- [src/app/core/main/editor/markdown/search-navigation.ts](src/app/core/main/editor/markdown/search-navigation.ts)
- [src/app/globals.css](src/app/globals.css)
- [src/components/search-dialog.tsx](src/components/search-dialog.tsx)
- [src/components/ui/badge.tsx](src/components/ui/badge.tsx)
- [src/components/ui/command.tsx](src/components/ui/command.tsx)
- [src/components/ui/context-menu.tsx](src/components/ui/context-menu.tsx)
- [src/components/ui/dialog.tsx](src/components/ui/dialog.tsx)
- [src/lib/fuzzy-search.ts](src/lib/fuzzy-search.ts)
- [src/lib/search-utils.ts](src/lib/search-utils.ts)

</details>



The Search System provides fast, fuzzy text matching across files, marks, and other content within NoteGen. The implementation leverages a dual-layer approach: a lightweight TypeScript utility for combined exact/fuzzy matching and a high-performance Rust backend using parallel processing and the `SkimMatcherV2` algorithm to handle large datasets efficiently.

For file management operations, see [File Management](#3.2.1). For mark-based content organization, see [Mark System](#3.1.2).

---

## Purpose and Scope

The Search System enables users to quickly locate content by typing partial queries. It searches across multiple fields (title, description, path, article content) and returns ranked results with match highlighting. The system is designed to handle hundreds or thousands of items with sub-100ms response times through Rust-based parallel processing.

---

## Architecture Overview

The search system follows a client-server pattern where the TypeScript frontend invokes Rust backend commands through Tauri's IPC mechanism. Additionally, it provides a specialized `SearchDialog` component that integrates with application stores (`useArticleStore`, `useMarkStore`, `useTagStore`) to provide a unified search experience.

### System Component Diagram

```mermaid
graph TB
    subgraph "Frontend Layer"
        SearchDialog["SearchDialog Component<br/>src/components/search-dialog.tsx"]
        SearchUtils["search() Utility<br/>src/lib/search-utils.ts"]
        RustFuzzySearch["RustFuzzySearch Class<br/>src/lib/fuzzy-search.ts"]
    end
    
    subgraph "IPC Layer"
        TauriInvoke["invoke()<br/>@tauri-apps/api/core"]
    end
    
    subgraph "Rust Backend"
        FuzzySearchCmd["fuzzy_search()<br/>src-tauri/src/fuzzy_search.rs"]
        ParallelSearchCmd["fuzzy_search_parallel()<br/>src-tauri/src/fuzzy_search.rs"]
        SearchItemFn["search_item()<br/>internal function"]
        SkimMatcher["SkimMatcherV2<br/>fuzzy_matcher crate"]
        Rayon["rayon::par_iter()<br/>parallel processing"]
    end
    
    SearchDialog --> SearchUtils
    SearchDialog --> RustFuzzySearch
    RustFuzzySearch --> TauriInvoke
    TauriInvoke --> FuzzySearchCmd
    TauriInvoke --> ParallelSearchCmd
    FuzzySearchCmd --> SearchItemFn
    ParallelSearchCmd --> SearchItemFn
    SearchItemFn --> SkimMatcher
    ParallelSearchCmd --> Rayon
```

**Sources:** [src-tauri/src/fuzzy_search.rs:6-148](), [src/lib/fuzzy-search.ts:45-128](), [src/components/search-dialog.tsx:56-208]()

---

## Data Structures

### SearchItem Structure

The `SearchItem` struct represents a single searchable entity. It supports multiple content types (files, marks, tags) through optional fields.

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `id` | `Option<String>` | Unique identifier | `"mark_123"` |
| `desc` | `Option<String>` | Description text | Mark content, file description |
| `title` | `Option<String>` | Display title | File name, mark title |
| `article` | `Option<String>` | Full article content | Markdown file content |
| `url` | `Option<String>` | Associated URL | Link marks |
| `path` | `Option<String>` | File system path | `/docs/readme.md` |
| `search_type` | `Option<String>` | Content type | `"article"`, `"record"` |
| `score` | `Option<i64>` | Match score | Calculated by algorithm |
| `matches` | `Option<Vec<MatchInfo>>` | Highlight ranges | Match positions |

**Sources:** [src-tauri/src/fuzzy_search.rs:8-19]()

### MatchInfo Structure

The `MatchInfo` struct captures where matches occurred for highlighting purposes.

```rust
pub struct MatchInfo {
    pub key: String,           // Which field matched ("title", "desc", etc.)
    pub indices: Vec<[usize; 2]>, // Character position ranges
    pub value: String,         // The matched text
}
```

**Sources:** [src-tauri/src/fuzzy_search.rs:21-26]()

---

## Backend Implementation

### Search Algorithm

The search uses `SkimMatcherV2` from the `fuzzy_matcher` crate, which implements a sophisticated fuzzy matching algorithm similar to fzf (fuzzy finder).

#### search_item Function

The `search_item()` function [src-tauri/src/fuzzy_search.rs:36-93]() processes a single `SearchItem` against a query pattern:

1. **Field Iteration**: Searches across specified fields (`desc`, `title`, `article`, `path`, `search_type`).
2. **Score Calculation**: Uses `matcher.fuzzy_indices()` to get match score and character positions.
3. **Threshold Filtering**: Normalizes scores by pattern length and filters below threshold [src-tauri/src/fuzzy_search.rs:58-62]().
4. **Match Aggregation**: Collects all matching fields with their highlight ranges.
5. **Best Score**: Returns the highest score across all fields.

**Sources:** [src-tauri/src/fuzzy_search.rs:36-93]()

#### Command Exposure

Two Tauri commands expose the search functionality: `fuzzy_search` [src-tauri/src/fuzzy_search.rs:95-136]() and `fuzzy_search_parallel` [src-tauri/src/fuzzy_search.rs:138-148](). Both utilize `rayon` for parallel iteration over the item set.

---

## Parallel Processing

The search implementation uses `rayon` for parallel processing across CPU cores to ensure high performance even with large note collections.

### Parallel Search Flow Diagram

```mermaid
graph LR
    Items["Vec&lt;SearchItem&gt;<br/>Input Items"]
    ParIter["par_iter()<br/>rayon parallel iterator"]
    
    subgraph "Thread Pool"
        Worker1["search_item()<br/>CPU Core 1"]
        Worker2["search_item()<br/>CPU Core 2"]
        WorkerN["search_item()<br/>CPU Core N"]
    end
    
    FilterMap["filter_map()<br/>Filter matches"]
    Sort["sort_by_key()<br/>Reverse(score)"]
    Results["Vec&lt;FuzzySearchResult&gt;<br/>Sorted Output"]
    
    Items --> ParIter
    ParIter --> Worker1
    ParIter --> Worker2
    ParIter --> WorkerN
    Worker1 --> FilterMap
    Worker2 --> FilterMap
    WorkerN --> FilterMap
    FilterMap --> Sort
    Sort --> Results
```

**Sources:** [src-tauri/src/fuzzy_search.rs:110-120]()

---

## Frontend Integration

### SearchDialog Component

The `SearchDialog` [src/components/search-dialog.tsx:56-34]() is the primary UI entry point. It handles:
- **Hotkeys**: Triggered via `Cmd/Ctrl+F` [src/app/core/layout.tsx:124-142]().
- **Filtering**: Allows switching between "All", "Record" (Marks), and "Article" filters [src/components/search-dialog.tsx:62]().
- **Debouncing**: Uses `lodash-es/debounce` to limit search frequency to every 300ms [src/components/search-dialog.tsx:211-214]().

### search() Utility

For immediate feedback, the system uses a local `search()` utility [src/lib/search-utils.ts:146-204]() that:
1. Performs **Exact Matching** first via `findExactMatches` [src/lib/search-utils.ts:26-49]().
2. Falls back to **Fuzzy Matching** via `findFuzzyMatches` if no exact matches are found [src/lib/search-utils.ts:54-95]().
3. Calculates scores where titles have a 3x weight compared to content [src/lib/search-utils.ts:111-114]().

**Sources:** [src/lib/search-utils.ts:26-204](), [src/components/search-dialog.tsx:135-208]()

---

## Search Workflow

### End-to-End Search Flow

```mermaid
sequenceDiagram
    participant User
    participant SD as "SearchDialog"
    participant SU as "search-utils.ts"
    participant RS as "RustFuzzySearch"
    participant RB as "Rust Backend"
    
    User->>SD: Input "react hooks"
    SD->>SU: search(allItems, "react hooks")
    SU-->>SD: Return immediate local results
    
    Note over SD, RB: For complex or large-scale queries
    SD->>RS: searchParallel("react hooks")
    RS->>RB: invoke("fuzzy_search_parallel")
    RB->>RB: rayon::par_iter() + SkimMatcherV2
    RB-->>RS: Sorted Vec<FuzzySearchResult>
    RS-->>SD: EnhancedSearchResult[]
    SD->>User: Display highlighted results
```

**Sources:** [src/components/search-dialog.tsx:135-208](), [src/lib/fuzzy-search.ts:96-127](), [src-tauri/src/fuzzy_search.rs:139-148]()

---

## UI Integration

### Keyboard Shortcuts

The global search is integrated into the `RootLayout` [src/app/core/layout.tsx:30-185](). It listens for `Cmd+F` (macOS) or `Ctrl+F` (Windows/Linux) [src/app/core/layout.tsx:124](). If the focus is within the Markdown editor, it emits an `editor-search-trigger` [src/app/core/layout.tsx:134](); otherwise, it opens the global `SearchDialog` [src/app/core/layout.tsx:140]().

### Highlighting

Search results in the UI use a specialized `highlightText` function [src/components/search-dialog.tsx:78-111]() that wraps matches in `<mark>` tags with specific styling:
- **Light Mode**: `bg-yellow-200`
- **Dark Mode**: `bg-yellow-800`

**Sources:** [src/components/search-dialog.tsx:96](), [src/app/core/layout.tsx:124-142]()

---

## Performance Characteristics

- **Score Normalization**: Scores are divided by pattern length to prevent bias towards long queries [src-tauri/src/fuzzy_search.rs:58]().
- **Early Exit**: The backend filters results below a `threshold` (default 0.3) before sorting [src-tauri/src/fuzzy_search.rs:60-62]().
- **Parallelism**: Uses all available CPU cores via `rayon` for the `filter_map` and `collect` operations [src-tauri/src/fuzzy_search.rs:111-118]().

**Sources:** [src-tauri/src/fuzzy_search.rs:58-120](), [src/lib/fuzzy-search.ts:54]()

---

# Page: AI Integration

# AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/ai.rs](src-tauri/src/ai.rs)
- [src/app/core/setting/ai/create.tsx](src/app/core/setting/ai/create.tsx)
- [src/app/core/setting/ai/model-card.tsx](src/app/core/setting/ai/model-card.tsx)
- [src/app/core/setting/ai/modelSelect.tsx](src/app/core/setting/ai/modelSelect.tsx)
- [src/app/core/setting/ai/page.tsx](src/app/core/setting/ai/page.tsx)
- [src/app/core/setting/config.tsx](src/app/core/setting/config.tsx)
- [src/app/core/setting/page.tsx](src/app/core/setting/page.tsx)
- [src/lib/ai/chat.ts](src/lib/ai/chat.ts)
- [src/lib/ai/completion.ts](src/lib/ai/completion.ts)
- [src/lib/ai/embedding.ts](src/lib/ai/embedding.ts)
- [src/lib/ai/placeholder.ts](src/lib/ai/placeholder.ts)
- [src/lib/ai/provider-templates-runtime.ts](src/lib/ai/provider-templates-runtime.ts)
- [src/lib/ai/utils.ts](src/lib/ai/utils.ts)
- [src/lib/audio.ts](src/lib/audio.ts)

</details>



NoteGen implements a comprehensive AI system with multiple specialized models and advanced capabilities including Retrieval Augmented Generation (RAG) and Agentic tool calling. The AI integration spans across recording, writing, and search functions to provide intelligent assistance throughout the knowledge management workflow.

## Overview

The AI integration uses a multi-model architecture where specialized models handle specific tasks—from basic chat conversations to semantic search and multi-modal content generation. This design optimizes performance by using the most appropriate model for each specific use case.

### AI System Architecture

```mermaid
graph TD
    subgraph "User Interfaces (Natural Language Space)"
        UI_CHAT["Chat Interface"]
        UI_EDITOR["Markdown Editor"]
        UI_RECORD["Mark System"]
    end

    subgraph "AI Service Layer (Code Entity Space)"
        FETCH["fetchAi / fetchAiStream"]
        CLIENT["createOpenAIClient"]
        TAURI_CLIENT["invokeAiJson / invokeAiBinary"]
        UTILS["getAISettings / prepareMessages"]
    end

    subgraph "Specialized Model Configurations"
        MODEL_CHAT["primaryModel (Chat/General)"]
        MODEL_EMBED["embeddingModel (RAG)"] 
        MODEL_RERANK["rerankingModel (Search)"]
        MODEL_TTS["audioModel (TTS)"]
        MODEL_STT["sttModel (STT)"]
        MODEL_INSP["inspirationModel (Placeholders)"]
    end

    subgraph "External Providers"
        OPENAI["OpenAI / ChatGPT"]
        GEMINI["Google Gemini"]
        OLLAMA["Ollama (Local)"]
        OTHERS["SiliconFlow, Anthropic, etc."]
    end

    UI_CHAT --> UTILS
    UI_EDITOR --> UTILS
    UI_RECORD --> UTILS

    UTILS --> FETCH
    FETCH --> CLIENT
    CLIENT --> TAURI_CLIENT
    
    TAURI_CLIENT --> OPENAI
    TAURI_CLIENT --> GEMINI
    TAURI_CLIENT --> OLLAMA
    
    MODEL_CHAT -.-> FETCH
    MODEL_EMBED -.-> FETCH
    MODEL_RERANK -.-> FETCH
    MODEL_TTS -.-> FETCH
```

Sources: [src/lib/ai/chat.ts:10-63](), [src/lib/ai/utils.ts:33-79](), [src/lib/ai/tauri-client.ts:1-20](), [src/app/core/setting/config.tsx:108-139]()

## AI Service Architecture

The system supports a wide range of providers through an OpenAI-compatible interface. It allows users to define multiple `AiConfig` profiles, each containing a list of `ModelConfig` objects.

*   **Multi-Provider Support**: Built-in templates for OpenAI, Gemini, Ollama, and LM Studio [src/app/core/setting/config.tsx:149-176]().
*   **Model Selection**: Users can assign specific models from any provider to specialized roles (Chat, Embedding, TTS, etc.) [src/lib/ai/utils.ts:33-79]().
*   **Tauri-Backend Requests**: To bypass CORS and handle binary data (like TTS audio), AI requests are routed through a specialized Tauri-based HTTP client [src/lib/ai/tauri-client.ts:1-50]().

For details, see [AI Service Architecture](#4.1).

Sources: [src/app/core/setting/config.tsx:110-139](), [src/lib/ai/tauri-client.ts:1-50](), [src/app/core/setting/ai/page.tsx:33-137]()

## Context System and RAG

NoteGen enhances AI accuracy through a sophisticated context assembly pipeline that bridges user data with LLM prompts.

*   **Memory Context**: The system automatically retrieves relevant user memories and preferences using `contextLoader.getContextForQuery` and injects them into the system prompt [src/lib/ai/utils.ts:180-203]().
*   **RAG Pipeline**: Utilizes an `embeddingModel` to vectorize content and a `rerankingModel` to refine search results before they are provided as context [src/lib/ai/embedding.ts:149-202]().
*   **Multi-modal Context**: Supports image-to-text by converting local file paths to base64 and attaching them to the message payload [src/lib/ai/chat.ts:88-123]().

For details, see [Context System and RAG](#4.2).

Sources: [src/lib/ai/utils.ts:170-239](), [src/lib/ai/embedding.ts:149-258](), [src/lib/ai/chat.ts:88-123]()

## AI Features

The application leverages AI across three main functional areas:

### Core Capabilities
| Feature | Implementation | Code Reference |
|---------|----------------|----------------|
| **Chat & Tools** | Supports streaming responses and MCP (Model Context Protocol) tool calling. | [src/lib/ai/chat.ts:53-63]() |
| **Voice (TTS/STT)** | Converts text to speech via AI models or system API; transcribes audio to text. | [src/lib/audio.ts:83-157]() |
| **Smart UI** | Generates dynamic input placeholders and "Quick Prompts" based on current context. | [src/lib/ai/placeholder.ts:44-98]() |
| **Editor Tools** | Provides inline text completion and streaming "continue writing" features. | [src/lib/ai/completion.ts:24-76]() |

### AI Feature Workflow

```mermaid
graph LR
    subgraph "Input Processing"
        USER_TEXT["User Query"]
        IMAGE_DATA["Image/Screenshot"]
        AUDIO_BLOB["Voice Recording"]
    end

    subgraph "Feature Controllers"
        direction TB
        CHAT_STREAM["fetchAiStream"]
        TTS_PROC["fetchAudioSpeech"]
        STT_PROC["invokeAiMultipart (STT)"]
        VLM_PROC["convertImageToBase64"]
    end

    subgraph "Output"
        TEXT_RESP["Streaming Markdown"]
        AUDIO_OUT["AudioBuffer Playback"]
        TOOL_CALL["MCP Tool Execution"]
    end

    USER_TEXT --> CHAT_STREAM
    IMAGE_DATA --> VLM_PROC
    VLM_PROC --> CHAT_STREAM
    AUDIO_BLOB --> STT_PROC
    STT_PROC --> USER_TEXT
    
    CHAT_STREAM --> TEXT_RESP
    CHAT_STREAM --> TOOL_CALL
    TEXT_RESP --> TTS_PROC
    TTS_PROC --> AUDIO_OUT
```

For details, see [AI Features](#4.3).

Sources: [src/lib/ai/chat.ts:53-230](), [src/lib/audio.ts:83-261](), [src/lib/ai/placeholder.ts:44-100](), [src/lib/ai/completion.ts:24-133]()

## Child Pages
- [AI Service Architecture](#4.1) — Detailed model configuration, provider templates, and the Tauri-based AI client.
- [Context System and RAG](#4.2) — Deep dive into embedding generation, reranking, and memory injection.
- [AI Features](#4.3) — Implementation details for Agent mode, MCP servers, TTS/STT, and editor extensions.

---

# Page: AI Service Architecture

# AI Service Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/ai.rs](src-tauri/src/ai.rs)
- [src/app/core/setting/ai/create.tsx](src/app/core/setting/ai/create.tsx)
- [src/app/core/setting/ai/default-models.tsx](src/app/core/setting/ai/default-models.tsx)
- [src/app/core/setting/ai/model-card.tsx](src/app/core/setting/ai/model-card.tsx)
- [src/app/core/setting/ai/modelSelect.tsx](src/app/core/setting/ai/modelSelect.tsx)
- [src/app/core/setting/ai/page.tsx](src/app/core/setting/ai/page.tsx)
- [src/app/core/setting/components/model-select.tsx](src/app/core/setting/components/model-select.tsx)
- [src/app/core/setting/config.tsx](src/app/core/setting/config.tsx)
- [src/app/core/setting/defaultModel/page.tsx](src/app/core/setting/defaultModel/page.tsx)
- [src/app/core/setting/defaultModel/setting.tsx](src/app/core/setting/defaultModel/setting.tsx)
- [src/app/core/setting/page.tsx](src/app/core/setting/page.tsx)
- [src/app/model-config.ts](src/app/model-config.ts)
- [src/lib/ai/chat.ts](src/lib/ai/chat.ts)
- [src/lib/ai/completion.ts](src/lib/ai/completion.ts)
- [src/lib/ai/embedding.ts](src/lib/ai/embedding.ts)
- [src/lib/ai/placeholder.ts](src/lib/ai/placeholder.ts)
- [src/lib/ai/provider-templates-runtime.ts](src/lib/ai/provider-templates-runtime.ts)
- [src/lib/ai/utils.ts](src/lib/ai/utils.ts)
- [src/lib/audio.ts](src/lib/audio.ts)

</details>



## Purpose and Scope

This document describes the AI service architecture in NoteGen, which provides a comprehensive multi-provider AI integration system. The architecture supports both built-in default models (via SiliconFlow) and custom provider configurations (OpenAI, Anthropic, Gemini, Ollama, etc.). The system uses an OpenAI-compatible interface to manage specialized models for chat, embeddings, reranking, and vision tasks through a centralized configuration and client factory.

For information about specific AI-powered features like RAG search and content processing, see [Context System and RAG](#4.2) and [AI Features](#4.3).

## AI Service Overview

The architecture is built around the `AiConfig` system, which defines providers, and the `ModelConfig` structure, which defines specific models within those providers.

### AI Service Data Flow

```mermaid
graph TB
    subgraph "Configuration Space"
        noteGenDefaultModels["noteGenDefaultModels (src/app/model-config.ts)"]
        builtinTemplates["builtinProviderTemplates (src/app/core/setting/config.tsx)"]
        StoreJson["store.json (Tauri Plugin Store)"]
    end
    
    subgraph "Core Entity Space"
        AiConfig["AiConfig Interface"]
        ModelConfig["ModelConfig Interface"]
        useSettingStore["useSettingStore (src/stores/setting.ts)"]
    end
    
    subgraph "Client Space"
        createOpenAIClient["createOpenAIClient (src/lib/ai/utils.ts)"]
        createTauriOpenAIClient["createTauriOpenAIClient (src/lib/ai/tauri-client.ts)"]
        fetchAiStream["fetchAiStream (src/lib/ai/chat.ts)"]
    end

    noteGenDefaultModels --> StoreJson
    builtinTemplates --> AiConfig
    StoreJson --> useSettingStore
    useSettingStore --> AiConfig
    
    AiConfig --> ModelConfig
    AiConfig --> createOpenAIClient
    createOpenAIClient --> createTauriOpenAIClient
    createTauriOpenAIClient --> fetchAiStream
```

**Sources:** [src/app/core/setting/config.tsx:110-146](), [src/app/model-config.ts:3-35](), [src/lib/ai/utils.ts:7-33](), [src/lib/ai/chat.ts:53-125]()

## Data Structures

The system uses a hierarchical configuration structure to support multiple models per provider.

### ModelConfig Structure
The `ModelConfig` interface represents an individual model's parameters.
[src/app/core/setting/config.tsx:110-118]()

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Unique identifier (often UUID) |
| `model` | `string` | The actual model name (e.g., `gpt-4o`) |
| `modelType` | `ModelType` | Specialized role: `chat`, `embedding`, `rerank`, `tts`, `stt`, etc. |
| `temperature` | `number` | Sampling temperature |
| `enableStream` | `boolean` | Whether to use streaming for this model |

### AiConfig Structure
The `AiConfig` interface defines the provider-level settings.
[src/app/core/setting/config.tsx:120-139]()

| Field | Type | Description |
|-------|------|-------------|
| `key` | `string` | Provider unique key |
| `baseURL` | `string` | API endpoint URL |
| `apiKey` | `string` | Provider authentication key |
| `models` | `ModelConfig[]` | List of models available for this provider |
| `customHeaders`| `Record<string, string>` | Optional headers for the request |

**Sources:** [src/app/core/setting/config.tsx:108-146]()

## AI Service Implementation

The system interacts with AI providers primarily through the `src/lib/ai/` module, which abstracts the OpenAI-compatible API calls.

### Client Factory and Message Preparation
The system uses `createOpenAIClient` to instantiate a client based on the current `AiConfig`. Before sending requests, `prepareMessages` injects system prompts and memory context.

```mermaid
graph TD
    subgraph "Message Preparation [src/lib/ai/utils.ts]"
        getPromptContent["getPromptContent()"]
        contextLoader["contextLoader.getContextForQuery()"]
        formatMemories["formatMemoriesForPrompt()"]
    end

    subgraph "Execution [src/lib/ai/chat.ts]"
        fetchAiStream["fetchAiStream()"]
        toolCalling["Tool Calling Loop (MCP)"]
        onUpdate["onUpdate Callback"]
    end

    getPromptContent --> prepareMessages
    contextLoader --> prepareMessages
    formatMemories --> prepareMessages
    prepareMessages --> fetchAiStream
    fetchAiStream --> toolCalling
    toolCalling -- "Recursion" --> fetchAiStream
    fetchAiStream --> onUpdate
```

**Sources:** [src/lib/ai/utils.ts:170-239](), [src/lib/ai/chat.ts:53-230](), [src/lib/ai/utils.ts:12-28]()

### Model Selection Logic
The `getAISettings` function is the primary entry point for retrieving the active configuration for a specific task. It searches the `aiModelList` in the store for a model matching the requested `modelType` (e.g., `primaryModel` for chat, `embeddingModel` for RAG).

[src/lib/ai/utils.ts:33-79]() logic:
1. Load `store.json`.
2. Retrieve the `modelId` associated with the requested `modelType`.
3. Iterate through `aiConfigs` to find the provider containing the `modelId` in its `models` array.
4. Merge the provider-level `baseURL`/`apiKey` with model-level parameters.

**Sources:** [src/lib/ai/utils.ts:33-79](), [src/app/core/setting/components/model-select.tsx:42-68]()

## Specialized AI Services

The architecture provides dedicated handlers for different model types to ensure optimal performance for specific tasks.

### Embedding and Reranking
Embedding and reranking are handled via `invokeAiJson` to the backend, supporting RAG workflows.

| Service | Function | Endpoint | Source |
|---------|----------|----------|--------|
| **Embedding** | `fetchEmbedding` | `/embeddings` | [src/lib/ai/embedding.ts:149-191]() |
| **Reranking** | `rerankDocuments`| `/rerank` | [src/lib/ai/embedding.ts:199-258]() |

### Multi-modal and Tool Calling
`fetchAiStream` includes specialized logic for:
*   **Vision (VLM):** Automatically converts Tauri-local image URLs to Base64 data strings for multi-modal requests. [src/lib/ai/chat.ts:88-123]()
*   **Tool Calling (MCP):** Implements a loop that detects `tool_calls` in the stream, executes the requested tools via the MCP (Model Context Protocol) layer, and feeds results back into the conversation history for up to 10 iterations. [src/lib/ai/chat.ts:219-230]()

## Configuration UI and Templates

The system provides a robust UI for managing these providers in `src/app/core/setting/ai/`.

*   **Provider Templates:** Pre-configured settings for ChatGPT, Gemini, Ollama, and LM Studio are provided in `builtinProviderTemplates`. [src/app/core/setting/config.tsx:149-176]()
*   **Default Models:** NoteGen provides a default SiliconFlow-powered configuration (`note-gen-free`) which includes chat, embedding, and VLM models out-of-the-box. [src/app/model-config.ts:3-35]()
*   **Customization:** Users can add custom providers, define multiple models per provider, and assign them to specific roles (e.g., using one provider for chat and another for embeddings). [src/app/core/setting/ai/create.tsx:86-116]()

**Sources:** [src/app/core/setting/ai/page.tsx:33-54](), [src/app/core/setting/components/model-select.tsx:126-176](), [src/app/core/setting/ai/create.tsx:39-171]()

---

# Page: Context System and RAG

# Context System and RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/core/setting/components/setting-base.tsx](src/app/core/setting/components/setting-base.tsx)
- [src/app/core/setting/rag/page.tsx](src/app/core/setting/rag/page.tsx)
- [src/db/vector.ts](src/db/vector.ts)
- [src/lib/ai/condense.ts](src/lib/ai/condense.ts)
- [src/lib/ai/history-messages.ts](src/lib/ai/history-messages.ts)
- [src/lib/rag.ts](src/lib/rag.ts)
- [src/stores/vector.ts](src/stores/vector.ts)

</details>



This document describes how NoteGen builds context for AI conversations through multiple input sources and implements Retrieval-Augmented Generation (RAG) for knowledge base integration. The system combines marks, chat history, linked files, quoted text, and vector-searched documents into a unified context that enhances AI responses.

For AI service configuration and model selection, see [AI Service Architecture](#4.1). For specific AI-powered features that consume this context, see [AI Features](#4.3).

---

## Overview

The context system serves as the foundation for all AI interactions in NoteGen. It aggregates information from multiple sources and assembles them into structured prompts that provide the AI with relevant background knowledge. The system supports both explicit context (manually linked files, selected marks) and implicit context (RAG-retrieved documents, chat history).

### Core Context Sources

| Source | Description | Activation Condition |
|--------|-------------|---------------------|
| **Marks** | Text, image, scan, link, file marks from current tag | `isLinkMark` enabled |
| **Chat History** | Previous messages after last clear marker | Always included |
| **Linked File** | Currently active markdown file or manually linked file | File is open or explicitly linked |
| **Quote** | Selected text range from a document with line numbers | User explicitly inserts quote |
| **RAG Context** | Vector-searched relevant documents from knowledge base | `isRagEnabled` toggle |
| **Attached Images** | Images pasted or selected for visual context | User attaches images |

**Sources:** [src/app/core/record/chat/chat-send.tsx:194-296]()

---

## Context Assembly Pipeline

### Context Building Flow

```mermaid
graph TB
    UserInput["User Input<br/>(inputValue)"]
    
    subgraph "Context Sources"
        MarkSource["Mark Source<br/>isLinkMark filter"]
        ChatHistory["Chat History<br/>After last 'clear'"]
        LinkedFile["Linked File<br/>activeFilePath or manual"]
        QuoteData["Quote Data<br/>from insert-quote event"]
        RAGSource["RAG Source<br/>Vector search"]
        ImageAttach["Image Attachments<br/>attachedImages[]"]
    end
    
    subgraph "Context Processing"
        MarkFilter["Filter by Type<br/>scan, text, image, link, file"]
        HistorySlice["Slice After Clear<br/>lastClearIndex + 1"]
        FileReader["readTextFile()<br/>with baseDir options"]
        QuoteBuilder["Build Quote Context<br/>with line numbers"]
        KeywordExtract["rank_keywords<br/>Rust TextRank"]
        VectorSearch["getContextForQuery<br/>RAG retrieval"]
    end
    
    subgraph "Context Assembly"
        RequestBuilder["request_content<br/>String Assembly"]
    end
    
    subgraph "AI Request"
        StreamAPI["fetchAiStream<br/>with context"]
    end
    
    UserInput --> RAGSource
    UserInput --> RequestBuilder
    
    MarkSource --> MarkFilter
    ChatHistory --> HistorySlice
    LinkedFile --> FileReader
    QuoteData --> QuoteBuilder
    RAGSource --> KeywordExtract
    KeywordExtract --> VectorSearch
    
    MarkFilter --> RequestBuilder
    HistorySlice --> RequestBuilder
    FileReader --> RequestBuilder
    QuoteBuilder --> RequestBuilder
    VectorSearch --> RequestBuilder
    ImageAttach --> RequestBuilder
    
    RequestBuilder --> StreamAPI
```

**Context Assembly Order in `request_content`:**

1. **Quote Content** (if present) - Highest priority, appears first
2. **Mark Collections** - Organized by type (scan, text, image, link, file)
3. **Chat History** - Filtered by tag and type after last clear
4. **Linked File Content** - Full file text with metadata
5. **RAG Context** - Vector-searched relevant documents
6. **User Input** - The current query/message

**Sources:** [src/app/core/record/chat/chat-send.tsx:203-296]()

---

## RAG System Implementation

NoteGen implements a hybrid RAG system combining semantic vector search and BM25 keyword search to provide accurate context retrieval from the user's local markdown library.

### RAG Data Flow (Code Entity Space)

```mermaid
graph TD
    subgraph "Frontend Layer"
        VStore["useVectorStore"]
        RAGLib["rag.ts"]
    end

    subgraph "Data Storage"
        VDB["vector_documents (SQLite)"]
        VCache["VectorCache"]
        BM25["BM25 Index"]
    end

    subgraph "AI Services"
        Embed["fetchEmbedding"]
        Rerank["rerankDocuments"]
    end

    VStore -- "initVectorDb()" --> RAGLib
    RAGLib -- "initBM25Search()" --> BM25
    RAGLib -- "upsertVectorDocument()" --> VDB
    VDB -- "vectorCache.update()" --> VCache
    
    VStore -- "processAllDocuments()" --> RAGLib
    RAGLib -- "chunkText()" --> RAGLib
    RAGLib -- "fetchEmbedding()" --> Embed
    
    RAGLib -- "getSimilarDocuments()" --> VCache
    RAGLib -- "rerankDocuments()" --> Rerank
```
**Sources:** [src/lib/rag.ts:1-20](), [src/db/vector.ts:125-146](), [src/stores/vector.ts:29-70]()

### Vector Database and Cache
NoteGen uses SQLite to store document embeddings in the `vector_documents` table [src/db/vector.ts:125-136](). To optimize search performance, a `VectorCache` class manages an in-memory map of parsed vectors, refreshing every 5 minutes or upon manual updates [src/db/vector.ts:23-119]().

**Vector Table Schema:**
| Column | Type | Description |
|--------|------|-------------|
| `filename` | TEXT | Source markdown file path |
| `chunk_id` | INTEGER | Sequence ID for text chunks |
| `content` | TEXT | The raw text of the chunk |
| `embedding` | TEXT | JSON stringified vector array |

### Text Processing and Chunking
Documents are processed into chunks before embedding to fit model context windows and improve retrieval granularity. The `chunkText` function attempts to split by paragraphs (`\n\n`) and then sentences, maintaining a default `chunkSize` of 1000 and `chunkOverlap` of 200 [src/lib/rag.ts:96-175]().

### Search Strategy
1. **Keyword Extraction:** Uses Rust-based `rank_keywords` to identify significant terms [src/app/core/record/chat/chat-send.tsx:255]().
2. **Semantic Search:** `getSimilarDocuments` calculates `cosineSimilarity` between the query embedding and the cached document vectors [src/db/vector.ts:192-225]().
3. **Keyword Search:** `initBM25Search` builds a BM25 index from all markdown files for term-based matching [src/lib/rag.ts:181-197]().
4. **Reranking:** If a rerank model is configured, retrieved candidates are re-ordered for higher precision [src/lib/rag.ts:2](), [src/stores/vector.ts:184-194]().

**Sources:** [src/lib/rag.ts:1-100](), [src/db/vector.ts:1-246](), [src/stores/vector.ts:1-195]()

---

## Mark-Based Context

### Mark Filtering and Organization

Marks are filtered based on the `isLinkMark` toggle and organized by type for structured context assembly.

```mermaid
graph LR
    AllMarks["marks[]<br/>from useMarkStore"]
    LinkCheck{isLinkMark?}
    
    subgraph "Filtered Marks"
        ScanMarks["scanMarks<br/>type === 'scan'"]
        TextMarks["textMarks<br/>type === 'text'"]
        ImageMarks["imageMarks<br/>type === 'image'"]
        LinkMarks["linkMarks<br/>type === 'link'"]
        FileMarks["fileMarks<br/>type === 'file'"]
    end
    
    AllMarks --> LinkCheck
    LinkCheck -->|true| ScanMarks
    LinkCheck -->|true| TextMarks
    LinkCheck -->|true| ImageMarks
    LinkCheck -->|true| LinkMarks
    LinkCheck -->|true| FileMarks
    LinkCheck -->|false| Empty["Empty arrays"]
    
    ScanMarks --> Context["Request Context<br/>Organized by type"]
    TextMarks --> Context
    ImageMarks --> Context
    LinkMarks --> Context
    FileMarks --> Context
```

**Mark Context Structure:**
Each mark type is introduced with a descriptive header and indexed. For example, scan marks contain OCR extracted text [src/app/core/record/chat/chat-send.tsx:275-285]().

---

## Chat History Context and Compression

### Clear Context Mechanism
Chat history is segmented by "clear" markers. `getChatsAfterLastClear` ensures only messages following the most recent `clear` type entry are sent to the AI [src/lib/ai/history-messages.ts:16-19]().

### Context Condensing (Summarization)
To save tokens while maintaining long-term context, NoteGen implements an automatic condensing system [src/lib/ai/condense.ts:1-126]().

**Condensing Logic:**
- **Threshold:** Triggered when AI messages exceed 3 entries [src/lib/ai/condense.ts:7]().
- **Token Check:** Only messages exceeding 100 tokens are eligible for compression [src/lib/ai/condense.ts:8]().
- **Preservation:** The system keeps the latest `N` messages (user-configurable) in full [src/lib/ai/condense.ts:17-29]().
- **Prompting:** AI is instructed to preserve code blocks, conclusions, and TODOs while simplifying process descriptions [src/lib/ai/condense.ts:84-95]().

**Sources:** [src/lib/ai/condense.ts:1-126](), [src/lib/ai/history-messages.ts:1-137]()

---

## File and Quote Systems

### Automatic File Linking
When a markdown file is opened in the editor, it's automatically linked to the chat context [src/app/core/record/chat/chat-input.tsx:373-400]().

### Quote System
Quotes capture specific text ranges from documents with line number metadata [src/app/core/record/chat/chat-send.tsx:22-29]().
- **Insertion:** Triggered by the `insert-quote` event from the editor [src/app/core/record/chat/chat-input.tsx:349-364]().
- **Context Assembly:** Quotes are prioritized and formatted with filename and line range information [src/app/core/record/chat/chat-send.tsx:209-227]().

---

## Image Context

Images can be attached via clipboard paste or file selection.
- **Clipboard:** `handlePaste` saves images to `AppData/screenshot/` and generates a local URL [src/app/core/record/chat/chat-input.tsx:202-244]().
- **AI Integration:** Images are passed as an array of URLs to `fetchAiStream` for multi-modal processing [src/app/core/record/chat/chat-send.tsx:154-166]().

**Sources:** [src/app/core/record/chat/chat-input.tsx:202-244](), [src/app/core/record/chat/chat-send.tsx:154-181]()

---

# Page: AI Features

# AI Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/skills.rs](src-tauri/src/skills.rs)
- [src/app/core/main/editor/markdown/ai-suggestion-floating.tsx](src/app/core/main/editor/markdown/ai-suggestion-floating.tsx)
- [src/app/core/main/editor/markdown/bubble-menu.tsx](src/app/core/main/editor/markdown/bubble-menu.tsx)
- [src/app/core/setting/mcp/json-import-dialog.tsx](src/app/core/setting/mcp/json-import-dialog.tsx)
- [src/app/core/setting/mcp/page.tsx](src/app/core/setting/mcp/page.tsx)
- [src/app/core/setting/mcp/server-config-dialog.tsx](src/app/core/setting/mcp/server-config-dialog.tsx)
- [src/app/core/setting/mcp/server-list.tsx](src/app/core/setting/mcp/server-list.tsx)
- [src/app/core/setting/skills/components/global-skills-manager.tsx](src/app/core/setting/skills/components/global-skills-manager.tsx)
- [src/app/mobile/chat/components/mcp-selector.tsx](src/app/mobile/chat/components/mcp-selector.tsx)
- [src/components/ui/agent-plan.tsx](src/components/ui/agent-plan.tsx)
- [src/lib/agent/agent-handler.ts](src/lib/agent/agent-handler.ts)
- [src/lib/agent/react.ts](src/lib/agent/react.ts)
- [src/lib/agent/tools/folder-tools.ts](src/lib/agent/tools/folder-tools.ts)
- [src/lib/agent/tools/index.ts](src/lib/agent/tools/index.ts)
- [src/lib/agent/tools/note-tools.ts](src/lib/agent/tools/note-tools.ts)
- [src/lib/agent/tools/system-tools.ts](src/lib/agent/tools/system-tools.ts)
- [src/lib/agent/types.ts](src/lib/agent/types.ts)
- [src/lib/ai/description.ts](src/lib/ai/description.ts)
- [src/lib/ai/rewrite.ts](src/lib/ai/rewrite.ts)
- [src/lib/ai/sanitize.ts](src/lib/ai/sanitize.ts)
- [src/lib/ai/translate.ts](src/lib/ai/translate.ts)
- [src/lib/mcp/integration.ts](src/lib/mcp/integration.ts)
- [src/lib/ocr.ts](src/lib/ocr.ts)
- [src/lib/skills/dependency-installer.ts](src/lib/skills/dependency-installer.ts)
- [src/lib/skills/executor.ts](src/lib/skills/executor.ts)
- [src/lib/skills/path-utils.ts](src/lib/skills/path-utils.ts)
- [src/lib/skills/types.ts](src/lib/skills/types.ts)
- [src/lib/workspace.ts](src/lib/workspace.ts)
- [src/stores/mcp.ts](src/stores/mcp.ts)
- [src/stores/skills.ts](src/stores/skills.ts)

</details>



NoteGen provides a comprehensive suite of AI-powered features ranging from simple text enhancement to complex autonomous agent capabilities. These features are integrated across the Recording and Writing modules, leveraging a multi-provider AI architecture.

## AI Agent & Tool Calling

NoteGen implements a **ReAct (Reasoning and Acting)** agent that can interact with the workspace using a set of predefined tools. This allows the AI to perform complex tasks like reading files, creating folders, and searching across notes.

### Agent Execution Flow

The agent operates in a loop: **Thought → Action → Observation**. This logic is encapsulated in the `ReActAgent` class [src/lib/agent/react.ts:199-232]().

```mermaid
sequenceDiagram
    participant UI as "AgentPlan Component"
    participant Handler as "AgentHandler"
    participant Agent as "ReActAgent"
    participant Tools as "Tool Registry"
    participant Store as "useChatStore"

    UI->>Handler: execute(userInput)
    Handler->>Store: resetAgentState()
    Handler->>Agent: run(userInput)
    
    loop ReAct Cycle
        Agent->>Agent: Generate Thought
        Agent->>Store: setAgentState(currentThought)
        Agent->>Tools: Call Tool (Action)
        Tools-->>Agent: Return Result (Observation)
        Agent->>Store: setAgentState(currentObservation)
    end

    Agent-->>Handler: Final Answer
    Handler-->>UI: Render Result
```
Sources: [src/lib/agent/agent-handler.ts:29-196](), [src/lib/agent/react.ts:199-232](), [src/components/ui/agent-plan.tsx:118-136]()

### Tool Categories
The agent has access to several categories of tools defined in the `Tool` interface [src/lib/agent/types.ts:11-18]():

| Category | Tools | Description |
| :--- | :--- | :--- |
| **Note** | `read_markdown_file`, `list_markdown_files`, `create_folder` | File system operations within the workspace [src/lib/agent/tools/note-tools.ts:148-203](). |
| **Search** | `search_marks`, `search_all_marks` | Context retrieval from the mark database. |
| **MCP** | Dynamic via `reloadMcpTools` | Tools provided by external Model Context Protocol servers [src/lib/agent/agent-handler.ts:61-66](). |
| **System** | `get_os_info`, `get_now_time` | Environment context for the agent. |

### Tool Confirmation and Safety
To prevent destructive actions, tools can set `requiresConfirmation: true` [src/lib/agent/types.ts:15-15](). The `AgentHandler` manages this via the `requestConfirmation` callback, which triggers a UI diff viewer in the `AgentPlan` component [src/components/ui/agent-plan.tsx:75-85]().

Sources: [src/lib/agent/tools/folder-tools.ts:178-182](), [src/lib/agent/types.ts:11-18](), [src/components/ui/agent-plan.tsx:23-24]()

## Writing Assistance & Text Generation

The Markdown editor integrates AI for real-time text manipulation through a bubble menu and floating suggestions.

### Text Enhancement Features
These features use the `primaryModel` [src/lib/ai/rewrite.ts:13-13]() to transform selected text:
*   **Polish:** Refines grammar and style [src/lib/ai/rewrite.ts:11-41]().
*   **Concise:** Shortens text while preserving meaning [src/lib/ai/rewrite.ts:48-78]().
*   **Expand:** Adds detail to the selected passage [src/lib/ai/rewrite.ts:85-115]().
*   **Translate:** Multi-language support using `translateModel` [src/app/core/main/editor/markdown/bubble-menu.tsx:72-79]().

### Floating AI Suggestions
The `AISuggestionFloating` component provides a "continue writing" experience. It listens for `emitter` events to start streaming AI content directly into the editor at the cursor position [src/app/core/main/editor/markdown/ai-suggestion-floating.tsx:133-185]().

```mermaid
graph LR
    subgraph "Editor Space"
        Tiptap["TipTap Editor"]
        Bubble["BubbleMenu Component"]
        Floating["AISuggestionFloating"]
    end

    subgraph "Logic Space"
        Rewrite["fetchAiPolishStream()"]
        Emitter["emitter (Event Bus)"]
        Sanitize["sanitizeAiRewriteOutput()"]
    end

    Bubble -- "Click Polish" --> Rewrite
    Rewrite -- "onChunk" --> Emitter
    Emitter -- "handleUpdateContent" --> Floating
    Floating -- "insertContent" --> Tiptap
```
Sources: [src/app/core/main/editor/markdown/bubble-menu.tsx:49-56](), [src/app/core/main/editor/markdown/ai-suggestion-floating.tsx:57-70](), [src/lib/ai/rewrite.ts:123-128]()

## Image & Voice Features (OCR/VLM/STT)

NoteGen processes non-textual data into structured marks using specialized AI pipelines.

### OCR (Optical Character Recognition)
NoteGen uses `tesseract.js` for local OCR processing. It reads image files from `BaseDirectory.AppData` and returns extracted text [src/lib/ocr.ts:1-24]().
*   **Implementation:** `ocr(path: string)` [src/lib/ocr.ts:5-5]().
*   **Data Flow:** Image Path → `readFile` → `worker.recognize` → Text [src/lib/ocr.ts:16-19]().

### VLM (Vision Language Models)
For complex images, NoteGen uses VLM to generate descriptions. This is handled by `fetchAiDescByImage`, which routes to the model configured in `imageMethodModel` [src/lib/ai.ts:535-569]().

### STT (Speech-to-Text)
Audio marks are transcribed using the configured `audioModel`. This allows voice recordings to be indexed and searched alongside text notes.

Sources: [src/lib/ocr.ts:1-24](), [src/lib/ai.ts:535-569](), [src/stores/setting.ts:46-68]()

## MCP Server Integration

The Model Context Protocol (MCP) integration allows NoteGen to extend the AI Agent's capabilities with external tools and resources.

*   **Initialization:** The `AgentHandler` ensures the `mcpStore` is initialized and tools are reloaded before execution [src/lib/agent/agent-handler.ts:50-66]().
*   **Tool Discovery:** MCP tools are dynamically registered into the agent's tool registry, allowing the AI to use them as if they were native features [src/lib/agent/tools/index.ts]().
*   **Configuration:** Users can manage MCP servers (stdio or sse) through the settings UI [src/app/core/setting/mcp/page.tsx]().

## Agent Skills System

Skills are higher-level abstractions of agent capabilities, following the [agentskills.io](https://agentskills.io) specification.

*   **Skill Executor:** The `SkillExecutor` class formats skill instructions into system prompts [src/lib/skills/executor.ts:124-178]().
*   **Runtime Scripts:** Skills can include executable scripts (Python/Bash). The executor uses the Tauri `Command` API to run these scripts in the local environment [src/lib/skills/executor.ts:256-268]().
*   **AI Selection:** The agent can autonomously select which skills are relevant to the user's request [src/lib/agent/agent-handler.ts:168-171]().

Sources: [src/lib/skills/executor.ts:30-32](), [src/lib/agent/agent-handler.ts:68-75](), [src/lib/skills/executor.ts:202-206]()

---

# Page: Synchronization and Backup

# Synchronization and Backup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/core/main/editor/markdown/sync/history-sheet.tsx](src/app/core/main/editor/markdown/sync/history-sheet.tsx)
- [src/app/core/setting/components/setting-tab.tsx](src/app/core/setting/components/setting-tab.tsx)
- [src/app/core/setting/components/upload-store.tsx](src/app/core/setting/components/upload-store.tsx)
- [src/lib/sync/gitea.ts](src/lib/sync/gitea.ts)
- [src/lib/sync/gitee.ts](src/lib/sync/gitee.ts)
- [src/lib/sync/github.ts](src/lib/sync/github.ts)
- [src/lib/sync/gitlab.ts](src/lib/sync/gitlab.ts)
- [src/lib/sync/remote-file.ts](src/lib/sync/remote-file.ts)
- [src/lib/sync/sync-push-queue.ts](src/lib/sync/sync-push-queue.ts)
- [src/stores/settingsSync.ts](src/stores/settingsSync.ts)

</details>



This document covers NoteGen's multi-platform synchronization and backup system, which provides data persistence and cross-device synchronization through Git-based providers (GitHub, GitLab, Gitee, Gitea) and configuration backup mechanisms. The system ensures markdown documents are version-controlled and application settings are portable across different devices.

The synchronization system operates bidirectionally: pushing local changes to remote repositories and pulling remote commits to restore historical versions. AI-generated commit messages and automatic sync intervals provide background synchronization during writing workflows.

For AI integration details, see [AI Integration](#4). For synchronization settings configuration, see [Synchronization Settings](#6.2).

## System Architecture

The synchronization system is built around a multi-provider architecture. Users configure a `primaryBackupMethod` that determines which provider is actively used for synchronization operations.

### Core Sync Architecture

```mermaid
graph TB
    subgraph "UI_Components"
        AppStatus["AppStatus Component"]
        SyncButton["Sync Component<br/>(Push)"]
        UploadStore["UploadStore Component<br/>(Settings Sync)"]
        HistorySheet["HistorySheet Component<br/>(File History)"]
    end
    
    subgraph "State_Management"
        useSettingStore["useSettingStore<br/>primaryBackupMethod, autoSync"]
        useSyncStore["useSyncStore<br/>syncRepoState, userInfo"]
        useSettingsSyncStore["useSettingsSyncStore<br/>uploadSettings(), downloadSettings()"]
        StoreJson["store.json<br/>Tauri Plugin Store"]
    end
    
    subgraph "Sync_Libraries"
        GithubLib["lib/sync/github.ts<br/>uploadFile, getFiles"]
        GiteeLib["lib/sync/gitee.ts<br/>uploadFile, getFiles"]
        GitlabLib["lib/sync/gitlab.ts<br/>uploadFile, getFileContent"]
        GiteaLib["lib/sync/gitea.ts<br/>uploadFile, getFiles"]
        SyncQueue["lib/sync/sync-push-queue.ts<br/>SyncPushQueue class"]
    end
    
    subgraph "External_APIs"
        GitHubAPI["GitHub REST API"]
        GiteeAPI["Gitee API"]
        GitLabAPI["GitLab API"]
        GiteaAPI["Gitea API"]
    end
    
    SyncButton --> SyncQueue
    SyncQueue --> GithubLib
    SyncQueue --> GiteeLib
    
    UploadStore --> useSettingsSyncStore
    useSettingsSyncStore --> GithubLib
    useSettingsSyncStore --> GiteeLib
    
    HistorySheet --> GithubLib
    HistorySheet --> GiteeLib
    HistorySheet --> GitlabLib
    HistorySheet --> GiteaLib
    
    GithubLib --> GitHubAPI
    GiteeLib --> GiteeAPI
    GitlabLib --> GitLabAPI
    GiteaLib --> GiteaAPI
```

The architecture separates concerns between UI components, state management via Zustand stores, and provider-specific libraries. All sync operations utilize base64 encoding for file contents as required by Git provider REST APIs.

Sources: [src/app/core/setting/components/upload-store.tsx:1-182](), [src/lib/sync/sync-push-queue.ts:63-250](), [src/stores/settingsSync.ts:22-168](), [src/lib/sync/github.ts:47-114]()

### Sync State Management

The `useSyncStore` maintains separate state for each provider: `syncRepoState` (GitHub), `giteeSyncRepoState` (Gitee), `gitlabSyncProjectState` (GitLab), and `giteaSyncRepoState` (Gitea). The `AppStatus` component displays colored status indicators based on the current `primaryBackupMethod`.

Sources: [src/lib/sync/gitea.ts:20-44](), [src/lib/sync/gitlab.ts:19-43](), [src/lib/sync/repo-utils.ts]() (implied from usage)

## Repository Synchronization

Multi-platform Git sync supports GitHub, GitLab, Gitee, and Gitea. It manages authentication via personal access tokens and handles conflict resolution through SHA verification. For details, see [Repository Synchronization](#5.1).

### Push Synchronization (Upload)

The push synchronization workflow uploads local markdown file changes to the remote Git repository. This can be triggered manually or via the `SyncPushQueue` which monitors file changes.

```mermaid
sequenceDiagram
    participant Editor
    participant SyncPushQueue
    participant ProviderLib
    participant RemoteAPI
    
    Editor->>SyncPushQueue: emitter.emit('article-saved')
    SyncPushQueue->>SyncPushQueue: addTask(path)
    SyncPushQueue->>SyncPushQueue: scheduleFlush() (Idle Wait)
    Note over SyncPushQueue: Wait for IDLE_THRESHOLD
    SyncPushQueue->>ProviderLib: uploadFile(content, sha)
    ProviderLib->>RemoteAPI: PUT /repos/:user/:repo/contents/:path
    RemoteAPI-->>ProviderLib: 200 OK (New SHA)
    ProviderLib-->>SyncPushQueue: Success
```

The `SyncPushQueue` implements an idle-detection mechanism where synchronization only occurs after the user has stopped typing for a duration defined by `IDLE_THRESHOLD`.

Sources: [src/lib/sync/sync-push-queue.ts:63-140](), [src/lib/sync/sync-push-queue.ts:173-197](), [src/lib/sync/github.ts:47-91]()

### Pull Synchronization (History and Restore)

The `HistorySheet` component allows users to browse the commit history of a specific file and restore it to a previous state.

| Provider | History Implementation | Content Retrieval |
|----------|------------------------|-------------------|
| GitHub | `getGithubFileCommits` | `getGithubFiles` with `ref` |
| Gitee | `getGiteeFileCommits` | `getGiteeFiles` with `ref` |
| GitLab | `getGitlabFileCommits` | `getGitlabFileContent` |
| Gitea | `getGiteaFileCommits` | `getGiteaFileContentFromCommit` |

Sources: [src/app/core/main/editor/markdown/sync/history-sheet.tsx:58-162](), [src/app/core/main/editor/markdown/sync/history-sheet.tsx:165-240]()

## Settings and State Backup

NoteGen provides a mechanism to backup application settings (`store.json`) to the remote repository. This ensures that AI configurations, UI preferences, and provider settings are synchronized across devices. For details, see [Settings and State Backup](#5.2).

### Settings Sync Workflow

```mermaid
graph LR
    subgraph "Local_Storage"
        Store["store.json"]
    end
    
    subgraph "Processing"
        Filter["filterSyncData()"]
        Merge["mergeSyncData()"]
    end
    
    subgraph "Remote_Storage"
        RemoteRepo[".settings/store.json"]
    end
    
    Store --> Filter -->|Upload| RemoteRepo
    RemoteRepo --> Merge -->|Download| Store
```

The system uses `filterSyncData` to exclude sensitive or environment-specific fields (like local workspace paths) before uploading. When downloading, `mergeSyncData` ensures local-only settings are preserved while updating global preferences.

Sources: [src/app/core/setting/components/upload-store.tsx:25-106](), [src/app/core/setting/components/upload-store.tsx:108-164](), [src/stores/settingsSync.ts:33-95]()

### Excluded Settings

To prevent synchronization conflicts or security leaks, certain settings are excluded from the sync process:
- `workspacePath`: Local file system paths vary by device.
- `lastSyncTime`: Specific to the local device's last operation.
- Certain temporary UI states.

Sources: [src/app/core/setting/components/upload-store.tsx:40-42](), [src/stores/settingsSync.ts:46-48]()

## Provider Implementations

### Gitea Integration
The Gitea provider supports both official and self-hosted instances. It handles path normalization by converting spaces to underscores and encoding URI components.

Sources: [src/lib/sync/gitea.ts:20-44](), [src/lib/sync/gitea.ts:126-138]()

### GitLab Integration
GitLab synchronization uses the Commits API to allow atomic file updates. It specifically handles project IDs and private tokens for authentication.

Sources: [src/lib/sync/gitlab.ts:46-60](), [src/lib/sync/gitlab.ts:149-179]()

### GitHub and Gitee
Both providers share similar logic for Base64 content handling and SHA-based conflict resolution via `PUT` requests.

Sources: [src/lib/sync/github.ts:79-91](), [src/lib/sync/gitee.ts:165-181]()

---

# Page: Repository Synchronization

# Repository Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/core/main/editor/markdown/sync/history-sheet.tsx](src/app/core/main/editor/markdown/sync/history-sheet.tsx)
- [src/app/core/main/editor/markdown/sync/sync-button.tsx](src/app/core/main/editor/markdown/sync/sync-button.tsx)
- [src/app/core/main/file/folder-item/sync-folder.tsx](src/app/core/main/file/folder-item/sync-folder.tsx)
- [src/app/core/setting/sync/gitee-sync.tsx](src/app/core/setting/sync/gitee-sync.tsx)
- [src/app/core/setting/sync/github-sync.tsx](src/app/core/setting/sync/github-sync.tsx)
- [src/app/core/setting/sync/gitlab-sync.tsx](src/app/core/setting/sync/gitlab-sync.tsx)
- [src/app/core/setting/sync/page.tsx](src/app/core/setting/sync/page.tsx)
- [src/components/app-status.tsx](src/components/app-status.tsx)
- [src/hooks/use-sync-settings.ts](src/hooks/use-sync-settings.ts)
- [src/lib/sync/auto-sync.ts](src/lib/sync/auto-sync.ts)
- [src/lib/sync/folder-sync-helper.ts](src/lib/sync/folder-sync-helper.ts)
- [src/lib/sync/folder-sync-payload.ts](src/lib/sync/folder-sync-payload.ts)
- [src/lib/sync/folder-sync.ts](src/lib/sync/folder-sync.ts)
- [src/lib/sync/gitea.ts](src/lib/sync/gitea.ts)
- [src/lib/sync/gitlab.ts](src/lib/sync/gitlab.ts)
- [src/lib/sync/s3.ts](src/lib/sync/s3.ts)
- [src/lib/sync/sync-manager.ts](src/lib/sync/sync-manager.ts)
- [src/lib/sync/sync-push-queue.ts](src/lib/sync/sync-push-queue.ts)
- [src/lib/sync/webdav.ts](src/lib/sync/webdav.ts)
- [src/stores/sync.ts](src/stores/sync.ts)

</details>



This document covers the repository synchronization system that enables automated backup and version control of markdown documents to GitHub, Gitee, GitLab, Gitea, S3, and WebDAV destinations. The system provides multi-platform synchronization, conflict resolution, version history tracking, and intelligent auto-sync management.

## Overview

The repository synchronization system supports a wide range of Git providers and cloud storage backends. Users select a primary backup method which determines the synchronization target for markdown files. The architecture is designed to handle bi-directional updates, manual folder-level sync, and background auto-sync triggered by user inactivity.

**Core Synchronization Architecture**

```mermaid
graph TB
    subgraph "Frontend Layer"
        syncPage["sync/page.tsx"]
        appStatus["app-status.tsx"]
        syncPushQueue["sync-push-queue.ts"]
        folderSync["folder-sync.ts"]
    end
    
    subgraph "State Management"
        useSyncStore["sync.ts"]
        useSettingStore["setting.ts"]
    end
    
    subgraph "Provider Adapters"
        githubLib["github.ts"]
        giteeLib["gitee.ts"]
        gitlabLib["gitlab.ts"]
        giteaLib["gitea.ts"]
        s3Lib["s3.ts"]
        webdavLib["webdav.ts"]
    end
    
    subgraph "Remote Space"
        gitRemotes["Git Providers"]
        cloudRemotes["S3 / WebDAV"]
    end
    
    syncPage --> useSettingStore
    appStatus --> useSyncStore
    syncPushQueue --> githubLib & giteeLib & gitlabLib & giteaLib
    folderSync --> githubLib & giteeLib & gitlabLib & giteaLib & s3Lib & webdavLib
    
    githubLib & giteeLib & gitlabLib & giteaLib --> gitRemotes
    s3Lib & webdavLib --> cloudRemotes
```

Sources: [src/app/core/setting/sync/page.tsx:22-35](), [src/lib/sync/sync-push-queue.ts:63-91](), [src/lib/sync/folder-sync.ts:25-40](), [src/components/app-status.tsx:8-23]()

## Repository Management and Authentication

The system manages synchronization repositories across different platforms using a standardized state machine. Authentication is handled via platform-specific tokens (e.g., GitHub PAT, GitLab Private Token) stored in `store.json`.

### Supported Git Providers

| Provider | Authentication | Base URL | Implementation |
|----------|----------------|----------|----------------|
| **GitHub** | Bearer Token | `https://api.github.com` | [src/lib/sync/github.ts]() |
| **Gitee** | access_token param | `https://gitee.com/api/v5` | [src/lib/sync/gitee.ts]() |
| **GitLab** | PRIVATE-TOKEN header | Custom or `gitlab.com/api/v4` | [src/lib/sync/gitlab.ts]() |
| **Gitea** | token header | Custom or `gitea.com/api/v1` | [src/lib/sync/gitea.ts]() |

### Repository Lifecycle

Upon initialization or token change, `AppStatus` triggers a check of the remote repository state. If a repository does not exist, the user can trigger creation via the settings UI.

```mermaid
graph TD
    start["AppStatus.handleGetUserInfo()"] --> getMethod{"Get primaryBackupMethod"}
    getMethod -->|github| checkGH["checkSyncRepoState()"]
    getMethod -->|gitlab| checkGL["checkSyncProjectState()"]
    getMethod -->|gitea| checkGT["checkSyncRepoState()"]
    
    checkGH --> status{"Success?"}
    status -->|Yes| setSuccess["setSyncRepoState(success)"]
    status -->|No| setFail["setSyncRepoState(fail)"]
    
    subgraph "Creation Logic"
        createUI["Settings UI: Create Repo"] --> createAPI["createSyncRepo()"]
        createAPI --> updateStore["setSyncRepoInfo()"]
    end
```

Sources: [src/components/app-status.tsx:26-86](), [src/lib/sync/gitlab.ts:19-43](), [src/lib/sync/gitea.ts:20-44](), [src/app/core/setting/sync/github-sync.tsx:64-79]()

## Automatic Synchronization

The `SyncPushQueue` manages the background synchronization of modified files. It implements an idle-detection mechanism to avoid syncing while the user is actively typing.

### Idle Detection Logic
The system monitors `editor-input` and `article-saved` events. Sync is only triggered when the time since the last input exceeds the `IDLE_THRESHOLD` configured in settings.

- **IDLE_THRESHOLD**: Derived from `autoSync` setting (e.g., 10s, 30s).
- **Debounce**: The `scheduleFlush()` function resets the timer on every keystroke.
- **Queue Management**: The `SyncPushQueue` maintains a list of pending file paths, ensuring only the latest version of a file is pushed.

Sources: [src/lib/sync/sync-push-queue.ts:69-80](), [src/lib/sync/sync-push-queue.ts:145-168](), [src/lib/sync/sync-push-queue.ts:173-197]()

## Conflict Resolution and State Management

To prevent data loss, the system tracks the synchronization state of individual files using SHA-256 hashes and remote SHAs (for Git providers).

### Conflict Detection Strategy
The `detectAndHandleConflict` function in `conflict-resolution.ts` compares:
1. **Local SHA**: Hash of the current local file content.
2. **Recorded SHA**: The remote SHA stored in `store.json` during the last successful sync.
3. **Remote SHA**: The current SHA fetched from the remote provider.

| Scenario | Logic | Result |
|----------|-------|--------|
| **Remote SHA matches Recorded SHA** | Only local changes exist. | Safe to **Push** |
| **Local SHA matches Remote SHA** | No changes or already in sync. | **None** |
| **Remote SHA changed, Local SHA matches Recorded** | Only remote changes exist. | Safe to **Pull** |
| **Both Local and Remote changed** | Divergent versions. | **Conflict** (Requires Merge) |

Sources: [src/lib/sync/auto-sync.ts:96-102](), [src/lib/sync/auto-sync.ts:160-220](), [src/lib/sync/auto-sync.ts:60-74]()

## Folder Synchronization

The `FolderSync` class provides bulk synchronization for entire directories. This is typically used for initial backups or migrating existing markdown folders.

**Batch Commit Data Flow**
1. **Collect**: `collectMarkdownFiles()` finds all `.md` files in the target path.
2. **Read**: Files are read from the filesystem using Tauri's `readTextFile`.
3. **Payload Construction**:
   - For **GitHub**: Uses the Git Trees API to build a `GithubCreateTreePayload`.
   - For **GitLab**: Uses the Commits API with an array of `GitlabCommitAction`.
4. **Execution**: A single API call performs a multi-file commit to the remote repository.

Sources: [src/lib/sync/folder-sync.ts:45-80](), [src/lib/sync/folder-sync-payload.ts:26-52](), [src/app/core/main/file/folder-item/sync-folder.tsx:16-46]()

## Version History and Restoration

Users can view and restore previous versions of a document through the `HistorySheet` component.

- **Commit Retrieval**: Fetches the last 10 commits for a specific file using `getFileCommits`.
- **Content Preview**: When a commit is selected, the system retrieves the file content at that specific SHA/Ref.
- **Restoration**: The `restoreVersion` function downloads the historical content and overwrites the local file, updating the local sync metadata to prevent immediate conflict detection.

Sources: [src/app/core/main/editor/markdown/sync/history-sheet.tsx:58-92](), [src/app/core/main/editor/markdown/sync/history-sheet.tsx:165-200](), [src/app/core/main/editor/markdown/sync/history-sheet.tsx:132-142]()

---

# Page: Settings and State Backup

# Settings and State Backup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/core/setting/components/setting-base.tsx](src/app/core/setting/components/setting-base.tsx)
- [src/app/core/setting/components/setting-tab.tsx](src/app/core/setting/components/setting-tab.tsx)
- [src/app/core/setting/components/upload-store.tsx](src/app/core/setting/components/upload-store.tsx)
- [src/app/core/setting/rag/page.tsx](src/app/core/setting/rag/page.tsx)
- [src/components/sync-confirm-dialog.tsx](src/components/sync-confirm-dialog.tsx)
- [src/lib/sync/gitee.ts](src/lib/sync/gitee.ts)
- [src/lib/sync/github.ts](src/lib/sync/github.ts)
- [src/lib/sync/remote-file.ts](src/lib/sync/remote-file.ts)
- [src/stores/settingsSync.ts](src/stores/settingsSync.ts)
- [src/stores/sync-confirm.ts](src/stores/sync-confirm.ts)

</details>



This page documents how application settings are persisted to `store.json`, synchronized across devices through cloud backup, and which settings are explicitly excluded from synchronization to prevent device-specific configuration conflicts.

For information about repository synchronization for notes and articles, see [Repository Synchronization](#5.1). For general synchronization configuration options, see [Synchronization Settings](#6.2).

## Overview

NoteGen uses a layered settings persistence architecture that combines local storage, state management, and optional cloud backup. All application settings are stored in a persistent `store.json` file managed by the Tauri Store plugin. The settings state is managed through Zustand stores in the frontend, with automatic synchronization between the in-memory state and persistent storage.

The system implements selective synchronization: certain device-specific settings (workspace paths, UI scaling, custom CSS) are explicitly excluded from cloud backup to prevent path conflicts and maintain device-appropriate configurations when syncing across multiple machines.

Settings Persistence Flow
```mermaid
graph TB
    subgraph "Frontend State"
        ZustandStores["useSettingStore"]
        SettingsSyncStore["useSettingsSyncStore"]
        ReactComponents["React Components"]
    end
    
    subgraph "Persistence Layer"
        TauriStore["Tauri Store Plugin<br/>Store.load('store.json')"]
        AppDataDir["AppData Directory"]
        StoreJson["store.json"]
    end
    
    subgraph "Cloud Backup (Optional)"
        ExclusionFilter["filterSyncData()<br/>mergeSyncData()"]
        CloudProviders["Git Providers<br/>GitHub/Gitee/GitLab/Gitea"]
        SettingsFile[".settings/store.json"]
    end
    
    ReactComponents --> ZustandStores
    ZustandStores --> TauriStore
    TauriStore --> StoreJson
    
    SettingsSyncStore --> ExclusionFilter
    ExclusionFilter --> CloudProviders
    CloudProviders --> SettingsFile
    
    SettingsFile --> Base64Decode["decodeBase64ToString()"]
    Base64Decode --> SettingsSyncStore
```

**Sources:** [src/app/core/setting/components/upload-store.tsx:19-42](), [src/stores/settingsSync.ts:22-54](), [src/config/sync-exclusions.ts:1-20]()

## Store.json Persistence Architecture

The application uses Tauri's `plugin-store` for persistent key-value storage. All settings are stored in a single `store.json` file located in the platform-specific application data directory.

### Store Operations and Data Flow

The system interacts with the store through the `Store` class from `@tauri-apps/plugin-store`.

| Operation | Implementation | Context |
|-----------|----------------|---------|
| **Loading** | `Store.load('store.json')` | Occurs before any read/write [src/app/core/setting/components/upload-store.tsx:33]() |
| **Reading** | `store.entries()` | Used to retrieve all settings for backup [src/app/core/setting/components/upload-store.tsx:35]() |
| **Writing** | `store.set(key, value)` | Used during configuration restore [src/app/core/setting/components/upload-store.tsx:152]() |
| **Persistence** | `store.save()` | Commits changes to the physical file [src/app/core/setting/components/upload-store.tsx:153]() |

**Sources:** [src/app/core/setting/components/upload-store.tsx:33-38](), [src/stores/settingsSync.ts:35-44]()

## Sync Exclusion System

The application employs a filtering mechanism to ensure that environment-specific settings are not overwritten during synchronization. This is handled by utility functions that define which keys are "syncable".

### Selective Filtering Logic

The exclusion logic is centralized in `filterSyncData` and `mergeSyncData`.

*   **`filterSyncData(allSettings)`**: This function is called during the **Upload** process. It iterates through the local `store.json` entries and strips out keys related to local file paths or device-specific UI adjustments [src/app/core/setting/components/upload-store.tsx:41]().
*   **`mergeSyncData(local, remote)`**: This function is called during the **Download** process. It takes the downloaded configuration but preserves specific local keys (like `workspacePath`) to ensure the application remains functional on the current device [src/app/core/setting/components/upload-store.tsx:148]().

**Sources:** [src/app/core/setting/components/upload-store.tsx:40-42](), [src/stores/settingsSync.ts:149-150]()

## Cloud Backup and Restore

The cloud backup system enables users to upload their settings to a Git provider and restore them on other devices. This system stores the filtered configuration in a `.settings/store.json` file within the user's sync repository.

### Upload Process

The upload workflow transforms local state into a cloud-ready format.

1.  **Filtering**: The system loads the store and applies `filterSyncData` [src/app/core/setting/components/upload-store.tsx:33-41]().
2.  **Encoding**: The filtered JSON object is stringified and encoded to Base64 [src/app/core/setting/components/upload-store.tsx:42-43]().
3.  **Provider Routing**: Based on `primaryBackupMethod`, the system selects the appropriate provider (GitHub, Gitee, GitLab, or Gitea) [src/app/core/setting/components/upload-store.tsx:48-99]().
4.  **SHA Management**: For providers like GitHub and Gitee, the system first fetches the existing file to obtain its `sha` to allow for an update (PUT) rather than a creation (POST) [src/app/core/setting/components/upload-store.tsx:51-57]().

**Sources:** [src/app/core/setting/components/upload-store.tsx:25-106](), [src/lib/sync/github.ts:47-91](), [src/lib/sync/gitee.ts:125-186]()

### Download and Restore Process

The download process restores settings while protecting local environment variables.

1.  **Remote Fetching**: The system retrieves the `store.json` from the `.settings` path of the remote repository [src/app/core/setting/components/upload-store.tsx:112-142]().
2.  **Content Extraction**: The remote content is extracted using `getRemoteFileContent` and decoded via `decodeBase64ToString` [src/app/core/setting/components/upload-store.tsx:144]().
3.  **Safe Merging**: `mergeSyncData` is used to combine remote settings with local "protected" settings [src/app/core/setting/components/upload-store.tsx:148]().
4.  **Application Restart**:
    *   On **Desktop**, the application calls `relaunch()` from `@tauri-apps/plugin-process` to apply changes immediately [src/app/core/setting/components/upload-store.tsx:160]().
    *   On **Mobile**, a success toast is shown as automatic relaunching is restricted [src/app/core/setting/components/upload-store.tsx:155-158]().

**Sources:** [src/app/core/setting/components/upload-store.tsx:108-164](), [src/lib/sync/remote-file.ts:93-108]()

## Provider Integration

The backup system abstracts different Git provider APIs into a consistent internal interface.

| Provider | Content Handling | Path Resolution | Update Method |
|----------|------------------|-----------------|---------------|
| **GitHub** | Base64 via `uint8ArrayToBase64` | `buildRepoContentPath` | `PUT` with `sha` [src/lib/sync/github.ts:79-91]() |
| **Gitee** | Base64 via `Buffer` | `buildRepoContentPath` | `PUT` or `POST` [src/lib/sync/gitee.ts:167-181]() |
| **GitLab** | Base64 via `uint8ArrayToBase64` | Direct path | `POST` (API handles updates) [src/app/core/setting/components/upload-store.tsx:77-83]() |
| **Gitea** | Base64 via `uint8ArrayToBase64` | Direct path | `POST` (API handles updates) [src/app/core/setting/components/upload-store.tsx:91-97]() |

### SHA and Conflict Management

During file operations, the application uses a `SyncConfirmDialog` to handle state mismatches. If a local file's SHA does not match the remote SHA, the `sync-sha-mismatch` event is emitted via an `emitter` [src/components/sync-confirm-dialog.tsx:79](). This triggers a dialog allowing the user to force an upload or cancel the operation [src/components/sync-confirm-dialog.tsx:65-76]().

**Sources:** [src/components/sync-confirm-dialog.tsx:40-84](), [src/lib/sync/remote-file.ts:13-42](), [src/lib/sync/github.ts:116-151]()

## Settings State Management (Zustand)

The `useSettingsSyncStore` provides a high-level API for UI components to trigger synchronization.

```typescript
interface SettingsSyncState {
  syncState: boolean
  lastSyncTime: string
  uploadSettings: () => Promise<boolean>
  downloadSettings: () => Promise<boolean>
}
```

This store encapsulates the complexity of loading the `Tauri Store`, filtering data, and communicating with the remote Git providers. It updates the `lastSyncTime` upon successful completion of either an upload or download [src/stores/settingsSync.ts:86-160]().

**Sources:** [src/stores/settingsSync.ts:11-171]()

---

# Page: Settings and Configuration

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/core/setting/ai/create.tsx](src/app/core/setting/ai/create.tsx)
- [src/app/core/setting/ai/page.tsx](src/app/core/setting/ai/page.tsx)
- [src/app/core/setting/config.tsx](src/app/core/setting/config.tsx)
- [src/app/core/setting/page.tsx](src/app/core/setting/page.tsx)
- [src/lib/ai/provider-templates-runtime.ts](src/lib/ai/provider-templates-runtime.ts)

</details>



This page provides an overview of NoteGen's settings and configuration system, including the settings UI navigation structure, state management architecture, and data persistence mechanisms. The application provides a comprehensive settings interface organized into multiple categories, each accessible through a dedicated settings page.

For detailed information about specific settings categories, see:
- [AI Configuration](#6.1) — Managing AI providers, models, API keys, feature-specific model assignments (chat, embedding, TTS, STT), and provider templates
- [Synchronization Settings](#6.2) — Git provider credentials, repository names, auto-sync intervals, and sync exclusion rules
- [Internationalization](#6.3) — Multi-language support system (zh, en, ja, pt-BR, zh-TW), translation key structure, and locale management
- [UI Customization](#6.4) — Theme settings, UI scaling, custom CSS injection, toolbar configuration (drag-and-drop reordering), and text size controls

## Settings System Architecture

NoteGen's settings system is built on a three-layer architecture that provides state management, data persistence, and a user-friendly interface.

```mermaid
graph TB
    subgraph "UI_Layer[UI Layer]"
        SettingsPage["src/app/core/setting/page.tsx"]
        CategoryPages["Category Pages<br/>(ai, sync, editor, etc.)"]
        SettingComponents["Setting Components<br/>(FormItem, ModelSelect, etc.)"]
    end
    
    subgraph "State_Layer[State Management Layer]"
        useSettingStore["useSettingStore<br/>(Zustand Store)"]
        SettingState["Application State<br/>- aiModelList<br/>- primaryModel<br/>- language<br/>- darkMode<br/>- etc."]
    end
    
    subgraph "Persistence_Layer[Persistence Layer]"
        TauriStore["@tauri-apps/plugin-store"]
        StoreJSON["store.json<br/>(Key-Value Storage)"]
    end
    
    subgraph "Config_Types[Configuration Types]"
        baseConfig["baseConfig<br/>(Navigation Structure)"]
        AiConfig["AiConfig<br/>(AI Provider Settings)"]
        ModelConfig["ModelConfig<br/>(Specific Model Settings)"]
    end
    
    SettingsPage --> CategoryPages
    CategoryPages --> SettingComponents
    SettingComponents --> useSettingStore
    useSettingStore --> SettingState
    
    useSettingStore <-->|"store.get/set"| TauriStore
    TauriStore <-->|"read/write"| StoreJSON
    
    baseConfig -.->|"defines"| CategoryPages
    AiConfig -.->|"typed by"| SettingState
    ModelConfig -.->|"child of"| AiConfig
```

**Architecture Layers:**

| Layer | Components | Responsibilities |
|-------|-----------|------------------|
| **UI Layer** | Settings pages, form components | User interaction, input validation, display. |
| **State Management** | `useSettingStore` (Zustand) | In-memory state, reactive updates, computed values. |
| **Persistence** | Tauri Store (`store.json`) | Durable storage, cross-session data retention. |

Sources: [src/app/core/setting/config.tsx:23-104](), [src/app/core/setting/page.tsx:7-18](), [src/app/core/setting/ai/page.tsx:127-137]()

## Settings Navigation Structure

The settings interface is organized into a sidebar navigation system defined by `baseConfig` in [src/app/core/setting/config.tsx:23-104](), which maps icons to setting page anchors. The system supports automatic navigation state persistence through `lastSettingPage` [src/app/core/setting/page.tsx:8-17]().

**Settings Navigation Configuration:**

```mermaid
graph TB
    subgraph "Navigation_Config[baseConfig Navigation]"
        IconConfig["Icon + Anchor Mapping"]
        Separators["Divider Entries ('-')"]
    end
    
    subgraph "Settings_Categories[Settings Categories]"
        About["about<br/>(Store icon)"]
        General["general<br/>(Settings icon)"]
        Chat["chat<br/>(MessageSquare icon)"]
        Sync["sync<br/>(DatabaseBackup icon)"]
        AI["ai<br/>(BotMessageSquare icon)"]
        RAG["rag<br/>(Book icon)"]
        File["file<br/>(FolderOpen icon)"]
        Shortcuts["shortcuts<br/>(KeyboardIcon icon)"]
        Dev["dev<br/>(UserRoundCog icon)"]
    end
    
    subgraph "Navigation_Logic[Navigation Logic]"
        MainPage["src/app/core/setting/page.tsx"]
        RedirectLogic["redirect()"]
        LastPageState["lastSettingPage state"]
        CategoryRoute["/core/setting/{anchor}"]
    end
    
    IconConfig --> About
    IconConfig --> General
    IconConfig --> Sync
    IconConfig --> AI
    IconConfig --> File
    IconConfig --> Dev
    
    MainPage --> RedirectLogic
    RedirectLogic --> LastPageState
    LastPageState --> CategoryRoute
    
    CategoryRoute -.->|"sets"| LastPageState
```

The settings are organized into logical groups separated by dividers in the `baseConfig` array [src/app/core/setting/config.tsx:44-99]().

Sources: [src/app/core/setting/config.tsx:23-104](), [src/app/core/setting/page.tsx:1-24]()

## AI Configuration and Provider Templates

The AI settings are built around `AiConfig` and `ModelConfig` interfaces [src/app/core/setting/config.tsx:110-139](). NoteGen supports multi-model configurations per provider, allowing users to define specific models for different tasks (Chat, TTS, STT, Embedding, etc.).

### Provider Templates
NoteGen includes both built-in and remote provider templates to simplify the setup process:
*   **Built-in Templates**: Defined in `builtinProviderTemplates` including ChatGPT, Gemini, Ollama, and LM Studio [src/app/core/setting/config.tsx:149-176]().
*   **Remote Templates**: Fetched dynamically via `fetchRemoteProviderTemplates` from a configuration service [src/lib/ai/provider-templates-runtime.ts:182-220]().
*   **Template Sources**: Configurations are flagged as `builtin`, `remote`, or `custom` [src/app/core/setting/config.tsx:126]().

### Configuration Creation Workflow
The `CreateConfig` component [src/app/core/setting/ai/create.tsx:173-210]() allows users to add new providers. It utilizes `loadProviderTemplates` to merge local and remote options, providing a unified list of templates for the user to choose from [src/app/core/setting/ai/create.tsx:47-75]().

Sources: [src/app/core/setting/config.tsx:110-176](), [src/app/core/setting/ai/create.tsx:1-210](), [src/lib/ai/provider-templates-runtime.ts:141-160]()

## Data Persistence with Tauri Store

NoteGen uses Tauri's key-value store plugin (`@tauri-apps/plugin-store`) to persist settings across application sessions. The store file (`store.json`) is automatically managed by the Tauri runtime.

**Persistence Flow:**

```mermaid
graph LR
    subgraph "Write_Flow[Write Flow]"
        UserAction["User Changes Setting"]
        UpdateConfig["updateAiConfig()"]
        StoreSet["await store.set('aiModelList', list)"]
        StoreJSON["store.json updated"]
    end
    
    subgraph "Read_Flow[Read Flow]"
        AppStart["Application Startup"]
        LoadTemplates["loadProviderTemplates()"]
        StoreGet["await store.get(PROVIDER_TEMPLATE_CACHE_KEY)"]
        ZustandState["Zustand Store Updated"]
    end
    
    subgraph "Store_Operations[Store Operations]"
        LoadStore["Store.load('store.json')"]
        GetKey["store.get(key)"]
        SetKey["store.set(key, value)"]
        SaveStore["store.save()"]
    end
    
    UserAction --> UpdateConfig
    UpdateConfig --> StoreSet
    StoreSet --> StoreJSON
    
    AppStart --> LoadTemplates
    LoadTemplates --> StoreGet
    StoreGet --> ZustandState
    
    LoadStore --> GetKey
    GetKey --> SetKey
    SetKey --> SaveStore
```

The application uses `Store.load('store.json')` to interact with the filesystem [src/app/core/setting/ai/page.tsx:128](). Updates to the AI configuration are saved immediately to ensure data integrity [src/app/core/setting/ai/page.tsx:132-136]().

Sources: [src/app/core/setting/ai/page.tsx:127-137](), [src/lib/ai/provider-templates-runtime.ts:151-160](), [src/app/core/setting/ai/create.tsx:87-108]()

## Security and API Key Management

NoteGen implements secure handling of sensitive configuration data:
*   **Visibility Control**: API keys in the UI can be toggled between masked and visible states using `apiKeyVisible` [src/app/core/setting/ai/page.tsx:42]().
*   **Direct Links**: Provider templates include `apiKeyUrl` to direct users to the official provider dashboard for key generation [src/app/core/setting/config.tsx:155-162]().
*   **Custom Headers**: Users can define arbitrary key-value pairs for headers, supporting specialized proxy or authentication requirements [src/app/core/setting/ai/page.tsx:55-65]().

Sources: [src/app/core/setting/ai/page.tsx:42-65](), [src/app/core/setting/config.tsx:128-129]()

---

# Page: AI Configuration

# AI Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/ai.rs](src-tauri/src/ai.rs)
- [src/app/core/setting/ai/create.tsx](src/app/core/setting/ai/create.tsx)
- [src/app/core/setting/ai/default-models.tsx](src/app/core/setting/ai/default-models.tsx)
- [src/app/core/setting/ai/model-card.tsx](src/app/core/setting/ai/model-card.tsx)
- [src/app/core/setting/ai/modelSelect.tsx](src/app/core/setting/ai/modelSelect.tsx)
- [src/app/core/setting/ai/page.tsx](src/app/core/setting/ai/page.tsx)
- [src/app/core/setting/components/model-select.tsx](src/app/core/setting/components/model-select.tsx)
- [src/app/core/setting/config.tsx](src/app/core/setting/config.tsx)
- [src/app/core/setting/defaultModel/page.tsx](src/app/core/setting/defaultModel/page.tsx)
- [src/app/core/setting/defaultModel/setting.tsx](src/app/core/setting/defaultModel/setting.tsx)
- [src/app/core/setting/page.tsx](src/app/core/setting/page.tsx)
- [src/app/core/setting/prompt/page.tsx](src/app/core/setting/prompt/page.tsx)
- [src/app/core/setting/prompt/setting-prompt.tsx](src/app/core/setting/prompt/setting-prompt.tsx)
- [src/lib/ai/chat.ts](src/lib/ai/chat.ts)
- [src/lib/ai/completion.ts](src/lib/ai/completion.ts)
- [src/lib/ai/embedding.ts](src/lib/ai/embedding.ts)
- [src/lib/ai/placeholder.ts](src/lib/ai/placeholder.ts)
- [src/lib/ai/provider-templates-runtime.ts](src/lib/ai/provider-templates-runtime.ts)
- [src/lib/ai/utils.ts](src/lib/ai/utils.ts)
- [src/lib/audio.ts](src/lib/audio.ts)
- [src/stores/prompt.ts](src/stores/prompt.ts)

</details>



This page documents the AI configuration system, which manages AI service providers, models, API keys, and their feature-specific assignments. The configuration supports multiple providers (OpenAI, Anthropic, Google Gemini, Ollama, SiliconFlow, etc.) and allows users to create custom configurations or use pre-defined provider templates.

---

## Configuration Data Structure

The AI configuration system uses two primary data structures defined in [src/app/core/setting/config.tsx](): `AiConfig` for provider-level configuration and `ModelConfig` for individual model settings.

### AiConfig Structure
[src/app/core/setting/config.tsx:120-139]()
```typescript
export interface AiConfig {
  key: string              // Unique identifier (UUID)
  title: string           // Display name for the configuration
  apiKey?: string         // API authentication key
  baseURL?: string        // API endpoint URL
  templateKey?: string    // Reference to a builtin template
  templateSource?: 'builtin' | 'remote' | 'custom'
  icon?: string           // Icon URL
  customHeaders?: Record<string, string>  // Custom HTTP headers
  models?: ModelConfig[]  // Array of model configurations
}
```

### ModelConfig Structure
[src/app/core/setting/config.tsx:110-118]()
```typescript
export interface ModelConfig {
  id: string              // Unique identifier (UUID)
  model: string           // Model name (e.g., "gpt-4o")
  modelType: ModelType    // 'chat' | 'embedding' | 'tts' | 'stt' | 'rerank'
  temperature?: number    // Sampling temperature
  topP?: number          // Nucleus sampling
  voice?: string         // Voice ID for TTS
  enableStream?: boolean  // Stream toggle
}
```

**Configuration Data Flow**

```mermaid
graph TB
    subgraph "Data Storage"
        StoreJSON["store.json<br/>Tauri Plugin Store"]
    end
    
    subgraph "State Management"
        SettingStore["useSettingStore<br/>src/stores/setting.ts"]
        aiModelList["aiModelList: AiConfig[]"]
    end
    
    subgraph "UI Components"
        AiPage["AiPage<br/>src/app/core/setting/ai/page.tsx"]
        ModelSelect["ModelSelect<br/>src/app/core/setting/components/model-select.tsx"]
        CreateConfig["CreateConfigDialog<br/>src/app/core/setting/ai/create.tsx"]
    end
    
    subgraph "Logic & Utils"
        GetAISettings["getAISettings()<br/>src/lib/ai/utils.ts"]
        ProviderRuntime["loadProviderTemplates()<br/>src/lib/ai/provider-templates-runtime.ts"]
    end
    
    StoreJSON -->|"load aiModelList"| SettingStore
    SettingStore --> aiModelList
    
    aiModelList --> AiPage
    aiModelList --> ModelSelect
    
    ProviderRuntime -->|"fetch templates"| CreateConfig
    CreateConfig -->|"v4() UUID"| AiPage
    
    AiPage -->|"store.set('aiModelList')"| StoreJSON
    ModelSelect -->|"store.set('primaryModel')"| StoreJSON
    
    GetAISettings -->|"read store"| StoreJSON
```
Sources: [src/app/core/setting/ai/page.tsx:33-137](), [src/lib/ai/utils.ts:33-79](), [src/app/core/setting/components/model-select.tsx:126-176]()

---

## Provider Templates

The system includes pre-configured templates for popular AI providers. These templates simplify setup by providing default endpoints and documentation links.

### Built-in Templates
[src/app/core/setting/config.tsx:149-176]()
Built-in templates include **ChatGPT**, **Gemini**, **Ollama**, and **LM Studio**. Each defines a `baseURL` and an `apiKeyUrl` for user convenience.

### Template Runtime Loading
[src/lib/ai/provider-templates-runtime.ts]()
The application can fetch remote templates to keep provider lists up-to-date without a full app update. The `loadProviderTemplates` function merges `builtinProviderTemplates` with remote sources.

Sources: [src/app/core/setting/ai/create.tsx:50-74](), [src/app/core/setting/config.tsx:149-180]()

---

## Managing Configurations

The AI configuration page (`/core/setting/ai`) provides a complete interface for managing provider configurations.

### Configuration Operations

| Operation | Implementation | Description |
|-----------|----------------|-------------|
| **Create** | `addCustomModelHandler` | Adds a new `AiConfig` from a template or blank state. [src/app/core/setting/ai/create.tsx:86-116]() |
| **Copy** | `copyConfig` | Duplicates an existing config with new UUIDs for the config and all sub-models. [src/app/core/setting/ai/page.tsx:140-162]() |
| **Delete** | `deleteCurrentConfig` | Removes the config from `store.json`. Prevents deletion of default NoteGen models. [src/app/core/setting/ai/page.tsx:165-190]() |
| **Update** | `updateAiConfig` | Persists changes to the specific `AiConfig` in the list. [src/app/core/setting/ai/page.tsx:127-137]() |

### Configuration Editing
Users can toggle API key visibility using `setApiKeyVisible` [src/app/core/setting/ai/page.tsx:42]() and manage custom HTTP headers through a key-value pair editor. The `customHeaders` are converted from a UI-friendly array to a JSON object before saving [src/app/core/setting/ai/page.tsx:61-65]().

---

## Model Management

Each provider (`AiConfig`) can contain multiple models with different capabilities.

### Model Types
The `ModelType` enum [src/app/core/setting/config.tsx:108]() defines the capabilities:
- `chat`: General conversation and writing assistance.
- `embedding`: Used for RAG (Retrieval-Augmented Generation) [src/lib/ai/embedding.ts:149-191]().
- `tts`: Text-to-Speech synthesis.
- `stt`: Speech-to-Text transcription.
- `rerank`: Re-ranking retrieved documents for better RAG accuracy [src/lib/ai/embedding.ts:199-261]().

### Model Operations
- **Add Model**: `addNewModel` creates a new `ModelConfig` with default parameters and appends it to the `currentConfig.models` array [src/app/core/setting/ai/page.tsx:68-90]().
- **Delete Model**: `deleteModel` removes a model by ID after user confirmation [src/app/core/setting/ai/page.tsx:93-108]().
- **Update Model**: `updateModelConfig` updates specific fields like `temperature` or `model` name [src/app/core/setting/ai/page.tsx:111-124]().

**Model Assignment to Features**
```mermaid
graph LR
    subgraph "Feature Specific Keys"
        Primary["primaryModel"]
        Embedding["embeddingModel"]
        Rerank["rerankingModel"]
        STT["sttModel"]
        TTS["audioModel"]
    end
    
    subgraph "Model Selection Logic"
        MS["ModelSelect Component<br/>src/app/core/setting/components/model-select.tsx"]
        GT["getTargetModelType()"]
    end
    
    MS --> GT
    GT -->|"filter chat"| Primary
    GT -->|"filter embedding"| Embedding
    GT -->|"filter rerank"| Rerank
    GT -->|"filter stt"| STT
    GT -->|"filter tts"| TTS
```
Sources: [src/app/core/setting/components/model-select.tsx:110-124](), [src/app/core/setting/components/model-select.tsx:42-68]()

---

## Model Selection System

The `ModelSelect` component [src/app/core/setting/components/model-select.tsx]() is the central UI element for assigning models to specific system roles.

### Grouped Model Display
Models are grouped by their parent provider for clarity. The `initModelList` function [src/app/core/setting/components/model-select.tsx:126-176]() iterates through all `aiModelList` entries and filters them based on the required `targetModelType` (e.g., only showing 'embedding' models when configuring the RAG system).

### Store Keys for Feature Models
The system maps UI keys to specific `store.json` keys via `getStoreKey`:
- `primaryModel` -> `primaryModel`
- `embedding` -> `embeddingModel`
- `reranking` -> `rerankingModel`
- `stt` -> `sttModel`
- `audio`/`tts` -> `audioModel`

Sources: [src/app/core/setting/components/model-select.tsx:42-68](), [src/app/core/setting/components/model-select.tsx:131-168]()

---

## Configuration Migration

The system includes a migration layer to handle legacy single-model configurations.

### Migration Logic
[src/app/core/setting/ai/page.tsx:194-219]()
The `migrateOldConfig` function checks if an `AiConfig` has the new `models` array. If missing, but a legacy `model` field exists, it creates a new `ModelConfig` object, assigns it a UUID, and wraps it in the `models` array. This ensures older user settings remain functional with the new multi-model UI.

Sources: [src/app/core/setting/ai/page.tsx:194-219](), [src/lib/ai/utils.ts:43-76]()

---

## Default Models (SiliconFlow)

NoteGen provides a default set of models powered by SiliconFlow to ensure a "zero-config" initial experience.

### SiliconFlow Integration
[src/app/core/setting/ai/default-models.tsx]()
The `DefaultModelsSection` displays pre-configured models for Chat, Embedding, and Vision. These models are identified by specific keys in `noteGenModelKeys` [src/app/core/setting/ai/page.tsx:41]() and are generally protected from deletion to maintain system stability.

Sources: [src/app/core/setting/ai/default-models.tsx:23-45](), [src/app/core/setting/ai/page.tsx:41]()

---

# Page: Synchronization Settings

# Synchronization Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/core/setting/components/setting-tab.tsx](src/app/core/setting/components/setting-tab.tsx)
- [src/app/core/setting/components/upload-store.tsx](src/app/core/setting/components/upload-store.tsx)
- [src/app/core/setting/sync/gitee-sync.tsx](src/app/core/setting/sync/gitee-sync.tsx)
- [src/app/core/setting/sync/github-sync.tsx](src/app/core/setting/sync/github-sync.tsx)
- [src/app/core/setting/sync/gitlab-sync.tsx](src/app/core/setting/sync/gitlab-sync.tsx)
- [src/app/core/setting/sync/page.tsx](src/app/core/setting/sync/page.tsx)
- [src/components/app-status.tsx](src/components/app-status.tsx)
- [src/lib/sync/gitee.ts](src/lib/sync/gitee.ts)
- [src/lib/sync/github.ts](src/lib/sync/github.ts)
- [src/lib/sync/remote-file.ts](src/lib/sync/remote-file.ts)
- [src/stores/settingsSync.ts](src/stores/settingsSync.ts)
- [src/stores/sync.ts](src/stores/sync.ts)

</details>



This document describes the synchronization configuration system in NoteGen, which enables users to sync their markdown files, notes, and application settings across devices using Git-based version control providers. The system supports multiple Git platforms with flexible authentication, repository management, auto-sync intervals, and selective settings synchronization.

---

## Overview

The synchronization settings system provides a unified interface for configuring Git-based sync across four major platforms: GitHub, Gitee, GitLab, and Gitea. Users can configure authentication credentials, customize repository names, set auto-sync intervals, and control which settings are synchronized between devices. The system maintains a "primary backup method" concept, allowing users to designate one provider as their main sync target while keeping others available.

Sources: [src/app/core/setting/sync/page.tsx:22-34](), [src/stores/setting.ts:91-181]()

---

## Git Provider Support

### Supported Providers

The system supports four Git platforms with varying configuration requirements:

| Provider | Instance Types | Authentication | Repository Naming |
|----------|---------------|----------------|-------------------|
| GitHub | Public only | Access Token | Custom or default `note-gen-sync` |
| Gitee | Public only | Access Token | Custom or default `note-gen-sync` |
| GitLab | Public + Self-hosted | Access Token (API permission) | Custom or default `note-gen-sync` |
| Gitea | Public + Self-hosted | Access Token (repository permission) | Custom or default `note-gen-sync` |

Sources: [src/app/core/setting/sync/page.tsx:97-115](), [src/stores/setting.ts:114-144]()

### Provider Configuration Structure

```mermaid
graph TB
    subgraph "GitHub_Configuration"
        GH_Token["accessToken"]
        GH_Username["githubUsername"]
        GH_AutoSync["autoSync"]
        GH_CustomRepo["githubCustomSyncRepo"]
    end
    
    subgraph "Gitee_Configuration"
        GE_Token["giteeAccessToken"]
        GE_Username["giteeUsername"]
        GE_CustomRepo["giteeCustomSyncRepo"]
    end
    
    subgraph "GitLab_Configuration"
        GL_InstanceType["gitlabInstanceType"]
        GL_CustomUrl["gitlabCustomUrl"]
        GL_Token["gitlabAccessToken"]
        GL_Username["gitlabUsername"]
        GL_CustomRepo["gitlabCustomSyncRepo"]
    end
    
    subgraph "Gitea_Configuration"
        GT_InstanceType["giteaInstanceType"]
        GT_CustomUrl["giteaCustomUrl"]
        GT_Token["giteaAccessToken"]
        GT_Username["giteaUsername"]
        GT_CustomRepo["giteaCustomSyncRepo"]
    end
    
    PrimaryBackup["primaryBackupMethod"]
    
    PrimaryBackup -.->|selects| GH_Token
    PrimaryBackup -.->|selects| GE_Token
    PrimaryBackup -.->|selects| GL_Token
    PrimaryBackup -.->|selects| GT_Token
```

**Git Provider State Management**

This diagram illustrates the state structure for each supported Git provider in the settings store.

Sources: [src/stores/setting.ts:91-149](), [src/app/core/setting/sync/page.tsx:25-33]()

---

## Authentication Configuration

### Access Token Management

Each Git provider requires an access token for authentication. The system stores these tokens in the settings store and uses them for all API operations.

**Token Storage State:**
- `accessToken`: GitHub personal access token [src/stores/setting.ts:95]()
- `giteeAccessToken`: Gitee personal token [src/stores/setting.ts:128]()
- `gitlabAccessToken`: GitLab personal token [src/stores/setting.ts:119]()
- `giteaAccessToken`: Gitea personal token [src/stores/setting.ts:139]()

### User Information Retrieval

The `AppStatus` component handles the initialization of user info and repository states upon token changes.

```mermaid
sequenceDiagram
    participant AppStatus["AppStatus"]
    participant Store["useSettingStore"]
    participant SyncStore["useSyncStore"]
    participant GitHub["lib/sync/github.ts"]
    
    AppStatus->>Store: Watch [accessToken, primaryBackupMethod]
    Store-->>AppStatus: accessToken
    AppStatus->>GitHub: getUserInfo()
    GitHub-->>AppStatus: UserInfo Object
    AppStatus->>SyncStore: setUserInfo(res.data)
    AppStatus->>Store: setGithubUsername(res.data.login)
    AppStatus->>AppStatus: checkGithubRepos()
```

**User Information Flow**

Sources: [src/components/app-status.tsx:26-86](), [src/components/app-status.tsx:174-178]()

---

## Repository Configuration

### Repository Naming and Customization

Users can define custom repository names. If left blank, the system defaults to `note-gen-sync` defined in `RepoNames.sync`.

- **GitHub**: `githubCustomSyncRepo` [src/app/core/setting/sync/github-sync.tsx:39]()
- **Gitee**: `giteeCustomSyncRepo` [src/app/core/setting/sync/gitee-sync.tsx:39]()
- **GitLab**: `gitlabCustomSyncRepo` [src/app/core/setting/sync/gitlab-sync.tsx:46]()

### Repository Status Checking

The system verifies repository existence via platform-specific libraries.

| Platform | Check Function | State Store Key |
|----------|----------------|-----------------|
| GitHub | `checkSyncRepoState` | `syncRepoState` |
| Gitee | `checkSyncRepoState` | `giteeSyncRepoState` |
| GitLab | `checkSyncProjectState` | `gitlabSyncProjectState` |
| Gitea | `checkSyncRepoState` | `giteaSyncRepoState` |

Sources: [src/components/app-status.tsx:89-171](), [src/stores/sync.ts:12-42]()

---

## Auto-Sync and Pull Settings

### Synchronization Intervals

The system supports automatic synchronization triggered by intervals or specific application events.

- **Auto Sync Interval**: Configurable via `autoSync` state. Options range from `2s` to `120s` (2 minutes), or `disabled`. [src/app/core/setting/sync/page.tsx:149-168]()
- **Auto Pull on Open**: Automatically pull changes when a file is opened (`autoPullOnOpen`). [src/app/core/setting/sync/page.tsx:172-186]()
- **Auto Pull on Switch**: Automatically pull changes when switching between files (`autoPullOnSwitch`). [src/app/core/setting/sync/page.tsx:189-195]()

Sources: [src/app/core/setting/sync/page.tsx:27-32](), [src/stores/setting.ts:104-110]()

---

## Settings Synchronization

### Store Upload/Download Mechanism

The `UploadStore` component provides manual controls to backup the entire application configuration (`store.json`) to the remote Git repository.

**Implementation Logic:**
1. **Upload**: Reads `store.json`, filters out excluded fields using `filterSyncData`, encodes to Base64, and pushes to `.settings/store.json` in the remote repo. [src/app/core/setting/upload-store.tsx:25-58]()
2. **Download**: Fetches `.settings/store.json` from the remote repo, merges it with local data using `mergeSyncData` to preserve local-only settings, and saves to the local Tauri store. [src/app/core/setting/upload-store.tsx:108-153]()

Sources: [src/app/core/setting/upload-store.tsx:19-164](), [src/stores/settingsSync.ts:33-168]()

---

## Exclusion Rules

### Device-Specific Settings

To prevent conflicts and preserve device-specific environments (like file paths), certain keys are excluded from synchronization via `filterSyncData` and `mergeSyncData`.

**Excluded Settings Examples:**
- `workspacePath`: Local directory for notes.
- `workspaceHistory`: Recent folders opened on the specific machine.
- `proxy`: Network proxy settings.
- `uiScale`: Display scaling preferences.

Sources: [src/app/core/setting/upload-store.tsx:41-42](), [src/stores/settingsSync.ts:47-50](), [src/config/sync-exclusions.ts]()

---

## Data Flow: Settings Sync

```mermaid
graph LR
    subgraph "Local_Storage"
        LS_JSON["store.json"]
    end
    
    subgraph "Processing"
        FSD["filterSyncData()"]
        MSD["mergeSyncData()"]
    end
    
    subgraph "Remote_Repository"
        RR_JSON[".settings/store.json"]
    end
    
    LS_JSON -->|"Upload"| FSD
    FSD -->|"Base64"| RR_JSON
    RR_JSON -->|"Download"| MSD
    MSD -->|"Update Store"| LS_JSON
```

**Settings Persistence and Merging**

Sources: [src/app/core/setting/upload-store.tsx:32-43](), [src/app/core/setting/upload-store.tsx:144-153]()

---

## Integration with Git APIs

The synchronization settings rely on low-level Git provider wrappers in `src/lib/sync/`. These utilities handle:
- **Path Normalization**: Converting spaces to underscores and encoding URLs. [src/lib/sync/remote-file.ts:1-42]()
- **Base64 Encoding**: Converting file content for API transmission. [src/lib/sync/github.ts:9-11]()
- **Proxy Support**: Respecting the `proxy` setting for all network requests via `@tauri-apps/plugin-http`. [src/lib/sync/github.ts:57-60]()

Sources: [src/lib/sync/github.ts:47-91](), [src/lib/sync/gitee.ts:125-181](), [src/lib/sync/remote-file.ts:44-91]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [messages/en.json](messages/en.json)
- [messages/ja.json](messages/ja.json)
- [messages/pt-BR.json](messages/pt-BR.json)
- [messages/zh-TW.json](messages/zh-TW.json)
- [messages/zh.json](messages/zh.json)
- [src/app/core/setting/general/interface-settings/language.tsx](src/app/core/setting/general/interface-settings/language.tsx)
- [src/app/core/setting/general/interface-settings/theme.tsx](src/app/core/setting/general/interface-settings/theme.tsx)
- [src/components/providers/NextIntlProvider.tsx](src/components/providers/NextIntlProvider.tsx)
- [src/hooks/useI18n.ts](src/hooks/useI18n.ts)
- [src/i18n/request.ts](src/i18n/request.ts)
- [src/lib/locales.ts](src/lib/locales.ts)
- [src/stores/article.ts](src/stores/article.ts)
- [src/stores/setting.ts](src/stores/setting.ts)

</details>



This document covers NoteGen's internationalization (i18n) system, which provides multi-language support across the application. The system uses `next-intl` to manage translations and supports Chinese (Simplified and Traditional), English, Japanese, and Portuguese (Brazilian) with runtime language switching and fallback mechanisms.

## System Architecture

The internationalization system is built on `next-intl` and follows a provider-based architecture. It utilizes a custom provider to handle message loading, locale persistence in `localStorage`, and a deep-merge fallback strategy to ensure UI stability even if specific translation keys are missing in a target language.

### Internationalization Flow

```mermaid
graph TB
    subgraph "Translation Files (JSON)"
        ZhJson["messages/zh.json"]
        EnJson["messages/en.json"] 
        JaJson["messages/ja.json"]
        PtJson["messages/pt-BR.json"]
        TwJson["messages/zh-TW.json"]
    end
    
    subgraph "Provider Logic (NextIntlProvider)"
        Storage["localStorage: app-language"]
        Merge["deepMerge (Current + zh)"]
        Load["loadMessages(locale)"]
    end
    
    subgraph "Next.js Integration"
        ReqConfig["src/i18n/request.ts"]
        ClientProvider["NextIntlClientProvider"]
    end
    
    subgraph "Components & Hooks"
        UseI18n["useI18n hook"]
        LangSettings["LanguageSettings component"]
        UseTranslations["useTranslations hook"]
    end
    
    ZhJson --> Merge
    EnJson --> Load
    Load --> Merge
    Storage --> Load
    Merge --> ClientProvider
    
    UseI18n --> Storage
    LangSettings --> UseI18n
    ClientProvider --> UseTranslations
    UseTranslations --> LangSettings
```

Sources: [src/components/providers/NextIntlProvider.tsx:5-62](), [src/hooks/useI18n.ts:5-24](), [src/i18n/request.ts:5-15](), [src/app/core/setting/general/interface-settings/language.tsx:15-34]()

### Code Entity Association

This diagram maps the natural language selection process to specific code entities and storage keys.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserSelect["User selects 'English'"]
    end

    subgraph "Code Entity Space"
        Hook["useI18n.changeLanguage('en')"]
        LS["localStorage.setItem('app-language', 'en')"]
        Reload["window.location.reload()"]
        Provider["NextIntlProvider (useEffect)"]
        Store["store.json (SettingState)"]
    end

    UserSelect --> Hook
    Hook --> LS
    Hook --> Reload
    Reload --> Provider
    Provider -- "initializes" --> Store
```

Sources: [src/hooks/useI18n.ts:13-18](), [src/components/providers/NextIntlProvider.tsx:43-46](), [src/stores/setting.ts:41-42]()

## Translation Files

Translations are organized by BCP 47 language tags in the `messages/` directory.

| File | Language | Coverage |
|------|----------|----------|
| `messages/zh.json` | Chinese (Simplified) | Primary (Fallback Source) |
| `messages/en.json` | English | Complete |
| `messages/ja.json` | Japanese | Complete |
| `messages/pt-BR.json` | Portuguese (Brazil) | Complete |
| `messages/zh-TW.json` | Chinese (Traditional) | Complete |

### Fallback Mechanism
The `NextIntlProvider` implements a `deepMerge` function. If a user selects a non-Chinese language, the system loads the target language file and the `zh.json` file. It recursively merges them, using the Chinese value as a fallback for any keys missing in the target locale.

Sources: [src/components/providers/NextIntlProvider.tsx:21-37, 56-60]()

## Key Structure and Management

The translation schema is strictly hierarchical to support scoped translation fetching via `useTranslations(scope)`.

### Hierarchy Example (Settings)
- `settings.general.interface.language.title`: The label for language selection.
- `settings.general.interface.theme.title`: The label for theme selection.
- `settings.rag.chunkSize`: Configuration for RAG vectorization.

Sources: [messages/zh.json:66-69, 230-231](), [messages/en.json:68-71, 226-227]()

## Locale Management

### State and Persistence
Locale state is managed through two primary mechanisms:
1.  **`useI18n` Hook**: Manages the `currentLocale` state and provides a `changeLanguage` function that persists the choice to `localStorage` under the key `app-language` and triggers a page reload to re-initialize the `NextIntlProvider`.
2.  **`SettingState` Store**: The `setting.ts` Zustand store tracks the `language` string and persists it to `store.json` via the Tauri Store plugin.

Sources: [src/hooks/useI18n.ts:3-18](), [src/stores/setting.ts:41-42, 232-233](), [src/components/providers/NextIntlProvider.tsx:45-46]()

### Implementation Details

| Component | Responsibility |
|-----------|----------------|
| `NextIntlProvider` | Wraps the app; handles `deepMerge` logic and asynchronous loading of JSON files. |
| `LanguageSettings` | Provides the `Select` UI in the General Settings page. |
| `useI18n` | Custom hook for retrieving and updating the active locale. |
| `getRequestConfig` | Server-side configuration for `next-intl` to validate supported locales. |

Sources: [src/components/providers/NextIntlProvider.tsx:39-74](), [src/app/core/setting/general/interface-settings/language.tsx:15-83](), [src/hooks/useI18n.ts:5-24](), [src/i18n/request.ts:8-15]()

## Usage Patterns

### Standard Component Usage
Components use the `useTranslations` hook. It is recommended to scope the hook to the specific section of the JSON to keep keys short.

```typescript
// src/app/core/setting/general/interface-settings/language.tsx
const t = useTranslations('settings.general.interface')
return <ItemTitle>{t('language.title')}</ItemTitle> 
```

Sources: [src/app/core/setting/general/interface-settings/language.tsx:16, 40]()

### Server-Side Validation
The `src/i18n/request.ts` file defines the supported locales and ensures that any request for an unsupported locale results in a `notFound()` call.

```typescript
export const locales = ['en', 'zh', 'ja', 'pt-BR', 'zh-TW'];
export const defaultLocale = 'zh';
```

Sources: [src/i18n/request.ts:5-10]()

---

# Page: UI Customization

# UI Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/tray.rs](src-tauri/src/tray.rs)
- [src-tauri/src/window.rs](src-tauri/src/window.rs)
- [src/app/core/setting/chat/condense-settings.tsx](src/app/core/setting/chat/condense-settings.tsx)
- [src/app/core/setting/chat/page.tsx](src/app/core/setting/chat/page.tsx)
- [src/app/core/setting/chat/toolbar-settings.tsx](src/app/core/setting/chat/toolbar-settings.tsx)
- [src/app/core/setting/file/page.tsx](src/app/core/setting/file/page.tsx)
- [src/app/core/setting/file/setting-assets.tsx](src/app/core/setting/file/setting-assets.tsx)
- [src/app/core/setting/file/setting-workspace.tsx](src/app/core/setting/file/setting-workspace.tsx)
- [src/app/core/setting/general/interface-settings/content-text-scale.tsx](src/app/core/setting/general/interface-settings/content-text-scale.tsx)
- [src/app/core/setting/general/interface-settings/index.tsx](src/app/core/setting/general/interface-settings/index.tsx)
- [src/app/core/setting/general/interface-settings/scale.tsx](src/app/core/setting/general/interface-settings/scale.tsx)
- [src/app/core/setting/general/interface-settings/theme-presets.tsx](src/app/core/setting/general/interface-settings/theme-presets.tsx)
- [src/app/core/setting/general/page.tsx](src/app/core/setting/general/page.tsx)
- [src/app/core/setting/record/page.tsx](src/app/core/setting/record/page.tsx)
- [src/app/core/setting/record/toolbar-settings.tsx](src/app/core/setting/record/toolbar-settings.tsx)

</details>



UI Customization provides users with extensive control over the application's visual appearance and interface layout. This system enables theme selection, interface scaling, custom CSS injection, and dynamic toolbar configuration through drag-and-drop reordering. These settings are persisted in the `store.json` file and applied globally across the application.

---

## Theme System

The application supports multiple theme modes and presets managed through `useSettingStore`.

### Theme Presets and Modes
The application includes a comprehensive preset system defined in `ThemePresets` [src/app/core/setting/general/interface-settings/theme-presets.tsx:36-235](). Presets include:
*   **Light Themes**: Reset (Default), Ocean, Forest, Sunset, Lavender, Coral Warm.
*   **Dark Themes**: Midnight, Deep Sea, Dark Forest, Dark Violet.

Each preset defines a `ColorScheme` mapping CSS variables like `background`, `foreground`, `primary`, and `accent` [src/app/core/setting/general/interface-settings/theme-presets.tsx:5-25]().

### Custom Theme Settings
The `CustomThemeSettings` component [src/app/core/setting/general/interface-settings/custom-theme.tsx]() allows users to manually override specific color tokens.

**Theme Application Flow**
```mermaid
graph TD
    User["User Selection"] --> Preset["ThemePresets.tsx"]
    Preset --> Apply["onApplyPreset(ColorScheme)"]
    Apply --> Store["useSettingStore (Zustand)"]
    Store --> Persistence["store.json (Tauri Store)"]
    Persistence --> UI["Tailwind CSS Variables Applied"]
```
Sources: [src/app/core/setting/general/interface-settings/theme-presets.tsx:36-235](), [src/app/core/setting/general/interface-settings/custom-theme.tsx:1-20]()

---

## Interface Scaling and Text Controls

The application provides multiple scaling mechanisms to accommodate different display sizes.

### Global UI Scale
The `uiScale` setting controls the overall interface size by adjusting the root `font-size` CSS property. Values range from 75% to 150% [src/app/core/setting/general/interface-settings/scale.tsx:40-41]().

```typescript
useEffect(() => {
  document.documentElement.style.fontSize = `${uiScale}%`
}, [])
```
[src/app/core/setting/general/interface-settings/scale.tsx:15-17]()

### Granular Text Scaling
Beyond global scaling, specific UI regions have independent text size controls:

| Setting | Target Component | File |
|---------|-----------------|------|
| `contentTextScale` | Editor and Chat Markdown content | [src/app/core/setting/general/interface-settings/content-text-scale.tsx]() |
| `fileManagerTextSize` | File tree navigation | [src/app/core/setting/general/interface-settings/file-manager-text-size.tsx]() |
| `recordTextSize` | Mark record list items | [src/app/core/setting/general/interface-settings/record-text-size.tsx]() |

**Scaling Architecture**
```mermaid
graph TB
    subgraph "Scaling Controllers"
        ScaleSettings["ScaleSettings.tsx"]
        ContentTextScale["ContentTextScaleSettings.tsx"]
        FileManagerText["FileManagerTextSizeSettings.tsx"]
        RecordText["RecordTextSizeSettings.tsx"]
    end
    
    subgraph "Implementation"
        uiScale["uiScale (75-150%)"] --> RootHTML["document.documentElement.style.fontSize"]
        specificScale["Component Scales"] --> TailwindVars["CSS Variables / Context"]
    end
```
Sources: [src/app/core/setting/general/interface-settings/scale.tsx:10-50](), [src/app/core/setting/general/interface-settings/index.tsx:1-23]()

---

## Toolbar Configuration

The toolbar customization system allows users to reorder and toggle visibility of toolbar buttons using drag-and-drop.

### Record Toolbar Reordering
The `ToolbarSettings` for records [src/app/core/setting/record/toolbar-settings.tsx]() utilizes `@dnd-kit` to manage tools like text, recording, scan, image, link, and file [src/app/core/setting/record/toolbar-settings.tsx:33-69]().

### Chat Toolbar Reordering
The chat interface has a separate `ToolbarSettings` [src/app/core/setting/chat/toolbar-settings.tsx](). It manages tools such as `modelSelect`, `promptSelect`, `mcpButton`, `ragSwitch`, and `clipboardMonitor` [src/app/core/setting/chat/toolbar-settings.tsx:31-57]().

**Toolbar Logic Flow**
```mermaid
graph TD
    DndContext["DndContext (dnd-kit)"] --> sensors["PointerSensor (8px constraint)"]
    sensors --> handleDragEnd["handleDragEnd(event)"]
    handleDragEnd --> arrayMove["arrayMove(config, oldIndex, newIndex)"]
    arrayMove --> setConfig["setRecordToolbarConfig / setChatToolbarConfig"]
    setConfig --> Persistence["Zustand -> store.json"]
```
Sources: [src/app/core/setting/record/toolbar-settings.tsx:126-197](), [src/app/core/setting/chat/toolbar-settings.tsx:114-190]()

---

## Workspace Customization

The workspace path defines where markdown files and assets are stored. Users can switch, reset, or clear history of workspaces.

### Path Resolution
The `SettingWorkspace` component [src/app/core/setting/file/setting-workspace.tsx]() handles directory selection via the `@tauri-apps/plugin-dialog`.

*   **Switching**: Calls `setWorkspacePath` and triggers `loadFileTree()` and `refreshSkills()` [src/app/core/setting/file/setting-workspace.tsx:48-59]().
*   **Resetting**: Reverts to the default `AppData` directory under the `article` folder [src/app/core/setting/file/setting-workspace.tsx:68-84]().

Sources: [src/app/core/setting/file/setting-workspace.tsx:16-110](), [src/app/core/setting/file/page.tsx:1-25]()

---

## Window and Tray Management

UI behavior extends to the system level via Tauri window and tray events.

### Window Behavior
The application handles close requests by hiding the window to the tray instead of terminating the process [src-tauri/src/window.rs:17-35](). Single instance logic ensures that launching the app again focuses the existing window [src-tauri/src/window.rs:38-61]().

### Tray Customization
The system tray provides quick access to the main window, settings, and exit commands [src-tauri/src/tray.rs:9-16]().
*   **Settings Menu**: Emits an `open-settings` event to the frontend [src-tauri/src/tray.rs:59]().
*   **Left Click**: Shows and focuses the main window [src-tauri/src/tray.rs:30-40]().

**System UI Interaction**
```mermaid
graph LR
    Tray["tray.rs (Rust)"] -- "webview.emit('open-settings')" --> Frontend["Next.js (React)"]
    Frontend -- "tauri::Window.hide()" --> WindowRS["window.rs (Rust)"]
    WindowRS -- "api.prevent_close()" --> OS["Operating System"]
```
Sources: [src-tauri/src/window.rs:1-74](), [src-tauri/src/tray.rs:1-68]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [next.config.ts](next.config.ts)
- [src/app/core/layout.tsx](src/app/core/layout.tsx)
- [src/app/core/main/editor/markdown/search-navigation.ts](src/app/core/main/editor/markdown/search-navigation.ts)
- [src/app/core/main/page.tsx](src/app/core/main/page.tsx)
- [src/app/globals.css](src/app/globals.css)
- [src/app/layout.tsx](src/app/layout.tsx)
- [src/app/page.tsx](src/app/page.tsx)
- [src/components/app-sidebar.tsx](src/components/app-sidebar.tsx)
- [src/components/search-dialog.tsx](src/components/search-dialog.tsx)
- [src/components/title-bar.tsx](src/components/title-bar.tsx)
- [src/components/ui/dialog.tsx](src/components/ui/dialog.tsx)
- [src/stores/sidebar.ts](src/stores/sidebar.ts)

</details>



## Purpose and Scope

This document provides an overview of NoteGen's user interface architecture, including the layout system, navigation patterns, and cross-platform UI considerations. It covers the structural organization of UI components and how they interact with the application state.

For detailed information about specific UI subsystems, see:
- [Navigation and Layout](#7.1) for sidebar navigation, resizable panels, and layout persistence.
- [Theming and Styling](#7.2) for the design system and styling architecture.
- [Keyboard Shortcuts](#7.3) for global and local keyboard shortcuts.

For state management details that drive the UI, see [State Management](#2.3).

---

## UI Architecture Overview

NoteGen's user interface is built using a **Tauri + Next.js** architecture, combining React components on the frontend with native OS integrations through the Tauri backend. The UI follows a desktop-first design with cross-platform support for macOS, Windows, Linux, and mobile platforms (Android/iOS).

### Component Hierarchy Diagram

```mermaid
graph TB
    TauriApp["Tauri Application Shell"]
    RootLayout["RootLayout<br/>(app/core/layout.tsx)"]
    TitleBar["TitleBar Component<br/>(title-bar.tsx)"]
    AppSidebar["AppSidebar Component<br/>(app-sidebar.tsx)"]
    MainPage["Main Page Layout<br/>(core/main/page.tsx)"]
    
    subgraph "Resizable Panel System (ResizablePanelGroup)"
        LeftPanel["LeftSidebar<br/>(File Tree + Tags)"]
        CenterPanel["EditorLayout<br/>(Markdown Editor)"]
        RightPanel["Chat<br/>(AI Chat Interface)"]
    end
    
    subgraph "State Management"
        SidebarStore["useSidebarStore<br/>(sidebar.ts)"]
        ArticleStore["useArticleStore"]
        SettingStore["useSettingStore"]
    end
    
    subgraph "UI Component Library"
        ShadcnUI["Shadcn/Radix UI<br/>(Sidebar, ResizablePanel, Dialog, etc.)"]
    end
    
    TauriApp --> RootLayout
    RootLayout --> TitleBar
    RootLayout --> AppSidebar
    RootLayout --> MainPage
    
    MainPage --> LeftPanel
    MainPage --> CenterPanel
    MainPage --> RightPanel
    
    TitleBar --> SidebarStore
    AppSidebar --> SidebarStore
    MainPage --> SidebarStore
    MainPage --> ArticleStore
    TitleBar --> SettingStore
    
    LeftPanel --> ShadcnUI
    CenterPanel --> ShadcnUI
    RightPanel --> ShadcnUI
```

**Sources:** [src/components/title-bar.tsx:1-371](), [src/components/app-sidebar.tsx:1-140](), [src/app/core/main/page.tsx:1-255](), [src/stores/sidebar.ts:1-170](), [src/app/core/layout.tsx:30-185]()

### Platform Detection

The application detects the platform at runtime to adjust UI behavior and layout. Desktop platforms receive a custom title bar, while mobile platforms use native controls.

**Platform Detection Flow:**

```mermaid
graph LR
    AppStart["Application Start"]
    PlatformCheck{"Platform Detection<br/>platform()"}
    
    MacOS["macOS<br/>currentPlatform = 'macos'"]
    Windows["Windows<br/>currentPlatform = 'windows'"]
    Linux["Linux<br/>currentPlatform = 'linux'"]
    Mobile["Mobile<br/>isMobile = true"]
    
    MacOSUI["Red-Green-Yellow Buttons<br/>70px Left-side padding"]
    WindowsUI["Min/Max/Close Buttons<br/>Right-side controls"]
    MobileUI["TitleBar returns null<br/>Native Controls"]
    
    AppStart --> PlatformCheck
    PlatformCheck -->|"platform() === 'macos'"| MacOS
    PlatformCheck -->|"platform() === 'windows'"| Windows
    PlatformCheck -->|"platform() === 'linux'"| Linux
    PlatformCheck -->|"isMobileDevice()"| Mobile
    
    MacOS --> MacOSUI
    Windows --> WindowsUI
    Linux --> LinuxUI
    Mobile --> MobileUI
```

The platform detection occurs in `TitleBar` [src/components/title-bar.tsx:118-134]() and determines:
- Window control button positioning (left for macOS, right for Windows/Linux).
- Drag region layout and padding (macOS requires space for traffic light buttons) [src/components/title-bar.tsx:181-188]().
- Whether to display the title bar at all (it returns `null` on mobile) [src/components/title-bar.tsx:166-168]().

**Sources:** [src/components/title-bar.tsx:118-134](), [src/components/title-bar.tsx:166-188]()

---

## Layout System

The main application layout uses a **three-panel resizable system** built with the `ResizablePanel` components from Shadcn/Radix UI. Users can dynamically show/hide and resize each panel, with layout preferences persisted.

### Three-Panel Layout Architecture

```mermaid
graph TB
    ResizablePanelGroup["ResizablePanelGroup<br/>(direction: horizontal)"]
    
    subgraph LeftPanelSection["Left Panel"]
        LeftPanel["ResizablePanel<br/>ref: leftPanelRef"]
        LeftContent["LeftSidebar<br/>(Files/Notes)"]
    end
    
    subgraph CenterPanelSection["Center Panel"]
        CenterPanel["ResizablePanel<br/>ref: centerPanelRef"]
        CenterContent["EditorLayout<br/>(Markdown Editor)"]
    end
    
    subgraph RightPanelSection["Right Panel"]
        RightPanel["ResizablePanel<br/>ref: rightPanelRef"]
        RightContent["Chat<br/>(AI Interface)"]
    end
    
    HandleLC["ResizableHandle<br/>(left-center)"]
    HandleCR["ResizableHandle<br/>(center-right)"]
    
    ResizablePanelGroup --> LeftPanel
    LeftPanel --> LeftContent
    ResizablePanelGroup --> HandleLC
    ResizablePanelGroup --> CenterPanel
    CenterPanel --> CenterContent
    ResizablePanelGroup --> HandleCR
    ResizablePanelGroup --> RightPanel
    RightPanel --> RightContent
```

**Sources:** [src/app/core/main/page.tsx:158-234]()

### Panel Visibility and Persistence

Panel visibility is managed by `useSidebarStore`. The system enforces logic to prevent "empty" states, such as preventing the closure of the last visible panel [src/stores/sidebar.ts:71-78]().

Layout configurations (panel sizes) are persisted to **localStorage** with a key pattern based on the current combination of visible panels (the `layoutKey`) [src/app/core/main/page.tsx:151-155]().

| Panel | Store Property | Minimum Size Logic |
|-------|---------------|-------------------|
| Left Sidebar | `leftSidebarVisible` | `Math.min(minSidebarPercent, 40)` |
| Center Panel | `centerPanelVisible` | `Math.min(minEditorPercent, 50)` |
| Right Sidebar | `rightSidebarVisible` | `Math.min(minSidebarPercent, 40)` |

**Sources:** [src/app/core/main/page.tsx:83-89](), [src/app/core/main/page.tsx:151-155](), [src/stores/sidebar.ts:68-137]()

---

## Navigation Components

### Application Sidebar

The `AppSidebar` component provides the primary navigation interface on the left edge. It uses Shadcn's `Sidebar` and dynamically displays items like "Write", "Search", and "GitHub Image Hosting" (if configured) [src/components/app-sidebar.tsx:31-56]().

The **Search** item is unique; clicking it triggers an `onSearchClick` callback to open the `SearchDialog` instead of navigating to a new page [src/components/app-sidebar.tsx:58-63]().

**Sources:** [src/components/app-sidebar.tsx:31-63]()

### Title Bar and Recording Toolbar

The `TitleBar` integrates window controls with a **Recording Toolbar**. This toolbar is a reorderable list of mark creation tools (Text, Audio, Image, etc.) using `@dnd-kit/sortable` [src/components/title-bar.tsx:192-216]().

**Toolbar Items:**
- `ControlText`: Text mark creation [src/components/title-bar.tsx:209]().
- `ControlRecording`: Audio recording [src/components/title-bar.tsx:211]().
- `ControlScan`: OCR/Scan functionality [src/components/title-bar.tsx:213]().
- ...and others for Images, Links, Files, and Todos.

**Sources:** [src/components/title-bar.tsx:192-216](), [src/components/title-bar.tsx:206-226]()

### Global Search Dialog

The `SearchDialog` provides a unified search interface for both articles and records. It uses fuzzy search logic via `search` utility [src/components/search-dialog.tsx:177-179]() and provides filters for "all", "record", and "article" [src/components/search-dialog.tsx:36]().

**Sources:** [src/components/search-dialog.tsx:31-221]()

---

## Styling and Global UI State

### Theming and Scaling

The UI supports a `ThemeProvider` for light/dark modes [src/app/core/layout.tsx:164-169]() and custom theme colors applied via `applyThemeColors` [src/app/core/layout.tsx:103-105]().

Global UI scaling is achieved by modifying the root font size based on the `uiScale` setting [src/app/core/layout.tsx:96-100]():
```typescript
document.documentElement.style.fontSize = `${uiScale}%`
```

### Global CSS and Variables

NoteGen uses Tailwind CSS with a custom `@theme` block in `globals.css` to map Shadcn/Radix UI variables (e.g., `--background`, `--primary`) to Tailwind utility classes [src/app/globals.css:12-35]().

**Sources:** [src/app/core/layout.tsx:96-105](), [src/app/globals.css:12-35]()

---

# Page: Navigation and Layout

# Navigation and Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [next.config.ts](next.config.ts)
- [src/app/core/main/editor/markdown/outline.tsx](src/app/core/main/editor/markdown/outline.tsx)
- [src/app/core/main/left-sidebar.tsx](src/app/core/main/left-sidebar.tsx)
- [src/app/core/main/page.tsx](src/app/core/main/page.tsx)
- [src/app/core/setting/editor/outline.tsx](src/app/core/setting/editor/outline.tsx)
- [src/app/core/setting/editor/page.tsx](src/app/core/setting/editor/page.tsx)
- [src/app/layout.tsx](src/app/layout.tsx)
- [src/app/page.tsx](src/app/page.tsx)
- [src/components/app-sidebar.tsx](src/components/app-sidebar.tsx)
- [src/components/title-bar.tsx](src/components/title-bar.tsx)
- [src/components/ui/expandable-tabs.tsx](src/components/ui/expandable-tabs.tsx)
- [src/components/ui/sidebar.tsx](src/components/ui/sidebar.tsx)
- [src/lib/agent/tools/chat-tools.ts](src/lib/agent/tools/chat-tools.ts)
- [src/lib/agent/tools/mark-tools.ts](src/lib/agent/tools/mark-tools.ts)
- [src/lib/agent/tools/tag-tools.ts](src/lib/agent/tools/tag-tools.ts)
- [src/lib/editor-layout-styles.ts](src/lib/editor-layout-styles.ts)
- [src/lib/outline-preferences.ts](src/lib/outline-preferences.ts)
- [src/lib/outline-styles.ts](src/lib/outline-styles.ts)
- [src/stores/sidebar.ts](src/stores/sidebar.ts)

</details>



This document describes NoteGen's navigation system and adaptive layout architecture. It covers the application sidebar for page navigation, the three-panel resizable layout system, the title bar with its toolbar and window controls, and the state management mechanisms that persist panel visibility and sizes across sessions.

## Navigation Architecture

NoteGen uses a multi-level navigation system consisting of a vertical application sidebar for primary navigation and a horizontal title bar for window controls and contextual actions.

### Application Sidebar Structure

The `AppSidebar` component provides the primary navigation interface, rendered as a narrow vertical sidebar on the left edge of the application window.

**Diagram: Application Sidebar Component Structure**

```mermaid
graph TB
    AppSidebar["AppSidebar Component<br/>(src/components/app-sidebar.tsx)"]
    
    subgraph "Shadcn UI Components"
        Sidebar["Sidebar<br/>Fixed width container"]
        SidebarHeader["SidebarHeader<br/>Status display"]
        SidebarContent["SidebarContent<br/>Navigation items"]
        SidebarFooter["SidebarFooter<br/>Settings & pin"]
    end
    
    subgraph "Navigation Items State"
        ItemsArray["items[] array<br/>useState"]
        DefaultItems["Default: Write, Search"]
        DynamicItems["Dynamic: GitHub Image"]
    end
    
    subgraph "Navigation Handlers"
        menuHandler["menuHandler()<br/>Route navigation"]
        StoreLoad["Store.load('store.json')<br/>Persist currentPage"]
    end
    
    AppSidebar --> Sidebar
    Sidebar --> SidebarHeader
    Sidebar --> SidebarContent
    Sidebar --> SidebarFooter
    
    SidebarHeader --> AppStatus["AppStatus<br/>Sync indicator"]
    SidebarContent --> ItemsArray
    ItemsArray --> DefaultItems
    ItemsArray --> DynamicItems
    
    SidebarContent --> menuHandler
    menuHandler --> StoreLoad
    
    SidebarFooter --> PinToggle["PinToggle<br/>Window pin"]
    SidebarFooter --> SettingsButton["Settings Button<br/>/core/setting route"]
```

Sources: [src/components/app-sidebar.tsx:1-140]()

The sidebar maintains a state-driven navigation system where menu items are defined in the `items` array [src/components/app-sidebar.tsx:31-43](). Each item contains a `title`, `url`, `icon`, and optional `isActive` flag. The active state is determined by comparing the current `pathname` with the item's `url` [src/components/app-sidebar.tsx:96]().

### Dynamic Feature Discovery

The sidebar implements dynamic feature discovery to conditionally display navigation items based on user configuration. This is demonstrated by the GitHub Image Hosting feature.

**Diagram: Dynamic Navigation Item Registration**

```mermaid
sequenceDiagram
    participant Component as AppSidebar
    participant Store as Store.load('store.json')
    participant ImageStore as useImageStore
    participant ItemsState as items[] useState
    
    Component->>ImageStore: Monitor imageRepoUserInfo
    ImageStore-->>Component: User info changes
    
    Component->>Store: get('githubImageUsername')
    Component->>Store: get('githubImageAccessToken')
    
    alt Credentials exist AND item not in array
        Component->>ItemsState: Add GitHub Image item
        Note over ItemsState: New item with url=/core/image
    end
```

Sources: [src/components/app-sidebar.tsx:45-56](), [src/components/app-sidebar.tsx:71-73]()

The `initGithubImageHosting()` function checks for stored credentials and conditionally adds the GitHub Image Hosting navigation item [src/components/app-sidebar.tsx:45-56](). This pattern can be extended for other features requiring authentication or configuration.

### Route Navigation Handler

Navigation is handled by the `menuHandler` function which implements special logic for different navigation types:

| Action Type | URL Pattern | Behavior |
|-------------|-------------|----------|
| Search | `/core/search` | Opens search dialog via `onSearchClick`, no route change [src/components/app-sidebar.tsx:60-63]() |
| Standard | `/core/main`, `/core/image` | Route navigation + store persistence [src/components/app-sidebar.tsx:65-68]() |
| Settings | `/core/setting` | Toggled from footer; handles back/forth logic [src/components/app-sidebar.tsx:121-127]() |

Sources: [src/components/app-sidebar.tsx:58-69](), [src/components/app-sidebar.tsx:112-137]()

The handler persists the current page to `store.json` using the key `currentPage` [src/components/app-sidebar.tsx:67-68](), enabling session restoration.

## Three-Panel Layout System

The main application layout uses a resizable three-panel architecture implemented through the `react-resizable-panels` library. The layout consists of a left sidebar (file tree), center panel (markdown editor), and right sidebar (chat interface).

### Panel Architecture

**Diagram: ResizablePanel Layout Structure**

```mermaid
graph LR
    subgraph "src/app/core/main/page.tsx"
        ResizableWrapper["ResizableWrapper Component"]
        
        subgraph "Panel State"
            leftSidebarVisible["leftSidebarVisible<br/>useSidebarStore"]
            centerPanelVisible["centerPanelVisible<br/>useSidebarStore"]
            rightSidebarVisible["rightSidebarVisible<br/>useSidebarStore"]
        end
        
        subgraph "ResizablePanelGroup"
            LeftPanel["ResizablePanel<br/>ref=leftPanelRef<br/>collapsible=true"]
            CenterPanel["ResizablePanel<br/>ref=centerPanelRef<br/>collapsible=true"]
            RightPanel["ResizablePanel<br/>ref=rightPanelRef<br/>collapsible=true"]
            
            Handle1["ResizableHandle<br/>handle-left-center"]
            Handle2["ResizableHandle<br/>handle-center-right"]
        end
        
        subgraph "Panel Content"
            LeftSidebar["LeftSidebar<br/>File tree"]
            EditorLayout["EditorLayout<br/>Markdown editor"]
            Chat["Chat<br/>AI dialogue"]
        end
    end
    
    ResizableWrapper --> leftSidebarVisible
    ResizableWrapper --> centerPanelVisible
    ResizableWrapper --> rightSidebarVisible
    
    leftSidebarVisible --> LeftPanel
    centerPanelVisible --> CenterPanel
    rightSidebarVisible --> RightPanel
    
    LeftPanel --> LeftSidebar
    CenterPanel --> EditorLayout
    RightPanel --> Chat
    
    LeftPanel --> Handle1
    Handle1 --> CenterPanel
    CenterPanel --> Handle2
    Handle2 --> RightPanel
```

Sources: [src/app/core/main/page.tsx:58-235]()

### Layout Key System

The layout system generates dynamic layout keys based on visible panels to manage separate size configurations for different panel combinations [src/app/core/main/page.tsx:76-81]():

```typescript
const visiblePanels = [
  leftSidebarVisible && 'left',
  centerPanelVisible && 'center',
  rightSidebarVisible && 'right'
].filter(Boolean)
const layoutKey = visiblePanels.join('-')
```

The `getDefaultLayout` function retrieves these persisted sizes from `localStorage` using keys like `react-resizable-panels:main-layout:${layoutKey}` [src/app/core/main/page.tsx:18-35]().

| Layout Key | Visible Panels | Default Sizes |
|------------|----------------|---------------|
| `left-center-right` | All three | `[20, 50, 30]` |
| `left-center` | Left + Center | `[30, 70, 0]` |
| `center-right` | Center + Right | `[0, 60, 40]` |
| `left-right` | Left + Right | `[50, 0, 50]` |

Sources: [src/app/core/main/page.tsx:17-56]()

### Minimum Size Constraints

The layout system enforces minimum sizes to ensure usability. These are calculated dynamically based on window width [src/app/core/main/page.tsx:83-89]():

- `MIN_SIDEBAR_WIDTH_PX = 280`: Minimum width for side panels [src/app/core/main/page.tsx:70]()
- `MIN_EDITOR_WIDTH_PX = 400`: Minimum width for markdown editor [src/app/core/main/page.tsx:71]()

### Layout Persistence

The `onLayout` callback is invoked whenever panel sizes change [src/app/core/main/page.tsx:151-155](). It saves the current sizes to `localStorage` under the dynamic `layoutKey` [src/app/core/main/page.tsx:153-154]().

### Dynamic Panel Rendering

The `renderLayout()` function constructs the panel hierarchy. It uses `collapsible={true}` and `collapsedSize={0}` to allow panels to be fully hidden [src/app/core/main/page.tsx:169-170](). Visibility transitions are managed via `ImperativePanelHandle` refs (`expand()` / `collapse()`) inside a `useEffect` hook [src/app/core/main/page.tsx:101-131]().

## Title Bar

The title bar provides window controls, contextual toolbars, and panel visibility toggles.

### Platform-Specific Rendering

The title bar adapts its layout based on the host platform detected via `@tauri-apps/plugin-os` [src/components/title-bar.tsx:123-130]().

- **macOS**: Red/Green/Yellow buttons are native; the title bar applies `paddingLeft: 70px` to avoid overlap [src/components/title-bar.tsx:184-185]().
- **Windows/Linux**: Custom buttons for minimize, maximize, and close are rendered on the right [src/components/title-bar.tsx:339-365]().

The title bar uses `data-tauri-drag-region` to enable window dragging [src/components/title-bar.tsx:187]().

### Toolbar Configuration System

The title bar hosts a draggable toolbar for recording controls, implemented using `@dnd-kit` [src/components/title-bar.tsx:192-201]().

**Diagram: Toolbar Drag-and-Drop System**

```mermaid
graph TB
    subgraph "Toolbar State"
        recordToolbarConfig["recordToolbarConfig<br/>useSettingStore"]
    end
    
    subgraph "DnD Kit Logic"
        DndContext["DndContext<br/>sensors, onDragEnd"]
        SortableContext["SortableContext<br/>horizontalListSortingStrategy"]
    end
    
    subgraph "Components"
        ControlText["ControlText"]
        ControlRecording["ControlRecording"]
        ControlScan["ControlScan"]
        ControlImage["ControlImage"]
    end
    
    recordToolbarConfig --> DndContext
    DndContext --> SortableContext
    SortableContext --> ControlText
    SortableContext --> ControlRecording
    SortableContext --> ControlScan
    SortableContext --> ControlImage
```

Sources: [src/components/title-bar.tsx:76-116](), [src/components/title-bar.tsx:192-218]()

### Panel Visibility Controls

The title bar provides toggle buttons for all three panels (`PanelLeft`, `SquarePen`, `PanelRight`). It implements a safety check `wouldCauseLeftOnly` to prevent the user from closing all panels or entering an invalid UI state [src/components/title-bar.tsx:59-75]().

## Editor Layout Styles

NoteGen supports a "Centered Content" mode for the markdown editor, which constrains the text width for better readability.

| Option | Class Applied |
|--------|---------------|
| Centered Content | `max-w-3xl mx-auto px-4` |
| Standard Content | `px-10` |
| Outline Open (Left) | `pl-72` |
| Outline Open (Right) | `pr-72` |

Sources: [src/lib/editor-layout-styles.ts:1-22]()

### Outline Panel

The editor includes a table of contents (Outline) that can be rendered as a side panel or a drawer [src/app/core/main/editor/markdown/outline.tsx:74-81]().
- **Panel Mode**: Fixed width `w-64`, can be placed on the left or right [src/lib/outline-styles.ts:1-16]().
- **Drawer Mode**: Used for smaller viewports or specific UI configurations [src/app/core/main/editor/markdown/outline.tsx:79]().

## Panel Visibility State Management

Panel visibility is managed by the `useSidebarStore` Zustand store.

### State Initialization Strategy

The store implements a two-phase initialization [src/stores/sidebar.ts:146-170]():
1. **Initial State**: Derived from `localStorage` immediately to avoid layout shifts [src/stores/sidebar.ts:24-36]().
2. **Persistence**: `initSidebarState()` loads values from the Tauri `store.json` plugin store [src/stores/sidebar.ts:147-151]().

### Toggle Logic and Safety

Each toggle action (e.g., `toggleCenterPanel`) calculates the current `visibleCount` and prevents the action if it would leave the application with no visible panels or an unsupported configuration [src/stores/sidebar.ts:89-103]().

---

Sources: [src/components/app-sidebar.tsx:1-140](), [src/app/core/main/page.tsx:1-252](), [src/components/title-bar.tsx:1-371](), [src/stores/sidebar.ts:1-170](), [src/lib/editor-layout-styles.ts:1-23](), [src/lib/outline-styles.ts:1-22]()

---

# Page: Theming and Styling

# Theming and Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components.json](components.json)
- [postcss.config.mjs](postcss.config.mjs)
- [public/markdown/github-markdown-dark.css](public/markdown/github-markdown-dark.css)
- [public/markdown/github-markdown-light.css](public/markdown/github-markdown-light.css)
- [src/app/core/layout.tsx](src/app/core/layout.tsx)
- [src/app/core/main/editor/markdown/search-navigation.ts](src/app/core/main/editor/markdown/search-navigation.ts)
- [src/app/core/main/editor/markdown/slash-command/suggestion.tsx](src/app/core/main/editor/markdown/slash-command/suggestion.tsx)
- [src/app/core/main/editor/markdown/style.css](src/app/core/main/editor/markdown/style.css)
- [src/app/core/main/file/index.tsx](src/app/core/main/file/index.tsx)
- [src/app/globals.css](src/app/globals.css)
- [src/components/search-dialog.tsx](src/components/search-dialog.tsx)
- [src/components/ui/dialog.tsx](src/components/ui/dialog.tsx)
- [src/components/ui/diff-viewer.tsx](src/components/ui/diff-viewer.tsx)
- [src/lib/agent/react-diff-helpers.ts](src/lib/agent/react-diff-helpers.ts)
- [src/lib/is-editable-keyboard-target.ts](src/lib/is-editable-keyboard-target.ts)

</details>



## Purpose and Scope

This document covers NoteGen's theming and styling system, including the transition to a Shadcn/UI and Radix-based architecture, CSS variable management via Tailwind CSS v4, and the multi-layered customization system (UI scaling, custom colors, and CSS injection). The system provides both user-facing theme customization and a robust infrastructure for developers to build responsive, accessible components.

---

## Theme System Architecture

NoteGen uses `next-themes` for theme management, providing dark/light mode switching with system preference detection. The architecture has evolved to use Tailwind CSS v4's `@theme` block for mapping HSL variables to utility classes.

### Theme State and Application Flow

The theme state is managed through `useSettingStore` and applied globally via the `ThemeProvider` in the root layout.

```mermaid
graph TB
    subgraph "Theme State Management"
        "useSettingStore"["useSettingStore (setting.ts)"]
        "ThemeProvider"["ThemeProvider (next-themes)"]
        "StoreJSON"["store.json (persistent storage)"]
    end
    
    subgraph "Styling Infrastructure"
        "GlobalsCSS"["globals.css (@theme inline)"]
        "ThemeUtils"["applyThemeColors (theme-utils.ts)"]
        "TailwindV4"["Tailwind CSS v4 Engine"]
    end
    
    subgraph "Application Points"
        "RootLayout"["RootLayout (layout.tsx)"]
        "RadixUI"["Radix UI / Shadcn Components"]
        "TiptapEditor"["Tiptap Editor (style.css)"]
    end
    
    "useSettingStore" --> "StoreJSON"
    "StoreJSON" --> "ThemeProvider"
    "ThemeProvider" --> "RootLayout"
    
    "RootLayout" --> "ThemeUtils"
    "ThemeUtils" --> "GlobalsCSS"
    "GlobalsCSS" --> "TailwindV4"
    "TailwindV4" --> "RadixUI"
    "TailwindV4" --> "TiptapEditor"
```

**Sources:** [src/app/core/layout.tsx:3-169](), [src/app/globals.css:12-35](), [src/app/core/layout.tsx:103-105]()

---

## Design System: Shadcn & Radix UI

The application relies on the Shadcn/UI component library, which is built on top of Radix UI primitives. This provides accessible, unstyled components that are themed using CSS variables defined in `globals.css`.

### Component Implementation Pattern
Components like `Dialog` and `SearchDialog` utilize Radix primitives for logic (focus trapping, keyboard navigation) and Tailwind for styling.

| Component | File Path | Radix Primitive |
|-----------|-----------|-----------------|
| Dialog | [src/components/ui/dialog.tsx:4-9]() | `@radix-ui/react-dialog` |
| Drawer | [src/components/search-dialog.tsx:12-12]() | `vaul` (Drawer primitive) |
| Command | [src/components/search-dialog.tsx:6-11]() | `cmdk` |

**Sources:** [src/components/ui/dialog.tsx:1-59](), [src/components/search-dialog.tsx:1-20]()

---

## CSS Variable Architecture (Tailwind v4)

NoteGen defines its color palette using HSL variables in the `@layer base` of `globals.css`. These are mapped to Tailwind colors in the `@theme inline` block.

### Color Mapping
```css
/* globals.css:12-35 */
@theme inline {
  --color-background: hsl(var(--background));
  --color-foreground: hsl(var(--foreground));
  --color-primary: hsl(var(--primary));
  --color-accent: hsl(var(--accent));
  --color-border: hsl(var(--border));
  /* ... */
}
```

### Dark Mode Implementation
Dark mode is triggered by a `.dark` class applied to the `html` or `body` element. It overrides the HSL values to provide the dark palette.

```css
/* globals.css:159-180 */
.dark {
  --background: 240 10% 3.9%;
  --foreground: 0 0% 98%;
  --primary: 0 0% 98%;
  --border: 240 3.7% 15.9%;
}
```

**Sources:** [src/app/globals.css:12-35](), [src/app/globals.css:113-211]()

---

## UI Customization Mechanisms

### Global UI Scaling
The `uiScale` setting allows users to zoom the entire interface. This is implemented by modifying the root font size, which affects all `rem`-based measurements.

```typescript
// src/app/core/layout.tsx:96-100
useEffect(() => {
  if (uiScale && uiScale !== 100) {
    document.documentElement.style.fontSize = `${uiScale}%`
  }
}, [uiScale])
```

### Custom Theme Colors
Users can define `customThemeColors` in the settings. These are applied dynamically via the `applyThemeColors` utility, which injects style overrides into the document.

```typescript
// src/app/core/layout.tsx:103-105
useEffect(() => {
  applyThemeColors(customThemeColors)
}, [customThemeColors])
```

**Sources:** [src/app/core/layout.tsx:96-105](), [src/stores/setting.ts:35-35]()

---

## Component-Specific Styling

### Tiptap Markdown Editor
The Tiptap editor uses a dedicated CSS file to handle complex Markdown rendering, including code blocks, tables, and AI-specific highlights.

```mermaid
graph LR
    subgraph "Editor Style (style.css)"
        "ProseMirror"["ProseMirror (Base)"]
        "Tables"["Table Wrapper & SelectedCell"]
        "Images"["Image Upload Placeholder"]
        "Code"["Highlight.js (hljs) Integration"]
    end
    
    subgraph "Tailwind Variables"
        "VarForeground"["hsl(var(--foreground))"]
        "VarMuted"["hsl(var(--muted))"]
        "VarBorder"["hsl(var(--border))"]
    end
    
    "ProseMirror" --> "VarForeground"
    "Tables" --> "VarBorder"
    "Images" --> "VarMuted"
```

- **Tables:** Implements responsive table wrappers and selection styles using `hsl(var(--border))` and `hsl(var(--primary) / 0.15)`. [src/app/core/main/editor/markdown/style.css:241-289]()
- **Code Blocks:** Integrates with `hljs` for syntax highlighting, using specific color tokens for comments, variables, and keywords. [src/app/core/main/editor/markdown/style.css:107-153]()

### Diff Viewer
The `DiffViewer` component provides visual comparisons between file versions, using green/red semantic colors for additions and deletions.

- **Line Mode:** Uses `bg-green-500/10` and `bg-red-500/10`. [src/components/ui/diff-viewer.tsx:159-160]()
- **Word Mode:** Uses `bg-green-500/30` and `bg-red-500/30` for inline highlights. [src/components/ui/diff-viewer.tsx:99-102]()

**Sources:** [src/app/core/main/editor/markdown/style.css:1-289](), [src/components/ui/diff-viewer.tsx:1-201]()

---

## Responsive Design Patterns

NoteGen uses a combination of Tailwind utility classes and React-based conditional rendering to handle cross-platform layouts.

| Pattern | Implementation | Source |
|---------|----------------|--------|
| **Mobile Sidebar** | Uses `vaul`-based `Drawer` on mobile routes. | [src/components/search-dialog.tsx:12-12]() |
| **Editor Padding** | Adjusts `padding` and `font-size` via `.tiptap-editor .ProseMirror`. | [src/app/core/main/editor/markdown/style.css:13-20]() |
| **Search Dialog** | Switches between `Dialog` (desktop) and `Drawer` (mobile). | [src/components/search-dialog.tsx:56-67]() |

**Sources:** [src/components/search-dialog.tsx:56-67](), [src/app/core/main/editor/markdown/style.css:13-20]()

---

# Page: Keyboard Shortcuts

# Keyboard Shortcuts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/capabilities/desktop.json](src-tauri/capabilities/desktop.json)
- [src-tauri/src/keywords.rs](src-tauri/src/keywords.rs)
- [src/config/emitters.ts](src/config/emitters.ts)
- [src/config/shortcut.ts](src/config/shortcut.ts)
- [src/hooks/use-file-shortcuts.ts](src/hooks/use-file-shortcuts.ts)
- [src/hooks/use-toolbar-shortcuts.ts](src/hooks/use-toolbar-shortcuts.ts)
- [src/lib/default-filename.ts](src/lib/default-filename.ts)
- [src/lib/shortcut/quick-record-text.ts](src/lib/shortcut/quick-record-text.ts)
- [src/lib/shortcut/show-window.ts](src/lib/shortcut/show-window.ts)
- [src/lib/toolbar-shortcuts.ts](src/lib/toolbar-shortcuts.ts)

</details>



This document describes NoteGen's keyboard shortcut system, including global shortcuts, toolbar shortcuts, file management shortcuts, and the event-driven architecture that enables rapid access to recording and organization features. The system supports platform-specific modifier keys (Command on macOS, Alt/Ctrl on Windows/Linux) and provides visual feedback when shortcuts are active.

---

## Overview

NoteGen implements three categories of keyboard shortcuts:

1.  **Global Shortcuts** (Desktop only): System-wide shortcuts using the `tauri-plugin-global-shortcut` plugin that work even when the application is not focused. These are defined in `ShortcutSettings` [src/config/shortcut.ts:1-6]().
2.  **Toolbar Shortcuts**: Numbered shortcuts (1-9) for quick access to recording tools in the mark creation toolbar, mapped via `useToolbarShortcuts` [src/hooks/use-toolbar-shortcuts.ts:9-14]().
3.  **File Manager Shortcuts**: Local shortcuts for file operations like rename, copy, paste, and delete, managed by `useFileShortcuts` [src/hooks/use-file-shortcuts.ts:25-33]().

The shortcut system is platform-aware, using Command (⌘) on macOS and Alt/Ctrl on Windows/Linux as modifier keys.

**Sources:** [src/hooks/use-toolbar-shortcuts.ts:9-28](), [src/config/shortcut.ts:1-29](), [src-tauri/capabilities/desktop.json:11-17]()

---

## Keyboard Shortcut Architecture

```mermaid
graph TB
    subgraph "Platform Detection"
        OS["@tauri-apps/plugin-os<br/>platform()"]
        Platform["Platform State<br/>macos | windows | linux"]
    end
    
    subgraph "Configuration & Defaults"
        SettingStore["useSettingStore<br/>recordToolbarConfig[]"]
        ShortcutEnum["ShortcutSettings Enum<br/>screenshot, text, pin, link"]
        FileShortcuts["FileShortcuts Const<br/>rename, copy, paste, delete"]
    end
    
    subgraph "Registration Layer"
        GlobalPlugin["tauri-plugin-global-shortcut<br/>Plugin"]
        ToolbarHook["useToolbarShortcuts()<br/>Hook"]
        FileHook["useFileShortcuts()<br/>Hook"]
    end
    
    subgraph "Event System"
        Emitter["mitt Event Emitter"]
        Events["Event Names<br/>toolbar-shortcut-{id}<br/>quickRecordText<br/>openWindow"]
    end
    
    subgraph "Action Handlers"
        QuickText["initQuickRecordText<br/>window.show() + focus"]
        ShowWindow["initShowWindow<br/>window.unminimize() | hide()"]
        FileOps["File Operations<br/>onCopy, onPaste, onDelete"]
    end
    
    OS --> Platform
    Platform --> ToolbarHook
    Platform --> FileHook
    
    SettingStore --> ToolbarHook
    ShortcutEnum --> GlobalPlugin
    
    ToolbarHook --> Emitter
    GlobalPlugin --> Emitter
    FileHook --> FileOps
    
    Emitter --> QuickText
    Emitter --> ShowWindow
```

**Diagram: Overall keyboard shortcut system architecture showing the flow from platform detection to action execution.**

**Sources:** [src/hooks/use-toolbar-shortcuts.ts:15-28](), [src/hooks/use-file-shortcuts.ts:38-51](), [src/lib/shortcut/quick-record-text.ts:4-36](), [src/lib/shortcut/show-window.ts:4-33](), [src/config/shortcut.ts:1-29]()

---

## Global and Toolbar Shortcuts

### Global Registration (Desktop)
The application requires specific permissions in the Tauri capability system to register global listeners. These include `global-shortcut:allow-register` and `global-shortcut:allow-unregister` [src-tauri/capabilities/desktop.json:12-17]().

| Setting Key | Default Value | Purpose |
|-------------|---------------|---------|
| `shotcut-screenshot` | `Control+Shift+S` | Trigger OCR/Screenshot |
| `shotcut-text` | `Control+Shift+T` | Trigger Quick Text Record |
| `window-pin` | `Control+Shift+P` | Pin/Unpin Window |
| `shotcut-link` | `Control+Shift+L` | Trigger Link Capture |

**Sources:** [src/config/shortcut.ts:8-13](), [src/config/emitters.ts:1-6]()

### Toolbar Shortcuts (Alt/Cmd + 1-9)
The `useToolbarShortcuts` hook maps keys `1` through `9` to toolbar actions. The mapping is dynamic based on the `recordToolbarConfig` order [src/hooks/use-toolbar-shortcuts.ts:33-37]().

- **macOS**: `Command` + `Number` [src/lib/toolbar-shortcuts.ts:21-23]()
- **Windows/Linux**: `Alt` + `Number` [src/lib/toolbar-shortcuts.ts:21-23]()

The index is resolved by `resolveToolbarShortcutIndex`, which validates the key is a number within the enabled item count [src/lib/toolbar-shortcuts.ts:12-35]().

---

## File Manager Shortcuts

The `useFileShortcuts` hook provides standard file system interaction keys. It automatically disables shortcuts when the user is in an input field (`isEditing`) or on mobile devices [src/hooks/use-file-shortcuts.ts:64-71]().

| Action | macOS | Windows / Linux | Code Entity |
|--------|-------|-----------------|-------------|
| **Rename** | `Enter` | `F2` | `onStartRename` |
| **Copy** | `Cmd + C` | `Ctrl + C` | `onCopy` |
| **Paste** | `Cmd + V` | `Ctrl + V` | `onPaste` |
| **Cut** | `Cmd + X` | `Ctrl + X` | `onCut` |
| **Delete** | `Backspace` | `Delete` | `onDelete` |

**Sources:** [src/hooks/use-file-shortcuts.ts:80-126](), [src/config/shortcut.ts:23-29]()

---

## Event-Driven Communication

The system uses `mitt` for decoupling shortcut detection from window management and UI actions.

### Window Management Flow
When a global shortcut like `quickRecordText` is received, the application performs a series of window operations to ensure the UI is ready for input:

```mermaid
sequenceDiagram
    participant E as Emitter
    participant W as WebviewWindow
    participant H as Handler
    
    E->>E: emit('quickRecordText')
    E->>W: isVisible()
    alt Window Hidden
        W->>W: show()
        W->>W: setFocus()
        W->>W: setAlwaysOnTop(true/false)
        W->>H: emit('quickRecordTextHandler')
    else Window Minimized
        W->>W: unminimize()
        W->>W: show()
        W->>H: emit('quickRecordTextHandler')
    else Window Visible
        W->>W: setFocus()
        W->>H: emit('quickRecordTextHandler')
    end
```

**Diagram: Window focus and visibility logic triggered by global shortcuts.**

**Sources:** [src/lib/shortcut/quick-record-text.ts:5-35](), [src/lib/shortcut/show-window.ts:5-32]()

---

## Platform-Specific Implementation

### Modifier Key Detection
The system differentiates between `metaKey` (Command) and `ctrlKey` / `altKey` based on the detected OS.

```typescript
// src/hooks/use-file-shortcuts.ts:54-60
const isModKey = useCallback((e: KeyboardEvent | React.KeyboardEvent): boolean => {
  if (currentPlatform === 'macos') {
    return e.metaKey && !e.ctrlKey
  } else {
    return e.ctrlKey && !e.metaKey
  }
}, [currentPlatform])
```

### Visual Feedback
The `useToolbarShortcuts` hook exports `isModifierPressed`, which components use to toggle the visibility of shortcut hint badges on the toolbar [src/hooks/use-toolbar-shortcuts.ts:11, 87]().

- **KeyDown**: Sets `isModifierPressed` to `true` if the platform-specific modifier is held [src/hooks/use-toolbar-shortcuts.ts:56-60]().
- **KeyUp/Blur**: Resets the state to `false` [src/hooks/use-toolbar-shortcuts.ts:63-73]().

**Sources:** [src/hooks/use-toolbar-shortcuts.ts:40-84](), [src/hooks/use-file-shortcuts.ts:38-60]()

---

# Page: Development and Deployment

# Development and Deployment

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



This document covers the build process, continuous integration/deployment pipeline, and cross-platform release management for NoteGen. It explains how the application is compiled for five target platforms (Android, macOS, Windows, Linux, iOS), the automation workflows used for releases, and the platform-specific considerations that enable cross-platform functionality.

For details on the build configuration and dependency management, see [Build System](#8.1). For information on the GitHub Actions automation, see [CI/CD Pipeline](#8.2). For platform-specific implementation details, see [Cross-Platform Support](#8.3).

---

## Build Configuration Architecture

NoteGen uses a multi-layered build configuration system that coordinates frontend (Next.js) and backend (Tauri/Rust) compilation across platforms.

```mermaid
graph TB
    subgraph "Configuration Files"
        PkgJSON["package.json<br/>Frontend Scripts & Deps"]
        TauriConf["tauri.conf.json<br/>App Metadata & Build Config"]
        CargoToml["Cargo.toml<br/>Rust Dependencies"]
        CargoLock["Cargo.lock<br/>Dependency Lock"]
        PnpmLock["pnpm-lock.yaml<br/>Frontend Lock"]
    end
    
    subgraph "Build Processes"
        DevServer["pnpm dev<br/>Next.js Dev Server<br/>Port 3456"]
        ProdBuild["pnpm build<br/>Next.js SSG Export"]
        TauriBuild["tauri build<br/>Rust + Bundle"]
    end
    
    subgraph "Build Outputs"
        FrontendDist["out/<br/>Static HTML/JS/CSS"]
        RustBinary["target/release/<br/>note-gen executable"]
        Installers["Platform Installers<br/>.dmg, .exe, .msi, .deb, .appimage"]
        AndroidAPK["Android APK/AAB"]
    end
    
    PkgJSON --> DevServer
    PkgJSON --> ProdBuild
    TauriConf --> DevServer
    TauriConf --> TauriBuild
    CargoToml --> TauriBuild
    
    DevServer --> FrontendDist
    ProdBuild --> FrontendDist
    FrontendDist --> TauriBuild
    TauriBuild --> RustBinary
    TauriBuild --> Installers
    TauriBuild --> AndroidAPK
    
    CargoLock -.locks.-> CargoToml
    PnpmLock -.locks.-> PkgJSON
```

**Sources:** [src-tauri/tauri.conf.json:1-69](), [package.json:1-161](), [src-tauri/Cargo.toml:1-73]()

The `tauri.conf.json` file serves as the central configuration hub, defining build commands such as `beforeDevCommand: "pnpm dev"` and `beforeBuildCommand: "pnpm build"` [src-tauri/tauri.conf.json:7-9](). It also specifies the static output directory `frontendDist: "../out"` used by the Next.js export [src-tauri/tauri.conf.json:10]().

For details, see [Build System](#8.1).

---

## CI/CD Pipeline Architecture

The release workflow is defined in `.github/workflows/release.yml` and orchestrates multi-platform builds through GitHub Actions when changes are pushed to the `release` branch [.github/workflows/release.yml:3-7]().

```mermaid
graph TB
    subgraph "Trigger"
        PushRelease["git push origin release<br/>Branch: release"]
    end
    
    subgraph "Jobs"
        Android["build-android<br/>ubuntu-latest"]
        MacOS["publish-tauri<br/>macos-latest"]
        Ubuntu["publish-tauri<br/>ubuntu-24.04"]
        Windows["publish-tauri<br/>windows-latest"]
        UpgradeLink["upgradeLink-upload<br/>ubuntu-latest"]
    end
    
    subgraph "Outputs"
        AndroidArtifacts["APK & AAB<br/>Signed"]
        MacDMG[".dmg & .app<br/>Signed"]
        WinInstaller[".exe & .msi"]
        LinuxPkg[".deb & .appimage"]
        LatestJSON["latest.json<br/>Update Manifest"]
    end
    
    PushRelease --> Android
    PushRelease --> MacOS
    PushRelease --> Ubuntu
    PushRelease --> Windows
    
    Android --> AndroidArtifacts
    MacOS --> MacDMG
    Ubuntu --> LinuxPkg
    Windows --> WinInstaller
    
    Android --> UpgradeLink
    MacOS --> UpgradeLink
    Ubuntu --> LatestJSON
    LatestJSON --> UpgradeLink
    
    UpgradeLink --> Release["GitHub Release<br/>NoteGen v0.27.8"]
```

**Sources:** [.github/workflows/release.yml:1-324](), [src-tauri/tauri.conf.json:4]()

The pipeline handles complex tasks such as Android NDK setup [.github/workflows/release.yml:39-44](), APK signing with `apksigner` [.github/workflows/release.yml:148-155](), and Apple certificate importing for macOS builds [.github/workflows/release.yml:247-271]().

For details, see [CI/CD Pipeline](#8.2).

---

## Cross-Platform Support

NoteGen implements platform-specific behavior through Tauri's capabilities system and conditional compilation in Rust.

### Native Command Registration
The backend `main.rs` registers platform-specific commands and handles OS events, such as the `Reopen` event on macOS [src-tauri/src/main.rs:86-89]().

```mermaid
graph LR
    subgraph "Rust Backend (main.rs)"
        Handler["invoke_handler!"]
        Setup["app_setup::setup_app"]
        Tray["tray::init"]
    end

    subgraph "Platform Commands"
        Screenshot["screenshot::screenshot<br/>(Desktop Only)"]
        Fuzzy["fuzzy_search::fuzzy_search"]
        Device["device::get_device_id"]
    end

    subgraph "OS Targets"
        Win["Windows<br/>msvc"]
        Mac["macOS<br/>darwin"]
        Droid["Android<br/>linux-android"]
    end

    Handler --> Screenshot
    Handler --> Fuzzy
    Handler --> Device
    Setup --> OS{OS Detection}
    OS --> Win
    OS --> Mac
    OS --> Droid
```

**Sources:** [src-tauri/src/main.rs:57-78](), [src-tauri/src/main.rs:86-89](), [src-tauri/Cargo.toml:49-73]()

### Feature Gating
Capabilities are divided between `default.json` (shared) and `desktop.json` (desktop-specific features like global shortcuts and clipboard monitoring) [src-tauri/capabilities/default.json:1-155](). Rust dependencies like `xcap` for screenshots or `tauri-plugin-updater` are gated to non-mobile targets [src-tauri/Cargo.toml:49-56]().

For details, see [Cross-Platform Support](#8.3).

---

## Update and Release Management

NoteGen uses an automated update delivery system. The `tauri.conf.json` defines updater endpoints including a primary UpgradeLink API and a fallback GitHub Release URL [src-tauri/tauri.conf.json:61-64]().

- **Version Synchronization**: Versions are kept consistent across `package.json`, `tauri.conf.json`, and `Cargo.toml` [src-tauri/tauri.conf.json:4](), [package.json:3]().
- **Code Signing**: Artifacts are signed using a Minisign public key for the updater [src-tauri/tauri.conf.json:60]() and platform-specific certificates (Apple, Android Keystore) in the CI pipeline [.github/workflows/release.yml:118-124]().
- **Distribution**: The `upgradeLink-upload` job notifies the update service of new releases once build jobs complete [.github/workflows/release.yml:311-324]().

**Sources:** [src-tauri/tauri.conf.json:58-67](), [.github/workflows/release.yml:311-324]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.json](.eslintrc.json)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/sync-version.sh](scripts/sync-version.sh)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/capabilities/default.json](src-tauri/capabilities/default.json)
- [src-tauri/gen/apple/Assets.xcassets/AppIcon.appiconset/AppIcon-83.5x83.5@2x.png](src-tauri/gen/apple/Assets.xcassets/AppIcon.appiconset/AppIcon-83.5x83.5@2x.png)
- [src-tauri/icons/ios/AppIcon-83.5x83.5@2x.png](src-tauri/icons/ios/AppIcon-83.5x83.5@2x.png)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/screenshot.rs](src-tauri/src/screenshot.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [tsconfig.json](tsconfig.json)

</details>



This document describes the build configuration, dependency management, and compilation process for NoteGen. It covers the configuration files that define build behavior, the dependency management systems for both Rust and TypeScript codebases, and the build targets produced for each platform.

For information about the automated CI/CD pipeline that executes these builds, see [CI/CD Pipeline](). For platform-specific build considerations and implementations, see [Cross-Platform Support]().

---

## Build Configuration Overview

NoteGen uses a dual build system combining Next.js (frontend) and Tauri (backend + packaging). The build process involves compiling TypeScript/React code into static assets, then bundling those assets with the Rust backend into platform-specific executables.

### Build Orchestration Diagram

```mermaid
graph TB
    subgraph "Configuration Files"
        TauriConf["tauri.conf.json<br/>Main Tauri Config"]
        CargoToml["Cargo.toml<br/>Rust Dependencies"]
        PackageJson["package.json<br/>Frontend Dependencies"]
        Capabilities["capabilities/*.json<br/>Permission Definitions"]
    end
    
    subgraph "Build Tools"
        PnPm["pnpm<br/>Frontend Package Manager"]
        Cargo["Cargo<br/>Rust Build Tool"]
        TauriCLI["@tauri-apps/cli<br/>Build Orchestrator"]
        Next["Next.js<br/>Frontend Compiler"]
    end
    
    subgraph "Build Outputs"
        StaticAssets["Static HTML/JS/CSS<br/>in /out"]
        RustBinary["Rust Executable<br/>Platform-specific"]
        Installer["Platform Installers<br/>.dmg, .exe, .deb, .apk"]
    end
    
    TauriConf --> TauriCLI
    CargoToml --> Cargo
    PackageJson --> PnPm
    Capabilities --> TauriCLI
    
    PnPm --> Next
    Next --> StaticAssets
    
    Cargo --> RustBinary
    
    TauriCLI --> Next
    TauriCLI --> Cargo
    
    StaticAssets --> TauriCLI
    RustBinary --> TauriCLI
    
    TauriCLI --> Installer
```
**Sources:** [src-tauri/tauri.conf.json:1-70](), [src-tauri/Cargo.toml:1-73](), [package.json:1-161]()

---

## Tauri Configuration

The primary build configuration is defined in `tauri.conf.json`, which controls application metadata, build commands, bundling options, and plugin configurations.

### Application Metadata
[src-tauri/tauri.conf.json:3-5]() defines the core application identity:
- **productName**: `"NoteGen"` - Display name for the application.
- **version**: `"0.27.8"` - Current version, synced across all build targets.
- **identifier**: `"com.codexu.NoteGen"` - Unique bundle identifier for app stores.

### Build Commands
[src-tauri/tauri.conf.json:6-11]() specifies the frontend build integration:

| Phase | Command | Purpose |
|-------|---------|---------|
| **Development** | `pnpm dev` | Starts Next.js dev server on port 3456 [package.json:6]() |
| **Production** | `pnpm build` | Compiles Next.js to static export [package.json:7]() |
| **Dev URL** | `http://localhost:3456` | Local development endpoint |
| **Output Directory** | `../out` | Static assets location for bundling |

Both commands use the `--turbopack` flag for faster compilation via Next.js Turbopack [package.json:6-8]().

### Security and Window Configuration
- **macOSPrivateApi**: `true` - Enables private macOS APIs for enhanced functionality [src-tauri/tauri.conf.json:14]().
- **assetProtocol**: Enabled with scope `["**"]` - Allows loading local assets from any path [src-tauri/tauri.conf.json:17-20]().
- **Window**: The default window is defined with `Overlay` title bar style to enable custom title bar implementation [src-tauri/tauri.conf.json:22-31]().

### Plugin Configuration
[src-tauri/tauri.conf.json:58-68]() configures the updater plugin:
- **pubkey**: Minisign public key for signature verification.
- **endpoints**: Update sources including the UpgradeLink service API and GitHub releases `latest.json` [src-tauri/tauri.conf.json:61-64]().

**Sources:** [src-tauri/tauri.conf.json:1-70](), [package.json:1-14]()

---

## Rust Build Configuration

The Rust backend is configured via `Cargo.toml`, which defines dependencies, build features, and compilation targets.

### Library and Dependencies
The backend is compiled as a library (`tauri_app_lib`) to avoid naming conflicts on Windows [src-tauri/Cargo.toml:10-15]().

### Core Rust Dependencies
[src-tauri/Cargo.toml:20-47]() lists the main dependencies:
- **tauri**: v2, with features `macos-private-api`, `tray-icon`, `protocol-asset`, `image-png`, `devtools`.
- **tauri-plugin-sql**: v2 with `sqlite` feature.
- **tokio**: v1 with `full` features for async operations.
- **fuzzy-matcher**: v0.3.7 for fuzzy search implementation.
- **rayon**: v1.8.0 for parallel file processing.

### Platform-Specific Dependencies
[src-tauri/Cargo.toml:49-73]() defines target-specific requirements:
- **Desktop (Non-Mobile)**: Includes `tauri-plugin-updater`, `tauri-plugin-clipboard`, `xcap` for screenshots, and `jieba-rs` for keyword extraction.
- **Windows**: `windows` crate with `Win32_System_Threading` features.
- **Android**: `openssl` with `vendored` feature for bundled SSL.
- **macOS**: `core-graphics` v0.23 for native graphics.

**Sources:** [src-tauri/Cargo.toml:1-73]()

---

## Frontend Build Configuration

The Next.js frontend is configured via `package.json`, which defines scripts and dependencies.

### Build Scripts
[package.json:5-13]() defines the build and development commands:
- **dev**: `next dev --turbopack -p 3456 -H 0.0.0.0`
- **build**: `next build --turbopack`
- **ios-build**: Runs `sync-version.sh` and then builds for iOS [package.json:13]().

### Version Synchronization
The script `scripts/sync-version.sh` reads the version from `tauri.conf.json` and updates the iOS `Info.plist` [scripts/sync-version.sh:7-19]().

### Key Frontend Dependencies
- **UI**: React 19.1.0, Next.js 15.1.0, and Radix UI components [package.json:23-45, 118, 124]().
- **Tauri Integration**: `@tauri-apps/api` and various `@tauri-apps/plugin-*` packages [package.json:47-60]().
- **AI/Editor**: `@tiptap/*` packages for the markdown editor and `openai` for AI features [package.json:61-91, 121]().

**Sources:** [package.json:1-161](), [scripts/sync-version.sh:1-23]()

---

## Build Process Flow

The complete build process involves coordinated execution of frontend and backend compilation, managed primarily by GitHub Actions for releases.

### Build Pipeline Diagram

```mermaid
graph TD
    subgraph "Frontend Pipeline"
        P_Install["pnpm install"]
        P_Build["pnpm build"]
        P_Out["/out static assets"]
        P_Install --> P_Build --> P_Out
    end

    subgraph "Android Build Pipeline"
        A_Init["tauri android init"]
        A_Perms["Restore Manifest Permissions"]
        A_Icon["Convert Icons (ImageMagick)"]
        A_Build["tauri android build --apk"]
        A_Sign["apksigner (V1+V2)"]
        
        P_Out --> A_Init
        A_Init --> A_Perms --> A_Icon --> A_Build --> A_Sign
    end

    subgraph "Rust Backend Pipeline"
        R_Check["Cargo.toml / Cargo.lock"]
        R_Invoke["tauri::generate_handler!"]
        R_Build["tauri build (Desktop)"]
        
        P_Out --> R_Build
        R_Check --> R_Build
    end

    A_Sign --> Release["GitHub Release Artifacts"]
    R_Build --> Release
```
**Sources:** [.github/workflows/release.yml:9-183](), [src-tauri/src/main.rs:57-78]()

### Android Compilation Detail
The Android build process involves several unique steps in the CI pipeline:
1. **Reinitialization**: The Android project is recreated on every CI run to avoid stale files [ .github/workflows/release.yml:72-75]().
2. **Permission Injection**: Recording permissions (`RECORD_AUDIO`) are manually injected into the generated `AndroidManifest.xml` [.github/workflows/release.yml:84-88]().
3. **Icon Generation**: `imagemagick` is used to resize `public/app-ios-icon.png` into various Android mipmap sizes [.github/workflows/release.yml:91-111]().
4. **Signing**: The APK is signed using `apksigner` with a base64-decoded keystore [.github/workflows/release.yml:118-155]().

### Desktop Compilation Detail
For desktop platforms, the Rust entry point is in `src-tauri/src/main.rs`.
1. **Plugin Registration**: Core plugins like `tauri_plugin_fs` and `tauri_plugin_sql` are initialized [src-tauri/src/main.rs:30-32]().
2. **Command Registration**: Custom commands like `screenshot`, `fuzzy_search`, and `ai_chat_completion_stream` are registered via `invoke_handler` [src-tauri/src/main.rs:57-78]().
3. **App Setup**: The `app_setup::setup_app` function is called to finalize configuration [src-tauri/src/main.rs:81]().

**Sources:** [.github/workflows/release.yml:9-183](), [src-tauri/src/main.rs:1-95]()

---

## Capability and Permission System

NoteGen utilizes Tauri's capability system to restrict backend access.

### Default Capabilities
The `default.json` capability file grants the `main` window access to essential plugins [src-tauri/capabilities/default.json:1-155]():
- **File System**: Access to `$APPDATA` and global paths [src-tauri/capabilities/default.json:23-78]().
- **Database**: Permissions for `sql:allow-execute`, `sql:allow-select`, etc [src-tauri/capabilities/default.json:12-16]().
- **Network**: Fetch permissions for `http://**` and `https://**` [src-tauri/capabilities/default.json:125-140]().
- **Shell**: Permission to execute `bash`, `python`, and `python3` [src-tauri/capabilities/default.json:97-118]().

### Code Entity to Capability Mapping

| Code Entity (Rust Command) | Required Permission | Source |
|----------------------------|---------------------|--------|
| `fuzzy_search` | `fs:read-files` | [src-tauri/src/main.rs:59]() |
| `ai_json_request` | `http:allow-fetch` | [src-tauri/src/main.rs:73]() |
| `import_app_data` | `fs:write-files` | [src-tauri/src/main.rs:63]() |
| `screenshot` | `core:window:allow-show` | [src-tauri/src/main.rs:58]() |

**Sources:** [src-tauri/capabilities/default.json:1-155](), [src-tauri/src/main.rs:57-78]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/screenshot.rs](src-tauri/src/screenshot.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/app/core/setting/about/setting-about.tsx](src/app/core/setting/about/setting-about.tsx)
- [src/app/core/setting/about/updater.tsx](src/app/core/setting/about/updater.tsx)

</details>



## Purpose and Scope

This document describes the GitHub Actions-based CI/CD pipeline that automates building, signing, and distributing NoteGen across all supported platforms. The pipeline handles cross-platform compilation for Windows, macOS, Linux, and Android, as well as code signing, artifact management, and integration with the auto-update system via UpgradeLink and GitHub Releases.

**Sources:** [.github/workflows/release.yml:1-324](), [src-tauri/tauri.conf.json:58-68]()

---

## Workflow Trigger and Structure

The CI/CD pipeline is defined in `.github/workflows/release.yml` and triggers automatically when code is pushed to the `release` branch. The workflow consists of three sequential jobs that run in a specific order to build, sign, and distribute the application.

### Workflow Job Architecture

```mermaid
graph TD
    PushToRelease["Push to 'release' branch"]
    
    BuildAndroid["build-android job<br/>(Ubuntu Latest)"]
    PublishTauri["publish-tauri job<br/>(Matrix Strategy)"]
    UpgradeLink["upgradeLink-upload job<br/>(Ubuntu Latest)"]
    
    AndroidArtifacts["Android Artifacts<br/>APK + AAB"]
    DesktopArtifacts["Desktop Artifacts<br/>macOS, Windows, Linux"]
    GitHubRelease["GitHub Release<br/>note-gen-vX.X.X"]
    UpdateService["UpgradeLink Service<br/>latest.json"]
    
    PushToRelease --> BuildAndroid
    PushToRelease --> PublishTauri
    
    BuildAndroid --> AndroidArtifacts
    PublishTauri --> DesktopArtifacts
    
    AndroidArtifacts --> GitHubRelease
    DesktopArtifacts --> GitHubRelease
    
    PublishTauri --> UpgradeLink
    UpgradeLink --> UpdateService
    
    GitHubRelease -.->|"notifies"| UpdateService
```

**Sources:** [.github/workflows/release.yml:3-7](), [.github/workflows/release.yml:8-324]()

---

## Android Build Pipeline

The `build-android` job builds universal Android APK and AAB packages. It runs on Ubuntu and compiles for four Android architectures to ensure broad device compatibility.

### Android Build Process

```mermaid
graph TB
    subgraph Setup["Environment Setup"]
        CheckoutCode["actions/checkout@v4"]
        SetupPnpm["pnpm/action-setup@v4"]
        SetupNode["actions/setup-node@v4"]
        SetupRust["dtolnay/rust-toolchain@stable<br/>targets: aarch64, armv7, i686, x86_64"]
        SetupAndroid["android-actions/setup-android@v3"]
        InstallNDK["Install NDK 29.0.14206865"]
    end
    
    subgraph Build["Build Process"]
        InstallDeps["pnpm install"]
        BuildFrontend["pnpm build"]
        InitAndroid["pnpm tauri android init"]
        SetIcon["ImageMagick icon conversion"]
        BuildAPKAAB["pnpm tauri android build --apk --aab"]
    end
    
    subgraph Sign["Signing and Artifacts"]
        DecodeKeystore["Decode ANDROID_KEYSTORE_BASE64"]
        SignAPK["apksigner sign (V1 + V2)"]
        UploadAPK["actions/upload-artifact@v4"]
    end
    
    CheckoutCode --> SetupPnpm --> SetupNode --> SetupRust --> SetupAndroid --> InstallNDK
    InstallNDK --> InstallDeps --> BuildFrontend
    BuildFrontend --> InitAndroid --> SetIcon --> BuildAPKAAB
    BuildAPKAAB --> DecodeKeystore --> SignAPK --> UploadAPK
```

**Sources:** [.github/workflows/release.yml:9-183]()

### Android Configuration and Permissions

The build script dynamically injects required permissions into the `AndroidManifest.xml` during the CI run to ensure audio recording capabilities are present in the final build.

- **Permissions**: `android.permission.RECORD_AUDIO` is added via `perl` substitution [ .github/workflows/release.yml:84-88 ]().
- **Hardware Features**: `android.hardware.microphone` is marked as optional [ .github/workflows/release.yml:87-87 ]().
- **Architectures**: `aarch64-linux-android`, `armv7-linux-androideabi`, `i686-linux-android`, `x86_64-linux-android` [ .github/workflows/release.yml:34-34 ]().

---

## Desktop Build Pipeline

The `publish-tauri` job uses a matrix strategy to build for multiple desktop platforms. Each platform job produces platform-specific installers and update artifacts.

### Desktop Build Matrix

| Platform | Runner | Target | Output Formats |
|----------|--------|--------|----------------|
| macOS ARM | `macos-latest` | `aarch64-apple-darwin` | `.dmg`, `.app.tar.gz` |
| macOS Intel | `macos-latest` | `x86_64-apple-darwin` | `.dmg`, `.app.tar.gz` |
| Windows | `windows-latest` | `x86_64-pc-windows-msvc` | `.exe`, `.msi` |
| Linux | `ubuntu-24.04` | `x86_64-unknown-linux-gnu` | `.deb`, `.AppImage` |

**Sources:** [.github/workflows/release.yml:200-217](), [src-tauri/tauri.conf.json:33-46]()

### System Dependencies (Linux)

The Linux build requires specific development libraries for system integration, including WebKit2GTK and AppIndicator.
**Sources:** [.github/workflows/release.yml:238-242]()

---

## Code Signing and Security

Code signing is implemented for Android, macOS, and the Tauri auto-update system to ensure binary integrity and trust.

### Signing Implementation

```mermaid
graph TB
    subgraph "Android (apksigner)"
        Keystore["ANDROID_KEYSTORE_BASE64"]
        SignTool["apksigner"]
        SignedAPK["NoteGen_X.X.X_android-universal.apk"]
        Keystore --> SignTool --> SignedAPK
    end

    subgraph "macOS (codesign)"
        AppleCert["APPLE_CERTIFICATE (P12)"]
        Keychain["Temporary Keychain"]
        Identity["APPLE_SIGNING_IDENTITY"]
        AppleCert --> Keychain --> Identity
    end

    subgraph "Tauri Updater"
        PrivKey["TAURI_SIGNING_PRIVATE_KEY"]
        SigFile["latest.json + .sig files"]
        PrivKey --> SigFile
    end
```

**Sources:** [.github/workflows/release.yml:148-155](), [.github/workflows/release.yml:247-271](), [.github/workflows/release.yml:277-278]()

### Update Verification

The updater uses a public key defined in `tauri.conf.json` to verify signed update artifacts downloaded from configured endpoints.
- **Public Key**: `dW50cnVzdGVkIGNvbW1lbnQ6IG1pbmlzaWduIHB1YmxpYyBrZXk6IDRENURGRUVFREY4M0RGRDkKUldUWjM0UGY3djVkVGQ0aDluR0J6SnBUV2dET0FibXdzVmdTL2hIM21QQ1NCS3R2enllUStSd2oK` [ src-tauri/tauri.conf.json:60-60 ]().
- **Endpoints**: UpgradeLink API and GitHub Releases [ src-tauri/tauri.conf.json:61-64 ]().

---

## UpgradeLink Integration

The pipeline integrates with **UpgradeLink** to provide seamless update services and download management.

### UpgradeLink Upload Workflow

The `upgradeLink-upload` job runs after successful desktop builds to notify the update service of the new version.

1. **Job Dependency**: Depends on `publish-tauri` [ .github/workflows/release.yml:312-312 ]().
2. **Action**: Uses `toolsetlink/upgradelink-action@v5` [ .github/workflows/release.yml:318-318 ]().
3. **Parameters**:
    - `source-url`: Points to the `latest.json` in the GitHub release [ .github/workflows/release.yml:320-320 ]().
    - `access-key`: `UPGRADE_LINK_ACCESS_KEY` secret [ .github/workflows/release.yml:321-321 ]().
    - `tauri-key`: `UPGRADE_LINK_TAURI_KEY` secret [ .github/workflows/release.yml:322-322 ]().

**Sources:** [.github/workflows/release.yml:311-323](), [README.md:80-84]()

---

## Version Management

The application version is managed centrally and extracted during the build process to tag releases and name artifacts.

### Version Extraction Logic

The CI extracts the version string from `tauri.conf.json` using a shell command:
```bash
VERSION=$(grep -o '"version": *"[^"]*"' src-tauri/tauri.conf.json | head -1 | sed 's/"version": *"\(.*\)"/\1/')
```
**Sources:** [.github/workflows/release.yml:128-128](), [src-tauri/tauri.conf.json:4-4]()

### Release Tagging

GitHub releases are created using the `softprops/action-gh-release@v1` action with the tag format `note-gen-v${VERSION}`.
**Sources:** [.github/workflows/release.yml:187-193](), [.github/workflows/release.yml:281-286]()

---

## Artifact Summary

| Platform | Artifact Name Pattern | Location |
|----------|-----------------------|----------|
| Android | `NoteGen_${VERSION}_android-universal.apk` | GitHub Release |
| Windows | `NoteGen_${VERSION}_x64-setup.exe` | GitHub Release |
| macOS | `NoteGen_${VERSION}_aarch64.dmg` | GitHub Release |
| Linux | `note-gen_${VERSION}_amd64.AppImage` | GitHub Release |
| Metadata | `latest.json` | GitHub Release |

**Sources:** [.github/workflows/release.yml:140-140](), [.github/workflows/release.yml:281-286](), [src-tauri/tauri.conf.json:33-36]()

---

# Page: Cross-Platform Support

# Cross-Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/statusbar.rs](src-tauri/src/statusbar.rs)
- [src/app/core/main/chat/chat-content.tsx](src/app/core/main/chat/chat-content.tsx)
- [src/app/core/main/editor/markdown/footer-bar/index.tsx](src/app/core/main/editor/markdown/footer-bar/index.tsx)
- [src/app/core/main/editor/markdown/search-replace-panel.tsx](src/app/core/main/editor/markdown/search-replace-panel.tsx)
- [src/app/core/main/mark/mark-mobile-actions.tsx](src/app/core/main/mark/mark-mobile-actions.tsx)
- [src/app/core/main/mark/tag-mobile-actions.tsx](src/app/core/main/mark/tag-mobile-actions.tsx)
- [src/app/mobile/chat/components/mobile-chat-header.tsx](src/app/mobile/chat/components/mobile-chat-header.tsx)
- [src/app/mobile/chat/page.tsx](src/app/mobile/chat/page.tsx)
- [src/app/mobile/layout.tsx](src/app/mobile/layout.tsx)
- [src/app/mobile/mobile-styles.css](src/app/mobile/mobile-styles.css)
- [src/app/mobile/record/mobile-mark-header.tsx](src/app/mobile/record/mobile-mark-header.tsx)
- [src/app/mobile/record/mobile-record-stream.tsx](src/app/mobile/record/mobile-record-stream.tsx)
- [src/app/mobile/record/page.tsx](src/app/mobile/record/page.tsx)
- [src/app/mobile/setting/components/setting-tab.tsx](src/app/mobile/setting/components/setting-tab.tsx)
- [src/app/mobile/setting/page.tsx](src/app/mobile/setting/page.tsx)
- [src/app/mobile/setting/pages/chat/page.tsx](src/app/mobile/setting/pages/chat/page.tsx)
- [src/app/mobile/setting/pages/layout.tsx](src/app/mobile/setting/pages/layout.tsx)
- [src/app/mobile/setting/pages/record/page.tsx](src/app/mobile/setting/pages/record/page.tsx)
- [src/app/mobile/writing/custom-header.tsx](src/app/mobile/writing/custom-header.tsx)
- [src/app/mobile/writing/mobile-editor.tsx](src/app/mobile/writing/mobile-editor.tsx)
- [src/app/mobile/writing/page.tsx](src/app/mobile/writing/page.tsx)
- [src/components/app-footbar.tsx](src/components/app-footbar.tsx)
- [src/components/mobile-record-tools.tsx](src/components/mobile-record-tools.tsx)
- [src/components/mobile-statusbar.tsx](src/components/mobile-statusbar.tsx)
- [src/components/simple-mobile-tool.tsx](src/components/simple-mobile-tool.tsx)
- [src/components/ui/swipe-back.tsx](src/components/ui/swipe-back.tsx)
- [src/lib/record-navigation.ts](src/lib/record-navigation.ts)
- [src/stores/article-remote-sync.ts](src/stores/article-remote-sync.ts)

</details>



## Purpose and Scope

This document describes how NoteGen implements cross-platform functionality across five supported platforms: Android, macOS (ARM64 and x86_64), Windows, and Linux. It covers platform detection mechanisms, mobile vs. desktop differentiation strategies, file selection approaches, window control implementations, permission handling, and platform-specific feature availability.

NoteGen uses a unified codebase that branches into platform-specific implementations where native capabilities or UX conventions diverge.

---

## Platform Detection Architecture

NoteGen uses two primary detection mechanisms to determine the runtime environment: operating system platform detection and mobile device detection.

```mermaid
graph TD
    App["Application Startup"]
    
    subgraph "OS Platform Detection"
        PlatformAPI["@tauri-apps/plugin-os: platform()"]
        PlatformState["Platform State:<br/>macos | windows | linux | unknown"]
    end
    
    subgraph "Device Type Detection"
        CheckAPI["useIsMobile() / isMobileDevice()"]
        DeviceState["Device Type:<br/>mobile | desktop"]
    end
    
    subgraph "Conditional Rendering"
        TitleBar["Title Bar Component<br/>(desktop only)"]
        WindowControls["Window Controls<br/>(platform-specific)"]
        FileSelection["File Selection Strategy<br/>(mobile: input | desktop: dialog)"]
        Layout["Layout Engine<br/>(MobileRecordStream vs Sidebar)"]
    end
    
    App --> PlatformAPI
    App --> CheckAPI
    
    PlatformAPI --> PlatformState
    CheckAPI --> DeviceState
    
    PlatformState --> TitleBar
    PlatformState --> WindowControls
    DeviceState --> TitleBar
    DeviceState --> FileSelection
    DeviceState --> Layout
```

**Sources:** [src/app/mobile/layout.tsx:1-103](), [src/app/core/main/chat/chat-content.tsx:22-22](), [src/components/mobile-statusbar.tsx:1-20]()

### Platform Detection Implementation

The `platform()` function from `@tauri-apps/plugin-os` returns the operating system identifier. This is used primarily in desktop environments for window styling and keyboard modifiers.

| Platform | Detection Result | Use Cases |
|----------|------------------|-----------|
| macOS | `'macos'` | Traffic light buttons, Command key shortcuts, specific title bar padding. |
| Windows | `'windows'` | Control buttons on right, Alt key shortcuts. |
| Linux | `'linux'` | Control buttons on right, Alt key shortcuts. |
| Android | N/A (mobile) | Detected via `isMobileDevice()` or path routing (`/mobile/*`). |

The mobile environment is explicitly targeted through the `/app/mobile/` directory, which provides a dedicated entry point and layout for mobile devices.

**Sources:** [src/app/mobile/layout.tsx:29-103](), [src/app/mobile/record/page.tsx:1-11]()

---

## Mobile vs Desktop Differentiation

The application implements significantly different user interfaces and interaction patterns for mobile and desktop platforms, often sharing logic through Zustand stores but using different view components.

### UI Differentiation Strategy

| Aspect | Mobile Implementation | Desktop Implementation |
|--------|-----------------------|-------------------------|
| **Navigation** | `AppFootbar` with `MessageSquare`, `Highlighter`, `SquarePen`, `Settings` icons. [src/components/app-footbar.tsx:213-241]() | Sidebar-based navigation with resizable panels. |
| **Header** | `MobileChatHeader` or `WritingHeader` with drawer-based history. [src/app/mobile/chat/components/mobile-chat-header.tsx:69-163]() | Top title bar with window controls and inline breadcrumbs. |
| **Modals** | Shadcn/UI `Drawer` (bottom sheets) for better thumb reach. [src/app/mobile/writing/custom-header.tsx:12-17]() | Centered `Dialog` or `Sheet` components. |
| **StatusBar** | `MobileStatusBar` component using Rust backend for color management. [src/components/mobile-statusbar.tsx:5-18]() | Standard OS title bar area. |

### Component Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        ChatUI["Chat Interface"]
        EditorUI["Writing Interface"]
        NavUI["Navigation"]
    end

    subgraph "Code Entity Space"
        MobileChat["src/app/mobile/chat/page.tsx"]
        DesktopChat["src/app/core/main/chat/chat-content.tsx"]
        
        MobileEditor["src/app/mobile/writing/mobile-editor.tsx"]
        DesktopEditor["src/app/core/main/editor/markdown/index.tsx"]
        
        Footbar["src/components/app-footbar.tsx"]
        Sidebar["src/components/app-sidebar.tsx"]
    end

    ChatUI -.-> MobileChat
    ChatUI -.-> DesktopChat
    EditorUI -.-> MobileEditor
    EditorUI -.-> DesktopEditor
    NavUI -.-> Footbar
    NavUI -.-> Sidebar
```

**Sources:** [src/app/mobile/chat/page.tsx:1-19](), [src/app/mobile/writing/page.tsx:1-26](), [src/components/app-footbar.tsx:90-241]()

---

## File Selection and Management Strategies

File selection is platform-dependent, requiring native dialogs on desktop and standard HTML inputs or custom browsers on mobile.

### Mobile File Browser Implementation

On mobile, standard file system access is restricted. NoteGen implements a `WritingHeader` that includes a custom file browser logic using `@tauri-apps/plugin-fs` to navigate local and remote directories.

```mermaid
graph TD
    User["User clicks File Icon"] --> Drawer["DrawerContent Opens"]
    Drawer --> Browser["BrowserEntry List"]
    
    subgraph "File Operations (src/app/mobile/writing/custom-header.tsx)"
        Read["stat() / exists()"]
        Create["writeTextFile() / mkdir()"]
        Delete["remove() / deleteFile()"]
        Sync["loadRemoteSyncFiles()"]
    end
    
    Browser --> Read
    Read --> UI["Render file list with metadata"]
```

**Sources:** [src/app/mobile/writing/custom-header.tsx:4-35](), [src/app/mobile/writing/custom-header.tsx:156-192]()

### Desktop vs Mobile File Interaction

| Platform | Strategy | Key Functions/Classes |
|----------|----------|-----------------------|
| **Desktop** | Tauri Native Dialog | `open()` from `@tauri-apps/plugin-dialog` |
| **Mobile** | Drawer-based Browser | `getNodeByPath`, `getChildrenByPath` [src/app/mobile/writing/custom-header.tsx:112-123]() |
| **Mobile** | Quick Upload | `ControlImage`, `ControlFile` listeners [src/app/mobile/layout.tsx:90-97]() |

**Sources:** [src/app/mobile/writing/custom-header.tsx:25-25](), [src/app/mobile/layout.tsx:91-97]()

---

## Window Controls and Permissions

### Status Bar and Theming

On mobile, the status bar color must be synchronized with the application theme. This is handled by a dedicated Rust implementation and a React component.

- **Rust Implementation**: `src-tauri/src/statusbar.rs` handles native calls to change the status bar visibility and color.
- **Frontend Controller**: `MobileStatusBar` component in `src/components/mobile-statusbar.tsx` calls the Rust commands based on the current theme.

**Sources:** [src/components/mobile-statusbar.tsx:5-18](), [src-tauri/src/statusbar.rs]()

### Permission Handling (iOS/Android)

Mobile platforms require explicit permission declarations for accessing the microphone, photo library, and camera. These are declared in `src-tauri/Info.plist`.

| Permission | Usage Description |
|------------|-------------------|
| `NSMicrophoneUsageDescription` | Support for voice recording and STT. |
| `NSPhotoLibraryUsageDescription` | Support for image uploading and record keeping. |
| `NSCameraUsageDescription` | Support for taking photos directly into marks. |

**Sources:** [src-tauri/Info.plist:1-19]()

---

## Data Flow: Mobile Record System

The mobile record system utilizes a swipe-to-action pattern common in mobile apps, differing from the right-click context menus on desktop.

```mermaid
graph LR
    subgraph "MobileRecordStream (src/app/mobile/record/mobile-record-stream.tsx)"
        Swipe["Touch Event (startX, deltaX)"]
        Action["handleDelete / handleRestore"]
        AutoSave["autoSaveTimerRef (300ms)"]
    end

    subgraph "Data Persistence"
        DB["src/db/marks.ts"]
        Store["src/stores/mark.ts"]
    end

    Swipe -->|Triggers| Action
    Action -->|Calls| DB
    Action -->|Updates| Store
    AutoSave -->|Debounced Update| DB
```

**Sources:** [src/app/mobile/record/mobile-record-stream.tsx:64-70](), [src/app/mobile/record/mobile-record-stream.tsx:118-139](), [src/app/mobile/record/mobile-record-stream.tsx:200-212]()

### Platform-Specific UI Components

- **Swipe Actions**: Implemented using touch event listeners (`touchStartXRef`, `swipeDeltaX`) to reveal delete/restore buttons behind record items. [src/app/mobile/record/mobile-record-stream.tsx:65-70]()
- **Drawer Navigation**: Used for tag selection and file history to maintain mobile-native UX. [src/app/mobile/chat/components/mobile-chat-header.tsx:83-147]()
- **Dynamic Headers**: Mobile pages use `mobile-page-header` CSS class for fixed-top navigation bars. [src/app/mobile/chat/components/mobile-chat-header.tsx:69-69]()

**Sources:** [src/app/mobile/record/mobile-record-stream.tsx:53-70](), [src/app/mobile/chat/components/mobile-chat-header.tsx:83-147]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [messages/en.json](messages/en.json)
- [messages/ja.json](messages/ja.json)
- [messages/pt-BR.json](messages/pt-BR.json)
- [messages/zh-TW.json](messages/zh-TW.json)
- [messages/zh.json](messages/zh.json)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/screenshot.rs](src-tauri/src/screenshot.rs)
- [src-tauri/src/skills.rs](src-tauri/src/skills.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/app/core/setting/ai/create.tsx](src/app/core/setting/ai/create.tsx)
- [src/app/core/setting/ai/page.tsx](src/app/core/setting/ai/page.tsx)
- [src/app/core/setting/config.tsx](src/app/core/setting/config.tsx)
- [src/app/core/setting/page.tsx](src/app/core/setting/page.tsx)
- [src/components/title-bar-toolbars/sync-toggle.tsx](src/components/title-bar-toolbars/sync-toggle.tsx)
- [src/components/ui/agent-plan.tsx](src/components/ui/agent-plan.tsx)
- [src/db/chats.ts](src/db/chats.ts)
- [src/db/marks.ts](src/db/marks.ts)
- [src/db/vector.ts](src/db/vector.ts)
- [src/lib/agent/agent-handler.ts](src/lib/agent/agent-handler.ts)
- [src/lib/agent/react.ts](src/lib/agent/react.ts)
- [src/lib/agent/tools/folder-tools.ts](src/lib/agent/tools/folder-tools.ts)
- [src/lib/agent/tools/index.ts](src/lib/agent/tools/index.ts)
- [src/lib/agent/tools/note-tools.ts](src/lib/agent/tools/note-tools.ts)
- [src/lib/agent/tools/system-tools.ts](src/lib/agent/tools/system-tools.ts)
- [src/lib/agent/types.ts](src/lib/agent/types.ts)
- [src/lib/ai/provider-templates-runtime.ts](src/lib/ai/provider-templates-runtime.ts)
- [src/lib/rag.ts](src/lib/rag.ts)
- [src/lib/skills/dependency-installer.ts](src/lib/skills/dependency-installer.ts)
- [src/lib/skills/executor.ts](src/lib/skills/executor.ts)
- [src/lib/skills/path-utils.ts](src/lib/skills/path-utils.ts)
- [src/lib/skills/types.ts](src/lib/skills/types.ts)
- [src/lib/workspace.ts](src/lib/workspace.ts)
- [src/stores/article.ts](src/stores/article.ts)
- [src/stores/chat.ts](src/stores/chat.ts)
- [src/stores/mark.ts](src/stores/mark.ts)
- [src/stores/setting.ts](src/stores/setting.ts)
- [src/stores/skills.ts](src/stores/skills.ts)
- [src/stores/tag.ts](src/stores/tag.ts)
- [src/stores/vector.ts](src/stores/vector.ts)

</details>



This page provides definitions for codebase-specific terminology, architectural patterns, and domain concepts used within NoteGen.

## Core Concepts

### Mark
A **Mark** is the atomic unit of capture in the "Recording" space. Unlike traditional notes, marks are designed for fragmented, high-frequency input including text snippets, images, audio recordings, and file attachments. Marks are persisted in a local SQLite database and can be enriched with AI-generated metadata (e.g., OCR text or VLM descriptions).

*   **Implementation**: Marks are managed via `useMarkStore` and persisted using the `src/db/marks.ts` module.
*   **Code Pointers**:
    *   `src/stores/mark.ts`: State management for the mark list and creation workflows.
    *   `src/db/marks.ts`: Database schema and CRUD operations for mark records.

### Article / DirTree
In the "Writing" space, content is organized into **Articles** (Markdown files) and **DirTrees** (Directory Trees). The system uses a virtual tree structure to represent the local file system within the user's workspace.

*   **Implementation**: The `DirTree` interface extends Tauri's `DirEntry` to include UI-specific states like `isEditing`, `loading`, and `vectorCalcStatus`.
*   **Code Pointers**:
    *   [src/stores/article.ts:40-51]() (Definition of `DirTree`)
    *   [src/stores/article.ts:53-56]() (Definition of `Article`)

### Workspace
The **Workspace** is the root directory on the local file system where all user data (Markdown files, media assets) is stored. NoteGen is "local-first," meaning the workspace is the primary source of truth before any synchronization occurs.

*   **Code Pointers**:
    *   `src/lib/workspace.ts`: Utilities for resolving paths relative to the workspace.
    *   [src/stores/setting.ts:177-178]() (Workspace path persistence).

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **RAG** | Retrieval-Augmented Generation. A technique where AI answers are grounded in the user's local notes retrieved via vector search. | `src/lib/rag.ts` |
| **MCP** | Model Context Protocol. An open standard that allows the AI to call external tools (e.g., file system access, shell commands). | [src/app/core/setting/config.tsx:63-65]() |
| **VLM** | Vision Language Model. Used for describing images or "scanning" visual content into text. | [src/stores/setting.ts:212-213]() |
| **STT / TTS** | Speech-to-Text and Text-to-Speech services for handling audio marks and voice interaction. | [src/stores/setting.ts:78-85]() |
| **Vditor** | The primary Markdown editor engine used for the writing module. | `src/components/editor/` |

---

## System Architecture Diagrams

### Data Flow: From Capture to Persistence
The following diagram illustrates how different data types move from the UI through the stores into their respective storage layers.

**Capture Pipeline**
```mermaid
graph TD
    subgraph "Frontend (Next.js)"
        UI["Capture UI (Chat/Mark Input)"]
        MS["useMarkStore (Zustand)"]
        AS["useArticleStore (Zustand)"]
    end

    subgraph "Storage Layer"
        DB[("SQLite (tauri-plugin-sql)")]
        FS["File System (tauri-plugin-fs)"]
        KV[("store.json (tauri-plugin-store)")]
    end

    UI -->|"Create Mark"| MS
    UI -->|"Save .md"| AS
    
    MS -->|"Insert Record"| DB
    AS -->|"Write File"| FS
    
    subgraph "Tauri Core (Rust)"
        R_SQL["tauri_plugin_sql"]
        R_FS["tauri_plugin_fs"]
        R_ST["tauri_plugin_store"]
    end

    DB --- R_SQL
    FS --- R_FS
    KV --- R_ST
```
**Sources**: [src/stores/article.ts:29-35](), [src/stores/article.ts:18-19](), [src-tauri/Cargo.toml:25-27](), [src-tauri/Cargo.toml:45-47]()

### AI Service Mapping
NoteGen abstracts multiple AI providers into a unified configuration system. This diagram maps the logical AI roles to the code entities that configure them.

**AI Role Mapping**
```mermaid
graph LR
    subgraph "Logical Roles"
        CHAT["Chat Model"]
        EMB["Embedding Model"]
        OCR["VLM/OCR Model"]
    end

    subgraph "Code Entities (src/stores/setting.ts)"
        PC["primaryModel"]
        EC["embeddingModel"]
        MC["markDescModel"]
    end

    subgraph "Configuration (src/app/core/setting/config.tsx)"
        AC["AiConfig"]
        M_CONF["ModelConfig"]
    end

    CHAT --> PC
    EMB --> EC
    OCR --> MC

    PC & EC & MC --> AC
    AC -->|"contains"| M_CONF
```
**Sources**: [src/stores/setting.ts:51-73](), [src/app/core/setting/config.tsx:108-139]()

---

## Domain Logic Terms

### Sync Manager
The **Sync Manager** handles the orchestration of Git-based synchronization across different providers (GitHub, Gitee, GitLab, Gitea). It manages conflict resolution and automatic pull/push intervals.

*   **Implementation**: Centralized in `src/lib/sync/sync-manager.ts`.
*   **Code Pointers**:
    *   [src/stores/article.ts:1-13]() (Importing sync providers).
    *   [src/stores/setting.ts:121-169]() (Sync configuration state).

### Agent Mode
A specialized chat state where the AI can use **Tools** (via MCP or internal functions) to perform actions like creating files, searching notes, or managing folders.

*   **Implementation**: Driven by `AgentHandler` and the `react` logic.
*   **Code Pointers**:
    *   `src/lib/agent/agent-handler.ts`: Core logic for agent loops.
    *   `src/lib/agent/tools/`: Directory containing tool definitions (e.g., `note-tools.ts`, `folder-tools.ts`).

### Skills
**Skills** are user-defined or system-provided scripts (often Node.js or Python) that extend the application's functionality. They are treated as part of the workspace and can be invoked by the AI.

*   **Code Pointers**:
    *   [src/stores/article.ts:24-24]() (Detection of skills folder).
    *   `src/lib/skills/executor.ts`: Logic for running external skill scripts.

---
**Sources**: [src/stores/article.ts](), [src/stores/setting.ts](), [src/app/core/setting/config.tsx](), [src-tauri/Cargo.toml](), [src-tauri/tauri.conf.json]()