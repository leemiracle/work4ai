<!-- source: DeepWiki mcp.deepwiki.com · repo janhq/jan · page 2 System Architecture · fetched 2026-11-19 -->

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

