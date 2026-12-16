<!-- source: DeepWiki mcp.deepwiki.com · repo codexu/note-gen · page 1 Overview · fetched 2026-11-19 -->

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

