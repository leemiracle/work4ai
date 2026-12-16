<!-- source: DeepWiki mcp.deepwiki.com · repo janhq/jan · page 3 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/signed-commits.yml](.github/workflows/signed-commits.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [core/CONTRIBUTING.md](core/CONTRIBUTING.md)
- [core/src/index.ts](core/src/index.ts)
- [core/src/types/index.ts](core/src/types/index.ts)
- [extensions/CONTRIBUTING.md](extensions/CONTRIBUTING.md)
- [extensions/assistant-extension/README.md](extensions/assistant-extension/README.md)
- [src-tauri/CONTRIBUTING.md](src-tauri/CONTRIBUTING.md)
- [src-tauri/plugins/CONTRIBUTING.md](src-tauri/plugins/CONTRIBUTING.md)
- [web-app/CONTRIBUTING.md](web-app/CONTRIBUTING.md)

</details>



Jan is composed of primary components that work together to deliver a cross-platform AI application [CONTRIBUTING.md:17-75](). The application follows a layered architecture with clear separation between presentation (React), business logic (TypeScript extensions), platform capabilities (Tauri/Rust), state management, service abstraction, and internationalization.

This page provides an architectural overview of how these core components interact. For detailed technical specifications, refer to the child pages linked below.

## High-Level Architecture

Jan's architecture consists of multiple layers that communicate through well-defined interfaces and IPC mechanisms [CONTRIBUTING.md:77-96](). The following diagram maps logical system names to specific code entities across the monorepo.

### System Mapping: Logic to Code Entities

```mermaid
graph TB
    subgraph "Presentation Layer [@janhq/web-app]"
        main["web-app/src/main.tsx"]
        router["@tanstack/react-router"]
        APIs["APIs Object (web-app/src/lib/service.ts)"]
    end
    
    subgraph "Service Abstraction [ServiceHub]"
        ServiceHub["getServiceHub()"]
        TauriCore["Tauri Core Service"]
    end

    subgraph "Bridge Layer [@janhq/core]"
        CoreRoutes["CoreRoutes (core/src/types/api/index.ts)"]
        NativeRoute["NativeRoute Enum"]
        BaseExtension["BaseExtension Class"]
    end
    
    subgraph "Tauri Backend [src-tauri/]"
        lib_rs["lib.rs (run)"]
        commands["#[tauri::command] Handlers"]
        AppState["AppState Struct"]
        plugins["Tauri Plugins (src-tauri/plugins/)"]
    end
    
    main --> router
    router --> APIs
    APIs --> ServiceHub
    ServiceHub --> TauriCore
    TauriCore -- "invoke(command)" --> lib_rs
    
    lib_rs --> commands
    lib_rs --> AppState
    lib_rs --> plugins
    
    BaseExtension -- "globalThis.core.api" --> APIs
```

**Sources:**
- [CONTRIBUTING.md:19-75]()
- [web-app/CONTRIBUTING.md:1-28]()
- [core/src/types/index.ts:1-13]()

## Component Overview

### 3.1. Web Application
The React-based frontend is built with Vite and TanStack Router [web-app/CONTRIBUTING.md:1-15](). It organizes user interfaces into routes, containers, and accessible UI components styled with Tailwind CSS and Radix UI [web-app/CONTRIBUTING.md:1-15](). The root layout handles global providers, theming, sidebar navigation, and keyboard shortcuts.

For details, see [Web Application](#3.1).

**Sources:**
- [web-app/CONTRIBUTING.md:1-28]()

### 3.2. Tauri Backend
The Rust-based backend handles native system integration, file system operations, and process management through Tauri command handlers and plugins [src-tauri/CONTRIBUTING.md:1-18](). It manages core application state (`AppState`), background workers, and secure IPC communication between the web frontend and native operating system APIs [src-tauri/CONTRIBUTING.md:73-81]().

For details, see [Tauri Backend](#3.2).

**Sources:**
- [src-tauri/CONTRIBUTING.md:1-18]()
- [src-tauri/CONTRIBUTING.md:73-81]()

### 3.3. Extension System
The `@janhq/core` module provides the foundational extension infrastructure, including the `BaseExtension` class and engine abstractions such as `AIEngine`, `OAIEngine`, and `EngineManager` [extensions/CONTRIBUTING.md:1-40](). Extensions register themselves, manage their lifecycles, and communicate via an event-driven architecture [extensions/CONTRIBUTING.md:106-112]().

For details, see [Extension System](#3.3).

**Sources:**
- [extensions/CONTRIBUTING.md:1-40]()
- [extensions/CONTRIBUTING.md:106-112]()

### 3.4. State Management
Jan utilizes **Zustand** for predictable state management across the application [web-app/CONTRIBUTING.md:53-64](). Key stores—including `useMessages`, `useThreads`, `useModelProvider`, `useAssistant`, and `useAppState`—manage reactive UI data, handle persistence via `localStorage`, and coordinate hydration across sessions [web-app/CONTRIBUTING.md:53-64]().

For details, see [State Management](#3.4).

**Sources:**
- [web-app/CONTRIBUTING.md:53-64]()

### 3.5. Service Hub
The `ServiceHub` pattern provides a platform-agnostic abstraction layer for accessing models, providers, threads, projects, dialogs, and underlying system services [core/src/types/index.ts:1-13](). It decouples UI components from direct Tauri IPC calls by routing requests through unified service interfaces.

For details, see [Service Hub](#3.5).

**Sources:**
- [core/src/types/index.ts:1-13]()

### 3.6. Internationalization
Jan features a multi-language i18n setup organized into locale JSON namespaces (such as common, settings, chat, tools, mcp-servers, providers, setup, and assistants). The `LanguageSwitcher` component controls locale selection, backed by automated locale key consistency tests to ensure translation completeness.

For details, see [Internationalization](#3.6).

**Sources:**
- [core/src/types/index.ts:1-13]()

## Communication Flow: Model Loading Example

The following sequence diagram illustrates how user actions traverse the core components to initialize inference via native Tauri plugins and extensions [CONTRIBUTING.md:97-108]().

### Component Interaction: Model Loading

```mermaid
sequenceDiagram
    participant UI as WebApp (web-app)
    participant EXT as Extension (llamacpp-extension)
    participant CORE as CoreSDK (core)
    participant IPC as TauriIPC (invoke)
    participant BE as RustBackend (src-tauri)
    participant PLG as LlamaCPPPlugin (tauri-plugin-llamacpp)

    UI->>EXT: Trigger DownloadOrLoad
    EXT->>CORE: RequestNativeAction
    CORE->>IPC: invoke('llamacpp_command')
    IPC->>BE: RouteToCommandHandler
    BE->>PLG: StartLlamaServerProcess
    PLG-->>UI: StreamingResponseOrStatus
```

**Sources:**
- [CONTRIBUTING.md:97-108]()
- [src-tauri/CONTRIBUTING.md:9-14]()

---

