<!-- source: DeepWiki mcp.deepwiki.com · repo heider-x/vela · page 2 Electron Main Process · fetched 2026-11-12 -->

# Electron Main Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- electron/electron-env.d.ts
- electron/ipc-handlers.ts
- electron/main.ts
- electron/preload.ts

</details>



The Electron main process serves as the backbone of the Vela architecture, managing the application lifecycle, native system integration, and the orchestration of backend services including SQLite databases, LLM providers, and the local RAG pipeline.

## Application Entry Point

The application initializes in `electron/main.ts`. This entry point is responsible for configuring the `BrowserWindow`, setting up environment variables, and bootstrapping the IPC (Inter-Process Communication) infrastructure.

Vela uses a structured initialization sequence:
1.  **Environment Setup**: Defines `APP_ROOT`, `MAIN_DIST`, and `RENDERER_DIST` to resolve assets and preload scripts [electron/main.ts:12-20]().
2.  **IPC Registration**: Calls `registerIPCHandlers()` and `registerMCPHandlers()` to mount backend controllers before the UI loads [electron/main.ts:74-75]().
3.  **Window Creation**: Configures a frameless-style window for macOS (`titleBarStyle: 'hiddenInset'`) and ensures `contextIsolation` is enabled for security [electron/main.ts:24-42]().

### Process Bootstrapping Flow
The following diagram illustrates the transition from the native entry point to the registration of domain-specific controllers.

```mermaid
graph TD
    subgraph "Native Process"
        START["app.whenReady()"] --> INIT_IPC["registerIPCHandlers()"]
        INIT_IPC --> INIT_MCP["registerMCPHandlers()"]
        INIT_MCP --> WIN["createWindow()"]
    end

    subgraph "electron/ipc-handlers.ts"
        INIT_IPC --> CONFIG["registerConfigController()"]
        INIT_IPC --> PROJECT["registerProjectController()"]
        INIT_IPC --> DB["registerDatabaseController()"]
        INIT_IPC --> KB["registerKBController()"]
    end

    subgraph "electron/mcp/mcp-ipc-bridge.ts"
        INIT_MCP --> MCP_BRIDGE["registerMCPHandlers()"]
    end
```
**Sources:** [electron/main.ts:73-77](), [electron/ipc-handlers.ts:15-29](), [electron/mcp/mcp-ipc-bridge.ts:1-5]()

## IPC Architecture & Preload Bridge

Vela enforces a strict separation between the main and renderer processes. The renderer process cannot access Node.js APIs directly. Instead, it communicates via a `contextBridge` defined in the preload script.

*   **Preload Bridge**: The `electron/preload.ts` script exposes a global `velaAPI` object to the `window` namespace [electron/preload.ts:8-50]().
*   **Controller Pattern**: Rather than a single monolithic IPC file, Vela uses a "Multi-Controller Router" pattern. Each domain (Filesystem, Database, LLM) has a dedicated controller that registers its own `ipcMain.handle` or `ipcMain.on` listeners [electron/ipc-handlers.ts:15-29]().

For details on the typed channel contract and client-side wrappers, see [IPC Architecture & Controllers](#2.1).

**Sources:** [electron/preload.ts:1-50](), [electron/ipc-handlers.ts:1-29]()

## Core Subsystems

The main process is structured into several specialized layers that handle the "heavy lifting" of the IDE.

### Database & Repository Layer
Vela manages project data and AI logs using a local SQLite database. The system uses a Repository pattern to abstract SQL queries from the IPC controllers. The schema includes 11 tables covering everything from `project_core` to `llm_calls` [electron/controllers/db-controller.ts:1-10]().
For details, see [Database Layer (SQLite + Repositories)](#2.2).

### LLM Provider System
The main process acts as a proxy for LLM requests. It manages API keys, model profiles, and provides a unified `ILLMProvider` interface for different backends like OpenAI and Google Gemini. It also handles the complexities of streaming responses back to the renderer via IPC events [electron/controllers/llm-controller.ts:1-10]().
For details, see [LLM Provider System](#2.3).

### Knowledge Base & RAG
Local document intelligence is handled by a RAG (Retrieval-Augmented Generation) pipeline. This involves text chunking, embedding generation via LLM APIs, and vector storage using LanceDB. The main process orchestrates the hybrid search (Vector + BM25) used to provide context to the writing agent [electron/controllers/kb-controller.ts:1-10]().
For details, see [Knowledge Base & RAG Pipeline](#2.4).

### Model Context Protocol (MCP)
Vela supports the Model Context Protocol to extend the AI's capabilities. The `mcp-manager.ts` handles connections to external MCP servers (via stdio or SSE), while the `mcp-ipc-bridge.ts` exposes these tools to the frontend [electron/mcp/mcp-ipc-bridge.ts:1-5]().
For details, see [MCP (Model Context Protocol) Integration](#2.5).

## Main Process Entity Map

This diagram maps the logical subsystems to their primary implementation files in the `electron/` directory.

```mermaid
graph LR
    subgraph "Controller Space (IPC Routes)"
        CC["config-controller.ts"]
        PC["project-controller.ts"]
        LC["llm-controller.ts"]
        KC["kb-controller.ts"]
    end

    subgraph "Service & Provider Space"
        LF["LLMFactory"]
        KBS["KnowledgeBase"]
        MCPM["MCPManager"]
    end

    subgraph "Data Persistence"
        DB["database.ts"]
        VS["vector-store.ts"]
    end

    CC --> LF
    LC --> LF
    KC --> KBS
    KBS --> VS
    PC --> DB
    KC --> DB
```

**Sources:** [electron/ipc-handlers.ts:1-29](), [electron/main.ts:1-10](), [electron/mcp/mcp-ipc-bridge.ts:1-5]()

---

