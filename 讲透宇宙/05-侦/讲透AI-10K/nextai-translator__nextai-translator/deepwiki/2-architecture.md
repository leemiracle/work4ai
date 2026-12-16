<!-- source: DeepWiki mcp.deepwiki.com · repo nextai-translator/nextai-translator · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-CN.md](README-CN.md)
- [README.md](README.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src/common/engines/teamorouter.ts](src/common/engines/teamorouter.ts)

</details>



## Purpose and Scope

This document describes the high-level architecture of the nextai-translator application, including its multi-platform design, layered component structure, and the interaction between frontend and backend systems. It covers the core architectural principles that enable the codebase to compile to multiple deployment targets (desktop applications, browser extensions, and userscripts) from a unified source.

For details on specific platform implementations, see:
- **Multi-Platform Deployment** [Multi-Platform Deployment](#2.1) — Explains the build strategies for Tauri, browser extensions, and userscripts.
- **Frontend Architecture** [Frontend Architecture](#2.2) — Covers the React component structure, Styletron UI, and shared state management.
- **Backend Architecture** [Backend Architecture](#2.3) — Details the Rust/Tauri backend, command system, and native OS integrations.

---

## Architectural Overview

The nextai-translator follows a **unified codebase, multi-target deployment** architecture. The system is structured in three distinct layers that compile differently based on the target platform:

1.  **Shared Business Logic** (TypeScript) - Translation engine, AI provider integration, language detection, and state management.
2.  **Platform-Specific UI** (TypeScript/React) - Adapts to Tauri windows, browser extension popups, or userscript injection.
3.  **Platform-Specific Backend** (Rust for desktop, Browser APIs for extensions) - Native OS integration or browser API access.

```mermaid
graph TB
    subgraph "Source Code Repository"
        SharedLogic["Shared Business Logic<br/>src/common/*<br/>(TypeScript)"]
        TauriUI["Tauri UI Layer<br/>src/tauri/*<br/>(TypeScript/React)"]
        BrowserUI["Browser Extension UI<br/>src/browser-extension/*<br/>(TypeScript/React)"]
        RustBackend["Rust Backend<br/>src-tauri/src/*<br/>(Rust)"]
    end
    
    subgraph "Build Targets"
        Desktop["Desktop Apps<br/>(Tauri)"]
        Extension["Browser Extensions<br/>(Chrome/Firefox)"]
        Userscript["Userscripts<br/>(Tampermonkey)"]
    end
    
    SharedLogic --> TauriUI
    SharedLogic --> BrowserUI
    SharedLogic --> Userscript
    
    TauriUI --> Desktop
    RustBackend --> Desktop
    
    BrowserUI --> Extension
    
    style SharedLogic fill:#f9f9f9
    style Desktop fill:#e1f5ff
    style Extension fill:#ffe1e1
    style Userscript fill:#e1ffe1
```

**Sources:** [package.json:7-22](), [src-tauri/Cargo.toml:1-81](), [README.md:46-52]()

---

## Layered Architecture

The application implements a strict layered architecture with clear separation of concerns, bridging high-level translation features to low-level provider implementations and native commands.

### Architecture Diagram: Component Layers

```mermaid
graph TB
    subgraph "UI Layer (React/Styletron)"
        TranslatorComp["Translator Component<br/>src/common/components/Translator"]
        SettingsComp["Settings Component<br/>src/common/components/Settings"]
        WindowMgmt["Window Management<br/>src/tauri/windows/*"]
    end
    
    subgraph "Business Logic Layer"
        TranslateEngine["Translation Engine<br/>src/common/translate.ts"]
        LangDetection["Language Detection<br/>src/common/lang.ts"]
        ActionSystem["Action System<br/>src/common/hooks/useAction"]
    end
    
    subgraph "State Management Layer"
        SettingsState["Settings State<br/>src/common/hooks/useSettings"]
        JotaiAtoms["Jotai Atoms<br/>src/common/store/*"]
        ZustandStore["Zustand Store<br/>src/common/store"]
        IndexedDBLayer["IndexedDB<br/>src/common/db.ts"]
    end
    
    subgraph "AI Provider Layer"
        TeamoRouter["TeamoRouter Engine<br/>src/common/engines/teamorouter.ts"]
        AbstractOpenAI["AbstractOpenAI Base<br/>src/common/engines/abstract-openai.ts"]
    end
    
    subgraph "Platform Integration Layer"
        TauriCommands["Tauri Commands<br/>src-tauri/src/main.rs"]
        BrowserAPIs["Browser APIs<br/>chrome.* / browser.*"]
    end
    
    TranslatorComp --> TranslateEngine
    TranslatorComp --> SettingsState
    TranslatorComp --> ActionSystem
    
    TranslateEngine --> TeamoRouter
    TeamoRouter --"extends"--> AbstractOpenAI
    
    SettingsState --> IndexedDBLayer
    WindowMgmt --> TauriCommands
    
    TranslatorComp --> JotaiAtoms
    ActionSystem --> ZustandStore
```

**Sources:** [src/common/engines/teamorouter.ts:7-62](), [package.json:39-116](), [src-tauri/Cargo.toml:17-62]()

---

## Frontend-Backend Communication

### Desktop (Tauri): IPC Bridge

The Tauri desktop application uses a type-safe IPC (Inter-Process Communication) bridge. Commands and events are generated using `tauri-specta` to ensure that TypeScript calls to Rust functions are verified at compile time.

```mermaid
sequenceDiagram
    participant React as "React Frontend<br/>(TypeScript)"
    participant Bindings as "Generated Bindings<br/>src/tauri/bindings.ts"
    participant IPC as "Tauri IPC<br/>(JSON-RPC)"
    participant RustCmd as "Rust Commands<br/>src-tauri/src/*.rs"
    participant OS as "OS APIs (Windows/macOS/Linux)"
    
    React->>Bindings: commands.screenshot()
    Bindings->>IPC: Serialize command + args
    IPC->>RustCmd: #[tauri::command] invocation
    RustCmd->>OS: Native Screen Capture / OCR
    OS-->>RustCmd: Result Data
    RustCmd-->>IPC: Return value
    IPC-->>Bindings: Deserialize result
    Bindings-->>React: Promise resolves
```

**Command Registration:** 
- The backend utilizes `specta` [src-tauri/Cargo.toml:60]() and `tauri-specta` [src-tauri/Cargo.toml:62]() to export Rust function signatures to the frontend.
- Common native tasks like clipboard access, input simulation via `enigo` [src-tauri/Cargo.toml:23](), and OCR are exposed through these commands.

**Sources:** [src-tauri/Cargo.toml:60-62](), [package.json:43-51]()

---

## State Management Architecture

The application employs a **hybrid state management strategy** using multiple libraries optimized for different data lifecycles:

| State Type | Library | Purpose |
| :--- | :--- | :--- |
| **Settings** | React Context + `localStorage` | User preferences, API keys, and provider configs. |
| **UI State** | `Jotai` atoms | Component-level reactive state (e.g., visibility, toggles). |
| **Translator State** | `Zustand` | Complex translation workflow state. |
| **Persistent Data** | `Dexie` (IndexedDB) | Translation history, vocabulary books, and custom actions. |

**Sources:** [package.json:74](), [package.json:116](), [package.json:64-65]()

---

## Window Management System (Desktop)

The Tauri application uses a multi-window architecture where each window type serves a specific purpose, routed via a centralized `App.tsx` router.

```mermaid
graph TB
    subgraph "Frontend Window Router"
        AppEntry["App.tsx<br/>Window Router"]
    end
    
    subgraph "Window Targets"
        Translator["translator<br/>TranslatorWindow.tsx"]
        Settings["settings<br/>SettingsWindow.tsx"]
        Screenshot["screenshot<br/>ScreenshotWindow.tsx"]
        History["history<br/>HistoryWindow.tsx"]
    end
    
    subgraph "Rust Backend Management"
        TauriMain["main.rs<br/>App initialization"]
        WindowsRS["windows.rs<br/>Window lifecycle"]
    end
    
    AppEntry -->|"window.label"| Translator
    AppEntry --> Settings
    AppEntry --> Screenshot
    AppEntry --> History
    
    TauriMain --> WindowsRS
    WindowsRS -->|"Native Window Creation"| Translator
```

**Sources:** [package.json:43-51](), [src-tauri/Cargo.toml:20]()

---

## Build Pipeline and Multi-Platform Distribution

The build system leverages `vite` and `pnpm` to manage different configurations for each deployment target.

### Build Configuration Matrix

| Target | Build Tool | Script | Config File |
| :--- | :--- | :--- | :--- |
| **Desktop (Tauri)** | Tauri CLI + Vite | `pnpm build-tauri` | `vite.config.tauri.ts` |
| **Chrome Extension** | Vite | `pnpm dev-chromium` | `vite.config.chromium.ts` |
| **Firefox Extension** | Vite | `pnpm dev-firefox` | `vite.config.firefox.ts` |
| **Userscript** | Vite | `pnpm build-userscript` | `vite-plugin-monkey` |

**Sources:** [package.json:7-22](), [package.json:160-162]()

---

## Summary

The `nextai-translator` architecture achieves cross-platform deployment by abstracting business logic into a shared TypeScript layer while utilizing platform-specific backends (Rust for Desktop, WebExtension APIs for Browsers). This ensures that features like **TeamoRouter** integration [src/common/engines/teamorouter.ts:7]() or the **Dexie** database [package.json:64]() remain consistent across all supported environments.

---

