# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/signed-commits.yml](.github/workflows/signed-commits.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [adk/python/pyproject.toml](adk/python/pyproject.toml)
- [core/CONTRIBUTING.md](core/CONTRIBUTING.md)
- [core/package.json](core/package.json)
- [core/tsconfig.json](core/tsconfig.json)
- [extensions/CONTRIBUTING.md](extensions/CONTRIBUTING.md)
- [extensions/assistant-extension/README.md](extensions/assistant-extension/README.md)
- [extensions/assistant-extension/package.json](extensions/assistant-extension/package.json)
- [extensions/assistant-extension/tsconfig.json](extensions/assistant-extension/tsconfig.json)
- [extensions/conversational-extension/package.json](extensions/conversational-extension/package.json)
- [extensions/download-extension/package.json](extensions/download-extension/package.json)
- [extensions/llamacpp-extension/package.json](extensions/llamacpp-extension/package.json)
- [extensions/mlx-extension/package.json](extensions/mlx-extension/package.json)
- [extensions/rag-extension/package.json](extensions/rag-extension/package.json)
- [extensions/vector-db-extension/package.json](extensions/vector-db-extension/package.json)
- [packages/adk/package.json](packages/adk/package.json)
- [src-tauri/CONTRIBUTING.md](src-tauri/CONTRIBUTING.md)
- [src-tauri/plugins/CONTRIBUTING.md](src-tauri/plugins/CONTRIBUTING.md)
- [web-app/CONTRIBUTING.md](web-app/CONTRIBUTING.md)
- [web-app/package.json](web-app/package.json)
- [yarn.lock](yarn.lock)

</details>



## Purpose and Scope

This document provides a high-level technical introduction to the Jan application codebase, its architecture, and primary systems. It covers what Jan is, its key features, the overall system design, technology stack, and repository organization across the monorepo.

Jan is an open-source ChatGPT alternative that runs AI models locally with full privacy and control [README.md:1-27](). Built using Tauri (Rust) for native desktop integration with a React frontend (`web-app`), Jan provides a desktop application for macOS, Windows, and Linux [README.md:58-85]().

Sources: [README.md:1-27](), [README.md:58-85]()

## Key Features

| Feature | Description | Code / Extension Reference |
|---------|-------------|----------------------------|
| **Local AI Models** | Download and run LLMs (Llama, Gemma, Qwen, etc.) locally from HuggingFace [README.md:92]() | `[extensions/llamacpp-extension/package.json:1-51]()` |
| **Cloud Integration** | Connect to OpenAI, Anthropic, Mistral, and other cloud providers [README.md:93]() | `[web-app/package.json:14-21]()` |
| **Custom Assistants** | Create specialized AI assistants with custom instructions [README.md:94]() | `[extensions/assistant-extension/package.json:1-36]()` |
| **OpenAI-Compatible API** | Local API server running at `localhost:1337` [README.md:95]() | `[README.md:95]()` |
| **Model Context Protocol** | MCP integration for tool execution and agentic workflows [README.md:96]() | `[README.md:96]()` |
| **Privacy First** | Full offline capability ensuring data sovereignty [README.md:97]() | `[README.md:97]()` |

Sources: [README.md:90-98](), [web-app/package.json:14-21](), [extensions/llamacpp-extension/package.json:1-51](), [extensions/assistant-extension/package.json:1-36]()

## Repository Structure

Jan is organized as a monorepo managed via Yarn workspaces, separating frontend UI, core TypeScript SDK, modular extensions, native Tauri backend plugins, and documentation [CONTRIBUTING.md:109-132]().

```
jan/
├── web-app/                      # React frontend UI (Vite, TanStack Router)
├── core/                         # TypeScript SDK & Extension system (@janhq/core)
├── extensions/                   # Modular JS/TS extensions (llamacpp, assistant, etc.)
├── src-tauri/                    # Rust backend and native Tauri plugins
│   ├── src/                      # Core Rust backend modules
│   └── plugins/                  # Tauri native plugins (hardware, llamacpp, rag)
├── packages/                     # Shared packages and ADK
└── docs/                         # Documentation website
```

Sources: [CONTRIBUTING.md:109-132](), [core/package.json:1-53](), [web-app/package.json:1-149]()

## High-Level Architecture

Jan implements a layered architecture bridging the React frontend (`web-app`) to low-level native OS capabilities through Tauri Inter-Process Communication (IPC) [CONTRIBUTING.md:15-75]().

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserAction["UserChatRequest"]
        UIStream["MarkdownStreamRender"]
    end

    subgraph "Code Entity Space"
        WebApp["@janhq/web-app<br/>web-app/package.json"]
        CoreSDK["@janhq/core<br/>core/package.json"]
        Extensions["extensions/<br/>llamacpp-extension"]
        TauriBackend["src-tauri/<br/>src/lib.rs"]
        TauriPlugins["src-tauri/plugins/<br/>tauri-plugin-llamacpp"]
    end

    UserAction --> WebApp
    WebApp --> CoreSDK
    CoreSDK --> Extensions
    Extensions -- "invoke()" --> TauriBackend
    TauriBackend --> TauriPlugins
    TauriPlugins --> UIStream
```

Sources: [CONTRIBUTING.md:15-75](), [web-app/package.json:25-28](), [core/package.json:1-3]()

## Inference Architecture

Inference requests are routed from the React UI through extension interfaces down to the Tauri backend plugins and native binaries.

### Inference Data Flow Diagram

```mermaid
graph LR
    subgraph "Natural Language Space"
        Prompt["PromptInput"]
        Response["TokenStream"]
    end

    subgraph "Code Entity Space"
        Service["ServiceHub"]
        LlamaExt["@janhq/llamacpp-extension<br/>package.json"]
        IPC["tauri::generate_handler!<br/>src-tauri/src/lib.rs"]
        Plugin["tauri-plugin-llamacpp<br/>plugin.rs"]
        Binary["llama-server"]
    end

    Prompt --> Service
    Service --> LlamaExt
    LlamaExt -- "fetch-retry" --> IPC
    IPC --> Plugin
    Plugin --> Binary
    Binary --> Response
```

Sources: [extensions/llamacpp-extension/package.json:1-51](), [CONTRIBUTING.md:77-108]()

## Technology Stack

Jan relies on a modern multi-language stack to guarantee high-performance local AI execution:
- **Frontend**: React 19, Vite, TanStack Router, Zustand, Vercel AI SDK (`@ai-sdk/react`), Streamdown [web-app/package.json:14-149]().
- **Core SDK**: `@janhq/core` providing extension management and RxJS event bus [core/package.json:1-53]().
- **Backend**: Rust via Tauri 2.x framework, managing native process execution and window states [CONTRIBUTING.md:52-74]().
- **Inference Engines**: `llama.cpp` (C++) via `tauri-plugin-llamacpp`, and MLX (Swift) for Apple Silicon via `tauri-plugin-mlx` [extensions/llamacpp-extension/package.json:1-51](), [extensions/mlx-extension/package.json:1-42]().

Sources: [web-app/package.json:14-149](), [core/package.json:1-53](), [extensions/llamacpp-extension/package.json:1-51](), [extensions/mlx-extension/package.json:1-42]()

## Development Workflow and Requirements

Developers can set up the workspace and launch the application locally using Yarn workspaces and Make targets [README.md:103-133]().

- **Prerequisites**: Node.js ≥ 20.0.0, Yarn ≥ 4.5.3, Make ≥ 3.81, Rust toolchain [README.md:103-109]().
- **Build & Run**: Executing `make dev` installs dependencies, builds core packages, and starts the development server [README.md:111-120]().

Sources: [README.md:103-133]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/jan-linter-and-test.yml](.github/workflows/jan-linter-and-test.yml)
- [.github/workflows/signed-commits.yml](.github/workflows/signed-commits.yml)
- [.gitignore](.gitignore)
- [.yarnrc.yml](.yarnrc.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [core/CONTRIBUTING.md](core/CONTRIBUTING.md)
- [extensions/CONTRIBUTING.md](extensions/CONTRIBUTING.md)
- [extensions/assistant-extension/README.md](extensions/assistant-extension/README.md)
- [package.json](package.json)
- [src-tauri/CONTRIBUTING.md](src-tauri/CONTRIBUTING.md)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/plugins/CONTRIBUTING.md](src-tauri/plugins/CONTRIBUTING.md)
- [src-tauri/plugins/tauri-plugin-agent-tools/tests/sandbox_spawn.rs](src-tauri/plugins/tauri-plugin-agent-tools/tests/sandbox_spawn.rs)
- [src-tauri/src/core/setup.rs](src-tauri/src/core/setup.rs)
- [src-tauri/src/core/state.rs](src-tauri/src/core/state.rs)
- [src-tauri/src/core/system/commands.rs](src-tauri/src/core/system/commands.rs)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src-tauri/tauri.linux.conf.json](src-tauri/tauri.linux.conf.json)
- [src-tauri/tauri.macos.conf.json](src-tauri/tauri.macos.conf.json)
- [src-tauri/tauri.windows.conf.json](src-tauri/tauri.windows.conf.json)
- [web-app/CONTRIBUTING.md](web-app/CONTRIBUTING.md)

</details>



## Purpose and Scope

This document explains the overall system architecture of Jan, detailing how the web user interface, the Tauri backend (`src-tauri/src/lib.rs`), the extension system, the agent engine (`jan-cli`), and external services interact. Jan is structured as a desktop-first application combining a React/Vite frontend with a Rust-based Tauri core, supporting modular extensions and headless CLI execution.

This is a parent page providing a high-level overview. For detailed deep-dives into specific layers, refer to the child pages:
- For application layering from UI to `ServiceHub` and Tauri, see [Application Structure](#2.1).
- For Makefile build orchestration, Yarn workspaces, and staging scripts, see [Build System](#2.2).
- For platform-specific Tauri configurations, NSIS/Flatpak bundling, and cross-platform installation resources, see [Multi-Platform Support](#2.3).

Sources:
- [src-tauri/src/lib.rs:1-12]()
- [package.json:5-12]()

---

## High-Level Component Architecture

Jan follows a modular layered architecture that separates presentation, platform abstraction, extension logic, and native backend execution.

Title: "High-Level System Component Architecture"
```mermaid
graph TB
    subgraph UI_Layer["User Interface Layer"]
        WebApp["web-app<br/>React + Vite + TanStack Router"]
        Zustand["Zustand Stores<br/>useThreads, useModelProvider<br/>useAssistant, useMCPServers"]
    end
    
    subgraph Core_Layer["Core Layer (@janhq/core)"]
        ServiceHub["ServiceHub<br/>Platform Abstraction"]
        BaseExtension["BaseExtension<br/>core/src/browser/extension.ts"]
        ModelManager["ModelManager<br/>core/src/browser/models"]
    end
    
    subgraph Extension_Layer["Extension System"]
        LlamaCPP["@janhq/llamacpp-extension<br/>AIEngine implementation"]
        Conversational["@janhq/conversational-extension<br/>Thread Persistence"]
        Assistant["@janhq/assistant-extension<br/>Assistant Management"]
        Download["@janhq/download-extension<br/>File Downloads"]
        RAG["@janhq/rag-extension<br/>Vector DB & Embeddings"]
    end
    
    subgraph Tauri_Backend["Tauri Backend (Rust)"]
        TauriCore["tauri::App<br/>src-tauri/src/lib.rs"]
        AppState["AppState<br/>src-tauri/src/core/state.rs"]
        Commands["IPC Commands<br/>invoke_commands_with_extras!"]
        
        subgraph Command_Modules["Command Modules"]
            FSCommands["filesystem/commands.rs"]
            AppCommands["app/commands.rs"]
            MCPCommands["mcp/commands.rs"]
            ThreadCommands["threads/commands.rs"]
            DownloadCommands["downloads/commands.rs"]
        end
        
        subgraph Tauri_Plugins["Tauri Plugins"]
            LlamaCppPlugin["tauri-plugin-llamacpp"]
            HardwarePlugin["tauri-plugin-hardware"]
            VectorDBPlugin["tauri-plugin-vector-db"]
            RAGPlugin["tauri-plugin-rag"]
        end
    end
    
    subgraph External_Systems["External Systems"]
        LlamaServer["llama-server Process<br/>HTTP :3928"]
        MCPServers["MCP Server Processes<br/>rmcp::TokioChildProcess"]
        FileSystem["File System<br/>get_jan_data_folder_path()"]
        TauriStore["tauri-plugin-store<br/>store.json"]
    end
    
    WebApp --> Zustand
    Zustand --> ServiceHub
    ServiceHub --> BaseExtension
    
    BaseExtension --> LlamaCPP
    BaseExtension --> Conversational
    BaseExtension --> Assistant
    BaseExtension --> Download
    BaseExtension --> RAG
    
    ServiceHub -->|"invoke()"| Commands
    Commands --> AppState
    
    BaseExtension --> LlamaCppPlugin
    RAG --> VectorDBPlugin
    RAG --> RAGPlugin
    
    Command_Modules --> Tauri_Plugins
    MCPCommands --> MCPServers
    LlamaCppPlugin --> LlamaServer
    
    AppState --> TauriStore
    Conversational --> FileSystem
    Assistant --> FileSystem
    Download --> FileSystem
```

Sources:
- [src-tauri/src/lib.rs:37-152]()
- [src-tauri/src/core/setup.rs:18-77]()
- [src-tauri/tauri.conf.json:1-44]()

---

## System Architecture to Code Entity Mapping

To bridge natural language concepts to concrete code entities in the codebase, the following diagram maps major functional domains directly to their corresponding Rust and TypeScript modules, command handlers, and state stores.

Title: "Natural Language to Code Entity Space Mapping"
```mermaid
graph LR
    subgraph NL_Space["Natural Language Space"]
        UI["User Interface & Web App"]
        IPC["Tauri IPC & Commands"]
        Storage["State & Persistence"]
        Inference["AI Inference & LlamaCPP"]
        MCP["Model Context Protocol"]
    end
    
    subgraph Code_Space["Code Entity Space"]
        subgraph Frontend_Files["TypeScript / React"]
            WebPkg["web-app Workspace<br/>package.json"]
            ZustandStores["Zustand Stores<br/>useMessages, useThreads"]
        end
        
        subgraph Rust_Files["Rust / Tauri Core"]
            LibRs["App Entry & Invoke Macro<br/>src-tauri/src/lib.rs"]
            AppCommands["App & Data Path Commands<br/>src-tauri/src/core/app/commands.rs"]
            StateRs["App Runtime State<br/>src-tauri/src/core/state.rs"]
            LlamaPlugin["LlamaCPP Plugin<br/>tauri-plugin-llamacpp"]
            McpCommands["MCP Command Handlers<br/>src-tauri/src/core/mcp/commands.rs"]
            SetupMigrate["Migration Logic<br/>src-tauri/src/core/setup.rs"]
        end
    end
    
    UI --> WebPkg
    UI --> ZustandStores
    IPC --> LibRs
    IPC --> AppCommands
    Storage --> StateRs
    Inference --> LlamaPlugin
    MCP --> McpCommands
    MCP --> SetupMigrate
```

Sources:
- [src-tauri/src/lib.rs:37-152]()
- [src-tauri/src/core/setup.rs:28-103]()
- [package.json:1-12]()
- [src-tauri/tauri.conf.json:1-44]()

---

## Core Architectural Layers and Interactions

### 1. Presentation and UI Layer
The presentation tier consists of a React application built with Vite and TanStack Router located in `web-app/`. It relies on Zustand for global state management and communicates with the underlying platform via `ServiceHub` [package.json:5-12]().

### 2. Core Abstraction and Extension Layer
 `@janhq/core` supplies the platform-agnostic abstraction layer (`ServiceHub`, `ModelManager`, and `BaseExtension`). Extensions such as `@janhq/llamacpp-extension` and `@janhq/rag-extension` dynamically plug into this layer.

### 3. Tauri Native Backend
The Rust backend (`src-tauri/src/lib.rs`) exposes native capabilities through the `invoke_commands_with_extras!` macro [src-tauri/src/lib.rs:37-152](). It manages application lifecycle, filesystem operations, download tasks, vector databases, and MCP server child processes.

### 4. Headless CLI and Agent Engine
Alongside the desktop app, Jan includes the `jan-cli` binary in `src-tauri/jan-cli/` which shares core crates like `tauri-plugin-agent-tools` and `rmcp` for terminal-based agent orchestration without loading graphical webviews [src-tauri/src/lib.rs:1-10]().

Sources:
- [src-tauri/src/lib.rs:1-152]()
- [package.json:1-56]()

---

## Summary of Child Pages

For detailed technical specifications, consult the respective child pages:
- **[Application Structure](#2.1)**: Detailed walkthrough of the React/Vite UI components, `ServiceHub` routing, extension loading lifecycle, and Tauri command bindings.
- **[Build System](#2.2)**: Comprehensive explanation of the `Makefile` orchestration [Makefile:1-128](), Yarn workspaces [package.json:5-12](), engine staging scripts, and build targets (`dev`, `build`, `test`) across environments [package.json:13-56]().
- **[Multi-Platform Support](#2.3)**: Platform-specific Tauri configurations (`tauri.conf.json`, `tauri.windows.conf.json`), NSIS/Flatpak bundling [src-tauri/tauri.windows.conf.json:37-57](), and mobile build pipelines.

Sources:
- [Makefile:1-128]()
- [package.json:5-56]()
- [src-tauri/tauri.conf.json:1-44]()
- [src-tauri/tauri.windows.conf.json:37-57]()

---

# Page: Application Structure

# Application Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/signed-commits.yml](.github/workflows/signed-commits.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [core/CONTRIBUTING.md](core/CONTRIBUTING.md)
- [core/rolldown.config.mjs](core/rolldown.config.mjs)
- [core/src/browser/core.test.ts](core/src/browser/core.test.ts)
- [core/src/browser/core.ts](core/src/browser/core.ts)
- [core/src/browser/extension.test.ts](core/src/browser/extension.test.ts)
- [core/src/browser/extensions/engines/EngineManager.test.ts](core/src/browser/extensions/engines/EngineManager.test.ts)
- [core/src/browser/fs.test.ts](core/src/browser/fs.test.ts)
- [core/src/browser/fs.ts](core/src/browser/fs.ts)
- [core/src/types/api/index.ts](core/src/types/api/index.ts)
- [core/src/types/model/modelEntity.test.ts](core/src/types/model/modelEntity.test.ts)
- [core/src/types/setting/settingComponent.test.ts](core/src/types/setting/settingComponent.test.ts)
- [extensions/CONTRIBUTING.md](extensions/CONTRIBUTING.md)
- [extensions/assistant-extension/README.md](extensions/assistant-extension/README.md)
- [src-tauri/CONTRIBUTING.md](src-tauri/CONTRIBUTING.md)
- [src-tauri/plugins/CONTRIBUTING.md](src-tauri/plugins/CONTRIBUTING.md)
- [web-app/CONTRIBUTING.md](web-app/CONTRIBUTING.md)
- [web-app/src/lib/service.ts](web-app/src/lib/service.ts)

</details>



## Purpose and Scope

This document describes Jan's layered runtime architecture, detailing the flow from the UI layer (`React`/`Vite`) through the core logic layer (`ServiceHub` abstraction) to the extension layer and Tauri backend. It explains how components in each layer interact, how data flows through the system, and how the structure enables cross-platform compatibility.

Sources:
- [CONTRIBUTING.md:19-75]()

---

## Architectural Layers Overview

Jan is built as a layered application with clear separation of concerns. Each layer communicates with adjacent layers through well-defined interfaces and TypeScript definitions provided by `@janhq/core`.

### Diagram: System Component Mapping

```mermaid
graph TB
    subgraph UILayer["UI Layer (React/Vite)"]
        Routes["TanStack Router"]
        Components["UI Components"]
        Hooks["React Hooks"]
    end
    
    subgraph CoreLayer["Core Logic Layer"]
        ServiceHub["ServiceHub (getServiceHub)"]
        Stores["Zustand Stores"]
        APIs["APIs & Routes Object (APIs)"]
    end
    
    subgraph ExtensionLayer["Extension Layer"]
        ExtensionManager["ExtensionManager"]
        BaseExt["BaseExtension"]
        EngineManager["EngineManager"]
    end
    
    subgraph TauriLayer["Tauri Backend Layer"]
        TauriCommands["Tauri IPC Commands (src-tauri/src/core/)"]
        TauriPlugins["Tauri Plugins (src-tauri/plugins/)"]
    end
    
    Routes --> Hooks
    Components --> Hooks
    Hooks --> ServiceHub
    Hooks --> Stores
    ServiceHub --> APIs
    APIs --> ExtensionManager
    APIs --> TauriCommands
    ExtensionManager --> BaseExt
    ExtensionManager --> EngineManager
    TauriCommands --> TauriPlugins
```

Sources:
- [CONTRIBUTING.md:19-75]()
- [web-app/src/lib/service.ts:1-44]()

### Layer Responsibilities

| Layer | Responsibility | Key Entities & Modules |
|-------|---------------|------------------------|
| **UI Layer** | User interface, routing, presentation | `TanStack Router`, `React` |
| **Core Logic Layer** | Business logic, state management, API bridging | `ServiceHub`, `APIs` [web-app/src/lib/service.ts:40-44](), `Zustand` stores |
| **Extension Layer** | Modular functionality, extension loading, and AI engines | `BaseExtension`, `ExtensionManager`, `EngineManager` [core/src/browser/extensions/engines/EngineManager.test.ts:2-3]() |
| **Tauri Backend Layer** | Native capabilities, filesystem operations, and system IPC | `src-tauri`, Tauri Plugins (`hardware`, `llamacpp`) |

Sources:
- [CONTRIBUTING.md:79-95]()
- [core/src/types/api/index.ts:1-38]()

---

## Core Logic Layer & Service Hub

The `ServiceHub` acts as the primary bridge between the UI and underlying platform implementations. It provides a platform-agnostic abstraction layer for accessing models, providers, and native services via the `APIs` object.

### API Routing and IPC Mapping
The frontend defines standard API routes combining `CoreRoutes`, `APIRoutes`, and custom application routes [web-app/src/lib/service.ts:1-30](). When running in a Tauri environment, the `APIs` proxy translates camelCase method names into snake_case commands invoked via `getServiceHub().core().invoke()` [web-app/src/lib/service.ts:45-53]().

```typescript
// Example from web-app/src/lib/service.ts showing route invocation translation
const command = proxy.route.replace(/([A-Z])/g, '_$1').toLowerCase()
return getServiceHub().core().invoke(command, args)
```

Sources:
- [web-app/src/lib/service.ts:1-53]()
- [core/src/types/api/index.ts:7-38]()

---

## Extension Layer

The extension system, orchestrated by `BaseExtension` and managed through `EngineManager`, allows Jan to load modular functionality and inference engines as prebuilt ECMAScript modules (ESM).

### Route Categories in `@janhq/core`
Extensions interact with system capabilities via typed route enums defined in `@janhq/core`:

| Route Enum | Key Functions / Operations | Source Pointers |
|------------|---------------------------|-----------------|
| `NativeRoute` | `openExternalUrl`, `selectDirectory`, `relaunch` | [core/src/types/api/index.ts:7-38]() |
| `AppRoute` | Configuration getters/setters, `log`, `showToast` | [core/src/types/api/index.ts:44-56]() |
| `FileSystemRoute` | `writeFileSync`, `readFileSync`, `mkdir`, `rm` | [core/src/types/api/index.ts:95-108]() |
| `FileManagerRoute` | `getJanDataFolderPath`, `fileStat`, `getGgufFiles` | [core/src/types/api/index.ts:109-117]() |

Sources:
- [core/src/types/api/index.ts:7-117]()
- [core/src/browser/extension.test.ts:2-10]()

---

## Data Flow: Native API Invocation & Bridge

This sequence diagram illustrates how a file system or native route request flows from frontend browser modules through the `APIs` proxy and Tauri IPC down to the Rust backend layer.

### Diagram: Execution Flow from UI to Tauri Backend

```mermaid
sequenceDiagram
    participant UI as "UI Component / Hook"
    participant FS as "fs (core/src/browser/fs.ts)"
    participant GlobalAPI as "globalThis.core.api"
    participant ServiceProxy as "APIs (web-app/src/lib/service.ts)"
    participant ServiceHub as "getServiceHub()"
    participant TauriIPC as "Tauri IPC (invoke)"
    participant RustBackend as "Tauri Backend (src-tauri)"

    UI->>FS: writeFileSync(path, data)
    FS->>GlobalAPI: globalThis.core.api.writeFileSync({ args })
    GlobalAPI->>ServiceProxy: APIs.writeFileSync(args)
    ServiceProxy->>ServiceHub: getServiceHub().core().invoke("write_file_sync", args)
    ServiceHub->>TauriIPC: invoke(command, args)
    TauriIPC->>RustBackend: Native Rust Handler Execution
    RustBackend-->>UI: Promise Resolved
```

Sources:
- [core/src/browser/fs.ts:7-8]()
- [web-app/src/lib/service.ts:40-53]()
- [CONTRIBUTING.md:79-96]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/jan-linter-and-test.yml](.github/workflows/jan-linter-and-test.yml)
- [.gitignore](.gitignore)
- [.yarnrc.yml](.yarnrc.yml)
- [Makefile](Makefile)
- [package.json](package.json)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/build-utils/engine-prebuilt.sh](src-tauri/build-utils/engine-prebuilt.sh)
- [src-tauri/build-utils/mlx-prebuilt.sh](src-tauri/build-utils/mlx-prebuilt.sh)
- [src-tauri/build-utils/stage-engine.sh](src-tauri/build-utils/stage-engine.sh)
- [src-tauri/plugins/tauri-plugin-agent-tools/tests/sandbox_spawn.rs](src-tauri/plugins/tauri-plugin-agent-tools/tests/sandbox_spawn.rs)
- [src-tauri/src/core/setup.rs](src-tauri/src/core/setup.rs)
- [src-tauri/src/core/state.rs](src-tauri/src/core/state.rs)
- [src-tauri/src/core/system/commands.rs](src-tauri/src/core/system/commands.rs)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src-tauri/tauri.linux.conf.json](src-tauri/tauri.linux.conf.json)
- [src-tauri/tauri.macos.conf.json](src-tauri/tauri.macos.conf.json)
- [src-tauri/tauri.windows.conf.json](src-tauri/tauri.windows.conf.json)
- [web-app/src/types/global.d.ts](web-app/src/types/global.d.ts)
- [web-app/vite.config.ts](web-app/vite.config.ts)

</details>



## Overview and Scope

The Jan build system orchestrates a complex polyglot monorepo containing a TypeScript/React frontend, a multi-package core/extension ecosystem, and a Rust-based Tauri desktop/CLI backend. It uses **GNU Make** as the top-level orchestration entry point, **Yarn 4.5.3** workspaces for JavaScript/TypeScript dependency management and compilation, and **Cargo** for native compilation and Tauri packaging.

Sources: [Makefile:1-36](), [package.json:1-12]()

---

## Build Architecture and Orchestration

The build process enforces a strict dependency pipeline to ensure shared libraries, core SDKs, and plugin APIs are built before consuming application layers and native Rust binaries are linked.

### Build Orchestration Flow

```mermaid
graph TD
    subgraph "EntryPoint"
        Makefile["Makefile"]
    end

    subgraph "WorkspacesLayer"
        YarnInstall["yarn install"]
        BuildApi["yarn build:tauri:plugin:api"]
        BuildCore["yarn build:core"]
        BuildExt["yarn build:extensions"]
        BuildWeb["yarn build:web"]
    end

    subgraph "NativeLayer"
        DownloadBin["yarn download:bin"]
        BuildMLX["make build-mlx-server"]
        TauriBuild["yarn tauri build"]
    end

    Makefile -- "executes" --> YarnInstall
    YarnInstall --> BuildApi
    BuildApi --> BuildCore
    BuildCore --> BuildExt
    BuildExt --> BuildWeb
    BuildWeb --> DownloadBin
    DownloadBin --> BuildMLX
    BuildMLX --> TauriBuild
```
Sources: [Makefile:38-48](), [package.json:37-51]()

---

## Yarn Workspaces and Monorepo Layout

Jan organizes its frontend and extension packages via Yarn Workspaces defined in the root configuration.

```json
{
  "workspaces": {
    "packages": [
      "core",
      "web-app",
      "extensions/*",
      "packages/*"
    ]
  }
}
```
Sources: [package.json:5-12]()

### Key Workspace Packages
- **`@janhq/core`**: The foundational SDK providing service interfaces, state types, and extension base classes (`core/package.json`).
- **`@janhq/web-app`**: The primary React UI built with Vite and TanStack Router (`web-app/`).
- **Extensions (`extensions/*`)**: Modular capability packs such as `llamacpp-extension`, `assistant-extension`, and others that integrate with the core lifecycle.
- **Tauri Plugins (`src-tauri/plugins/*`)**: Rust plugins exposing native capabilities (hardware monitoring, llama worker management, vector db, agent tools).

Sources: [package.json:5-12](), [src-tauri/Cargo.toml:166-173]()

---

## Makefile Targets and Execution

The root `Makefile` provides standardized entry points for development, testing, and production packaging.

| Target | Underlying Commands | Purpose |
| :--- | :--- | :--- |
| `install-and-build` | `yarn install` + `yarn build:tauri:plugin:api` + `yarn build:core` + `yarn build:extensions` | Installs dependencies and builds all JS/TS workspace packages in order. |
| `dev` | `install-and-build` + `yarn download:bin` + `make build-mlx-server-if-exists` + `yarn dev` | Bootstraps local dependencies, stages engine binaries, and runs the Tauri development server. |
| `test` | `test-prepare` + `install-rust-targets` + `make test-rust` | Executes unit tests across both Vitest (TypeScript) and Cargo (Rust) suites. |
| `build-mlx-server` | `xcodebuild build` | Compiles the Apple Silicon MLX inference server binaries. |
| `test-rust` | `cargo test` across crates with `test-tauri` features | Runs native Rust backend and plugin tests. |

Sources: [Makefile:38-81](), [Makefile:145-160]()

---

## Engine Staging and Binary Management

Inference engines and runtime workers are decoupled from the main application repository and staged during build orchestration.

- **Prebuilt Binaries**: The script `yarn download:bin` fetches platform-specific engine binaries (such as `jan-llama-worker`) and places them into resources (`src-tauri/resources/bin/`) [package.json:38](), [src-tauri/tauri.windows.conf.json:44-50]().
- **CI Resource Stubbing**: In CI pipelines, `node scripts/stub-tauri-resources.mjs` generates stubbed placeholder binaries to satisfy Tauri’s bundle resource validation without downloading full runtime distributions [.github/workflows/jan-linter-and-test.yml:110-113]().

Sources: [package.json:38](), [src-tauri/tauri.windows.conf.json:44-50](), [.github/workflows/jan-linter-and-test.yml:110-113]()

---

## Monorepo Compilation Pipeline

```mermaid
sequenceDiagram
    participant Make as Makefile
    participant Yarn as Yarn Workspaces
    participant Core as @janhq/core
    participant Ext as Extensions
    participant Web as web-app
    participant Cargo as Cargo / Tauri

    Make->>Yarn: yarn install
    Yarn->>Core: yarn build:core (tsc & pack)
    Core->>Ext: Exports BaseExtension / SDK
    Yarn->>Ext: yarn build:extensions (rolldown)
    Ext->>Web: Bundles extension modules
    Yarn->>Web: yarn build:web (Vite -> web-app/dist)
    Make->>Cargo: yarn tauri build (links frontendDist + Rust crates)
```
Sources: [Makefile:38-48](), [package.json:49-51](), [src-tauri/tauri.conf.json:8-11]()

Sources: [Makefile:38-48](), [package.json:49-51](), [src-tauri/tauri.conf.json:8-11]()

---

# Page: Multi-Platform Support

# Multi-Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/manual-release-dependency-tarballs.yml](.github/workflows/manual-release-dependency-tarballs.yml)
- [docs/src/pages/docs/desktop/_meta.json](docs/src/pages/docs/desktop/_meta.json)
- [docs/src/pages/docs/desktop/api-preference.mdx](docs/src/pages/docs/desktop/api-preference.mdx)
- [docs/src/pages/docs/desktop/index.mdx](docs/src/pages/docs/desktop/index.mdx)
- [docs/src/pages/docs/desktop/mcp.mdx](docs/src/pages/docs/desktop/mcp.mdx)
- [docs/src/pages/docs/desktop/privacy.mdx](docs/src/pages/docs/desktop/privacy.mdx)
- [docs/src/pages/docs/desktop/quickstart.mdx](docs/src/pages/docs/desktop/quickstart.mdx)
- [docs/src/pages/docs/desktop/troubleshooting.mdx](docs/src/pages/docs/desktop/troubleshooting.mdx)
- [docs/src/pages/post/benchmarking-nvidia-tensorrt-llm.mdx](docs/src/pages/post/benchmarking-nvidia-tensorrt-llm.mdx)
- [flatpak/ai.jan.Jan.desktop](flatpak/ai.jan.Jan.desktop)
- [flatpak/ai.jan.Jan.metainfo.xml](flatpak/ai.jan.Jan.metainfo.xml)
- [flatpak/ai.jan.Jan.yml](flatpak/ai.jan.Jan.yml)
- [flatpak/flathub.json](flatpak/flathub.json)
- [src-tauri/tauri.bundle.windows.nsis.template](src-tauri/tauri.bundle.windows.nsis.template)
- [src-tauri/tests/windows_installer_resources.rs](src-tauri/tests/windows_installer_resources.rs)

</details>



This page describes how Jan supports Windows, macOS, Linux, iOS, and Android through platform-specific Tauri configuration overlays, advanced NSIS/Flatpak bundling strategies, and dynamic runtime hardware binding.

---

## Platform Configuration Architecture

Jan uses a hierarchical Tauri configuration strategy. A base configuration file defines shared application properties, which are then extended or overridden by platform-specific JSON overlays during the build process [src-tauri/tauri.windows.conf.json](), [src-tauri/tauri.macos.conf.json](), [src-tauri/tauri.linux.conf.json]().

```mermaid
graph TD
    subgraph "Base Configuration"
        BC["tauri.conf.json"]
    end

    subgraph "Platform Overlays"
        WIN["tauri.windows.conf.json"]
        MAC["tauri.macos.conf.json"]
        LINUX["tauri.linux.conf.json"]
        IOS["tauri.ios.conf.json"]
        AND["tauri.android.conf.json"]
    end

    BC --> WIN
    BC --> MAC
    BC --> LINUX
    BC --> IOS
    BC --> AND

    subgraph "Build Targets"
        EXE["Windows: .exe (NSIS), .msi"]
        DMG["macOS: .dmg, .app (Universal)"]
        DEB["Linux: .deb, .AppImage"]
        FLAT["Linux: .flatpak"]
        IPA["iOS: .ipa (App Bundle)"]
        APK["Android: .apk, .aab"]
    end

    WIN --> EXE
    MAC --> DMG
    LINUX --> DEB
    LINUX --> FLAT
    IOS --> IPA
    AND --> APK
```

**Sources:** [src-tauri/tauri.windows.conf.json](), [src-tauri/tauri.macos.conf.json](), [src-tauri/tauri.linux.conf.json](), [src-tauri/tauri.ios.conf.json](), [src-tauri/tauri.android.conf.json](), [flatpak/ai.jan.Jan.yml]()

---

## Desktop Platforms

### Windows (x64)
The Windows target produces **NSIS** setup executables and **MSI** packages [src-tauri/tauri.windows.conf.json:32](). Because MSI bundlers and Tauri's default NSIS generator diverge on resource inclusion, Jan utilizes a hand-written NSIS template (`tauri.bundle.windows.nsis.template`) guarded by integration tests (`src-tauri/tests/windows_installer_resources.rs`) [src-tauri/tests/windows_installer_resources.rs:1-14]().

*   **Dependency Bootstrapping**: Automatically inspects and provisions the **WebView2 Runtime** and the **Visual C++ Redistributable** (`vc_redist.x64.exe`) [src-tauri/tauri.bundle.windows.nsis.template:50-62]().
*   **Active Process Locking & Draining**: Uses custom NSIS macros (`StopBundledProcess` and `UnlockBundledBinary`) to poll active sidecars like `jan-llama-worker.exe` for up to 12–60 seconds, gracefully draining in-flight inference slots before performing atomic file renames (`.old`) to prevent locked-file installation errors [src-tauri/tauri.bundle.windows.nsis.template:71-157]().
*   **Visual Effects**: Configures native window attributes such as `mica`, `acrylic`, and `tabbed` materials [src-tauri/tauri.windows.conf.json:23-26]().
*   **Bundled Binaries**: Ships the core application alongside `jan-cli.exe`, `bun`, and `uv` [src-tauri/tauri.windows.conf.json:33-34]().

**Sources:** [src-tauri/tauri.windows.conf.json]() [src-tauri/tauri.bundle.windows.nsis.template:1-183](), [src-tauri/tests/windows_installer_resources.rs:1-116]()

### macOS (Universal)
Jan builds Universal Binaries supporting both Intel (x86_64) and Apple Silicon (arm64) architectures.

*   **Window Aesthetics**: Enforces frameless, custom-styled windows using `hiddenTitle` alongside customized `trafficLightPosition` geometries [src-tauri/macos/Entitlements.plist](), [src-tauri/tauri.macos.conf.json:15-22]().
*   **MLX Integration**: On Apple Silicon, bundles the native Swift-based MLX inference server binaries and components (`mlx-server`, `mlx-swift_Cmlx.bundle`) [src-tauri/tauri.macos.conf.json:33]().
*   **Security & Entitlements**: Relies on specific macOS sandbox entitlements configured in `Entitlements.plist` to allow JIT compilation and hardware memory mapping [src-tauri/tauri.macos.conf.json:36]().

**Sources:** [src-tauri/tauri.macos.conf.json](), [src-tauri/macos/Entitlements.plist]()

### Linux (amd64)
Linux distributions are packaged as **Debian packages (.deb)**, **AppImages**, and **Flatpaks** [src-tauri/tauri.linux.conf.json:22]().

*   **Flatpak Sandboxing**: The Flatpak manifest (`ai.jan.Jan.yml`) provisions build-only components (such as a stripped CUDA 13 toolkit and Vulkan headers) and requests runtime permissions (`--device=dri`, `--socket=wayland`, `--share=network`) for hardware-accelerated inference [flatpak/ai.jan.Jan.yml:9-97]().
*   **Sandbox Detection**: The Rust backend implements runtime environment checks (e.g., detecting `/.flatpak-info`) to adapt dynamic path lookups when operating inside containerized boundaries [src-tauri/utils/src/system.rs:4-6]().
*   **Runtime Linker Paths**: Dynamically configures `LD_LIBRARY_PATH` and `PATH` environments to hook into host-provided NVIDIA CUDA or Vulkan libraries [src-tauri/utils/src/system.rs:78-111]().

**Sources:** [src-tauri/tauri.linux.conf.json](), [flatpak/ai.jan.Jan.yml:1-191](), [src-tauri/utils/src/system.rs:4-111]()

---

## Mobile Platforms

Jan leverages Tauri's mobile bindings to compile to iOS and Android utilizing dedicated target configurations [src-tauri/tauri.ios.conf.json:5-7]().

| Platform | Build Context Configuration | Target Identifiers & Settings |
| :--- | :--- | :--- |
| **iOS** | `IS_IOS=true` | Bundle ID: `jan.ai.app.ios`, requires a valid `developmentTeam` profile [src-tauri/tauri.ios.conf.json:2-18]() |
| **Android** | `IS_ANDROID=true` | Package Name: `jan.ai.app`, `minSdkVersion` set to 24 [src-tauri/tauri.android.conf.json:2-22]() |

*   **Resource Optimization**: Mobile packages bundle a restricted subset of assets, omitting heavy sidecar runtimes (such as `bun`, `uv`, or local inference workers) in favor of lightweight network clients or embedded execution layers [src-tauri/tauri.ios.conf.json:20-23]().

**Sources:** [src-tauri/tauri.ios.conf.json:1-25](), [src-tauri/android/app/build.gradle](), [src-tauri/tauri.android.conf.json:1-25]()

---

## Backend Hardware Support & Device Enumeration

Jan dynamically evaluates host capabilities to target the optimal local inference engine variant (CUDA, Vulkan, Metal, or CPU fallback).

### Backend Normalization and Mapping
The `tauri-plugin-llamacpp` layer maps target string patterns into unified identifiers for runtime binary downloads and capability checks [src-tauri/plugins/tauri-plugin-llamacpp/src/backend.rs:7-83]().

```mermaid
graph TD
    subgraph "System Detection"
        DS["determine_supported_backends"]
        SF["SystemFeatures"]
    end

    subgraph "Code Entity Space"
        BRC["binary_requires_cuda"]
        BRR["binary_requires_rocm"]
        SLP["setup_library_path"]
    end

    subgraph "Environment Injection"
        WIN_ENV["Windows: PATH + current_dir"]
        LIN_ENV["Linux: LD_LIBRARY_PATH + PATH"]
        MAC_ENV["macOS: DYLD_LIBRARY_PATH"]
    end

    DS --> SF
    SF -- "cuda/vulkan" --> BRC
    BRC --> SLP
    BRR --> SLP
    SLP --> WIN_ENV
    SLP --> LIN_ENV
    SLP --> MAC_ENV
```

**Sources:** [src-tauri/plugins/tauri-plugin-llamacpp/src/backend.rs:205-218](), [src-tauri/utils/src/system.rs:73-155]()

### Device Enumeration Flow
```mermaid
sequenceDiagram
    participant UI as "Frontend UI"
    participant Tauri as "Tauri Backend Core"
    participant DeviceMod as "device.rs: get_devices_from_backend"
    participant Engine as "llama-server / Binary Process"

    UI->>Tauri: Invoke hardware check command
    Tauri->>DeviceMod: Execute device enumeration query
    DeviceMod->>Engine: Spawn process with `--list-devices`
    Engine--JSON-->DeviceMod: Return compute unit metrics (VRAM, free memory)
    DeviceMod--Parsed DeviceInfo-->Tauri: Surface available compute units
    Tauri-->>UI: Populate model fit tier estimates
```

**Sources:** [src-tauri/plugins/tauri-plugin-llamacpp/src/device.rs:15-118]()

---

# Page: Core Components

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

# Page: Web Application

# Web Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web-app/index.html](web-app/index.html)
- [web-app/src/components/WindowControls.tsx](web-app/src/components/WindowControls.tsx)
- [web-app/src/components/ai-elements/conversation.tsx](web-app/src/components/ai-elements/conversation.tsx)
- [web-app/src/components/left-sidebar/NavCowork.tsx](web-app/src/components/left-sidebar/NavCowork.tsx)
- [web-app/src/components/left-sidebar/NavMain.tsx](web-app/src/components/left-sidebar/NavMain.tsx)
- [web-app/src/components/left-sidebar/NavTabs.tsx](web-app/src/components/left-sidebar/NavTabs.tsx)
- [web-app/src/components/left-sidebar/__tests__/coworkGate.test.tsx](web-app/src/components/left-sidebar/__tests__/coworkGate.test.tsx)
- [web-app/src/components/left-sidebar/__tests__/headerLabel.test.tsx](web-app/src/components/left-sidebar/__tests__/headerLabel.test.tsx)
- [web-app/src/components/left-sidebar/__tests__/settingsNavigation.test.tsx](web-app/src/components/left-sidebar/__tests__/settingsNavigation.test.tsx)
- [web-app/src/components/left-sidebar/__tests__/tabRestoration.test.tsx](web-app/src/components/left-sidebar/__tests__/tabRestoration.test.tsx)
- [web-app/src/components/left-sidebar/index.tsx](web-app/src/components/left-sidebar/index.tsx)
- [web-app/src/constants/routes.ts](web-app/src/constants/routes.ts)
- [web-app/src/constants/windows.ts](web-app/src/constants/windows.ts)
- [web-app/src/containers/HeaderPage.tsx](web-app/src/containers/HeaderPage.tsx)
- [web-app/src/containers/SettingsMenu.tsx](web-app/src/containers/SettingsMenu.tsx)
- [web-app/src/containers/__tests__/SettingsMenu.test.tsx](web-app/src/containers/__tests__/SettingsMenu.test.tsx)
- [web-app/src/hooks/useLeftPanel.ts](web-app/src/hooks/useLeftPanel.ts)
- [web-app/src/hooks/useProxyConfig.ts](web-app/src/hooks/useProxyConfig.ts)
- [web-app/src/hooks/useTheme.ts](web-app/src/hooks/useTheme.ts)
- [web-app/src/index.css](web-app/src/index.css)
- [web-app/src/lib/__tests__/coworkAccess.test.tsx](web-app/src/lib/__tests__/coworkAccess.test.tsx)
- [web-app/src/lib/__tests__/version.test.ts](web-app/src/lib/__tests__/version.test.ts)
- [web-app/src/lib/coworkAccess.ts](web-app/src/lib/coworkAccess.ts)
- [web-app/src/lib/shortcuts/const.ts](web-app/src/lib/shortcuts/const.ts)
- [web-app/src/lib/shortcuts/index.ts](web-app/src/lib/shortcuts/index.ts)
- [web-app/src/lib/shortcuts/types.ts](web-app/src/lib/shortcuts/types.ts)
- [web-app/src/lib/version.ts](web-app/src/lib/version.ts)
- [web-app/src/providers/KeyboardShortcuts.tsx](web-app/src/providers/KeyboardShortcuts.tsx)
- [web-app/src/providers/ThemeProvider.tsx](web-app/src/providers/ThemeProvider.tsx)
- [web-app/src/routeTree.gen.ts](web-app/src/routeTree.gen.ts)
- [web-app/src/routes/__root.tsx](web-app/src/routes/__root.tsx)
- [web-app/src/routes/artifacts.tsx](web-app/src/routes/artifacts.tsx)
- [web-app/src/routes/settings/shortcuts.tsx](web-app/src/routes/settings/shortcuts.tsx)
- [web-app/src/services/index.ts](web-app/src/services/index.ts)
- [web-app/src/stores/titlebar-layout-store.ts](web-app/src/stores/titlebar-layout-store.ts)
- [web-app/src/styles/markdown.css](web-app/src/styles/markdown.css)

</details>



## Purpose and Scope

The Web Application is Jan's React-based user interface, delivering the primary frontend for chat interactions, model management, system configuration, and local provider orchestration. Built with Vite and TanStack Router, it operates primarily as a desktop single-page application (SPA) hosted within the Tauri webview shell (`src-tauri`), while supporting headless web deployments. This document details its routing architecture, root layout hierarchy, left sidebar navigation, window management controls, styling engine, and theme synchronization mechanisms.

Sources: [web-app/src/routes/__root.tsx:1-40](), [web-app/index.html:1-30]()

---

## Technology Stack

The web application relies on a modern frontend architecture combining type-safe routing, atomic state management, and utility-first styling:

| Technology | Purpose | Code Reference |
|------------|---------|----------------|
| React | Component-based UI framework | [web-app/src/routes/__root.tsx:1-38]() |
| Vite | Build orchestrator and development server | [web-app/index.html:135]() |
| TanStack Router | Type-safe file-based routing and code splitting | [web-app/src/routeTree.gen.ts:1-38]() |
| Zustand | Atomic state management across stores | [web-app/providers/ThemeProvider.tsx:6]() |
| Tailwind CSS v4 | Utility-first CSS styling with OKLCH color spaces | [web-app/src/index.css:1-3]() |
| `streamdown` | High-performance streaming Markdown renderer | [web-app/src/index.css:18]() |
| `katex` | Mathematical expression rendering | [web-app/src/index.css:3]() |
| `sonner` | Toast notification system | [web-app/src/index.css:6]() |

Sources: [web-app/src/routes/__root.tsx:1-38](), [web-app/src/index.css:1-20]()

---

## Initialization and Entry Point

The application initializes via `index.html`, which injects an inline `#initial-loader` element and a synchronous script to read the persisted `theme` key from `localStorage` [web-app/index.html:105-127](). This prevents light-mode flashes before React mounts [web-app/index.html:105-127](). 

The root entry point `main.tsx` mounts the application tree into `#root`, where `RootLayout` establishes global providers and layout routing [web-app/src/routes/__root.tsx:103-139]().

```mermaid
graph TD
    HTML["index.html"] --> Script["Synchronous Theme Script"]
    Script --> Mount["#root Mount Point"]
    Mount --> Main["main.tsx"]
    Main --> Root["RootLayout (__root.tsx)"]
    Root --> Srv["ServiceHubProvider"]
    Root --> Thm["ThemeProvider"]
    Root --> Ext["ExtensionProvider"]
    Root --> Data["DataProvider"]
    Data --> LayoutCheck{"IS_LOGS_ROUTE?"}
    LayoutCheck -- "Yes" --> Logs["LogsLayout"]
    LayoutCheck -- "No" --> App["AppLayout"]

    subgraph "Code Entity Space"
      HTML
      Script
      Main
      Root
      Srv
      Thm
      Ext
      Data
      Logs
      App
    end
```

Sources: [web-app/index.html:105-137](), [web-app/src/routes/__root.tsx:103-139]()

---

## Routing Structure and Layout Selection

Jan implements file-based routing via TanStack Router (`web-app/src/routeTree.gen.ts`), mapping paths to specialized containers, settings subroutes, and monitoring panels [web-app/src/constants/routes.ts:1-35]().

### Layout Routing Logic

The `RootLayout` inspects `window.location.pathname` via `getInitialLayoutType()` to bifurcate between standard application views and full-screen diagnostics [web-app/src/routes/__root.tsx:103-112]().

| Layout Component | Path Match Condition | Target Routes |
|------------------|----------------------|---------------|
| `LogsLayout` | `route.localApiServerlogs`, `route.systemMonitor`, `route.appLogs` | System logs, API server logs, and process monitors [web-app/src/routes/__root.tsx:86-101]() |
| `AppLayout` | Default | Chat interface, project views, settings menu, and Hub [web-app/src/routes/__root.tsx:39-84]() |

Sources: [web-app/src/routes/__root.tsx:103-126](), [web-app/src/constants/routes.ts:1-35]()

---

## Root Layout and UI Shell Architecture

The `AppLayout` component wraps the primary user interface in a Tauri-aware window frame, incorporating collapsible sidebars, custom window controls, and inset content regions [web-app/src/routes/__root.tsx:39-84]().

```mermaid
graph TD
    App["AppLayout (__root.tsx)"] --> SidebarProv["SidebarProvider"]
    SidebarProv --> WinCtrl["WindowControls (Windows/Linux)"]
    SidebarProv --> Drag["Tauri Drag Region"]
    SidebarProv --> Left["LeftSidebar (left-sidebar/index.tsx)"]
    SidebarProv --> Inset["SidebarInset"]
    Inset --> Outlet["TanStack Router Outlet"]

    subgraph "Code Entity Space"
      App
      SidebarProv
      WinCtrl
      Drag
      Left
      Inset
      Outlet
    end
```

### Window Controls and Drag Regions
On Windows and Linux platforms, `WindowControls` reads native titlebar layout configurations via Tauri invoke commands (`get_titlebar_layout`) to render minimize, maximize, and close buttons [web-app/src/components/WindowControls.tsx:27-31](). A fixed top-level element with `data-tauri-drag-region` enables window dragging across platforms [web-app/src/routes/__root.tsx:64-70]().

Sources: [web-app/src/routes/__root.tsx:39-84](), [web-app/src/components/WindowControls.tsx:20-118]()

---

## Left Sidebar Navigation

The `LeftSidebar` component manages surface navigation, toggling between conversational chats, Cowork mode, project groups, and download management queues [web-app/src/components/left-sidebar/index.tsx:23-62]().

### Sidebar Structure
- **`SidebarHeader`**: Houses top-level branding, window control padding adjustments (`useTitlebarLayout`), navigation tabs (`NavTabs`), and the main navigation list (`NavMain`) [web-app/src/components/left-sidebar/index.tsx:39-49]().
- **`NavMain`**: Renders primary routing buttons with animated icons (`SearchIcon`, `FolderPlusIcon`, `MessageCircleIcon`, `SettingsIcon`, `BlocksIcon`, `BotIcon`) and keyboard shortcut indicators (`PlatformMetaKey`) [web-app/src/components/left-sidebar/NavMain.tsx:70-139]().
- **`SidebarContent`**: Hosts project navigation (`NavProjects`) and chat history lists (`NavChats`) with masked scroll boundaries [web-app/src/components/left-sidebar/index.tsx:50-57]().

Sources: [web-app/src/components/left-sidebar/index.tsx:23-62](), [web-app/src/components/left-sidebar/NavMain.tsx:70-139]()

---

## Styling and Theming

The application styling builds on Tailwind CSS v4 (`web-app/src/index.css`) utilizing OKLCH color definitions for consistent contrast and theme switching [web-app/src/index.css:1-131]().

### Theme Synchronization (`ThemeProvider`)
The `ThemeProvider` component synchronizes the active theme state with operating system preferences [web-app/src/providers/ThemeProvider.tsx:5-79](). On Linux Tauri hosts, it invokes backend routines (`set_gtk_prefer_dark` and `get_system_theme`) via event listeners (`theme-changed`) to track XDG Desktop Portal theme changes dynamically [web-app/src/providers/ThemeProvider.tsx:14-64]().

### Message Zoom and Scale
Typography scale variables are mapped against `--font-size-base`. The `.message-zoom` class redeclares these variables locally, enabling independent chat bubble text scaling without altering global navigation or settings font dimensions [web-app/src/index.css:83-96]().

Sources: [web-app/src/index.css:1-165](), [web-app/src/providers/ThemeProvider.tsx:5-79]()

---

# Page: Tauri Backend

# Tauri Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/jan-linter-and-test.yml](.github/workflows/jan-linter-and-test.yml)
- [.gitignore](.gitignore)
- [.yarnrc.yml](.yarnrc.yml)
- [Makefile](Makefile)
- [package.json](package.json)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/plugins/tauri-plugin-agent-tools/tests/sandbox_spawn.rs](src-tauri/plugins/tauri-plugin-agent-tools/tests/sandbox_spawn.rs)
- [src-tauri/src/core/app/commands.rs](src-tauri/src/core/app/commands.rs)
- [src-tauri/src/core/app/constants.rs](src-tauri/src/core/app/constants.rs)
- [src-tauri/src/core/app/helpers.rs](src-tauri/src/core/app/helpers.rs)
- [src-tauri/src/core/app/mod.rs](src-tauri/src/core/app/mod.rs)
- [src-tauri/src/core/filesystem/commands.rs](src-tauri/src/core/filesystem/commands.rs)
- [src-tauri/src/core/filesystem/models.rs](src-tauri/src/core/filesystem/models.rs)
- [src-tauri/src/core/setup.rs](src-tauri/src/core/setup.rs)
- [src-tauri/src/core/state.rs](src-tauri/src/core/state.rs)
- [src-tauri/src/core/system/commands.rs](src-tauri/src/core/system/commands.rs)
- [src-tauri/src/core/system/mod.rs](src-tauri/src/core/system/mod.rs)
- [src-tauri/src/core/system/orphans.rs](src-tauri/src/core/system/orphans.rs)
- [src-tauri/src/core/system/shutdown.rs](src-tauri/src/core/system/shutdown.rs)
- [src-tauri/src/core/threads/commands.rs](src-tauri/src/core/threads/commands.rs)
- [src-tauri/src/core/threads/db.rs](src-tauri/src/core/threads/db.rs)
- [src-tauri/src/core/threads/helpers.rs](src-tauri/src/core/threads/helpers.rs)
- [src-tauri/src/core/threads/mod.rs](src-tauri/src/core/threads/mod.rs)
- [src-tauri/src/core/threads/tests.rs](src-tauri/src/core/threads/tests.rs)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src-tauri/tauri.linux.conf.json](src-tauri/tauri.linux.conf.json)
- [src-tauri/tauri.macos.conf.json](src-tauri/tauri.macos.conf.json)
- [src-tauri/tauri.windows.conf.json](src-tauri/tauri.windows.conf.json)
- [web-app/src/lib/__tests__/custom-chat-transport.test.ts](web-app/src/lib/__tests__/custom-chat-transport.test.ts)
- [web-app/src/services/dialog/tauri.ts](web-app/src/services/dialog/tauri.ts)

</details>



## Purpose and Scope

The Tauri Backend is a Rust-based native layer that provides desktop application capabilities, native system access, and process management for the Jan application. This document covers the backend architecture, the `invoke_commands_with_extras!` macro, `AppState` state management, the plugin system, and lifecycle/shutdown handling.

Sources: [src-tauri/src/lib.rs:1-2]()

---

## Architecture Overview

### Main Application Structure

The Tauri backend is initialized in `src-tauri/src/lib.rs`. The application uses a modular architecture where native logic is organized into core modules and plugins.

**Application Entry Point Flow**

```mermaid
graph TB
    subgraph "lib.rs"
        run["pub fn run"]
        builder["tauri::Builder::default"]
        manage["manage(AppState)"]
        setup["setup(|app|)"]
    end
    
    subgraph "Plugin Initialization"
        plugin_os["plugin(tauri_plugin_os::init)"]
        plugin_opener["plugin(tauri_plugin_opener::init)"]
        plugin_http["plugin(tauri_plugin_http::init)"]
        plugin_store["plugin(tauri_plugin_store::Builder)"]
        plugin_shell["plugin(tauri_plugin_shell::init)"]
        plugin_llamacpp["plugin(tauri_plugin_llamacpp::init)"]
        plugin_vectordb["plugin(tauri_plugin_vector_db::init)"]
        plugin_rag["plugin(tauri_plugin_rag::init)"]
    end
    
    subgraph "Command Handler Registration"
        invoke_handler["invoke_handler(generate_handler![...])"]
        fs_commands["core::filesystem::commands::*"]
        app_commands["core::app::commands::*"]
        mcp_commands["core::mcp::commands::*"]
        thread_commands["core::threads::commands::*"]
        dl_commands["core::downloads::commands::*"]
    end
    
    subgraph "State Initialization"
        app_state["AppState struct"]
        app_token["app_token: generate_app_token()"]
        mcp_servers["mcp_servers: SharedMcpServers"]
        download_mgr["download_manager: DownloadManagerState"]
    end
    
    run --> builder
    builder --> plugin_os
    builder --> plugin_opener
    builder --> plugin_llamacpp
    builder --> plugin_vectordb
    builder --> plugin_rag
    
    builder --> invoke_handler
    invoke_handler --> fs_commands
    invoke_handler --> app_commands
    invoke_handler --> mcp_commands
    invoke_handler --> thread_commands
    invoke_handler --> dl_commands
    
    builder --> manage
    manage --> app_state
    
    builder --> setup
```

Sources: [src-tauri/src/lib.rs:1-152](), [src-tauri/Cargo.toml:64-86]()

---

## The `invoke_commands_with_extras!` Macro and IPC Routing

The `invoke_commands_with_extras!` macro defines the command handlers that are exposed to the web UI via Tauri's Inter-Process Communication (IPC) system [src-tauri/src/lib.rs:37-152](). It collects filesystem operations, configuration managers, thread storage, system controls, and AI extension subsystems into a single `tauri::generate_handler!` registration macro.

### Core Module Organization

| Module | Purpose | Key Commands |
|--------|---------|--------------|
| `core::filesystem::commands` | Native file system operations | `join_path`, `mkdir`, `read_file_sync`, `write_file_sync`, `decompress` [src-tauri/src/lib.rs:41-52]() |
| `core::app::commands` | Application configuration and paths | `get_app_configurations`, `update_app_configuration`, `get_jan_data_folder_path` [src-tauri/src/lib.rs:56-63]() |
| `core::app::settings_store` | Backend-owned settings store persistence | `settings_get`, `settings_set`, `settings_remove` [src-tauri/src/lib.rs:65-67]() |
| `core::system::commands` | OS-level actions and utilities | `relaunch`, `factory_reset`, `open_app_directory`, `take_pending_webdata_reset` [src-tauri/src/lib.rs:71-76]() |
| `core::server::commands` | Local API server control | `start_server`, `stop_server`, `get_server_status` [src-tauri/src/lib.rs:81-83]() |
| `core::mcp::commands` | Model Context Protocol interactions | `get_tools`, `call_tool`, `activate_mcp_server`, `save_mcp_configs` [src-tauri/src/lib.rs:110-120]() |
| `core::threads::commands` | Thread and message chat persistence | `list_threads`, `create_thread`, `create_message`, `delete_thread` [src-tauri/src/lib.rs:126-133]() |
| `core::downloads::commands` | Model and binary download manager | `download_files`, `cancel_download_task`, `pause_download_task` [src-tauri/src/lib.rs:138-140]() |

Sources: [src-tauri/src/lib.rs:37-152]()

---

## State Management (`AppState` & Shared Resources)

The backend maintains global shared state via the `AppState` struct defined in `src-tauri/src/core/state.rs`, which is injected into Tauri command handlers using Tauri's `State` manager.

### Shared `AppState` Entities

```mermaid
graph TD
    subgraph "AppState [src-tauri/src/core/state.rs]"
        app_token["app_token: Option<String>"]
        mcp_servers["mcp_servers: SharedMcpServers"]
        download_mgr["download_manager: Arc<Mutex<DownloadManagerState>>"]
        mcp_active["mcp_active_servers: Arc<Mutex<HashMap>>"]
        server_handle["server_handle: Arc<Mutex<Option<ServerHandle>>>"]
        tool_cancels["tool_call_cancellations: Arc<Mutex<HashMap>>"]
        mcp_settings["mcp_settings: Arc<Mutex<McpSettings>>"]
        provider_configs["provider_configs: Arc<Mutex<HashMap>>"]
        model_defaults["model_param_defaults: Arc<Mutex<HashMap>>"]
        last_tools["mcp_last_known_tools: Arc<Mutex<HashMap>>"]
    end
```

- **`mcp_servers`**: Active MCP service handles supporting role-client communication [src-tauri/src/core/state.rs:72-84]()
- **`download_manager`**: Concurrency controller for tracking model downloads and progress events [src-tauri/src/core/state.rs:120]()
- **`server_handle`**: Tokio task handle managing the background OpenAI-compatible proxy server [src-tauri/src/core/state.rs:23-24](), [src-tauri/src/core/state.rs:122]()
- **`provider_configs`**: Remote model provider keys, endpoints, custom headers, and API types [src-tauri/src/core/state.rs:27-51](), [src-tauri/src/core/state.rs:134]()
- **`model_param_defaults`**: Per-model sampling defaults injected when callers omit them [src-tauri/src/core/state.rs:138]()

Sources: [src-tauri/Cargo.toml:111-177](), [src-tauri/src/core/state.rs:1-172]()

---

## Plugin System & Native Capabilities

Jan relies heavily on Tauri v2's plugin architecture to bundle isolated platform features and inference runtimes.

### Key Plugins and Integrations
- **`tauri-plugin-llamacpp`**: Manages the local GGUF inference worker process, health streams, and model context sessions [src-tauri/Cargo.toml:68](), [src-tauri/Cargo.toml:167]().
- **`tauri-plugin-mlx`**: Provides native Apple Silicon MLX server integrations on macOS targets [src-tauri/Cargo.toml:75]().
- **`tauri-plugin-vector-db` & `tauri-plugin-rag`**: Delivers embedded SQLite vector search and document chunking for Retrieval-Augmented Generation [src-tauri/Cargo.toml:72](), [src-tauri/Cargo.toml:170-171]().
- **`tauri-plugin-agent-tools`**: Secure sandbox tools and workspace process spawning for agentic workflows [src-tauri/Cargo.toml:85](), [src-tauri/Cargo.toml:173]().

Native capabilities and window configurations are declared in `src-tauri/tauri.conf.json` and platform-specific configurations like `src-tauri/tauri.windows.conf.json` [src-tauri/tauri.conf.json:13-43](), [src-tauri/tauri.windows.conf.json:1-35]().

Sources: [src-tauri/Cargo.toml:64-86](), [src-tauri/tauri.conf.json:13-43](), [src-tauri/tauri.windows.conf.json:1-58]()

---

## Application Lifecycle, Shutdown, and Reset Handling

### Startup Setup and Migrations
During application boot (`src-tauri/src/core/setup.rs`), the backend executes version-based migrations for stores and configurations:
- **`migrate_mcp_servers`**: Iterates through store versions up to `CURRENT_MCP_SCHEMA_VERSION` (version `5`), updating endpoint URLs and cleaning up legacy tool defaults [src-tauri/src/core/setup.rs:19-103]().

### Reset and Cleanup Data Flow

```mermaid
graph TD
    subgraph "Reset System [src-tauri/src/core/system/commands.rs]"
        factory_reset["factory_reset"]
        del_conv["delete_conversations"]
        del_models["delete_models_and_configs"]
        del_common["delete_common_data"]
        del_settings["delete_settings"]
        clear_web["clear_webview_profile"]
        sentinel["write_webdata_reset_sentinel (.pending-webdata-reset)"]
    end

    factory_reset --> del_conv
    factory_reset --> del_models
    factory_reset --> del_common
    factory_reset --> del_settings
    factory_reset --> clear_web
    clear_web --> sentinel
```

When a user initiates a factory reset or data wipe, `factory_reset` removes designated conversation threads, models, configurations, and common caches [src-tauri/src/core/system/commands.rs:43-78](). It uses a sentinel file (`.pending-webdata-reset`) to direct the frontend webview to prune relevant `localStorage` keys upon the subsequent application boot [src-tauri/src/core/system/commands.rs:117-178]().

Sources: [src-tauri/src/core/setup.rs:18-118](), [src-tauri/src/core/system/commands.rs:43-178]()

---

# Page: Extension System

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/rolldown.config.mjs](core/rolldown.config.mjs)
- [core/src/browser/core.test.ts](core/src/browser/core.test.ts)
- [core/src/browser/core.ts](core/src/browser/core.ts)
- [core/src/browser/extension.test.ts](core/src/browser/extension.test.ts)
- [core/src/browser/extension.ts](core/src/browser/extension.ts)
- [core/src/browser/extensions/engines/EngineManager.test.ts](core/src/browser/extensions/engines/EngineManager.test.ts)
- [core/src/browser/extensions/engines/EngineManager.ts](core/src/browser/extensions/engines/EngineManager.ts)
- [core/src/browser/extensions/engines/LocalOAIEngine.ts](core/src/browser/extensions/engines/LocalOAIEngine.ts)
- [core/src/browser/extensions/engines/OAIEngine.ts](core/src/browser/extensions/engines/OAIEngine.ts)
- [core/src/browser/fs.test.ts](core/src/browser/fs.test.ts)
- [core/src/browser/fs.ts](core/src/browser/fs.ts)
- [core/src/browser/index.ts](core/src/browser/index.ts)
- [core/src/browser/models/index.ts](core/src/browser/models/index.ts)
- [core/src/browser/models/manager.test.ts](core/src/browser/models/manager.test.ts)
- [core/src/browser/models/utils.test.ts](core/src/browser/models/utils.test.ts)
- [core/src/browser/models/utils.ts](core/src/browser/models/utils.ts)
- [core/src/types/api/index.ts](core/src/types/api/index.ts)
- [core/src/types/engine/index.ts](core/src/types/engine/index.ts)
- [core/src/types/message/messageEntity.ts](core/src/types/message/messageEntity.ts)
- [core/src/types/model/modelEntity.test.ts](core/src/types/model/modelEntity.test.ts)
- [core/src/types/model/modelEntity.ts](core/src/types/model/modelEntity.ts)
- [core/src/types/setting/settingComponent.test.ts](core/src/types/setting/settingComponent.test.ts)
- [core/src/types/setting/settingComponent.ts](core/src/types/setting/settingComponent.ts)
- [extensions/assistant-extension/rolldown.config.mjs](extensions/assistant-extension/rolldown.config.mjs)
- [web-app/src/containers/dynamicControllerSetting/DropdownControl.tsx](web-app/src/containers/dynamicControllerSetting/DropdownControl.tsx)
- [web-app/src/containers/dynamicControllerSetting/index.tsx](web-app/src/containers/dynamicControllerSetting/index.tsx)
- [web-app/src/lib/service.ts](web-app/src/lib/service.ts)

</details>



The Extension System provides Jan's plugin architecture via the `@janhq/core` module, enabling modular functionality through inheritance-based extensions. Extensions can register models, define configurable settings with auto-generated UIs, manage execution engines, and coordinate via event-driven communication. This system powers core capabilities including AI inference engines (`LlamaCPPExtension`, `OAIEngine`, `LocalOAIEngine`), thread persistence, and tool integrations.

Sources: [core/src/browser/extension.ts:32-233](), [core/src/browser/extensions/engines/OAIEngine.ts:1-14](), [core/src/browser/extensions/engines/LocalOAIEngine.ts:1-9]()

## Extension Architecture & `@janhq/core`

The `@janhq/core` module serves as the foundational browser and core API library for Jan. The extension framework is built around the `BaseExtension` abstract class [core/src/browser/extension.ts:32-32](), concrete inference engines like `OAIEngine` [core/src/browser/extensions/engines/OAIEngine.ts:14-14]() and `LocalOAIEngine` [core/src/browser/extensions/engines/LocalOAIEngine.ts:9-9](), and centralized registries.

```mermaid
graph TB
    subgraph "Core Framework (@janhq/core)"
        BaseExtension["BaseExtension"]
        AIEngine["AIEngine"]
        OAIEngine["OAIEngine"]
        LocalOAIEngine["LocalOAIEngine"]
        EngineManager["EngineManager"]
        ModelManager["ModelManager"]
    end
    
    subgraph "Concrete Implementations"
        LlamaCPP["LlamaCPPExtension"]
        RemoteOAI["OpenAIEngineExtension"]
    end
    
    BaseExtension --> AIEngine
    AIEngine --> OAIEngine
    OAIEngine --> LocalOAIEngine
    LocalOAIEngine --> LlamaCPP
    OAIEngine --> RemoteOAI
    EngineManager --> AIEngine
    ModelManager --> Model["Model"]
```

**Extension Architecture and Engine Hierarchy**

Sources: [core/src/browser/extension.ts:32-32](), [core/src/browser/extensions/engines/OAIEngine.ts:14-14](), [core/src/browser/extensions/engines/LocalOAIEngine.ts:9-9]()

## BaseExtension Class & Lifecycle Management

The `BaseExtension` abstract class defines the baseline properties and lifecycle contracts for all extensions in Jan [core/src/browser/extension.ts:32-89]().

### Core Properties & Contracts

| Property / Method | Type | Description |
|-------------------|------|-------------|
| `name` | `string` | Unique identifier used for settings storage [core/src/browser/extension.ts:37-37]() |
| `productName` | `string?` | Human-readable extension display name [core/src/browser/extension.ts:40-40]() |
| `url` | `string` | Module path or endpoint URL [core/src/browser/extension.ts:43-43]() |
| `active` | `boolean` | Current activation flag [core/src/browser/extension.ts:46-46]() |
| `onLoad()` | `abstract` | Initialization hook executed upon extension activation [core/src/browser/extension.ts:83-83]() |
| `onUnload()` | `abstract` | Cleanup hook executed upon extension deactivation [core/src/browser/extension.ts:89-89]() |

Extensions categorize themselves by implementing `type()`, returning values defined in `ExtensionTypeEnum` (such as `Assistant`, `Conversational`, `Inference`, `Model`, `MCP`, `Engine`, `Hardware`, `RAG`, and `VectorDB`) [core/src/browser/extension.ts:5-21]().

Sources: [core/src/browser/extension.ts:5-89]()

## Engine Abstractions (`AIEngine`, `OAIEngine`, `EngineManager`)

Inference capabilities are abstracted through a hierarchy of engine classes managed by `EngineManager` and specialized subclasses.

```mermaid
graph LR
    subgraph "Code Entity Space"
        EngineManager["EngineManager"] --> AIEngine["AIEngine"]
        AIEngine --> OAIEngine["OAIEngine<br/>inferenceUrl, controller, transformPayload"]
        OAIEngine --> LocalOAIEngine["LocalOAIEngine<br/>nodeModule, loadModel(), unloadModel()"]
    end
    
    subgraph "Natural Language Space"
        EngineManager -->|Manages| InferenceRegistry["Inference Engine Registry"]
        OAIEngine -->|Handles| OpenAIAPI["OpenAI-Compatible Protocols"]
        LocalOAIEngine -->|Supervises| LocalRuntime["Local Child Processes<br/>(e.g., LlamaCPP)"]
    end
```

**Engine Abstractions Mapping**

### OAIEngine and LocalOAIEngine
- **`OAIEngine`**: Extends `AIEngine` to standardize OpenAI-compatible inference providers [core/src/browser/extensions/engines/OAIEngine.ts:14-14](). It declares an `inferenceUrl` [core/src/browser/extensions/engines/OAIEngine.ts:16-16](), manages cancellation via an `AbortController` [core/src/browser/extensions/engines/OAIEngine.ts:19-20](), and listens to `MessageEvent.OnMessageSent` and `InferenceEvent.OnInferenceStopped` during `onLoad()` [core/src/browser/extensions/engines/OAIEngine.ts:34-40]().
- **`LocalOAIEngine`**: Extends `OAIEngine` to support local process-backed runtimes [core/src/browser/extensions/engines/LocalOAIEngine.ts:9-9](). It introduces `nodeModule`, `loadModelFunctionName`, and `unloadModelFunctionName`, subscribing to `ModelEvent.OnModelInit` and `ModelEvent.OnModelStop` events to automate model lifecycles [core/src/browser/extensions/engines/LocalOAIEngine.ts:10-26]().

Sources: [core/src/browser/extensions/engines/OAIEngine.ts:14-40](), [core/src/browser/extensions/engines/LocalOAIEngine.ts:9-26]()

## Extension Registration & Settings System

Extensions populate shared runtime managers and persist configuration parameters through declarative schemas.

### Model Registration
Extensions invoke `registerModels(models: Model[])` to register model entities into the singleton `ModelManager` instance [core/src/browser/extension.ts:104-108](), making them globally available across the application [core/src/types/model/modelEntity.ts:22-87]().

### Settings Management
Extensions declare configurable options using `SettingComponentProps` [core/src/types/setting/settingComponent.ts:1-17]() and persist them via `registerSettings()` and `updateSettings()` [core/src/browser/extension.ts:115-224]().

```mermaid
sequenceDiagram
    participant Ext as "BaseExtension"
    participant LS as "localStorage"
    participant UI as "DynamicControllerSetting"
    
    Ext->>Ext: registerSettings(settings)
    Ext->>LS: getItem(this.name)
    LS-->>Ext: Existing settings JSON
    Note over Ext: Merge user values & options
    Ext->>LS: setItem(this.name, JSON.stringify(settings))
    UI->>Ext: getSettings()
    Ext-->>UI: SettingComponentProps[]
```

**Settings Synchronization Data Flow**

Sources: [core/src/browser/extension.ts:104-224](), [core/src/types/setting/settingComponent.ts:1-17]()

## Event-Driven Communication

Extensions communicate asynchronously with the core application and each other via global event emitters and service layers.

```mermaid
graph TB
    subgraph "Event Dispatcher"
        Events["events.on / events.emit"]
    end
    
    subgraph "Event Categories"
        ModelEvents["ModelEvent.OnModelInit<br/>ModelEvent.OnModelStop"]
        MessageEvents["MessageEvent.OnMessageSent"]
        InferenceEvents["InferenceEvent.OnInferenceStopped"]
    end
    
    subgraph "Subscribers"
        LocalOAIEngine["LocalOAIEngine<br/>loadModel() / unloadModel()"]
        OAIEngine["OAIEngine<br/>inference() / stopInference()"]
    end
    
    Events --> ModelEvents
    Events --> MessageEvents
    Events --> InferenceEvents
    
    ModelEvents --> LocalOAIEngine
    MessageEvents --> OAIEngine
    InferenceEvents --> OAIEngine
```

**Event-Driven Communication Architecture**

Sources: [core/src/browser/extensions/engines/OAIEngine.ts:34-40](), [core/src/browser/extensions/engines/LocalOAIEngine.ts:21-26]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web-app/src/constants/localStorage.ts](web-app/src/constants/localStorage.ts)
- [web-app/src/containers/ProjectFiles.tsx](web-app/src/containers/ProjectFiles.tsx)
- [web-app/src/containers/__tests__/ProjectFiles.test.tsx](web-app/src/containers/__tests__/ProjectFiles.test.tsx)
- [web-app/src/containers/dialogs/DeleteProjectDialog.tsx](web-app/src/containers/dialogs/DeleteProjectDialog.tsx)
- [web-app/src/hooks/__tests__/useChatShell.test.ts](web-app/src/hooks/__tests__/useChatShell.test.ts)
- [web-app/src/hooks/__tests__/useMessages.test.ts](web-app/src/hooks/__tests__/useMessages.test.ts)
- [web-app/src/hooks/useChatShell.ts](web-app/src/hooks/useChatShell.ts)
- [web-app/src/hooks/useMessages.ts](web-app/src/hooks/useMessages.ts)
- [web-app/src/hooks/useThreadManagement.ts](web-app/src/hooks/useThreadManagement.ts)
- [web-app/src/lib/__tests__/custom-chat-transport-shell-switch.test.ts](web-app/src/lib/__tests__/custom-chat-transport-shell-switch.test.ts)
- [web-app/src/lib/__tests__/extension.test.ts](web-app/src/lib/__tests__/extension.test.ts)
- [web-app/src/lib/extension.ts](web-app/src/lib/extension.ts)
- [web-app/src/lib/hydrateStores.ts](web-app/src/lib/hydrateStores.ts)
- [web-app/src/providers/ExtensionProvider.tsx](web-app/src/providers/ExtensionProvider.tsx)
- [web-app/src/providers/__tests__/DataProvider.test.tsx](web-app/src/providers/__tests__/DataProvider.test.tsx)
- [web-app/src/routes/__tests__/__root.test.tsx](web-app/src/routes/__tests__/__root.test.tsx)
- [web-app/src/routes/__tests__/index.test.tsx](web-app/src/routes/__tests__/index.test.tsx)
- [web-app/src/routes/project/$projectId.tsx](web-app/src/routes/project/$projectId.tsx)
- [web-app/src/services/__tests__/threads.test.ts](web-app/src/services/__tests__/threads.test.ts)
- [web-app/src/services/projects/default.ts](web-app/src/services/projects/default.ts)
- [web-app/src/services/projects/types.ts](web-app/src/services/projects/types.ts)
- [web-app/src/services/threads/default.ts](web-app/src/services/threads/default.ts)

</details>



This document describes the state management architecture in Jan's web application. State management handles client-side application state including conversations, messages, models, assistant definitions, project folders, streaming content, and user preferences through a robust Zustand-based architecture.

For information about the service abstraction layer that bridges state to backend operations, see [Service Hub](3.5). For details on chat-specific state flows, see [Message Processing](5.2).

---

## Overview

Jan uses **Zustand** as its primary state management solution, providing a lightweight, hook-based approach to managing global and domain-specific state. Stores are organized to separate transient UI state, optimistic message caches, and backend-persisted user preferences.

Key stores include:
- **Thread State**: `useThreads` — Conversation threads, fuzzy search indexing, and thread metadata.
- **Message State**: `useMessages` — Thread-specific message arrays and optimistic persistence [web-app/src/hooks/useMessages.ts:15-96]().
- **Model Provider State**: `useModelProvider` — Available AI models, endpoints, and provider configurations [web-app/src/providers/__tests__/DataProvider.test.tsx:49-62]().
- **Assistant State**: `useAssistant` — AI assistant configurations, instructions, and personalities.
- **App & UI State**: `useAppState` — Streaming content, model load progress, token stats, and thread busy states.
- **Project/Folder State**: `useThreadManagement` — Organization of conversation threads into project folders [web-app/src/hooks/useThreadManagement.ts:18-96]().

**Sources:**
- [web-app/src/hooks/useMessages.ts:15-96]()
- [web-app/src/hooks/useThreadManagement.ts:18-96]()
- [web-app/src/providers/__tests__/DataProvider.test.tsx:49-62]()

---

## State Architecture and Component Mapping

The following diagram bridges "Natural Language Space" to "Code Entity Space" by showing how React components interact with specific Zustand stores and the `ServiceHub` for persistence and data synchronization.

**Diagram: Component to Store Mapping**

```mermaid
graph TB
    subgraph "React Components (UI Space)"
        ProjectPage["ProjectPageContent<br/>web-app/src/routes/project/$projectId.tsx"]
        ProjectFiles["ProjectFiles<br/>web-app/src/containers/ProjectFiles.tsx"]
        DeleteDialog["DeleteProjectDialog<br/>web-app/src/containers/dialogs/DeleteProjectDialog.tsx"]
    end
    
    subgraph "Zustand Stores (Code Entity Space)"
        useThreads["useThreads<br/>web-app/src/hooks/useThreads.ts"]
        useMessages["useMessages<br/>web-app/src/hooks/useMessages.ts"]
        useThreadManagement["useThreadManagementStore<br/>web-app/src/hooks/useThreadManagement.ts"]
    end
    
    subgraph "Service Abstraction"
        ServiceHub["ServiceHub<br/>web-app/src/hooks/useServiceHub.ts"]
    end

    ProjectPage --> useThreads
    ProjectPage --> useThreadManagement
    ProjectPage --> useAssistant
    
    ProjectFiles --> ServiceHub
    
    DeleteDialog --> useThreads
    DeleteDialog --> useThreadManagement
    
    useThreads --> ServiceHub
    useMessages --> ServiceHub
    useThreadManagement --> ServiceHub
```

**Sources:**
- [web-app/src/routes/project/$projectId.tsx:34-60]()
- [web-app/src/containers/dialogs/DeleteProjectDialog.tsx:31-40]()
- [web-app/src/hooks/useThreadManagement.ts:18-96]()

---

## Core State Stores

### Message Store (`useMessages`)
The `useMessages` store manages messages within conversation threads using a `Record<string, ThreadMessage[]>` structure keyed by `threadId` [web-app/src/hooks/useMessages.ts:15-16](). It supports instant optimistic updates combined with asynchronous persistence via `ServiceHub` [web-app/src/hooks/useMessages.ts:28-58]().

- **Optimistic Updates**: `addMessage` and `updateMessage` update local state immediately before invoking `getServiceHub().messages().createMessage()` or `modifyMessage()` [web-app/src/hooks/useMessages.ts:28-80]().
- **Deletion**: `deleteMessage` removes items from local state and triggers `getServiceHub().messages().deleteMessage()` [web-app/src/hooks/useMessages.ts:81-92]().

**Sources:**
- [web-app/src/hooks/useMessages.ts:15-96]()

### Thread Management Store (`useThreadManagement`)
Managed via `useThreadManagementStore`, this store tracks user-defined project folders (`ThreadFolder[]`), enabling projects to group threads and assign default assistants [web-app/src/hooks/useThreadManagement.ts:18]().

- **Folder CRUD**: Methods like `addFolder`, `updateFolder`, and `deleteFolder` synchronize with `getServiceHub().projects()` [web-app/src/hooks/useThreadManagement.ts:25-60]().
- **Thread Cascades**: `deleteFolderWithThreads` removes all associated threads from both backend storage and frontend state before deleting the project folder [web-app/src/hooks/useThreadManagement.ts:62-86]().

**Sources:**
- [web-app/src/hooks/useThreadManagement.ts:18-96]()

---

## Hydration and Persistence Strategies

To prevent uninitialized state reads before the Tauri backend and `ServiceHub` are fully ready, Jan employs a controlled hydration pipeline. Stores persisted through backend storage or local storage utilize `skipHydration: true` and are explicitly rehydrated [web-app/src/lib/hydrateStores.ts:29-36]().

**Diagram: Store Hydration Pipeline**

```mermaid
graph TB
    subgraph "Initialization Flow"
        AppStart["Application Startup"] --> ServiceInit["Initialize ServiceHub"]
        ServiceInit --> HydrateTheme["hydrateBackendStores() <br/>web-app/src/lib/hydrateStores.ts"]
        HydrateTheme --> SecondaryStores["Rehydrate Secondary Stores<br/>useInterfaceSettings, useModelProvider, etc."]
        SecondaryStores --> RenderUI["Render Gated UI Components"]
    end
```

**Implementation Details:**
- **Secondary Stores**: `hydrateBackendStores()` sequentially rehydrates `useTheme`, followed by an array of secondary configuration stores (`useInterfaceSettings`, `useModelProvider`, `useGeneralSetting`, `useLeftPanel`, `useToolApproval`, etc.) [web-app/src/lib/hydrateStores.ts:39-71]().
- **Startup Protection**: Calling `hydrateBackendStores()` prior to rendering application children ensures no component encounters pre-hydration default values [web-app/src/lib/hydrateStores.ts:29-33]().

**Sources:**
- [web-app/src/lib/hydrateStores.ts:29-71]()

---

## LocalStorage Keys Reference

Client-side persistence keys are centralized under `localStorageKey` in `web-app/src/constants/localStorage.ts`. These keys govern UI preferences, feature flags, model selections, and cached states.

| Constant Key | Storage String | Description |
| :--- | :--- | :--- |
| `LeftPanel` | `'left-panel'` | Sidebar collapse/expansion state |
| `threads` | `'threads'` | Serialized thread metadata cache |
| `messages` | `'messages'` | Serialized message cache |
| `theme` | `'theme'` | UI theme preference (dark/light) |
| `modelProvider` | `'model-provider'` | Active model provider settings |
| `settingInterface` | `'setting-appearance'` | Appearance and layout configurations |
| `lastUsedModel` | `'last-used-model'` | Identifier of the last selected model |
| `setupCompleted` | `'setup-completed'` | First-run setup wizard completion flag |
| `coworkSessions` | `'code-sessions'` | Saved multi-task session states |

**Sources:**
- [web-app/src/constants/localStorage.ts:1-40]()

---

# Page: Service Hub

# Service Hub

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web-app/src/components/left-sidebar/NavChats.tsx](web-app/src/components/left-sidebar/NavChats.tsx)
- [web-app/src/components/left-sidebar/NavProjects.tsx](web-app/src/components/left-sidebar/NavProjects.tsx)
- [web-app/src/containers/dialogs/AddProjectDialog.tsx](web-app/src/containers/dialogs/AddProjectDialog.tsx)
- [web-app/src/containers/dialogs/DeleteAllThreadsDialog.tsx](web-app/src/containers/dialogs/DeleteAllThreadsDialog.tsx)
- [web-app/src/containers/dialogs/DeleteMessageDialog.tsx](web-app/src/containers/dialogs/DeleteMessageDialog.tsx)
- [web-app/src/containers/dialogs/EditMessageDialog.tsx](web-app/src/containers/dialogs/EditMessageDialog.tsx)
- [web-app/src/containers/dialogs/FactoryResetDialog.tsx](web-app/src/containers/dialogs/FactoryResetDialog.tsx)
- [web-app/src/containers/dialogs/MessageMetadataDialog.tsx](web-app/src/containers/dialogs/MessageMetadataDialog.tsx)
- [web-app/src/containers/dialogs/RenameThreadDialog.tsx](web-app/src/containers/dialogs/RenameThreadDialog.tsx)
- [web-app/src/lib/__tests__/local-network.test.ts](web-app/src/lib/__tests__/local-network.test.ts)
- [web-app/src/lib/__tests__/provider-unreachable.test.ts](web-app/src/lib/__tests__/provider-unreachable.test.ts)
- [web-app/src/lib/__tests__/remoteModelCatalog.test.ts](web-app/src/lib/__tests__/remoteModelCatalog.test.ts)
- [web-app/src/lib/local-network.ts](web-app/src/lib/local-network.ts)
- [web-app/src/lib/provider-unreachable.ts](web-app/src/lib/provider-unreachable.ts)
- [web-app/src/lib/remoteModelCatalog.ts](web-app/src/lib/remoteModelCatalog.ts)
- [web-app/src/services/__tests__/app.test.ts](web-app/src/services/__tests__/app.test.ts)
- [web-app/src/services/app/__tests__/tauri.coverage.test.ts](web-app/src/services/app/__tests__/tauri.coverage.test.ts)
- [web-app/src/services/app/default.ts](web-app/src/services/app/default.ts)
- [web-app/src/services/app/tauri.ts](web-app/src/services/app/tauri.ts)
- [web-app/src/services/app/types.ts](web-app/src/services/app/types.ts)
- [web-app/src/services/providers/__tests__/tauri.test.ts](web-app/src/services/providers/__tests__/tauri.test.ts)
- [web-app/src/services/providers/tauri.ts](web-app/src/services/providers/tauri.ts)
- [web-app/src/types/modelProviders.d.ts](web-app/src/types/modelProviders.d.ts)
- [web-app/src/utils/blurSupport.ts](web-app/src/utils/blurSupport.ts)

</details>



The Service Hub is a centralized service access layer that provides a unified, platform-agnostic API for all core application functionality. It acts as a facade over platform-specific implementations (such as Tauri desktop bridges, web fallbacks, and mobile wrappers) and manages service lifecycle through lazy initialization and singleton patterns.

---

## Architecture Overview

### ServiceHub Class Structure

```mermaid
graph TB
    subgraph "ServiceHubSingleton"
        Hub["ServiceHub"]
        
        subgraph "ModelAndProviderServices"
            Models["models()<br/>ModelsService"]
            Providers["TauriProvidersService<br/>(web-app/src/services/providers/tauri.ts)"]
        end
        
        subgraph "SystemAndAppServices"
            App["TauriAppService<br/>(web-app/src/services/app/tauri.ts)"]
            Engine["EngineManager<br/>(@janhq/core)"]
        end
    end
    
    Hub --> Models
    Hub --> Providers
    Hub --> App
    Providers --> Engine
```

**ServiceHub Service Categories and Responsibilities**

The `ServiceHub` class provides access to services through lazy-initialized getter methods. This ensures that heavy logic (like initializing file system watchers or querying inference engines via `EngineManager`) only occurs when a specific service is requested. 

Sources: [web-app/src/services/providers/tauri.ts:22-31](), [web-app/src/services/app/tauri.ts:27-34]()

---

## Initialization and Provider Pattern

### Platform Abstraction Layer

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UI["UIComponentModelProvider"]
        User["UserActionFetchProviders"]
    end

    subgraph "CodeEntitySpace"
        TauriSvc["TauriProvidersService"]
        DefaultSvc["DefaultProvidersService"]
        EngMgr["EngineManager"]
        TauriInvoke["invoke('factory_reset')"]
    end

    UI --> TauriSvc
    User --> TauriSvc
    TauriSvc --> DefaultSvc
    TauriSvc --> EngMgr
    TauriSvc --> TauriInvoke
```

**Platform-Specific Service Selection**

The Service Hub provides platform-agnostic interfaces. For instance, `TauriProvidersService` extends `DefaultProvidersService` to override network fetching with Tauri's native HTTP plugin (`@tauri-apps/plugin-http`) to bypass CORS restrictions, and queries runtime engines via `EngineManager.instance().engines` [web-app/src/services/providers/tauri.ts:22-56]().

Sources: [web-app/src/services/providers/tauri.ts:22-56](), [web-app/src/services/app/tauri.ts:27-51]()

---

## Core Services

### Providers Service (`TauriProvidersService`)

The `TauriProvidersService` manages model providers, configuration settings, API key fallback chains, and runtime engine capability detection.

**Key Methods:**

| Method | Description | Usage Example |
|--------|-------------|---------------|
| `getProviders()` | Merges builtin predefined providers with runtime engines managed by `EngineManager` | [web-app/src/services/providers/tauri.ts:28-138]() |
| `deleteProviderKeys()` | Invokes Tauri backend command to clear secure keyring entries | [web-app/src/services/providers/tauri.ts:140-146]() |
| `fetchModelsFromProvider()` | Queries remote model catalogs using fallback API key chains and custom headers | [web-app/src/services/providers/tauri.ts:148-185]() |

Sources: [web-app/src/services/providers/tauri.ts:22-185]()

---

### App Service (`TauriAppService`)

The `TauriAppService` handles low-level desktop configurations, log parsing, server status checks, and factory reset execution.

**Key Methods:**

| Method | Description | Usage Example |
|--------|-------------|---------------|
| `factoryReset()` | Unloads active models across all engines and invokes the Rust `factory_reset` command | [web-app/src/services/app/tauri.ts:27-51]() |
| `readLogs()` | Reads and parses log output lines into structured `LogEntry` objects | [web-app/src/services/app/tauri.ts:53-56]() |
| `getJanDataFolder()` | Fetches the active data directory path from application configurations | [web-app/src/services/app/tauri.ts:58-68]() |

Sources: [web-app/src/services/app/tauri.ts:11-109]()

---

## Data and Entity Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ChatUI["ChatUISelection"]
        SettingsUI["ModelSettingsUI"]
    end

    subgraph "CodeEntitySpace"
        ModelType["Model<br/>(web-app/src/types/modelProviders.d.ts)"]
        ProviderSetting["ProviderSetting<br/>(web-app/src/types/modelProviders.d.ts)"]
        TauriApp["TauriAppService<br/>(web-app/src/services/app/tauri.ts)"]
    end

    ChatUI --> ModelType
    SettingsUI --> ProviderSetting
    TauriApp --> TauriInvoke["invoke('factory_reset')"]
```

**Data Transformation Logic**
1. **Model Capabilities**: `TauriProvidersService` dynamically evaluates capabilities such as `ModelCapabilities.TOOLS` and `ModelCapabilities.EMBEDDINGS` for runtime engine models [web-app/src/services/providers/tauri.ts:75-101]().
2. **Log Parsing**: `TauriAppService` utilizes regex matching to convert raw Rust log lines into strongly-typed `LogEntry` structures [web-app/src/services/app/tauri.ts:74-96]().

Sources: [web-app/src/services/providers/tauri.ts:75-101](), [web-app/src/services/app/tauri.ts:74-96](), [web-app/src/types/modelProviders.d.ts:40-57]()

---

## Key Design Principles

1. **Lazy Loading and Extension Integration**: Services query active extensions and engines (`EngineManager.instance().engines`) dynamically at runtime [web-app/src/services/providers/tauri.ts:56]().
2. **Platform Parity via Abstraction**: Tauri-specific implementations override default service behaviors to interact directly with Tauri IPC (`invoke`) and HTTP plugins [web-app/src/services/providers/tauri.ts:11-26]().
3. **Encapsulated Persistence**: Lower-level state mutations (like keyring deletion or file relocation) are delegated to backend Rust commands through typed service wrappers [web-app/src/services/providers/tauri.ts:140-146](), [web-app/src/services/app/tauri.ts:70-72]().

Sources: [web-app/src/services/providers/tauri.ts:22-146](), [web-app/src/services/app/tauri.ts:27-72]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web-app/src/containers/LanguageSwitcher.tsx](web-app/src/containers/LanguageSwitcher.tsx)
- [web-app/src/hooks/useModelLoad.ts](web-app/src/hooks/useModelLoad.ts)
- [web-app/src/locales/ca/tools.json](web-app/src/locales/ca/tools.json)
- [web-app/src/locales/cs/chat.json](web-app/src/locales/cs/chat.json)
- [web-app/src/locales/cs/common.json](web-app/src/locales/cs/common.json)
- [web-app/src/locales/cs/settings.json](web-app/src/locales/cs/settings.json)
- [web-app/src/locales/cs/tools.json](web-app/src/locales/cs/tools.json)
- [web-app/src/locales/de-DE/chat.json](web-app/src/locales/de-DE/chat.json)
- [web-app/src/locales/de-DE/common.json](web-app/src/locales/de-DE/common.json)
- [web-app/src/locales/de-DE/settings.json](web-app/src/locales/de-DE/settings.json)
- [web-app/src/locales/de-DE/tools.json](web-app/src/locales/de-DE/tools.json)
- [web-app/src/locales/en/common.json](web-app/src/locales/en/common.json)
- [web-app/src/locales/en/settings.json](web-app/src/locales/en/settings.json)
- [web-app/src/locales/en/tools.json](web-app/src/locales/en/tools.json)
- [web-app/src/locales/es/tools.json](web-app/src/locales/es/tools.json)
- [web-app/src/locales/fr/common.json](web-app/src/locales/fr/common.json)
- [web-app/src/locales/fr/settings.json](web-app/src/locales/fr/settings.json)
- [web-app/src/locales/fr/tools.json](web-app/src/locales/fr/tools.json)
- [web-app/src/locales/hi/tools.json](web-app/src/locales/hi/tools.json)
- [web-app/src/locales/id/chat.json](web-app/src/locales/id/chat.json)
- [web-app/src/locales/id/common.json](web-app/src/locales/id/common.json)
- [web-app/src/locales/id/settings.json](web-app/src/locales/id/settings.json)
- [web-app/src/locales/id/tools.json](web-app/src/locales/id/tools.json)
- [web-app/src/locales/ja/common.json](web-app/src/locales/ja/common.json)
- [web-app/src/locales/ja/settings.json](web-app/src/locales/ja/settings.json)
- [web-app/src/locales/ja/tools.json](web-app/src/locales/ja/tools.json)
- [web-app/src/locales/ko/tools.json](web-app/src/locales/ko/tools.json)
- [web-app/src/locales/pl/chat.json](web-app/src/locales/pl/chat.json)
- [web-app/src/locales/pl/common.json](web-app/src/locales/pl/common.json)
- [web-app/src/locales/pl/settings.json](web-app/src/locales/pl/settings.json)
- [web-app/src/locales/pl/tools.json](web-app/src/locales/pl/tools.json)
- [web-app/src/locales/pt-BR/common.json](web-app/src/locales/pt-BR/common.json)
- [web-app/src/locales/pt-BR/settings.json](web-app/src/locales/pt-BR/settings.json)
- [web-app/src/locales/ru/common.json](web-app/src/locales/ru/common.json)
- [web-app/src/locales/ru/settings.json](web-app/src/locales/ru/settings.json)
- [web-app/src/locales/vn/chat.json](web-app/src/locales/vn/chat.json)
- [web-app/src/locales/vn/common.json](web-app/src/locales/vn/common.json)
- [web-app/src/locales/vn/settings.json](web-app/src/locales/vn/settings.json)
- [web-app/src/locales/vn/tools.json](web-app/src/locales/vn/tools.json)
- [web-app/src/locales/zh-CN/chat.json](web-app/src/locales/zh-CN/chat.json)
- [web-app/src/locales/zh-CN/common.json](web-app/src/locales/zh-CN/common.json)
- [web-app/src/locales/zh-CN/settings.json](web-app/src/locales/zh-CN/settings.json)
- [web-app/src/locales/zh-CN/tools.json](web-app/src/locales/zh-CN/tools.json)
- [web-app/src/locales/zh-TW/chat.json](web-app/src/locales/zh-TW/chat.json)
- [web-app/src/locales/zh-TW/common.json](web-app/src/locales/zh-TW/common.json)
- [web-app/src/locales/zh-TW/settings.json](web-app/src/locales/zh-TW/settings.json)
- [web-app/src/locales/zh-TW/tools.json](web-app/src/locales/zh-TW/tools.json)
- [web-app/src/types/app.d.ts](web-app/src/types/app.d.ts)

</details>



This section covers the internationalization (i18n) infrastructure within the Jan web application (`web-app`). It details the localization setup, the organization of locale JSON namespaces, the `LanguageSwitcher` container component, and the automated tests used to verify locale key consistency across all supported languages.

---

## 3.6.1 i18n Setup and Architecture

Jan uses a robust internationalization framework to support multi-language local UI rendering across desktop and web deployments. Translation resources are structured hierarchically under the `web-app/src/locales/` directory, segmented by language codes (e.g., `en`, `de-DE`, `id`, `vn`, `pl`, `fr`, `zh-CN`, `zh-TW`, `ja`) and modular JSON namespaces.

The runtime utilizes `i18next` alongside `react-i18next` bindings to load, cache, and interpolate translation strings dynamically. When components mount or language settings change via the Zustand state stores, the i18n instance updates the active locale and triggers re-renders across the React component tree.

```mermaid
graph TD
    "AppInitialization" --> "i18nInstance"
    "i18nInstance" --> "LocaleLoader"
    "LocaleLoader" --> "EnglishBaseFiles"
    "LocaleLoader" --> "TranslatedFiles"
    "ReactComponents" --> "useTranslationHook"
    "useTranslationHook" --> "i18nInstance"

    subgraph "Code Entity Space"
        "AppInitialization"
        "i18nInstance"
        "LocaleLoader"
        "useTranslationHook"
    end

    subgraph "Natural Language Space"
        "EnglishBaseFiles"
        "TranslatedFiles"
    end
```
*Sources: [web-app/src/locales/en/common.json:1-10](), [web-app/src/locales/en/settings.json:1-10]()*

---

## 3.6.2 Locale JSON Namespaces

To maintain maintainability across a large codebase, translations are divided into dedicated JSON namespaces. Each namespace handles a specific functional domain of the application:

1. **`common`**: Global UI strings, buttons (`save`, `cancel`, `delete`), navigation elements, status messages, and modal headers [web-app/src/locales/en/common.json:1-170]().
2. **`settings`**: Configuration panels, update checkers, hardware monitors, shortcut bindings, and interface preferences [web-app/src/locales/en/settings.json:1-136]().
3. **`chat`**: Chat-specific workflows, token counters, prompt placeholders, and conversation controls [web-app/src/locales/de-DE/chat.json:1-10]().
4. **`tools`**: Tool execution states, permission requests, and sandboxing indicators [web-app/src/locales/en/tools.json:1-10]().
5. **`mcp-servers`**: Model Context Protocol server configuration, transport settings, arguments, and environment variables [web-app/src/locales/de-DE/common.json:158-171]().
6. **`providers`**: Local and remote model provider configurations, API keys, and endpoint definitions [web-app/src/locales/en/common.json:28-34]().
7. **`setup`**: First-run onboarding flow, extension loading states, and hardware capability assessments [web-app/src/locales/ja/common.json:154-156]().
8. **`assistants`**: Assistant creation, instruction editing, custom avatars, and parameter presets [web-app/src/locales/en/common.json:9]().

```mermaid
graph TD
    "ReactComponent" -->|"Calls t('common:save')"| "TranslationEngine"
    "TranslationEngine" -->|"Reads Namespace"| "CommonJSON"
    "TranslationEngine" -->|"Reads Namespace"| "SettingsJSON"
    "TranslationEngine" -->|"Reads Namespace"| "ChatJSON"
    
    subgraph "Code Entity Space"
        "ReactComponent"
        "TranslationEngine"
    end

    subgraph "Natural Language Space"
        "CommonJSON"
        "SettingsJSON"
        "ChatJSON"
    end
```
*Sources: [web-app/src/locales/en/common.json:1-170](), [web-app/src/locales/en/settings.json:1-136]()*

---

## 3.6.3 LanguageSwitcher Component

The `LanguageSwitcher` container component provides a UI dropdown or list interface allowing users to seamlessly switch the application language at runtime [web-app/src/containers/LanguageSwitcher.tsx](). 

When a user selects a new locale:
1. The component invokes `i18n.changeLanguage(lng)` [web-app/src/containers/LanguageSwitcher.tsx]().
2. The selected locale code is persisted to local storage or application settings stores (`useAppState`) [web-app/src/types/app.d.ts]().
3. All registered components re-render with the newly active namespace dictionaries.

```mermaid
graph TD
    "LanguageSwitcherUI" -->|"onChange(lng)"| "HandleLanguageChange"
    "HandleLanguageChange" -->|"i18n.changeLanguage"| "I18nextCore"
    "I18nextCore" -->|"Persist Setting"| "LocalStorageStore"
    "I18nextCore" -->|"Trigger Re-render"| "ReactTree"

    subgraph "Code Entity Space"
        "LanguageSwitcherUI"
        "HandleLanguageChange"
        "I18nextCore"
        "LocalStorageStore"
        "ReactTree"
    end
```
*Sources: [web-app/src/containers/LanguageSwitcher.tsx](), [web-app/src/types/app.d.ts]()*

---

## 3.6.4 Locale Key Consistency Tests

To prevent broken translations, missing substitution keys, or divergent structures between the English base (`en`) and localized variants (e.g., `de-DE`, `ja`, `zh-CN`, `pl`, `fr`), Jan incorporates automated consistency checks.

These test suites parse all JSON files across namespaces, verify that every key present in the `en` reference tree exists in all target translation files, and ensure that interpolation variables (such as `{{count}}` or `{{name}}`) match across localizations.

```mermaid
graph TD
    "TestRunner" -->|"Load Base JSON"| "EnglishReference"
    "TestRunner" -->|"Load Target JSON"| "LocalizedFiles"
    "TestRunner" -->|"Compare Key Trees"| "KeyParityCheck"
    "KeyParityCheck" -->|"Assert Missing Keys"| "TestResult"

    subgraph "Code Entity Space"
        "TestRunner"
        "KeyParityCheck"
        "TestResult"
    end

    subgraph "Natural Language Space"
        "EnglishReference"
        "LocalizedFiles"
    end
```
*Sources: [web-app/src/locales/en/common.json:1-10](), [web-app/src/locales/de-DE/common.json:1-10]() *

---

# Page: AI Inference System

# AI Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/browser/extensions/engines/AIEngine.ts](core/src/browser/extensions/engines/AIEngine.ts)
- [extensions/llamacpp-extension/settings.json](extensions/llamacpp-extension/settings.json)
- [extensions/llamacpp-extension/src/index.ts](extensions/llamacpp-extension/src/index.ts)
- [extensions/llamacpp-extension/src/loopback-fetch.ts](extensions/llamacpp-extension/src/loopback-fetch.ts)
- [extensions/llamacpp-extension/src/test/index.test.ts](extensions/llamacpp-extension/src/test/index.test.ts)
- [src-tauri/plugins/tauri-plugin-llamacpp/guest-js/index.ts](src-tauri/plugins/tauri-plugin-llamacpp/guest-js/index.ts)
- [src-tauri/plugins/tauri-plugin-llamacpp/guest-js/types.ts](src-tauri/plugins/tauri-plugin-llamacpp/guest-js/types.ts)
- [src-tauri/plugins/tauri-plugin-llamacpp/permissions/autogenerated/reference.md](src-tauri/plugins/tauri-plugin-llamacpp/permissions/autogenerated/reference.md)
- [src-tauri/plugins/tauri-plugin-llamacpp/permissions/default.toml](src-tauri/plugins/tauri-plugin-llamacpp/permissions/default.toml)
- [src-tauri/plugins/tauri-plugin-llamacpp/permissions/schemas/schema.json](src-tauri/plugins/tauri-plugin-llamacpp/permissions/schemas/schema.json)
- [src-tauri/plugins/tauri-plugin-llamacpp/src/commands.rs](src-tauri/plugins/tauri-plugin-llamacpp/src/commands.rs)
- [src-tauri/plugins/tauri-plugin-llamacpp/src/lib.rs](src-tauri/plugins/tauri-plugin-llamacpp/src/lib.rs)
- [src-tauri/plugins/tauri-plugin-llamacpp/src/state.rs](src-tauri/plugins/tauri-plugin-llamacpp/src/state.rs)
- [web-app/src/containers/ModelSetting.tsx](web-app/src/containers/ModelSetting.tsx)
- [web-app/src/hooks/__tests__/useModelProvider.coverage.test.ts](web-app/src/hooks/__tests__/useModelProvider.coverage.test.ts)
- [web-app/src/hooks/useModelProvider.ts](web-app/src/hooks/useModelProvider.ts)
- [web-app/src/lib/predefined.ts](web-app/src/lib/predefined.ts)
- [web-app/src/services/models/default.ts](web-app/src/services/models/default.ts)
- [web-app/src/services/models/types.ts](web-app/src/services/models/types.ts)

</details>



## Purpose and Scope

The AI Inference System is the core subsystem responsible for executing AI model inference in Jan, supporting both local inference engines (LlamaCPP, MLX) and remote cloud providers (OpenAI, Anthropic, etc.) via a unified abstraction layer. 

This page serves as a high-level overview. For deep technical details, see the child pages:
- **4.1 LlamaCPP Extension**: Deep dive into model loading, session management, GGUF file handling, presets, loopback fetch, and the Tauri plugin supervising the llama worker `[extensions/llamacpp-extension/src/index.ts:1-35]()`.
- **4.2 Model Management**: Explain the model lifecycle from discovery to runtime, including `ModelManager`, model entities, registration, and `ModelSettingParams` vs `ModelRuntimeParams` `[web-app/src/services/models/types.ts:109-200]()`.
- **4.3 Model Providers**: Detail the multi-provider architecture, `ProviderDetail` UI, `ModelFactory` instantiation, API key fallback chains, and per-model settings `[web-app/src/hooks/useModelProvider.ts:1-48]()`.
- **4.4 Hardware Integration**: Explain device detection via `tauri-plugin-hardware`, system monitoring, backend compatibility, and model auto-optimization `[extensions/llamacpp-extension/src/index.ts:101-101]()`.
- **4.5 Backend Management**: Describe LlamaCPP backend version management, native build discovery, CUDA/Vulkan handling, and `jan_llama_shim` `[src-tauri/plugins/tauri-plugin-llamacpp/src/commands.rs:33-51]()`.
- **4.6 MLX Server (Apple Silicon)**: Describe the Swift-based MLX inference server, OpenAI-compatible API, model loading, and integration with `mlx-extension` `[web-app/src/services/models/default.ts:198-211]()`.

---

## Architecture Overview

The inference system bridges frontend state and native runtimes using a provider and engine abstraction pattern. The `EngineManager` maintains registered local engine instances like `llamacpp` and `mlx` `[core/src/browser/extensions/engines/AIEngine.ts:1-3]`, while the `ModelFactory` instantiates chat models for the Vercel AI SDK.

Title: "Inference System Architecture"
```mermaid
graph TB
    subgraph "UI & State"
        ModelSetting["ModelSetting.tsx"]
        useModelProvider["useModelProvider.ts"]
    end
    
    subgraph "Engine Abstraction Layer"
        EngineManager["EngineManager.ts"]
        AIEngine["AIEngine.ts"]
        DefaultModelsService["DefaultModelsService.ts"]
    end
    
    subgraph "Tauri Plugin Layer"
        TauriLlamacpp["tauri-plugin-llamacpp"]
        LlamacppCommands["commands.rs"]
    end
    
    subgraph "Native Runtimes"
        LlamaServer["llama-server / Worker Process"]
    end

    ModelSetting --> useModelProvider
    useModelProvider --> DefaultModelsService
    DefaultModelsService --> EngineManager
    EngineManager --> AIEngine
    AIEngine --> TauriLlamacpp
    TauriLlamacpp --> LlamacppCommands
    LlamacppCommands --> LlamaServer
```

**Sources:**
- [core/src/browser/extensions/engines/AIEngine.ts:1-3]()
- [web-app/src/services/models/default.ts:38-45]()
- [src-tauri/plugins/tauri-plugin-llamacpp/src/commands.rs:33-43]()

---

## Subsystems Overview

### 4.1 LlamaCPP Extension
The LlamaCPP extension manages local GGUF models by interfacing with a supervised in-process worker via `tauri-plugin-llamacpp` `[src-tauri/plugins/tauri-plugin-llamacpp/guest-js/index.ts:99-111]()`. It handles preset generation (`router.preset.ini`), slot session management, thread cache budgeting `[extensions/llamacpp-extension/src/test/index.test.ts:112-146]()`, and loopback HTTP transport requests. For details, see [LlamaCPP Extension](#4.1).

**Sources:**
- [extensions/llamacpp-extension/src/index.ts:9-100]()
- [src-tauri/plugins/tauri-plugin-llamacpp/guest-js/index.ts:99-111]()

### 4.2 Model Management
Model Management oversees the complete lifecycle of a model from catalog discovery and HuggingFace importing to runtime instantiation and deletion `[web-app/src/services/models/types.ts:109-200]()`. It distinguishes between persistent static properties (`ModelConfig`) and dynamic runtime knobs (`LlamacppConfig`) `[src-tauri/plugins/tauri-plugin-llamacpp/guest-js/types.ts:84-155]()`. For details, see [Model Management](#4.2).

**Sources:**
- [web-app/src/services/models/types.ts:109-200]()
- [src-tauri/plugins/tauri-plugin-llamacpp/guest-js/types.ts:84-155]()

### 4.3 Model Providers
Jan implements a multi-provider architecture supporting local engines and cloud services (OpenAI, Anthropic, Gemini) `[web-app/src/hooks/useModelProvider.ts:31-48]()`. Secrets such as API keys are isolated in the OS keyring using `stripProviderSecrets()`, while user-configurable parameters are managed per-model and per-provider `[web-app/src/hooks/useModelProvider.ts:13-29]()`. For details, see [Model Providers](#4.3).

**Sources:**
- [web-app/src/hooks/useModelProvider.ts:1-48]()

### 4.4 Hardware Integration
The hardware integration layer detects available system resources (CPU, GPU acceleration, VRAM) via `tauri-plugin-hardware-api` `[extensions/llamacpp-extension/src/index.ts:101-101]()`. It evaluates backend compatibility and runs model auto-optimization ("Fit") to calculate optimal context sizes and layer offloading `[extensions/llamacpp-extension/settings.json:39-70]()`. For details, see [Hardware Integration](#4.4).

**Sources:**
- [extensions/llamacpp-extension/src/index.ts:98-102]()
- [extensions/llamacpp-extension/settings.json:39-70]()

### 4.5 Backend Management
Backend management handles the discovery, download, and execution of engine binaries and platform-specific native libraries (CUDA, Vulkan, CPU) `[src-tauri/plugins/tauri-plugin-llamacpp/src/commands.rs:33-51]()`. It monitors worker health, tracks exit codes, and provides shim interfaces `[src-tauri/plugins/tauri-plugin-llamacpp/src/commands.rs:118-124]()`. For details, see [Backend Management](#4.5).

**Sources:**
- [src-tauri/plugins/tauri-plugin-llamacpp/src/commands.rs:33-168]()

### 4.6 MLX Server (Apple Silicon)
Tailored for Apple Silicon, the MLX integration provides an optimized Swift-based inference server adhering to an OpenAI-compatible API `[web-app/src/services/models/default.ts:198-211]()`. It handles native Metal acceleration, safetensors model loading, and streaming response delivery `[web-app/src/services/models/default.ts:191-211]()`. For details, see [MLX Server (Apple Silicon)](#4.6).

**Sources:**
- [web-app/src/services/models/default.ts:191-211]()

---

# Page: LlamaCPP Extension

# LlamaCPP Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/browser/extensions/engines/AIEngine.ts](core/src/browser/extensions/engines/AIEngine.ts)
- [extensions/llamacpp-extension/settings.json](extensions/llamacpp-extension/settings.json)
- [extensions/llamacpp-extension/src/index.ts](extensions/llamacpp-extension/src/index.ts)
- [extensions/llamacpp-extension/src/loopback-fetch.ts](extensions/llamacpp-extension/src/loopback-fetch.ts)
- [extensions/llamacpp-extension/src/preset.test.ts](extensions/llamacpp-extension/src/preset.test.ts)
- [extensions/llamacpp-extension/src/preset.ts](extensions/llamacpp-extension/src/preset.ts)
- [extensions/llamacpp-extension/src/test/index.test.ts](extensions/llamacpp-extension/src/test/index.test.ts)
- [src-tauri/plugins/tauri-plugin-llamacpp/guest-js/index.ts](src-tauri/plugins/tauri-plugin-llamacpp/guest-js/index.ts)
- [src-tauri/plugins/tauri-plugin-llamacpp/guest-js/types.ts](src-tauri/plugins/tauri-plugin-llamacpp/guest-js/types.ts)
- [src-tauri/plugins/tauri-plugin-llamacpp/permissions/autogenerated/reference.md](src-tauri/plugins/tauri-plugin-llamacpp/permissions/autogenerated/reference.md)
- [src-tauri/plugins/tauri-plugin-llamacpp/permissions/default.toml](src-tauri/plugins/tauri-plugin-llamacpp/permissions/default.toml)
- [src-tauri/plugins/tauri-plugin-llamacpp/permissions/schemas/schema.json](src-tauri/plugins/tauri-plugin-llamacpp/permissions/schemas/schema.json)
- [src-tauri/plugins/tauri-plugin-llamacpp/src/bin/jan-llama-worker.rs](src-tauri/plugins/tauri-plugin-llamacpp/src/bin/jan-llama-worker.rs)
- [src-tauri/plugins/tauri-plugin-llamacpp/src/commands.rs](src-tauri/plugins/tauri-plugin-llamacpp/src/commands.rs)
- [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/worker.rs](src-tauri/plugins/tauri-plugin-llamacpp/src/engine/worker.rs)
- [src-tauri/plugins/tauri-plugin-llamacpp/src/error.rs](src-tauri/plugins/tauri-plugin-llamacpp/src/error.rs)
- [src-tauri/plugins/tauri-plugin-llamacpp/src/lib.rs](src-tauri/plugins/tauri-plugin-llamacpp/src/lib.rs)
- [src-tauri/plugins/tauri-plugin-llamacpp/src/state.rs](src-tauri/plugins/tauri-plugin-llamacpp/src/state.rs)
- [web-app/src/containers/ModelSetting.tsx](web-app/src/containers/ModelSetting.tsx)
- [web-app/src/hooks/__tests__/useModelProvider.coverage.test.ts](web-app/src/hooks/__tests__/useModelProvider.coverage.test.ts)
- [web-app/src/hooks/useModelProvider.ts](web-app/src/hooks/useModelProvider.ts)
- [web-app/src/lib/__tests__/engineError.test.ts](web-app/src/lib/__tests__/engineError.test.ts)
- [web-app/src/lib/engineError.ts](web-app/src/lib/engineError.ts)
- [web-app/src/lib/predefined.ts](web-app/src/lib/predefined.ts)
- [web-app/src/locales/__tests__/localeKeys.test.ts](web-app/src/locales/__tests__/localeKeys.test.ts)
- [web-app/src/locales/en/model-errors.json](web-app/src/locales/en/model-errors.json)
- [web-app/src/services/models/default.ts](web-app/src/services/models/default.ts)
- [web-app/src/services/models/types.ts](web-app/src/services/models/types.ts)
- [web-app/src/utils/__tests__/error.test.ts](web-app/src/utils/__tests__/error.test.ts)
- [web-app/src/utils/error.ts](web-app/src/utils/error.ts)

</details>



## Purpose and Scope

The LlamaCPP Extension (`llamacpp_extension` in `extensions/llamacpp-extension/src/index.ts` [extensions/llamacpp-extension/src/index.ts:1-]()) provides local AI model inference capabilities using the llama.cpp inference engine. It manages the complete lifecycle of local model execution: backend selection and installation, model loading/unload, subprocess supervision, hardware optimization, GGUF file handling, preset generation, and loopback fetch communication through the Tauri plugin (`tauri-plugin-llamacpp`).

For broader extension architecture, see [Extension System (3.3)](). For model entity management, see [Model Management (4.2)]().

---

## Architecture & Code Entity Mapping

The LlamaCPP Extension bridges the TypeScript frontend core engine interface (`AIEngine`) to the Rust Tauri plugin (`tauri-plugin-llamacpp`) and isolated background worker (`jan-llama-worker`).

Title: LlamaCPP Architecture to Code Entity Mapping

```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Space"]
        UI["Chat UI / Settings Sheet"]
        ModelSvc["Model Service Layer"]
        EngineExt["LlamaCPP Extension"]
        TauriPlugin["LlamaCPP Tauri Plugin"]
        WorkerProc["LLaMA Worker Process"]
    end

    subgraph CodeSpace["Code Entity Space"]
        ModelSetting["ModelSetting.tsx<br/>web-app/src/containers/ModelSetting.tsx"]
        DefaultModelSvc["DefaultModelsService<br/>web-app/src/services/models/default.ts"]
        LlamaExt["llamacpp_extension<br/>extensions/llamacpp-extension/src/index.ts"]
        PluginCommands["commands.rs<br/>src-tauri/plugins/tauri-plugin-llamacpp/src/commands.rs"]
        WorkerBin["jan-llama-worker.rs<br/>src-tauri/plugins/tauri-plugin-llamacpp/src/bin/jan-llama-worker.rs"]
    end

    UI --> ModelSetting
    ModelSvc --> DefaultModelSvc
    EngineExt --> LlamaExt
    TauriPlugin --> PluginCommands
    WorkerProc --> WorkerBin

    ModelSetting --> DefaultModelSvc
    DefaultModelSvc --> LlamaExt
    LlamaExt --> PluginCommands
    PluginCommands --> WorkerBin
```

**Sources**: [extensions/llamacpp-extension/src/index.ts:1-35](), [web-app/src/containers/ModelSetting.tsx:31-60](), [web-app/src/services/models/default.ts:38-58](), [src-tauri/plugins/tauri-plugin-llamacpp/src/commands.rs:33-44]()

---

## Backend Management and Binary Discovery

The extension automatically selects and manages backend binaries via helper functions in `extensions/llamacpp-extension/src/backend.ts` and Tauri backend APIs. It inspects OS architecture, CUDA toolkits, and Vulkan availability.

Backends are stored under `<janDataFolder>/llamacpp/backends/<version>/<backend_type>` [extensions/llamacpp-extension/src/backend.ts:33-34](). Migration helpers reconcile legacy directory structures and clean up old binaries.

Sources: [extensions/llamacpp-extension/src/backend.ts:21-75](), [extensions/llamacpp-extension/src/index.ts:67-90]()

---

## Model Loading and Lifecycle

Title: Model Loading Sequence and Code Entities

```mermaid
sequenceDiagram
    participant UI as "ModelSetting.tsx<br/>web-app/src/containers/ModelSetting.tsx"
    participant Svc as "DefaultModelsService<br/>web-app/src/services/models/default.ts"
    participant Ext as "llamacpp_extension<br/>extensions/llamacpp-extension/src/index.ts"
    participant Plugin as "guest-js/index.ts<br/>loadLlamaModel()"
    participant RustCmd as "commands.rs<br/>load_llama_model()"
    participant Worker as "jan-llama-worker.rs<br/>Worker Process"

    UI->>Svc: startModel(provider, model)
    Svc->>Ext: load(modelId, settings)
    Ext->>Plugin: loadLlamaModel(modelId, isEmbedding)
    Plugin->>RustCmd: invoke('plugin:llamacpp|load_llama_model')
    RustCmd->>Worker: spawn jan-llama-worker with router preset
    Worker-->>RustCmd: Handshake { port, pid, models }
    RustCmd-->>Plugin: SessionInfo { pid, port, api_key }
    Plugin-->>Ext: SessionInfo
    Ext-->>Svc: SessionInfo
    Svc-->>UI: Session Ready
```

Model loading invokes `loadLlamaModel` [src-tauri/plugins/tauri-plugin-llamacpp/guest-js/index.ts:123-131]() which coordinates with Rust commands in `src-tauri/plugins/tauri-plugin-llamacpp/src/commands.rs` [src-tauri/plugins/tauri-plugin-llamacpp/src/commands.rs:33-44]() to spawn or configure the worker.

Sources: [web-app/src/containers/ModelSetting.tsx:170-186](), [web-app/src/services/models/default.ts:147-152](), [extensions/llamacpp-extension/src/index.ts:72-100](), [src-tauri/plugins/tauri-plugin-llamacpp/guest-js/index.ts:123-145](), [src-tauri/plugins/tauri-plugin-llamacpp/src/commands.rs:33-52]()

---

## Preset Generation and GGUF File Handling

The extension builds configuration presets via `generatePreset` in `extensions/llamacpp-extension/src/preset.ts` [extensions/llamacpp-extension/src/preset.ts:176-184](). It scans per-model `model.yml` files and writes `router.preset.ini` [extensions/llamacpp-extension/src/preset.ts:2-10]() with engine-wide defaults (`[*]`) and per-model overrides (`[<modelId>]`).

| Setting Key | INI Key | Role |
| :--- | :--- | :--- |
| `n_gpu_layers` | `n-gpu-layers` | Number of layers to offload to GPU hardware [extensions/llamacpp-extension/src/preset.ts:26-27]() |
| `ctx_size` | `ctx-size` | Context window size in tokens [extensions/llamacpp-extension/src/preset.ts:25-26]() |
| `flash_attn` | `flash-attn` | Flash attention optimization toggle [extensions/llamacpp-extension/src/preset.ts:27-28]() |
| `parallel` | `parallel` | Parallel sequence slots [extensions/llamacpp-extension/src/preset.ts:30-31]() |
| `cache_type_k` / `cache_type_v` | `cache-type-k` / `cache-type-v` | KV cache quantization types [extensions/llamacpp-extension/src/preset.ts:28-29]() |

GGUF file metadata parsing (`readGgufMetadata` in `src-tauri/plugins/tauri-plugin-llamacpp/guest-js/index.ts` [src-tauri/plugins/tauri-plugin-llamacpp/guest-js/index.ts:211-213]()) inspects tensors, architecture tags, Multi-Token Prediction (MTP) layers [extensions/llamacpp-extension/src/util.ts:44-45](), and expert counts [extensions/llamacpp-extension/src/util.ts:45-46]() to automatically configure execution parameters.

Sources: [extensions/llamacpp-extension/src/preset.ts:1-184](), [extensions/llamacpp-extension/src/util.ts:41-52](), [src-tauri/plugins/tauri-plugin-llamacpp/guest-js/index.ts:211-213]()

---

## Session Management and Loopback Fetch

Inference requests are routed through `loopbackFetch` [extensions/llamacpp-extension/src/loopback-fetch.ts:1-()]() which targets the local `llama-server` instance. Sessions are tracked via `SessionInfo` structs containing process IDs, ports, and API keys (`pluginFindSessionByModel`, `pluginEnsureSessionReady` in `src-tauri/plugins/tauri-plugin-llamacpp/guest-js/index.ts` [src-tauri/plugins/tauri-plugin-llamacpp/guest-js/index.ts:137-145]()).

Thread slot state persistence uses `threadCacheDir` [extensions/llamacpp-extension/src/preset.ts:80-84]() to maintain KV cache files across boots when `persist_thread_cache` is enabled.

Sources: [extensions/llamacpp-extension/src/loopback-fetch.ts:1-()](), [extensions/llamacpp-extension/src/preset.ts:80-84](), [src-tauri/plugins/tauri-plugin-llamacpp/guest-js/index.ts:137-145]()

---

## Tauri Plugin and Worker Supervision

The Rust backend plugin (`src-tauri/plugins/tauri-plugin-llamacpp/src/engine/worker.rs`) supervises the `jan-llama-worker` process [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/worker.rs:1-11](). Because `GGML_ASSERT` calls `abort()` unconditionally, running the inference engine in a separate child process ensures that VRAM Out-Of-Memory (OOM) errors or Vulkan/Metal device loss crashes only terminate the worker sidecar rather than taking down the entire desktop application [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/worker.rs:3-8]().

The worker prints a structured handshake on stdout (`Handshake` struct in `src-tauri/plugins/tauri-plugin-llamacpp/src/engine/worker.rs` [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/worker.rs:35-48]()) providing port, pid, and active models. Runtime faults such as OOM or backend errors are classified via `classify_fault` [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/worker.rs:116-125]() and emitted as app events (`llamacpp-router-oom`, `llamacpp-router-backend-error` [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/worker.rs:107-113]()).

Sources: [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/worker.rs:1-173](), [src-tauri/plugins/tauri-plugin-llamacpp/src/commands.rs:77-168]()

---

## Settings Persistence and Live Reload

Model configuration changes made via the settings sheet (`web-app/src/containers/ModelSetting.tsx` [web-app/src/containers/ModelSetting.tsx:31-37]()) are debounced and persisted via `updateModelSettings` [web-app/src/containers/ModelSetting.tsx:71-121](). When properties affecting runtime behavior (`PRESET_AFFECTING_KEYS` in `extensions/llamacpp-extension/src/index.ts` [extensions/llamacpp-extension/src/index.ts:116-160]()) are modified, the extension triggers `reloadEngineModels` [extensions/llamacpp-extension/src/index.ts:86-86]() to update the router configuration without requiring a full application restart.

Sources: [web-app/src/containers/ModelSetting.tsx:61-127](), [extensions/llamacpp-extension/src/index.ts:116-160](), [src-tauri/plugins/tauri-plugin-llamacpp/guest-js/index.ts:180-190]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/browser/extension.ts](core/src/browser/extension.ts)
- [core/src/browser/models/index.ts](core/src/browser/models/index.ts)
- [core/src/browser/models/manager.test.ts](core/src/browser/models/manager.test.ts)
- [core/src/browser/models/utils.test.ts](core/src/browser/models/utils.test.ts)
- [core/src/browser/models/utils.ts](core/src/browser/models/utils.ts)
- [core/src/types/model/modelEntity.ts](core/src/types/model/modelEntity.ts)
- [core/src/types/setting/settingComponent.ts](core/src/types/setting/settingComponent.ts)
- [web-app/src/containers/Capabilities.tsx](web-app/src/containers/Capabilities.tsx)
- [web-app/src/containers/ModelCombobox.tsx](web-app/src/containers/ModelCombobox.tsx)
- [web-app/src/containers/__tests__/Capabilities.test.tsx](web-app/src/containers/__tests__/Capabilities.test.tsx)
- [web-app/src/containers/__tests__/DropdownModelProvider.displayName.test.tsx](web-app/src/containers/__tests__/DropdownModelProvider.displayName.test.tsx)
- [web-app/src/containers/__tests__/EditModel.test.tsx](web-app/src/containers/__tests__/EditModel.test.tsx)
- [web-app/src/containers/__tests__/ModelCombobox.test.tsx](web-app/src/containers/__tests__/ModelCombobox.test.tsx)
- [web-app/src/containers/dialogs/AddModel.tsx](web-app/src/containers/dialogs/AddModel.tsx)
- [web-app/src/containers/dialogs/EditModel.tsx](web-app/src/containers/dialogs/EditModel.tsx)
- [web-app/src/containers/dynamicControllerSetting/DropdownControl.tsx](web-app/src/containers/dynamicControllerSetting/DropdownControl.tsx)
- [web-app/src/containers/dynamicControllerSetting/index.tsx](web-app/src/containers/dynamicControllerSetting/index.tsx)
- [web-app/src/hooks/__tests__/useModelProvider.test.ts](web-app/src/hooks/__tests__/useModelProvider.test.ts)
- [web-app/src/hooks/__tests__/useProviderModels.test.ts](web-app/src/hooks/__tests__/useProviderModels.test.ts)
- [web-app/src/hooks/useProviderModels.ts](web-app/src/hooks/useProviderModels.ts)
- [web-app/src/lib/__tests__/completion.test.ts](web-app/src/lib/__tests__/completion.test.ts)
- [web-app/src/lib/platform/const.ts](web-app/src/lib/platform/const.ts)
- [web-app/src/lib/platform/types.ts](web-app/src/lib/platform/types.ts)
- [web-app/src/test/setup.ts](web-app/src/test/setup.ts)
- [web-app/src/types/models.ts](web-app/src/types/models.ts)

</details>



## Purpose and Scope

This document explains the model lifecycle in Jan from discovery to runtime execution, focusing on:
- **Model Entity Types**: Core type definitions including the critical separation of `ModelSettingParams` (load-time) vs `ModelRuntimeParams` (inference-time) defined in `core/src/types/model/modelEntity.ts` [core/src/types/model/modelEntity.ts:1-159]().
- **Model Registration**: How models are added to providers and managed via `ModelManager` and extension registration hooks in `core/src/browser/extension.ts` [core/src/browser/extension.ts:104-108]().
- **Model Parameters**: The architectural distinction between parameters that require a model restart vs. those that can be changed per request.
- **Model Normalization**: Validation and transformation via `extractInferenceParams` and `extractModelLoadParams` in `core/src/browser/models/utils.ts` [core/src/browser/models/utils.ts:77-182]().

The parameter separation is fundamental to Jan's architecture, enabling models to stay loaded while different threads adjust inference parameters dynamically.

---

## Model Management Architecture

The model management system operates across multiple layers, from engine-specific implementations to high-level provider state management.

### System Architecture Diagram (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph "UI_Layer[\"UI Layer\"]"
        ModelCombobox["ModelCombobox<br/>web-app/src/containers/ModelCombobox.tsx"]
        DialogEditModel["DialogEditModel<br/>web-app/src/containers/dialogs/EditModel.tsx"]
        DialogAddModel["DialogAddModel<br/>web-app/src/containers/dialogs/AddModel.tsx"]
        useModelProvider["useModelProvider Store<br/>web-app/src/hooks/useModelProvider.ts"]
    end
    
    subgraph "Logic_Layer[\"Logic Layer\"]"
        ModelUtils["core/src/browser/models/utils.ts<br/>extractInferenceParams / extractModelLoadParams"]
        ModelManager["core/src/browser/models (ModelManager)<br/>register()"]
    end
    
    subgraph "State_Layer[\"Data Entity Space\"]"
        ModelEntity["core/src/types/model/modelEntity.ts<br/>Model / ModelSettingParams / ModelRuntimeParams"]
    end
    
    ModelCombobox --> useModelProvider
    DialogEditModel --> useModelProvider
    DialogAddModel --> useModelProvider
    useModelProvider --> ModelUtils
    ModelUtils --> ModelEntity
    BaseExtension["core/src/browser/extension.ts<br/>BaseExtension.registerModels"] --> ModelManager
    ModelManager --> ModelEntity
    
    note1["Separation of concerns:<br/>ModelSettingParams = load-time<br/>ModelRuntimeParams = inference-time"]
    ModelEntity -.-> note1
```
**Sources:**
- [core/src/types/model/modelEntity.ts:1-159]()
- [core/src/browser/models/utils.ts:1-182]()
- [core/src/browser/extension.ts:104-108]()
- [web-app/src/containers/dialogs/EditModel.tsx:33-162]()
- [web-app/src/containers/dialogs/AddModel.tsx:26-68]()

---

## Model Entity Types

Jan defines several core types that represent models at different levels of abstraction. Understanding the distinction between `ModelSettingParams` and `ModelRuntimeParams` is critical.

### Type Hierarchy

| Type | Purpose | Defined In |
|------|---------|------------|
| `Model` | Complete model definition with metadata, sources, and settings | [core/src/types/model/modelEntity.ts:22-87]() |
| `ModelSettingParams` | Load-time configuration (e.g., context length, GPU layers) | [core/src/types/model/modelEntity.ts:103-132]() |
| `ModelRuntimeParams` | Inference-time parameters (e.g., temperature, max tokens) | [core/src/types/model/modelEntity.ts:137-149]() |
| `ModelMetadata` | Metadata such as author, size, and default context length | [core/src/types/model/modelEntity.ts:90-98]() |
| `ModelInfo` | A subset of model data stored in thread messages | [core/src/types/model/modelEntity.ts:5-10]() |

**Sources:**
- [core/src/types/model/modelEntity.ts:1-159]()

### Model Parameters and Settings Separation

Jan explicitly separates parameters into two categories to optimize model performance and user experience.

#### ModelSettingParams (Load-time)
These parameters are used when the model is first initialized or "started" in the engine. Changing these usually requires a model restart.
- `ctx_len`: The context length (e.g., 4096, 8192) [core/src/types/model/modelEntity.ts:104]()
- `ngl`: Number of GPU layers to offload [core/src/types/model/modelEntity.ts:105]()
- `cpu_threads`: Number of CPU threads to use [core/src/types/model/modelEntity.ts:108]()
- `prompt_template`: The template used to format messages for the model [core/src/types/model/modelEntity.ts:109]()

#### ModelRuntimeParams (Inference-time)
These parameters are passed during the chat completion call and do not require reloading the model.
- `temperature`: Controls randomness [core/src/types/model/modelEntity.ts:138]()
- `top_p`: Nucleus sampling [core/src/types/model/modelEntity.ts:142]()
- `max_tokens`: Limits the response length [core/src/types/model/modelEntity.ts:144]()
- `stop`: Array of stop sequences [core/src/types/model/modelEntity.ts:145]()

**Sources:**
- [core/src/types/model/modelEntity.ts:103-149]()
- [core/src/browser/models/utils.ts:77-182]()

---

## Model Registration and Management

Models are managed through the `ModelManager` singleton instance in extensions [core/src/browser/extension.ts:104-108]() and the `useModelProvider` store in the UI layer.

### Registration and Edit Flow (Code Entity Execution)

```mermaid
sequenceDiagram
    participant UI as "DialogEditModel<br/>web-app/src/containers/dialogs/EditModel.tsx"
    participant Store as "useModelProvider<br/>web-app/src/hooks/useModelProvider.ts"
    participant Utils as "core/src/browser/models/utils.ts"
    participant Mgr as "ModelManager<br/>core/src/browser/extension.ts"
    
    UI->>UI: User edits displayName or capabilities
    UI->>Store: updateProvider(providerId, updatedModels)
    Note over Store: Merges with existing provider state
    Store->>Utils: normalizeValue(key, value)
    Utils-->>Store: Validated/Transformed value
    Store->>Mgr: ModelManager.instance().register(model)
    Note over Store: Persists to LocalStorage
```
**Sources:**
- [core/src/browser/extension.ts:104-108]()
- [core/src/browser/models/utils.ts:43-72]()
- [web-app/src/containers/dialogs/EditModel.tsx:116-162]()
- [web-app/src/containers/dialogs/AddModel.tsx:39-68]()

**Key Management Functions:**
- **Discovery**: `useProviderModels` hook fetches available models from the provider's `/models` endpoint [web-app/src/hooks/useProviderModels.ts:14-93](). It implements a 5-minute cache duration [web-app/src/hooks/useProviderModels.ts:12]().
- **Registration**: `DialogAddModel` creates a new `Model` object and updates the provider state [web-app/src/containers/dialogs/AddModel.tsx:49-63](). Extensions use `BaseExtension.registerModels()` to push models into `ModelManager` [core/src/browser/extension.ts:104-108]().
- **Customization**: `DialogEditModel` allows users to override the `displayName` and toggle `capabilities` like `vision`, `tools`, `audio`, or `video` [web-app/src/containers/dialogs/EditModel.tsx:125-136]().
- **UI Components**: The `Capabilities` component renders icons for model features like `embeddings`, `web_search`, and `reasoning` [web-app/src/containers/Capabilities.tsx:21-82]().

**Sources:**
- [web-app/src/containers/dialogs/AddModel.tsx:39-68]()
- [web-app/src/containers/dialogs/EditModel.tsx:116-162]()
- [web-app/src/hooks/useProviderModels.ts:14-93]()
- [web-app/src/containers/Capabilities.tsx:21-82]()
- [core/src/browser/extension.ts:104-108]()

---

## Normalization and Parameter Extraction

Jan uses utility functions defined in `core/src/browser/models/utils.ts` to ensure that raw input from the UI is correctly typed and separated before being sent to an inference engine.

### Extraction Logic
- **`extractInferenceParams`**: Filters a flat object of parameters to only include those defined in `ModelRuntimeParams` [core/src/browser/models/utils.ts:77-118]().
- **`extractModelLoadParams`**: Filters a flat object to only include those defined in `ModelSettingParams` [core/src/browser/models/utils.ts:125-182]().

### Validation and Normalization
- **Normalization**: Values like `temperature` or `top_p` are converted to floats, while `ctx_len` or `cpu_threads` are converted to integers using `Math.floor` via `normalizeValue` [core/src/browser/models/utils.ts:43-72]().
- **Validation**: The `validationRules` object defines constraints for each parameter (e.g., `temperature` must be between 0 and 2) [core/src/browser/models/utils.ts:8-34]().

**Sources:**
- [core/src/browser/models/utils.ts:8-182]()

---

## State Persistence and Migration

The `useModelProvider` store handles the persistence of model settings and ensures user customizations are preserved during updates.

- **Persistence**: Provider configurations and model settings are stored in `jan-model-provider` in LocalStorage [web-app/src/hooks/__tests__/useModelProvider.test.ts:15-19]().
- **Merging**: When providers are refreshed (e.g., via server sync), the system preserves user-customized `displayName` and `_userConfiguredCapabilities` while picking up new engine-level capabilities [web-app/src/hooks/__tests__/useModelProvider.test.ts:79-182]().
- **Platform Features**: Model management features like the `MODEL_HUB` or `LOCAL_INFERENCE` are conditionally enabled based on the platform (Tauri vs. Mobile/Web) [web-app/src/lib/platform/const.ts:13-75]().

**Sources:**
- [web-app/src/hooks/__tests__/useModelProvider.test.ts:79-182]()
- [web-app/src/lib/platform/const.ts:13-75]()

---

# Page: Model Providers

# Model Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/pages/docs/desktop/local-engine/llama-cpp.mdx](docs/src/pages/docs/desktop/local-engine/llama-cpp.mdx)
- [docs/src/pages/docs/desktop/remote-models/custom-endpoint.mdx](docs/src/pages/docs/desktop/remote-models/custom-endpoint.mdx)
- [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/watcher.rs](src-tauri/plugins/tauri-plugin-llamacpp/src/engine/watcher.rs)
- [web-app/public/images/model-provider/nvidia.svg](web-app/public/images/model-provider/nvidia.svg)
- [web-app/src/constants/__tests__/slots.test.ts](web-app/src/constants/__tests__/slots.test.ts)
- [web-app/src/constants/models.ts](web-app/src/constants/models.ts)
- [web-app/src/constants/providers.ts](web-app/src/constants/providers.ts)
- [web-app/src/containers/DownloadManegement.tsx](web-app/src/containers/DownloadManegement.tsx)
- [web-app/src/containers/DropdownModelProvider.tsx](web-app/src/containers/DropdownModelProvider.tsx)
- [web-app/src/containers/LlamacppEngineInfo.tsx](web-app/src/containers/LlamacppEngineInfo.tsx)
- [web-app/src/containers/SetupScreen.tsx](web-app/src/containers/SetupScreen.tsx)
- [web-app/src/containers/ThreadList.tsx](web-app/src/containers/ThreadList.tsx)
- [web-app/src/containers/__tests__/LlamacppEngineInfo.test.tsx](web-app/src/containers/__tests__/LlamacppEngineInfo.test.tsx)
- [web-app/src/hooks/__tests__/useThreads.test.ts](web-app/src/hooks/__tests__/useThreads.test.ts)
- [web-app/src/hooks/useDownloadStore.ts](web-app/src/hooks/useDownloadStore.ts)
- [web-app/src/hooks/useThreads.ts](web-app/src/hooks/useThreads.ts)
- [web-app/src/lib/__tests__/custom-chat-transport-tool-freeze.test.ts](web-app/src/lib/__tests__/custom-chat-transport-tool-freeze.test.ts)
- [web-app/src/lib/__tests__/model-factory.coverage.test.ts](web-app/src/lib/__tests__/model-factory.coverage.test.ts)
- [web-app/src/lib/__tests__/model-factory.deep.test.ts](web-app/src/lib/__tests__/model-factory.deep.test.ts)
- [web-app/src/lib/__tests__/model-factory.gemini-regression.test.ts](web-app/src/lib/__tests__/model-factory.gemini-regression.test.ts)
- [web-app/src/lib/__tests__/model-factory.test.ts](web-app/src/lib/__tests__/model-factory.test.ts)
- [web-app/src/lib/__tests__/reasoningProviderOptions.test.ts](web-app/src/lib/__tests__/reasoningProviderOptions.test.ts)
- [web-app/src/lib/__tests__/thread-title-summarizer.test.ts](web-app/src/lib/__tests__/thread-title-summarizer.test.ts)
- [web-app/src/lib/model-factory.ts](web-app/src/lib/model-factory.ts)
- [web-app/src/lib/reasoningProviderOptions.ts](web-app/src/lib/reasoningProviderOptions.ts)
- [web-app/src/locales/de-DE/providers.json](web-app/src/locales/de-DE/providers.json)
- [web-app/src/locales/en/providers.json](web-app/src/locales/en/providers.json)
- [web-app/src/locales/en/setup.json](web-app/src/locales/en/setup.json)
- [web-app/src/locales/id/providers.json](web-app/src/locales/id/providers.json)
- [web-app/src/locales/pl/providers.json](web-app/src/locales/pl/providers.json)
- [web-app/src/locales/vn/providers.json](web-app/src/locales/vn/providers.json)
- [web-app/src/locales/zh-CN/providers.json](web-app/src/locales/zh-CN/providers.json)
- [web-app/src/locales/zh-TW/providers.json](web-app/src/locales/zh-TW/providers.json)
- [web-app/src/routes/index.tsx](web-app/src/routes/index.tsx)
- [web-app/src/routes/settings/providers/$providerName.tsx](web-app/src/routes/settings/providers/$providerName.tsx)

</details>



## Purpose and Scope

Model Providers are the abstraction layer in Jan that enables support for multiple AI service backends, both local and remote. A provider encapsulates the configuration, authentication, and model catalog for a specific AI service (e.g., OpenAI, Anthropic, local Llama.cpp inference). This document details the multi-provider architecture, the `ProviderDetail` UI, `ModelFactory` for Vercel AI SDK instantiation, API key fallback chains, reasoning provider options, and per-provider/per-model settings management.

For information about the actual model inference execution, see [Llamacpp Extension](4.1). For model lifecycle management such as downloads and imports, see [Model Management](4.2).

---

## Provider System Architecture

The provider system consists of several layers that bridge user interface components, state management stores, and inference factories to abstract different AI service backends.

```mermaid
graph TB
    subgraph "UI Layer [web-app/src/routes/settings/providers/]"
        ProviderDetail["ProviderDetail<br/>$providerName.tsx"]
        ModelSettingUI["ModelSetting<br/>ModelSetting.tsx"]
        DropdownModel["DropdownModelProvider<br/>DropdownModelProvider.tsx"]
    end
    
    subgraph "State & Services [web-app/src/hooks/ & services/]"
        useModelProvider["useModelProvider()<br/>useModelProvider.ts"]
        useServiceHub["useServiceHub()<br/>useServiceHub.ts"]
        TauriProviders["TauriProvidersService<br/>tauri.ts"]
    end
    
    subgraph "Inference Factory [web-app/src/lib/]"
        ModelFactory["ModelFactory.createModel()<br/>model-factory.ts"]
        VercelAISDK["Vercel AI SDK<br/>LanguageModel Interface"]
    end
    
    subgraph "Backends & APIs"
        EngineManager["EngineManager<br/>@janhq/core"]
        RemoteAPIs["Remote Provider APIs<br/>OpenAI, Anthropic, etc."]
    end
    
    ProviderDetail --> useModelProvider
    DropdownModel --> useModelProvider
    useModelProvider --> useServiceHub
    useServiceHub --> TauriProviders
    TauriProviders --> EngineManager
    
    DropdownModel --> ModelFactory
    ModelFactory --> VercelAISDK
    VercelAISDK --> RemoteAPIs
    VercelAISDK --> EngineManager
```

**Sources:**
- [web-app/src/routes/settings/providers/$providerName.tsx:57-65]()
- [web-app/src/hooks/useModelProvider.ts:26-32]()
- [web-app/src/lib/model-factory.ts:4-26]()
- [web-app/src/containers/ModelSetting.tsx:25-32]()

---

## ProviderDetail UI (`$providerName.tsx`)

The `ProviderDetail` component (`web-app/src/routes/settings/providers/$providerName.tsx`) manages the configuration and state for a selected provider. 

### Key Responsibilities
- **API Key Management**: Exposes inputs for primary keys and advanced fallback keys. It integrates with `providerRemoteApiKeyChain` to resolve keys during remote model catalog refreshes [web-app/src/routes/settings/providers/$providerName.tsx:43-51]().
- **Model Categorization**: Separates models into chat models and embedding models (specifically checking `.embedding === true` for `llamacpp` providers) [web-app/src/routes/settings/providers/$providerName.tsx:95-108]().
- **Default Embedding Assignment**: Automatically assigns or clears default embedding models when available embedding models change [web-app/src/routes/settings/providers/$providerName.tsx:117-148]().
- **Model Imports & Actions**: Provides triggers for importing GGUF models (`ImportLlamacppModelDialog`, `ImportMlxModelDialog`), editing model capabilities (`DialogEditModel`), and deleting models [web-app/src/routes/settings/providers/$providerName.tsx:12-21]().

**Sources:**
- [web-app/src/routes/settings/providers/$providerName.tsx:12-51]()
- [web-app/src/routes/settings/providers/$providerName.tsx:95-148]()

---

## ModelFactory for Instantiation (`model-factory.ts`)

The `ModelFactory` (`web-app/src/lib/model-factory.ts`) provides a unified interface (`createModel`) for initializing language models from various providers, returning a standard `LanguageModel` interface compatible with the Vercel AI SDK [web-app/src/lib/model-factory.ts:4-26]().

```mermaid
sequenceDiagram
    participant App as "Chat System"
    participant MF as "ModelFactory<br/>model-factory.ts"
    participant SDK as "AI SDK Providers"
    
    App->>MF: "createModel(modelId, provider, params)"
    MF->>MF: "getRuntimeFetch() & filterParameters()"
    
    alt "Provider is Anthropic"
        MF->>SDK: "createAnthropic()"
    else "Provider is Google / Gemini"
        MF->>SDK: "createGoogleGenerativeAI()"
    else "Provider is OpenAI Compatible"
        MF->>SDK: "createOpenAICompatible()"
    else "Provider is Llama.cpp / MLX"
        MF->>MF: "findSessionByModel()"
        MF->>SDK: "createOpenAICompatible()"
    end
    
    MF-->>App: "Return LanguageModel Instance"
```

### Instantiation Logic & Normalization
- **Provider Routing**: Maps provider names and `api_type` properties (e.g., `anthropic`, `google`, `openai`, `groq`, `mistral`) to their respective `@ai-sdk/*` factory functions [web-app/src/lib/model-factory.ts:49-58](), [web-app/src/lib/__tests__/model-factory.test.ts:97-143]().
- **Metadata Extraction**: Custom `providerMetadataExtractor` objects extract response `timings` (`prompt_n`, `cache_n`, `predicted_n`, `predicted_per_second`) to calculate live token usage and generation speeds [web-app/src/lib/model-factory.ts:122-197]().
- **Parameter Filtering**: Strips Llama.cpp-only parameter keys or client-only flags before transmitting payloads to remote APIs [web-app/src/lib/model-factory.ts:196-215]().

**Sources:**
- [web-app/src/lib/model-factory.ts:4-58]()
- [web-app/src/lib/model-factory.ts:122-197]()
- [web-app/src/lib/__tests__/model-factory.test.ts:78-143]()

---

## API Key Fallback Chains

Jan supports multi-key redundancy for remote providers, allowing users to configure fallback API keys in case the primary key encounters rate limits, authentication failures, or network errors.

### Mechanism
- **Settings Key**: Fallbacks are managed using `API_KEY_FALLBACKS_SETTING_KEY` and serialized via `serializeApiKeyFallbacks` [web-app/src/routes/settings/providers/$providerName.tsx:43-47]().
- **Key Resolution**: The helper `providerRemoteApiKeyChain` builds an ordered array of API keys starting from the primary provider `api_key` followed by any configured fallback keys [web-app/src/routes/settings/providers/$providerName.tsx:44](), [web-app/src/lib/provider-api-keys.ts]().
- **Key Validation**: The `ProviderDetail` UI includes testing actions (`isTestingKeys`, `keyCheckResults`) that execute `/models` probes across each configured key in the chain to verify status and surface per-key diagnostics [web-app/src/routes/settings/providers/$providerName.tsx:81-84]().

**Sources:**
- [web-app/src/routes/settings/providers/$providerName.tsx:43-51]()
- [web-app/src/routes/settings/providers/$providerName.tsx:81-84]()

---

## Reasoning Provider Options

For models that feature chain-of-thought or internal reasoning outputs (e.g., DeepSeek-R1, Grok reasoning variants, or local reasoning models), Jan integrates reasoning options to manage and parse thinking blocks.

### Key Components
- **Reasoning Middleware**: Uses `extractReasoningMiddleware` from the Vercel AI SDK to intercept model outputs, separate `<think>` reasoning blocks from final response text, and expose structured reasoning metadata [web-app/src/lib/model-factory.ts:45-48]().
- **Configuration Constants**: Reasoning provider options and thinking budget parameters are managed via configuration modules (`web-app/src/lib/reasoningProviderOptions.ts`), allowing users to toggle or scale reasoning token budgets according to the active model context length.

**Sources:**
- [web-app/src/lib/model-factory.ts:45-53]()
- [web-app/src/lib/__tests__/reasoningProviderOptions.test.ts]()

---

## Per-Provider and Per-Model Settings

Jan separates configurations into provider-level connection credentials and model-level runtime execution parameters.

### Provider Settings (`predefinedProviders`)
Predefined providers define default endpoints, authentication methods, and custom headers [web-app/src/constants/providers.ts:1-146](). For instance, Anthropic requires specific custom headers such as `anthropic-version` and `anthropic-dangerous-direct-browser-access` [web-app/src/constants/providers.ts:136-145]().

### Model-Level Settings (`ModelSetting`)
Model settings are rendered using `DynamicControllerSetting` components inside the `ModelSetting` container.

| Setting Key | Target Parameter | Behavior on Change |
| :--- | :--- | :--- |
| `ctx_len` | Context window size (`n_ctx`) | Triggers model restart to re-allocate KV cache [web-app/src/containers/ModelSetting.tsx:87-94]() |
| `ngl` | GPU layers offload count | Triggers model restart to re-offload layers [web-app/src/containers/ModelSetting.tsx:88-94]() |
| `offload_mmproj` | Vision projector offloading | Triggers model restart if multimodal projector changes [web-app/src/containers/ModelSetting.tsx:90-94]() |

**Sources:**
- [web-app/src/constants/providers.ts:1-146]()
- [web-app/src/containers/ModelSetting.tsx:84-105]()

---

## Provider Discovery and Data Flow

The Tauri providers service (`TauriProvidersService`) merges predefined provider definitions with runtime engines discovered by the core engine manager.

```mermaid
graph LR
    EngineManager["EngineManager<br/>@janhq/core"]
    Predefined["predefinedProviders<br/>providers.ts"]
    TauriService["TauriProvidersService<br/>tauri.ts"]
    Store["useModelProvider()<br/>Zustand Store"]
    UI["ProviderDetail UI<br/>$providerName.tsx"]
    
    EngineManager -- "engines.list()" --> TauriService
    Predefined -- "predefinedConfigs" --> TauriService
    TauriService -- "getProviders()" --> Store
    Store -- "setProviders()" --> UI
```

1.  **Engine Enumeration**: The service iterates through `EngineManager.instance().engines` to discover local inference backends [web-app/src/services/providers/tauri.ts:55-56]().
2.  **Capability Enrichment**: Model tool support and vision capabilities are evaluated (`isToolSupported`, `checkMmprojExists`) and injected into the model object [web-app/src/services/providers/tauri.ts:81-86]().
3.  **State Hydration**: Discovered provider objects are committed to the `useModelProvider` Zustand store and rendered across settings views and model selection dropdowns [web-app/src/routes/settings/providers/$providerName.tsx:158]().

**Sources:**
- [web-app/src/services/providers/tauri.ts:55-125]()
- [web-app/src/routes/settings/providers/$providerName.tsx:158]()

---

# Page: Hardware Integration

# Hardware Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoqa/scripts/setup-android-env.sh](autoqa/scripts/setup-android-env.sh)
- [extensions/llamacpp-extension/src/type.d.ts](extensions/llamacpp-extension/src/type.d.ts)
- [src-tauri/plugins/tauri-plugin-hardware/src/commands.rs](src-tauri/plugins/tauri-plugin-hardware/src/commands.rs)
- [src-tauri/plugins/tauri-plugin-hardware/src/cpu.rs](src-tauri/plugins/tauri-plugin-hardware/src/cpu.rs)
- [src-tauri/plugins/tauri-plugin-hardware/src/lib.rs](src-tauri/plugins/tauri-plugin-hardware/src/lib.rs)
- [src-tauri/plugins/tauri-plugin-hardware/src/tests.rs](src-tauri/plugins/tauri-plugin-hardware/src/tests.rs)
- [src-tauri/plugins/tauri-plugin-hardware/src/vendor/amd.rs](src-tauri/plugins/tauri-plugin-hardware/src/vendor/amd.rs)
- [src-tauri/plugins/tauri-plugin-hardware/src/vendor/nvidia.rs](src-tauri/plugins/tauri-plugin-hardware/src/vendor/nvidia.rs)
- [src-tauri/plugins/tauri-plugin-hardware/src/vendor/tests.rs](src-tauri/plugins/tauri-plugin-hardware/src/vendor/tests.rs)
- [src-tauri/plugins/tauri-plugin-hardware/src/vendor/vulkan.rs](src-tauri/plugins/tauri-plugin-hardware/src/vendor/vulkan.rs)
- [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/driver.rs](src-tauri/plugins/tauri-plugin-llamacpp/src/engine/driver.rs)
- [src-tauri/plugins/tauri-plugin-llamacpp/src/process.rs](src-tauri/plugins/tauri-plugin-llamacpp/src/process.rs)
- [src-tauri/utils/src/system.rs](src-tauri/utils/src/system.rs)
- [web-app/src/hooks/__tests__/useHardware.test.ts](web-app/src/hooks/__tests__/useHardware.test.ts)
- [web-app/src/hooks/__tests__/useLlamacppDevices.test.ts](web-app/src/hooks/__tests__/useLlamacppDevices.test.ts)
- [web-app/src/hooks/useHardware.ts](web-app/src/hooks/useHardware.ts)
- [web-app/src/hooks/useLlamacppDevices.ts](web-app/src/hooks/useLlamacppDevices.ts)
- [web-app/src/routes/settings/__tests__/hardware.test.tsx](web-app/src/routes/settings/__tests__/hardware.test.tsx)
- [web-app/src/routes/settings/hardware.tsx](web-app/src/routes/settings/hardware.tsx)
- [web-app/src/routes/system-monitor.tsx](web-app/src/routes/system-monitor.tsx)

</details>



## Purpose and Scope

This document explains how Jan detects and integrates with system hardware to optimize AI model inference. It covers device detection (GPU, CPU) via `tauri-plugin-hardware`, the system monitor window, backend compatibility checking, driver validation, and hardware-aware state management. This page focuses on the interface between system hardware capabilities and backend inference engines like LlamaCPP and MLX.

For information about backend binary management and updates, see [Backend Management](). For model loading and session management, see [LlamaCPP Extension]() and [MLX Server (Apple Silicon)]().

---

## System Architecture & Data Flow

The following diagram illustrates the overarching data flow from raw hardware resource detection to application-level state synchronization and router initialization.

```mermaid
graph TB
    subgraph "Hardware Layer"
        GPU["GPU_Devices"]
        CPU["CPU_Cores"]
        RAM["System_Memory"]
    end
    
    subgraph "Detection Layer"
        PluginHW["tauri-plugin-hardware"]
        Cmds["get_system_info()"]
        Usage["get_system_usage()"]
    end
    
    subgraph "Service Hub & Store"
        SH["ServiceHub.hardware()"]
        Store["useHardware"]
    end
    
    subgraph "Inference Integration"
        Llama["tauri-plugin-llamacpp"]
        MLX["tauri-plugin-mlx"]
    end
    
    GPU --> PluginHW
    CPU --> PluginHW
    RAM --> Usage
    
    PluginHW --> Cmds
    PluginHW --> Usage
    Cmds --> SH
    Usage --> SH
    SH --> Store
    
    Store --> Llama
    Store --> MLX
```

```
Sources: [web-app/src/hooks/useHardware.ts:123-217](), [src-tauri/plugins/tauri-plugin-hardware/src/commands.rs:51-104]()
```

---

## Device Detection & Hardware Info Gathering

Jan queries system resources through a dedicated Tauri plugin (`tauri-plugin-hardware`), caching results on the Rust side to ensure rapid access for both the UI and backend inference engines.

### Natural Language to Code Entity Space: Hardware Discovery

The mapping between user-facing hardware monitoring concepts and internal codebase entities is structured as follows:

```mermaid
graph LR
    subgraph "Natural Language Space"
        NLDetect[""Detect System Specs""]
        NLMonitor[""Monitor Live Usage""]
    end

    subgraph "Code Entity Space"
        GSI[""get_system_info()""]
        GSU[""get_system_usage()""]
        SHardware[""useHardware (Zustand)""]
        HWContent[""HardwareContent""]
    end

    NLDetect --> GSI
    NLMonitor --> GSU
    GSI --> SHardware
    GSU --> SHardware
    SHardware --> HWContent
```

```
Sources: [web-app/src/hooks/useHardware.ts:1-217](), [src-tauri/plugins/tauri-plugin-hardware/src/commands.rs:51-104]()
```

### Static Hardware Properties

The application calls `get_system_info()` to retrieve static hardware specifications:

| Hardware Property | Code Entity / Property | Implementation Detail |
|------------------|------------------------|-------|
| GPU VRAM | `GpuInfo.total_memory` | Calculated via NVML (NVIDIA) or Vulkano heaps [src-tauri/plugins/tauri-plugin-hardware/src/vendor/nvidia.rs:164-176]() |
| GPU Vendor | `GpuInfo.vendor` | Identified via PCI Vendor IDs [src-tauri/plugins/tauri-plugin-hardware/src/vendor/vulkan.rs:102-102]() |
| CPU Architecture | `CPU.arch` | Retrieved via system architecture utility [src-tauri/plugins/tauri-plugin-hardware/src/cpu.rs:33-33]() |
| CPU Cores | `CPU.core_count` | Physical core count extraction [src-tauri/plugins/tauri-plugin-hardware/src/cpu.rs:32-32]() |
| System RAM | `HardwareData.total_memory` | Total system memory in MiB [src-tauri/plugins/tauri-plugin-hardware/src/commands.rs:46-46]() |

```
Sources: [src-tauri/plugins/tauri-plugin-hardware/src/commands.rs:8-49](), [src-tauri/plugins/tauri-plugin-hardware/src/cpu.rs:11-36]()
```

### Multi-Vendor GPU Support

Jan implements platform and vendor-specific enumeration routines:
- **NVIDIA**: Relies on the NVIDIA Management Library (`nvml-wrapper`). On Linux, it includes a fallback mechanism to `libnvidia-ml.so.1` and handles handle invalidation after system sleep or resume [src-tauri/plugins/tauri-plugin-hardware/src/vendor/nvidia.rs:38-123]().
- **Vulkan**: Enumerates physical devices across Windows and Linux, filtering out CPU-type pseudo-devices and accumulating heap memory flags via `vulkano` [src-tauri/plugins/tauri-plugin-hardware/src/vendor/vulkan.rs:67-122]().
- **CPU Feature Detection**: On x86/x86_64 architectures, static CPU info scans runtime features such as `avx`, `avx2`, `avx512f`, and standard instruction sets [src-tauri/plugins/tauri-plugin-hardware/src/cpu.rs:39-129]().

```
Sources: [src-tauri/plugins/tauri-plugin-hardware/src/vendor/nvidia.rs:38-123](), [src-tauri/plugins/tauri-plugin-hardware/src/vendor/vulkan.rs:67-122](), [src-tauri/plugins/tauri-plugin-hardware/src/cpu.rs:39-129]()
```

---

## Backend Compatibility & Driver Validation

When interacting with native runtimes like `tauri-plugin-llamacpp`, Jan cross-references the installed GPU driver version against the CUDA toolkit version used during engine compilation.

### Natural Language to Code Entity Space: Driver Compatibility

```mermaid
graph LR
    subgraph "Natural Language Space"
        CheckDriver[""Validate NVIDIA Driver""]
        HandleFault[""Format Fault Payload""]
    end

    subgraph "Code Entity Space"
        DriverCheck[""driver_older_than_engine()""]
        Actionable[""actionable_message()""]
        Payload[""fault_payload()""]
    end

    CheckDriver --> DriverCheck
    DriverCheck --> Actionable
    Actionable --> Payload
```

```
Sources: [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/driver.rs:23-110]()
```

The driver validation layer in `tauri-plugin-llamacpp` performs the following checks:
- **Version Comparison**: `driver_older_than_engine(driver: &NvidiaDriver, toolkit: Option<CudaVersion>)` evaluates whether the host's supported CUDA version precedes the engine's compiled toolkit requirement [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/driver.rs:23-25]().
- **Actionable Advice**: If a driver mismatch is detected, `actionable_message()` generates a targeted upgrade recommendation (e.g., advising an upgrade to branch R595 for CUDA 13.2 toolkits) [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/driver.rs:42-58]().
- **Fault Interception**: `fault_payload()` inspects worker stderr/stdout logs for CUDA runtime faults or PTX compilation refusals, prepending update instructions before surfacing errors to the UI [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/driver.rs:88-110]().

```
Sources: [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/driver.rs:23-110]()
```

---

## Hardware Monitoring Interface

Jan provides real-time resource utilization tracking via the System Monitor window and the Hardware settings interface.

### Polling and State Management
The frontend maintains hardware state using the Zustand store `useHardware`, persisting preferences via `backendStorage` [web-app/src/hooks/useHardware.ts:123-217](). Secondary windows (such as the system monitor) poll hardware usage metrics on a 5-second interval using `serviceHub.hardware().getSystemUsage()` [web-app/src/routes/system-monitor.tsx:33-47]().

```typescript
// web-app/src/routes/system-monitor.tsx:33-47
useEffect(() => {
  const intervalId = setInterval(() => {
    serviceHub.hardware().getSystemUsage()
      .then((data) => {
        if (data) {
          updateSystemUsage(data)
        }
      })
      .catch((error) => {
        console.error('Failed to get system usage:', error)
      })
  }, 5000)

  return () => clearInterval(intervalId)
}, [updateSystemUsage, serviceHub])
```

```
Sources: [web-app/src/routes/system-monitor.tsx:33-47](), [web-app/src/hooks/useHardware.ts:123-217]()
```

---

## Troubleshooting and Maintenance

### Linux Sleep and Resume Handling
On Linux platforms, GPU driver states may reset or invalidate following system sleep cycles. Jan handles this by invalidating the NVML subsystem cache (`invalidate_nvml()`) and clearing cached system info structures (`refresh_system_info()`), forcing a clean re-enumeration on subsequent hardware queries [src-tauri/plugins/tauri-plugin-hardware/src/commands.rs:73-78](), [src-tauri/plugins/tauri-plugin-hardware/src/vendor/nvidia.rs:125-136]().

```
Sources: [src-tauri/plugins/tauri-plugin-hardware/src/commands.rs:73-78](), [src-tauri/plugins/tauri-plugin-hardware/src/vendor/nvidia.rs:125-136]()
```

---

# Page: Backend Management

# Backend Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/build-utils/engine-prebuilt.sh](src-tauri/build-utils/engine-prebuilt.sh)
- [src-tauri/build-utils/mlx-prebuilt.sh](src-tauri/build-utils/mlx-prebuilt.sh)
- [src-tauri/build-utils/stage-engine.sh](src-tauri/build-utils/stage-engine.sh)
- [src-tauri/plugins/tauri-plugin-llamacpp/Cargo.lock](src-tauri/plugins/tauri-plugin-llamacpp/Cargo.lock)
- [src-tauri/plugins/tauri-plugin-llamacpp/Cargo.toml](src-tauri/plugins/tauri-plugin-llamacpp/Cargo.toml)
- [src-tauri/plugins/tauri-plugin-llamacpp/build.rs](src-tauri/plugins/tauri-plugin-llamacpp/build.rs)
- [src-tauri/plugins/tauri-plugin-llamacpp/package.json](src-tauri/plugins/tauri-plugin-llamacpp/package.json)
- [src-tauri/plugins/tauri-plugin-llamacpp/shim/jan_llama_shim.cpp](src-tauri/plugins/tauri-plugin-llamacpp/shim/jan_llama_shim.cpp)
- [src-tauri/plugins/tauri-plugin-llamacpp/shim/jan_llama_shim.h](src-tauri/plugins/tauri-plugin-llamacpp/shim/jan_llama_shim.h)
- [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/commands.rs](src-tauri/plugins/tauri-plugin-llamacpp/src/engine/commands.rs)
- [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/mod.rs](src-tauri/plugins/tauri-plugin-llamacpp/src/engine/mod.rs)

</details>



## Purpose and Scope

This document describes the LlamaCPP backend architecture, native compilation, version pinning, version management, and runtime handling within Jan. Specifically, it details how `tauri-plugin-llamacpp` manages the in-process engine worker (`jan-llama-worker`), links against the pinned `llama.cpp` revision via the `jan_llama_shim`, stages compute runtimes (CUDA, Vulkan, and CPU), and handles platform-specific path resolution.

The backend infrastructure has evolved from managing downloaded external binaries to compiling and supervising an integrated engine worker that directly wraps llama.cpp's `server-context` [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/mod.rs:1-12]().

---

## Version Pinning and Version Management

Jan pins its integration to a specific, verified commit and tag of upstream `llama.cpp`. This ensures ABI stability and prevents subtle runtime breakages between the C++ inference engine and the Rust Tauri plugin.

The pinned constants are defined directly in the build script and exposed to both Rust and the compiled binary:
- `LLAMA_CPP_TAG`: The upstream git tag (`b11669`) [src-tauri/plugins/tauri-plugin-llamacpp/build.rs:16]().
- `LLAMA_CPP_BUILD_NUMBER`: The upstream build number (`11669`) [src-tauri/plugins/tauri-plugin-llamacpp/build.rs:17]().
- `LLAMA_CPP_COMMIT`: The immutable git commit hash (`620d2225cc436ab0b001e3200e590e3b286ef9ab`) [src-tauri/plugins/tauri-plugin-llamacpp/build.rs:18]().
- `LLAMA_CPP_VERSION`: The plugin version (`0.7.0`) [src-tauri/plugins/tauri-plugin-llamacpp/build.rs:19]().

These values are made available to Rust modules at compile time via environment variables (`JAN_LLAMA_CPP_TAG`, `JAN_LLAMA_CPP_BUILD_NUMBER`, `JAN_LLAMA_CPP_COMMIT`, `JAN_LLAMA_CPP_VERSION`) [src-tauri/plugins/tauri-plugin-llamacpp/build.rs:53-56](). At runtime, the shim re-exports `jan_llama_version()` and `jan_llama_build_number()` to catch any version mismatches [src-tauri/plugins/tauri-plugin-llamacpp/build.rs:9-15]().

### Native Build Orchestration Flow
This diagram maps the natural language build process to specific code entities across `build.rs`, `stage-engine.sh`, and prebuilt caching scripts.

```mermaid
graph TB
    subgraph "Build System Space"
        BuildRS["build.rs<br/>main()"] --> CheckFeature{"CARGO_FEATURE_ENGINE"}
        CheckFeature -->|"Present"| EngineBuild["engine::build()"]
        EngineBuild --> CMake["CMake / Ninja Build"]
        CMake --> Archives["Static Archives<br/>jan_llama_shim, server-context, llama"]
    end
    
    subgraph "Staging Space"
        StageScript["stage-engine.sh"] --> FindWorker["Locate jan-llama-worker"]
        StageScript --> ScanPrefix["Locate ggml-prefix & backends"]
        ScanPrefix --> StageLibs["Copy libggml*, backends to DEST"]
        StageScript --> ValidateCUDA["Validate sm_75 SASS / CUDA Imports"]
    end
    
    subgraph "Output Space"
        Archives --> WorkerBin["jan-llama-worker"]
        StageLibs --> ResBin["src-tauri/resources/bin/"]
        WorkerBin --> ResBin
    end
    
    BuildRS --> StageScript
```

**Sources:**
- [src-tauri/plugins/tauri-plugin-llamacpp/build.rs:50-64]()
- [src-tauri/plugins/tauri-plugin-llamacpp/build.rs:101-110]()
- [src-tauri/build-utils/stage-engine.sh:8-35]()

---

## Native Build and Compilation

To avoid putting a C++ toolchain on the critical path of every `cargo check` or CLI-only build, the native compilation of llama.cpp is guarded behind the `engine` feature flag in `tauri-plugin-llamacpp/Cargo.toml` [src-tauri/plugins/tauri-plugin-llamacpp/Cargo.toml:63-77]().

### CMake & Toolchain Configuration
- **Windows Generator**: On Windows, `engine::windows_generator` configures CMake to use the `Ninja` generator with `clang-cl` [src-tauri/plugins/tauri-plugin-llamacpp/build.rs:129-139](). This avoids issues with the default Visual Studio generator where nested sub-projects like `vulkan-shaders-gen` fail to identify a compiler [src-tauri/plugins/tauri-plugin-llamacpp/build.rs:118-124]().
- **Static Link Archives**: The build process compiles and links static archives defined in `engine::ARCHIVES`, including `jan_llama_shim`, `server-context`, `llama-common`, `mtmd`, `llama`, and `cpp-httplib` [src-tauri/plugins/tauri-plugin-llamacpp/build.rs:101-110]().
- **Windows UTF-8 Manifest**: `embed_utf8_manifest()` embeds `jan-llama-worker.manifest` into the compiled worker binary on Windows MSVC targets [src-tauri/plugins/tauri-plugin-llamacpp/build.rs:75-89](). This forces narrow-string file APIs (`std::filesystem` / `ifstream`) to decode paths as UTF-8 instead of the system ANSI code page, supporting user paths with non-ASCII characters [src-tauri/plugins/tauri-plugin-llamacpp/build.rs:66-74]().

**Sources:**
- [src-tauri/plugins/tauri-plugin-llamacpp/build.rs:60-89]()
- [src-tauri/plugins/tauri-plugin-llamacpp/build.rs:101-153]()
- [src-tauri/plugins/tauri-plugin-llamacpp/Cargo.toml:63-84]()

---

## The `jan_llama_shim` and In-Process Engine Worker

Instead of spawning an external `llama-server` binary process communicating over a loose HTTP bridge, Jan embeds the inference logic inside an in-process worker executable (`jan-llama-worker`) driven by `jan_llama_shim.cpp` [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/mod.rs:1-9]().

### Shim Architecture and FFI
The shim (`shim/jan_llama_shim.cpp` and `shim/jan_llama_shim.h`) exposes a strict C ABI over upstream llama.cpp's `server-context` [src-tauri/plugins/tauri-plugin-llamacpp/shim/jan_llama_shim.h:1-3]().

```mermaid
graph TB
    subgraph "Rust Plugin Space (tauri-plugin-llamacpp)"
        WorkerMain["jan-llama-worker.rs<br/>Worker Entrypoint"] --> WorkerAPI["Worker Loopback HTTP Server"]
        WorkerAPI --> CommandHandler["commands.rs<br/>Tauri Plugin Commands"]
    end
    
    subgraph "C++ Shim Space (jan_llama_shim)"
        WorkerMain --> StartFunc["jan_llama_engine_start_from_preset()"]
        StartFunc --> ShimEngine["struct jan_llama_engine"]
        ShimEngine --> ServerContext["server-context.h<br/>Upstream server_routes"]
        WorkerAPI --> ReqFunc["jan_llama_engine_request()"]
        ReqFunc --> ServerContext
    end
    
    subgraph "Compute Runtime Space"
        ServerContext --> GgmlBackends["ggml-backend.h<br/>Compute Backends (CPU, CUDA, Vulkan)"]
    end
```

### Key Shim Functions (`jan_llama_shim.h`)
- `jan_llama_engine_start_from_preset`: Initializes the engine using a `router.preset.ini` section [src-tauri/plugins/tauri-plugin-llamacpp/shim/jan_llama_shim.h:38-43]().
- `jan_llama_engine_request`: Dispatches requests against registered server routes (e.g., `post_chat_completions`, `get_props`, `get_health`) using URL query strings and JSON bodies [src-tauri/plugins/tauri-plugin-llamacpp/shim/jan_llama_shim.h:59-63]().
- `jan_llama_load_backends`: Registers compute backends from a specified directory or falls back to default executable-relative paths [src-tauri/plugins/tauri-plugin-llamacpp/shim/jan_llama_shim.h:79-87]().

**Sources:**
- [src-tauri/plugins/tauri-plugin-llamacpp/shim/jan_llama_shim.h:1-113]()
- [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/mod.rs:1-13]()

---

## CUDA and Vulkan Runtime Handling

Hardware acceleration and backend compute runtimes are managed during both build staging and runtime initialization.

### Staging Runtimes (`stage-engine.sh`)
The `stage-engine.sh` script copies `jan-llama-worker` and required ggml libraries and backend modules into `src-tauri/resources/bin` [src-tauri/build-utils/stage-engine.sh:1-35]().
- **Library Collection**: It gathers platform-specific libraries (`.dll`, `.so`, `.dylib`), including core ggml modules and backend plugins like `libggml-cuda` [src-tauri/build-utils/stage-engine.sh:74-94]().
- **CUDA Architecture & SASS Verification**: For CUDA builds, the script verifies that compiled modules carry Turing (`sm_75`) SASS via `cuobjdump` to ensure compatibility across NVIDIA cards without forcing JIT compilation [src-tauri/build-utils/stage-engine.sh:110-147](). It also resolves required CUDA runtime libraries (`cudart`, `cublas`, `cublasLt`) from `CUDA_PATH` or `CUDA_HOME` [src-tauri/build-utils/stage-engine.sh:150-176]().

### Runtime Driver Inspection
In `src/engine/commands.rs`, `record_nvidia_driver` queries NVML via `tauri-plugin-hardware` to log NVIDIA driver versions and CUDA toolkits on startup [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/commands.rs:170-178](). If a driver is too old for the linked CUDA runtime, the `fault_emitter` catches runtime faults and formats specific error payloads for the frontend [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/commands.rs:143-159]().

**Sources:**
- [src-tauri/build-utils/stage-engine.sh:1-176]()
- [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/commands.rs:143-178]()

---

## Worker Binary Resolution and Lifecycle

The Tauri plugin locates and supervises the engine worker binary through specific resolution rules.

### `resolve_worker_exe` Logic
The function `resolve_worker_exe` checks candidate paths in order [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/commands.rs:64-96]():
1. **Explicit Override**: Checks the `JAN_LLAMA_WORKER_BIN` environment variable (used in dev and tests) [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/commands.rs:67-76]().
2. **Bundled Resources**: Checks `resources/bin/jan-llama-worker` inside the Tauri resource directory [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/commands.rs:80-86]().
3. **Sidecar Candidate**: Checks alongside the running app executable [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/commands.rs:88-93]().

If missing, the error message inspects the paths and checks for an interrupted Windows installation (identified by a `.old` file suffix) to instruct the user appropriately [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/commands.rs:119-134]().

**Sources:**
- [src-tauri/plugins/tauri-plugin-llamacpp/src/engine/commands.rs:64-134]()

---

# Page: MLX Server (Apple Silicon)

# MLX Server (Apple Silicon)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/mlx-extension/settings.json](extensions/mlx-extension/settings.json)
- [extensions/mlx-extension/src/index.ts](extensions/mlx-extension/src/index.ts)
- [mlx-server/Package.swift](mlx-server/Package.swift)
- [mlx-server/README.md](mlx-server/README.md)
- [mlx-server/Sources/MLXServer/MLXServerCommand.swift](mlx-server/Sources/MLXServer/MLXServerCommand.swift)
- [mlx-server/Sources/MLXServer/ModelRunner.swift](mlx-server/Sources/MLXServer/ModelRunner.swift)
- [mlx-server/Sources/MLXServer/OpenAITypes.swift](mlx-server/Sources/MLXServer/OpenAITypes.swift)
- [mlx-server/Sources/MLXServer/Server.swift](mlx-server/Sources/MLXServer/Server.swift)
- [src-tauri/plugins/tauri-plugin-mlx/guest-js/index.ts](src-tauri/plugins/tauri-plugin-mlx/guest-js/index.ts)
- [src-tauri/plugins/tauri-plugin-mlx/guest-js/types.ts](src-tauri/plugins/tauri-plugin-mlx/guest-js/types.ts)
- [src-tauri/plugins/tauri-plugin-mlx/src/commands.rs](src-tauri/plugins/tauri-plugin-mlx/src/commands.rs)

</details>



The MLX Server is a specialized inference engine designed specifically for Apple Silicon (M-series) Macs. It leverages the [MLX framework](https://github.com/ml-explore/mlx) to provide high-performance local LLM and VLM execution with native Metal GPU acceleration `[extensions/mlx-extension/src/index.ts:1-9]()`.

## Overview and System Architecture

The MLX implementation in Jan consists of three primary cooperative layers:
1.  **`mlx-server`**: A Swift-based executable binary built on `Hummingbird` that wraps `MLX-Swift` and exposes an OpenAI- and Anthropic-compatible HTTP API `[mlx-server/Sources/MLXServer/Server.swift:30-31]()`, `[mlx-server/Package.swift:43]()`.
2.  **`tauri-plugin-mlx`**: A Rust-based Tauri plugin (`src-tauri/plugins/tauri-plugin-mlx`) that manages the lifecycle of the `mlx-server` process, handling spawning, stdout/stderr log monitoring for readiness, and graceful termination `[src-tauri/plugins/tauri-plugin-mlx/src/commands.rs:38-48]()`.
3.  **`mlx-extension`**: A TypeScript extension (`extensions/mlx-extension`) implementing the `AIEngine` abstraction to interface the Jan frontend with the MLX backend `[extensions/mlx-extension/src/index.ts:57-60]()`.

### Inference Request Flow

The following diagram bridges the high-level natural language concepts to concrete code entities in the monorepo during an inference request.

**MLX Inference Request Flow**
```mermaid
graph TD
    subgraph "Web App Layer"
        UI["Chat Interface"] --> ServiceHub["ServiceHub"]
    end

    subgraph "Extension Layer (@janhq/mlx-extension)"
        ServiceHub --> MLXExt["mlx_extension (index.ts)"]
        MLXExt --> MLXApi["@janhq/tauri-plugin-mlx-api (index.ts)"]
    end

    subgraph "Tauri Rust Layer (tauri-plugin-mlx)"
        MLXApi --> Commands["load_mlx_model_impl (commands.rs)"]
        Commands --> Process["tokio::process::Command"]
    end

    subgraph "Native Layer (Swift)"
        Process --> MLXServer["MLXServerCommand (MLXServerCommand.swift)"]
        MLXServer --> Runner["ModelRunner (ModelRunner.swift)"]
        Runner --> Server["MLXHTTPServer (Server.swift)"]
    end

    Server -- "Metal GPU Accel" --> GPU["Apple Silicon GPU"]
```
Sources: `[extensions/mlx-extension/src/index.ts:11-35]()`, `[src-tauri/plugins/tauri-plugin-mlx/src/commands.rs:104-111]`, `[mlx-server/Sources/MLXServer/ModelRunner.swift:8-13]()`, `[mlx-server/Sources/MLXServer/MLXServerCommand.swift:7-23]()`, `[mlx-server/Sources/MLXServer/Server.swift:31-41]()`

---

## Swift Server Implementation (`mlx-server`)

The `mlx-server` package is structured around Swift 5.12 (`Package.swift`) and uses `swift-argument-parser` for its command-line interface `[mlx-server/Package.swift:1-23]()`.

### Key Code Entities and Classes

| Class / Struct | File Path | Responsibility |
| :--- | :--- | :--- |
| `MLXServerCommand` | `mlx-server/Sources/MLXServer/MLXServerCommand.swift` | Parses CLI flags (`--model`, `--port`, `--ctx-size`, `--api-key`) and boots the Hummingbird app `[mlx-server/Sources/MLXServer/MLXServerCommand.swift:7-23]()`. |
| `ModelRunner` | `mlx-server/Sources/MLXServer/ModelRunner.swift` | An `actor` managing model loading via `loadModel()`, tokenizer initialization, and chat template thinking block inspection `[mlx-server/Sources/MLXServer/ModelRunner.swift:8-60]()`. |
| `MLXHTTPServer` | `mlx-server/Sources/MLXServer/Server.swift` | Builds the Hummingbird `Router` defining `/v1/chat/completions`, `/v1/messages`, and `/health` endpoints `[mlx-server/Sources/MLXServer/Server.swift:31-69]()`. |
| `ActiveGenerations` | `mlx-server/Sources/MLXServer/Server.swift` | An `actor` tracking running generation tasks to support request cancellation via `/cancel` `[mlx-server/Sources/MLXServer/Server.swift:5-28]()`. |

### Model Loading and Reasoning Splitting

`ModelRunner` loads models from local directories by inspecting `config.json` and initializing tokenizer structures via `SwiftTransformersTokenizerLoader` `[mlx-server/Sources/MLXServer/ModelRunner.swift:20-60]()`. To prevent Out-of-Memory (OOM) errors in unified memory, the global cache limit is constrained `[mlx-server/Sources/MLXServer/MLXServerCommand.swift:28-30]()`:
```swift
Memory.cacheLimit = 20 * 1024 * 1024  // 20GB limit
```

Additionally, `ModelRunner` inspects the model directory for chat template configurations (`chat_template.jinja`, `chat_template.json`, or `tokenizer_config.json`) using `detectInjectsThinkingOpener` to check if the model injects `<think>` tags by default (common in Qwen-family reasoning models), adjusting streaming state accordingly `[mlx-server/Sources/MLXServer/ModelRunner.swift:61-92]()`.

Sources: `[mlx-server/Sources/MLXServer/ModelRunner.swift:8-92]`, `[mlx-server/Sources/MLXServer/MLXServerCommand.swift:28-30]`, `[mlx-server/Package.swift:1-48]()`

---

## Tauri Plugin Integration (`tauri-plugin-mlx`)

The Rust plugin `tauri-plugin-mlx` controls the process lifecycle of the compiled `mlx-server` binary `[src-tauri/plugins/tauri-plugin-mlx/src/commands.rs:38-48]()`.

### Process Management Flow
1. **Binary Discovery & Validation**: `load_mlx_model_impl` verifies that the `mlx-server` binary exists at the specified path and that the target model directory is valid `[src-tauri/plugins/tauri-plugin-mlx/src/commands.rs:55-75]()`.
2. **Command Construction**: It builds CLI arguments including `--model`, `--port`, `--model-id`, and `--ctx-size`, attaching environment variables and setting the ownership flag `jan_utils::MLX_OWNER_ENV` `[src-tauri/plugins/tauri-plugin-mlx/src/commands.rs:82-111]()`.
3. **Stdout Readiness Monitoring**: It spawns an asynchronous reader task over stdout/stderr to inspect process output. When a string matching `"server is listening"` or `"http server listening"` is encountered, readiness is signaled back to the extension `[src-tauri/plugins/tauri-plugin-mlx/src/commands.rs:119-156]()`.

**Code Entity Relationship: Tauri Plugin to Binary**
```mermaid
classDiagram
    class load_mlx_model_impl {
        +PathBuf binary_path
        +HashMap envs
        +spawn()
    }
    class MLXServerCommand {
        +String model
        +Int port
        +run()
    }
    class ModelRunner {
        +load(modelPath)
        +detectInjectsThinkingOpener()
    }

    load_mlx_model_impl ..> MLXServerCommand : "Command::new(binary_path).args(args)"
    MLXServerCommand --> ModelRunner : "Initializes and runs"
```
Sources: `[src-tauri/plugins/tauri-plugin-mlx/src/commands.rs:38-116]`, `[mlx-server/Sources/MLXServer/MLXServerCommand.swift:7-71]`, `[mlx-server/Sources/MLXServer/ModelRunner.swift:8-60]()`

---

## TypeScript Extension (`mlx-extension`)

The `mlx_extension` class extends `AIEngine` and coordinates model states and configuration settings within the Jan client `[extensions/mlx-extension/src/index.ts:57-60]()`.

### Shared Model Directory and Discovery
- **Shared Storage**: The MLX extension utilizes the same model repository layout as `llamacpp-extension`, allowing users to switch inference engines without re-downloading GGUF or Safetensors files `[extensions/mlx-extension/src/index.ts:7-9]()`.
- **Model Discovery**: The `list()` method executes a Depth-First Search (DFS) inside the `mlx/models` directory, parsing `model.yml` files and detecting multimodal components (`mmproj_path`) or tool-call support `[extensions/mlx-extension/src/index.ts:169-216]()`.

### Extension Settings
Settings such as `auto_unload` and `timeout` are registered during `onLoad()` to manage memory allocation and inactivity timeouts `[extensions/mlx-extension/src/index.ts:68-88]()`, `[extensions/mlx-extension/settings.json:1-9]()`.

Sources: `[extensions/mlx-extension/src/index.ts:7-216]`, `[extensions/mlx-extension/settings.json:1-9]()`

---

## Build System and Compilation

Building `mlx-server` requires Xcode and macOS 14.0+ due to Metal compilation requirements via the `mlx-swift` plugin ecosystem `[mlx-server/README.md:12-41]()`.

```bash
# Builds with xcodebuild and stages the binary into src-tauri/resources/bin/
make build-mlx-server
```

Direct compilation via `swift build` is insufficient because `mlx-swift` relies on `PrepareMetalShaders` during `xcodebuild` to generate `default.metallib` `[mlx-server/README.md:38-41]`.

Sources: `[mlx-server/Package.swift:1-48]`, `[mlx-server/README.md:12-41]()`

---

# Page: Chat System

# Chat System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web-app/src/containers/ChatInput.tsx](web-app/src/containers/ChatInput.tsx)
- [web-app/src/containers/MessageItem.tsx](web-app/src/containers/MessageItem.tsx)
- [web-app/src/containers/TokenSpeedIndicator.tsx](web-app/src/containers/TokenSpeedIndicator.tsx)
- [web-app/src/containers/__tests__/ChatInput.test.tsx](web-app/src/containers/__tests__/ChatInput.test.tsx)
- [web-app/src/containers/__tests__/MessageItem.test.tsx](web-app/src/containers/__tests__/MessageItem.test.tsx)
- [web-app/src/hooks/use-chat.ts](web-app/src/hooks/use-chat.ts)
- [web-app/src/hooks/useAppState.ts](web-app/src/hooks/useAppState.ts)
- [web-app/src/lib/__tests__/messages.test.ts](web-app/src/lib/__tests__/messages.test.ts)
- [web-app/src/lib/__tests__/stopped-tool-calls.test.ts](web-app/src/lib/__tests__/stopped-tool-calls.test.ts)
- [web-app/src/lib/completion.ts](web-app/src/lib/completion.ts)
- [web-app/src/lib/custom-chat-transport.ts](web-app/src/lib/custom-chat-transport.ts)
- [web-app/src/lib/messages.ts](web-app/src/lib/messages.ts)
- [web-app/src/lib/stopped-tool-calls.ts](web-app/src/lib/stopped-tool-calls.ts)
- [web-app/src/routes/threads/$threadId.tsx](web-app/src/routes/threads/$threadId.tsx)
- [web-app/src/routes/threads/__tests__/$threadId.test.tsx](web-app/src/routes/threads/__tests__/$threadId.test.tsx)
- [web-app/src/services/mcp/tauri.ts](web-app/src/services/mcp/tauri.ts)
- [web-app/src/services/mcp/types.ts](web-app/src/services/mcp/types.ts)

</details>





## Purpose and Scope

The Chat System implements Jan's conversational interface, handling all aspects of user-AI interaction from input capture through message processing to response rendering. This system manages the full lifecycle of conversations, including message creation, streaming responses, tool call execution, and attachment handling.

This document covers the core chat infrastructure and message flow. For details on specific subsystems:
- Message rendering and UI components: see [Chat Interface](#5.1)
- Message processing and formatting: see [Message Processing](#5.2)
- Thread and project organization: see [Thread and Project Management](#5.3)
- Assistant configuration and migration: see [Assistant System](#5.4)
- Tool call execution (MCP and RAG): see [Tool System](#5.5)

**Sources:**
- [web-app/src/containers/ChatInput.tsx:131-184]()
- [web-app/src/routes/threads/$threadId.tsx:117-154]()
- [web-app/src/lib/completion.ts:20-117]()

## System Architecture

The chat system integrates the Vercel AI SDK with Jan's custom transport layer (`CustomChatTransport`), following a unidirectional data flow. The `ThreadDetail` route serves as the primary orchestrator, managing the lifecycle of the `useChat` hook and message persistence.

### Natural Language to Code Entity Mapping

This diagram maps user-facing chat concepts to their corresponding technical implementations and file locations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg[""User Message""]
        AIResp[""AI Response""]
        Attach[""File Attachment""]
        ToolCall[""Tool Execution""]
    end

    subgraph "Code Entity Space"
        TM["ThreadMessage<br/>(@janhq/core)"]
        UI["UIMessage<br/>(@ai-sdk/react)"]
        CI["ChatInput.tsx"]
        TD["$threadId.tsx"]
        MH["useMessages Store"]
    end

    UserMsg -->|"Captured by"| CI
    CI -->|"Processes via"| TM
    TM -->|"Stored in"| MH
    AIResp -->|"Rendered by"| TD
    TD -->|"Converts to"| UI
    Attach -->|"Handled by"| TM
    ToolCall -->|"Tracked in"| UI
```

**Sources:**
- [web-app/src/lib/messages.ts:17-36]()
- [web-app/src/lib/completion.ts:20-25]()
- [web-app/src/routes/threads/$threadId.tsx:32-41]()

### Messaging Flow Diagram

The following diagram illustrates the flow of data from the UI to the inference engine and back to the user interface.

```mermaid
graph TB
    subgraph "Input Layer"
        ChatInput["ChatInput.tsx"]
        newUserThreadContent["newUserThreadContent()"]
    end
    
    subgraph "State & SDK Layer"
        useChat["useChat hook"]
        useChatSessions["chat-session-store.ts"]
        useMessages["useMessages.ts"]
    end
    
    subgraph "Transport Layer"
        CustomChatTransport["custom-chat-transport.ts"]
        ServiceHub["ServiceHub"]
    end
    
    subgraph "Display Layer"
        MessageItem["MessageItem.tsx"]
        RenderMarkdown["RenderMarkdown.tsx"]
    end
    
    ChatInput -->|"text + files"| newUserThreadContent
    newUserThreadContent -->|"ThreadMessage"| useMessages
    useMessages -->|"sync"| useChat
    useChat -->|"request"| CustomChatTransport
    CustomChatTransport -->|"inference"| ServiceHub
    ServiceHub -->|"stream"| CustomChatTransport
    CustomChatTransport -->|"UIMessage parts"| useChat
    useChat -->|"render"| MessageItem
    MessageItem --> RenderMarkdown
```

**Sources:**
- [web-app/src/routes/threads/$threadId.tsx:1-50]()
- [web-app/src/lib/completion.ts:20-117]()
- [web-app/src/lib/messages.ts:17-133]()

## Thread and Message Structure

### Thread Model

Threads are the top-level organizational unit for conversations. The `useThreads` store manages their state and persistence.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Unique identifier (ULID) |
| `title` | `string` | Thread display name |
| `model` | `ThreadModel` | Associated model (id + provider) [web-app/src/routes/threads/$threadId.tsx:32-34]() |
| `metadata` | `object` | Project associations, favorites, and assistant overrides |

The `TEMPORARY_CHAT_ID` constant identifies threads that bypass storage persistence, such as those on temporary screens [web-app/src/containers/ChatInput.tsx:64-68]().

**Sources:**
- [web-app/src/routes/threads/$threadId.tsx:26-37]()
- [web-app/src/containers/ChatInput.tsx:64-68]()

### Message Structure

Messages follow the `ThreadMessage` format from `@janhq/core` for storage and the AI SDK's `UIMessage` format for the UI layer [web-app/src/lib/completion.ts:97-116](), [web-app/src/lib/messages.ts:17-20]()].

**ThreadMessage (Storage)** [web-app/src/lib/completion.ts:97-116]():
*   **Role**: `ChatCompletionRole` (User, Assistant, System).
*   **Content**: Array of content parts (Text, Image, InputAudio, InputVideo).
*   **Metadata**: Stores `tool_calls` and `inline_file_contents`.

**UIMessage (UI)** [web-app/src/lib/messages.ts:17-33]():
*   **Parts**: Array of specialized parts including `text`, `reasoning`, `file`, and tool calls/results.
*   **Status**: Managed by the AI SDK (streaming, ready).

**Sources:**
- [web-app/src/lib/completion.ts:97-116]()
- [web-app/src/lib/messages.ts:17-133]()

## Message Processing Pipeline

### Message Conversion

The system utilizes utility functions to bridge the gap between persistent storage and the active UI state.

- **UIMessage to ThreadMessage**: `convertUIMessageToThreadMessage` extracts text, reasoning (wrapped in `<think>` tags), and tool calls from the SDK's ephemeral state for storage [web-app/src/lib/messages.ts:17-133]().
- **ThreadMessage to UIMessage**: `convertThreadMessagesToUIMessages` performs the inverse, mapping stored content parts back to the `parts` array used by the AI SDK for rendering [web-app/src/routes/threads/$threadId.tsx:36-41]().

**Sources:**
- [web-app/src/lib/messages.ts:17-133]()
- [web-app/src/routes/threads/$threadId.tsx:36-41]()

### Reasoning and Thinking Budget

Jan supports specialized reasoning or thinking modes for compatible models.

- **Thinking Budget**: `THINKING_BUDGET_LEVELS` defines symbolic levels that map to specific token constraints [web-app/src/containers/ChatInput.tsx:50-55]().
- **Parsing**: The `parseReasoning` utility splits raw model output into `reasoningSegment` (content within `<think>` tags) and `textSegment` [web-app/src/lib/messages.ts:170-191]().

**Sources:**
- [web-app/src/containers/ChatInput.tsx:50-55]()
- [web-app/src/lib/messages.ts:170-191]()

## Input and Display

### ChatInput Component

The `ChatInput` component ([web-app/src/containers/ChatInput.tsx:1-184]()) is the primary entry point for user interaction.

- **Multimodal Support**: Handles image, audio, and video attachments via specialized helper factories (`createImageAttachment`, `createAudioAttachment`, etc.) [web-app/src/containers/ChatInput.tsx:100-105]().
- **Queue Management**: Integrates with `useMessageQueue` for message queuing during active turns [web-app/src/containers/ChatInput.tsx:42-43]().

**Sources:**
- [web-app/src/containers/ChatInput.tsx:42-105]()
- [web-app/src/lib/completion.ts:20-95]()

### Message Rendering

Messages are rendered via the `MessageItem` component, which handles complex content types and tool workflows.

- **Token Speed Indicators**: `TokenSpeedIndicator` displays generation throughput and timing statistics [web-app/src/containers/MessageItem.tsx:34](), [web-app/src/containers/TokenSpeedIndicator.tsx:29-68]().
- **Version Branching**: `MessageItem` supports switching between sibling message versions when conversations branch [web-app/src/containers/MessageItem.tsx:65-66]().

**Sources:**
- [web-app/src/containers/MessageItem.tsx:47-94]()
- [web-app/src/containers/TokenSpeedIndicator.tsx:29-106]()

## Project and Thread Management

Jan organizes conversations into threads and project containers.

- **ThreadDetail Route**: Manages active conversations, tool approval promises, and context overflow error handling [web-app/src/routes/threads/$threadId.tsx:1-116]().
- **Chat Shell & Sessions**: The `useChat` hook wraps `useChatSDK` and coordinates state with `chat-session-store.ts` [web-app/src/hooks/use-chat.ts:30-51]().

**Sources:**
- [web-app/src/routes/threads/$threadId.tsx:1-116]()
- [web-app/src/hooks/use-chat.ts:30-51]()

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/mlx-extension/src/index.test.ts](extensions/mlx-extension/src/index.test.ts)
- [src-tauri/plugins/tauri-plugin-hardware/build.rs](src-tauri/plugins/tauri-plugin-hardware/build.rs)
- [src-tauri/plugins/tauri-plugin-hardware/permissions/default.toml](src-tauri/plugins/tauri-plugin-hardware/permissions/default.toml)
- [web-app/src/components/TokenCounter.tsx](web-app/src/components/TokenCounter.tsx)
- [web-app/src/components/__tests__/TokenCounter.test.tsx](web-app/src/components/__tests__/TokenCounter.test.tsx)
- [web-app/src/containers/AssistantSwitcher.tsx](web-app/src/containers/AssistantSwitcher.tsx)
- [web-app/src/containers/ChatInput.tsx](web-app/src/containers/ChatInput.tsx)
- [web-app/src/containers/MessageItem.tsx](web-app/src/containers/MessageItem.tsx)
- [web-app/src/containers/SamplerPopover.tsx](web-app/src/containers/SamplerPopover.tsx)
- [web-app/src/containers/TokenSpeedIndicator.tsx](web-app/src/containers/TokenSpeedIndicator.tsx)
- [web-app/src/containers/__tests__/AssistantSwitcher.test.tsx](web-app/src/containers/__tests__/AssistantSwitcher.test.tsx)
- [web-app/src/containers/__tests__/ChatInput.test.tsx](web-app/src/containers/__tests__/ChatInput.test.tsx)
- [web-app/src/containers/__tests__/MessageItem.test.tsx](web-app/src/containers/__tests__/MessageItem.test.tsx)
- [web-app/src/hooks/__tests__/useAssistant.coverage.test.ts](web-app/src/hooks/__tests__/useAssistant.coverage.test.ts)
- [web-app/src/hooks/__tests__/useTokensCount.test.ts](web-app/src/hooks/__tests__/useTokensCount.test.ts)
- [web-app/src/hooks/use-chat.ts](web-app/src/hooks/use-chat.ts)
- [web-app/src/hooks/useAppState.ts](web-app/src/hooks/useAppState.ts)
- [web-app/src/hooks/useAssistantSwitcher.ts](web-app/src/hooks/useAssistantSwitcher.ts)
- [web-app/src/hooks/useTokensCount.ts](web-app/src/hooks/useTokensCount.ts)
- [web-app/src/lib/__tests__/custom-chat-transport-class.test.ts](web-app/src/lib/__tests__/custom-chat-transport-class.test.ts)
- [web-app/src/lib/__tests__/messages.test.ts](web-app/src/lib/__tests__/messages.test.ts)
- [web-app/src/lib/__tests__/stopped-tool-calls.test.ts](web-app/src/lib/__tests__/stopped-tool-calls.test.ts)
- [web-app/src/lib/completion.ts](web-app/src/lib/completion.ts)
- [web-app/src/lib/custom-chat-transport.ts](web-app/src/lib/custom-chat-transport.ts)
- [web-app/src/lib/llamacppRouterProps.ts](web-app/src/lib/llamacppRouterProps.ts)
- [web-app/src/lib/messages.ts](web-app/src/lib/messages.ts)
- [web-app/src/lib/stopped-tool-calls.ts](web-app/src/lib/stopped-tool-calls.ts)
- [web-app/src/routes/threads/$threadId.tsx](web-app/src/routes/threads/$threadId.tsx)
- [web-app/src/routes/threads/__tests__/$threadId.test.tsx](web-app/src/routes/threads/__tests__/$threadId.test.tsx)
- [web-app/src/services/mcp/tauri.ts](web-app/src/services/mcp/tauri.ts)
- [web-app/src/services/mcp/types.ts](web-app/src/services/mcp/types.ts)

</details>



## Purpose and Scope

The Chat Interface is the primary interaction layer of Jan, responsible for user input, conversation display, and real-time AI response rendering. It integrates the Vercel AI SDK to manage streaming states and tool execution while providing a multimodal input experience (text, images, and documents).

This document details the implementation of the `ThreadDetail` route (`web-app/src/routes/threads/$threadId.tsx`), the `ChatInput` component (`web-app/src/containers/ChatInput.tsx`), the `MessageItem` rendering logic (`web-app/src/containers/MessageItem.tsx`), token speed indicators, sampler popovers, and the custom streaming chat transport (`web-app/src/lib/custom-chat-transport.ts`).

## Architecture Overview

The chat interface bridges the high-level React UI with the underlying inference engines through a custom transport layer and state containers.

Title: Chat Interface Component Relationship
```mermaid
graph TB
    subgraph "RouteLayer"
        ThreadRoute["web-app/src/routes/threads/$threadId.tsx"]
    end
    
    subgraph "AISDKIntegration"
        useChat["useChat Hook<br/>@ai-sdk/react"]
        useChatJan["useChat Hook Wrapper<br/>web-app/src/hooks/use-chat.ts"]
        CustomTransport["CustomChatTransport<br/>web-app/src/lib/custom-chat-transport.ts"]
    end
    
    subgraph "DisplayComponents"
        Conversation["Conversation<br/>web-app/src/components/ai-elements/conversation.tsx"]
        MessageItem["MessageItem<br/>web-app/src/containers/MessageItem.tsx"]
        TokenSpeed["TokenSpeedIndicator<br/>web-app/src/containers/TokenSpeedIndicator.tsx"]
    end
    
    subgraph "InputComponents"
        ChatInput["ChatInput<br/>web-app/src/containers/ChatInput.tsx"]
        AssistantSwitcher["AssistantSwitcher<br/>web-app/src/containers/AssistantSwitcher.tsx"]
        SamplerPopover["SamplerPopover<br/>web-app/src/containers/SamplerPopover.tsx"]
    end
    
    subgraph "StateManagement"
        useMessages["useMessages Store<br/>web-app/src/hooks/useMessages.ts"]
        useAppState["useAppState Store<br/>web-app/src/hooks/useAppState.ts"]
        useChatSessions["useChatSessions Store<br/>web-app/src/stores/chat-session-store.ts"]
    end
    
    ThreadRoute --> useChatJan
    ThreadRoute --> Conversation
    ThreadRoute --> ChatInput
    
    useChatJan --> useChat
    useChatJan --> useChatSessions
    useChatJan --> CustomTransport
    
    Conversation --> MessageItem
    MessageItem --> TokenSpeed
    
    ChatInput --> useMessages
    ChatInput --> AssistantSwitcher
    ChatInput --> SamplerPopover
    
    useAppState -.-> |"streaming state"| MessageItem
```

**Sources:**
- [web-app/src/routes/threads/$threadId.tsx:1-165]()
- [web-app/src/containers/ChatInput.tsx:1-115]()
- [web-app/src/hooks/use-chat.ts:1-151]()
- [web-app/src/lib/custom-chat-transport.ts:1-120]()

## Thread Detail Route

The `ThreadDetail` component (`web-app/src/routes/threads/$threadId.tsx`) is the route controller for a specific conversation. It manages the lifecycle of a chat session, handles thread switching, orchestrates tool stop/loop controllers (`toolStopControllers`, `toolLoopControllers`), and processes context errors [web-app/src/routes/threads/$threadId.tsx:124-165]().

### AI SDK Integration

Jan uses a wrapper around the AI SDK's `useChat` (`web-app/src/hooks/use-chat.ts`) combined with a `CustomChatTransport` (`web-app/src/lib/custom-chat-transport.ts`) to manage stream generation, tool executions, and system prompt injection.

| Feature | Implementation | File:Line |
|---------|----------------|-----------|
| **Session Persistence** | `useChatSessions` ensures the `Chat` instance survives navigation via `ensureSession` and `getSessionData`. | [web-app/src/hooks/use-chat.ts:45-91]() |
| **Message Conversion** | `convertThreadMessagesToUIMessages` bridges Jan's `ThreadMessage` and AI SDK's `UIMessage`. | [web-app/src/lib/messages.ts:17-143]() |
| **Tool Execution & Stopping** | Tracked via `toolStopControllers` and `toolLoopControllers` to manage runaway agent tool iterations and cancellation. | [web-app/src/routes/threads/$threadId.tsx:124-148]() |
| **Context Error Handling** | Parses context overflows via `isContextOverflowMessage` and offers context limit adjustments. | [web-app/src/routes/threads/$threadId.tsx:86-97]() |

### Data Flow for Message Submission

Title: Message Processing Flow
```mermaid
sequenceDiagram
    participant UI as ChatInput
    participant Route as web-app/src/routes/threads/$threadId.tsx
    participant SDK as useChat (@ai-sdk/react)
    participant Transport as CustomChatTransport
    participant Store as useMessages

    UI->>Route: onSubmit(text, attachments, documents)
    Route->>Store: addMessage(User ThreadMessage)
    Route->>SDK: append(UIMessage)
    Note over SDK: Invokes streamText via CustomChatTransport
    SDK->>Transport: invoke chat completion request
    Transport-->>Route: stream chunks / tool invocations
    Route->>UI: Update streaming UI / state
    SDK->>Route: onFinish(Assistant UIMessage)
    Route->>Store: addMessage(Assistant ThreadMessage)
```

**Sources:**
- [web-app/src/routes/threads/$threadId.tsx:1-165]()
- [web-app/src/lib/completion.ts:20-117]()
- [web-app/src/lib/messages.ts:17-143]()
- [web-app/src/lib/custom-chat-transport.ts:1-100]()

## ChatInput Component

The `ChatInput` container (`web-app/src/containers/ChatInput.tsx`) manages multi-modal input entry, attachments, prompt expansion references (`@path`), and agent modes.

### Multimodal Input Handling

`ChatInput` processes attachments using `newUserThreadContent` (`web-app/src/lib/completion.ts`), routing files into specific content types:

1.  **Images**: Converted to base64 data URLs and added as `ContentType.Image` parts. [web-app/src/lib/completion.ts:60-71]()
2.  **Audio/Video**: Included as `ContentType.InputAudio` and `ContentType.InputVideo` formats. [web-app/src/lib/completion.ts:73-95]()
3.  **Documents**: Evaluated for inline or embedding ingestion via `applyIngestionChoices` and injected into prompts. [web-app/src/lib/completion.ts:32-49]()

### Input State Management

- **Textarea**: Built using `react-textarea-autosize` for dynamic vertical scaling based on content. [web-app/src/containers/ChatInput.tsx:1-5]()
- **Scope Isolation**: Supports an optional `scopeKey` prop so independent surfaces (such as Cowork sessions) maintain isolated message queues and attachment states. [web-app/src/containers/ChatInput.tsx:131-162]()
- **Agent Integration**: Integrates with agent mode states (`useAgentMode`) and tool selection widgets (`DropdownToolsAvailable`). [web-app/src/containers/ChatInput.tsx:74-116]()

**Sources:**
- [web-app/src/containers/ChatInput.tsx:1-184]()
- [web-app/src/lib/completion.ts:20-117]()

## Message Rendering

Messages are rendered via the `MessageItem` component (`web-app/src/containers/MessageItem.tsx`), which processes individual parts of a `UIMessage`.

### MessageItem Structure

`MessageItem` inspects `message.parts` to render distinct content blocks:

| Part Type | Component / Logic | Behavior |
|-----------|-------------------|----------|
| **Text** | `RenderMarkdown` | Renders markdown output, supporting tables, LaTeX, and streaming elements. [web-app/src/containers/MessageItem.tsx:4-28]() |
| **Reasoning** | `ChainOfThoughtGroup` | Collapsible container displaying chain-of-thought tokens (DeepSeek/R1 thinking blocks). [web-app/src/containers/MessageItem.tsx:8-14]() |
| **Tool Invocations** | Tool UI elements | Displays tool call arguments, approval status (`pendingApprovals`), and outputs. [web-app/src/containers/MessageItem.tsx:156-176]() |
| **Citations** | `WebSourcesRow` / `RagCitation` | Renders grounded source citations for RAG or web search results. [web-app/src/containers/MessageItem.tsx:40-44]() |

### Actions and State Control

- **Regenerate / Continue / Edit / Delete**: Action handlers allow users to modify prompt text via `EditMessageDialog`, re-run completions, or delete message nodes. [web-app/src/containers/MessageItem.tsx:56-134]()
- **Pending Tool States**: Computes `hasPendingToolCall` to determine if a turn is awaiting tool execution outputs before final completion. [web-app/src/containers/MessageItem.tsx:156-167]()

**Sources:**
- [web-app/src/containers/MessageItem.tsx:1-178]()
- [web-app/src/lib/messages.ts:156-197]()

## Streaming Response & Custom Transport

The AI SDK interaction relies on `CustomChatTransport` (`web-app/src/lib/custom-chat-transport.ts`) which implements the `ChatTransport` interface to talk to local engines or remote API providers [web-app/src/lib/custom-chat-transport.ts:1-15]().

### Sampling Parameters & Model Configuration

`CustomChatTransport` extracts model sampling settings via `extractModelSamplingDefaults`, mapping temperature, top_k, top_p, and repeat penalties into chat completion request payloads while filtering out incompatible negative values [web-app/src/lib/custom-chat-transport.ts:140-205]().

```typescript
// Example sampling settings extraction logic in CustomChatTransport
const MODEL_SAMPLING_SETTING_KEYS = [
  'temperature',
  'top_k',
  'top_p',
  'min_p',
  'repeat_last_n',
  'repeat_penalty',
  'presence_penalty',
  'frequency_penalty',
] as const;
```

**Sources:**
- [web-app/src/lib/custom-chat-transport.ts:1-110]()
- [web-app/src/lib/custom-chat-transport.ts:140-205]()

## Token Speed Indicators and Sampler Controls

Performance metrics and generation statistics are visualized through specialized components.

### TokenSpeedIndicator

The `TokenSpeedIndicator` component (`web-app/src/containers/TokenSpeedIndicator.tsx`) tracks generation velocity (tokens per second) and total output tokens from message metadata [web-app/src/containers/TokenSpeedIndicator.tsx:17-52]().

- **Compact View**: Renders inline speed tags if `showTokenSpeed` is enabled in interface settings [web-app/src/containers/TokenSpeedIndicator.tsx:53-69]().
- **Popover Detail View**: Exposes a detailed popover breakdown showing generation speed (tps), prompt reading speed, and token counts [web-app/src/containers/TokenSpeedIndicator.tsx:71-106]().

**Sources:**
- [web-app/src/containers/TokenSpeedIndicator.tsx:1-109]()

---

# Page: Message Processing

# Message Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/llamacpp-extension/src/test/setup.ts](extensions/llamacpp-extension/src/test/setup.ts)
- [extensions/llamacpp-extension/src/util.test.ts](extensions/llamacpp-extension/src/util.test.ts)
- [extensions/llamacpp-extension/src/util.ts](extensions/llamacpp-extension/src/util.ts)
- [src-tauri/plugins/tauri-plugin-rag/src/commands.rs](src-tauri/plugins/tauri-plugin-rag/src/commands.rs)
- [src-tauri/plugins/tauri-plugin-rag/src/constants.rs](src-tauri/plugins/tauri-plugin-rag/src/constants.rs)
- [src-tauri/plugins/tauri-plugin-rag/src/lib.rs](src-tauri/plugins/tauri-plugin-rag/src/lib.rs)
- [src-tauri/plugins/tauri-plugin-rag/src/parser.rs](src-tauri/plugins/tauri-plugin-rag/src/parser.rs)
- [web-app/src/components/HtmlArtifact.tsx](web-app/src/components/HtmlArtifact.tsx)
- [web-app/src/components/WindowResizeGrips.tsx](web-app/src/components/WindowResizeGrips.tsx)
- [web-app/src/components/__tests__/HtmlArtifact.test.tsx](web-app/src/components/__tests__/HtmlArtifact.test.tsx)
- [web-app/src/components/ai-elements/__tests__/chain-of-thought.test.tsx](web-app/src/components/ai-elements/__tests__/chain-of-thought.test.tsx)
- [web-app/src/components/ai-elements/chain-of-thought.tsx](web-app/src/components/ai-elements/chain-of-thought.tsx)
- [web-app/src/components/ai-elements/reasoning-timeline.tsx](web-app/src/components/ai-elements/reasoning-timeline.tsx)
- [web-app/src/containers/RenderMarkdown.tsx](web-app/src/containers/RenderMarkdown.tsx)
- [web-app/src/containers/__tests__/RenderMarkdown.test.tsx](web-app/src/containers/__tests__/RenderMarkdown.test.tsx)
- [web-app/src/containers/__tests__/SetupScreen.test.tsx](web-app/src/containers/__tests__/SetupScreen.test.tsx)
- [web-app/src/hooks/__tests__/useAttachmentIngestionPrompt.test.ts](web-app/src/hooks/__tests__/useAttachmentIngestionPrompt.test.ts)
- [web-app/src/hooks/useAttachmentIngestionPrompt.ts](web-app/src/hooks/useAttachmentIngestionPrompt.ts)
- [web-app/src/lib/__tests__/attachmentProcessing.coverage.test.ts](web-app/src/lib/__tests__/attachmentProcessing.coverage.test.ts)
- [web-app/src/lib/__tests__/attachmentProcessing.test.ts](web-app/src/lib/__tests__/attachmentProcessing.test.ts)
- [web-app/src/lib/__tests__/chatFinish.test.ts](web-app/src/lib/__tests__/chatFinish.test.ts)
- [web-app/src/lib/__tests__/context-manager.test.ts](web-app/src/lib/__tests__/context-manager.test.ts)
- [web-app/src/lib/__tests__/custom-chat-transport-abort-load.test.ts](web-app/src/lib/__tests__/custom-chat-transport-abort-load.test.ts)
- [web-app/src/lib/__tests__/custom-chat-transport-prefix-stability.test.ts](web-app/src/lib/__tests__/custom-chat-transport-prefix-stability.test.ts)
- [web-app/src/lib/__tests__/message-branching.test.ts](web-app/src/lib/__tests__/message-branching.test.ts)
- [web-app/src/lib/__tests__/reasoning.test.ts](web-app/src/lib/__tests__/reasoning.test.ts)
- [web-app/src/lib/__tests__/tool-image-sentinel.test.ts](web-app/src/lib/__tests__/tool-image-sentinel.test.ts)
- [web-app/src/lib/__tests__/utils.test.ts](web-app/src/lib/__tests__/utils.test.ts)
- [web-app/src/lib/attachmentProcessing.ts](web-app/src/lib/attachmentProcessing.ts)
- [web-app/src/lib/context-manager.ts](web-app/src/lib/context-manager.ts)
- [web-app/src/lib/message-branching.ts](web-app/src/lib/message-branching.ts)
- [web-app/src/lib/providerCaps.ts](web-app/src/lib/providerCaps.ts)
- [web-app/src/lib/reasoning.ts](web-app/src/lib/reasoning.ts)
- [web-app/src/lib/tool-image-sentinel.ts](web-app/src/lib/tool-image-sentinel.ts)
- [web-app/src/lib/utils.ts](web-app/src/lib/utils.ts)
- [web-app/src/locales/ca/chat.json](web-app/src/locales/ca/chat.json)
- [web-app/src/locales/es/chat.json](web-app/src/locales/es/chat.json)
- [web-app/src/locales/fr/chat.json](web-app/src/locales/fr/chat.json)
- [web-app/src/locales/hi/chat.json](web-app/src/locales/hi/chat.json)
- [web-app/src/locales/it/chat.json](web-app/src/locales/it/chat.json)

</details>



## Purpose and Scope

This document details how Jan processes messages throughout the chat lifecycle, covering attachment ingestion (images, documents, and MCP tool media), inline versus embedding decisions, format conversions between `ThreadMessage` and `UIMessage`, message branching, prompt prefix stability across turns, and the markdown/artifact rendering pipeline.

For chat UI components, see [Chat Interface](5.1). For thread persistence and SQLite metadata, see [Thread and Project Management](5.3). For tool orchestration, see [Tool System](5.5).

---

## Attachment Processing (Images and Documents)

Jan processes user-uploaded files via `processAttachmentsForSend` in `web-app/src/lib/attachmentProcessing.ts` [web-app/src/lib/attachmentProcessing.ts:180-193](). Attachments are categorised as images, audio, video, or documents. Documents are parsed natively by the `tauri-plugin-rag` parser (`src-tauri/plugins/tauri-plugin-rag/src/parser.rs`), supporting formats ranging from PDF (`parse_pdf`) and Office documents (`parse_docx`, `parse_spreadsheet`) to source code and text files (`parse_document`) [src-tauri/plugins/tauri-plugin-rag/src/parser.rs:59-127]().

### Attachment Ingestion Architecture

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        A["User Attachment Input"]
        B["Document / Image / Media"]
        C["Ingestion Routing"]
    end

    subgraph "CodeEntitySpace"
        D["ChatInput.tsx"] --> E["processAttachmentsForSend() \n web-app/src/lib/attachmentProcessing.ts"]
        E --> F["parse_document() \n src-tauri/plugins/tauri-plugin-rag/src/parser.rs"]
        E --> G["encodeMcpToolImages() \n web-app/src/lib/tool-image-sentinel.ts"]
    end

    A --> D
    B --> E
    C --> E
```
**Sources:** [web-app/src/lib/attachmentProcessing.ts:180-193](), [src-tauri/plugins/tauri-plugin-rag/src/parser.rs:59-127](), [web-app/src/lib/tool-image-sentinel.ts:169-182]()

Tool-generated images (such as screenshots or media reads from Model Context Protocol servers) use an image sentinel encoding mechanism (`encodeToolImageSentinel` / `encodeMcpToolImages`) in `web-app/src/lib/tool-image-sentinel.ts` to pass base64 payloads safely as structured OpenAI-compatible `image_url` parts without bloating raw string outputs [web-app/src/lib/tool-image-sentinel.ts:24-182]().

**Sources:** [web-app/src/lib/attachmentProcessing.ts:180-193](), [src-tauri/plugins/tauri-plugin-rag/src/parser.rs:59-127](), [web-app/src/lib/tool-image-sentinel.ts:24-182]()

---

## Inline vs Embedding Decision

When handling documents, Jan evaluates whether to inject the document text directly into the prompt (**inline**) or process it into vector storage (**embeddings**) [web-app/src/lib/attachmentProcessing.ts:127-146]().

### Ingestion Decision Logic

- **Model Tool Support Check**: `parseModeForModel` enforces that if the selected model does not support tool calling (`modelSupportsTools: false`), documents must be parsed **inline**, because retrieval tools cannot be called to query a vector database [web-app/src/lib/attachmentProcessing.ts:143-146]().
- **Context Budget Evaluation**: `resolveAutoInlineBudget` calculates the dynamic token threshold based on the model's configured context window (`ctx_len`) and the user's auto-inline ratio [web-app/src/lib/attachmentProcessing.ts:98-119]().
- **User Prompting**: `needsIngestionChoice` determines if the user must explicitly pick inline vs. embeddings via `promptIngestionChoices` when 'auto' mode cannot decide based on size constraints [web-app/src/lib/attachmentProcessing.ts:127-135]().

```mermaid
flowchart TD
    Start["Document Attachment Added"] --> CheckTools{"Model Supports Tools?"}
    CheckTools -- "No" --> Inline["Force 'inline' Mode \n parseModeForModel()"]
    CheckTools -- "Yes" --> CheckBudget{"resolveAutoInlineBudget() \n Fits Context Budget?"}
    CheckBudget -- "Yes" --> Inline
    CheckBudget -- "No" --> CheckPref{"Parse Preference == 'auto'?"}
    CheckPref -- "Yes" --> Prompt["Prompt User Choice \n promptIngestionChoices()"]
    CheckPref -- "No" --> Embed["Use 'embeddings' Mode \n Vector DB Ingestion"]
    Prompt --> Apply["applyIngestionChoices()"]
```
**Sources:** [web-app/src/lib/attachmentProcessing.ts:98-179]()

---

## Format Conversion

Jan maps messages between internal storage formats and inference provider APIs:
- **`ThreadMessage`**: The persistent representation stored in SQLite [web-app/src/lib/messages.ts:2-7]().
- **`UIMessage`**: The reactive streaming format used by `@ai-sdk/react` [web-app/src/lib/messages.ts:203-286]().
- **`ChatCompletionMessageParam`**: The downstream inference request layout.

Conversion functions seamlessly translate between `ThreadMessage` and `UIMessage`, mapping `ContentType` elements (text, images, audio, video, reasoning, tool calls) into corresponding UI parts [web-app/src/lib/messages.ts:17-133](), [web-app/src/lib/messages.ts:203-286]().

**Sources:** [web-app/src/lib/messages.ts:2-133](), [web-app/src/lib/messages.ts:203-286]()

---

## Message Branching and Prefix Stability

Jan preserves **prefix stability** across consecutive chat turns to optimize KV-cache reuse in local inference engines like LlamaCPP [web-app/src/lib/__tests__/custom-chat-transport-prefix-stability.test.ts:181-208]().

### Prompt Prefix Construction
As tested in `custom-chat-transport-prefix-stability.test.ts`, `CustomChatTransport` guarantees that on subsequent turns:
1. **System Prompt**: Serialized byte-for-byte identically [web-app/src/lib/__tests__/custom-chat-transport-prefix-stability.test.ts:198-199]().
2. **Tool Definitions**: Frozen and ordered consistently for the thread's lifetime [web-app/src/lib/__tests__/custom-chat-transport-prefix-stability.test.ts:201-204]().
3. **Prior Turn History**: Re-serialized without mutation so the prefix matches prior requests precisely [web-app/src/lib/__tests__/custom-chat-transport-prefix-stability.test.ts:206-208]().

**Sources:** [web-app/src/lib/__tests__/custom-chat-transport-prefix-stability.test.ts:181-208]()

---

## Markdown and Artifact Rendering

Message output rendering is handled by `RenderMarkdown` in `web-app/src/containers/RenderMarkdown.tsx` [web-app/src/containers/RenderMarkdown.tsx:48-56]().

### Rendering Pipeline and Artifacts

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        A["Model Stream Output"]
        B["Markdown with LaTeX & Artifacts"]
    end

    subgraph "CodeEntitySpace"
        C["RenderMarkdown.tsx"] --> D["normalizeLatex() \n web-app/src/containers/RenderMarkdown.tsx"]
        D --> E["splitHtmlArtifacts() \n web-app/src/lib/utils.ts"]
        E --> F["Streamdown Renderer \n code / mermaid / cjk"]
        F --> G["StreamingCode Component"]
    end

    A --> C
    B --> C
```
**Sources:** [web-app/src/containers/RenderMarkdown.tsx:48-186](), [web-app/src/lib/utils.ts:86-121](), [web-app/src/lib/custom-chat-transport.ts:1-48]()

### Key Rendering Components

- **`normalizeLatex`**: Masks inline math expressions, escapes stray dollar signs preceding numbers (e.g., `$200`), and corrects emphasis flanking prior to remark-math parsing [web-app/src/containers/RenderMarkdown.tsx:115-186]().
- **`splitHtmlArtifacts`**: Extracts standalone HTML/SVG code blocks into isolated interactive preview artifacts while preserving standard Markdown streams [web-app/src/lib/utils.ts:86-121]().
- **`StreamingCode`**: Bypasses heavy Shiki syntax highlighting during active streaming tokens to prevent WebKitGTK frame drops, switching to full highlighting once streaming completes [web-app/src/containers/RenderMarkdown.tsx:68-94]().

**Sources:** [web-app/src/containers/RenderMarkdown.tsx:48-186](), [web-app/src/lib/utils.ts:86-121]()

---

# Page: Thread and Project Management

# Thread and Project Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/core/app/commands.rs](src-tauri/src/core/app/commands.rs)
- [src-tauri/src/core/app/constants.rs](src-tauri/src/core/app/constants.rs)
- [src-tauri/src/core/app/helpers.rs](src-tauri/src/core/app/helpers.rs)
- [src-tauri/src/core/app/mod.rs](src-tauri/src/core/app/mod.rs)
- [src-tauri/src/core/filesystem/commands.rs](src-tauri/src/core/filesystem/commands.rs)
- [src-tauri/src/core/filesystem/models.rs](src-tauri/src/core/filesystem/models.rs)
- [src-tauri/src/core/threads/commands.rs](src-tauri/src/core/threads/commands.rs)
- [src-tauri/src/core/threads/db.rs](src-tauri/src/core/threads/db.rs)
- [src-tauri/src/core/threads/helpers.rs](src-tauri/src/core/threads/helpers.rs)
- [src-tauri/src/core/threads/mod.rs](src-tauri/src/core/threads/mod.rs)
- [src-tauri/src/core/threads/tests.rs](src-tauri/src/core/threads/tests.rs)
- [web-app/src/components/left-sidebar/NavChats.tsx](web-app/src/components/left-sidebar/NavChats.tsx)
- [web-app/src/components/left-sidebar/NavProjects.tsx](web-app/src/components/left-sidebar/NavProjects.tsx)
- [web-app/src/containers/ProjectFiles.tsx](web-app/src/containers/ProjectFiles.tsx)
- [web-app/src/containers/__tests__/ProjectFiles.test.tsx](web-app/src/containers/__tests__/ProjectFiles.test.tsx)
- [web-app/src/containers/dialogs/AddProjectDialog.tsx](web-app/src/containers/dialogs/AddProjectDialog.tsx)
- [web-app/src/containers/dialogs/DeleteAllThreadsDialog.tsx](web-app/src/containers/dialogs/DeleteAllThreadsDialog.tsx)
- [web-app/src/containers/dialogs/DeleteMessageDialog.tsx](web-app/src/containers/dialogs/DeleteMessageDialog.tsx)
- [web-app/src/containers/dialogs/DeleteProjectDialog.tsx](web-app/src/containers/dialogs/DeleteProjectDialog.tsx)
- [web-app/src/containers/dialogs/EditMessageDialog.tsx](web-app/src/containers/dialogs/EditMessageDialog.tsx)
- [web-app/src/containers/dialogs/FactoryResetDialog.tsx](web-app/src/containers/dialogs/FactoryResetDialog.tsx)
- [web-app/src/containers/dialogs/MessageMetadataDialog.tsx](web-app/src/containers/dialogs/MessageMetadataDialog.tsx)
- [web-app/src/containers/dialogs/RenameThreadDialog.tsx](web-app/src/containers/dialogs/RenameThreadDialog.tsx)
- [web-app/src/hooks/__tests__/useMessages.test.ts](web-app/src/hooks/__tests__/useMessages.test.ts)
- [web-app/src/hooks/useMessages.ts](web-app/src/hooks/useMessages.ts)
- [web-app/src/hooks/useThreadManagement.ts](web-app/src/hooks/useThreadManagement.ts)
- [web-app/src/lib/__tests__/extension.test.ts](web-app/src/lib/__tests__/extension.test.ts)
- [web-app/src/lib/extension.ts](web-app/src/lib/extension.ts)
- [web-app/src/providers/ExtensionProvider.tsx](web-app/src/providers/ExtensionProvider.tsx)
- [web-app/src/providers/__tests__/DataProvider.test.tsx](web-app/src/providers/__tests__/DataProvider.test.tsx)
- [web-app/src/routes/__tests__/__root.test.tsx](web-app/src/routes/__tests__/__root.test.tsx)
- [web-app/src/routes/__tests__/index.test.tsx](web-app/src/routes/__tests__/index.test.tsx)
- [web-app/src/routes/project/$projectId.tsx](web-app/src/routes/project/$projectId.tsx)
- [web-app/src/services/__tests__/app.test.ts](web-app/src/services/__tests__/app.test.ts)
- [web-app/src/services/__tests__/threads.test.ts](web-app/src/services/__tests__/threads.test.ts)
- [web-app/src/services/app/__tests__/tauri.coverage.test.ts](web-app/src/services/app/__tests__/tauri.coverage.test.ts)
- [web-app/src/services/app/default.ts](web-app/src/services/app/default.ts)
- [web-app/src/services/app/tauri.ts](web-app/src/services/app/tauri.ts)
- [web-app/src/services/app/types.ts](web-app/src/services/app/types.ts)
- [web-app/src/services/dialog/tauri.ts](web-app/src/services/dialog/tauri.ts)
- [web-app/src/services/projects/default.ts](web-app/src/services/projects/default.ts)
- [web-app/src/services/projects/types.ts](web-app/src/services/projects/types.ts)
- [web-app/src/services/threads/default.ts](web-app/src/services/threads/default.ts)
- [web-app/src/utils/blurSupport.ts](web-app/src/utils/blurSupport.ts)

</details>



## Purpose and Scope

This document describes the thread and project management system in Jan, which organizes conversations into threads and groups threads into projects. This includes data models, state management, lifecycle operations, thread artifact cleanup, project file processing, and multi-platform storage backend handling (file-based storage on desktop vs. SQLite on mobile platforms).

For message content and chat interactions, see [Chat System](). For thread creation during chat sessions, see [Message Processing]().

---

## Data Models

### Thread Data Structure

Threads represent individual conversations. Each thread contains messages, model configurations, and organizational metadata.

```mermaid
graph TB
    subgraph "Thread Type Definition"
        Thread["Thread"]
        Thread --> id["id: string"]
        Thread --> title["title: string"]
        Thread --> updated["updated: number<br/>(Unix timestamp)"]
        Thread --> model["model: ThreadModel"]
        Thread --> assistants["assistants: Assistant[]"]
        Thread --> isFavorite["isFavorite: boolean"]
        Thread --> metadata["metadata: object"]
    end
    
    subgraph "ThreadModel"
        model --> provider["provider: string<br/>(e.g. 'llamacpp')"]
        model --> modelId["id: string<br/>(model identifier)"]
    end
    
    subgraph "Metadata Fields"
        metadata --> project["project?: ProjectMetadata"]
        metadata --> isTemporary["isTemporary?: boolean"]
        metadata --> order["order?: number"]
        metadata --> is_favorite["is_favorite?: boolean"]
    end
    
    subgraph "ProjectMetadata"
        project --> projectId["id: string"]
        project --> projectName["name: string"]
        project --> projectUpdated["updated_at: number"]
    end
```

**Sources:**
- `web-app/src/services/threads/default.ts:10-75` [web-app/src/services/threads/default.ts:10-75]()
- `src-tauri/src/core/threads/tests.rs:44-53` [src-tauri/src/core/threads/tests.rs:44-53]()

### Project Data Structure

Projects (managed via `ThreadFolder` objects) group related threads together and can be assigned specific assistants.

```mermaid
graph TB
    subgraph "ThreadFolder Type"
        Folder["ThreadFolder"]
        Folder --> folderId["id: string"]
        Folder --> folderName["name: string"]
        Folder --> created["created_at: number"]
        Folder --> updated["updated_at: number"]
        Folder --> assistantId["assistantId?: string"]
    end
    
    subgraph "Relationship to Threads"
        Folder -.-> Thread1["Thread 1<br/>metadata.project.id = folder.id"]
        Folder -.-> Thread2["Thread 2<br/>metadata.project.id = folder.id"]
        Folder -.-> Thread3["Thread 3<br/>metadata.project.id = folder.id"]
    end
    
    note1["Projects don't store thread references.<br/>Threads reference projects via metadata."]
```

**Sources:**
- `web-app/src/routes/project/$projectId.tsx:34-60` [web-app/src/routes/project/$projectId.tsx:34-60]()

---

## State Management Architecture

### Zustand Store Organization

State management relies on Zustand stores bridged to the extension layer via `DefaultThreadsService` and the Service Hub.

```mermaid
graph TB
    subgraph "Code Entity Space"
        ThreadsStore["useThreads (Zustand Store)"]
        MessagesStore["useMessages"]
        ThreadsService["DefaultThreadsService"]
        ConversationalExt["ConversationalExtension"]
    end
    
    ThreadsStore -.->|Calls| ThreadsService
    ThreadsService -->|Invokes| ConversationalExt
    
    style ThreadsStore fill:#f5f5f5
    style ThreadsService fill:#f5f5f5
    style ConversationalExt fill:#f5f5f5
```

**Sources:**
- `web-app/src/services/threads/default.ts:24-158` [web-app/src/services/threads/default.ts:24-158]()
- `web-app/src/hooks/useMessages.ts:15-96` [web-app/src/hooks/useMessages.ts:15-96]()

### Thread Store Operations

| Operation | Function | Description |
|-----------|----------|-------------|
| Create | `createThread(...)` | Creates new thread with model and optional assistant/project metadata |
| Read | `getThreadById(threadId)` | Gets specific thread by ID from local state |
| Update | `updateThread(threadId, updates)` | Partial update of thread properties and persistence |
| Rename | `renameThread(threadId, newTitle)` | Updates thread title and rebuilds search index |
| Delete | `deleteThread(threadId)` | Deletes single thread and cleans up associated vector collections |
| Delete All | `deleteAllThreads()` | Deletes non-favorite, non-project threads |
| Favorite | `toggleFavorite(threadId)` | Toggles `isFavorite` status and updates backend |
| Search | `getFilteredThreads(searchTerm)` | Searches threads using `Fzf` index |

**Sources:**
- `web-app/src/services/threads/default.ts:78-157` [web-app/src/services/threads/default.ts:78-157]()

---

## Thread Lifecycle and Storage

### Thread Persistence (Multi-Platform)

Jan implements a dual-storage strategy. Desktop platforms use file-based storage (`thread.json` and `messages.jsonl`), while mobile platforms (Android/iOS) utilize SQLite (`db::db_create_thread`, `db::db_list_threads`, etc.) determined by `should_use_sqlite()`.

```mermaid
graph TB
    subgraph "Code Entity Space"
        Cmd["create_thread / modify_thread<br/>(src-tauri/src/core/threads/commands.rs)"]
        Check["should_use_sqlite()<br/>(src-tauri/src/core/threads/helpers.rs)"]
        SqliteHandler["db::db_create_thread<br/>(src-tauri/src/core/threads/db.rs)"]
        FileHandler["fs::write(path, data)<br/>(src-tauri/src/core/threads/commands.rs)"]
    end
    
    Cmd --> Check
    Check -- "true (Mobile)" --> SqliteHandler
    Check -- "false (Desktop)" --> FileHandler
```

**Sources:**
- `src-tauri/src/core/threads/commands.rs:23-117` [src-tauri/src/core/threads/commands.rs:23-117]()
- `src-tauri/src/core/threads/tests.rs:185-205` [src-tauri/src/core/threads/tests.rs:185-205]()

---

## Project Management

### Project Operations and Files

Projects are managed via `useThreadManagement` and support RAG file processing using `tauri-plugin-rag`. Users can upload documents (PDF, DOCX, code files, TXT) which are parsed and indexed into vector database collections.

```mermaid
sequenceDiagram
    participant UI as "Project Route ($projectId.tsx)"
    participant Hook as "useThreadManagement"
    participant Threads as "useThreads"
    
    UI->>Hook: updateFolder(id, name, assistantId)
    UI->>Threads: deleteAllThreadsByProject(projectId)
    Threads->>Threads: Filter and delete associated threads
```

**Sources:**
- `web-app/src/routes/project/$projectId.tsx:34-71` [web-app/src/routes/project/$projectId.tsx:34-71]()
- `web-app/src/containers/ProjectFiles.tsx:255-280` [web-app/src/containers/ProjectFiles.tsx:255-280]()

---

## Vector DB and Artifact Cleanup

When a thread or project is deleted, Jan invokes cleanup routines to remove file-system directories or SQLite rows along with associated vector database collections (`attachments_{threadId}`), preventing orphaned data.

```mermaid
graph LR
    deleteThread["delete_thread(thread_id)<br/>(src-tauri/src/core/threads/commands.rs)"] --> removeDir["fs::remove_dir_all(thread_dir)"]
    deleteThread -.->|"Client-side cleanup"| vecExt["VectorDBExtension.deleteCollection()"]
```

**Sources:**
- `src-tauri/src/core/threads/commands.rs:119-137` [src-tauri/src/core/threads/commands.rs:119-137]()
- `web-app/src/services/threads/default.ts:148-157` [web-app/src/services/threads/default.ts:148-157]()

---

# Page: Assistant System

# Assistant System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/assistant-extension/src/index.ts](extensions/assistant-extension/src/index.ts)
- [extensions/conversational-extension/src/index.ts](extensions/conversational-extension/src/index.ts)
- [web-app/src/components/__tests__/AssistantsMenu.test.tsx](web-app/src/components/__tests__/AssistantsMenu.test.tsx)
- [web-app/src/components/ui/dropdown-menu.tsx](web-app/src/components/ui/dropdown-menu.tsx)
- [web-app/src/containers/dialogs/AddEditAssistant.tsx](web-app/src/containers/dialogs/AddEditAssistant.tsx)
- [web-app/src/hooks/__tests__/useAssistant.test.ts](web-app/src/hooks/__tests__/useAssistant.test.ts)
- [web-app/src/hooks/useAssistant.ts](web-app/src/hooks/useAssistant.ts)
- [web-app/src/lib/predefinedParams.ts](web-app/src/lib/predefinedParams.ts)
- [web-app/src/locales/de-DE/assistants.json](web-app/src/locales/de-DE/assistants.json)
- [web-app/src/locales/en/assistants.json](web-app/src/locales/en/assistants.json)
- [web-app/src/locales/id/assistants.json](web-app/src/locales/id/assistants.json)
- [web-app/src/locales/vn/assistants.json](web-app/src/locales/vn/assistants.json)
- [web-app/src/locales/zh-CN/assistants.json](web-app/src/locales/zh-CN/assistants.json)
- [web-app/src/locales/zh-TW/assistants.json](web-app/src/locales/zh-TW/assistants.json)
- [web-app/src/routes/settings/assistant.tsx](web-app/src/routes/settings/assistant.tsx)
- [web-app/src/types/threads.d.ts](web-app/src/types/threads.d.ts)
- [web-app/src/utils/formatDate.ts](web-app/src/utils/formatDate.ts)

</details>



The Assistant System provides configurable AI personas that define how the application's AI models respond to user queries [web-app/src/types/threads.d.ts:57-66](). Each assistant encapsulates a display identity (`name`, `avatar`, `description`) [web-app/src/types/threads.d.ts:57-66](), behavioral system prompts (`instructions`) [web-app/src/types/threads.d.ts:63](), and model runtime parameters (`parameters`) [web-app/src/types/threads.d.ts:64](). Users can instantiate specialized AI agents for distinct workflows, manage them via the UI settings route [web-app/src/routes/settings/assistant.tsx:27-29](), and persist them through the extension filesystem layer [extensions/assistant-extension/src/index.ts:18-20]().

---

## 1. Data Model and Abstraction

An `Assistant` entity is modeled as a TypeScript type defining the schema for persistent assistant definitions across the application [web-app/src/types/threads.d.ts:57-66]():

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Unique identifier for the assistant instance [web-app/src/types/threads.d.ts:59]() |
| `name` | `string` | Human-readable display name [web-app/src/types/threads.d.ts:60]() |
| `avatar` | `string?` | Emoji or image resource string for visual rendering [web-app/src/types/threads.d.ts:58]() |
| `description` | `string?` | Optional descriptive summary of the assistant's scope [web-app/src/types/threads.d.ts:62]() |
| `instructions` | `string` | System instructions or prompt payload injected during inference [web-app/src/types/threads.d.ts:63]() |
| `parameters` | `Record<string, unknown>` | Key-value dictionary of inference sampling parameters (e.g., `temperature`, `top_k`) [web-app/src/types/threads.d.ts:64]() |
| `created_at` | `number` | Creation timestamp epoch [web-app/src/types/threads.d.ts:61]() |

The system ships with a built-in default assistant (`defaultAssistant`) defined in `web-app/src/hooks/useAssistant.ts` [web-app/src/hooks/useAssistant.ts:30-56](), which includes professional tool-calling system instructions and default parameters (`temperature: 0.7`, `top_k: 20`, `top_p: 0.8`, `repeat_penalty: 1.12`) [extensions/assistant-extension/src/index.ts:28-36]().

Title: AssistantDataModelToCodeMapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User Persona"] --> B["System Instructions"]
        A --> C["Inference Hyperparameters"]
    end
    
    subgraph "CodeEntitySpace"
        B --> D["Assistant.instructions<br/>web-app/src/types/threads.d.ts"]
        C --> E["Assistant.parameters<br/>web-app/src/types/threads.d.ts"]
        D --> F["JanAssistantExtension<br/>extensions/assistant-extension/src/index.ts"]
        E --> G["ParamDef<br/>web-app/src/lib/predefinedParams.ts"]
    end
```

Sources: [web-app/src/types/threads.d.ts:57-66](), [extensions/assistant-extension/src/index.ts:28-36](), [web-app/src/lib/predefinedParams.ts:51-68]()

---

## 2. System Architecture and Storage

The assistant subsystem spans across the React UI, a Zustand state store, a core service broker (`ServiceHub`), and a disk-backed extension layer (`JanAssistantExtension`) [extensions/assistant-extension/src/index.ts:10-12]().

Title: AssistantSystemArchitecture
```mermaid
graph TB
    subgraph "UI_Layer"
        UI1["AddEditAssistant<br/>web-app/src/containers/dialogs/AddEditAssistant.tsx"]
        UI2["AssistantSettingsRoute<br/>web-app/src/routes/settings/assistant.tsx"]
    end

    subgraph "State_Management"
        Store["useAssistant<br/>web-app/src/hooks/useAssistant.ts"]
        LocalStorage["localStorage<br/>lastUsedAssistant / defaultAssistantId"]
    end

    subgraph "Service_Hub"
        ServiceHub["ServiceHub.assistants()<br/>@janhq/core"]
    end

    subgraph "Extension_Layer"
        Ext["JanAssistantExtension<br/>extensions/assistant-extension/src/index.ts"]
        Mig["runMigrations()<br/>extensions/assistant-extension/src/index.ts"]
    end

    subgraph "Persistence_Storage"
        FS["FileSystem<br/>file://assistants/{id}/assistant.json"]
        Ver["MigrationVersion<br/>file://assistants/.migration_version"]
    end

    UI1 --> Store
    UI2 --> Store
    Store --> LocalStorage
    Store --> ServiceHub
    ServiceHub --> Ext
    Ext --> Mig
    Mig --> Ver
    Ext --> FS
```

Assistants are persisted under the virtual filesystem path `file://assistants/` [extensions/assistant-extension/src/index.ts:18-20](). Each assistant record is isolated in its own subdirectory containing an `assistant.json` file [extensions/assistant-extension/src/index.ts:120-124]().

Sources: [extensions/assistant-extension/src/index.ts:10-12](), [web-app/src/hooks/useAssistant.ts:113-204](), [web-app/src/routes/settings/assistant.tsx:27-29]()

---

## 3. Assistant Switching and State Management

State operations are managed via the Zustand store `useAssistant` [web-app/src/hooks/useAssistant.ts:113-204](). The store maintains the list of active assistants, the `currentAssistant`, and the `defaultAssistantId` [web-app/src/hooks/useAssistant.ts:6-20]().

### Key Store Actions
- **`addAssistant(assistant)`**: Appends an assistant to local state and triggers `ServiceHub.assistants().createAssistant()` [web-app/src/hooks/useAssistant.ts:115-123]().
- **`updateAssistant(assistant)`**: Updates matching records in state and synchronizes `currentAssistant` if active [web-app/src/hooks/useAssistant.ts:124-143]().
- **`deleteAssistant(id)`**: Deletes the assistant record from disk and handles fallback behaviors if the deleted entity was the `currentAssistant` or `defaultAssistantId` [web-app/src/hooks/useAssistant.ts:144-171]().
- **`setDefaultAssistant(id)`**: Persists the preferred default assistant ID to `localStorage` under `localStorageKey.defaultAssistantId` [web-app/src/hooks/useAssistant.ts:90-101,172-182]().
- **`setCurrentAssistant(assistant)`**: Updates the active conversation context assistant and records the choice in `localStorage` under `localStorageKey.lastUsedAssistant` [web-app/src/hooks/useAssistant.ts:22-28,183-191]().

Sources: [web-app/src/hooks/useAssistant.ts:6-20](), [web-app/src/hooks/useAssistant.ts:113-204]()

---

## 4. User Interface: Dialogs and Settings

### AddEditAssistant Dialog
The `AddEditAssistant` component provides a form modal to create or update an assistant's attributes [web-app/src/containers/dialogs/AddEditAssistant.tsx:31-37](). It incorporates:
- An avatar picker integrated with `EmojiPicker` and `AvatarEmoji` [web-app/src/containers/dialogs/AddEditAssistant.tsx:182-205]().
- Text inputs for name and description validation (`nameError`) [web-app/src/containers/dialogs/AddEditAssistant.tsx:40-43,145-149]().
- System instruction textareas with date token hints (`{{current_date}}`) [web-app/src/containers/dialogs/AddEditAssistant.tsx:44-46](), [web-app/src/locales/en/assistants.json:33]().
- Parameter configuration rendering via the `ParametersSection` container driven by `ParamDef` definitions [web-app/src/containers/dialogs/AddEditAssistant.tsx:15,54-56](), [web-app/src/lib/predefinedParams.ts:51-68]().

### Settings Management Route
The settings view at `web-app/src/routes/settings/assistant.tsx` renders all available assistants sorted by creation timestamp [web-app/src/routes/settings/assistant.tsx:27-29,69](), offering UI hooks to designate default assistants or invoke edit/delete flows [web-app/src/routes/settings/assistant.tsx:46-67,103-138]().

Sources: [web-app/src/containers/dialogs/AddEditAssistant.tsx:31-37](), [web-app/src/routes/settings/assistant.tsx:27-29](), [web-app/src/lib/predefinedParams.ts:51-68]()

---

## 5. Data Migration System

`JanAssistantExtension` executes a versioned migration lifecycle on initialization (`onLoad`) to ensure backward compatibility of assistant definitions stored on disk [extensions/assistant-extension/src/index.ts:17-23](). Migration states are tracked in `file://assistants/.migration_version` [extensions/assistant-extension/src/index.ts:12]().

Title: AssistantMigrationFlow
```mermaid
graph LR
    A["JanAssistantExtension.onLoad()<br/>extensions/assistant-extension/src/index.ts"] --> B["getCurrentMigrationVersion()<br/>extensions/assistant-extension/src/index.ts"]
    B --> C{"Version < 1?"}
    C -- "Yes" --> D["migrateAssistantInstructions()<br/>extensions/assistant-extension/src/index.ts"]
    D --> E["saveMigrationVersion(1)"]
    C -- "No" --> F{"Version < 2?"}
    E --> F
    F -- "Yes" --> G["migrateToMenloInstructions()<br/>extensions/assistant-extension/src/index.ts"]
    G --> H["saveMigrationVersion(2)"]
    F -- "No" --> I{"Version < 3?"}
    H --> I
    I -- "Yes" --> J["migrateStripIdentityPreamble()<br/>extensions/assistant-extension/src/index.ts"]
    J --> K["saveMigrationVersion(3)"]
    I -- "No" --> L["Read Assistants from Disk"]
    K --> L
```

### Migration Version Stages
- **Migration v1**: Updates legacy instruction strings starting with `You are a helpful AI assistant.` to the Jan identity format [extensions/assistant-extension/src/index.ts:100-137]().
- **Migration v2**: Upgrades instructions to the Menlo Research prompt template and injects baseline sampling parameters (`temperature`, `top_k`, `top_p`, `repeat_penalty`) [extensions/assistant-extension/src/index.ts:142-187]().
- **Migration v3**: Strips redundant identity preambles from default assistant configurations to optimize token contexts [extensions/assistant-extension/src/index.ts:86-90]().

Sources: [extensions/assistant-extension/src/index.ts:11-12](), [extensions/assistant-extension/src/index.ts:71-95](), [extensions/assistant-extension/src/index.ts:100-187]()

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/browser/extensions/mcp.ts](core/src/browser/extensions/mcp.ts)
- [core/src/types/mcp/mcpEntity.ts](core/src/types/mcp/mcpEntity.ts)
- [core/src/types/mcp/mcpInterface.ts](core/src/types/mcp/mcpInterface.ts)
- [docs/src/pages/changelog/2026-07-21-jan-v0.8.4.mdx](docs/src/pages/changelog/2026-07-21-jan-v0.8.4.mdx)
- [docs/src/pages/docs/desktop/_assets/web-search-settings.png](docs/src/pages/docs/desktop/_assets/web-search-settings.png)
- [docs/src/pages/docs/desktop/_assets/web-search-toggle.png](docs/src/pages/docs/desktop/_assets/web-search-toggle.png)
- [docs/src/pages/docs/desktop/web-search.mdx](docs/src/pages/docs/desktop/web-search.mdx)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/hooks.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/hooks.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/plugin_tools.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/plugin_tools.rs)
- [web-app/src/components/ai-elements/tool.tsx](web-app/src/components/ai-elements/tool.tsx)
- [web-app/src/components/ui/button-group.tsx](web-app/src/components/ui/button-group.tsx)
- [web-app/src/components/ui/button.tsx](web-app/src/components/ui/button.tsx)
- [web-app/src/components/ui/dialog.tsx](web-app/src/components/ui/dialog.tsx)
- [web-app/src/components/ui/sidebar.tsx](web-app/src/components/ui/sidebar.tsx)
- [web-app/src/containers/DropdownToolsAvailable.tsx](web-app/src/containers/DropdownToolsAvailable.tsx)
- [web-app/src/containers/__tests__/ThreadList.test.tsx](web-app/src/containers/__tests__/ThreadList.test.tsx)
- [web-app/src/containers/dialogs/AddProviderDialog.tsx](web-app/src/containers/dialogs/AddProviderDialog.tsx)
- [web-app/src/containers/dialogs/DeleteThreadDialog.tsx](web-app/src/containers/dialogs/DeleteThreadDialog.tsx)
- [web-app/src/containers/dialogs/JanBrowserExtensionDialog.tsx](web-app/src/containers/dialogs/JanBrowserExtensionDialog.tsx)
- [web-app/src/containers/dynamicControllerSetting/InputControl.tsx](web-app/src/containers/dynamicControllerSetting/InputControl.tsx)
- [web-app/src/containers/message/AgentToolWidget.tsx](web-app/src/containers/message/AgentToolWidget.tsx)
- [web-app/src/containers/message/ChainOfThoughtGroup.tsx](web-app/src/containers/message/ChainOfThoughtGroup.tsx)
- [web-app/src/hooks/__tests__/use-chat.test.ts](web-app/src/hooks/__tests__/use-chat.test.ts)
- [web-app/src/hooks/__tests__/useThreads.coverage.test.ts](web-app/src/hooks/__tests__/useThreads.coverage.test.ts)
- [web-app/src/hooks/__tests__/useToolCallRuntime.test.ts](web-app/src/hooks/__tests__/useToolCallRuntime.test.ts)
- [web-app/src/hooks/useJanBrowserExtension.ts](web-app/src/hooks/useJanBrowserExtension.ts)
- [web-app/src/hooks/useToolApproval.ts](web-app/src/hooks/useToolApproval.ts)
- [web-app/src/hooks/useToolAvailable.ts](web-app/src/hooks/useToolAvailable.ts)
- [web-app/src/hooks/useToolCallRuntime.ts](web-app/src/hooks/useToolCallRuntime.ts)
- [web-app/src/hooks/useTools.ts](web-app/src/hooks/useTools.ts)
- [web-app/src/hooks/useWebSearchConfig.ts](web-app/src/hooks/useWebSearchConfig.ts)
- [web-app/src/lib/__tests__/custom-chat-transport-turn-model.test.ts](web-app/src/lib/__tests__/custom-chat-transport-turn-model.test.ts)
- [web-app/src/lib/__tests__/modelCompatibility.test.ts](web-app/src/lib/__tests__/modelCompatibility.test.ts)
- [web-app/src/lib/__tests__/models.test.ts](web-app/src/lib/__tests__/models.test.ts)
- [web-app/src/lib/__tests__/webSearchTool.test.ts](web-app/src/lib/__tests__/webSearchTool.test.ts)
- [web-app/src/lib/models.ts](web-app/src/lib/models.ts)
- [web-app/src/lib/thread-title-summarizer.ts](web-app/src/lib/thread-title-summarizer.ts)
- [web-app/src/lib/toolPresentation.ts](web-app/src/lib/toolPresentation.ts)
- [web-app/src/lib/webSearchTool.ts](web-app/src/lib/webSearchTool.ts)
- [web-app/src/locales/en/provider.json](web-app/src/locales/en/provider.json)
- [web-app/src/routes/settings/providers/index.tsx](web-app/src/routes/settings/providers/index.tsx)

</details>



## Purpose and Scope

The Tool System enables Jan's AI models to execute external functions during chat interactions. It provides a unified framework for discovering, managing, and executing tools from multiple primary sources: Model Context Protocol (MCP) servers, built-in Web Search (`web_search` and `web_fetch`), and RAG (Retrieval-Augmented Generation) sources. This document details the tool execution architecture, discovery mechanisms, tool presentation widgets, approval workflows, and runtime state management.

---

## Architecture Overview

The tool system bridges the natural language output space of the LLM with the code entity space of local services, extensions, and remote APIs.

Title: "ToolSystemArchitecture"
```mermaid
graph TB
    subgraph "ToolSources [Code Entity Space]"
        MCPExtension["MCPExtension<br/>(MCP Servers)"]
        WebSearchTool["webSearchTool.ts<br/>(Built-in Search)"]
        RAGService["RAGService<br/>(RAG Tools)"]
    end
    
    subgraph "DiscoveryAndOrchestration"
        useTools["useTools Hook<br/>(Orchestrator)"]
        mcpOrchestrator["mcpOrchestrator<br/>(Cache & Routing)"]
        ServiceHub["ServiceHub<br/>(mcp, rag methods)"]
    end
    
    subgraph "StateManagement"
        useAppState["useAppState<br/>(tools, mcpToolNames, ragToolNames)"]
        useToolAvailable["useToolAvailable<br/>(Global Filtering)"]
        useToolApproval["useToolApproval<br/>(Approval Store)"]
    end
    
    subgraph "TransportAndExecution"
        CustomChatTransport["CustomChatTransport<br/>(Tool Merging)"]
        useChat["useChat Hook<br/>(AI SDK Wrapper)"]
        ToolUI["tool.tsx<br/>(UI Elements)"]
        ThreadDetail["$threadId.tsx<br/>(Execution Loop)"]
    end

    MCPExtension --> ServiceHub
    WebSearchTool --> useTools
    RAGService --> ServiceHub
    ServiceHub --> useTools
    useTools --> mcpOrchestrator
    useTools --> useAppState
    useAppState --> CustomChatTransport
    useToolAvailable --> CustomChatTransport
    CustomChatTransport --> useChat
    useChat --> ToolUI
    ThreadDetail --> useToolApproval
```
Sources: [web-app/src/hooks/useTools.ts:10-75](), [web-app/src/routes/threads/$threadId.tsx:164-211](), [web-app/src/hooks/useToolApproval.ts:6-24](), [web-app/src/components/ai-elements/tool.tsx:72-122](), [docs/src/pages/docs/desktop/web-search.mdx:24-30]()

---

## Tool Discovery and Sources

Tools are dynamically discovered across three distinct subsystems before being advertised to models during inference:

1. **MCP Tools**: Discovered via the `mcp()` service interface in `ServiceHub`. The `useTools` hook queries active MCP connections and caches definitions [web-app/src/hooks/useTools.ts:31-37]().
2. **Web Search Tools**: Built-in native tools (`web_search` and `web_fetch`) that operate without requiring external MCP servers [docs/src/pages/docs/desktop/web-search.mdx:24-26](). Backed by providers like Exa, Tavily, SearXNG, or You.com [docs/src/pages/docs/desktop/web-search.mdx:69-79]().
3. **RAG Tools**: Discovered via the `rag()` service. If a RAG tool name conflicts with an MCP tool name, the MCP tool takes precedence and shadows the RAG tool [web-app/src/hooks/useTools.ts:41-47]().

Title: "ToolDiscoveryPipeline"
```mermaid
sequenceDiagram
    participant Hook as useTools
    participant Hub as ServiceHub
    participant State as useAppState
    participant WebSearch as webSearchTool
    
    Hook->>Hub: mcp().getTools()
    Hub-->>Hook: MCPTool[]
    Hook->>WebSearch: getWebSearchTools()
    WebSearch-->>Hook: WebTool[]
    Hook->>Hub: rag().getToolNames()
    Hub-->>Hook: string[] (RAG tool names)
    
    Hook->>State: updateTools(combinedTools)
    Hook->>State: updateMcpToolNames(mcpNames)
    Hook->>State: updateRagToolNames(ragOnly)
```
Sources: [web-app/src/hooks/useTools.ts:16-58](), [docs/src/pages/docs/desktop/web-search.mdx:24-43]()

---

## Tool Registration and Filtering

### Availability and UI Controls
The user manages global tool availability through `DropdownToolsAvailable` and `useToolAvailable` [web-app/src/containers/DropdownToolsAvailable.tsx:44-53](), [web-app/src/hooks/useToolAvailable.ts:31]().

- **Composite Keys**: Tools are uniquely identified across servers using `serverName::toolName` composite keys via `createToolKey` [web-app/src/hooks/useToolAvailable.ts:7-8]().
- **Global State**: The `useToolAvailable` store persists disabled tools globally using `backendStorage` [web-app/src/hooks/useToolAvailable.ts:31-67](). Version 2 of the store collapsed per-thread overrides into a unified global configuration [web-app/src/hooks/useToolAvailable.ts:68-88]().
- **Server-level Toggling**: Users can enable or disable all tools associated with a specific MCP server at once [web-app/src/containers/DropdownToolsAvailable.tsx:59-68]().

Sources: [web-app/src/containers/DropdownToolsAvailable.tsx:44-97](), [web-app/src/hooks/useToolAvailable.ts:1-92]()

---

## Tool Execution and Approval Workflow

Tool execution implements a Human-in-the-Loop security pattern.

### Approval Logic
The `useToolApproval` Zustand store maintains trust boundaries across conversations [web-app/src/hooks/useToolApproval.ts:6-24]().
- **Thread Approval**: `approveToolForThread` grants execution permission for a tool within a specific thread ID [web-app/src/hooks/useToolApproval.ts:34-44]().
- **Server Trust**: `approveServer` trusts an entire MCP server globally [web-app/src/hooks/useToolApproval.ts:46-52]().
- **Global Approval**: `approveToolEverywhere` bypasses prompts for specific tool names across all threads [web-app/src/hooks/useToolApproval.ts:54-60]().

Title: "ToolApprovalAndExecution"
```mermaid
sequenceDiagram
    participant Model as AI Model
    participant Detail as ThreadDetail ($threadId.tsx)
    participant Store as useToolApproval
    participant UI as Tool Component (tool.tsx)
    
    Model->>Detail: Tool Call (tool_call_id)
    Detail->>Store: isToolApproved(threadId, toolName, serverName)
    alt Not Approved
        Detail->>UI: Render ToolApprovalActions (ShieldAlertIcon)
        UI->>Detail: User Clicks "Approve"
        Detail->>Store: approveToolForThread(...)
    end
    Detail->>Detail: executeWebTool or mcp.callTool
    Detail->>Model: Send Tool Result
```
Sources: [web-app/src/routes/threads/$threadId.tsx:171-189](), [web-app/src/hooks/useToolApproval.ts:62-73](), [web-app/src/components/ai-elements/tool.tsx:169-198]()

---

## Tool Presentation Widgets and Runtime States

Tool calls are rendered in the chat UI using specialized presentation widgets built on top of Radix UI primitives [web-app/src/components/ai-elements/tool.tsx:75-122]().

### Presentation Variants (`toolPresentation.ts`)
The utility function `describeNativeToolCall` maps raw tool inputs into distinct visual cards based on their `ToolOrigin` [web-app/src/lib/toolPresentation.ts:89-157]():
- **Search Variant**: Renders web search queries with result counts [web-app/src/lib/toolPresentation.ts:99-105]().
- **Address Variant**: Renders URL fetches as browser address bars [web-app/src/lib/toolPresentation.ts:106-108]().
- **Terminal Variant (`AgentToolWidget.tsx`)**: Formats shell commands with output streams, exit codes, and signal status chips [web-app/src/containers/message/AgentToolWidget.tsx:150-185]().
- **Workspace Variant**: Renders file system operations (`read`, `write`, `edit`, `grep`, `find`) with live diff blocks or streaming body previews (`WritePreviewBlock`, `EditPreviewBlock`) [web-app/src/containers/message/AgentToolWidget.tsx:56-132](), [web-app/src/lib/toolPresentation.ts:130-155]().

### Runtime States and Timings
Tool lifecycle states are tracked via `useToolCallRuntime` and UI components such as `ToolHeader`:
- **States**: `input-streaming`, `input-available`, `output-available`, `output-error`, and `output-denied` [web-app/src/components/ai-elements/tool.tsx:50](), [web-app/src/lib/toolPresentation.ts:6-7]().
- **Queue Positioning**: Executes tools sequentially, exposing queue positions and execution timings (`startedAt`, `endedAt`) via `ToolElapsed` [web-app/src/components/ai-elements/tool.tsx:34-37](), [web-app/src/components/ai-elements/tool.tsx:178-186]().

Sources: [web-app/src/components/ai-elements/tool.tsx:32-218](), [web-app/src/lib/toolPresentation.ts:1-157](), [web-app/src/containers/message/AgentToolWidget.tsx:1-185]()

---

# Page: MCP Integration

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/core/mcp/commands.rs](src-tauri/src/core/mcp/commands.rs)
- [src-tauri/src/core/mcp/constants.rs](src-tauri/src/core/mcp/constants.rs)
- [src-tauri/src/core/mcp/helpers.rs](src-tauri/src/core/mcp/helpers.rs)
- [src-tauri/src/core/mcp/lockfile.rs](src-tauri/src/core/mcp/lockfile.rs)
- [src-tauri/src/core/mcp/mod.rs](src-tauri/src/core/mcp/mod.rs)
- [src-tauri/src/core/mcp/models.rs](src-tauri/src/core/mcp/models.rs)
- [src-tauri/src/core/mcp/tests.rs](src-tauri/src/core/mcp/tests.rs)
- [src-tauri/utils/src/network.rs](src-tauri/utils/src/network.rs)
- [web-app/src/hooks/useMCPServers.ts](web-app/src/hooks/useMCPServers.ts)
- [web-app/src/routes/settings/mcp-servers.tsx](web-app/src/routes/settings/mcp-servers.tsx)

</details>



## Purpose and Scope

This document provides a high-level overview of Jan's Model Context Protocol (MCP) integration, enabling external tools and capabilities to be added to AI assistants. The MCP system allows Jan to connect to external and internal MCP servers via multiple transport types (`stdio`, `HTTP`, and `SSE`), discover available tool schemas, and execute tools during AI inference with robust timeout, caching, and approval workflows.

As a parent page, this document outlines the architecture, configuration models, and transport layers. For detailed mechanics, refer to the child pages:
- For server configuration UI, transport types, OAuth, health monitoring, and lock file management, see [MCP Server Lifecycle](#6.1).
- For tool discovery, caching, execution timeouts, cancellation, and approval workflows, see [Tool Execution](#6.2).
- For Jan's own built-in MCP server and the `jan mcp serve` CLI command, see [Jan as an MCP Server](#6.3).

---

## Architecture Overview

Jan's MCP subsystem coordinates frontend React settings with a robust Rust backend built on the `rmcp` crate. The system manages server states, transport connections, active processes, and tool definitions within Tauri's `AppState`.

### System Components Diagram

```mermaid
graph TB
    subgraph "Frontend Layer"
        MCPSettingsUI["MCPServersDesktop<br/>web-app/src/routes/settings/mcp-servers.tsx"]
        useMCPServers["useMCPServers Hook<br/>web-app/src/hooks/useMCPServers.ts"]
    end

    subgraph "Tauri Backend State"
        AppState["AppState<br/>src-tauri/src/core/state.rs"]
        mcp_servers["mcp_servers<br/>SharedMcpServers"]
        mcp_active_servers["mcp_active_servers<br/>HashMap<String, Value>"]
        mcp_server_pids["mcp_server_pids<br/>HashMap<String, u32>"]
        mcp_monitoring_tasks["mcp_monitoring_tasks<br/>JoinHandle tracking"]
        tool_call_cancellations["tool_call_cancellations<br/>oneshot::Sender"]
        mcp_settings["mcp_settings<br/>McpSettings"]
        mcp_reconnect_notify["mcp_reconnect_notify<br/>Arc<Notify>"]
        mcp_last_known_tools["mcp_last_known_tools<br/>HashMap<String, Vec<ToolWithServer>>"]
    end

    subgraph "MCP Commands (src-tauri/src/core/mcp/commands.rs)"
        activate_mcp_server["activate_mcp_server"]
        deactivate_mcp_server["deactivate_mcp_server"]
        collect_mcp_tools["collect_mcp_tools"]
        call_tool["call_tool"]
        cancel_tool_call["cancel_tool_call"]
        restart_mcp_servers["restart_mcp_servers"]
    end

    subgraph "Transport Layer (rmcp crate)"
        TokioChildProcess["TokioChildProcess<br/>stdio transport"]
        StreamableHttpClient["StreamableHttpClientTransport<br/>HTTP transport"]
        SseClient["SseClientTransport<br/>SSE transport"]
    end

    subgraph "Running Services (rmcp crate)"
        RunningMcpService["RunningMcpService<br/>src-tauri/src/core/state.rs"]
        rmcp_service["rmcp::RunningService<br/>list_all_tools()<br/>call_tool()"]
    end

    subgraph "Storage"
        mcp_config_json["mcp_config.json<br/>Jan Data Folder"]
        lock_files["mcp_lock_*.json<br/>Process tracking"]
    end

    MCPSettingsUI --> useMCPServers
    useMCPServers --> activate_mcp_server
    useMCPServers --> deactivate_mcp_server

    activate_mcp_server --> AppState
    deactivate_mcp_server --> AppState
    collect_mcp_tools --> mcp_servers
    call_tool --> mcp_servers

    AppState --> mcp_servers
    AppState --> mcp_active_servers
    AppState --> mcp_server_pids
    AppState --> mcp_monitoring_tasks
    AppState --> tool_call_cancellations
    AppState --> mcp_settings
    AppState --> mcp_reconnect_notify
    AppState --> mcp_last_known_tools

    activate_mcp_server --> TokioChildProcess
    activate_mcp_server --> StreamableHttpClient
    activate_mcp_server --> SseClient

    TokioChildProcess --> RunningMcpService
    StreamableHttpClient --> RunningMcpService
    SseClient --> RunningMcpService

    RunningMcpService --> rmcp_service
    mcp_servers --> rmcp_service

    TokioChildProcess --> lock_files
    mcp_config_json -.->|"load on startup"| AppState
```

**Sources:** [src-tauri/src/core/state.rs:55-89](), [src-tauri/src/core/mcp/commands.rs:39-43](), [src-tauri/src/core/mcp/helpers.rs:62-95](), [web-app/src/hooks/useMCPServers.ts:72-110](), [src-tauri/src/core/mcp/models.rs:96-102]()

---

## Configuration System

MCP configurations are stored in `mcp_config.json` inside the application data directory [src-tauri/src/core/mcp/helpers.rs:67-74](). They are managed via the Zustand `useMCPServers` hook on the frontend [web-app/src/hooks/useMCPServers.ts:56-183]() and parsed into typed structures in Rust [src-tauri/src/core/mcp/models.rs:7-56]().

### Configuration Structures

| Component / Type | Scope | Description | File Reference |
|------------------|-------|-------------|----------------|
| `MCPServerConfig` | Frontend (TypeScript) | Defines server command, arguments, environment variables, transport type, URL, and capability tags. | [web-app/src/hooks/useMCPServers.ts:5-19]() |
| `McpServerConfig` | Backend (Rust) | Parsed server config containing transport type, command, arguments, environment, and timeout durations. | [src-tauri/src/core/mcp/models.rs:7-16]() |
| `MCPSettings` | Frontend (TypeScript) | Runtime settings including tool call timeout, restart delays, and smart tool routing options. | [web-app/src/hooks/useMCPServers.ts:26-42]() |
| `McpSettings` | Backend (Rust) | Rust representation of runtime settings stored alongside server definitions. | [src-tauri/src/core/mcp/models.rs:101-123]() |

**Sources:** [src-tauri/src/core/mcp/models.rs:7-123](), [web-app/src/hooks/useMCPServers.ts:5-42]()

For configuration UI details and dialog management, see [MCP Server Lifecycle](#6.1).

---

## Transport Types

Jan communicates with MCP servers across three primary transport mechanisms.

### Stdio Transport (Child Process)

The `stdio` transport spawns local processes via `tokio::process::Command` and communicates over standard input/output [src-tauri/src/core/mcp/helpers.rs:1-18]().

```mermaid
graph TD
    A["McpServerConfig<br/>command, args, env"] --> B["Command Builder<br/>tokio::process::Command"]
    B --> C["TokioChildProcess"]
    C --> D["RunningMcpService"]
    D --> E["SharedMcpServers<br/>mcp_servers"]
    C --> F["mcp_server_pids<br/>Track process ID"]
    F --> G["Lock File System<br/>create_lock_file"]

    subgraph "Natural Language Space"
        NL_A["User defines server command"]
        NL_B["Jan launches child process"]
        NL_C["Jan tracks process ID"]
        NL_D["Jan manages lock files"]
    end

    subgraph "Code Entity Space"
        CE_A["McpServerConfig (src-tauri/src/core/mcp/models.rs)"]
        CE_B["tokio::process::Command (src-tauri/src/core/mcp/helpers.rs)"]
        CE_C["rmcp::transport::TokioChildProcess (src-tauri/src/core/mcp/helpers.rs)"]
        CE_D["RunningMcpService (src-tauri/src/core/state.rs)"]
        CE_E["AppState.mcp_servers (src-tauri/src/core/state.rs)"]
        CE_F["AppState.mcp_server_pids (src-tauri/src/core/state.rs)"]
        CE_G["mcp::lockfile (src-tauri/src/core/mcp/lockfile.rs)"]
    end

    NL_A --> CE_A
    NL_B --> CE_B
    NL_C --> CE_F
    NL_D --> CE_G

    CE_A --> CE_B
    CE_B --> CE_C
    CE_C --> CE_D
    CE_D --> CE_E
    CE_C --> CE_F
    CE_F --> CE_G
```

**Sources:** [src-tauri/src/core/mcp/helpers.rs:1-18](), [src-tauri/src/core/mcp/lockfile.rs:25-57](), [src-tauri/src/core/state.rs:55-75]()

### HTTP and SSE Transports

For remote or HTTP-based MCP servers, Jan utilizes streamable HTTP clients and Server-Sent Events (SSE) configured via `StreamableHttpClientTransport` [src-tauri/src/core/mcp/helpers.rs:3-6]().

```mermaid
graph TD
    A["McpServerConfig<br/>type: 'http' or 'sse', url, headers"] --> B["StreamableHttpClientTransport"]
    B --> C["RunningMcpService"]
    C --> D["SharedMcpServers<br/>mcp_servers"]

    subgraph "Natural Language Space"
        NL_A["User configures HTTP/SSE URL"]
        NL_B["Jan establishes streamable transport"]
        NL_C["Jan registers running service"]
    end

    subgraph "Code Entity Space"
        CE_A["McpServerConfig (src-tauri/src/core/mcp/models.rs)"]
        CE_B["StreamableHttpClientTransport (src-tauri/src/core/mcp/helpers.rs)"]
        CE_C["RunningMcpService (src-tauri/src/core/state.rs)"]
        CE_D["AppState.mcp_servers (src-tauri/src/core/state.rs)"]
    end

    NL_A --> CE_A
    NL_B --> CE_B
    NL_C --> CE_C

    CE_A --> CE_B
    CE_B --> CE_C
    CE_C --> CE_D
```

**Sources:** [src-tauri/src/core/mcp/helpers.rs:3-6](), [src-tauri/src/core/state.rs:55-60]()

---

## Server Lifecycle Management

Servers are initialized on startup via `run_mcp_commands` [src-tauri/src/core/mcp/helpers.rs:63-162]() or activated on demand via `activate_mcp_server` [src-tauri/src/core/mcp/commands.rs:164-174](). Background monitoring tasks (`monitor_mcp_server_handle`) perform periodic health checks and handle exponential backoff reconnections [src-tauri/src/core/mcp/helpers.rs:165-205]().

For complete details on server activation, deactivation, OAuth, and lock file management, see [MCP Server Lifecycle](#6.1).

---

## Tool Discovery and Execution

Tools are collected dynamically using `collect_mcp_tools`, which queries active servers while maintaining `mcp_last_known_tools` to prevent prompt schema invalidation during transient disconnects [src-tauri/src/core/mcp/commands.rs:42-142](). Tool execution supports configurable timeouts [src-tauri/src/core/mcp/commands.rs:25-27](), result truncation [src-tauri/src/core/mcp/models.rs:153-161](), and cancellation tokens [src-tauri/src/core/mcp/commands.rs:153-161]().

For detailed information on the tool execution pipeline, caching strategies, and user approval workflows, see [Tool Execution](#6.2).

---

## Jan as an MCP Server

In addition to consuming external tools, Jan implements its own MCP server (`src-tauri/src/core/mcp/server`) and exposes a `jan mcp serve` CLI command. This enables external MCP clients to invoke Jan's internal tools and capabilities.

For implementation details and CLI usage, see [Jan as an MCP Server](#6.3).

---

## Child Pages

- [MCP Server Lifecycle](#6.1) — Detailed coverage of the server configuration UI, transport initialization (`stdio`, `HTTP`, `SSE`), OAuth flows, server activation/deactivation, health monitoring, and lock file management.
- [Tool Execution](#6.2) — Comprehensive breakdown of MCP tool discovery, caching via `mcp_last_known_tools`, execution pipelines with timeouts, cancellation, and approval workflows.
- [Jan as an MCP Server](#6.3) — Documentation for Jan's internal MCP server implementation and the `jan mcp serve` CLI interface exposing capabilities to external clients.

---

# Page: MCP Server Lifecycle

# MCP Server Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/core/mcp/commands.rs](src-tauri/src/core/mcp/commands.rs)
- [src-tauri/src/core/mcp/constants.rs](src-tauri/src/core/mcp/constants.rs)
- [src-tauri/src/core/mcp/helpers.rs](src-tauri/src/core/mcp/helpers.rs)
- [src-tauri/src/core/mcp/lockfile.rs](src-tauri/src/core/mcp/lockfile.rs)
- [src-tauri/src/core/mcp/mod.rs](src-tauri/src/core/mcp/mod.rs)
- [src-tauri/src/core/mcp/models.rs](src-tauri/src/core/mcp/models.rs)
- [src-tauri/src/core/mcp/tests.rs](src-tauri/src/core/mcp/tests.rs)
- [src-tauri/utils/src/network.rs](src-tauri/utils/src/network.rs)
- [web-app/src/containers/dialogs/AddEditMCPServer.tsx](web-app/src/containers/dialogs/AddEditMCPServer.tsx)
- [web-app/src/containers/dialogs/DeleteMCPServerConfirm.tsx](web-app/src/containers/dialogs/DeleteMCPServerConfirm.tsx)
- [web-app/src/containers/dialogs/EditJsonMCPserver.tsx](web-app/src/containers/dialogs/EditJsonMCPserver.tsx)
- [web-app/src/hooks/__tests__/useMCPServers.test.ts](web-app/src/hooks/__tests__/useMCPServers.test.ts)
- [web-app/src/hooks/useMCPServers.ts](web-app/src/hooks/useMCPServers.ts)
- [web-app/src/locales/cs/mcp-servers.json](web-app/src/locales/cs/mcp-servers.json)
- [web-app/src/locales/de-DE/mcp-servers.json](web-app/src/locales/de-DE/mcp-servers.json)
- [web-app/src/locales/en/mcp-servers.json](web-app/src/locales/en/mcp-servers.json)
- [web-app/src/locales/fr/mcp-servers.json](web-app/src/locales/fr/mcp-servers.json)
- [web-app/src/locales/id/mcp-servers.json](web-app/src/locales/id/mcp-servers.json)
- [web-app/src/locales/ja/mcp-servers.json](web-app/src/locales/ja/mcp-servers.json)
- [web-app/src/locales/pl/mcp-servers.json](web-app/src/locales/pl/mcp-servers.json)
- [web-app/src/locales/pt-BR/mcp-servers.json](web-app/src/locales/pt-BR/mcp-servers.json)
- [web-app/src/locales/ru/mcp-servers.json](web-app/src/locales/ru/mcp-servers.json)
- [web-app/src/locales/vn/mcp-servers.json](web-app/src/locales/vn/mcp-servers.json)
- [web-app/src/locales/zh-CN/mcp-servers.json](web-app/src/locales/zh-CN/mcp-servers.json)
- [web-app/src/locales/zh-TW/mcp-servers.json](web-app/src/locales/zh-TW/mcp-servers.json)
- [web-app/src/routes/settings/mcp-servers.tsx](web-app/src/routes/settings/mcp-servers.tsx)

</details>



## Purpose and Scope

This document explains the technical lifecycle management of Model Context Protocol (MCP) servers within the Jan desktop application. It details the configuration UI and dialogs, the three supported transport types (`stdio`, `HTTP`, `SSE`), authentication workflows (including OAuth), server activation and deactivation mechanics, background health monitoring with exponential backoff, and state persistence via lock files and JSON configurations.

Sources: [web-app/src/routes/settings/mcp-servers.tsx:1-113](), [src-tauri/src/core/mcp/helpers.rs:1-196]()

---

## Configuration UI and Dialogs

The user interface for managing MCP servers is implemented as a dedicated settings route (`MCPServersDesktop`) in the web application `[web-app/src/routes/settings/mcp-servers.tsx:94-98]()`. It interacts with the `useMCPServers` Zustand store `[web-app/src/hooks/useMCPServers.ts:56-77]()` to read and modify server configurations.

Users can configure servers using form-based dialogs (`AddEditMCPServer`) `[web-app/src/containers/dialogs/AddEditMCPServer.tsx:112-118]()` or raw JSON editors (`EditJsonMCPserver`) `[web-app/src/containers/dialogs/EditJsonMCPserver.tsx:31-37]()`. Configurations are persisted to disk in `mcp_config.json` via service hub calls `[web-app/src/hooks/useMCPServers.ts:165-182]()`.

```mermaid
graph TD
    UI["MCPServersDesktop (mcp-servers.tsx)"] --> Store["useMCPServers Store (useMCPServers.ts)"]
    Store --> AddEdit["AddEditMCPServer Dialog (AddEditMCPServer.tsx)"]
    Store --> JsonEdit["EditJsonMCPserver Dialog (EditJsonMCPserver.tsx)"]
    Store --> ServiceHub["ServiceHub MCP API (useServiceHub.ts)"]
    ServiceHub --> TauriBackend["Tauri Commands (commands.rs)"]
    TauriBackend --> ConfigFile["mcp_config.json on Disk"]
```

**Diagram: MCP Configuration Data Flow from Code Entity Space**

Sources: [web-app/src/routes/settings/mcp-servers.tsx:94-113](), [web-app/src/hooks/useMCPServers.ts:56-183](), [web-app/src/containers/dialogs/AddEditMCPServer.tsx:112-118](), [web-app/src/containers/dialogs/EditJsonMCPserver.tsx:31-37]()

---

## Transport Types: Stdio, HTTP, and SSE

Jan supports three distinct transport protocols for communicating with MCP servers, parsed via `extract_command_args` `[src-tauri/src/core/mcp/models.rs:18-56]()`:

1. **Stdio Transport**: Spawns local subprocesses (Node.js, Python, or binary executables) using `tokio::process::Command` `[src-tauri/src/core/mcp/helpers.rs:15-15]()`. It checks for bundled tool overrides (`npx` or `uvx`) via `can_override_npx` and `can_override_uvx` `[src-tauri/src/core/mcp/helpers.rs:26-27]()`. Process IDs are tracked in `AppState::mcp_server_pids` `[src-tauri/src/core/state.rs:74-74]()`.
2. **HTTP Transport**: Connects to remote or local HTTP-based MCP servers using `StreamableHttpClientTransport` configured with headers and timeouts `[src-tauri/src/core/mcp/helpers.rs:3-5]()`.
3. **SSE Transport**: Utilizes Server-Sent Events for real-time bidirectional messaging with MCP endpoints `[src-tauri/src/core/mcp/helpers.rs:4-4]()`.

Sources: [src-tauri/src/core/mcp/models.rs:18-56](), [src-tauri/src/core/mcp/helpers.rs:1-10]()

---

## OAuth and Authentication

Certain MCP servers require user authentication or OAuth tokens. The frontend uses `useMcpAuth` to monitor authorization statuses (`authenticated`, `expired`, `unauthenticated`, `needsAuth`) `[web-app/src/hooks/useMCPServers.ts:39-39]`, `[web-app/src/locales/en/mcp-servers.json:75-84]()`. The `McpServerAuth` container provides sign-in, re-authentication, and credential clearing controls `[web-app/src/routes/settings/mcp-servers.tsx:38-39]()`.

Sources: [web-app/src/routes/settings/mcp-servers.tsx:38-39](), [web-app/src/locales/en/mcp-servers.json:75-100]()

---

## Server Activation, Deactivation, and Lifecycle Commands

Server lifecycle transitions are driven by Tauri commands exposed to the frontend `[src-tauri/src/core/mcp/commands.rs:163-183]()`:

```mermaid
sequenceDiagram
    participant UI as "Frontend UI (useMCPServers.ts)"
    participant Cmd as "Tauri Command (commands.rs)"
    participant Helper as "Server Helper (helpers.rs)"
    participant Service as "RunningMcpService"

    UI->>Cmd: "activate_mcp_server(name, config)"
    Cmd->>Helper: "start_mcp_server(app, servers, name, config)"
    Helper->>Service: "Initialize Transport & Client"
    Service-->>Helper: "Connection Established"
    Helper-->>Cmd: "Ok(())"
    Cmd-->>UI: "Activation Success Event"

    UI->>Cmd: "deactivate_mcp_server(name)"
    Cmd->>Helper: "terminate_mcp_server(servers, name)"
    Helper->>Service: "Graceful Shutdown / Kill Process"
    Service-->>Helper: "Terminated"
    Helper-->>Cmd: "Ok(())"
    Cmd-->>UI: "Deactivation Success Event"
```

**Diagram: Server Activation and Deactivation Lifecycle**

- `activate_mcp_server`: Invokes `start_mcp_server` to establish connections and add the instance to `AppState::mcp_servers` `[src-tauri/src/core/mcp/commands.rs:163-174]()`.
- `deactivate_mcp_server`: Stops active subprocesses or network transports, clearing them from active memory while preserving last known tool definitions `[src-tauri/src/core/mcp/commands.rs:175-183]()`.

Sources: [src-tauri/src/core/mcp/commands.rs:163-183](), [src-tauri/src/core/mcp/helpers.rs:62-161]()

---

## Health Monitoring and Reconnection

Background monitoring is handled by `monitor_mcp_server_handle` `[src-tauri/src/core/mcp/helpers.rs:165-172]()`:

- **Polling Cadence**: Probes servers every 30 seconds via `list_all_tools()` with a 2-second timeout `[src-tauri/src/core/mcp/helpers.rs:178-196]()`.
- **Error Handling**: Detects transport closures and triggers `mcp_reconnect_notify` for immediate recovery attempts `[src-tauri/src/core/mcp/commands.rs:102-104]()`.
- **Backoff Backstop**: Implements exponential backoff using `baseRestartDelayMs` and `maxRestartDelayMs` settings to prevent hammering unresponsive subprocesses `[web-app/src/hooks/useMCPServers.ts:28-30]`, `[src-tauri/src/core/mcp/models.rs:106-111]()`.

Sources: [src-tauri/src/core/mcp/helpers.rs:165-210](), [src-tauri/src/core/mcp/models.rs:100-123]()

---

## Lock File Management and State Persistence

To prevent race conditions during concurrent updates to `mcp_config.json`, Jan utilizes file locking utilities (`src-tauri/src/core/mcp/lockfile.rs`) alongside `ShutdownContext` policies (`AppExit`, `ManualRestart`, `FactoryReset`) which enforce strict per-server and overall timeout boundaries during shutdowns `[src-tauri/src/core/mcp/helpers.rs:29-52]()`.

Sources: [src-tauri/src/core/mcp/helpers.rs:29-52]()

---

# Page: Tool Execution

# Tool Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/core/mcp/commands.rs](src-tauri/src/core/mcp/commands.rs)
- [src-tauri/src/core/mcp/constants.rs](src-tauri/src/core/mcp/constants.rs)
- [src-tauri/src/core/mcp/helpers.rs](src-tauri/src/core/mcp/helpers.rs)
- [src-tauri/src/core/mcp/lockfile.rs](src-tauri/src/core/mcp/lockfile.rs)
- [src-tauri/src/core/mcp/mod.rs](src-tauri/src/core/mcp/mod.rs)
- [src-tauri/src/core/mcp/models.rs](src-tauri/src/core/mcp/models.rs)
- [src-tauri/src/core/mcp/tests.rs](src-tauri/src/core/mcp/tests.rs)
- [src-tauri/utils/src/network.rs](src-tauri/utils/src/network.rs)
- [web-app/src/components/ui/button-group.tsx](web-app/src/components/ui/button-group.tsx)
- [web-app/src/components/ui/button.tsx](web-app/src/components/ui/button.tsx)
- [web-app/src/components/ui/sidebar.tsx](web-app/src/components/ui/sidebar.tsx)
- [web-app/src/containers/__tests__/ThreadList.test.tsx](web-app/src/containers/__tests__/ThreadList.test.tsx)
- [web-app/src/containers/dialogs/JanBrowserExtensionDialog.tsx](web-app/src/containers/dialogs/JanBrowserExtensionDialog.tsx)
- [web-app/src/containers/dynamicControllerSetting/InputControl.tsx](web-app/src/containers/dynamicControllerSetting/InputControl.tsx)
- [web-app/src/hooks/useJanBrowserExtension.ts](web-app/src/hooks/useJanBrowserExtension.ts)
- [web-app/src/hooks/useMCPServers.ts](web-app/src/hooks/useMCPServers.ts)
- [web-app/src/hooks/useToolApproval.ts](web-app/src/hooks/useToolApproval.ts)
- [web-app/src/lib/__tests__/modelCompatibility.test.ts](web-app/src/lib/__tests__/modelCompatibility.test.ts)
- [web-app/src/lib/__tests__/models.test.ts](web-app/src/lib/__tests__/models.test.ts)
- [web-app/src/lib/models.ts](web-app/src/lib/models.ts)
- [web-app/src/routes/settings/mcp-servers.tsx](web-app/src/routes/settings/mcp-servers.tsx)

</details>



This document describes how AI models invoke external tools through the Model Context Protocol (MCP) integration in Jan. It covers the complete lifecycle from tool discovery to result processing, including execution, caching, timeouts, cancellation, result character capping, and user approval mechanisms.

For information about MCP server lifecycle management, see **6.1 MCP Server Lifecycle**.

---

## Overview

Tool execution enables AI models to interact with external systems. When a model determines it needs external capabilities (e.g., file system access, web browsing, database queries), it can invoke tools exposed by active MCP servers. Jan handles the complete execution flow: parsing tool calls from model responses, executing them on the appropriate MCP server via the backend core bridge, managing timeouts and cancellations, enforcing character output limits, applying user permissions, and integrating results back into the conversation context.

The system supports:
- **Streaming tool calls**: Tools are identified and prepared as they stream from the model.
- **Cancellation**: Users can abort long-running tool executions using unique cancellation tokens managed in application state [src-tauri/src/core/mcp/commands.rs:153-161]().
- **Timeouts**: Configurable per-tool execution limits managed in the Rust backend via `McpSettings` [src-tauri/src/core/mcp/models.rs:103-123]().
- **Output Capping**: Per-tool-result character limits (`maxToolOutputChars`) to prevent oversized results from exhausting the model's context window [src-tauri/src/core/mcp/models.rs:153-161]().
- **Approval workflow**: Optional user confirmation before execution via `useToolApproval` [web-app/src/hooks/useToolApproval.ts:26-92]().

Sources: [src-tauri/src/core/mcp/models.rs:103-123](), [web-app/src/hooks/useToolApproval.ts:26-92]()

---

## Tool Execution Lifecycle

The following diagram illustrates the flow from a user message to tool result integration and backend handling.

```mermaid
sequenceDiagram
    participant User
    participant UI as "ChatInput"
    participant Chat as "useChat"
    participant Hub as "ServiceHub"
    participant Backend as "collect_mcp_tools"
    participant MCP as "RunningMcpService"
    
    User->>UI: Send message
    UI->>Chat: sendMessage()
    Chat->>Hub: mcp().callTool()
    Hub->>Backend: invoke("call_tool")
    Backend->>MCP: Execute tool method
    
    alt Success
        MCP-->>Backend: ToolResult
        Backend-->>Hub: { content: { text: string }[] }
        Hub-->>Chat: Result
        Chat->>Chat: addToolOutput()
    else Timeout / Error
        Backend-->>Hub: Error string / Timeout
        Hub-->>Chat: Error payload
    end
```

**Tool Execution Flow Diagram**

Sources: [src-tauri/src/core/mcp/commands.rs:42-142](), [web-app/src/hooks/useMCPServers.ts:165-183]()

---

## Tool Discovery and Registration

Before tools can be executed, they must be discovered from active MCP servers and registered in the application state.

### Backend Tool Discovery and Last-Known Cache

The Rust backend provides commands that query all active MCP servers. The `collect_mcp_tools` function queries active servers while preserving last-known tools during transient disconnects to maintain KV-cache prefix stability [src-tauri/src/core/mcp/commands.rs:42-142]().

```mermaid
graph TD
    subgraph "src-tauri (Rust Backend)"
        A["collect_mcp_tools()"] --> B["Iterate active_servers"]
        B --> C{"Service Connected?"}
        C -- Yes --> D["timeout(timeout_duration, service.list_all_tools())"]
        D --> E{"Success?"}
        E -- Yes --> F["Update mcp_last_known_tools cache"]
        E -- No --> G["Fallback to mcp_last_known_tools"]
        C -- No --> G
        F --> H["Return ToolWithServer collection"]
        G --> H
    end
```

**Tool Discovery and Stability Architecture**

Sources: [src-tauri/src/core/mcp/commands.rs:42-142](), [src-tauri/src/core/mcp/models.rs:164-172]()

- **KV-Cache Prefix Stability**: A server counts as enabled if it resides in `mcp_active_servers`. Transiently disconnected servers contribute their last successfully listed tools (`mcp_last_known_tools`), preventing the tool schema sent to the model from shrinking/growing across reconnects [src-tauri/src/core/mcp/commands.rs:35-41]().
- **Transport Error Detection**: When `is_transport_error` evaluates true on an error string, the system notifies waiters (`mcp_reconnect_notify`) to trigger auto-reconnection [src-tauri/src/core/mcp/commands.rs:102-104, 144-151]().

Sources: [src-tauri/src/core/mcp/commands.rs:35-151]()

---

## Timeouts and Result Capping

Tool execution bounds are enforced via configurable settings stored in `McpSettings` and managed through the settings UI [web-app/src/routes/settings/mcp-servers.tsx:163-189]().

- **Timeouts**: `toolCallTimeoutSeconds` defines how long the backend waits for a tool response before timing out (default: 30 seconds) [web-app/src/hooks/useMCPServers.ts:44-45](). The minimum enforced duration is 1 second [src-tauri/src/core/mcp/models.rs:143-145]().
- **Output Character Capping**: `maxToolOutputChars` applies a character cap on tool results before they enter conversation history, preventing oversized outputs (such as full web pages or file dumps) from exhausting the model context (default: 40,000 characters) [src-tauri/src/core/mcp/models.rs:153-161](). Setting this value to `0` disables the cap [src-tauri/src/core/mcp/models.rs:154-156]().

Sources: [src-tauri/src/core/mcp/models.rs:103-162](), [web-app/src/hooks/useMCPServers.ts:44-54]()

---

## Tool Approval Workflow

Jan implements a Zustand-backed permission system (`useToolApproval`) to prevent unauthorized tool execution [web-app/src/hooks/useToolApproval.ts:26-92]().

```mermaid
graph TD
    A["Model requests tool call"] --> B{"isToolApproved(threadId, toolName, serverName)"}
    B -- "Approved Global / Server / Thread" --> E["Execute Tool"]
    B -- "Not Approved" --> C["Show ToolApproval Dialog"]
    C --> D{"User Action"}
    D -- "Approve Once" --> E
    D -- "Approve Server / Everywhere" --> F["Persist to approvedServers / approvedToolsGlobal"]
    F --> E
    D -- "Deny" --> G["Abort Execution"]
```

**Approval Workflow Logic**

- **Stores**: Approvals are categorized into `approvedTools` (per thread), `approvedServers` (entire MCP servers), and `approvedToolsGlobal` (global tools) [web-app/src/hooks/useToolApproval.ts:7-12]().
- **Persistence**: State is persisted using `backendStorage` under the `localStorageKey.toolApproval` key, skipping volatile modal state [web-app/src/hooks/useToolApproval.ts:80-90]().

Sources: [web-app/src/hooks/useToolApproval.ts:26-92]()

---

# Page: Jan as an MCP Server

# Jan as an MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/pages/docs/agent/mcp.mdx](docs/src/pages/docs/agent/mcp.mdx)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/web.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/web.rs)
- [src-tauri/plugins/tauri-plugin-websearch/src/provider.rs](src-tauri/plugins/tauri-plugin-websearch/src/provider.rs)
- [src-tauri/src/core/agent/default_skill.md](src-tauri/src/core/agent/default_skill.md)
- [src-tauri/src/core/cli/mcp.rs](src-tauri/src/core/cli/mcp.rs)
- [src-tauri/src/core/cli/mcp_serve.rs](src-tauri/src/core/cli/mcp_serve.rs)
- [src-tauri/src/core/mcp/server/http.rs](src-tauri/src/core/mcp/server/http.rs)
- [src-tauri/src/core/mcp/server/mod.rs](src-tauri/src/core/mcp/server/mod.rs)
- [src-tauri/src/core/mcp/server/tests.rs](src-tauri/src/core/mcp/server/tests.rs)

</details>



## Purpose and Scope

This page documents Jan's implementation as a Model Context Protocol (MCP) server, allowing Jan to act as a provider of tools to external MCP clients such as Claude Code, Codex CLI, or custom orchestrators. This capability is implemented in `src-tauri/src/core/mcp/server/mod.rs` and exposed via the `jan mcp serve` CLI command defined in `src-tauri/src/core/cli/mcp_serve.rs`. Unlike the client-side MCP machinery (`core/mcp/helpers.rs`) which consumes external servers, the server implementation is Tauri-free, enabling it to compile cleanly into headless binary configurations like the CLI agent.

Sources: `src-tauri/src/core/mcp/server/mod.rs:1-19`[], `src-tauri/src/core/cli/mcp_serve.rs:1-7`[]

---

## 1. Core Server Architecture (`JanToolServer`)

The core abstraction of Jan's MCP server implementation is `JanToolServer`, which encapsulates configuration options (`ServeOptions`) and bridges incoming JSON-RPC calls from an MCP client to Jan's built-in agent toolset.

### Options and Tool Filtering

The server is configured using `ServeOptions` and controlled by the `ServedTools` filtering policy. Built-in tool schemas are sourced directly from `builtin_tool_schemas()` without duplication; OpenAI function parameter schemas serve directly as MCP `inputSchema` definitions.

```rust
pub struct ServedTools {
    pub allow_write: bool,
    pub allow_exec: bool,
    pub only: Vec<String>,
}
```

- **Read / Net / Workspace Tools**: Read-only tools (`read`, `ls`, `find`, `grep`, `web_search`) and workspace tools (`memory_read`, `memory_write`, `skill_write`) are served by default because they operate within scoped internal stores or read-only boundaries.
- **Mutating & Execution Tools**: `write`, `edit`, and `shell` (`bash`) are strictly opt-in via flags (`--allow-write`, `--allow-exec`) because an external caller cannot interactively approve security prompts.

### Diagram: Server Tool Discovery & Dispatch Architecture

```mermaid
graph TD
    Client["External MCP Client"] -->|JSON-RPC Request| Transport["Transport Layer (Stdio / HTTP)"]
    Transport -->|CallToolRequestParams| Server["JanToolServer"]
    Server -->|Checks is_served()| Policy["ServedTools & Gate Policy"]
    Policy -->|Allowed| Lookup["tools::lookup(name)"]
    Lookup -->|Builtin Tool| Handler["tools::handlers::execute_builtin"]
    Handler -->|Execution Result| Server
    Server -->|CallToolResult| Transport
    Transport -->|JSON-RPC Response| Client

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
**Sources:** `src-tauri/src/core/mcp/server/mod.rs:50-141`[], `src-tauri/src/core/mcp/server/tests.rs:24-58`[]

---

## 2. Transport Subsystems

Jan's MCP server supports two transport mechanisms implemented as submodules:

### Stdio Transport (`stdio.rs`)
Used when another agent spawns Jan as a child process. JSON-RPC messages are exchanged over standard input and standard output. Log notices and debugging messages are directed to standard error (`stderr`) to keep standard output (`stdout`) pristine for the protocol stream.

### Streamable HTTP Transport (`http.rs`)
Implements a loopback Streamable HTTP server utilizing `hyper` and `rmcp`. To secure local access, the listener binds strictly to `127.0.0.1` and enforces a constant-time verified bearer token on every request.

```rust
pub fn authorized(headers: &hyper::HeaderMap, token: &str) -> bool {
    // Validates RFC 6750 bearer credentials using constant-time comparison
}
```

### Diagram: HTTP Transport Authorization Flow

```mermaid
graph TD
    IncomingReq["Incoming HTTP Request"] --> CheckHeaders["hyper::HeaderMap Check"]
    CheckHeaders --> ExtractAuth["Extract Authorization Header"]
    ExtractAuth --> ValidateScheme{{"Scheme is Bearer?"}}
    ValidateScheme -->|No| Unauthorized["Return 401 Unauthorized"]
    ValidateScheme -->|Yes| ConstantTime["constant_time_eq()"]
    ConstantTime --> Match{{"Token Matches?"}}
    Match -->|No| Unauthorized
    Match -->|Yes| RMCPHandler["StreamableHttpService Handler"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
**Sources:** `src-tauri/src/core/mcp/server/http.rs:1-158`[], `src-tauri/src/core/mcp/server/stdio.rs:1-1`[]

---

## 3. CLI Command Path (`jan mcp serve`)

The CLI entry point `jan mcp serve` resolves project roots, migrates legacy stores, parses `agent.toml` configuration settings, and initializes the requested transport channel.

### Execution Flow in `cli_mcp_serve`

1. **Project Resolution**: `options_for` resolves the target project root path via `std::path::Path::canonicalize`.
2. **Settings Hydration**: Reads project settings (`agent.toml`) to populate tool sandbox flags, network permissions, and skill whitelists.
3. **Tool Validation**: Checks requested tool names against `tauri_plugin_agent_tools::tools::lookup` to warn operators about typos or unknown tool arguments.
4. **Transport Execution**: Dispatches to either `stdio::serve` or `http::bind`.

```rust
pub async fn cli_mcp_serve(
    project: &str,
    transport: ServeTransport,
    flags: ServeFlags,
) -> Result<(), String>
```

Sources: `src-tauri/src/core/cli/mcp_serve.rs:33-109`[]

---

## 4. Security & Gate Policy

Because external programmatic callers cannot respond to interactive terminal prompts, security decisions are resolved statically at invocation time:

- **Path Containment**: File system tools are strictly confined to the designated `project_root`. Any traversal attempt outside the root triggers a denial (`escapes the served project root`).
- **Hidden Root Protection**: The Jan home directory (`hidden_root`) is automatically excluded from all served tools to protect internal secrets, credentials, and configuration hooks.
- **Opt-in Exclusions**: Destructive or execution-capable tools (`write`, `edit`, `shell`) are disabled by default and require explicit command-line flags (`--allow-write`, `--allow-exec`).

Sources: `src-tauri/src/core/mcp/server/mod.rs:130-141`[], `src-tauri/src/core/mcp/server/tests.rs:161-178`[]

---

# Page: Agent Engine and CLI

# Agent Engine and CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/template-cli-build-windows-arm64.yml](.github/workflows/template-cli-build-windows-arm64.yml)
- [build-tui.sh](build-tui.sh)
- [docs/README.md](docs/README.md)
- [docs/src/pages/docs/agent/adk-nightly.mdx](docs/src/pages/docs/agent/adk-nightly.mdx)
- [docs/src/pages/docs/agent/cli.mdx](docs/src/pages/docs/agent/cli.mdx)
- [docs/src/pages/docs/agent/context.mdx](docs/src/pages/docs/agent/context.mdx)
- [docs/src/pages/docs/agent/files.mdx](docs/src/pages/docs/agent/files.mdx)
- [docs/src/pages/docs/agent/index.mdx](docs/src/pages/docs/agent/index.mdx)
- [docs/src/pages/docs/agent/project-config.mdx](docs/src/pages/docs/agent/project-config.mdx)
- [docs/src/pages/docs/agent/quickstart.mdx](docs/src/pages/docs/agent/quickstart.mdx)
- [docs/src/pages/docs/agent/run-modes.mdx](docs/src/pages/docs/agent/run-modes.mdx)
- [docs/src/pages/docs/agent/slash-commands.mdx](docs/src/pages/docs/agent/slash-commands.mdx)
- [protocol/schema.json](protocol/schema.json)
- [scripts/install-jan-agent.ps1](scripts/install-jan-agent.ps1)
- [scripts/install-jan-agent.sh](scripts/install-jan-agent.sh)
- [src-tauri/jan-cli/src/main.rs](src-tauri/jan-cli/src/main.rs)
- [src-tauri/jan-cli/tests/stream_json_init.rs](src-tauri/jan-cli/tests/stream_json_init.rs)
- [src-tauri/src/core/agent/commands.rs](src-tauri/src/core/agent/commands.rs)
- [src-tauri/src/core/agent/compaction.rs](src-tauri/src/core/agent/compaction.rs)
- [src-tauri/src/core/agent/events.rs](src-tauri/src/core/agent/events.rs)
- [src-tauri/src/core/agent/global_config.rs](src-tauri/src/core/agent/global_config.rs)
- [src-tauri/src/core/agent/loop.rs](src-tauri/src/core/agent/loop.rs)
- [src-tauri/src/core/agent/mod.rs](src-tauri/src/core/agent/mod.rs)
- [src-tauri/src/core/agent/prefix_stability.rs](src-tauri/src/core/agent/prefix_stability.rs)
- [src-tauri/src/core/agent/project.rs](src-tauri/src/core/agent/project.rs)
- [src-tauri/src/core/agent/request_headers.rs](src-tauri/src/core/agent/request_headers.rs)
- [src-tauri/src/core/agent/subagent.rs](src-tauri/src/core/agent/subagent.rs)
- [src-tauri/src/core/cli/mod.rs](src-tauri/src/core/cli/mod.rs)
- [src-tauri/src/core/cli/protocol_schema.rs](src-tauri/src/core/cli/protocol_schema.rs)
- [src-tauri/src/core/cli/run_report.rs](src-tauri/src/core/cli/run_report.rs)
- [src-tauri/src/core/cli/stream_input.rs](src-tauri/src/core/cli/stream_input.rs)
- [src-tauri/src/core/cli/telemetry.rs](src-tauri/src/core/cli/telemetry.rs)
- [src-tauri/src/core/cli/tui.rs](src-tauri/src/core/cli/tui.rs)
- [src-tauri/src/core/cli/updater.rs](src-tauri/src/core/cli/updater.rs)

</details>



## Purpose and Scope

This page provides an architectural overview of the Rust-based agent engine and the headless `jan-cli` binary. Jan’s agent system powers autonomous coding and workspace tasks across both the desktop client and headless environments. It encompasses the core orchestration loop, subagent dispatch, multi-turn compaction, capability-based tool sandboxing, an interactive terminal user interface (TUI), and JSON-RPC / NDJSON protocols for external Agent Development Kits (ADKs).

This is a parent page. Detailed technical specifications, low-level protocol structures, and implementation sub-systems are delegated to the child pages listed throughout.

Sources: [src-tauri/jan-cli/src/main.rs:1-56](), [src-tauri/src/core/agent/mod.rs:1-73]()

---

## Architecture and Sub-systems

The agent engine bridges user prompts to local or remote AI models, executing tools safely through isolated system boundaries. The following diagram maps user-facing concepts to their concrete code entities in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["Headless CLI / TUI"]
        Loop["Orchestration Loop"]
        Sub["Subagents"]
        Tools["Tool Sandboxing"]
    end

    subgraph "Code Entity Space"
        MainFile["jan_cli::main() <br/> src-tauri/jan-cli/src/main.rs"]
        OrchLoop["run_orchestration_steered() <br/> src-tauri/src/core/agent/loop.rs"]
        SubDef["SubagentDefinition <br/> src-tauri/src/core/agent/subagent.rs"]
        Gate["PermissionRegistry <br/> tauri_plugin_agent_tools::tools::gate"]
    end

    CLI --> MainFile
    Loop --> OrchLoop
    Sub --> SubDef
    Tools --> Gate
```
Sources: [src-tauri/jan-cli/src/main.rs:1-56](), [src-tauri/src/core/agent/loop.rs:61-64](), [src-tauri/src/core/agent/subagent.rs:102-110]()

---

## 7.1 Agent Orchestration Loop

The agent orchestration loop manages turn execution, upstream LLM streaming, and state updates. It evaluates model responses, processes tool invocation batches, tracks token metrics, and handles session compaction when token ceilings are approached. 

For a deep dive into `run_orchestration_steered`, `StreamEvent` wire specifications, tool invocation batches, the permission registry, prefix stability, and run reports, see [Agent Orchestration Loop](#7.1).

```mermaid
sequenceDiagram
    participant User as "Terminal / CLI"
    participant Loop as "run_orchestration_steered <br/> src-tauri/src/core/agent/loop.rs"
    participant LLM as "upstream_client <br/> src-tauri/src/core/agent/upstream.rs"
    participant Tools as "PermissionRegistry <br/> src-tauri/src/core/agent/loop.rs"

    User->>Loop: "Task / Prompt Submission"
    Loop->>LLM: "stream_openai_chat_completions()"
    LLM-->>Loop: "StreamEvent::Token / ToolCall"
    Loop->>Tools: "Check Permission Gates"
    Tools-->>Loop: "PermissionDecision::AllowOnce"
    Loop-->>User: "RunReport & StreamEvent::Done"
```
Sources: [src-tauri/src/core/agent/loop.rs:61-64](), [src-tauri/src/core/agent/upstream.rs:23-29]()

---

## 7.2 Subagents, Skills, and Plugins

Subagents provide specialized system prompts and restricted tool allowlists for discrete subtasks. They are loaded via TOML definitions spanning user, project, plugin, and builtin scopes. Alongside subagents, skill hubs parse skill markdown files to extend capabilities dynamically.

For details on subagent definition registries, builtin subagents (`explore`, `review`, `research`, `general`), git integration, and the plugin system, see [Subagents, Skills, and Plugins](#7.2).

Sources: [src-tauri/src/core/agent/subagent.rs:25-39](), [src-tauri/src/core/agent/project.rs:45-49]()

---

## 7.3 Terminal UI (TUI)

The interactive console (`jan` bare command) provides a rich terminal experience built on `ratatui` and crossterm. It features raw terminal mode setup, Kitty keyboard protocol enhancements, live markdown rendering, syntax highlighting, theme resolution, and find/motion navigation.

For a full description of the TUI architecture, raw terminal modes, themes, vibe settings, keybindings, and snapshot testing, see [Terminal UI (TUI)](#7.3).

Sources: [src-tauri/src/core/cli/tui.rs:1-35](), [src-tauri/src/core/cli/tui.rs:83-135]()

---

## 7.4 Agent Tools Plugin and Sandboxing

The `tauri-plugin-agent-tools` crate provides the underlying execution primitives for filesystem writes, process spawning, command scanning, and permission gates. It implements sandboxing mechanisms such as OS jails and Windows AppContainer isolation to restrict workspace modifications.

For details on tool handlers, process execution, security gates, jail configurations, and the guest-JS API, see [Agent Tools Plugin and Sandboxing](#7.4).

Sources: [src-tauri/src/core/agent/loop.rs:88-90](), [src-tauri/src/core/cli/tui.rs:66-68]()

---

## 7.5 Agent RPC Protocol and ADK

Headless integrations and external language environments communicate with Jan via a structured JSON-RPC / NDJSON protocol (`protocol/rpc-schema.json`). The Agent Development Kits (ADKs) for JavaScript and Python wrap this protocol to drive sessions, streamed turns, and host-provided tools.

For information on the wire specification, RPC message routing, and client bindings, see [Agent RPC Protocol and ADK](#7.5).

Sources: [src-tauri/src/core/cli/rpc.rs:1-25](), [protocol/schema.json:1-1]()

---

## 7.6 CLI Authentication and Telemetry

The CLI manages authentication workflows (including device authorization and keyring storage), model catalog and capability resolution, automatic self-updates, and opt-in OpenTelemetry (OTLP) data exports.

For details on login state handling, provider credential fallback chains, capability discovery, and telemetry pipelines, see [CLI Authentication and Telemetry](#7.6).

Sources: [src-tauri/src/core/cli/auth.rs:1-1](), [src-tauri/src/core/cli/telemetry.rs:1-1]()

---

## 7.7 Cowork Workspace

The Cowork workspace provides an agent-driven, multi-task session interface within the web application. It handles subagent dispatch, turn management across parallel sub-tasks, task panels, and session persistence.

For a full review of the Cowork route implementation and session state management, see [Cowork Workspace](#7.7).

Sources: [docs/src/pages/docs/agent/cli.mdx:1-30]()

---

# Page: Agent Orchestration Loop

# Agent Orchestration Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/pages/docs/agent/cli.mdx](docs/src/pages/docs/agent/cli.mdx)
- [docs/src/pages/docs/agent/context.mdx](docs/src/pages/docs/agent/context.mdx)
- [docs/src/pages/docs/agent/project-config.mdx](docs/src/pages/docs/agent/project-config.mdx)
- [docs/src/pages/docs/agent/slash-commands.mdx](docs/src/pages/docs/agent/slash-commands.mdx)
- [docs/src/pages/docs/agent/subagents.mdx](docs/src/pages/docs/agent/subagents.mdx)
- [protocol/schema.json](protocol/schema.json)
- [src-tauri/jan-cli/src/main.rs](src-tauri/jan-cli/src/main.rs)
- [src-tauri/jan-cli/tests/stream_json_init.rs](src-tauri/jan-cli/tests/stream_json_init.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/default_jan_skill.md](src-tauri/plugins/tauri-plugin-agent-tools/src/default_jan_skill.md)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/spill.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/spill.rs)
- [src-tauri/src/core/agent/builtin_subagents/explore.toml](src-tauri/src/core/agent/builtin_subagents/explore.toml)
- [src-tauri/src/core/agent/builtin_subagents/general.toml](src-tauri/src/core/agent/builtin_subagents/general.toml)
- [src-tauri/src/core/agent/builtin_subagents/research.toml](src-tauri/src/core/agent/builtin_subagents/research.toml)
- [src-tauri/src/core/agent/builtin_subagents/review.toml](src-tauri/src/core/agent/builtin_subagents/review.toml)
- [src-tauri/src/core/agent/commands.rs](src-tauri/src/core/agent/commands.rs)
- [src-tauri/src/core/agent/compaction.rs](src-tauri/src/core/agent/compaction.rs)
- [src-tauri/src/core/agent/context.rs](src-tauri/src/core/agent/context.rs)
- [src-tauri/src/core/agent/events.rs](src-tauri/src/core/agent/events.rs)
- [src-tauri/src/core/agent/global_config.rs](src-tauri/src/core/agent/global_config.rs)
- [src-tauri/src/core/agent/loop.rs](src-tauri/src/core/agent/loop.rs)
- [src-tauri/src/core/agent/mod.rs](src-tauri/src/core/agent/mod.rs)
- [src-tauri/src/core/agent/prefix_stability.rs](src-tauri/src/core/agent/prefix_stability.rs)
- [src-tauri/src/core/agent/project.rs](src-tauri/src/core/agent/project.rs)
- [src-tauri/src/core/agent/subagent.rs](src-tauri/src/core/agent/subagent.rs)
- [src-tauri/src/core/cli/mod.rs](src-tauri/src/core/cli/mod.rs)
- [src-tauri/src/core/cli/protocol_schema.rs](src-tauri/src/core/cli/protocol_schema.rs)
- [src-tauri/src/core/cli/run_report.rs](src-tauri/src/core/cli/run_report.rs)
- [src-tauri/src/core/cli/stream_input.rs](src-tauri/src/core/cli/stream_input.rs)
- [src-tauri/src/core/cli/tui.rs](src-tauri/src/core/cli/tui.rs)

</details>



This page provides a deep technical dive into the server-side agent orchestration loop within the Jan codebase. It covers the core execution loop (`run_orchestration_steered`), the Tauri-free wire protocol (`StreamEvent`), tool invocation batching, the asynchronous permission registry, system prompt prefix stability, context compaction, and non-interactive run reporting.

---

## 1. The Orchestration Loop (`run_orchestration_steered`)

The orchestration engine coordinates multi-turn agent runs, connecting upstream model providers (via OpenAI-compatible SSE streams or local bindings) with the tool execution runtime. The entire orchestration state is captured by `OrchestrationArgs` and driven by the steering loop.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["User Prompt / Task Submission"] --> B["System Prompt Composition"]
      B --> C["Model Inference & Token Stream"]
      C --> D["Tool Call Request Detection"]
      D --> E["Permission Check & Tool Execution"]
      E --> F["Turn Completion or Continuation"]
    end
    subgraph "Code Entity Space"
      G["cli_agent_run() / tui.rs"] --> H["OrchestrationArgs struct"]
      H --> I["run_orchestration_steered()"]
      I --> J["stream_openai_chat_completions()"]
      J --> K["StreamEvent wire emission"]
      K --> L["PermissionRegistry lookup & settle_permission()"]
    end
    A -.-> G
    B -.-> H
    C -.-> I
    D -.-> J
    E -.-> K
    F -.-> L
```
Sources: `src-tauri/src/core/agent/loop.rs:1-136`(), `src-tauri/src/core/cli/tui.rs:1-7`()

The orchestration loop accepts an `OrchestrationArgs` struct containing shared states such as HTTP clients, provider configurations, local engine handles (`LlamacppState`, `MlxBackendSession`), MCP server instances, and the `PermissionRegistry` [src-tauri/src/core/agent/loop.rs:76-136]().

---

## 2. Wire Events (`StreamEvent`)

Progress and telemetry during an agent run are communicated over a Tauri-free `StreamEvent` sink. This design allows identical orchestration logic to drive the desktop GUI, the TUI (`src-tauri/src/core/cli/tui.rs`), and headless headless shell scripts (`jan cli agent run`).

| Event Variant | Description |
| --- | --- |
| `Token { text }` | Incremental text delta streamed from the model's response. |
| `Reasoning { text }` | Native reasoning content delta (e.g., `<think>` or provider-specific reasoning channel). |
| `Step { index, max }` | Signals the start of a new orchestration turn (1-based index; `max` is the turn cap). |
| `ToolCallStarted { id, name }` | Emitted immediately when a tool's `id` and `name` are resolved, prior to argument streaming. |
| `ToolCallArgsDelta { id, delta }` | Raw JSON argument fragment chunk for live argument previews. |
| `ToolCall { id, name, args }` | Fully parsed tool invocation object with structured arguments. |
| `ToolOutputDelta { id, delta }` | Incremental stdout/stderr fragment produced while a tool runs. |
| `ToolResult { id, content, is_error, diff }` | Terminal output of a completed tool execution. |
| `SubagentStart / Queued / End` | Lifecycle events for nested subagent executions. |

```mermaid
graph TD
    subgraph "Event Sink Architecture"
      UP["upstream::stream_openai_chat_completions"] -->|SSE Chunks| EV["events::StreamEvent"]
      EV -->|Token / Reasoning| UI["TUI Renderer / UI IPC Channel"]
      EV -->|ToolCall / ToolResult| TR["Tool Execution Runtime"]
      EV -->|Done / Error| RR["Run Report Generator"]
    end
```
Sources: `src-tauri/src/core/agent/events.rs:1-137`()

The wire contract protocol version is explicitly declared to enforce compatibility between client consumers and core engines:

```rust
pub const PROTOCOL_VERSION: u32 = 1;
```
Sources: `src-tauri/src/core/agent/events.rs:17-17`()

---

## 3. Tool Invocation Batches

When a model requests tool executions, the loop parses the incoming tool calls, validates them against active permissions, and streams execution progress back to the caller.

1. **Discovery & Streaming**: As tool calls arrive, the loop emits `ToolCallStarted` followed by `ToolCallArgsDelta` chunks [src-tauri/src/core/agent/events.rs:68-78]().
2. **Parsing**: Once complete, a structured `ToolCall` event with parsed `serde_json::Value` arguments is dispatched [src-tauri/src/core/agent/events.rs:79-85]().
3. **Execution & Deltas**: Tools run concurrently where permitted, streaming their output via `ToolOutputDelta` before finalizing with `ToolResult` [src-tauri/src/core/agent/events.rs:86-106]().

```mermaid
sequenceDiagram
    participant Model as LLM Upstream
    participant Loop as run_orchestration_steered
    participant Reg as PermissionRegistry
    participant Tool as Tool Runtime

    Model->>Loop: Stream tool_call chunk (ID, Name)
    Loop->>Loop: Emit ToolCallStarted & ToolCallArgsDelta
    Model->>Loop: Complete tool call payload
    Loop->>Reg: Check tool permissions / gate
    Reg--->Loop: PermissionDecision (Allow / Deny)
    Loop->>Tool: Execute tool invocation
    Tool->>Loop: Emit ToolOutputDelta chunks
    Tool->>Loop: Return ToolResult (content, is_error, diff)
    Loop->>Model: Append tool result message to transcript
```
Sources: `src-tauri/src/core/agent/loop.rs:1-6`, `src-tauri/src/core/agent/events.rs:68-106`()

---

## 4. Permission Registry & Gates

Gated tool calls (such as file modifications, shell commands, or network requests) require explicit authorization before execution. The `PermissionRegistry` manages these asynchronous checkpoints using Tokio oneshot channels.

```rust
pub(crate) type PermissionRegistry =
    Arc<Mutex<HashMap<String, tokio::sync::oneshot::Sender<PermissionDecision>>>>;
```
Sources: `src-tauri/src/core/agent/loop.rs:44-45`()

When a tool requires authorization, the loop generates a unique permission identifier via `next_permission_id()` and inserts a oneshot sender into the `PermissionRegistry`. Out-of-process surfaces or the interactive TUI resolve the prompt via `settle_permission()`:

```rust
pub(crate) async fn settle_permission(
    registry: &PermissionRegistry,
    request_id: &str,
    decision: PermissionDecision,
) -> bool {
    let Some(sender) = registry.lock().await.remove(request_id) else {
        return false;
    };
    let _ = sender.send(decision);
    true
}
```
Sources: `src-tauri/src/core/agent/loop.rs:52-62`()

---

## 5. Prefix Stability & System Prompt Composition

To maximize LLM prompt caching efficiency, the system prompt builder (`src-tauri/src/core/agent/context.rs`) constructs prompts deterministically. Composers are ordered and filtered using placement policies (`PromptSection` and `prefix_allow`) so static instructions remain invariant across turns [src-tauri/src/core/agent/context.rs:1-122](), [src-tauri/src/core/agent/project.rs:65-79]().

```mermaid
graph TD
    subgraph "Prompt Composition Pipeline"
      A["Discover Context Files (JAN.md / AGENTS.md)"] --> B["Load Guidelines & Default Identity"]
      B --> C["Merge Tool Declarations & Skills"]
      C --> D["Apply PromptSection & prefix_allow Filters"]
      D --> E["Cache-Aligned Static Prefix"]
      E --> F["Dynamic Turn Transcript & Tail"]
    end
```
Sources: `src-tauri/src/core/agent/context.rs:86-122`(), `src-tauri/src/core/agent/project.rs:65-79`()

Byte-level prefix stability is guarded by dedicated regression tests ensuring that prompt mutations do not inadvertently invalidate provider-side prompt caches [src-tauri/src/core/agent/prefix_stability.rs:1-64]().

---

## 6. Context Compaction

When conversation lengths approach context window ceilings or token budgets, the compaction subsystem triggers summarization routines to prune older turns without losing essential state.

- **Triggers (`CompactionReason`)**:
  - `Preflight`: Estimated tokens for the next request exceed the preflight threshold [src-tauri/src/core/agent/events.rs:39-41]().
  - `ContextOverflow`: The upstream provider rejected a request with a context length error [src-tauri/src/core/agent/events.rs:42-43]().
  - `SessionBudget`: The run consumed its designated session token budget [src-tauri/src/core/agent/events.rs:44-46]().

- **Phases (`CompactionPhase`)**:
  - `Started`: Summarization task invoked [src-tauri/src/core/agent/events.rs:28-29]().
  - `Finished`: Older messages folded into a summary block [src-tauri/src/core/agent/events.rs:30-30]().
  - `Failed`: Summarizer failed or had nothing to fold; history remains unmodified [src-tauri/src/core/agent/events.rs:31-34]().

```mermaid
graph TD
    subgraph "Compaction Lifecycle"
      A["Token Threshold / Budget Check"] -->|Exceeded| B["Emit CompactionPhase::Started"]
      B --> C["Call Smol Model Summarizer"]
      C -->|Success| D["Replace Historical Turns with Summary"]
      D --> E["Emit CompactionPhase::Finished"]
      C -->|Error / Empty| F["Emit CompactionPhase::Failed"]
    end
```
Sources: `src-tauri/src/core/agent/events.rs:25-46`(), `src-tauri/src/core/agent/compaction.rs:1-50`()

---

## 7. Run Reports & Output Formats

Headless executions (`jan cli agent run`) format their final execution summaries based on the requested `OutputFormat` (`text`, `json`, or `stream-json`) [src-tauri/src/core/cli/run_report.rs:1-50](), [src-tauri/jan-cli/src/main.rs:114-114]().

- **Text**: Streams human-readable tokens directly to standard output.
- **JSON**: Emits a structured result block containing token usage, duration, exit status, and final answer text upon completion.
- **Stream-JSON**: Emits one JSON-serialized `StreamEvent` per line, enabling real-time consumption by external orchestration clients, IDE plugins, or test harness runners.

Sources: `src-tauri/src/core/cli/run_report.rs:1-60`(), `src-tauri/jan-cli/src/main.rs:114-115`()

---

# Page: Subagents, Skills, and Plugins

# Subagents, Skills, and Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/pages/docs/agent/plugins.mdx](docs/src/pages/docs/agent/plugins.mdx)
- [docs/src/pages/docs/agent/subagents.mdx](docs/src/pages/docs/agent/subagents.mdx)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/default_jan_skill.md](src-tauri/plugins/tauri-plugin-agent-tools/src/default_jan_skill.md)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/skills.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/skills.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/spill.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/spill.rs)
- [src-tauri/src/core/agent/builtin_subagents/explore.toml](src-tauri/src/core/agent/builtin_subagents/explore.toml)
- [src-tauri/src/core/agent/builtin_subagents/general.toml](src-tauri/src/core/agent/builtin_subagents/general.toml)
- [src-tauri/src/core/agent/builtin_subagents/research.toml](src-tauri/src/core/agent/builtin_subagents/research.toml)
- [src-tauri/src/core/agent/builtin_subagents/review.toml](src-tauri/src/core/agent/builtin_subagents/review.toml)
- [src-tauri/src/core/agent/context.rs](src-tauri/src/core/agent/context.rs)
- [src-tauri/src/core/agent/git.rs](src-tauri/src/core/agent/git.rs)
- [src-tauri/src/core/agent/plugin_commands.rs](src-tauri/src/core/agent/plugin_commands.rs)
- [src-tauri/src/core/agent/plugins.rs](src-tauri/src/core/agent/plugins.rs)
- [src-tauri/src/core/agent/skill_hub.rs](src-tauri/src/core/agent/skill_hub.rs)
- [src-tauri/src/core/agent/skills.rs](src-tauri/src/core/agent/skills.rs)
- [src-tauri/src/core/mcp/oauth.rs](src-tauri/src/core/mcp/oauth.rs)
- [web-app/src/containers/CoworkTasksChip.tsx](web-app/src/containers/CoworkTasksChip.tsx)
- [web-app/src/containers/SkillSelector.tsx](web-app/src/containers/SkillSelector.tsx)
- [web-app/src/containers/__tests__/SkillSelector.test.tsx](web-app/src/containers/__tests__/SkillSelector.test.tsx)
- [web-app/src/containers/dialogs/SkillsManagerDialog.tsx](web-app/src/containers/dialogs/SkillsManagerDialog.tsx)
- [web-app/src/hooks/__tests__/useCoworkSessions.test.ts](web-app/src/hooks/__tests__/useCoworkSessions.test.ts)
- [web-app/src/hooks/useCoworkSessions.ts](web-app/src/hooks/useCoworkSessions.ts)
- [web-app/src/hooks/useSkills.ts](web-app/src/hooks/useSkills.ts)
- [web-app/src/routes/__tests__/coworkSkills.test.tsx](web-app/src/routes/__tests__/coworkSkills.test.tsx)

</details>



This page details the implementation of subagents, skills, and plugins within Jan's agent engine (`src-tauri/src/core/agent/`). It covers subagent definitions, built-in execution behaviors (`explore`, `review`, `research`, `general`), markdown-based skill storage, scope resolution (`SkillScope`), git-backed plugin management (`plugins.rs`, `git.rs`), and frontend hook orchestration (`useSkills.ts`).

---

## 1. Subagent Definitions and Registries

Subagents allow the main agent to delegate tasks to isolated worker instances that execute with separate context windows and restricted tool allowlists. 

### Implementation & Configuration
Subagent configurations are defined using TOML manifests located in `src-tauri/src/core/agent/builtin_subagents/`. Each subagent manifest declares its identity, description, model tier, allowed tools, and system prompt.

For instance, the `explore` subagent (`src-tauri/src/core/agent/builtin_subagents/explore.toml:1-14`) is configured as a read-only codebase explorer running on the lightweight `smol` model:
```toml
name = "explore"
description = "Read-only codebase explorer on the cheap smol model..."
model = "smol"
allowed_tools = ["read", "ls", "find", "grep"]
system_prompt = """..."""
```

Similarly, the `review` subagent (`src-tauri/src/core/agent/builtin_subagents/review.toml:1-14`) inherits the session's model and restricts execution to verification tasks without file-writing capabilities:
```toml
name = "review"
description = "Code reviewer on the session's model..."
model = "inherit"
system_prompt = """..."""
```

The `research` subagent (`src-tauri/src/core/agent/builtin_subagents/research.toml:1-13`) focuses on external and current information gathering via web fetching and documentation retrieval.

### Diagram: Subagent Dispatch & Execution Architecture
```mermaid
graph TD
    A["MainAgentLoop"] -->| "dispatch_subagent" | B["SubagentRegistry"]
    B --> C["explore.toml"]
    B --> D["review.toml"]
    B --> E["research.toml"]
    B --> F["general.toml"]
    C --> G["IsolateContextWindow"]
    D --> G
    E --> G
    F --> G
    G --> H["RunWorkerLoop"]
```
*Sources: `src-tauri/src/core/agent/builtin_subagents/explore.toml:1-14`, `src-tauri/src/core/agent/builtin_subagents/review.toml:1-14`, `src-tauri/src/core/agent/builtin_subagents/research.toml:1-13`*

---

## 2. Skill Hubs and Skill Markdown

Jan implements per-project and user-wide skill storage using Markdown files with optional YAML frontmatter (`src-tauri/src/core/agent/skills.rs:1-180`).

### Skill Storage Layout & Resolution
A skill can be structured as:
1. A folder skill (`<name>/SKILL.md`) that may bundle auxiliary scripts or resources alongside the markdown definition.
2. A legacy flat markdown file (`<name>.md`).

Frontmatter parsing separates YAML metadata from the markdown body (`src-tauri/src/core/agent/skills.rs:137-169`):
```rust
pub(crate) fn split_frontmatter(content: &str) -> (Option<String>, String)
```

The recognized frontmatter attributes include `name`, `description`, `user-invocable`, and `disable-model-invocation` (`src-tauri/src/core/agent/skills.rs:112-126`). These flags control invocation boundaries:
- `user-invocable: false` hides the skill from the human's slash command popup while retaining model invocation.
- `disable-model-invocation: true` hides the skill description from the model's prompt catalog while keeping it user-invocable.

### Skill Scopes
Skills are categorized by `SkillScope` (`src-tauri/src/core/agent/skills.rs:48-53`):
- `SkillScope::Project`: Project-specific skills.
- `SkillScope::Plugin`: Skills contributed by installed plugins (qualified as `<plugin>:<name>`).
- `SkillScope::User`: User-wide skills stored in `~/.jan/skills/`.
- `SkillScope::Builtin`: Default built-in capabilities such as the default Jan skill (`src-tauri/plugins/tauri-plugin-agent-tools/src/default_jan_skill.md:1-83`).

### Frontend Integration
The React hook `useSkills` (`web-app/src/hooks/useSkills.ts:64-167`) manages skill CRUD operations and synchronization with Tauri backend commands:
- `effectiveEnabled` (`web-app/src/hooks/useSkills.ts:28-37`) resolves the project whitelist (`[skills].enabled`).
- `storedEnabled` (`web-app/src/hooks/useSkills.ts:40-44`) encodes enabled sets back into TOML whitelist configurations.

### Diagram: Skill Resolution Pipeline
```mermaid
graph TD
    A["useSkills(folder)"] --> B["skillStore.storeScope"]
    A --> C["skillStore.projectScope(folder)"]
    B --> D["MergeAndShadowRules"]
    C --> D
    D --> E["effectiveEnabled()"]
    E --> F["SkillSelectorUI"]
```
*Sources: `src-tauri/src/core/agent/skills.rs:48-110`, `web-app/src/hooks/useSkills.ts:28-118`*

---

## 3. Git Integration and Plugin System

Plugins package sets of skills, commands, agent definitions, and optional MCP declarations inside isolated directories (`src-tauri/src/core/agent/plugins.rs:1-26`).

### Plugin Directory Structure and Manifests
An installed plugin resides at `~/.jan/projects/<slug>/plugins/<name>/` and is cloned directly from a git repository. It may contain:
- `skills/`: Folder skills or flat markdown skills.
- `commands/`: Slash-invocable prompt templates (`src-tauri/src/core/agent/plugin_commands.rs:1-38`).
- `agents/`: Dispatchable subagent definitions.
- `plugin.toml` / `.claude-plugin/plugin.json`: Metadata manifests (`src-tauri/src/core/agent/plugins.rs:129-156`).
- `hooks/hooks.json`: Lifecycle hook definitions.

Installing a plugin executes no local code; it only clones the repository (`--depth 1`) and validates structure (`docs/src/pages/docs/agent/plugins.mdx:76-79`).

### Git-Backed Workspace Snapshots
To make agent runs revertible, Jan uses direct `git` command invocations (`src-tauri/src/core/agent/git.rs:1-25`). Instead of scanning the entire working tree, snapshots checkpoint exact changed paths reported by tool calls (`edit`/`write`), staging them into a throwaway index file (`GIT_INDEX_FILE`) and recording commit objects reachable via hidden refs (`refs/jan/agent/snapshots/<id>`) (`src-tauri/src/core/agent/git.rs:88-103`).

### Diagram: Git-Backed Plugin & Snapshot Lifecycle
```mermaid
graph TD
    A["jan plugin install <url>"] --> B["plugins.rs:GitInstall"]
    B --> C["CloneRepo(--depth 1)"]
    C --> D["ValidatePayloadStructure"]
    D --> E["~/.jan/projects/<slug>/plugins/<name>/"]
    F["AgentTurnExecution"] --> G["git.rs:run()"]
    G --> H["ThrowawayIndex(GIT_INDEX_FILE)"]
    H --> I["refs/jan/agent/snapshots/<id>"]
```
*Sources: `src-tauri/src/core/agent/plugins.rs:1-117`, `src-tauri/src/core/agent/git.rs:55-103`*

---

## Sources

- `src-tauri/src/core/agent/context.rs` [src-tauri/src/core/agent/context.rs:1-126]()
- `src-tauri/src/core/agent/plugins.rs` [src-tauri/src/core/agent/plugins.rs:1-158]()
- `src-tauri/src/core/agent/git.rs` [src-tauri/src/core/agent/git.rs:1-103]()
- `docs/src/pages/docs/agent/subagents.mdx` [docs/src/pages/docs/agent/subagents.mdx:1-155]()
- `src-tauri/src/core/agent/skills.rs` [src-tauri/src/core/agent/skills.rs:1-180]()
- `src-tauri/src/core/agent/builtin_subagents/explore.toml` [src-tauri/src/core/agent/builtin_subagents/explore.toml:1-13]()
- `src-tauri/plugins/tauri-plugin-agent-tools/src/default_jan_skill.md` [src-tauri/plugins/tauri-plugin-agent-tools/src/default_jan_skill.md:1-82]()
- `docs/src/pages/docs/agent/plugins.mdx` [docs/src/pages/docs/agent/plugins.mdx:1-115]()
- `src-tauri/src/core/agent/builtin_subagents/review.toml` [src-tauri/src/core/agent/builtin_subagents/review.toml:1-13]()
- `src-tauri/src/core/agent/plugin_commands.rs` [src-tauri/src/core/agent/plugin_commands.rs:1-38]()
- `src-tauri/src/core/agent/builtin_subagents/research.toml` [src-tauri/src/core/agent/builtin_subagents/research.toml:1-12]()
- `web-app/src/hooks/useSkills.ts` [web-app/src/hooks/useSkills.ts:1-167]()

---

# Page: Terminal UI (TUI)

# Terminal UI (TUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/pages/docs/agent/console.mdx](docs/src/pages/docs/agent/console.mdx)
- [docs/src/pages/docs/agent/hide-secrets.mdx](docs/src/pages/docs/agent/hide-secrets.mdx)
- [docs/src/pages/docs/agent/keybindings.mdx](docs/src/pages/docs/agent/keybindings.mdx)
- [src-tauri/jan-cli/tests/tui_suspend.rs](src-tauri/jan-cli/tests/tui_suspend.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/image.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/image.rs)
- [src-tauri/src/core/agent/reminder.rs](src-tauri/src/core/agent/reminder.rs)
- [src-tauri/src/core/agent/secrets.rs](src-tauri/src/core/agent/secrets.rs)
- [src-tauri/src/core/cli/brand.rs](src-tauri/src/core/cli/brand.rs)
- [src-tauri/src/core/cli/journal.rs](src-tauri/src/core/cli/journal.rs)
- [src-tauri/src/core/cli/tui/find.rs](src-tauri/src/core/cli/tui/find.rs)
- [src-tauri/src/core/cli/tui/highlight.rs](src-tauri/src/core/cli/tui/highlight.rs)
- [src-tauri/src/core/cli/tui/markdown.rs](src-tauri/src/core/cli/tui/markdown.rs)
- [src-tauri/src/core/cli/tui/motion.rs](src-tauri/src/core/cli/tui/motion.rs)
- [src-tauri/src/core/cli/tui/tests/perf.rs](src-tauri/src/core/cli/tui/tests/perf.rs)
- [src-tauri/src/core/cli/tui/tests/snapshot.rs](src-tauri/src/core/cli/tui/tests/snapshot.rs)
- [src-tauri/src/core/cli/tui/tests/snapshots/agents_inspector_detail.snap](src-tauri/src/core/cli/tui/tests/snapshots/agents_inspector_detail.snap)
- [src-tauri/src/core/cli/tui/tests/snapshots/agents_inspector_list.snap](src-tauri/src/core/cli/tui/tests/snapshots/agents_inspector_list.snap)
- [src-tauri/src/core/cli/tui/tests/snapshots/header_idle_ready.snap](src-tauri/src/core/cli/tui/tests/snapshots/header_idle_ready.snap)
- [src-tauri/src/core/cli/tui/tests/snapshots/header_parked_waiting.snap](src-tauri/src/core/cli/tui/tests/snapshots/header_parked_waiting.snap)
- [src-tauri/src/core/cli/tui/tests/snapshots/header_parked_watching.snap](src-tauri/src/core/cli/tui/tests/snapshots/header_parked_watching.snap)
- [src-tauri/src/core/cli/tui/tests/snapshots/header_running_thinking_reduced_motion.snap](src-tauri/src/core/cli/tui/tests/snapshots/header_running_thinking_reduced_motion.snap)
- [src-tauri/src/core/cli/tui/tests/snapshots/header_running_working_with_turn_and_cache.snap](src-tauri/src/core/cli/tui/tests/snapshots/header_running_working_with_turn_and_cache.snap)
- [src-tauri/src/core/cli/tui/tests/snapshots/permission_prompt_diff_ansi16.snap](src-tauri/src/core/cli/tui/tests/snapshots/permission_prompt_diff_ansi16.snap)
- [src-tauri/src/core/cli/tui/tests/snapshots/permission_prompt_exec.snap](src-tauri/src/core/cli/tui/tests/snapshots/permission_prompt_exec.snap)
- [src-tauri/src/core/cli/tui/tests/snapshots/permission_prompt_subagent_queued.snap](src-tauri/src/core/cli/tui/tests/snapshots/permission_prompt_subagent_queued.snap)
- [src-tauri/src/core/cli/tui/tests/snapshots/subagent_dock_cache_rates.snap](src-tauri/src/core/cli/tui/tests/snapshots/subagent_dock_cache_rates.snap)
- [src-tauri/src/core/cli/tui/tests/snapshots/subagent_dock_overflow.snap](src-tauri/src/core/cli/tui/tests/snapshots/subagent_dock_overflow.snap)
- [src-tauri/src/core/cli/tui/tests/snapshots/todo_panel_single_phase.snap](src-tauri/src/core/cli/tui/tests/snapshots/todo_panel_single_phase.snap)
- [src-tauri/src/core/cli/tui/tests/snapshots/todo_panel_split_with_agents.snap](src-tauri/src/core/cli/tui/tests/snapshots/todo_panel_split_with_agents.snap)
- [src-tauri/src/core/cli/tui/tests/snapshots/todo_panel_stacked_narrow.snap](src-tauri/src/core/cli/tui/tests/snapshots/todo_panel_stacked_narrow.snap)
- [src-tauri/src/core/cli/tui/tests/snapshots/transcript_closed_tool_group.snap](src-tauri/src/core/cli/tui/tests/snapshots/transcript_closed_tool_group.snap)
- [src-tauri/src/core/cli/tui/tests/snapshots/transcript_edit_with_diff.snap](src-tauri/src/core/cli/tui/tests/snapshots/transcript_edit_with_diff.snap)
- [src-tauri/src/core/cli/tui/tests/snapshots/transcript_error_and_warning_notes.snap](src-tauri/src/core/cli/tui/tests/snapshots/transcript_error_and_warning_notes.snap)
- [src-tauri/src/core/cli/tui/tests/snapshots/transcript_failed_tool_call.snap](src-tauri/src/core/cli/tui/tests/snapshots/transcript_failed_tool_call.snap)
- [src-tauri/src/core/cli/tui/tests/snapshots/transcript_finished_shell_command.snap](src-tauri/src/core/cli/tui/tests/snapshots/transcript_finished_shell_command.snap)
- [src-tauri/src/core/cli/tui/tests/snapshots/transcript_finished_shell_command_open.snap](src-tauri/src/core/cli/tui/tests/snapshots/transcript_finished_shell_command_open.snap)
- [src-tauri/src/core/cli/tui/tests/snapshots/transcript_folded_reasoning_and_answer.snap](src-tauri/src/core/cli/tui/tests/snapshots/transcript_folded_reasoning_and_answer.snap)
- [src-tauri/src/core/cli/tui/tests/snapshots/transcript_markdown_answer_with_receipt.snap](src-tauri/src/core/cli/tui/tests/snapshots/transcript_markdown_answer_with_receipt.snap)
- [src-tauri/src/core/cli/tui/tests/snapshots/transcript_running_shell_command.snap](src-tauri/src/core/cli/tui/tests/snapshots/transcript_running_shell_command.snap)
- [src-tauri/src/core/cli/tui/tests/snapshots/transcript_user_tool_and_answer.snap](src-tauri/src/core/cli/tui/tests/snapshots/transcript_user_tool_and_answer.snap)
- [src-tauri/src/core/cli/tui/theme.rs](src-tauri/src/core/cli/tui/theme.rs)
- [src-tauri/src/core/cli/tui/vibe_setting.rs](src-tauri/src/core/cli/tui/vibe_setting.rs)

</details>



## Purpose and Scope
The Terminal UI (TUI) serves as the primary interactive console interface for Jan Agent (`docs/src/pages/docs/agent/console.mdx:1-19`()). Built using Rust and the `Ratatui` framework [src-tauri/src/core/cli/tui/find.rs:1-157](), it provides a high-performance, terminal-native chat and agent supervision environment. This page details the implementation of raw terminal configuration, markdown and syntax highlight rendering, multi-depth theme management, in-transcript search (`/find`), motion preferences, plain-language settings generation (`/vibe-setting`), secret masking (`secrets.rs`), and pixel-level snapshot testing (`snapshot.rs`).

---

## 1. TUI Architecture and Rendering Pipeline

The TUI operates as a synchronous render loop driven by terminal events. User inputs, agent streaming tokens, and background subagent progress are dispatched to the central `App` state model, which formats text into styled `ratatui::text::Line` spans.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserInput[""UserTerminalInput""] --> EventLoop[""CrosstermEventLoop""]
        StreamTokens[""AIModelStreamTokens""] --> AppState[""AppStateMachine""]
    end

    subgraph "CodeEntitySpace"
        EventLoop --> AppState
        AppState --> FindModule[""FindModule: find.rs""]
        AppState --> MarkdownRenderer[""MarkdownEngine: markdown.rs""]
        AppState --> Highlighter[""SyntaxHighlighter: highlight.rs""]
        MarkdownRenderer --> ThemeResolver[""ThemeManager: theme.rs""]
        Highlighter --> ThemeResolver
        FindModule --> RatatuiTerminal[""RatatuiTerminalBuffer""]
        MarkdownRenderer --> RatatuiTerminal
        Highlighter --> RatatuiTerminal
    end

    RatatuiTerminal --> ScreenOutput[""RenderedTerminalUI""]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: TUI Architecture bridging user events to Ratatui rendering entities.*

**Sources:**
- `docs/src/pages/docs/agent/console.mdx:1-60`
- `src-tauri/src/core/cli/tui/find.rs:1-51`
- `src-tauri/src/core/cli/tui/markdown.rs:1-27`
- `src-tauri/src/core/cli/tui/theme.rs:1-89`

---

## 2. Markdown, Formatting, and Syntax Highlighting

Assistant responses and reasoning blocks are processed into Ratatui structures via `markdown.rs` and `highlight.rs`. 

- **Assistant Lines & Gutter**: `format_assistant_lines` processes raw prose and native reasoning segments (`src-tauri/src/core/cli/tui/markdown.rs:1-27`()). The `answer_lines` function lays out markdown at `width - 2`, applying a dim bullet (`•`) to the first row and a two-space indentation (`  `) to continuation rows, code blocks, and tables to prevent text overflow (`src-tauri/src/core/cli/tui/markdown.rs:29-65`()).
- **Reasoning Folds**: Live reasoning traces are bounded using `live_assistant_lines`, maintaining a configurable tail limit (`LIVE_REASONING_TAIL_LINES`) to prevent long chains of thought from pushing chat transcripts off screen (`src-tauri/src/core/cli/tui/markdown.rs:85-138`()).

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        ProseInput[""format_assistant_lines()""] --> RunSplitter[""assistant_runs()""]
        RunSplitter -->|Reasoning| ReasoningLines[""reasoning_detail_lines()""]
        RunSplitter -->|Prose| AnswerLines[""answer_lines()""]
        AnswerLines --> MarkdownFormatter[""format_markdown_lines()""]
        MarkdownFormatter --> SpanWrapper[""wrap_spans_at_words()""]
        SpanWrapper --> GutterAppender[""Gutter & Indent Appender""]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: Markdown formatting and indentation pipeline.*

**Sources:**
- `src-tauri/src/core/cli/tui/markdown.rs:1-164`
- `src-tauri/src/core/cli/tui/highlight.rs:1-50`

---

## 3. Themes and Color Depth Management

Terminal themes and color capabilities are resolved process-wide and managed via `theme.rs`.

- **Color Depth (`ColorDepth`)**: Supports `Truecolor` (24-bit RGB), `Ansi256` (xterm palette mapping), and `Ansi16` (16 named ANSI colors) (`src-tauri/src/core/cli/tui/theme.rs:21-40`).
- **Theme Struct**: Encapsulates `light: bool` (background state) and `depth: ColorDepth` (`src-tauri/src/core/cli/tui/theme.rs:43-50`).
- **Fitting & Subdued Palettes**: The `Theme::fit` method translates truecolor RGB codes to the nearest terminal-supported index, while `Theme::subtle` drops complex background tints on 16-color terminals to preserve legibility (`src-tauri/src/core/cli/tui/theme.rs:94-115`).
- **Semantic Roles (`Role`)**: UI elements query semantic roles (`Role::Accent`, `Role::BorderIdle`, `Role::BorderActive`, `Role::Warning`) instead of hardcoded colors, ensuring consistent retheming across platforms (`src-tauri/src/core/cli/tui/theme.rs:171-185`).

**Sources:**
- `src-tauri/src/core/cli/tui/theme.rs:1-185`

---

## 4. Find, Motion, and Vibe Settings

### In-Transcript Search (`find.rs`)
The `/find` command (`Ctrl-F`, `Enter`, `Shift-Enter`) operates directly on the materialised transcript without rebuilding or filtering rows (`src-tauri/src/core/cli/tui/find.rs:1-8`).
- **`Hit` Structure**: Tracks `row`, `detail` (whether the match sits inside a folded detail block), `line`, and `sub` occurrence indices to guarantee steady hit counters across window resizes (`src-tauri/src/core/cli/tui/find.rs:22-29`).
- **Needle Matching**: Case-insensitive substring matching handles unicode folding via `needle()` and `match_ranges()` (`src-tauri/src/core/cli/tui/find.rs:56-91`).

### Vibe Settings (`vibe_setting.rs`)
The `/vibe-setting` command translates natural language prompt requests into validated configuration changes (`src-tauri/src/core/cli/tui/vibe_setting.rs:1-15`).
- **Catalog Generation**: Excludes critical security keys (`EXCLUDED_KEYS = &["claude_code_alias", "hide_secrets"]`) to prevent LLMs from elevating privileges or disabling credential protection (`src-tauri/src/core/cli/tui/vibe_setting.rs:25-48`).
- **Stateless Request Building**: `build_request()` compiles the settings catalog and instructions into a zero-temperature side call, returning a `VibeProposal` containing proposed diffs and validation metadata (`src-tauri/src/core/cli/tui/vibe_setting.rs:131-160`).

**Sources:**
- `src-tauri/src/core/cli/tui/find.rs:1-157`
- `src-tauri/src/core/cli/tui/vibe_setting.rs:1-160`
- `src-tauri/src/core/cli/tui/motion.rs:1-50`

---

## 5. Secret Hiding (`secrets.rs`)

To prevent sensitive tokens, keys, and environment variables from leaking to third-party model providers, the TUI integrates a process-wide secret scrubbing filter (`secrets.rs`) (`src-tauri/src/core/agent/secrets.rs:1-24`).

- **Activation**: Enabled via the `JAN_HIDE_SECRETS` environment variable or global configuration (`src-tauri/src/core/agent/secrets.rs:117-133`).
- **Scrubbing & Reversal**: Outbound requests processed by `HttpModelInvoker::invoke` pass through `SecretFilter`, matching environment variables, database connection URLs, and cryptographic formats against predefined regular expressions (`SHAPES`) (`src-tauri/src/core/agent/secrets.rs:1-105`).
- **HMAC Placeholders**: Detected secrets are replaced with reversible deterministic placeholders (e.g., `$$GITHUBTOKEN_3P8W5JH1TK2Q$$`) derived via an HMAC-SHA256 signature using a per-install key stored in `~/.jan/secret-placeholder.key` (mode `0600`) (`src-tauri/src/core/agent/secrets.rs:15-24`). Model completions are automatically mapped back upon receipt.

**Sources:**
- `src-tauri/src/core/agent/secrets.rs:1-167`

---

## 6. Snapshot Testing with Insta

Layout and styling regressions are guarded by deterministic TUI snapshot tests located in `src-tauri/src/core/cli/tui/tests/snapshot.rs` (`src-tauri/src/core/cli/tui/tests/snapshot.rs:1-28`).

- **Pure Render Frames**: Tests execute inside `pinned()` contexts with reduced motion preferences and fixed themes (`DARK`, `LIGHT`, `ANSI16`) to decouple rendering outputs from system clocks and host terminal color palettes (`src-tauri/src/core/cli/tui/tests/snapshot.rs:54-86`).
- **Buffer Serialization**: `render_snapshot()` serialises ratatui buffers into text grids enclosed by pipe characters (`|`) alongside explicit style attribute runs (`row x0..x1 fg=.. bg=.. mod=..`) (`src-tauri/src/core/cli/tui/tests/snapshot.rs:107-160`).
- **Assertion Flow**: Snapshots are compared against version-controlled `.snap` files in `src-tauri/src/core/cli/tui/tests/snapshots/` using the `insta` crate (`src-tauri/src/core/cli/tui/tests/snapshot.rs:162-166`).

**Sources:**
- `src-tauri/src/core/cli/tui/tests/snapshot.rs:1-175`

---

# Page: Agent Tools Plugin and Sandboxing

# Agent Tools Plugin and Sandboxing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/pages/docs/agent/permissions.mdx](docs/src/pages/docs/agent/permissions.mdx)
- [src-tauri/plugins/tauri-plugin-agent-tools/Cargo.toml](src-tauri/plugins/tauri-plugin-agent-tools/Cargo.toml)
- [src-tauri/plugins/tauri-plugin-agent-tools/build.rs](src-tauri/plugins/tauri-plugin-agent-tools/build.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/guest-js/index.ts](src-tauri/plugins/tauri-plugin-agent-tools/guest-js/index.ts)
- [src-tauri/plugins/tauri-plugin-agent-tools/guest-js/types.ts](src-tauri/plugins/tauri-plugin-agent-tools/guest-js/types.ts)
- [src-tauri/plugins/tauri-plugin-agent-tools/permissions/default.toml](src-tauri/plugins/tauri-plugin-agent-tools/permissions/default.toml)
- [src-tauri/plugins/tauri-plugin-agent-tools/permissions/schemas/schema.json](src-tauri/plugins/tauri-plugin-agent-tools/permissions/schemas/schema.json)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/commands.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/commands.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/lib.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/lib.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/appcontainer.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/appcontainer.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/cmdscan.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/cmdscan.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/gate.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/gate.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/handlers.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/handlers.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/jail.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/jail.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/mod.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/mod.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/monitor.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/monitor.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/proc.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/proc.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/sandbox.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/sandbox.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/schema.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/schema.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/workspace.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/workspace.rs)
- [web-app/src/lib/__tests__/agentTools.test.ts](web-app/src/lib/__tests__/agentTools.test.ts)
- [web-app/src/lib/__tests__/coworkDispatch.test.ts](web-app/src/lib/__tests__/coworkDispatch.test.ts)
- [web-app/src/lib/__tests__/coworkPrompt.test.ts](web-app/src/lib/__tests__/coworkPrompt.test.ts)
- [web-app/src/lib/__tests__/coworkRunner.test.ts](web-app/src/lib/__tests__/coworkRunner.test.ts)
- [web-app/src/lib/__tests__/stepMetadata.test.ts](web-app/src/lib/__tests__/stepMetadata.test.ts)
- [web-app/src/lib/agentTools.ts](web-app/src/lib/agentTools.ts)
- [web-app/src/lib/coworkDispatch.ts](web-app/src/lib/coworkDispatch.ts)
- [web-app/src/lib/coworkPrompt.ts](web-app/src/lib/coworkPrompt.ts)
- [web-app/src/lib/coworkRunner.ts](web-app/src/lib/coworkRunner.ts)
- [web-app/src/lib/stepMetadata.ts](web-app/src/lib/stepMetadata.ts)

</details>



## Purpose and Scope

The `tauri-plugin-agent-tools` crate (`src-tauri/plugins/tauri-plugin-agent-tools/Cargo.toml:1-12`) implements Jan's built-in toolset—encompassing filesystem operations, shell execution, memory, skills, and web utilities. It is designed to be Tauri-agnostic at its core so that both the Jan desktop application (`src-tauri/src/`) and the headless `jan-cli` binary can execute agent workflows through a unified runtime (`src-tauri/plugins/tauri-plugin-agent-tools/Cargo.toml:13-17`). This page details tool handlers, process spawning, static command scanning, permission gating, kernel-level jails, Windows AppContainer sandboxing, workspace storage, and the guest-JS IPC API.

---

## 1. Tool Handlers and Execution Pipeline

Built-in tool execution is coordinated by `execute_builtin` in `src-tauri/plugins/tauri-plugin-agent-tools/src/tools/handlers.rs`. Before a handler runs, the framework fires `PreToolUse` lifecycle hooks [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/handlers.rs:133-154] and wraps the result with `PostToolUse` hooks [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/handlers.rs:156-167]. Errors are returned as strings beginning with `"ERROR:"` rather than Rust `Err` results, ensuring token-level visibility for language models [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/handlers.rs:1-4].

Output filtering and byte/line capping are strictly enforced to protect model context windows:
- `MAX_BYTES` (64 KB) and `MAX_LINES` (2000 lines) bound text outputs [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/handlers.rs:23-24].
- `MAX_IMAGE_BYTES` (20 MB) caps raster image reads before conversion to base64 `image_url` payload structures [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/handlers.rs:25-29].
- `collapse_carriage_returns` strips out redundant `\r` progress update cycles common in `git` or `curl` command streams [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/handlers.rs:105-120].

```mermaid
graph TD
    A["ToolCallInput"] --> B["execute_builtin"]
    B --> C["PreToolUse Hook"]
    C -- "Denied" --> D["Return ERROR String"]
    C -- "Allowed" --> E["execute_builtin_unhooked"]
    E --> F["Path/Sandbox Validation"]
    F --> G["Native Handler Execution"]
    G --> H["PostToolUse Hook"]
    H --> I["ToolResult Return"]

    style A fill:#fff,stroke:#333,stroke-width:1px
    style B fill:#fff,stroke:#333,stroke-width:1px
    style C fill:#fff,stroke:#333,stroke-width:1px
    style D fill:#fff,stroke:#333,stroke-width:1px
    style E fill:#fff,stroke:#333,stroke-width:1px
    style F fill:#fff,stroke:#333,stroke-width:1px
    style G fill:#fff,stroke:#333,stroke-width:1px
    style H fill:#fff,stroke:#333,stroke-width:1px
    style I fill:#fff,stroke:#333,stroke-width:1px
```

Sources: `src-tauri/plugins/tauri-plugin-agent-tools/src/tools/handlers.rs:1-172`

---

## 2. Process-Group Spawning and Shell Abstractions

Shell commands are managed via `src-tauri/plugins/tauri-plugin-agent-tools/src/tools/proc.rs`. To prevent orphan processes and handle timeouts or cancellations cleanly, every shell execution launches as its own process-group leader, ensuring whole-tree termination of descendant subprocesses [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/proc.rs:1-5].

Supported shell interpreters are categorized under `ShellKind`:
- `ShellKind::Posix`: Standard `sh`/`bash` utilizing `-c` [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/proc.rs:46-49].
- `ShellKind::PowerShell`: PowerShell 5.1 (`powershell.exe`) or PowerShell 7 (`pwsh`) driven with flags `-NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -Command` [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/proc.rs:50-51, 94-101].
- `ShellKind::Cmd`: Windows `cmd.exe` using `/D /S /C` [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/proc.rs:52-53, 107].

Plugin-declared environment variables are bound via `set_plugin_env` per project path `BTreeMap<PathBuf, BTreeMap<String, String>>`, with strict validation blocking reserved environment keys (`PATH`, `LD_`, `DYLD_`, `SUDO_`) to prevent sandbox escapes [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/proc.rs:15-42].

```mermaid
graph TD
    A["proc::config_for"] --> B["proc::kind_of"]
    B --> C{"ShellKind Match"}
    C -- "Posix" --> D["Args: -c"]
    C -- "PowerShell" --> E["Args: POWERSHELL_ARGS"]
    C -- "Cmd" --> F["Args: CMD_ARGS"]
    D --> G["tokio::process::Command"]
    E --> G
    F --> G
    G --> H["Process-Group Leader Spawn"]

    style A fill:#fff,stroke:#333,stroke-width:1px
    style B fill:#fff,stroke:#333,stroke-width:1px
    style C fill:#fff,stroke:#333,stroke-width:1px
    style D fill:#fff,stroke:#333,stroke-width:1px
    style E fill:#fff,stroke:#333,stroke-width:1px
    style F fill:#fff,stroke:#333,stroke-width:1px
    style G fill:#fff,stroke:#333,stroke-width:1px
    style H fill:#fff,stroke:#333,stroke-width:1px
```

Sources: `src-tauri/plugins/tauri-plugin-agent-tools/src/tools/proc.rs:1-139`

---

## 3. Static Command Scanning

The execution gate requires static analysis of shell strings via `src-tauri/plugins/tauri-plugin-agent-tools/src/tools/cmdscan.rs`. `scan_command` decomposes compound statements separated by pipes, conditional chains (`&&`, `||`), or substitutions into a set of underlying base binaries (`CommandScan::Bases`), or flags them as opaque (`CommandScan::Opaque`) [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/cmdscan.rs:1-12].

Opaque indicators include dynamic execution primitives (`eval`, `xargs`, `sudo`, `source`), alias-injection commands (`alias`, `shopt`), and PowerShell script-block evaluators (`Invoke-Expression`, `ForEach-Object`) [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/cmdscan.rs:34-116]. This design ensures users cannot grant permissions to a benign command prefix only to have hidden secondary commands execute unchecked [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/cmdscan.rs:1-5].

Sources: `src-tauri/plugins/tauri-plugin-agent-tools/src/tools/cmdscan.rs:1-117`

---

## 4. Permission Gates and Session Grants

Permission policies are enforced by `src-tauri/plugins/tauri-plugin-agent-tools/src/tools/gate.rs`. When an agent invokes a tool, the gate evaluates the action against `GateContext` and returns a `Decision`: `Allow`, `HardDeny(DenyReason)`, or `Prompt(PromptKind)` [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/gate.rs:133-146].

Prompt classifications include `ReadEscape`, `Write`, `WriteEscape`, `Exec`, and `Escalate` (requests to run outside the OS container) [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/gate.rs:12-28]. In-memory `SessionGrants` store user approvals for the active thread session without persisting secrets or elevated capabilities to disk [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/gate.rs:59-68]. Exec permissions are granted per base command via `grant_command` [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/gate.rs:109-116].

```mermaid
graph TD
    A["Tool Invocation"] --> B["gate::gate_call"]
    B --> C{"Check Deny List / Policy"}
    C -- "Matched Deny" --> D["Decision::HardDeny(DenyReason::Policy)"]
    C -- "Passed Policy" --> E{"Path or Exec Check"}
    E -- "Escapes Root" --> F["PromptKind::ReadEscape / WriteEscape"]
    E -- "Shell Exec" --> G["PromptKind::Exec"]
    F --> H{"SessionGrants.covers()?"}
    G --> I{"SessionGrants.covers_command()?"}
    H -- "Yes" --> J["Decision::Allow"]
    H -- "No" --> K["Decision::Prompt"]
    I -- "Yes" --> J
    I -- "No" --> K

    style A fill:#fff,stroke:#333,stroke-width:1px
    style B fill:#fff,stroke:#333,stroke-width:1px
    style C fill:#fff,stroke:#333,stroke-width:1px
    style D fill:#fff,stroke:#333,stroke-width:1px
    style E fill:#fff,stroke:#333,stroke-width:1px
    style F fill:#fff,stroke:#333,stroke-width:1px
    style G fill:#fff,stroke:#333,stroke-width:1px
    style H fill:#fff,stroke:#333,stroke-width:1px
    style I fill:#fff,stroke:#333,stroke-width:1px
    style J fill:#fff,stroke:#333,stroke-width:1px
    style K fill:#fff,stroke:#333,stroke-width:1px
```

Sources: `src-tauri/plugins/tauri-plugin-agent-tools/src/tools/gate.rs:1-146`

---

## 5. Jails and Path Sandboxing

Kernel-level process confinement is managed by `src-tauri/plugins/tauri-plugin-agent-tools/src/tools/jail.rs`, supported by path sanitization logic in `src-tauri/plugins/tauri-plugin-agent-tools/src/tools/sandbox.rs`.

`Backend` variants define the available isolation runtime:
- `Backend::Seatbelt`: macOS `sandbox-exec` policy profiles [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/jail.rs:36-43].
- `Backend::Bubblewrap`: Linux namespace and bind-mount isolation (`bwrap`) [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/jail.rs:41-43].
- `Backend::AppContainer`: Windows lowbox isolation tokens [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/jail.rs:41-43].
- `Backend::None`: Fallback state; shell execution is withheld rather than run unconfined [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/jail.rs:44-46].

Path checks (`escapes_project`, `escapes_read_roots`, `escapes_write_roots`) normalize paths, resolve symbolic links leniently, and verify boundaries against project roots and session scratch directories [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/sandbox.rs:1-132].

Sources: `src-tauri/plugins/tauri-plugin-agent-tools/src/tools/jail.rs:1-61`, `src-tauri/plugins/tauri-plugin-agent-tools/src/tools/sandbox.rs:1-132`

---

## 6. Windows AppContainer Sandboxing

On Windows platforms, OS confinement for the `bash` tool is implemented via Windows AppContainers in `src-tauri/plugins/tauri-plugin-agent-tools/src/tools/appcontainer.rs`. Because process tokens are assigned during process creation, the plugin re-executes its own binary with internal command flags (`sandbox_spawn`) to wrap target processes inside `STARTUPINFOEX` capability profiles. ACL permissions are explicitly granted to the thread workspace directory while isolating system configurations and parent user folders.

Sources: `src-tauri/plugins/tauri-plugin-agent-tools/src/tools/appcontainer.rs:1-150`, `src-tauri/plugins/tauri-plugin-agent-tools/Cargo.toml:119-140`

---

## 7. Workspace Management

File isolation across conversations is handled by `src-tauri/plugins/tauri-plugin-agent-tools/src/workspace.rs`. 
- **Permanent Store**: Houses durable assets such as user memories (`memory/`) and skills (`skills/`) located under the Jan data folder [src-tauri/plugins/tauri-plugin-agent-tools/src/workspace.rs:1-50].
- **Thread Workspace**: Each chat thread receives an ephemeral sandbox directory (`~/.jan/threads/<thread_id>/workspace`) [src-tauri/plugins/tauri-plugin-agent-tools/src/workspace.rs:51-120]. Files written by the agent are confined here and automatically purged when the thread is deleted via `thread_workspace_delete` [src-tauri/plugins/tauri-plugin-agent-tools/src/workspace.rs:121-180]. Startup sweep routines clean up stale scratch paths or unreferenced thread folders [src-tauri/plugins/tauri-plugin-agent-tools/src/workspace.rs:181-250].

Sources: `src-tauri/plugins/tauri-plugin-agent-tools/src/workspace.rs:1-250`, `src-tauri/plugins/tauri-plugin-agent-tools/src/commands.rs:97-159`

---

## 8. Guest-JS API and Tauri Commands

Desktop frontend integration is established through Tauri IPC commands exposed in `src-tauri/plugins/tauri-plugin-agent-tools/src/commands.rs` and consumed via the guest TypeScript bindings in `src-tauri/plugins/tauri-plugin-agent-tools/guest-js/index.ts`. The IPC layer provides workspace path resolution, skill/memory CRUD operations, sandbox sweeping, and tool execution routines (`execute_tool`) for the desktop chat transport layer [src-tauri/plugins/tauri-plugin-agent-tools/src/commands.rs:1-51].

Sources: `src-tauri/plugins/tauri-plugin-agent-tools/src/commands.rs:1-166`, `src-tauri/plugins/tauri-plugin-agent-tools/guest-js/index.ts:1-50`

---

# Page: Agent RPC Protocol and ADK

# Agent RPC Protocol and ADK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/python/README.md](adk/python/README.md)
- [adk/python/jan_adk/_generated.py](adk/python/jan_adk/_generated.py)
- [adk/python/jan_adk/errors.py](adk/python/jan_adk/errors.py)
- [adk/python/jan_adk/runtime.py](adk/python/jan_adk/runtime.py)
- [adk/python/jan_adk/session.py](adk/python/jan_adk/session.py)
- [adk/python/tests/test_adk.py](adk/python/tests/test_adk.py)
- [docs/src/pages/docs/agent/protocol.mdx](docs/src/pages/docs/agent/protocol.mdx)
- [packages/adk/README.md](packages/adk/README.md)
- [packages/adk/src/generated/rpc-types.d.ts](packages/adk/src/generated/rpc-types.d.ts)
- [packages/adk/src/index.d.ts](packages/adk/src/index.d.ts)
- [packages/adk/src/index.js](packages/adk/src/index.js)
- [packages/adk/tests/adk.test.mjs](packages/adk/tests/adk.test.mjs)
- [protocol/rpc-schema.json](protocol/rpc-schema.json)
- [src-tauri/jan-cli/tests/agent_rpc.rs](src-tauri/jan-cli/tests/agent_rpc.rs)
- [src-tauri/src/core/cli/rpc.rs](src-tauri/src/core/cli/rpc.rs)
- [src-tauri/src/core/cli/rpc_schema.rs](src-tauri/src/core/cli/rpc_schema.rs)

</details>



## Purpose and Scope
This page details Jan's Agent RPC Protocol and the Agent Development Kits (ADKs) for JavaScript/TypeScript and Python. The RPC protocol enables an embedding application to spawn a single long-lived headless agent process (`jan cli agent rpc`) that communicates via LF-delimited JSON-RPC over standard input/output. The ADKs manage process lifecycles, session multiplexing, streamed turn events, and host-side tool execution without requiring a full desktop instance of Jan.

Sources: `src-tauri/src/core/cli/rpc.rs:1-40`, `packages/adk/README.md:1-10`, `adk/python/README.md:1-10`

---

## 1. Agent RPC Protocol Architecture & Wire Format

The RPC server runs inside the native binary (`src-tauri/src/core/cli/rpc.rs`) and speaks a strict session-scoped JSON-RPC protocol over line-delimited (LF) stdio. Outbound records on stdout are exclusively protocol JSON envelopes or notifications (`src-tauri/src/core/cli/rpc.rs:1-5`).

### Protocol Schemas and Generation
The schema is defined via `schemars` in Rust (`src-tauri/src/core/cli/rpc_schema.rs`) and serialized into `protocol/rpc-schema.json`. Both JavaScript and Python ADK types (`packages/adk/src/generated/rpc-types.d.ts`, `adk/python/jan_adk/_generated.py`) are code-generated from this file to ensure wire compatibility.

```bash
jan cli agent rpc-schema --out rpc-schema.json
```

| Wire Method / Entity | Code Entity / Rust Struct | Role & Description |
| --- | --- | --- |
| `initialize` | `InitializeParams` | Handshake message establishing client info and protocol version (`src-tauri/src/core/cli/rpc_schema.rs:21-26`). |
| `session/start` | `SessionStartParams` | Creates an isolated agent session with specific workspace, model, and host tools (`src-tauri/src/core/cli/rpc_schema.rs:37-71`). |
| `turn/start` | `TurnStartParams` | Begins an asynchronous agent turn with user input (`src-tauri/src/core/cli/rpc_schema.rs:148-151`). |
| `item/<tag>` | `StreamEvent` | Streamed notifications representing runtime events (`src-tauri/src/core/agent/events.rs`, `docs/src/pages/docs/agent/protocol.mdx:61-68`). |

Title: RPC Handshake and Turn Flow Architecture
```mermaid
graph TD
    Client["Client Process (ADK)"] -->|"InitializeParams"| Stdin["stdin (JSON-RPC)"]
    Stdin -->|"rpc::handle_request"| Dispatcher["src-tauri/src/core/cli/rpc.rs"]
    Dispatcher -->|"SessionStart / TurnStart"| Loop["src-tauri/src/core/agent/loop.rs"]
    Loop -->|"StreamEvent / TurnMessage"| Stdout["stdout (NDJSON / LF-delimited)"]
    Stdout -->|"item/<tag> notification"| Client
    
    subgraph CodeEntitySpace
        Dispatcher
        Loop
        Stdin
        Stdout
    end
```
Sources: `src-tauri/src/core/cli/rpc.rs:1-50`, `src-tauri/src/core/cli/rpc_schema.rs:20-75`, `docs/src/pages/docs/agent/protocol.mdx:14-46`

---

## 2. Session & Turn Orchestration

An RPC process manages multiple concurrent sessions (`Session`), but enforces single-turn execution per session to prevent race conditions over model states and history.

### Active Turn Management
When a client invokes `turn/start`, the runtime spawns an asynchronous task governed by `ActiveTurn` (`src-tauri/src/core/cli/rpc.rs:56-70`). 

* **State Guard**: If a turn is already active on a session, calling mutation verbs (such as model changes or new turns) returns a JSON-RPC error with code `-32001` and `retryable: true` (`src-tauri/src/core/cli/rpc.rs:94-101`).
* **Stream Events**: Streamed items are broadcast through an `mpsc` channel as `TurnMessage::Event` and terminated with `TurnMessage::Finished` (`src-tauri/src/core/cli/rpc.rs:72-75`). Notifications are prefixed with `item/` matching the underlying `StreamEvent` types (`docs/src/pages/docs/agent/protocol.mdx:61-68`).

Sources: `src-tauri/src/core/cli/rpc.rs:27-75`, `src-tauri/src/core/cli/rpc.rs:94-101`

---

## 3. Host Tools & Permission Model

Clients can inject custom host tools during `session/start` or `session/tools/set`. These tools execute in the client process while the model orchestrates their invocation through the RPC boundary.

### Declaring and Answering Host Tools
Host tools are declared with JSON Schema parameters and a capability classifier (`read` or `actuator`) (`src-tauri/src/core/cli/rpc_schema.rs:90-101`):

* **`read`**: Observes state without side-effects. Never prompted, runs concurrently, and is visible in Plan mode (`src-tauri/src/core/cli/rpc_schema.rs:162-169`).
* **`actuator`**: Alters state. Prompted unless `auto_approve` is active, runs sequentially, and is withheld in Plan mode (`src-tauri/src/core/cli/rpc_schema.rs:170-175`).

Title: Host Tool Execution and Permission Flow
```mermaid
graph TD
    Model["AI Model Inference"] -->|"Tool Call Request"| Dispatch["rpc.rs: ActiveTurn"]
    Dispatch -->|"item/tool_request"| HostClient["Client Host Process (ADK)"]
    HostClient -->|"Execute Handler"| ToolHandler["HostTool.handler()"]
    ToolHandler -->|"ToolRespondParams"| ToolResp["tool/respond"]
    ToolResp -->|"Resume Orchestration"| Loop["r#loop::run_orchestration_steered"]

    subgraph CodeEntitySpace
        Dispatch
        ToolHandler
        Loop
    end
```
Sources: `src-tauri/src/core/cli/rpc.rs:112-176`, `src-tauri/src/core/cli/rpc_schema.rs:90-101`, `packages/adk/src/index.d.ts:47-73`

---

## 4. JavaScript/TypeScript & Python ADK Implementation

The ADKs (`@janhq/adk` and `jan_adk`) wrap the JSON-RPC pipe into high-level object models featuring sessions, asynchronous iterators for turns, and thread-safe host tool dispatchers.

### Core ADK Classes

| Class Name | Language | Implementation File | Role & Responsibilities |
| --- | --- | --- | --- |
| `JanRuntime` | JS / TS | `packages/adk/src/index.js` | Spawns and manages the underlying `jan cli agent rpc` process, handles request IDs and routing (`packages/adk/src/index.js:15-136`). |
| `JanSession` | JS / TS | `packages/adk/src/index.js` | Represents an isolated agent session; exposes `.prompt()`, `.tools`, and model configurations. |
| `JanTurn` | JS / TS | `packages/adk/src/index.js` | Implements `Symbol.asyncIterator` for streaming events and an awaitable `.result()` promise (`packages/adk/src/index.js:149-184`). |
| `JanRuntime` | Python | `adk/python/jan_adk/runtime.py` | Manages subprocess pipes, background stderr logging, and thread-safe dispatch queues (`adk/python/jan_adk/runtime.py:63-140`). |

### Event Buffering and Backpressure
To prevent unread agent turns from consuming unbounded memory, the ADK implements an `EventQueue` with a strict item buffer limit (`maxBufferedEvents`). When unread items exceed the threshold, oldest events are dropped while counters track the loss (`packages/adk/src/index.js:90-115`, `packages/adk/README.md:95-101`).

```javascript
// Example usage of the TypeScript ADK Quickstart
import { JanRuntime } from '@janhq/adk'

const runtime = await JanRuntime.start()
const session = await runtime.createSession({ model: 'gpt-4o-mini', ephemeral: true })
const turn = await session.prompt('Summarise this table in one line.')

for await (const event of turn) {
  if (event.type === 'token') process.stdout.write(event.text)
}

const { stopReason } = await turn.result()
await runtime.close()
```

Sources: `packages/adk/README.md:75-94`, `packages/adk/src/index.js:90-142`, `adk/python/jan_adk/runtime.py:63-140`, `adk/python/README.md:79-93`

---

## Sources
* `src-tauri/src/core/cli/rpc.rs`
* `src-tauri/src/core/cli/rpc_schema.rs`
* `src-tauri/jan-cli/tests/agent_rpc.rs`
* `protocol/rpc-schema.json`
* `docs/src/pages/docs/agent/protocol.mdx`
* `packages/adk/src/index.d.ts`
* `packages/adk/src/index.js`
* `packages/adk/README.md`
* `adk/python/jan_adk/runtime.py`
* `adk/python/README.md`

---

# Page: CLI Authentication and Telemetry

# CLI Authentication and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/postCreateCommand.sh](.devcontainer/postCreateCommand.sh)
- [.github/workflows/template-cli-build-windows-arm64.yml](.github/workflows/template-cli-build-windows-arm64.yml)
- [build-tui.sh](build-tui.sh)
- [docs/README.md](docs/README.md)
- [docs/src/pages/docs/agent/adk-nightly.mdx](docs/src/pages/docs/agent/adk-nightly.mdx)
- [docs/src/pages/docs/agent/files.mdx](docs/src/pages/docs/agent/files.mdx)
- [docs/src/pages/docs/agent/index.mdx](docs/src/pages/docs/agent/index.mdx)
- [docs/src/pages/docs/agent/quickstart.mdx](docs/src/pages/docs/agent/quickstart.mdx)
- [docs/src/pages/docs/agent/run-modes.mdx](docs/src/pages/docs/agent/run-modes.mdx)
- [docs/src/pages/docs/agent/telemetry.mdx](docs/src/pages/docs/agent/telemetry.mdx)
- [scripts/install-jan-agent.ps1](scripts/install-jan-agent.ps1)
- [scripts/install-jan-agent.sh](scripts/install-jan-agent.sh)
- [src-tauri/build-utils/buildAppImage.sh](src-tauri/build-utils/buildAppImage.sh)
- [src-tauri/build-utils/shim-linuxdeploy.sh](src-tauri/build-utils/shim-linuxdeploy.sh)
- [src-tauri/jan-cli/tests/telemetry_otlp.rs](src-tauri/jan-cli/tests/telemetry_otlp.rs)
- [src-tauri/src/core/agent/otel/config.rs](src-tauri/src/core/agent/otel/config.rs)
- [src-tauri/src/core/agent/otel/encode.rs](src-tauri/src/core/agent/otel/encode.rs)
- [src-tauri/src/core/agent/otel/mod.rs](src-tauri/src/core/agent/otel/mod.rs)
- [src-tauri/src/core/agent/otel/tests.rs](src-tauri/src/core/agent/otel/tests.rs)
- [src-tauri/src/core/agent/request_headers.rs](src-tauri/src/core/agent/request_headers.rs)
- [src-tauri/src/core/cli/auth/account.rs](src-tauri/src/core/cli/auth/account.rs)
- [src-tauri/src/core/cli/auth/credentials.rs](src-tauri/src/core/cli/auth/credentials.rs)
- [src-tauri/src/core/cli/auth/mod.rs](src-tauri/src/core/cli/auth/mod.rs)
- [src-tauri/src/core/cli/auth/providers.rs](src-tauri/src/core/cli/auth/providers.rs)
- [src-tauri/src/core/cli/device_auth.rs](src-tauri/src/core/cli/device_auth.rs)
- [src-tauri/src/core/cli/login.rs](src-tauri/src/core/cli/login.rs)
- [src-tauri/src/core/cli/model_capabilities.rs](src-tauri/src/core/cli/model_capabilities.rs)
- [src-tauri/src/core/cli/model_catalog.rs](src-tauri/src/core/cli/model_catalog.rs)
- [src-tauri/src/core/cli/providers.rs](src-tauri/src/core/cli/providers.rs)
- [src-tauri/src/core/cli/telemetry.rs](src-tauri/src/core/cli/telemetry.rs)
- [src-tauri/src/core/cli/tokamak.rs](src-tauri/src/core/cli/tokamak.rs)
- [src-tauri/src/core/cli/updater.rs](src-tauri/src/core/cli/updater.rs)
- [src-tauri/src/core/server/provider_secrets.rs](src-tauri/src/core/server/provider_secrets.rs)

</details>



## Purpose and Scope
This document details the architecture and implementation of authentication, provider credential management, model catalog/capability resolution, self-updating mechanisms, and OpenTelemetry (OTLP) export for the headless Jan CLI (`jan-cli`) and agent engine. It covers code structures handling user sign-ins via API keys or OAuth/PKCE flows, persistent credential storage, upstream model discovery, update manifest fetching, and asynchronous telemetry aggregation.

Sources: `src-tauri/src/core/cli/auth/mod.rs:1-12()`, `src-tauri/src/core/cli/auth/providers.rs:1-8()`

---

## 1. CLI Authentication and OAuth/Device Auth Flows

The authentication subsystem handles sign-ins for multiple providers (`codex`, `anthropic`, `opencode`, `deepseek`, `tokamak`) through two main methods:
1. **API Key Authentication**: Involves sanitizing keys via `sanitize_key` and validating them over HTTP via `login_with_api_key`.
2. **OAuth / Device Authorization**: Uses PKCE (Proof Key for Code Exchange) flows managed via `AccountLogin` structures in `src-tauri/src/core/cli/auth/account.rs`.

For OpenAI Codex and Claude, `begin` generates cryptographically secure verifiers and states using `rand` and `sha2` digests:
- **Codex**: Uses standard random hex states and redirects to `https://auth.openai.com/oauth/authorize`.
- **Claude**: Reuses the code verifier as the `state` parameter to comply with Anthropic's OAuth endpoint requirement.

```mermaid
graph TD
    subgraph "Natural Language & CLI Space"
        A["User Inputs API Key / Starts Login"] --> B{"Provider Type?"}
    end

    subgraph "Code Entity Space"
        B -- "API Key" --> C["sanitize_key src-tauri/src/core/cli/auth/providers.rs"]
        C --> D["login_with_api_key src-tauri/src/core/cli/auth/providers.rs"]
        B -- "OAuth" --> E["account::begin src-tauri/src/core/cli/auth/account.rs"]
        E --> F["PKCE Challenge Generation sha2::Sha256"]
        D --> G["CredentialStore::save src-tauri/src/core/cli/auth/credentials.rs"]
        F --> H["Authorization Callback Server"]
    end
```
*Figure 1: Authentication Dispatch and Token Exchange Flow.*

Sources: `src-tauri/src/core/cli/auth/account.rs:71-132()`, `src-tauri/src/core/cli/auth/providers.rs:22-43()`, `src-tauri/src/core/cli/tokamak.rs:10-16()`

---

## 2. Provider Credentials and Secure Keyring Secrets

Credential loading for the CLI is resolved across multiple configuration scopes:
1. **Global Configuration**: `~/.jan/config.toml` user-wide settings.
2. **Desktop Configuration**: Layered additive settings from Tauri's `settings.json` (inherit-only, never written back).
3. **Project Configuration**: Local `agent.toml` `[provider]` overrides.
4. **Environment & CLI Overrides**: Handled by `ProviderOverrides` in `src-tauri/src/core/cli/providers.rs`.

The `with_env` function falls back to environment variables like `JAN_API_KEY` or provider-specific variables (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`) when explicit arguments are absent. The `logout` function executes a strict transaction sequence: clearing the stored credential from the secure `CredentialStore`, removing the non-secret configuration entry via `remove_provider`, and evicting the catalog cache via `crate::core::cli::model_catalog::forget`.

Sources: `src-tauri/src/core/cli/providers.rs:1-57()`, `src-tauri/src/core/cli/auth/providers.rs:47-56()`

---

## 3. Model Catalog and Capability Resolution

Model discovery validates credentials by querying upstream model endpoints. `discover_models` uses a `reqwest::Client` configured with `VERIFY_TIMEOUT` to fetch endpoints such as `{base_url}/models`.

- **Transport Mapping**: `Transport::Anthropic` injects `x-api-key` or `Authorization: Bearer` headers along with required version headers (`anthropic-version`, `anthropic-beta`). `Transport::OpenAi` injects Bearer tokens.
- **Codex Roster Discovery**: Handled by `discover_codex_models`, which targets ChatGPT's backend route (`chatgpt.com/backend-api/codex/models`) using specialized client headers matching reference coding agent requirements.

```mermaid
graph TD
    subgraph "Discovery & Catalog Space"
        A["discover_models src-tauri/src/core/cli/auth/providers.rs"] --> B["reqwest::Client HTTP GET /models"]
        B --> C{"Transport Type?"}
    end

    subgraph "Code Entity Space"
        C -- "Anthropic" --> D["Inject x-api-key / Bearer + anthropic-beta"]
        C -- "OpenAI" --> E["Inject Authorization: Bearer"]
        D --> F["cache_listing src-tauri/src/core/cli/model_catalog.rs"]
        E --> F
        F --> G["parse_models JSON Array Parsing"]
    end
```
*Figure 2: Model Discovery and Roster Parsing Pipeline.*

Sources: `src-tauri/src/core/cli/auth/providers.rs:58-112()`, `src-tauri/src/core/cli/auth/providers.rs:132-156()`, `src-tauri/src/core/cli/auth/mod.rs:38-48()`

---

## 4. Self-Updater and Binary Management

The headless CLI features a built-in update checker and self-updater implemented in `src-tauri/src/core/cli/updater.rs`. 
- **Compilation Tags**: Builds embed `JAN_CLI_UPDATE_CHANNEL` (e.g., `agent-nightly`) and `JAN_CLI_BUILD_VERSION`. Local cargo builds treat these as `None`, making update checks a safe no-op.
- **Analytics Proxy**: Update checks query the analytics proxy (`apps-nightly.jan.ai/agent/update-check`) via `tracked_manifest_url`, appending `SignedRequestHeaders` for usage tracking. If the proxy fails, the system falls back directly to the CDN manifest (`delta.jan.ai/{channel}/manifest.json`).
- **Version Sorting**: `compare_versions` splits semantic version strings and segment arrays numerically to ensure proper sorting of nightly builds (e.g., ensuring build `10` sorts after build `9`).
- **Scripted Installation**: PowerShell and shell installation scripts (e.g., `scripts/install-jan-agent.ps1`) handle downloading, backup rotation (`.old`), and PATH configuration without interfering with desktop app directories.

Sources: `src-tauri/src/core/cli/updater.rs:1-125()`, `scripts/install-jan-agent.ps1:4-10()`

---

## 5. OpenTelemetry Export and Observability

The agent engine includes an opt-in OpenTelemetry export subsystem (`src-tauri/src/core/agent/otel/mod.rs`) for metrics, event logs, and traces over OTLP/HTTP.

- **Non-blocking Architecture**: Calling threads convert agent `StreamEvent` stream items into lightweight owned `Signal` enums and send them through a bounded multi-producer single-consumer channel (`QUEUE_CAPACITY: usize = 4096`). A full queue drops signals gracefully to ensure telemetry failures never stall the agent orchestration loop.
- **Background Worker**: Aggregates signals and executes batch HTTP exports at configured intervals (`OTEL_METRIC_EXPORT_INTERVAL`, `OTEL_LOGS_EXPORT_INTERVAL`), upon run completion, and during shutdown (bounded by `SHUTDOWN_TIMEOUT`).
- **Content Gating**: Free-text fields (such as user prompts and tool arguments) are scrubbed and capped (`CONTENT_CAP`, `ERROR_CAP`) unless explicitly enabled via flags like `OTEL_LOG_USER_PROMPTS` or `OTEL_LOG_TOOL_DETAILS`.
- **Metrics Exported**: Monotonic cumulative or delta counters (controlled by `OTEL_EXPORTER_OTLP_METRICS_TEMPORALITY_PREFERENCE`) tracking session counts (`jan_agent.session.count`), prompt submission frequency (`jan_agent.prompt.count`), token usage by type (`jan_agent.token.usage`), and calculated USD costs (`jan_agent.cost.usage`).

Sources: `src-tauri/src/core/agent/otel/mod.rs:1-111()`, `docs/src/pages/docs/agent/telemetry.mdx:10-23()`

---

# Page: Cowork Workspace

# Cowork Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web-app/src/containers/CoworkTasksPanel.tsx](web-app/src/containers/CoworkTasksPanel.tsx)
- [web-app/src/containers/MessageItem.test.tsx](web-app/src/containers/MessageItem.test.tsx)
- [web-app/src/containers/__tests__/CoworkTasksChip.test.tsx](web-app/src/containers/__tests__/CoworkTasksChip.test.tsx)
- [web-app/src/hooks/__tests__/useCoworkRun.test.ts](web-app/src/hooks/__tests__/useCoworkRun.test.ts)
- [web-app/src/hooks/useCoworkRun.ts](web-app/src/hooks/useCoworkRun.ts)
- [web-app/src/lib/__tests__/agentTools.test.ts](web-app/src/lib/__tests__/agentTools.test.ts)
- [web-app/src/lib/__tests__/coworkDispatch.test.ts](web-app/src/lib/__tests__/coworkDispatch.test.ts)
- [web-app/src/lib/__tests__/coworkPrompt.test.ts](web-app/src/lib/__tests__/coworkPrompt.test.ts)
- [web-app/src/lib/__tests__/coworkRunner.test.ts](web-app/src/lib/__tests__/coworkRunner.test.ts)
- [web-app/src/lib/__tests__/coworkSubagent.test.ts](web-app/src/lib/__tests__/coworkSubagent.test.ts)
- [web-app/src/lib/__tests__/coworkTurns.test.ts](web-app/src/lib/__tests__/coworkTurns.test.ts)
- [web-app/src/lib/__tests__/stepMetadata.test.ts](web-app/src/lib/__tests__/stepMetadata.test.ts)
- [web-app/src/lib/agentActivity.test.ts](web-app/src/lib/agentActivity.test.ts)
- [web-app/src/lib/agentActivity.ts](web-app/src/lib/agentActivity.ts)
- [web-app/src/lib/agentTools.ts](web-app/src/lib/agentTools.ts)
- [web-app/src/lib/coworkDispatch.ts](web-app/src/lib/coworkDispatch.ts)
- [web-app/src/lib/coworkPrompt.ts](web-app/src/lib/coworkPrompt.ts)
- [web-app/src/lib/coworkRunner.ts](web-app/src/lib/coworkRunner.ts)
- [web-app/src/lib/coworkSubagent.ts](web-app/src/lib/coworkSubagent.ts)
- [web-app/src/lib/coworkTurns.ts](web-app/src/lib/coworkTurns.ts)
- [web-app/src/lib/stepMetadata.ts](web-app/src/lib/stepMetadata.ts)
- [web-app/src/routes/cowork.tsx](web-app/src/routes/cowork.tsx)
- [web-app/src/types/coworkSession.ts](web-app/src/types/coworkSession.ts)

</details>



## Purpose and Scope
This page details the implementation of the Cowork route within Jan's web application (`[web-app/src/routes/cowork.tsx](web-app/src/routes/cowork.tsx)`). Cowork provides an autonomous, agent-driven multi-task session workspace equipped with subagent dispatch, explicit turn handling, task panels, and isolated session states.

---

## 1. Cowork Route & Layout Architecture
The Cowork page is mounted via TanStack Router under the route defined in `[web-app/src/routes/cowork.tsx](web-app/src/routes/cowork.tsx)` [151-154]. It manages background execution handles, session-scoped sandboxes, and modular workspace chips and panels for tasks, todos, files, diffs, and models.

### Diagram: Cowork Workspace Architecture (Natural Language to Code Entity Space)
```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        A["User Prompt & Task Selection"]
        B["Plan Mode Review"]
        C["Subagent Fan-out"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        D["Route: Route (web-app/src/routes/cowork.tsx:151-154)"]
        E["Runner: runTurn (web-app/src/lib/coworkRunner.ts:161-211)"]
        F["Dispatcher: dispatchCoworkTool (web-app/src/lib/coworkDispatch.ts:168-186)"]
        G["Subagent: SubagentInbox (web-app/src/lib/coworkSubagent.ts:167-168)"]
    end

    A --> D
    D --> E
    E --> F
    E --> G
    B --> F
    C --> G
```
*Sources: [web-app/src/routes/cowork.tsx:151-154](), [web-app/src/lib/coworkRunner.ts:161-211](), [web-app/src/lib/coworkDispatch.ts:168-186](), [web-app/src/lib/coworkSubagent.ts:167-168]()*

---

## 2. The Agent Execution Loop & Runner
Cowork maintains its execution state outside of standard React components to ensure background sessions continue streaming even when unmounted (`[web-app/src/lib/coworkRunner.ts](web-app/src/lib/coworkRunner.ts)`) [16-26]. The execution loop iterates explicitly through steps, consuming chunks and dispatching tool outputs.

```mermaid
graph TD
    Start["runTurn()"] --> SendStep["sendStep() -> ReadableStream"]
    SendStep --> Consume["consumeStep()"]
    Consume --> CheckTools{"Tool Calls Made?"}
    CheckTools -- Yes --> Dispatch["dispatchCoworkTool()"]
    Dispatch --> CheckSubagent{"Subagent Running?"}
    CheckTools -- No --> Stop["Turn Finished"]
    CheckSubagent -- Yes --> Park["Park & Wait for SubagentInbox"]
    Park --> SendStep
    CheckSubagent -- No --> Stop
```
*Sources: [web-app/src/lib/coworkRunner.ts:16-125]*

Key functions in `[web-app/src/lib/coworkRunner.ts](web-app/src/lib/coworkRunner.ts)`:
- `abortRun(sid, reason)`: Unwinds outer requests, tool handles, subagents, and pending user queries (`[web-app/src/lib/coworkRunner.ts](web-app/src/lib/coworkRunner.ts):108-120`).
- `isRetryableSendError(message)`: Evaluates transport dropouts and connection resets for safe retries (`[web-app/src/lib/coworkRunner.ts](web-app/src/lib/coworkRunner.ts):150-169`).

*Sources: [web-app/src/lib/coworkRunner.ts:16-169]*

---

## 3. Tool Dispatch & Built-in Agent Tools
Tool calls emitted by the model are routed via `dispatchCoworkTool` in `[web-app/src/lib/coworkDispatch.ts](web-app/src/lib/coworkDispatch.ts)` [168-186]. Built-in agent tools are defined in `[web-app/src/lib/agentTools.ts](web-app/src/lib/agentTools.ts)` [39-56].

### Tool Enforcement & Sandbox Status
- `AGENT_TOOL_NAMES`: Includes `read`, `ls`, `find`, `grep`, `write`, `edit`, `shell`, memory tools, skill tools, and `screenshot` (`[web-app/src/lib/agentTools.ts](web-app/src/lib/agentTools.ts):39-56`).
- `getSandboxStatus()`: Queries Tauri backend capability for OS-level sandboxing (e.g., `bubblewrap` on Linux) (`[web-app/src/lib/agentTools.ts](web-app/src/lib/agentTools.ts):89-100`).
- Plan Mode: Enforces read-only restrictions, rejecting mutating tools like `write` or `edit` (`[web-app/src/lib/coworkDispatch.ts](web-app/src/lib/coworkDispatch.ts):174-176`).

*Sources: [web-app/src/lib/agentTools.ts:39-100](), [web-app/src/lib/coworkDispatch.ts:168-186]*

---

## 4. Subagent Orchestration & Inbox
To handle multi-tasking, Cowork delegates long or parallel tasks to nested subagents (`[web-app/src/lib/coworkSubagent.ts](web-app/src/lib/coworkSubagent.ts)` [31-54]). 

### Diagram: Subagent Dispatch & Inbox Flow
```mermaid
graph TD
    Parent["Parent Run Loop"] -->|dispatch_subagent| SubagentCall["runSubagent()"]
    SubagentCall --> Stream["streamText() (Isolated Model Reuse)"]
    Stream --> Complete["Subagent Finishes"]
    Complete --> Inbox["SubagentInbox.finish()"]
    Inbox --> Ping["<SYSTEM> Ping Queued"]
    Ping --> Parent
```
*Sources: [web-app/src/lib/coworkSubagent.ts:31-168]*

- `MAX_PARALLEL_SUBAGENTS`: Set to `3` concurrent child tasks (`[web-app/src/lib/coworkSubagent.ts](web-app/src/lib/coworkSubagent.ts):57`).
- `SubagentInbox`: Manages asynchronous pings returned to the parent runner, ensuring runs stay active until all background work completes (`[web-app/src/lib/coworkSubagent.ts](web-app/src/lib/coworkSubagent.ts):167-168`).

*Sources: [web-app/src/lib/coworkSubagent.ts:31-168]*

---

## 5. Prompt Engineering & System Context
System prompts for Cowork sessions are assembled dynamically via `[web-app/src/lib/coworkPrompt.ts](web-app/src/lib/coworkPrompt.ts)`. The builder injects identity guidelines, workspace paths, environment blocks, and memory catalogs.

- `buildCoworkSystemPrompt(opts)`: Constructs the root prompt, handling project folder mounting and plan-mode addendums (`[web-app/src/lib/coworkPrompt.ts](web-app/src/lib/coworkPrompt.ts)`).
- `PLAN_REVIEW_QUESTION_ID`: Special-cases the plan review contract where the model stages todos and requests user confirmation (`[web-app/src/lib/coworkPrompt.ts](web-app/src/lib/coworkPrompt.ts):28-42`).

*Sources: [web-app/src/lib/coworkPrompt.ts:1-77]*

---

## 6. Turn & Message Mapping
Cowork turns are converted into AI SDK compatible UI messages via `coworkTurnsToUIMessages` (`[web-app/src/lib/coworkTurns.ts](web-app/src/lib/coworkTurns.ts)`).

- Native Reasoning: Extracted into distinct reasoning parts ahead of assistant answer content (`[web-app/src/lib/__tests__/coworkTurns.test.ts](web-app/src/lib/__tests__/coworkTurns.test.ts):18-26`).
- Tool Parts: Maps tool turns to `tool-<name>` parts carrying input, streaming states (`input-streaming`, `input-available`), and isolated error or diff outputs (`[web-app/src/lib/__tests__/coworkTurns.test.ts](web-app/src/lib/__tests__/coworkTurns.test.ts):72-121`).

*Sources: [web-app/src/lib/coworkTurns.ts:1-53](), [web-app/src/lib/__tests__/coworkTurns.test.ts:18-121]*

---

# Page: Local API Server

# Local API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/core/agent/genai_bridge.rs](src-tauri/src/core/agent/genai_bridge.rs)
- [src-tauri/src/core/agent/upstream.rs](src-tauri/src/core/agent/upstream.rs)
- [src-tauri/src/core/server/commands.rs](src-tauri/src/core/server/commands.rs)
- [src-tauri/src/core/server/converters.rs](src-tauri/src/core/server/converters.rs)
- [src-tauri/src/core/server/mod.rs](src-tauri/src/core/server/mod.rs)
- [src-tauri/src/core/server/proxy.rs](src-tauri/src/core/server/proxy.rs)
- [src-tauri/src/core/server/remote_provider_commands.rs](src-tauri/src/core/server/remote_provider_commands.rs)
- [src-tauri/src/core/server/tests.rs](src-tauri/src/core/server/tests.rs)
- [web-app/src/containers/ProxyTimeoutInput.tsx](web-app/src/containers/ProxyTimeoutInput.tsx)
- [web-app/src/containers/dialogs/AttachmentIngestionDialog.tsx](web-app/src/containers/dialogs/AttachmentIngestionDialog.tsx)
- [web-app/src/hooks/__tests__/useLocalApiServer.test.ts](web-app/src/hooks/__tests__/useLocalApiServer.test.ts)
- [web-app/src/hooks/useLocalApiServer.ts](web-app/src/hooks/useLocalApiServer.ts)
- [web-app/src/providers/DataProvider.tsx](web-app/src/providers/DataProvider.tsx)
- [web-app/src/routes/settings/claude-code.tsx](web-app/src/routes/settings/claude-code.tsx)
- [web-app/src/routes/settings/local-api-server.tsx](web-app/src/routes/settings/local-api-server.tsx)

</details>



The Local API Server feature enables Jan to expose an OpenAI-compatible HTTP API server running locally (defaulting to `localhost:1337`). It acts as a translating gateway and hyper proxy, allowing external applications, scripts, and AI tools like Claude Code to interact directly with Jan's active local models or configured remote providers.

## Purpose and Scope

The Local API Server provides:
- Standardized OpenAI-compatible HTTP endpoints (`/v1/chat/completions`, etc.) powered by a high-performance `hyper` 1.0 proxy server [src-tauri/src/core/server/proxy.rs:1-10]().
- In-flight request and response transformation for non-OpenAI native wire APIs via the `UpstreamConverter` trait (supporting Anthropic, Google, and OpenAI responses) [src-tauri/src/core/server/converters.rs:94-148]().
- Dual-scheme authentication supporting both `Authorization: Bearer <token>` and `X-Api-Key: <token>` [src-tauri/src/core/server/tests.rs:125-214]().
- Robust CORS handling and trusted host filtering [src-tauri/src/core/server/proxy.rs:10]().
- Dedicated integration workflows for external CLI tools like Claude Code [web-app/src/routes/settings/claude-code.tsx:38-70]().

---

## 1. System Architecture and Hyper Proxy

The Local API Server is instantiated in the Tauri Rust backend via `start_server`, wrapping a hyper HTTP connection loop [src-tauri/src/core/server/commands.rs:23-74](). Incoming HTTP requests are intercepted by the proxy layer, validated for CORS and authentication, and routed to active inference engines (`tauri-plugin-llamacpp`, `tauri-plugin-mlx`) or registered remote providers [src-tauri/src/core/server/commands.rs:52-70]().

### Diagram: Hyper Proxy Routing Architecture (NLS to CES)

```mermaid
graph TB
    subgraph "Natural Language Space"
        ClientApp["External CLI/SDK Client"]
        WebUI["Settings UI LocalAPIServerContent"]
    end

    subgraph "Code Entity Space"
        StartCmd["core::server::commands::start_server"]
        ProxyServer["core::server::proxy::start_server"]
        HttpSvc["hyper::service::service_fn"]
        LlamaState["tauri_plugin_llamacpp::state::LlamacppState"]
        MlxSessions["tauri_plugin_mlx::state::MlxState"]
        RemoteConfigs["core::state::AppState::provider_configs"]
    end

    WebUI -->|"invokes"| StartCmd
    StartCmd -->|"calls"| ProxyServer
    ProxyServer -->|"spawns"| HttpSvc
    ClientApp -->|"HTTP Request localhost:1337"| HttpSvc
    HttpSvc -->|"routes to"| LlamaState
    HttpSvc -->|"routes to"| MlxSessions
    HttpSvc -->|"routes to"| RemoteConfigs
```

*Sources*: [src-tauri/src/core/server/commands.rs:23-74](), [src-tauri/src/core/server/proxy.rs:1-10](), [web-app/src/routes/settings/local-api-server.tsx:163-174]()

The configuration parameters required to initialize the proxy are encapsulated in `StartServerConfig` [src-tauri/src/core/server/commands.rs:11-20]():

```rust
pub struct StartServerConfig {
    pub host: String,
    pub port: u16,
    pub prefix: String,
    pub api_key: String,
    pub trusted_hosts: Vec<String>,
    pub proxy_timeout: u64,
    pub enable_server_tool_execution: Option<bool>,
}
```

*Sources*: [src-tauri/src/core/server/commands.rs:11-20]()

---

## 2. Translating Gateway and Upstream Converters

To support upstreams that do not expose a native OpenAI chat/completions interface (such as Anthropic's `/v1/messages` or Google's `generateContent`), the server employs the `UpstreamConverter` trait [src-tauri/src/core/server/converters.rs:108-148]().

### Diagram: Translating Gateway Pipeline (NLS to CES)

```mermaid
graph TB
    subgraph "Natural Language Space"
        ExtClient["External Client Request"]
    end

    subgraph "Code Entity Space"
        ProxyModule["core::server::proxy"]
        ConverterFn["core::server::converters::converter_for"]
        AnthropicConv["AnthropicMessagesConverter"]
        GoogleConv["GoogleGenerateContentConverter"]
        SseAcc["core::server::converters::SseAccumulator"]
    end

    ExtClient -->|"OpenAI format"| ProxyModule
    ProxyModule -->|"selects via api_type"| ConverterFn
    ConverterFn --> AnthropicConv
    ConverterFn --> GoogleConv
    AnthropicConv -->|"convert_request()"| ProxyModule
    GoogleConv -->|"convert_request()"| ProxyModule
    ProxyModule -->|"rebuilds stream"| SseAcc
```

*Sources*: [src-tauri/src/core/server/converters.rs:90-161](), [src-tauri/src/core/server/proxy.rs:20-35]()

### Key Converter Components

- **`UpstreamConverter` Trait**: Defines methods `upstream_path`, `cache_capability`, `auth_header`, `convert_request`, `convert_response`, and `convert_stream_event` [src-tauri/src/core/server/converters.rs:108-148]().
- **`SseAccumulator`**: Buffers and reassembles Server-Sent Events across network chunk boundaries, handling partial trailing events and CRLF normalization [src-tauri/src/core/server/converters.rs:30-59]().
- **Anthropic Transformation**: `transform_anthropic_to_openai` maps Anthropic payloads and tool schemas into OpenAI-compatible format [src-tauri/src/core/server/proxy.rs:76-142](). Furthermore, `strip_anthropic_billing_header` strips dynamic billing headers (`x-anthropic-billing-header:`) prepended by Claude Code to preserve prompt caching [src-tauri/src/core/server/proxy.rs:150-174]().

*Sources*: [src-tauri/src/core/server/converters.rs:30-148](), [src-tauri/src/core/server/proxy.rs:76-174]()

---

## 3. Authentication and CORS Handling

The Local API Server secures incoming endpoints through token validation and host checking [src-tauri/src/core/server/tests.rs:125-214]().

- **Accepted Auth Headers**: Requests must provide credentials via either `Authorization: Bearer <token>` or `X-Api-Key: <token>` [src-tauri/src/core/server/tests.rs:125-214]().
- **Keyring Persistence**: Remote provider API keys and proxy tokens are synchronized with the OS keyring via `register_provider_config` to protect credentials across sessions [src-tauri/src/core/server/remote_provider_commands.rs:54-107]().
- **CORS Handling**: Cross-Origin Resource Sharing is governed by `is_cors_header` and allowed method/header whitelists tested in `server_tests` [src-tauri/src/core/server/tests.rs:37-121]().

*Sources*: [src-tauri/src/core/server/tests.rs:37-214](), [src-tauri/src/core/server/remote_provider_commands.rs:54-107]()

---

## 4. Lifecycle Management and State

The server state and preferences are managed on the frontend via the `useLocalApiServer` Zustand store and persisted through `backendStorage` [web-app/src/hooks/useLocalApiServer.ts:1-119]().

### Store Properties

| Property | Default | Description |
|----------|---------|-------------|
| `serverPort` | `1337` (Desktop) / `0` (Mobile) | Port binding; `0` enables auto-assignment on mobile [web-app/src/hooks/useLocalApiServer.ts:66]() |
| `serverHost` | `127.0.0.1` | Network interface binding (`127.0.0.1` or `0.0.0.0`) [web-app/src/hooks/useLocalApiServer.ts:22-23]() |
| `apiPrefix` | `/v1` | Base API routing prefix [web-app/src/hooks/useLocalApiServer.ts:28-29]() |
| `apiKey` | `""` | Shared secret for incoming client authentication [web-app/src/hooks/useLocalApiServer.ts:36-37]() |
| `proxyTimeout` | `600` | Upstream request timeout in seconds [web-app/src/hooks/useLocalApiServer.ts:44-45]() |

*Sources*: [web-app/src/hooks/useLocalApiServer.ts:6-49]()

---

## 5. Claude Code Integration

Jan provides a dedicated settings workflow and launcher for Claude Code integrations (`ClaudeCodeIntegration`) [web-app/src/routes/settings/claude-code.tsx:38-70](). 

When launching or running the helper utility:
1. Helper models (`big`, `medium`, `small`) and custom environment variables are retrieved from `useClaudeCodeModel` [web-app/src/routes/settings/claude-code.tsx:59-65]().
2. Inactive models required by the helper configuration are automatically started via `serviceHub.models().startModel` [web-app/src/routes/settings/claude-code.tsx:90-106]().
3. The Local API Server is started via `window.core?.api?.startServer` using the configured host, port, and proxy parameters [web-app/src/routes/settings/claude-code.tsx:141-150]().

*Sources*: [web-app/src/routes/settings/claude-code.tsx:38-183]()

---

# Page: Model Hub

# Model Hub

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlx-server/Sources/MLXServer/ReasoningSplitter.swift](mlx-server/Sources/MLXServer/ReasoningSplitter.swift)
- [mlx-server/Sources/MLXServer/TokenizerAdapter.swift](mlx-server/Sources/MLXServer/TokenizerAdapter.swift)
- [web-app/src/components/ai-elements/reasoning.tsx](web-app/src/components/ai-elements/reasoning.tsx)
- [web-app/src/components/ui/hover-card.tsx](web-app/src/components/ui/hover-card.tsx)
- [web-app/src/components/ui/switch.tsx](web-app/src/components/ui/switch.tsx)
- [web-app/src/containers/DownloadButton.tsx](web-app/src/containers/DownloadButton.tsx)
- [web-app/src/containers/MlxModelDownloadAction.tsx](web-app/src/containers/MlxModelDownloadAction.tsx)
- [web-app/src/containers/ModelDownloadAction.tsx](web-app/src/containers/ModelDownloadAction.tsx)
- [web-app/src/containers/ModelInfoHoverCard.tsx](web-app/src/containers/ModelInfoHoverCard.tsx)
- [web-app/src/hooks/__tests__/useModelSources.test.ts](web-app/src/hooks/__tests__/useModelSources.test.ts)
- [web-app/src/hooks/useModelSources.ts](web-app/src/hooks/useModelSources.ts)
- [web-app/src/lib/modelCompatibility.ts](web-app/src/lib/modelCompatibility.ts)
- [web-app/src/routes/hub/$modelId.tsx](web-app/src/routes/hub/$modelId.tsx)
- [web-app/src/routes/hub/__tests__/huggingface-conversion.test.ts](web-app/src/routes/hub/__tests__/huggingface-conversion.test.ts)
- [web-app/src/routes/hub/index.tsx](web-app/src/routes/hub/index.tsx)
- [web-app/src/services/__tests__/models.test.ts](web-app/src/services/__tests__/models.test.ts)

</details>



The Model Hub is Jan's centralized interface for discovering, searching, and downloading AI models. It aggregates models from a curated catalog and HuggingFace, displays model variants and quantizations, validates hardware compatibility via system resource estimation, and manages downloads through the service layer.

For detailed information on catalog fetching, metadata conversion, quantization selection, and caching, see [Model Discovery and Catalog](#9.1). For details on the download manager, file validation, and import flows, see [Model Download and Import](#9.2).

## Overview

The Model Hub exposes a React-router-driven interface `[web-app/src/routes/hub/index.tsx]()` that interacts with the Zustand state store `[web-app/src/hooks/useModelSources.ts]()` and the `DefaultModelsService` `[web-app/src/services/models/default.ts]()`. It bridges remote model registries with local runtime engines.

```mermaid
graph TB
    subgraph "Code Entity Space"
        HubRoute["HubContent<br/>web-app/src/routes/hub/index.tsx"]
        ModelDetailRoute["HubModelDetailContent<br/>web-app/src/routes/hub/$modelId.tsx"]
        ModelSourcesStore["useModelSources<br/>web-app/src/hooks/useModelSources.ts"]
        ModelsService["DefaultModelsService<br/>web-app/src/services/models/default.ts"]
        HoverCard["ModelInfoHoverCard<br/>web-app/src/containers/ModelInfoHoverCard.tsx"]
    end

    HubRoute --> ModelSourcesStore
    ModelDetailRoute --> ModelSourcesStore
    ModelSourcesStore --> ModelsService
    HubRoute --> HoverCard
```
**Model Hub Architecture**

Sources: [web-app/src/routes/hub/index.tsx:100-111](), [web-app/src/hooks/useModelSources.ts:16-46]()

## Model Discovery and Catalog

The Model Hub catalogs models from remote JSON endpoints and allows direct querying of HuggingFace repositories. Models include multi-variant quantizations (GGUF), MLX safetensors shards, and multimodal projectors (`mmproj`). 

For complete details on how catalogs are fetched, parsed, and cached, see [Model Discovery and Catalog](#9.1).

Sources: [web-app/src/services/__tests__/models.test.ts:54-78](), [web-app/src/hooks/useModelSources.ts:22-46]()

## Model Compatibility and Hardware Fit

Before initiating a download, the Model Hub evaluates whether a selected model variant will fit into available system RAM and VRAM. The `ModelInfoHoverCard` component `[web-app/src/containers/ModelInfoHoverCard.tsx]()` utilizes `estimateModelFit` `[web-app/src/lib/modelCompatibility.ts]()` to categorize models into compatibility tiers (`green`, `yellow`, `red`, or `unknown`).

```mermaid
graph TB
    subgraph "Code Entity Space"
        HoverCard["ModelInfoHoverCard<br/>web-app/src/containers/ModelInfoHoverCard.tsx"]
        ModelCompat["estimateModelFit<br/>web-app/src/lib/modelCompatibility.ts"]
        HardwareHook["useHardware<br/>web-app/src/hooks/useHardware.ts"]
        ModelSources["useModelSources<br/>web-app/src/hooks/useModelSources.ts"]
    end

    HoverCard --> HardwareHook
    HoverCard --> ModelCompat
    ModelSources --> HoverCard
```
**Hardware Fit Estimation Pipeline**

Sources: [web-app/src/containers/ModelInfoHoverCard.tsx:71-92](), [web-app/src/lib/modelCompatibility.ts:84-124]()

## Model Download and Import

Model downloads are coordinated via specialized UI action components such as `DownloadButtonPlaceholder` `[web-app/src/containers/DownloadButton.tsx]()`, `MlxModelDownloadAction` `[web-app/src/containers/MlxModelDownloadAction.tsx]`, and `ModelDownloadAction` `[web-app/src/containers/ModelDownloadAction.tsx]()`. These components interface with engine import routines and download stores to track progress and verify file integrity.

For complete details on the Rust download manager, progress events, GGUF/SHA256 validation, and local imports, see [Model Download and Import](#9.2).

```mermaid
graph TB
    subgraph "Code Entity Space"
        DownloadBtn["DownloadButtonPlaceholder<br/>web-app/src/containers/DownloadButton.tsx"]
        MlxDownload["MlxModelDownloadAction<br/>web-app/src/containers/MlxModelDownloadAction.tsx"]
        StandardDownload["ModelDownloadAction<br/>web-app/src/containers/ModelDownloadAction.tsx"]
        ModelsService["DefaultModelsService<br/>web-app/src/services/models/default.ts"]
        EngineManager["EngineManager<br/>@janhq/core"]
    end

    DownloadBtn --> ModelsService
    StandardDownload --> ModelsService
    MlxDownload --> EngineManager
```
**Download Action Routing**

Sources: [web-app/src/containers/DownloadButton.tsx:27-163](), [web-app/src/containers/MlxModelDownloadAction.tsx:16-170](), [web-app/src/containers/ModelDownloadAction.tsx:15-102]()

## Child Pages
- [Model Discovery and Catalog](#9.1) — Detail how models are fetched from the catalog and HuggingFace, including metadata conversion, quant/variant selection, hardware fit estimation, and the caching strategy.
- [Model Download and Import](#9.2) — Explain the Rust download manager, progress tracking and events, file validation (GGUF metadata, SHA256), download error handling, and the import flow for URL-based and local file imports.

---

# Page: Model Discovery and Catalog

# Model Discovery and Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlx-server/Sources/MLXServer/ReasoningSplitter.swift](mlx-server/Sources/MLXServer/ReasoningSplitter.swift)
- [mlx-server/Sources/MLXServer/TokenizerAdapter.swift](mlx-server/Sources/MLXServer/TokenizerAdapter.swift)
- [web-app/src/components/ai-elements/reasoning.tsx](web-app/src/components/ai-elements/reasoning.tsx)
- [web-app/src/components/ui/hover-card.tsx](web-app/src/components/ui/hover-card.tsx)
- [web-app/src/components/ui/switch.tsx](web-app/src/components/ui/switch.tsx)
- [web-app/src/containers/DownloadButton.tsx](web-app/src/containers/DownloadButton.tsx)
- [web-app/src/containers/MlxModelDownloadAction.tsx](web-app/src/containers/MlxModelDownloadAction.tsx)
- [web-app/src/containers/ModelDownloadAction.tsx](web-app/src/containers/ModelDownloadAction.tsx)
- [web-app/src/containers/ModelInfoHoverCard.tsx](web-app/src/containers/ModelInfoHoverCard.tsx)
- [web-app/src/hooks/__tests__/useModelSources.test.ts](web-app/src/hooks/__tests__/useModelSources.test.ts)
- [web-app/src/hooks/useModelSources.ts](web-app/src/hooks/useModelSources.ts)
- [web-app/src/lib/modelCompatibility.ts](web-app/src/lib/modelCompatibility.ts)
- [web-app/src/routes/hub/$modelId.tsx](web-app/src/routes/hub/$modelId.tsx)
- [web-app/src/routes/hub/__tests__/huggingface-conversion.test.ts](web-app/src/routes/hub/__tests__/huggingface-conversion.test.ts)
- [web-app/src/routes/hub/index.tsx](web-app/src/routes/hub/index.tsx)
- [web-app/src/services/__tests__/models.test.ts](web-app/src/services/__tests__/models.test.ts)

</details>



## Purpose and Scope

This document details the **model discovery and catalog system** in Jan, which is responsible for fetching, caching, and displaying available AI models from both a pre-configured catalog and HuggingFace repositories. This system enables users to browse models, view their metadata and quantization variants, select specific variants, estimate hardware fit before downloading, and initiate downloads.

For details on the download pipeline, see [Model Download and Import](8.2). For runtime management, see [Model Management](4.2).

---

## Architecture Overview

The model discovery system connects the React-based UI layer with the `useModelSources` Zustand store, the `DefaultModelsService` service layer, and external APIs (Catalog JSON and HuggingFace).

```mermaid
graph TB
    subgraph "Natural Language Space"
        ModelHubUI["Model Hub UI"]
        ModelDetail["Model Detail View"]
        SearchAndFilter["Search & Filtering"]
    end

    subgraph "Code Entity Space"
        HubContent["HubContent<br/>web-app/src/routes/hub/index.tsx"]
        HubModelDetailContent["HubModelDetailContent<br/>web-app/src/routes/hub/$modelId.tsx"]
        ModelSourcesStore["useModelSources<br/>web-app/src/hooks/useModelSources.ts"]
        ModelsService["DefaultModelsService<br/>web-app/src/services/models/default.ts"]
        ModelInfoHover["ModelInfoHoverCard<br/>web-app/src/containers/ModelInfoHoverCard.tsx"]
    end

    ModelHubUI --> HubContent
    ModelDetail --> HubModelDetailContent
    SearchAndFilter --> HubContent

    HubContent --> ModelSourcesStore
    HubModelDetailContent --> ModelSourcesStore
    ModelSourcesStore --> ModelsService
    HubContent --> ModelInfoHover

    classDef ns fill:none,stroke:#000,stroke-width:2px;
    class HubContent,HubModelDetailContent,ModelSourcesStore,ModelsService,ModelInfoHover ns;
```

Sources: [web-app/src/routes/hub/index.tsx:107-145](), [web-app/src/routes/hub/$modelId.tsx:43-89](), [web-app/src/hooks/useModelSources.ts:16-57]()

---

## Catalog Data Model and Types

The catalog system defines structured types for models, quantizations, and metadata (`CatalogModel`, `ModelQuant`, `MMProjModel`, `SafetensorsFile`) [web-app/src/services/models/types.ts]().

```mermaid
classDiagram
    class CatalogModel {
        +string model_name
        +string display_name
        +string description
        +string library_name
        +string developer
        +number downloads
        +number num_quants
        +ModelQuant[] quants
        +ModelQuant[] specQuants
        +MMProjModel[] mmproj_models
        +SafetensorsFile[] safetensors_files
        +boolean is_mlx
        +string readme
    }

    class ModelQuant {
        +string model_id
        +string path
        +string file_size
        +string sha256
    }

    class MMProjModel {
        +string model_id
        +string path
        +string file_size
    }

    CatalogModel --> ModelQuant : "quants"
    CatalogModel --> MMProjModel : "mmproj_models"
```

Sources: [web-app/src/routes/hub/index.tsx:206-210](), [web-app/src/services/__tests__/models.test.ts:3-4]()

---

## Model Sources and Caching Strategy

Model catalogs are fetched asynchronously and cached locally to avoid redundant network requests.

### Zustand Persistence (`useModelSources`)

The `useModelSources` hook manages the model catalog state using Zustand with persistence middleware (`createJSONStorage` backed by browser `localStorage` under `model-sources-settings`) [web-app/src/hooks/useModelSources.ts:16-57]().

```mermaid
sequenceDiagram
    participant UI as "HubContent<br/>web-app/src/routes/hub/index.tsx"
    participant Store as "useModelSources<br/>web-app/src/hooks/useModelSources.ts"
    participant Service as "DefaultModelsService<br/>web-app/src/services/models/default.ts"
    participant Cache as "localStorage<br/>model-sources-settings"

    UI->>Store: fetchSources()
    Store->>Service: fetchModelCatalog()
    Service-->>Store: CatalogModel[]
    Store->>Cache: persist sources
    Store-->>UI: update state.sources
```

Sources: [web-app/src/hooks/useModelSources.ts:22-46](), [web-app/src/hooks/__tests__/useModelSources.test.ts:7-11]()

---

## Hub User Interface and Search Ranking

The Hub view (`HubContent`) provides debounced fuzzy searching via `Fuse.js`, prioritization of exact matches, quantization tier tagging, and sorting (`newest`, `most-downloaded`, `mlx`, `gguf`) [web-app/src/routes/hub/index.tsx:115-199]().

### Quantization Tiers

Models are categorized into quantization tiers (`Large`, `Balanced`, `Small`) using regular expression heuristics matching quantization suffixes like `f16`, `q8`, `q4_k`, or `iq2` [web-app/src/routes/hub/index.tsx:75-98]().

Sources: [web-app/src/routes/hub/index.tsx:115-199]()

---

## Hardware Fit Estimation

Before downloading, the UI estimates whether a model will fit into the user's available memory using `estimateModelFit` and `ModelInfoHoverCard` [web-app/src/containers/ModelInfoHoverCard.tsx:71-92]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        CompatibilityCheck["Device Compatibility Check"]
        FitStatusDisplay["Fit Tier Indication"]
    end

    subgraph "Code Entity Space"
        HoverCard["ModelInfoHoverCard<br/>web-app/src/containers/ModelInfoHoverCard.tsx"]
        EstimateFit["estimateModelFit<br/>web-app/src/lib/modelCompatibility.ts"]
        ParseSize["parseFileSize<br/>web-app/src/lib/modelCompatibility.ts"]
        SumMlx["sumMlxModelBytes<br/>web-app/src/lib/modelCompatibility.ts"]
    end

    CompatibilityCheck --> HoverCard
    HoverCard --> ParseSize
    HoverCard --> SumMlx
    ParseSize --> EstimateFit
    SumMlx --> EstimateFit
    EstimateFit --> FitStatusDisplay

    classDef ns fill:none,stroke:#000,stroke-width:2px;
    class HoverCard,EstimateFit,ParseSize,SumMlx ns;
```

### Fit Tiers

| Tier | Status Label | Description |
|------|-------------|-------------|
| `green` | Fits | Should run comfortably on your device [web-app/src/containers/ModelInfoHoverCard.tsx:43-47]() |
| `yellow` | May be slow | Will run but leaves little memory headroom [web-app/src/containers/ModelInfoHoverCard.tsx:48-54]() |
| `red` | Won't fit | Likely exceeds available memory [web-app/src/containers/ModelInfoHoverCard.tsx:55-61]() |
| `unknown` | Fit unknown | Could not estimate requirements [web-app/src/containers/ModelInfoHoverCard.tsx:62-68]() |

Sources: [web-app/src/containers/ModelInfoHoverCard.tsx:71-92](), [web-app/src/lib/modelCompatibility.ts:29-124]()

---

## Model Detail Page and README Fetching

The model detail page (`HubModelDetailContent` in `web-app/src/routes/hub/$modelId.tsx`) retrieves repository metadata and loads documentation [web-app/src/routes/hub/$modelId.tsx:43-89](). It executes a two-stage fallback when loading README files: attempting a standard unauthenticated fetch first, then retrying with an `Authorization` Bearer token if the repository is private or requires authentication [web-app/src/routes/hub/$modelId.tsx:171-198]().

Sources: [web-app/src/routes/hub/$modelId.tsx:71-85](), [web-app/src/routes/hub/$modelId.tsx:171-198]()

---

## Download Action Integration

Once a model variant or file set is selected from the Hub or Detail page, components such as `DownloadButtonPlaceholder`, `ModelDownloadAction`, and `MlxModelDownloadAction` interact with the `useDownloadStore` and `DefaultModelsService` to pull metadata and initiate downloads [web-app/src/containers/DownloadButton.tsx:128-163](), [web-app/src/containers/MlxModelDownloadAction.tsx:110-170](), [web-app/src/containers/ModelDownloadAction.tsx:63-102]().

Sources: [web-app/src/containers/DownloadButton.tsx:128-163](), [web-app/src/containers/MlxModelDownloadAction.tsx:110-170](), [web-app/src/containers/ModelDownloadAction.tsx:63-102]()

---

# Page: Model Download and Import

# Model Download and Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlx-server/Sources/MLXServer/ReasoningSplitter.swift](mlx-server/Sources/MLXServer/ReasoningSplitter.swift)
- [mlx-server/Sources/MLXServer/TokenizerAdapter.swift](mlx-server/Sources/MLXServer/TokenizerAdapter.swift)
- [src-tauri/src/core/downloads/commands.rs](src-tauri/src/core/downloads/commands.rs)
- [src-tauri/src/core/downloads/helpers.rs](src-tauri/src/core/downloads/helpers.rs)
- [src-tauri/src/core/downloads/tests.rs](src-tauri/src/core/downloads/tests.rs)
- [src-tauri/src/core/filesystem/helpers.rs](src-tauri/src/core/filesystem/helpers.rs)
- [src-tauri/src/core/filesystem/tests.rs](src-tauri/src/core/filesystem/tests.rs)
- [web-app/src/components/ai-elements/reasoning.tsx](web-app/src/components/ai-elements/reasoning.tsx)
- [web-app/src/components/ui/hover-card.tsx](web-app/src/components/ui/hover-card.tsx)
- [web-app/src/components/ui/switch.tsx](web-app/src/components/ui/switch.tsx)
- [web-app/src/containers/DownloadButton.tsx](web-app/src/containers/DownloadButton.tsx)
- [web-app/src/containers/MlxModelDownloadAction.tsx](web-app/src/containers/MlxModelDownloadAction.tsx)
- [web-app/src/containers/ModelDownloadAction.tsx](web-app/src/containers/ModelDownloadAction.tsx)
- [web-app/src/containers/ModelInfoHoverCard.tsx](web-app/src/containers/ModelInfoHoverCard.tsx)
- [web-app/src/containers/__tests__/DownloadManegement.test.tsx](web-app/src/containers/__tests__/DownloadManegement.test.tsx)
- [web-app/src/hooks/__tests__/useDownloadEvents.test.tsx](web-app/src/hooks/__tests__/useDownloadEvents.test.tsx)
- [web-app/src/hooks/__tests__/useModelSources.test.ts](web-app/src/hooks/__tests__/useModelSources.test.ts)
- [web-app/src/hooks/useDownloadEvents.ts](web-app/src/hooks/useDownloadEvents.ts)
- [web-app/src/hooks/useModelSources.ts](web-app/src/hooks/useModelSources.ts)
- [web-app/src/lib/__tests__/downloadError.test.ts](web-app/src/lib/__tests__/downloadError.test.ts)
- [web-app/src/lib/downloadError.ts](web-app/src/lib/downloadError.ts)
- [web-app/src/lib/modelCompatibility.ts](web-app/src/lib/modelCompatibility.ts)
- [web-app/src/routes/hub/$modelId.tsx](web-app/src/routes/hub/$modelId.tsx)
- [web-app/src/routes/hub/__tests__/huggingface-conversion.test.ts](web-app/src/routes/hub/__tests__/huggingface-conversion.test.ts)
- [web-app/src/routes/hub/index.tsx](web-app/src/routes/hub/index.tsx)
- [web-app/src/services/__tests__/models.test.ts](web-app/src/services/__tests__/models.test.ts)

</details>



## Purpose and Scope

This page describes the model download and import system in Jan, covering how models are downloaded from remote URLs (primarily HuggingFace), imported from local files, validated, and tracked through an event-driven progress system. It details both GGUF-based inference models (`llamacpp`) and Apple Silicon MLX safetensors models (`mlx`), proxy handling, and verification routines.

Sources: [web-app/src/services/__tests__/models.test.ts:96-101](), [src-tauri/src/core/downloads/helpers.rs:109-183]()

---

## System Overview

Jan's download and import system handles three primary execution scenarios:
1. **URL-based downloads**: Downloading models and sidecar files from HuggingFace with automatic metadata fetching (SHA256, file size) and mirror fallback routing [src-tauri/src/core/downloads/helpers.rs:77-94]().
2. **Local file imports**: Importing pre-downloaded GGUF files or multi-file MLX directories from the filesystem via the engine abstractions [web-app/src/services/__tests__/models.test.ts:32-32]().
3. **Multimodal and Speculative Decoding Support**: Specialized handling for importing text models alongside their `mmproj` (CLIP) vision weights or speculative draft companions (`specQuants`) [web-app/src/containers/DownloadButton.tsx:130-154]().

Sources: [src-tauri/src/core/downloads/helpers.rs:77-94](), [web-app/src/containers/DownloadButton.tsx:130-154]()

---

## Download Flow Architecture

### Natural Language to Code Entity Mapping (Download Orchestration)

The following diagram bridges the conceptual user actions during a model download with the concrete code entities responsible for processing them across the monorepo.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserAction["User clicks Download in Hub"]
        CheckSupport["System verifies Hardware Fit"]
        ProgressDisplay["User observes Progress Bar"]
        Completion["Model becomes available for Chat"]
    end

    subgraph "Code Entity Space"
        HubUI["DownloadButtonPlaceholder (web-app/src/containers/DownloadButton.tsx)"]
        MlxAction["MlxModelDownloadAction (web-app/src/containers/MlxModelDownloadAction.tsx)"]
        Store["useDownloadStore (web-app/src/hooks/useDownloadStore.ts)"]
        Service["DefaultModelsService (web-app/src/services/models/default.ts)"]
        TauriCmd["download_files (src-tauri/src/core/downloads/commands.rs)"]
        Internal["_download_files_internal (src-tauri/src/core/downloads/helpers.rs)"]
    end

    UserAction -.-> HubUI
    UserAction -.-> MlxAction
    CheckSupport -.-> HubUI
    HubUI --> Store
    MlxAction --> Store
    HubUI --> Service
    MlxAction --> Service
    Service --> TauriCmd
    TauriCmd --> Internal
    ProgressDisplay -.-> Store
    Completion -.-> Store
```

Sources: [web-app/src/containers/DownloadButton.tsx:27-207](), [web-app/src/containers/MlxModelDownloadAction.tsx:16-171](), [web-app/src/services/__tests__/models.test.ts:96-101]()

---

## Model Import Process

### URL and Metadata Resolution

When a user pulls a model from the Hub, `DownloadButtonPlaceholder` or `ModelDownloadAction` resolves the required variants, vision projectors (`mmprojPath`), and speculative decoding sidecars (`specDraft`) before invoking `pullModelWithMetadata` [web-app/src/containers/DownloadButton.tsx:128-163](), [web-app/src/containers/ModelDownloadAction.tsx:63-102]().

For Apple Silicon systems using the `mlx` engine, `MlxModelDownloadAction` fetches the HuggingFace repository structure, isolates the primary `.safetensors` file, and batches remaining repository files as `extraFiles` for safe import [web-app/src/containers/MlxModelDownloadAction.tsx:110-171]().

Sources: [web-app/src/containers/DownloadButton.tsx:128-163](), [web-app/src/containers/ModelDownloadAction.tsx:63-102](), [web-app/src/containers/MlxModelDownloadAction.tsx:110-171]()

---

## Validation System

### SHA256 and Size Validation

Jan performs rigorous validation to ensure downloaded files are uncorrupted. This logic resides in the Rust backend helper module `src-tauri/src/core/downloads/helpers.rs` [src-tauri/src/core/downloads/helpers.rs:109-189]().

```mermaid
graph TB
    StartValidation["validate_downloaded_file"]
    EmitStart["Emit onModelValidationStarted"]
    SizeCheck["Verify file size via tokio::fs::metadata"]
    CancelCheck["Check CancellationToken"]
    HashCheck["Compute and verify SHA256 hash"]
    Success["Validation Complete"]

    StartValidation --> EmitStart
    EmitStart --> SizeCheck
    SizeCheck --> CancelCheck
    CancelCheck --> HashCheck
    HashCheck --> Success
```

1. **Size Verification**: Compares actual file size on disk against the expected size in bytes [src-tauri/src/core/downloads/helpers.rs:149-166]().
2. **Cancellation-Aware Hashing**: Checks `cancel_token.is_cancelled()` prior to initiating expensive SHA256 hash computations to immediately release CPU resources if a user aborts [src-tauri/src/core/downloads/helpers.rs:185-190]().
3. **Metadata Notification**: Emits `onModelValidationStarted` and `onFileDownloadAndVerificationSuccess` events to synchronize state with the UI [src-tauri/src/core/downloads/helpers.rs:135-146](), [web-app/src/containers/DownloadButton.tsx:90-97]().

Sources: [src-tauri/src/core/downloads/helpers.rs:109-190](), [web-app/src/containers/DownloadButton.tsx:90-97]()

---

## Event-Driven Progress Architecture

### Natural Language to Code Entity Mapping (Event Propagation)

This diagram links user progress visualization with the underlying event emitter and store handlers.

```mermaid
sequenceDiagram
    participant RustEngine as Tauri Backend (helpers.rs)
    participant ModelService as DefaultModelsService (default.ts)
    participant DownloadStore as useDownloadStore (useDownloadStore.ts)
    participant UIComponent as DownloadButtonPlaceholder (DownloadButton.tsx)

    RustEngine->>ModelService: Emit progress event {transferred, total, progress}
    ModelService->>DownloadStore: Update state via progress handlers
    DownloadStore->>UIComponent: React state re-render
    UIComponent->>UIComponent: Update Progress bar width & percentage
```

Sources: [src-tauri/src/core/downloads/helpers.rs:122-130](), [web-app/src/containers/DownloadButton.tsx:172-179]()

---

## Error Handling and Mirroring

The download manager implements robust error mapping and mirror fallbacks to handle network interruptions and HuggingFace restrictions:
* **Mirror Conversion**: `convert_to_mirror_url` automatically rewrites `huggingface.co` URLs to Jan's dedicated CDN mirrors (`apps.jan.ai` for stable, `apps-nightly.jan.ai` for nightly builds) [src-tauri/src/core/downloads/helpers.rs:22-41](), [src-tauri/src/core/downloads/helpers.rs:77-94]().
* **Error Chain Inspection**: `err_chain_to_string` recursively traverses error sources (such as DNS, TLS, or timeout failures) to supply granular diagnostic messages to the UI [src-tauri/src/core/downloads/helpers.rs:60-72]().
* **Proxy and SSL Configuration**: The backend validates proxy configurations (HTTP, HTTPS, SOCKS5) and optional SSL certificate bypassing via `validate_proxy_config` and `should_bypass_proxy` [src-tauri/src/core/downloads/tests.rs:18-124]().

Sources: [src-tauri/src/core/downloads/helpers.rs:22-94](), [src-tauri/src/core/downloads/tests.rs:18-124]()

---

## Catalog Discovery and Hardware Compatibility

Model discovery leverages `useModelSources` to sync catalog entries from remote endpoints, caching metadata in browser `localStorage` [web-app/src/hooks/useModelSources.ts:22-57](). 

The `ModelInfoHoverCard` component correlates model file sizes and quantization tiers against live hardware metrics (`useHardware`), computing a `FitTier` (`green`, `yellow`, `red`, or `unknown`) to advise users prior to download [web-app/src/containers/ModelInfoHoverCard.tsx:71-92]().

Sources: [web-app/src/hooks/useModelSources.ts:22-57](), [web-app/src/containers/ModelInfoHoverCard.tsx:71-92]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/browser/extension.ts](core/src/browser/extension.ts)
- [core/src/browser/models/index.ts](core/src/browser/models/index.ts)
- [core/src/browser/models/manager.test.ts](core/src/browser/models/manager.test.ts)
- [core/src/browser/models/utils.test.ts](core/src/browser/models/utils.test.ts)
- [core/src/browser/models/utils.ts](core/src/browser/models/utils.ts)
- [core/src/types/model/modelEntity.ts](core/src/types/model/modelEntity.ts)
- [core/src/types/setting/settingComponent.ts](core/src/types/setting/settingComponent.ts)
- [web-app/src/containers/dynamicControllerSetting/DropdownControl.tsx](web-app/src/containers/dynamicControllerSetting/DropdownControl.tsx)
- [web-app/src/containers/dynamicControllerSetting/index.tsx](web-app/src/containers/dynamicControllerSetting/index.tsx)

</details>



## Purpose and Scope

The Configuration System manages application settings, model parameters, and extension configurations throughout the Jan application. It provides a unified framework for defining, validating, persisting, and rendering configuration options across extensions and model providers. This system handles both runtime parameters (e.g., temperature, max_tokens) and model load settings (e.g., context length), as well as application-level preferences like themes and dynamic UI generation via controller components.

For information about extension settings registration, persistence, and dynamic controllers, see [Settings Management](#10.1). For application startup and data provider initialization, see [Application Initialization](#10.2). For model lifecycle, see [Model Management](#4.2).

---

## Configuration Architecture Overview

The configuration system follows a layered architecture where settings are defined by extensions or core hooks, validated by utility functions, persisted to `localStorage` or extension storage, and rendered through dynamic UI components.

The following diagram bridges high-level configuration concepts to the specific code entities that implement them.

**Jan Configuration: Natural Language to Code Entity Space**

```mermaid
graph TB
    subgraph "Natural Language Space"
        ExtSettings["Extension Settings Definition"]
        ModelParams["Model Parameters & Validation"]
        DynamicUI["Dynamic UI Controls"]
    end

    subgraph "Code Entity Space"
        subgraph "Types & Base Classes"
            SettingProps["SettingComponentProps (core/src/types/setting/settingComponent.ts)"]
            BaseExt["BaseExtension (core/src/browser/extension.ts)"]
            ModelParamTypes["ModelSettingParams (core/src/types/model/modelEntity.ts)"]
        end

        subgraph "Validation & Renderers"
            Validation["validationRules (core/src/browser/models/utils.ts)"]
            DynamicCtrl["DynamicControllerSetting (web-app/src/containers/dynamicControllerSetting/index.tsx)"]
            DropdownCtrl["DropdownControl (web-app/src/containers/dynamicControllerSetting/DropdownControl.tsx)"]
        end
    end

    ExtSettings -.-> SettingProps
    ExtSettings -.-> BaseExt
    ModelParams -.-> ModelParamTypes
    ModelParams -.-> Validation
    DynamicUI -.-> DynamicCtrl

    BaseExt -- "registers via" --> SettingProps
    DynamicCtrl -- "renders" --> DropdownCtrl
    Validation -- "validates" --> ModelParamTypes
```

**Sources:** [core/src/types/setting/settingComponent.ts:1-17](), [core/src/browser/extension.ts:115-156](), [core/src/types/model/modelEntity.ts:103-132](), [core/src/browser/models/utils.ts:8-34](), [web-app/src/containers/dynamicControllerSetting/index.tsx:40-58]()

---

## Core Settings Management and Dynamic Controls

Extensions and core modules define configuration schemas using `SettingComponentProps`, which specify keys, titles, descriptions, and controller types (`slider`, `checkbox`, `input`, `dropdown`, `textarea`) [core/src/types/setting/settingComponent.ts:1-27](). 

The `BaseExtension` class provides built-in methods like `registerSettings`, `getSettings`, and `updateSettings` that handle merging stored configurations with new extension defaults and persisting them to `localStorage` under the extension's name [core/src/browser/extension.ts:115-226]().

UI generation is driven by the `DynamicControllerSetting` container, which inspects the `controllerType` and `controllerProps` to render the appropriate interactive control (such as `DropdownControl`, `InputControl`, or `SliderControl`) while honoring `disabledReason` flags [web-app/src/containers/dynamicControllerSetting/index.tsx:40-143]().

```mermaid
graph LR
    subgraph "Settings Flow"
        Extension["BaseExtension"] -->|registerSettings| LocalStore["localStorage"]
        LocalStore -->|getSettings| Manager["SettingComponentProps"]
        Manager -->|props| Renderer["DynamicControllerSetting"]
        Renderer -->|renders| Control["DropdownControl / SliderControl / InputControl"]
    end
```

**Sources:** [core/src/types/setting/settingComponent.ts:1-71](), [core/src/browser/extension.ts:115-226](), [web-app/src/containers/dynamicControllerSetting/index.tsx:40-143](), [web-app/src/containers/dynamicControllerSetting/DropdownControl.tsx:27-78]()

---

## Parameter Validation and Normalization

Model configurations and runtime settings are strictly validated and normalized before being passed to inference backends. The `core/src/browser/models/utils.ts` module implements `validationRules` for parameters like `temperature`, `top_p`, `ctx_len`, `ngl`, and `repeat_last_n` [core/src/browser/models/utils.ts:8-34]().

The helper `normalizeValue` ensures numeric parameters (e.g., converting floats to integers for context length or parallel slots) conform to expected types, while `extractModelLoadParams` and `extractInferenceParams` separate static initialization settings from dynamic runtime parameters [core/src/browser/models/utils.ts:43-182]().

```mermaid
graph TB
    subgraph "Parameter Processing"
        RawInput["Raw User Input"] --> Normalize["normalizeValue (core/src/browser/models/utils.ts)"]
        Normalize --> Validate["validationRules (core/src/browser/models/utils.ts)"]
        Validate -->|Valid| Split["extractModelLoadParams / extractInferenceParams"]
        Validate -->|Invalid| Fallback["Fallback to Origin Values"]
    end
```

**Sources:** [core/src/browser/models/utils.ts:8-182](), [core/src/types/model/modelEntity.ts:103-149]()

---

## Keyboard Shortcut System

Jan implements a centralized keyboard shortcut system that adapts to different operating systems (macOS vs Windows/Linux). Shortcuts are defined semantically and mapped to physical keys, allowing the UI to render platform-appropriate symbols.

**Sources:** [web-app/src/lib/shortcuts/types.ts:6-16](), [web-app/src/lib/shortcuts/const.ts:12-49](), [web-app/src/providers/KeyboardShortcuts.tsx:13-91]()

---

## Update Configuration

The system manages both application-level updates and backend binary updates (e.g., LlamaCPP) via updater hooks and settings routes.

**Sources:** [web-app/src/hooks/useAppUpdater.ts:53-139](), [web-app/src/routes/settings/general.tsx:194-206]()

---

## Child Pages

For deeper technical details on specific parts of the configuration system, please refer to the following child pages:

- [Settings Management](#10.1) — Detailed look at the `SettingComponentProps` system, how extensions register settings, settings routes, `localStorage` persistence, and the `DynamicControllerSetting` components.
- [Application Initialization](#10.2) — Covers the `DataProvider` and `ExtensionProvider` components, setup screen flow, and how the application initializes its state on startup.

---

## Summary

The Jan Configuration System provides a robust framework for personalization and control:
- **Schema-Driven Settings:** Extensions and core features define settings using typed structures like `SettingComponentProps` [core/src/types/setting/settingComponent.ts:1-17]().
- **Dynamic UI Generation:** The `DynamicControllerSetting` router dynamically renders input widgets based on configuration metadata [web-app/src/containers/dynamicControllerSetting/index.tsx:40-58]().
- **Strict Validation:** Utility modules validate and normalize model parameters to prevent backend failures [core/src/browser/models/utils.ts:8-72]().
- **Persistence Layer:** Settings are persisted via `BaseExtension` methods and Zustand stores backed by `localStorage` [core/src/browser/extension.ts:115-156]().

**Sources:** [core/src/types/setting/settingComponent.ts:1-71](), [core/src/browser/extension.ts:115-226](), [web-app/src/containers/dynamicControllerSetting/index.tsx:40-143](), [core/src/browser/models/utils.ts:8-182]()

---

# Page: Settings Management

# Settings Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/browser/extension.ts](core/src/browser/extension.ts)
- [core/src/browser/models/index.ts](core/src/browser/models/index.ts)
- [core/src/browser/models/manager.test.ts](core/src/browser/models/manager.test.ts)
- [core/src/browser/models/utils.test.ts](core/src/browser/models/utils.test.ts)
- [core/src/browser/models/utils.ts](core/src/browser/models/utils.ts)
- [core/src/types/model/modelEntity.ts](core/src/types/model/modelEntity.ts)
- [core/src/types/setting/settingComponent.ts](core/src/types/setting/settingComponent.ts)
- [extensions/download-extension/src/index.ts](extensions/download-extension/src/index.ts)
- [src-tauri/src/core/downloads/models.rs](src-tauri/src/core/downloads/models.rs)
- [web-app/src/components/ui/skeleton.tsx](web-app/src/components/ui/skeleton.tsx)
- [web-app/src/components/ui/sonner.tsx](web-app/src/components/ui/sonner.tsx)
- [web-app/src/containers/NotificationPositionSwitcher.tsx](web-app/src/containers/NotificationPositionSwitcher.tsx)
- [web-app/src/containers/dialogs/AppUpdater.tsx](web-app/src/containers/dialogs/AppUpdater.tsx)
- [web-app/src/containers/dynamicControllerSetting/DropdownControl.tsx](web-app/src/containers/dynamicControllerSetting/DropdownControl.tsx)
- [web-app/src/containers/dynamicControllerSetting/index.tsx](web-app/src/containers/dynamicControllerSetting/index.tsx)
- [web-app/src/hooks/__tests__/useAppUpdater.test.ts](web-app/src/hooks/__tests__/useAppUpdater.test.ts)
- [web-app/src/hooks/__tests__/useInterfaceSettings.test.ts](web-app/src/hooks/__tests__/useInterfaceSettings.test.ts)
- [web-app/src/hooks/useAppUpdater.ts](web-app/src/hooks/useAppUpdater.ts)
- [web-app/src/hooks/useGeneralSetting.ts](web-app/src/hooks/useGeneralSetting.ts)
- [web-app/src/hooks/useInterfaceSettings.ts](web-app/src/hooks/useInterfaceSettings.ts)
- [web-app/src/locales/cs/settings.json](web-app/src/locales/cs/settings.json)
- [web-app/src/locales/de-DE/settings.json](web-app/src/locales/de-DE/settings.json)
- [web-app/src/locales/en/settings.json](web-app/src/locales/en/settings.json)
- [web-app/src/locales/fr/settings.json](web-app/src/locales/fr/settings.json)
- [web-app/src/locales/id/settings.json](web-app/src/locales/id/settings.json)
- [web-app/src/locales/ja/settings.json](web-app/src/locales/ja/settings.json)
- [web-app/src/locales/pl/settings.json](web-app/src/locales/pl/settings.json)
- [web-app/src/locales/pt-BR/settings.json](web-app/src/locales/pt-BR/settings.json)
- [web-app/src/locales/ru/settings.json](web-app/src/locales/ru/settings.json)
- [web-app/src/locales/vn/settings.json](web-app/src/locales/vn/settings.json)
- [web-app/src/locales/zh-CN/settings.json](web-app/src/locales/zh-CN/settings.json)
- [web-app/src/locales/zh-TW/settings.json](web-app/src/locales/zh-TW/settings.json)
- [web-app/src/providers/ToasterProvider.tsx](web-app/src/providers/ToasterProvider.tsx)
- [web-app/src/routes/settings/__tests__/interface.test.tsx](web-app/src/routes/settings/__tests__/interface.test.tsx)
- [web-app/src/routes/settings/general.tsx](web-app/src/routes/settings/general.tsx)
- [web-app/src/routes/settings/interface.tsx](web-app/src/routes/settings/interface.tsx)
- [web-app/src/services/updater/__tests__/tauri.test.ts](web-app/src/services/updater/__tests__/tauri.test.ts)
- [web-app/src/services/updater/tauri.ts](web-app/src/services/updater/tauri.ts)
- [web-app/src/utils/__tests__/toastPlacement.test.ts](web-app/src/utils/__tests__/toastPlacement.test.ts)
- [web-app/src/utils/toastPlacement.ts](web-app/src/utils/toastPlacement.ts)

</details>



## Purpose and Scope

This document describes Jan's settings management system, which provides a declarative way for extensions, providers, and models to define configurable parameters that automatically generate appropriate UI controls. The system handles type-safe setting definitions, dynamic UI rendering, `localStorage` persistence, localized keys, and bidirectional data flow between UI components and backend services.

For information about application-level configuration and initialization, see **9.2 Application Initialization**. For details about extension architecture, see **3.3 Extension System**.

---

## Setting Type System

Jan uses a strongly-typed setting system where extensions register settings using the `SettingComponentProps` structure. This allows for a unified way to describe UI controls and their associated data.

### Core Setting Types

The extension-level settings use `SettingComponentProps` defined in the core module:

```typescript
export type SettingComponentProps = {
  key: string
  title: string
  description: string
  controllerType: ControllerType
  controllerProps:
    | SliderComponentProps
    | CheckboxComponentProps
    | InputComponentProps
    | DropdownComponentProps

  extensionName?: string
  requireModelReload?: boolean
  configType?: ConfigType
  titleKey?: string
  descriptionKey?: string
}
```

Sources: [core/src/types/setting/settingComponent.ts:1-17]()

### Controller Types and Properties

The system supports multiple controller types, each mapping to a specific UI component in the `web-app`.

| Controller Type | Component | Properties | Use Case |
|---|---|---|---|
| `input` | `InputControl` | `value`, `placeholder`, `type`, `inputActions` | Text, numbers, passwords, URLs |
| `checkbox` | `CheckboxControl` | `value` (boolean) | Toggle features on/off |
| `dropdown` | `DropdownControl` | `value`, `options[]`, `recommended` | Select from predefined options |
| `slider` | `SliderControl` | `value`, `min`, `max`, `step`, `warnAbove` | Numeric ranges with visual feedback |
| `textarea` | `TextareaControl` | `value`, `placeholder`, `rows` | Multi-line text inputs |

Sources: [core/src/types/setting/settingComponent.ts:21-66](), [web-app/src/containers/dynamicControllerSetting/index.tsx:66-134]()

---

## Extension-Level Settings Registration

Extensions register settings through the `BaseExtension` class. This class provides the logic for persisting these settings to `localStorage` and retrieving them.

### Settings Registration Flow

The `registerSettings` method handles the initial setup and persistence of extension settings. It includes logic to merge incoming default settings with any existing values already stored in the user's browser.

```mermaid
graph TD
    subgraph "BaseExtension_Class [core/src/browser/extension.ts]"
        Register["registerSettings(settings: SettingComponentProps[])"]
        Get["getSettings()"]
        Update["updateSettings(props: Partial<SettingComponentProps>[])"]
    end

    subgraph "Persistence_Layer"
        LS["localStorage"]
    end

    Register -->|"JSON.stringify"| LS
    LS -->|"JSON.parse"| Get
    Update -->|"Merge & Save"| LS
    Update -->|"Trigger"| OnUpdate["onSettingUpdate(key, value)"]
```
**Diagram: Extension Settings Persistence Flow**

**Implementation Details:**
1. **Extension Name as Key**: Settings are stored in `localStorage` using `this.name` (the extension's unique identifier) as the key [core/src/browser/extension.ts:125]().
2. **Merging Logic**: When registering, the system checks for `oldSettingsJson`. It preserves the user's existing `value` for a key if it exists, ensuring updates to the extension don't wipe user configurations [core/src/browser/extension.ts:128-134]().
3. **Dropdown Validation**: If a setting is a dropdown, the system validates that the current value exists within the new `options` array. If not, it defaults to the first available option [core/src/browser/extension.ts:139-141]().
4. **Recommended Values**: The system persists `recommended` flags for settings, allowing the UI to highlight optimal configurations [core/src/browser/extension.ts:143-149]().

Sources: [core/src/browser/extension.ts:115-156](), [core/src/browser/extension.ts:207-232]()

---

## Dynamic UI Rendering System

The `DynamicControllerSetting` component in the web application is the primary engine for rendering settings UI. It consumes `SettingComponentProps` and renders the appropriate React component.

### Component Mapping

The `DynamicControllerSetting` acts as a functional switch-case that maps `controllerType` to specific UI controls:

```typescript
// web-app/src/containers/dynamicControllerSetting/index.tsx
function renderControl(
  controllerType: DynamicControllerProps['controllerType'],
  controllerProps: DynamicControllerProps['controllerProps'],
  className: string | undefined,
  onChange: DynamicControllerProps['onChange']
) {
  if (controllerType === 'input') {
    return <InputControl {...controllerProps} onChange={onChange} />
  } else if (controllerType === 'checkbox') {
    return <CheckboxControl checked={controllerProps.value} onChange={onChange} />
  }
  // ... handles dropdown, textarea, slider
}
```

Sources: [web-app/src/containers/dynamicControllerSetting/index.tsx:60-143]()

### General and Interface Settings Stores

Jan separates configuration into specific stores using `zustand` with persistence.

1.  **General Settings**: Managed via `useGeneralSetting`. This handles application-wide logic like `spellCheckChatInput`, `autoUpdateCheck`, and `huggingfaceToken` [web-app/src/hooks/useGeneralSetting.ts:43-49]().
2.  **Interface Settings**: Managed via `useInterfaceSettings`. This store handles visual configurations including `fontSize`, `accentColor`, `notificationPosition`, and `messageZoom` [web-app/src/hooks/useInterfaceSettings.ts:132-139]().

**Special Handling for DOM Manipulation:**
The `useInterfaceSettings` store directly manipulates the DOM for performance and global styling. For example, `setFontSize` updates the `--font-size-base` CSS variable [web-app/src/hooks/useInterfaceSettings.ts:240-245](), and `setAccentColor` calls `applyAccentColorToDOM` to update primary and sidebar color variables [web-app/src/hooks/useInterfaceSettings.ts:97-106]().

Sources: [web-app/src/hooks/useGeneralSetting.ts:24-85](), [web-app/src/hooks/useInterfaceSettings.ts:131-250](), [web-app/src/routes/settings/interface.tsx:21-146]()

---

## Application Update Management

The settings system also interfaces with the application update lifecycle through the `useAppUpdater` hook, `AppUpdater` dialog, and `TauriUpdaterService` [web-app/src/services/updater/tauri.ts:76-181]().

### Update Data Flow

```mermaid
graph TD
    subgraph "Natural_Language_Space (User Actions)"
        CheckBtn["'Check for Update' Button"]
        UpdateBtn["'Update Now' Button"]
    end

    subgraph "Code_Entity_Space (Logic & State)"
        UpdaterHook["useAppUpdater.ts"]
        TauriUpdaterService["TauriUpdaterService.check()"]
        UpdateState["UpdateState { isUpdateAvailable, downloadProgress }"]
    end

    subgraph "Tauri_Backend_Space"
        CustomCheck["check_for_app_updates (HMAC signed)"]
        StandardCheck["@tauri-apps/plugin-updater check()"]
        Shutdown["shutdown_for_update()"]
    end

    CheckBtn -->|"checkForUpdate()"| UpdaterHook
    UpdaterHook -->|"check()"| TauriUpdaterService
    TauriUpdaterService -->|"invoke('check_for_app_updates')"| CustomCheck
    CustomCheck -.->|"fallback"| StandardCheck
    UpdateBtn -->|"downloadAndInstallUpdate()"| UpdaterHook
    UpdaterHook -->|"invoke('shutdown_for_update')"| Shutdown
```
**Diagram: Application Update Logic Flow**

**Key Update Behaviors:**
- **HMAC Request Signing**: The desktop implementation (`TauriUpdaterService`) generates or retrieves a persisted nonce seed (`nonce_seed` in `updater.json`) via `@tauri-apps/plugin-store` to sign update check requests [web-app/src/services/updater/tauri.ts:25-64](). It attempts a custom signed invocation (`check_for_app_updates`) before falling back to the standard Tauri updater [web-app/src/services/updater/tauri.ts:81-112]().
- **Inference Protection & Shutdown**: Before installing an update, the system downloads and verifies the payload, then invokes `shutdown_for_update` to safely terminate sidecars and engine workers without leaving dangling processes [web-app/src/services/updater/tauri.ts:150-164]().
- **Progress Tracking**: The `downloadAndInstallWithProgress` method provides real-time chunk-level download progress reporting [web-app/src/services/updater/tauri.ts:141-180]().
- **Environment Awareness**: Update checks are automatically bypassed in development environments (`isDev()`) [web-app/src/hooks/useAppUpdater.ts:70-72]().

Sources: [web-app/src/hooks/useAppUpdater.ts:53-139](), [web-app/src/services/updater/tauri.ts:25-181](), [web-app/src/containers/dialogs/AppUpdater.tsx:13-136]()

---

## Data Folder Management

Jan allows users to relocate their application data folder (models, messages, etc.). This is a critical setting managed in `web-app/src/routes/settings/general.tsx`.

1. **Relocation Workflow**: The user selects a directory via `serviceHub.dialog().open()` [web-app/src/routes/settings/general.tsx:105-117]().
2. **Safety Checks**: The system prevents relocating to the OS root directory using `isRootDir()` [web-app/src/routes/settings/general.tsx:79-82]().
3. **Execution**: The app stops all models, kills the sidecar, and calls `relocateJanDataFolder()` before relaunching the application [web-app/src/routes/settings/general.tsx:122-132]().

Sources: [web-app/src/routes/settings/general.tsx:69-153](), [web-app/src/utils/path.ts:1-10]()

---

# Page: Application Initialization

# Application Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web-app/src/containers/DownloadManegement.tsx](web-app/src/containers/DownloadManegement.tsx)
- [web-app/src/containers/DropdownModelProvider.tsx](web-app/src/containers/DropdownModelProvider.tsx)
- [web-app/src/containers/ProjectFiles.tsx](web-app/src/containers/ProjectFiles.tsx)
- [web-app/src/containers/SetupScreen.tsx](web-app/src/containers/SetupScreen.tsx)
- [web-app/src/containers/ThreadList.tsx](web-app/src/containers/ThreadList.tsx)
- [web-app/src/containers/__tests__/ProjectFiles.test.tsx](web-app/src/containers/__tests__/ProjectFiles.test.tsx)
- [web-app/src/containers/dialogs/DeleteProjectDialog.tsx](web-app/src/containers/dialogs/DeleteProjectDialog.tsx)
- [web-app/src/hooks/__tests__/useMessages.test.ts](web-app/src/hooks/__tests__/useMessages.test.ts)
- [web-app/src/hooks/__tests__/useThreads.test.ts](web-app/src/hooks/__tests__/useThreads.test.ts)
- [web-app/src/hooks/useDownloadStore.ts](web-app/src/hooks/useDownloadStore.ts)
- [web-app/src/hooks/useMessages.ts](web-app/src/hooks/useMessages.ts)
- [web-app/src/hooks/useThreadManagement.ts](web-app/src/hooks/useThreadManagement.ts)
- [web-app/src/hooks/useThreads.ts](web-app/src/hooks/useThreads.ts)
- [web-app/src/lib/__tests__/extension.test.ts](web-app/src/lib/__tests__/extension.test.ts)
- [web-app/src/lib/extension.ts](web-app/src/lib/extension.ts)
- [web-app/src/locales/cs/setup.json](web-app/src/locales/cs/setup.json)
- [web-app/src/locales/de-DE/setup.json](web-app/src/locales/de-DE/setup.json)
- [web-app/src/locales/en/setup.json](web-app/src/locales/en/setup.json)
- [web-app/src/locales/fr/setup.json](web-app/src/locales/fr/setup.json)
- [web-app/src/locales/id/setup.json](web-app/src/locales/id/setup.json)
- [web-app/src/locales/ja/setup.json](web-app/src/locales/ja/setup.json)
- [web-app/src/locales/pl/setup.json](web-app/src/locales/pl/setup.json)
- [web-app/src/locales/pt-BR/setup.json](web-app/src/locales/pt-BR/setup.json)
- [web-app/src/locales/ru/setup.json](web-app/src/locales/ru/setup.json)
- [web-app/src/locales/vn/setup.json](web-app/src/locales/vn/setup.json)
- [web-app/src/locales/zh-CN/setup.json](web-app/src/locales/zh-CN/setup.json)
- [web-app/src/locales/zh-TW/setup.json](web-app/src/locales/zh-TW/setup.json)
- [web-app/src/providers/ExtensionProvider.tsx](web-app/src/providers/ExtensionProvider.tsx)
- [web-app/src/providers/__tests__/DataProvider.test.tsx](web-app/src/providers/__tests__/DataProvider.test.tsx)
- [web-app/src/routes/__tests__/__root.test.tsx](web-app/src/routes/__tests__/__root.test.tsx)
- [web-app/src/routes/__tests__/index.test.tsx](web-app/src/routes/__tests__/index.test.tsx)
- [web-app/src/routes/index.tsx](web-app/src/routes/index.tsx)
- [web-app/src/routes/project/$projectId.tsx](web-app/src/routes/project/$projectId.tsx)
- [web-app/src/routes/settings/providers/$providerName.tsx](web-app/src/routes/settings/providers/$providerName.tsx)
- [web-app/src/services/__tests__/threads.test.ts](web-app/src/services/__tests__/threads.test.ts)
- [web-app/src/services/projects/default.ts](web-app/src/services/projects/default.ts)
- [web-app/src/services/projects/types.ts](web-app/src/services/projects/types.ts)
- [web-app/src/services/threads/default.ts](web-app/src/services/threads/default.ts)

</details>



## Purpose and Scope

This document details how the Jan application initializes on startup, including the provider hierarchy, first-run setup experience, `DataProvider` and `ExtensionProvider` orchestration, and initialization state entities. It covers the setup screen flow, first-run experience, model prompts, and runtime bootstrap sequences.

For information about how individual settings are managed and persisted, see [Settings Management](9.1).

---

## Provider Hierarchy and Initialization Sequence

The application uses a nested provider pattern to initialize services in a specific order. The root layout establishes the provider hierarchy, and the `DataProvider` coordinates the actual initialization of data and services.

### Root Layout Provider Stack

```mermaid
graph TB
    Root["RootLayout"]
    ServiceHubProvider["ServiceHubProvider"]
    ThemeProvider["ThemeProvider"]
    InterfaceProvider["InterfaceProvider"]
    ToasterProvider["ToasterProvider"]
    TranslationProvider["TranslationProvider"]
    ExtensionProvider["ExtensionProvider"]
    DataProvider["DataProvider"]
    GlobalEventHandler["GlobalEventHandler"]
    Layout["AppLayout"]
    
    Root --> ServiceHubProvider
    ServiceHubProvider --> ThemeProvider
    ThemeProvider --> InterfaceProvider
    InterfaceProvider --> ToasterProvider
    ToasterProvider --> TranslationProvider
    TranslationProvider --> ExtensionProvider
    ExtensionProvider --> DataProvider
    ExtensionProvider --> GlobalEventHandler
    ExtensionProvider --> Layout
    
    Layout --> Outlet["RouterOutlet"]
```

**Sources:** [web-app/src/routes/__root.tsx:95-139]()

The initialization sequence follows a strict ordering constraint:

1.  **ServiceHubProvider**: Initializes the service hub for platform-agnostic API access.
2.  **ThemeProvider**: Loads theme settings.
3.  **InterfaceProvider**: Sets up UI configuration.
4.  **ToasterProvider**: Initializes toast notification systems.
5.  **TranslationProvider**: Loads internationalization resources.
6.  **ExtensionProvider**: Registers and initializes core extensions (`@janhq/core`, `ExtensionManager`).
7.  **DataProvider**: Fetches initial application data and sets up background synchronization.
8.  **GlobalEventHandler**: Registers global event listeners across extensions.

### Initial Loader Handling

The application displays an HTML-based loading screen while the React bundle and core bindings initialize. Once providers are ready, the loader is hidden using a `requestAnimationFrame` strategy to ensure smooth UI transitions.

**Sources:** [web-app/src/routes/__root.tsx:105-126]()

---

## ExtensionProvider and DataProvider Components

The `ExtensionProvider` manages extension registration lifecycles, while the `DataProvider` orchestrates initial data retrieval and background tasks without rendering UI elements.

### Initialization Tasks

```mermaid
graph TB
    DataProvider["DataProviderEffect"]
    
    subgraph "Service Initialization"
        Providers["serviceHub.providers().getProviders()"]
        MCP["serviceHub.mcp().getMCPConfig()"]
        Assistants["serviceHub.assistants().getAssistants()"]
        Threads["serviceHub.threads().fetchThreads()"]
    end
    
    subgraph "Event Listeners"
        DeepLink["DeepLinkHandler"]
        ModelImport["onModelImportedEvent"]
    end
    
    subgraph "Background Tasks"
        UpdateChecker["PeriodicUpdateCheck"]
        LocalAPI["AutoStartLocalApiServer"]
        SyncRemote["syncRemoteProviders()"]
        KeyringSeed["applyKeyringKeys()"]
        SyncMLX["syncModelParamDefaults()"]
    end
    
    DataProvider --> Providers
    DataProvider --> MCP
    DataProvider --> Assistants
    DataProvider --> Threads
    DataProvider --> DeepLink
    DataProvider --> ModelImport
    DataProvider --> UpdateChecker
    DataProvider --> LocalAPI
    DataProvider --> SyncRemote
    DataProvider --> KeyringSeed
    DataProvider --> SyncMLX
    
    Providers --> SetProviders["useModelProvider.setProviders()"]
    MCP --> SetMCP["useMCPServers.setServers()"]
    Assistants --> SetAssistants["useAssistant.setAssistants()"]
    Threads --> SetThreads["useThreads.setThreads()"]
    KeyringSeed --> SeedStore["updateProvider()"]
```

**Sources:** [web-app/src/providers/DataProvider.tsx:103-210](), [web-app/src/providers/ExtensionProvider.tsx:1-45]()

### Remote Provider Registration and Keyring Security

Remote model providers (such as OpenAI and Anthropic) are synchronized with the native Tauri backend during initialization to enable backend proxying and secure API key injection.

*   **Function**: `registerRemoteProvider(provider)` [web-app/src/providers/DataProvider.tsx:38-66]() invokes the Tauri command `register_provider_config`.
*   **Keyring Re-seeding**: API keys are retrieved from the OS secure keyring via `applyKeyringKeys()` [web-app/src/providers/DataProvider.tsx:103-115](), invoking `get_provider_keys` [src-tauri/src/core/server/remote_provider_commands.rs:165-172]() to populate the runtime memory store securely on startup.
*   **Sync**: `syncRemoteProviders()` ensures uninstalled or deactivated providers are unregistered via `unregister_provider_config`. [web-app/src/providers/DataProvider.tsx:121-144]()

### MLX Sampling Sync
For Apple Silicon configurations, `syncModelParamDefaults()` pushes GUI-defined sampling properties (temperature, top_p, penalty thresholds) to the native API worker via `set_model_param_defaults`.

**Sources:** [web-app/src/providers/DataProvider.tsx:158-177](), [src-tauri/src/core/server/remote_provider_commands.rs:109-117]()

### Local API Server Auto-start

If `enableOnStartup` is active in `useLocalApiServer` [web-app/src/hooks/useLocalApiServer.ts:8-9](), the `DataProvider` invokes the server start pipeline:

```mermaid
sequenceDiagram
    participant DP as "DataProvider"
    participant Hub as "ServiceHub"
    participant Utils as "ensureModelForServer"
    participant Core as "window.core.api"
    
    DP->>Hub: getServerStatus()
    Hub-->>DP: isRunning (false)
    DP->>Utils: ensureModelForServer()
    Note over Utils: Loads default or last used model
    Utils-->>DP: Model loaded
    DP->>Core: startServer(config)
    Core-->>DP: actualPort
```

**Sources:** [web-app/src/providers/DataProvider.tsx:212-240]()

---

## Setup Screen Flow

The `SetupScreen` renders when the application detects that no valid providers or local models are available.

### When Setup Screen is Shown

The route guard in `web-app/src/routes/index.tsx` checks provider readiness via `hasUsableProvider(providers)` [web-app/src/routes/index.tsx:45-53](). It evaluates:
1.  Remote API credentials configured across predefined providers.
2.  Discovered local runtimes in `llamacpp` or custom providers.

If criteria fail, `<SetupScreen />` is rendered [web-app/src/routes/index.tsx:51-53]().

**Sources:** [web-app/src/routes/index.tsx:45-53]()

### Model Support Caching

Hardware compatibility results are cached locally during setup to bypass repetitive profiling:

| Function | File Reference |
| :--- | :--- |
| `loadCacheFromStorage` | [web-app/src/containers/SetupScreen.tsx:142-154]() |
| `getCachedSupport` | [web-app/src/containers/SetupScreen.tsx:168-181]() |
| `setCachedSupport` | [web-app/src/containers/SetupScreen.tsx:183-192]() |

The cache persists via `localStorageKey.modelSupportCache` with a TTL defined by `CACHE_EXPIRY_MS`.

**Sources:** [web-app/src/containers/SetupScreen.tsx:135-194]()

---

## Initialization State Entities (Natural Language to Code Space)

The following diagrams bridge natural language concepts to their precise code entity counterparts in the repository.

### State & Provider Initialization Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_DataProvider["DataProvider Orchestration"]
        NL_Extension["Extension Lifecycle"]
        NL_Keyring["Secure Keyring Seeding"]
    end

    subgraph "Code Entity Space"
        CE_DataProvider["web-app/src/providers/DataProvider.tsx"]
        CE_ExtensionProvider["web-app/src/providers/ExtensionProvider.tsx"]
        CE_ExtManager["ExtensionManager.getInstance()"]
        CE_SeedKeys["applyKeyringKeys()"]
        CE_RemoteCmd["get_provider_keys (Tauri Command)"]
    end

    NL_DataProvider --> CE_DataProvider
    NL_Extension --> CE_ExtensionProvider
    CE_ExtensionProvider --> CE_ExtManager
    NL_Keyring --> CE_SeedKeys
    CE_SeedKeys --> CE_RemoteCmd
```

**Sources:** [web-app/src/providers/DataProvider.tsx:1-275](), [web-app/src/providers/ExtensionProvider.tsx:1-45](), [src-tauri/src/core/server/remote_provider_commands.rs:165-172]()

### First Run & Model Setup Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_Setup["First-Run Setup Screen"]
        NL_Cache["Hardware Compatibility Cache"]
        NL_API["Local API Server Bootstrap"]
    end

    subgraph "Code Entity Space"
        CE_SetupScreen["web-app/src/containers/SetupScreen.tsx"]
        CE_HasUsable["hasUsableProvider()"]
        CE_CacheStore["loadCacheFromStorage()"]
        CE_ApiServer["useLocalApiServer.ts"]
        CE_EnsureModel["ensureModelForServer()"]
    end

    NL_Setup --> CE_SetupScreen
    CE_SetupScreen --> CE_HasUsable
    NL_Cache --> CE_CacheStore
    NL_API --> CE_ApiServer
    CE_ApiServer --> CE_EnsureModel
```

**Sources:** [web-app/src/containers/SetupScreen.tsx:1-211](), [web-app/src/routes/index.tsx:45-53](), [web-app/src/hooks/useLocalApiServer.ts:1-86]()

---

## Error Handling during Initialization

*   **Assistant Loading**: If `serviceHub.assistants().getAssistants()` fails, the system safely falls back to an empty set, prompting default entity generation. [web-app/src/providers/DataProvider.tsx:186-186]()
*   **Local API Server**: Bind failures (e.g., port already in use) trigger a toast message and revert state to `stopped`. [web-app/src/routes/settings/local-api-server.tsx:193-197]()
*   **Model Support Verification**: Failures during hardware profiling are marked as `GREY` (unknown) and cached. [web-app/src/containers/SetupScreen.tsx:150-157]()
*   **Download Failures**: Network/auth exceptions (HTTP 401/403/429) during initial asset acquisition are intercepted by `onFileDownloadError` and surfaced as actionable error notifications. [web-app/src/containers/DownloadManegement.tsx:77-85]()

**Sources:**
*   [web-app/src/providers/DataProvider.tsx:1-275]()
*   [web-app/src/containers/SetupScreen.tsx:1-211]()
*   [web-app/src/routes/index.tsx:27-92]()
*   [web-app/src/containers/DownloadManegement.tsx:77-85]()

---

# Page: Update System

# Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/download-extension/src/index.ts](extensions/download-extension/src/index.ts)
- [src-tauri/src/core/downloads/models.rs](src-tauri/src/core/downloads/models.rs)
- [src-tauri/src/core/mod.rs](src-tauri/src/core/mod.rs)
- [src-tauri/src/core/updater/commands.rs](src-tauri/src/core/updater/commands.rs)
- [src-tauri/src/core/updater/custom_updater.rs](src-tauri/src/core/updater/custom_updater.rs)
- [src-tauri/src/core/updater/hmac_client.rs](src-tauri/src/core/updater/hmac_client.rs)
- [src-tauri/src/core/updater/mod.rs](src-tauri/src/core/updater/mod.rs)
- [src-tauri/src/core/updater/session.rs](src-tauri/src/core/updater/session.rs)
- [web-app/src/components/ui/skeleton.tsx](web-app/src/components/ui/skeleton.tsx)
- [web-app/src/containers/dialogs/AppUpdater.tsx](web-app/src/containers/dialogs/AppUpdater.tsx)
- [web-app/src/hooks/__tests__/useAppUpdater.test.ts](web-app/src/hooks/__tests__/useAppUpdater.test.ts)
- [web-app/src/hooks/useAppUpdater.ts](web-app/src/hooks/useAppUpdater.ts)
- [web-app/src/hooks/useGeneralSetting.ts](web-app/src/hooks/useGeneralSetting.ts)
- [web-app/src/routes/settings/general.tsx](web-app/src/routes/settings/general.tsx)
- [web-app/src/services/updater/__tests__/tauri.test.ts](web-app/src/services/updater/__tests__/tauri.test.ts)
- [web-app/src/services/updater/tauri.ts](web-app/src/services/updater/tauri.ts)

</details>



## Purpose and Scope

This document details the update infrastructure for Jan, outlining the dual-updater architecture responsible for managing core application updates and backend inference binaries independently. It covers version checking, HMAC-signed request mechanisms, session/nonce seed management via Tauri stores, download and installation flows, and data folder relocation or factory reset mechanisms.

Sources: `src-tauri/src/core/mod.rs:23-28`, `web-app/src/services/updater/tauri.ts:1-140`

---

## Update Architecture & Dual-Updater Design

Jan implements a **dual-updater architecture** that separates core application updates from specialized backend inference binaries and extensions.

1. **Application Updates**: Manages the UI, core logic, and desktop shell via `TauriUpdaterService` [web-app/src/services/updater/tauri.ts:76-181]() and `tauri-plugin-updater`.
2. **Backend Updates**: Manages engine runtimes like `llama-server` and hardware-specific runtime libraries through extension download and installation flows [extensions/download-extension/src/index.ts:33-105]().

### Diagram: Update Architecture Flow (Code Entity Space)
```mermaid
graph TB
    subgraph "UI Layer"
        GenSettings["GeneralSettings Route\nweb-app/src/routes/settings/general.tsx"]
        AppUpdaterUI["DialogAppUpdater\nweb-app/src/containers/dialogs/AppUpdater.tsx"]
    end

    subgraph "Hooks & Services Layer"
        UseAppUpdater["useAppUpdater()\nweb-app/src/hooks/useAppUpdater.ts"]
        TauriUpdaterSvc["TauriUpdaterService\nweb-app/src/services/updater/tauri.ts"]
        DefaultUpdaterSvc["DefaultUpdaterService\nweb-app/src/services/updater/default.ts"]
    end

    subgraph "Rust Backend Layer"
        CheckUpdatesCmd["check_for_app_updates()\nsrc-tauri/src/core/updater/commands.rs"]
        SessionMgr["get_session_id_with_app()\nsrc-tauri/src/core/updater/session.rs"]
        TauriPlugin["tauri-plugin-updater"]
    end

    GenSettings --> UseAppUpdater
    AppUpdaterUI --> UseAppUpdater
    UseAppUpdater --> TauriUpdaterSvc
    TauriUpdaterSvc --> DefaultUpdaterSvc
    TauriUpdaterSvc --> CheckUpdatesCmd
    CheckUpdatesCmd --> SessionMgr
    TauriUpdaterSvc --> TauriPlugin
```

Sources: `web-app/src/routes/settings/general.tsx:155-170`, `web-app/src/hooks/useAppUpdater.ts:52-138`, `web-app/src/services/updater/tauri.ts:76-126`, `src-tauri/src/core/updater/session.rs:23-53`

---

## Application Updates & Tauri Integration

Application updates are coordinated through the `useAppUpdater` hook [web-app/src/hooks/useAppUpdater.ts:17-248]() and executed via `TauriUpdaterService` [web-app/src/services/updater/tauri.ts:76-181]().

### Version Checking and HMAC Signing
When `TauriUpdaterService.check()` [web-app/src/services/updater/tauri.ts:81-126]() is invoked:
1. It retrieves a persistent nonce seed/session identifier via `getNonceSeed()` [web-app/src/services/updater/tauri.ts:26-64]().
2. It invokes the Rust backend command `check_for_app_updates` with the `nonceSeed` and `currentVersion` parameters [web-app/src/services/updater/tauri.ts:88-97]().
3. If the custom signed endpoint check fails or returns null, it falls back to standard `tauri-plugin-updater` `check()` [web-app/src/services/updater/tauri.ts:108-113]().

### Session and Nonce Seed Management
Session identifiers and nonce seeds are persisted across application restarts using `tauri-plugin-store` in a file named `updater.json` under the `nonce_seed` key [src-tauri/src/core/updater/session.rs:13-17]().

### Diagram: Tauri Update Check Sequence (Code Entity Space)
```mermaid
sequenceDiagram
    autonumber
    participant Hook as "useAppUpdater()\nuseAppUpdater.ts"
    participant Svc as "TauriUpdaterService\ntauri.ts"
    participant Store as "tauri-plugin-store\nupdater.json"
    participant RustCmd as "check_for_app_updates()\ncommands.rs"

    Hook->>Svc: "check()"
    Svc->>Store: "getNonceSeed()"
    Store-->>Svc: "nonce_seed string"
    Svc->>RustCmd: "invoke('check_for_app_updates', { nonceSeed, currentVersion })"
    alt "Custom Check Succeeds"
        RustCmd-->>Svc: "UpdateInfo object"
        Svc-->>Hook: "UpdateInfo"
    else "Custom Check Fails"
        RustCmd-->>Svc: "Error / Null"
        Svc->>Svc: "check() (tauri-plugin-updater fallback)"
        Svc-->>Hook: "UpdateInfo or null"
    end
```

Sources: `web-app/src/hooks/useAppUpdater.ts:52-138`, `web-app/src/services/updater/tauri.ts:26-126`, `src-tauri/src/core/updater/session.rs:10-53`

---

## Installation Flow and Lifecycle Handling

When an update is ready for installation, the application ensures safe process termination and resource cleanup prior to swapping binaries.

1. **Download Phase**: `downloadAndInstallWithProgress()` downloads the update stream while dispatching progress events (`Started`, `Progress`, `Finished`) to update UI state and emit `AppEvent.onAppUpdateDownloadUpdate` events [web-app/src/hooks/useAppUpdater.ts:175-220]().
2. **Resource Shutdown**: Once download and verification complete successfully, `invoke('shutdown_for_update')` stops active sidecars, agent shells, and inference servers [web-app/src/services/updater/tauri.ts:164-164]().
3. **Installation & Fallback**: `update.install()` executes the platform installer. If installation fails, active MCP servers are restarted via `invoke('restart_mcp_servers')` to restore operational state [web-app/src/services/updater/tauri.ts:166-174]().

Sources: `web-app/src/hooks/useAppUpdater.ts:155-235`, `web-app/src/services/updater/tauri.ts:141-180`

---

## Data Management, Relocation, and Factory Reset

Maintenance tasks such as relocating application data or performing factory resets are managed directly within the general settings workflow [web-app/src/routes/settings/general.tsx:78-153].

### Data Folder Relocation
Users can relocate the `jan-data-folder` to a custom path [web-app/src/routes/settings/general.tsx:105-117]:
1. **Root Protection**: The system verifies that `isRootDir()` returns false to prevent relocating to disk roots (`C:\`, `/`) [web-app/src/routes/settings/general.tsx:79-82]().
2. **Process Termination**: Active models are stopped (`serviceHub.models().stopAllModels()`), and sidecars are terminated (`SystemEvent.KILL_SIDECAR`) [web-app/src/routes/settings/general.tsx:122-123]().
3. **Migration & Relaunch**: `serviceHub.app().relocateJanDataFolder(selectedNewPath)` migrates storage, followed by a application relaunch via `window.core?.api?.relaunch()` [web-app/src/routes/settings/general.tsx:129-132]().

### Factory Reset
Granular resets are supported via `FactoryResetOptions` [web-app/src/routes/settings/general.tsx:78-85](), enabling selective clearing of conversations, model configs, and backend binaries without disrupting core settings.

Sources: `web-app/src/routes/settings/general.tsx:78-153`, `web-app/src/hooks/useAppUpdater.ts:155-235`

---

# Page: RAG and Vector Database

# RAG and Vector Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/browser/extensions/rag.ts](core/src/browser/extensions/rag.ts)
- [extensions/rag-extension/settings.json](extensions/rag-extension/settings.json)
- [extensions/rag-extension/src/index.ts](extensions/rag-extension/src/index.ts)
- [web-app/src/components/CitationLink.tsx](web-app/src/components/CitationLink.tsx)
- [web-app/src/components/Citations.tsx](web-app/src/components/Citations.tsx)
- [web-app/src/hooks/useAttachmentNames.ts](web-app/src/hooks/useAttachmentNames.ts)
- [web-app/src/hooks/useAttachments.ts](web-app/src/hooks/useAttachments.ts)
- [web-app/src/lib/citation-parser.ts](web-app/src/lib/citation-parser.ts)
- [web-app/src/lib/grounding.ts](web-app/src/lib/grounding.ts)
- [web-app/src/routes/settings/attachments.tsx](web-app/src/routes/settings/attachments.tsx)
- [web-app/src/services/rag/default.ts](web-app/src/services/rag/default.ts)
- [web-app/src/services/rag/types.ts](web-app/src/services/rag/types.ts)

</details>



Jan implements a Retrieval-Augmented Generation (RAG) system that allows users to chat with their local documents privately. The system consists of a multi-stage pipeline: document ingestion, automated parsing, text chunking, vector embedding storage, and context-aware retrieval during inference.

The architecture leverages a Rust-based backend for performance-intensive tasks like document parsing and vector similarity search, while the TypeScript-based Service Hub orchestrates the flow between the UI and the inference engine.

## High-Level Architecture

The RAG system bridges the gap between raw files on the user's disk and the context window of a Large Language Model.

### RAG Pipeline Data Flow: Natural Language to Code

```mermaid
graph TD
    subgraph "Natural Language Space"
        A1["User Document Upload"] --> B1["Document Parser"]
        B1 --> C1["Vector Embedding Storage"]
        C1 --> D1["Chunk Retrieval & Citations"]
    end

    subgraph "Code Entity Space"
        A2["ProjectFiles.tsx"] --> B2["parser.rs"]
        B2 --> C2["VectorDBExtension"]
        C2 --> D2["RagExtension"]
    end

    A1 -.-> A2
    B1 -.-> B2
    C1 -.-> C2
    D1 -.-> D2
```
Sources:
- [web-app/src/containers/ProjectFiles.tsx:294-296]()
- [extensions/rag-extension/src/index.ts:17-28]()
- [src-tauri/plugins/tauri-plugin-rag/src/parser.rs:13-53]()
- [web-app/src/services/rag/default.ts:6-21]()

---

## Document Processing and Chunking

Jan supports a wide array of file formats including PDFs, Office documents (`.docx`, `.pptx`, `.xlsx`), and over 150 programming language source files and data formats [web-app/src/containers/ProjectFiles.tsx:117-253](). When a file is attached to a chat, Jan makes a strategic decision between inline text inclusion and embedding ingestion based on token ratios and file sizes [extensions/rag-extension/src/index.ts:26-27]().

For deep technical details on the parsing pipeline, text chunking algorithms, supported file types, context manager, and ingestion logic, see [Document Processing and Chunking](#12.1).

Sources:
- [web-app/src/containers/ProjectFiles.tsx:117-253]()
- [web-app/src/hooks/useAttachments.ts:17]()
- [extensions/rag-extension/src/index.ts:26-27]()

---

## Vector Database Plugin

Jan uses a specialized Tauri plugin, `tauri-plugin-vector-db`, to manage vector embeddings locally via SQLite. It integrates with `sqlite-vec` to provide vector search capabilities, supporting both Approximate Nearest Neighbor (ANN) search and linear scanning.

### RAG and Vector DB Integration: Natural Language to Code

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_RAG["RAG Service Hub"]
        NL_DB["Vector Database Plugin"]
    end

    subgraph "Code Entity Space"
        CE_RAG["DefaultRAGService"] --> CE_RAG_FILE["web-app/src/services/rag/default.ts"]
        CE_DB["VectorDBExtension"] --> CE_DB_FILE["extensions/rag-extension/src/index.ts"]
    end

    NL_RAG -.-> CE_RAG
    NL_DB -.-> CE_DB
```
Sources:
- [extensions/rag-extension/src/index.ts:79-99]()
- [web-app/src/services/rag/default.ts:6-21]()

For details on collection management, ANN search availability checks, sqlite-vec integration, and the RAG extension TypeScript API, see [Vector Database Plugin](#12.2).

Sources:
- [extensions/rag-extension/src/index.ts:79-99]()
- [extensions/rag-extension/src/index.ts:201]()
- [web-app/src/services/rag/default.ts:21-61]()

---

## Code Entity Map: RAG Components

This table maps high-level RAG concepts to their specific implementations in the codebase.

| System Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Parsing Engine** | `parse_document` | [src-tauri/plugins/tauri-plugin-rag/src/parser.rs:59]() |
| **Vector Extension** | `VectorDBExtension` | [extensions/rag-extension/src/index.ts:6]() |
| **RAG Service** | `DefaultRAGService` | [web-app/src/services/rag/default.ts:6]() |
| **RAG Extension** | `RagExtension` | [extensions/rag-extension/src/index.ts:17]() |
| **Retrieval Tool** | `RETRIEVE` | [extensions/rag-extension/src/index.ts:14]() |
| **UI File List** | `ProjectFiles` | [web-app/src/containers/ProjectFiles.tsx:21]() |
| **RAG Settings Hook** | `useAttachments` | [web-app/src/hooks/useAttachments.ts:46]() |
| **Citation Display** | `Citations` | [web-app/src/components/Citations.tsx:159]() |

Sources:
- [src-tauri/plugins/tauri-plugin-rag/src/parser.rs:59]()
- [web-app/src/services/rag/default.ts:6]()
- [extensions/rag-extension/src/index.ts:17]()
- [web-app/src/containers/ProjectFiles.tsx:21]()
- [web-app/src/hooks/useAttachments.ts:46]()
- [web-app/src/components/Citations.tsx:159]()

---

# Page: Document Processing and Chunking

# Document Processing and Chunking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/browser/extensions/rag.ts](core/src/browser/extensions/rag.ts)
- [extensions/llamacpp-extension/src/util.test.ts](extensions/llamacpp-extension/src/util.test.ts)
- [extensions/llamacpp-extension/src/util.ts](extensions/llamacpp-extension/src/util.ts)
- [extensions/rag-extension/settings.json](extensions/rag-extension/settings.json)
- [extensions/rag-extension/src/index.ts](extensions/rag-extension/src/index.ts)
- [src-tauri/plugins/tauri-plugin-rag/src/commands.rs](src-tauri/plugins/tauri-plugin-rag/src/commands.rs)
- [src-tauri/plugins/tauri-plugin-rag/src/constants.rs](src-tauri/plugins/tauri-plugin-rag/src/constants.rs)
- [src-tauri/plugins/tauri-plugin-rag/src/lib.rs](src-tauri/plugins/tauri-plugin-rag/src/lib.rs)
- [src-tauri/plugins/tauri-plugin-rag/src/parser.rs](src-tauri/plugins/tauri-plugin-rag/src/parser.rs)
- [web-app/src/components/CitationLink.tsx](web-app/src/components/CitationLink.tsx)
- [web-app/src/components/Citations.tsx](web-app/src/components/Citations.tsx)
- [web-app/src/hooks/__tests__/useAttachmentIngestionPrompt.test.ts](web-app/src/hooks/__tests__/useAttachmentIngestionPrompt.test.ts)
- [web-app/src/hooks/useAttachmentIngestionPrompt.ts](web-app/src/hooks/useAttachmentIngestionPrompt.ts)
- [web-app/src/hooks/useAttachmentNames.ts](web-app/src/hooks/useAttachmentNames.ts)
- [web-app/src/hooks/useAttachments.ts](web-app/src/hooks/useAttachments.ts)
- [web-app/src/lib/__tests__/attachmentProcessing.coverage.test.ts](web-app/src/lib/__tests__/attachmentProcessing.coverage.test.ts)
- [web-app/src/lib/__tests__/attachmentProcessing.test.ts](web-app/src/lib/__tests__/attachmentProcessing.test.ts)
- [web-app/src/lib/__tests__/chatFinish.test.ts](web-app/src/lib/__tests__/chatFinish.test.ts)
- [web-app/src/lib/__tests__/context-manager.test.ts](web-app/src/lib/__tests__/context-manager.test.ts)
- [web-app/src/lib/attachmentProcessing.ts](web-app/src/lib/attachmentProcessing.ts)
- [web-app/src/lib/citation-parser.ts](web-app/src/lib/citation-parser.ts)
- [web-app/src/lib/context-manager.ts](web-app/src/lib/context-manager.ts)
- [web-app/src/lib/grounding.ts](web-app/src/lib/grounding.ts)
- [web-app/src/routes/settings/attachments.tsx](web-app/src/routes/settings/attachments.tsx)
- [web-app/src/services/rag/default.ts](web-app/src/services/rag/default.ts)
- [web-app/src/services/rag/types.ts](web-app/src/services/rag/types.ts)

</details>



This page describes the technical implementation of Jan's document parsing and ingestion pipeline (`tauri-plugin-rag`). It details how files are transformed from raw bytes into structured text chunks, the chunking parameters managed by extensions, the decision logic for inline vs. embeddings ingestion, and the integration with token budget and context management.

## Overview

Jan implements a Retrieval-Augmented Generation (RAG) and attachment management system that enables users to chat with local documents. The core pipeline coordinates between the React frontend, the `RagExtension` TypeScript layer, and the `tauri-plugin-rag` Rust backend:
1. **File Selection & Validation**: Users attach documents via the `ChatInput` component or upload them to a project repository [web-app/src/lib/attachmentProcessing.ts:18-39]().
2. **Parsing Pipeline**: The native Tauri plugin `tauri-plugin-rag` extracts raw text from diverse file types using specialized parsers [src-tauri/plugins/tauri-plugin-rag/src/parser.rs:59-127]().
3. **Ingestion Routing**: The system evaluates model capabilities, user preferences (`parse_mode`), and context availability to decide whether to inject the document directly (Inline) or vectorize it (Embeddings) [web-app/src/lib/attachmentProcessing.ts:98-146]().
4. **Chunking & Storage**: When routed to embeddings, documents are split according to character-based chunking rules and stored in the vector database via `VectorDBExtension` [extensions/rag-extension/src/index.ts:22-28]().

Sources: [web-app/src/lib/attachmentProcessing.ts:18-39](), [src-tauri/plugins/tauri-plugin-rag/src/parser.rs:59-127](), [extensions/rag-extension/src/index.ts:22-28]()

---

## Document Parsing Pipeline

Parsing is executed natively by `tauri-plugin-rag`, exposing robust handlers for common document formats, code files, and configuration sheets [src-tauri/plugins/tauri-plugin-rag/src/parser.rs:59-127]().

### Supported File Types

| Category | Extensions / MIME Types | Parser Implementation |
| :--- | :--- | :--- |
| **Documents** | `pdf`, `docx`, `pptx`, `xlsx`, `xls`, `ods`, `csv`, `html`, `txt`, `md` | `parse_pdf`, `parse_docx`, `parse_pptx`, `parse_spreadsheet`, `parse_csv`, `parse_html`, `parse_text` [src-tauri/plugins/tauri-plugin-rag/src/parser.rs:60-104]() |
| **Programming** | `js`, `ts`, `py`, `cpp`, `rs`, `go`, `java`, `swift`, `rb`, `php`, `cs`, `sql`, etc. | `parse_text` with encoding detection via `chardetng` [src-tauri/plugins/tauri-plugin-rag/src/parser.rs:62-91]() |
| **Data / Config** | `json`, `yaml`, `toml`, `xml`, `ini`, `dockerfile`, `makefile`, etc. | `parse_text` [src-tauri/plugins/tauri-plugin-rag/src/parser.rs:85-91]() |

Sources: [src-tauri/plugins/tauri-plugin-rag/src/parser.rs:60-127]()

### Implementation Detail: `parse_document`

The core entry point `parse_document` matches file extensions and MIME types, dispatching to specific parsing routines [src-tauri/plugins/tauri-plugin-rag/src/parser.rs:59-127](). If an unknown format is encountered, it falls back to MIME sniffing via the `infer` crate [src-tauri/plugins/tauri-plugin-rag/src/parser.rs:111-124]().

- **PDF Parsing (`parse_pdf`)**: Uses `pdf-extract` inside a panic-safe `catch_unwind` block [src-tauri/plugins/tauri-plugin-rag/src/parser.rs:20-36](). It enforces a minimum threshold of 50 non-whitespace characters to reject scanned or image-based PDFs lacking OCR [src-tauri/plugins/tauri-plugin-rag/src/parser.rs:40-50]().
- **Word Processing (`parse_docx`)**: Unzips the DOCX archive and parses `word/document.xml`, extracting text from `w:t` nodes while preserving paragraph boundaries (`w:p`) [src-tauri/plugins/tauri-plugin-rag/src/parser.rs:137-174]().
- **Spreadsheets (`parse_spreadsheet`)**: Utilizes `calamine` to automatically open workbook formats (`xlsx`, `xls`, `ods`) and iterate through rows [src-tauri/plugins/tauri-plugin-rag/src/parser.rs:6-11]().
- **Size Safeguard**: File sizes are capped at `MAX_PARSE_FILE_SIZE` (200MB) to prevent out-of-memory errors during buffer allocation [src-tauri/plugins/tauri-plugin-rag/src/constants.rs:8]().

Title: "Document Parsing Execution Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserAttachFile"] --> B["ChatInputComponent"]
    end

    subgraph "CodeEntitySpace"
        B --> C["processAttachmentsForSend()"]
        C --> D["DefaultRAGService::parseDocument()"]
        D --> E["RagExtension::parseDocument()"]
        E --> F["tauri::invoke('plugin:rag|parse_document')"]
        F --> G["commands::parse_document()"]
        G --> H["parser::parse_document()"]
        
        H --> I{"FileTypeMatch"}
        I -->|"pdf"| J["parser::parse_pdf()"]
        I -->|"docx"| K["parser::parse_docx()"]
        I -->|"xlsx/xls"| L["parser::parse_spreadsheet()"]
        I -->|"code/txt"| M["parser::parse_text()"]
        I -->|"unknown"| N["infer::get_from_path()"]
    end

    J --> O["ExtractedTextString"]
    K --> O
    L --> O
    M --> O
    N --> O
```
Sources: [web-app/src/lib/attachmentProcessing.ts:18-39](), [web-app/src/services/rag/default.ts:90-102](), [src-tauri/plugins/tauri-plugin-rag/src/parser.rs:59-127]()

---

## Text Chunking Strategies

Once text is parsed, it is segmented into manageable chunks for embedding vectorization. The `RagExtension` configuration defines the chunking parameters [extensions/rag-extension/src/index.ts:17-28]():

- `chunkSizeChars`: Target character length per chunk (default `512`) [extensions/rag-extension/src/index.ts:22]()
- `overlapChars`: Character overlap between adjacent chunks to maintain context continuity (default `64`) [extensions/rag-extension/src/index.ts:23]()
- `searchMode`: Retrieval search strategy (`'auto'`, `'ann'`, or `'linear'`) [extensions/rag-extension/src/index.ts:24]()

Sources: [extensions/rag-extension/src/index.ts:17-28](), [web-app/src/hooks/useAttachments.ts:9-19]()

---

## Inline vs. Embeddings Ingestion Decision Logic

When documents are sent with a message, `processAttachmentsForSend` determines whether to inject the document text directly into the prompt context (Inline) or store it in the vector database for RAG retrieval (Embeddings) [web-app/src/lib/attachmentProcessing.ts:180-193]().

### Decision Pipeline

1. **Model Tool Support Check**: If the active model lacks tool-calling capabilities (`modelSupportsTools: false`), embedded documents cannot be queried via retrieval tools. Consequently, the system forces inline injection regardless of user preference [web-app/src/lib/attachmentProcessing.ts:143-146]().
2. **Context Budget Evaluation (`resolveAutoInlineBudget`)**: For `'auto'` parse preferences, the system calculates whether the document fits within the model's available context window using `resolveAutoInlineBudget` [web-app/src/lib/attachmentProcessing.ts:98-119](). It inspects `ctx_len` settings or queries runtime properties from the active model provider:
   $$\text{Budget} = \lfloor \text{ctxLen} \times \text{ratio} \rfloor - \text{usedTokens}$$
3. **Prompt Interruption (`needsIngestionChoice`)**: If the preference is `'prompt'`, or if the mode is `'auto'` and no inline budget is available, `needsIngestionChoice` triggers an interactive prompt asking the user to choose between inline injection and vector embedding [web-app/src/lib/attachmentProcessing.ts:127-135]().

Title: "Attachment Ingestion Decision Routing"
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        A["processAttachmentsForSend()"] --> B{"Model Supports Tools?"}
        B -->|"No"| C["Force 'inline' Mode"]
        B -->|"Yes"| D{"Parse Preference"}
        
        D -->|"inline"| E["Inline Injection"]
        D -->|"embeddings"| F["Vector Database Storage"]
        D -->|"prompt"| G["promptIngestionChoices()"]
        D -->|"auto"| H["resolveAutoInlineBudget()"]
        
        H --> I{"Fits in Budget?"}
        I -->|"Yes"| E
        I -->|"No"| G
        
        G --> J{"User Selection"}
        J -->|"Inline"| E
        J -->|"Embeddings"| F
    end
```
Sources: [web-app/src/lib/attachmentProcessing.ts:98-178]()

---

## Context Manager Integration

Token budgeting is closely monitored by the context manager (`web-app/src/lib/context-manager.ts`) to prevent overflow during chat interactions [web-app/src/lib/context-manager.ts:1-105]().

- **Token Estimation**: `estimateTokens` uses a conservative character-based heuristic ($\text{CHARS\_PER\_TOKEN} = 3.5$) to approximate token usage [web-app/src/lib/context-manager.ts:12-17]().
- **Message Token Cost**: `estimateMessageTokens` accounts for text parts, role overhead, and inline file contents stored in message metadata [web-app/src/lib/context-manager.ts:89-93]().
- **Trimming and Compaction**: `trimMessages` walks backward through conversation history, evicting older messages when cumulative token estimates exceed `inputBudget` [web-app/src/lib/context-manager.ts:126-170]().

Sources: [web-app/src/lib/context-manager.ts:1-170]()

---

## Sources

- Parser Implementation: [src-tauri/plugins/tauri-plugin-rag/src/parser.rs]()
- Attachment Processing: [web-app/src/lib/attachmentProcessing.ts]()
- Context Manager: [web-app/src/lib/context-manager.ts]()
- RAG Extension: [extensions/rag-extension/src/index.ts]()
- RAG Service: [web-app/src/services/rag/default.ts]()
- Attachments Hook: [web-app/src/hooks/useAttachments.ts]()

---

# Page: Vector Database Plugin

# Vector Database Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/python/pyproject.toml](adk/python/pyproject.toml)
- [core/package.json](core/package.json)
- [core/src/browser/extensions/rag.ts](core/src/browser/extensions/rag.ts)
- [core/tsconfig.json](core/tsconfig.json)
- [extensions/assistant-extension/package.json](extensions/assistant-extension/package.json)
- [extensions/assistant-extension/tsconfig.json](extensions/assistant-extension/tsconfig.json)
- [extensions/conversational-extension/package.json](extensions/conversational-extension/package.json)
- [extensions/download-extension/package.json](extensions/download-extension/package.json)
- [extensions/llamacpp-extension/package.json](extensions/llamacpp-extension/package.json)
- [extensions/mlx-extension/package.json](extensions/mlx-extension/package.json)
- [extensions/rag-extension/package.json](extensions/rag-extension/package.json)
- [extensions/rag-extension/settings.json](extensions/rag-extension/settings.json)
- [extensions/rag-extension/src/index.ts](extensions/rag-extension/src/index.ts)
- [extensions/vector-db-extension/package.json](extensions/vector-db-extension/package.json)
- [packages/adk/package.json](packages/adk/package.json)
- [web-app/package.json](web-app/package.json)
- [web-app/src/components/CitationLink.tsx](web-app/src/components/CitationLink.tsx)
- [web-app/src/components/Citations.tsx](web-app/src/components/Citations.tsx)
- [web-app/src/hooks/useAttachmentNames.ts](web-app/src/hooks/useAttachmentNames.ts)
- [web-app/src/hooks/useAttachments.ts](web-app/src/hooks/useAttachments.ts)
- [web-app/src/lib/citation-parser.ts](web-app/src/lib/citation-parser.ts)
- [web-app/src/lib/grounding.ts](web-app/src/lib/grounding.ts)
- [web-app/src/routes/settings/attachments.tsx](web-app/src/routes/settings/attachments.tsx)
- [web-app/src/services/rag/default.ts](web-app/src/services/rag/default.ts)
- [web-app/src/services/rag/types.ts](web-app/src/services/rag/types.ts)
- [yarn.lock](yarn.lock)

</details>



The Vector Database Plugin (`tauri-plugin-vector-db`) provides the underlying storage and retrieval engine for Jan's Retrieval-Augmented Generation (RAG) capabilities. It leverages `sqlite-vec` to provide local, privacy-focused vector storage, enabling Approximate Nearest Neighbor (ANN) search directly on the user's device.

## Overview

The plugin is responsible for managing "collections" of vector embeddings. In the Jan ecosystem, collections are typically scoped to either a specific **Thread** or a **Project** [extensions/rag-extension/src/index.ts:189-196](). This allows for granular context management where a user can chat with documents specific to one conversation or documents shared across an entire project.

### Key Capabilities
- **Collection Management**: Creating and deleting vector spaces scoped by `threadId` or `projectId` [extensions/rag-extension/src/index.ts:189-196]().
- **ANN Search**: Performing similarity searches using query embeddings with configurable thresholds and limits [extensions/rag-extension/src/index.ts:199-201]().
- **Document Ingestion**: Coordinating with the RAG plugin to parse files, chunk text, and store resulting vectors [extensions/rag-extension/src/index.ts:18-28]().
- **Metadata Storage**: Tracking file information such as chunk counts, sizes, and paths alongside vector data [src-tauri/plugins/tauri-plugin-vector-db/src/db.rs:30-38]().

Sources: [extensions/rag-extension/src/index.ts:18-196](), [src-tauri/plugins/tauri-plugin-vector-db/src/db.rs:30-38]()

## System Architecture

The Vector Database system operates across three layers: the Rust Tauri Plugin (native storage), the TypeScript Extension (orchestration), and the Web UI (user interaction).

### Natural Language to Code Entity Mapping

The following diagram illustrates how high-level RAG concepts map to specific code entities within the Jan repository.

**Diagram: RAG Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserDocument"]
        B["SearchQuery"]
        C["ContextRetrieval"]
    end

    subgraph "CodeEntitySpace"
        direction LR
        A1["AttachmentInput"]
        A2["ragApi.parseDocument"]
        B1["query_embedding"]
        C1["RagExtension::retrieve"]
        D1["tauri-plugin-vector-db"]
        E1["sqlite-vec"]
    end

    A --> A1
    A1 --> A2
    B --> B1
    B1 --> C1
    C1 --> D1
    D1 --> E1
    C --> C1
```
Sources: [extensions/rag-extension/src/index.ts:7-15](), [web-app/src/services/rag/types.ts:4-21](), [extensions/rag-extension/src/index.ts:186-218]()

### Data Flow: Document Ingestion

When a user adds a file, the data flows through `DefaultRAGService` to `RagExtension`, which coordinates parsing and embedding before storage in the Rust backend.

**Diagram: Ingestion Sequence**
```mermaid
sequenceDiagram
    participant UI as "useAttachments.ts"
    participant SH as "DefaultRAGService"
    participant RAGExt as "RagExtension"
    participant RAGPlugin as "tauri-plugin-rag-api"
    participant VDBExt as "VectorDBExtension"
    participant VDBPlugin as "tauri-plugin-vector-db"

    UI->>SH: "parseDocument(path, type)"
    SH->>RAGExt: "parseDocument(path, type)"
    RAGExt->>RAGPlugin: "parseDocument(path)"
    RAGPlugin-->>RAGExt: "plain_text"
    RAGExt->>RAGExt: "embed(chunks)"
    RAGExt->>VDBExt: "insertChunks(threadId, chunks)"
    VDBExt->>VDBPlugin: "open_or_init_conn(path)"
    VDBPlugin->>VDBPlugin: "create_schema(conn, dimension)"
    VDBPlugin-->>VDBExt: "AttachmentFileInfo"
```
Sources: [web-app/src/services/rag/default.ts:90-102](), [extensions/rag-extension/src/index.ts:17-28](), [src-tauri/plugins/tauri-plugin-vector-db/src/db.rs:59-65](), [src-tauri/plugins/tauri-plugin-vector-db/src/db.rs:148-182]()

## Technical Implementation

### Database Schema and `sqlite-vec`
The Rust plugin initializes a SQLite database for each collection [src-tauri/plugins/tauri-plugin-vector-db/src/db.rs:51-57](). It attempts to load the `sqlite-vec` extension to enable virtual tables for vector operations [src-tauri/plugins/tauri-plugin-vector-db/src/db.rs:71-95]().

The schema consists of two primary tables:
1. **`files`**: Stores metadata like path, name, and chunk count [src-tauri/plugins/tauri-plugin-vector-db/src/db.rs:150-160]().
2. **`chunks`**: Stores the raw text, the binary BLOB embedding, and foreign key relations to the `files` table [src-tauri/plugins/tauri-plugin-vector-db/src/db.rs:163-173]().

If `sqlite-vec` is successfully loaded, a virtual table `chunks_vec` is created using the `vec0` module for ANN search [src-tauri/plugins/tauri-plugin-vector-db/src/db.rs:128-142]().

Sources: [src-tauri/plugins/tauri-plugin-vector-db/src/db.rs:51-173]()

### Search Modes
The `RagExtension` supports three search modes [extensions/rag-extension/src/index.ts:24]():
- **`ann`**: Uses `sqlite-vec` virtual tables for optimized vector similarity.
- **`linear`**: Performs a standard brute-force scan if the extension is unavailable.
- **`auto`**: Prefers `ann` if the plugin reports availability [extensions/rag-extension/src/index.ts:79-95]().

Sources: [extensions/rag-extension/src/index.ts:24](), [extensions/rag-extension/src/index.ts:79-95]()

### Retrieval Logic
The `retrieve` tool coordinates the following steps:
1. Validates parameters and checks if RAG is enabled [extensions/rag-extension/src/index.ts:198-213]().
2. Generates embeddings for the user query [extensions/rag-extension/src/index.ts:233-241]().
3. Calls `searchCollection` (thread scope) or `searchCollectionForProject` (project scope) on the Vector DB extension [extensions/rag-extension/src/index.ts:243-252]().
4. Returns an `MCPToolCallResult` containing an array of `RagCitation` objects [web-app/src/components/Citations.tsx:9-15]().

Sources: [extensions/rag-extension/src/index.ts:198-253](), [web-app/src/components/Citations.tsx:9-15]()

## Extension API

### Core Tools
`RagExtension` registers three primary tools via the Model Context Protocol (MCP) [extensions/rag-extension/src/index.ts:101-108]():

| Tool Name | Purpose |
| :--- | :--- |
| `list_attachments` | Returns all files associated with a `thread_id` or `project_id` [extensions/rag-extension/src/index.ts:129-176](). |
| `retrieve` | Finds relevant text segments based on a semantic query [extensions/rag-extension/src/index.ts:186-253](). |
| `get_chunks` | Retrieves raw text chunks for specific IDs to provide full context [extensions/rag-extension/src/index.ts:255-279](). |

Sources: [extensions/rag-extension/src/index.ts:101-279]()

### UI and Citations
Retrieved context is rendered in the UI using the `Citations` component [web-app/src/components/Citations.tsx:159-223](). It displays the file name, the specific chunk order, and a similarity score [web-app/src/components/Citations.tsx:45-92]().

Sources: [web-app/src/components/Citations.tsx:45-223]()

### Configuration
Settings are managed via the `useAttachments` Zustand store [web-app/src/hooks/useAttachments.ts:46-109](). These settings control the chunking strategy (`chunkSizeChars`, `overlapChars`) and retrieval parameters (`retrievalLimit`, `retrievalThreshold`) [extensions/rag-extension/settings.json:39-65]().

Sources: [web-app/src/hooks/useAttachments.ts:46-109](), [extensions/rag-extension/settings.json:39-65]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/signed-commits.yml](.github/workflows/signed-commits.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [core/CONTRIBUTING.md](core/CONTRIBUTING.md)
- [extensions/CONTRIBUTING.md](extensions/CONTRIBUTING.md)
- [extensions/assistant-extension/README.md](extensions/assistant-extension/README.md)
- [src-tauri/CONTRIBUTING.md](src-tauri/CONTRIBUTING.md)
- [src-tauri/plugins/CONTRIBUTING.md](src-tauri/plugins/CONTRIBUTING.md)
- [web-app/CONTRIBUTING.md](web-app/CONTRIBUTING.md)

</details>



## Purpose and Scope

This page serves as a high-level overview for developers who want to contribute to Jan, build the application from source, configure their local development environment, execute the test suites, and author custom extensions. 

As a parent page, this guide summarizes core development workflows and references dedicated child pages for deep technical details:
- [Building from Source](#13.1) — Step-by-step instructions for building Jan, including prerequisites (`Node.js ≥ 20.0.0`, `Yarn ≥ 4.5.3`, `Rust`), engine variants (`JAN_ENGINE_VARIANT`), cloning the repo, installing dependencies, and running make targets [README.md:103-126]().
- [Development Environment](#13.2) — Explanation of the repository structure, monorepo organization with Yarn workspaces, and key directories (`web-app/`, `core/`, `src-tauri/`, `extensions/`) [CONTRIBUTING.md:111-132]().
- [Testing](#13.3) — Overview of the testing infrastructure including Vitest unit tests, Rust cargo tests, and `insta` snapshot tests [src-tauri/CONTRIBUTING.md:47-68]().
- [Extension Development](#13.4) — Guide to creating custom extensions using the `@janhq/core` SDK, `BaseExtension` class, lifecycle hooks, and Rolldown packaging [extensions/CONTRIBUTING.md:40-75]().

Sources: [README.md:103-126](), [CONTRIBUTING.md:111-132](), [extensions/CONTRIBUTING.md:40-75]()

---

## Build System and Orchestration

Jan uses a combination of `Make` and `Yarn` workspaces to orchestrate builds across TypeScript packages and Rust native components. The build process follows a strict dependency hierarchy to ensure core SDKs and native bindings are compiled before the frontend or desktop shell starts.

### Build Orchestration to Code Entities
The diagram below bridges natural language build concepts to the exact build targets and files defined in the repository.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        MakeDev["Full Development Setup"]
        BuildCore["Core SDK Compilation"]
        BuildExt["Extension Packaging"]
    end

    subgraph "CodeEntitySpace"
        MakefileRecipes["Makefile:make dev"] --> YarnWorkspaces["package.json:yarn workspaces"]
        YarnWorkspaces --> CoreBuild["core/package.json:build"]
        YarnWorkspaces --> ExtBuild["extensions/*/package.json:build"]
        MakefileRecipes --> TauriDev["src-tauri/Cargo.toml"]
    end

    MakeDev -.-> MakefileRecipes
    BuildCore -.-> CoreBuild
    BuildExt -.-> ExtBuild
```

Sources: [Makefile:1-126](), [package.json:1-15]()

---

## Monorepo Architecture and Environment

The codebase is organized as a monorepo containing the React frontend, TypeScript core SDK, Tauri Rust backend, and various JavaScript extensions. Developers must set up their environment with Node.js, Yarn, and a Rust toolchain.

### Monorepo Mapping
The following diagram associates the high-level monorepo layout with its physical directory structure in the codebase.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        FrontendUI["Frontend Web UI"]
        TypeScriptSDK["Core TypeScript SDK"]
        RustBackend["Native Tauri Backend"]
        ExtensionsLayer["JavaScript Extensions"]
    end

    subgraph "CodeEntitySpace"
        WebAppDir["web-app/src/"]
        CoreDir["core/src/"]
        TauriDir["src-tauri/src/"]
        ExtensionsDir["extensions/"]
    end

    FrontendUI -.-> WebAppDir
    TypeScriptSDK -.-> CoreDir
    RustBackend -.-> TauriDir
    ExtensionsLayer -.-> ExtensionsDir
```

For complete setup instructions, environment variables, and tooling configuration, see [Development Environment](#13.2).

Sources: [CONTRIBUTING.md:111-132](), [web-app/CONTRIBUTING.md:7-14]()

---

## Testing Infrastructure

Jan employs a multi-tiered testing strategy spanning unit tests, integration tests, and UI verification. JavaScript and TypeScript packages use Vitest, while Rust components and native plugins use Cargo test harnesses alongside `insta` for snapshot testing of terminal user interfaces (TUI).

For detailed instructions on running test suites, code coverage reports, and executing end-to-end specs, see [Testing](#13.3).

Sources: [src-tauri/CONTRIBUTING.md:43-68](), [core/CONTRIBUTING.md:25-34]()

---

## Extension Architecture

Extensions allow developers to modularize features such as assistant management, chat handling, model downloads, and inference engines (e.g., LlamaCPP or MLX). Extensions extend the `Extension` base class from `@janhq/core` and register lifecycle hooks (`onLoad`, `onUnload`).

For a comprehensive guide on authoring, bundling with Rolldown, and distributing custom extensions, see [Extension Development](#13.4).

Sources: [extensions/CONTRIBUTING.md:40-75](), [core/CONTRIBUTING.md:5-12]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/jan-linter-and-test.yml](.github/workflows/jan-linter-and-test.yml)
- [.github/workflows/signed-commits.yml](.github/workflows/signed-commits.yml)
- [.gitignore](.gitignore)
- [.yarnrc.yml](.yarnrc.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [core/CONTRIBUTING.md](core/CONTRIBUTING.md)
- [extensions/CONTRIBUTING.md](extensions/CONTRIBUTING.md)
- [extensions/assistant-extension/README.md](extensions/assistant-extension/README.md)
- [package.json](package.json)
- [src-tauri/CONTRIBUTING.md](src-tauri/CONTRIBUTING.md)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/jan-cli/Cargo.lock](src-tauri/jan-cli/Cargo.lock)
- [src-tauri/jan-cli/Cargo.toml](src-tauri/jan-cli/Cargo.toml)
- [src-tauri/jan-cli/tests/tui_panic.rs](src-tauri/jan-cli/tests/tui_panic.rs)
- [src-tauri/plugins/CONTRIBUTING.md](src-tauri/plugins/CONTRIBUTING.md)
- [src-tauri/plugins/tauri-plugin-agent-tools/tests/sandbox_spawn.rs](src-tauri/plugins/tauri-plugin-agent-tools/tests/sandbox_spawn.rs)
- [src-tauri/src/core/setup.rs](src-tauri/src/core/setup.rs)
- [src-tauri/src/core/state.rs](src-tauri/src/core/state.rs)
- [src-tauri/src/core/system/commands.rs](src-tauri/src/core/system/commands.rs)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src-tauri/tauri.linux.conf.json](src-tauri/tauri.linux.conf.json)
- [src-tauri/tauri.macos.conf.json](src-tauri/tauri.macos.conf.json)
- [src-tauri/tauri.windows.conf.json](src-tauri/tauri.windows.conf.json)
- [web-app/CONTRIBUTING.md](web-app/CONTRIBUTING.md)

</details>



This document provides comprehensive technical instructions for building Jan from source code. It covers system prerequisites, monorepo build orchestration via `Makefile` and `package.json`, engine variants, platform-specific compilation steps, and binary management. Jan is architected as a Tauri desktop application pairing a Rust backend (`src-tauri/`) with a React/Vite frontend (`web-app/`) [README.md:27-27](), [src-tauri/Cargo.toml:17-23](), [package.json:8]().

## Overview

Jan uses a **Makefile-based build system** [Makefile:1-1]() combined with **Yarn workspaces** (`package.json`) to orchestrate compilation across its monorepo structure:
- `core/`: Core TypeScript SDK and shared packages [package.json:7]()
- `web-app/`: React-based user interface [package.json:8]()
- `extensions/`: Modular feature plugins (e.g., `llamacpp-extension`) [package.json:9]()
- `src-tauri/`: Rust backend, native integrations, and plugins [src-tauri/Cargo.toml:17-86]()

Sources: [Makefile:1-1](), [package.json:2-12](), [README.md:27-27]()

## Prerequisites

The compilation environment requires the following toolchain versions [README.md:103-108]():

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| **Node.js** | ≥ 20.0.0 | JavaScript runtime for frontend and extension build tools [README.md:105]() |
| **Yarn** | ≥ 4.5.3 | Monorepo package manager (`package.json`) [README.md:106](), [package.json:79]() |
| **Make** | ≥ 3.81 | Build orchestration (`Makefile`) [README.md:107](), [Makefile:1-1]() |
| **Rust** | ≥ 1.88 (Rust Edition 2021/2024) | Compiling the Tauri backend (`src-tauri/Cargo.toml`), plugins, and CLI [README.md:108](), [src-tauri/Cargo.toml:8-13]() |

### Platform-Specific Requirements

*   **macOS (Apple Silicon):** Requires the Metal Toolchain via `xcodebuild -downloadComponent MetalToolchain` [README.md:109]() and Apple Developer tools.
*   **Linux:** Requires development headers including `libglib2.0-dev`, `libatk1.0-dev`, `libpango1.0-dev`, `libgtk-3-dev`, `libsoup-3.0-dev`, `libwebkit2gtk-4.1-dev`, and `librsvg2-dev` [.github/workflows/jan-linter-and-test.yml:87-88]().
*   **Windows:** Requires Visual Studio 2022 Build Tools (MSVC x64 workload + Windows SDK), LLVM (`clang-cl`), Ninja, and CMake [README.md:141-144](). Note that builds must be executed from **Git Bash** since `make` dispatches recipes via `sh` [README.md:137]().

Sources: [README.md:103-109](), [README.md:137-144](), [.github/workflows/jan-linter-and-test.yml:87-88]()

## Build Process Flow

The build pipeline resolves dependencies, compiles core packages and native plugins, stages external runtime binaries, and launches the application [Makefile:38-82]().

Title: "Jan Build Pipeline Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        [InstallDependencies] --> [BuildCoreSDK]
        [BuildCoreSDK] --> [BuildNativePlugins]
        [BuildNativePlugins] --> [DownloadBinaries]
        [DownloadBinaries] --> [BuildExtensions]
        [BuildExtensions] --> [LaunchApp]
    end

    subgraph "CodeEntitySpace"
        [E1_yarn_install["yarn_install"]]
        [E2_build_core["yarn_build_core"]]
        [E3_build_plugins["yarn_build_tauri_plugin_api"]]
        [E4_download_bin["yarn_download_bin"]]
        [E5_build_ext["yarn_build_extensions"]]
        [E6_dev["yarn_dev"]]
    end

    [InstallDependencies] --- [E1_yarn_install]
    [BuildCoreSDK] --- [E2_build_core]
    [BuildNativePlugins] --- [E3_build_plugins]
    [DownloadBinaries] --- [E4_download_bin]
    [BuildExtensions] --- [E5_build_ext]
    [LaunchApp] --- [E6_dev]

    [E1_yarn_install] -.->|"invokes"| [package_json_root["package.json"]]
    [E2_build_core] -.->|"runs"| [core_package["core/package.json"]]
    [E3_build_plugins] -.->|"runs"| [plugins_dir["src-tauri/plugins"]]
    [E4_download_bin] -.->|"executes"| [download_bin_script["scripts/download-bin.mjs"]]
    [E5_build_ext] -.->|"runs"| [extensions_workspace["extensions/*"]]
    [E6_dev] -.->|"executes"| [tauri_dev["cross-env_IS_TAURI_true_tauri_dev"]]
```
Sources: [Makefile:38-82](), [package.json:13-56]()

## Quick Start with Make

To compile and launch Jan locally, clone the repository and run the primary development target [README.md:113-117]():

```bash
git clone https://github.com/janhq/jan
cd jan
make dev
```

The `make dev` target executes [Makefile:77-81]():
1.  `install-and-build`: Executes `yarn install`, compiles plugin APIs, builds `@janhq/core`, and packages extensions [Makefile:38-48]().
2.  `yarn download:bin`: Fetches platform-specific runtime binaries into resources [Makefile:78](), [package.json:38]().
3.  `build-mlx-server-if-exists`: Builds the Swift-based MLX inference server on Apple Silicon [Makefile:79]().
4.  `build-engine-dev-if-possible`: Compiles backend inference engines (such as `llama.cpp`) with the configured variant [Makefile:80]().
5.  `yarn dev`: Triggers `dev:tauri` which initializes Tauri development [Makefile:81](), [package.json:15]().

Sources: [README.md:113-120](), [Makefile:38-82](), [package.json:13-30]()

## Component Build Dependencies

Due to monorepo workspace references, packages must be built in hierarchical order.

Title: "Build Dependency Graph"
```mermaid
graph BT
    subgraph "NativeLayer"
        [src_tauri_plugins["src-tauri/plugins"]]
        [src_tauri_core["src-tauri/Cargo.toml"]]
    end

    subgraph "TypeScriptLayer"
        [janhq_core["@janhq/core"]]
        [Extensions["extensions/*"]]
        [web_app["@janhq/web-app"]]
    end

    [janhq_core] -->|"dependency"| [Extensions]
    [Extensions] -->|"packaged into"| [src_tauri_core]
    [web_app] -->|"frontend dist"| [src_tauri_core]
    [src_tauri_plugins] -->|"linked via cargo"| [src_tauri_core]
    
    style [janhq_core] stroke-width:4px
    style [src_tauri_core] stroke-width:4px
```
Sources: [package.json:5-11](), [src-tauri/Cargo.toml:166-173]()

## Platform-Specific Build Details

### Engine Variants and Windows Builds
Engine compilation can be customized using the `JAN_ENGINE_VARIANT` environment variable (tokens: `cpu`, `vulkan`, `metal`, `cuda12`, `cuda13`, `hip`/`rocm`) [README.md:147-150]():
```bash
make dev JAN_ENGINE_VARIANT=cuda13
```
On Windows, `clang-cl` automatically locates the MSVC toolchain and Windows SDK [README.md:139](). To avoid path length restrictions (`MAX_PATH` limit of 260 characters) during `tauri-plugin-llamacpp` compilation, build paths are automatically relocated under `%LOCALAPPDATA%\jan-engine` or can be manually set via `JAN_ENGINE_BUILD_DIR` [README.md:153-154]().

### macOS Universal and MLX Builds
Universal macOS binaries (`x86_64-apple-darwin` and `aarch64-apple-darwin`) are supported via `install-rust-targets` in the `Makefile` [Makefile:49-58](). Apple Silicon builds invoke the Swift MLX server compilation pipeline [Makefile:39]().

Sources: [README.md:135-154](), [Makefile:39-58]()

## Binary Management

External inference binaries and libraries are provisioned during setup [Makefile:78]():
1.  `yarn download:bin`: Executes `scripts/download-bin.mjs` to fetch precompiled backends into `src-tauri/resources/bin/` [package.json:38]().
2.  `stub-resources`: In CI environments or test preparation (`test-prepare`), stubs out bundle resources to satisfy Tauri configuration without full downloads [Makefile:145-150](), [.github/workflows/jan-linter-and-test.yml:110-113]().

Sources: [Makefile:145-150](), [package.json:38](), [.github/workflows/jan-linter-and-test.yml:110-113]()

## Available Make Targets

| Target | Description | Sources |
|--------|-------------|---------|
| `make dev` | Full development setup: installs dependencies, builds core/extensions, downloads binaries, and launches app | [README.md:111-120](), [Makefile:77-82]() |
| `make build` | Produces optimized production builds | [README.md:123]() |
| `make test` | Runs lints, test preparation, and executes test suites | [Makefile:131-148]() |
| `make install-and-build` | Installs Yarn dependencies and compiles core and extensions | [Makefile:38-48]() |
| `make clean` | Removes build artifacts, caches, and resets the workspace | [README.md:125](), [.github/workflows/jan-linter-and-test.yml:53]() |

Sources: [Makefile:1-125](), [README.md:121-125]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/postCreateCommand.sh](.devcontainer/postCreateCommand.sh)
- [adk/python/pyproject.toml](adk/python/pyproject.toml)
- [core/package.json](core/package.json)
- [core/tsconfig.json](core/tsconfig.json)
- [docs/src/pages/docs/agent/telemetry.mdx](docs/src/pages/docs/agent/telemetry.mdx)
- [extensions/assistant-extension/package.json](extensions/assistant-extension/package.json)
- [extensions/assistant-extension/tsconfig.json](extensions/assistant-extension/tsconfig.json)
- [extensions/conversational-extension/package.json](extensions/conversational-extension/package.json)
- [extensions/download-extension/package.json](extensions/download-extension/package.json)
- [extensions/llamacpp-extension/package.json](extensions/llamacpp-extension/package.json)
- [extensions/mlx-extension/package.json](extensions/mlx-extension/package.json)
- [extensions/rag-extension/package.json](extensions/rag-extension/package.json)
- [extensions/vector-db-extension/package.json](extensions/vector-db-extension/package.json)
- [packages/adk/package.json](packages/adk/package.json)
- [src-tauri/build-utils/buildAppImage.sh](src-tauri/build-utils/buildAppImage.sh)
- [src-tauri/build-utils/shim-linuxdeploy.sh](src-tauri/build-utils/shim-linuxdeploy.sh)
- [src-tauri/jan-cli/tests/telemetry_otlp.rs](src-tauri/jan-cli/tests/telemetry_otlp.rs)
- [src-tauri/src/core/agent/otel/config.rs](src-tauri/src/core/agent/otel/config.rs)
- [src-tauri/src/core/agent/otel/encode.rs](src-tauri/src/core/agent/otel/encode.rs)
- [src-tauri/src/core/agent/otel/mod.rs](src-tauri/src/core/agent/otel/mod.rs)
- [src-tauri/src/core/agent/otel/tests.rs](src-tauri/src/core/agent/otel/tests.rs)
- [web-app/package.json](web-app/package.json)
- [yarn.lock](yarn.lock)

</details>



This document explains the repository structure, monorepo organization with Yarn workspaces, key directories (`web-app`, `core`, `src-tauri`, `extensions`, `adk`, `docs`), devcontainer setup, and development tooling used across the Jan codebase.

For build instructions, see [Building from Source](13.1). For testing infrastructure, see [Testing](13.3).

---

## 1. Repository Structure Overview

Jan is organized as a monorepo coordinated using Yarn workspaces [web-app/package.json:2-3](). The repository houses multiple interdependent packages that build both the desktop client (`web-app` + `src-tauri`) and the headless CLI/agent engine (`jan-cli`, `adk`).

```
jan/
├── core/                      # @janhq/core - Base abstractions and SDK [core/package.json:2-3]()
├── web-app/                   # React application (Vite + TanStack Router) [web-app/package.json:2-8]()
├── extensions/                # Node.js-based extensions (llamacpp, conversational, etc.)
├── src-tauri/                 # Rust backend and native Tauri plugins
├── adk/                       # Agent Development Kits (Python/JS)
├── docs/                      # Documentation site (Nextra)
├── autoqa/                    # Automated testing infrastructure
├── Makefile                   # Build orchestration
├── package.json               # Root workspace configuration
└── yarn.lock                  # Monorepo lockfile
```

Sources: [core/package.json:2-3](), [web-app/package.json:2-8]()

---

## 2. Monorepo Organization with Yarn Workspaces

Jan uses Yarn workspaces (version 4.5.3) to manage dependencies and cross-package linking [core/package.json:52](). Packages like `@janhq/web-app` and various extensions depend directly on `@janhq/core` via workspace references [web-app/package.json:25]().

```mermaid
graph TB
    Root["Root package.json<br/>(Workspace Coordinator)"]
    
    subgraph "Core Package"
        Core["core/<br/>@janhq/core"]
    end
    
    subgraph "Application Layer"
        WebApp["web-app/<br/>@janhq/web-app"]
    end
    
    subgraph "Extensions Layer"
        ExtLlama["extensions/llamacpp-extension<br/>(@janhq/llamacpp-extension)"]
        ExtAssist["extensions/assistant-extension<br/>(@janhq/assistant-extension)"]
        ExtDL["extensions/download-extension<br/>(@janhq/download-extension)"]
    end
    
    subgraph "Native Rust Layer"
        Tauri["src-tauri/<br/>(Rust Codebase)"]
        PluginLlama["tauri-plugin-llamacpp"]
        PluginHW["tauri-plugin-hardware"]
    end
    
    Root -->|"workspaces"| Core
    Root -->|"workspaces"| WebApp
    Root -->|"workspaces"| ExtLlama
    Root -->|"workspaces"| ExtAssist
    
    WebApp -->|"workspace:*"| Core
    ExtLlama -->|"workspace:*"| Core
    ExtLlama -->|"link:..."| PluginLlama
```

**Diagram: Workspace dependency architecture linking TypeScript packages to native plugins**

Sources: [web-app/package.json:25](), [core/package.json:2-3](), [extensions/llamacpp-extension/package.json:28-31]()

---

## 3. Key Directories

### `web-app/` — React Application
The primary frontend interface built with React 19, Vite, and TanStack Router [web-app/package.json:49-50,81](). It incorporates Radix UI primitives [web-app/package.json:29-43](), Tailwind CSS [web-app/package.json:49](), and the Vercel AI SDK (`ai`, `@ai-sdk/react`) for streaming chat responses [web-app/package.json:20,64]().

### `core/` — Core Abstractions (`@janhq/core`)
Provides fundamental interfaces, RxJS event buses, and base extension classes used across frontend packages [core/package.json:2-4,46](). Built using `rolldown` and `tsc` [core/package.json:25]().

### `src-tauri/` — Rust Backend
The Tauri 2.0 native backend [web-app/package.json:52](). It houses IPC command handlers, filesystem managers, window management, and native plugins (`tauri-plugin-llamacpp`, `tauri-plugin-hardware`, `tauri-plugin-rag`).

### `extensions/` — Plugin Modules
Modular packages extending Jan's capabilities, including:
- `@janhq/llamacpp-extension`: Local GGUF model execution [extensions/llamacpp-extension/package.json:2-5]()
- `@janhq/conversational-extension`: Filesystem-backed conversation state persistence [extensions/conversational-extension/package.json:2-5]()
- `@janhq/assistant-extension`: Assistant configuration and prompt management [extensions/assistant-extension/package.json:2-5]()
- `@janhq/download-extension`: Model and file download orchestration [extensions/download-extension/package.json:2-5]()

### `adk/` — Agent Development Kits
Contains Python and JavaScript Agent Development Kits (`adk/python`, `packages/adk`) enabling programmatic session control, streamed turns, and host tool execution.

### `docs/` — Documentation Infrastructure
A Nextra and Next.js-based documentation site containing user guides, API specs, and agent architecture notes.

Sources: [web-app/package.json:20-52,81](), [core/package.json:2-4,25,46](), [extensions/llamacpp-extension/package.json:2-5](), [extensions/conversational-extension/package.json:2-5](), [extensions/assistant-extension/package.json:2-5](), [extensions/download-extension/package.json:2-5]()

---

## 4. Devcontainer Configuration

Jan includes a standard `.devcontainer` configuration (`.devcontainer/devcontainer.json`, `.devcontainer/postCreateCommand.sh`) that provisions a pre-configured Linux container with Node.js, Yarn, Rust toolchains, and Tauri dependencies. This ensures a consistent development environment across host operating systems without manual dependency installation.

Sources: [.devcontainer/devcontainer.json](), [.devcontainer/postCreateCommand.sh]()

---

## 5. Development Tooling & Build System

Development workflows are orchestrated via `Makefile` scripts and package manager tasks. 

- **Frontend Development:** `yarn workspace @janhq/web-app dev` runs Vite with hot-module replacement [web-app/package.json:6-7]().
- **Extension Bundling:** Extensions use Rolldown for high-performance builds (`yarn build`) [core/package.json:25](), [extensions/assistant-extension/package.json:11]().
- **Rust Backend:** Managed via `cargo` inside `src-tauri/`.

Sources: [web-app/package.json:6-7](), [core/package.json:25](), [extensions/assistant-extension/package.json:11]()

---

## 6. Architecture to Code Entity Mapping

The following diagram bridges natural language concepts to their concrete code entities within the monorepo structure.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UI["React Frontend UI"]
        CoreBus["Core Event Bus"]
        Inference["Local LlamaCPP Inference"]
        RustBackend["Tauri IPC Backend"]
    end
    
    subgraph "Code Entity Space"
        WebAppCode["web-app/src/ (TanStack Router + Vite)"]
        CoreCode["core/src/ (RxJS ServiceHub)"]
        LlamaExt["extensions/llamacpp-extension/dist/"]
        TauriRs["src-tauri/src/main.rs & plugins/"]
    end
    
    UI --> WebAppCode
    CoreBus --> CoreCode
    Inference --> LlamaExt
    RustBackend --> TauriRs
```

**Diagram: Mapping architectural layers to codebase paths and entities**

Sources: [web-app/package.json:2-10](), [core/package.json:11-15](), [extensions/llamacpp-extension/package.json:6-8]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/autoqa-manual-trigger.yml](.github/workflows/autoqa-manual-trigger.yml)
- [.github/workflows/autoqa-template.yml](.github/workflows/autoqa-template.yml)
- [.github/workflows/rust-check.yml](.github/workflows/rust-check.yml)
- [autoqa/README.md](autoqa/README.md)
- [autoqa/main.py](autoqa/main.py)
- [autoqa/reportportal_handler.py](autoqa/reportportal_handler.py)
- [autoqa/requirements.txt](autoqa/requirements.txt)
- [autoqa/screen_recorder.py](autoqa/screen_recorder.py)
- [autoqa/scripts/README.md](autoqa/scripts/README.md)
- [autoqa/scripts/macos_cleanup.sh](autoqa/scripts/macos_cleanup.sh)
- [autoqa/scripts/macos_download.sh](autoqa/scripts/macos_download.sh)
- [autoqa/scripts/macos_install.sh](autoqa/scripts/macos_install.sh)
- [autoqa/scripts/run_tests.sh](autoqa/scripts/run_tests.sh)
- [autoqa/scripts/setup_permissions.sh](autoqa/scripts/setup_permissions.sh)
- [autoqa/scripts/ubuntu_install.sh](autoqa/scripts/ubuntu_install.sh)
- [autoqa/scripts/windows_install.ps1](autoqa/scripts/windows_install.ps1)
- [autoqa/test_runner.py](autoqa/test_runner.py)
- [autoqa/tests/new-user/1-user-start-chatting.txt](autoqa/tests/new-user/1-user-start-chatting.txt)
- [autoqa/utils.py](autoqa/utils.py)
- [e2e/README.md](e2e/README.md)
- [e2e/helpers/mock-openai.ts](e2e/helpers/mock-openai.ts)
- [e2e/helpers/navigation.ts](e2e/helpers/navigation.ts)
- [e2e/helpers/paths.ts](e2e/helpers/paths.ts)
- [e2e/isolation.ts](e2e/isolation.ts)
- [e2e/specs/chat.e2e.ts](e2e/specs/chat.e2e.ts)
- [e2e/specs/cowork-channel.e2e.ts](e2e/specs/cowork-channel.e2e.ts)
- [e2e/specs/image-limit.e2e.ts](e2e/specs/image-limit.e2e.ts)
- [e2e/specs/smoke.e2e.ts](e2e/specs/smoke.e2e.ts)
- [e2e/wdio.conf.ts](e2e/wdio.conf.ts)
- [rust-toolchain.toml](rust-toolchain.toml)
- [scripts/rust-coverage.sh](scripts/rust-coverage.sh)
- [tests/checklist.md](tests/checklist.md)
- [web-app/src/constants/threadScroll.ts](web-app/src/constants/threadScroll.ts)
- [web-app/src/hooks/__tests__/useImageAttachmentConfig.test.ts](web-app/src/hooks/__tests__/useImageAttachmentConfig.test.ts)
- [web-app/src/hooks/useImageAttachmentConfig.ts](web-app/src/hooks/useImageAttachmentConfig.ts)

</details>



This document describes the testing infrastructure, continuous integration workflows, and test execution strategies for the Jan application. The testing system ensures code quality through automated linting, unit tests, integration tests, end-to-end (e2e) tests, AI-driven test runners, and rigorous manual verification checklists across multiple desktop platforms.

---

## Testing Infrastructure Overview

Jan employs a multi-layered testing strategy combining static analysis, unit testing via Vitest and Cargo, integration tests, WebdriverIO-based end-to-end desktop tests, and AI-driven exploratory test suites (AutoQA).

| Testing Domain | Tool / Framework | Entry Point / Configuration | Purpose |
|----------------|------------------|-----------------------------|---------|
| **JS/TS Unit & Integration** | Vitest | `vitest.config.ts`, `web-app/vitest.config.ts` | Component, store, and workspace logic verification |
| **Rust Backend Unit** | Cargo Test | `src-tauri/Cargo.toml`, `.github/workflows/rust-check.yml` | Tauri command handlers, core modules, and plugin verification |
| **Rust Code Coverage** | cargo-llvm-cov | `scripts/rust-coverage.sh` | Line and branch coverage reporting (`rust-lcov.info`) |
| **Desktop E2E Specs** | WebdriverIO (`@wdio/tauri-service`) | `e2e/wdio.conf.ts`, `e2e/README.md` | Automated UI workflows against a live Tauri desktop build |
| **AI-Driven E2E** | AutoQA (Python) | `autoqa/main.py`, `autoqa/test_runner.py` | Vision/agent-based end-to-end testing with ReportPortal reporting |
| **Manual Checklist** | Markdown Checklist | `tests/checklist.md` | Pre-release validation of data migration, settings, and edge cases |

Sources: [.github/workflows/rust-check.yml:1-171](), [e2e/wdio.conf.ts:1-141](), [autoqa/README.md:1-171](), [tests/checklist.md:1-126]()

---

## 1. Unit and Backend Testing (Vitest & Cargo)

### Vitest Workspace Configuration
JavaScript and TypeScript testing spans the web application and core workspace packages using Vitest workspaces (`vitest.config.ts`). Environment settings vary by package:
- The `web-app` project executes in a `jsdom` environment utilizing setup files at `web-app/src/test/setup.ts` [web-app/vitest.config.ts:8-9]().
- Platform-specific extensions (such as `mlx-extension`) are conditionally loaded depending on target operating systems (e.g., macOS / Apple Silicon) [vitest.config.ts:17-19]().

### Rust Backend Testing & Coverage
Rust backend verification is orchestrated via `cargo test` across the Tauri workspace (`src-tauri/Cargo.toml`) [.github/workflows/rust-check.yml:119-123](). 
- **Workflows**: CI actions enforce strict feature checking (`test-tauri`, `cli`, and `e2e`) using `cargo check` and `cargo clippy` with zero-warning constraints [.github/workflows/rust-check.yml:32-50]().
- **Coverage Scripts**: Line coverage across workspace crates is generated using `cargo-llvm-cov` and bundled into `rust-lcov.info` [scripts/rust-coverage.sh:8-13]().

Sources: [.github/workflows/rust-check.yml:32-137](), [scripts/rust-coverage.sh:1-13]()

---

## 2. Desktop End-to-End Testing (`e2e/`)

Desktop end-to-end tests are written in TypeScript using [WebdriverIO](https://webdriver.io) and `@wdio/tauri-service` to drive a real desktop build of Jan [e2e/README.md:1-4]().

### Isolation and Environment Configuration
To prevent test runs from mutating local user data, `e2e/wdio.conf.ts` sets up a dedicated throwaway application profile per run [e2e/wdio.conf.ts:53-81](). 
- **Data Path Isolation**: On Windows, Jan honors `JAN_DATA_ROOT` set by the harness to redirect `core::app::paths::data_dir()`, whereas macOS and Linux rely on native environment overrides (`HOME`, `XDG_DATA_HOME`) [e2e/wdio.conf.ts:18-32]().
- **Binary Verification**: The runner verifies that the debug build (`src-tauri/target/debug/Jan-Desktop`) exists before invoking tests, failing fast if the binary is missing [e2e/wdio.conf.ts:36-51]().

### Mock OpenAI Server Integration
Rather than depending on a multi-gigabyte local model download during CI execution, chat specs target an embedded minimal OpenAI-compatible HTTP server (`e2e/helpers/mock-openai.ts`) [e2e/helpers/mock-openai.ts:9-17](). This server echoes prompts (`MOCK_REPLY_PREFIX`) and streams mock completions with deterministic timing (`chunkDelayMs`), allowing rapid validation of messaging loops, typing indicators, and stream abortion without external network dependencies [e2e/helpers/mock-openai.ts:32-115]().

Title: WebdriverIO E2E Natural Language to Code Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
    E2EDesc[""Test requirements & smoke scenarios in e2e/README.md""]
    end

    subgraph "Code Entity Space"
    WdioConf[""e2e/wdio.conf.ts (isolationEnv & appBinary)""]
    SmokeSpec[""e2e/specs/smoke.e2e.ts (Root mount & data-dir assertions)""]
    MockServer[""e2e/helpers/mock-openai.ts (createServer & MOCK_MODEL_ID)""]
    end

    E2EDesc --> WdioConf
    WdioConf --> SmokeSpec
    SmokeSpec --> MockServer
```

Sources: [e2e/README.md:1-69](), [e2e/wdio.conf.ts:1-141](), [e2e/specs/smoke.e2e.ts:1-73](), [e2e/helpers/mock-openai.ts:1-138]()

---

## 3. AI-Driven Testing (`autoqa/`)

The `autoqa` directory houses a Python-based AI-driven test runner that interacts with the live Jan application using computer vision and automation tools (via `cua-computer` and PyAutoGUI) [autoqa/README.md:1-18]().

### Test Runner Architecture
- **Execution Loop**: `autoqa/test_runner.py` manages individual test cases loaded from plain-text prompt files (e.g., `autoqa/tests/new-user/1-user-start-chatting.txt`), monitoring turn counts and ensuring runaway loops are terminated [autoqa/README.md:144-148](), [autoqa/test_runner.py:18-136]().
- **Window Management**: `autoqa/utils.py` handles cross-platform process checking (`is_jan_running()`, `force_close_jan()`) and window manipulation across Linux (`wmctrl`/`xdotool`), macOS (AppleScript), and Windows (`pygetwindow`) [autoqa/utils.py:24-190]().
- **Reporting**: Test execution is recorded as video (`autoqa/screen_recorder.py`) and optionally streamed to ReportPortal (`autoqa/reportportal_handler.py`) [autoqa/README.md:3-10]().

Title: AutoQA Natural Language to Code Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
    PromptFile[""Prompt instructions in autoqa/tests/new-user/1-user-start-chatting.txt""]
    end

    subgraph "Code Entity Space"
    TestRunner[""autoqa/test_runner.py:run_single_test_with_timeout()""]
    Utils[""autoqa/utils.py:maximize_jan_window()""]
    Recorder[""autoqa/screen_recorder.py:ScreenRecorder""]
    RPHandler[""autoqa/reportportal_handler.py:upload_test_results_to_rp()""]
    end

    PromptFile --> TestRunner
    TestRunner --> Utils
    TestRunner --> Recorder
    TestRunner --> RPHandler
```

Sources: [autoqa/README.md:1-167](), [autoqa/utils.py:1-190](), [autoqa/test_runner.py:1-161](), [autoqa/tests/new-user/1-user-start-chatting.txt:1-17]()

---

## 4. Manual Quality Assurance Checklist (`tests/checklist.md`)

Prior to official releases, maintainers execute a comprehensive human validation checklist (`tests/checklist.md`) covering areas that automated GUI tests cannot easily verify [tests/checklist.md:1-126]().

### Key Verification Areas
- **Data Migration & Upgrades**: Verifies backward compatibility of existing user data, chat threads, custom assistants, custom providers, and settings files across version upgrades [tests/checklist.md:3-30]().
- **Settings & Preferences**: Validates theme switching (Light/Dark/System), font scaling, accent swatches, internationalization namespaces, local API server proxies, and MCP server environment variables [tests/checklist.md:52-75]().
- **Model Provider Integration**: Tests downloading and importing GGUF models, tensor offloading configurations (`Tensor Buffer Type`), multimodal VLM image ingestion, and remote provider credential persistence [tests/checklist.md:78-125]().

Sources: [tests/checklist.md:1-126]()

---

## Sources
- [.github/workflows/rust-check.yml]()
- [e2e/wdio.conf.ts]()
- [e2e/README.md]()
- [autoqa/README.md]()
- [tests/checklist.md]()
- [.github/workflows/autoqa-template.yml]()
- [scripts/rust-coverage.sh]()
- [autoqa/tests/new-user/1-user-start-chatting.txt]()
- [autoqa/utils.py]()
- [autoqa/test_runner.py]()
- [e2e/helpers/mock-openai.ts]()
- [e2e/specs/smoke.e2e.ts]()

---

# Page: Extension Development

# Extension Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/signed-commits.yml](.github/workflows/signed-commits.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [core/CONTRIBUTING.md](core/CONTRIBUTING.md)
- [core/src/browser/extensions/engines/EngineManager.ts](core/src/browser/extensions/engines/EngineManager.ts)
- [core/src/browser/extensions/engines/LocalOAIEngine.ts](core/src/browser/extensions/engines/LocalOAIEngine.ts)
- [core/src/browser/extensions/engines/OAIEngine.ts](core/src/browser/extensions/engines/OAIEngine.ts)
- [core/src/browser/index.ts](core/src/browser/index.ts)
- [core/src/index.ts](core/src/index.ts)
- [core/src/types/engine/index.ts](core/src/types/engine/index.ts)
- [core/src/types/index.ts](core/src/types/index.ts)
- [core/src/types/message/messageEntity.ts](core/src/types/message/messageEntity.ts)
- [extensions/CONTRIBUTING.md](extensions/CONTRIBUTING.md)
- [extensions/assistant-extension/README.md](extensions/assistant-extension/README.md)
- [extensions/assistant-extension/rolldown.config.mjs](extensions/assistant-extension/rolldown.config.mjs)
- [src-tauri/CONTRIBUTING.md](src-tauri/CONTRIBUTING.md)
- [src-tauri/plugins/CONTRIBUTING.md](src-tauri/plugins/CONTRIBUTING.md)
- [web-app/CONTRIBUTING.md](web-app/CONTRIBUTING.md)

</details>



This document provides a comprehensive guide to creating custom extensions for Jan. It covers the extension API, base classes, lifecycle management, model registration, settings system, event systems, rolldown packaging, and distribution. Developers familiar with TypeScript and modular architecture can create extensions that add inference engines, data sources, UI integrations, or other capabilities to Jan.

---

## Extension Architecture Overview

Jan's extension system is built around a base class inheritance pattern. All extensions extend `BaseExtension` from the `@janhq/core` package (`[core/src/browser/extension.ts:32-233]()`), which provides a standardized interface for lifecycle management, settings registration, and model registration.

**Extension Class Hierarchy**

```mermaid
graph TB
    subgraph "@janhq/core Package"
        BaseExtension["BaseExtension<br/>(abstract class)"]
        ExtensionTypeEnum["ExtensionTypeEnum<br/>(enum)"]
        ModelManager["ModelManager<br/>(singleton)"]
        SettingProps["SettingComponentProps<br/>(type)"]
    end
    
    subgraph "Extension Implementations"
        AssistantExt["AssistantExtension<br/>(e.g., JanAssistantExtension)"]
        ConvExt["ConversationalExtension<br/>(e.g., JanConversationalExtension)"]
        LlamaCppExt["LlamaCppExtension<br/>(inference engine)"]
        CustomExt["YourCustomExtension<br/>extends BaseExtension"]
    end
    
    subgraph "Core Methods"
        onLoad["onLoad()<br/>initialization"]
        onUnload["onUnload()<br/>cleanup"]
        registerModels["registerModels(models)<br/>model registration"]
        registerSettings["registerSettings(settings)<br/>settings registration"]
        getSetting["getSetting(key, defaultValue)<br/>read setting"]
        updateSettings["updateSettings(props)<br/>write setting"]
    end
    
    BaseExtension --> AssistantExt
    BaseExtension --> ConvExt
    BaseExtension --> LlamaCppExt
    BaseExtension --> CustomExt
    
    BaseExtension --> onLoad
    BaseExtension --> onUnload
    BaseExtension --> registerModels
    BaseExtension --> registerSettings
    BaseExtension --> getSetting
    BaseExtension --> updateSettings
    
    registerModels --> ModelManager
    registerSettings --> SettingProps
```

Sources: `[core/src/browser/extension.ts:32-233]`, `[extensions/assistant-extension/src/index.ts:10-10]`, `[extensions/conversational-extension/src/index.ts:12-12]`

---

## BaseExtension Class

The `BaseExtension` abstract class defines the interface that all extensions must implement. It provides core functionality for settings management, model registration, and lifecycle hooks.

**Core Properties**

| Property | Type | Description |
|----------|------|-------------|
| `name` | `string` | Unique identifier for the extension. |
| `productName` | `string?` | Human-readable name displayed in UI. |
| `url` | `string` | Extension's URL or identifier. |
| `active` | `boolean` | Whether the extension is currently active. |
| `description` | `string` | Extension description. |
| `version` | `string` | Extension version. |

Sources: `[core/src/browser/extension.ts:36-67]`

**Lifecycle Methods**

Extensions must implement two primary lifecycle methods:

- `onLoad()`: Called when the extension is loaded. Initialization logic, such as directory creation, event subscriptions, or migrations, should be placed here. (`[core/src/browser/extension.ts:83]`, `[extensions/assistant-extension/src/index.ts:17-39]()`)
- `onUnload()`: Called when the extension is unloaded. Cleanup logic for the extension should be put here. (`[core/src/browser/extension.ts:89]()`)

---

## Extension Types

The `ExtensionTypeEnum` defines the recognized extension categories. Returning a specific type from the `type()` method allows the application to discover and integrate extensions into specific subsystems.

**Extension Type Definitions**

| Type | Value | Purpose |
|------|-------|---------|
| `Assistant` | `'assistant'` | AI assistant personas, instructions, and migrations. |
| `Conversational` | `'conversational'` | Thread and message persistence management. |
| `Inference` | `'inference'` | AI model inference capabilities and engine bridges. |
| `Model` | `'model'` | Model registration and management. |
| `MCP` | `'mcp'` | Model Context Protocol tool integration. |
| `RAG` | `'rag'` | Retrieval-Augmented Generation and document retrieval. |
| `VectorDB` | `'vectorDB'` | Vector database storage and search. |
| `Engine` | `'engine'` | Core execution engines. |
| `Hardware` | `'hardware'` | Hardware acceleration and monitoring. |

Sources: `[core/src/browser/extension.ts:5-17]`

---

## Extension Lifecycle & Communication

Extensions interact with the core application via a set of defined routes, events, and the event-driven event bus (`events`). Engines such as `OAIEngine` (`[core/src/browser/extensions/engines/OAIEngine.ts:14-63]()`) hook into `MessageEvent.OnMessageSent` and `InferenceEvent.OnInferenceStopped` during `onLoad()`.

**Data Flow: Extension to Core API**

```mermaid
sequenceDiagram
    participant Ext as "JanConversationalExtension"
    participant CoreAPI as "window.core.api"
    participant ServiceHub as "ServiceHub"
    participant Tauri as "Tauri Backend"

    Ext->>CoreAPI: listThreads()
    CoreAPI->>Tauri: invoke("list_threads")
    Tauri-->>CoreAPI: Array<Thread>
    CoreAPI-->>Ext: Promise<Thread[]>

    Ext->>CoreAPI: createMessage(message)
    CoreAPI->>Tauri: invoke("create_message", { message })
    Tauri-->>Ext: Promise<ThreadMessage>
```

Sources: `[extensions/conversational-extension/src/index.ts:28-91]`, `[core/src/types/api/index.ts:84-91]`

---

## Specialized Base Classes

### AssistantExtension
Used for managing AI personas. It often handles data migrations when the internal instruction format changes.
- **Example Implementation**: `JanAssistantExtension` manages default parameters (temperature, `top_k`) and runs migrations for assistant files stored in `file://assistants`.
- Sources: `[extensions/assistant-extension/src/index.ts:10-39]`

### ConversationalExtension
Used to bridge UI requests for chat data to the backend storage.
- **Methods**: `listThreads()`, `createThread()`, `createMessage()`, `deleteMessage()`, `getThreadAssistant()`.
- Sources: `[extensions/conversational-extension/src/index.ts:28-101]`

### Inference Engines (`AIEngine`, `OAIEngine`, `LocalOAIEngine`)
Inference-based extensions inherit from `AIEngine`, `OAIEngine` (`[core/src/browser/extensions/engines/OAIEngine.ts:14-63]()`), or `LocalOAIEngine` (`[core/src/browser/extensions/engines/LocalOAIEngine.ts:9-41]()`). They integrate with the `EngineManager` (`[core/src/browser/extensions/engines/EngineManager.ts:6-33]()`) to handle model initialization and inference processing.

---

## Settings System

Extensions can register configurable settings that automatically generate UI controls and persist to `localStorage`.

**Registering Settings**
Extensions call `registerSettings()` with an array of `SettingComponentProps`. The core system merges these with existing values in `localStorage` and associates them with the extension's name (`[core/src/browser/extension.ts:115-156]()`).

**UI Integration**
The `DynamicControllerSetting` component in the web-app renders the appropriate UI control based on the `controllerType` defined in the extension.

| Controller Type | Component | Supported Props |
|-----------------|-----------|-----------------|
| `input` | `InputControl` | `placeholder`, `type`, `min`, `max`, `step` |
| `checkbox` | `CheckboxControl` | `value` (boolean) |
| `dropdown` | `DropdownControl` | `options` (Array of name/value), `recommended` |
| `slider` | `SliderControl` | `min`, `max`, `step`, `warnAbove`, `warnBelow` |
| `textarea` | `TextareaControl` | `rows`, `placeholder`, `input_actions` |

Sources: `[core/src/browser/extension.ts:115-156]`

---

## File System Access

Extensions use a platform-agnostic `fs` utility from `@janhq/core` to interact with the local file system. These calls are proxied to the Tauri backend via `FileSystemRoute` and `FileManagerRoute`.

| Function | Description |
|----------|-------------|
| `fs.readFileSync` | Reads file content. |
| `fs.writeFileSync` | Writes content to a file. |
| `fs.existsSync` | Checks for file/directory existence. |
| `fs.mkdir` | Creates a new directory. |
| `fs.rm` | Removes a directory or file. |
| `fs.copyFile` | Copies a file between paths. |
| `fs.fileStat` | Retrieves metadata like file size and timestamps. |

Sources: `[core/src/browser/fs.ts:94-108]`, `[extensions/assistant-extension/src/index.ts:18-20]`

---

## Rolldown Packaging and Distribution

Extensions are organized as Yarn workspaces within the monorepo and compiled using Rolldown bundling configurations.

1. **Manifest (`package.json`)**: Must include `@janhq/core` as a dependency and declare standard entry points (`[core/package.json:11-12]()`).
2. **Bundling (`rolldown.config.mjs`)**: Extensions configure `rolldown` to bundle TypeScript code into standard ESM distributions (`[extensions/assistant-extension/rolldown.config.mjs:1-17]()`):
   ```javascript
   import { defineConfig } from 'rolldown'
   import pkgJson from './package.json' with { type: 'json' }

   export default defineConfig([
     {
       input: 'src/index.ts',
       output: {
         format: 'esm',
         file: 'dist/index.js',
       },
       platform: 'browser',
       define: {
         NODE: JSON.stringify(`${pkgJson.name}/${pkgJson.node}`),
         VERSION: JSON.stringify(pkgJson.version),
       },
     }
   ])
   ```
3. **Distribution**: Built assets are output to the `dist` folder and loaded dynamically by the runtime extension loader during application boot.

Sources: `[extensions/assistant-extension/rolldown.config.mjs:1-17]`, `[core/src/browser/extension.ts:32-233]`

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-engine-toolchain/action.yml](.github/actions/setup-engine-toolchain/action.yml)
- [.github/workflows/engine-build.yml](.github/workflows/engine-build.yml)
- [.github/workflows/jan-tauri-build-flatpak.yaml](.github/workflows/jan-tauri-build-flatpak.yaml)
- [.github/workflows/jan-tauri-build-nightly-external.yaml](.github/workflows/jan-tauri-build-nightly-external.yaml)
- [.github/workflows/jan-tauri-build-nightly.yaml](.github/workflows/jan-tauri-build-nightly.yaml)
- [.github/workflows/jan-tauri-build.yaml](.github/workflows/jan-tauri-build.yaml)
- [.github/workflows/template-tauri-build-linux-x64-external.yml](.github/workflows/template-tauri-build-linux-x64-external.yml)
- [.github/workflows/template-tauri-build-linux-x64-flatpak.yml](.github/workflows/template-tauri-build-linux-x64-flatpak.yml)
- [.github/workflows/template-tauri-build-linux-x64.yml](.github/workflows/template-tauri-build-linux-x64.yml)
- [.github/workflows/template-tauri-build-macos-external.yml](.github/workflows/template-tauri-build-macos-external.yml)
- [.github/workflows/template-tauri-build-macos.yml](.github/workflows/template-tauri-build-macos.yml)
- [.github/workflows/template-tauri-build-windows-arm64.yml](.github/workflows/template-tauri-build-windows-arm64.yml)
- [.github/workflows/template-tauri-build-windows-x64-external.yml](.github/workflows/template-tauri-build-windows-x64-external.yml)
- [.github/workflows/template-tauri-build-windows-x64.yml](.github/workflows/template-tauri-build-windows-x64.yml)
- [scripts/download-bin.mjs](scripts/download-bin.mjs)
- [src-tauri/build-utils/check-engine-toolchain.sh](src-tauri/build-utils/check-engine-toolchain.sh)
- [src-tauri/build-utils/sign-engine.sh](src-tauri/build-utils/sign-engine.sh)

</details>



This document provides an overview of Jan's automated build, test, and release pipeline powered by GitHub Actions and the Makefile-based build orchestration system. It summarizes the continuous integration workflows, multi-platform build processes, release channels, and distribution mechanisms.

For details on toolchain setup, parallelization, and caching strategies, see [Build Pipeline](#14.1). For information on release configurations and versioning, see [Release Channels](#14.2). For details on update manifests and distribution channels, see [Distribution](#14.3).

## Overview

Jan's CI/CD pipeline is built around GitHub Actions workflows that orchestrate the entire software lifecycle from code validation to artifact distribution. The system supports continuous testing across Windows, Linux, and macOS, multi-platform builds for desktop, and automated distribution to multiple channels.

### Release Pipeline Architecture

The following diagram illustrates the flow from code changes to distributed artifacts, mapping GitHub Actions workflows to the underlying build tools.

```mermaid
graph TB
    subgraph "Triggers"
        PushMain["push to main"]
        PullRequest["pull_request"]
        TagPush["push tag v*"]
        Schedule["cron: 0 20 * * 1,2,3"]
    end
    
    subgraph "GitHub Actions Workflows"
        LinterTest["jan-linter-and-test.yml"]
        GetVersion["template-get-update-version.yml"]
        TauriBuildNightly["jan-tauri-build-nightly.yaml"]
        TauriBuildTag["jan-tauri-build.yaml"]
    end
    
    subgraph "Build Logic (Makefile & CLI)"
        MakeBuild["make build"]
        YarnTauri["yarn tauri build"]
        Ctoml["ctoml (version patching)"]
        Jq["jq (config patching)"]
    end
    
    subgraph "Artifacts & Distribution"
        S3["AWS S3 (delta.jan.ai)"]
        GitHubRel["GitHub Releases"]
        LatestJson["latest.json (Update Manifest)"]
    end
    
    PushMain --> LinterTest
    PullRequest --> LinterTest
    TagPush --> TauriBuildTag
    Schedule --> TauriBuildNightly
    
    TauriBuildTag --> GetVersion
    TauriBuildNightly --> GetVersion
    
    GetVersion --> MakeBuild
    MakeBuild --> YarnTauri
    YarnTauri --> Ctoml
    YarnTauri --> Jq
    
    Jq --> LatestJson
    YarnTauri --> GitHubRel
    YarnTauri --> S3
    LatestJson --> S3
```
Sources: [.github/workflows/jan-tauri-build-nightly.yaml:1-38](), [.github/workflows/jan-tauri-build.yaml:1-6](), [.github/workflows/template-tauri-build-windows-x64.yml:98-140](), [.github/workflows/template-tauri-build-linux-x64.yml:108-146]()

---

## 14.1. Build Pipeline

The build pipeline automates the validation, linting, unit testing, and packaging of Jan across multiple target architectures. Orchestrated via GitHub Actions workflows and the root `Makefile`, the system manages complex toolchain setups for local inference engines (such as `llama.cpp` with Vulkan, CUDA, or Metal backends) alongside frontend and Tauri backend compilation.

For full technical details on toolchain setup, parallelization, caching strategies, and platform-specific compilation steps, see [Build Pipeline](#14.1).

Sources: [Makefile:120-168](), [.github/workflows/jan-linter-and-test.yml:1-125](), [.github/workflows/engine-build.yml:1-55]()

---

## 14.2. Release Channels

Jan maintains three distinct release channels—`stable`, `nightly`, and `beta`—to balance stability and release velocity. Each channel uses specific versioning schemes, release drafting automation, icon branding, and dedicated update endpoints. Version numbers and metadata are dynamically patched across configuration files during the build phase using tools like `jq` and `ctoml`.

For details on channel configurations, version numbering schemes, and branding differences, see [Release Channels](#14.2).

Sources: [.github/workflows/jan-tauri-build-nightly.yaml:4-5](), [.github/workflows/template-tauri-build-linux-x64.yml:151-170](), [.github/workflows/template-tauri-build-windows-x64.yml:80-84]()

---

## 14.3. Distribution

Compiled application artifacts are distributed through multiple channels including GitHub Releases, AWS S3 (`delta.jan.ai`), Microsoft Store, and Flathub. The distribution system compiles platform-specific installers (`.exe`, `.msi`, `.dmg`, `.deb`, `.AppImage`) and generates automated update manifests (`latest.json`) to power the built-in Tauri updater.

```mermaid
graph LR
    subgraph "Platform Outputs"
        Win["WIN_SIG / FILE_NAME"]
        Lin["APPIMAGE_SIG / APPIMAGE_FILE_NAME"]
        Mac["MAC_UNIVERSAL_SIG / TAR_NAME"]
    end
    
    subgraph "Manifest Creation"
        Template["src-tauri/latest.json.template"]
        JqProc["jq merge metadata"]
        Final["latest.json"]
    end
    
    Win --> JqProc
    Lin --> JqProc
    Mac --> JqProc
    Template --> JqProc
    JqProc --> Final
```

For details on artifact formats, publishing pipelines, and update manifests, see [Distribution](#14.3).

Sources: [.github/workflows/jan-tauri-build-nightly.yaml:130-162](), [.github/workflows/template-tauri-build-windows-x64.yml:54-62](), [.github/workflows/template-tauri-build-linux-x64.yml:50-55](), [.github/workflows/template-tauri-build-macos.yml:54-62]()

---

# Page: Build Pipeline

# Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-engine-toolchain/action.yml](.github/actions/setup-engine-toolchain/action.yml)
- [.github/workflows/engine-build.yml](.github/workflows/engine-build.yml)
- [.github/workflows/jan-tauri-build-agent-nightly.yaml](.github/workflows/jan-tauri-build-agent-nightly.yaml)
- [.github/workflows/jan-tauri-build-flatpak.yaml](.github/workflows/jan-tauri-build-flatpak.yaml)
- [.github/workflows/jan-tauri-build-nightly-external.yaml](.github/workflows/jan-tauri-build-nightly-external.yaml)
- [.github/workflows/jan-tauri-build-nightly.yaml](.github/workflows/jan-tauri-build-nightly.yaml)
- [.github/workflows/jan-tauri-build.yaml](.github/workflows/jan-tauri-build.yaml)
- [.github/workflows/template-cli-build-linux-aarch64.yml](.github/workflows/template-cli-build-linux-aarch64.yml)
- [.github/workflows/template-cli-build-linux-x64.yml](.github/workflows/template-cli-build-linux-x64.yml)
- [.github/workflows/template-cli-build-macos.yml](.github/workflows/template-cli-build-macos.yml)
- [.github/workflows/template-cli-build-windows-x64.yml](.github/workflows/template-cli-build-windows-x64.yml)
- [.github/workflows/template-tauri-build-linux-x64-external.yml](.github/workflows/template-tauri-build-linux-x64-external.yml)
- [.github/workflows/template-tauri-build-linux-x64-flatpak.yml](.github/workflows/template-tauri-build-linux-x64-flatpak.yml)
- [.github/workflows/template-tauri-build-linux-x64.yml](.github/workflows/template-tauri-build-linux-x64.yml)
- [.github/workflows/template-tauri-build-macos-external.yml](.github/workflows/template-tauri-build-macos-external.yml)
- [.github/workflows/template-tauri-build-macos.yml](.github/workflows/template-tauri-build-macos.yml)
- [.github/workflows/template-tauri-build-windows-arm64.yml](.github/workflows/template-tauri-build-windows-arm64.yml)
- [.github/workflows/template-tauri-build-windows-x64-external.yml](.github/workflows/template-tauri-build-windows-x64-external.yml)
- [.github/workflows/template-tauri-build-windows-x64.yml](.github/workflows/template-tauri-build-windows-x64.yml)
- [scripts/download-bin.mjs](scripts/download-bin.mjs)
- [src-tauri/build-utils/check-engine-toolchain.sh](src-tauri/build-utils/check-engine-toolchain.sh)
- [src-tauri/build-utils/sign-engine.sh](src-tauri/build-utils/sign-engine.sh)
- [src-tauri/jan-cli/.cargo/config.toml](src-tauri/jan-cli/.cargo/config.toml)

</details>



## Purpose and Scope

This document details Jan's automated build pipeline, which compiles, tests, and packages the application for Windows, Linux, and macOS. The pipeline utilizes **GitHub Actions** for continuous integration and a **Makefile**-based orchestration system for local and remote build consistency. It handles complex tasks such as multi-platform parallelization, engine variant cross-compilation (e.g., Vulkan, CUDA, Metal), code signing, notarization, and automated versioning for different release channels (Stable, Nightly, Beta).

## Build System Architecture

Jan's build pipeline is structured into reusable workflow templates that coordinate the transition from source code to distributable binaries.

Title: Build Pipeline Data Flow
```mermaid
graph TB
    subgraph "Trigger Sources"
        PushTag["Push Tag (v*.*.*)<br/>jan-tauri-build.yaml"]
        Schedule["Cron Schedule<br/>jan-tauri-build-nightly.yaml"]
        Manual["Workflow Dispatch<br/>jan-tauri-build-nightly.yaml"]
        PullRequest["Pull Request<br/>jan-linter-and-test.yml"]
    end
    
    subgraph "Version Management"
        GetVersion["template-get-update-version.yml<br/>Calculates Version String"]
    end
    
    subgraph "Parallel Platform Builds"
        WindowsBuild["template-tauri-build-windows-x64.yml"]
        LinuxBuild["template-tauri-build-linux-x64.yml"]
        MacOSBuild["template-tauri-build-macos.yml"]
    end
    
    subgraph "Engine Toolchain"
        SetupEngine["setup-engine-toolchain<br/>action.yml"]
        EngineBuild["engine-build.yml<br/>jan-llama-worker"]
    end
    
    subgraph "Build Orchestration"
        Makefile["Makefile<br/>install-and-build target"]
    end
    
    subgraph "Build Steps"
        YarnInstall["yarn install"]
        BuildPluginAPI["yarn build:tauri:plugin:api"]
        BuildCore["yarn build:core"]
        BuildExtensions["yarn build:extensions"]
        TauriBuild["Tauri Build<br/>(Rust + Frontend)"]
    end
    
    subgraph "Outputs"
        WindowsArtifacts["NSIS .exe, MSI"]
        LinuxArtifacts[".deb, .AppImage"]
        MacOSArtifacts[".dmg, .app.tar.gz"]
        UpdateJSON["latest.json<br/>Update Manifest"]
    end
    
    PushTag --> GetVersion
    Schedule --> GetVersion
    Manual --> GetVersion
    PullRequest --> WindowsBuild
    PullRequest --> LinuxBuild
    PullRequest --> MacOSBuild
    
    GetVersion --> WindowsBuild
    GetVersion --> LinuxBuild
    GetVersion --> MacOSBuild
    
    WindowsBuild --> SetupEngine
    LinuxBuild --> SetupEngine
    MacOSBuild --> EngineBuild
    
    SetupEngine --> Makefile
    EngineBuild --> Makefile
    
    WindowsBuild --> Makefile
    LinuxBuild --> Makefile
    MacOSBuild --> Makefile
    
    Makefile --> YarnInstall
    YarnInstall --> BuildPluginAPI
    BuildPluginAPI --> BuildCore
    BuildCore --> BuildExtensions
    BuildExtensions --> TauriBuild
    
    TauriBuild --> WindowsArtifacts
    TauriBuild --> LinuxArtifacts
    TauriBuild --> MacOSArtifacts
    
    WindowsArtifacts --> UpdateJSON
    LinuxArtifacts --> UpdateJSON
    MacOSArtifacts --> UpdateJSON
```
**Sources:** [.github/workflows/jan-tauri-build-nightly.yaml:1-38](), [.github/workflows/engine-build.yml:1-33](), [.github/actions/setup-engine-toolchain/action.yml:1-30]()

## Makefile and Orchestration

The `Makefile` serves as the primary entry point for build commands, ensuring that local development environments and CI runners use the same build logic. It handles platform detection and sets up environment-specific variables.

### Key Build Targets

| Target | Description | Code Reference |
| :--- | :--- | :--- |
| `install-and-build` | Installs dependencies and builds the core library and extensions. | [Makefile:27-37]() |
| `dev` | Full development setup including binary downloads and server builds. | [Makefile:66-71]() |
| `test` | Runs linters, downloads binaries, and executes Cargo/Vitest suites. | [Makefile:123-135]() |
| `test-ci` | CI-optimized test suite using `stub-resources` to skip heavy binary builds. | [Makefile:166-167]() |
| `build-cli` | Builds the `jan-cli` binary for multiple architectures. | [Makefile:204-217]() |

### Component Compilation Order
The `install-and-build` target enforces a specific sequence to resolve internal dependencies:
1.  **System Permissions**: Sets executable flags for build utilities on Linux [Makefile:30-32]().
2.  **Dependency Resolution**: Runs `yarn install` [Makefile:33]().
3.  **Plugin API**: Builds Tauri plugin TypeScript interfaces via `yarn build:tauri:plugin:api` [Makefile:34]().
4.  **Core Library**: Compiles and packs `@janhq/core` [Makefile:35]().
5.  **Extensions**: Compiles the extension ecosystem via `yarn build:extensions` [Makefile:36]().

**Sources:** [Makefile:27-37](), [Makefile:123-167]()

## GitHub Actions Workflows

The CI/CD pipeline is modularized into reusable templates to maintain consistency across platforms. Engine workers (`jan-llama-worker`) are compiled via `.github/workflows/engine-build.yml` [.github/workflows/engine-build.yml:1-43]() and provisioned via `.github/actions/setup-engine-toolchain/action.yml` [.github/actions/setup-engine-toolchain/action.yml:1-35]().

### Platform Build Pipelines

#### Windows (x64 and ARM64)
- **Windows x64**: Executed via `.github/workflows/template-tauri-build-windows-x64.yml` [.github/workflows/template-tauri-build-windows-x64.yml:1-45](). Uses `windows-2025` runners and supports Vulkan and CUDA (`cuda13-vulkan`) engine variants.
- **Windows ARM64**: Executed via `.github/workflows/template-tauri-build-windows-arm64.yml` on `windows-11-arm` runners with a 180-minute timeout [.github/workflows/template-tauri-build-windows-arm64.yml:138-142](). It resolves the MSVC ARM64 toolset dynamically using `vswhere.exe` [.github/workflows/template-tauri-build-windows-arm64.yml:172-185]().
- **Metadata and Bundling**: Uses `ctoml` and `jq` to synchronize versions across `tauri.conf.json`, `Cargo.toml`, and `package.json` [.github/workflows/template-tauri-build-windows-x64.yml:138-159]().

**Sources:** [.github/workflows/template-tauri-build-windows-x64.yml:1-176](), [.github/workflows/template-tauri-build-windows-arm64.yml:1-185]()

#### Linux (x64)
Produced via `.github/workflows/template-tauri-build-linux-x64.yml` on `ubuntu-22.04` runners [.github/workflows/template-tauri-build-linux-x64.yml:1-77]().
-   **Environment Prep**: Frees disk space by removing unused caches to accommodate heavy Rust compilation [.github/workflows/template-tauri-build-linux-x64.yml:92-103]().
-   **Dependencies**: Installs `libwebkit2gtk-4.1-dev`, `libappindicator3-dev`, and other system libraries required for Tauri [.github/workflows/template-tauri-build-linux-x64.yml:124-128]().
-   **Engine Integration**: Sets up the llama.cpp engine toolchain via `setup-engine-toolchain` for variants like `vulkan` or `cuda13-vulkan` [.github/workflows/template-tauri-build-linux-x64.yml:133-137]().

**Sources:** [.github/workflows/template-tauri-build-linux-x64.yml:1-137]()

#### macOS (Universal)
The macOS build process handles Apple Silicon (`aarch64`) and Intel (`x86_64`) targets, combining them into a universal binary.
-   **Universal Targets**: CI runners install both `x86_64-apple-darwin` and `aarch64-apple-darwin` Rust targets for CLI and backend compilation [.github/workflows/template-cli-build-macos.yml:62-67]().
-   **Code Signing and Notarization**: Imports code-signing identities via `.github/workflows/template-tauri-build-macos.yml` and submits binaries to Apple's notarization service using `notarytool` [.github/workflows/template-cli-build-macos.yml:139-152]().

**Sources:** [.github/workflows/template-tauri-build-macos.yml:1-171](), [.github/workflows/template-cli-build-macos.yml:50-156]()

## Headless CLI Build Pipelines

Jan also compiles standalone headless CLI binaries (`jan-cli`) for automation and agent environments.

Title: CLI Build and Security Assertion Flow
```mermaid
graph TB
    subgraph "Trigger"
        CLITrigger["workflow_call<br/>cli-build-linux-x64.yml"]
    end
    
    subgraph "Compilation Steps"
        Checkout["Checkout Code"]
        InstallRust["Install Stable Rust"]
        CargoBuild["cargo build --no-default-features --features cli --release"]
    end
    
    subgraph "Security and Static Analysis"
        AssertDeps["Assert no GUI/D-Bus crates<br/>(no tauri, gtk, dbus, webkit2gtk)"]
        AssertLibs["Assert no unexpected shared libraries<br/>(readelf -d / needed.txt vs allowed.txt)"]
    end
    
    subgraph "Packaging & Distribution"
        Strip["strip target/release/jan"]
        Tarball["Package tarball<br/>jan-agent-linux-x86_64.tar.gz"]
        UploadS3["Upload to AWS S3 Bucket"]
    end
    
    CLITrigger --> Checkout
    Checkout --> InstallRust
    InstallRust --> CargoBuild
    CargoBuild --> AssertDeps
    AssertDeps --> AssertLibs
    AssertLibs --> Strip
    Strip --> Tarball
    Tarball --> UploadS0["Uploads"]
    Tarball --> UploadS3
```
**Sources:** [.github/workflows/template-cli-build-linux-x64.yml:1-156]()

-   **Dependency Assertions**: The Linux CLI build script explicitly checks that no GUI, Tauri, or D-Bus crates enter the dependency graph using `cargo tree` [.github/workflows/template-cli-build-linux-x64.yml:92-102]().
-   **Shared Library Validation**: Uses `readelf -d` to verify that the compiled binary links only against an explicitly allowed set of system libraries (`ld-linux`, `libc`, `libcrypto`, `libgcc_s`, `libm`, `libssl`) to ensure head-less execution safety [.github/workflows/template-cli-build-linux-x64.yml:118-135]().

**Sources:** [.github/workflows/template-cli-build-linux-x64.yml:1-156]()

## Optimization and Caching Strategies

To maintain fast build times across a large monorepo, Jan employs several strategies:

1.  **Parallel Execution**: Platform builds (Windows, Linux, macOS) run concurrently in release workflows [.github/workflows/jan-tauri-build-nightly.yaml:79-118]().
2.  **Cargo Caching**: Uses `Swatinem/rust-cache@v2` to cache target directories across Cargo builds [.github/workflows/template-cli-build-linux-x64.yml:77-78]().
3.  **Resource Stubbing**: CI tests use `stub-resources` to avoid redundant compilation of heavy external binaries [Makefile:153-167]().
4.  **Selective Build Triggers**: Workflows use `paths` filters to skip builds and tests when only documentation or non-functional files are modified [.github/workflows/jan-tauri-build-nightly.yaml:19-39]().
5.  **Concurrency Control**: Uses `cancel-in-progress: true` to terminate stale CI runs when new commits target the same branch [.github/workflows/jan-tauri-build-nightly.yaml:41-44]().

**Sources:** [.github/workflows/jan-tauri-build-nightly.yaml:1-44](), [.github/workflows/template-cli-build-linux-x64.yml:77-78](), [Makefile:153-167]()

---

# Page: Release Channels

# Release Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-engine-toolchain/action.yml](.github/actions/setup-engine-toolchain/action.yml)
- [.github/release-drafter.yml](.github/release-drafter.yml)
- [.github/workflows/auto-assign-author.yml](.github/workflows/auto-assign-author.yml)
- [.github/workflows/auto-assign-milestone.yml](.github/workflows/auto-assign-milestone.yml)
- [.github/workflows/auto-label-conventional-commits.yaml](.github/workflows/auto-label-conventional-commits.yaml)
- [.github/workflows/autoqa-migration.yml](.github/workflows/autoqa-migration.yml)
- [.github/workflows/autoqa-reliability.yml](.github/workflows/autoqa-reliability.yml)
- [.github/workflows/engine-build.yml](.github/workflows/engine-build.yml)
- [.github/workflows/issues.yaml](.github/workflows/issues.yaml)
- [.github/workflows/jan-tauri-build-flatpak.yaml](.github/workflows/jan-tauri-build-flatpak.yaml)
- [.github/workflows/jan-tauri-build-nightly-external.yaml](.github/workflows/jan-tauri-build-nightly-external.yaml)
- [.github/workflows/jan-tauri-build-nightly.yaml](.github/workflows/jan-tauri-build-nightly.yaml)
- [.github/workflows/jan-tauri-build.yaml](.github/workflows/jan-tauri-build.yaml)
- [.github/workflows/template-tauri-build-linux-x64-external.yml](.github/workflows/template-tauri-build-linux-x64-external.yml)
- [.github/workflows/template-tauri-build-linux-x64-flatpak.yml](.github/workflows/template-tauri-build-linux-x64-flatpak.yml)
- [.github/workflows/template-tauri-build-linux-x64.yml](.github/workflows/template-tauri-build-linux-x64.yml)
- [.github/workflows/template-tauri-build-macos-external.yml](.github/workflows/template-tauri-build-macos-external.yml)
- [.github/workflows/template-tauri-build-macos.yml](.github/workflows/template-tauri-build-macos.yml)
- [.github/workflows/template-tauri-build-windows-arm64.yml](.github/workflows/template-tauri-build-windows-arm64.yml)
- [.github/workflows/template-tauri-build-windows-x64-external.yml](.github/workflows/template-tauri-build-windows-x64-external.yml)
- [.github/workflows/template-tauri-build-windows-x64.yml](.github/workflows/template-tauri-build-windows-x64.yml)
- [scripts/download-bin.mjs](scripts/download-bin.mjs)
- [src-tauri/build-utils/check-engine-toolchain.sh](src-tauri/build-utils/check-engine-toolchain.sh)
- [src-tauri/build-utils/sign-engine.sh](src-tauri/build-utils/sign-engine.sh)

</details>



## Purpose and Scope
This page explains Jan's multi-channel release architecture, which balances development velocity and user stability across **Stable**, **Nightly**, and **Beta** channels. It covers configuration overrides, versioning logic (including Windows NSIS constraints), automated labeling, updater endpoints, and channel-specific branding mechanisms implemented in the CI/CD workflows.

Sources: [.github/workflows/template-tauri-build-windows-x64.yml:26-30](), [.github/workflows/jan-tauri-build-nightly.yaml:1-6]()

---

## 1. Overview of Release Channels

Jan utilizes three distinct release channels distinguished by their build triggers, versioning strategies, branding assets, and distribution targets.

| Channel | Trigger Mechanism | Versioning Scheme | Branding Identity | Primary Distribution Target |
| :--- | :--- | :--- | :--- | :--- |
| **Stable** | Git Tag (`vX.Y.Z`) | Semantic (`X.Y.Z`) | `Jan` | GitHub Releases, MS Store, Flathub |
| **Nightly** | Scheduled Cron / Main Push | `X.Y.Z-BuildNum` | `Jan-nightly` | AWS S3 (`delta.jan.ai`) |
| **Beta** | Manual Workflow Dispatch | `X.Y.Z-rcX-beta` | `Jan-beta` | AWS S3 (`delta.jan.ai`) |

### System Data Flow: From Code to Channel Artifacts

The following diagram bridges the natural language description of release channels to specific CI/CD code entities and scripts responsible for producing channel-specific artifacts.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        [TriggerEvent]
        [ChannelSelection]
    end

    subgraph "CodeEntitySpace"
        [WorkflowDispatcher] -->|"invokes template"| [TemplateTauriBuildWindows]
        [TemplateTauriBuildWindows] -->|"parses version"| [GenerateBuildVersionFunction]
        [WorkflowDispatcher] -->|"patches config"| [RenameTauriAppScript]
        [RenameTauriAppScript] -->|"runs"| [TauriConfJson]
        [TemplateTauriBuildWindows] -->|"copies asset"| [IconSwapRoutine]
    end

    subgraph "OutputArtifactSpace"
        [TauriConfJson] --> [StableArtifacts]
        [TauriConfJson] --> [NightlyArtifacts]
        [TauriConfJson] --> [BetaArtifacts]
    end

    [TriggerEvent] --> [WorkflowDispatcher]
    [ChannelSelection] --> [WorkflowDispatcher]
    [GenerateBuildVersionFunction] --> [TauriConfJson]
    [IconSwapRoutine] --> [TauriConfJson]
```

Sources: [.github/workflows/template-tauri-build-windows-x64.yml:26-30](), [.github/workflows/jan-tauri-build-nightly.yaml:1-10](), [.github/workflows/template-tauri-build-macos.yml:157-166]()

---

## 2. Versioning Schemes and Build Generation

Jan manages dynamic version injection during pipeline execution. While source manifests hold placeholder values, CI templates overwrite them using `jq`, `ctoml`, and shell utilities.

### Windows NSIS Version Normalization
Windows MSI and NSIS installers enforce strict version constraints (`Major.Minor.Patch.Build` with numeric build components). Non-numeric prerelease strings (e.g., `0.8.5-rc1-beta`) cannot be expressed natively in MSI fields and require custom parsing.

The `generate_build_version` function handles this conversion [.github/workflows/template-tauri-build-windows-x64-external.yml:101-126]():

```mermaid
classDiagram
    class BuildVersionGenerator {
        +string new_version
        +string base_version
        +string new_build_version
        +generate_build_version(version_string)
    }
    class VersionTransformationTable {
        +Input: 0.5.6 -> Output: 0.5.6.0
        +Input: 0.5.6-rc2-beta -> Output: 0.5.6.2
        +Input: 0.5.6-1213 -> Output: 0.5.6.1213
    }

    BuildVersionGenerator ..> VersionTransformationTable : "computes numeric build identifiers"
```

Sources: [.github/workflows/template-tauri-build-windows-x64.yml:167-174](), [.github/workflows/template-tauri-build-windows-x64-external.yml:101-126]()

---

## 3. Channel Configuration and Branding Overrides

When a non-stable channel (`nightly` or `beta`) is targeted, the build pipeline executes specialized modification scripts to ensure side-by-side installation capability.

### Icon Swapping
Before compiling the desktop package, channel-specific application icons are copied over the default icon asset [.github/workflows/template-tauri-build-windows-x64.yml:127-132]():
- Command: `cp .github/scripts/icon-${{ inputs.channel }}.png src-tauri/icons/icon.png`

### Metadata Patching
Build templates utilize `jq` to rewrite `src-tauri/tauri.conf.json` and `ctoml` to modify `Cargo.toml` [.github/workflows/template-tauri-build-macos.yml:157-171]():
1. **Product Name:** Updated to `Jan-${{ inputs.channel }}` [.github/workflows/template-tauri-build-macos.yml:171]()
2. **Updater Endpoints:** Configured dynamically based on the active release channel [.github/workflows/template-tauri-build-macos.yml:159-162]()
3. **Workspace Names:** Adjusted via `.github/scripts/rename-workspace.sh` [.github/workflows/template-tauri-build-macos-external.yml:110-111]()

Sources: [.github/workflows/template-tauri-build-windows-x64.yml:127-132](), [.github/workflows/template-tauri-build-macos.yml:157-171](), [.github/workflows/template-tauri-build-macos-external.yml:106-112]()

---

## 4. Updater Channel Mapping

The Tauri auto-updater module fetches JSON manifests from channel-specific URLs to verify and download updates.

- **Nightly Endpoint:** `https://apps-nightly.jan.ai/update-check` and `https://delta.jan.ai/nightly/latest.json` [.github/workflows/template-tauri-build-macos.yml:159-160]()
- **Beta Endpoint:** `https://delta.jan.ai/beta/latest.json` [.github/workflows/template-tauri-build-macos.yml:161]()

Sources: [.github/workflows/template-tauri-build-macos.yml:157-163]()

---

## 5. Distribution Summary

Artifacts produced across release channels are routed to distinct publishing targets:

| Channel | Platform | Artifact Formats | Destination |
| :--- | :--- | :--- | :--- |
| **Stable** | Windows / macOS / Linux | `.exe`, `.msi`, `.dmg`, `.app.tar.gz`, `.deb`, `.AppImage` | GitHub Releases |
| **Nightly** | Windows / macOS / Linux | Channel-prefixed binaries (`Jan-nightly`) | AWS S3 (`delta.jan.ai`) |
| **Flatpak** | Linux | `.flatpak` | Flathub / Local Artifacts |

Sources: [.github/workflows/jan-tauri-build-nightly.yaml:79-130](), [.github/workflows/template-tauri-build-linux-x64-flatpak.yml:1-25]()

---

# Page: Distribution

# Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/clean-cloudflare-page-preview-url-and-r2.yml](.github/workflows/clean-cloudflare-page-preview-url-and-r2.yml)
- [.github/workflows/manual-release-dependency-tarballs.yml](.github/workflows/manual-release-dependency-tarballs.yml)
- [.github/workflows/publish-npm-core.yml](.github/workflows/publish-npm-core.yml)
- [.github/workflows/template-cli-build-windows-arm64.yml](.github/workflows/template-cli-build-windows-arm64.yml)
- [.github/workflows/template-get-update-version.yml](.github/workflows/template-get-update-version.yml)
- [.github/workflows/template-noti-discord-and-update-url-readme.yml](.github/workflows/template-noti-discord-and-update-url-readme.yml)
- [build-tui.sh](build-tui.sh)
- [docs/README.md](docs/README.md)
- [docs/src/pages/docs/agent/adk-nightly.mdx](docs/src/pages/docs/agent/adk-nightly.mdx)
- [docs/src/pages/docs/agent/files.mdx](docs/src/pages/docs/agent/files.mdx)
- [docs/src/pages/docs/agent/index.mdx](docs/src/pages/docs/agent/index.mdx)
- [docs/src/pages/docs/agent/quickstart.mdx](docs/src/pages/docs/agent/quickstart.mdx)
- [docs/src/pages/docs/agent/run-modes.mdx](docs/src/pages/docs/agent/run-modes.mdx)
- [flatpak/ai.jan.Jan.desktop](flatpak/ai.jan.Jan.desktop)
- [flatpak/ai.jan.Jan.metainfo.xml](flatpak/ai.jan.Jan.metainfo.xml)
- [flatpak/ai.jan.Jan.yml](flatpak/ai.jan.Jan.yml)
- [flatpak/flathub.json](flatpak/flathub.json)
- [scripts/install-jan-agent.ps1](scripts/install-jan-agent.ps1)
- [scripts/install-jan-agent.sh](scripts/install-jan-agent.sh)
- [src-tauri/src/core/agent/request_headers.rs](src-tauri/src/core/agent/request_headers.rs)
- [src-tauri/src/core/cli/telemetry.rs](src-tauri/src/core/cli/telemetry.rs)
- [src-tauri/src/core/cli/updater.rs](src-tauri/src/core/cli/updater.rs)

</details>



This document describes how Jan application binaries, CLI tools, and core packages are distributed to end users through multiple channels, including artifact formats, AWS S3 and GitHub Release distribution infrastructure, Microsoft Store, Flathub, npm packaging for core/ADK components, shell installation scripts, and update manifests.

For information about the build pipeline that produces these artifacts, see [Build Pipeline](#14.1). For information about how release channels are configured, see [Release Channels](#14.2).

## Distribution Architecture

Jan uses a multi-channel distribution strategy to serve different user needs, utilizing GitHub for stable releases, AWS S3 for nightly and beta development builds, npm for library modules, and platform app stores for packaged delivery.

Title: Jan Distribution Flow Bridging to Code and Service Entities
```mermaid
graph TB
    subgraph "Code Entity Space"
        UpdaterRs["src-tauri/src/core/cli/updater.rs<br/>fetch_manifest()"]
        InstallSh["scripts/install-jan-agent.sh<br/>install_published()"]
        InstallPs["scripts/install-jan-agent.ps1<br/>Install-Binary"]
        PublishYaml[".github/workflows/publish-npm-core.yml<br/>yarn publish"]
    end

    subgraph "Build Outputs & Repositories"
        WindowsArtifacts["Windows Artifacts<br/>jan.exe (NSIS)<br/>jan-cli.exe"]
        MacOSArtifacts["macOS Artifacts<br/>jan.dmg<br/>mlx-server<br/>jan-cli"]
        LinuxArtifacts["Linux Artifacts<br/>jan.deb<br/>jan.AppImage"]
        FlatpakArtifact["Flatpak<br/>ai.jan.Jan"]
        CoreNpm["core Package<br/>@janhq/core"]
    end
    
    subgraph "Distribution Channels"
        GitHubReleases["GitHub Releases<br/>Stable Channel"]
        S3Nightly["AWS S3<br/>delta.jan.ai/nightly"]
        S3Beta["AWS S3<br/>delta.jan.ai/beta"]
        MSStore["Microsoft Store<br/>xpdcnfn5cpzlqb"]
        Flathub["Flathub<br/>ai.jan.Jan"]
        NpmRegistry["npmjs.org<br/>Registry"]
    end
    
    subgraph "User Access Points"
        DirectDownload["Direct Downloads<br/>app.jan.ai/download/latest"]
        StoreInstall["Store Installation<br/>Microsoft Store<br/>Flathub"]
        ManualDownload["Manual Download<br/>GitHub Releases"]
        ShellInstall["Shell Installers<br/>curl / irm"]
    end
    
    WindowsArtifacts -->|Stable| GitHubReleases
    WindowsArtifacts -->|Nightly/Beta| S3Nightly
    WindowsArtifacts --> MSStore
    
    MacOSArtifacts -->|Stable| GitHubReleases
    MacOSArtifacts -->|Nightly/Beta| S3Nightly
    
    LinuxArtifacts -->|Stable| GitHubReleases
    LinuxArtifacts -->|Nightly/Beta| S3Nightly
    
    FlatpakArtifact --> Flathub
    CoreNpm --> NpmRegistry
    
    GitHubReleases --> DirectDownload
    S3Nightly --> DirectDownload
    S3Nightly --> ShellInstall
    
    MSStore --> StoreInstall
    Flathub --> StoreInstall
    
    GitHubReleases --> ManualDownload
    
    InstallSh -.->|Calls| S3Nightly
    InstallPs -.->|Calls| S3Nightly
    UpdaterRs -.->|Fetches Manifest| S3Nightly
    PublishYaml -.->|Uploads| NpmRegistry
```

Sources: [.github/workflows/jan-tauri-build-nightly.yaml:133-140](), [.github/workflows/publish-npm-core.yml:40-50](), [src-tauri/src/core/cli/updater.rs:142-165](), [scripts/install-jan-agent.sh:151-165]()

## Distribution Channels

### GitHub Releases

GitHub Releases serve as the primary distribution channel for **stable releases** identified by version tags (e.g., `v0.8.3`).

**Characteristics:**
- Triggered by pushing a Git tag matching `v*` pattern.
- Contains all platform artifacts (Windows, macOS, Linux).
- Includes release notes and metadata for the updater system [flatpak/ai.jan.Jan.metainfo.xml:106-111]().
- Artifacts include signed installers and update manifests (`latest.json`) [.github/workflows/jan-tauri-build-nightly.yaml:130-162]().

Sources: [flatpak/ai.jan.Jan.metainfo.xml:106-111](), [.github/workflows/jan-tauri-build-nightly.yaml:130-162]()

### AWS S3 (Nightly and Beta)

AWS S3 buckets host **nightly** and **beta** builds at `delta.jan.ai`, providing pre-release versions for testing and command-line agent installation scripts.

**Channel Configuration:**
- **Nightly**: Automated builds from `main` branch triggered by a cron schedule or manual dispatch [.github/workflows/jan-tauri-build-nightly.yaml:4-8]().
- **Update Endpoints**: For non-stable builds, updater endpoints are dynamically set to `https://delta.jan.ai/${channel}/latest.json` [.github/workflows/template-tauri-build-linux-x64.yml:153-157]().
- **Agent Distribution**: Used by `install-jan-agent.sh` and `install-jan-agent.ps1` to download standalone CLI builds from `https://delta.jan.ai/$CHANNEL/` [scripts/install-jan-agent.sh:153-160](), [scripts/install-jan-agent.ps1:4-5]().

**Artifact Naming Convention:**
```
Jan-{channel}_{version}_{arch}.{ext}

Examples:
- Jan-nightly_0.8.3.1234_x64-setup.exe
- Jan-nightly_0.8.3.1234.app.tar.gz
```

Sources: [.github/workflows/jan-tauri-build-nightly.yaml:4-8](), [scripts/install-jan-agent.sh:153-160](), [scripts/install-jan-agent.ps1:4-5]()

### Microsoft Store

Jan packages desktop builds for the Microsoft Store (App ID `xpdcnfn5cpzlqb`), integrating Windows app packaging standards with MSIX/AppX bundles generated during CI release pipelines.

Sources: [.github/workflows/jan-tauri-build-nightly.yaml:130-140]()

### Flathub

Flathub distributes Jan as a Flatpak for cross-distribution Linux compatibility.

**Application ID:** `ai.jan.Jan` [flatpak/ai.jan.Jan.yml:1]()

**Key Features:**
- **Runtime**: Built on `org.gnome.Platform` version `51` [flatpak/ai.jan.Jan.yml:2-3]().
- **GPU Access**: Includes full device access permissions (`--device=dri`) for NVIDIA CUDA and Vulkan compute, loading runtime libraries from host-matched extensions [flatpak/ai.jan.Jan.yml:12-15]().
- **Sandboxing**: Restricts access to wayland, x11, and network while sharing IPC [flatpak/ai.jan.Jan.yml:9-18]().
- **Bundled Dependencies**: Staged with specific SDK extensions (`rust-stable`, `node22`) and pre-downloaded cargo caches and yarn releases [flatpak/ai.jan.Jan.yml:5-8]().

Sources: [flatpak/ai.jan.Jan.yml:1-18](), [flatpak/ai.jan.Jan.yml:82-149]()

### npm (Core and ADK Packages)

Jan publishes core packages and Agent Development Kits (ADK) to the public npm registry.

- **Package Publication**: Triggered via GitHub Actions workflows on tags matching `v[0-9]+.[0-9]+.[0-9]+-core` [.github/workflows/publish-npm-core.yml:4-5]().
- **Version Synchronisation**: Automatically extracts semantic versions from git tags, patches `core/package.json` using `jq`, builds the package via Yarn workspace instructions (`yarn build`), and publishes with public access [.github/workflows/publish-npm-core.yml:24-50]().

Sources: [.github/workflows/publish-npm-core.yml:1-50]()

## Artifact Formats and Packaging

### Windows Artifacts

**Build Process:**
- Version numbers are injected into `tauri.conf.json`, `package.json`, and `Cargo.toml` [.github/workflows/template-tauri-build-windows-x64.yml:103-139]().
- **NSIS Template**: Uses a custom template to manage Windows installation specifics [.github/workflows/template-tauri-build-windows-x64.yml:168-169]().
- **Code Signing**: Executes `sign.ps1` via PowerShell to sign generated binaries [.github/workflows/template-tauri-build-windows-x64.yml:112]().

Sources: [.github/workflows/template-tauri-build-windows-x64.yml:103-139](), [.github/workflows/template-tauri-build-windows-x64.yml:112]()

### macOS Artifacts

**Universal Binary:**
Jan supports both Intel and Apple Silicon through a universal binary strategy.
- **Xcode Integration**: Uses Xcode version `26.2` for builds [.github/workflows/template-tauri-build-macos.yml:98]().
- **Update Manifest**: Generates a signature for the universal `.app.tar.gz` used by both `darwin-aarch64` and `darwin-x86_64` targets [.github/workflows/jan-tauri-build-nightly.yaml:148-161]().

Sources: [.github/workflows/template-tauri-build-macos.yml:98](), [.github/workflows/jan-tauri-build-nightly.yaml:148-161]()

### Linux Artifacts

**Debian Package (.deb) & AppImage:**
- Provided as portable formats and standard system packages.
- The Flatpak build process fetches `.deb` or source tarballs to populate the `/app` execution tree [flatpak/ai.jan.Jan.yml:82-149]().

Sources: [flatpak/ai.jan.Jan.yml:82-149]()

## Install Scripts and CLI Distribution

Jan provides automated shell and PowerShell install scripts to download and set up the standalone `jan` agent CLI (`scripts/install-jan-agent.sh` and `scripts/install-jan-agent.ps1`).

Title: CLI Install Script Execution Flow
```mermaid
graph TD
    UserCmd["User Runs Installer<br/>curl | bash OR irm | iex"] --> DetectPlatform["Detect OS & Arch<br/>detect_platform() / $PlatformKeys"]
    DetectPlatform --> FetchManifest["Fetch Manifest<br/>delta.jan.ai/$CHANNEL/manifest.json"]
    FetchManifest --> VerifySha["Verify SHA256 Checksum<br/>sha256_of()"]
    VerifySha --> ExtractBinary["Extract Archive<br/>tar / unzip"]
    ExtractBinary --> InstallBin["Install Binary<br/>install_binary() / Install-Binary"]
    InstallBin --> PathCheck["Check / Add to PATH<br/>-AddToPath / profile note"]
```

Sources: [scripts/install-jan-agent.sh:53-137](), [scripts/install-jan-agent.ps1:35-151]()

### Implementation Details

- **Platform Detection**: `install-jan-agent.sh` detects OS (`Linux`, `Darwin`, `MINGW*`) and CPU architecture (`x86_64`, `aarch64`) to select correct archive slugs [scripts/install-jan-agent.sh:53-86](). `install-jan-agent.ps1` handles Windows architecture emulation checks (`PROCESSOR_ARCHITEW6432`) [scripts/install-jan-agent.ps1:36-44]().
- **Manifest Resolution**: The scripts query `https://delta.jan.ai/$CHANNEL/manifest.json` to resolve the latest version and platform-specific download URLs and expected SHA256 hashes [scripts/install-jan-agent.sh:157-165]().
- **Fallback / Source Builds**: Both scripts support `--source` flags (`build_from_source()` in Bash) to compile locally via Cargo when working within a local repository checkout [scripts/install-jan-agent.sh:139-149]().
- **TUI Local Build Utility**: `build-tui.sh` provides a local helper script to build debug or release variants of the Jan Agent CLI and install them directly to `~/.local/bin/jan` [build-tui.sh:25-51]().

Sources: [scripts/install-jan-agent.sh:53-165](), [scripts/install-jan-agent.ps1:36-44](), [build-tui.sh:25-51]()

## Update Manifests and Client Updater Logic

Update manifests (`latest.json`) map platform identifiers to signed download URLs and checksums.

Title: Updater Logic & Manifest Data Flow Bridging Code and Data
```mermaid
classDiagram
    class UpdateManifest {
        +String version
        +Value platforms
    }
    class AvailableUpdate {
        +String channel
        +String current
        +String latest
        +Option url
        +Option sha256
    }
    class UpdaterModule {
        +fetch_manifest(channel, timeout)
        +fetch_one(client, url, signed)
        +build_version()
        +compare_versions(a, b)
    }
    class LatestJson {
        +String version
        +String pub_date
        +Platforms platforms
    }
    class PlatformDetails {
        +String signature
        +String url
    }
    UpdateManifest <-- UpdaterModule : deserialized by
    AvailableUpdate <-- UpdaterModule : produces
    LatestJson *-- PlatformDetails : defines
```

Sources: [src-tauri/src/core/cli/updater.rs:32-165]()

### Updater Implementation in Rust

The self-updater and startup update check for the headless CLI and desktop components are implemented in `src-tauri/src/core/cli/updater.rs`:
- **Proxied Manifest Checks**: Update checks route through the analytics proxy (`apps-nightly.jan.ai/agent/update-check`) to record request counts while falling back to the unsigned CDN (`delta.jan.ai`) if unreachable [src-tauri/src/core/cli/updater.rs:9-14, 138-165]().
- **HMAC Signatures**: Signed requests attach HMAC headers (`SignedRequestHeaders`) and a `Jan-Agent` user-agent string for installation attribution [src-tauri/src/core/cli/updater.rs:167-182]().
- **Version Comparison**: `compare_versions()` splits version tags into numeric and alphanumeric segments, ensuring semantic ordering where build numbers sort correctly (`0.8.4-9` before `0.8.4-10`) [src-tauri/src/core/cli/updater.rs:91-115]().

Sources: [src-tauri/src/core/cli/updater.rs:9-182]()

## Channel-Specific Customization

During distribution, the CI pipeline applies specific transformations based on the target channel (Stable, Beta, Nightly).

| Feature | Stable | Nightly / Beta |
|---------|--------|----------------|
| **App Icon** | Default | `icon-${channel}.png` [.github/workflows/template-tauri-build-windows-x64.yml:84]() |
| **Product Name** | Jan | `Jan-${channel}` [.github/workflows/template-tauri-build-windows-x64-external.yml:124]() |
| **Update URL** | GitHub | `delta.jan.ai` [.github/workflows/template-tauri-build-linux-x64.yml:153-157]() |
| **DevTools** | Disabled | Enabled (via Cargo feature) [.github/workflows/template-tauri-build-windows-x64.yml:175]() |

Sources: [.github/workflows/template-tauri-build-windows-x64.yml:84](), [.github/workflows/template-tauri-build-windows-x64-external.yml:124](), [.github/workflows/template-tauri-build-linux-x64.yml:153-157](), [.github/workflows/template-tauri-build-windows-x64.yml:175]()

---

# Page: Documentation Sites

# Documentation Sites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/bun.lock](docs/bun.lock)
- [docs/public/assets/images/general/menlo.svg](docs/public/assets/images/general/menlo.svg)
- [docs/public/assets/images/general/og-image-docs.png](docs/public/assets/images/general/og-image-docs.png)
- [docs/public/assets/images/general/og-image.png](docs/public/assets/images/general/og-image.png)
- [docs/src/assets/landing/app-jan.png](docs/src/assets/landing/app-jan.png)
- [docs/src/components/DocSearch/searchIndex.ts](docs/src/components/DocSearch/searchIndex.ts)
- [docs/src/components/FavoriteModels.tsx](docs/src/components/FavoriteModels.tsx)
- [docs/src/components/FooterMenu/index.tsx](docs/src/components/FooterMenu/index.tsx)
- [docs/src/components/Home/index.tsx](docs/src/components/Home/index.tsx)
- [docs/src/components/Navbar.tsx](docs/src/components/Navbar.tsx)
- [docs/src/pages/_meta.json](docs/src/pages/_meta.json)
- [docs/src/pages/changelog/2025-08-28-image-support.mdx](docs/src/pages/changelog/2025-08-28-image-support.mdx)
- [docs/src/pages/docs/_meta.json](docs/src/pages/docs/_meta.json)
- [docs/src/pages/docs/index.mdx](docs/src/pages/docs/index.mdx)
- [docs/src/pages/index.mdx](docs/src/pages/index.mdx)
- [docs/src/pages/privacy.mdx](docs/src/pages/privacy.mdx)
- [docs/theme.config.tsx](docs/theme.config.tsx)

</details>



This page provides an overview of Jan's documentation infrastructure, including the Nextra-based documentation site, blog/changelog content, and agent documentation. The documentation site serves as the primary source of information for users and developers, offering guides, API references, blog posts, and technical documentation.

For detailed information about the documentation build process, Nextra configuration, and deployment procedures, see [Documentation Build System](#15.1). For details on content areas such as desktop guides, integrations, and agent specifications, see [Documentation Content](#15.2).

## Documentation Framework Architecture

Jan's documentation is built using **Nextra**, a documentation framework built on top of Next.js that provides static site generation, MDX support, and a purpose-built documentation theme.

### System to Code Entity Mapping

The following diagram bridges the documentation concepts to specific code entities within the `docs/` workspace.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Landing["Landing Page"]
        Search["Documentation Search"]
        Navigation["Site Navigation"]
        Analytics["User Tracking"]
    end

    subgraph "Code Entity Space"
        HomeComp["docs/src/components/Home/index.tsx"]
        DocSearchIndex["docs/src/components/DocSearch/searchIndex.ts"]
        NavbarComp["docs/src/components/Navbar.tsx"]
        FooterComp["docs/src/components/FooterMenu/index.tsx"]
        ThemeConfig["docs/theme.config.tsx"]
    end

    Landing --- HomeComp
    Search --- DocSearchIndex
    Navigation --- NavbarComp
    Navigation --- FooterComp
    Analytics --- ThemeConfig
```
**Sources:** [docs/src/components/Home/index.tsx:19](), [docs/src/components/Navbar.tsx:20](), [docs/src/components/FooterMenu/index.tsx:17](), [docs/theme.config.tsx:25]()

### Framework Stack

Jan's documentation site is a standalone Next.js application within the monorepo.

```mermaid
graph TB
    subgraph "Documentation Sources"
        MDXFiles["MDX Files<br/>.mdx content"]
        BlogPosts["Blog Posts<br/>Plop Templates"]
        APISpecs["API Specifications<br/>OpenAPI Docs"]
    end

    subgraph "Core Framework"
        Nextra["nextra<br/>Documentation Framework"]
        NextJS["Next.js<br/>Static Site Generator"]
        NextraTheme["nextra-theme-docs<br/>Documentation Theme"]
    end

    subgraph "Content Processing"
        MDXCompiler["@code-hike/mdx<br/>Code Highlighting"]
        MermaidPlugin["@theguild/remark-mermaid<br/>Diagram Rendering"]
    end

    subgraph "Enhancement Layers"
        Analytics["Analytics Tools<br/>posthog-js"]
        SEO["next-seo & next-sitemap<br/>SEO Optimization"]
    end

    subgraph "Output"
        StaticSite["Static Site<br/>HTML/CSS/JS"]
        Sitemap["sitemap.xml<br/>SEO Index"]
    end

    MDXFiles --> Nextra
    BlogPosts --> Nextra
    APISpecs --> Nextra

    Nextra --> NextJS
    NextraTheme --> NextJS

    NextJS --> MDXCompiler
    NextJS --> MermaidPlugin

    NextJS --> Analytics
    NextJS --> SEO

    NextJS --> StaticSite
    SEO --> Sitemap
```

**Sources:** [docs/bun.lock:1-46](), [docs/theme.config.tsx:25]()

## Child Pages Overview

- **[Documentation Build System](#15.1)**: Explains how the documentation is built and deployed, including Nextra/Next.js configuration, theme settings, search index generation, redirects, sitemaps, and the `jan-docs` workflow.
- **[Documentation Content](#15.2)**: Maps the documentation content areas, including desktop install and troubleshooting guides, third-party integrations, agent documentation (quickstart, protocol, permissions, skills, memory), research posts, and blog articles.

Sources: [docs/src/pages/docs/_meta.json:1-18](), [docs/src/pages/_meta.json:1-74]()

---

# Page: Documentation Build System

# Documentation Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/jan-docs.yml](.github/workflows/jan-docs.yml)
- [docs/.env.example](docs/.env.example)
- [docs/_redirects](docs/_redirects)
- [docs/next-sitemap.config.js](docs/next-sitemap.config.js)
- [docs/next.config.mjs](docs/next.config.mjs)
- [docs/package.json](docs/package.json)
- [docs/src/components/Blog/CTA/index.tsx](docs/src/components/Blog/CTA/index.tsx)
- [docs/src/components/DocSearch/index.tsx](docs/src/components/DocSearch/index.tsx)
- [docs/src/components/Download/CardDownload.tsx](docs/src/components/Download/CardDownload.tsx)
- [docs/src/components/Download/index.tsx](docs/src/components/Download/index.tsx)
- [docs/src/components/DropdownDownload/index.tsx](docs/src/components/DropdownDownload/index.tsx)
- [docs/src/components/Home/APIStructure/index.tsx](docs/src/components/Home/APIStructure/index.tsx)
- [docs/src/components/Home/CTADownload/index.tsx](docs/src/components/Home/CTADownload/index.tsx)
- [docs/src/components/Home/Feature/index.tsx](docs/src/components/Home/Feature/index.tsx)
- [docs/src/components/ui/dropdown-button.tsx](docs/src/components/ui/dropdown-button.tsx)
- [docs/src/components/ui/tweet-card.tsx](docs/src/components/ui/tweet-card.tsx)
- [docs/src/hooks/useDownloadLink.ts](docs/src/hooks/useDownloadLink.ts)
- [docs/src/pages/404.tsx](docs/src/pages/404.tsx)
- [docs/src/pages/_app.mdx](docs/src/pages/_app.mdx)
- [docs/src/pages/changelog/2026-05-29-jan-v0.8.1.mdx](docs/src/pages/changelog/2026-05-29-jan-v0.8.1.mdx)
- [docs/src/pages/docs/desktop/_assets/add-provider-button.png](docs/src/pages/docs/desktop/_assets/add-provider-button.png)
- [docs/src/pages/docs/desktop/_assets/add-provider-dialog.png](docs/src/pages/docs/desktop/_assets/add-provider-dialog.png)
- [docs/src/pages/docs/desktop/_assets/api-key-fallbacks.png](docs/src/pages/docs/desktop/_assets/api-key-fallbacks.png)
- [docs/src/pages/docs/desktop/_assets/custom-provider-models.png](docs/src/pages/docs/desktop/_assets/custom-provider-models.png)
- [docs/src/pages/research/jan-code-4b.mdx](docs/src/pages/research/jan-code-4b.mdx)
- [docs/src/pages/research/jan-v3-4b.mdx](docs/src/pages/research/jan-v3-4b.mdx)
- [docs/src/utils/format.ts](docs/src/utils/format.ts)
- [docs/src/utils/platform.ts](docs/src/utils/platform.ts)
- [docs/yarn.lock](docs/yarn.lock)

</details>



This page describes the build infrastructure, deployment workflows, redirection rules, and search indexing for Jan's documentation websites. The system uses Next.js with Nextra for generating static documentation sites from MDX content, deployed automatically to Cloudflare Pages via GitHub Actions.

For information about the overall CI/CD pipeline and release process, see [CI/CD and Release Process](). For details about the project's general build system and Makefile orchestration, see [Build System]().

## System Overview

Jan maintains documentation through a Next.js-based static site generator located in the `docs/` directory [docs/README.md:3](). The system transforms MDX (Markdown + JSX) content into static HTML pages with enhanced features including syntax highlighting, interactive components, and embedded diagrams.

### Build Architecture

The following diagram illustrates the flow from raw content to the deployed static site.

Title: Documentation Data Flow
```mermaid
graph TB
    subgraph "Content_Layer"
        MDX["MDX_Files"]
        BlogPosts["Blog_Posts"]
        StaticAssets["Static_Assets"]
    end
    
    subgraph "Build_Pipeline"
        NextBuild["next_build"]
        Nextra["nextra-theme-docs"]
        CodeHike["@code-hike/mdx"]
        Mermaid["@theguild/remark-mermaid"]
        PostProcess["next-sitemap"]
    end
    
    subgraph "Output"
        StaticSite["out_directory"]
        Sitemap["sitemap.xml"]
    end
    
    MDX --> Nextra
    BlogPosts --> Nextra
    StaticAssets --> NextBuild
    Nextra --> NextBuild
    CodeHike --> NextBuild
    Mermaid --> NextBuild
    NextBuild --> StaticSite
    NextBuild --> PostProcess
    PostProcess --> Sitemap
```

Sources: [docs/package.json:1-70](), [docs/README.md:1-17]()

## Core Technologies

### Next.js Framework

The documentation site runs on Next.js 14.x with static export enabled. The framework handles:

- **Static Site Generation (SSG)**: All pages are pre-rendered at build time via the `build` script [docs/package.json:7]().
- **Asset Optimization**: Images are processed via the `sharp` package for optimal delivery [docs/package.json:52]().
- **Global Configuration**: The `theme.config.tsx` file defines site-wide configuration, including branding, SEO props, and navigation components [docs/theme.config.tsx:25-142]().

| Technology | Version | Purpose |
|------------|---------|---------|
| `next` | `^14.1.4` | Application framework [docs/package.json:35]() |
| `react` | `^18` | UI library [docs/package.json:44]() |
| `nextra` | `^2.13.4` | Documentation framework [docs/package.json:38]() |
| `nextra-theme-docs` | `^2.13.4` | Documentation theme [docs/package.json:39]() |

Sources: [docs/package.json:1-70](), [docs/theme.config.tsx:25-142]()

### Nextra Documentation System

Nextra provides core documentation infrastructure built on top of Next.js, processing MDX files into navigable documentation with automatic sidebar generation, search indexing, and dark mode support.

- **Theme Configuration**: The site uses `nextra-theme-docs` for standard documentation layouts [docs/package.json:39]().
- **Navigation**: Sidebar structure is managed via `_meta.json` files in the pages directory and subdirectories.

Sources: [docs/package.json:1-70](), [docs/src/pages/_meta.json:1-62]()

## Content Processing Pipeline

The build system utilizes several plugins to enhance the standard Markdown and MDX experience.

### Code Highlighting and Diagrams

- **Code Blocks**: The `@code-hike/mdx` package provides advanced syntax highlighting, line highlighting, and annotations [docs/package.json:14]().
- **Diagrams**: Mermaid diagrams are rendered using `@theguild/remark-mermaid` [docs/package.json:20]() and `mermaid` v11.9.0 [docs/package.json:34]().

Title: Build Toolchain Integration
```mermaid
graph LR
    subgraph "Processors"
        RM["@theguild/remark-mermaid"]
        CH["@code-hike/mdx"]
        GM["gray-matter"]
    end
    
    subgraph "Next_Build"
        NC["next.config.mjs"]
        NB["next_build"]
    end
    
    GM -- "Metadata" --> NC
    RM -- "SVG Diagrams" --> NB
    CH -- "Highlighted Code" --> NB
    NB -- "Static Export" --> OUT["out_folder"]
```

Sources: [docs/package.json:14-34](), [docs/next.config.mjs]()

## Search Indexing and Redirection

### Search Architecture

Documentation search is handled client-side via `DocSearch` [docs/src/components/DocSearch/index.tsx:31-35]() and `searchIndex` utilities. The search index file is generated during static export and fetched asynchronously when users focus the search input or use keyboard shortcuts (`/` or `Cmd/Ctrl+K`) [docs/src/components/DocSearch/index.tsx:73-95]().

### Redirects and Sitemap

- **Redirects**: Legacy marketing and documentation URLs are mapped via `docs/_redirects` [docs/_redirects:1-108]() to ensure old paths (such as `/docs/agent/sdk` or legacy `/about` routes) correctly redirect to their current locations with status `302` [docs/_redirects:2-4]().
- **Sitemap**: The `postbuild` script executes `next-sitemap` [docs/package.json:11]() to automatically generate `sitemap.xml` after static export.

Sources: [docs/package.json:11](), [docs/_redirects:1-108](), [docs/src/components/DocSearch/index.tsx:31-117]()

## Deployment Process

Jan's documentation is deployed to **Cloudflare Pages** via GitHub Actions.

### Deployment Workflow

The `Jan Docs` workflow automates testing, building, and deployment:
1. **Environment Setup**: Installs Node.js and configures Yarn 4.5.3 [.github/workflows/jan-docs.yml:34-45]().
2. **Secret Injection**: Fills environment variables from GitHub Secrets based on `.env.example` [.github/workflows/jan-docs.yml:48-62]().
3. **Build**: Cleans the output directory and runs `yarn build` and `yarn postbuild` to generate static assets and sitemaps [.github/workflows/jan-docs.yml:67-73]().
4. **Cloudflare Upload**: 
    - **PR Previews**: Publishes preview deployments for pull requests [.github/workflows/jan-docs.yml:74-84]().
    - **Production**: Publishes updates to the main site when merged to `main` [.github/workflows/jan-docs.yml:92-99]().

Title: CI/CD Pipeline for Docs
```mermaid
sequenceDiagram
    participant GH as GitHub_Actions
    participant Y as Yarn_v4
    participant N as Next_Build
    participant CF as Cloudflare_Pages
    
    GH->>Y: yarn_install
    GH->>Y: yarn_build
    Y->>N: next_build
    N->>GH: Output_to_out
    GH->>CF: Publish_Directory
```

Sources: [.github/workflows/jan-docs.yml:1-99](), [docs/package.json:70]()

## Analytics and SEO

### Tracking Integration

Analytics are configured using environment variables defined in `.env.example` [docs/.env.example:1-3]().

- **Google Tag Manager**: Loaded via `@next/third-parties` [docs/package.json:15]().
- **PostHog**: Integrated via `posthog-js` for product analytics [docs/package.json:43]().

### SEO and Sitemaps

- **Next-Sitemap**: Generates `sitemap.xml` via the `postbuild` script [docs/package.json:11]().
- **Next-SEO**: Manages SEO-related meta tags and structured data [docs/package.json:36]().

Sources: [docs/package.json:11-43](), [docs/.env.example:1-3]()

## Authoring Tools

The system includes a template-based generator for blog posts using **Plop**.

- **Command**: `yarn create:blogpost` [docs/package.json:10]().
- **Functionality**: Uses `plop` and `plop-helper-date` to scaffold new MDX files with correct frontmatter and date formatting [docs/package.json:41-42]().

Sources: [docs/package.json:10-42]()

---

# Page: Documentation Content

# Documentation Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/assets/images/general/run-ai-locally-jan.jpeg](docs/public/assets/images/general/run-ai-locally-jan.jpeg)
- [docs/public/assets/images/general/run-ai-models-locally-using-jan.jpeg](docs/public/assets/images/general/run-ai-models-locally-using-jan.jpeg)
- [docs/src/components/DocCard/index.tsx](docs/src/components/DocCard/index.tsx)
- [docs/src/components/DownloadButton/index.tsx](docs/src/components/DownloadButton/index.tsx)
- [docs/src/pages/docs/agent/_meta.json](docs/src/pages/docs/agent/_meta.json)
- [docs/src/pages/docs/agent/memory.mdx](docs/src/pages/docs/agent/memory.mdx)
- [docs/src/pages/docs/agent/sessions.mdx](docs/src/pages/docs/agent/sessions.mdx)
- [docs/src/pages/docs/agent/skills.mdx](docs/src/pages/docs/agent/skills.mdx)
- [docs/src/pages/docs/desktop/_assets/assistant-switching.png](docs/src/pages/docs/desktop/_assets/assistant-switching.png)
- [docs/src/pages/docs/desktop/_assets/assistants.png](docs/src/pages/docs/desktop/_assets/assistants.png)
- [docs/src/pages/docs/desktop/_assets/claude-code-integration.png](docs/src/pages/docs/desktop/_assets/claude-code-integration.png)
- [docs/src/pages/docs/desktop/_assets/claude-code-model-select.png](docs/src/pages/docs/desktop/_assets/claude-code-model-select.png)
- [docs/src/pages/docs/desktop/_assets/getting-ready.png](docs/src/pages/docs/desktop/_assets/getting-ready.png)
- [docs/src/pages/docs/desktop/_assets/mcp-server-settings.png](docs/src/pages/docs/desktop/_assets/mcp-server-settings.png)
- [docs/src/pages/docs/desktop/_assets/model-settings.png](docs/src/pages/docs/desktop/_assets/model-settings.png)
- [docs/src/pages/docs/desktop/_assets/openclaw-integration.png](docs/src/pages/docs/desktop/_assets/openclaw-integration.png)
- [docs/src/pages/docs/desktop/_assets/port_18789_error.png](docs/src/pages/docs/desktop/_assets/port_18789_error.png)
- [docs/src/pages/docs/desktop/data-folder.mdx](docs/src/pages/docs/desktop/data-folder.mdx)
- [docs/src/pages/docs/desktop/install/linux.mdx](docs/src/pages/docs/desktop/install/linux.mdx)
- [docs/src/pages/docs/desktop/install/mac.mdx](docs/src/pages/docs/desktop/install/mac.mdx)
- [docs/src/pages/docs/desktop/install/windows.mdx](docs/src/pages/docs/desktop/install/windows.mdx)
- [docs/src/pages/docs/desktop/integrations/claude-code.mdx](docs/src/pages/docs/desktop/integrations/claude-code.mdx)
- [docs/src/pages/docs/desktop/integrations/mcp-servers.mdx](docs/src/pages/docs/desktop/integrations/mcp-servers.mdx)
- [docs/src/pages/docs/desktop/integrations/openclaw.mdx](docs/src/pages/docs/desktop/integrations/openclaw.mdx)
- [docs/src/pages/post/_assets/ai-locally-llama.cpp.jpg](docs/src/pages/post/_assets/ai-locally-llama.cpp.jpg)
- [docs/src/pages/post/_assets/chat-with-docs-prompt.jpg](docs/src/pages/post/_assets/chat-with-docs-prompt.jpg)
- [docs/src/pages/post/_assets/chat-with-your-docs-offline-ai.jpg](docs/src/pages/post/_assets/chat-with-your-docs-offline-ai.jpg)
- [docs/src/pages/post/_assets/claude-agent.png](docs/src/pages/post/_assets/claude-agent.png)
- [docs/src/pages/post/_assets/claude-report-visualizer.png](docs/src/pages/post/_assets/claude-report-visualizer.png)
- [docs/src/pages/post/_assets/deepresearch-flow.png](docs/src/pages/post/_assets/deepresearch-flow.png)
- [docs/src/pages/post/_assets/jan-hub-for-ai-models.jpg](docs/src/pages/post/_assets/jan-hub-for-ai-models.jpg)
- [docs/src/pages/post/_assets/jan-model-selection.jpg](docs/src/pages/post/_assets/jan-model-selection.jpg)
- [docs/src/pages/post/_assets/jan.ai.jpg](docs/src/pages/post/_assets/jan.ai.jpg)
- [docs/src/pages/post/_assets/offline-chatgpt-alternative-ai-without-internet.jpg](docs/src/pages/post/_assets/offline-chatgpt-alternative-ai-without-internet.jpg)
- [docs/src/pages/post/_assets/revised-deepresearch-flow.png](docs/src/pages/post/_assets/revised-deepresearch-flow.png)
- [docs/src/pages/post/deepresearch.mdx](docs/src/pages/post/deepresearch.mdx)
- [docs/src/pages/post/deepseek-r1-locally.mdx](docs/src/pages/post/deepseek-r1-locally.mdx)
- [docs/src/pages/post/offline-chatgpt-alternative.mdx](docs/src/pages/post/offline-chatgpt-alternative.mdx)
- [docs/src/pages/post/run-ai-models-locally.mdx](docs/src/pages/post/run-ai-models-locally.mdx)
- [docs/src/pages/post/run-gpt-oss-locally.mdx](docs/src/pages/post/run-gpt-oss-locally.mdx)

</details>



## Purpose and Scope
This document maps the technical and user-facing documentation content areas within Jan's Nextra-powered documentation site (`docs/src/pages/`). It details the structure of desktop installation guides, troubleshooting documentation, external integrations, agent architecture manuals (skills, memory, protocol), and research/blog posts. 

---

## 1. Desktop Installation & Troubleshooting Guides
The desktop documentation covers multi-platform installation procedures, hardware acceleration configurations (CUDA, ROCm, Metal, Vulkan), and the local filesystem storage architecture.

### Platform Installers and Requirements
- **Windows (`docs/src/pages/docs/desktop/install/windows.mdx`)**: Details x64 and ARM64 `.exe` installation, AVX2 CPU requirements, and GPU acceleration setup for NVIDIA (CUDA toolkit/drivers), AMD (Vulkan and llama.cpp HIP/ROCm backends), and Intel Arc [docs/src/pages/docs/desktop/install/windows.mdx:35-174]().
- **macOS (`docs/src/pages/docs/desktop/install/mac.mdx`)**: Documents native Apple Silicon support (M1 through M4) with Metal acceleration enabled by default, explicitly noting that Intel-based Macs are unsupported [docs/src/pages/docs/desktop/install/mac.mdx:33-73]().
- **Linux (`docs/src/pages/docs/desktop/install/linux.mdx`)**: Prioritizes Flatpak via Flathub as the primary distribution channel (`ai.jan.Jan`), alongside `.deb` packages and AppImages supporting built-in auto-updates [docs/src/pages/docs/desktop/install/linux.mdx:37-122]().

### Data Directory Structure (`docs/src/pages/docs/desktop/data-folder.mdx`)
Jan enforces complete local data isolation. The storage layout encompasses agent workspaces, extension bundles, model registries, logs, and configuration files [docs/src/pages/docs/desktop/data-folder.mdx:55-97]().

```
Desktop Installation Flow to Data Storage Routing
```
```mermaid
graph TD
    UserAction["User Selects Installer"] --> WinInst["Windows .exe [windows.mdx]"]
    UserAction --> MacInst["macOS .dmg [mac.mdx]"]
    UserAction --> LinuxInst["Linux Flatpak/AppImage [linux.mdx]"]
    
    WinInst --> DataRoute["Data Folder Resolution [data-folder.mdx]"]
    MacInst --> DataRoute
    LinuxInst --> DataRoute
    
    DataRoute --> WinPath["%APPDATA%/Jan/data"]
    DataRoute --> MacPath["~/Library/Application Support/Jan/data"]
    DataRoute --> LinuxPath["~/.local/share/Jan/data"]
```
Sources: `docs/src/pages/docs/desktop/install/windows.mdx`, `docs/src/pages/docs/desktop/install/mac.mdx`, `docs/src/pages/docs/desktop/install/linux.mdx`, `docs/src/pages/docs/desktop/data-folder.mdx`

---

## 2. Integrations Documentation
Integration guides explain how Jan interacts with external services, tools, and autonomous agent frameworks.

### OpenClaw Agent Integration
- **Lifecycle & Configuration (`docs/src/pages/docs/desktop/integrations/openclaw.mdx`)**: Details the OpenClaw agent integration (deprecated/removed in v0.7.9, supported in v0.7.8), which runs local tasks, manages files, and hooks into messaging channels (WhatsApp, Discord, Slack) via a local gateway [docs/src/pages/docs/desktop/integrations/openclaw.mdx:19-68]().
- **Prerequisites**: Requires Node.js v22.12+, a running Local API Server instance (`localhost:1337`), and a model context window configured to at least 32,768 tokens [docs/src/pages/docs/desktop/integrations/openclaw.mdx:35-88]().

Sources: `docs/src/pages/docs/desktop/integrations/openclaw.mdx`

---

## 3. Agent Documentation Architecture
The agent documentation set (mapped via `docs/src/pages/docs/agent/_meta.json`) defines headless execution, prompt compaction, tool permissions, and persistent memories [docs/src/pages/docs/agent/_meta.json:1-41]().

### Skills System (`docs/src/pages/docs/agent/skills.mdx`)
Skills represent modular, reusable procedures defined as markdown documents (`SKILL.md`) that load into the context window on demand [docs/src/pages/docs/agent/skills.mdx:11-45]().
- **Scopes**: Evaluated hierarchically across project-level (`~/.jan/projects/<slug>/skills/`), plugin-scoped (`plugins/<P>/`), and user-wide (`~/.jan/skills/`) directories [docs/src/pages/docs/agent/skills.mdx:19-33]().
- **Invocation**: Controlled via frontmatter flags (`user-invocable` and `disable-model-invocation`) and executed via tools like `skill_list`, `skill_read`, and `skill_write` [docs/src/pages/docs/agent/skills.mdx:83-107]().

### Memory System (`docs/src/pages/docs/agent/memory.mdx`)
Memory stores durable project facts across sessions as plain markdown files inside the Jan home directory [docs/src/pages/docs/agent/memory.mdx:11-48]().
- **Tooling**: Driven by `memory_list`, `memory_read` (both unprivileged), and `memory_write` (requiring explicit user approval) [docs/src/pages/docs/agent/memory.mdx:26-34]().
- **Storage Layout**: Indexed via `MEMORY.md` root indices and project-specific subfolders (`~/.jan/projects/<slug>/memory/`) [docs/src/pages/docs/agent/memory.mdx:41-48]().

```
Natural Language Agent Skill and Memory Resolution
```
```mermaid
graph TD
    UserPrompt["User Prompt or Model Inference Need"] --> SkillEval["Skill Catalog Evaluation [skills.mdx]"]
    UserPrompt --> MemEval["Memory Retrieval Store [memory.mdx]"]
    
    SkillEval --> SkillTools["skill_read / skill_list Execution"]
    MemEval --> MemTools["memory_read / memory_write Execution"]
    
    SkillTools --> ProjectSkills["~/.jan/projects/<slug>/skills/"]
    SkillTools --> UserSkills["~/.jan/skills/"]
    
    MemTools --> ProjectMem["~/.jan/projects/<slug>/memory/"]
    MemTools --> UserMem["~/.jan/memory/<name>.md"]
```
Sources: `docs/src/pages/docs/agent/_meta.json`, `docs/src/pages/docs/agent/skills.mdx`, `docs/src/pages/docs/agent/memory.mdx`

---

## 4. Research Posts and Blog Articles
The documentation infrastructure includes conceptual deep-dives and onboarding articles to guide users through local AI concepts.

### Deep Research Replication (`docs/src/pages/post/deepresearch.mdx`)
- **Pipeline Architecture**: Analyzes hybrid local/cloud deep research frameworks combining wide/deep search strategies with hierarchical report synthesis [docs/src/pages/post/deepresearch.mdx:21-52]().
- **Comparative Benchmarks**: Evaluates outputs across providers (OpenAI, Grok, Claude, Gemini, Perplexity, Kimi) regarding citation density, token generation speed, and structural depth [docs/src/pages/post/deepresearch.mdx:60-101]().

### Beginner Guides and Local Model Execution
- **Local AI Onboarding (`docs/src/pages/post/run-ai-models-locally.mdx`)**: Breaks down hardware allocation (RAM/VRAM), GGUF quantization formats (Q4 vs Q8), and llama.cpp execution mechanisms [docs/src/pages/post/run-ai-models-locally.mdx:23-114]().
- **DeepSeek R1 Integration (`docs/src/pages/post/deepseek-r1-locally.mdx`)**: Details VRAM requirements for reasoning distills (ranging from 1.5B to 70B parameters) and configures explicit prompt templates (`<|User|>{prompt}<|Assistant|>`) [docs/src/pages/post/deepseek-r1-locally.mdx:22-120]().
- **Offline ChatGPT Alternatives (`docs/src/pages/post/offline-chatgpt-alternative.mdx`)**: Focuses on privacy guarantees, air-gapped execution, and local RAG document ingestion [docs/src/pages/post/offline-chatgpt-alternative.mdx:20-123]().

Sources: `docs/src/pages/post/deepresearch.mdx`, `docs/src/pages/post/run-ai-models-locally.mdx`, `docs/src/pages/post/deepseek-r1-locally.mdx`, `docs/src/pages/post/offline-chatgpt-alternative.mdx`

---

# Page: Security and Capabilities

# Security and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/pages/docs/agent/permissions.mdx](docs/src/pages/docs/agent/permissions.mdx)
- [extensions/mlx-extension/rolldown.config.mjs](extensions/mlx-extension/rolldown.config.mjs)
- [extensions/mlx-extension/src/env.d.ts](extensions/mlx-extension/src/env.d.ts)
- [extensions/mlx-extension/tsconfig.json](extensions/mlx-extension/tsconfig.json)
- [src-tauri/.gitignore](src-tauri/.gitignore)
- [src-tauri/build.rs](src-tauri/build.rs)
- [src-tauri/capabilities/default.json](src-tauri/capabilities/default.json)
- [src-tauri/capabilities/desktop.json](src-tauri/capabilities/desktop.json)
- [src-tauri/capabilities/log-app-window.json](src-tauri/capabilities/log-app-window.json)
- [src-tauri/capabilities/logs-window.json](src-tauri/capabilities/logs-window.json)
- [src-tauri/capabilities/mobile.json](src-tauri/capabilities/mobile.json)
- [src-tauri/capabilities/system-monitor-window.json](src-tauri/capabilities/system-monitor-window.json)
- [src-tauri/plugins/tauri-plugin-agent-tools/Cargo.toml](src-tauri/plugins/tauri-plugin-agent-tools/Cargo.toml)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/commands.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/commands.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/appcontainer.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/appcontainer.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/cmdscan.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/cmdscan.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/gate.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/gate.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/handlers.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/handlers.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/jail.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/jail.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/mod.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/mod.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/monitor.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/monitor.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/proc.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/proc.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/sandbox.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/sandbox.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/schema.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/schema.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/workspace.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/workspace.rs)
- [vitest.config.ts](vitest.config.ts)

</details>



This document details Jan's security architecture, focusing on the Tauri capabilities system, plugin permission manifests, platform entitlements, engine signing, and the defense-in-depth security model of the desktop application and agent sandbox.

## Purpose and Scope

Jan implements a multi-layered security model to protect user data while supporting local AI inference, external API integrations, and autonomous agent capabilities. The security architecture relies on:

- **Tauri Capabilities**: Fine-grained access control mapping frontend windows to native Rust commands and plugins.
- **OS Keyring Integration**: Secure storage for sensitive provider API keys using native system secret stores.
- **Agent Sandbox and Isolation**: Kernel-level confinement (`Seatbelt`, `Bubblewrap`, `AppContainer`) and path-containment gates for autonomous agent tools.
- **Command Decomposition Gate**: Static analysis of shell commands to prevent privilege escalation or unauthorized system access during agent execution.

## Security Architecture Overview

Jan bridges the React frontend and native Rust backend via Tauri's secure IPC channel, while isolating untrusted agent tool executions through structured sandboxing policies.

**Diagram: Security Layers and Data Flow**

```mermaid
graph TB
    subgraph "Frontend Layer"
        DataProvider["DataProvider<br/>web-app/src/providers/DataProvider.tsx"]
        ChatTransport["Custom Chat Transport<br/>src-tauri/plugins/tauri-plugin-agent-tools/src/commands.rs"]
    end

    subgraph "Tauri Security Layer"
        Capabilities["Capabilities Manifest<br/>src-tauri/capabilities/default.json"]
        Keyring["OS Keyring<br/>src-tauri/Cargo.toml"]
    end

    subgraph "Agent Tool Sandbox"
        Gate["Permission Gate<br/>src-tauri/plugins/tauri-plugin-agent-tools/src/tools/gate.rs"]
        Jail["OS Jail Backend<br/>src-tauri/plugins/tauri-plugin-agent-tools/src/tools/jail.rs"]
        Sandbox["Path Sandbox<br/>src-tauri/plugins/tauri-plugin-agent-tools/src/tools/sandbox.rs"]
    end

    DataProvider -->|"invoke('register_provider_config')"| Capabilities
    Capabilities -->|"Grants Access"| Keyring
    ChatTransport -->|"invoke('execute_tool')"| Gate
    Gate -->|"Validates Command/Path"| Sandbox
    Gate -->|"Spawns Confined Shell"| Jail
```

Sources:
- [src-tauri/capabilities/default.json:1-82]()
- [src-tauri/plugins/tauri-plugin-agent-tools/src/commands.rs:1-33]()
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/gate.rs:1-127]()

## Tauri Capabilities System and Plugin Manifests

Jan uses Tauri 2.0's capability and permission system to govern native API access. The `default.json` capability file maps the `main` window to specific plugin scopes and command endpoints [src-tauri/capabilities/default.json:1-10]().

### Default Capability Permissions
The `default` identifier unlocks necessary core modules and plugins for the desktop application [src-tauri/capabilities/default.json:3-35]().

| Category | Identifiers / Permissions | Description |
| :--- | :--- | :--- |
| **AI Inference** | `llamacpp:default`, `mlx` | Controls GGUF models and Apple Silicon servers [src-tauri/capabilities/default.json:30-36]() |
| **Data Storage** | `vector-db:default`, `rag:default`, `store:default` | Manages vector collections and key-value storage [src-tauri/capabilities/default.json:29-31]() |
| **Networking** | `http:default` | Restricts outgoing HTTP/HTTPS connections [src-tauri/capabilities/default.json:39-50]() |
| **System & Shell** | `shell:allow-spawn`, `os:default`, `hardware:default` | Handles process invocation and system monitoring [src-tauri/capabilities/default.json:18-34]() |
| **Agent Tools** | `agent-tools:default` | Exposes built-in tool execution and workspace management [src-tauri/capabilities/default.json:33]() |

Sources:
- [src-tauri/capabilities/default.json:1-82]()

## Agent Sandbox and Tool Security

When running autonomous agents via `tauri-plugin-agent-tools`, Jan enforces strict filesystem, network, and process boundaries to prevent unintended host modifications.

### Filesystem Containment (`sandbox.rs`)
Filesystem operations are validated against project roots and session scratch directories using `escapes_project`, `escapes_read_roots`, and `escapes_write_roots` [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/sandbox.rs:8-132]().
- **Path Resolution**: Relative paths are anchored to the active workspace. Absolute paths under `/tmp` are mapped into the session scratch area on Linux [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/sandbox.rs:143-156]().
- **Symlink Protection**: Paths are fully canonicalized to intercept directory traversal attempts (`..`) and symlink escapes [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/sandbox.rs:8-42]().

### OS-Level Confinement (`jail.rs`)
Shell execution (`bash` tool) is wrapped in kernel-level confinement mechanisms depending on the host operating system [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/jail.rs:1-27]().
- **macOS**: Uses `sandbox-exec` with Seatbelt profiles [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/jail.rs:36-41]().
- **Linux**: Uses `bubblewrap` (`bwrap`) namespaces, isolating the network and masking host directories [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/jail.rs:41-43]().
- **Windows**: Uses Windows `AppContainer` low-privilege tokens via `STARTUPINFOEX` process creation [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/jail.rs:43-44](), [src-tauri/plugins/tauri-plugin-agent-tools/Cargo.toml:119-122]().

### Execution Permission Gate (`gate.rs` and `cmdscan.rs`)
Tool calls pass through a permission gate (`GateContext` and `SessionGrants`) that evaluates policy denials, hidden paths, and read/write escapes [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/gate.rs:6-146]().
- **Command Decomposition**: `scan_command` reduces a shell command string into its base commands (e.g., `git status && rm -rf ~` yields `{git, rm}`) to prevent hidden privilege escalation behind pipes or substitutions [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/cmdscan.rs:1-32]().
- **Opaque Constructs**: Commands whose behavior cannot be statically analyzed (`eval`, `sudo`, `xargs`, custom script blocks) are flagged as `CommandScan::Opaque`, forcing an interactive prompt [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/cmdscan.rs:8-50]().

Sources:
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/sandbox.rs:8-156]()
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/jail.rs:1-44]()
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/gate.rs:6-146]()
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/cmdscan.rs:1-50]()

## Secret Management

Jan avoids persisting sensitive API keys in the webview's `localStorage`. Instead, it utilizes the `keyring` crate to interface with native OS secret stores (Keychain on macOS, Credential Manager on Windows, Secret Service on Linux) [src-tauri/Cargo.toml:143-148]().

### Security Implementation
- **Provider Secrets**: IPC commands manage the bridge between the UI and native secret storage.
- **App Tokens**: Jan generates unique application tokens to authenticate internal API server requests.

**Diagram: Secret Access Sequence**

```mermaid
sequenceDiagram
    participant UI as Webview
    participant Rust as Tauri Command
    participant Keyring as OS Secret Store

    UI->>Rust: invoke('set_secret', { provider, key })
    Rust->>Keyring: Entry::new(service, user).set_password(key)
    Note over Rust, Keyring: Key is encrypted by OS storage

    UI->>Rust: invoke('get_secret', { provider })
    Rust->>Keyring: Entry::new(service, user).get_password()
    Keyring-->>Rust: decrypted_key
    Rust-->>UI: return key
```

Sources:
- [src-tauri/src/lib.rs:58-59]()
- [src-tauri/Cargo.toml:143-150]()

## Platform-Specific Security and Entitlements

### macOS (Apple Silicon)
For Apple Silicon, Jan requires specific entitlements to run the MLX inference server and utilizes private APIs for window management.
- **Private APIs**: `macOSPrivateApi` is enabled in application configurations.
- **MLX Capability**: A specific `mlx` capability grants window access to Apple Silicon hardware acceleration.

### Mobile (Android/iOS)
Security configurations for mobile focus on restricted features and protocol assets:
- **Feature Gating**: Mobile builds exclude heavy desktop features like `deep-link` and `hardware` detection, using a minimal `mobile` feature set.
- **Asset Protocol**: The `protocol-asset` feature is enabled to securely serve local files within the mobile sandbox.

Sources:
- [src-tauri/Cargo.toml:27-47]()
- [src-tauri/src/lib.rs:182-191]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/signed-commits.yml](.github/workflows/signed-commits.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [core/CONTRIBUTING.md](core/CONTRIBUTING.md)
- [core/src/browser/extensions/engines/AIEngine.ts](core/src/browser/extensions/engines/AIEngine.ts)
- [docs/src/pages/docs/agent/cli.mdx](docs/src/pages/docs/agent/cli.mdx)
- [docs/src/pages/docs/agent/context.mdx](docs/src/pages/docs/agent/context.mdx)
- [docs/src/pages/docs/agent/project-config.mdx](docs/src/pages/docs/agent/project-config.mdx)
- [docs/src/pages/docs/agent/slash-commands.mdx](docs/src/pages/docs/agent/slash-commands.mdx)
- [extensions/CONTRIBUTING.md](extensions/CONTRIBUTING.md)
- [extensions/assistant-extension/README.md](extensions/assistant-extension/README.md)
- [extensions/llamacpp-extension/settings.json](extensions/llamacpp-extension/settings.json)
- [extensions/llamacpp-extension/src/index.ts](extensions/llamacpp-extension/src/index.ts)
- [extensions/llamacpp-extension/src/loopback-fetch.ts](extensions/llamacpp-extension/src/loopback-fetch.ts)
- [extensions/llamacpp-extension/src/test/index.test.ts](extensions/llamacpp-extension/src/test/index.test.ts)
- [protocol/schema.json](protocol/schema.json)
- [src-tauri/CONTRIBUTING.md](src-tauri/CONTRIBUTING.md)
- [src-tauri/jan-cli/src/main.rs](src-tauri/jan-cli/src/main.rs)
- [src-tauri/jan-cli/tests/stream_json_init.rs](src-tauri/jan-cli/tests/stream_json_init.rs)
- [src-tauri/plugins/CONTRIBUTING.md](src-tauri/plugins/CONTRIBUTING.md)
- [src-tauri/plugins/tauri-plugin-llamacpp/guest-js/index.ts](src-tauri/plugins/tauri-plugin-llamacpp/guest-js/index.ts)
- [src-tauri/plugins/tauri-plugin-llamacpp/guest-js/types.ts](src-tauri/plugins/tauri-plugin-llamacpp/guest-js/types.ts)
- [src-tauri/plugins/tauri-plugin-llamacpp/permissions/autogenerated/reference.md](src-tauri/plugins/tauri-plugin-llamacpp/permissions/autogenerated/reference.md)
- [src-tauri/plugins/tauri-plugin-llamacpp/permissions/default.toml](src-tauri/plugins/tauri-plugin-llamacpp/permissions/default.toml)
- [src-tauri/plugins/tauri-plugin-llamacpp/permissions/schemas/schema.json](src-tauri/plugins/tauri-plugin-llamacpp/permissions/schemas/schema.json)
- [src-tauri/plugins/tauri-plugin-llamacpp/src/commands.rs](src-tauri/plugins/tauri-plugin-llamacpp/src/commands.rs)
- [src-tauri/plugins/tauri-plugin-llamacpp/src/lib.rs](src-tauri/plugins/tauri-plugin-llamacpp/src/lib.rs)
- [src-tauri/plugins/tauri-plugin-llamacpp/src/state.rs](src-tauri/plugins/tauri-plugin-llamacpp/src/state.rs)
- [src-tauri/src/core/agent/commands.rs](src-tauri/src/core/agent/commands.rs)
- [src-tauri/src/core/agent/compaction.rs](src-tauri/src/core/agent/compaction.rs)
- [src-tauri/src/core/agent/events.rs](src-tauri/src/core/agent/events.rs)
- [src-tauri/src/core/agent/global_config.rs](src-tauri/src/core/agent/global_config.rs)
- [src-tauri/src/core/agent/loop.rs](src-tauri/src/core/agent/loop.rs)
- [src-tauri/src/core/agent/mod.rs](src-tauri/src/core/agent/mod.rs)
- [src-tauri/src/core/agent/prefix_stability.rs](src-tauri/src/core/agent/prefix_stability.rs)
- [src-tauri/src/core/agent/project.rs](src-tauri/src/core/agent/project.rs)
- [src-tauri/src/core/agent/subagent.rs](src-tauri/src/core/agent/subagent.rs)
- [src-tauri/src/core/cli/mod.rs](src-tauri/src/core/cli/mod.rs)
- [src-tauri/src/core/cli/protocol_schema.rs](src-tauri/src/core/cli/protocol_schema.rs)
- [src-tauri/src/core/cli/run_report.rs](src-tauri/src/core/cli/run_report.rs)
- [src-tauri/src/core/cli/stream_input.rs](src-tauri/src/core/cli/stream_input.rs)
- [src-tauri/src/core/cli/tui.rs](src-tauri/src/core/cli/tui.rs)
- [web-app/CONTRIBUTING.md](web-app/CONTRIBUTING.md)
- [web-app/src/containers/ModelSetting.tsx](web-app/src/containers/ModelSetting.tsx)
- [web-app/src/hooks/__tests__/useModelProvider.coverage.test.ts](web-app/src/hooks/__tests__/useModelProvider.coverage.test.ts)
- [web-app/src/hooks/useModelProvider.ts](web-app/src/hooks/useModelProvider.ts)
- [web-app/src/lib/predefined.ts](web-app/src/lib/predefined.ts)
- [web-app/src/services/models/default.ts](web-app/src/services/models/default.ts)
- [web-app/src/services/models/types.ts](web-app/src/services/models/types.ts)

</details>



This wiki page defines codebase-specific terms, jargon, abbreviations, and domain concepts (such as `StreamEvent`, `Subagent`, `Compaction`, `RunReport`, `ServiceHub`, `EngineLease`, `FitTier`, `mmproj`, `MCP`, `ADK`, `Cowork`, `engine_variant`, etc.) with code pointers.

## Core Concepts & Domain Terms

### Service Hub
The central abstraction layer in the web application that provides a platform-agnostic interface for accessing business logic, including models, providers, threads, and assistants. It allows the UI to interact with services without needing to know if the underlying implementation is a Tauri plugin, a web worker, or a remote API.
* **Implementation**: `ServiceHub` class and `useServiceHub` hook.
* **Code Pointers**: [web-app/src/hooks/useModelProvider.ts:4-4]()
* **Data Flow**: UI Components -> `useServiceHub` -> `ServiceHub` instance -> Specific Service (e.g., `ModelService`).

### StreamEvent
The core wire event type emitted during agent orchestration and inference streams. It delivers per-token deltas via SSE upstream calls, step-by-step progress, tool calls, and final termination events (`Done`, `Error`).
* **Implementation**: `StreamEvent` enum.
* **Code Pointers**: [src-tauri/src/core/agent/events.rs:1-1](), [src-tauri/src/core/agent/loop.rs:2-5]()

### Subagent
A named, reusable system prompt and default tool allowlist against which the main agent can dispatch a nested, isolated run. Definitions live as `<scope>/subagents/<name>.toml`, merging user scope (`~/.jan/agent/subagents/`) and project scope.
* **Implementation**: `SubagentDefinition`, `SubagentScope`.
* **Code Pointers**: [src-tauri/src/core/agent/subagent.rs:1-6]()

### Compaction
The process of summarizing older turns in an agent transcript or conversation context window to free up tokens when session budgets or context limits are approached, recording notes without losing core state.
* **Implementation**: Compaction module and token estimation logic.
* **Code Pointers**: [src-tauri/src/core/agent/compaction.rs:1-1](), [src-tauri/src/core/cli/tui.rs:59-60]()

### RunReport
A comprehensive summary generated at the completion of an agent run containing execution metrics, tool invocations, token counts, and cost/budget tracking.
* **Implementation**: `run_report` module.
* **Code Pointers**: [src-tauri/src/core/cli/run_report.rs:1-1](), [src-tauri/src/core/cli/mod.rs:28-28]()

### EngineLease / engine_variant
`engine_variant` refers to build-time tokens (`cpu`, `vulkan`, `metal`, `cuda12`, `cuda13`, `hip`/`rocm`) determining how native inference backends like `llama.cpp` are compiled. An `EngineLease` manages allocation and mutual exclusion for running hardware engine instances.
* **Code Pointers**: [README.md:147-151](), [extensions/llamacpp-extension/src/index.ts:78-82]()

### FitTier / Fit
Auto-adjustment parameters that inspect available device memory (RAM/VRAM) to configure default context sizes (`fit_ctx`), offload layers, and batch targets (`fit_target`) dynamically.
* **Code Pointers**: [extensions/llamacpp-extension/src/index.ts:116-138](), [extensions/llamacpp-extension/settings.json:39-70]()

### mmproj
Multi-modal projector weights used by vision-enabled local models (e.g., Llama-3-Vision, Qwen2-VL) in `llama.cpp` to map image embeddings into the LLM token space.
* **Code Pointers**: [extensions/llamacpp-extension/src/index.ts:1-30]()

### MCP (Model Context Protocol)
A standard protocol enabling AI models and local agents to discover and execute external tools, read resources, and authenticate against secure endpoints (stdio, HTTP, SSE transports).
* **Code Pointers**: [README.md:96-96](), [docs/src/pages/docs/agent/slash-commands.mdx:73-74]()

### ADK (Agent Development Kits)
The language-specific SDKs (JavaScript and Python) provided by Jan to drive headless sessions, streamed turns, and host-defined tools.
* **Code Pointers**: [README.md:180-184]()

### Cowork
A specialized route in the web app and CLI mode that handles agent-driven multi-task sessions, background subagent dispatch, turn handling, and interactive task panels.
* **Code Pointers**: [src-tauri/src/core/agent/subagent.rs:167-170]()

---

## System Components Mapping

The following diagram maps high-level system concepts to their specific code entities and files.

**System to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Orchestration Loop"]
        B["Subagent Registry"]
        C["TUI Console"]
        D["Model Provider Management"]
    end

    subgraph "Code Entity Space"
        A1["src-tauri/src/core/agent/loop.rs"]
        A2["src-tauri/src/core/agent/events.rs"]
        B1["src-tauri/src/core/agent/subagent.rs"]
        C1["src-tauri/src/core/cli/tui.rs"]
        C2["docs/src/pages/docs/agent/slash-commands.mdx"]
        D1["web-app/src/hooks/useModelProvider.ts"]
    end

    A --- A1
    A --- A2
    B --- B1
    C --- C1
    C --- C2
    D --- D1
```
Sources: [src-tauri/src/core/agent/loop.rs:1-10](), [src-tauri/src/core/agent/events.rs:1-10](), [src-tauri/src/core/agent/subagent.rs:1-10](), [src-tauri/src/core/cli/tui.rs:1-10](), [web-app/src/hooks/useModelProvider.ts:1-25]()

Sources: [src-tauri/src/core/agent/loop.rs:1-10](), [src-tauri/src/core/agent/subagent.rs:1-10](), [src-tauri/src/core/cli/tui.rs:1-10](), [web-app/src/hooks/useModelProvider.ts:1-25]()

---

## Domain Terms Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Active Model** | A model that is currently loaded into a running inference session or worker slot. | [web-app/src/hooks/useModelProvider.ts:31-35]() |
| **Assistant** | A configuration wrapper around a model defining custom system instructions, metadata, and default parameters. | [src-tauri/src/core/agent/loop.rs:118-120]() |
| **Compaction** | Summarization of older message turns to maintain available token headroom in the context window. | [src-tauri/src/core/agent/compaction.rs:1-10]() |
| **GGUF** | Georgi Gerganov Unified Format; the binary file format used for storing quantized model weights locally. | [extensions/llamacpp-extension/src/index.ts:43-52]() |
| **MCP** | Model Context Protocol; standard protocol for exposing external capabilities and tools to AI agents. | [docs/src/pages/docs/agent/slash-commands.mdx:73-74]() |
| **MLX** | Apple's ML framework optimized for Apple Silicon inference servers. | [web-app/src/hooks/useModelProvider.ts:68-70]() |
| **PermissionRegistry** | Thread-safe collection tracking in-flight tool and shell command authorization requests. | [src-tauri/src/core/agent/loop.rs:41-46]() |
| **RunReport** | Structured execution log generated after finishing an agent run, detailing steps, tools, and token metrics. | [src-tauri/src/core/cli/run_report.rs:1-5]() |
| **StreamEvent** | Wire protocol event structure streaming token deltas, progress updates, and completion signals. | [src-tauri/src/core/agent/events.rs:15-20]() |
| **Subagent** | Isolated execution context spawned with a specialized system prompt and restricted tool subset. | [src-tauri/src/core/agent/subagent.rs:100-112]() |

Sources: [web-app/src/hooks/useModelProvider.ts:31-35](), [src-tauri/src/core/agent/loop.rs:41-46](), [src-tauri/src/core/agent/compaction.rs:1-10](), [extensions/llamacpp-extension/src/index.ts:43-52](), [src-tauri/src/core/agent/subagent.rs:100-112]()

---

## Execution and Event Flow

The diagram below illustrates the flow of events from the shared orchestration loop through stream sinks and client handlers.

**Agent Event & Orchestration Flow**
```mermaid
sequenceDiagram
    participant Loop as "src-tauri/src/core/agent/loop.rs"
    participant Events as "src-tauri/src/core/agent/events.rs"
    participant TUI as "src-tauri/src/core/cli/tui.rs"
    participant Registry as "PermissionRegistry"

    Loop->>Events: Emit StreamEvent (Token / ToolCall)
    Events->>TUI: Render live assistant lines / markdown
    Loop->>Registry: Check permission for gated tool
    Registry-->>Loop: PermissionDecision (Allow / Deny)
    Loop->>Loop: Execute compaction if token budget nears threshold
```
Sources: [src-tauri/src/core/agent/loop.rs:41-65](), [src-tauri/src/core/agent/events.rs:15-25](), [src-tauri/src/core/cli/tui.rs:1-10]()

Sources: [src-tauri/src/core/agent/loop.rs:41-65](), [src-tauri/src/core/agent/events.rs:15-25](), [src-tauri/src/core/cli/tui.rs:1-10]()

---

## Abbreviations & Jargon

* **ANN**: Approximate Nearest Neighbor (used in vector search for RAG document retrieval).
* **Ctx Len**: Context Length; total model token window capacity (prompt + output). [extensions/llamacpp-extension/settings.json:61-70]()
* **KV Cache**: Key-Value Cache; memorized token states optimizing prompt evaluation cycles. [extensions/llamacpp-extension/settings.json:165-172]()
* **NGL**: Number of GPU Layers; layer count offloaded to hardware accelerators. [extensions/llamacpp-extension/src/index.ts:193-196]()
* **uBatch Size**: Physical maximum sub-batch size processed in parallel during prompt evaluation. [extensions/llamacpp-extension/settings.json:129-139]()
* **SSE**: Server-Sent Events; protocol used for real-time token streaming over HTTP/local endpoints. [src-tauri/src/core/agent/loop.rs:2-5]()

Sources: [extensions/llamacpp-extension/settings.json:61-172](), [extensions/llamacpp-extension/src/index.ts:193-196](), [src-tauri/src/core/agent/loop.rs:2-5]()